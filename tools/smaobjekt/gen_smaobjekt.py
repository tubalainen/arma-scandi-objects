r"""Småobjekten: material, prefabs, kontroller, testlager, bildlista och speltest.

    python tools\smaobjekt\gen_smaobjekt.py pre     före Blender/import: .emat + .meta (egna GUID:er) och mats.json
    python tools\smaobjekt\gen_smaobjekt.py dry     efter Blender: bara kontrollerna
    python tools\smaobjekt\gen_smaobjekt.py         efter import: texturer i .emat, prefabs, lager, bilder, speltest

Skriver bara filer vars innehåll ändrats, rör aldrig en befintlig .meta och ändrar aldrig GUID:er.
"""
from __future__ import annotations
import os, collections, json, math, re, secrets, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT.parent / "workbench-api-baseline" / "tools"))
sys.path.insert(0, str(HERE))
import matt, rdb, wb  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8")
MOD = Path(os.environ.get("SO_MOD") or ROOT / "mod" / "SkandinaviskaObjekt")          # SO_MOD: prova mot en kopia
TMP = ROOT / ".tmp" / "smaobjekt"
GF = HERE / "guids.json"
G = json.loads(GF.read_text()) if GF.exists() else {}
A = "Assets/Props/Nordic/Smaobjekt"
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
    "metall": "Metal/ST_MetalPaint_Mate_1m", "rostfri": "Metal/ST_Metal_Stainles01_1m", "galv": "Metal/ST_Metal_Galv_01", "betong": "Concrete/ST_Concrete_Clean_01",
    "papp": "Roof/ST_Roofing_Bitumen_01", "tra": "Wood/ST_WoodPlain_Rough_01", "trafarg": "Wood/ST_WoodPlain_Clean_01", "klinker": "Tiles/ST_Tiles_Granite_01",
    "puts": "Plaster/ST_Plaster_Clean_White_01"}.items()}
MATS = {   # namn: (textur, linjär färg som multipliceras, upprepning per UV-enhet = 2 m, metall)
    "Lada": ("metall", "0.03 0.03 0.033 1", 1, 0), "Svart": ("metall", "0.03 0.03 0.033 1", 1, 0), "Gron": ("metall", "0.02 0.10 0.045 1", 1, 0),
    "Vit": ("metall", "0.74 0.74 0.72 1", 1, 0), "Rod": ("metall", "0.55 0.014 0.016 1", 1, 0), "Bla": ("metall", "0.02 0.07 0.25 1", 1, 0),
    "PostGul": ("metall", "0.93 0.55 0.004 1", 1, 0), "PostBla": ("metall", "0.007 0.09 0.36 1", 1, 0),
    "Tra": ("tra", "0.30 0.275 0.245 1", 1, 0), "TraSvart": ("tra", "0.040 0.030 0.025 1", 1, 0), "TraRod": ("trafarg", "0.33 0.045 0.03 1", 1, 0), "Papp": ("papp", "0.13 0.13 0.135 1", 1, 0),
    "Metall": ("galv", "0.50 0.51 0.53 1", 2, 0), "Rostfri": ("rostfri", "0.42 0.43 0.44 1", 2, 0), "Mork": ("metall", "0.02 0.02 0.022 1", 1, 0),
    "Betong": ("betong", "0.52 0.51 0.49 1", 1, 0), "Golv": ("klinker", "0.75 0.72 0.68 1", 2, 0), "Panel": ("metall", "1.101 0.881 0.472 1", 1, 0),
    "Trim": ("metall", "0.78 0.78 0.76 1", 1, 0), "Kiosk": ("metall", "0.95 0.105 0.004 1", 1, 0),
    "Telefon": ("metall", "0.055 0.16 0.09 1", 1, 0), "Gronplat": ("metall", "0.27 0.38 0.30 1", 1, 0),
    "Massing": ("rostfri", "0.24 0.125 0.03 1", 2, 0), "Korv": ("puts", "0.50 0.09 0.035 1", 1, 0), "Brod": ("puts", "0.80 0.44 0.14 1", 1, 0),
    "Skivgra": ("metall", "0.17 0.18 0.20 1", 1, 0), "Pase": ("metall", "0.55 0.57 0.60 1", 1, 0), "Papper": ("puts", "0.60 0.60 0.57 1", 1, 0), "Kork": ("puts", "0.40 0.23 0.10 1", 1, 0), "Ketchup": ("metall", "0.55 0.02 0.01 1", 1, 0), "Gul": ("metall", "0.93 0.55 0.02 1", 1, 0),
}
SLOTS_ONLY = {"KakelGron"}            # finns bara som utbyte i prefabs


