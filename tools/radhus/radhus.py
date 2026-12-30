r"""Radhuslänga (2000-talets Sverige): fyra radhus i två plan, stående träpanel, betongpannor, trädäck.

    blender.exe -b --factory-startup --python tools\radhus\radhus.py -- <ut.fbx> <ut_ruin.fbx> <ut.json> [<blend>]

Allt byggs av slutna konvexa solider (lådor och prismor) så att varje ytas utsida är känd. Enfusion (x,y,z)
-> Blender (x,z,y) (Workbench speglar z vid FBX-import, uppmätt på lamellhuset). Inga BOXVOL ("Build failed").
"""
from __future__ import annotations

import collections
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Vector
sys.path.append(str(Path(__file__).resolve().parents[1] / "riktning")); import virke  # noqa: E401,E402,E702

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan as P  # noqa: E402
from plan import (BURY, CEIL, D, F0, F1, N, OPEN, OVER, OVER_G, ROOF, ROOF_T, S, SLAB, ST_U, ST_V0, ST_V1,  # noqa: E402
                  T_EXT, T_PART, TOP, TREAD, RISE, RISERS, VC, W, WALLS, WELL_V0, nose, tl, tr, ux, vz)

argv = sys.argv[sys.argv.index("--") + 1:]
OUT_FBX, OUT_RUIN, OUT_JSON = argv[:3]
M = "SO_Radhus_"
GM = {"wood": "wood_EA270CE454C419FD", "concrete": "concrete_1A05231C3FD1627A", "roof": "tiles_roof_075A6208C03D9D6E",
      "floor": "wood_floor_C727F17C8DD315A7", "metal": "metal_CE9253778DD8FBDE", "plaster": "brick_plastered_D0043AC39640A2C5"}
PRT = {"win195x142": "PRT_195x142_A_EM_19D4C8EB97DF02AB", "win195x182": "PRT_195x182_A_EM_21AC9F856E331806",
       "win90x142": "PRT_90x142_A_EM_C9492DBFAE77AABB", "door_ext": "PRT_DOOR_EXT_A_EM_85F26F5A188BEBB9",
       "door_patio": "PRT_DOOR_EXT_GLASS_A_EM_EBB2191AB49E6C11", "door_int": "PRT_DOOR_INT_A_8E55D99EDC035CEA"}
VIS = [M + n for n in ("PanelA", "PanelB", "PanelC", "PanelD", "Trim", "Plinth", "Roof", "IntWall", "Floor", "Tile",
                       "Deck", "Metal")]
# UV: meter per upprepning. Panelens plankor ligger längs U i texturen (8 per ruta): U = höjd ger stående panel, 15 cm.
UVM = collections.defaultdict(lambda: 2.0, {M + "Deck": 1.2, M + "Floor": 1.4, M + "Tile": 1.0, M + "Metal": 1.0,
                                            **{M + "Panel" + c: 1.2 for c in "ABCD"}})

Solid = collections.namedtuple("Solid", "pts faces mats lods col tag")
solids: list[Solid] = []
QF = [(0, 3, 7, 4), (1, 2, 6, 5), (0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7)]   # -x +x -y +y -z +z


def solid(pts, faces, mats, lods="012", col="wood", tag=""):
    if isinstance(mats, str):
        mats = [mats] * len(faces)
    keep = [k for k, m in enumerate(mats) if m]
    solids.append(Solid([tuple(p) for p in pts], [faces[k] for k in keep], [M + mats[k] for k in keep], lods, col, tag))


