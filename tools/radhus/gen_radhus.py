r"""Radhusen: material, innerdörr, möbler, ruin, byggnadsprefab och testlager.

Läser radhus.json (från radhus.py) och de .xob.meta som Workbench skrev vid importen (emat-GUID:erna).
Möblernas mått läses direkt ur spelets paket (matt.py), GUID:erna ur resourceDatabase.rdb.

    python tools\radhus\gen_radhus.py [--check]     --check: bara planlösningens kontroller + moblering.json

Skriver bara filer vars innehåll ändrats (se NOTES.md) och ändrar aldrig GUID:er.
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
import matt  # noqa: E402
import plan as P  # noqa: E402
import rdb  # noqa: E402
import saker  # noqa: E402
import wb  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MOD = ROOT / "mod" / "SkandinaviskaObjekt"
DIR = "Assets/Structures/Houses/Nordic/Radhus"
PDIR = "Prefabs/Structures/Houses/Nordic/Radhus"
CHECK = "--check" in sys.argv
GUIDS = HERE / "guids.json"
guids: dict[str, str] = json.loads(GUIDS.read_text()) if GUIDS.exists() else {}
RDB = rdb.parse_rdb(wb.Install().game_addons / "data" / "resourceDatabase.rdb")
INFO = json.loads((HERE / "radhus.json").read_text(encoding="utf-8"))
SITE = ROOT / ".tmp/radhus/site.json"         # (x, z, markhöjd, höjdskillnad) från tomt.py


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


def child(cls: str, prefab: str, key: str, pos, yaw: float, scale: float = 1, hier: bool = False) -> str:
    """hier: lägg till Hierarchy. Utan den sitter barnet inte fast i huset i spelet och blir kvar i luften när huset rivs
    (alla 288 vanilla-fönster i husprefabbar har den; fönsterprefaben själv har den inte)."""
    s = f'  {cls} : "{prefab}" {{\n   ID "{gid("ent:" + key)}"\n   coords {" ".join(num(v) for v in pos)}\n'
    if hier:
        s = s.replace("   coords ", f'   components {{\n    Hierarchy "{{{gid("hier:" + key)}}}" {{\n    }}\n   }}\n   coords ', 1)
    if yaw % 360:
        s += f"   angles 0 {yaw % 360:g} 0\n"
    if scale != 1:
        s += f"   scale {scale:g}\n"
    return s + "  }\n"


def rot(lx, lz, yaw):
    t = math.radians(yaw)          # yaw = kompassriktning för lokal +Z (x öst, z nord)
    return lx * math.cos(t) + lz * math.sin(t), -lx * math.sin(t) + lz * math.cos(t)


# ------------------------------------------------------------------ möblering (lokala u, v; samma i alla fyra husen)
FU, CI, DE = "Prefabs/Props/Furniture/", "Prefabs/Props/Civilian/", "Prefabs/Props/Decorations/"
ITEM = {n: FU + n + ".et" for n in (
    "Faucet_01/Faucet_01 Sofa_01 TableCoffee_01 Armchair_01 Dresser_01 TVSet_01 TableKitchen_01 ChairOld_01 Kitchen_02 Fridge_01 Stove_01 "
    "KitchenHood_01 Toilet_01 Sink_01 WashingMachine_01 Bathtub_02 MirrorBathroom_01 Bed_02 BedDouble_01 Nightstand_02 "
    "Wardrobe_01 Wardrobe_02 Desk_01_short ChairOffice_01 ShoeCabinet_01 LampInterior_01 Carpet_01 Carpet_02 Carpet_03_base").split()}
ITEM |= {
    "Bookshelf_01": FU + "Bookshelf_01/Bookshelf_01.et", "LampInterior_02": FU + "LampInterior_02/LampInterior_02_Yellow.et",
    "TableSmall_01": FU + "TableSmall_01/TableSmall_01_LightWood.et",
    "Curtain_big": FU + "CurtainsWindow_01/CurtainsWindow_01_V1_big_folded_V1.et",
    "Curtain_small": FU + "CurtainsWindow_01/CurtainsWindow_01_small_V1.et",
    "CoatHook_01": CI + "CoatHook_01.et", "Computer_E_01": CI + "Computer_E_01/Computer_E_01_on.et",
    "Radio": CI + "RadioSmall_01_red.et", "AlarmClock": CI + "AlarmClock_01/AlarmClock_01_blue_V1.et",
    "Clock": CI + "ClockUniversal_01.et", "Photo": CI + "TablePhotoFrame_01/TablePhotoFrame_01_base.et",
    "Begonia": DE + "Flowerpots/FlowerpotFlowers_01/FlowerpotFlowers_01_begonia_white.et",
    "Books": CI + "Notebook_01_Stack.et", "Basket": CI + "BasketWicker_01.et",
    "PaintingBig": DE + "Paintings/PaintingBig_01_V3.et", "PaintingSmall": DE + "Paintings/PaintingSmall_01_V2.et",
    "PosterA1": "Prefabs/Props/Commercial/Posters/PosterSingle_A1.et", "PosterA3": "Prefabs/Props/Commercial/Posters/PosterSingle_A3.et",
    "Picnic": CI + "PicnicTable/PicnicTable_01.et", "Grill": FU + "SkewerGrill_01/SkewerGrill_01.et",
    "Bin": "Prefabs/Props/Garbage/Bins/TrashBin_02.et", "Mailbox": "Prefabs/Props/Services/Post/Mailbox_02.et",
}
ITEM["Blandare"] = ITEM.pop("Faucet_01/Faucet_01")
ITEM |= saker.ITEM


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
BND["Sink_01"] = [*BND["Sink_01"][:2], 0.0, *BND["Sink_01"][3:]]      # fatets baksida mot väggen: avloppsröret (z -0.074) går in i den
BND["Blandare"] = [*BND["Blandare"][:2], 0.034, *BND["Blandare"][3:]]
HANDFAT_Y, BLANDARE_Y = -0.08, 1.068          # origo över golvet: överkanten 86 cm; blandaren 1.148 över handfatets origo som i spelets ladugård
BREV = ["Svart", "Gron", "Rod", "Vit"]       # egna brevlådor, en färg per hushåll (origo i marken)
FREE = {"Blandare", "Carpet_01", "Carpet_02", "Carpet_03_base", "Curtain_big", "Curtain_small", "CoatHook_01", "Computer_E_01", "Radio",
        "AlarmClock", "Clock", "Photo", "Begonia", "Books", "PaintingBig", "PaintingSmall", "PosterA1", "PosterA3", "TVSet_01",
        "KitchenHood_01", "MirrorBathroom_01"}          # tar ingen golvyta
FREE |= set(saker.ITEM) - saker.GOLV
FACE_X = {"Fridge_01"}                                  # framsidan är lokal +X
N_, E_, S_, V_ = 0, 90, 180, 270                        # riktningar (norr = +v, öster = +u i lokala mått)
W, D = P.W, P.D
# (möbel, plan, u, v, framsidans riktning, "wall"/"free", höjd)
#   wall: (u, v) = punkt på väggytan bakom möbelns mitt; free: möbelns mitt
#   höjd: tal över golvet, ("on", möbel) eller ("mid", h) = mitten på höjden h
LAYOUT = [
    # hall
    ("ShoeCabinet_01", 0, 0.0, 0.57, E_, "wall", 0),
    ("CoatHook_01", 0, 0.0, 0.57, E_, "wall", ("mid", 1.70)),
    ("Carpet_01", 0, 1.35, 0.95, N_, "free", 0.002),
    ("PosterA3", 0, P.A_U - P.P2, 3.10, V_, "wall", ("mid", 1.55)),
    # kök: kyl, bänk, spis i rad längs norrväggen; matplats vid fönstret
    ("Fridge_01", 0, 2.87, 3.68, S_, "wall", 0),
    ("Kitchen_02", 0, 4.36, 3.68, S_, "wall", 0),
    ("Stove_01", 0, 5.83, 3.68, S_, "wall", 0),
    ("KitchenHood_01", 0, 5.83, 3.68, S_, "wall", ("mid", 1.80)),
    ("Carpet_03_base", 0, 4.62, 1.15, N_, "free", 0.004),
    ("TableKitchen_01", 0, 5.10, 0.95, N_, "free", 0),
    ("ChairOld_01", 0, 4.75, 1.62, S_, "free", 0),
    ("ChairOld_01", 0, 5.45, 1.62, S_, "free", 0),
    ("ChairOld_01", 0, 4.15, 0.95, E_, "free", 0),
    ("ChairOld_01", 0, 6.00, 0.95, V_, "free", 0),
    ("Begonia", 0, 5.10, 0.85, N_, "free", ("on", "TableKitchen_01")),
    ("Curtain_big", 0, 4.40, 0.0, N_, "wall", "window"),
    ("Clock", 0, W, 2.20, V_, "wall", ("mid", 1.90)),
    # wc och tvätt
    ("Toilet_01", 0, 4.10, 3.81, N_, "wall", 0),
    ("WashingMachine_01", 0, 5.05, 3.81, N_, "wall", 0),
    ("Sink_01", 0, W - 0.01, 5.05, V_, "wall", 0),
    ("MirrorBathroom_01", 0, W - 0.01, 5.05, V_, "wall", ("mid", 1.60)),
    ("Basket", 0, 5.90, 4.18, V_, "free", 0),
    # vardagsrum: soffa mot väggen, tv mitt emot, bokhylla, fåtölj
    ("Carpet_02", 0, 1.95, 8.15, N_, "free", 0.002),
    ("Sofa_01", 0, 0.0, 8.15, E_, "wall", 0),
    ("TableCoffee_01", 0, 1.95, 8.15, E_, "free", 0),
    ("Books", 0, 1.95, 8.40, E_, "free", ("on", "TableCoffee_01")),
    ("Armchair_01", 0, 3.35, 9.25, 240, "free", 0),
    ("Dresser_01", 0, W, 7.75, V_, "wall", 0),
    ("TVSet_01", 0, W - 0.08, 7.75, V_, "wall", ("on", "Dresser_01")),
    ("Photo", 0, W - 0.20, 8.32, V_, "wall", ("on", "Dresser_01")),
    ("Bookshelf_01", 0, 4.90, 5.82, N_, "wall", 0),
    ("LampInterior_02", 0, 5.85, 9.45, 225, "free", 0),
    ("PaintingBig", 0, 0.0, 8.15, E_, "wall", ("mid", 1.65)),
    ("Curtain_big", 0, 1.90, D, S_, "wall", "window"),
    # litet sovrum
    ("Bed_02", 1, 0.56, 0.0, N_, "wall", 0),
    ("Nightstand_02", 1, 1.42, 0.0, N_, "wall", 0),
    ("AlarmClock", 1, 1.42, 0.12, N_, "wall", ("on", "Nightstand_02")),
    ("PosterA3", 1, 0.0, 1.30, E_, "wall", ("mid", 1.55)),
    ("PosterA1", 1, P.A_U - P.P2, 1.05, V_, "wall", ("mid", 1.55)),
    ("Curtain_small", 1, 1.15, 0.0, N_, "wall", "window"),
    # tonårsrum mot gatan
    ("Bed_02", 1, 5.73, 0.0, N_, "wall", 0),
    ("Desk_01_short", 1, P.A_U + P.P2, 1.25, E_, "wall", 0),
    ("Computer_E_01", 1, P.A_U + P.P2 + 0.12, 1.25, E_, "wall", ("on", "Desk_01_short")),
    ("ChairOffice_01", 1, 3.62, 1.25, V_, "free", 0),
    ("Wardrobe_02", 1, 5.55, 4.10, S_, "wall", 0),
    ("PosterA1", 1, W, 1.45, V_, "wall", ("mid", 1.60)),
    ("PosterA3", 1, 4.25, 4.10, S_, "wall", ("mid", 1.60)),
    ("Curtain_big", 1, 4.40, 0.0, N_, "wall", "window"),
    # badrum
    ("Bathtub_02", 1, 5.835, 5.25, S_, "free", 0),
    ("Sink_01", 1, 3.92, 6.27, S_, "wall", 0),
    ("MirrorBathroom_01", 1, 3.92, 6.27, S_, "wall", ("mid", 1.60)),
    ("Toilet_01", 1, 4.86, 6.27, S_, "wall", 0),
    # stora sovrummet
    ("BedDouble_01", 1, W, 8.15, V_, "wall", 0),
    ("Nightstand_02", 1, W, 6.71, V_, "wall", 0),
    ("Nightstand_02", 1, W, 9.58, V_, "wall", 0),
    ("AlarmClock", 1, W - 0.12, 6.71, V_, "wall", ("on", "Nightstand_02")),
    ("Photo", 1, W - 0.12, 9.58, V_, "wall", ("on", "Nightstand_02")),
    ("Carpet_01", 1, 3.20, 8.40, N_, "free", 0.002),
    ("PaintingBig", 1, W, 8.15, V_, "wall", ("mid", 1.65)),
    ("PaintingSmall", 1, P.A_U + P.P2, 8.70, E_, "wall", ("mid", 1.55)),
    ("Curtain_big", 1, 4.60, D, S_, "wall", "window"),
    # övre hallen
    ("Wardrobe_01", 1, 0.0, 8.55, E_, "wall", 0),
    ("TableSmall_01", 1, 1.72, 9.45, N_, "free", 0),
    ("Begonia", 1, 1.72, 9.45, N_, "free", ("on", "TableSmall_01")),
    ("PaintingSmall", 1, P.A_U - P.P2, 8.50, V_, "wall", ("mid", 1.55)),
    ("Curtain_small", 1, 1.20, D, S_, "wall", "window"),
    # ute: soptunna och brevlåda mot gatan, bord och grill på altanen
    ("Bin", -1, 5.85, -P.T_EXT - 0.06, S_, "wall", 0),
    ("Mailbox", -1, 2.75, -2.55, S_, "free", 0),
    ("Picnic", 2, 1.75, D + P.T_EXT + 1.70, N_, "free", 0.07),
    ("Grill", 2, 5.60, D + P.T_EXT + 2.55, N_, "free", 0),
]
# tavlor och affischer som togs bort 2026-12-30 (för många, ärende 53): (möbel, plan, v). Raderna står kvar så att de andras GUID inte ändras.
BORT = {("PosterA3", 0, 3.10), ("PosterA1", 1, 1.05), ("PosterA3", 1, 4.10), ("PaintingSmall", 0, 4.60), ("PaintingSmall", 0, 0.95)}
FLOOR = {-1: 0.0, 0: P.F0, 1: P.F1, 2: P.F0 - 0.03}
WIN_MID = {o[0]: o[3] + o[5] / 2 for o in P.OPEN}


def place(i, item, u, v, face, mode):
    """-> (x, z, yaw) för prefabens origo i världens mått (bostad i)"""
    x0, _, z0, x1, _, z1 = BND[item]
    wx, wz = P.ux(i, u), P.vz(i, v)
    f = P.yaw(i, face)
    if item in FACE_X:
        yaw = (f - 90) % 360
        a = (x0 if mode == "wall" else (x0 + x1) / 2, (z0 + z1) / 2)
    else:
        yaw = f
        a = ((x0 + x1) / 2, z0 if mode == "wall" else (z0 + z1) / 2)
    if mode == "wall":                       # 5 mm luft mot väggen
        g = rot(0, 0.005, f)
        wx, wz = wx + g[0], wz + g[1]
    r = rot(*a, yaw)
    return wx - r[0], wz - r[1], yaw


def foot(item, x, z, yaw):
    x0, _, z0, x1, _, z1 = BND[item]
    q = [rot(a, b, yaw) for a in (x0, x1) for b in (z0, z1)]
    return x + min(p[0] for p in q), x + max(p[0] for p in q), z + min(p[1] for p in q), z + max(p[1] for p in q)


# egna motiv per bostad (ärver vanilla-föräldrarna, samma mått)
def own(folder, name):
    m = MOD / DE / folder / f"SO_{name}.et.meta"
    g = m.exists() and re.search(r'Name "\{([0-9A-F]{16})\}', m.read_text(encoding="utf-8"))
    return f"{{{g[1]}}}{DE}{folder}/SO_{name}.et" if g else None


T, R = "Tavlor", "Rekvisita"
MOTIV = {
    "PaintingBig": [(T, "Tavla_Big_" + n) for n in ("Stadshuset", "BonadBortaBra", "AlgarVinter", "Tuvstarr", "BonadHjarterum",
                                                   "BonadHallTruten", "BonadVantar")],
    "PaintingSmall": [(T, "Tavla_Small_" + n) for n in ("Dalahast", "RottHus", "AlgSkogsbryn", "Midsommardans", "BonadEgenHard",
                                                       "BonadMorgonstund")],
    "PosterA1": [(R, "Affisch_" + n) for n in ("Dansband", "Arvikafestivalen2004", "Midsommar", "Norrland", "Nationaldag")],
    "PosterA3": [(R, "Affisch_" + n) for n in ("Fika", "Loppis", "Kraftskiva", "Allemansratten")],
    "Photo": [(R, "Foto_" + n) for n in ("Sommarstugan", "Dalarna", "Midsommar")],
    "Carpet_03_base": [(R, "Matta_" + n) for n in ("BlaVit", "RodGra")],
}
SCALE = {"Rod": 1.43}                        # draperistången når från vägg till vägg (2.06 m)
SURF_F = HERE / "surf.json"                   # uppmätta ytor: "möbel|lx|lz|maxhöjd" -> höjd över möbelns golv
SURF = json.loads(SURF_F.read_text()) if SURF_F.exists() else {}
need = {}


def yta(item, lx, lz, tak):
    """Högsta ytan på möbeln under höjden tak, ur modellens trianglar (samma som mätpluginen gav, utan Workbench)"""
    sys.path[:0] = [str(HERE.parent / "feedback"), str(HERE.parent / "vaggsaker")]
    import matt_alla as MA, numpy as np, spelfil
    p, tr = MA.mesh(spelfil.modell(ITEM[item])); a, q, c = (p[tr[:, k]] for k in range(3))
    d = (q[:, 0] - a[:, 0]) * (c[:, 2] - a[:, 2]) - (q[:, 2] - a[:, 2]) * (c[:, 0] - a[:, 0]); d[abs(d) < 1e-9] = np.nan
    u = ((lx - a[:, 0]) * (c[:, 2] - a[:, 2]) - (lz - a[:, 2]) * (c[:, 0] - a[:, 0])) / d; v = ((q[:, 0] - a[:, 0]) * (lz - a[:, 2]) - (q[:, 2] - a[:, 2]) * (lx - a[:, 0])) / d
    y = a[:, 1] + u * (q[:, 1] - a[:, 1]) + v * (c[:, 1] - a[:, 1]); ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (y < tak); return round(float(y[ok].max()), 3) if ok.any() else None


sink = []
used = collections.Counter()
furn = [[] for _ in range(P.N)]
placed = []                                  # (bostad, plan, möbel, fotavtryck, y0, y1)
for i in range(P.N):
    hosts = []
    for n, (item, lev, u, v, face, mode, h) in enumerate(LAYOUT + saker.BAS + saker.HUS[i]):
        x, z, yaw = place(i, item, u, v, face, mode)
        b, F = BND[item], FLOOR[lev]
        if h == "window":
            y = F + 0.85 + 0.71 if not (lev == 0 and v == D) else F + 0.55 + 0.91
        elif isinstance(h, tuple) and h[0] == "mid":
            y = F + h[1] - (b[1] + b[4]) / 2
        elif isinstance(h, tuple):
            cx, cz = (sum(foot(item, x, z, yaw)[k:k + 2]) / 2 for k in (0, 2))
            _, hx, hz, hy, hyaw = min((math.hypot(cx - a[1], cz - a[2]), *a[1:]) for a in hosts if a[0] == (lev, h[1]))
            lx, lz = rot(cx - hx, cz - hz, -hyaw)
            key = f"{h[1]}|{lx:.2f}|{lz:.2f}|{h[2] if len(h) > 2 else BND[h[1]][4] + 0.05:.2f}"
            need[key] = 1
            if key not in SURF:
                SURF[key] = yta(h[1], lx, lz, h[2] if len(h) > 2 else BND[h[1]][4] + 0.05)
            if h[1] == "Kitchen_02" and lx > -0.98:      # diskhon sitter i bänkens högra del (lokalt x 0 till -0.9)
                sink.append((i, lev, f"{item} står i diskhon", False))
            y = hy + (SURF.get(key) or BND[h[1]][4]) - b[1]
        elif item == "Mailbox":
            y = 0.0
        elif item == "Sink_01":
            y = F + HANDFAT_Y
        else:
            y = F - b[1] + h if b[1] > -0.05 or item == "Picnic" else F + h
        if item == "Picnic":
            y = F + 0.07                     # benens underkant ligger 7 cm under origo
        hosts.append(((lev, item), x, z, y, yaw))
        r = ref(ITEM[item])
        if item == "Mailbox":
            r = own("../Nordic/Smaobjekt", "Brevlada_01_" + BREV[i]).replace("Decorations/../", "")
        if item in MOTIV:
            m = MOTIV[item]
            o = own(*m[(used[item]) % len(m)])
            used[item] += 1
            r = o or r
        if any((item, lev) == (a, c) and abs(v - w) < .001 for a, c, w in BORT):
            continue
        s = child("GenericEntity", r, f"furn:{i}:{n}", (x, y, z), yaw, SCALE.get(item, 1), loose(r.split("}", 1)[1]))
        if item == "Guitar":                  # lutad mot väggen bakom sig: halsen uppåt, strängarna mot rummet
            s = re.sub(r"\n   (?:angles [^\n]+\n)?  }\n$", f"\n   angles -78 {(yaw + 180) % 360:g} 0\n  }}\n", s) if "angles" in s else s.replace("\n  }\n", f"\n   angles -78 {(yaw + 180) % 360:g} 0\n  }}\n")
        furn[i].append(s)
        placed.append((i, lev, item, foot(item, x, z, yaw), y + b[1], y + b[4]))

# ------------------------------------------------------------------ kontroller
report = sink


def local(i, r):
    us = sorted(((x - P.CX[i]) * P.S[i] + W / 2) for x in r[:2])
    return us[0], us[1], r[2] - P.ZOFF[i], r[3] - P.ZOFF[i]


def hit(a, b, e=0.0):
    return a[0] < b[1] - e and a[1] > b[0] + e and a[2] < b[3] - e and a[3] > b[2] + e


G, RAD = 0.025, 0.45
AREA = {0: (0, W, 0, D), 1: (0, W, 0, D), 2: (0, W, D + P.T_EXT, D + P.T_EXT + 3.0)}
for i in range(P.N):
    for lev in (0, 1, 2):
        obst = [(m, local(i, r)) for j, l, m, r, _, _ in placed if j == i and l == lev and m not in FREE]
        walls = []
        for ax, c, a0, a1, wl in P.WALLS:
            if wl != lev:
                continue
            seg = [(a0, a1)]
            for o in P.OPEN:
                if o[1] == (ax, c) and o[6] == lev:
                    seg = [s for a, b in seg for s in ((a, min(b, o[2] - o[4] / 2)), (max(a, o[2] + o[4] / 2), b)) if s[1] - s[0] > 1e-6]
            for a, b in seg:
                walls.append((c - P.P2, c + P.P2, a, b) if ax == "u" else (a, b, c - P.P2, c + P.P2))
        if lev == 0:
            walls.append((0, P.ST_U, P.ST_V0 - 0.0, P.ST_V1))
        if lev == 1:
            walls.append((0, P.ST_U + 0.08, P.WELL_V0, P.ST_V1))
        u0, u1, v0, v1 = AREA[lev]
        nu, nv = round((u1 - u0) / G), round((v1 - v0) / G)
        occ = [[u0 + RAD > u0 + (a + .5) * G or u1 - RAD < u0 + (a + .5) * G or v0 + RAD > v0 + (b + .5) * G or v1 - RAD < v0 + (b + .5) * G
                for b in range(nv)] for a in range(nu)]
        for q in walls + [o[1] for o in obst]:
            for a in range(max(0, int((q[0] - RAD - u0) / G)), min(nu, int((q[1] + RAD - u0) / G) + 1)):
                for b in range(max(0, int((q[2] - RAD - v0) / G)), min(nv, int((q[3] + RAD - v0) / G) + 1)):
                    if q[0] - RAD < u0 + (a + .5) * G < q[1] + RAD and q[2] - RAD < v0 + (b + .5) * G < q[3] + RAD:
                        occ[a][b] = True
        start = {0: (1.15, 0.6), 1: (1.7, 7.1), 2: (4.6, D + P.T_EXT + 0.6)}[lev]
        goals = {0: {"kökets mitt": (3.9, 2.5), "framför kyl/bänk/spis": (4.6, 2.5), "vid spisen": (5.7, 2.5), "trappans fot": (0.55, 1.8),
                     "wc-dörren": (1.8, 4.75), "inne i wc": (3.3, 5.2), "vid handfatet": (5.1, 5.2), "vardagsrummet": (3.2, 8.3),
                     "altandörren": (4.6, 9.4), "vid soffan": (2.9, 7.6), "bokhyllan": (4.9, 6.85)},
                 1: {"litet sovrum": (1.75, 1.6), "gaturummet": (4.4, 2.8), "gatufönstret": (4.4, 0.6), "badrummet": (3.3, 5.0), "badkaret": (4.9, 4.75),
                     "stora sovrummet": (3.2, 7.4), "bakom sängen vid väggen": (3.2, 9.3), "övre hallens fönster": (1.3, 8.6), "vid hålet": (1.7, 3.6)},
                 2: {"altantrappan": (4.6, D + P.T_EXT + 2.5)}}[lev]

        def cell(p, r):
            c = int((p[0] - u0) / G), int((p[1] - v0) / G)
            k = int(r / G)
            best = min(((a - c[0]) ** 2 + (b - c[1]) ** 2, (a, b)) for a in range(max(0, c[0] - k), min(nu, c[0] + k + 1))
                       for b in range(max(0, c[1] - k), min(nv, c[1] + k + 1)) if not occ[a][b]) if any(
                not occ[a][b] for a in range(max(0, c[0] - k), min(nu, c[0] + k + 1)) for b in range(max(0, c[1] - k), min(nv, c[1] + k + 1))) else None
            return best and best[1]

        s = cell(start, 0.35)
        seen = {s} if s else set()
        dq = collections.deque(seen)
        while dq:
            a, b = dq.popleft()
            for n in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= n[0] < nu and 0 <= n[1] < nv and n not in seen and not occ[n[0]][n[1]]:
                    seen.add(n)
                    dq.append(n)
        for name, p in goals.items():
            c = cell(p, 0.30)
            report.append((i, lev, f"90 cm väg till {name}", bool(c and c in seen)))
        # dörrarnas slagytor
        for kind, wall, at, _, w, _, ol in P.OPEN:
            if kind == "door_int" and ol == lev:
                q = (P.A_U + P.P2, P.A_U + P.P2 + w, at - w / 2, at + w / 2) if wall[0] == "u" else \
                    (at - w / 2, at + w / 2, wall[1] - P.P2 - w, wall[1] - P.P2)
                bad = [m for m, r in obst if hit(q, r)]
                report.append((i, lev, f"dörrens slagyta {wall} v/u {at}" + (f" krockar {bad}" if bad else ""), not bad))
            if kind == "door_patio" and lev == 2:
                q = (at - w / 2, at + w / 2, D + P.T_EXT, D + P.T_EXT + w)
                bad = [m for m, r in obst if hit(q, r)]
                report.append((i, lev, "altandörrens slagyta" + (f" krockar {bad}" if bad else ""), not bad))
        # möbler i varandra, i väggar, utanför rummet
        for a, (m, r) in enumerate(obst):
            for m2, r2 in obst[a + 1:]:
                if hit(r, r2, 0.01) and not {m, m2} <= {"ChairOld_01", "TableKitchen_01"}:
                    report.append((i, lev, f"{m} står i {m2}", False))
            if any(hit(r, q, 0.01) for q in walls) or r[0] < u0 - 0.01 or r[1] > u1 + 0.01 or r[2] < v0 - 0.01 or r[3] > v1 + 0.01:
                report.append((i, lev, f"{m} står i en vägg {[round(c, 2) for c in r]}", False))
        # tavlor bara på hel vägg
        for j, l, m, r, y0, y1 in placed:
            if j == i and l == lev and m.startswith(("Painting", "Poster", "Clock", "Mirror", "CoatHook")):
                q = local(i, r)
                for kind, wall, at, sill, w, h, ol in P.OPEN:
                    if ol != lev:
                        continue
                    ax, c = ("v", 0.0) if wall == "front" else ("v", D) if wall == "back" else wall
                    lo, hi, d0, d1 = (q[2], q[3], q[0], q[1]) if ax == "u" else (q[0], q[1], q[2], q[3])
                    if d1 - d0 < 0.25 and abs((d0 + d1) / 2 - c) < 0.25 and lo < at + w / 2 + 0.1 and hi > at - w / 2 - 0.1:
                        report.append((i, lev, f"{m} hänger över {kind}", False))
put(SURF_F, json.dumps({k: SURF[k] for k in SURF if SURF[k]}, indent=0) + "\n")
miss = [k for k in need if k not in SURF]
print("ytor att mäta:", len(miss), "av", len(need))
_l = []
for k in miss:                               # indata till mätpluginen (SO_HallProbePlugin): möbel, sedan lodrät stråle
    a = k.split("|")
    _l.append((ref(ITEM[a[0]]), f"M {k} {a[1]} {a[2]} {a[3]} 0"))
(ROOT / ".tmp/radhus").mkdir(parents=True, exist_ok=True)
(ROOT / ".tmp/radhus/surf_probe.txt").write_text("".join(f"P {p}\n" + "".join(m + "\n" for q, m in _l if q == p)
                                                        for p in dict.fromkeys(q for q, _ in _l)), encoding="utf-8")
bad = [r for r in report if not r[3]]
put(HERE / "framkomlighet.txt", "\n".join(f"hus {a + 1} plan {b}  {'OK ' if ok else 'FEL'}  {c}" for a, b, c, ok in report) + "\n")
print(f"kontroller: {len(report) - len(bad)}/{len(report)} OK")
for r in bad:
    print("  FEL", *r[:3])
(ROOT / ".tmp/radhus").mkdir(parents=True, exist_ok=True)
(ROOT / ".tmp/radhus/moblering.json").write_text(json.dumps([[r[0], y0, r[2], r[1], y1, r[3], 0] for _, _, _, r, y0, y1 in placed]))
if CHECK:
    sys.exit(bool(bad))
if miss and "--efter-matning" not in sys.argv:
    # mät ytorna i Workbench (körs från run_radhus.py, som håller låset) och börja om med rätt höjder
    import shutil
    import subprocess
    pin, pw = ROOT / ".tmp/radhus/surf_in/hall_probe.txt", ROOT / ".tmp/radhus/surf"
    pin.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / ".tmp/radhus/surf_probe.txt", pin)
    subprocess.run([sys.executable, str(ROOT.parent / "workbench-api-baseline/tools/wb.py"), "run", "--plugin", "SO_HallProbePlugin",
                    "--source", str(ROOT / "tools/hallar/SO_HallProbePlugin.c"), "--project", str(MOD), "--world",
                    "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent", "--input", str(pin), "--work", str(pw), "--tag", "[SO]",
                    "--session", "nordic-radhus", "--timeout", "300"], cwd=ROOT)
    for ln in (pw / "profile/profile/hall_probe_out.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        a = ln.split()
        if a[0] == "M":
            SURF[a[1]] = float(a[2]) if len(a) > 2 else 0
            print("yta", ln)
    SURF_F.write_text(json.dumps(SURF, indent=0, sort_keys=True))
    sys.exit(subprocess.run([sys.executable, __file__, "--efter-matning"]).returncode)

# ------------------------------------------------------------------ material
SD = "Assets/_SharedData/"
PAINT = ("Wood/ST_WoodPlanks_01_Paint_BCR", "Wood/ST_WoodPlanks_01_NMO")
PLASTER = ("Plaster/ST_Plaster_Clean_White_01_BCR", "Plaster/ST_Plaster_Clean_White_01_NMO")
METAL = ("Metal/ST_MetalPaint_Mate_1m_BCR", "Metal/ST_MetalPaint_Mate_1m_NMO")
MATS = {
    "PanelA": (PAINT, "0.42 0.1 0.07 1"),        # falurött
    "PanelB": (PAINT, "0.95 0.94 0.9 1"),        # vitt
    "PanelC": (PAINT, "0.86 0.66 0.32 1"),       # ockra
    "PanelD": (PAINT, "0.42 0.47 0.5 1"),        # blågrått
    "Trim": (PLASTER, "1 1 1 1"),
    "Plinth": (("Concrete/ST_Concrete_Clean_01_BCR", "Concrete/ST_Concrete_Clean_01_NMO"), "0.62 0.61 0.58 1"),
    "Roof": (("Roof/ST_roofing_tiles_ceramic_03_BCR", "Roof/ST_roofing_tiles_ceramic_02_NMO"), "0.5 0.5 0.52 1"),
    "IntWall": (PLASTER, "0.95 0.95 0.92 1"),
    "Floor": (("Wood/ST_WoodPlanks_Floor_01_BCR", "Wood/ST_WoodPlanks_Floor_01_NMO"), "0.95 0.82 0.65 1"),
    "Tile": (("Tiles/ST_Tiles_Mosaic_1m_01_BCR", "Tiles/ST_Tiles_Mosaic_1m_01_NMO"), "0.9 0.95 0.97 1"),
    "Deck": (("Wood/ST_WoodPlanks_03_BCR", "Wood/ST_WoodPlanks_01_NMO"), "0.75 0.62 0.48 1"),
    "Metal": (METAL, "0.14 0.15 0.17 1"),
}
LOW = {p.lower(): p for p in RDB}


def tex(n):
    p = LOW[(SD + n + ".edds").lower()]
    return f"{{{RDB[p]}}}{p}"


def emat(t, col, key):
    return (f'MatPBRMulti {{\n Color_1 {col}\n BCR_1 "{tex(t[0])}"\n NMO_1 "{tex(t[1])}"\n'
            f' UVTransform_1 MatUVTransform "{{{gid("uvt:" + key)}}}" {{\n  TilingU 1\n  TilingV 1\n }}\n Metalness_1 0\n}}\n')


XOB, XG, EG = f"{DIR}/SO_Radhus_4.xob", {}, {}
XRUIN = f"{DIR}/SO_Radhus_4_Ruin.xob"
for x in (XOB, XRUIN):
    t = (MOD / (x + ".meta")).read_text(encoding="utf-8")
    XG[x] = re.search(r'Name "\{([0-9A-F]{16})\}', t)[1]
    for g, n in re.findall(r'AssignedMaterial "\{([0-9A-F]{16})\}' + DIR + r'/Data/SO_Radhus_(\w+)\.emat"', t):
        assert EG.setdefault(n, g) == g, f"{n}: olika GUID i {x}"
print("material i xob.meta:", sorted(EG))
missing = set(MATS) - set(EG)
assert not missing, f"saknas i xob.meta: {missing}"
for n, (t, col) in MATS.items():
    write(f"{DIR}/Data/SO_Radhus_{n}.emat", emat(t, col, n), EG[n], "EMATResourceClass")

# ------------------------------------------------------------------ innerdörr: karm och funktion från spelets Door_Metal_02, eget blad i trä (tools\dorrar\tradorr.py), ståldörren stoppade kulor
import sys as _s; _s.path.append(str(ROOT / "tools/dorrar")); from tradorr import XOB as TRADORR  # noqa: E401,E402,E702
dm = write(f"{DIR}/Data/SO_Radhus_Innerdorr.emat", emat(METAL, "0.9 0.9 0.87 1", "Innerdorr"), gid("res:innerdorr.emat"), "EMATResourceClass")
DP = "Prefabs/Structures/BuildingParts/Doors/"


def innerdorr(namn: str, k: str, blad: str, sockel: str, vinkel: str = "") -> str:
    return write(f"{PDIR}/{namn}.et", f'''GenericEntity : "{ref(DP + "DoorSet_Base.et")}" {{
 ID "{gid(f"ent:{k}")}"
 components {{
  MeshObject "{{61B367470698533A}}" {{
   Object "{ref("Assets/Structures/BuildingsParts/Doors/Door_Metal/DoorFrame_Metal_02_INT_COV_B.xob")}"
   Materials {{
    MaterialAssignClass "{{{gid(f"ma:{k}1")}}}" {{
     SourceMaterial "Door_Metal_B"
     AssignedMaterial "{dm}"
    }}
   }}
  }}
 }}
 {{
  GenericEntity : "{ref(DP + blad)}" {{
   ID "{gid(f"ent:{k}leaf")}"
   components {{
    DoorComponent "{{221C667A9F7D4B69}}" {{{vinkel}
     SoundFilename "{{20BF71F689270E57}}Sounds/Structures/_ShaderData/Doors/Structures_Door_Wooden_Handle.acp"
    }}
    MeshObject "{{309366462BDAFB24}}" {{
     Object "{TRADORR}"
     Materials {{
      MaterialAssignClass "{{{gid(f"ma:{k}2")}}}" {{
       SourceMaterial "SO_Innerdorr_Vit"
       AssignedMaterial "{dm}"
      }}
     }}
    }}
    Hierarchy "{{7642683606C70747}}" {{
     PivotID "{sockel}"
    }}
   }}
  }}
 }}
}}
''', gid("res:innerdorr.et" if k == "idoor" else f"res:{k}.et"), "EntityPrefabResourceClass")


idoor = innerdorr("SO_Radhus_Innerdorr", "idoor", "Door_Metal_02_LEFT_INT_COV_B.et", "socket_door_LEFT")
# gångjärn på andra sidan: stora sovrummet i två av de fyra (speglade) hemmen, där bladet annars stängde av golvet vid sängen (tools\dorrar)
idoor_h = innerdorr("SO_Radhus_Innerdorr_H", "idoorh", "Door_Metal_02_RIGHT_INT_COV_B.et", "socket_door_RIGHT", "\n     AngleRange -90")

# ------------------------------------------------------------------ fönster och dörrar
WD = "Prefabs/Structures/BuildingParts/Windows/Win_Office_E_A/"
PART = {"win195x142": ref(WD + "Win_Office_E_195x142_2_B.et"), "win195x182": ref(WD + "Win_Office_E_195x182_2_B.et"),
        "win90x142": ref(WD + "Win_Office_E_90x142_1_B.et"), "door_ext": ref(DP + "DoorSet_Village_E_01_R_EXT_ST_B_brown.et"),
        "door_patio": ref(DP + "DoorSet_Office_E_Balcony_R_SPE.et"), "door_int": idoor}
kids = []
for n, o in enumerate(INFO["openings"], 1):
    k = o["kind"]
    if k == "arch":
        continue
    x, y, z, yw = o["x"], o["y"], o["z"], o["yaw"]
    if k.startswith("win"):
        kids.append(child("Building", PART[k], f"part:{n}", (x, y + o["h"] / 2, z), yw, hier=True))
        continue
    if k == "door_int":                      # karmen är 11 cm djup (z -0.014..0.100): centrera i väggen
        r = rot(-0.0095, 0.043, yw)
        x, z = x - r[0], z - r[1]
    hoger = k == "door_int" and o["at"] == 7.05 and o["unit"] in (1, 3)
    kids.append(child("GenericEntity", idoor_h if hoger else PART[k], f"part:{n}", (x, y, z), yw))
nparts = len(kids)
for i in range(P.N):
    r = write(f"{PDIR}/Furniture/SO_Radhus_4_furniture_{i + 1:02d}.et",
              f'GenericEntity : "{ref("Prefabs/Structures/Core/BuildingFurniture_base.et")}" {{\n ID "{gid(f"ent:furnroot{i}")}"\n'
              f' components {{\n  Hierarchy "{{{gid(f"hier:furnroot{i}")}}}" {{\n  }}\n }}\n {{\n'
              + "".join(furn[i]) + " }\n}\n", gid(f"res:furn{i}"), "EntityPrefabResourceClass")
    kids.append(child("GenericEntity", r, f"furnchild{i}", (0, 0, 0), 0))

# ------------------------------------------------------------------ ruin och byggnad
ruin = write(f"{PDIR}/Dst/SO_Radhus_4_Ruin.et", f'''StaticModelEntity : "{ref("Prefabs/Structures/Core/BuildingRuin_base.et")}" {{
 ID "{gid("ent:ruin")}"
 components {{
  MeshObject "{{5CAE9B8B9983D35F}}" {{
   Object "{{{XG[XRUIN]}}}{XRUIN}"
  }}
 }}
}}
''', gid("res:ruin"), "EntityPrefabResourceClass")
dst = ref("Prefabs/Structures/Core/Destruction/DestructibleBuildingComponent_Wood_Huge.ct")
REL = f"{PDIR}/SO_Radhus_4.et"
house = write(REL, f'''SCR_DestructibleBuildingEntity : "{{A43A100E3C377DB2}}Prefabs/Structures/Core/Building_Base.et" {{
 ID "{gid("ent:house")}"
 components {{
  MeshObject "{{506EDA9D46FC6C06}}" {{
   Object "{{{XG[XOB]}}}{XOB}"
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
TMP = ROOT / ".tmp" / "radhus"


def cam(i, lev, u, v, h, tu, tv, th):
    """kamera i bostad i (lokala mått), riktad mot (tu, tv, th): lokal position och riktning i husets mått"""
    F = FLOOR[lev]
    p = (P.ux(i, u), F + h, P.vz(i, v))
    t = (P.ux(i, tu), F + th, P.vz(i, tv))
    d = [b - a for a, b in zip(p, t)]
    n = math.hypot(*d)
    return p, [c / n for c in d]


VIEWS = [("ute_syd", (-17, 5.5, -25), (0.5, -0.12, 0.84)), ("ute_altan", (-3.5, 2.6, 17), (0.1, -0.08, -1))]
VIEWS += [(n, *cam(*a)) for n, a in {
    "kok": (0, 0, 2.9, 0.6, 1.65, 4.8, 3.6, 0.9), "speglat_kok": (1, 0, 2.9, 0.6, 1.65, 4.8, 3.6, 0.9), "hus3_kok": (2, 0, 2.9, 0.6, 1.65, 4.8, 3.6, 0.9),
    "badrum": (0, 1, 3.6, 4.45, 1.7, 5.9, 5.5, 0.9), "hus2_badrum": (1, 1, 3.5, 5.6, 1.7, 5.9, 4.5, 1.2), "dusch": (0, 1, 4.7, 6.0, 1.7, 5.9, 4.3, 1.5), "wc": (0, 0, 3.5, 5.45, 1.65, 5.6, 4.3, 0.7),
    "vardagsrum": (0, 0, 5.5, 6.55, 1.7, 1.2, 9.0, 0.8), "hus3_vardagsrum": (2, 0, 5.5, 6.55, 1.7, 1.2, 9.0, 0.8),
    "vardagsrum_tv": (1, 0, 1.2, 6.9, 1.7, 5.8, 8.0, 0.8), "litet_sovrum": (0, 1, 2.1, 2.7, 1.7, 0.7, 0.2, 0.7),
    "tonarsrum": (0, 1, 3.9, 3.8, 1.7, 4.3, 0.3, 0.8), "skrivbord": (2, 1, 4.9, 2.9, 1.7, 2.6, 0.9, 0.8), "sovrum": (0, 1, 3.0, 9.3, 1.7, 5.8, 7.4, 0.7),
    "trappa": (0, 0, 1.75, 1.0, 1.65, 0.5, 5.0, 2.3)}.items()]
# gångprov i spel: en kula med 30 cm radie, 1 m över golvet (i trappan 1 m över rampen)
WALK = [("porch-hall", (1.15, -1.3, 0), (1.15, 1.2, 0)), ("hall-korridor", (1.2, 1.5, 0), (1.72, 2.3, 0)), ("korridor", (1.72, 2.3, 0), (1.72, 5.9, 0)),
        ("korridor-vardagsrum", (1.72, 5.9, 0), (4.6, 7.3, 0)), ("vardagsrum-altandorr", (4.6, 7.3, 0), (4.6, 9.4, 0)), ("altandorr-altan", (4.6, 9.4, 0), (4.6, 12.3, 0)),
        ("hall-kok", (1.6, 1.5, 0), (3.1, 1.5, 0)), ("kok-bank", (3.1, 1.5, 0), (3.2, 2.45, 0)), ("kok-spis", (3.2, 2.45, 0), (5.7, 2.45, 0)), ("wc", (1.72, 4.75, 0), (3.2, 4.75, 0)),
        ("wc-handfat", (3.2, 5.25, 0), (5.1, 5.25, 0)), ("trappa", (0.55, P.ST_V0 - P.TREAD, 0), (0.55, P.ST_V1, 1)),
        ("trappa-hall", (0.55, 6.65, 1), (0.9, 7.1, 1)), ("ovre-korridor", (1.72, 7.1, 1), (1.72, 3.4, 1)), ("litet-sovrum", (1.72, 3.5, 1), (1.72, 1.6, 1)),
        ("tonarsrum", (1.72, 3.56, 1), (3.6, 3.4, 1)), ("badrum", (1.72, 5.25, 1), (3.1, 5.25, 1)), ("sovrum", (1.72, 7.05, 1), (3.3, 7.05, 1))]
walk = []
for i in range(P.N):
    for n, a, b in WALK:
        q = [f"{P.ux(i, u):.3f} {FLOOR[lev] + 1.02:.3f} {P.vz(i, v):.3f}" for u, v, lev in (a, b)]
        walk.append(f"W hus{i + 1}:{n} {q[0]} {q[1]}")
fmt = lambda c: " ".join(f"{x:.3f}" for x in c)
(TMP / "radtest.txt").write_text("\n".join(walk + [f"C {n} {fmt(p)} {fmt(d)}" for n, p, d in VIEWS]
                                           + [f"C fore {fmt(VIEWS[0][1])} {fmt(VIEWS[0][2])}", "B"]) + "\n", encoding="utf-8")
if SITE.exists():
    sx, sz, sy, _ = json.loads(SITE.read_text())
    put(MOD / "Worlds/SO_Test_GM_Layers/radhus.layer", riktning.lager(
        f'SCR_DestructibleBuildingEntity SO_Radhus_1 : "{house}" {{\n coords {num(sx)} 0 {num(sz)}\n}}\n'))
    (TMP / "shots.txt").write_text("".join(f"{n}|{sx + p[0]:.2f} {sy + p[1]:.2f} {sz + p[2]:.2f}|{fmt(d)}\n" for n, p, d in VIEWS), encoding="utf-8")
    print("tomt", sx, sz, "mark", sy, "bilder", len(VIEWS), "gångprov", len(walk))
GUIDS.write_text(json.dumps(guids, indent=1, sort_keys=True), encoding="utf-8")
print(house, nparts, "fönster/dörrar,", sum(map(len, furn)), "möbler")