def materials(T=None):
    """T: egna texturers referenser efter importen; utan dem skrivs bara det som saknas."""
    full = {}

    def emat(n, text):
        rel = f"{A}/Data/SO_Smaobjekt_{n}.emat"
        if T is None and (MOD / rel).exists():
            text = (MOD / rel).read_text(encoding="utf-8")
        full[n] = write(rel, text, "EMATResourceClass")
    multi = lambda n, c, b, nm, k, me: (f'MatPBRMulti {{\n Color_1 {c}\n BCR_1 "{b}"\n NMO_1 "{nm}"\n UVTransform_1 MatUVTransform "{{{gid("uvt:" + n)}}}" {{\n'
                                        f"  TilingU {k}\n  TilingV {k}\n }}\n Metalness_1 {me}\n}}\n")
    for n, (t, c, k, me) in MATS.items():
        emat(n, multi(n, c, *TEX[t], k, me))
    t = T or {}
    for n, c, b in (("Kakel", "0.78 0.78 0.75 1", "KakelVit_BCR"), ("KakelBand", "0.78 0.78 0.75 1", "KakelBlom_BCR"), ("KakelGron", "0.05 0.17 0.09 1", "KakelVit_BCR")):
        emat(n, multi(n, c, t[b], t["Kakel_NMO"], 1, 0) if T else "MatPBRMulti {\n}\n")
    for n in ("TavlaSliten", "TavlaLand"):
        b = t.get(n + "_BCR")
        emat(n, "MatPBRBasic {\n Color 0.66 0.66 0.65 1\n MetalnessScale 0\n" + (f' BCRMap "{b}"\n' if b else "") + "}\n")
    g = t.get("Grafik_BCR")
    m = f' BCRMap "{g}"\n' if g else ""
    emat("Grafik", "MatPBRBasic {\n Color 0.7 0.7 0.7 1\n MetalnessScale 0\n" + m + "}\n")
    emat("GrafikLjus", "MatPBRBasic {\n MetalnessScale 0\n" + (f' Emissive 1 1 1 1\n EmissiveLV 1\n EmissiveMap "{g}"\n' if g else "") + m + "}\n")
    for n in ("InredA", "InredB", "InredC", "InredGrafik", "InredLjus"):                      # korvkioskens inredning, tools/kioskinrede (bakad färg: ingen Color, dampa.py rör dem inte)
        b, nm = t.get(n.replace("Ljus", "Grafik") + "_BCR"), t.get(n + "_NMO")
        ljus = f' Emissive 1 1 1 1\n EmissiveLV 1\n EmissiveMap "{b}"\n' if n == "InredLjus" else ""
        emat(n, "MatPBRBasic {\n" + ((("" if nm else " MetalnessScale 0\n") + ljus + f' BCRMap "{b}"\n' + (f' NMOMap "{nm}"\n' if nm else "")) if b else "") + "}\n")
    emat("Lampa", "MatPBRBasic {\n Color 0.95 0.95 0.9 1\n MetalnessScale 0\n Emissive 1 0.97 0.9 1\n EmissiveLV 3\n}\n")
    return full


if "pre" in ARG:
    f = materials()
    TMP.mkdir(parents=True, exist_ok=True)
    (TMP / "mats.json").write_text(json.dumps({"Glas": "PhoneBooth_E_01_Window_Glass_0FE796572AF4686D"}
                                                | {n: f"SO_Smaobjekt_{n}_{v[1:17]}" for n, v in f.items() if n not in SLOTS_ONLY}), encoding="utf-8")
    save()
    print("PRE OK", len(f), "material")
    sys.exit()

# ------------------------------------------------------------------ kontroller
INFO = json.loads((TMP / "smaobjekt.json").read_text())
MATT = json.loads((HERE / "matt.json").read_text(encoding="utf-8"))
bad = 0


def chk(ok, t):
    global bad
    bad += not ok
    print("  OK " if ok else "  FEL", t)


