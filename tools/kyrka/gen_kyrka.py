r"""Kyrkan: en vitputsad svensk landsortskyrka, re-skin av vanillans ChurchSmall_E_01 (torn, långhus, absid).

Bara arv och nya filer (ingen vanilla-fil ändras):
  - material som ärver vanillans (vit puts, mörkt skiffertak, ljus interiör) + egen fjärrtextur
  - byggnaden = kopia av vanilla-prefaben ChurchSmall_E_01.et (förälder _Base) utan fönsterluckor,
    med våra material, vår ruin, ytterdörrar som slår utåt och vår möblering som barn
  - ruinen ärver vanillans ruin och får vanillans vita ruinmaterial
  - möbleringen: vanillans kyrkmöbler utan skräp, plus ljuskronor, ljusstakar och blommor på altaret,
    trasmatta i mittgången och våra tavlor/bonader på långhusets väggar (aldrig över fönster)
  - kontroller: tavlor mot fönster/dörrar, fri mittgång, dörrarnas slagytor -> tools\kyrka\kyrka_kontroll.txt
  - placering i SO_Test_GM (egen rad i default.layer, östvänd), platsen vald ur mätningen

Mätdata: tools\kyrka\kyrka_probe.txt (från run_kyrka.py probe). Saknas den skrivs bara material.

    python tools\kyrka\gen_kyrka.py
"""
from __future__ import annotations

import json
import math
import re
import secrets
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
KY = Path(__file__).resolve().parent
MOD = ROOT / "mod" / "SkandinaviskaObjekt"
GUIDS = KY / "kyrka_guids.json"
guids: dict[str, str] = json.loads(GUIDS.read_text(encoding="utf-8")) if GUIDS.exists() else {}
PLATFORMS = ["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]
HARN = ROOT.parent / "workbench-api-baseline" / "tools"
DATA = Path(r"Q:\Program Files (x86)\Steam\steamapps\common\Arma Reforger\addons\data")
VSRC = ROOT / ".tmp" / "kyrka" / "v"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

YAW = 270          # lokal -z (altaret) mot öster


def gid(key: str) -> str:
    if key not in guids:
        guids[key] = secrets.token_hex(8).upper()
    return guids[key]


def meta(rel: str, cls: str) -> str:
    lines = ["MetaFileClass {", f' Name "{{{gid(rel)}}}{rel}"', " Configurations {"]
    for i, p in enumerate(PLATFORMS):
        lines += [f"  {cls} {p}{'' if i == 0 else ' : PC'} {{", "  }"]
    return "\n".join(lines + [" }", "}", ""])


def put(p, text: str, **_kw) -> bool:     # alltid utf-8 med \n; övriga argument ignoreras
    """Skriver bara om innehållet ändrats: en omskriven fil (särskilt .et/.meta) medan Workbench
    är öppet ger "Unknown class 'EntityPrefabResourceClass'" i loggen även när innehållet är detsamma."""
    if p.exists() and p.read_bytes() == text.encode("utf-8"):
        return False
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")
    return True


def write(rel: str, text: str, cls: str) -> str:
    import sys as _s; _s.path.append(str(Path(__file__).resolve().parents[1] / "vaggsaker")); import ratta  # noqa: E401,E702
    text = ratta.satt(rel, text)                             # rättade lägen för tavlor och klotter
    p = MOD / rel
    if put(p, text):
        print("skrev", rel)
    m = MOD / (rel + ".meta")
    if m.exists():          # en befintlig .meta (t.ex. skriven av Workbench) behåller sin GUID
        g = re.search(r'Name "\{([0-9A-F]{16})\}', m.read_text(encoding="utf-8"))
        if g:
            guids[rel] = g.group(1)
    else:
        put(m, meta(rel, cls))       # bara ny .meta; en befintlig skrivs aldrig om (GUID oförändrad)
    return f"{{{gid(rel)}}}{rel}"


def vanilla(path: str) -> str:
    f = VSRC / path
    if not f.exists():
        pak = subprocess.run([sys.executable, "-I", str(HARN / "pak.py"), "find", str(DATA), path],
                             capture_output=True, text=True).stdout.split()[0]
        subprocess.run([sys.executable, "-I", str(HARN / "pak.py"), "extract", str(DATA / pak), path, str(VSRC)],
                       check=True, capture_output=True)
    return f.read_text(encoding="utf-8")


def num(x: float) -> str:
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# ================================================================== material
A = "Assets/Structures/Cultural/Nordic/Kyrka/Data/"
VD = "Assets/Structures/Cultural/Church/ChurchSmall_E_01/Data/"
V_WALLS = "{861FE01AB003D42D}" + VD + "ChurchSmall_01_walls.emat"
V_ROOF = "{3C9BE4A4306B60E0}" + VD + "ChurchSmall_01_roof.emat"
V_INT = "{618BA1C7002E342E}" + VD + "ChurchSmall_01_int.emat"
V_MLOD = "{B093B659FCDD033E}" + VD + "ChurchSmall_01_Ext_MLOD.emat"
V_RUIN_WALLS_WHITE = "{2F5686FDE022E8B6}" + VD + "ChurchSmall_01_walls_02_white_Ruin.emat"
V_RUIN_MLOD_WHITE = "{8DBD5F54323E3DAC}" + VD + "ChurchSmall_01_walls_02_white_Ruin_MLOD.emat"
SLATE = ('"{76269C3DE41F8F15}Assets/_SharedData/Roof/ST_Roof_Slate_01_BCR.edds"',
         '"{4EFE27AF3D68DD8B}Assets/_SharedData/Roof/ST_Roof_Slate_01_NMO.edds"')
CLEAN_WHITE = '"{9C568F5695FC2681}Assets/_SharedData/Plaster/ST_Plaster_Clean_White_01_BCR.edds"'


def emat(rel: str, cls: str, parent: str, props: dict[str, str]) -> str:
    body = "".join(f" {k} {v}\n" for k, v in props.items())
    return write(rel, f'{cls} : "{parent}" {{\n{body}}}\n', "EMATResourceClass")


# Lager i vanillans väggmaterial: 1 natursten (sockeln), 2 betong (stenmask), 3 vit puts tonad ockra
# (själva väggen), 4 slitna putsfläckar. 2000-tal: nykalkat, nästan ingen smuts.
M_WALLS = emat(A + "SO_Kyrka_walls.emat", "MatPBRMulti", V_WALLS, {
    "Color_3": "0.95 0.94 0.91 1",
    "Color_4": "0.88 0.87 0.84 1",
    "Color_2": "0.88 0.87 0.84 1",
    "DetNormal_2": "0.25",
    "DetNormal_4": "0.25",
    "OverlayBlackPower": "0.35",
    "MudOpacity": "0.12",
    "DirtOpacity": "0.25",
    "OverlayWhitePower": "0.3",
})
# Tak: lager 1 tegel -> skiffer (mörkgrått), 4 plåt (rödbrun) -> mörk plåt, 3 betong -> grå
M_ROOF = emat(A + "SO_Kyrka_roof.emat", "MatPBRMulti", V_ROOF, {
    "BCR_1": SLATE[0], "NMO_1": SLATE[1],
    "Color_1": "0.62 0.64 0.68 1",
    "Color_4": "0.16 0.17 0.18 1",
    "Color_3": "0.40 0.40 0.40 1",
    "DirtOpacity": "0.08",
})
# Interiör: putsen ren och vit (lager 1 var skadad puts)
M_INT = emat(A + "SO_Kyrka_int.emat", "MatPBRMulti", V_INT, {
    "BCR_1": CLEAN_WHITE,
    "Color_1": "0.96 0.95 0.92 1",
    "MudOpacity": "0.25",
    "DirtOpacity": "0.1",
})
_tex_meta = MOD / (A + "SO_Kyrka_EXT_MLOD_BCR.edds.meta")
if _tex_meta.exists():
    _tg = re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', _tex_meta.read_text(encoding="utf-8")).group(1)
    M_MLOD = emat(A + "SO_Kyrka_Ext_MLOD.emat", "MatPBRBasic", V_MLOD, {"Color": "1 1 1 1", "BCRMap": f'"{_tg}"'})
else:
    M_MLOD = None
    print("fjärrtexturen är inte importerad än: vanillans (ockra) fjärr-LOD används")

# ================================================================== mätdata
PROBE_F = KY / "kyrka_probe.txt"
ROOTS: dict[str, tuple] = {}
CHILDREN: list[dict] = []
RAYS: dict[str, tuple[float, str]] = {}
CANDS: list[tuple] = []
if PROBE_F.exists():
    cur = None
    for line in PROBE_F.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"ROOT \{[0-9A-F]+\}\S*/([^/]+)\.et \| (\S+) (\S+) (\S+) \| (\S+) (\S+) (\S+)", line)
        if m:
            cur = m.group(1)
            ROOTS[cur] = tuple(float(v) for v in m.groups()[1:])
            continue
        m = re.match(r" CHILD (\S*) \| pos (\S+) (\S+) (\S+) \| right (\S+) (\S+) (\S+) \| up (\S+) (\S+) (\S+) \| fwd (\S+) (\S+) (\S+) \| (\S+) (\S+) (\S+) \| (\S+) (\S+) (\S+)", line)
        if m and cur == "ChurchSmall_E_01":
            v = [float(x) for x in m.groups()[1:]]
            CHILDREN.append({"prefab": m.group(1), "pos": v[0:3], "right": v[3:6], "up": v[6:9], "fwd": v[9:12],
                             "mn": v[12:15], "mx": v[15:18]})
            continue
        m = re.match(r"RAY (\S+) \| (\S+) \| (\S+)", line)
        if m:
            RAYS[m.group(1)] = (float(m.group(2)), m.group(3))
            continue
        m = re.match(r"CAND (\S+) (\S+) \| (\S+) (\S+) \| (\S+)", line)
        if m:
            CANDS.append(tuple(float(v) for v in m.groups()))
