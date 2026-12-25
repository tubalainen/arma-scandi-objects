r"""Villa 60-70, inredning (2026-12-22, ägaren: "Inred och gör den mer levande").

Mäter huset och möblerna i Workbench (SO_VillaProbePlugin), ritar en planskiss ovanifrån och prövar
tillägg/borttag i tools\villa_inred.json mot väggar, möbler och dörrarnas slagytor. gen_villa.py läser
samma json när den skriver möbleringen (SO_Villa60_furniture_sv.et). Vanilla ändras inte.

    python tools\villa_inred.py input      skriver .tmp\villa\inred\villa_probe.txt (mätjobben)
    python tools\villa_inred.py plan       planskiss.png ur mätningen (vanilla-möbleringen + väggträffar)
    python tools\villa_inred.py check      prövar villa_inred.json, skriver plan_ny.png och en rapport

Koordinater = husets lokala (huset står med vinkel 0), golvet ligger på y 0.19 i vanilla-möbleringen.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "mod" / "SkandinaviskaObjekt"
TMP = ROOT / ".tmp" / "villa" / "inred"
OUT = TMP / "probe" / "profile" / "profile" / "villa_probe_out.txt"
LAYOUT = Path(__file__).with_name("villa_inred.json")
GUIDS = json.loads(Path(__file__).with_name("villa_guids.json").read_text(encoding="utf-8"))
BASE = "{578B698AE1F03DE9}Prefabs/Structures/Houses/Village/House_Village_E_1I04/House_Village_E_1I04_base.et"
GRID = "-11 -5.75 10.75 5.75 0.25"
HEIGHTS = "0.5 1.2 2.3"
FLOOR = 0.19

# vanilla-saker att mäta (sökvägen efter Prefabs/Props/ eller Prefabs/), GUID ur spelets resourceDatabase
CANDS = """
Furniture/Sofa_01.et Furniture/Sofa_02/Sofa_02_green.et Furniture/Sofa_02/Sofa_02_orange.et
Furniture/Armchair_01.et Furniture/Armchair_02.et Furniture/Armchair_03.et Furniture/TableCoffee_01.et
Furniture/Carpet_01.et Furniture/Carpet_02.et Furniture/Carpet_03_red.et
Furniture/LampInterior_01.et Furniture/LampInterior_02/LampInterior_02_Yellow.et Furniture/LampInterior_02/LampInterior_02_Orange.et
Furniture/LightTable_01.et Furniture/LightTable_02.et Furniture/Bookshelf_02/Bookshelf_02.et Furniture/Bookshelf_01/Bookshelf_01.et
Furniture/Piano_01_brown.et Furniture/StoolPiano_01.et Furniture/Bed_01.et Furniture/Bed_02.et Furniture/Nightstand_01.et
Furniture/Nightstand_02.et Furniture/Wardrobe_02.et Furniture/Desk_01_short.et Furniture/ChairOffice_01.et
Furniture/ShoeCabinet_01.et Furniture/CoatRack_04.et Furniture/TowelRack_01.et Furniture/BasketLaundry_01.et
Furniture/MirrorBathroom_02/MirrorBathroom_02.et Furniture/PlantRoom_01.et Furniture/PlantRoom_02.et
Furniture/PlantRoom_03.et Furniture/PlantRoom_04.et Furniture/ClockTable_01.et
Furniture/Cupboard_01/Cupboard_01_A.et Furniture/Cupboard_01/Cupboard_01_C.et Furniture/Cupboard_01/Cupboard_01_E.et
Furniture/Cupboard_01/Cupboard_01_F.et Furniture/SideTableDecorative_01/SideTableDecorative_01.et
Furniture/TableSmall_01/TableSmall_01_DarkWood.et Furniture/Chair_03/Chair_03_tan.et Furniture/Chair_01/Chair_01_red.et
Furniture/Rack_01_Short.et Furniture/TableWorkshop_01.et Furniture/Dresser_01.et Furniture/Table_01.et Furniture/Table_02.et
Furniture/TVSet_01.et Furniture/Wardrobe_01.et Furniture/ShelfDecorative_01_darkbrown.et Furniture/Shelf_01.et
Industrial/Workbench_01.et
Civilian/RadioSmall_01_red.et Civilian/TapeRecorder_01/TapeRecorder_01.et Civilian/Guitar_01/Guitar_01.et
Civilian/Globe_01.et Civilian/Computer_E_01/Computer_E_01_off.et Civilian/TablePhotoFrame_01/TablePhotoFrame_01_V2.et
Civilian/TablePhotoFrame_01/TablePhotoFrame_01_horizontal.et Civilian/CandleHolderDecorative_01/CandleHolderDecorative_01.et
Civilian/Notebook_01_Stack.et Civilian/Notebook_01_Open.et Civilian/SheetMusicBook_E_01_open_V1.et Civilian/Suitcase_01.et
Civilian/Dartboard_01/Dartboard_01.et Civilian/BreadSlicer_01_blue.et Civilian/SodaBottle_01.et
Civilian/GlassBeer_01/GlassBeer_01_set.et Civilian/LawnMower_01.et Civilian/Wheelbarrow_01.et Civilian/Bucket_01.et
Civilian/LadderWooden_01.et Civilian/StepladderWooden_01.et Civilian/Fan_01.et Civilian/BasketWicker_01.et
Civilian/CoatHook_01.et Civilian/SewingMachine_01.et Civilian/Jerrycan_01.et
Decorations/Flowerpots/FlowerpotPelargonia_01_red.et Decorations/Flowerpots/FlowerpotPelargonia_01_pink.et
Decorations/Flowerpots/FlowerpotPelargonia_01_white.et Decorations/Flowerpots/FlowerpotFlowers_01/FlowerpotFlowers_01_begonia_pink.et
Garbage/Generic/LitterInterior_01/Single/LitterInterior_USSR_01_mug.et
Garbage/Generic/LitterInterior_01/Single/LitterInterior_USSR_01_bowl.et
Garbage/Generic/LitterInterior_01/Single/LitterInterior_USSR_01_newspaper_V1.et
Forest/WoodPile/WoodPile_02_A.et
""".split()


def game_refs() -> dict[str, str]:
    """kort namn (filnamnet utan .et) -> {GUID}Prefabs/..."""
    out = {}
    for line in (TMP / "props_all.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"(\{[0-9A-F]{16}\})Prefabs/(?:Props/)?(.+\.et)$", line.strip())
        if m and m.group(2) in CANDS:
            out[Path(m.group(2)).stem] = m.group(1) + "Prefabs/" + ("Props/" if "Props/" in line else "") + m.group(2)
    return out


def own_refs() -> dict[str, str]:
    """alla våra egna rekvisita (Prefabs/Props/**/SO_*.et), också de som andra trådar lägger till senare"""
    out = {}
    for m in sorted((MOD / "Prefabs" / "Props").rglob("SO_*.et.meta")):
        g = re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', m.read_text(encoding="utf-8"))
        if g:
            out[m.name[:-8]] = g.group(1)
    return out


def refs() -> dict[str, str]:
    r = game_refs()
    r.update(own_refs())
    return r


def house_refs() -> list[str]:
    p = "Prefabs/Structures/Houses/Nordic/Villa60/Base/"
    return [f"{{{GUIDS[p + f'SO_Villa60_{m}_Sv.et']}}}{p}SO_Villa60_{m}_Sv.et" for m in ("t", "sf", "sr")]


def cmd_input() -> None:
    r = refs()
    missing = [c for c in CANDS if Path(c).stem not in r]
    lines = [f"GRID|{x}|{GRID}|{HEIGHTS}" for x in [BASE] + house_refs()] + sorted(set(r.values()))
    TMP.mkdir(parents=True, exist_ok=True)
    (TMP / "villa_probe.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(len(lines), "jobb;", "saknas:", missing or "inget")


# ------------------------------------------------------------------ mätningen
def corners(pos, ax, mn, mx):
    return [[pos[j] + a * ax[0][j] + b * ax[1][j] + c * ax[2][j] for j in range(3)]
            for a in (mn[0], mx[0]) for b in (mn[1], mx[1]) for c in (mn[2], mx[2])]


def parse():
    """-> (roots {ref: {mn, mx, kids, grid}}, rutnätet för vanilla _base (bara väggar, dörrar och fönster))"""
    roots, cur = {}, None
    for ln in OUT.read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.startswith("ROOT "):
            p = [s.strip() for s in ln[5:].split("|")]
            cur = roots[p[0]] = {"mn": [*map(float, p[2].split())], "mx": [*map(float, p[3].split())], "kids": [],
                                 "grid": []}
        elif ln.startswith(" CHILD "):
            p = [s.strip() for s in ln[7:].split("|")]
            v = lambda s: [*map(float, s.split()[-3:])]
            pos, r, u, f, mn, mx = v(p[2]), v(p[3]), v(p[4]), v(p[5]), v(p[6]), v(p[7])
            pts = corners(pos, [r, u, f], mn, mx)
            cur["kids"].append({"d": int(p[0]), "pf": p[1], "name": Path(p[1]).stem, "pos": pos, "fwd": f,
                                "lo": [min(q[j] for q in pts) for j in range(3)],
                                "hi": [max(q[j] for q in pts) for j in range(3)]})
        elif ln.startswith("G "):
            parts = [s.strip() for s in ln[2:].split("|")]
            x, z, fl = map(float, parts[0].split())
            rays = {}
            for q in parts[1:]:
                h, *d = q.split()
                rays[float(h)] = [float(t) for t in d]
            cur["grid"].append((x, z, fl, rays))
    return roots, roots.get(BASE, {"grid": []})["grid"]


def hits(grid) -> dict[float, list[tuple[float, float]]]:
    """väggträffar per höjd: punkterna där strålarna från rutnätet stannade"""
    out: dict[float, set] = {}
    for x, z, fl, rays in grid:
        if fl < -50:
            continue
        for h, (px, nx, pz, nz) in rays.items():
            s = out.setdefault(h, set())
            for d, dx, dz in ((px, 1, 0), (nx, -1, 0), (pz, 0, 1), (nz, 0, -1)):
                if d >= 0:
                    s.add((round(x + dx * d, 2), round(z + dz * d, 2)))
    return {h: sorted(s) for h, s in out.items()}


# ------------------------------------------------------------------ ritning
S, X0, Z1 = 60, -11.5, 6.0      # px per m, vänsterkant, överkant (z uppåt i bilden)


def px(x, z):
    return ((x - X0) * S, (Z1 - z) * S)


def draw(path: Path, kids, hp, adds=(), bad=(), reach=None):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (int(23 * S), int(12 * S)), "white")
    d = ImageDraw.Draw(im)
    if reach:
        seen, inside = reach
        for a in range(len(seen)):
            for b in range(len(seen[0])):
                if inside[a][b]:
                    x, z = RX0 + a * R, RZ0 + b * R
                    c0, c1 = px(x - R / 2, z + R / 2), px(x + R / 2, z - R / 2)
                    d.rectangle([c0, c1], fill=(215, 245, 215) if seen[a][b] else (250, 225, 225))
    for gx in range(-11, 12):
        d.line([px(gx, 6), px(gx, -6)], fill=(235, 235, 235))
        d.text(px(gx + 0.02, 5.95), str(gx), fill=(150, 150, 150))
    for gz in range(-6, 7):
        d.line([px(-11.5, gz), px(11.5, gz)], fill=(235, 235, 235))
        d.text(px(-11.45, gz), str(gz), fill=(150, 150, 150))
    col = {0.5: (170, 170, 255), 1.2: (0, 0, 0), 2.3: (255, 140, 0)}
    for h, pts in hp.items():
        for x, z in pts:
            a, b = px(x, z)
            d.point((a, b), fill=col.get(h, (0, 0, 0)))
    for k in kids:
        a, b = px(k["lo"][0], k["hi"][2])
        c, e = px(k["hi"][0], k["lo"][2])
        n = k["name"]
        door = "Door" in n or "Hatch" in n
        win = n.startswith("Win")
        fill = (255, 0, 0) if door else (0, 160, 255) if win else (0, 140, 0)
        d.rectangle([a, b, c, e], outline=fill)
        if not win and n != "möbel":
            d.text((a + 1, b + 1), n.replace("Furniture_", "")[:18], fill=fill)
    for name, lo, hi in adds:
        a, b = px(lo[0], hi[2])
        c, e = px(hi[0], lo[2])
        d.rectangle([a, b, c, e], outline=(200, 0, 200), width=2)
        d.text((a + 1, b + 1), name[:18], fill=(150, 0, 150))
    for name, lo, hi in bad:
        a, b = px(lo[0], hi[2])
        c, e = px(hi[0], lo[2])
        d.rectangle([a, b, c, e], outline=(255, 0, 0), width=4)
    im.save(path)


def house_kids(roots, model="t"):
    ref = [r for r in roots if f"SO_Villa60_{model}_Sv" in r]
    return roots[ref[0]]["kids"] if ref else []


def cmd_plan() -> None:
    roots, grid = parse()
    kids = house_kids(roots)
    hp = hits(grid)
    draw(TMP / "plan.png", kids, hp)
    # textlista: möbler och dörrar
    lines = []
    for k in kids:
        lines.append(f'{k["d"]} {k["name"]:<45} pos {k["pos"][0]:7.2f} {k["pos"][1]:6.2f} {k["pos"][2]:7.2f}  '
                     f'lo {k["lo"][0]:7.2f} {k["lo"][1]:6.2f} {k["lo"][2]:7.2f}  hi {k["hi"][0]:7.2f} {k["hi"][1]:6.2f} {k["hi"][2]:7.2f}')
    (TMP / "kids.txt").write_text("\n".join(lines), encoding="utf-8")
    b = {Path(r).stem: v["mn"] + v["mx"] for r, v in roots.items()}
    (TMP / "bounds.json").write_text(json.dumps(b, indent=0), encoding="utf-8")
    fl = sorted({round(g[2], 2) for g in grid if g[2] > -50})
    print("golvhöjder:", fl[:20], "...", len(fl))
    for m in ("t", "sf", "sr"):
        ref = [r for r in roots if f"SO_Villa60_{m}_Sv" in r]
        if ref:
            draw(TMP / f"plan_{m}.png", roots[ref[0]]["kids"], hits(roots[ref[0]]["grid"]))
        diff = {k["name"] for k in house_kids(roots, m)} ^ {k["name"] for k in kids}
        print(m, "skiljer sig från t:", sorted(diff))
    print("rutnät:", {Path(r).stem: len(v["grid"]) for r, v in roots.items() if v["grid"]})


# ------------------------------------------------------------------ prövning av tillägg
def rot(lx, lz, yaw):
    t = math.radians(yaw)
    return lx * math.cos(t) + lz * math.sin(t), -lx * math.sin(t) + lz * math.cos(t)


def box(b, x, y, z, yaw):
    pts = [rot(a, c, yaw) for a in (b[0], b[3]) for c in (b[2], b[5])]
    return ([x + min(p[0] for p in pts), y + b[1], z + min(p[1] for p in pts)],
            [x + max(p[0] for p in pts), y + b[4], z + max(p[1] for p in pts)])


def overlap(a, b, m=0.0):
    return all(a[0][j] + m < b[1][j] and b[0][j] + m < a[1][j] for j in range(3))


def load_layout() -> dict:
    return json.loads(LAYOUT.read_text(encoding="utf-8")) if LAYOUT.exists() else {"remove": [], "add": []}


def removed(k, rem) -> bool:
    return any(r["p"] in k["name"] and abs(k["pos"][0] - r["x"]) < 0.06 and abs(k["pos"][2] - r["z"]) < 0.06
               for r in rem)


R, RX0, RZ0 = 0.1, -11.0, -5.75       # rutnät för framkomligheten (m)


def walkable(grid, solids, door_leaves, body=0.25):
    """flood fill utifrån: celler fria om ingen väggträff (h 0.5/1.2) eller golvmöbel ligger inom body m.
    Dörrbladen räknas som öppna. -> (nåbara celler, innerceller)"""
    nx, nz = int(21.75 / R) + 1, int(11.5 / R) + 1
    blocked = [[False] * nz for _ in range(nx)]
    inside = [[False] * nz for _ in range(nx)]
    cell = lambda x, z: (int(round((x - RX0) / R)), int(round((z - RZ0) / R)))
    rr = int(math.ceil(body / R))
    leaf = lambda x, z: any(l[0][0] - 0.05 <= x <= l[1][0] + 0.05 and l[0][2] - 0.05 <= z <= l[1][2] + 0.05
                            for l in door_leaves)

    def mark(x, z):
        i, j = cell(x, z)
        for a in range(i - rr, i + rr + 1):
            for b in range(j - rr, j + rr + 1):
                if 0 <= a < nx and 0 <= b < nz and (a - i) ** 2 + (b - j) ** 2 <= rr * rr:
                    blocked[a][b] = True
    for x, z, fl, rays in grid:
        i, j = cell(x, z)
        if fl > -50:
            for a in range(i - 1, i + 2):
                for b in range(j - 1, j + 2):
                    if 0 <= a < nx and 0 <= b < nz:
                        inside[a][b] = True
        for h in (0.5, 1.2):
            px_, nx_, pz, nz_ = rays.get(h, [-1] * 4)
            for d, dx, dz in ((px_, 1, 0), (nx_, -1, 0), (pz, 0, 1), (nz_, 0, -1)):
                if d >= 0:
                    hx, hz = x + dx * d, z + dz * d
                    if not leaf(hx, hz):
                        mark(hx, hz)
    for lo, hi in solids:
        x = lo[0]
        while x <= hi[0] + 1e-6:
            z = lo[2]
            while z <= hi[2] + 1e-6:
                mark(x, z)
                z += R
            x += R
    seen = [[False] * nz for _ in range(nx)]
    stack = [(a, b) for a in range(nx) for b in (0, nz - 1)] + [(a, b) for a in (0, nx - 1) for b in range(nz)]
    stack = [(a, b) for a, b in stack if not blocked[a][b]]
    while stack:
        a, b = stack.pop()
        if seen[a][b]:
            continue
        seen[a][b] = True
        for c, e in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
            if 0 <= c < nx and 0 <= e < nz and not seen[c][e] and not blocked[c][e]:
                stack.append((c, e))
    return seen, inside, blocked


def floor_solids(items):
    """det som står i vägen för en gående: nedre del under 1 m över golvet, högre än en matta"""
    return [(lo, hi) for _, lo, hi in items if lo[1] < FLOOR + 1.0 and hi[1] > FLOOR + 0.15]


def reach_report(grid, items, leaves, rooms, tag):
    seen, inside, blocked = walkable(grid, floor_solids(items), [(k["lo"], k["hi"]) for k in leaves])
    cell = lambda x, z: (int(round((x - RX0) / R)), int(round((z - RZ0) / R)))
    out = {}
    for name, (x, z) in rooms.items():
        i, j = cell(x, z)
        # närmaste fria cell inom 0.6 m räknas som rummets
        best = any(seen[a][b] for a in range(i - 6, i + 7) for b in range(j - 6, j + 7)
                   if 0 <= a < len(seen) and 0 <= b < len(seen[0]) and inside[a][b])
        out[name] = best
    n_in = sum(1 for a in range(len(seen)) for b in range(len(seen[0])) if inside[a][b] and seen[a][b])
    print(f"{tag}: nåbara innerceller {n_in}; rum: " + ", ".join(f"{k} {'ja' if v else 'NEJ'}" for k, v in out.items()))
    return out, seen, inside


def wall_ok(a, lo, hi, hp, windows, dsets):
    """väggprylar: ska ha väggträffar strax bakom/inom sig och får inte täcka fönster eller dörrar"""
    prob = []
    e = 0.12
    n = sum(1 for h, pts in hp.items() if lo[1] - 0.7 <= h <= hi[1] + 0.7
            for (x, z) in pts if lo[0] - e <= x <= hi[0] + e and lo[2] - e <= z <= hi[2] + e)
    if not n:
        prob.append("ingen vägg bakom")
    for w in windows + dsets:
        if overlap((lo, hi), (w["lo"], w["hi"]), -0.10):
            prob.append(("fönster:" if w["name"].startswith("Win") else "dörr:") + w["name"])
    return prob


def problems(a, lo, hi, keep, placed, hp, leaves, windows, dsets):
    prob = []
    if a.get("wall"):
        prob += wall_ok(a, lo, hi, hp, windows, dsets)
    flat = hi[1] - lo[1] < 0.05   # en matta får ligga under möbler
    for k in keep:
        if not flat and overlap((lo, hi), (k["lo"], k["hi"]), 0.02) and k["name"] not in a.get("on", []):
            prob.append(k["name"])
    for n2, l2, h2 in placed:
        if not flat and h2[1] - l2[1] >= 0.05 and overlap((lo, hi), (l2, h2), 0.02) and n2 not in a.get("on", []) and a["p"] not in a.get("on", []):
            prob.append("+" + n2)
    if not a.get("wall"):
        for h, pts in hp.items():
            if lo[1] - 0.05 <= h <= hi[1] + 0.05:
                n = sum(1 for (x, z) in pts if lo[0] + 0.04 < x < hi[0] - 0.04 and lo[2] + 0.04 < z < hi[2] - 0.04)
                if n:
                    prob.append(f"vägg@{h}:{n}")
    if lo[1] < FLOOR + 1.0 and hi[1] - lo[1] > 0.05:  # mattor ligger under dörrbladet
        for dk in leaves:
            if dk["lo"][1] < 0.1:   # garageportarna (golv 0) går utåt, ut ur huset
                continue
            ex, ez = dk["hi"][0] - dk["lo"][0], dk["hi"][2] - dk["lo"][2]
            w = max(ex, ez)  # bladet svänger åt sitt tunna håll, lika långt som det är brett
            dx, dz = (w, 0.0) if ex < ez else (0.0, w)
            sw = ([dk["lo"][0] - dx, 0, dk["lo"][2] - dz], [dk["hi"][0] + dx, 3, dk["hi"][2] + dz])
            if overlap((lo, hi), sw, 0.0):
                prob.append("dörrens slagyta:" + dk["name"] + str([round(q, 1) for q in dk["lo"][::2] + dk["hi"][::2]]))
    return prob


def grid_top(a, tg, keep, placed):
    """ytan som en sak med "on" står på: en tillagd möbel i första hand, annars den högsta kvarvarande
    möbelrutan (ur rutnätet, utom det som rensas) inom 0.13 m"""
    best = None
    for name, lo, hi in placed:
        if name in a.get("on", []) and lo[0] - 0.05 <= a["x"] <= hi[0] + 0.05 and lo[2] - 0.05 <= a["z"] <= hi[2] + 0.05:
            best = hi[1] if best is None else max(best, hi[1])
    if best is not None:
        return best
    for k in keep:
        x, z = (k["lo"][0] + k["hi"][0]) / 2, (k["lo"][2] + k["hi"][2]) / 2
        if abs(x - a["x"]) <= 0.13 and abs(z - a["z"]) <= 0.13 and k["hi"][1] < 2.6:
            best = k["hi"][1] if best is None else max(best, k["hi"][1])
    return best


def support_top(a, keep, placed):
    """ytan som en sak med "on" står på: överkanten på den närmaste namngivna möbeln under den"""
    best = None
    for name, lo, hi in [(k["name"], k["lo"], k["hi"]) for k in keep] + placed:
        if name in a.get("on", []) and lo[0] - 0.05 <= a["x"] <= hi[0] + 0.05 and lo[2] - 0.05 <= a["z"] <= hi[2] + 0.05:
            best = hi[1] if best is None else max(best, hi[1])
    return best


def snap_wall(a, hp):
    """väggprylar flyttas in mot närmaste väggträff i den riktning de sitter (vinkeln säger vilken vägg)"""
    yaw = round(a.get("yaw", 0)) % 360
    ax, sg = {90: (0, -1), 270: (0, 1), 0: (2, -1), 180: (2, 1)}.get(yaw, (None, 0))
    if ax is None:
        return
    y = a.get("y", 1.5)
    h = min(hp, key=lambda q: abs(q - y))
    u, other = (a["x"], a["z"]) if ax == 0 else (a["z"], a["x"])
    cands = [(px_ if ax == 0 else pz) for px_, pz in hp[h]
             if abs((pz if ax == 0 else px_) - other) < 0.2 and 0 <= ((px_ if ax == 0 else pz) - u) * sg < 0.8]
    if cands:
        w = min(cands, key=lambda c: abs(c - u))
        if ax == 0:
            a["x"] = round(w - sg * 0.005, 3)
        else:
            a["z"] = round(w - sg * 0.005, 3)


def cmd_check() -> int:
    fix = "--fix" in sys.argv
    roots, grid = parse()
    kids = house_kids(roots)
    hp = hits(grid)
    bounds = json.loads((TMP / "bounds.json").read_text(encoding="utf-8"))
    rr = refs()
    L = load_layout()
    # Möblerna är inte barn i entitetsträdet (de skapas först i spelet), så de mäts ur rutnätet för huset MED
    # möblering: strålen nedåt från 2 m stannar på möbelns ovansida. Varje ruta (0.25 m) blir en låda golv..ovansida.
    # Det som tas bort i listan rensas med "clear"-rektanglar [x0, z0, x1, z1].
    tg = roots[[r for r in roots if "SO_Villa60_t_Sv" in r][0]]["grid"]
    clear = L.get("clear", [])
    keep = [{"name": "möbel", "lo": [x - 0.125, FLOOR, z - 0.125], "hi": [x + 0.125, fl, z + 0.125]}
            for x, z, fl, _ in tg if fl > FLOOR + 0.15 and fl < 3.0
            and not any(c[0] <= x <= c[2] and c[1] <= z <= c[3] for c in clear)]
    furn = [{"name": "möbel", "lo": [x - 0.125, FLOOR, z - 0.125], "hi": [x + 0.125, fl, z + 0.125]}
            for x, z, fl, _ in tg if fl > FLOOR + 0.15 and fl < 3.0]
    print(f"möbelrutor: {len(furn)}, kvar efter clear: {len(keep)}")
    allm = [k for m in ("t", "sf", "sr") for k in house_kids(roots, m)]
    thin = lambda k: min(k["hi"][0] - k["lo"][0], k["hi"][2] - k["lo"][2]) < 0.45
    dsets = [k for k in allm if k["d"] == 1 and 0 <= k["lo"][1] <= 0.25 and k["hi"][1] - k["lo"][1] > 2.3 and thin(k)]
    leaves = [k for k in allm if k["d"] == 2 and 0 <= k["lo"][1] <= 0.25 and k["hi"][1] > 2.0 and thin(k)]
    windows = [k for k in allm if k["d"] == 1 and k["lo"][1] > 0.4 and k["hi"][1] - k["lo"][1] < 2.0]
    for k in dsets + leaves + windows:
        k["name"] = k["name"] or ("dörr" if k in dsets else "dörrblad" if k in leaves else "fönster")
    for k in windows:
        k["name"] = "Win"
    print(f"dörrar {len(dsets)}, dörrblad {len(leaves)}, fönster {len(windows)} (alla tre modellerna)")
    placed, final, bad, notes = [], [], [], []
    for a0 in L["add"]:
        a = dict(a0)
        b = bounds.get(a["p"]) or L.get("bounds", {}).get(a["p"])   # mått som inte mätts i Workbench (t.ex. moraklockan)
        if not b:
            notes.append(f'{a["p"]}: inga mått, utelämnas')
            continue
        if a["p"] in rr:
            L.setdefault("refs", {})[a["p"]] = rr[a["p"]]
        if a.get("on"):
            top = grid_top(a, tg, keep, placed)
            if top is None:
                notes.append(f'{a["p"]}: UTELÄMNAD, ytan {a["on"]} finns inte där')
                continue
            a["y"] = round(top + 0.002, 3)
        if a.get("wall") and fix:
            snap_wall(a, hp)
        y = a.get("y", FLOOR)
        lo, hi = box(b, a["x"], y, a["z"], a.get("yaw", 0))
        prob = problems(a, lo, hi, keep, placed, hp, leaves, windows, dsets)
        if prob and fix:
            # närmaste läge utan problem: väggprylar längs väggen, golvsaker åt alla håll, högst 0.6 m bort
            yaw = round(a.get("yaw", 0)) % 360
            dirs = ([(0, 1), (0, -1)] if yaw in (90, 270) else [(1, 0), (-1, 0)]) if a.get("wall") else \
                [(math.cos(t * math.pi / 8), math.sin(t * math.pi / 8)) for t in range(16)]
            found = None
            for st in range(1, 13):
                for dx, dz in dirs:
                    c = dict(a, x=round(a["x"] + dx * st * 0.05, 3), z=round(a["z"] + dz * st * 0.05, 3))
                    l2, h2 = box(b, c["x"], y, c["z"], c.get("yaw", 0))
                    if not problems(c, l2, h2, keep, placed, hp, leaves, windows, dsets):
                        found = (c, l2, h2)
                        break
                if found:
                    break
            if found:
                notes.append(f'{a["p"]}: flyttad ({a["x"]}, {a["z"]}) -> ({found[0]["x"]}, {found[0]["z"]}) för ' + ", ".join(sorted(set(prob))))
                a, lo, hi = found
                prob = []
            else:
                notes.append(f'{a["p"]} ({a["x"]}, {a["z"]}): UTELÄMNAD, ' + ", ".join(sorted(set(prob))))
                bad.append((a["p"], lo, hi))
                continue
        placed.append((a["p"], lo, hi))
        final.append(a)
        if prob:
            bad.append((a["p"], lo, hi))
            notes.append(f'{a["p"]} ({a["x"]}, {a["z"]}): ' + ", ".join(sorted(set(prob))))
    rooms = L.get("rooms", {})
    before, *_ = reach_report(grid, [(k["name"], k["lo"], k["hi"]) for k in furn], leaves, rooms, "före")
    after, seen, inside = reach_report(grid, [(k["name"], k["lo"], k["hi"]) for k in keep] + placed, leaves, rooms, "efter")
    lost = [r for r in rooms if before[r] and not after[r]]
    if lost and fix:
        # stora golvsaker tas bort en i taget (störst först) tills alla rum nås igen
        order = sorted(range(len(final)), key=lambda i: -(placed[i][2][0] - placed[i][1][0]) * (placed[i][2][2] - placed[i][1][2]))
        for i in order:
            if placed[i][1][1] > FLOOR + 1.0 or placed[i][2][1] < FLOOR + 0.15:
                continue
            trial = [p for j, p in enumerate(placed) if j != i and final[j] is not None]
            res, *_ = reach_report(grid, [(k["name"], k["lo"], k["hi"]) for k in keep] + trial, leaves, rooms, "prov")
            notes.append(f'{final[i]["p"]}: UTELÄMNAD för framkomligheten')
            final[i] = None
            lost = [r for r in rooms if before[r] and not res[r]]
            if not lost:
                break
        placed = [p for p, f in zip(placed, final) if f is not None]
        final = [f for f in final if f is not None]
        after, seen, inside = reach_report(grid, [(k["name"], k["lo"], k["hi"]) for k in keep] + placed, leaves, rooms, "efter")
    if lost:
        notes.append("rum som inte längre nås: " + ", ".join(lost))
    if fix:
        L["placed"] = final
    LAYOUT.write_text(json.dumps(L, indent=1, ensure_ascii=False), encoding="utf-8")
    draw(TMP / "plan_ny.png", keep + dsets + windows + leaves, hp, placed, bad, (seen, inside))
    print("\n".join(notes) or "inga krockar")
    print(f'placerade {len(final)} av {len(L["add"])}')
    return 1 if (bad or lost) and not fix else 0


def cmd_speltest() -> None:
    """speltest\\villa.txt för den samlade körningen (NOTES.md "Samlat speltest"): ett W-svep genom varje
    dörr (0.9 m på var sida, 1.2 m över golvet), bilder i de inredda rummen och rivning"""
    roots, grid = parse()
    L = load_layout()
    shots = {n: (x, y, z, dx, dy, dz) for n, x, y, z, dx, dy, dz in L.get("shots", [])}
    out = ["# villa 60-tal (tools\\villa_inred.py speltest; dörrarna ur mätningen, husets lokala koordinater)"]
    for model, skin in (("t", "TegelRod"), ("sf", "PanelBrun"), ("sr", "PanelGul")):
        thin = lambda k: min(k["hi"][0] - k["lo"][0], k["hi"][2] - k["lo"][2]) < 0.45
        kids_m = house_kids(roots, model)
        leaves = [k for k in kids_m if k["d"] == 2 and 0 <= k["lo"][1] <= 0.25 and k["hi"][1] > 2.0 and thin(k)]
        frames = [k for k in kids_m if k["d"] == 1 and 0 <= k["lo"][1] <= 0.25 and k["hi"][1] - k["lo"][1] > 2.3 and thin(k)]
        if not leaves:
            continue
        out.append(f"H SO_Villa60_{skin}.et")
        # Svepet går genom KARMENS mitt (speltestet 16:57: bladets mätta låda ligger ibland från gångjärnet
        # och åt ena hållet, så bladets mitt hamnade 0.6 m vid sidan av öppningen). Garageportarna (karm > 2.5 m,
        # två blad) sveps genom varje blads mitt. Ytterdörrarna: bara 0.45 m in, inte genom det öppna bladet.
        seen = set()
        for i, k in enumerate(leaves):
            def ov(f):
                return min(f["hi"][0], k["hi"][0]) - max(f["lo"][0], k["lo"][0]) + min(f["hi"][2], k["hi"][2]) - max(f["lo"][2], k["lo"][2])
            touch = [f for f in frames if min(f["hi"][0], k["hi"][0]) > max(f["lo"][0], k["lo"][0]) - 0.05
                     and min(f["hi"][2], k["hi"][2]) > max(f["lo"][2], k["lo"][2]) - 0.05]
            f = max(touch, key=ov) if touch else k        # ingen karm som rör bladet: bladets egen mitt
            along_z = k["hi"][0] - k["lo"][0] < k["hi"][2] - k["lo"][2]     # tunn i x: öppningen ligger längs z
            fw = (f["hi"][2] - f["lo"][2]) if along_z else (f["hi"][0] - f["lo"][0])
            src = k if fw > 2.5 else f
            cx, cz = (src["lo"][0] + src["hi"][0]) / 2, (src["lo"][2] + src["hi"][2]) / 2
            key = (round(cx, 1), round(cz, 1))
            if key in seen:
                continue
            seen.add(key)
            y = k["lo"][1] + 1.2
            ext = cx < 4.3 and abs(cz) > 4.4              # husets ytterdörrar (inte garaget)
            if along_z:
                s_, e_ = (cx - 0.9, cz), (cx + 0.9, cz)
            else:
                inner = 0.45 if ext else 0.9
                s_, e_ = ((cx, cz - 0.9), (cx, cz + inner)) if cz < 0 else ((cx, cz - inner), (cx, cz + 0.9))
            out.append(f"W dorr{len(seen)} {s_[0]:.2f} {y:.2f} {s_[1]:.2f} {e_[0]:.2f} {y:.2f} {e_[1]:.2f}")
        out.append(f"W hall -3.98 {FLOOR + 1.2:.2f} 3.20 -3.98 {FLOOR + 1.2:.2f} -3.20")  # hallens mitt, utanför ytterdörrarnas öppna blad
        for n in ("I_vardagsrum", "I_tonarsrum", "I_kok", "I_sovrum", "I_hall", "I_garage"):
            if n in shots:
                x, y, z, dx, dy, dz = shots[n]
                out.append(f"C {n[2:]} {x} {y} {z} {dx} {dy} {dz}")
        out.append("B")
    d = ROOT / "speltest"
    d.mkdir(exist_ok=True)
    (d / "villa.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    c = sys.argv[1] if len(sys.argv) > 1 else "plan"
    sys.exit({"input": cmd_input, "plan": cmd_plan, "check": cmd_check, "speltest": cmd_speltest}[c]() or 0)
