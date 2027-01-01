r"""Ladugård: material, möblering, byggnadsprefab, lager och bildlista. Läser ladugard.json (Blender) och matt.json.

    python tools\ladugard\gen_ladugard.py        (utan .xob.meta: bara kontrollerna)

Skriver bara under tools\ladugard\, mod\...\Agriculture\Nordic\Ladugard\ och Worlds\SO_Test_GM_Layers\ladugard.layer.
"""
import collections
import functools
import json
import math
import re
import secrets
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MOD = ROOT / "mod" / "SkandinaviskaObjekt"
TMP = ROOT / ".tmp" / "ladugard"
A = "Assets/Structures/Agriculture/Nordic/Ladugard"
P = "Prefabs/Structures/Agriculture/Nordic/Ladugard"
XOB = f"{A}/SO_Ladugard_01.xob"
GF = HERE / "guids.json"
guids = json.loads(GF.read_text(encoding="utf-8")) if GF.exists() else {}
I = json.loads((HERE / "ladugard.json").read_text(encoding="utf-8"))
M = json.loads((HERE / "matt.json").read_text(encoding="utf-8"))
F0, LOFT, CEIL = I["F0"], I["LOFT"], I["CEIL"]
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def gid(k):
    return guids.setdefault(k, secrets.token_hex(8).upper())