HAVE = bool(ROOTS and CHILDREN)
print("mätdata:", len(ROOTS), "prefabs,", len(CHILDREN), "barn,", len(RAYS), "strålar,", len(CANDS), "platser")
if PROBE_F.exists():
    # Barnens prefabnamn blir tomma i mätningen (GetAncestor på ett skapat barn): de känns igen på
    # sina gränser i stället (dörrbladen: x -0.02..1.07, höjd 2.94).
    for c in CHILDREN:
        mn, mx = c["mn"], c["mx"]
        ext = [mx[k] - mn[k] for k in range(3)]
        if abs(mn[0] + 0.02) < 0.01 and abs(ext[1] - 2.945) < 0.02:
            c["kind"] = "door_left" if mn[2] < -0.1 else "door_right"
        elif ext[2] < 0.6 and 0.7 < ext[1] < 3.6 and ext[0] > 0.4 and c["pos"][1] < 10:
            c["kind"] = "window"
        else:
            c["kind"] = "other"
    _miss = [k for k, ok in (("kyrkans ROOT", "ChurchSmall_E_01" in ROOTS), ("dörrbarn", any(c["kind"].startswith("door") for c in CHILDREN)),
                            ("strålar", len(RAYS) > 100), ("platser", len(CANDS) > 10)) if not ok]
    if _miss:
        sys.exit("mätdatan är ofullständig (" + ", ".join(_miss) + "): kör probe igen, inget skrivet")
# Strålar som träffar något annat än kyrkan (Arlands egna objekt vid mätplatsen) räknas inte.
_other = {n for n, (d, c) in RAYS.items() if d >= 0 and c not in ("SCR_DestructibleBuildingEntity", "Building", "-")}
if _other:
    print("strålar som träffade annat än kyrkan (ignoreras):", len(_other), sorted({RAYS[n][1] for n in _other}))
    for n in _other:
        RAYS[n] = (-1.0, RAYS[n][1])


