r"""Järnvägsstationen: material, innerdörr, möbler, ruin, byggnadsprefabs (ockra och falurött), moduler och testlager.

Läser station.json (från station.py) och de .xob.meta som Workbench skrev vid importen (emat-GUID:erna).
Möblernas mått läses ur spelets paket (matt.py), GUID:erna ur resourceDatabase.rdb. Byggt efter gen_radhus.py.

    python tools\station\gen_station.py [--check]     --check: bara planlösningens kontroller + moblering.json

Skriver bara filer vars innehåll ändrats och ändrar aldrig GUID:er.
"""
from __future__ import annotations

import collections
import json
import math
import re
import secrets
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(HERE), str(ROOT.parent / "workbench-api-baseline" / "tools")]
import detaljer as D  # noqa: E402
import matt  # noqa: E402
import rdb  # noqa: E402
import wb  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MOD = ROOT / "mod" / "SkandinaviskaObjekt"
DIR = "Assets/Structures/Infrastructure/Nordic/Station"
PDIR = "Prefabs/Structures/Infrastructure/Nordic/Station"
CHECK = "--check" in sys.argv
GUIDS = HERE / "guids.json"
guids: dict[str, str] = json.loads(GUIDS.read_text()) if GUIDS.exists() else {}
RDB = rdb.parse_rdb(wb.Install().game_addons / "data" / "resourceDatabase.rdb")
INFO = json.loads((HERE / "station.json").read_text(encoding="utf-8"))
TMP = ROOT / ".tmp" / "station"
SITE = TMP / "site.json"                      # (x, z, markhöjd, höjdskillnad) från tomt.py
F0, F1, PT, CEIL0, CEIL1 = (INFO[k] for k in ("F0", "F1", "PT", "CEIL0", "CEIL1"))


def gid(key: str) -> str:
    return guids.setdefault(key, secrets.token_hex(8).upper())


def ref(path: str) -> str:
    return f"{{{RDB[path]}}}{path}"


def put(path: Path, text: str) -> None:
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


sys.path.append(str(Path(__file__).resolve().parent.parent / "riktning"))
import riktning  # noqa: E402


