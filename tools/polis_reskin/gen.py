r"""Svensk polisstation genom omklädning av spelets egen (Villa_E_2I01_Police), för arrestens skull (ägaren 2026-12-26).

    python tools\polis_reskin\gen.py --torr      skriver i .tmp\polis_reskin\mod och kör kontrollerna
    python tools\polis_reskin\gen.py             skriver i mod\ (kräver eget lås, könamn nordic-polisreskin)
    python tools\polis_reskin\gen.py --prefab    samma, efter importen: även skyltarnas prefabar

Huset ärver spelets prefab. Stomme, planlösning, dörrar, galler, celldörr och cellens möbler är orörda. Bytt: material (ärvda, nya färger),
fjärrmodellens ton, ruinens material, skylten på pelaren och en del av möblerna. De fyra egna polishusen rörs inte."""
import json, math, re, secrets, shutil, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; MOD = ROOT / "mod/SkandinaviskaObjekt"; TMP = ROOT / ".tmp/polis_reskin"
TORR = "--torr" in sys.argv; UT = TMP / "mod" if TORR else MOD; PREFAB = TORR or "--prefab" in sys.argv; SLOT = "nordic-polisreskin"
sys.path[:0] = [str(ROOT / "tools/objektlista"), str(ROOT / "tools/butik")]
import gen_objektlista as V  # noqa: E402
import hier  # noqa: E402
if not TORR:
    l = Path(r"Q:\Claude\wb\wb.lock"); t = l.read_text(encoding="utf-8", errors="replace") if l.exists() else ""
    if not t.startswith(SLOT + "|"):
        sys.exit("skriver bara i mod\\ med eget lås: " + (t[:80] or "inget lås"))
GF = HERE / "guids.json"; guids = json.loads(GF.read_text()) if GF.exists() else {}
gid = lambda k: guids.setdefault(k, secrets.token_hex(8).upper())
van = lambda r: V.data(r).decode("utf-8").replace("\r", "")
NAMN, HUS = "SO_Polishus_SE_Villa", "Prefabs/Structures/Services/Nordic"
A, S = "Assets/Structures/Services/Nordic/PolisVilla/Data", "Assets/Structures/Services/Nordic/Statligt"
VA = "Assets/Structures/Houses/Villa/Villa_E_2I01"; VP = "Prefabs/Structures/Houses/Villa/Villa_E_2I01"


def put(p, t):
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or p.read_text(encoding="utf-8") != t:
        p.write_text(t, encoding="utf-8", newline="\n")


