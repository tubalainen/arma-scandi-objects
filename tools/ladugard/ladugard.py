r"""Traditionell svensk ladugård med brutet tak (mansardtak), i 2000-talsskick. Egen modell.

    blender.exe -b --factory-startup --python tools\ladugard\ladugard.py -- <ut.fbx> <ut.json> [bildprefix]

Enfusion-koordinater (x öst, y upp, z norr) -> Blender (x, z, y), uppmätt på lamellhuset. Söder (-z) = framsida.
  x -13..3   fähus: putsad bottenvåning med foderbord, båsrader, mjölkrum (SV) och foderkammare (NV); höskulle ovanpå
  x   3..13  loge: öppen till nock, 4 m port i söder och norr (genomkörning), trappa upp till skullen
Alla öppningar är riktiga hål i samtliga LOD:er; fönster och dörrar är vanilla-barn (gen_ladugard.py).
Inga BOXVOL ("Build failed" i Workbench), inga sockets.
"""
import collections
import json
import math
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT_FBX, OUT_JSON = argv[0], argv[1]
PREV = argv[2] if len(argv) > 2 else None

# ---------------------------------------------------------------- mått
L, D, T = 26.0, 10.0, 0.30
X0, X1, Z0, Z1 = -L / 2, L / 2, -D / 2, D / 2
XI0, XI1, ZI0, ZI1 = X0 + T, X1 - T, Z0 + T, Z1 - T
F0, BURY = 0.15, 0.5
CEIL, LOFT = 2.95, 3.20              # undertak i fähuset, skullens golv
WT = 4.90                            # långväggens krön
XP, XPT = 3.0, 0.20                  # vägg fähus/loge
KZ = 3.40                            # takets brytpunkt
P1, P2 = math.radians(60), math.radians(28)
EAVE, GABLE_OH, RTH = 0.30, 0.35, 0.18
U_WALL = WT - 0.02                   # takets undersida vid väggens utsida
U_KNEE = U_WALL + (Z1 - KZ) * math.tan(P1)
U_RIDGE = U_KNEE + KZ * math.tan(P2)

PANEL, PLASTER, TRIM, PLINTH, ROOF = "SO_Ladu_Panel", "SO_Ladu_Plaster", "SO_Ladu_Trim", "SO_Ladu_Plinth", "SO_Ladu_Roof"
RAW, BEAM, FLOOR, LOFTM, METAL = "SO_Ladu_Raw", "SO_Ladu_Beam", "SO_Ladu_Floor", "SO_Ladu_Loft", "SO_Ladu_Metal"
VIS = [PANEL, PLASTER, TRIM, PLINTH, ROOF, RAW, BEAM, FLOOR, LOFTM, METAL]
VERT = {PANEL, RAW}                  # stående panel: brädtexturen ligger vågrätt, så u/v byts på väggar
GM = {"concrete": "concrete_1A05231C3FD1627A", "roof": "tiles_roof_075A6208C03D9D6E",
      "floor": "wood_floor_C727F17C8DD315A7", "metal": "metal_CE9253778DD8FBDE", "wood": "wood_EA270CE454C419FD"}
PRT = {"window": "PRT_130x142_A_EM_32EEDB65CD635FAA", "door_ext": "PRT_DOOR_EXT_A_EM_85F26F5A188BEBB9",
       "door_int": "PRT_DOOR_INT_A_8E55D99EDC035CEA"}


def B(p):
    return (p[0], p[2], p[1])


# ---------------------------------------------------------------- takprofil
def prof(d):
    """Profil parallell med takets undersida, d meter utåt: (knä z, knä y, nock y) och höjdfunktion."""
    # nedre fallet: y = U_WALL + (Z1 - z) tan P1 + d / cos P1; övre: y = U_RIDGE - z tan P2 + d / cos P2
    a1, a2 = U_WALL + Z1 * math.tan(P1) + d / math.cos(P1), U_RIDGE + d / math.cos(P2)
    kz = (a1 - a2) / (math.tan(P1) - math.tan(P2))
    return kz, lambda z: min(a1 - abs(z) * math.tan(P1), a2 - abs(z) * math.tan(P2))


def under(z):
    return prof(0)[1](z)


# ---------------------------------------------------------------- behållare
# del: (hörn[8], material[6]: x-,x+,y-,y+,z-,z+ , lod-nivå (högsta LOD där den syns), grupp)
parts, cols = [], []


def hx(P, mats, lod=2, col="wood", tag=""):
    """P: 8 hörn, 0-3 under (x0z0, x1z0, x1z1, x0z1), 4-7 över i samma ordning."""
    m = [mats] * 6 if isinstance(mats, str) else mats
    if lod is not None:
        parts.append((P, m, lod, tag))
    if col:
        cols.append((P, GM[col], tag))


def box(x0, x1, y0, y1, z0, z1, mats, lod=2, col="wood", tag=""):
    if min(x1 - x0, y1 - y0, z1 - z0) < 1e-4:
        return
    hx([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1),
        (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], mats, lod, col, tag)


def slope(x0, x1, z0, z1, lo, hi, mats, lod=2, col="wood", tag=""):
    """Låda vars under- och överkant lutar längs z: lo = (y vid z0, y vid z1)."""
    hx([(x0, lo[0], z0), (x1, lo[0], z0), (x1, lo[1], z1), (x0, lo[1], z1),
        (x0, hi[0], z0), (x1, hi[0], z0), (x1, hi[1], z1), (x0, hi[1], z1)], mats, lod, col, tag)