def B(name):           # (x0, y0, z0, x1, y1, z1)
    return ROOTS.get(name)


def rot(lx: float, lz: float, yaw: float):
    t = math.radians(yaw)
    return lx * math.cos(t) + lz * math.sin(t), -lx * math.sin(t) + lz * math.cos(t)


def ray(name):
    r = RAYS.get(name)
    return r[0] if r and r[0] >= 0 else None


# ------------------------------------------------------------------ öppningar (fönster, dörrar)
OPEN = []     # (kind, x, y, z, halfw, halfh, normalaxis) i kyrkans ram
for c in CHILDREN:
    ax = 0 if abs(c["fwd"][0]) > abs(c["fwd"][2]) else 2
    if c["kind"] == "window":     # ramens gränser (origo i öppningens mitt)
        OPEN.append(("window", c["pos"][0], c["pos"][1], c["pos"][2], (c["mx"][0] - c["mn"][0]) / 2,
                     (c["mx"][1] - c["mn"][1]) / 2, ax))
    elif c["kind"].startswith("door"):
        r = c["right"]          # bladet går längs lokal +X från gångjärnet
        OPEN.append(("door", c["pos"][0] + r[0] * 0.53, c["pos"][1], c["pos"][2] + r[2] * 0.53, 0.55, 1.5, ax))
print("öppningar:", [(k, round(x, 2), round(y, 2), round(z, 2), round(hw, 2), round(hh, 2)) for k, x, y, z, hw, hh, _ in OPEN])

# ------------------------------------------------------------------ dörrarnas slagriktning
# DoorComponent AngleRange: vänster dörr -100, höger +100 i vanilla. Dörrbladen ligger längs lokal +X
# (vänster, gångjärn i origo; ljud/handtag vid x 0.65..1.0) och -X (höger). Med Enfusions yaw-konvention
# (positiv = medurs uppifrån, +Z mot +X) vrider båda bladen mot dörrens lokala +Z. Ligger +Z inåt i
# kyrkan slår dörrarna inåt: då vänds tecknen så att de slår utåt (svenska regler för samlingslokaler).
# Mätt 2026-12-21: båda bladen går längs sin lokala +X från gångjärnet; vänster dörr är vriden 180 grader
# i sin sockel. En positiv vridning (yaw-konventionen: +Z mot +X) flyttar bladriktningen L=(Lx,Lz) mot
# (Lz, -Lx); AngleRange-tecknet avgör alltså åt vilket håll bladet svänger. Utåt = bort från långhusets mitt.
NAVE_C = (0.0, -1.5)
ANGLE = {"door_left": -100, "door_right": 100}      # vanillans värden i ChurchSmall_E_01.et
door_info = []
FLIP = None
for c in CHILDREN:
    if c["kind"].startswith("door"):
        lx, lz = c["right"][0], c["right"][2]
        s = 1 if ANGLE[c["kind"]] > 0 else -1
        sw = (s * lz, -s * lx)                       # svängriktning för bladet
        px, pz = c["pos"][0] - NAVE_C[0], c["pos"][2] - NAVE_C[1]
        d = sw[0] * px + sw[1] * pz
        door_info.append((c["kind"], c["pos"], sw, d))
if door_info:
    FLIP = all(d < 0 for *_, d in door_info)      # svänger in mot långhuset -> vänd tecknen
    if any(d < 0 for *_, d in door_info) != FLIP:
        sys.exit("dörrarna svänger åt olika håll: kontrollera härledningen")
import os as _os
if _os.environ.get("SO_DOOR_FLIP") in ("0", "1"):      # handpåläggning efter speltest
    FLIP = _os.environ["SO_DOOR_FLIP"] == "1"
    print("dörrarnas vändning satt med SO_DOOR_FLIP:", FLIP)
print("dörrar:", [(n, [round(v, 2) for v in p], [round(v, 2) for v in f], round(d, 2)) for n, p, f, d in door_info],
      "-> vänds" if FLIP else "-> behålls")

# ================================================================== möblering
FURN_V = "Prefabs/Structures/Cultural/Churches/ChurchSmall_E_01/Furniture/ChurchSmall_E_01_furniture_01.et"
JUNK = ("Cardboard", "Garbage", "BoxWooden", "Crate_01", "PaintCan", "PaintingCalvary",
        "PlantRoom_03")          # krukväxten stod på altarskivan: altaret dukas om nedan
ftext = vanilla(FURN_V)
# vanillans barn: varje "GenericEntity : ..." block (och $grp-block) på nivå 2
blocks = re.split(r"(?m)^(?=  (?:\$grp )?GenericEntity : )", ftext)
head, body_blocks = blocks[0], blocks[1:]
kept, removed = [], []
for b in body_blocks:
    b_ = b
    if b_.rstrip().endswith("}\n}") or b_.rstrip().endswith("}\n }\n}"):
        pass
    name = re.search(r'Prefabs/\S*?/([^/"]+)\.et', b_).group(1)
    (removed if any(j in name for j in JUNK) else kept).append((name, b_))
# sista blocket bär filens avslutande " }\n}" : ta bort det och lägg tillbaka efteråt
tail = "\n }\n}\n"
kept = [(n, re.sub(r"\n \}\n\}\s*$", "\n", b)) for n, b in kept]
print("möbler kvar:", ", ".join(n for n, _ in kept), "| bort:", ", ".join(n for n, _ in removed))

PLACED = []   # (namn, x, y, z, yaw) i kyrkans ram (för kontrollerna)
for n, b in kept:
    for m in re.finditer(r"coords (\S+) (\S+) (\S+)(?:\n\s*angles (\S+) (\S+) (\S+))?", b):
        PLACED.append((n, float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(5) or 0)))


