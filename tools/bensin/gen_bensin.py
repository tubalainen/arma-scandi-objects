r"""Bensinstation MACKAPÄR: material, prefabs, möblering, kontroller, testlager och bildlista.

    python tools\bensin\gen_bensin.py pre     före Blender/import: .emat + .meta (egna GUID:er) och mats.json
    python tools\bensin\gen_bensin.py         efter import: textur-GUID i .emat, prefabs, kontroller, lager, bilder
"""
from __future__ import annotations
import collections, json, math, os, re, secrets, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MOD = Path(os.environ.get("SO_MOD", ROOT / "mod" / "SkandinaviskaObjekt"))      # SO_MOD: torrkörning mot en kopia
TMP = ROOT / ".tmp" / "bensin"
GF = HERE / "guids.json"
G = json.loads(GF.read_text()) if GF.exists() else {}
LOCK = ROOT.parent / "wb" / "wb.lock"
if "dry" not in sys.argv[1:] and "SO_MOD" not in os.environ and LOCK.exists() and not LOCK.read_text(encoding="utf-8-sig").startswith("nordic-bensin|"):
    sys.exit("STOPP: en annan tråd har Workbench öppet (" + LOCK.read_text(encoding="utf-8-sig").strip() + "). Skriv inte i mod\\ nu.")