def along_roof(x0, x1, d0, d1, zmax, mats, lod=2, col="wood", tag="tak"):
    """Skiva som följer det brutna taket mellan profilavstånden d0 och d1, från takfot till takfot."""
    k0, f0 = prof(d0)
    k1, f1 = prof(d1)
    for s in (-1, 1):
        # sneda skarvar i knäet (gering) så att skivorna möts utan överlapp
        for (a0, a1), (b0, b1) in (((zmax, zmax), (k0, k1)), ((k0, k1), (0, 0))):
            Q = [(x0, f0(a0), s * a0), (x1, f0(a0), s * a0), (x1, f0(b0), s * b0), (x0, f0(b0), s * b0),
                 (x0, f1(a1), s * a1), (x1, f1(a1), s * a1), (x1, f1(b1), s * b1), (x0, f1(b1), s * b1)]
            m = list(mats) if isinstance(mats, list) else [mats] * 6
            m[5] = None                                    # skarvytorna (knä, nock) ritas inte
            if a0 == k0:
                m[4] = None
            hx(Q, m, lod, col, tag)


# ---------------------------------------------------------------- öppningar
openings = []


def add(kind, model, wall, u, y, w, h, yaw):
    c = {"front": Z0 + T / 2, "back": Z1 - T / 2, "left": X0 + T / 2, "right": X1 - T / 2}.get(wall)
    if wall[0] == "x":
        c = float(wall[1:])
    ax = "x" if wall in ("front", "back") else "z"
    openings.append({"kind": kind, "model": model, "wall": wall, "axis": ax, "u": u, "c": c, "y": y, "w": w, "h": h, "yaw": yaw,
                     "t": T if wall[0] != "x" else 0.12 if wall != "x3.0" else XPT})


SILL = F0 + 1.30
for wall, xs in (("front", (-11.0, -6.0, -4.0, -2.0, 0.0)), ("back", (-11.0, -8.0, -6.0, -4.0, -2.0, 0.0))):
    for x in xs:
        add("window", "w72", wall, x, SILL, 1.30, 0.72, 0 if wall == "front" else 180)
for wall, yaw in (("left", 90), ("right", 270)):
    for z in (-2.8, 2.8):
        add("window", "w72", wall, z, SILL, 1.30, 0.72, yaw)
    for z in (-1.4, 1.4):
        add("window", "w142", wall, z, 5.0, 1.30, 1.42, yaw)
    add("window", "w72", wall, 0.0, 7.85, 1.30, 0.72, yaw)
# dörrar: DoorSet öppnar mot sin lokala +Z (yaw = kompassriktning): ytterdörrar och portar slår utåt
add("door_ext", "door", "front", -8.35, F0, 1.42, 2.45, 180)
add("door_ext", "dgate", "left", 0.0, F0, 2.02, 2.45, 270)       # djurens port: två meter bred pardörr (ärende 53)
GATE_X = 8.0
add("door_ext", "gate", "front", GATE_X, F0, 4.30, 3.98, 180)
add("door_ext", "gate", "back", GATE_X, F0, 4.30, 3.98, 0)
add("door_int", "idoor", "x3.0", -2.6, F0, 1.42, 2.45, 270)      # fähus -> loge: gen_ladugard.py vänder bladet så att det slår in på logen, bakom trappans fot
add("door_int", "idoor", "x-9.3", -2.8, F0, 1.42, 2.45, 270)     # mjölkrum, slår in i rummet
add("door_int", "idoor", "x-9.3", 2.8, F0, 1.42, 2.45, 270)      # foderkammare
ops = lambda w: [o for o in openings if o["wall"] == w]        # noqa: E731


def holes(os_):
    return [(o["u"] - o["w"] / 2, o["u"] + o["w"] / 2, o["y"] - (0.01 if o["kind"] != "window" else 0), o["y"] + o["h"]) for o in os_]


def wall(axis, c, t, u0, u1, v0, v1, os_, outm, inm, out, edge=None, lod=2, col="wood", top=None, extra=()):
    """Vägg med hål. out = -1/+1: utsidans tecken på normalaxeln. top(u) = lutande överkant."""
    hs = holes(os_)
    cuts = sorted({u0, u1, *[e for e in extra if u0 < e < u1], *[x for h in hs for x in h[:2] if u0 < x < u1]})
    edge = edge or inm
    for a, b in zip(cuts, cuts[1:]):
        m_ = (a + b) / 2
        cur = v0
        spans = []
        for h0, h1 in sorted((h[2], h[3]) for h in hs if h[0] <= m_ <= h[1]):
            h0, h1 = min(max(h0, v0), v1), min(max(h1, v0), v1)
            if h0 > cur:
                spans.append((cur, h0, False))
            cur = max(cur, h1)
        if cur < v1:
            spans.append((cur, v1, True))
        for lo, hi, last in spans:
            ya, yb = (top(a), top(b)) if (top and last) else (hi, hi)
            n0, n1 = c - t / 2, c + t / 2
            nm = [inm, outm] if out > 0 else [outm, inm]
            if axis == "x":
                P = [(a, lo, n0), (b, lo, n0), (b, lo, n1), (a, lo, n1), (a, ya, n0), (b, yb, n0), (b, yb, n1), (a, ya, n1)]
                M = [edge, edge, edge, edge] + nm
            else:
                P = [(n0, lo, a), (n1, lo, a), (n1, lo, b), (n0, lo, b), (n0, ya, a), (n1, ya, a), (n1, yb, b), (n0, yb, b)]
                M = nm + [edge] * 4
            hx(P, M, lod, col, "vagg")