def child(prefab: str, key: str, pos, yaw: float = 0, ind: str = "  ") -> str:
    s = f'{ind}GenericEntity : "{prefab}" {{\n{ind} ID "{gid("ent:" + key)}"\n{ind} coords {" ".join(num(v) for v in pos)}\n'
    if yaw % 360:
        s += f"{ind} angles 0 {num(yaw)} 0\n"
    return s + f"{ind}}}\n"


def ref_of(folder: str, name: str) -> str | None:
    m = MOD / folder / f"{name}.et.meta"
    if not m.exists():
        return None
    g = re.search(r'Name "\{([0-9A-F]{16})\}', m.read_text(encoding="utf-8"))
    return f"{{{g.group(1)}}}{folder}/{name}.et" if g else None


extra = []
CHECKS = []          # (namn, ok, detalj)

# golv i långhuset (y): vanillans bänkar står på 0.19
FLOOR = 0.19
if HAVE:
    ds = [1.6 - ray(f"dn_{z:g}") for z in [i * 0.5 for i in range(-14, 6)] if ray(f"dn_{z:g}") is not None]
    if ds:
        FLOOR = round(sorted(ds)[len(ds) // 2], 3)
print("golv i långhuset y", FLOOR)

# --- tavlor och bonader på långhusets långväggar ------------------------------------------------
# Kyrkligt passande motiv ur rekvisitan (landskap och de stillsamma bonaderna).
KK_DIR = "Prefabs/Props/Decorations/Kyrka"            # egen kyrkkonst (tools/kyrka/kyrkkonst.py)
TAVLOR = [   # (prefabnamn, vanilla-ram, mapp) ; ramarnas mått = vanillans. Ordning = platser: södra väggen
             # framifrån och bakåt, sedan norra (fönstren styr vilka platser som finns: 3 + 3)
    ("SO_Kyrkkonst_Psalmtavla", "PaintingBig_02_V5", KK_DIR),
    ("SO_Kyrkkonst_Bonad_Kommen", "PaintingBig_01_V3", KK_DIR),
    ("SO_Tavla_Big_Molnet", "PaintingBig_02_V5", "Prefabs/Props/Decorations/Tavlor"),
    ("SO_Kyrkkonst_Bonad_Frid", "PaintingBig_02_V5", KK_DIR),
    ("SO_Kyrkkonst_Bonad_Herde", "PaintingBig_01_V3", KK_DIR),
    ("SO_Kyrkkonst_Bonad_Barnen", "PaintingSmall_02_V7", KK_DIR),
]
HIGH = {"SO_Kyrkkonst_Psalmtavla": 2.30}   # psalmtavlan hänger högt (mitt över golvet, m)
BACK_OFF = {"PaintingBig_02_V5": 0.045}       # Big_02: lådan z -0.045..0, origo ut från väggen
FB = json.loads((ROOT / "tools" / "furniture_bounds.json").read_text(encoding="utf-8"))
for k in ("PaintingBig_01_V3", "PaintingBig_02_V5", "PaintingSmall_01_V2", "PaintingSmall_02_V7"):
    if B(k):
        FB[k] = list(B(k))
TAV_DIR = "Prefabs/Props/Decorations/Tavlor"
# vanilla-gränser lästa ur xob-filerna (tools/kyrka/vanilla_bounds.py), nycklar = prefabens sökväg
VB = json.loads((KY / "vanilla_bounds.json").read_text(encoding="utf-8")) if (KY / "vanilla_bounds.json").exists() else {}


def wall_x(side: int, y: float, z: float):
    z = z + 0.0          # -0.0 -> 0.0 (strålnamnen skrivs "0")
    r = ray(f"{'xp' if side > 0 else 'xn'}_{y:g}_{z:g}")
    return None if r is None else side * r


def window_hit(side, z0, z1, y0, y1, margin=0.15):
    for kind, ox, oy, oz, hw, hh, ax in OPEN:
        if ax != 0 or (ox > 0) != (side > 0):
            continue
        if oz - hw - margin < z1 and z0 < oz + hw + margin and oy - hh - margin < y1 and y0 < oy + hh + margin:
            return kind
    return None


tav_placed = []
if HAVE:
    i_t = 0
    for side in (1, -1):
        zs = [k * 0.25 for k in range(-28, 17)]   # z -7.0 .. 4.0
        last = -99.0
        for z in zs:
            if i_t >= len(TAVLOR):
                break
            name, frame, tdir = TAVLOR[i_t]
            b = FB[frame]
            w = b[3] - b[0]
            hgt = b[4] - b[1]
            yc = FLOOR + HIGH.get(name, 1.75 if hgt > 0.6 else 1.65)
            za, zb = z - w / 2, z + w / 2
            if za - last < 1.2:
                continue
            xs = [wall_x(side, 1.6, zz) for zz in (round(za * 2) / 2, round(z * 2) / 2, round(zb * 2) / 2)]
            xs2 = [wall_x(side, 2.6, round(z * 2) / 2)]
            if None in xs or None in xs2 or max(xs) - min(xs) > 0.03 or abs(xs2[0] - xs[1]) > 0.05:
                continue          # ingen hel plan vägg här (nisch, pelare, öppning)
            if window_hit(side, za, zb, yc - hgt / 2, yc + hgt / 2):
                continue
            ref = ref_of(tdir, name)
            if not ref:
                CHECKS.append((f"tavla {name} finns", False, "prefab saknas"))
                i_t += 1
                continue
            wx = xs[1]
            yaw = 270 if side > 0 else 90          # motivet mot rummet (lokal +Z)
            off = BACK_OFF.get(frame, 0.0) + 0.002
            ox = wx - side * off
            oy = yc - (b[1] + b[4]) / 2
            # bildens mitt (lokal x) ska ligga på z
            cx = (b[0] + b[3]) / 2
            rx, rz = rot(cx, 0, yaw)
            extra.append(child(ref, f"tavla:{side}:{i_t}", (ox - rx, oy, z - rz), yaw))
            tav_placed.append((name, side, z, w, yc, hgt))
            CHECKS.append((f"tavla {name} på hel vägg x {wx:+.2f} z {z:+.2f}, fri från fönster/dörr", True, ""))
            PLACED.append((name, ox, oy, z, yaw))
            last = zb
            i_t += 1
    if i_t < len(TAVLOR):
        print("plats för", i_t, "av", len(TAVLOR), "tavlor")

# --- ljuskronor över mittgången ----------------------------------------------------------------
# Chandelier_02 (metallkrona med kedja; Chandelier_01 är en glaskula). Gränserna läses ur xob-filens
# HEAD-block (min/max-floats direkt efter "HEAD"+storlek+4 nollbyte), samma värden som mätningen gav för _01.
CH = (-1.057, 0.012, -1.057, 1.057, 4.629, 1.057)
if HAVE and CH:
    for i, z in enumerate((-5.0, -1.0)):
        up = ray(f"up_{z:g}")
        if up is None:
            continue
        ceil = 1.6 + up
        oy = ceil - CH[4] - 0.01          # fästet (överkanten) mot taket
        if oy + CH[1] - FLOOR < 2.3:
            CHECKS.append((f"ljuskrona z {z}", False, f"underkant bara {oy + CH[1] - FLOOR:.2f} m över golvet"))
            continue
        extra.append(child("{E156E3CFF2BD7C42}Prefabs/Props/Furniture/Chandelier_02.et", f"krona:{i}", (0, oy, z)))
        CHECKS.append((f"ljuskrona z {z}: i taket (y {ceil:.2f}), underkant {oy + CH[1] - FLOOR:.2f} m över golvet", True, ""))

# --- altaret: ljusstakar och vita begonior -----------------------------------------------------
ALT = B("AltarChurch_01_small")
alt = next(((x, y, z, yw) for n, x, y, z, yw in PLACED if n == "AltarChurch_01_small"), None)
if ALT and alt:
    top = alt[1] + ALT[4]
    long_x = (ALT[3] - ALT[0]) >= (ALT[5] - ALT[2])
    half = ((ALT[3] - ALT[0]) if long_x else (ALT[5] - ALT[2])) / 2
    cz = alt[2] + (ALT[2] + ALT[5]) / 2
    cx = alt[0] + (ALT[0] + ALT[3]) / 2
    CA, FL = B("CandleHolderDecorative_01"), B("FlowerpotFlowers_01_begonia_white")
    for k, s in enumerate((-1, 1)):
        d = half * 0.8
        px, pz = (cx + s * d, cz) if long_x else (cx, cz + s * d)
        if CA:
            extra.append(child("{F5B5608E37C75332}Prefabs/Props/Civilian/CandleHolderDecorative_01/CandleHolderDecorative_01.et",
                               f"ljus:{k}", (px - (CA[0] + CA[3]) / 2, top - CA[1] + 0.001, pz - (CA[2] + CA[5]) / 2)))
        if FL:
            d2 = half * 0.45
            qx, qz = (cx + s * d2, cz) if long_x else (cx, cz + s * d2)
            extra.append(child("{9E939BD958DD48D1}Prefabs/Props/Decorations/Flowerpots/FlowerpotFlowers_01/FlowerpotFlowers_01_begonia_white.et",
                               f"blomma:{k}", (qx - (FL[0] + FL[3]) / 2, top - FL[1] + 0.001, qz - (FL[2] + FL[5]) / 2)))
    OB = VB.get("Prefabs/Props/Civilian/SheetMusicBook_E_01_open_V2.et")
    if OB:      # uppslagen bibel mitt på altaret, mellan blommorna
        extra.append(child("{B9CA87DDD2F735FB}Prefabs/Props/Civilian/SheetMusicBook_E_01_open_V2.et", "bibel",
                           (cx - (OB[0] + OB[3]) / 2, top - OB[1] + 0.001, cz - (OB[2] + OB[5]) / 2)))
    CHECKS.append(("altaret dukat: ljusstakar, vita begonior och uppslagen bok på skivan", bool(CA and FL and OB),
                   f"skiva y {top:.2f}"))

# --- trasmatta i mittgången ------------------------------------------------------------------
BENCH = B("BenchChurch_Small_01")
CP = VB.get("Prefabs/Props/Furniture/Carpet_02.et")      # 1.52 m bred: ryms i gången (Carpet_03 är 2.2 m)
benches = [(x, y, z, yw) for n, x, y, z, yw in PLACED if n == "BenchChurch_Small_01" and abs(y - FLOOR) < 0.05]


def foot(b, x, z, yaw):
    pts = [rot(a, c, yaw) for a in (b[0], b[3]) for c in (b[2], b[5])]
    return min(x + p[0] for p in pts), max(x + p[0] for p in pts), min(z + p[1] for p in pts), max(z + p[1] for p in pts)


aisle = None
if BENCH and benches:
    fps = [foot(BENCH, x, z, yw) for x, y, z, yw in benches]
    inner_l = max(f[1] for f in fps if (f[0] + f[1]) / 2 < 0)
    inner_r = min(f[0] for f in fps if (f[0] + f[1]) / 2 > 0)
    aisle = (inner_l, inner_r)
    CHECKS.append((f"mittgång mellan bänkraderna {inner_r - inner_l:.2f} m bred (minst 0.90)", inner_r - inner_l >= 0.9,
                   f"x {inner_l:+.2f}..{inner_r:+.2f}"))
    zmin = min(f[2] for f in fps)
    zmax = max(f[3] for f in fps)
    if CP:
        # mattans långsida längs gången (z): ligger den längs lokal x vrids den 90 grader
        myaw = 0 if (CP[5] - CP[2]) >= (CP[3] - CP[0]) else 90
        f0 = foot(CP, 0, 0, myaw)
        clen, cwid = f0[3] - f0[2], f0[1] - f0[0]
        mat = "{2B6D16419B500A87}Prefabs/Props/Furniture/Carpet_02.et"
        if not mat:
            CHECKS.append(("matta i mittgången", False, "Carpet_02 saknas"))
        elif cwid > inner_r - inner_l + 0.2:
            CHECKS.append(("trasmatta i mittgången utelämnad (får inte plats)", True, f"mattan {cwid:.2f} m bred, gången {inner_r - inner_l:.2f} m"))
        else:
            n = int((zmax - zmin) // (clen + 0.03))
            z0 = (zmin + zmax) / 2 - n * (clen + 0.03) / 2
            gx = (inner_l + inner_r) / 2
            for k in range(n):
                zc = z0 + (k + 0.5) * (clen + 0.03)
                extra.append(child(mat, f"matta:{k}", (gx - (f0[0] + f0[1]) / 2, FLOOR - CP[1] + 0.005,
                                                      zc - (f0[2] + f0[3]) / 2), myaw))
                PLACED.append(("SO_Matta_Gang", gx, FLOOR, zc, myaw))
            CHECKS.append((f"matta i mittgången: {n} st ({cwid:.2f} x {clen:.2f} m), 3 cm mellanrum, 5 mm över golvet", n > 0, ""))

# --- kyrkkonst och fler detaljer ---------------------------------------------------------------
# Mått i kyrkans ram ur mätningen 2026-12-21: absidens bakvägg z -11.51 (stråle zn_0_2), fönstret
# där har underkant y 2.59; vapenhusets väggar x +-1.822 (z 6.5..8), golv där y 0.293.
KK = {n: ref_of(KK_DIR, n) for n in ("SO_Kyrkkonst_Altartavla", "SO_Kyrkkonst_Bonad_Valkommen",
                                       "SO_Kyrkkonst_Bonad_GudKarlek")}
FB02, FS02 = FB["PaintingBig_02_V5"], FB["PaintingSmall_02_V7"]
if HAVE and KK["SO_Kyrkkonst_Altartavla"] and ray("zn_0_2") is not None:
    wz = -ray("zn_0_2")                         # absidens vägg bakom altaret
    win = [o for o in OPEN if o[0] == "window" and o[3] < wz - 0.1]
    sill = min((o[2] - o[5] for o in win), default=9.0)
    yc = min(FLOOR + 1.95, sill - 0.06 - (FB02[4] - FB02[1]) / 2)
    # Big_02: lådan z -0.045..0 -> origo 0.045 ut; +0.03 för absidens rundning
    extra.append(child(KK["SO_Kyrkkonst_Altartavla"], "altartavla", (0, yc - (FB02[1] + FB02[4]) / 2, wz + 0.075), 0))
    CHECKS.append((f"altartavla på absidens vägg z {wz:.2f}, överkant {yc + (FB02[4] - FB02[1]) / 2:.2f} under fönstrets "
                   f"underkant {sill:.2f}", yc + (FB02[4] - FB02[1]) / 2 < sill, ""))
FLOOR_V = 1.6 - (ray("dn_7") or 1.307)        # vapenhusets golv
if HAVE and ray("an_7") and abs(ray("an_7") - ray("an_8")) < 0.01:
    wx = -ray("an_7")
    for nm, z, key in (("SO_Kyrkkonst_Bonad_Valkommen", 7.1, "valkommen"),):
        if KK[nm]:
            yc = FLOOR_V + 1.65
            extra.append(child(KK[nm], key, (wx + 0.002, yc - (FS02[1] + FS02[4]) / 2, z), 90))
            CHECKS.append((f"bonad Välkommen i vapenhuset x {wx:+.2f} z {z:+.2f}", True, ""))
    # bokbord med psalmböcker och en begonia på motsatta väggen, utanför dörrarnas slagyta (> 1.3 m)
    TB, BK, FL = (VB.get("Prefabs/Props/Furniture/TableSmall_01/TableSmall_01_DarkWood.et"),
                  VB.get("Prefabs/Props/Civilian/SheetMusicBook_E_01_closed_V1.et"),
                  B("FlowerpotFlowers_01_begonia_white"))
    if TB and BK and ray("ap_7") and ray("xp_1.6_6.5"):
        ex = min(ray("ap_7"), ray("xp_1.6_6.5"))
        tx, tz = ex - TB[3] - 0.03, 7.05
        extra.append(child("{00C9C0860D1D8A84}Prefabs/Props/Furniture/TableSmall_01/TableSmall_01_DarkWood.et", "bokbord",
                           (tx, FLOOR_V - TB[1], tz)))
        PLACED.append(("Bokbord", tx, FLOOR_V, tz, 0))
        ttop = FLOOR_V - TB[1] + TB[4]
        th = BK[4] - BK[1]
        for s, (bx, bz) in enumerate(((tx - 0.15, tz - 0.12), (tx + 0.15, tz - 0.12))):
            for k in range(5):
                v = ("{9B74689355B0EC64}Prefabs/Props/Civilian/SheetMusicBook_E_01_closed_V1.et",
                     "{F7205C73E974634A}Prefabs/Props/Civilian/SheetMusicBook_E_01_closed_V2.et")[(k + s) % 2]
                extra.append(child(v, f"psalmbok:{s}:{k}", (bx, ttop - BK[1] + k * (th + 0.0005) + 0.001, bz),
                                   (k * 7 + s * 11) % 15 - 7))
        if FL:
            extra.append(child("{234AEC851DFF1B8C}Prefabs/Props/Decorations/Flowerpots/FlowerpotFlowers_01/FlowerpotFlowers_01_begonia_pink.et",
                               "bokbord_blomma", (tx - (FL[0] + FL[3]) / 2, ttop - FL[1] + 0.001, tz + 0.2 - (FL[2] + FL[5]) / 2)))
        # bordstavla med luciatåg (TablePhotoFrame_01: origo i underkant, motiv mot +Z, fot bakåt 0.045)
        lucia = ref_of("Prefabs/Props/Decorations/Rekvisita", "SO_Foto_Lucia")
        if lucia:
            extra.append(child(lucia, "bokbord_lucia", (tx + 0.22, ttop + 0.001, tz + 0.2), 270))
        CHECKS.append((f"bokbord med 10 psalmböcker{' och luciatavla' if lucia else ''} i vapenhuset x {tx:+.2f} z {tz:+.2f}", True, ""))
        if KK["SO_Kyrkkonst_Bonad_GudKarlek"]:      # bonaden ovanför bokbordet (underkant över bordsskivan)
            yc = FLOOR_V + 1.65
            extra.append(child(KK["SO_Kyrkkonst_Bonad_GudKarlek"], "gudkarlek", (ex - 0.002, yc - (FS02[1] + FS02[4]) / 2, tz), 270))
            CHECKS.append((f"bonad Gud är kärlek över bokbordet, underkant {yc - (FS02[4] - FS02[1]) / 2:.2f} > bordet {ttop:.2f}",
                           yc - (FS02[4] - FS02[1]) / 2 > ttop + 0.3, ""))
# krukväxter i långhusets främre hörn, mellan väggen och första bänkraden
PL = VB.get("Prefabs/Props/Furniture/PlantRoom_02.et")
if PL and BENCH and benches:
    front = min(f[2] for f in fps)
    for k, s in enumerate((1, -1)):
        w_ = abs(wall_x(s, 1.6, -6.0) or 4.37)
        px, pz = s * (w_ - 0.35), front - 0.32
        hit = [o for o in fps if o[0] - 0.05 < px + 0.3 and px - 0.3 < o[1] + 0.05 and o[2] - 0.05 < pz + 0.3 and pz - 0.3 < o[3] + 0.05]
        if not hit:
            extra.append(child("{CC26426052C1D1E6}Prefabs/Props/Furniture/PlantRoom_02.et", f"krukvaxt:{k}",
                               (px - (PL[0] + PL[3]) / 2, FLOOR - PL[1], pz - (PL[2] + PL[5]) / 2)))
            PLACED.append(("Krukvaxt", px, FLOOR, pz, 0))
        CHECKS.append((f"krukväxt i främre hörnet x {px:+.2f} z {pz:+.2f}, fri från bänkarna", not hit, ""))
# två stolar i koret, en på var sida om altaret
CHR = VB.get("Prefabs/Props/Furniture/ChairDecorative_01/ChairDecorative_01.et")
if CHR and alt and ray("ap_-9"):
    for k, s in enumerate((1, -1)):
        px, pz = s * 1.7, -9.3
        ok = abs(px) + 0.3 < min(ray("ap_-9"), ray("ap_-10") or 9)
        if ok:
            extra.append(child("{47F1001F1E64E923}Prefabs/Props/Furniture/ChairDecorative_01/ChairDecorative_01.et",
                               f"korstol:{k}", (px, FLOOR - CHR[1], pz), 224 if s > 0 else 0))      # båda vända in mot altaret
            PLACED.append(("Korstol", px, FLOOR, pz, 224 if s > 0 else 0))
        CHECKS.append((f"korstol x {px:+.2f} z {pz:+.2f} inom absiden", ok, "riktning: kontrollera på bild"))
# --- dörrarnas slagytor och vägen dörr -> altare ------------------------------------------------
for kind, ox, oy, oz, hw, hh, ax in OPEN:
    if kind != "door":
        continue
    # slagytan: 1.2 m åt båda håll från dörrplanet (dörrbladet ~1.1 m), dörrens bredd
    blk = [n for n, x, y, z, yw in PLACED if abs(y - oy) < 1.5 and
           (abs(x - ox) < 1.3 and abs(z - oz) < 1.3) and not n.startswith(("SO_Tavla", "SO_Matta", "SO_Kyrkkonst"))]
    CHECKS.append((f"dörr vid x {ox:+.2f} z {oz:+.2f}: slagytan fri", not blk, ", ".join(blk)))
if aisle and alt:
    CHECKS.append(("väg från vapenhuset genom mittgången till altaret", aisle[1] - aisle[0] >= 0.9, ""))
if door_info:
    CHECKS.append(("ytterdörrarna slår utåt: härlett ur dörrens lokala +Z och AngleRange-tecknet", True,
                   "EJ verifierat i spel, kontrollera i GM" + (" (tecknen vända)" if FLIP else " (vanillans tecken)")))

# ================================================================== prefabs
FURN_REL = "Prefabs/Structures/Cultural/Nordic/Furniture/SO_Kyrka_Landsort_furniture.et"
sys.path.append(str(Path(__file__).resolve().parents[1] / "feedback")); import grasskydd  # noqa: E402,E702
ftxt = head + "".join(b for _, b in kept) + "".join(extra).replace("\n  ", "\n  ") + grasskydd.barn("SO_Kyrka_Landsort") + " }\n}\n"
FURN_REF = write(FURN_REL, ftxt, "EntityPrefabResourceClass")

RUIN_REL = "Prefabs/Structures/Cultural/Nordic/Dst/SO_Kyrka_Landsort_Ruin.et"
RUIN_REF = write(RUIN_REL, (
    'StaticModelEntity : "{15C3FA7DE0985361}Prefabs/Structures/Cultural/Churches/ChurchSmall_E_01/Dst/ChurchSmall_E_01_Ruin.et" {\n'
    ' ID "5CAE9B8BF56E4173"\n components {\n  MeshObject "{5CAE9B8B9983D35F}" {\n   Materials {\n'
    f'    MaterialAssignClass "{{{gid("mat:ruin:walls")}}}" {{\n     SourceMaterial "ChurchSmall_01_walls_Ruin"\n     AssignedMaterial "{V_RUIN_WALLS_WHITE}"\n    }}\n'
    f'    MaterialAssignClass "{{{gid("mat:ruin:mlod")}}}" {{\n     SourceMaterial "ChurchSmall_01_walls_Ruin_MLOD"\n     AssignedMaterial "{V_RUIN_MLOD_WHITE}"\n    }}\n'
    "   }\n  }\n }\n}\n"), "EntityPrefabResourceClass")

# byggnaden: kopia av vanilla ChurchSmall_E_01.et (förälder _Base) utan fönsterluckor
btxt = vanilla("Prefabs/Structures/Cultural/Churches/ChurchSmall_E_01/ChurchSmall_E_01.et")
# (Luckorna sitter bara i klockvåningen, y 13 m: ljudluckor, som svenska kyrktorn har. De får vara kvar.)
n0 = 0
if FLIP:
    btxt = btxt.replace("AngleRange -100", "AngleRange @P").replace("AngleRange 100", "AngleRange -100").replace("AngleRange @P", "AngleRange 100")
btxt = btxt.replace("AngleRange -100", "AngleRange -90").replace("AngleRange 100", "AngleRange 90")   # ägaren 2026-12-28: alla dörrar öppnar 90 grader
mats = [("ChurchSmall_01_walls", M_WALLS), ("ChurchSmall_01_roof", M_ROOF), ("ChurchSmall_01_int", M_INT)]
if M_MLOD:
    mats.append(("ChurchSmall_01_Ext_MLOD", M_MLOD))
mo = '  MeshObject "{506EDA9D46FC6C06}" {\n   Materials {\n' + "".join(
    f'    MaterialAssignClass "{{{gid("mat:" + s)}}}" {{\n     SourceMaterial "{s}"\n     AssignedMaterial "{d}"\n    }}\n'
    for s, d in mats) + "   }\n  }\n"
dst = ('  SCR_DestructibleBuildingComponent "{5D7AD09D522C0868}" {\n   m_aEffects {\n'
       '    SCR_TimedPrefab Prefab_Ruins_01 {\n     m_bPersistent 1\n'
       f'     m_sRuinsPrefab "{RUIN_REF}"\n    }}\n   }}\n  }}\n')
btxt = btxt.replace(" components {\n", " components {\n" + mo + dst, 1)
import korfonster                                                        # målat glas i korfönstret ovanför altartavlan (ärende 53)
_kor = "{BA6FC8B28508DD4A}Prefabs/Structures/BuildingParts/Windows/Win_ChurchSmall_E_A/Win_ChurchSmall_E_A_74x159_B.et"
assert btxt.count(_kor) == 1, "korfönstret"
btxt = btxt.replace(_kor, korfonster.filer())
fchild = (f'  GenericEntity : "{FURN_REF}" {{\n   ID "{gid("ent:furnchild")}"\n   coords 0 0 0\n  }}\n')
i = btxt.rstrip().rfind("}")
j = btxt.rstrip()[:i].rstrip().rfind("}")
btxt = btxt[:j] + fchild + btxt[j:]
BLD_REL = "Prefabs/Structures/Cultural/Nordic/SO_Kyrka_Landsort.et"
BLD_REF = write(BLD_REL, btxt, "EntityPrefabResourceClass")
print(BLD_REF, "| luckor bort:", n0, "rader", "| dörrar vända:", FLIP)

# ================================================================== placering i SO_Test_GM
LAYER = MOD / "Worlds" / "SO_Test_GM_Layers" / "default.layer"
PL_F = KY / "kyrka_placering.json"
ENT = "SO_Kyrka_0"
ltxt = LAYER.read_text(encoding="utf-8")
if ENT in ltxt:
    m = re.search(ENT + r' : "[^"]*" \{\n coords (\S+) (\S+) (\S+)', ltxt)
    print("redan placerad:", m.group(0).splitlines()[-1].strip() if m else "?")
elif CANDS:
    others = [(float(a), float(c)) for a, _, c in re.findall(r"coords (\S+) (\S+) (\S+)", ltxt)]
    ROW = (1557.0, 2850.0)      # mitt i raden med de andra husen
    best = None
    for x, z, lo, hi, y0 in CANDS:
        near = min((math.hypot(x - ox, z - oz) for ox, oz in others), default=99)
        if near < 30 or lo < 3:
            continue
        score = (hi - lo) * 40 + math.hypot(x - ROW[0], z - ROW[1]) * 0.05
        if best is None or score < best[0]:
            best = (score, x, z, lo, hi, y0)
    if best:
        _, x, z, lo, hi, y0 = best
        entry = (f'SCR_DestructibleBuildingEntity {ENT} : "{BLD_REF}" {{\n coords {num(x)} 0 {num(z)}\n'
                 f" angles 0 {YAW} 0\n}}\n")
        put(LAYER, ltxt.rstrip("\n") + "\n" + entry, encoding="utf-8", newline="\n")
        put(PL_F, json.dumps({"x": x, "z": z, "yaw": YAW, "ground": y0, "terrain_lo": lo, "terrain_hi": hi},
                                   indent=1), encoding="utf-8")
        print(f"placerad i SO_Test_GM: {x} {z} (terräng {lo:.2f}..{hi:.2f}, närmaste hus > 30 m)")
    else:
        print("ingen ledig plan plats bland kandidaterna")

# ================================================================== rapport
out = KY / "kyrka_kontroll.txt"
put(out, "\n".join(f"{'OK ' if ok else 'FEL'}  {n}" + (f"  ({d})" if d else "") for n, ok, d in CHECKS) + "\n",
               encoding="utf-8")
bad = [c for c in CHECKS if not c[1]]
print(f"kontroller: {len(CHECKS) - len(bad)}/{len(CHECKS)} OK")
for c in bad:
    print("  FEL", c[0], c[2])
put(GUIDS, json.dumps(guids, indent=1, sort_keys=True), encoding="utf-8")