for n, v in INFO.items():
    chk(not any(v["coplanar"]), f"{n}: inga ytor i samma plan {v['coplanar']}")
F = .15
K = INFO["Korvkiosk"]["col"]
X0, X1, Z0, Z1 = -2.18, 3.5, -1.28, 1.28                       # rummet + plattan utanför dörren
STEP, RAD = .05, .45
obst = [c for c in K if c[1][1] > F + .06 and c[0][1] < F + 1.9]
# kassan och släckaren
for k, x, y, z, yaw in INFO["Korvkiosk"]["kids"]:
    if k == "slackare":
        b = MATT["FireExtinguisher_01"]["b"]
        obst.append([[x + b[0], y, z + b[2]], [x + b[3], y + b[4], z + b[5]]])
nx, nz = int(round((X1 - X0) / STEP)), int(round((Z1 - Z0) / STEP))
fri = lambda x, z, r: all(math.hypot(max(o[0][0] - x, 0, x - o[1][0]), max(o[0][2] - z, 0, z - o[1][2])) >= r - 1e-6 for o in obst)
occ = [[not fri(X0 + (i + .5) * STEP, Z0 + (k + .5) * STEP, RAD) for k in range(nz)] for i in range(nx)]
cell = lambda x, z: (int((x - X0) / STEP), int((z - Z0) / STEP))
st = cell(2.95, 0)
seen, dq = {st}, collections.deque([st])
while dq:
    c = dq.popleft()
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (c[0] + d[0], c[1] + d[1])
        if 0 <= n[0] < nx and 0 <= n[1] < nz and n not in seen and not occ[n[0]][n[1]]:
            seen.add(n)
            dq.append(n)
for t, x, z in (("dörren", 2.24, 0), ("luckan", .5, -.2), ("grillen", -1.2, -.2), ("stekbordet", -1.2, .2), ("läskkylen", 1.7, .2)):
    chk(cell(x, z) in seen, f"korvkiosk: gångväg 90 cm till {t}")
inne = [o for o in obst if o[0][0] < 2.17 and o[1][0] > 1.17 and o[0][2] < .57 and o[1][2] > -.57]
chk(not inne, f"korvkiosk: fritt 1 m innanför dörren {inne}")
ute = [o for o in obst if o[1][0] > 2.33 and o[0][0] < 3.4 and o[0][2] < 1.2 and o[1][2] > -.6]
chk(not ute, f"korvkiosk: dörrens slagyta ute fri {ute}")
T = INFO["Telefonkiosk"]["col"]
ute = [o for o in T if o[0][2] < -.60 and o[1][1] > .15 and o[0][1] < 2.1]
chk(not ute, f"telefonkiosk: dörrens slagyta ute fri {ute}")
hal = [o for o in T if o[0][0] < .46 and o[1][0] > -.46 and o[1][1] > .15 and o[0][1] < 2.12 and o[0][2] < .20]
chk(not hal, f"telefonkiosk: dörröppning och ståplats fria {hal}")
print("KONTROLL", "OK" if not bad else f"{bad} FEL")
if "dry" in ARG:
    save()
    sys.exit(bool(bad))


# ------------------------------------------------------------------ efter import
def refof(rel):
    return re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', (MOD / (rel + ".meta")).read_text(encoding="utf-8-sig")).group(1)


MF = materials({k: refof(f"{A}/Data/SO_Smaobjekt_{k}.edds") for k in ("Grafik_BCR", "TavlaSliten_BCR", "TavlaLand_BCR", "KakelVit_BCR", "KakelBlom_BCR", "Kakel_NMO",
                                                                   "InredA_BCR", "InredA_NMO", "InredB_BCR", "InredB_NMO", "InredC_BCR", "InredC_NMO", "InredGrafik_BCR")})
SLOT = {}                                                    # modell -> {vårt materialnamn: slotnamn}
for n in INFO:
    t = (MOD / f"{A}/SO_{n}.xob.meta").read_text(encoding="utf-8-sig")
    SLOT[n] = {}
    for s, a in re.findall(r'SourceMaterial "([^"]+)"\s+AssignedMaterial "([^"]*)"', t):
        k = re.match(r"SO_Smaobjekt_([A-Za-z]+)", s)
        if k:
            SLOT[n][k[1]] = s
            chk(a == MF[k[1]], f"{n}: {s} -> {a or 'inget'}") if a != MF[k[1]] else None
    vant = {re.match(r"SO_Smaobjekt_([A-Za-z]+)_", x)[1] for x in INFO[n]["mats"] if x.startswith("SO_")}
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


