r"""Moraklockan i trähusets och bondgårdens vardagsrum (ägaren 2026-12-22, tråden nordic-proto).

Mätningen görs i Workbench med tools\plugins\SO_ProtoProbePlugin.c (run_gm_test2.py, steg protoprobe):
ett strålrutnät per hus, både vanilla-basen (bara väggar) och vår variant (väggar, dörrar, fönster, möbler).
Det här skriptet läser mätningen och tools\moraklocka.json (klockans mått och placering).

    python tools\mora.py analys      letar plats i vardagsrummen, skriver förslag + planbild i .tmp\mora,
                                     och placeringen i moraklocka.json
    python tools\mora.py kontroll    prövar placeringen i moraklocka.json mot mätningen (används av gen_prototyp_a)

Koordinater = husets lokala (huset står med vinkel 0); möbelgruppen sitter i husets origo.
Krav på en plats: platt vägg bakom hela bredden på tre höjder (0.3/1.2/2.0 m), inget fönster inom 0.3 m,
fri höjd >= klockans höjd + marginal, ingen möbel, tavla, lampa eller strömbrytare i klockans låda,
ingen dörr inom dörrbladets längd (cirkel kring dörren, åt båda hållen), 0.9 m fritt framför klockan,
och samma rum som vardagsrummets möbler.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = Path(__file__).with_name("moraklocka.json")
OUT = ROOT / ".tmp" / "mora" / "probe" / "profile" / "profile" / "proto_probe_out.txt"
TMP = ROOT / ".tmp" / "mora"

# hus: (vanilla-bas, vår variant, möbelfilen relativt modden, vardagsrummets ankare (möbelnamn), våning (start-y))
HOUSES = {
    "trahus": ("House_Wooden_E_1I01_Base.et", "SO_House_Wooden_E_1I01_Falu.et",
               "Prefabs/Structures/Houses/Nordic/Furniture/SO_House_Wooden_E_1I01_furniture_sv.et",
               ["Table_01"], "2.5"),
    "bondgard": ("FarmHouse_E_1L01_Base.et", "SO_FarmHouse_E_1L01_Falu.et",
                 "Prefabs/Structures/Houses/Nordic/Furniture/SO_FarmHouse_E_1L01_furniture_sv.et",
                 ["TVSet_01", "Table_01", "SO_Matta_RodGra"], "2.5"),
}
HS = (0.3, 1.2, 2.0)
DIRS = {"+x": (1, 0), "-x": (-1, 0), "+z": (0, 1), "-z": (0, -1)}
ALLOWED = ("Carpet", "SO_Matta", "LightCeiling", "/Windows/", "/Doors/", "Furniture/SO_", "BuildingParts/Entry", "ProbeHouse")


def vec(s: str) -> tuple[float, ...]:
    return tuple(float(v) for v in s.split())


def parse(path: Path | None = None) -> dict:
    """{prefab-filnamn: {"kids": [...], "grid": {storey: {(x,z): cell}}}}"""
    path = path or OUT
    res, cur, storey = {}, None, None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        p = [s.strip() for s in line.split("|")]
        if line.startswith("ROOT "):
            name = p[0].split("/")[-1]
            cur = res.setdefault(name, {"kids": [], "grid": {}})
        elif line.startswith(" CHILD") and cur is not None:
            depth = int(p[0].split()[1])
            cur["kids"].append({"depth": depth, "prefab": p[1], "pos": vec(p[2][4:]), "right": vec(p[3][6:]),
                                "up": vec(p[4][3:]), "fwd": vec(p[5][4:]), "mins": vec(p[6]), "maxs": vec(p[7])})
        elif line.startswith("STOREY") and cur is not None:
            storey = line.split()[1]
            cur["grid"][storey] = {}
        elif line.startswith("G ") and cur is not None:
            a = p[0].split()
            x, z, fy, up = float(a[1]), float(a[2]), float(a[3]), float(a[5])
            rays = {}
            for seg in p[1:]:
                v = seg.split()
                rays[float(v[0])] = {"+x": float(v[1]), "-x": float(v[2]), "+z": float(v[3]), "-z": float(v[4])}
            cur["grid"][storey][(round(x, 2), round(z, 2))] = {"floor": fy, "up": up, "rays": rays}
    return res


def aabb(k: dict) -> tuple[float, ...]:
    """barnets låda i husets koordinater (hörnen genom axlarna)"""
    xs, ys, zs = [], [], []
    for cx in (k["mins"][0], k["maxs"][0]):
        for cy in (k["mins"][1], k["maxs"][1]):
            for cz in (k["mins"][2], k["maxs"][2]):
                w = [k["pos"][i] + k["right"][i] * cx + k["up"][i] * cy + k["fwd"][i] * cz for i in range(3)]
                xs.append(w[0]); ys.append(w[1]); zs.append(w[2])
    return min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)


def overlap(a, b) -> bool:
    return a[0] < b[3] and b[0] < a[3] and a[1] < b[4] and b[1] < a[4] and a[2] < b[5] and b[2] < a[5]


def short(p: str) -> str:
    return p.split("/")[-1].replace(".et", "")


MOD = ROOT / "mod" / "SkandinaviskaObjekt"
_BOUNDS_CACHE: dict = {}


def prefab_bounds(ref: str):
    """lokala mått för en prefab: furniture_bounds.json (uppmätt i Workbench), annars xob-huvudet i paken via
    arvskedjan (tools/radhus/matt.py; samma värden som Workbench i kontrollen 2026-12-22)"""
    path = re.sub(r"^\{[0-9A-F]+\}", "", ref)
    stem = path.split("/")[-1].replace(".et", "")
    if not _BOUNDS_CACHE:
        _BOUNDS_CACHE.update(json.loads((Path(__file__).with_name("furniture_bounds.json")).read_text(encoding="utf-8")))
    if stem in _BOUNDS_CACHE:
        return _BOUNDS_CACHE[stem]
    sys.path.insert(0, str(Path(__file__).parent / "radhus"))
    import matt
    while path:
        f = MOD / path
        t = f.read_text(encoding="utf-8-sig") if f.exists() else matt.text(path)
        if not f.exists():
            b = matt.bounds(path)
            if b:
                return b
        m = re.search(r'Object "\{[0-9A-F]+\}([^"]+\.xob)"', t)
        if m:
            return matt.head(m.group(1))
        m = re.match(r'[^{]*"\{\w+\}([^"]+)"', t)
        path = m and m.group(1)
    return None


def furniture_kids(rel: str) -> list[dict]:
    """möblerna ur möbelfilen (Workbench listar dem inte alla som barn i redigeraren): namn, läge, vridning, mått"""
    t = (MOD / rel).read_text(encoding="utf-8-sig")
    kids = []
    for m in re.finditer(r'\n  (\$grp )?\w+ : "(\{[0-9A-F]+\}[^"]+)" \{\n(.*?)\n  \}', t, re.S):
        ref = m.group(2)
        b = prefab_bounds(ref)
        for c in re.finditer(r'coords (\S+) (\S+) (\S+)(?:\n\s+angles (\S+) (\S+) (\S+))?', m.group(3)):
            x, y, z = float(c.group(1)), float(c.group(2)), float(c.group(3))
            yaw = math.radians(float(c.group(5) or 0))
            right = (math.cos(yaw), 0.0, -math.sin(yaw))
            fwd = (math.sin(yaw), 0.0, math.cos(yaw))
            if not b:
                b = [-0.3, 0, -0.3, 0.3, 1.0, 0.3]          # okänd: antas 0.6 x 1 m (skrivs i rapporten)
                print("mått saknas, antar 0.6 x 1 m:", ref)
            kids.append({"depth": 2, "prefab": ref, "pos": (x, y, z), "right": right, "up": (0.0, 1.0, 0.0),
                         "fwd": fwd, "mins": tuple(b[:3]), "maxs": tuple(b[3:])})
    return kids


def classify(k: dict) -> str:
    """Workbench ger inga namn på husets egna barn i redigeraren: känn igen dörrar och fönster på formen"""
    mn, mx = k["mins"], k["maxs"]
    w, h, d = mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]
    if w == 0 and h == 0:
        return "rot"
    if mn[1] < -2.0:
        return "trappa"
    if 2.3 < h < 2.7 and 1.2 < w < 1.9 and d < 0.3:
        return "dorr"
    if 0.5 < h < 1.8 and d < 0.8 and k["pos"][1] - mn[1] > 0.6 or (h < 1.0 and w < 0.8 and d < 0.2):
        return "fonster"
    return "ovrigt"


DORRBLAD = 0.9      # antagen bladlängd; gångjärnets sida okänd: cirkel kring dörrens mitt med 0.45 + 0.9


def with_objects(house: dict, furnrel: str) -> dict:
    """husets mätning + namn: dörrar/fönster ur formen på barnen, möblerna ur möbelfilen"""
    kids = []
    for i, k in enumerate(x for x in house["kids"] if x["depth"] == 1):
        kind = classify(k)
        if kind == "rot":
            continue
        name = {"dorr": f"X/Doors/Dorr_{i}.et", "fonster": f"X/Windows/Fonster_{i}.et",
                "trappa": f"X/Entry_{i}.et"}.get(kind, f"X/Ovrigt_{i}.et")
        kids.append(dict(k, prefab=name))
    return {"kids": kids + furniture_kids(furnrel), "grid": house["grid"]}


def floor_of(grid: dict) -> float:
    vals = sorted(c["floor"] for c in grid.values() if c["floor"] > -90)
    return vals[len(vals) // 2] if vals else 0.0


def rooms(grid: dict, step: float, floor: float) -> dict:
    """rum = celler som når varandra med strålen på 2.0 m (stängda dörrar och väggar skiljer)"""
    cells = {k for k, c in grid.items() if abs(c["floor"] - floor) < 0.3}
    rid, out = 0, {}
    for start in sorted(cells):
        if start in out:
            continue
        rid += 1
        stack = [start]
        out[start] = rid
        while stack:
            x, z = stack.pop()
            r = grid[(x, z)]["rays"].get(2.0, {})
            for d, (dx, dz) in DIRS.items():
                n = (round(x + dx * step, 2), round(z + dz * step, 2))
                if n in cells and n not in out:
                    dist = r.get(d, -1)
                    if dist < 0 or dist > step:
                        out[n] = rid
                        stack.append(n)
    return out


def seen_from(grid: dict, a, b, step: float, h: float = 1.2) -> bool:
    """syns b från a i basen (ingen vägg emellan på höjden h)? Vinkelväg i x sedan z eller z sedan x,
    varje steg prövat med basens stråle åt det hållet."""
    def walk(order):
        x, z = a
        for axis in order:
            tgt = b[0] if axis == "x" else b[1]
            while abs((x if axis == "x" else z) - tgt) > 1e-6:
                sgn = 1 if tgt > (x if axis == "x" else z) else -1
                cell = grid.get((round(x, 2), round(z, 2)))
                if not cell or cell["floor"] < -90:
                    return False
                d = cell["rays"][h][("+" if sgn > 0 else "-") + axis]
                if 0 <= d <= step:
                    return False
                if axis == "x":
                    x = round(x + sgn * step, 2)
                else:
                    z = round(z + sgn * step, 2)
        return True
    return walk("xz") or walk("zx")


def nearest(grid: dict, x: float, z: float, step: float):
    k = (round(round(x / step) * step, 2), round(round(z / step) * step, 2))
    return grid.get(k)


def clock_box(c: dict, cfg: dict, floor: float):
    b = cfg["bounds"]
    w, d, h = b[3] - b[0], b[5] - b[2], b[4] - b[1]
    nx, nz = c["n"]
    tx, tz = -nz, nx
    px, pz = c["wx"] + nx * 0.01, c["wz"] + nz * 0.01           # baksidan 1 cm från väggen
    pts = [(px + tx * s * w / 2 + nx * t * d, pz + tz * s * w / 2 + nz * t * d) for s in (-1, 1) for t in (0, 1)]
    xs, zs = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs), floor, min(zs), max(xs), floor + h, max(zs)), (w, d, h)


def check(c: dict, house: dict, base: dict, cfg: dict, storey: str, step: float, verbose=False) -> list[str]:
    """tomt = godkänd; annars skälen"""
    why = []
    gb, gf = base["grid"][storey], house["grid"][storey]
    floor = floor_of(gb)
    box, (w, d, h) = clock_box(c, cfg, floor)
    nx, nz = c["n"]
    tx, tz = -nz, nx
    back = "+x" if nx < 0 else "-x" if nx > 0 else "+z" if nz < 0 else "-z"   # riktningen mot väggen
    # 1 platt vägg bakom hela bredden, på tre höjder (vanilla-basen saknar fönster: fönsterhål syns som långt avstånd)
    n_s = max(2, int(math.ceil(w / step)) + 1)
    for i in range(n_s):
        s = -w / 2 + 0.03 + (w - 0.06) * i / (n_s - 1)
        px, pz = c["wx"] + tx * s + nx * 0.15, c["wz"] + tz * s + nz * 0.15
        cell = nearest(gb, px, pz, step)
        if not cell:
            why.append("ingen mätpunkt bakom"); break
        ds = [cell["rays"][hh][back] for hh in HS]
        cx, cz = round(round(px / step) * step, 2), round(round(pz / step) * step, 2)
        exp = abs((c["wx"] - cx) * nx + (c["wz"] - cz) * nz)          # väntat avstånd till väggen från cellen
        if any(dd < 0 or abs(dd - exp) > 0.08 for dd in ds):
            why.append(f"ingen hel vägg bakom (s {s:+.2f}: {ds}, väntat {exp:.2f})"); break
    # 2 fri höjd (både basen och vår variant: lampor, hyllor)
    free = 99.0
    for g in (gb, gf):
        for k, cell in g.items():
            if box[0] - 0.05 <= k[0] <= box[3] + 0.05 and box[2] - 0.05 <= k[1] <= box[5] + 0.05 and cell["up"] > 0:
                free = min(free, cell["up"] + 0.05)
    c["fri_hojd"] = round(free, 2)
    if free < h + cfg["marginal_tak"]:
        why.append(f"för lågt i tak ({free:.2f} m fritt)")
    # 3 möbler och väggsaker i lådan
    big = (box[0] - 0.03, box[1] + 0.02, box[2] - 0.03, box[3] + 0.03, box[4] + 0.05, box[5] + 0.03)
    for k in house["kids"]:
        if any(a in k["prefab"] for a in ALLOWED) and "/Doors/" not in k["prefab"] and "/Windows/" not in k["prefab"]:
            continue
        if "/Doors/" in k["prefab"] or "/Windows/" in k["prefab"]:
            continue
        if overlap(big, aabb(k)):
            why.append("krockar med " + short(k["prefab"]))
    # 4 fönster: 0.3 m åt sidorna
    wbox = (box[0] - 0.3 * abs(tx) - 0.05, box[1], box[2] - 0.3 * abs(tz) - 0.05,
            box[3] + 0.3 * abs(tx) + 0.05, box[4] + 0.3, box[5] + 0.3 * abs(tz) + 0.05)
    for k in house["kids"]:
        if "/Windows/" in k["prefab"] and overlap(wbox, aabb(k)):
            why.append("för nära fönstret " + short(k["prefab"]))
    # 5 dörrar: cirkel med dörrbladets längd kring dörren
    for k in house["kids"]:
        if "/Doors/" not in k["prefab"] or k["depth"] > 1:
            continue
        a = aabb(k)
        r = 0.45 + DORRBLAD
        dx = max(box[0] - k["pos"][0], 0, k["pos"][0] - box[3])
        dz = max(box[2] - k["pos"][2], 0, k["pos"][2] - box[5])
        if math.hypot(dx, dz) < r and a[1] < box[4] and box[1] < a[4]:
            why.append(f"i dörrens slagyta {short(k['prefab'])} ({math.hypot(dx, dz):.2f} < {r:.2f})")
    # 6 gångyta framför
    gw = cfg["gangyta"]
    fx0, fz0 = c["wx"] + nx * (d + 0.02), c["wz"] + nz * (d + 0.02)
    pts = [(fx0 + tx * s * w / 2 + nx * t * gw, fz0 + tz * s * w / 2 + nz * t * gw) for s in (-1, 1) for t in (0, 1)]
    strip = (min(p[0] for p in pts), floor + 0.05, min(p[1] for p in pts), max(p[0] for p in pts), floor + 1.9, max(p[1] for p in pts))
    for k in house["kids"]:
        if any(a in k["prefab"] for a in ("Carpet", "SO_Matta", "LightCeiling", "LightSwitch", "/Windows/", "ProbeHouse", "Entry")):
            continue
        if k["depth"] == 1 and "furniture" in k["prefab"].lower():
            continue
        if overlap(strip, aabb(k)):
            why.append("gångytan blockeras av " + short(k["prefab"]))
    for kk, cell in gb.items():
        if strip[0] <= kk[0] <= strip[3] and strip[2] <= kk[1] <= strip[5] and abs(cell["floor"] - floor) > 0.1:
            why.append("gångytan har inget golv/ojämnt golv"); break
    for i in range(1, 4):
        px, pz = c["wx"] + nx * (d + gw * i / 3), c["wz"] + nz * (d + gw * i / 3)
        cell = nearest(gb, px, pz, step)
        if cell and min(cell["rays"][1.2][dd] for dd in DIRS if cell["rays"][1.2][dd] >= 0) < 0.0:
            why.append("vägg i gångytan")
    return sorted(set(why))


def candidates(base: dict, storey: str, step: float) -> list[dict]:
    """punkter på väggytor (från basens rutnät): väggen syns på samma avstånd på alla tre höjder"""
    out, seen = [], set()
    for (x, z), cell in base["grid"][storey].items():
        if cell["floor"] < -90:
            continue
        for d, (dx, dz) in DIRS.items():
            ds = [cell["rays"][h][d] for h in HS]
            if min(ds) < 0 or max(ds) > 0.3 or max(ds) - min(ds) > 0.04:
                continue
            wx, wz = x + dx * ds[1], z + dz * ds[1]
            key = (d, round(wx, 1), round(wz, 1))
            if key in seen:
                continue
            seen.add(key)
            out.append({"wx": round(wx, 3), "wz": round(wz, 3), "n": (-dx, -dz), "cell": (x, z)})
    return out


def placement(c: dict, cfg: dict, floor: float) -> dict:
    b = cfg["bounds"]
    nx, nz = c["n"]
    yaw = round(math.degrees(math.atan2(nx, nz))) % 360
    # origo: klockans lokala bakre kant (min z) ska ligga 1 cm från väggen, mitten (x) på punkten
    lx, lz = -(b[0] + b[3]) / 2, -b[2] + 0.01
    t = math.radians(yaw)
    ox = c["wx"] + lx * math.cos(t) + lz * math.sin(t)
    oz = c["wz"] - lx * math.sin(t) + lz * math.cos(t)
    return {"coords": [round(ox, 3), round(floor - b[1], 3), round(oz, 3)], "yaw": yaw,
            "vagg": {"x": c["wx"], "z": c["wz"], "mot_rummet": list(c["n"])}, "fri_hojd": c.get("fri_hojd")}


def analys() -> int:
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    data = parse()
    report, cfg_new = [], dict(cfg["placering"])
    for key, (bname, hname, furn, anchors, storey) in HOUSES.items():
        base, house = data.get(bname), data.get(hname)
        if not base or not house:
            report.append(f"{key}: ingen mätning ({bname} / {hname})")
            continue
        house = with_objects(house, furn)
        step = 0.25
        floor = floor_of(base["grid"][storey])
        rid = rooms(base["grid"][storey], step, floor)      # rummen ur basen: väggar (och basens dörrar), inga möbler
        anc = [k for k in house["kids"] if any(("/" + a + ".et") in k["prefab"] for a in anchors)
               and floor - 0.2 < k["pos"][1] < floor + 2.0]
        room_ids = {}
        for k in anc:
            cell = (round(round(k["pos"][0] / step) * step, 2), round(round(k["pos"][2] / step) * step, 2))
            for dd in [(0, 0), (step, 0), (-step, 0), (0, step), (0, -step), (step, step), (-step, -step)]:
                cc = (round(cell[0] + dd[0], 2), round(cell[1] + dd[1], 2))
                if cc in rid:
                    room_ids[rid[cc]] = room_ids.get(rid[cc], 0) + 1
                    break
        lr = max(room_ids, key=room_ids.get) if room_ids else None
        anc_cells = [(round(round(k["pos"][0] / step) * step, 2), round(round(k["pos"][2] / step) * step, 2)) for k in anc]
        cells = [k for k, v in rid.items() if v == lr]
        ext = (min(c[0] for c in cells), min(c[1] for c in cells), max(c[0] for c in cells), max(c[1] for c in cells)) if cells else None
        report.append(f"\n## {key} ({hname}), golv y {floor:.2f}, vardagsrum = rum {lr} ({len(cells)} celler, "
                      f"x {ext[0]:.2f}..{ext[2]:.2f}, z {ext[1]:.2f}..{ext[3]:.2f}) ankare: {[short(k['prefab']) for k in anc]}" if ext else
                      f"\n## {key}: hittar inte vardagsrummet (ankare {anchors})")
        good, bad = [], {}
        for c in candidates(base, storey, step):
            fx, fz = c["wx"] + c["n"][0] * 0.4, c["wz"] + c["n"][1] * 0.4
            cc = (round(round(fx / step) * step, 2), round(round(fz / step) * step, 2))
            if lr is None or rid.get(cc) != lr:
                continue
            # vardagsrummet: synligt från vardagsrumsmöblerna (ingen vägg emellan) och inom 5 m från dem
            if not any(seen_from(base["grid"][storey], a, cc, step) and math.hypot(a[0] - cc[0], a[1] - cc[1]) < 5.0
                       for a in anc_cells):
                continue
            why = check(c, house, base, cfg, storey, step)
            if why:
                for w in why:
                    bad[w.split(" (")[0]] = bad.get(w.split(" (")[0], 0) + 1
            else:
                # poäng: avstånd till närmaste dörr och fönster
                dist = 99.0
                for k in house["kids"]:
                    if "/Doors/" in k["prefab"] or "/Windows/" in k["prefab"]:
                        dist = min(dist, math.hypot(k["pos"][0] - c["wx"], k["pos"][2] - c["wz"]))
                c["score"] = dist
                c["till_mobler"] = min(math.hypot(k["pos"][0] - c["wx"], k["pos"][2] - c["wz"]) for k in anc)
                good.append(c)
        # närmast vardagsrumsmöblerna först; dörrar och fönster är redan hållna på avstånd av kontrollen
        good.sort(key=lambda c: (round(c["till_mobler"], 1), -c["score"]))
        report.append(f"godkända väggpunkter: {len(good)}; vanligaste skäl mot de andra: "
                      + ", ".join(f"{k} {v}" for k, v in sorted(bad.items(), key=lambda kv: -kv[1])[:6]))
        for c in good[:5]:
            report.append(f"  vägg ({c['wx']:.2f}, {c['wz']:.2f}) framsida mot {c['n']}, fri höjd {c['fri_hojd']}, "
                          f"närmaste dörr/fönster {c['score']:.2f} m, till vardagsrumsmöblerna {c['till_mobler']:.2f} m")
        old = cfg["placering"].get(key)
        keep = None
        if old:      # en redan rapporterad plats behålls så länge den går igenom (nya mått kan flytta ordningen)
            for c in good:
                if abs(c["wx"] - old["vagg"]["x"]) < 0.01 and abs(c["wz"] - old["vagg"]["z"]) < 0.01 and list(c["n"]) == old["vagg"]["mot_rummet"]:
                    keep = c
        if keep:
            report.append(f"  behåller den tidigare platsen ({keep['wx']:.2f}, {keep['wz']:.2f}), den går fortfarande igenom")
            cfg_new[key] = dict(placement(keep, cfg, floor), mobelfil=furn)
        elif good:
            cfg_new[key] = dict(placement(good[0], cfg, floor), mobelfil=furn)
        else:
            cfg_new.pop(key, None)
    cfg["placering"] = cfg_new
    CFG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    TMP.mkdir(parents=True, exist_ok=True)
    (TMP / "rapport.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    return 0


def kontroll(key: str | None = None) -> list[str]:
    """prövar placeringen i moraklocka.json; tom lista = godkänd. Saknas mätningen: fel (stängt läge)."""
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    if not OUT.exists():
        return ["ingen mätning (.tmp\\mora): kör steget protoprobe"]
    data = parse()
    errs = []
    for k, pl in cfg["placering"].items():
        if key and k != key:
            continue
        bname, hname, furn, _, storey = HOUSES[k]
        base, house = data[bname], with_objects(data[hname], furn)
        floor = floor_of(base["grid"][storey])
        c = {"wx": pl["vagg"]["x"], "wz": pl["vagg"]["z"], "n": tuple(pl["vagg"]["mot_rummet"])}
        errs += [f"{k}: {w}" for w in check(c, house, base, cfg, storey, 0.25)]
    return errs


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "analys":
        raise SystemExit(analys())
    if cmd == "kontroll":
        e = kontroll()
        print("\n".join(e) if e else "moraklocka: placeringen OK")
        raise SystemExit(1 if e else 0)
    print(__doc__)