# ---------------------------------------------------------------- ytterväggar
for w, c, out in (("front", Z0 + T / 2, -1), ("back", Z1 - T / 2, 1)):
    o = ops(w)
    wall("x", c, T, X0, X1, -BURY, F0, o, PLINTH, PLINTH, out, col="concrete")
    wall("x", c, T, X0, XP, F0, CEIL, o, PLASTER, PLASTER, out, col="concrete")
    wall("x", c, T, XP, X1, F0, CEIL, o, PANEL, RAW, out, edge=TRIM)
    wall("x", c, T, X0, X1, CEIL, WT, o, PANEL, RAW, out, edge=TRIM)
for w, c, out in (("left", X0 + T / 2, -1), ("right", X1 - T / 2, 1)):
    o = ops(w)
    wall("z", c, T, ZI0, ZI1, -BURY, F0, o, PLINTH, PLINTH, out, col="concrete")
    west = w == "left"
    wall("z", c, T, ZI0, ZI1, F0, CEIL, o, PLASTER if west else PANEL, PLASTER if west else RAW, out,
         edge=PLASTER if west else TRIM, col="concrete" if west else "wood")
    wall("z", c, T, ZI0, ZI1, CEIL, WT, o, PANEL, RAW, out, edge=TRIM)
    # gavelspets: överkanten följer takets undersida och går 5 cm in i takskivan
    wall("z", c, T, Z0, Z1, WT, 99, o, PANEL, RAW, out, edge=TRIM, top=lambda z: under(z) + 0.05, extra=(-KZ, 0, KZ))

# ---------------------------------------------------------------- golv, bjälklag, innerväggar
box(XI0, XI1, F0 - 0.5, F0, ZI0, ZI1, FLOOR, col="concrete", tag="golv")
box(XI0, XP + XPT / 2 + 0.02, CEIL, LOFT, ZI0, ZI1, [RAW, RAW, PLASTER, LOFTM, RAW, RAW], col="floor", tag="golv")
wall("z", XP, XPT, ZI0, ZI1, F0, CEIL, ops("x3.0"), RAW, PLASTER, 1, edge=BEAM)
XR = -9.3
wall("z", XR, 0.12, ZI0, -1.06, F0, CEIL, ops("x-9.3"), PLASTER, PLASTER, 1, col="concrete")
wall("z", XR, 0.12, 1.06, ZI1, F0, CEIL, ops("x-9.3"), PLASTER, PLASTER, 1, col="concrete")
for s in (-1, 1):
    a, b = sorted((s * 1.06, s * 1.18))
    box(XI0, XR - 0.06, F0, CEIL, a, b, PLASTER, col="concrete", tag="vagg")

# ---------------------------------------------------------------- bås
SX0, NB, BW = -7.5, 8, 1.125
SX1 = SX0 + NB * BW
for s in (-1, 1):
    zz = lambda a, b: sorted((s * a, s * b))              # noqa: E731
    box(SX0, SX1, F0, F0 + 0.06, *zz(1.66, 3.35), FLOOR, 1, "concrete", "bas")
    box(SX0, SX1, F0, F0 + 0.012, *zz(3.40, 3.76), METAL, 1, None)                       # gödselgaller
    # foderbord i golvnivå framför båsen: gjuten platta, låg kant mot gången och högre mot djuren (ärende 53, i stället för hoar på ben)
    box(SX0, SX1, F0, F0 + 0.05, *zz(1.08, 1.54), FLOOR, 1, "concrete", "bas")
    box(SX0, SX1, F0, F0 + 0.10, *zz(1.00, 1.08), FLOOR, 1, "concrete", "bas")
    box(SX0, SX1, F0, F0 + 0.22, *zz(1.54, 1.63), FLOOR, 1, "concrete", "bas")
    box(-9.2, XP - XPT / 2, CEIL - 0.18, CEIL, *zz(1.62, 1.78), BEAM, 1, None)           # bärlina
    for k in range(NB + 1):
        x = SX0 + k * BW
        if k % 4 == 0:
            box(x - 0.06, x + 0.06, F0 + 0.02, CEIL - 0.18, *zz(1.64, 1.76), METAL, 1, "metal", "bas")
        else:
            box(x - 0.02, x + 0.02, F0 + 0.02, F0 + 1.15, *zz(1.68, 1.72), METAL, 0, None)
        box(x - 0.02, x + 0.02, F0 + 0.02, F0 + 1.00, *zz(2.86, 2.90), METAL, 0, None)
        for y in (0.55, 0.95):
            box(x - 0.017, x + 0.017, F0 + y - 0.017, F0 + y + 0.017, *zz(1.72, 2.86), METAL, 0, None)
        if k % 4:
            box(x - 0.02, x + 0.02, F0, F0 + 1.1, *zz(1.68, 2.90), METAL, None, "metal", "bas")
        else:
            box(x - 0.02, x + 0.02, F0, F0 + 1.0, *zz(1.76, 2.90), METAL, None, "metal", "bas")
    for k in range(NB):                                   # nackbom mellan stolparna
        a, b = SX0 + k * BW, SX0 + (k + 1) * BW
        box(a + (0.06 if k % 4 == 0 else 0.02), b - (0.06 if (k + 1) % 4 == 0 else 0.02), F0 + 1.08, F0 + 1.115, *zz(1.683, 1.717), METAL, 0, None)

