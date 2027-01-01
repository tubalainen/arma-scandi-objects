r"""Utemiljön: material, prefabs, kontroller, testlager, bildlista och testpunkter.

    python tools\utemiljo\gen_utemiljo.py pre     före Blender: bara GUID:er och mats.json, rör inte modden
    python tools\utemiljo\gen_utemiljo.py dry     efter Blender: kontrollerna och speltest\utemiljo.txt
    python tools\utemiljo\gen_utemiljo.py lagg    först i Workbench-turen: .emat, .tif och .fbx in i modden (bara det som ändrats)
    python tools\utemiljo\gen_utemiljo.py         efter import: texturer i .emat, prefabs, lager, bilder

Bygget ligger i .tmp\utemiljo\in tills turen kommer: en öppen Workbench bygger annars om filerna själv (NOTES).
Skriver bara filer vars innehåll ändrats, rör aldrig en befintlig .meta och ändrar aldrig GUID:er.
"""
from __future__ import annotations
import json, math, os, re, secrets, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT.parent / "workbench-api-baseline" / "tools"), str(ROOT / "tools/smaobjekt")]
import matt, rdb, wb  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8")
MOD = Path(os.environ.get("UTE_MOD") or ROOT / "mod" / "SkandinaviskaObjekt")        # UTE_MOD: torrkörning mot en låtsasmodd
TMP = ROOT / ".tmp" / "utemiljo"
IN = TMP / "in"
GF = HERE / "guids.json"
G = json.loads(GF.read_text()) if GF.exists() else {}
GS = json.loads((ROOT / "tools/smaobjekt/guids.json").read_text())           # småobjektens material återanvänds, läses bara
A, AS = "Assets/Props/Nordic/Utemiljo", "Assets/Props/Nordic/Smaobjekt"
R = rdb.parse_rdb(wb.Install().game_addons / "data" / "resourceDatabase.rdb")
ref = lambda p: f"{{{R[p]}}}{p}"
ARG = sys.argv[1:]


def gid(k):
    return G.setdefault(k, secrets.token_hex(8).upper())


def put(path, text):
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


sys.path.append(str(Path(__file__).resolve().parent.parent / "riktning"))
import riktning  # noqa: E402