def box(x0, x1, y0, y1, z0, z1, mats, lods="012", col="wood", tag=""):
    x0, x1 = min(x0, x1), max(x0, x1)
    z0, z1 = min(z0, z1), max(z0, z1)
    if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
        return
    solid([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
          QF, mats, lods, col, tag)


def lbox(i, u0, u1, y0, y1, v0, v1, mats, **kw):
    """låda i bostad i:s lokala mått; material [-u, +u, -y, +y, -v, +v]"""
    if not isinstance(mats, str) and S[i] < 0:
        mats = [mats[1], mats[0]] + list(mats[2:])
    box(ux(i, u0), ux(i, u1), y0, y1, vz(i, v0), vz(i, v1), mats, **kw)


def nob(mat, k):
    """låda utan sidan k (den som ligger dikt mot väggen)"""
    return [None if j == k else mat for j in range(6)]


def prism(x0, x1, prof, mats, **kw):
    """profil [(z, y), ...] (konvex) utdragen längs x. mats: [-x, +x, kant0, kant1, ...]"""
    n = len(prof)
    x0, x1 = min(x0, x1), max(x0, x1)
    pts = [(x0, y, z) for z, y in prof] + [(x1, y, z) for z, y in prof]
    faces = [tuple(range(n)), tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    solid(pts, faces, mats, **kw)


# ------------------------------------------------------------------ öppningar i världens mått
openings = []
for i in range(N):
    for kind, wall, at, sill, w, h, lev in OPEN:
        y = (F0, F1)[lev] + sill
        if wall == "front":
            x, z, yw, ax = ux(i, at), vz(i, -T_EXT / 2), 0, "z"
            if kind == "door_ext":
                yw = 180                       # entrén slår utåt (DoorSet öppnar mot lokal +Z)
        elif wall == "back":
            x, z, yw, ax = ux(i, at), vz(i, D + T_EXT / 2), 180, "z"
            if kind == "door_patio":
                yw = 0                         # altandörren slår utåt
        elif wall[0] == "u":
            x, z, yw, ax = ux(i, wall[1]), vz(i, at), P.yaw(i, 90), "x"      # slår mot +u: in i rummet
        else:
            x, z, yw, ax = ux(i, at), vz(i, wall[1]), 180, "z"               # slår mot -v: in i rummet
        openings.append(dict(unit=i, kind=kind, wall=wall if isinstance(wall, str) else f"{wall[0]}{wall[1]}", x=x, y=y, z=z,
                             w=w, h=h, yaw=yw, ax=ax, level=lev, at=at, lwall=wall))


def ops_of(i, wall, lev=None):
    return [o for o in openings if o["unit"] == i and o["lwall"] == wall and (lev is None or o["level"] == lev)]


def pieces(a0, a1, y0, y1, holes):
    """rektangeln a0..a1 x y0..y1 minus hålen [(a0,a1,y0,y1)] -> rektanglar"""
    cuts = sorted({a0, a1, *[c for h in holes for c in h[:2] if a0 < c < a1]})
    for a, b in zip(cuts, cuts[1:]):
        mid, cur = (a + b) / 2, y0
        for h in sorted((h for h in holes if h[0] < mid < h[1]), key=lambda h: h[2]):
            lo, hi = min(max(h[2], y0), y1), min(max(h[3], y0), y1)
            if lo > cur + 1e-6:
                yield a, b, cur, lo
            cur = max(cur, hi)
        if cur < y1 - 1e-6:
            yield a, b, cur, y1


def hole(o, grow=0.0, floor=0.01):
    y0 = o["y"] - (grow if o["kind"].startswith("win") else floor)
    return o["at"] - o["w"] / 2 - grow, o["at"] + o["w"] / 2 + grow, y0, o["y"] + o["h"] + grow


# ------------------------------------------------------------------ huskroppen
tan = math.tan(ROOF)


def under(v):
    """takets undersida (lokalt v), ligger på ytterväggens krön"""
    return TOP + (min(v, D - v) + T_EXT) * tan


for i in range(N):
    panel = "Panel" + "ABCD"[i]
    L, R = -tl(i), W + tr(i)
    for wall, v0, v1, out in (("front", -T_EXT, 0.0, 4), ("back", D, D + T_EXT, 5)):
        for y0, y1, skin in ((-BURY, F0, "Plinth"), (F0, TOP, panel)):
            for a, b, ya, yb in pieces(L, R, y0, y1, [hole(o) for o in ops_of(i, wall)]):
                m = ["Trim"] * 6
                if a == L:
                    m[0] = skin
                if b == R:
                    m[1] = skin
                m[out], m[9 - out] = skin, "IntWall"
                lbox(i, a, b, ya, yb, v0, v1, m, col="concrete" if skin == "Plinth" else "wood", tag="ext")
    for u0, u1, out, end in ((L, 0.0, 0, tl(i) == T_EXT), (W, R, 1, tr(i) == T_EXT)):
        cm = "wood" if end else "plaster"
        for y0, y1, skin in ((-BURY, F0, "Plinth"), (F0, TOP, panel)):
            m = ["IntWall"] * 6
            m[out] = skin
            lbox(i, u0, u1, y0, y1, 0.0, D, m, col="concrete" if skin == "Plinth" else cm, tag="ext" if end else "party")
        prism(ux(i, u0), ux(i, u1), [(vz(i, -T_EXT), TOP), (vz(i, D + T_EXT), TOP), (vz(i, VC), under(VC))], panel,
              col=cm, tag="gable")

    # innerväggar
    for ax, c, a0, a1, lev in WALLS:
        F = (F0, F1)[lev]
        for a, b, ya, yb in pieces(a0, a1, F, F + CEIL, [hole(o, floor=0) for o in ops_of(i, (ax, c), lev)]):
            if ax == "u":
                lbox(i, c - T_PART / 2, c + T_PART / 2, ya, yb, a, b, "IntWall", col="plaster", tag="inner")
            else:
                lbox(i, a, b, ya, yb, c - T_PART / 2, c + T_PART / 2, "IntWall", col="plaster", tag="inner")

    # bjälklag
    fl = ["IntWall"] * 6
    fl[3] = "Floor"
    lbox(i, 0, W, F0 - SLAB, F0, 0, D, fl, col="floor", tag="slab0")
    lbox(i, 0, ST_U, F1 - SLAB, F1, 0, WELL_V0, fl, col="floor", tag="slab1")
    lbox(i, 0, ST_U, F1 - SLAB, F1, ST_V1, D, fl, col="floor", tag="slab1")
    lbox(i, ST_U, W, F1 - SLAB, F1, 0, D, fl, col="floor", tag="slab1")
    lbox(i, 0, W, TOP - SLAB, TOP, 0, D, "IntWall", col="wood", tag="attic")

    # trappa: massiva steg, slutna mot rummet; kollidern är en ramp
    for k in range(RISERS - 1):
        lbox(i, 0, ST_U, F0, F0 + (k + 1) * RISE, ST_V0 + k * TREAD, ST_V0 + (k + 1) * TREAD,
             ["IntWall", "IntWall", "IntWall", "Floor", "Trim", "IntWall"], col=None, tag="stair")
    prism(ux(i, 0), ux(i, ST_U), [(vz(i, ST_V0 - TREAD), F0), (vz(i, ST_V1), F0), (vz(i, ST_V1), F1)], "Floor",
          lods="", col="floor", tag="ramp")
    # räcke på trappan: spjälor + handledare, ledstång även på väggsidan
    ru = ST_U - 0.05

    def zz(v):
        return F0 + nose(v)

    e1 = ST_V1 - 0.02
    for u0, u1 in ((ru - 0.025, ru + 0.025), (0.05, 0.09)):
        prism(ux(i, u0), ux(i, u1), [(vz(i, ST_V0), zz(ST_V0) + 0.88), (vz(i, e1), zz(e1) + 0.88),
                                     (vz(i, e1), zz(e1) + 0.93), (vz(i, ST_V0), zz(ST_V0) + 0.93)],
              "Deck", lods="01", col=None, tag="rail")
    prism(ux(i, ru - 0.015), ux(i, ru + 0.015), [(vz(i, ST_V0), zz(ST_V0) - 0.1), (vz(i, e1), zz(e1) - 0.1),
                                                 (vz(i, e1), zz(e1) + 0.93), (vz(i, ST_V0), zz(ST_V0) + 0.93)],
          "Trim", lods="", col="wood", tag="rail")
    # vangstycke: täcker stegens ändar mot hallen, från golvet upp till bjälklagets undersida (ärende 53)
    lut, topp = RISE / TREAD, F1 - SLAB - 0.002
    vid = lambda y, d: ST_V0 + (y - d - zz(ST_V0)) / lut                                  # läget där linjen d över nosarna når höjden y
    prism(ux(i, ST_U + 0.001), ux(i, ST_U + 0.031),
          [(vz(i, v), y) for v, y in ((ST_V0 - 0.025, F0 + 0.001), (ST_V0 - 0.025, zz(ST_V0) + 0.045), (vid(topp, 0.045), topp),
                                      (min(vid(topp, -0.27), e1), topp), (vid(F0 + 0.001, -0.27), F0 + 0.001))],
          "Trim", lods="012", col=None, tag="stair")
    for k in range(int((ST_V1 - ST_V0 - 0.1) / 0.12) + 1):
        v = ST_V0 + 0.087 + k * 0.12
        step = min(int((v - ST_V0) / TREAD), RISERS - 2)
        th = 0.045 if k == 0 else 0.022
        lbox(i, ru - th / 2, ru + th / 2, F0 + (step + 1) * RISE - 0.01, zz(v) + 0.89, v - th / 2, v + th / 2, "Trim",
             lods="0", col=None, tag="rail")
    # räcke runt trapphålet på plan 2
    bu = ST_U + 0.05
    lbox(i, bu - 0.025, bu + 0.025, F1 + 0.95, F1 + 1.0, WELL_V0 + 0.002, ST_V1, "Deck", lods="01", col=None, tag="rail")
    lbox(i, bu - 0.015, bu + 0.015, F1, F1 + 1.0, WELL_V0, ST_V1, "Trim", lods="", col="wood", tag="rail")
    for k in range(int((ST_V1 - WELL_V0 - 0.05) / 0.12) + 1):
        v = ST_V1 - 0.026 - k * 0.12
        th = 0.045 if k == 0 else 0.022
        lbox(i, bu - th / 2, bu + th / 2, F1 - 0.01, F1 + 0.96, v - th / 2, v + th / 2, "Trim", lods="0", col=None, tag="rail")

    # våtrum: kakel på väggarna (1 cm), klinker på golvet; golvsocklar i övriga rum, hallen och övre hallen
    rooms = [r[1:] for r in P.ROOMS] + [(0, 0.0, 2.34, 0.0, ST_V0 - 0.02, False), (1, 0.0, 2.34, ST_V1, D, False)]
    for lev, u0, u1, v0, v1, wet in rooms:
        F = (F0, F1)[lev]
        t, h, mat = (0.010, CEIL - 0.002, "Tile") if wet else (0.012, 0.08, "Trim")
        for side, c in (("u0", u0), ("u1", u1), ("v0", v0), ("v1", v1)):
            if side == "v1" and c == ST_V0 - 0.02 or side == "v0" and c == ST_V1:
                continue                      # ingen vägg där (hallen går vidare in i korridoren)
            hs = []
            for o in openings:
                if o["unit"] != i or o["level"] != lev:
                    continue
                lw = o["lwall"]
                pos = ("v", 0.0) if lw == "front" else ("v", D) if lw == "back" else lw
                if pos[0] == side[0] and abs(pos[1] - c) < 0.1:
                    hs.append(hole(o, grow=0.0 if wet or o["kind"].startswith("win") else 0.10, floor=0))
            a0, a1 = (v0, v1) if side[0] == "u" else (u0 + t, u1 - t)
            sg = 1 if side[1] == "0" else -1
            for a, b, ya, yb in pieces(a0, a1, F + 0.001, F + h, hs):
                if side[0] == "u":
                    lbox(i, c, c + sg * t, ya, yb, a, b, mat, lods="0", col=None, tag="clad")
                else:
                    lbox(i, a, b, ya, yb, c, c + sg * t, mat, lods="0", col=None, tag="clad")
        if wet:
            lbox(i, u0 + t, u1 - t, F - 0.01, F + 0.008, v0 + t, v1 - t, "Tile", lods="01", col=None, tag="clad")

    # tak: två fall, nockplåt, hängrännor, stuprör, skorsten och ventilationsrör
    x0, x1 = sorted((ux(i, L), ux(i, R)))
    rx0 = x0 - (OVER_G if i == 0 else 0)
    rx1 = x1 + (OVER_G if i == N - 1 else 0)
    ve = -T_EXT - OVER
    for sgn in (1, -1):
        def f(v):
            return vz(i, v if sgn > 0 else D - v)

        ue, uc = under(ve), under(VC)
        prism(rx0, rx1, [(f(ve), ue), (f(VC), uc), (f(VC), uc + ROOF_T), (f(ve), ue + ROOF_T)],
              ["Trim", "Trim", "Trim", "Roof", "Roof", "Trim"], col="roof", tag="roof")
        d = -sgn
        gy = ue + ROOF_T - 0.13
        box(rx0 + 0.01, rx1 - 0.01, gy, gy + 0.10, f(ve) + d * 0.004, f(ve) + d * 0.12, "Metal", col=None, tag="gutter")
        px, wv = ux(i, W + 0.02), -T_EXT - 0.10
        box(px - 0.04, px + 0.04, -0.05, under(wv) - 0.02, f(wv) - 0.04, f(wv) + 0.04, "Metal", lods="01", col=None, tag="gutter")
    ry = under(VC) + ROOF_T
    box(rx0 + 0.005, rx1 - 0.005, ry - 0.09, ry + 0.035, vz(i, VC) - 0.14, vz(i, VC) + 0.14, "Metal", col=None, tag="roof")
    lbox(i, 3.3, 3.9, TOP + 1.2, ry + 0.45, VC + 0.75, VC + 1.35, "Metal", col="metal", tag="chimney")
    lbox(i, 3.22, 3.98, ry + 0.449, ry + 0.52, VC + 0.67, VC + 1.43, "Metal", col="metal", tag="chimney")
    for u, v in ((4.9, D - 2.4), (5.6, 2.6)):
        lbox(i, u - 0.07, u + 0.07, under(v), under(v) + 0.95, v - 0.07, v + 0.07, "Metal", lods="01", col=None, tag="chimney")

    # utvändiga snickerier: foder runt öppningar, hörnbrädor, lockläkt på panelen
    c = 0.11
    for wall, face, d in (("front", -T_EXT, -1), ("back", D + T_EXT, 1)):
        keep = []
        for o in ops_of(i, wall):
            a, b, ya, yb = hole(o, floor=0)
            win = o["kind"].startswith("win")
            low = c if win else 0
            trims = [(a - c, a, ya - low, yb + c, 0.030), (b, b + c, ya - low, yb + c, 0.030), (a, b, yb, yb + c, 0.027)]
            if win:
                trims.append((a, b, ya - c, ya, 0.027))
                lbox(i, a - 0.13, b + 0.13, ya - c - 0.025, ya - c, face, face + d * 0.07, nob("Metal", 5 if d < 0 else 4), lods="0", col=None, tag="casing")
            for u0, u1, y0, y1, t in trims:
                lbox(i, u0, u1, y0, y1, face, face + d * t, nob("Trim", 5 if d < 0 else 4), lods="01", col=None, tag="casing")
            keep.append((a - c - 0.03, b + c + 0.03, ya - (c + 0.03 if win else 0.5), yb + c))
        for u0, u1 in ((L, L + 0.13), (R - 0.13, R)):
            lbox(i, u0, u1, F0 - 0.02, TOP - 0.03, face, face + d * 0.025, nob("Trim", 5 if d < 0 else 4), lods="01", col=None, tag="corner")
            keep.append((u0 - 0.03, u1 + 0.03, -9, 99))
        g0, g1 = sorted((ux(i, L), ux(i, R)))
        for k in range(math.ceil(g0 / 0.3), math.floor(g1 / 0.3) + 1):
            u = (k * 0.3 - P.CX[i]) * S[i] + W / 2
            hs = [(u - 1, u + 1, h[2], h[3]) for h in keep if h[0] < u < h[1]]
            for a, b, ya, yb in pieces(u - 0.0225, u + 0.0225, F0, TOP, hs):
                lbox(i, a, b, ya, yb, face, face + d * 0.022, nob(panel, 5 if d < 0 else 4), lods="0", col=None, tag="batten")
    # gavlar och synliga delar av de lägenhetsskiljande väggarna
    for x, d, j in ((x0, -1, i - 1), (x1, 1, i + 1)):
        za, zb = vz(i, -T_EXT), vz(i, D + T_EXT)
        spans = [(za, zb)] if not 0 <= j < N else \
            [s for s in ((za, vz(j, -T_EXT)), (vz(j, D + T_EXT), zb)) if s[1] - s[0] > 0.05]
        for a, b in spans:
            for e in (za, zb):
                if a <= e <= b:
                    c0, c1 = (e, e + 0.13) if e == za else (e - 0.13, e)
                    box(x, x + d * 0.025, F0 - 0.02, TOP + 0.02, c0, c1, nob("Trim", 1 if d < 0 else 0), lods="01", col=None, tag="corner")
            for k in range(math.ceil((a + 0.05) / 0.3), math.floor((b - 0.05) / 0.3) + 1):
                z = k * 0.3
                if z < za + 0.17 or z > zb - 0.17:
                    continue
                v = z - P.ZOFF[i]
                box(x, x + d * 0.022, F0, min(under(v - 0.0225), under(v + 0.0225)), z - 0.0225, z + 0.0225, nob(panel, 1 if d < 0 else 0),
                    lods="0", col=None, tag="batten")

    # entré: betongplatta med steg, skärmtak på två stolpar
    fv = -T_EXT
    lbox(i, 0.05, 2.25, -BURY, F0 - 0.02, fv - 1.75, fv, "Plinth", col="concrete", tag="porch")
    lbox(i, 0.25, 2.05, -BURY, 0.14, fv - 2.10, fv - 1.75, "Plinth", col="concrete", tag="porch")
    prism(ux(i, 0.10), ux(i, 2.20), [(vz(i, fv - 1.80), F0 + 2.72), (vz(i, fv), F0 + 2.95), (vz(i, fv), F0 + 3.07),
                                     (vz(i, fv - 1.80), F0 + 2.84)],
          ["Trim", "Trim", "Trim", "Trim", "Metal", "Trim"], col="metal", tag="canopy")
    for u in (0.16, 2.04):
        lbox(i, u, u + 0.10, F0 - 0.03, F0 + 2.75, fv - 1.70, fv - 1.60, "Trim", col="wood", tag="canopy")

    # altan i trä
    bv = D + T_EXT
    lbox(i, 0.0, W, -BURY, F0 - 0.03, bv, bv + 3.0, "Deck", col="wood", tag="deck")
    lbox(i, 3.7, 5.5, -BURY, 0.13, bv + 3.0, bv + 3.35, "Deck", lods="01", col="wood", tag="deck")

# insynsskydd mellan altanerna och längst ut
for b in range(N + 1):
    zs = [vz(j, D + T_EXT) for j in (b - 1, b) if 0 <= j < N]
    x = (b - N / 2) * P.PITCH_X + (0.20 if b == 0 else -0.25 if b == N else 0)
    z0, z1 = max(zs) + 0.05, max(zs) + 2.45
    for k in range(4):
        z = z0 + 0.05 + k * (z1 - z0 - 0.1) / 3
        box(x - 0.035, x + 0.035, 0.0, F0 + 1.72, z - 0.035, z + 0.035, "Deck", lods="01", col=None, tag="screen")
    for k in range(10):
        y = F0 + 0.02 + k * 0.17
        box(x + 0.035, x + 0.057, y, y + 0.15, z0, z1, "Deck", lods="0", col=None, tag="screen")
    box(x + 0.034, x + 0.056, F0 + 0.02, F0 + 1.70, z0 + 0.004, z1 - 0.004, "Deck", lods="12", col="wood", tag="screen")


# ------------------------------------------------------------------ mesh
def B(p):
    return (p[0], p[2], p[1])


TRA = {M + k for k in ("Deck", "PanelA", "PanelB", "PanelC", "PanelD")}


def uvs(pts, n, mat):
    """n = Enfusion-normal. Lodräta ytor: (vågrätt, höjd); lutande och plana: (x, längs fallet)."""
    s = UVM[mat]
    out = []
    for x, y, z in pts:
        if abs(n[1]) > 0.3:
            a, b = x, z / abs(n[1])
        else:
            a, b = (z if abs(n[0]) > abs(n[2]) else x), y
        if "Panel" in mat:
            a, b = b, a
        out.append((a / s, b / s))
    return out


def build(name, items, mats, gm=False):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    for s in items:
        mid = Vector(B([sum(p[k] for p in s.pts) / len(s.pts) for k in range(3)]))
        for f, m in zip(s.faces, s.mats):
            face = bm.faces.new([bm.verts.new(B(s.pts[k])) for k in f])
            face.normal_update()
            if face.normal.dot(face.calc_center_median() - mid) < 0:
                face.normal_flip()
            face.material_index = mats.index(GM[s.col] if gm else m)
            n = face.normal
            loops = list(face.loops)
            P, N = [(l.vert.co.x, l.vert.co.z, l.vert.co.y) for l in loops], (n.x, n.z, n.y)
            for l, uv in zip(loops, (virke.uv(s.pts, P, N, UVM[m]) if m in TRA else None) or uvs(P, N, m)):
                l[uvl].uv = uv
    bm.to_mesh(me)
    bm.free()
    return ob


def overlap(p, q, eps=0.005):
    """överlappar två konvexa polygoner i planet (separerande axlar)"""
    for poly in (p, q):
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            n = (y1 - y0, x0 - x1)
            ln = math.hypot(*n)
            if ln < 1e-6:
                continue
            a = [(x * n[0] + y * n[1]) / ln for x, y in p]
            b = [(x * n[0] + y * n[1]) / ln for x, y in q]
            if min(max(a), max(b)) - max(min(a), min(b)) < eps:
                return False
    return True


def coplanar(ob, tol=0.002):
    me = ob.data
    g = collections.defaultdict(list)
    for p in me.polygons:
        g[tuple(round(c, 3) + 0.0 for c in p.normal)].append((p.normal.dot(p.center), p))
    hits = []
    for key, it in g.items():
        it.sort(key=lambda t: t[0])
        ax = max(range(3), key=lambda k: abs(key[k]))
        kk = [k for k in range(3) if k != ax]
        pl = [[(me.vertices[v].co[kk[0]], me.vertices[v].co[kk[1]]) for v in p.vertices] for _, p in it]
        for a in range(len(it)):
            for b in range(a + 1, len(it)):
                if it[b][0] - it[a][0] > tol:
                    break
                if overlap(pl[a], pl[b]):
                    hits.append((me.materials[it[a][1].material_index].name[len(M):], me.materials[it[b][1].material_index].name[len(M):],
                                 tuple(round(v, 2) for v in B(it[a][1].center)), tuple(round(v, 2) for v in B(it[b][1].center)), B(key)))
    return hits


def blocked(lod):
    """solider som sticker in i en fönster- eller dörröppning (då döljs vanilla-fönstrets glas)"""
    bad = []
    for o in openings:
        hw = (T_PART if o["ax"] == "x" or o["wall"][0] == "v" else T_EXT) / 2 + 0.02
        a, u = (2, 0) if o["ax"] == "z" else (0, 2)
        pos = (o["x"], 0, o["z"])
        lo, hi = [0, o["y"] + 0.05, 0], [0, o["y"] + o["h"] - 0.05, 0]
        lo[u], hi[u] = pos[u] - o["w"] / 2 + 0.05, pos[u] + o["w"] / 2 - 0.05
        lo[a], hi[a] = pos[a] - hw, pos[a] + hw
        for s in solids:
            if lod in s.lods and all(min(p[k] for p in s.pts) < hi[k] and max(p[k] for p in s.pts) > lo[k] for k in range(3)):
                bad.append((o["unit"], o["kind"], o["wall"], s.tag))
    return bad


bpy.ops.wm.read_factory_settings(use_empty=True)
for lod in "012":
    items = [s for s in solids if lod in s.lods]
    ob = build(f"Radhus_LOD{lod}", items, VIS)
    h, bl = coplanar(ob), blocked(lod)
    print(f"LOD{lod}: {len(items)} solider, {sum(len(p.vertices) - 2 for p in ob.data.polygons)} trianglar, "
          f"i samma plan {len(h)}, blockerade hål {len(bl)}")
    for x in h[:40]:
        print("   CP", x)
    for x in bl[:10]:
        print("   HÅL", x)
col = [s for s in solids if s.col]
used = [GM[k] for k in GM if any(s.col == k for s in col)]
build("UTM_Radhus", col, used, gm=True)["usage"] = "Building"
build("UTM_Radhus_FireGeo", col, used, gm=True)["usage"] = "FireGeo"
for n, o in enumerate(openings, 1):
    if o["kind"] == "arch":
        continue
    x, y, z, w, h = o["x"], o["y"], o["z"], o["w"], o["h"]
    if o["ax"] == "z":
        q = [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y + h, z), (x - w / 2, y + h, z)]
    else:
        q = [(x, y, z - w / 2), (x, y, z + w / 2), (x, y + h, z + w / 2), (x, y + h, z - w / 2)]
    me = bpy.data.meshes.new(f"PRT_{n:02d}")
    me.from_pydata([B(p) for p in q], [], [(0, 1, 2, 3)])
    uvl = me.uv_layers.new(name="UVMap")
    for l, uv in zip(uvl.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l.uv = uv
    mt = PRT[o["kind"]]
    me.materials.append(bpy.data.materials.get(mt) or bpy.data.materials.new(mt))
    bpy.context.scene.collection.objects.link(bpy.data.objects.new(me.name, me))


def export(path, pred):
    for ob in bpy.context.scene.objects:
        ob.select_set(pred(ob.name))
    import os as _os, sys as _sys; _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "riktning")); import riktning  # noqa: E401,E702
    riktning.vrid_scen(path)                          # framsidan mot +Z (pilen), se tools/riktning/riktning.py
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH", "EMPTY"}, use_custom_props=True,
                             add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")