# ---------------------------------------------------------------- trappa loge -> skulle, räcken
STX0, STX1, STZ0, STZ1 = 3.16, 4.20, -1.50, 2.90
N = 15
rise, run = (LOFT - F0) / N, (STZ1 - STZ0) / N
for k in range(N - 1):
    y = F0 + (k + 1) * rise
    box(STX0 + 0.05, STX1 - 0.05, y - 0.045, y, STZ0 + k * run - 0.02, STZ0 + (k + 1) * run, LOFTM, 1, None)
for xa in (STX0, STX1 - 0.05):
    slope(xa, xa + 0.05, STZ0, STZ1 - 0.002, (F0, LOFT - 0.28), (F0 + 0.24, LOFT - 0.002), BEAM, 1, None)
slope(STX0, STX1, STZ0 - run * 0.5, STZ1, (F0 - 0.2, LOFT - 0.25), (F0, LOFT), LOFTM, None, "floor", "trappa")
box(XP + XPT / 2 + 0.02, STX1, LOFT - 0.2, LOFT, STZ1, ZI1, [RAW, RAW, RAW, LOFTM, RAW, RAW], 2, "floor", "avsats")
for z in (STZ1 + 0.06, ZI1 - 0.18):
    box(STX1 - 0.13, STX1 - 0.01, F0, LOFT - 0.2, z, z + 0.12, BEAM, 1, "wood", "stolpe")
RH = 1.0


def rail_flat(axis, c, u0, u1, y):
    """Vågrätt räcke med spjälor var 12 cm, överliggare och kollider."""
    def bx(a, b, y0, y1, t, mat, lod, col, tag=""):
        if axis == "z":
            box(c - t / 2, c + t / 2, y0, y1, a, b, mat, lod, col, tag)
        else:
            box(a, b, y0, y1, c - t / 2, c + t / 2, mat, lod, col, tag)
    bx(u0, u1, y + RH - 0.05, y + RH, 0.09, BEAM, 1, None)
    bx(u0, u1, y + 0.08, y + 0.13, 0.05, BEAM, 1, None)
    n = int((u1 - u0) / 0.125)
    for i in range(n + 1):
        u = u0 + 0.02 + i * (u1 - u0 - 0.04) / n
        bx(u - 0.015, u + 0.015, y + 0.13, y + RH - 0.05, 0.03, RAW, 0, None)
    bx(u0, u1, y + 0.001, y + RH, 0.05, BEAM, None, "wood", "racke")


rail_flat("z", 3.06, ZI0 + 0.01, STZ1 - 0.01, LOFT)           # skullens kant mot logen, öppen bara vid avsatsen
rail_flat("z", STX1 - 0.05, STZ1 + 0.02, ZI1 - 0.01, LOFT)    # avsatsens yttersida
rx = STX1 - 0.05
sy = lambda z: F0 + (z - STZ0) / (STZ1 - STZ0) * (LOFT - F0)  # noqa: E731
slope(rx - 0.04, rx + 0.04, STZ0, STZ1, (sy(STZ0) + 0.95, sy(STZ1) + 0.95), (sy(STZ0) + 1.0, sy(STZ1) + 1.0), BEAM, 1, None)
slope(rx - 0.025, rx + 0.025, STZ0, STZ1, (sy(STZ0) + 0.2, sy(STZ1)), (sy(STZ0) + 1.0, sy(STZ1) + 1.0), BEAM, None, "wood", "racke")
for i in range(36):
    z = STZ0 + 0.052 + i * (STZ1 - STZ0 - 0.09) / 35
    box(rx - 0.013, rx + 0.013, sy(z) + 0.113, sy(z) + 0.965, z - 0.013, z + 0.013, RAW, 0, None)

# ---------------------------------------------------------------- stomme: stolpar, bindbjälkar, takstolar
FRAMES = [(-10.0, LOFT), (-5.5, LOFT), (-1.0, LOFT), (4.9, F0), (11.4, F0)]
for x, y0 in FRAMES:
    for s in (-1, 1):
        a, b = sorted((s * 3.15, s * 3.33))
        box(x - 0.09, x + 0.09, y0, 7.10, a, b, BEAM, 2, "wood", "stolpe")
    box(x - 0.08, x + 0.08, 7.10, 7.30, -3.46, 3.46, BEAM, 2, "wood", "")
for i in range(13):
    x = XI0 + 0.45 + i * (XI1 - XI0 - 0.9) / 12
    along_roof(x - 0.05, x + 0.05, -0.15, -0.004, ZI1 - 0.02, BEAM, 1, None)

# ---------------------------------------------------------------- tak, vindskivor, nock, ventilationshuvar
along_roof(X0 - GABLE_OH, X1 + GABLE_OH, 0, RTH, Z1 + EAVE, [TRIM, TRIM, RAW, ROOF, TRIM, TRIM], 2, "roof")
for xa in (X0 - GABLE_OH - 0.04, X1 + GABLE_OH + 0.01):
    along_roof(xa, xa + 0.03, -0.06, RTH + 0.03, Z1 + EAVE + 0.02, TRIM, 2, None)
yr = prof(RTH)[1](0)
half = lambda m, s: [m] * 4 + ([m, None] if s < 0 else [None, m])       # noqa: E731  halva vid nocken utan mittyta
for s in (-1, 1):                                          # nockpannor
    f = prof(RTH)[1]
    a, b = sorted((0.0, s * 0.16))
    slope(X0 - GABLE_OH - 0.03, X1 + GABLE_OH + 0.03, a, b, (f(a) - 0.03, f(b) - 0.03), (f(a) + 0.045, f(b) + 0.045), half(ROOF, s), 2, None)