def put_file(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8", newline="\n")


sys.path.append(str(Path(__file__).resolve().parent.parent / "riktning"))
import riktning  # noqa: E402


def write(rel, text, cls, guid=None):
    text = riktning.prefab(rel, text)                       # framsidan mot +Z (pilen)
    guid = guid or gid("res:" + rel)
    cfg = "".join(f"  {cls} {p}{'' if i == 0 else ' : PC'} {{\n  }}\n" for i, p in
                  enumerate(["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]))
    put_file(MOD / rel, text)
    put_file(MOD / (rel + ".meta"), f'MetaFileClass {{\n Name "{{{guid}}}{rel}"\n Configurations {{\n{cfg} }}\n}}\n')
    return f"{{{guid}}}{rel}"


def num(x):
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


sys.path.insert(0, str(HERE))
import matt  # noqa: E402


@functools.lru_cache(None)
def loose(path):
    """Behöver Hierarchy på instansen, annars hänger saken kvar i luften när huset rivs (radhusets prov, NOTES.md): saknar den i hela
    baskedjan och är fönster, möbelrot, eget föremål, saknar fysik eller är SCR_DestructibleEntity. Två Hierarchy skadar."""
    t, own = "", "/SO_" in path
    p = path
    while p:
        f = MOD / p if (MOD / p).exists() else matt.get(p)
        if f is None:
            print("HIERARKI: hittar inte", p)
            break
        x = f.read_text(encoding="utf-8-sig", errors="replace")
        t += x + "\n"
        m = re.match(r'[^{]*"\{\w+\}([^"]+)"', x)
        p = m and m[1]
    if re.search(r"^  Hierarchy\b", t, re.M):
        return False
    return own or "/Windows/" in path or not re.search(r"^  RigidBody\b", t, re.M) or bool(re.search(r"^SCR_DestructibleEntity\b", t, re.M))


HIER = collections.Counter()


def child(cls, ref, key, pos, yaw=0.0, pitch=0.0, scale=None):
    s = f'  {cls} : "{ref}" {{\n   ID "{gid("ent:" + key)}"\n'
    if loose(ref.split("}", 1)[1]):
        s += f'   components {{\n    Hierarchy "{{{gid("hier:" + key)}}}" {{\n    }}\n   }}\n'
        HIER[ref.rsplit("/", 1)[1][:-3]] += 1
    s += f'   coords {" ".join(num(v) for v in pos)}\n'
    if yaw % 360 or pitch:
        s += f"   angles {pitch:g} {yaw % 360:g} 0\n"
    if scale:
        s += f"   scale {scale:g}\n"
    return s + "  }\n"


def rot(x, z, yaw):
    t = math.radians(yaw)
    return x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)


# ------------------------------------------------------------------ material (UV: 1 enhet = 2 m)
SD = "Assets/_SharedData/"
TEX = {
    "planks": ("{0ACA2159A24651D1}Wood/ST_WoodPlanks_01_BCR", "{32129ACB7B31034F}Wood/ST_WoodPlanks_01_NMO"),
    "floorpl": ("{1DADF5196CDE6B12}Wood/ST_WoodPlanks_Floor_01_BCR", "{25754E8BB5A9398C}Wood/ST_WoodPlanks_Floor_01_NMO"),
    "plaster": ("{9C568F5695FC2681}Plaster/ST_Plaster_Clean_White_01_BCR", "{A48E34C44C8B741F}Plaster/ST_Plaster_Clean_White_01_NMO"),
    "concrete": ("{029A84113517FD09}Concrete/ST_Concrete_Clean_01_BCR", "{3A423F83EC60AF97}Concrete/ST_Concrete_Clean_01_NMO"),
    "roof": ("{B742B8A2EC5827E7}Roof/ST_Roofing_Tiles_Ceramic_01_BCR", "{8F9A0330352F7579}Roof/ST_Roofing_Tiles_Ceramic_01_NMO"),
    "metal": ("{6390F3AA091C74E1}Metal/ST_MetalPaint_Mate_1m_BCR", "{E33A5A9E39D9E660}Metal/ST_MetalPaint_Mate_1m_NMO"),
}
for k, w in (("raw", "ST_WoodPlanks_02"),):
    TEX[k] = tuple(M["_tex"][f"{w}_{e}"] for e in ("BCR", "NMO"))
MATS = {
    "SO_Ladu_Panel": ("planks", "0.55 0.11 0.07 1", 1), "SO_Ladu_Plaster": ("plaster", "0.88 0.86 0.8 1", 1),
    "SO_Ladu_Trim": ("plaster", "0.86 0.85 0.8 1", 1), "SO_Ladu_Plinth": ("concrete", "0.6 0.59 0.56 1", 1),
    "SO_Ladu_Roof": ("roof", "0.75 0.42 0.34 1", 1), "SO_Ladu_Raw": ("raw", "0.62 0.55 0.46 1", 1),
    "SO_Ladu_Beam": ("raw", "0.45 0.36 0.27 1", 1), "SO_Ladu_Floor": ("concrete", "0.5 0.49 0.46 1", 1),
    "SO_Ladu_Loft": ("floorpl", "0.62 0.52 0.41 1", 1), "SO_Ladu_Metal": ("metal", "0.42 0.44 0.45 1", 2),
}


def tex(t):
    g, p = t.split("}", 1)
    return f"{g}}}{p if p.startswith('Assets/') else SD + p + '.edds'}"


xm = MOD / (XOB + ".meta")
xmeta = xm.read_text(encoding="utf-8") if xm.exists() else ""
eg = {n: g for g, n in re.findall(r'"\{([0-9A-F]{16})\}' + A + r'/Data/(SO_Ladu_\w+)\.emat"', xmeta)}
DM = "Assets/_SharedData/DetailMask/ST_"
PEEL, DIRTM = "{A3B4218CCE57A275}" + DM + "Paint_peeling_03_Mask1.edds", "{A074608E879A25CB}" + DM + "Dirt_01_Mask1.edds"
RUSTM, MUDM = "{2563D86FF583B1EF}" + DM + "Metal_Rust_01_Mask1.edds", "{816ABEBED1A52FF3}" + DM + "Mud_01_Mask.edds"
PLB = "Assets/_SharedData/Plaster/ST_Plaster_Bare_0"
BARE1 = ("{95E5751345993295}" + PLB + "1_BCR.edds", "{120DEBB9182433C8}" + PLB + "1_NMO.edds")
BARE2 = ("{6BE53556B0CB5ED9}" + PLB + "2_BCR.edds", "{6DEDE9B7814F5B0A}" + PLB + "2_NMO.edds")
RUST = ("{D9F47D76A9247FD3}Assets/_SharedData/Metal/ST_Metal_Rust_01_BCR.edds", "{E12CC6E470532D4D}Assets/_SharedData/Metal/ST_Metal_Rust_01_NMO.edds")
MOSS = ("{EF0F038286F1C5A2}Assets/_SharedData/Moss/ST_Moss_Green_01_BCR.edds", "{D7D7B8105F86973C}Assets/_SharedData/Moss/ST_Moss_Green_01_NMO.edds")
# material: (lager, texturer, färg, detaljmask, skärpa); lager 2 = maskens R, lager 3 = G
LAYERS = {"SO_Ladu_Plaster": [(2, BARE2, "0.66 0.62 0.5 1", PEEL, 4), (3, BARE1, "0.5 0.46 0.38 1", PEEL, 6)],
          "SO_Ladu_Floor": [(2, BARE2, "0.34 0.31 0.25 1", PEEL, 5)],
          "SO_Ladu_Metal": [(2, RUST, "0.6 0.5 0.42 1", RUSTM, 5)],
          "SO_Ladu_Roof": [(2, MOSS, "0.42 0.42 0.3 1", DIRTM, 5)]}
DIRT = {"SO_Ladu_Roof": 0.45, "SO_Ladu_Panel": 0.6, "SO_Ladu_Trim": 0.65, "SO_Ladu_Raw": 0.6, "SO_Ladu_Beam": 0.6, "SO_Ladu_Loft": 0.6}


def own_tex(kind):
    f = MOD / f"{A}/Data/SO_Ladugard_01_{kind}.edds.meta"
    return re.search(r'Name "([^"]+)"', f.read_text(encoding="utf-8-sig")).group(1) if f.exists() else None


MASK, VFX = own_tex("MASK"), own_tex("VFX")
for n, (t, col, tile) in MATS.items():
    if xmeta and n not in eg:
        print("MATERIAL SAKNAS i xob.meta:", n)
    if n not in eg:
        continue
    s = f'MatPBRMulti {{\n Color_1 {col}\n BCR_1 "{tex(TEX[t][0])}"\n NMO_1 "{tex(TEX[t][1])}"\n' \
        f' UVTransform_1 MatUVTransform "{{{gid("uvt:" + n)}}}" {{\n  TilingU {tile}\n  TilingV {tile}\n }}\n Metalness_1 0\n'
    if MASK and VFX:
        s += f' UVSrcGlobalMaps "UV set 2"\n MaskMap "{MASK}"\n VFXMap "{VFX}"\n'
        s += ' MudOpacity 0.95\n MudColor 0.2 0.155 0.095 1\n MudRoughness 1.5\n MudMetalness 0\n' \
             ' MudBCRMap "{AE37874A11911124}Assets/_SharedData/Dirt/ST_Mud_01_BCR.edds"\n' \
             f' MudNMOMap "{{96EF3CD8C8E643BA}}Assets/_SharedData/Dirt/ST_Mud_01_NMO.edds"\n MudMaskMap "{MUDM}"\n'
        s += f' DirtOpacity {DIRT.get(n, 0.75)}\n DirtLayerSharpness 2.8\n DirtColor 0.15 0.122 0.08 1\n DirtRoughness 1\n DirtMaskMap "{RUSTM}"\n'
        for k, (bc, nm), c2, dm, sh in LAYERS.get(n, []):
            s += f' Enabled_{k} 1\n Color_{k} {c2}\n BCR_{k} "{bc}"\n NMO_{k} "{nm}"\n MaskSharpness_{k} {sh}\n Mask_{k} "{dm}"\n Metalness_{k} 0\n'
    elif xmeta:
        print("SMUTSMASKER SAKNAS (importera texturerna först)")
    write(f"{A}/Data/{n}.emat", s + "}\n", "EMATResourceClass", eg[n])

# ------------------------------------------------------------------ egna redskap (redskap.py)
RA, RP = "Assets/Props/Nordic/Redskap", "Prefabs/Props/Nordic/Redskap"
RB = {"Spade": [-.093, .003, .014, .093, 1.19, .056], "Grep": [-.115, 0, .015, .115, 1.601, .09],
      "Hotjuga": [-.1, 0, .016, .1, 1.8, .087], "Skyffel": [-.185, -.016, .013, .185, 1.44, .081]}
RM = {"Tra": (TEX["raw"][0], TEX["raw"][1], "0.62 0.5 0.36 1"), "Plat": (TEX["metal"][0], TEX["metal"][1], "0.5 0.51 0.5 1"),
      "Stal": ("{D9F47D76A9247FD3}Metal/ST_Metal_Rust_01_BCR", "{E12CC6E470532D4D}Metal/ST_Metal_Rust_01_NMO", "0.5 0.44 0.4 1")}
for n, b in RB.items():
    rel = f"{RP}/SO_{n}_01.et"
    M["SO_" + n] = {"ref": f"{{{gid('res:' + rel)}}}{rel}", "b": b}
    f = MOD / f"{RA}/SO_{n}.xob.meta"
    if not f.exists():
        continue
    t = f.read_text(encoding="utf-8-sig")
    for g, mn, k in re.findall(r'AssignedMaterial "\{([0-9A-F]{16})\}' + RA + r'/Data/(SO_\w+_(Tra|Plat|Stal))\.emat"', t):
        bc, nm, col = RM[k]
        write(f"{RA}/Data/{mn}.emat", f'MatPBRMulti {{\n Color_1 {col}\n BCR_1 "{tex(bc)}"\n NMO_1 "{tex(nm)}"\n Metalness_1 0\n}}\n', "EMATResourceClass", g)
    xg = re.search(r'Name "\{([0-9A-F]{16})\}', t).group(1)
    write(rel, 'GenericEntity : "{10C26F96EF7A8CF5}Prefabs/Props/Core/Props_Base.et" {\n' + f' ID "{gid("id:redskap:" + n)}"\n components {{\n'
          f'  MeshObject "{{5872F0EB7FA40561}}" {{\n   Object "{{{xg}}}{RA}/SO_{n}.xob"\n  }}\n'
          '  RigidBody "{5872F0EB7DFB5A9D}" {\n   ModelGeometry 1\n   Static 1\n  }\n }\n}\n', "EntityPrefabResourceClass")

# ------------------------------------------------------------------ fönster och dörrar
M["SO_Station_Ytterdorr"] = {"ref": "{D17921489D14C0DA}Prefabs/Structures/Infrastructure/Nordic/Station/SO_Station_Ytterdorr.et", "b": [-1.03, -.114, -.039, 1.03, 2.48, .05]}       # spelets pardörr i plåt, slår utåt
MODEL = {"w72": "win_cowshed_e_130x72_1_B_white", "w142": "Win_cowshed_e_130x142_11_B_white", "door": "DoorSet_Cowshed_R_EXT_B",
         "gate": "DoorSet_Hayloft_01_woodgate_Base", "dgate": "SO_Station_Ytterdorr", "idoor": "DoorSet_Village_E_01_R_INT_ST_B"}
kids, checks, sweeps = [], [], []
sys.path.insert(0, str(HERE.parent / "dorrar")); import utat  # noqa: E402
for n, o in enumerate(I["openings"]):
    out = 0 if o["wall"][0] == "x" else (1 if o["c"] > 0 else -1)
    shift = 0.05 if o["kind"] == "window" else o["t"] / 2 - 0.10      # karmen nära utsidan
    c = o["c"] + out * shift
    y = o["y"] + (o["h"] / 2 if o["kind"] == "window" else 0)
    pos = (o["u"], y, c) if o["axis"] == "x" else (c, y, o["u"])
    kids.append(child("Building" if o["kind"] == "window" else "GenericEntity", M[MODEL[o["model"]]]["ref"], f"open{n}", pos, o["yaw"]))
    if o["wall"] == "x3.0":                                            # bladet slår in på logen i stället för tvärs över gången (issue #1)
        kids[-1] = utat.ladugard(kids[-1])        # egen dörrsats, skrivs av tools\skola\gen_skola.py
    if o["kind"] != "window":                                          # bladets slagyta på +Z-sidan
        r = {"gate": 2.25, "dgate": 1.01}.get(o["model"], 1.42)
        fx, fz = rot(0, -1 if o["wall"] == "x3.0" else 1, o["yaw"])
        a, b = sorted((c, c + (fx + fz) * r))
        w = o["w"] / 2
        sweeps.append((f"{o['model']} {o['wall']} {o['u']}", (o["u"] - w, o["u"] + w, a, b) if o["axis"] == "x" else (a, b, o["u"] - w, o["u"] + w)))

# ------------------------------------------------------------------ inredning


def probe_heights():
    """Uppmätta ythöjder ur probe_out.txt (M-rader): {id: [y uppifrån och ned]}."""
    f = TMP / "probe_out.txt"
    return {ln.split()[1]: [float(v) for v in ln.split()[2:]] for ln in f.read_text(encoding="utf-8").splitlines() if ln.startswith("M ")} if f.exists() else {}


HP = probe_heights()
_b = sorted(h for k, v in HP.items() if k.startswith("bank") for h in v[:1])
BENCH = F0 + (_b[len(_b) // 2] if _b else 0.90) + 0.003               # bänkskivans höjd
_h = sorted(v[1] for k, v in HP.items() if k.startswith("ho") and len(v) > 1)   # första träffen (0.601) är kollisionslådans lock
HO = F0 + (min(_h) if _h else 0.40) + 0.05                            # strax över botten, så att högen möter de sneda sidorna
print(f"bänk {BENCH:.3f} ho {HO:.3f} (mätt: {bool(_b)}, {bool(_h)})")
FB_Y = F0 + 0.05                                                      # foderbordets yta
items, foot = [], []          # foot: (namn, x0, x1, z0, z1, y0, y1)


def fp(name, x, z, yaw, s=1.0):
    b = M[name]["b"]
    q = [rot(a * s, c * s, yaw) for a in (b[0], b[3]) for c in (b[2], b[5])]
    return x + min(p[0] for p in q), x + max(p[0] for p in q), z + min(p[1] for p in q), z + max(p[1] for p in q)


def put(name, x, z, yaw=0.0, y=F0, mode="mid", s=1.0, raw=False, block=True, pitch=0.0):
    """mode "mid": (x, z) = mitten; "wall": (x, z) = punkt på väggytan, yaw = väggens inåtriktning. raw: y utan bottenjustering."""
    b = M[name]["b"]
    rx, rz = rot((b[0] + b[3]) / 2 * s, (b[2] - 0.01 if mode == "wall" else (b[2] + b[5]) / 2) * s, yaw)
    ox, oz = x - rx, z - rz
    oy = y if raw else y - b[1] * s
    items.append(child("GenericEntity", M[name]["ref"], f"furn{len(items)}:{name}", (ox, oy, oz), yaw, pitch, None if s == 1 else s))
    f = (name, *fp(name, ox, oz, yaw, s), max(y, oy + b[1] * s), oy + b[4] * s)
    if block:
        foot.append(f)
    return f


# fähus: hö på foderborden framför båsen, hö i några bås
for s in (-1, 1):
    for x in (-6.0, -3.0, 0.0):
        put("HayPile_01", x + .35, s * 1.31, 90 + x * 40, FB_Y, s=0.17, raw=True, block=False)
    for x, q in ((-6.94, 20), (-3.56, 75), (-1.31, 200), (0.94, 130)):
        put("HayPile_01", x, s * 2.35, q * s, F0 + 0.06, s=0.26, raw=True, block=False)
put("RakeManure_01", 2.89, 4.15, 270, mode="wall")
put("Broom_01", 2.89, 3.35, 270, mode="wall")
put("Bucket_01", -0.28, 2.12, 35, F0 + 0.06)                      # hinkarna står i tomma bås, inte i gången (issue #8)
put("Bucket_02", -4.60, 2.05, 0, F0 + 0.06)
# mjölkrum (SV): diskho under fönstret, kannor, plåtskåp, frys
put("Sink_01", -11.0, -4.7, 0, F0, "wall", raw=True)
for x, z in ((-12.47, -4.46), (-12.07, -4.46), (-12.47, -4.06), (-12.07, -4.06)):
    put("MilkCan_01", x, z, 0 if x < -12.2 else 90)
put("CabinetMetal_01_Base", -11.95, -1.18, 180, mode="wall")
put("Freezer_01", -11.07, -1.18, 180, mode="wall")
put("Bucket_01", -10.2, -4.4)
# foderkammare (NV): säckar, våg, lår
put("SackUniversal_01_Pile", -11.92, 3.68, 90, F0 - 0.09)
put("CrateWooden_01_base", -10.2, 4.24, 90)
put("WeighingScale_01_green", -10.95, 1.51, 90)
put("SackTruck_01", -9.62, 1.49, 270)
# Balarnas mått utan löst strå (läst ur modellen): stor 0.03 till 1.12, liten 0.08 till 0.44. Gränslådan räknar med strået och ger glapp.
BIG, SMALL, SUNK = 1.10, 0.36, 0.07        # stapelhöjd stor/liten, och hur långt en liten bales origo sänks under golvet
# loge: arbetsbänk, småbalar, däck, skottkärra; lådor under trappans avsats
put("Workbench_01", 12.7, 0.6, 270, mode="wall")
for x, z in ((12.2, -4.1), (12.2, -3.0), (11.3, -4.1)):
    put("HayBale_01_square_small", x, z, 0, F0 - SUNK, raw=True)
put("TireTractor_01_single", 11.98, 4.012, 0)
put("TireTractor_01_single", 11.97, 3.99, 40, F0 + 0.36, block=False)
put("Wheelbarrow_01", 10.8, -1.6, 0)
put("BoxWooden_01", 3.45, 4.4, 0)
put("BoxWooden_01", 3.46, 3.95, 8)
put("Jerrycan_01", 3.75, 3.3, 20)
put("Pallet_01", 3.8, -4.2, 90)
put("SackUniversal_01_Pile", 3.8, -4.2, 0, F0 + 0.13, s=0.55, block=False)
# skulle: storbalar mellan stolparna (3 cm upp: strået når 0.36 m under origo i mitten och bjälklaget är 0.25), löst hö
for s in (-1, 1):
    for x in (-7.75, -3.25):
        put("HayBale_01_square_big", x, s * 3.80, 90, LOFT + 0.03, raw=True)
put("HayBale_01_square_big", -7.7, 3.50, 90, LOFT + BIG, raw=True, block=False, s=0.82)
put("HayBale_01_square_big", 1.1, -3.80, 90, LOFT + 0.03, raw=True)
for x, z, q in ((-11.4, 3.3, 0), (-5.4, 1.9, 90), (-11.3, -2.9, 180)):
    put("HayPile_01", x, z, q, LOFT, raw=True, s=0.65)
for x, z in ((0.3, 2.9), (0.3, 4.05), (1.25, 2.9)):
    put("HayBale_01_square_small", x, z, 0, LOFT - SUNK, raw=True)
put("Bucket_02", 2.4, -2.4, 0, LOFT)

# ---- pynt: redskap och tillbehör i varje rum
HANG = F0 + 0.35                                                      # hängda redskap: nederkantens höjd
# fähusets östra vägg: grepar, spade och skyffel på rad vid ytterväggen, fler hinkar och foder i hoarna
for n, z in (("SO_Grep", -3.80), ("SO_Skyffel", -4.15), ("SO_Spade", -4.48)):
    put(n, 2.9, z, 270, HANG, "wall")
put("SO_Grep", 2.9, 2.95, 270, HANG, "wall")
put("Wheelbarrow_01", 4.72, 0.9, 0)                                 # på logen, längs trappans räcke
for s in (-1, 1):
    for x in (-6.7, -5.4, -3.6, -2.3, -0.7, 0.6):
        put("HayPile_01_green" if x in (-5.4, -0.7) else "HayPile_01", x, s * 1.31, 90 + x * 9, FB_Y, s=0.16, raw=True, block=False)
put("Bucket_02", -0.10, -2.08, 10, F0 + 0.06)
put("Bucket_01", -2.50, -2.15, 80, F0 + 0.06)
# korridormynningen |z| < 1.06 är öppen: väggens yta mot fähuset är x = -9.24 och finns bara utanför den (dörrarna börjar vid |z| 2.09)
put("FireExtinguisher_01", -9.24, 1.35, 90, F0 + 0.9, "wall")
put("LampKerosene_01_blue", -9.11, -1.635, 90, 1.50 + 0.04, block=False)   # skivans ovansida är 0.038 över hyllans underkant
# mjölkrum: hylla med kärl, pall, klocka, rockhängare, vattenkanna
put("Shelf_01", -9.37, -1.635, 270, 1.70, "wall")
put("Stool_02", -10.3, -1.48, 25)
put("WateringCan_01", -9.75, -4.32, 180)
put("BasketWicker_01", -12.35, -3.35, 0)
# foderkammare: öppen foderlåda, plåtfat, skyffel, korg, fler säckar
put("BarrelMetal_01_blue_open", -12.27, 2.10, 0)
put("SO_Skyffel", -12.7, 1.50, 90, HANG + 0.25, "wall")
# loge, östra gaveln: arbetsbänk med skruvstycke, verktygslåda, radio och fotogenlampa; verktyg och hjul på väggen
put("ToolRack_01_tool_02", 12.7, 0.55, 270, 2.62 - 0.42, "wall", block=False)
for n, dx, z, q in (("ToolBox_01_red", -0.30, 1.35, 270), ("RadioSmall_01_red", -0.22, 0.75, 265), ("LampKerosene_01_green", -0.25, 0.25, 0), ("PaintCan_01", -0.3, -0.15, 0)):
    put(n, 12.7 + dx, z, q, BENCH, block=False)
M["SO_Foto_Algen"] = {"ref": "{B42EF5F580369A48}Prefabs/Props/Decorations/Rekvisita/SO_Foto_Algen.et", "b": [-.078, 0, -.045, .083, .207, .037]}
put("SO_Foto_Algen", 12.55, 1.02, 270, BENCH, block=False)            # bordstavla på arbetsbänken
put("Stool_01", 11.95, -0.95, 0)
# norra väggen öster om porten: hötjugor, grep, lie; vagnshjul mot väggen
for n, x in (("SO_Hotjuga", 10.45), ("SO_Hotjuga", 10.72), ("SO_Grep", 11.05)):
    put(n, x, 4.7, 180, F0 + (0.35 if n == "SO_Grep" else 0.2), "wall")
put("Scythe_01", 5.25, 4.7, 180, F0 + 0.3, "wall")
put("SO_Spade", 4.75, 4.7, 180, HANG, "wall")
put("RakeManure_01", 12.69, -1.95, 270, mode="wall")
# södra väggen väster om porten: oljefat, dunk, kabelrulle; vedkubb med ved i nordost
put("BarrelMetal_01_rust", 5.42, -4.29, 0)
put("Broom_01", 3.1, -3.55, 90, mode="wall")
put("LogChopping_01", 11.05, 2.75, 0)
put("WoodKindling_01", 11.72, 2.75, 90)
put("FishingRope_01", 11.95, 3.98, 30, F0 + 0.72, block=False)
# höbalar: staplar på logen och skullen
for x, z, k, q in ((12.2, -4.1, 1, 3), (12.2, -3.0, 1, -4), (11.3, -4.1, 1, 5)):
    put("HayBale_01_square_small", x, z, q, F0 - SUNK + SMALL * k, raw=True, block=False)
put("HayBale_01_square_small", 12.2, -3.6, 88, F0 - SUNK + 2 * SMALL, raw=True, block=False)
for x, z, k, q in ((0.3, 2.9, 1, 4), (0.3, 4.05, 1, -3), (1.25, 2.9, 1, 86), (0.3, 3.45, 2, 5), (-0.65, 4.05, 0, 0)):
    put("HayBale_01_square_small", x, z, q, LOFT - SUNK + SMALL * k, raw=True, block=k == 0)
put("SO_Hotjuga", -12.7, 1.35, 90, LOFT + 0.15, "wall")
put("SO_Hotjuga", -12.7, -1.35, 90, LOFT + 0.15, "wall")
# belysning
for x, z, q in ((-5.2, 0, 0), (-0.8, 0, 0), (-5.2, 4.2, 0), (-0.8, 4.2, 0), (-5.2, -4.2, 0), (-0.8, -4.2, 0), (-11.0, -2.8, 90), (-11.0, 2.8, 90)):
    put("LampFluorescent_01", x, z, q, CEIL, raw=True, block=False)
for x in (4.9, 11.4):
    put("LampIndustrial_02", x, 0, 0, 7.10 - 1.427, raw=True, block=False)
# hyllan som fotogenlampan i fähuset står på; sist, så att de andra sakerna behåller sina ID
put("Shelf_01", -9.24, -1.635, 90, 1.50, "wall", block=False)
put("LightWall_01", -7.2, -5.0, 180, 2.35, "wall", raw=True, block=False)
put("LightWall_01", 5.45, -5.0, 180, 3.0, "wall", raw=True, block=False)
put("LightWall_01", 5.45, 5.0, 0, 3.0, "wall", raw=True, block=False)
# utvändigt: mjölkkannor på bryggan vid mjölkrummet
for x in (-9.75, -10.25):
    put("MilkCan_01", x, -5.45, 0, 0.0)

put("ManurePile_01", -5.5, 8.6, 0, 0.0, raw=True)                     # gödselstaden bakom fähuset
put("Wheelbarrow_01", 0.4, 7.2, 60, 0.0)
put("SO_Grep", 0.55, 5.0, 0, 0.12, "wall")
put("SO_Spade", 0.95, 5.0, 0, 0.12, "wall")
put("HayBale_01", 14.6, 2.6, 90, 0.0, raw=True)                       # rundbalar vid östra gaveln
put("HayBale_01", 14.65, 0.5, 90, 0.0, raw=True)
put("HayBale_01", 14.6, -1.7, 90, 0.0, raw=True)
put("PlowWreck_01", 14.9, -4.6, 15, 0.0, raw=True)
put("Trough_01", -4.0, -5.75, 90, 0.0)
put("WaterTank_01_v1", -15.2, 4.6, 0, 0.0, raw=True)
put("LadderWooden_01_Long", 3.75, -5.0, 180, 0.1, "wall")
put("BenchWooden_03", -11.7, -5.35, 180, 0.0)
put("Pallet_01_Pile", 12.0, -5.8, 90, 0.0)

# tavlor och affischer (ram: x0 y0 z0 x1 y1 z1)
FB = {"Big_01": (-.5, -.35, 0, .5, .27, .052), "Big_02": (-.275, -.385, -.045, .275, .385, .001), "Small_01": (-.2, -.3, 0, .2, .3, .03),
      "Small_02": (-.325, -.225, 0, .325, .225, .03), "A1": (-.297, -.421, 0, .297, .421, 0), "A3": (-.148, -.21, 0, .148, .21, 0)}
A3 = {"Affisch_Kraftskiva", "Affisch_Allemansratten", "Affisch_Loppis", "Affisch_Fika"}


def hang(name, x, z, yaw, yc):
    kind = "Tavlor" if name.startswith("Tavla") else "Rekvisita"
    f = MOD / f"Prefabs/Props/Decorations/{kind}/SO_{name}.et"
    g = re.search(r'Name "\{([0-9A-F]{16})\}', (f.parent / (f.name + ".meta")).read_text(encoding="utf-8")).group(1)
    fr = re.search(r"Painting((?:Big|Small)_\d\d)_base", f.read_text(encoding="utf-8")).group(1) if kind == "Tavlor" else ("A3" if name in A3 else "A1")
    b = FB[fr]
    rx, rz = rot((b[0] + b[3]) / 2, b[2] - 0.005, yaw)
    items.append(child("GenericEntity", f"{{{g}}}Prefabs/Props/Decorations/{kind}/SO_{name}.et", "bild:" + name,
                       (x - rx, yc - (b[1] + b[4]) / 2, z - rz), yaw))
    hw, hh = (b[3] - b[0]) / 2, (b[4] - b[1]) / 2
    alongx = yaw % 180 == 0
    u, c = (x, z) if alongx else (z, x)
    hit = [o["wall"] for o in I["openings"] if (o["axis"] == "x") == alongx and abs(o["c"] - c) < 0.4 and abs(o["u"] - u) < o["w"] / 2 + hw + 0.15
           and o["y"] - 0.15 < yc + hh and yc - hh < o["y"] + o["h"] + 0.15]
    d = rot(0, 1, yaw)
    for nm, x0, x1, z0, z1, y0, y1 in foot:                            # möbler framför bilden
        if y0 < yc + hh and y1 > yc - hh and x0 < x + d[0] * .3 + (hw if alongx else .05) and x1 > x - (hw if alongx else .05) \
                and z0 < z + d[1] * .3 + (.05 if alongx else hw) and z1 > z - (.05 if alongx else hw):
            hit.append(nm)
    checks.append((f"{name} på hel, fri vägg {hit or ''}", not hit))


hang("Tavla_Small_BonadMorgonstund", -10.6, -1.18, 180, 1.85)
hang("Affisch_Fika", -12.7, -1.85, 90, 1.75)
hang("Affisch_Allemansratten", -9.7, 4.7, 180, 1.95)
hang("Affisch_Loppis", 12.7, -0.45, 270, 1.75)
hang("Affisch_Dansband", 12.7, -1.35, 270, 1.75)
hang("Affisch_Norrland", 3.1, -4.1, 90, 1.95)

# ------------------------------------------------------------------ kontroller: krockar, slagytor, gångvägar
BLK = [(t, x0, x1, z0, z1, y0, y1) for x0, y0, z0, x1, y1, z1, t in I["solids"] if t not in ("golv", "tak", "ramp", "avsats")]
ov = lambda a, b, m=0.02: a[1] < b[2] - m and b[1] < a[2] - m and a[3] < b[4] - m and b[3] < a[4] - m and a[5] < b[6] - m and b[5] < a[6] - m   # noqa: E731
for i, f in enumerate(foot):
    hit = [g[0] for g in foot[i + 1:] if ov(f, g)] + [b[0] for b in BLK if ov(f, b, 0.03)]
    checks.append((f"{f[0]} ({(f[1] + f[2]) / 2:.1f} {(f[3] + f[4]) / 2:.1f}) krockar inte {hit or ''}", not hit))
for n, (x0, x1, z0, z1) in sweeps:
    r = ("", x0, x1, z0, z1, F0 + 0.1, F0 + 2.3)
    hit = [f[0] for f in foot if ov(r, f)] + [b[0] for b in BLK if ov(r, b, 0.16)]
    checks.append((f"slagyta {n} fri {hit or ''}", not hit))


def reach(level, start, goals, label, extra=()):
    """Gångväg för 90 cm bred person (rutnät 5 cm, hinder uppblåsta 45 cm; smal passage 80 cm accepteras inte)."""
    G, R, X, Z = 0.05, 0.45, 12.7, 4.7
    ob = [b[1:5] for b in foot + BLK if b[5] < level + 1.8 and b[6] > level + 0.12] + list(extra)
    nx, nz = int(2 * X / G), int(2 * Z / G)
    free = [[True] * nz for _ in range(nx)]
    doorcells = [(o["c"], o["u"], o["w"] / 2) for o in I["openings"] if o["model"] == "idoor"] if level < 1 else []
    for x0, x1, z0, z1 in ob + [(-99, -X, -9, 9), (X, 99, -9, 9), (-99, 99, -9, -Z), (-99, 99, Z, 9)]:
        for i in range(max(0, int((x0 - R + X) / G)), min(nx, int((x1 + R + X) / G) + 1)):
            for k in range(max(0, int((z0 - R + Z) / G)), min(nz, int((z1 + R + Z) / G) + 1)):
                free[i][k] = False
    c = lambda p: (int((p[0] + X) / G), int((p[1] + Z) / G))           # noqa: E731
    a = c(start)
    seen, q = {a}, collections.deque([a])
    checks.append((f"{label}: start fri", free[a[0]][a[1]]))
    while q:
        i, k = q.popleft()
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (i + d[0], k + d[1])
            if 0 <= n[0] < nx and 0 <= n[1] < nz and n not in seen and free[n[0]][n[1]]:
                seen.add(n)
                q.append(n)
    for gn, g in goals:
        checks.append((f"{label} -> {gn} (90 cm)", c(g) in seen))


reach(F0, (-8.35, -4.2), [("foderbordet", (-3, 0)), ("västra dörren", (-12.2, 0)), ("norra gången", (-3, 3.9)), ("södra gången", (-3, -3.9)),
                          ("mjölkrummet", (-10.6, -2.8)), ("foderkammaren", (-10.6, 2.8)), ("logen", (8, 0)), ("trappans fot", (3.68, -2.4)),
                          ("södra porten", (8, -4.0)), ("norra porten", (8, 4.0)), ("arbetsbänken", (11.0, 0.6))], "ytterdörr söder")
# gången mellan båsens östra ände och väggen mot logen: omvägarna västerut är stängda, så vägen måste gå just här (issue #8)
reach(F0, (2.2, -3.95), [("mitten", (2.2, 0)), ("norra gången", (2.2, 3.85))], "gången längs mellanväggen", extra=[(-12.7, 1.0, -4.7, 4.7)])
reach(LOFT, (2.4, 3.9), [("skullens mitt", (-3, 0)), ("västra gaveln", (-12.2, 0))], "trappans topp",
      extra=[(3.0, 3.1, -4.7, 2.95), (3.1, 12.7, -4.7, 4.7)])
bad = [t for t, ok in checks if not ok]
(HERE / "ladugard_kontroll.txt").write_text("\n".join(f"{'OK ' if ok else 'FEL'} {t}" for t, ok in checks) + "\n", encoding="utf-8")
print(f"kontroller: {len(checks) - len(bad)}/{len(checks)} OK, {len(items)} föremål, {len(kids)} fönster/dörrar")
for t in bad:
    print("  FEL", t)

# ------------------------------------------------------------------ prefabs, lager, bilder
if eg:
    sys.path.append(str(HERE.parent / "feedback")); import grasskydd          # inget gräs genom golvet
    fr = write(f"{P}/Furniture/SO_Ladugard_01_furniture.et", 'GenericEntity : "{28411B0C79460DF8}Prefabs/Structures/Core/BuildingFurniture_base.et" {\n'
               f' ID "{gid("id:furn")}"\n {{\n{"".join(items)}{grasskydd.barn("SO_Ladugard_01")} }}\n}}\n', "EntityPrefabResourceClass")
    kids.append(child("GenericEntity", fr, "furnchild", (0, 0, 0)))
    xg = re.search(r'Name "\{([0-9A-F]{16})\}', xmeta).group(1)
    # ruinen (ruin.py): läggs på plats av rivningen och ligger kvar
    rm = MOD / XOB.replace("_01.xob", "_01_Ruin.xob.meta")
    effects = ""
    if rm.exists():
        rt = rm.read_text(encoding="utf-8-sig")
        rmat = {n: g for g, n in re.findall(r'AssignedMaterial "\{([0-9A-F]{16})\}' + A + r'/Data/(SO_Ladu_\w+)\.emat"', rt)}
        fel = {n for n, g in rmat.items() if eg.get(n) != g}
        print("RUIN material", len(rmat), "avvikande:", sorted(fel) or "inga")
        rg = re.search(r'Name "\{([0-9A-F]{16})\}', rt).group(1)
        ruin = write(f"{P}/Dst/SO_Ladugard_01_Ruin.et", f'''StaticModelEntity : "{{A7C1BCA45681EB56}}Prefabs/Structures/Core/BuildingRuin_base.et" {{
 ID "{gid("ent:ruin")}"
 components {{
  MeshObject "{{5CAE9B8B9983D35F}}" {{
   Object "{{{rg}}}{XOB.replace("_01.xob", "_01_Ruin.xob")}"
  }}
 }}
}}
''', "EntityPrefabResourceClass")
        effects = f'''    SCR_TimedPrefab Prefab_Ruins_01 {{
     m_bPersistent 1
     m_sRuinsPrefab "{ruin}"
    }}
'''
        print("RUIN", ruin)
    else:
        print("RUIN saknas än (importen inte gjord)")
    ref = write(f"{P}/SO_Ladugard_01.et", f'''SCR_DestructibleBuildingEntity : "{{A43A100E3C377DB2}}Prefabs/Structures/Core/Building_Base.et" {{
 ID "{gid("id:ladugard")}"
 components {{
  MeshObject "{{506EDA9D46FC6C06}}" {{
   Object "{{{xg}}}{XOB}"
   LODFactors {{
    500 75 3
   }}
  }}
  RigidBody "{{506EDA9CBE1B57FF}}" {{
   ModelGeometry 1
   Static 1
  }}
  SCR_DestructibleBuildingComponent "{{{gid("cmp:dst")}}}" : "{{CBF503591C054345}}Prefabs/Structures/Core/Destruction/DestructibleBuildingComponent_Brick_Large.ct" {{
   m_aEffects {{
{effects}   }}
  }}
 }}
 {{
{"".join(kids)} }}
}}
''', "EntityPrefabResourceClass")
    print("PREFAB", ref)
    S = TMP / "site.json"
    if S.exists():
        x, z, y = json.loads(S.read_text())
        put_file(MOD / "Worlds/SO_Test_GM_Layers/ladugard.layer", riktning.lager(f'SCR_DestructibleBuildingEntity SO_LADUGARD : "{ref}" {{\n coords {num(x)} 0 {num(z)}\n}}\n'))
        sh = [("U_sydvast", (-23, 6, -21), (0, 4, 0)), ("U_nordost", (22, 6, 21), (0, 4, 0)), ("U_soder", (3, 3, -21), (1, 4, 0)), ("U_port", (8, 1.8, -10.5), (7.6, 2.4, 0)),
              ("U_dorr", (-6.4, 1.8, -9), (-8.8, 1.6, -4)), ("U_gavel", (-22, 5, 2), (0, 4.6, 0)), ("U_100m", (-60, 12, -80), (0, 3, 0)),
              ("I_foderbord", (2.6, 1.75, 0.2), (-9, 1.0, -.3)), ("I_bas", (-8.4, 1.75, -4.1), (0, .7, -1)), ("I_mjolkrum", (-9.7, 1.8, -1.3), (-12, .9, -4)),
              ("I_foder", (-9.7, 1.8, 1.4), (-12, .8, 4)), ("I_loge", (12.1, 1.9, -1.8), (3, 2.7, 2)), ("I_logeost", (3.7, 1.9, -2.6), (12.7, 1.6, .6)),
              ("I_skulle", (-12.2, 4.9, -.6), (3, 4.2, 1)), ("I_skulle2", (2.4, 4.9, 3.9), (-10, 4.0, -1)), ("I_trappa", (6.6, 1.9, -4), (3.4, 2, 1.5)),
              ("U_godsel", (3.5, 3.0, 14), (-5, .6, 6)), ("U_rundbal", (21, 2.2, -8), (13.5, 1.2, 0)), ("I_bank", (10.2, 1.9, 1.2), (12.7, 1.4, .4)),
              ("I_redskap", (.6, 1.75, -3.9), (2.9, 1.2, -4.0)), ("I_norrvagg", (8.6, 1.8, 2.2), (11.4, 1.2, 4.6))]
        L_ = []
        for n, c, t in sh:
            d = [t[k] - c[k] for k in range(3)]
            ln = math.sqrt(sum(v * v for v in d))
            L_.append(f"{n}|{x + c[0]:.2f} {y + c[1]:.2f} {z + c[2]:.2f}|" + " ".join(f"{v / ln:.3f}" for v in d))
        (TMP / "shots.txt").write_text("\n".join(L_) + "\n", encoding="utf-8")
        # spelprov: gångvägar (kula, radie 0.30, 1 m över golvet) genom öppna dörrar, bilder i spelläge, sprängning sist
        g, sk = F0 + 1.0, LOFT + 1.0
        W = [("sydport", (8, 1.2, -9), (8, g, -3)), ("genomkorning", (8, g, -3), (8, 1.2, 9)), ("ytterdorr", (-8.35, 1.2, -8), (-8.35, g, -4.0)),
             ("vastdorr", (-16, 1.2, 0), (-10, g, 0)), ("foderbord", (-9, g, 0), (2.2, g, 0)), ("mjolkrum", (-8.4, g, -2.8), (-10.6, g, -2.8)),
             ("foderkammare", (-8.4, g, 2.8), (-10.6, g, 2.8)), ("loge_dorr", (2.2, g, -2.6), (5.5, g, -2.6)), ("sodra_gangen", (-8, g, -3.95), (2, g, -3.95)),
             ("norra_gangen", (-8, g, 3.95), (2, g, 3.95)), ("skulle", (2.0, sk, 0), (-12, sk, 0))]
        T_ = [f"W {n} " + " ".join(num(v) for v in a + b) for n, a, b in W]
        for n, c, t in sh:
            if n in ("U_sydvast", "U_port", "I_foderbord", "I_bas", "I_mjolkrum", "I_loge", "I_bank", "I_skulle"):
                d = [t[k] - c[k] for k in range(3)]
                ln = math.sqrt(sum(v * v for v in d))
                T_.append(f"C {n} " + " ".join(num(v) for v in c) + " " + " ".join(num(v / ln) for v in d))
        cam = next(v for v in T_ if v.startswith("C U_sydvast"))
        (TMP / "ladugardtest.txt").write_text("\n".join(T_ + [cam.replace("U_sydvast", "fore"), "B"]) + "\n", encoding="utf-8")
        print("lager och", len(L_), "bilder, tomt", x, z, y)
print("Hierarchy på:", dict(HIER))
GF.write_text(json.dumps(guids, indent=1, sort_keys=True), encoding="utf-8")