A = "Assets/Structures/Commercial/Nordic/Bensin"
P = "Prefabs/Structures/Commercial/Nordic"
PLAT = ["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]


def gid(k):
    return G.setdefault(k, secrets.token_hex(8).upper())


sys.path.append(str(Path(__file__).resolve().parent.parent / "riktning"))
import riktning  # noqa: E402


def write(rel, text, cls):
    text = riktning.prefab(rel, text)                       # framsidan mot +Z (pilen)
    (MOD / rel).parent.mkdir(parents=True, exist_ok=True)
    (MOD / rel).write_text(text, encoding="utf-8", newline="\n")
    m = ["MetaFileClass {", f' Name "{{{gid(rel)}}}{rel}"', " Configurations {"]
    for i, p in enumerate(PLAT):
        m += [f"  {cls} {p}{'' if i == 0 else ' : PC'} {{", "  }"]
    (MOD / (rel + ".meta")).write_text("\n".join(m + [" }", "}", ""]), encoding="utf-8", newline="\n")
    return f"{{{gid(rel)}}}{rel}"


SD = "Assets/_SharedData/"
TEX = {
    "puts": ("{9C568F5695FC2681}" + SD + "Plaster/ST_Plaster_Clean_White_01_BCR.edds", "{A48E34C44C8B741F}" + SD + "Plaster/ST_Plaster_Clean_White_01_NMO.edds"),
    "betong": ("{029A84113517FD09}" + SD + "Concrete/ST_Concrete_Clean_01_BCR.edds", "{3A423F83EC60AF97}" + SD + "Concrete/ST_Concrete_Clean_01_NMO.edds"),
    "granit": ("{A83CB1EA60A20F84}" + SD + "Tiles/ST_Tiles_Granite_01_BCR.edds", "{90E40A78B9D55D1A}" + SD + "Tiles/ST_Tiles_Granite_01_NMO.edds"),
    "metall": ("{6390F3AA091C74E1}" + SD + "Metal/ST_MetalPaint_Mate_1m_BCR.edds", "{E33A5A9E39D9E660}" + SD + "Metal/ST_MetalPaint_Mate_1m_NMO.edds"),
}
for n, bcr in (("asfalt", "{93550F53CF86DDA6}" + SD + "Asphalt/ST_Asphalt_01"), ("papp", "{208181C817FCF0F2}" + SD + "Roof/ST_Roofing_Bitumen_01")):
    TEX[n] = (bcr + "_BCR.edds", None)
# egna ytor inomhus (make_inne.py): brutna kulörer och lätt slitage. Utan import än: ingen textur i materialet.
def _egen(n):
    f = MOD / f"{A}/Data/SO_Bensin_{n}.edds.meta"
    return re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', f.read_text(encoding="utf-8-sig")).group(1) if f.exists() else None


TEX["innevagg"], TEX["innertak"], TEX["bok"] = (_egen("InneVagg_BCR"), _egen("InneVagg_NMO")), (_egen("Innertak_BCR"), None), (_egen("Bok_BCR"), None)
TEX["tegel"], TEX["undertak"] = (_egen("Tegel_BCR"), _egen("Tegel_NMO")), (_egen("Undertak_BCR"), _egen("Undertak_NMO"))
TEX["laminat"] = (_egen("Laminat_BCR"), None)
TEX["sliten"] = ("{5A0C8E11C4D17001}Assets/Structures/Commercial/Nordic/Slitage/Data/SO_Slitage_Allman_BCR.edds", None)
NMO = HERE / "nmo.json"
if NMO.exists():
    for n, v in json.loads(NMO.read_text()).items():
        TEX[n] = (TEX[n][0], v)
MATS = {   # namn: (textur, färg, upprepning per UV-enhet = 2 m)
    "Panel": ("metall", "0.93 0.93 0.90 1", 1), "Trim": ("metall", "0.80 0.81 0.80 1", 1), "Vagg": ("innevagg", "1 1 1 1", .5),
    "Betong": ("betong", "0.75 0.74 0.72 1", 1), "Golv": ("granit", "0.90 0.89 0.86 1", 1), "Tak": ("papp", "0.16 0.16 0.17 1", 1),
    "Teal": ("sliten", "0.014 0.112 0.135 1", .5), "Gul": ("sliten", "0.86 0.43 0.012 1", 1), "Vit": ("metall", "0.95 0.95 0.94 1", 1),
    "Mork": ("metall", "0.035 0.037 0.04 1", 1), "Metall": ("metall", "0.42 0.44 0.46 1", 1), "Asfalt": ("asfalt", "0.75 0.75 0.75 1", 1),
    "Alu": ("metall", "0.62 0.64 0.65 1", 1), "Linje": ("metall", "0.88 0.88 0.86 1", 1),
    "Hylla": ("sliten", "0.66 0.64 0.58 1", .5), "VitInne": ("sliten", "0.70 0.68 0.60 1", .5),
    "Innertak": ("innertak", "1 1 1 1", .83333), "Bok": ("bok", "1 1 1 1", 1), "Laminat": ("laminat", "1 1 1 1", 2),
    "Tegel": ("tegel", "1 1 1 1", .5), "Undertak": ("undertak", "1 1 1 1", 1), "PlatVit": ("sliten", "0.72 0.70 0.63 1", .5),
    "Krom": ("sliten", "0.50 0.50 0.49 1", 1), "Gummi": ("sliten", "0.05 0.05 0.052 1", 1), "Rod": ("sliten", "0.42 0.035 0.03 1", 1), "Tra": ("puts", "0.42 0.29 0.17 1", 1), "Kartong": ("puts", "0.48 0.33 0.20 1", 1),
}


# spelets egna dekalmaterial, kopplas via GUID-suffixet i FBX-namnet
DEKMAT = {"OljaL": "OilStain_01_large_85F1723ED36DD8CD", "OljaM": "OilStain_01_medium_41DE74B7DB7251C9", "OljaS": "OilStain_01_small_F8A5E711DCBE5C38",
          "Bensin1": "PetrolStain_01_1B9DA79D13646862", "Bensin2": "PetrolStain_02_13DDAF57B1C9A70B", "Spricka1": "Decal_Asphalt_Cracks_01_5F1171424E9C30DF",
          "Spricka3": "Decal_Asphalt_Cracks_03_F5F11F99FCCCD6A4", "Lagning": "Decal_Asphalt_Patch_Blob_01_E83A241E3710C32F",
          "Glas": "window_glass_0B8C2C6ABF80B7E4", "Brunn": "Decal_Asphalt_Manhole_01_4E422E381165CDC5", "Smuts": "Decal_DirtPatch_02_6C121A51D12D3E78"}


def materials(tex=None, rek=None, var=None):
    full = {}
    for n, (t, c, k) in MATS.items():
        b, nm = TEX[t]
        body = f' Color_1 {c}\n' + (f' BCR_1 "{b}"\n' if b else "") + (f' NMO_1 "{nm}"\n' if nm else "")
        body += f' UVTransform_1 MatUVTransform "{{{gid("uvt:" + n)}}}" {{\n  TilingU {k}\n  TilingV {k}\n }}\n Metalness_1 0\n'
        full[n] = write(f"{A}/Data/SO_Bensin_{n}.emat", "MatPBRMulti {\n" + body + "}\n", "EMATResourceClass")
    m = f' BCRMap "{tex}"\n' if tex else ""
    full["Grafik"] = write(f"{A}/Data/SO_Bensin_Grafik.emat", "MatPBRBasic {\n MetalnessScale 0\n" + m + "}\n", "EMATResourceClass")
    r = f' BCRMap "{rek}"\n' if rek else ""
    full["Reklam"] = write(f"{A}/Data/SO_Bensin_Reklam.emat", "MatPBRBasic {\n MetalnessScale 0\n" + r + "}\n", "EMATResourceClass")
    e = f' Emissive 1 1 1 1\n EmissiveLV 1\n EmissiveMap "{tex}"\n' if tex else ""
    full["GrafikLjus"] = write(f"{A}/Data/SO_Bensin_GrafikLjus.emat", "MatPBRBasic {\n MetalnessScale 0\n" + e + m + "}\n", "EMATResourceClass")
    # varorna (varor\atlas.py): vanliga, i kylen (svagt sken från lysrören) och hyllrubriker med ljus bakom
    v = f' BCRMap "{var}"\n' if var else ""
    for n, lv, c in (("Varor", None, ""), ("VarorKyl", ".30", ".5"), ("VarorLjus", ".9", ".35")):       # dampa.py rör inte material som lyser
        e = f' Color {c} {c} {c} 1\n Emissive {lv} {lv} {lv} 1\n EmissiveLV 1\n EmissiveMap "{var}"\n' if var and lv else ""
        full[n] = write(f"{A}/Data/SO_Bensin_{n}.emat", "MatPBRBasic {\n MetalnessScale 0\n" + e + v + "}\n", "EMATResourceClass")
    return {n: f"SO_Bensin_{n}_{v[1:17]}" for n, v in full.items()} | DEKMAT


def save():
    GF.write_text(json.dumps(G, indent=1, sort_keys=True), encoding="utf-8")


if "pre" in sys.argv[1:]:
    # behåll texturkopplingen när bilderna redan är importerade, annars blir all grafik vit i spelet
    T_ = [f"{A}/Data/SO_Bensin_{n}_BCR.edds" for n in ("Grafik", "Reklam", "Varor")]
    T_ = [(lambda t: re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', t).group(1))((MOD / (t + ".meta")).read_text(encoding="utf-8-sig")) if (MOD / (t + ".meta")).exists() else None for t in T_]
    (TMP / "mats.json").write_text(json.dumps(materials(*T_)), encoding="utf-8")
    save()
    print("PRE OK", len(MATS) + 6, "material")
    sys.exit()


# ------------------------------------------------------------------ efter import
def refof(rel):
    t = (MOD / (rel + ".meta")).read_text(encoding="utf-8-sig")
    return re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', t).group(1)


DRY = "dry" in sys.argv[1:]            # utan import: bara möblering + kontroller
if not DRY:
    materials(refof(f"{A}/Data/SO_Bensin_Grafik_BCR.edds"), refof(f"{A}/Data/SO_Bensin_Reklam_BCR.edds"), refof(f"{A}/Data/SO_Bensin_Varor_BCR.edds"))
INFO = json.loads((TMP / "bensin.json").read_text())
MATT = json.loads((HERE / "matt.json").read_text(encoding="utf-8"))
sys.path.append(str(HERE.parent / "butik"))
import kundkorg  # noqa: E402
OWN = {n: kundkorg.ref(n) for n in kundkorg.MATT}
for d in ("Tavlor", "Rekvisita"):
    for f in (MOD / "Prefabs/Props/Decorations" / d).glob("SO_*.et.meta"):
        OWN[f.name[:-8]] = refof(f"Prefabs/Props/Decorations/{d}/{f.name[:-5]}")
OWN["SO_Skylt_Rokning"] = refof("Prefabs/Structures/Industrial/Nordic/Skyltar/SO_Skylt_Rokning.et")          # spelets skylt har tjeckisk text (ärende 53, B19)
OWNB = {"SO_Skylt_Rokning": [-.144, -.216, 0, .144, .216, .009], "SO_Affisch_A1": [-.297, -.421, 0, .297, .421, 0], "SO_Affisch_A3": [-.149, -.21, 0, .149, .21, 0], "SO_Tavla_Small": [-.2, -.3, 0, .2, .3, .03]}


def num(x):
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def rot(x, z, yaw):
    t = math.radians(yaw)
    return x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)


sys.path[:0] = [str(HERE), str(HERE / "varor")]
import matt  # noqa: E402
import plats  # noqa: E402
LF = HERE / "hierarchy.json"
LOOSE = json.loads(LF.read_text()) if LF.exists() else {}


def loose(ref):
    """Behöver barnet en egen Hierarchy? Utan den hänger det kvar i luften när huset rivs (NOTES.md, Radhus). Två skadar:
    prefabs som ärver en (dörrar, affischer) ska inte få någon."""
    if ref not in LOOSE:
        t, path, own = "", ref.split("}", 1)[1], "/SO_" in ref
        while path:
            f = MOD / path
            f = f if f.exists() else matt.get(path)
            x = f.read_text(encoding="utf-8-sig", errors="replace") if f else ""
            t += x + "\n"
            m = re.match(r'[^{]*"\{\w+\}([^"]+)"', x)
            path = m and m[1]
        assert t.strip(), ref
        LOOSE[ref] = not re.search(r"^  Hierarchy\b", t, re.M) and (own or "/Windows/" in ref or not re.search(r"^  RigidBody\b", t, re.M)
                                                                   or re.search(r"^SCR_DestructibleEntity\b", t, re.M) is not None)
        LF.write_text(json.dumps(LOOSE, indent=1, sort_keys=True))
    return LOOSE[ref]


def child(cls, ref, key, pos, yaw=0, ind="  ", body="", hier=None):
    if loose(ref) if hier is None else hier:
        body += f'{ind} components {{\n{ind}  Hierarchy "{{{gid("hier:" + key)}}}" {{\n{ind}  }}\n{ind} }}\n'
    s = f'{ind}{cls} : "{ref}" {{\n{ind} ID "{gid("ent:" + key)}"\n{body}{ind} coords {" ".join(num(v) for v in pos)}\n'
    if yaw % 360:
        s += f"{ind} angles 0 {yaw:g} 0\n"
    return s + ind + "}\n"


F = .15
PV = "Prefabs/Structures/BuildingParts/"
OPS = {"shopwin": ("Building", "{4E4C59F2CFB726B0}" + PV + "Windows/Win_ShopModern_E_A_305x240_1_B.et"),
       "shopdoor": ("GenericEntity", "{C97D2037C275C757}" + PV + "Doors/DoorSet_ShopModern_E_EXT_A.et"),
       "metaldoor": ("GenericEntity", "{590ED3811ACFFFAA}" + PV + "Doors/DoorSet_Metal_01_A_EXT_B.et"),
       "win": ("Building", "{5264A6B356447D10}" + PV + "Windows/Win_WoodenHouse_E/Win_woodenhouse_130x142_0_B.et"),
       "intdoor": ("GenericEntity", "{1623DE74CC2B83E5}" + PV + "Doors/DoorSet_Village_E_01_R_INT_ST_B.et")}
# entrén: vanilla-dörrarna omlackade i aluminium och med klart glas överst (egna prefabs, inget i vanilla ändras)
ALU = f"{{{gid(f'{A}/Data/SO_Bensin_Alu.emat')}}}{A}/Data/SO_Bensin_Alu.emat"


def lack(key, *src, to=ALU):
    return "   Materials {\n" + "".join(f'    MaterialAssignClass "{{{gid(f"lack:{key}:{m}")}}}" {{\n     SourceMaterial "{m}"\n     AssignedMaterial "{to}"\n    }}\n' for m in src) + "   }\n"


KARM = ("ShopModern_E_01_WindowFrame", "ShopModern_E_01_WindowFrame_INT")
GP = "Prefabs/Structures/BuildingParts/Windows/"
if not DRY:
    ds = matt.get(PV + "Doors/DoorSet_ShopModern_E_EXT_A.et").read_text(encoding="utf-8-sig")
    for sida, g in (("LEFT", "C3B4A2F08602F9CA"), ("RIGHT", "C9004ACA7DB92AC1")):
        v = f"{{{g}}}{PV}Doors/Door_ShopModern_E_bars_{sida}_A.et"
        own = write(f"{P}/Delar/SO_Bensin_Dorr_{sida}.et", f'GenericEntity : "{v}" {{\n ID "0000000000000001"\n components {{\n  MeshObject "{{309366462BDAFB24}}" {{\n'
                    + lack(sida, *KARM) + "  }\n }\n}\n", "EntityPrefabResourceClass")
        assert ds.count(v) == 2, v
        ds = ds.replace(v, own)
    v = "{C0699954E944245E}" + GP + "Glass_256x58/Glass_256x58.et"
    own = write(f"{P}/Delar/SO_Bensin_Dorrglas.et", f'GenericEntity : "{v}" {{\n ID "5244AA6086B1F0C6"\n components {{\n  MeshObject "{{51C4DA208DB0E200}}" {{\n'
                + lack("glas", "Common/Materials/Glass_generic", to="{0B8C2C6ABF80B7E4}Assets/Structures/BuildingsParts/Windows/Data/window_glass.emat") + "  }\n }\n}\n", "EntityPrefabResourceClass")
    assert ds.count(v) >= 1
    ds = ds.replace(v, own)
    x = 'DoorFrame_ShopModern_E_EXT_A.xob"\n'
    assert ds.count(x) == 1
    ds = re.sub(r"^ coords [^\n]*\n", "", ds.replace("\r", "").replace(x, x + lack("karm", *KARM)), flags=re.M)
    OPS["shopdoor"] = ("GenericEntity", write(f"{P}/Delar/SO_Bensin_Dorrset.et", ds, "EntityPrefabResourceClass"))
OPS["metaldoor"] = ("GenericEntity", next(v["ref"] for k, v in MATT.items() if k == "DoorSet_Metal_01_A_EXT_B"))
if not DRY:                              # bakdörren: spelets slår inåt, vår utåt
    sys.path.append(str(Path(__file__).resolve().parent.parent / "dorrar"))
    import utat  # noqa: E402
    OPS["metaldoor"] = ("GenericEntity", write(f"{P}/Delar/SO_Bensin_Bakdorr.et", utat.metall(OPS["metaldoor"][1]), "EntityPrefabResourceClass"))
FLIP = json.loads((HERE / "dorrar.json").read_text()) if (HERE / "dorrar.json").exists() else {}
butik = []
for n, o in enumerate(INFO["Butik"]["ops"]):
    cls, ref = OPS[o["prefab"]]
    y = o["y"] + (o["h"] / 2 if o["kind"] == "window" else 0)
    if o["prefab"] == "shopwin":         # karmen finns i modellen: bara de tre glasen
        butik.append(child("GenericEntity", "{2B2276EC3CC1EF50}" + PV + "Windows/Glass_290x162/Glass_290x162.et", f"but:glas{n}", (o["x"], y - .284, o["z"]), hier=False))
        for s_ in (-1, 1):
            butik.append(child("GenericEntity", "{1A408ACB9121A808}" + PV + "Windows/Glass_54x140/Glass_54x140.et", f"but:glas{n}{s_}", (o["x"] + .744 * s_, y + .875, o["z"]), hier=False)
                         .replace("\n  }\n", "\n  }\n").rstrip("}\n ") + "\n   angles 0 0 90\n  }\n")
        continue
    butik.append(child(cls, ref, f"but:op{n}", (o["x"], y, o["z"]), (o["yaw"] + FLIP.get(o["prefab"], 0)) % 360, hier=False if o["prefab"] == "shopdoor" else None))

LAMP = "{B61A08FB644D2050}Prefabs/Props/Furniture/LampFluorescent/LampFluorescent_01_exterior.et"
for n, (x, z) in enumerate(((-3.8, -2.3), (1.75, -2.6), (5.2, -1.6), (2.6, .9), (-4.0, 3.6), (2.0, 3.6), (5.9, 3.6))):
    butik.append(child("GenericEntity", LAMP, f"but:lamp{n}", (x, 3.449, z), 90 if n == 0 else 0))

# möbler: (namn, x, z, yaw, läge, höjd). wall = (x, z) på väggytan, yaw = väggens inåtriktning.
XI, ZI, ZP = 7.2, 5.2, 1.96
_D = plats.INNE["Disk"]
MOB = [
    # butiken
    ("TableSmall_01_LightWood", 3.80, -4.24, 0, "free", 0), ("TableSmall_01_LightWood", 5.35, -4.24, 0, "free", 0),      # fikabord vid fönstret
    ("Chair_03_red", 3.80, -4.89, 0, "free", 0), ("Chair_03_red", 3.84, -3.53, 188, "free", 0), ("Chair_03_red", 5.35, -4.88, 0, "free", 0), ("Chair_03_red", 5.30, -3.52, 172, "free", 0),   # stolarnas framsida är +Z
    ("PlantRoom_03", 3.80, -4.24, 40, "free", .70), ("PlantRoom_03", 5.35, -4.24, 200, "free", .70), ("PlantRoom_02", 2.90, -4.88, 0, "free", 0),
    ("TableCoffee_01", -2.30, -4.88, 0, "free", 0), ("FlowerpotPelargonia_01_red", -2.30, -4.88, 0, "free", .60),               # blommor till salu under fönstret
    ("FlowerpotFlowers_01_begonia_red", -3.28, -4.92, 0, "free", 0), ("FlowerpotFlowers_01_tagetes_yellow", -3.68, -4.90, 50, "free", 0), ("BasketWicker_01", -4.26, -4.87, 0, "free", 0),
    ("BinInterior_01_red", 6.95, -4.92, 270, "wall?", 0),
    ("SO_Kundkorg_Stall_Teal", -.60, -5.188, 0, "wall", 0),                  # korgställ mot väggen intill entrén (ärende 53)
    ("PlantRoom_01", 6.88, 1.09, 0, "free", 0),
    ("FireExtinguisher_01", 6.9, 1.84, 180, "wall", .5),
    ("SO_Affisch_Arvikafestivalen2004", -2.70, 1.84, 180, "wall", ("c", 1.55)),
    ("SO_Affisch_Dansband", -1.70, 1.84, 180, "wall", ("c", 1.55)),
    ("SO_Affisch_Socialmoderaterna", -.70, 1.84, 180, "wall", ("c", 1.55)),
    ("SO_Affisch_Loppis", 7.2, 1.1, 270, "wall", ("c", 1.55)),
    ("SO_Affisch_Fika", 7.2, .7, 270, "wall", ("c", 1.55)),
    # lager
    ("ShelfUniversal_01_wide", -3.75, 5.2, 180, "wall", 0),
    ("ShelfUniversal_01_wide", -2.29, 5.2, 180, "wall", 0),
    ("CardboardBoxStack_01", -1.02, 2.45, 0, "free", 0),
    ("Pallet_01", -1.12, 3.6, 0, "free", 0),
    ("CardboardBoxStack_01", -1.12, 3.6, 90, "free", .141),
    ("SackTruck_01", -6.85, 2.35, 90, "free", 0),
    ("Broom_01", -5.2, 2.05, 0, "free", 0),
    ("Bucket_01", -5.6, 2.25, 0, "free", 0),
    # kontor och personalrum
    ("Desk_01_long", 4.48, 3.70, 270, "wall", 0),
    ("ChairOffice_01", 3.3, 3.70, 90, "free", 0),
    ("Computer_E_01_on", 4.12, 3.45, 270, "free", .906),
    ("PhoneTable_01_grey", 4.05, 4.3, 270, "free", .906),
    ("FileOffice_01_Stack", 4.2, 2.95, 270, "free", .906),
    ("CabinetMetal_01_grey_V1", -.5, 3.95, 90, "wall", 0),
    ("CabinetMetal_01_grey_V1", -.5, 4.75, 90, "wall", 0),
    ("TableSmall_01_LightWood", 2.2, 4.55, 0, "free", 0),
    ("RadioSmall_01_black", 2.3, 4.72, 180, "free", .70),
    ("Chair_01_red", 1.45, 4.55, 90, "free", 0),
    ("CoatRack_04", 3.95, 2.34, 0, "free", 0),
    ("NoticeBoardCork_01", 2.6, 1.96, 0, "wall", 1.05),
    ("ClockWall_01", 4.48, 3.55, 270, "wall", ("c", 2.2)),
    ("SO_Tavla_Small_BonadSvenskTiger", .45, 5.2, 180, "wall", ("c", 1.6)),
    # toalett
    ("Toilet_01", 5.25, 5.2, 180, "wall", 0),
    ("Sink_01", 7.2, 3.95, 270, "wall", 0),
    ("MirrorBathroom_01", 7.2, 3.95, 270, "wall", 1.35),
    ("BinInterior_01_white", 6.95, 4.9, 0, "free", 0),
    ("SO_Affisch_Allemansratten", 4.6, 3.6, 90, "wall", ("c", 1.55)),
]
B = "CardboardBox_0"
MOB += [
    # butiken: varor, vardagsprylar och lite oreda
    ("DeerSkull_01_board", -1.7, 1.84, 0, "neg", 2.2),
    ("NewspaperStand_01", 6.33, -4.95, 0, "free", 0),
    ("ShoppingBasket_01_red", -.75, -4.15, 90, "free", 0),
    ("Fan_01", _D[0], _D[1] - .16, 180, "free", _D[5]),
    ("Notebook_01_Open", _D[0] - .31, _D[1] - .13, 180, "free", _D[5]),
    ("SO_Foto_Algen", _D[0] + 1.72, _D[1] - .12, 15, "free", _D[5]), ("SO_Foto_Eka", 3.88, 4.62, 300, "free", .906), ("SO_Foto_GodJul", 2.46, 4.42, 200, "free", .70),
    ("Jerrycan_01", -6.75, 1.66, 90, "free", 1.60), ("Jerrycan_01", -6.3, 1.66, 90, "free", 1.60), ("ToolBox_01_red", -5.3, 1.66, 180, "free", 1.60),
    ("Crate_01_red", -6.86, -4.92, 0, "free", 0), ("Crate_01_yellow", -6.86, -4.92, 4, "free", .23), ("Crate_01_red", -6.85, -4.92, -5, "free", .46),
    (B + "1", -6.82, -3.9, 90, "free", 2.20), (B + "6", -6.84, -3.0, 84, "free", 2.20), (B + "8", -6.8, -.9, 95, "free", 2.20),
    ("SO_Affisch_Midsommar", 4.4, 1.84, 180, "wall", ("c", 2.35)),
    # lager: lådor, backar, platt kartong
    ("Crate_01_green", -6.95, 3.35, 90, "free", 0), ("Crate_01_green", -6.95, 3.35, 93, "free", .23), ("Crate_01_yellow", -6.95, 3.35, 88, "free", .46),
    (B + "2", -.92, 4.8, 0, "free", 0), (B + "5", -.92, 4.8, 6, "free", .433),
    ("Cardboard_03", -2.4, 3.1, 25, "free", 0),
    ("SO_Affisch_Norrland", -7.2, 3.4, 90, "wall", ("c", 1.65)), ("SO_Affisch_Kraftskiva", -7.2, 4.15, 90, "wall", ("c", 1.6)),
    ("SO_Skylt_Rokning", -1.9, 1.96, 0, "wall", ("c", 1.66)),
    # kontor och fikahörna
    ("ClockPunch_01", -.5, 2.55, 90, "wall", .69), ("ClockPunch_01_board", -.5, 3.25, 90, "wall", .699),
    ("RadiatorCastIron_01_130_v2", 2.0, 5.2, 180, "wall", .12),
    ("Chair_01_blue", 2.95, 4.62, 270, "free", 0),
    ("LitterInterior_USSR_01_mug", 2.02, 4.42, 40, "free", .70), ("SodaBottle_01", 2.02, 4.72, 0, "free", .70),
    ("Notebook_01_Single_Blue", 3.98, 3.95, 250, "free", .906), ("SO_Foto_Sommarstugan", 4.3, 4.6, 250, "free", .906),
    ("Ashtray_01_Full_clear", 3.85, 3.05, 0, "free", .906), ("LitterInterior_USSR_01_mug", 3.86, 3.55 - .75, 120, "free", .906),
    ("FirstAidBox_01", 1.62, 1.96, 0, "wall", 1.3),
    ("SO_Tavla_Small_BonadMorgonstund", 4.48, 4.55, 270, "wall", ("c", 1.7)),
    (B + "7", .55, 4.85, 5, "free", 0),
    # toaletten
    ("TowelRack_01", 7.2, 3.1, 270, "wall", .75), ("Bucket_01", 4.85, 2.25, 0, "free", 0), ("ScrubBrush_01", 5.9, 5.1, 30, "free", 0),
]
HY = [.59, 1.08, 1.57]                     # hyllornas ovansida, läst ur modellens punkter (kollidern är en hel låda, så strålar duger inte)
_k = 0
for _x0 in (-3.75, -2.29):                # per hylla en kartong (0,67 bred) och en back, omväxlande sida, en lucka
    for _i, _h in enumerate(HY):
        _k += 1
        _s = 1 if _k % 2 else -1
        MOB.append((B + str((5, 7, 1, 6, 8, 2)[_k - 1]), _x0 - .325 * _s, 5.2 - .25, 90, "shelf", _h))
        if _k != 4:
            MOB.append((("Crate_01_yellow", "Crate_01_green", "Crate_01_red")[_k % 3], _x0 + .345 * _s, 5.2 - .25, (_k * 37) % 5 - 2, "shelf", _h))
MOB += [("Faucet_01", 7.2, 3.95, 270, "wall", .914)]          # blandaren, 1.148 över handfatets origo som i spelets ladugård
# borttagna 2026-12-30 (ärende 53): stod i gången, eller hörde inte hemma i en mack. Raderna står kvar ovan, GUID:erna följer numret i listan.
BORT = {"BasketWicker_01", "ShoppingBasket_01_red", "SO_Affisch_Socialmoderaterna"}
FRONT_NEG = {"Sink_01": False}
FLAT = {"FireExtinguisher_01"}
placed = []


def bounds(n):
    if n in kundkorg.MATT:
        return kundkorg.MATT[n]
    if n.startswith("SO_Foto"):
        return MATT["TablePhotoFrame_01_V2"]["b"]
    if n in OWNB:
        return OWNB[n]
    if n.startswith("SO_"):
        if n in ("SO_Affisch_Loppis", "SO_Affisch_Fika", "SO_Affisch_Allemansratten", "SO_Affisch_Kraftskiva"):
            return OWNB["SO_Affisch_A3"]
        return OWNB["SO_Affisch_A1"] if "Affisch" in n else OWNB["SO_Tavla_Small"]
    return MATT.get(n, MATT.get("BinInterior_01_red"))["b"]


for i, (n, x, z, yaw, mode, h) in enumerate(MOB):
    if n in BORT:
        continue
    x0, y0, z0, x1, y1, z1 = bounds(n)
    if n in ("Sink_01", "Faucet_01"):         # väggen vid z 0: avloppsröret går in i den. Överkanten 86 cm över golvet
        z0, y0, h = (0, .08, 0) if n == "Sink_01" else (.034, y0, h)
    ref = OWN[n] if n.startswith("SO_") else (MATT[n]["ref"] if n in MATT else "{%s}Prefabs/Props/Garbage/Bins/BinInterior_01_white.et" % "0")
    ax, az = (x0 + x1) / 2, z0 if mode == "wall" else z1 if mode == "neg" else (z0 + z1) / 2
    if n.startswith("SO_Affisch"):
        az -= .006
    rx, rz = rot(ax, az, yaw)
    oy = h[1] - (y0 + y1) / 2 if isinstance(h, tuple) else h - y0
    pos = (x - rx, F + oy, z - rz)
    butik.append(child("GenericEntity", ref, f"but:mob{i}:{n}", pos, yaw))
    c = [rot(a, b, yaw) for a in (x0, x1) for b in (z0, z1)]
    if mode == "shelf":
        continue
    placed.append((n, pos[0] + min(q[0] for q in c), pos[0] + max(q[0] for q in c), pos[2] + min(q[1] for q in c), pos[2] + max(q[1] for q in c), oy + y0, oy + y1))

# ------------------------------------------------------------------ kontroller
bad = 0


def chk(ok, t):
    global bad
    bad += not ok
    print("  OK " if ok else "  FEL", t)


solid = [(f"fast{k}", b[0][0], b[1][0], b[0][2], b[1][2], b[0][1] - F, b[1][1] - F) for k, b in enumerate(INFO["Butik"]["boxes"])]
solid += [("inredning " + n, *plats.ruta(n), 0, v[5]) for n, v in plats.INNE.items()]
OBST = [o for o in solid + placed if o[5] < 1.9 and o[6] > .06 and "Affisch" not in o[0] and "Tavla" not in o[0]]
STEP, R = .05, .45
NX, NZ = int(14.4 / STEP), int(10.4 / STEP)
occ = [[False] * NZ for _ in range(NX)]
for i in range(NX):
    x = -7.2 + (i + .5) * STEP
    for k in range(NZ):
        z = -5.2 + (k + .5) * STEP
        # dörröppningar (mellanväggen) är 1.42 m: räkna 90 cm person där som 45 cm radie i x, inte z
        if x < -7.2 + R or x > 7.2 - R or z < -5.2 + R or z > 5.2 - R:
            occ[i][k] = True
        else:
            occ[i][k] = any(math.hypot(max(o[1] - x, 0, x - o[2]), max(o[3] - z, 0, z - o[4])) < R - 1e-6 for o in OBST)
cell = lambda x, z: (int((x + 7.2) / STEP), int((z + 5.2) / STEP))
s = cell(1.2, -4.6)
seen, dq = {s}, collections.deque([s])
while dq:
    c = dq.popleft()
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (c[0] + d[0], c[1] + d[1])
        if 0 <= n[0] < NX and 0 <= n[1] < NZ and n not in seen and not occ[n[0]][n[1]]:
            seen.add(n)
            dq.append(n)


def framfor(n, d=.55):
    """Punkten d meter framför en möbels framsida."""
    x, z, yaw, _, dj, _ = plats.INNE[n]
    dj = dj / 2 if n in plats.MITT else dj
    a = math.radians(yaw)
    return x + math.sin(a) * (dj + d), z + math.cos(a) * (dj + d)


_g = plats.INNE["Gondol2"]
for t, x, z in (("kylväggen", *framfor("Kyl", .47)), ("gondol 1, öster", *framfor("Gondol1", .5)), ("gondol 2, norr", _g[0], _g[1] + .92), ("gondol 3, norr", _g[0], plats.INNE["Gondol3"][1] + 1.0), ("kakbordet", plats.INNE["Kampanj2"][0] - 1.15, plats.INNE["Kampanj2"][1]), ("gondol 2, söder", _g[0] + 1.2, _g[1] - .93), ("kampanjbordet", plats.INNE["Kampanj"][0] + 1.05, plats.INNE["Kampanj"][1]), ("snurrstället", plats.INNE["Snurra"][0], plats.INNE["Snurra"][1] - .72), ("bilvårdshyllan", *framfor("Bilvard")),
                ("kassan, kundsida", *framfor("Disk")), ("kassan, personal", _D[0] - .1, _D[1] + .6), ("tidningarna", *framfor("Tidning")), ("fikabänken", *framfor("Fika")),
                ("glassboxen", *framfor("Glassbox")), ("toaletten", 5.9, 3.2), ("handfatet", 6.0, 3.8), ("kontoret", 1.8, 3.2), ("skrivbordet", 2.4, 3.6),
                ("lagret", -3.6, 3.4), ("varuintaget", -5.9, 4.5)):
    chk(cell(x, z) in seen, f"gångväg 90 cm till {t}")
R0 = lambda n, x0, x1, z0, z1: chk(not [o[0] for o in OBST if o[1] < x1 and o[2] > x0 and o[3] < z1 and o[4] > z0],
                                   f"slagyta {n} fri {[(o[0], [round(v, 2) for v in o[1:5]]) for o in OBST if o[1] < x1 and o[2] > x0 and o[3] < z1 and o[4] > z0]}")
R0("lagerdörr (inåt)", -4.61, -3.19, 1.97, 3.38)
R0("kontorsdörr (inåt)", -.11, 1.31, 1.97, 3.38)
R0("toalettdörr (inåt)", 5.19, 6.61, 1.97, 3.38)
R0("entré, 1.4 m innanför", -.1, 2.5, -5.19, -3.8)
def yta(n, x, z, yaw):
    b = MATT[n]["b"]
    c = [rot(p, q, yaw) for p in (b[0], b[3]) for q in (b[2], b[5])]
    return n, x + min(q[0] for q in c), x + max(q[0] for q in c), z + min(q[1] for q in c), z + max(q[1] for q in c)


# utomhus framför butiken: fri entré, 90 cm gång längs hela fronten, inget i vartannat
FR = [("BenchStreet_01_red", -5.6, -5.95, 180), ("TrashBin_02", -3.55, -5.95, 180), ("TrashBin_02", 3.75, -5.95, 180),
      ("FlowerpotStreet_01_rect_long_begonia_red", 6.85, -6.0, 0), ("AshtrayStreet_01", -.55, -5.8, 0)]
fr = [yta(*o) for o in FR] + [(n, *plats.ruta(n)) for n in plats.UTE]
for n, x0, x1, z0, z1 in fr[len(FR):]:
    chk(x1 < -.2 or x0 > 2.6, f"{n}: entrén fri")
    chk(z0 - (-7.3) >= .9, f"{n}: gång {z0 + 7.3:.2f} m framför")
    chk(z1 <= -5.5, f"{n}: utanför väggen")
    for o in fr:
        if o[0] != n:
            chk(not (x0 < o[2] and o[1] < x1 and z0 < o[4] and o[3] < z1), f"{n} fri från {o[0]}")
for i, a in enumerate(placed):
    for b in placed[i + 1:]:
        if a[1] < b[2] - .02 and b[1] < a[2] - .02 and a[3] < b[4] - .02 and b[3] < a[4] - .02 and a[5] < b[6] - .02 and b[5] < a[6] - .02:
            chk(False, f"krock {a[0]} / {b[0]}")
    for o in solid:
        if a[1] < o[2] - .02 and o[1] < a[2] - .02 and a[3] < o[4] - .02 and o[3] < a[4] - .02 and a[5] < o[6] - .02 and o[5] < a[6] - .02:
            chk(False, f"krock {a[0]} / {o}")
for a in placed:
    if "Affisch" in a[0] or "Tavla" in a[0]:
        for o in INFO["Butik"]["ops"]:
            near = abs(a[3] - o["z"]) < .35 and a[1] < o["x"] + o["w"] / 2 + .15 and a[2] > o["x"] - o["w"] / 2 - .15
            chk(not near, f"{a[0]} minst 15 cm från öppning") if near else None
W_ = []                                          # allt som hänger på vägg: 5 cm mellan affischer, hela på vägg, inget föremål i vägen
for x, h, z, yw, r in INFO["Butik"]["affischer"]:
    ax = yw % 180 == 0
    W_.append(("r_" + r, x - (.297 if ax else .02), x + (.297 if ax else .02), z - (.02 if ax else .297), z + (.02 if ax else .297), h - .42, h + .42))
for i, a in enumerate(W_):
    for o in W_[i + 1:] + placed:
        g = .03 if o[0].startswith(("r_", "SO_")) else -.005
        if a[1] < o[2] + g and o[1] < a[2] + g and a[3] < o[4] + g and o[3] < a[4] + g and a[5] < o[6] + g and o[5] < a[6] + g:
            chk(False, f"affisch {a[0]} mot {o[0]}")
    for o in INFO["Butik"]["ops"]:
        d = o["w"] / 2 + .15
        chk(not (abs((a[3] + a[4]) / 2 - o["z"]) < .35 and a[1] < o["x"] + d and a[2] > o["x"] - d and a[5] < o["y"] - F + o["h"] + .02), f"affisch {a[0]} fri från öppning")
print("KONTROLL", "OK" if not bad else f"{bad} FEL")
if DRY:
    save()
    sys.exit()

# ------------------------------------------------------------------ prefabs
BB = "{A43A100E3C377DB2}Prefabs/Structures/Core/Building_Base.et"
CT = "{809BE3CAD3BB1141}Prefabs/Structures/Core/Destruction/DestructibleBuildingComponent_Brick_Huge.ct"


def building(name, kids, extra="", ruin=True):
    x = refof(f"{A}/SO_Bensin_{name}.xob")
    comp = ""
    if ruin:
        r = write(f"{P}/Dst/SO_Bensinstation_{name}_Ruin.et", f'StaticModelEntity : "{{A7C1BCA45681EB56}}Prefabs/Structures/Core/BuildingRuin_base.et" {{\n ID "{gid("ent:ruin" + name)}"\n components {{\n'
                  f'  MeshObject "{{5CAE9B8B9983D35F}}" {{\n   Object "{refof(f"{A}/SO_Bensin_{name}_Ruin.xob")}"\n  }}\n }}\n}}\n', "EntityPrefabResourceClass")
        comp = (f'  SCR_DestructibleBuildingComponent "{{{gid("dst:" + name)}}}" : "{CT}" {{\n   m_aEffects {{\n'
                f'    SCR_TimedPrefab Prefab_Ruins_01 {{\n     m_bPersistent 1\n     m_sRuinsPrefab "{r}"\n    }}\n   }}\n  }}\n')
    t = (f'SCR_DestructibleBuildingEntity : "{BB}" {{\n ID "F0DBA538AC2A0552"\n components {{\n'
         f'  MeshObject "{{506EDA9D46FC6C06}}" {{\n   Object "{x}"\n   LODFactors {{\n    500 75 3\n   }}\n  }}\n'
         f'  RigidBody "{{506EDA9CBE1B57FF}}" {{\n   ModelGeometry 1\n   Static 1\n  }}\n'
         + comp + f' }}\n{extra}')
    if kids:
        t += " {\n" + "".join(kids) + " }\n"
    return t + "}\n"


ute = []
Y = .04
V = lambda n: MATT[n]["ref"]
UTE = [("BenchStreet_01_red", -5.6, F, -5.95, 180), ("TrashBin_02", -3.55, F, -5.95, 180), ("TrashBin_02", 3.75, F, -5.95, 180),
       ("GasTank_02_blue", 7.9, .06, -3.2, 0), ("GasTank_02_blue", 7.9, .06, -2.85, 0), ("GasTank_02_red", 7.9, .06, -2.5, 0),
       ("GasTank_02_red", 7.9, .06, -2.15, 0), ("GarbageContainer_01", 1.5, Y, 7.0, 0), ("TirePile_01_small", 5.6, Y + .05, 7.2, 0),
       ("FlowerpotStreet_01_rect_long_begonia_red", 6.85, F, -6.0, 0), ("AshtrayStreet_01", -.55, F, -5.8, 0), ("PhoneWall_01_blue", 7.5, F + 1.2, -4.6, 90),
       # bakgården: sliten och lite stökig
       ("Pallet_01_Pile", -3.3, Y, 6.5, 4), ("BarrelMetal_01_rust", 3.55, Y, 6.2, 20), ("BarrelFuel_01_closed_old", 4.2, Y, 6.05, 70),
       ("Crate_01_red", -2.36, Y, 5.8, 3), ("Crate_01_green", -2.36, Y + .23, 5.8, -4), ("CardboardBox_04", -1.7, Y, 6.0, 12), ("Cardboard_02", -.2, Y, 5.95, 8),
       ("Cardboard_Pile_02", -1.4, Y, 7.6, 30), ("GarbageGeneric_01_sparse", 3.2, Y, 7.3, 60), ("Litter_01_small", -.4, Y, 6.9, 130),
       ("Litter_01_small", 9.6, Y, -5.8, 20), ("VehicleGarbage_01_pile_small", 6.8, Y, 7.0, 200), ("Chair_01_yellow", 5.0, Y, 5.95, 10)]
for n, x, y, z, yaw in UTE:
    (butik if y > Y + .06 and "Crate" not in n or y == .06 else ute).append(child("GenericEntity", V(n), f"st:ute:{n}:{x}:{z}", (x, y, z), yaw))
E = "EntityPrefabResourceClass"
for n, (x, z, yaw, *_) in (plats.INNE | plats.UTE | plats.PYNT).items():       # hyllor, kylar och diskar med varor (varor\\inredning.py)
    r = write(f"{P}/Delar/SO_Bensin_I_{n}.et", f'''GenericEntity : "{{4CC2C69DE1AEF103}}Prefabs/Props/Core/DestructibleMultiPhase_Props_Base.et" {{
 ID "{gid("inr:" + n)}"
 components {{
  MeshObject "{{5872F0EB7FA40561}}" {{
   Object "{refof(f"{A}/SO_Bensin_I_{n}.xob")}"
  }}
  RigidBody "{{5872F0EB7DFB5A9D}}" {{
   ModelGeometry 1
   Static 1
  }}
 }}
}}
''', E)
    butik.append(child("GenericEntity", r, f"but:inr:{n}", (x, F, z), yaw, hier=True))
but = write(f"{P}/SO_Bensinstation_Butik.et", building("Butik", butik), E)
tak = write(f"{P}/SO_Bensinstation_Skarmtak.et", building("Skarmtak", [
    child("GenericEntity", LAMP, f"tak:lamp{n}", (x, 4.719, z)) for n, (x, z) in enumerate(((-4, -2.6), (4, -2.6), (-4, 2.6), (4, 2.6)))], " IsBuilding 0\n"), E)
sky = write(f"{P}/SO_Bensinstation_Prisskylt.et", building("Prisskylt", [], " IsBuilding 0\n"), E)
NOZ = json.loads((HERE / "munstycke.json").read_text()) if (HERE / "munstycke.json").exists() else {"pos": [-.60, 1.25, -.12], "yaw": 90}
pump = write(f"{P}/SO_Bensinpump_01.et", (
    'GenericEntity : "{4D869EE5C19F98D9}Prefabs/Structures/Commercial/FuelStations/FuelStation_E_01/HouseAddons/FuelStation_E_01_tankpistol_base.et" {\n'
    ' ID "F0DBA538AC2A0552"\n components {\n  MeshObject "{5872F0EB7FA40561}" {\n   Object "' + refof(f"{A}/SO_Bensin_Pump.xob") + '"\n  }\n'
    '  SCR_FuelSupportStationComponent "{' + gid("pump:fuel") + '}" : "{85736C070896F361}Prefabs/Components/SupportStations/Fuel/FuelSupportStation_FuelPump.ct" {\n'
    '   m_bUseRangeBoundingBox 1\n  }\n }\n {\n'
    + child("SCR_FuelNozzle", "{486D45EE6885B589}Prefabs/Props/Commercial/FuelNozzle_01.et", "pump:noz", NOZ["pos"], NOZ["yaw"]) + " }\n}\n"), E)
ute += [child("SCR_DestructibleBuildingEntity", but, "st:but", (0, 0, 0), hier=False), child("SCR_DestructibleBuildingEntity", tak, "st:tak", (0, 0, -13.5), hier=False),
       child("SCR_DestructibleBuildingEntity", sky, "st:sky", (-11.6, 0, -19.6), 90, hier=False)]
ute += [child("GenericEntity", pump, f"st:pump{i}", (x, .15, -13.5)) for i, x in enumerate((-5.1, -2.9, 2.9, 5.1))]
st = write(f"{P}/SO_Bensinstation_Mackapar.et", building("Plan", ute, " IsBuilding 0\n", False), E)
print("prefab:", st, but, tak, sky, pump, sep="\n  ")

# ------------------------------------------------------------------ punkter till det samlade speltestet (NOTES.md)
W = [("entre", 1.2, -7.0, 1.2, -4.3), ("till-kassan", .45, -4.0, .45, -1.15), ("till-gondoler", .45, -2.53, -4.13, -2.53), ("mellan-gondoler", -4.13, -2.53, -4.13, 1.2),
     ("mellan-hyllorna", -4.13, -.70, .2, -.70), ("bakom-gondoler", -4.13, 1.22, .2, 1.22), ("kylen", -5.94, -4.3, -5.94, .7), ("lagerdorr", -3.9, 1.2, -3.9, 3.2), ("lager-in", -3.9, 3.2, -3.9, 4.0),
     ("lager", -3.9, 4.0, -5.9, 4.0), ("varuintag", -5.9, 4.0, -5.9, 6.7), ("kassa-personal", .2, .77, 4.0, .77), ("kontorsdorr", .6, .8, .6, 3.0), ("kontor", .6, 3.0, 2.4, 3.3),
     ("fika", .45, -1.15, 5.85, -1.15), ("glass", 5.85, -1.15, 5.85, .8), ("wcdorr", 5.9, .8, 5.9, 3.0)]


def cam(n, a, b):
    d = [b[i] - a[i] for i in range(3)]
    q = math.sqrt(sum(v * v for v in d))
    return f"C {n} " + " ".join(num(v) for v in a) + " " + " ".join(num(v / q) for v in d)


L = ["# bensinstationen MACKAPÄR, skrivs av tools/bensin/gen_bensin.py", "H SO_Bensinstation_Butik.et", "D 7"]
L += [f"W {n} {a} {num(F + 1.02)} {b} {c} {num(F + 1.02)} {d}" for n, a, b, c, d in W]
L += [f"X disken 2.6 {num(F + .8)} -1.4 2.6 {num(F + .8)} .75", cam("butik", (-1.4, 1.9, .9), (6, 1.1, -3)), cam("lagret", (-6.9, 1.9, 2.2), (-1.5, 1.0, 4.6)),
      cam("mack_ute", (-17, 7, -30), (0, 1, -7)), cam("glas_60m", (-8, 3, -62), (-2, 1.8, -5)), cam("glas_100m", (-8, 4, -102), (-2, 1.8, -5)), cam("entre", (3.5, 1.9, -9.6), (.5, 1.9, -5)), "B", "H SO_Bensinstation_Skarmtak.et", "W korfil 0 1.2 -7 0 1.2 7", "W vid-pumpen -4 1.2 -1.6 4 1.2 -1.6",
      cam("tak", (-12, 3, -12), (0, 2, 0)), "B", "H SO_Bensinstation_Prisskylt.et", cam("skylt", (-2, 2.5, -9), (0, 2.5, 0)), "B"]
ST = (MOD if "SO_MOD" in os.environ else ROOT) / "speltest"                      # torrkörning rör inte den delade testfilen
ST.mkdir(exist_ok=True)
(ST / "bensin.txt").write_text(riktning.speltest("\n".join(L) + "\n"), encoding="utf-8")

# ------------------------------------------------------------------ testlager + bilder
pl = HERE / "tomt.json"
if pl.exists():
    s = json.loads(pl.read_text())
    X0, Y0, Z0 = s["x"], s["y"], s["z"]
    (MOD / "Worlds/SO_Test_GM_Layers/bensin.layer").write_text(riktning.lager(
        f'SCR_DestructibleBuildingEntity SO_BENSIN : "{st}" {{\n coords {num(X0)} 0 {num(Z0)}\n}}\n'), encoding="utf-8", newline="\n")
    SH = {"B_ute_sv": ((-20, 5, -33), (1, 1.5, -7)), "B_ute_so": ((17, 3, -25), (-1, 2.4, -8)), "B_entre": ((3.5, 1.9, -9.6), (.5, 1.9, -5)),
          "B_pump": ((-7.2, 1.7, -16.6), (-4.6, 1.3, -13.5)), "B_pris": ((-20, 2, -24), (-11.5, 3.3, -19.5)), "B_bak": ((-13, 4, 15), (0, 1.5, 4)),
          "I_butik_v": ((1.2, 1.9, -4.8), (-5, 1.0, .5)), "I_butik_o": ((.35, 1.85, -.9), (6, 1.1, -3.2)), "I_kassa": ((1.6, 1.8, -3.9), (2.4, 1.4, 2)),
          "I_kontor": ((-.2, 1.9, 2.3), (4, 1.0, 4.6)), "I_kylen": ((-3.9, 1.8, -4.9), (-7, 1.2, 0)), "B_gard": ((-6, 2.6, 10.5), (2, .8, 6)), "I_lager": ((-6.9, 1.9, 2.2), (-1.5, 1.0, 4.6)), "I_wc": ((4.8, 1.9, 2.3), (6.6, 1.0, 5)),
          "F_100m": ((77, 5, -72), (0, 2, -8)), "F_150m": ((123, 7, -94), (0, 2, -8)), "F_50m": ((28, 2.5, -48), (0, 2, -8)), "B_mark": ((-11, 3.2, -8.5), (-5, 0, -14)), "I_smagodis": ((-2.1, 1.6, -3.0), (-2.75, .95, -1.9)), "I_los": ((-.6, 1.75, -3.6), (-2.4, 1.0, -1.9)), "I_kampanj": ((-.3, 1.7, -4.4), (-2.6, .8, -3.6)), "I_cafe": ((3.0, 1.75, -2.2), (4.9, .8, -4.6)), "I_blommor": ((-1.0, 1.7, -3.0), (-2.9, .5, -4.9)), "I_diskna": ((3.0, 1.65, -1.7), (3.6, 1.1, -.2)), "I_disk": ((2.6, 1.7, -3.0), (2.6, .9, 0)), "I_personal": ((.1, 1.9, 1.45), (3, 1.0, 0)), "I_tobak": ((2.55, 1.75, .35), (2.55, 1.6, 1.8)),
          "I_bil": ((-5.6, 1.65, -.1), (-6.0, .95, 1.8)), "I_fika": ((5.3, 1.75, -2.0), (7.2, 1.15, -3.0)), "I_glass": ((5.7, 1.85, .7), (6.9, .8, -.1)), "I_dryck": ((-5.6, 1.6, -4.3), (-6.8, 1.15, -2.9)), "I_snacks": ((-1.0, 1.65, -.5), (-4.9, .9, -2.6)),
          "B_varor": ((.4, 1.7, -9.0), (4.6, .8, -5.6)), "B_varor2": ((-.6, 1.7, -8.0), (-2.4, .8, -5.6)), "U_uppifran": ((0, 45, -8), (0, 0, -7.9))}
    out = []
    for k, (a, b) in SH.items():
        d = [b[i] - a[i] for i in range(3)]
        L = math.sqrt(sum(v * v for v in d))
        out.append(f"{k}|{X0 + a[0]:.2f} {Y0 + a[1]:.2f} {Z0 + a[2]:.2f}|" + " ".join(f"{v / L:.3f}" for v in d))
    (TMP / "shots.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("lager + bildlista", s)
save()