for cx in (-8.0, 0.0):
    for s in (-1, 1):
        a, b = sorted((0.0, s * 0.45))
        slope(cx - 0.45, cx + 0.45, a, b, (under(a) + 0.1, under(b) + 0.1), (yr + 0.75, yr + 0.75), half(PANEL, s), 2, "wood", "tak")
        slope(cx - 0.62, cx + 0.62, *sorted((0.0, s * 0.62)), *(lambda t: (tuple(v - 0.05 for v in t), t))(
            (yr + 0.80, yr + 1.02) if s < 0 else (yr + 1.02, yr + 0.80)), half(METAL, s), 2, "metal", "tak")

# ---------------------------------------------------------------- snickerier utvändigt (3 cm utanpå panelen)
def out_board(w, u0, u1, y0, y1, d=0.03, mat=TRIM):
    if w in ("front", "back"):
        a, b = (Z0 - d, Z0) if w == "front" else (Z1, Z1 + d)
        box(u0, u1, y0, y1, a, b, mat, 2, None)
    else:
        a, b = (X0 - d, X0) if w == "left" else (X1, X1 + d)
        box(a, b, y0, y1, u0, u1, mat, 2, None)


for o in openings:
    if o["axis"] == "z" and o["wall"][0] == "x":
        continue
    onpanel = o["y"] > CEIL or (o["u"] > XP if o["axis"] == "x" else o["wall"] == "right")
    if not onpanel:
        if o["kind"] == "window":                          # putsad vägg: bara ett fönsterbleck
            out_board(o["wall"], o["u"] - 0.70, o["u"] + 0.70, o["y"] - 0.04, o["y"], 0.05, METAL)
        continue
    a, b, y0, y1, w = o["u"] - o["w"] / 2, o["u"] + o["w"] / 2, o["y"], o["y"] + o["h"], 0.12
    lo = y0 if o["kind"] != "window" else y0 - w
    out_board(o["wall"], a - w, a, lo, y1 + w)
    out_board(o["wall"], b, b + w, lo, y1 + w)
    out_board(o["wall"], a, b, y1, y1 + w, 0.028)
    if o["kind"] == "window":
        out_board(o["wall"], a, b, y0 - w, y0, 0.028)
for w in ("front", "back"):
    out_board(w, X0 - 0.045, XP + 0.075, CEIL - 0.06, CEIL + 0.06, 0.045)            # vattbräda puts/panel
    out_board(w, XP - 0.075, XP + 0.075, F0, CEIL - 0.06, 0.03)
    out_board(w, X0 - 0.03, X0 + 0.15, CEIL + 0.06, WT - 0.42)                       # hörnbräder (slutar under takfoten)
    out_board(w, X1 - 0.15, X1 + 0.03, F0, WT - 0.42)
out_board("left", Z0, Z1, CEIL - 0.06, CEIL + 0.06, 0.044)
for s in (-1, 1):
    out_board("left", *sorted((s * 5.0, s * 4.85)), CEIL + 0.06, WT - 0.05, 0.029)
    out_board("right", *sorted((s * 5.0, s * 4.85)), F0, WT - 0.05, 0.029)

# ramper utanför dörrar och portar (0.15 m ned till mark, inga trösklar)
for o in openings:
    if o["kind"] != "door_ext":
        continue
    h, ln = o["w"] / 2 + 0.25, 2.2 if o["model"] == "gate" else 1.5
    s = -1 if o["c"] < 0 else 1
    e = {"front": Z0, "back": Z1, "left": X0}[o["wall"]] + s * 0.05
    P = []
    for y_near, y_far in ((-BURY, -BURY), (F0 - 0.01, -0.03)):
        for du, far in ((-h, 0), (h, 0), (h, 1), (-h, 1)):
            n = e + s * ln * far
            y = y_far if far else y_near
            P.append((o["u"] + du, y, n) if o["axis"] == "x" else (n, y, o["u"] + du))
    hx(P, PLINTH, 2, "concrete", "ramp")

# ---------------------------------------------------------------- mesh
QUADS = [(0, 3, 7, 4), (1, 2, 6, 5), (0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7)]     # x- x+ y- y+ z- z+


def newell(pts):
    n = Vector((0, 0, 0))
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        n += Vector(((p[1] - q[1]) * (p[2] + q[2]), (p[2] - q[2]) * (p[0] + q[0]), (p[0] - q[0]) * (p[1] + q[1])))
    return n


def uvs(pts, mat, axis=None):
    """1 UV-enhet = 2 m. Tak: v längs fallet. Stående panel: texturens bräder (vågräta) vrids."""
    n = newell(pts).normalized()
    out = []
    for x, y, z in pts:
        if abs(n.x) > 0.7:
            u, v = z, y
        elif abs(n.y) > 0.9:
            u, v = x, z
        else:
            t = Vector((0, abs(n.z), -n.y if n.z > 0 else n.y)).normalized()
            u, v = x, y * t.y + z * t.z
        if mat in VERT and abs(n.y) < 0.9:
            u, v = v, u
        elif mat == BEAM and axis is not None:                 # ådringen längs stolpen/bjälken
            if (abs(n.y) > 0.9 and axis == 2) or (abs(n.y) <= 0.9 and axis == 1):
                u, v = v, u
        out.append((u / 2.0, v / 2.0))
    return out


# ---------------------------------------------------------------- UV 2: en gemensam atlas för smutsmaskerna
TEXN = 2048