def child(cls, rf, key, pos, yaw=0):
    s = f'  {cls} : "{rf}" {{\n   ID "{gid("ent:" + key)}"\n'
    if loose(rf):
        s += f'   components {{\n    Hierarchy "{{{gid("hier:" + key)}}}" {{\n    }}\n   }}\n'
    s += f'   coords {" ".join(num(v) for v in pos)}\n'
    return s + (f"   angles 0 {yaw % 360:g} 0\n" if yaw % 360 else "") + "  }\n"


def mesh(guid, model, byt, lod="", ind="  "):
    s = f'  MeshObject "{{{guid}}}" {{\n   Object "{refof(f"{A}/SO_{model}.xob")}"\n'
    if byt:
        s += "   Materials {\n" + "".join(
            f'    MaterialAssignClass "{{{gid(f"byt:{model}:{a}:{b}")}}}" {{\n     SourceMaterial "{SLOT[model][a]}"\n     AssignedMaterial "{MF[b]}"\n    }}\n'
            for a, b in byt.items()) + "   }\n"
    return s + (f"   LODFactors {{\n    {lod}\n   }}\n" if lod else "") + "  }\n"


E = "EntityPrefabResourceClass"
PB2 = "Prefabs/Structures/Infrastructure/Nordic/Telefonkiosk"
PP, PB, PS = "Prefabs/Props/Nordic/Smaobjekt", "Prefabs/Structures/BuildingParts/Nordic/Kakelugnar", "Prefabs/Structures/Commercial/Nordic"
PTC = {"metall": "{66DAEB775AA8CA4C}Particles/Props/Dest_Prop_Metal_Medium.ptc", "tra": "{63D673751320F318}Particles/Props/Dest_Prop_Wood_Medium.ptc",
       "tralarge": "{3648A5EB119BD17C}Particles/Props/Dest_Prop_Wood_Large.ptc"}
for v in PTC.values():
    chk(R.get(v[18:]) == v[1:17], f"partikel {v}") if R.get(v[18:]) != v[1:17] else None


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


def stove(name, model, byt):
    return write(f"{PB}/{name}.et", f'GenericEntity : "{{533AC2E8A0F5272A}}Prefabs/Structures/BuildingParts/BuildingParts_Base.et" {{\n ID "5111E74D4E7A8DB6"\n components {{\n'
                 + mesh("5111E74D5E891458", model, byt, "20 5 1")
                 + '  RigidBody "{5111E74C06F5C1E1}" {\n   ResponseIndex "HugeDestructible"\n   ModelGeometry 1\n   Static 1\n  }\n  RplComponent "{58F896B4A67424D9}" {\n  }\n }\n}\n', E)


def building(name, model, byt, ct, ruin, kids, lod, extra="", mapp=None):
    t = (f'SCR_DestructibleBuildingEntity : "{{A43A100E3C377DB2}}Prefabs/Structures/Core/Building_Base.et" {{\n ID "F0DBA538AC2A0552"\n components {{\n'
         + mesh("506EDA9D46FC6C06", model, byt, lod)
         + '  RigidBody "{506EDA9CBE1B57FF}" {\n   ModelGeometry 1\n   Static 1\n  }\n'
         + f'  SCR_DestructibleBuildingComponent "{{{gid("dst:" + name)}}}" : "{ref(f"Prefabs/Structures/Core/Destruction/DestructibleBuildingComponent_{ct}.ct")}" {{\n'
         + f'   m_aEffects {{\n    SCR_TimedPrefab Prefab_Ruins_01 {{\n     m_bPersistent 1\n     m_sRuinsPrefab "{ruin}"\n    }}\n   }}\n  }}\n }}\n{extra}')
    return write(f"{mapp or PS}/{name}.et", t + " {\n" + "".join(kids) + " }\n}\n", E)


P = {}
for f in ("Svart", "Gron", "Vit", "Rod"):
    P["Brevlada_" + f] = prop(f"SO_Brevlada_01_{f}", "Brevlada", {"Lada": f} if f != "Svart" else None, "metall", 25, 150)