def write(rel, text, cls):
    """.meta skrivs bara om den saknas: ett GUID byts aldrig."""
    import sys as _s; _s.path.append(str(Path(__file__).resolve().parents[1] / "vaggsaker")); import ratta  # noqa: E401,E702
    text = ratta.satt(rel, text)                             # rättade lägen för tavlor och klotter
    put(UT / rel, text); m = UT / (rel + ".meta")
    if not m.exists():
        put(m, "\n".join(["MetaFileClass {", f' Name "{{{gid("res:" + rel)}}}{rel}"', " Configurations {"] + [s for i, p in enumerate(["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]) for s in (f"  {cls} {p}{'' if i == 0 else ' : PC'} {{", "  }")] + [" }", "}", ""]))
    return re.search(r'Name "([^"]+)"', m.read_text(encoding="utf-8"))[1]


def egen(rel):
    """Referens till en fil som redan finns i modden."""
    return re.search(r'Name "([^"]+)"', (MOD / (rel + ".meta")).read_text(encoding="utf-8-sig"))[1]


# ---------------------------------------------------------------- material: ärver spelets, bara färg, enstaka textur och mindre smuts
SD = "Assets/_SharedData/"
PUTS = {"Color_1": ".71 .54 .285 1", "Color_2": ".71 .54 .285 1", "Color_3": ".787 .6 .315 1", "Color_4": ".787 .6 .315 1", "MudColor": ".6 .47 .28 1", "MudOpacity": ".45", "DirtOpacity": ".35"}
VITT = {"BCR_1": f'"{{6390F3AA091C74E1}}{SD}Metal/ST_MetalPaint_Mate_1m_BCR.edds"', "Color_1": ".5 .49 .45 1"}                 # vindskivor, rännor och stuprör
TAK = {"Color_2": ".75 .42 .33 1", "Color_3": ".235 .09 .062 1"}
STAL = {"Color_2": ".33 .4 .48 1"}                                                                                                   # trappräcket
VAGG = {"Color_1": ".83 .82 .77 1", "Color_2": ".73 .72 .61 1"}
R = {"BCR_2": f'"{{DCA6AE7323E0A4C6}}{SD}Plaster/ST_Plaster_Clean_White_02_BCR.edds"', "BCR_3": f'"{{9C568F5695FC2681}}{SD}Plaster/ST_Plaster_Clean_White_01_BCR.edds"', "Color_3": ".8 .74 .62 1"}   # ruinens blommiga tapet blir puts
M = {  # namn: (klass, förälder, ändringar)
    "Ext_Walls": ("Multi", "{E0468436A2D54C4D}" + VA + "/Data/Villa_E_2I01_Ext_Walls.emat", PUTS),
    "Ext": ("Multi", "{AE6E07E0BD30759B}" + VA + "/Data/Villa_E_2I01_Ext.emat", {"Color_3": ".66 .62 .53 1", "DirtOpacity": ".4"}),
    "Ext_Details": ("Multi", "{47340F500B6E8B4C}" + VA + "/Data/Villa_E_2I01_Ext_Details.emat", VITT | TAK | {"MudOpacity": ".25", "DirtOpacity": ".35"}),
    "Ext_mlod": ("Basic", "{21CB0B2C18CD479D}" + VA + "/Data/Villa_E_2I01_Ext_mlod.emat", {"Color": "1 .85 .5 1"}),
    "INT": ("Multi", "{EF56F8F783B18CBB}" + VA + "/Data/Villa_E_2I01_Int_Police.emat", VAGG),
    "INT_Details": ("Multi", "{9014C0A698989178}" + VA + "/Data/Villa_E_2I01_Int_Details_Police.emat", STAL | {"Color_3": ".88 .97 1 1", "DirtOpacity": ".25"}),
    "Ext_Walls_Ruin": ("Multi", "{900F5301EBC5CD42}" + VA + "/Dst/Data/Villa_E_2I01_Ext_Walls_Ruin.emat", {k: v for k, v in PUTS.items() if k in ("Color_1", "Color_3", "Color_4", "MudColor")}),
    "INT_Ruin": ("Multi", "{A73B3C7BAC8F4693}" + VA + "/Dst/Data/Villa_E_2I01_Int_Ruin.emat", VAGG | R),
    "INT_Details_Ruin": ("Multi", "{129A08CF95A08B9B}" + VA + "/Dst/Data/Villa_E_2I01_Int_Details_Ruin.emat", STAL | {"Color_3": ".88 .97 1 1"}),
    "Ruin_mlod": ("Basic", "{95823CCB0512B173}" + VA + "/Dst/Data/Villa_E_2I01_Ruin_MLOD.emat", {"Color": "1 .85 .5 1"}),
}
REF = {}
for n, (k, far, p) in M.items():
    vt = V.data(far.split("}")[1]); assert vt and vt.decode().startswith(f"MatPBR{k}"), far
    REF[n] = write(f"{A}/SO_PolisVilla_{n}.emat", f'MatPBR{k} : "{far}" {{\n' + "".join(f" {a} {b}\n" for a, b in p.items()) + "}\n", "EMATResourceClass")


def assigns(par, key, fast={}):
    return "   Materials {\n" + "".join(f'    MaterialAssignClass "{{{fast.get(s) or gid(key + s)}}}" {{\n     SourceMaterial "Villa_E_2I01_{s}"\n     AssignedMaterial "{REF[d]}"\n    }}\n' for s, d in par) + "   }\n"


EP = "EntityPrefabResourceClass"
ruin = write(f"{HUS}/Dst/{NAMN}_Ruin.et", f'StaticModelEntity : "{{5AB1675A279FB6F4}}{VP}/Dst/Villa_E_2I01_Ruin.et" {{\n ID "5CAE9B8BF56E4173"\n components {{\n  MeshObject "{{5CAE9B8B9983D35F}}" {{\n'
             + assigns([("Ext_Walls", "Ext_Walls_Ruin"), ("Ext", "Ext"), ("Ext_Details", "Ext_Details"), ("Int", "INT_Ruin"), ("Int_Details", "INT_Details_Ruin"), ("Ruin_MLOD", "Ruin_mlod")], "ruin:") + "  }\n }\n}\n", EP)

# ---------------------------------------------------------------- skyltarna (egna modeller, bilden ur den svenska polisatlasen)
SKYLT = ("SO_Polis_Vaggskylt_SE", "SO_Polis_Flaggskylt_SE")
if not TORR and not PREFAB:                                          # före importen: modell och materialkopplingar
    sys.path.insert(0, str(ROOT.parent / "workbench-api-baseline/tools")); from import_asset import fbx_materials, stub_xob_meta  # noqa: E402
    for n in SKYLT:
        f = MOD / S / f"{n}.fbx"; k = TMP / f"in/{n}.fbx"
        if not f.exists() or f.read_bytes() != k.read_bytes():
            shutil.copyfile(k, f)
        stub_xob_meta(MOD, f); me = f.with_suffix(".xob.meta"); t = me.read_text(encoding="utf-8"); rader = ""
        for m in fbx_materials(f):
            if m.startswith("SO_") and f'SourceMaterial "{m}"' not in t:
                rader += f'    MaterialAssignClass "{{{gid("ma:" + n + m)}}}" {{\n     SourceMaterial "{m}"\n     AssignedMaterial "{egen(S + "/Data/" + m + ".emat")}"\n    }}\n'
        if rader:
            assert t.count("  FBXResourceClass PC {\n") == 1
            put(me, t.replace("   MaterialAssigns {\n", "   MaterialAssigns {\n" + rader, 1) if "   MaterialAssigns {\n" in t else t.replace("  FBXResourceClass PC {\n", "  FBXResourceClass PC {\n   MaterialAssigns {\n" + rader + "   }\n", 1))
    put(GF, json.dumps(guids, indent=1, sort_keys=True)); print("material, ruin och skyltmodeller klara för import"); raise SystemExit
D = {}
for n in SKYLT:
    x = "{0000000000000000}" + f"{S}/{n}.xob" if TORR and not (MOD / S / f"{n}.xob.meta").exists() else egen(f"{S}/{n}.xob")
    D[n] = write(f"{HUS}/Inredning/{n}.et", f'GenericEntity : "{{4CC2C69DE1AEF103}}Prefabs/Props/Core/DestructibleMultiPhase_Props_Base.et" {{\n ID "{gid("root:" + n)}"\n components {{\n  MeshObject "{{5872F0EB7FA40561}}" {{\n   Object "{x}"\n  }}\n  RigidBody "{{5872F0EB7DFB5A9D}}" {{\n   ModelGeometry 1\n   Static 1\n  }}\n }}\n}}\n', EP)

# ---------------------------------------------------------------- möblerna: spelets möblering med några saker bytta, cellen orörd
I, DEK = HUS + "/Inredning/SO_Polis_", "Prefabs/Props/Decorations/"
DATOR = next(m for m in json.loads((ROOT / "tools/sexhus/matt.json").read_text(encoding="utf-8")).items() if m[0] == "Computer_E_01_on")[1]["ref"]
TEL = "PhoneTable_01_grey"
BORT = {"B200EF": "askkopp", "B20CF7": "askkopp", "27D214": "askkopp", "B209ED": "skrivmaskin", "B208AB": "skrivmaskin", "B208BD": "skrivmaskin", "B208D7": "skrivmaskin", "B20907": "skrivmaskin", "B201C3": "tom karta", "B20612": "tom karta", "B206FC": "tom karta",
        "B205FF": "tom anslagstavla", "B20500": "tavla", "B20515": "tavla", "B20949": "plåtskåp", "B2095D": "plåtskåp"}
NYTT = [("dator_reception", DATOR, (1.81, .91, -1.64), 0), ("dator_kontor", DATOR, (5.15, .91, -2.29), 180), ("dator_uppe_1", DATOR, (5.11, 4.71, -2.46), 180), ("dator_uppe_2", DATOR, (5.11, 4.71, -.71), 180), ("dator_chef", DATOR, (4.50, 4.71, 5.28), 90),
        ("whiteboard", egen(I + "Whiteboard_SE.et"), (2.25, 1.25, -3.67), 0), ("anslag_kontor", egen(I + "Anslagstavla_SE.et"), (4.87, 1.15, 3.26), 180), ("anslag_uppe", egen(I + "Anslagstavla_SE.et"), (2.86, 4.95, 6.46), 180),
        ("affisch_tips", egen(DEK + "Rekvisita/SO_Affisch_Tips.et"), (5.845, 5.5, .17), -90), ("affisch_balte", egen(DEK + "Rekvisita/SO_Affisch_Balte.et"), (.845, 1.75, -2.1), -90), ("affisch_inbrott", egen(DEK + "Rekvisita/SO_Affisch_Inbrott.et"), (.845, 1.75, -1.2), -90),
        ("tavla_kok", egen(DEK + "Tavlor/SO_Tavla_Big_BonadBortaBra.et"), (1.05, 1.91, 4.56), 90), ("tavla_chef", egen(DEK + "Tavlor/SO_Tavla_Big_Stadshuset.et"), (1.16, 6.12, 4.91), 90), ("vapenskap", egen(I + "Vapenskap.et"), (-6.84, 3.8, -1.2), 90)]
src = van(f"{VP}/Furniture/Villa_E_2I01_furniture_02.et"); antal0 = len(re.findall(r'^ {3,4}ID "', src, re.M)); borta = []


def ut_med(m):
    i = re.search(r'ID "(\w+)"', m[0])[1][-6:]
    if i not in BORT:
        return m[0]
    borta.append(i); return ""


t = re.sub(r"^   \{\n(?:    .*\n)+?   \}\n", ut_med, src, flags=re.M)                                      # instanser i grupper
t = re.sub(r'^  \w+ : "[^"]+" \{\n(?:   .*\n)+?  \}\n', ut_med, t, flags=re.M)                          # ensamma saker
t = re.sub(r'^  \$grp \w+ : "[^"]+" \{\n  \}\n', "", t, flags=re.M)
assert sorted(borta) == sorted(BORT), set(BORT) ^ set(borta)
f3 = lambda v: " ".join(f"{x:.3f}".rstrip("0").rstrip(".") for x in v)


def barn(ref, key, pos, yaw):
    los = hier.loose(ref) if (MOD / ref.split("}")[1]).exists() or "/SO_" not in ref else True              # samma svar som för husets övriga SO_Polis_-saker
    h = f'   components {{\n    Hierarchy "{{{gid("hier:" + key)}}}" {{\n    }}\n   }}\n' if los else ""
    return f'  GenericEntity : "{ref}" {{\n   ID "{gid("ent:" + key)}"\n{h}   coords {f3(pos)}\n' + (f"   angles 0 {yaw:g} 0\n" if yaw else "") + "  }\n"


i = t.rstrip().rfind("\n }\n}"); assert i > 0
t = t[:i + 1] + "".join(barn(r, "furn:" + k, p, y) for k, r, p, y in NYTT) + t[i + 1:]
if not re.search(r"^  Hierarchy", hier.chain(f"{VP}/Furniture/Villa_E_2I01_furniture_02.et"), re.M):
    t = re.sub(r'^( ID "[0-9A-F]+"\n)', lambda m: m[1] + f' components {{\n  Hierarchy "{{{gid("hier:furnroot")}}}" {{\n  }}\n }}\n', t, count=1, flags=re.M)
furn = write(f"{HUS}/Furniture/{NAMN}_furniture_01.et", t, EP)

# ---------------------------------------------------------------- huset
kids = "".join(barn(r, "hus:" + k, p, y) for k, r, p, y in (
    ("skylt", D[SKYLT[0]], (-1.0, 3.95, 6.895), 0), ("stolpe", egen(I + "Skyltstolpe_SE.et"), (3.0, 0, 8.6), 0), ("flagga", egen("Prefabs/Props/Nordic/Utemiljo/SO_Flaggstang_Flagga.et"), (-7.6, 0, 9.4), 90)))
# låset på celldörren (tools\celler): spelets dörr i spelets prefab får samma lås som de egna polishusen. Här ligger cellen på karmens -Z-sida:
# karmen står på x -2,05 och dess +Z pekar mot x -1,05, alltså hallen (uppmätt i spelläget av celltestet 2026-12-26), och cellen är x < -2,05.
LAS = TORR or any("class SO_CellLockComponent " in f.read_text(encoding="utf-8-sig") for f in (MOD / "Scripts").rglob("*.c"))
if LAS:
    sys.path.insert(0, str(ROOT / "tools/celler")); import las  # noqa: E402
    kids += '  GenericEntity {\n   ID "5572C8BE5DA39A3D"\n   {\n' + las.blad(gid, minus_z=True, indrag=4) + "   }\n  }\n"
print("lås på celldörren:", LAS)
hus = write(f"{HUS}/{NAMN}.et", f'''SCR_DestructibleBuildingEntity : "{{29CABA57BEA2A188}}{VP}/Villa_E_2I01_Police_Base.et" {{
 ID "F0DBA538AC2A0552"
 components {{
  BaseSlotComponent "{{525488655F35AB59}}" {{
   EntityPrefab "{D[SKYLT[1]]}"
  }}
  MeshObject "{{506EDA9D46FC6C06}}" {{
{assigns([("Int", "INT"), ("Int_Details", "INT_Details"), ("Ext_Walls", "Ext_Walls"), ("Ext", "Ext"), ("Ext_Details", "Ext_Details"), ("Ext_mlod", "Ext_mlod")], "hus:", {"Int": "511069976E36E6B6", "Int_Details": "511069976E36E6A5"})}  }}
  SCR_DestructibleBuildingComponent "{{5DA867F4FAB3ABC4}}" {{
   m_aEffects {{
    SCR_TimedPrefab Prefab_Ruins_01 {{
     m_bPersistent 1
     m_sRuinsPrefab "{ruin}"
    }}
   }}
  }}
 }}
 {{
  GenericEntity {{
   ID "55747253E98008E1"
   {{
    GenericEntity {{
     ID "568ABA4FA880CC91"
     components {{
      DoorComponent "{{221C667A9F7D4B69}}" {{
       AngleRange 90
      }}
     }}
    }}
   }}
  }}
  GenericEntity {{
   ID "5572C8BE9D48873A"
   {{
    GenericEntity {{
     ID "568ABA4E08EDA116"
     components {{
      DoorComponent "{{221C667A9F7D4B69}}" {{
       AngleRange -90
      }}
     }}
    }}
   }}
  }}
  GenericEntity : "{furn}" {{
   ID "{gid("ent:mobler")}"
   coords 0 0 0
  }}
{kids} }}
}}
''', EP)
put(GF, json.dumps(guids, indent=1, sort_keys=True)); (TMP / "prefabs.json").write_text(json.dumps(dict(hus=hus, ruin=ruin, skyltar=D)), encoding="utf-8")

# ---------------------------------------------------------------- kontroller
fel = []
for f in list((UT / A).glob("*.emat")) + [UT / f"{HUS}/{NAMN}.et", UT / f"{HUS}/Dst/{NAMN}_Ruin.et", UT / f"{HUS}/Furniture/{NAMN}_furniture_01.et"]:
    x = f.read_text(encoding="utf-8")
    if x.count("{") != x.count("}"):
        fel.append(f"klamrar i {f.name}")
    ids = re.findall(r'^\s*ID "(\w+)"', x, re.M)
    if len(ids) != len(set(ids)):
        fel.append(f"dubbla ID i {f.name}")
    for g, r in re.findall(r'"\{(\w{16})\}([^"]+)"', x):                                                    # varje fil som pekas ut ska finnas, med rätt GUID för egna
        e = next((p for p in (UT / (r + ".meta"), MOD / (r + ".meta")) if p.exists()), None)
        if e and g not in e.read_text(encoding="utf-8-sig") or not e and not V.data(r):
            fel.append(f"{f.name} pekar på {g} {r}")
antal1 = len(re.findall(r'^ {3,4}ID "', t, re.M))
if antal1 != antal0 - len(BORT) + len(NYTT):
    fel.append(f"möbler {antal0} -> {antal1}")
BB = {}


def bnd(ref):
    r = ref.split("}")[1]
    if r not in BB:
        kedja = hier.chain(r); o = re.search(r'^   Object "\{\w+\}([^"]+\.xob)"', kedja, re.M)
        b = None
        if o:
            own = MOD / o[1]; mj = json.loads((ROOT / "tools/sexhus/modell.json").read_text(encoding="utf-8"))["props"]; b = mj.get(Path(o[1]).stem) if own.exists() and Path(o[1]).stem in mj else V.bounds(o[1])
        BB[r] = b or ([-.297, -.421, 0, .297, .421, .002] if "Affisch" in r else None)
    return BB[r]


def lada(ref, p, yaw):
    b = bnd(ref)
    if not b:
        return None
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = [(x * c + z * s, -x * s + z * c) for x in (b[0], b[3]) for z in (b[2], b[5])]
    return [p[0] + min(a[0] for a in q), p[1] + b[1], p[2] + min(a[1] for a in q), p[0] + max(a[0] for a in q), p[1] + b[4], p[2] + max(a[1] for a in q)]


def rygg(iid, b):
    x, y, z, yaw = STOL[iid]; c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = [(x + a * c + d * s, z - a * s + d * c) for a in (-.24, .24) for d in (-.31, -.19)]
    return [min(v[0] for v in q), b[1], min(v[1] for v in q), max(v[0] for v in q), b[4], max(v[1] for v in q)]


alla, STOL = [], {}
for m in re.finditer(r'^  (?:\$grp )?\w+ : "([^"]+)" \{\n(.*?)^  \}', t, re.S | re.M):
    for iid, b in re.findall(r'ID "(\w+)"(.*?)(?=\bID "|\Z)', m[2], re.S):
        c = re.search(r"coords (\S+) (\S+) (\S+)", b); a = re.search(r"angles (\S+) (\S+) (\S+)", b)
        if c and "/Chair_0" in m[1]:
            STOL[iid] = (*map(float, c.groups()), float(a[2]) if a else 0)
        alla.append((iid, m[1], lada(m[1], [float(v) for v in c.groups()] if c else [0, 0, 0], float(a[2]) if a else 0)))
nya = {gid("ent:furn:" + k): k for k, *_ in NYTT}; utan = sorted({r.split("/")[-1] for _, r, b in alla if not b})
for i1, r1, b1 in alla:
    if i1 not in nya or not b1:
        if i1 in nya:
            fel.append(f"inga mått för {nya[i1]}")
        continue
    print(f"  {nya[i1]:16}", " ".join(f"{v:6.2f}" for v in b1))
    for i2, r2, b2 in alla:
        if b2 and "/Chair_0" in r2:                                  # inskjuten stol: bara de bakre 12 cm (ryggstödet) når över bordsskivan
            b2 = rygg(i2, b2)
        if i2 != i1 and b2 and all(min(b1[k + 3], b2[k + 3]) - max(b1[k], b2[k]) > .012 for k in range(3)):
            fel.append(f"{nya[i1]} krockar med {r2.split('/')[-1]} {[round(v, 2) for v in b2]}")
kvar = [r for i_, r, b in alla if b and -6.9 < (b[0] + b[3]) / 2 < -2.1 and -3.7 < (b[2] + b[5]) / 2 < -.5 and b[1] < 2.6 and b[4] < 3.2]
print("cellen:", ", ".join(r.split("/")[-1][:-3] for r in kvar)); print("utan mått:", utan)
print(len(REF), "material,", antal0, "->", antal1, "möbler,", len(fel), "fel"); [print("  FEL", x) for x in fel]; raise SystemExit(bool(fel))