def frame(pts):
    """Ytans egna axlar (vågrät u, uppåt v) och dess rektangel i meter."""
    n = newell(pts).normalized()
    if abs(n.y) > 0.99:
        a, b = Vector((1, 0, 0)), Vector((0, 0, 1))
    else:
        a = Vector((0, 1, 0)).cross(n).normalized()
        b = n.cross(a)
    us, vs = [Vector(p).dot(a) for p in pts], [Vector(p).dot(b) for p in pts]
    return n, a, b, min(us), max(us), min(vs), max(vs)


def face_list():
    for i, (P, M, l, t) in enumerate(parts):
        for j, q in enumerate(QUADS if len(P) == 8 else [tuple(range(len(P)))]):
            m = M if isinstance(M, str) else M[j]
            pts = [P[k] for k in q]
            if m is not None and newell(pts).length >= 1e-7:
                yield (i, j), m, t, P, pts


def pack():
    """Hyllpackning av alla ytor; samma ruta för samma yta i varje LOD. Ger {nyckel: (x, y, w, h i px)} och px/m."""
    F = [(k, frame(pts)) for k, _, _, _, pts in face_list()]
    lo, hi = 5.0, 80.0
    best = None
    while hi - lo > 0.25:
        d = (lo + hi) / 2
        R = sorted(((max(2, math.ceil((f[4] - f[3]) * d) + 1), max(2, math.ceil((f[6] - f[5]) * d) + 1), k) for k, f in F),
                   key=lambda t: (-min(t[0], t[1]), -max(t[0], t[1])))
        x = y = sh = 0
        out = {}
        for w, h, k in R:
            rotd = h > w                                       # långsidan vågrätt
            pw, ph = (h, w) if rotd else (w, h)
            pw, ph = pw + 4, ph + 4
            if x + pw > TEXN:
                x, y, sh = 0, y + sh, 0
            if pw > TEXN or y + ph > TEXN:
                out = None
                break
            out[k] = (x + 2, y + 2, pw - 4, ph - 4, rotd)
            x, sh = x + pw, max(sh, ph)
        if out:
            best, lo = (out, d), d
        else:
            hi = d
    return best


def uv2(key, pts):
    x, y, w, h, rotd = ATLAS[key]
    n, a, b, u0, u1, v0, v1 = frame(pts)
    out = []
    for p in pts:
        s_, t_ = (Vector(p).dot(a) - u0) / max(u1 - u0, 1e-6), (Vector(p).dot(b) - v0) / max(v1 - v0, 1e-6)
        if rotd:
            s_, t_ = t_, s_
        out.append(((x + 0.5 + s_ * (w - 1)) / TEXN, (y + 0.5 + t_ * (h - 1)) / TEXN))
    return out


def bake(ob, path):
    """Läge, normal, material och skymning (AO) per texel -> npz för masker.py. Rad 0 = v 0."""
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    tree = BVHTree.FromBMesh(bm)
    pos = np.zeros((TEXN, TEXN, 3), np.float32)
    nor = np.zeros((TEXN, TEXN, 3), np.int8)
    mat = np.full((TEXN, TEXN), 255, np.uint8)
    ao = np.zeros((TEXN, TEXN), np.float32)
    dirs = []
    for i in range(24):                                        # jämnt spridda strålar över halvklotet
        r, f = math.sqrt((i + .5) / 24), i * 2.39996
        dirs.append((r * math.cos(f), r * math.sin(f), math.sqrt(1 - r * r)))
    for key, m, tag, P, pts in face_list():
        x, y, w, h, rotd = ATLAS[key]
        n, a, b, u0, u1, v0, v1 = frame(pts)
        cen = Vector([sum(p[k] for p in P) / len(P) for k in range(3)])
        if len(P) == 8 and n.dot(sum((Vector(p) for p in pts), Vector()) / len(pts) - cen) < 0:
            n = -n
        # lådans ytor vänds utåt i mesh(); plana ytor behåller sin riktning (B() speglar, därav minus)
        elif len(P) != 8:
            n = -n if FLIP_FLAT else n
        d0 = Vector(pts[0]).dot(n)
        S, T_ = np.meshgrid((np.arange(-2, w + 2)) / max(w - 1, 1), (np.arange(-2, h + 2)) / max(h - 1, 1))
        if rotd:
            S, T_ = T_, S
        uu, vv = u0 + S * (u1 - u0), v0 + T_ * (v1 - v0)
        xyz = sum(np.multiply.outer(c, np.array(e)) for c, e in ((uu, a), (vv, b), (np.full_like(uu, d0), n)))
        sl = (slice(y - 2, y + h + 2), slice(x - 2, x + w + 2))
        pos[sl], mat[sl] = xyz, VIS.index(m)
        nor[sl] = np.round(np.array(n) * 127)
        gu, gv = max(2, min(60, int((u1 - u0) / .25) + 1)), max(2, min(40, int((v1 - v0) / .25) + 1))
        G = np.zeros((gv, gu), np.float32)
        t1 = a
        t2 = n.cross(a)
        for i in range(gv):
            for j in range(gu):
                o = a * (u0 + (u1 - u0) * (.03 + .94 * j / (gu - 1))) + b * (v0 + (v1 - v0) * (.03 + .94 * i / (gv - 1))) + n * (d0 + .01)
                occ = 0.0
                for dx, dy, dz in dirs:
                    hit = tree.ray_cast(Vector(B(o)), Vector(B(t1 * dx + t2 * dy + n * dz)), 1.0)
                    if hit[0] is not None:
                        occ += 1 - hit[3]
                G[i, j] = occ / 24
        fi, fj = np.clip(T_, 0, 1) * (gv - 1), np.clip(S, 0, 1) * (gu - 1)
        i0, j0 = np.minimum(fi.astype(int), gv - 2), np.minimum(fj.astype(int), gu - 2)
        a_, b_ = fi - i0, fj - j0
        ao[sl] = (G[i0, j0] * (1 - a_) * (1 - b_) + G[i0 + 1, j0] * a_ * (1 - b_) + G[i0, j0 + 1] * (1 - a_) * b_ + G[i0 + 1, j0 + 1] * a_ * b_)
    bm.free()
    np.savez(path, pos=pos, nor=nor, mat=mat, ao=ao, names=np.array(VIS))