# ------------------------------------------------------------------ ruin
# Sockel, golv och lägenhetsskiljande väggar (brandväggar) står kvar som avbrutna skivor, panelväggarna som
# taggiga stumpar; ovanpå ligger rasmassor: brädor, reglar och takbitar.
rnd = random.Random(2004)
intact, solids = solids, []
for s in intact:
    lo = [min(p[k] for p in s.pts) for k in range(3)]
    hi = [max(p[k] for p in s.pts) for k in range(3)]
    if s.tag in ("slab0", "porch", "deck") or (s.tag in ("ext", "party") and hi[1] <= F0 + 1e-6):
        solids.append(s._replace(lods="012"))
        continue
    if s.tag not in ("ext", "party", "inner") or (s.tag == "inner" and lo[1] > F1 - 0.01):
        continue
    a = 0 if hi[0] - lo[0] > hi[2] - lo[2] else 2
    if min(hi[0] - lo[0], hi[2] - lo[2]) > 0.31:
        continue
    n = max(1, round((hi[a] - lo[a]) / 0.45))
    for k in range(n):
        t = (k + 0.5) / n
        base = 1.6 + 3.2 * math.sin(math.pi * t) if s.tag == "party" else 0.5 + 1.5 * abs(2 * t - 1) ** 2
        top = F0 + max(0.15, base + rnd.uniform(-0.45, 0.45))
        if top <= lo[1] + 0.05:
            continue
        b0, b1 = list(lo), list(hi)
        b0[a], b1[a] = lo[a] + (hi[a] - lo[a]) * k / n, lo[a] + (hi[a] - lo[a]) * (k + 1) / n
        b1[1] = min(hi[1], top)
        box(b0[0], b1[0], b0[1], b1[1], b0[2], b1[2], [m[len(M):] for m in s.mats], col=s.col, tag=s.tag)