def write(rel, text, cls):
    text = riktning.prefab(rel, text)                       # framsidan mot +Z (pilen)
    put(MOD / rel, text)
    if not (MOD / (rel + ".meta")).exists():
        m = ["MetaFileClass {", f' Name "{{{gid(rel)}}}{rel}"', " Configurations {"]
        for i, p in enumerate(["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]):
            m += [f"  {cls} {p}{'' if i == 0 else ' : PC'} {{", "  }"]
        put(MOD / (rel + ".meta"), "\n".join(m + [" }", "}", ""]))
    return f"{{{gid(rel)}}}{rel}"


def save():
    GF.write_text(json.dumps(G, indent=1, sort_keys=True), encoding="utf-8")


# ------------------------------------------------------------------ material
SD = "Assets/_SharedData/"
TEX = {k: tuple(ref(SD + v + s + ".edds") for s in ("_BCR", "_NMO")) for k, v in {
    "metall": "Metal/ST_MetalPaint_Mate_1m", "trafarg": "Wood/ST_WoodPlain_Clean_01", "sand": "Dirt/ST_Dirt_Sand", "puts": "Plaster/ST_Plaster_Clean_White_01"}.items()}
MATS = {   # namn: (textur, linjär färg som multipliceras, upprepning per UV-enhet = 2 m)
    "Behallare": ("metall", "0.010 0.055 0.026 1", 1), "TraLark": ("trafarg", "0.40 0.27 0.15 1", 1), "Brun": ("metall", "0.13 0.055 0.022 1", 1),
    "Kartong": ("puts", "0.36 0.235 0.125 1", 1), "Sand": ("sand", "0.45 0.40 0.32 1", 1)}
SMA = ("Mork Metall Skivgra Vit Lampa Pase Betong Tra TraRod Papp Papper Massing Svart Gul Bla Rod Rostfri").split()
EGNA = list(MATS) + ["GrafikUte", "GrafikUteLjus", "Flagga", "Vimpel"]
TEXTURES = ["Grafik_BCR", "Flagga_BCR", "Flagga_A", "Vimpel_BCR", "Vimpel_A"]
mrel = lambda n: f"{A}/Data/SO_Utemiljo_{n}.emat"


def refof(rel):
    return re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', (MOD / (rel + ".meta")).read_text(encoding="utf-8-sig")).group(1)


def materials():
    """Skriver .emat; texturer kopplas så snart de är importerade (.edds.meta finns)."""
    T = {}
    for t in TEXTURES:
        rel = f"{A}/Data/SO_Utemiljo_{t}.edds"
        T[t] = refof(rel) if (MOD / (rel + ".meta")).exists() else None
    rad = lambda k, t: f' {k} "{T[t]}"\n' if T[t] else ""
    out = {}
    for n, (t, c, k) in MATS.items():
        b, nm = TEX[t]
        out[n] = (f'MatPBRMulti {{\n Color_1 {c}\n BCR_1 "{b}"\n NMO_1 "{nm}"\n UVTransform_1 MatUVTransform "{{{gid("uvt:" + n)}}}" {{\n'
                  f"  TilingU {k}\n  TilingV {k}\n }}\n Metalness_1 0\n}}\n")
    out["GrafikUte"] = "MatPBRBasic {\n Color 0.7 0.7 0.7 1\n MetalnessScale 0\n" + rad("BCRMap", "Grafik_BCR") + "}\n"
    out["GrafikUteLjus"] = "MatPBRBasic {\n MetalnessScale 0\n" + (" Emissive 1 1 1 1\n EmissiveLV 1\n" + rad("EmissiveMap", "Grafik_BCR") if T["Grafik_BCR"] else "") + rad("BCRMap", "Grafik_BCR") + "}\n"
    for n in ("Flagga", "Vimpel"):                                       # som vanillas Flag_2_3_Everon.emat
        out[n] = (f'MatPBRBasic {{\n Cull none\n AlphaTest 1\n{rad("BCRMap", n + "_BCR")}{rad("OpacityMap", n + "_A")} NormalPower 1.2\n NMOMap "{ref("Assets/Props/Fabric/Flags/Data/Flag_1_2_N.edds")}"\n'
                  f' GlobalMapsUVTransform MatUVTransform "{{{gid("uvg:" + n)}}}" {{\n  OffsetU 0.109\n }}\n DetailNormalPower 0.35\n'
                  f' DetailNormalMap "{ref(SD + "Fabric/ST_FabricWrinkles_1m_01_NMO.edds")}"\n DetailNormalMapUVTransform MatUVTransform "{{{gid("uvd:" + n)}}}" {{\n  TilingU 2\n  TilingV 2\n }}\n}}\n')
    return {n: write(mrel(n), t, "EMATResourceClass") for n, t in out.items()}


MF = {n: f"{{{gid(mrel(n))}}}{mrel(n)}" for n in EGNA}
MF |= {n: f"{{{GS[p]}}}{p}" for n in SMA for p in [f"{AS}/Data/SO_Smaobjekt_{n}.emat"]}
# lekplatsens material ägs av gen_lekplats.py: här bara för prefaberna
MF |= {n: f"{{{g}}}{p}" for p, g in json.loads((HERE / "lek_guids.json").read_text()).items() if p.endswith(".emat") for n in [Path(p).stem.removeprefix("SO_Utemiljo_")]}
if "pre" in ARG:
    IN.mkdir(parents=True, exist_ok=True)
    M = {n: f"SO_{'Smaobjekt' if n in SMA else 'Utemiljo'}_{n}_{v[1:17]}" for n, v in MF.items() if not n.startswith("Lek")}
    (TMP / "mats.json").write_text(json.dumps({"Glas": "PhoneBooth_E_01_Window_Glass_0FE796572AF4686D"} | M), encoding="utf-8")
    save()
    sys.exit(print("PRE OK", len(M), "material"))
INFO = {n: v for n, v in json.loads((TMP / "utemiljo.json").read_text()).items() if not n.startswith("Lek_")}
if "lagg" in ARG:
    materials()
    for f in [IN / f"SO_{n}.fbx" for n in INFO] + [IN / f"Data/SO_Utemiljo_{t}.tif" for t in TEXTURES]:
        mal = MOD / A / f.relative_to(IN)
        mal.parent.mkdir(parents=True, exist_ok=True)
        if not mal.exists() or mal.read_bytes() != f.read_bytes():
            shutil.copyfile(f, mal)
    save()
    sys.exit(print("LAGG OK"))

# ------------------------------------------------------------------ kontroller
bad = 0


def chk(ok, t):
    global bad
    bad += not ok
    print("  OK " if ok else "  FEL", t)


def fri(m, x0, x1, y0, y1, z0, z1, t):
    """Inga kollisionslådor i volymen."""
    h = [c for c in INFO[m]["col"] if all(c[0][i] < b - 1e-6 and c[1][i] > a + 1e-6 for i, (a, b) in enumerate(((x0, x1), (y0, y1), (z0, z1))))]
    chk(not h, f"{m}: {t} {h}")


for n, v in INFO.items():
    chk(not any(v["coplanar"]), f"{n}: inga ytor i samma plan {v['coplanar']}")
fri("Dass", -.455, .455, .23, 2.14, -2.0, -.84, "dörröppning och slagyta ute fria")
fri("Dass", -.70, .40, .23, 2.1, -.84, .28, "fri golvyta minst 90 cm bred fram till sitsen")
fri("Busskur_Glas", -1.70, 1.10, .03, 2.2, -.20, 1.6, "fri gång minst 90 cm framför bänken")
fri("Busskur_Tra", -1.45, 1.45, .07, 2.08, -.30, 1.6, "fri gång minst 90 cm framför bänken")
print("KONTROLL", "OK" if not bad else f"{bad} FEL")

SPEL = """# utemiljo: busskurar, hallplats, flaggstang, atervinningsstation, lekplats, dass
H SO_Dass_01.et
D 1
W dorr-in 0 1.25 -2.2 0 1.25 -0.05
W dorrblad-ute 0 1.25 -2.2 0 1.25 -1.3
C dass_ute 1.6 1.7 -3.6 -0.41 -0.06 0.91
C dass_inne 0 1.8 -0.75 0 -0.45 0.89
B
H SO_Busskur_Glas_01.et
W under-taket 0 1.1 2.2 0 1.1 0.15
C busskur 2.6 1.7 4.2 -0.53 -0.06 -0.85
B
H SO_Busskur_Tra_01.et
W under-taket 0 1.15 2.2 0 1.15 0.05
C busskur_tra 2.4 1.7 4.0 -0.51 -0.06 -0.86
B
H SO_Flaggstang_Flagga.et
C flagga 6 1.7 9 -0.42 0.55 -0.72
C flagga_vind1 5 8.6 -1.5 -1 0 0
C flagga_vind2 5 8.6 -1.5 -1 0 0
B
H SO_Flaggstang_Vimpel.et
C vimpel_vind1 6 8.8 -1.9 -1 0 0
C vimpel_vind2 6 8.8 -1.9 -1 0 0
H SO_Atervinningsstation_01.et
W framfor -5.5 1.1 1.8 5.5 1.1 1.8
C atervinning 0 1.7 7 0 -0.08 -0.997
H SO_Lekplats_01.et
W framfor_torn -5 1.1 1.1 5 1.1 1.1
W gunga_torn -0.3 1.1 -5 -0.3 1.1 1.2
W over_sandlada 2.9 1 1.2 2.9 1 5
W vid_banken 4.8 1.1 -1 4.8 1.1 5
X tornets_stolpe 1.35 1.1 -5 1.35 1.1 -3
C lekplats 0 1.8 9 0 -0.08 -0.997
H SO_Hallplats_01.et
B
"""
if "UTE_MOD" not in os.environ:
    put(ROOT / "speltest/utemiljo.txt", riktning.speltest(SPEL))                           # hus som inte är importerade än hoppas över av speltestet
if "dry" in ARG:
    save()
    sys.exit(bool(bad))

# ------------------------------------------------------------------ efter import
INFO |= json.loads((HERE / "lek_info.json").read_text())                    # skrivs av gen_lekplats.py
materials()
MR = r"SO_(?:Smaobjekt|Utemiljo)_([A-Za-z]+)_"
SLOT = {}                                                    # modell -> {vårt materialnamn: slotnamn}
for n in INFO:
    t = (MOD / f"{A}/SO_{n}.xob.meta").read_text(encoding="utf-8-sig")
    SLOT[n] = {}
    for s, a in re.findall(r'SourceMaterial "([^"]+)"\s+AssignedMaterial "([^"]*)"', t):
        k = re.match(MR, s + "_")
        if k:
            SLOT[n][k[1]] = s
            chk(False, f"{n}: {s} -> {a or 'inget'}") if a != MF[k[1]] else None
    vant = {re.match(MR, x)[1] for x in INFO[n]["mats"] if x.startswith("SO_")}
    chk(vant <= set(SLOT[n]), f"{n}: alla {len(vant)} material kopplade")


def num(x):
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def loose(rf):
    """Saknar prefabens arvskedja Hierarchy? Då måste instansen få en, annars blir barnet kvar i luften vid rivning (NOTES, Radhus)."""
    p = rf.split("}", 1)[1]
    while p:
        f = MOD / p if (MOD / p).exists() else matt.get(p)
        t = f.read_text(encoding="utf-8", errors="replace")
        if re.search(r'^  Hierarchy "', t, re.M):
            return False
        m = re.match(r'\s*\w+ : "\{\w+\}([^"]+)"', t)
        p = m and m[1]
    return True


def child(cls, rf, key, pos, yaw=0, scale=1):
    s = f'  {cls} : "{rf}" {{\n   ID "{gid("ent:" + key)}"\n'
    if loose(rf):
        s += f'   components {{\n    Hierarchy "{{{gid("hier:" + key)}}}" {{\n    }}\n   }}\n'
    s += f'   coords {" ".join(num(v) for v in pos)}\n'
    return s + (f"   angles 0 {yaw % 360:g} 0\n" if yaw % 360 else "") + (f"   scale {scale:g}\n" if scale != 1 else "") + "  }\n"


def mesh(guid, model, byt, lod="", ind="  "):
    s = f'  MeshObject "{{{guid}}}" {{\n   Object "{refof(f"{A}/SO_{model}.xob")}"\n'
    if model == "Lek_Sandlada": s += "   ClutterOccluder 1\n   ClutterOccluderClipPlane 1\n"                  # inget gräs genom sanden
    if byt:
        s += "   Materials {\n" + "".join(
            f'    MaterialAssignClass "{{{gid(f"byt:{model}:{a}:{b}")}}}" {{\n     SourceMaterial "{SLOT[model][a]}"\n     AssignedMaterial "{MF[b]}"\n    }}\n'
            for a, b in byt.items()) + "   }\n"
    return s + (f"   LODFactors {{\n    {lod}\n   }}\n" if lod else "") + "  }\n"


E = "EntityPrefabResourceClass"
PP, PD = "Prefabs/Props/Nordic/Utemiljo", "Prefabs/Structures/Houses/Nordic/Dass"
PTC = {"metall": "{66DAEB775AA8CA4C}Particles/Props/Dest_Prop_Metal_Medium.ptc", "tra": "{63D673751320F318}Particles/Props/Dest_Prop_Wood_Medium.ptc",
       "tralarge": "{3648A5EB119BD17C}Particles/Props/Dest_Prop_Wood_Large.ptc"}
def prop(name, model, byt=None, ptc="metall", mass=60, hp=300, kids=()):
    snd = "BREAK_METAL" if ptc == "metall" else "BREAK_WOOD_SOLID"
    t = (f'GenericEntity : "{{4CC2C69DE1AEF103}}Prefabs/Props/Core/DestructibleMultiPhase_Props_Base.et" {{\n ID "F0DBA538AC2A0552"\n components {{\n'
         + mesh("5872F0EB7FA40561", model, byt)
         + f'  RigidBody "{{5872F0EB7DFB5A9D}}" {{\n   ResponseIndex "MediumDestructible"\n   ModelGeometry 1\n   Mass {mass}\n   Static 1\n  }}\n'
         + f'  SCR_DestructionMultiPhaseComponent "{{5624A88D86EFE8BA}}" {{\n   Enabled 1\n   m_fBaseHealth {hp}\n   m_DestroySpawnObjects {{\n'
         + f'    SCR_ParticleSpawnable "{{{gid("ptc:" + name)}}}" {{\n     m_Particle "{PTC[ptc]}"\n    }}\n   }}\n   m_eMaterialSoundType {snd}\n  }}\n'
         + '  RplComponent "{5624A88DC2D9928D}" {\n   Enabled 1\n  }\n }\n')
    if kids:
        t += " {\n" + "".join(kids) + " }\n"
    return write(f"{PP}/{name}.et", t + "}\n", E)


def building(name, model, byt, ct, ruin, kids, lod, extra="", mapp=None):
    t = (f'SCR_DestructibleBuildingEntity : "{{A43A100E3C377DB2}}Prefabs/Structures/Core/Building_Base.et" {{\n ID "F0DBA538AC2A0552"\n components {{\n'
         + mesh("506EDA9D46FC6C06", model, byt, lod)
         + '  RigidBody "{506EDA9CBE1B57FF}" {\n   ModelGeometry 1\n   Static 1\n  }\n'
         + f'  SCR_DestructibleBuildingComponent "{{{gid("dst:" + name)}}}" : "{ref(f"Prefabs/Structures/Core/Destruction/DestructibleBuildingComponent_{ct}.ct")}" {{\n'
         + f'   m_aEffects {{\n    SCR_TimedPrefab Prefab_Ruins_01 {{\n     m_bPersistent 1\n     m_sRuinsPrefab "{ruin}"\n    }}\n   }}\n  }}\n }}\n{extra}')
    return write(f"{mapp or PD}/{name}.et", t + " {\n" + "".join(kids) + " }\n}\n", E)


def ihop(name, delar):
    """Samling av fristående prefabs: tom rot med Hierarchy, delarna går att förstöra var för sig."""
    kids = "".join(child("GenericEntity", rf, f"{name}:{i}", (x, y, z), yaw) for i, (rf, x, y, z, yaw) in enumerate(delar))
    return write(f"{PP}/{name}.et", f'GenericEntity {{\n ID "{gid("ent:" + name)}"\n components {{\n  Hierarchy "{{{gid("hier:" + name)}}}" {{\n  }}\n }}\n {{\n{kids} }}\n}}\n', E)


LJUD = "".join(f'''    SoundPointEventInfo "{{{gid("ljud:" + e)}}}" {{
     Offset {x} 1.03 0
{"" if e == "OPEN_START" else f"     Event SOUND_{e}" + chr(10)}    }}
''' for e, x in (("OPEN_START", .85), ("OPEN_FINISH", .85), ("CLOSE_START", .85), ("CLOSE_FINISH", .85), ("MOVEMENT", 0)))
def egen_dorr(rel, key, model, ax, barn_="") -> str:
    """Dörr på Door_Base som öppnas utåt; ax = handtagets avstånd från gångjärnet."""
    return write(rel, f'''GenericEntity : "{{F1793FE006FDF888}}Prefabs/Structures/BuildingParts/Doors/Door_Base.et" {{
 ID "{gid("ent:" + key)}"
 components {{
  DoorComponent "{{221C667A9F7D4B69}}" {{
   SoundFilename "{{BF3A96C18D3BAF3B}}Sounds/Structures/_ShaderData/Doors/Structures_Door_Wooden_NoHandle.acp"
   SoundPoints {{
{LJUD}   }}
   AngleRange 90
  }}
{mesh("309366462BDAFB24", model, None)}  NavmeshCustomLinkComponent "{{559E7AC91AFA25BA}}" {{
   LinkType NavmeshDoorLink "{{559E7AC9151D5867}}" {{
   }}
  }}
  ActionsManagerComponent "{{F32B667C3C823800}}" {{
   ActionContexts {{
    UserActionContext "{{50888D37F529F720}}" {{
     Position PointInfo "{{50888D37F0EB77E0}}" {{
      Offset {ax} 1.03 0
     }}
    }}
   }}
  }}
 }}
 {{
{barn_} }}
}}
''', E)



def ruinprefab(rel, model, key):
    return write(rel, f'StaticModelEntity : "{ref("Prefabs/Structures/Core/BuildingRuin_base.et")}" {{\n ID "{gid(key)}"\n components {{\n'
                 + mesh("5CAE9B8B9983D35F", model, None) + " }\n}\n", E)


glas = write(f"{PP}/Delar/SO_Busskur_Ruta.et", f'''GenericEntity : "{ref("Prefabs/Structures/Core/DestructibleGlass_Base.et")}" {{
 ID "51C4DA20FAD8904E"
 components {{
''' + mesh("51C4DA208DB0E200", "Busskur_Ruta", None) + f'''  RigidBody "{{51C4DA2091875CD5}}" {{
   ResponseIndex "TinyDestructible"
  }}
  SCR_DestructionMultiPhaseComponent "{{51C4DA20F6C21A24}}" {{
   m_aDamagePhases {{
    SCR_DamagePhaseData "{{52B6E4A66D596523}}" {{
     m_PhaseModel "{refof(f"{A}/SO_Busskur_Ruta_Trasig.xob")}"
    }}
   }}
  }}
 }}
}}
''', E)
ddorr = egen_dorr(f"{PD}/SO_Dass_Dorr.et", "ddorr", "Dass_Dorr", .83)


def barn(model):
    return [child("GenericEntity", {"ruta": glas, "ddorr": ddorr}[k], f"{model}:{i}:{k}", (x, y, z), yaw) for i, (k, x, y, z, yaw) in enumerate(INFO[model]["kids"])]


def duk(n):
    """Vanillas animerade flaggduk (1 x 2 m) med vårt tyg."""
    return write(f"{PP}/Delar/SO_{n}.et", f'''GenericEntity : "{ref("Prefabs/Props/Fabric/Flags/Flag_1_2.et")}" {{
 ID "50E2C85E7DD38DD0"
 components {{
  MeshObject "{{52AE82368499B365}}" {{
   Object "{ref("Assets/Props/Fabric/Flags/Flag_1_2.xob")}"
   Materials {{
    MaterialAssignClass "{{{gid("byt:" + n)}}}" {{
     SourceMaterial "Flag_1_2"
     AssignedMaterial "{MF[n]}"
    }}
   }}
  }}
 }}
}}
''', E)


P = {}
P["KurGlas"] = prop("SO_Busskur_Glas_01", "Busskur_Glas", None, "metall", 600, 1500, barn("Busskur_Glas"))
P["KurTra"] = prop("SO_Busskur_Tra_01", "Busskur_Tra", None, "tralarge", 700, 1200)
P["Hallplats"] = prop("SO_Hallplats_01", "Hallplats", None, "metall", 40, 300)
P["Stang"] = prop("SO_Flaggstang_Tom", "Flaggstang", None, "metall", 120, 800)
P["StangFlagga"] = prop("SO_Flaggstang_Flagga", "Flaggstang", None, "metall", 120, 800, [child("GenericEntity", duk("Flagga"), "stang:flagga", (0, 9.10, -.07), 0, 1.5)])
P["StangVimpel"] = prop("SO_Flaggstang_Vimpel", "Flaggstang", None, "metall", 120, 800, [child("GenericEntity", duk("Vimpel"), "stang:vimpel", (0, 9.45, -.07), 0, 1.9)])
for n in ("Papper", "Plast", "Metall", "Tidningar", "Glas_Fargat", "Glas_Ofargat"):
    P["Av" + n] = prop(f"SO_Atervinning_{n}", f"Atervinning_{n}", None, "metall", 400, 900)
P["AvPlank"] = prop("SO_Atervinning_Plank_3m", "Atervinning_Plank", None, "tra", 90, 300)
P["AvTavla"] = prop("SO_Atervinning_Tavla", "Atervinning_Tavla", None, "metall", 50, 300)
P["AvSkrap"] = prop("SO_Atervinning_Skrap", "Atervinning_Skrap", None, "tra", 5, 20)
P["Atervinning"] = ihop("SO_Atervinningsstation_01", [(P["Av" + n], x, 0, 0, 0) for n, x in (("Papper", -4.9), ("Plast", -3.0), ("Metall", -1.1), ("Tidningar", .8), ("Glas_Fargat", 2.75), ("Glas_Ofargat", 4.55))]
                        + [(P["AvPlank"], x, 0, -1.15, 0) for x in (-4.5, -1.5, 1.5, 4.5)] + [(P["AvTavla"], 6.7, 0, .3, 340), (P["AvSkrap"], 1.95, 0, .95, 15)])
for n, ptc, kg, hp in (("Gungor", "tralarge", 150, 700), ("Torn", "tralarge", 350, 900), ("Sandlada", "tralarge", 500, 900), ("Alg", "metall", 50, 300), ("Skylt", "metall", 40, 300)):
    P["Lek" + n] = prop(f"SO_Lek_{n}", f"Lek_{n}", None, ptc, kg, hp)
BANK = ref("Prefabs/Props/Civilian/BenchStreet/StreetBench_01/BenchStreet_01_green.et")
P["Lekplats"] = ihop("SO_Lekplats_01", [(P["LekGungor"], -3.6, 0, -1.2, 0), (P["LekTorn"], 2.0, 0, -2.8, 0), (P["LekSandlada"], 2.9, 0, 3.2, 0), (P["LekAlg"], -.6, 0, 2.4, 25), (P["LekAlg"], -2.1, 0, 3.0, 340),
                                        (P["LekSkylt"], -5.6, 0, 3.6, 20), (BANK, 5.6, 0, 3.2, 270)])
ruin = ruinprefab(f"{PD}/Dst/SO_Dass_01_Ruin.et", "Dass_Ruin", "ent:druin")
P["Dass"] = building("SO_Dass_01", "Dass", None, "Wood_Small", ruin, barn("Dass"), "300 60 3")
print("KONTROLL 2", "OK" if not bad else f"{bad} FEL")
print("prefabs", *P.values(), sep="\n  ")

# ------------------------------------------------------------------ testlager och bilder
S = json.loads((HERE / "tomt.json").read_text())
HJ = {tuple(map(float, k.split())): v for k, v in S["hojd"].items()}


def mark(x, z):
    """Markhöjd i mätrutnätet (bilinjärt, 3 m)."""
    x0, z0 = S["gx"] + math.floor((x - S["gx"]) / 3) * 3, S["gz"] + math.floor((z - S["gz"]) / 3) * 3
    u, v = (x - x0) / 3, (z - z0) / 3
    h = lambda a, b: HJ[(x0 + a * 3, z0 + b * 3)]
    return (h(0, 0) * (1 - u) + h(1, 0) * u) * (1 - v) + (h(0, 1) * (1 - u) + h(1, 1) * u) * v


L = []
for k, x, z, yaw in (("KurGlas", -9, -8, 180), ("Hallplats", -6.2, -8.8, 180), ("KurTra", -3, -8, 180), ("StangFlagga", 1, -4, 0), ("StangVimpel", 5, -4, 0), ("Dass", 10, -8, 0), ("Atervinning", -6.4, 4.5, 180), ("Lekplats", 7, 5, 180)):
    hus = k == "Dass"
    L.append(f'{"SCR_DestructibleBuildingEntity" if hus else "GenericEntity"} SO_UTE_{k.upper()} : "{P[k]}" {{\n coords {num(S["x"] + x)} {0 if hus else num(mark(S["x"] + x, S["z"] + z))} {num(S["z"] + z)}\n'
             + (f" angles 0 {yaw} 0\n" if yaw else "") + "}\n")
put(MOD / "Worlds/SO_Test_GM_Layers/utemiljo.layer", riktning.lager("".join(L)))
SH = {"kur_glas": ((-11.4, 1.7, -12.2), (-8.6, 1.2, -8)), "kur_tra": ((-5.0, 1.7, -12.2), (-3, 1.25, -8)), "kur_tra_bak": ((-.2, 1.8, -4.4), (-3, 1.2, -8)), "hallplats": ((-6.8, 1.7, -11), (-6.2, 1.8, -8.8)),
      "flaggor": ((3, 1.7, -14), (3, 6.4, -4)), "flagga_nara": ((3.5, 9.5, -8), (.8, 9.1, -4)), "dass": ((8.2, 1.7, -11.8), (10, 1.2, -8)), "dass_bak": ((12.6, 1.8, -4.4), (10, 1.2, -8)), "dass_inne": ((10, 1.9, -8.8), (9.95, .95, -7.4)),
      "atervinning": ((-5.4, 2.4, -6.2), (-6.4, 1.0, 4.5)), "glas_fram": ((-10.4, 1.5, .9), (-10.0, .85, 4.5)), "glas_sida": ((-13.2, 1.5, 2.0), (-10.4, .8, 4.5)), "atervinning_sida": ((.8, 1.8, .4), (-6, .9, 4.4)), "lekplats": ((6.5, 2.2, -5), (6.8, 1.0, 5)), "lek_torn": ((8.6, 1.7, 2.6), (5, 1.3, 7.4)), "lek_alg": ((6.2, 1.4, -.4), (8.2, .7, 2.4)),
      "avstand_60": ((18, 28, 55), (0, 1, 0)), "avstand_150": ((45, 65, 140), (0, 1, 0)), "ovanifran": ((0, 26, -14), (0, 0, 0))}
if "TAGNING" in os.environ:                                             # bara vissa bilder, i den ordningen
    SH = {k: SH[k] for k in os.environ["TAGNING"].split(",")}
out = []
for k, (a, b) in SH.items():
    d = [b[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in d))
    out.append(f"{k}|{S['x'] + a[0]:.2f} {S['y'] + a[1]:.2f} {S['z'] + a[2]:.2f}|" + " ".join(f"{v / n:.3f}" for v in d))
(TMP / "shots.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print("lager + bildlista", {k: S[k] for k in "xyz"})
save()