FLIP_FLAT = False


def mesh(name, items, mats, double=False, keys=None):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("UVMap")
    lay2 = bm.loops.layers.uv.new("UVMap2") if keys else None
    lay = bm.loops.layers.uv["UVMap"]
    for ii, (P, M) in enumerate(items):
        ext = [max(p[k] for p in P) - min(p[k] for p in P) for k in range(3)]
        axis = ext.index(max(ext)) if len(P) == 8 else None
        faces = QUADS if len(P) == 8 else [tuple(range(len(P)))]
        cen = Vector(B([sum(p[k] for p in P) / len(P) for k in range(3)]))
        for i, q in enumerate(faces):
            pts = [P[j] for j in q]
            if newell(pts).length < 1e-7:
                continue
            m = M if isinstance(M, str) else M[i]
            if m is None:
                continue
            f = bm.faces.new([bm.verts.new(B(p)) for p in pts])
            f.material_index = mats.index(m)
            for lp, uv in zip(f.loops, uvs(pts, m, axis)):
                lp[lay].uv = uv
            if keys:
                for lp, uv in zip(f.loops, uv2((keys[ii], i), pts)):
                    lp[lay2].uv = uv
            f.normal_update()
            if len(P) == 8 and f.normal.dot(f.calc_center_median() - cen) < 0:
                f.normal_flip()
    bm.to_mesh(me)
    bm.free()
    me.validate()
    return ob


def coplanar(ob, tol=0.002):
    """Överlappande ytor i samma plan med samma riktning (= flimmer), med yttest på polygonernas överlapp."""
    me, g, hits = ob.data, collections.defaultdict(list), []
    for p in me.polygons:
        if p.area > 1e-5:
            g[tuple(round(c, 2) for c in p.normal)].append((p.normal.dot(p.center), p))
    from mathutils.geometry import intersect_point_line  # noqa: F401
    for it in g.values():
        it.sort(key=lambda t: t[0])
        for i, (d, a) in enumerate(it):
            ax = max(range(3), key=lambda k: abs(a.normal[k]))
            ks = [k for k in range(3) if k != ax]
            A = [[me.vertices[v].co[k] for k in ks] for v in a.vertices]
            for d2, b in it[i + 1:]:
                if d2 - d > tol:
                    break
                C = [[me.vertices[v].co[k] for k in ks] for v in b.vertices]
                if clip_area(A, C) > 2e-4:
                    hits.append((me.materials[a.material_index].name, me.materials[b.material_index].name,
                                 tuple(round(x, 2) for x in (a.center[0], a.center[2], a.center[1])),
                                 tuple(round(x, 2) for x in (b.center[0], b.center[2], b.center[1]))))
    return hits


def clip_area(A, C):
    def area(P):
        return sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) / 2
    if area(C) < 0:
        C = C[::-1]
    out = [tuple(p) for p in A]
    for i in range(len(C)):
        (ax, ay), (bx, by) = C[i], C[(i + 1) % len(C)]
        side = lambda p: (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)      # noqa: E731
        res = []
        for j in range(len(out)):
            p, q = out[j], out[(j + 1) % len(out)]
            sp, sq = side(p), side(q)
            if sp >= 0:
                res.append(p)
            if sp * sq < 0:
                t = sp / (sp - sq)
                res.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        out = res
        if len(out) < 3:
            return 0
    return abs(area(out))


def aabb(P):
    return [min(p[k] for p in P) for k in range(3)], [max(p[k] for p in P) for k in range(3)]


def hits_box(P, lo, hi):
    """Ligger någon provpunkt i hålets volym inuti den konvexa delen P? (rutnät 9 x 9 x 5)"""
    c = Vector([sum(p[k] for p in P) / 8 for k in range(3)])
    pl = []
    for q in QUADS:
        n = newell([P[j] for j in q])
        if n.length > 1e-7:
            a = Vector(P[q[0]])
            n = n if n.dot(c - a) < 0 else -n
            pl.append((n, n.dot(a)))
    g = lambda k, m: [lo[k] + (hi[k] - lo[k]) * i / m for i in range(m + 1)]      # noqa: E731
    return any(all(n.dot(Vector((x, y, z))) <= d for n, d in pl) for x in g(0, 8) for y in g(1, 8) for z in g(2, 8))


def blocked(items):
    bad = []
    for o in openings:
        i, j = (0, 2) if o["axis"] == "x" else (2, 0)
        lo, hi = [0, o["y"] + 0.03, 0], [0, o["y"] + o["h"] - 0.03, 0]
        lo[i], hi[i] = o["u"] - o["w"] / 2 + 0.03, o["u"] + o["w"] / 2 - 0.03
        lo[j], hi[j] = o["c"] - o["t"] / 2 - 0.05, o["c"] + o["t"] / 2 + 0.05
        for P, _ in items:
            mn, mx = aabb(P)
            if all(mn[k] < hi[k] and mx[k] > lo[k] for k in range(3)) and hits_box(P, lo, hi):
                bad.append((o["model"], o["wall"], o["u"], [round(v, 2) for v in mn + mx]))
    return bad