for i in range(N):
    for k in range(3):                                   # låga högar (stympade pyramider) med bråte
        u, v = rnd.uniform(1.8, W - 1.8), 1.9 + k * 3.0 + rnd.uniform(-0.3, 0.3)
        a, b, h = rnd.uniform(1.3, 1.8), rnd.uniform(1.1, 1.5), rnd.uniform(0.45, 0.85)
        solid([(ux(i, u) + sx * a * q, F0 - 0.02 + (h if q < 1 else 0), vz(i, v) + sz * b * q)
               for q in (1, 0.45) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], QF, "Plinth", col="concrete", tag="debris")
        for _ in range(26):
            r, w = rnd.uniform(0, 1.5), rnd.uniform(0, 6.28)
            m, cm, dim = rnd.choice([("Panel" + "ABCD"[i], "wood", (rnd.uniform(0.9, 2.4), 0.03, 0.15)),
                                     ("Deck", "wood", (rnd.uniform(1.0, 3.2), 0.12, 0.06)),
                                     ("Trim", "wood", (rnd.uniform(0.6, 1.8), 0.03, 0.11)),
                                     ("Roof", "roof", (rnd.uniform(0.5, 1.3), 0.05, rnd.uniform(0.4, 0.9))),
                                     ("IntWall", "plaster", (rnd.uniform(0.4, 1.1), 0.05, rnd.uniform(0.4, 0.8)))])
            mid = Vector((ux(i, u) + r * math.cos(w), F0 + h * max(0.15, 1 - r / 1.9) + rnd.uniform(0, 0.18), vz(i, v) + r * math.sin(w)))
            e = Euler((rnd.uniform(-0.35, 0.35), rnd.uniform(0, 6.28), rnd.uniform(-0.45, 0.45)), "XYZ").to_matrix()
            solid([tuple(mid + e @ Vector((sx * dim[0] / 2, sy * dim[1] / 2, sz * dim[2] / 2)))
                   for sy in (-1, 1) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], QF, m,
                  lods="01" if dim[0] > 1.2 else "0", col=cm if dim[0] > 1.6 else None, tag="debris")
rs = solids
for lod in "012":
    ob = build(f"RadhusRuin_LOD{lod}", [s for s in rs if lod in s.lods], VIS)
    print(f"RUIN LOD{lod}: {sum(len(p.vertices) - 2 for p in ob.data.polygons)} trianglar")
rc = [s for s in rs if s.col]
used = [GM[k] for k in GM if any(s.col == k for s in rc)]
build("UTM_RadhusRuin", rc, used, gm=True)["usage"] = "Building"
build("UTM_RadhusRuin_FireGeo", rc, used, gm=True)["usage"] = "FireGeo"

Path(OUT_FBX).parent.mkdir(parents=True, exist_ok=True)
export(OUT_FBX, lambda n: "Ruin" not in n)
export(OUT_RUIN, lambda n: "Ruin" in n)
allp = [p for s in intact for p in s.pts]
json.dump({"openings": [{k: v for k, v in o.items() if k != "lwall"} for o in openings],
           "bounds": [[min(p[k] for p in allp) for k in range(3)], [max(p[k] for p in allp) for k in range(3)]]},
          open(OUT_JSON, "w", encoding="utf-8"), indent=1)
if len(argv) > 3:
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(argv[3]).resolve()))
print("RADHUS OK")
