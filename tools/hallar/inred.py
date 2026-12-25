"""Inredning ur mätningen (probe_out.txt): tolkar strålar/barn och packar saker längs väggarna utan krockar."""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TMP = ROOT / ".tmp" / "maskin"
MATT = json.loads((HERE / "matt.json").read_text(encoding="utf-8"))
FB = {   # ramarnas mått (som gen_smahus.py)
    "PaintingBig_01": (-0.5, -0.35, 0.0, 0.5, 0.27, 0.052), "PaintingBig_02": (-0.275, -0.385, -0.045, 0.275, 0.385, 0.001),
    "PaintingSmall_01": (-0.2, -0.3, 0.0, 0.2, 0.3, 0.03), "PaintingSmall_02": (-0.325, -0.225, 0.0, 0.325, 0.225, 0.03),
    "A1": (-0.297, -0.421, 0.0, 0.297, 0.421, 0.0), "A3": (-0.148, -0.21, 0.0, 0.148, 0.21, 0.0),
    "SKYLT": (-0.14, -0.22, 0.0, 0.14, 0.22, 0.01), "KLOCKA": (-0.2, -0.21, 0.0, 0.2, 0.21, 0.04),
}


def parse():
    """-> (rots: {ref: {mn,mx,kids}}, rays {(tag,x,y,z,dx,dz): dist}, multi {(tag,x,z): [y]})"""
    roots, rays, multi, cur = {}, {}, {}, None
    ln_of = {"mh": 42.0, "fa": 41.0, "fw": 8.0, "fx": 20.0}
    for ln in (TMP / "probe_out.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.startswith("ROOT "):
            p = ln[5:].split("|")
            cur = roots[p[0]] = {"rel": p[1], "mn": [*map(float, p[2].split())], "mx": [*map(float, p[3].split())], "kids": []}
        elif ln.startswith("K "):
            p = ln[2:].split("|")
            v = [[*map(float, q.split())] for q in p[2:]]
            pos, ax, mn, mx = v[0], v[1:4], v[4], v[5]
            pts = [[pos[j] + a * ax[0][j] + b * ax[1][j] + c * ax[2][j] for j in range(3)]
                   for a in (mn[0], mx[0]) for b in (mn[1], mx[1]) for c in (mn[2], mx[2])]
            cur["kids"].append({"d": int(p[0]), "m": p[1].rsplit("/", 1)[-1], "pos": pos, "ax": ax,
                                "lo": [min(q[j] for q in pts) for j in range(3)], "hi": [max(q[j] for q in pts) for j in range(3)]})
        elif ln.startswith("R "):
            _, k, f = ln.split()
            t, *n = k.split(",")
            rays[(t, *map(float, n))] = float(f) * ln_of[t] if float(f) >= 0 else None
        elif ln.startswith("M "):
            _, k, *ys = ln.split()
            t, x, z = k.split(",")
            multi[(t, float(x), float(z))] = [*map(float, ys)]
    return roots, rays, multi


def rot(lx, lz, yaw):
    t = math.radians(yaw)
    return lx * math.cos(t) + lz * math.sin(t), -lx * math.sin(t) + lz * math.cos(t)


WALL_YAW = {"-x": 90, "+x": 270, "-z": 0, "+z": 180}     # lokal +Z in i rummet


class Room:
    """Rum med uppmätta väggpunkter. pts[w] = [(u, y, plan)], öppningar = (w, u0, u1, y0, y1)."""

    def __init__(self, x0, x1, z0, z1, floor, pts, openings, child):
        self.x0, self.x1, self.z0, self.z1, self.y = x0, x1, z0, z1, floor
        self.pts, self.openings, self.child = pts, openings, child
        self.foot, self.items, self.log = [], [], []

    def span(self, w):
        return (self.z0, self.z1) if w[1] == "x" else (self.x0, self.x1)

    def plane(self, w, u0, u1, y0=0.0, y1=3.0):
        """Innersta väggytan inom u0..u1 (stolpar och reglar räknas)."""
        base = {"-x": self.x0, "+x": self.x1, "-z": self.z0, "+z": self.z1}[w]
        ps = [p for u, y, p in self.pts[w] if u0 - 0.3 <= u <= u1 + 0.3 and y0 <= y <= y1 and abs(p - base) < 1.2]
        if not ps:
            return base
        return max(ps) if w[0] == "-" else min(ps)

    def free_wall(self, w, u0, u1, y0, y1, m=0.12):
        return not any(o[0] == w and o[1] - m < u1 and u0 < o[2] + m and o[3] - m < y1 and y0 < o[4] + m for o in self.openings)

    def ok(self, a, b, c, d):
        return (self.x0 - .02 <= a and b <= self.x1 + .02 and self.z0 - .02 <= c and d <= self.z1 + .02
                and not any(a < f[1] - .01 and f[0] < b - .01 and c < f[3] - .01 and f[2] < d - .01 for f in self.foot))

    def put(self, name, x, z, yaw, kid, y=0.0, block=True, force=False):
        """Fotavtryckets mitt i (x, z); y = höjd över golvet för föremålets underkant."""
        b, ref = MATT[name]["b"], MATT[name]["ref"]
        rx, rz = rot((b[0] + b[3]) / 2, (b[2] + b[5]) / 2, yaw)
        q = [rot(a, c, yaw) for a in (b[0], b[3]) for c in (b[2], b[5])]
        w2 = (max(p[0] for p in q) - min(p[0] for p in q)) / 2
        d2 = (max(p[1] for p in q) - min(p[1] for p in q)) / 2
        r = (x - w2, x + w2, z - d2, z + d2)
        if block and not force and not self.ok(*r):
            return False
        if block:
            self.foot.append((*r, name))
        base = b[1] if b[1] > -0.05 or y > 0 else 0.0       # negativ underkant = avsiktligt nedsänkt i marken
        if y == 0:        # balens fasta kropp börjar ovanför origo, bara löst strå når ned
            base = {"HayBale_01_square_big": 0.03, "HayBale_01_square_small": 0.07}.get(name, base)
        self.items.append(self.child(ref, kid, (x - rx, self.y + y - base, z - rz), yaw))
        return True

    def along(self, w, name, kid, start, step, gap=0.12, turn=0, side=0.0, back=0.03):
        """Ställer saken med ryggen mot väggen på första lediga plats från start i riktning step (+1/-1)."""
        b = MATT[name]["b"]
        yaw = (WALL_YAW[w] + turn) % 360
        q = [rot(a, c, yaw) for a in (b[0], b[3]) for c in (b[2], b[5])]
        w2 = (max(p[0] for p in q) - min(p[0] for p in q)) / 2
        d2 = (max(p[1] for p in q) - min(p[1] for p in q)) / 2
        hu, hd = (d2, w2) if w[1] == "x" else (w2, d2)
        lo, hi = self.span(w)
        u = start
        while lo + hu <= u <= hi - hu or (step > 0 and u < lo + hu) or (step < 0 and u > hi - hu):
            if lo + hu + .05 <= u <= hi - hu - .05 and self.free_wall(w, u - hu, u + hu, 0.05, b[4] - max(b[1], 0), 0.05):
                pl = self.plane(w, u - hu, u + hu, 0, max(b[4], 1.1)) + (hd + back + side) * (1 if w[0] == "-" else -1)
                x, z = (pl, u) if w[1] == "x" else (u, pl)
                gx, gz = (0, gap) if w[1] == "x" else (gap, 0)
                r = (x - w2 - gx, x + w2 + gx, z - d2 - gz, z + d2 + gz)
                if self.ok(x - w2, x + w2, z - d2, z + d2) and not any(
                        r[0] < f[1] - .01 and f[0] < r[1] - .01 and r[2] < f[3] - .01 and f[2] < r[3] - .01 for f in self.foot):
                    self.put(name, x, z, yaw, kid, force=True)
                    return x, z, yaw
            u += step * 0.05
        self.log.append(f"FÅR INTE PLATS: {name} {w}")
        return None

    def on(self, spot, name, kid, h, dx=0.0, dz=0.0, turn=0):
        """Ovanpå en utplacerad sak (dx längs, dz utåt i sakens egna axlar)."""
        if spot:
            ox, oz = rot(dx, dz, spot[2])
            self.put(name, spot[0] + ox, spot[1] + oz, (spot[2] + turn) % 360, kid, y=h, block=False)

    def hang(self, ref, frame, w, us, yc, kid, label, flat=0.012):
        """Bild på hel, plan väggyta: provar u i ordning. Kräver att väggpunkterna bakom bilden ligger i samma plan."""
        b = FB[frame]
        hw, hh = (b[3] - b[0]) / 2, (b[4] - b[1]) / 2
        for u in us:
            pp = [p for uu, y, p in self.pts[w] if abs(uu - u) <= hw + 0.12 and abs(y - yc) <= hh + 0.08]
            if len(pp) < 4 or max(pp) - min(pp) > flat or not self.free_wall(w, u - hw, u + hw, yc - hh, yc + hh, 0.15):
                continue
            if any(k[4] in TALL and near(k, w, self, u - hw, u + hw) for k in self.foot):
                continue
            if any(h[0] == w and abs(h[1] - u) < h[2] + hw + 0.15 for h in getattr(self, "hung", [])):
                continue
            self.hung = getattr(self, "hung", []) + [(w, u, hw)]
            inw = 1 if w[0] == "-" else -1
            pl = (max(pp) if inw > 0 else min(pp)) + inw * (-b[2] + 0.005)
            yaw = WALL_YAW[w]
            rx, rz = rot((b[0] + b[3]) / 2, 0, yaw)
            x, z = (pl, u) if w[1] == "x" else (u, pl)
            self.items.append(self.child(ref, kid, (x - rx, self.y + yc - (b[1] + b[4]) / 2, z - rz), yaw))
            self.log.append(f"bild {label} på {w} u={u:.2f} plan={pl:.3f}")
            return True
        self.log.append(f"INGEN HEL VÄGG: {label} {w}")
        return False


def vanillamobler(*filer):
    """Möblerna i vanillas möbelprefabs: [{d, m, pos, lo, hi, id, ref}] i husets koordinater (gränser ur modellfilen, bara vridning runt Y)."""
    import matt
    ut, cache = [], {}
    for f in filer:
        ref = cur = None
        for ln in matt.get(f).read_text(encoding="utf-8", errors="replace").splitlines():
            if m := re.match(r'  (?:\$grp )?\w+ : "(\{\w+\}[^"]+)" \{', ln):
                ref, cur = m[1], None
            elif m := re.match(r'   {0,1} ID "(\w+)"', ln):
                cur = {"d": 0, "m": ref.rsplit("/", 1)[1][:-3], "ref": ref, "id": m[1], "yaw": 0.0, "pos": [0, 0, 0], "van": f}
                ut.append(cur)
            elif cur and (m := re.match(r"   {0,1} coords (\S+) (\S+) (\S+)", ln)):
                cur["pos"] = [float(v) for v in m.groups()]
            elif cur and (m := re.match(r"   {0,1} angles \S+ (\S+) \S+", ln)):
                cur["yaw"] = float(m[1])
    for k in ut:
        p = k["ref"].split("}", 1)[1]
        if p not in cache:
            x = matt.xob_of(p)
            cache[p] = (matt.bounds(x) if x else None) or [-.3, 0, -.3, .3, .5, .3]
        b = cache[p]
        q = [rot(a, c, k["yaw"]) for a in (b[0], b[3]) for c in (b[2], b[5])]
        k["lo"] = [k["pos"][0] + min(v[0] for v in q), k["pos"][1] + b[1], k["pos"][2] + min(v[1] for v in q)]
        k["hi"] = [k["pos"][0] + max(v[0] for v in q), k["pos"][1] + b[4], k["pos"][2] + max(v[1] for v in q)]
    return ut


FABRIKSMOBLER = tuple("Prefabs/Structures/Industrial/Houses/FactoryHall_E_01/Furniture/FactoryHall_E_01_furniture_%s_01.et" % n for n in ("basement", "floor"))

TALL = {"CabinetMetal_01_grey_V1", "CabinetMetal_01_grey_V3", "CabinetMetal_02", "Rack_01_Long", "Rack_01_Short", "Rack_02_blue",
        "Rack_03", "Lathe_01", "ElectricCabinetInterior_01", "StepladderWooden_01", "LadderWooden_01", "FireExtinguisherBox_01"}


def near(f, w, room, u0, u1):
    a, b = (f[2], f[3]) if w[1] == "x" else (f[0], f[1])
    d = {"-x": f[0] - room.x0, "+x": room.x1 - f[1], "-z": f[2] - room.z0, "+z": room.z1 - f[3]}[w]
    return a < u1 and u0 < b and d < 1.0


def openings(kids, x0, x1, z0, z1, floor, pat=r"Door|Win_|Hatch", tol=0.9):
    out = []
    for k in kids:
        if k["d"] or not re.search(pat, k["m"], re.I):
            continue
        cx, cz = (k["lo"][0] + k["hi"][0]) / 2, (k["lo"][2] + k["hi"][2]) / 2
        dist = {"-x": abs(cx - x0), "+x": abs(cx - x1), "-z": abs(cz - z0), "+z": abs(cz - z1)}
        w = min(dist, key=dist.get)
        if dist[w] > tol:
            continue
        i = 2 if w[1] == "x" else 0
        out.append((w, k["lo"][i], k["hi"][i], k["lo"][1] - floor, k["hi"][1] - floor, k["m"]))
    return out


def sving(kids, utat):
    """Ytterdörrarnas blad: [(karmens index bland lika karmar, karm, blad, slår ut?)]. utat(karm) -> riktning ut eller None.
    Positiv AngleRange vrider som rot() [ladugårdens speltest 2026-12-22: +90 för blad längs -X går mot +Z]."""
    out, nr, cur, o = [], {}, None, None
    for k in kids:
        if k["d"] == 0:
            cur, o = None, None
            if re.search("door", k["m"], re.I):
                nr[k["m"]] = nr.get(k["m"], -1) + 1
                cur, o = k, utat(k)
        elif k["d"] == 1 and cur and o and re.search("^door", k["m"], re.I) and re.search("LEFT|RIGHT", k["m"], re.I):
            dx, dz = (k["lo"][0] + k["hi"][0]) / 2 - k["pos"][0], (k["lo"][2] + k["hi"][2]) / 2 - k["pos"][2]
            sx, sz = rot(dx, dz, -90 if "RIGHT" in k["m"].upper() else 90)
            out.append((nr[cur["m"]], cur["m"], k["m"], sx * o[0] + sz * o[1] > 0))
    return out


def loose(path):
    """Behöver barnet en egen Hierarchy för att följa huset ner vid rivning? Regeln ur NOTES.md, avsnittet Radhus."""
    import matt
    mod, t, egen = ROOT / "mod/SkandinaviskaObjekt", "", "/SO_" in path
    while path:
        f = mod / path
        f = f if f.exists() else matt.get(path)
        x = f.read_text(encoding="utf-8-sig", errors="replace") if f else ""
        t += x + "\n"
        m = re.match(r'[^{]*"\{\w+\}([^"]+)"', x)
        path = m and m[1]
    return not re.search(r"^  Hierarchy\b", t, re.M) and (egen or not re.search(r"^  RigidBody\b", t, re.M)
                                                       or re.search(r"^SCR_DestructibleEntity\b", t, re.M) is not None)