bpy.ops.wm.read_factory_settings(use_empty=True)
info = {"openings": openings, "F0": F0, "LOFT": LOFT, "CEIL": CEIL, "T": T, "tris": {}}
ATLAS, PXM = pack()
print(f"ATLAS {len(ATLAS)} ytor, {PXM:.1f} px/m")
for lod in (0, 1, 2):
    items = [(P, M) for P, M, l, _ in parts if l >= lod]
    ob = mesh(f"Ladugard_LOD{lod}", items, VIS, keys=[i for i, p in enumerate(parts) if p[2] >= lod])
    cp, bl = coplanar(ob), blocked(items)
    print(f"LOD{lod} COPLANAR {len(cp)} HAL_BLOCKERADE {len(bl)}")
    for h in cp[:25]:
        print("  CP", h)
    for h in bl[:20]:
        print("  HAL", h)
citems = [(P, m) for P, m, _ in cols]
print("KOLLIDER HAL_BLOCKERADE", len(blocked(citems)))
for h in blocked(citems):
    print("  HAL", h)
used = [m for m in GM.values() if any(c[1] == m for c in citems)]
mesh("UTM_Ladugard", citems, used)["usage"] = "Building"
mesh("UTM_Ladugard_FireGeo", citems, used)["usage"] = "FireGeo"
for n, o in enumerate(openings, 1):
    u, w, y, h, c = o["u"], o["w"] / 2, o["y"], o["h"], o["c"]
    pts = [(u - w, y, c), (u + w, y, c), (u + w, y + h, c), (u - w, y + h, c)]
    if o["axis"] == "z":
        pts = [(p[2], p[1], p[0]) for p in pts]
    mesh(f"PRT_{n:02d}", [(pts, PRT[o["kind"]])], [PRT[o["kind"]]])
for ob in bpy.context.scene.objects:
    ob.select_set(True)
    if not ob.name.startswith("PRT"):
        info["tris"][ob.name] = sum(len(p.vertices) - 2 for p in ob.data.polygons)
import os as _os, sys as _sys; _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "riktning")); import riktning  # noqa: E401,E702
riktning.vrid_scen(OUT_FBX)                          # framsidan mot +Z (pilen), se tools/riktning/riktning.py
bpy.ops.export_scene.fbx(filepath=OUT_FBX, use_selection=True, object_types={"MESH"}, use_custom_props=True,
                         add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")
info["solids"] = [[*[round(v, 3) for v in aabb(P)[0] + aabb(P)[1]], t] for P, _, t in cols if t]
info["bounds"] = [min(p[k] for P, *_ in parts for p in P) for k in range(3)] + [max(p[k] for P, *_ in parts for p in P) for k in range(3)]
json.dump(info, open(OUT_JSON, "w", encoding="utf-8"), indent=1)
if PREV:
    import os
    bake(bpy.data.objects["Ladugard_LOD0"], os.path.dirname(OUT_FBX) + "/bake.npz")
print("LADUGARD OK", info["tris"], "gränser", [round(v, 2) for v in info["bounds"]])

# ---------------------------------------------------------------- förhandsbilder
if PREV:
    C = {PANEL: (.45, .07, .05), PLASTER: (.86, .85, .8), TRIM: (.95, .95, .93), PLINTH: (.45, .45, .44), ROOF: (.5, .2, .13),
         RAW: (.55, .43, .3), BEAM: (.36, .25, .16), FLOOR: (.55, .55, .53), LOFTM: (.65, .5, .33), METAL: (.4, .44, .47)}
    for m, c in C.items():
        bpy.data.materials[m].diffuse_color = (*c, 1)
    for ob in bpy.context.scene.objects:
        ob.hide_render = ob.name != "Ladugard_LOD0"
    cut = mesh("Snitt", [(P, M) for P, M, l, t in parts if t != "tak" and aabb(P)[0][1] < 2.9 and aabb(P)[1][1] < 3.1], VIS)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.color_type, sc.display.shading.light = "MATERIAL", "STUDIO"
    sc.display.shading.show_cavity = True
    sc.render.resolution_x, sc.render.resolution_y = 1100, 650
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.world = bpy.data.worlds.new("w")
    for name, loc, tgt, c in (("sydvast", (-24, 7, -24), (0, 4, 0), 0), ("nordost", (24, 6, 22), (0, 4, 0), 0), ("plan", (-4, 24, -14), (0, 0, 0), 1),
                              ("loge", (12.2, 2, -4.3), (3, 3, 2), 0), ("skulle", (-12.3, 4.9, -2.5), (3, 4.6, 1), 0), ("fahus", (2.6, 1.8, 0.2), (-9, 1, -.5), 0)):
        cut.hide_render = not c
        bpy.data.objects["Ladugard_LOD0"].hide_render = bool(c)
        cam.location = B(loc)
        cam.data.lens = 35 if abs(loc[0]) > 13 or c else 18
        cam.rotation_euler = (Vector(B(tgt)) - Vector(B(loc))).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{PREV}{name}.png"
        bpy.ops.render.render(write_still=True)

# ---------------------------------------------------------------- ruin
_r = __file__.replace("ladugard.py", "ruin.py")
exec(compile(open(_r, encoding="utf-8").read(), _r, "exec"))