P["Rad3"] = prop("SO_Brevlada_Rad3", "Brevlada_Rad3", None, "tra", 60, 250)
P["Rad6"] = prop("SO_Brevlada_Rad6", "Brevlada_Rad6", None, "tra", 120, 350)
P["PostGul"] = prop("SO_Postlada_Gul", "Postlada_Gul", None, "metall", 60, 400)
P["PostBla"] = prop("SO_Postlada_Bla", "Postlada_Bla", None, "metall", 60, 400)
KAN = MATT["MilkCan_01"]["ref"]
H = .95 - MATT["MilkCan_01"]["b"][1]
kannor = [child("GenericEntity", KAN, f"kanna{i}", (x, H, z), y) for i, (x, z, y) in enumerate(((.55, .25, 20), (.10, .30, 75), (.42, -.18, 140)))]
for f, byt in (("", None), ("_Rod", {"Tra": "TraRod"})):
    P["Pall" + f] = prop(f"SO_Mjolkpall_01{f}", "Mjolkpall", byt, "tralarge", 250, 600)
    P["PallK" + f] = prop(f"SO_Mjolkpall_01{f}_Kannor", "Mjolkpall", byt, "tralarge", 250, 600,
                          [k.replace(gid(f"ent:kanna{i}"), gid(f"ent:kanna{f}{i}")) for i, k in enumerate(kannor)])
P["Anslag"] = prop("SO_Anslagstavla_01", "Anslagstavla", None, "tralarge", 150, 600)
P["Tatort"] = prop("SO_Anslagstavla_Tatort_01", "Anslagstavla_Tatort", None, "metall", 90, 600)
P["Sliten"] = prop("SO_Anslagstavla_Tatort_01_Sliten", "Anslagstavla_Sliten", None, "metall", 90, 600)
P["Land"] = prop("SO_Anslagstavla_Landsbygd_01", "Anslagstavla_Land", None, "tralarge", 220, 800)
P["RundVit"] = stove("SO_Kakelugn_Rund_Vit", "Kakelugn_Rund", None)
P["RundGron"] = stove("SO_Kakelugn_Rund_Gron", "Kakelugn_Rund", {"Kakel": "KakelGron", "KakelBand": "KakelGron"})
P["RakBlom"] = stove("SO_Kakelugn_Rak_Blommig", "Kakelugn_Rak", None)
P["RakVit"] = stove("SO_Kakelugn_Rak_Vit", "Kakelugn_Rak", {"KakelBand": "Kakel"})

glas = write(f"{PB2}/SO_Telefonkiosk_Glas.et", f'''GenericEntity : "{ref("Prefabs/Structures/Core/DestructibleGlass_Base.et")}" {{
 ID "51C4DA20FAD8904E"
 components {{
''' + mesh("51C4DA208DB0E200", "Telefonkiosk_Glas", None) + f'''  RigidBody "{{51C4DA2091875CD5}}" {{
   ResponseIndex "TinyDestructible"
  }}
  SCR_DestructionMultiPhaseComponent "{{51C4DA20F6C21A24}}" {{
   m_aDamagePhases {{
    SCR_DamagePhaseData "{{52B6E4A66D596523}}" {{
     m_PhaseModel "{refof(f"{A}/SO_Telefonkiosk_Glas_Trasig.xob")}"
    }}
   }}
  }}
 }}
}}
''', E)
# egen dörr: gångjärn till vänster sett utifrån, bladet åt +x, öppnas utåt mot -z (vanillas -90 vrider mot +z)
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


tdorr = egen_dorr(f"{PB2}/SO_Telefonkiosk_Dorr.et", "tdorr", "Telefonkiosk_Dorr", .86, child("GenericEntity", glas, "tdorr:glas", (.475, 1.39, .018), 180))
kdorr = egen_dorr(f"{PS}/SO_Korvkiosk_Dorr.et", "kdorr", "Korvkiosk_Dorr", .92)
BARN = {"klocka": ("GenericEntity", "ClockWall_01"), "forsta": ("GenericEntity", "FirstAidBox_01"), "lampa": ("GenericEntity", "LampFluorescent_01_exterior"),
        "slackare": ("GenericEntity", "FireExtinguisher_01")}