def write(rel: str, text: str, guid: str, cls: str) -> str:
    text = riktning.prefab(rel, text)                       # framsidan mot +Z (pilen)
    put(MOD / rel, text)
    lines = ["MetaFileClass {", f' Name "{{{guid}}}{rel}"', " Configurations {"]
    for i, p in enumerate(["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]):
        lines += [f"  {cls} {p}{'' if i == 0 else ' : PC'} {{", "  }"]
    if not (MOD / (rel + ".meta")).exists():
        put(MOD / (rel + ".meta"), "\n".join(lines + [" }", "}", ""]))
    return f"{{{guid}}}{rel}"


def num(x: float) -> str:
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def child(cls: str, prefab: str, key: str, pos, yaw: float, hier: bool = False) -> str:
    """hier: lägg till Hierarchy, annars blir barnet kvar i luften när huset rivs (NOTES.md, Radhus)."""
    s = f'  {cls} : "{prefab}" {{\n   ID "{gid("ent:" + key)}"\n   coords {" ".join(num(v) for v in pos)}\n'
    if hier:
        s = s.replace("   coords ", f'   components {{\n    Hierarchy "{{{gid("hier:" + key)}}}" {{\n    }}\n   }}\n   coords ', 1)
    if yaw % 360:
        s += f"   angles 0 {yaw % 360:g} 0\n"
    return s + "  }\n"


def rot(lx, lz, yaw):
    t = math.radians(yaw)          # yaw = kompassriktning för lokal +Z (x öst, z nord)
    return lx * math.cos(t) + lz * math.sin(t), -lx * math.sin(t) + lz * math.cos(t)


# ------------------------------------------------------------------ möblering
FU, CI, DE = "Prefabs/Props/Furniture/", "Prefabs/Props/Civilian/", "Prefabs/Props/Decorations/"
HE = "Prefabs/Structures/BuildingParts/Heating/RadiatorCastIron_01/"
ITEM = {n: FU + n + ".et" for n in (
    "BenchWooden_02_Painted Desk_01_short ChairOffice_01 Wardrobe_01 Wardrobe_02 Fridge_01 Toilet_01 Sink_01 MirrorBathroom_01 Bathtub_02 "
    "Sofa_01 TableCoffee_01 Armchair_01 Dresser_01 TVSet_01 TableKitchen_01 ChairOld_01 Kitchen_02 Stove_01 KitchenHood_01 Bed_02 BedDouble_01 "
    "Nightstand_02 ShoeCabinet_01 LampInterior_01 Carpet_01 Carpet_02 Carpet_03_base Safe_01 PlantRoom_01 PlantRoom_02 PlantRoom_04 ClockWall_01 "
    "LightCeiling_01_on").split()}
ITEM |= {
    "Bookshelf_01": FU + "Bookshelf_01/Bookshelf_01.et", "BenchOffice": FU + "BenchOffice_01/BenchOffice_01_Green.et",
    "TableSmall_01": FU + "TableSmall_01/TableSmall_01_LightWood.et", "Lysror": FU + "LampFluorescent/LampFluorescent_01_exterior.et",
    "Rad130": HE + "RadiatorCastIron_01_130.et", "Rad95": HE + "RadiatorCastIron_01_95.et",
    "Curtain": FU + "CurtainsWindow_01/CurtainsWindow_01_small_V1.et",
    "CoatHook_01": CI + "CoatHook_01.et", "Computer_E_01": CI + "Computer_E_01/Computer_E_01_on.et", "Radio": CI + "RadioSmall_01_red.et",
    "Books": CI + "Notebook_01_Stack.et", "Suitcase_01": CI + "Suitcase_01.et", "Slackare": CI + "FireExtinguisher_01.et",
    "Photo": CI + "TablePhotoFrame_01/TablePhotoFrame_01_base.et", "Begonia": DE + "Flowerpots/FlowerpotFlowers_01/FlowerpotFlowers_01_begonia_white.et",
    "NewspaperStand": "Prefabs/Props/Commercial/NewspaperStand_01.et", "Phone": "Prefabs/Props/Services/PhoneWall_01/PhoneWall_01_grey.et",
    "BinStreet": "Prefabs/Props/Garbage/Bins/BinStreet_01.et", "Bin": "Prefabs/Props/Garbage/Bins/TrashBin_02.et",
    "PaintingBig": DE + "Paintings/PaintingBig_01_V3.et", "PaintingSmall": DE + "Paintings/PaintingSmall_01_V2.et",
    "PosterA1": "Prefabs/Props/Commercial/Posters/PosterSingle_A1.et", "PosterA3": "Prefabs/Props/Commercial/Posters/PosterSingle_A3.et",
    "PalletJack": "Prefabs/Props/Construction/PalletJack_01.et", "BoxWooden": "Prefabs/Props/Crates/BoxWooden_01.et",
    "Kartonger": "Prefabs/Props/Crates/CardboardBoxStack_01.et", "Kartong": "Prefabs/Props/Crates/CardboardBox/CardboardBox_01.et",
    "Lada": "Prefabs/Props/Crates/Crate_01_brown.et", "Pallet": "Prefabs/Props/Industrial/Pallets/Pallet_01.et",
    "Lykta": "Prefabs/Structures/Infrastructure/Lamps/LampStreet_E_01/LampStreet_E_01_4m.et",
}
ITEM |= D.ITEM
def loose(path):
    """behöver Hierarchy i husets prefab: saknar den i hela baskedjan och saknar fysik (tavlor, mattor), eller är en
    SCR_DestructibleEntity (krukor, picknickbord), som rivningen inte säkert hittar. Affischer ärver redan en; två skadar."""
    t, egen = "", "/SO_" in path
    while path:
        f = MOD / path
        x = f.read_text(encoding="utf-8-sig") if f.exists() else matt.text(path)
        t += x + "\n"
        m = re.match(r'[^{]*"\{\w+\}([^"]+)"', x)
        path = m and m[1]
    return not re.search(r"^  Hierarchy\b", t, re.M) and (egen or not re.search(r"^  RigidBody\b", t, re.M)
                                                       or re.search(r"^SCR_DestructibleEntity\b", t, re.M) is not None)


BND = {}
for k, p in ITEM.items():
    assert p in RDB, f"finns inte: {p}"
    BND[k] = matt.bounds(p)
    assert BND[k], f"utan mått: {p}"
FREE = {"Carpet_01", "Carpet_02", "Carpet_03_base", "Curtain", "CoatHook_01", "Computer_E_01", "Radio", "Photo", "Begonia", "Books", "PaintingBig",
        "PaintingSmall", "PosterA1", "PosterA3", "TVSet_01", "KitchenHood_01", "MirrorBathroom_01", "Lysror", "ClockWall_01", "Phone",
        "Slackare", "LightCeiling_01_on"} | D.FREE               # tar ingen golvyta
BND["Sink_01"] = [*BND["Sink_01"][:2], 0.0, *BND["Sink_01"][3:]]      # fatets baksida mot väggen: avloppsröret går in i den
BND["Blandare"] = [*BND["Blandare"][:2], 0.034, *BND["Blandare"][3:]]
FACE_X = {"Fridge_01"}                                  # framsidan är lokal +X
HANG = ("Painting", "Poster", "Clock", "Mirror", "CoatHook", "Phone", "Slackare") + D.HANG
N_, E_, S_, V_ = 0, 90, 180, 270
XA, XB, XC, XU, XE, XK, P2 = -4.90, 2.94, 4.46, 2.94, 5.66, -2.88, 0.06
W, E, S, N = -8.70, 8.70, -4.20, 4.20                   # invändiga ytterväggsytor
# (möbel, plan, x, z, framsidans riktning, "wall"/"free", höjd)
#   wall: punkten på väggytan bakom möbelns mitt; free: möbelns mitt
#   höjd: tal över golvet, ("on", möbel), ("mid", h) = mitten på h, "window" eller "tak"
L = [
    # väntsal
    ("BenchWooden_02_Painted", 0, XA + P2 + .013, 0.42, E_, "wall", 0),
    ("BenchWooden_02_Painted", 0, -2.55, 1.35, V_, "wall", 0), ("BenchWooden_02_Painted", 0, -2.55, 1.35, E_, "wall", 0),
    ("BenchOffice", 0, -3.70, S + .24, N_, "wall", 0),
    ("NewspaperStand", 0, XA + P2 + .013, -1.12, E_, "wall", 0),
    ("Bin", 0, XB - P2 - .013, -0.62, V_, "wall", 0), ("PlantRoom_02", 0, -2.30, S + .02, N_, "wall", 0),
    ("ClockWall_01", 0, -2.30, N, S_, "wall", ("mid", 2.45)), ("Phone", 0, -2.42, S, N_, "wall", ("mid", 1.55)),
    ("Slackare", 0, 2.25, S, N_, "wall", ("mid", 0.75)),
    ("Rad130", 0, -3.70, S + .013, N_, "wall", ("mid", 0.42)), ("Rad130", 0, -3.70, N - .013, S_, "wall", ("mid", 0.42)),
    *[("Lysror", 0, x, z, N_, "free", "tak") for x in (-3.0, 1.2) for z in (-2.4, 0.2, 2.8)],
    # trapphall och wc
    ("Rad130", 0, 3.70, S + .013, N_, "wall", ("mid", 0.42)), ("Lysror", 0, 3.70, -3.50, N_, "free", "tak"),
    ("Toilet_01", 0, 7.85, -1.235, S_, "wall", 0), ("Sink_01", 0, 6.45, -1.235, S_, "wall", 0),
    ("MirrorBathroom_01", 0, 6.45, -1.235, S_, "wall", ("mid", 1.60)), ("Rad95", 0, 7.0, S + .013, N_, "wall", ("mid", 0.42)),
    ("BinInterior", 0, 5.35, -1.235, S_, "wall", 0), ("Lysror", 0, 6.60, -2.70, N_, "free", "tak"),
    # förvaring
    ("BenchOffice", 0, XC + P2, 1.05, E_, "wall", 0), ("Suitcase_01", 0, 5.02, 0.02, 20, "free", 0),
    ("Rad130", 0, 7.0, N, S_, "wall", ("mid", 0.42)), ("Rad130", 0, 3.70, N, S_, "wall", ("mid", 0.42)),
    ("PosterA1", 0, E, 0.85, V_, "wall", ("mid", 1.60)), ("Lysror", 0, 6.60, 1.60, N_, "free", "tak"), ("Lysror", 0, 3.70, 3.10, N_, "free", "tak"),
    # godsmagasin: mitten fri mellan portarna och vägen från förvaringen fri
    ("PalletJack", 0, 14.80, 2.62, V_, "free", 0), ("Pallet", 0, 14.85, -1.60, N_, "free", 0), ("Kartonger", 0, 14.60, -1.60, N_, "free", ("on", "Pallet")),
    ("Lada", 0, 15.30, -2.78, N_, "free", 0), ("Lada", 0, 15.30, -2.78, 8, "free", ("on", "Lada")), ("BoxWooden", 0, 14.55, -2.80, 14, "free", 0),
    ("Lysror", 0, 10.6, 0.0, N_, "free", "tak"), ("Lysror", 0, 14.4, 0.0, N_, "free", "tak"),
    # kiosk (bakom disken)
    ("Desk_01_short", 0, -6.95, S, N_, "wall", 0), ("Radio", 0, -7.45, S + .15, N_, "wall", ("on", "Desk_01_short")),
    ("Books", 0, -6.50, S + .20, N_, "wall", ("on", "Desk_01_short")), ("ChairOffice_01", 0, -6.05, -2.60, E_, "free", 0),
    ("Fridge_01", 0, -7.35, -0.61, S_, "wall", 0), ("Lysror", 0, -6.80, -2.40, N_, "free", "tak"),
    # kontor
    ("Desk_01_short", 0, W, 2.10, E_, "wall", 0), ("Computer_E_01", 0, W + .14, 2.10, E_, "wall", ("on", "Desk_01_short")),
    ("ChairOffice_01", 0, -7.50, 2.10, V_, "free", 0), ("Safe_01", 0, -8.10, -0.49, N_, "wall", 0),
    ("Bookshelf_01", 0, XA - P2, 1.75, V_, "wall", 0), ("Rad130", 0, -7.0, N, S_, "wall", ("mid", 0.42)),
    ("CoatHook_01", 0, -5.62, N, S_, "wall", ("mid", 1.70)), ("PosterA1", 0, -6.95, -0.49, N_, "wall", ("mid", 1.60)),
    ("Lysror", 0, -6.80, 1.90, N_, "free", "tak"),
    # lägenheten: vardagsrum
    ("Sofa_01", 1, XU - P2, -0.35, V_, "wall", 0), ("Carpet_02", 1, 0.95, -0.35, N_, "free", 0.002), ("TableCoffee_01", 1, 0.95, -0.35, E_, "free", 0),
    ("Books", 1, 0.95, -0.10, E_, "free", ("on", "TableCoffee_01")), ("Dresser_01", 1, XK + P2, -0.02, E_, "wall", 0),
    ("TVSet_01", 1, XK + P2 + .08, -0.02, E_, "wall", ("on", "Dresser_01")), ("Photo", 1, XK + P2 + .2, 0.50, E_, "wall", ("on", "Dresser_01")),
    ("Armchair_01", 1, 1.55, -3.05, 330, "free", 0), ("LampInterior_01", 1, 2.50, -3.75, N_, "free", 0),
    ("PaintingBig", 1, XU - P2, -0.35, V_, "wall", ("mid", 1.65)), ("PlantRoom_02", 1, -2.45, 3.80, S_, "free", 0),
    *[(k, 1, x, z, f, "wall", h) for x in (-0.95, 0.95) for z, f in ((S, N_), (N, S_)) for k, h in (("Rad95", ("mid", 0.42)), ("Curtain", "window"))],
    # kök
    ("Kitchen_02", 1, -6.20, -0.30, S_, "wall", 0), ("Fridge_01", 1, -4.62, -0.30, S_, "wall", 0), ("Stove_01", 1, -7.68, -0.30, S_, "wall", 0),
    ("KitchenHood_01", 1, -7.68, -0.30, S_, "wall", ("mid", 1.80)), ("Carpet_03_base", 1, -5.90, -3.00, N_, "free", 0.004),
    ("TableKitchen_01", 1, -5.90, -3.05, N_, "free", 0), ("ChairOld_01", 1, -6.25, -2.40, S_, "free", 0), ("ChairOld_01", 1, -5.55, -2.40, S_, "free", 0),
    ("ChairOld_01", 1, -5.02, -3.05, V_, "free", 0), ("ChairOld_01", 1, -6.80, -3.05, E_, "free", 0),
    ("Begonia", 1, -5.90, -3.05, N_, "free", ("on", "TableKitchen_01")), ("LightCeiling_01_on", 1, -5.90, -3.05, N_, "free", "tak"),
    *[("Curtain", 1, x, S, N_, "wall", "window") for x in (-7.0, -3.70)], ("Rad130", 1, -3.70, S, N_, "wall", ("mid", 0.42)),
    # arbetsrum/pojkrum
    ("Bed_02", 1, -8.10, -0.18, N_, "wall", 0), ("Desk_01_short", 1, -3.82, N, S_, "wall", 0), ("Computer_E_01", 1, -3.82, N - .14, S_, "wall", ("on", "Desk_01_short")),
    ("ChairOffice_01", 1, -3.82, 3.02, N_, "free", 0), ("Bookshelf_01", 1, -6.45, -0.18, N_, "wall", 0), ("Wardrobe_02", 1, -4.95, -0.18, N_, "wall", 0),
    ("Rad130", 1, -7.0, N, S_, "wall", ("mid", 0.42)), ("PosterA1", 1, -5.35, N, S_, "wall", ("mid", 1.60)), ("PosterA3", 1, W, 0.75, E_, "wall", ("mid", 1.55)),
    ("Carpet_01", 1, -6.0, 2.4, N_, "free", 0.002), *[("Curtain", 1, x, N, S_, "wall", "window") for x in (-7.0, -3.70)],
    # sovrum
    ("BedDouble_01", 1, 7.52, N - .14, S_, "wall", 0), ("Nightstand_02", 1, 6.06, N, S_, "wall", 0), ("Photo", 1, 6.06, N - .1, S_, "wall", ("on", "Nightstand_02")),
    ("Wardrobe_01", 1, 7.60, -0.78, N_, "wall", 0), ("Curtain", 1, 7.0, N, S_, "wall", "window"), ("PaintingSmall", 1, XE + P2, 2.45, E_, "wall", ("mid", 1.55)),
    # badrum
    ("Bathtub_02", 1, 8.22, -3.10, N_, "free", 0), ("Toilet_01", 1, 7.95, -0.915, S_, "wall", 0), ("Sink_01", 1, 6.75, -0.915, S_, "wall", 0),
    ("MirrorBathroom_01", 1, 6.75, -0.915, S_, "wall", ("mid", 1.60)), ("Rad95", 1, 6.95, S + .013, N_, "wall", ("mid", 0.42)),
    ("Lysror", 1, 7.0, -2.40, N_, "free", "tak"),
    # övre hall
    ("Rad95", 1, 3.70, S, N_, "wall", ("mid", 0.42)), ("PlantRoom_04", 1, 5.30, -3.90, N_, "free", 0), ("ShoeCabinet_01", 1, 4.95, N, S_, "wall", 0),
    ("PaintingSmall", 1, XE - P2, -0.55, V_, "wall", ("mid", 1.55)), ("Curtain", 1, 3.70, S, N_, "wall", "window"), ("Curtain", 1, 3.70, N, S_, "wall", "window"),
    ("Lysror", 1, 4.95, 2.80, E_, "free", "tak"),
    # perrongen
    *[("BenchWooden_02_Painted", 2, x, 4.5 + .05, N_, "wall", 0) for x in (-3.15, 3.15)], ("BinStreet", 2, 4.58, 4.55, N_, "wall", 0),
    ("BenchWorn", 2, -15.2, 4.66, N_, "wall", 0),
    *[("Lysror", 2, x, 7.10, N_, "free", 3.975 - PT) for x in (-6.72, -3.42, 0, 3.42, 6.72)],
    ("Lykta", 2, -17.6, 5.05, N_, "free", 0), ("Lykta", 2, 16.4, 5.05, N_, "free", 0),
    # gatuentrén
    ("BinStreet", 3, 1.86, -4.55, S_, "wall", 0), ("Lysror", 3, 0.0, -5.60, N_, "free", 3.482 - PT),
] + D.L
FLOOR = {0: F0, 1: F1, 2: PT, 3: PT}
CEIL = {0: F0 + CEIL0, 1: F1 + CEIL1}


def place(item, x, z, f, mode):
    x0, _, z0, x1, _, z1 = BND[item]
    if item in FACE_X:
        yaw, a = (f - 90) % 360, (x0 if mode == "wall" else (x0 + x1) / 2, (z0 + z1) / 2)
    else:
        yaw, a = f, ((x0 + x1) / 2, z0 if mode == "wall" else (z0 + z1) / 2)
    if mode == "wall":                       # 5 mm luft mot väggen
        g = rot(0, 0.005, f)
        x, z = x + g[0], z + g[1]
    r = rot(*a, yaw)
    return x - r[0], z - r[1], yaw


def foot(item, x, z, yaw):
    x0, _, z0, x1, _, z1 = BND[item]
    q = [rot(a, b, yaw) for a in (x0, x1) for b in (z0, z1)]
    return x + min(p[0] for p in q), x + max(p[0] for p in q), z + min(p[1] for p in q), z + max(p[1] for p in q)


def own(folder, name):                       # egna motiv från tavel- och rekvisitatråden
    m = MOD / DE / folder / f"SO_{name}.et.meta"
    g = m.exists() and re.search(r'Name "\{([0-9A-F]{16})\}', m.read_text(encoding="utf-8"))
    return f"{{{g[1]}}}{DE}{folder}/SO_{name}.et" if g else None


MOTIV = {"PaintingBig": [("Tavlor", "Tavla_Big_AlgarVinter")], "PaintingSmall": [("Tavlor", "Tavla_Small_Dalahast"), ("Tavlor", "Tavla_Small_RottHus")],
         "PosterA1": [("Rekvisita", "Affisch_" + n) for n in ("Norrland", "Midsommar", "Arvikafestivalen2004")], "PosterA3": [("Rekvisita", "Affisch_Kraftskiva")],
         "Photo": [("Rekvisita", "Foto_" + n) for n in ("Sommarstugan", "Algen", "Norrsken", "Lucia", "Eka", "Bjorkar")], "Carpet_03_base": [("Rekvisita", "Matta_BlaVit")]}
REK = {n: f"{PDIR}/Reklam/SO_Reklam_{n}.et" for n in D.REKLAM}      # GUID:erna är fasta (guids.json), filerna skrivs längre ner
LOOSE = set()
used, furn, placed, tops = collections.Counter(), [], [], {}
for n, (item, lev, x, z, f, mode, h) in enumerate(L):
    X, Z, yaw = place(item, x, z, f, mode)
    b, F = BND[item], FLOOR[lev]
    if h == "window":
        y = F + 0.85 + 0.71
    elif item == "Sink_01":
        y = F - 0.08                         # överkanten 86 cm över golvet
    elif h == "tak":
        y = CEIL[lev] - b[4]
    elif isinstance(h, tuple) and h[0] == "mid":
        y = F + h[1] - (b[1] + b[4]) / 2
    elif isinstance(h, tuple):
        y = tops[lev, h[1]] - b[1]
    else:
        y = F + h - (b[1] if -0.05 < b[1] < 0 or b[1] > 0 and item not in FREE else 0)
    if h == 0 or isinstance(h, tuple) and h[0] == "on":
        tops[lev, item] = y + b[4]
    r = ref(ITEM[item])
    if item in MOTIV:
        r = own(*MOTIV[item][used[item] % len(MOTIV[item])]) or r
        used[item] += 1
    if item.startswith("Rek_"):
        r = f'{{{gid("res:rek:" + item[4:])}}}{REK[item[4:]]}'
    s = child("GenericEntity", r, f"furn:{item}:{lev}:{x:.2f}:{z:.2f}:{f}:{h if isinstance(h, tuple) else ''}", (X, y, Z), yaw, hier=loose(ITEM[item] if item.startswith("Rek_") else re.sub(r"^\{\w+\}", "", r)))
    if item == "Guitar" and h == D.LUTAD:      # lutad mot väggen bakom sig: halsen uppåt, strängarna mot rummet
        s = re.sub(r"\n   (?:angles [^\n]+\n   )?}\n$|\n   angles [^\n]+\n  }\n$|\n  }\n$", f"\n   angles 78 {(yaw + 180) % 360:g} 0\n  }}\n", s)
    furn.append(s)
    LOOSE.update([item] if "Hierarchy" in furn[-1] else [])
    placed.append((lev, item, foot(item, X, Z, yaw), y + b[1], y + b[4]))

# ------------------------------------------------------------------ kontroller
report = []


def hit(a, b, e=0.0):
    return a[0] < b[1] - e and a[1] > b[0] + e and a[2] < b[3] - e and a[3] > b[2] + e


G_, RAD = 0.05, 0.45
AREA = {0: (W, 15.75, S, N), 1: (W, E, S, N), 2: (-19.9, 19.9, 4.5, 9.4), 3: (-2.2, 2.2, -6.4, -4.5)}
START = {0: (0.0, -3.4), 1: (5.0, 0.5), 2: (0.0, 5.6), 3: (0, -6.0)}
GOALS = {0: {"perrongdörren": (0, 3.6), "kioskdisken": (-3.9, -2.5), "biljettautomaterna": (1.7, -1.75), "kontorsdörren": (-4.2, 3.35), "inne i kontoret": (-6.6, 3.2),
             "skrivbordet": (-7.0, 1.2), "inne i kiosken": (-7.0, -2.6), "trappans fot": (3.7, -3.4), "inne i wc": (5.6, -2.8), "handfatet": (6.4, -2.5), "toaletten": (7.7, -2.7),
             "förvaringen": (6.6, 2.6), "boxarna": (6.5, 0.1), "magasinsdörren": (8.1, 2.45), "magasinet": (12.5, 0), "porten söder": (12.5, -2.6), "porten norr": (12.5, 2.6),
             "bänken i väntsalen": (-3.6, 1.0)},
         1: {"trappans topp": (3.7, 2.6), "vardagsrummet": (-0.4, 1.6), "soffan": (0.0, -1.9), "köksarchen": (-2.9, -1.6), "köksbänken": (-6.0, -1.6), "arbetsrummet": (-5.5, 2.2),
             "skrivbordet": (-4.9, 3.2), "sovrummet": (6.2, 1.3), "badrummet": (6.4, -2.5), "badkaret": (7.2, -3.0), "övre fönstret": (4.4, -3.5)},
         2: {"västra rampen": (-12, 5.1), "östra rampen": (18.2, 5.1), "magasinsporten": (12.5, 5.2), "perrongens västra ände": (-19, 7.5), "östra ände": (19, 7.5)},
         3: {"entrédörren": (0, -5.0)}}
for lev in range(4):
    F = FLOOR[lev]
    x0, x1, z0, z1 = AREA[lev]
    obst = [(m, r) for l, m, r, y0, _ in placed if l == lev and m not in FREE and F - 0.3 < y0 < F + 1.5]   # inte det som står på skåp eller på marken utanför
    # huset självt: alla kollisionssolider som skär kroppshöjden (dörrhål är öppna, överstycken ligger ovanför)
    walls = [((s[0], s[3], s[2], s[5]), s[6]) for s in INFO["solids"] if s[1] < F + 1.90 and s[4] > F + 0.12 and s[6] not in ("roof", "gable", "ramp")]
    if lev == 1:
        walls.append(((INFO["SX0"], INFO["SX1"], INFO["WELL"], INFO["ST1"]), "trapphål"))
    if lev == 0:
        walls.append(((INFO["SX0"], INFO["SX1"], INFO["ST0"], INFO["ST1"]), "trappa"))
    nx, nz = round((x1 - x0) / G_), round((z1 - z0) / G_)
    occ = [[False] * nz for _ in range(nx)]
    for q in [w for w, _ in walls] + [o for _, o in obst]:
        for a in range(max(0, int((q[0] - RAD - x0) / G_) - 1), min(nx, int((q[1] + RAD - x0) / G_) + 2)):
            for b in range(max(0, int((q[2] - RAD - z0) / G_) - 1), min(nz, int((q[3] + RAD - z0) / G_) + 2)):
                dx = max(q[0] - (x0 + (a + .5) * G_), 0, x0 + (a + .5) * G_ - q[1])
                dz = max(q[2] - (z0 + (b + .5) * G_), 0, z0 + (b + .5) * G_ - q[3])
                if dx * dx + dz * dz < RAD * RAD:
                    occ[a][b] = True

    def cell(p, r):
        c, k = (int((p[0] - x0) / G_), int((p[1] - z0) / G_)), int(r / G_)
        near = [((a - c[0]) ** 2 + (b - c[1]) ** 2, (a, b)) for a in range(max(0, c[0] - k), min(nx, c[0] + k + 1))
                for b in range(max(0, c[1] - k), min(nz, c[1] + k + 1)) if not occ[a][b]]
        return min(near)[1] if near else None

    s = cell(START[lev], 0.3)
    seen = {s} if s else set()
    dq = collections.deque(seen)
    while dq:
        a, b = dq.popleft()
        for n in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
            if 0 <= n[0] < nx and 0 <= n[1] < nz and n not in seen and not occ[n[0]][n[1]]:
                seen.add(n)
                dq.append(n)
    for name, p in GOALS[lev].items():
        c = cell(p, 0.35)
        report.append((lev, f"90 cm väg till {name}", bool(c and c in seen)))
    for o in INFO["openings"]:               # dörrarnas slagytor (lokal +Z)
        if o["kind"] not in ("inner", "glass", "metal"):
            continue
        d, w = rot(0, 1, o["yaw"]), o["w"] / (2 if o["kind"] == "metal" else 1)
        out = not o["kind"] == "inner"
        dl = 1 if o["level"] else (0 if not out else 2 if o["yaw"] == 0 else 3)
        if dl != lev:
            continue
        cx, cz = (o["c"], o["u"]) if o["ax"] == "x" else (o["u"], o["c"])
        a0, a1 = o["t"] / 2, o["t"] / 2 + w
        hw = o["w"] / 2
        q = (min(d[0] * a0, d[0] * a1) + cx - hw * abs(d[1]), max(d[0] * a0, d[0] * a1) + cx + hw * abs(d[1]),
             min(d[1] * a0, d[1] * a1) + cz - hw * abs(d[0]), max(d[1] * a0, d[1] * a1) + cz + hw * abs(d[0]))
        bad = [m for m, r in obst if hit(q, r)] + [t for r, t in walls if hit(q, r, 0.03) and t not in ("ext", "platform", "porch")]
        report.append((lev, f"dörrens slagyta {o['kind']} x {cx:.2f} z {cz:.2f}" + (f" krockar {bad}" if bad else ""), not bad))
    for a, (m, r) in enumerate(obst):
        for m2, r2 in obst[a + 1:]:
            if hit(r, r2, 0.02) and not {m, m2} <= {"ChairOld_01", "TableKitchen_01"} and not {m, m2} <= {"Pallet", "Kartonger"} and m != m2 != "Lada" and {m, m2} != {"BenchOffice", "Rad130"}:
                report.append((lev, f"{m} står i {m2}", False))
        bw = [t for q, t in walls if hit(r, q, 0.02)]
        if bw or r[0] < x0 - 0.02 or r[1] > x1 + 0.02 or r[2] < z0 - 0.02 or r[3] > z1 + 0.02:
            report.append((lev, f"{m} står i {set(bw) or 'yttervägg'} {[round(c, 2) for c in r]}", False))
    for l, m, r, y0, y1 in placed:           # tavlor bara på hel vägg
        if l == lev and m.startswith(HANG) and m != "PhoneTable":
            for o in INFO["openings"]:
                lo, hi, d0, d1 = (r[2], r[3], r[0], r[1]) if o["ax"] == "x" else (r[0], r[1], r[2], r[3])
                if o["y"] < y1 and o["y"] + o["h"] > y0 and abs((d0 + d1) / 2 - o["c"]) < 0.35 and lo < o["u"] + o["w"] / 2 + 0.1 and hi > o["u"] - o["w"] / 2 - 0.1:
                    report.append((lev, f"{m} hänger över {o['kind']} {[round(c, 2) for c in r]}", False))
for a, (l, m, r, y0, y1) in enumerate(placed):   # väggsaker får inte täcka varandra
    for l2, m2, r2, q0, q1 in placed[a + 1:]:
        if l == l2 and (m.startswith("Rek_") or m2.startswith("Rek_")) and hit(r, r2, -0.005) and y0 < q1 and q0 < y1:
            report.append((l, f"{m} och {m2} täcker varandra", False))
bad = [r for r in report if not r[2]]
put(HERE / "framkomlighet.txt", "\n".join(f"plan {a}  {'OK ' if ok else 'FEL'}  {c}" for a, c, ok in report) + "\n")
print(f"kontroller: {len(report) - len(bad)}/{len(report)} OK")
for r in bad:
    print("  FEL", *r[:2])
TMP.mkdir(parents=True, exist_ok=True)
(TMP / "moblering.json").write_text(json.dumps([[r[0], y0, r[2], r[1], y1, r[3], 0] for _, _, r, y0, y1 in placed]))
print("Hierarchy läggs på:", len(LOOSE), sorted(LOOSE))
if CHECK:
    sys.exit(bool(bad))

# ------------------------------------------------------------------ material
SD = "Assets/_SharedData/"
PAINT = ("Wood/ST_WoodPlanks_01_Paint_BCR", "Wood/ST_WoodPlanks_01_NMO")
PLASTER = ("Plaster/ST_Plaster_Clean_White_01_BCR", "Plaster/ST_Plaster_Clean_White_01_NMO")
METAL = ("Metal/ST_MetalPaint_Mate_1m_BCR", "Metal/ST_MetalPaint_Mate_1m_NMO")
CONC = ("Concrete/ST_Concrete_Clean_01_BCR", "Concrete/ST_Concrete_Clean_01_NMO")
two = lambda n: (n + "_BCR", n + "_NMO")  # noqa: E731
MATS = {
    "Panel": (PAINT, "0.86 0.64 0.28 1"), "Trim": (PLASTER, "1 1 0.97 1"), "Plinth": (two("Stone/Granite_01"), "0.75 0.74 0.72 1"),
    "Roof": (two("Roof/ST_roofing_tiles_ceramic_02"), "0.95 0.6 0.48 1"),
    "IntWall": (PLASTER, "0.96 0.94 0.86 1"), "Wainscot": (PAINT, "0.55 0.68 0.55 1"),
    "Floor": (("Wood/ST_WoodPlanks_03_BCR", "Wood/ST_WoodPlanks_01_NMO"), "0.78 0.62 0.45 1"),
    "Stone": (two("Floor/ST_Floor_Granite_Polished_01"), "0.85 0.84 0.8 1"),
    "Tile": (("Tiles/ST_Tiles_Mosaic_1m_01_BCR", "Tiles/ST_Tiles_Mosaic_1m_01_NMO"), "0.9 0.95 0.97 1"),
    "Wood": (("Wood/ST_WoodPlain_Mid_02_BCR", "Wood/ST_WoodPlain_Mid_01_NMO"), "0.8 0.7 0.6 1"),
    "Metal": (METAL, "0.2 0.21 0.23 1"), "Steel": (METAL, "0.05 0.16 0.1 1"), "Brick": (two("Brick/ST_Bricks_Clean_01"), "1 1 1 1"),
    "Asphalt": (two("Asphalt/ST_Asphalt_01"), "0.8 0.8 0.8 1"), "AsphaltOld": (two("Asphalt/ST_Asphalt_01_broken"), "0.62 0.62 0.62 1"),
    "StoneWorn": (two("Floor/ST_Floor_Granite_Polished_01"), "0.7 0.68 0.62 1"), "Edge": (CONC, "0.72 0.71 0.68 1"), "Line": (PLASTER, "1 1 1 1"),
    "Ballast": (two("Soil/ST_Gravel_02"), "0.62 0.58 0.55 1"), "Rail": (two("Metal/ST_Metal_Rust_Coarse01_1m"), "0.55 0.5 0.48 1"),
}
LOW = {p.lower(): p for p in RDB}


def tex(n):
    p = LOW[(SD + n + ".edds").lower()]
    return f"{{{RDB[p]}}}{p}"


def emat(t, col, key):
    return (f'MatPBRMulti {{\n Color_1 {col}\n BCR_1 "{tex(t[0])}"\n NMO_1 "{tex(t[1])}"\n'
            f' UVTransform_1 MatUVTransform "{{{gid("uvt:" + key)}}}" {{\n  TilingU 1\n  TilingV 1\n }}\n Metalness_1 0\n}}\n')


XOBS = {n: f"{DIR}/SO_{n}.xob" for n in ("Station_01", "Station_01_Ruin", "Perrong_20m", "Perrong_Ramp", "Spar_20m", "Stoppbock", "Station_Visare")}
XG, EG = {}, {}
for n, x in XOBS.items():
    t = (MOD / (x + ".meta")).read_text(encoding="utf-8")
    XG[n] = f'{{{re.search(r"""Name "{([0-9A-F]{16})}""", t)[1]}}}{x}'
    for g, m in re.findall(r'AssignedMaterial "\{([0-9A-F]{16})\}' + DIR + r'/Data/SO_Station_(\w+)\.emat"', t):
        EG.setdefault(m, set()).add(g)
print("material i xob.meta:", {k: len(v) for k, v in sorted(EG.items())})
assert all(len(v) == 1 for v in EG.values()), "olika GUID för samma material i olika xob.meta"
missing = (set(MATS) | {"Grafik", "GrafikLjus"}) - set(EG)
assert not missing, f"saknas i xob.meta: {missing}"
for n, (t, col) in MATS.items():
    write(f"{DIR}/Data/SO_Station_{n}.emat", emat(t, col, n), min(EG[n]), "EMATResourceClass")
g = re.search(r'Name "\{([0-9A-F]{16})\}', (MOD / DIR / "Data/SO_Station_Grafik_BCR.edds.meta").read_text(encoding="utf-8")) \
    if (MOD / DIR / "Data/SO_Station_Grafik_BCR.edds.meta").exists() else \
    re.search(r'Name "\{([0-9A-F]{16})\}', (MOD / DIR / "Data/SO_Station_Grafik_BCR.tif.meta").read_text(encoding="utf-8"))
gt = f"{{{g[1]}}}{DIR}/Data/SO_Station_Grafik_BCR.edds"
for n, e in (("Grafik", ""), ("GrafikLjus", f' Emissive 1 1 1 1\n EmissiveLV 1\n EmissiveMap "{gt}"\n')):
    write(f"{DIR}/Data/SO_Station_{n}.emat", f'MatPBRBasic {{\n MetalnessScale 0\n BCRMap "{gt}"\n{e}}}\n', min(EG[n]), "EMATResourceClass")
RED = write(f"{DIR}/Data/SO_Station_Panel_Rod.emat", emat(PAINT, "0.42 0.1 0.07 1", "PanelRod"), gid("res:panelrod"), "EMATResourceClass")

for n in D.REKLAM:                                      # reklamaffischer: egna prefabs, kan hängas i vilket hus som helst
    t = re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', (MOD / DIR / f"Data/SO_Reklam_{n}_BCR.edds.meta").read_text(encoding="utf-8"))[1]
    em = write(f"{DIR}/Data/SO_Reklam_{n}.emat", f'MatPBRBasic : "{{6B8F1F3B06763CCF}}Assets/Props/Commercial/Posters/Data/Poster_motoservisnehoda02.emat" {{\n BCRMap "{t}"\n}}\n',
               gid("res:rekmat:" + n), "EMATResourceClass")
    write(REK[n], f'''GenericEntity : "{ref("Prefabs/Props/Commercial/Posters/PosterSingle_A1.et")}" {{
 ID "F0DBA538AC2A0552"
 components {{
  MeshObject "{{5872F0EB7FA40561}}" {{
   Materials {{
    MaterialAssignClass "{{{gid("ma:rek:" + n)}}}" {{
     SourceMaterial "Poster_A1_mat"
     AssignedMaterial "{em}"
    }}
   }}
  }}
 }}
}}
''', gid("res:rek:" + n), "EntityPrefabResourceClass")

# ------------------------------------------------------------------ innerdörr: karm och funktion från spelets Door_Metal_02, eget blad i trä (tools\dorrar\tradorr.py), ståldörren stoppade kulor
import sys as _s; _s.path.append(str(ROOT / "tools/dorrar")); from tradorr import XOB as TRADORR  # noqa: E401,E402,E702
dm = write(f"{DIR}/Data/SO_Station_Innerdorr.emat", emat(METAL, "0.9 0.9 0.87 1", "Innerdorr"), gid("res:innerdorr.emat"), "EMATResourceClass")
DP = "Prefabs/Structures/BuildingParts/Doors/"


def assign(key, src, dst):
    return f'Materials {{\n MaterialAssignClass "{{{gid(key)}}}" {{\n  SourceMaterial "{src}"\n  AssignedMaterial "{dst}"\n }}\n}}'


idoor = write(f"{PDIR}/SO_Station_Innerdorr.et", f'''GenericEntity : "{ref(DP + "DoorSet_Base.et")}" {{
 ID "{gid("ent:idoor")}"
 components {{
  MeshObject "{{61B367470698533A}}" {{
   Object "{ref("Assets/Structures/BuildingsParts/Doors/Door_Metal/DoorFrame_Metal_02_INT_COV_B.xob")}"
   {assign("ma:idoor1", "Door_Metal_B", dm)}
  }}
 }}
 {{
  GenericEntity : "{ref(DP + "Door_Metal_02_LEFT_INT_COV_B.et")}" {{
   ID "{gid("ent:idoorleaf")}"
   components {{
    DoorComponent "{{221C667A9F7D4B69}}" {{
     SoundFilename "{{20BF71F689270E57}}Sounds/Structures/_ShaderData/Doors/Structures_Door_Wooden_Handle.acp"
    }}
    MeshObject "{{309366462BDAFB24}}" {{
     Object "{TRADORR}"
     {assign("ma:idoor2", "SO_Innerdorr_Vit", dm)}
    }}
    Hierarchy "{{7642683606C70747}}" {{
     PivotID "socket_door_LEFT"
    }}
   }}
  }}
 }}
}}
''', gid("res:innerdorr.et"), "EntityPrefabResourceClass")

# bakdörrarna: spelets plåtdörrar slår inåt, våra utåt
sys.path.append(str(ROOT / "tools/dorrar"))
import utat  # noqa: E402
YDORR = write(f"{PDIR}/SO_Station_Ytterdorr.et", utat.metall(ref(DP + "DoorSet_Metal_01_A_EXT_B.et")), gid("res:ytterdorr.et"), "EntityPrefabResourceClass")

# ------------------------------------------------------------------ fönster, dörrar, möbler, ruin, byggnad
WD = "Prefabs/Structures/BuildingParts/Windows/Win_village_E_A/Win_village_e_a_130x"
PART = {"w182": ref(WD + "182_2_B.et"), "w142": ref(WD + "142_2_B.et"), "w72": ref(WD + "72_2_B.et"), "metal": YDORR, "inner": idoor,
        "R": ref(DP + "DoorSet_Office_E_Balcony_R_SPE.et"), "L": ref(DP + "DoorSet_Office_E_Balcony_L_SPE.et")}
kids = []
for n, o in enumerate(INFO["openings"], 1):
    k, yw = o["kind"], o["yaw"]
    if k == "open":
        continue
    x, z = (o["c"], o["u"]) if o["ax"] == "x" else (o["u"], o["c"])
    if k[0] == "w":
        kids.append(child("Building", PART[k], f"part:{n}", (x, o["y"] + o["h"] / 2, z), yw, hier=True))
        continue
    if k == "inner":                         # karmen är 11 cm djup (z -0.014..0.100): centrera i väggen
        r = rot(-0.0095, 0.043, yw)
        x, z = x - r[0], z - r[1]
    if k == "glass":                         # sett utifrån byter R och L plats på södra och norra sidan
        k = "R" if (o["u"] > 0) == (yw == 0) else "L"
    kids.append(child("GenericEntity", PART[k], f"part:{n}", (x, o["y"], z), yw))
nparts = len(kids)
FR = write(f"{PDIR}/Furniture/SO_Station_01_furniture_01.et",
           f'GenericEntity : "{ref("Prefabs/Structures/Core/BuildingFurniture_base.et")}" {{\n ID "{gid("ent:furnroot")}"\n components {{\n  Hierarchy "{{{gid("hier:furnroot")}}}" {{\n  }}\n }}\n {{\n' + "".join(furn) + " }\n}\n",
           gid("res:furn"), "EntityPrefabResourceClass")
kids.append(child("GenericEntity", FR, "furnchild", (0, 0, 0), 0))
VIS = write(f"{PDIR}/SO_Station_Visare.et", f'''GenericEntity {{
 ID "{gid("ent:visare")}"
 components {{
  SignalsManagerComponent "{{{gid("sm:visare")}}}" {{
  }}
  MeshObject "{{{gid("mo:visare")}}}" {{
   Object "{XG["Station_Visare"]}"
  }}
  RigidBody "{{{gid("rb:visare")}}}" {{
   ModelGeometry 1
   Static 1
  }}
  Hierarchy "{{{gid("hi:visare")}}}" {{
  }}
  ProcAnimComponent "{{{gid("pa:visare")}}}" {{
   Parameters {{
    ProcAnimParams "{{{gid("pp:visare")}}}" {{
     ResourceName "{ref("anims/proc/Clock_hands.pap")}"
     BoneNames {{
      "HourHand" "MinuteHand" ""
     }}
     SimulateOnDedicatedServer 0
    }}
   }}
  }}
 }}
}}
''', gid("res:visare"), "EntityPrefabResourceClass")
for k, yw in (("ost", 90), ("vast", 270)):                              # perrongklockans två tavlor, mitten som CLK i station.py
    kids.append(child("GenericEntity", VIS, "visare:" + k, (3.02, 3.18, 6.0), yw))
ruin = write(f"{PDIR}/Dst/SO_Station_01_Ruin.et", f'''StaticModelEntity : "{ref("Prefabs/Structures/Core/BuildingRuin_base.et")}" {{
 ID "{gid("ent:ruin")}"
 components {{
  MeshObject "{{5CAE9B8B9983D35F}}" {{
   Object "{XG["Station_01_Ruin"]}"
  }}
 }}
}}
''', gid("res:ruin"), "EntityPrefabResourceClass")
dst = ref("Prefabs/Structures/Core/Destruction/DestructibleBuildingComponent_Wood_Huge.ct")
house = write(f"{PDIR}/SO_Station_01.et", f'''SCR_DestructibleBuildingEntity : "{{A43A100E3C377DB2}}Prefabs/Structures/Core/Building_Base.et" {{
 ID "{gid("ent:house")}"
 components {{
  MeshObject "{{506EDA9D46FC6C06}}" {{
   Object "{XG["Station_01"]}"
   LODFactors {{
    500 75 3
   }}
  }}
  RigidBody "{{506EDA9CBE1B57FF}}" {{
   ModelGeometry 1
   Static 1
  }}
  SCR_DestructibleBuildingComponent "{{{gid("cmp:dst")}}}" : "{dst}" {{
   m_aEffects {{
    SCR_TimedPrefab Prefab_Ruins_01 {{
     m_bPersistent 1
     m_sRuinsPrefab "{ruin}"
    }}
   }}
  }}
 }}
 {{
{"".join(kids)} }}
}}
''', gid("res:house"), "EntityPrefabResourceClass")
ruinred = write(f"{PDIR}/Dst/SO_Station_01_Rod_Ruin.et", f'''StaticModelEntity : "{ruin}" {{
 ID "{gid("ent:ruin")}"
 components {{
  MeshObject "{{5CAE9B8B9983D35F}}" {{
   {assign("ma:redruin", "SO_Station_Panel", RED)}
  }}
 }}
}}
''', gid("res:ruinred"), "EntityPrefabResourceClass")
red = write(f"{PDIR}/SO_Station_01_Rod.et", f'''SCR_DestructibleBuildingEntity : "{house}" {{
 ID "{gid("ent:house")}"
 components {{
  MeshObject "{{506EDA9D46FC6C06}}" {{
   {assign("ma:red", "SO_Station_Panel", RED)}
  }}
  SCR_DestructibleBuildingComponent "{{{gid("cmp:dst")}}}" {{
   m_aEffects {{
    SCR_TimedPrefab Prefab_Ruins_01 {{
     m_sRuinsPrefab "{ruinred}"
    }}
   }}
  }}
 }}
}}
''', gid("res:housered"), "EntityPrefabResourceClass")
MODS = {}
for n in ("Perrong_20m", "Perrong_Ramp", "Spar_20m", "Stoppbock"):
    MODS[n] = write(f"{PDIR}/SO_{n}.et", f'''GenericEntity : "{ref("Prefabs/Props/Core/Props_Base.et")}" {{
 ID "{gid("ent:" + n)}"
 components {{
  MeshObject "{{5872F0EB7FA40561}}" {{
   Object "{XG[n]}"
   LODFactors {{
    300 60 3
   }}
  }}
  RigidBody "{{5872F0EB7DFB5A9D}}" {{
   ModelGeometry 1
   Static 1
  }}
 }}
}}
''', gid("res:" + n), "EntityPrefabResourceClass")

# ------------------------------------------------------------------ bilder, gångprov, testlager
def aim(p, t):
    d = [b - a for a, b in zip(p, t)]
    n = math.hypot(*d)
    return p, [c / n for c in d]


VIEWS = {"ute_gata": aim((-17, 5.5, -24), (0.5, 3.2, 0)), "ute_perrong": aim((-22, 6.5, 22), (1, 2.6, 3)), "ute_magasin": aim((26, 6, -17), (6, 2.6, 0)),
         "ute_entre": aim((-5.5, 1.75, -13), (0.4, 2.5, -4.5)), "perrong": aim((-12, 2.25, 7.3), (4, 2.3, 5.5)), "sparet": aim((-26, 2.2, 13.8), (0, 2.6, 6)),
         "fjarran": aim((-60, 14, -95), (0, 3, 0)), "vantsal_kiosk": aim((2.3, 2.3, 3.7), (-4.6, 1.5, -3.0)), "vantsal_tavla": aim((-4.4, 2.3, -3.9), (2.9, 1.9, 0.8)),
         "kiosk": aim((-5.2, 2.25, -0.9), (-8.2, 1.3, -3.6)), "kontor": aim((-5.3, 2.25, 3.9), (-8.4, 1.2, 0.8)), "wc": aim((4.8, 2.25, -3.9), (7.6, 1.1, -1.4)),
         "forvaring": aim((8.4, 2.25, 3.9), (4.9, 1.2, -0.6)), "magasin": aim((9.3, 2.25, 2.9), (14.6, 1.1, -2.0)), "trappa": aim((3.7, 2.2, -4.0), (3.7, 3.0, 1.0)),
         "ovre_hall": aim((5.3, F1 + 1.7, 3.9), (3.7, F1 + 0.6, -2.0)), "vardagsrum": aim((-2.4, F1 + 1.75, 3.6), (2.2, F1 + 0.6, -2.0)), "kok": aim((-3.3, F1 + 1.75, -3.9), (-7.4, F1 + 0.9, -0.8)),
         "arbetsrum": aim((-3.4, F1 + 1.75, 0.2), (-7.8, F1 + 0.6, 3.4)), "sovrum": aim((6.0, F1 + 1.75, -0.5), (8.0, F1 + 0.5, 3.4)), "badrum": aim((6.0, F1 + 1.75, -3.9), (8.2, F1 + 0.6, -1.4))}
R0, R1, RP = F0 + 1.02, F1 + 1.02, PT + 1.02
WALK = [("gata-vantsal", (0.78, R0, -6.0), (0.78, R0, -3.2)), ("vantsal-perrong", (0.78, R0, 3.0), (0.78, R0, 6.4)), ("vantsal", (0, R0, -3.2), (0, R0, 3.4)), ("till-kontor", (0, R0, 3.35), (-4.0, R0, 3.35)),
        ("kontorsdorr", (-4.0, R0, 3.35), (-6.4, R0, 3.35)), ("kontor-kiosk", (-5.65, R0, 0.9), (-5.75, R0, -1.0)), ("till-wc", (1.8, R0, -3.45), (4.0, R0, -3.45)), ("wc", (4.0, R0, -3.40), (6.0, R0, -3.40)),
        ("till-forvaring", (1.8, R0, 3.10), (6.8, R0, 3.10)), ("magasinsdorr", (7.4, R0, 2.45), (10.8, R0, 2.45)), ("portar", (12.5, R0, -4.6), (12.5, R0, 5.5)),
        ("trappa", (3.7, F0 + 1.02, INFO["ST0"] - 0.27), (3.7, R1, INFO["ST1"])), ("trappa-hall", (3.7, R1, 2.1), (3.7, R1, 3.1)), ("till-vardagsrum", (3.9, R1, 3.10), (1.3, R1, 3.10)),
        ("kok", (-1.2, R1, -1.60), (-4.4, R1, -1.60)), ("arbetsrum", (-1.6, R1, 1.40), (-4.6, R1, 1.40)), ("ovre-korridor", (5.03, R1, 3.0), (5.03, R1, -3.0)),
        ("sovrum", (5.03, R1, 1.00), (6.8, R1, 1.00)), ("badrum", (5.03, R1, -2.40), (7.0, R1, -2.40)), ("perrong", (-19, RP, 8.4), (19, RP, 8.4)), ("ramp-gata", (-7.9, 1.05, -5.4), (-2.3, RP, -5.4)),
        ("ramp-vast", (-11.9, 1.04, -0.6), (-11.9, RP, 4.6)), ("ramp-ost", (18.2, 1.04, -0.6), (18.2, RP, 4.6))]
fmt = lambda c: " ".join(f"{x:.3f}" for x in c)  # noqa: E731
PLAYV = ("perrong", "vantsal_kiosk", "trappa", "forvaring", "vardagsrum", "badrum")
STOP = [("kioskdisk", (-4.1, R0, -2.2), (-5.9, R0, -2.2)), ("trappracke-uppe", (5.0, R1, 0.0), (3.7, R1, 0.0)), ("perrongracke", (-18.8, RP, 5.4), (-18.8, RP, 3.9))]
put(ROOT / "speltest/station.txt", riktning.speltest("\n".join(["# skrivs av tools/station/gen_station.py. Röd variant har samma modell", "H SO_Station_01.et"] + [f"W {n} {fmt(a)} {fmt(b)}" for n, a, b in WALK]
                                          + [f"X {n} {fmt(a)} {fmt(b)}" for n, a, b in STOP] + [f"C {n} {fmt(VIEWS[n][0])} {fmt(VIEWS[n][1])}" for n in PLAYV] + ["B"]) + "\n"))
if SITE.exists():
    sx, sz, sy, _ = json.loads(SITE.read_text())
    TZ = 9.5 + 1.62                          # spårmitt 1.62 m från perrongkanten
    ent = [("SCR_DestructibleBuildingEntity", "SO_Station_1", house, 0, 0, 0, 0)]
    ent += [("GenericEntity", f"SO_Spar_{k + 2}", MODS["Spar_20m"], 20 * k, 0, TZ, 0) for k in (-1, 0, 1)]
    ent += [("GenericEntity", "SO_Stopp", MODS["Stoppbock"], 28.5, 0, TZ, 0), ("GenericEntity", "SO_Perrong", MODS["Perrong_20m"], -30, 0, 9.5, 0),
            ("GenericEntity", "SO_Perrongslut", MODS["Perrong_Ramp"], 20, 0, 9.5, 0)]
    # y räknas från marken för huset (RELATIVE_Y) men är absolut för modulerna (Props_Base saknar flaggan). Lägg alla delar på samma absoluta höjd så att spår och perrong passar ihop
    from tomt import ground
    put(MOD / "Worlds/SO_Test_GM_Layers/station.layer", riktning.lager("".join(
        f'{c} {n} : "{p}" {{\n coords {num(sx + x)} {num(sy + y - (ground(sx + x, sz + z) if c.startswith("SCR_") else 0))} {num(sz + z)}\n' + (f" angles 0 {a} 0\n" if a else "") + "}\n" for c, n, p, x, y, z, a in ent)))
    (TMP / "shots.txt").write_text("".join(f"{n}|{sx + p[0]:.2f} {sy + p[1]:.2f} {sz + p[2]:.2f}|{fmt(d)}\n" for n, (p, d) in VIEWS.items()), encoding="utf-8")
    print("tomt", sx, sz, "mark", sy, "bilder", len(VIEWS), "gångprov", len(WALK))
GUIDS.write_text(json.dumps(guids, indent=1, sort_keys=True), encoding="utf-8")
print(house, nparts, "fönster/dörrar,", len(furn), "möbler; röd:", red)