def barn(model, key):
    out = []
    for i, (k, x, y, z, yaw) in enumerate(INFO[model]["kids"]):
        c, rf = {"glas": ("GenericEntity", glas), "tdorr": ("GenericEntity", tdorr), "kdorr": ("GenericEntity", kdorr)}.get(k) or (BARN[k][0], MATT[BARN[k][1]]["ref"])
        out.append(child(c, rf, f"{key}:{i}:{k}", (x, y, z), yaw))
    return out


def ruinprefab(rel, model, key):
    return write(rel, f'StaticModelEntity : "{ref("Prefabs/Structures/Core/BuildingRuin_base.et")}" {{\n ID "{gid(key)}"\n components {{\n'
                 + mesh("5CAE9B8B9983D35F", model, None) + " }\n}\n", E)


truin = ruinprefab(f"{PB2}/Dst/SO_Telefonkiosk_01_Ruin.et", "Telefonkiosk_Ruin", "ent:truin")
P["Tele"] = building("SO_Telefonkiosk_01", "Telefonkiosk", None, "Metal_Tiny", truin, barn("Telefonkiosk", "tele"), "500 75 3", " IsBuilding 0\n", PB2)
ruin = ruinprefab(f"{PS}/Dst/SO_Korvkiosk_01_Ruin.et", "Korvkiosk_Ruin", "ent:ruin")
P["Korv"] = building("SO_Korvkiosk_01", "Korvkiosk", None, "Wood_Small", ruin, barn("Korvkiosk", "korv"), "500 75 3")
print("KONTROLL 2", "OK" if not bad else f"{bad} FEL")
print("prefabs", *P.values(), sep="\n  ")

# ------------------------------------------------------------------ testlager, bilder, speltest
sf = HERE / "tomt.json"
if sf.exists():
    S = json.loads(sf.read_text())
    HJ = {tuple(map(float, k.split())): v for k, v in S["hojd"].items()}

    def mark(x, z):
        """Markhöjd i mätrutnätet (bilinjärt, 3 m)."""
        x0, z0 = S["gx"] + math.floor((x - S["gx"]) / 3) * 3, S["gz"] + math.floor((z - S["gz"]) / 3) * 3
        u, v = (x - x0) / 3, (z - z0) / 3
        h = lambda a, b: HJ[(x0 + a * 3, z0 + b * 3)]
        return (h(0, 0) * (1 - u) + h(1, 0) * u) * (1 - v) + (h(0, 1) * (1 - u) + h(1, 1) * u) * v
    PL = [("Korv", 0, 0, 0), ("Tele", 6.5, -.5, 0), ("PostGul", 4.6, -1.2, 180), ("PostBla", 5.25, -1.2, 180),
          ("Brevlada_Svart", -10.5, -7, 180), ("Brevlada_Gron", -9.3, -7, 180), ("Brevlada_Vit", -8.1, -7, 180), ("Brevlada_Rod", -6.9, -7, 180),
          ("Rad3", -4.4, -7, 180), ("Rad6", -1.2, -7, 180), ("Anslag", 2.8, -7, 180), ("Tatort", 6.4, -7, 180), ("Sliten", 10.2, -7, 180), ("Land", 4.6, -11.5, 180), ("PallK", -8.5, 0, 180), ("Pall_Rod", -8.5, 4.5, 180),
          ("RundVit", 4.5, 5.5, 180), ("RundGron", 6.3, 5.5, 180), ("RakBlom", 8.2, 5.5, 180), ("RakVit", 10.2, 5.5, 180)]
    L = []
    for k, x, z, yaw in PL:
        hus = k == "Korv" or k.startswith("Tele")
        cls = "SCR_DestructibleBuildingEntity" if hus else "GenericEntity"
        gy = mark(S["x"] + x, S["z"] + z)
        L.append(f'{cls} SO_SMA_{k.upper()} : "{P[k]}" {{\n coords {num(S["x"] + x)} {0 if hus else num(gy)} {num(S["z"] + z)}\n'
                 + (f" angles 0 {yaw} 0\n" if yaw else "") + "}\n")
    put(MOD / "Worlds/SO_Test_GM_Layers/smaobjekt.layer", riktning.lager("".join(L)))
    SH = {"korv_sv": ((-6, 2.2, -7.5), (.2, 1.6, 0)), "korv_fram": ((-.4, 1.75, -4.6), (-.4, 1.75, 0)), "korv_no": ((7, 3.2, 6), (0, 1.4, 0)),
          "korv_inne": ((1.75, 1.8, .1), (-1.6, 1.15, -.1)), "korv_inne2": ((-1.7, 1.8, 0), (2.1, 1.15, .1)), "telefon": ((8.2, 1.7, -4.2), (6.45, 1.3, -.5)), "telefon_bak": ((4.6, 1.7, 2.4), (6.5, 1.3, -.5)),
          "telefon_nara": ((6.5, 1.7, -2.2), (6.5, 1.4, .2)), "postlador": ((4.5, 1.4, -3.4), (4.95, 1.0, -1.2)), "brevlador": ((-8.9, 1.6, -10.4), (-8.6, .9, -7)),
          "brevlada_nara": ((-10.2, 1.4, -8.3), (-10.5, 1.05, -7)), "rad": ((-2.2, 1.6, -10.4), (-2.6, 1.0, -7)), "mjolkpall": ((-11.6, 1.8, -3.4), (-8.6, .7, 0)),
          "anslagstavla": ((3.9, 1.6, -10.0), (2.8, 1.25, -7)), "tatort": ((6.4, 1.6, -10.4), (6.4, 1.4, -7)), "sliten": ((10.2, 1.6, -10.4), (10.2, 1.4, -7)), "sliten_nara": ((9.4, 1.6, -8.7), (10.0, 1.5, -7)), "land": ((4.6, 1.6, -15.9), (4.6, 1.3, -11.5)), "land_nara": ((5.6, 1.6, -13.4), (4.9, 1.4, -11.5)), "land_bak": ((7.4, 1.8, -8.6), (4.6, 1.2, -11.5)), "tatort_bak": ((8.6, 1.7, -4.4), (6.4, 1.3, -7)), "anslag_bak": ((1.0, 1.7, -4.4), (2.8, 1.2, -7)), "kakelugnar": ((7.3, 1.7, .9), (7.3, 1.15, 5)), "kakelugn_rund": ((3.6, 1.6, 3.2), (4.5, 1.2, 5.2)), "kakelugn_rak": ((8.6, 1.6, 3.0), (8.2, 1.2, 5.2)),
          "avstand_60": ((18, 28, 55), (0, 1, 0)), "avstand_150": ((45, 65, 140), (0, 1, 0)), "ovanifran": ((0, 24, -14), (0, 0, 0))}
    out, play = [], []
    if "TAGNING" in os.environ:                                         # bara vissa bilder, i den ordningen
        SH = {k: SH[k] for k in os.environ["TAGNING"].split(",")}
    for k, (a, b) in SH.items():
        d = [b[i] - a[i] for i in range(3)]
        n = math.sqrt(sum(v * v for v in d))
        d = " ".join(f"{v / n:.3f}" for v in d)
        out.append(f"{k}|{S['x'] + a[0]:.2f} {S['y'] + a[1]:.2f} {S['z'] + a[2]:.2f}|{d}")
        if k in ("korv_sv", "korv_fram", "korv_no", "korv_inne", "korv_inne2", "telefon", "telefon_bak", "telefon_nara", "kakelugnar", "brevlador", "anslagstavla", "tatort", "sliten", "land", "avstand_60", "avstand_150"):
            play.append(f"C {k} {a[0]} {a[1]} {a[2]} {d}")
    (TMP / "shots.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    # gångprov: kula r 0.30, 1 m över golvet, relativt korvkiosken; telefonkiosken ligger på (6.5, -0.5) med golv 0.10
    W = [("platta-dorr", (3.2, 1.15, 0), (1.6, 1.15, 0)), ("gangen", (1.6, 1.15, 0), (-1.8, 1.15, 0)), ("dorrblad-ute", (3.1, 1.15, 0), (2.5, 1.15, 0)),
         ("telefonkiosk-in", (6.5, 1.15, -2.2), (6.5, 1.15, -.55))]
    play += [f"W {n} {' '.join(map(str, a))} {' '.join(map(str, b))}" for n, a, b in W] + ["B"]
    (TMP / "smatest.txt").write_text("\n".join(play) + "\n", encoding="utf-8")
    print("lager + bildlista + speltest", {k: S[k] for k in "xyz"})
save()
