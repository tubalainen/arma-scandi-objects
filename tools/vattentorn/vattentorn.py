r"""Två svenska vattentorn med gångbar spiraltrappa. Egna modeller.

    blender.exe -b --factory-startup --python tools\vattentorn\vattentorn.py -- <svamp|tegel|svamp_ruin|tegel_ruin> <ut.fbx> <ut.json> [bildprefix]

svamp: betongsvamp från 60-talet (skaft r 3.0, skål r 10.8, 29.7 m), driftrum i söder, trapphuv med dörr ut på taket.
tegel: tegeltorn från 1910-talet (skaft r 3.3, trumma r 4.6, koppartak, 27 m), cisternvåning med fönster runt om.
Enfusion (x öst, y upp, z norr) -> Blender (x, z, y). Vinklar är kompassvinklar: x = r sin, z = r cos; entrén i söder (180).
Trappan går medurs uppåt. Kolliderns trappa är en slät ramp genom stegens mitt. Inga BOXVOL, inga sockets.
"""
import collections
import json
import math
import sys

import bmesh
import bpy
from mathutils import Vector
sys.path.append(str(__import__("pathlib").Path(__file__).resolve().parents[1] / "riktning")); import virke  # noqa: E401,E402,E702

argv = sys.argv[sys.argv.index("--") + 1:]
KIND, OUT_FBX, OUT_JSON = argv[0], argv[1], argv[2]
PREV = argv[3] if len(argv) > 3 else None
RUIN = KIND.endswith("_ruin")
SV = KIND.startswith("svamp")
NAME = ("SO_Vattentorn_Svamp" if SV else "SO_Vattentorn_Tegel") + ("_Ruin" if RUIN else "")

F0, BURY = 0.15, 0.6
RI, RW = 2.70, 2.85                      # trapphusets innerradie, "mitt i väggen" (gömda skarvar)
RS = 1.50                                # trappans innerradie (öppet schakt innanför)
SEG = 7.5
PRE = "SO_VTorn_"
WALL, INNER, FLOOR, STAIR, STEEL, PIPE, ROOF, FLASH, STONE, BRICK, COPPER, WOOD, WHITE, TANK, RED, STREAK = (
    PRE + n for n in ("Concrete", "Inner", "Floor", "Stair", "Steel", "Pipe", "Roof", "Flash", "Stone", "Brick", "Copper", "Wood", "White", "Tank", "Red", "Streak"))
OUTW = WALL if SV else BRICK
SWAP = {WALL}                            # brädformen ska stå: u/v byts
GM = {"concrete": "concrete_1A05231C3FD1627A", "brick": "concrete_1A05231C3FD1627A", "roof": "tiles_roof_075A6208C03D9D6E",
      "metal": "metal_CE9253778DD8FBDE", "wood": "wood_floor_C727F17C8DD315A7"}
PRT = {"window": "PRT_130x142_A_EM_32EEDB65CD635FAA", "door_ext": "PRT_DOOR_EXT_A_EM_85F26F5A188BEBB9"}


def B(p):
    return (p[0], p[2], p[1])


def cs(a):
    return math.sin(math.radians(a)), math.cos(math.radians(a))


def pol(r, a, y):
    s, c = cs(a)
    return (r * s, y, r * c)


# ---------------------------------------------------------------- behållare
# faces: (punkter, material, normaler|None, riktning, lod); solids (konvexa, för hålkontroll): (P, lod); cols: (P, gm, tagg)
faces, solids, cols = [], [], []
QUADS = [(0, 3, 7, 4), (1, 2, 6, 5), (0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7)]     # x- x+ y- y+ z- z+


def newell(pts):
    n = Vector((0, 0, 0))
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        n += Vector(((p[1] - q[1]) * (p[2] + q[2]), (p[2] - q[2]) * (p[0] + q[0]), (p[0] - q[0]) * (p[1] + q[1])))
    return n


def hx(P, mats, lod=2, col="concrete", tag="", normals=None, uv=None):
    """Konvex del med 8 hörn (0-3 under, 4-7 över); mats: ett material eller sex (x-,x+,y-,y+,z-,z+), None = ritas inte."""
    m = [mats] * 6 if isinstance(mats, str) else mats
    if lod is not None:
        cen = Vector([sum(p[k] for p in P) / 8 for k in range(3)])
        for i, q in enumerate(QUADS):
            if m[i] is None:
                continue
            idx = []
            for j in q:                                   # ihopfallna hörn (r = 0) tas bort
                if all((Vector(P[j]) - Vector(P[k])).length > 1e-5 for k in idx):
                    idx.append(j)
            pts = [P[j] for j in idx]
            if len(pts) < 3 or newell(pts).length < 1e-7:
                continue
            d = sum((Vector(p) for p in pts), Vector()) / len(pts) - cen
            faces.append((pts, m[i], [normals[i][j] for j in idx] if normals and normals[i] else None, d, lod,
                          [uv[i][j] for j in idx] if uv and uv[i] else virke.uv(P, pts, newell(pts), 2) if m[i] == WOOD else None))
        solids.append((P, lod, tag))
    if col:
        cols.append((P, GM[col], tag))


def box(x0, x1, y0, y1, z0, z1, mats, lod=2, col="concrete", tag=""):
    if min(x1 - x0, y1 - y0, z1 - z0) < 1e-4:
        return
    hx([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1),
        (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], mats, lod, col, tag)


# ---------------------------------------------------------------- svept profil
def bp(b, r):
    """Brytpunkt vid radien r. b = vinkel, eller (vinkel, halvbredd med tecken) för en öppnings raka kant."""
    if isinstance(b, tuple):
        a, h = b
        s, c = cs(a)
        n = math.sqrt(max(r * r - h * h, 0))
        return s * n + c * h, c * n - s * h
    s, c = cs(b)
    return r * s, r * c


def ang(b, r):
    x, z = bp(b, r)
    base = b[0] if isinstance(b, tuple) else b
    a = math.degrees(math.atan2(x, z))
    return a + 360 * round((base - a) / 360)


def sweep(Q, b0, b1, o=None, i=None, t=None, b=None, s0=None, s1=None, lod=2, col="concrete", tag="", ruv=None):
    """Q = [(r,y) inre under, yttre under, yttre över, inre över]. o/i/t/b/s0/s1: material ute, inne, över, under, sidor."""
    (ra, ya), (rb, yb), (rc, yc), (rd, yd) = Q
    P, A = [], []
    for (rin, yin), (rout, yout) in (((ra, ya), (rb, yb)), ((rd, yd), (rc, yc))):
        for bb, r, y in ((b0, rin, yin), (b1, rin, yin), (b1, rout, yout), (b0, rout, yout)):
            x, z = bp(bb, r)
            P.append((x, y, z))
            A.append(ang(bb, r) if r > 1e-6 else ang(bb, 1.0 + (abs(bb[1]) if isinstance(bb, tuple) else 0)))

    def nn(dr, dy):                                       # normal i (r, y)-planet, roterad till varje hörn
        ln = math.hypot(dr, dy) or 1
        return [(cs(a)[0] * dr / ln, dy / ln, cs(a)[1] * dr / ln) for a in A]
    N = [None, None, nn((yb - ya), -(rb - ra)) if rb != ra else None, nn(-(yc - yd), rc - rd) if rc != rd else None,
         nn(-(yd - ya), rd - ra), nn(yc - yb, -(rc - rb))]
    R = ruv or max(rb, rc)
    w = lambda j: math.radians(A[j]) * R / 2                # noqa: E731
    vo = [0, 0, 0, 0] + [math.hypot(rc - rb, yc - yb) / 2] * 4
    y0 = min(yb, yc) / 2
    U = [None, None, None, None, [(w(j), P[j][1] / 2) for j in range(8)], [(w(j), y0 + vo[j]) for j in range(8)]]
    if abs(yd - yc) > 0.25 * abs(rc - rd):                  # brant tak: v längs fallet
        rr = [ra, ra, rb, rb, rd, rd, rc, rc]
        k = math.hypot(rc - rd, yc - yd) / max(rc - rd, 1e-6)
        U[3] = [(math.radians(A[j]) * R / 2, -rr[j] * k / 2) for j in range(8)]
        U[2] = U[3]
    hx(P, [s0, s1, b, t, i, o], lod, col, tag, N, U)


def regular(a0, a1, step=SEG):
    n = max(1, round((a1 - a0) / step))
    return [a0 + (a1 - a0) * k / n for k in range(n + 1)]


def ring(Q, o=None, i=None, t=None, b=None, lod=2, col="concrete", tag="", step=SEG, ruv=None):
    aa = regular(0, 360, step)
    for p, q in zip(aa, aa[1:]):
        sweep(Q, p, q, o, i, t, b, None, None, lod, col, tag, ruv)


def rwall(ri, ro, y0, y1, ops, o, i, edge, lod=2, col="concrete", top_in=None, tag="vagg", t=None, step=SEG):
    """Rund vägg med raka öppningar. Bara kanter som syns (mot hål) ritas."""
    cuts, spans_o = [], []
    for op in ops:
        if op["y"] < y1 and op["y"] + op["h"] > y0:
            m = math.degrees(math.asin(op["w"] / 2 / ri))
            spans_o.append((op["a"] % 360, m, op["w"] / 2))
    spans_o = sorted(set(spans_o))
    for a in regular(0, 360, step)[:-1]:
        if all(abs((a - c + 180) % 360 - 180) > m + 1.2 for c, m, _ in spans_o):
            cuts.append((a, a))
    for c, m, h in spans_o:
        cuts += [(c - m, (c, -h)), (c + m, (c, h))]
    cuts.sort(key=lambda t: t[0])
    cuts.append((cuts[0][0] + 360, cuts[0][1] if isinstance(cuts[0][1], tuple) else cuts[0][1] + 360))

    def solid(am):
        hs = sorted((op["y"] - (0.01 if op["kind"] != "window" else 0), op["y"] + op["h"]) for op in ops
                    if abs((am - op["a"] + 180) % 360 - 180) < math.degrees(math.asin(op["w"] / 2 / ri)) and op["y"] < y1 and op["y"] + op["h"] > y0)
        cur, out = y0, []
        for a, b in hs:
            a, b = min(max(a, y0), y1), min(max(b, y0), y1)
            if a > cur:
                out.append((cur, a))
            cur = max(cur, b)
        if cur < y1:
            out.append((cur, y1))
        return out
    S = [solid((p[0] + q[0]) / 2) for p, q in zip(cuts, cuts[1:])]
    n = len(S)
    for k in range(n):
        for lo, hi in S[k]:
            top = hi == y1
            Q = [(ri, lo), (ro, lo), (ro, hi), (ri, top_in if top and top_in else hi)]
            # grannens hål bestämmer om sidokanten syns; en sammanhängande sida ritas hel mot hål
            sd = [edge if S[(k + d) % n] != [(y0, y1)] and S[k] == [(y0, y1)] else None for d in (-1, 1)]
            sweep(Q, cuts[k][1], cuts[k + 1][1], o, i, (t or edge) if top else edge, edge if lo > y0 else None, sd[0], sd[1], lod, col, tag)


def tube(p0, p1, r, mat, lod=1, n=10, col=None, caps=False, tag=""):
    """Rör mellan två punkter; kollidern är en låda."""
    a, b = Vector(p0), Vector(p1)
    d = (b - a).normalized()
    u = d.cross(Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))).normalized()
    v = d.cross(u)
    L = (b - a).length / 2
    c = [u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n) for k in range(n + 1)]
    for k in range(n):
        pts = [tuple(a + c[k] * r), tuple(a + c[k + 1] * r), tuple(b + c[k + 1] * r), tuple(b + c[k] * r)]
        per = 2 * math.pi * r / 2 / n
        faces.append((pts, mat, [tuple(c[k]), tuple(c[k + 1]), tuple(c[k + 1]), tuple(c[k])], c[k] + c[k + 1], lod,
                      [(k * per, 0), ((k + 1) * per, 0), ((k + 1) * per, L), (k * per, L)]))
    if caps:
        for q, s in ((a, -1), (b, 1)):
            faces.append(([tuple(q + c[k] * r) for k in range(n)], mat, None, d * s, lod, None))
    if col:
        e = r * 0.92
        cols.append(([tuple(q + u * i + v * j) for q in (a, b) for i, j in ((-e, -e), (e, -e), (e, e), (-e, e))], GM[col], tag))


def disc(r, y0, y1, t, b, side=None, col="concrete", lod=2, tag="golv", step=SEG):
    ring([(0, y0), (r, y0), (r, y1), (0, y1)], side, None, t, b, lod, col, tag, step)


# ---------------------------------------------------------------- öppningar
openings = []


def add(kind, model, a, r, t, y, w, h, wall="rund", x=None, z=None):
    """a = kompassriktning utåt; r = väggens mittradie (rund) eller x/z för rak vägg."""
    s, c = cs(a)
    openings.append({"kind": kind, "model": model, "a": a, "x": r * s if x is None else x, "z": r * c if z is None else z,
                     "y": y, "w": w, "h": h, "t": t, "wall": wall})
    return openings[-1]


# ---------------------------------------------------------------- trappa
YT = 26.65 if SV else 16.00             # översta golvet
NSTEP = 156 if SV else 93
RISE = (YT - F0) / NSTEP
A0 = 217.5
LAND = {40: 6, 80: 6, 120: 6} if SV else {46: 6}     # efter steg k: vilplan med så många segment
plan = []                                # per segment: (steg före, är steg)
done = 0
for k in range(NSTEP):
    plan.append((done, True))
    done += 1
    if done in LAND:
        plan += [(done, False)] * LAND[done]
NSEG = len(plan)
A1 = A0 + NSEG * SEG


def yline(t):
    """Gånglinjens höjd (kolliderramp) vid t segment från trappans början: halva steget in är man på stegets höjd."""
    if t <= -0.5:
        return F0
    if t >= NSEG:
        return YT
    k = math.floor(t)
    st = lambda i: (0, True) if i < 0 else plan[min(i, NSEG - 1)]      # noqa: E731
    top = lambda i: F0 if i < 0 else F0 + (st(i)[0] + (1 if st(i)[1] else 0)) * RISE   # noqa: E731
    f = t - k
    lo, hi = (top(k - 1), top(k)) if f < 0.5 else (top(k), top(k + 1) if k + 1 < NSEG else YT)
    # mellan stegmitt och stegmitt är rampen rak: stegmitt k ligger på top(k)
    g = f + 0.5 if f < 0.5 else f - 0.5
    return lo + (hi - lo) * g


def stair_y(a):
    """Alla höjder där trappan passerar kompassvinkeln a."""
    out, t = [], ((a - A0) % 360) / SEG
    while t <= NSEG:
        out.append(yline(t))
        t += 360 / SEG
    return out


OPENW = 112.5 if SV else 120.0          # trapphålets vinkel i översta golvet (2,1 m fri höjd)
RR = 1.56
for k, (dn, isstep) in enumerate(plan):
    a, b = A0 + k * SEG, A0 + (k + 1) * SEG
    y = F0 + (dn + (1 if isstep else 0)) * RISE
    prev = F0 + dn * RISE if isstep else y
    so = lambda kk: F0 + plan[min(kk, NSEG - 1)][0] * RISE - 0.20        # noqa: E731  undersidan
    la, lb = so(k), so(k + 1) if k + 1 < NSEG else YT - 0.20
    if a < A0 + 2.4 * SEG:                                               # första stegen står på golvet
        la = lb = F0 - 0.05
    P = [(*bp(a, RS), la), (*bp(b, RS), lb), (*bp(b, RI), lb), (*bp(a, RI), la)]
    P = [(p[0], p[2], p[1]) for p in P] + [(p[0], y, p[1]) for p in P]
    last = k + 1 == NSEG
    hx(P, [STAIR if isstep else None, None, INNER, STAIR, STAIR, None], 1, None)
    for h in (0, 0.5):                                                   # kollider: halvsegment
        t0, t1 = k + h, k + h + 0.5
        c0, c1 = A0 + t0 * SEG, A0 + t1 * SEG
        H = [yline(t0), yline(t1)]
        P = [(*bp(c, r), q) for q in (-0.22, 0) for c, r, q in ((c0, RS, H[0] + q), (c1, RS, H[1] + q), (c1, RI, H[1] + q), (c0, RI, H[0] + q))]
        cols.append(([(p[0], p[2], p[1]) for p in P], GM["concrete"], "trappa"))
    # räcke mot schaktet: överliggare, två spjälor per segment, kollider
    ya, yb = yline(k), yline(k + 1)
    sweep([(RR - .025, ya + .95), (RR + .025, ya + .95), (RR + .025, ya + 1.0), (RR - .025, ya + 1.0)], a, b, lod=None, col=None)
    P = [(*bp(c, r), q) for d in (.95, 1.0) for c, r, q in ((a, RR - .025, ya + d), (b, RR - .025, yb + d), (b, RR + .025, yb + d), (a, RR + .025, ya + d))]
    hx([(p[0], p[2], p[1]) for p in P], [STEEL if k == 0 else None, STEEL if last else None, STEEL, STEEL, STEEL, STEEL], 1, None)
    for f in (0.25, 0.75):
        x, z = bp(a + f * SEG, RR)
        yy = yline(k + f)
        q = 0.011
        box(x - q, x + q, y, yy + .955, z - q, z + q, [STEEL, STEEL, None, None, STEEL, STEEL], 0, None)
    P = [(*bp(c, r), q) for d in (0.0, 1.0) for c, r, q in ((a, RR - .02, ya + d), (b, RR - .02, yb + d), (b, RR + .02, yb + d), (a, RR + .02, ya + d))]
    cols.append(([(p[0], p[2], p[1]) for p in P], GM["metal"], "racke"))
H0 = A0 - 0.5 * SEG                                                      # rampens första halva steg
P = [(*bp(c, r), q) for d in (-0.1, 0) for c, r, q in ((H0, RS, F0 + d), (A0, RS, yline(0) + d), (A0, RI, yline(0) + d), (H0, RI, F0 + d))]
cols.append(([(p[0], p[2], p[1]) for p in P], GM["concrete"], "trappa"))


def rail_arc(r, a, b, y, h=1.0, lod0_step=4.0, end=True, step=SEG, tag="racke"):
    """Vågrätt runt räcke med överliggare, underliggare, spjälor och kollider."""
    aa = regular(a, b, step)
    for p, q in zip(aa, aa[1:]):
        e0, e1 = STEEL if p == aa[0] and end else None, STEEL if q == aa[-1] and end else None
        for y0, y1, w in ((h - .05, h, .025), (.08, .11, .015)):
            sweep([(r - w, y + y0), (r + w, y + y0), (r + w, y + y1), (r - w, y + y1)], p, q, STEEL, STEEL, STEEL, STEEL, e0, e1, 1, None)
        cols.append(([(x, yy, z) for yy in (y, y + h) for x, z in (bp(p, r - .02), bp(q, r - .02), bp(q, r + .02), bp(p, r + .02))], GM["metal"], tag))
    n = max(1, round((b - a) / lod0_step))
    for i in range(n + (0 if b - a >= 360 else 1)):
        x, z = bp(a + (b - a) * (i + (0.1 if i == 0 and end else -0.1 if i == n else 0)) / n, r)
        post = i % 8 == 0
        q = 0.02 if post else 0.009
        box(x - q, x + q, y - (0.02 if post else -.11), y + h - .045, z - q, z + q, [STEEL, STEEL, None, None, STEEL, STEEL], 1 if post else 0, None)


def rail_rad(a, r0, r1, y, h=1.0):
    """Radiellt räcke (tvärs trapphålets början)."""
    s, c = cs(a)
    L = lambda r, d, yy: (s * r + c * d, yy, c * r - s * d)               # noqa: E731
    for y0, y1, w in ((h - .05, h, .025), (.08, .11, .015)):
        hx([L(r, d, y + yy) for yy in (y0, y1) for r, d in ((r0, -w), (r1, -w), (r1, w), (r0, w))], STEEL, 1, None)
    hx([L(r, d, y + yy) for yy in (0.0, h) for r, d in ((r0, -.02), (r1, -.02), (r1, .02), (r0, .02))], STEEL, None, "metal", "racke")
    n = round((r1 - r0) / 0.11)
    for i in range(n + 1):
        x, _, z = L(r0 + .03 + (r1 - r0 - .06) * i / n, 0, 0)
        box(x - .009, x + .009, y + .11, y + h - .045, z - .009, z + .009, [STEEL, STEEL, None, None, STEEL, STEEL], 0, None)


def top_floor(rout, t, mat, under):
    """Översta golvet: helt utom trapphålet (OPENW grader före A1, RS..RI)."""
    a, b = A1 - OPENW, A1
    for p, q in zip(regular(b, a + 360), regular(b, a + 360)[1:]):
        for r0, r1 in ((0, RS), (RS, RI), (RI, rout)):
            mid = r0 == RS
            sweep([(r0, YT - t), (r1, YT - t), (r1, YT), (r0, YT)], p, q, None, None, mat, under,
                  STAIR if mid and p == b else None, STAIR if mid and abs(q - a - 360) < 1e-6 else None, 2, "concrete", "golv")
    for p, q in zip(regular(a, b), regular(a, b)[1:]):
        sweep([(0, YT - t), (RS, YT - t), (RS, YT), (0, YT)], p, q, STAIR, None, mat, under, None, None, 2, "concrete", "golv")
        if rout > RW + .01:
            sweep([(RI, YT - t), (rout, YT - t), (rout, YT), (RI, YT)], p, q, None, STAIR, mat, under, None, None, 2, "concrete", "golv")
    rail_arc(RS - .06, a, b - 2.0, YT)
    rail_rad(a - 2.0, RS - .06, RI - .02 if rout < 3 else RI + .06, YT)
    if rout > 3:                                                         # yttre sidan av hålet: golv även utanför
        rail_arc(RI + .06, a - 1.3, b, YT)


def ramp(a, r0, ln, hw, near, far, bot, mat, x=None, z=None):
    s, c = cs(a)
    ox, oz = (0, 0) if x is None else (x, z)
    L = lambda r, d, y: (ox + s * r + c * d, y, oz + c * r - s * d)       # noqa: E731
    hx([L(r0, -hw, bot), L(r0 + ln, -hw, bot), L(r0 + ln, hw, bot), L(r0, hw, bot),
        L(r0, -hw, near), L(r0 + ln, -hw, far), L(r0 + ln, hw, far), L(r0, hw, near)], mat, 2, "concrete", "ramp")


def windows_along(angles, model="w72r", sill=1.12, ymax=99.0, ymin=2.4, rmid=2.85, t=0.3):
    for a in angles:
        for y in stair_y(a):
            y += sill
            if ymin < y < ymax:
                add("window", model, a, rmid, t, round(y, 3), 0.72, 1.30)


disc(RW, F0 - 0.4, F0, FLOOR, None)
if SV:
    RO = 3.0
    YB, YR = 17.0, 26.0
    # ---------------- öppningar
    add("opening", "hål", 180, RW, .3, F0, 1.42, 2.35)
    windows_along((240, 60), ymax=15.8)
    d = add("door_ext", "metal", 180, RW, .3, YT, 1.42, 2.45)
    rwall(RI, RO, -BURY, 29.45, openings, OUTW, INNER, INNER)
    # ---------------- skål (massiv: vattnet), brädformad betong
    prof = [(2.98, 16.7), (3.22, 17.5), (3.75, 18.35), (4.7, 19.2), (6.5, 20.55), (8.3, 21.9), (10.1, 23.25), (10.6, 23.75), (10.8, 24.4), (10.8, YR)]
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        last = y1 == YR
        ring([(RW, y0), (r0, y0), (r1, y1), (RW, 26.5 if last else y1)], WALL, None, ROOF if last else None, None, 2, "concrete", "skal")
    for k in range(24):                                                  # smala åsar i gjutskarvarna
        a = 7.5 * 2 * k
        for (r0, y0), (r1, y1) in zip(prof[2:8], prof[3:9]):
            ln = math.hypot(r1 - r0, y1 - y0)
            dr, dy = (y1 - y0) / ln * .05, -(r1 - r0) / ln * .05
            s, c = cs(a)
            L = lambda r, d, y: (s * r + c * d, y, c * r - s * d)         # noqa: E731
            hx([L(r0 - .05, -.04, y0), L(r0 - .05, .04, y0), L(r0 + dr, .04, y0 + dy), L(r0 + dr, -.04, y0 + dy),
                L(r1 - .05, -.04, y1), L(r1 - .05, .04, y1), L(r1 + dr, .04, y1 + dy), L(r1 + dr, -.04, y1 + dy)],
               [WALL, WALL, WALL, None, None, WALL], 1, None)
    ring([(10.66, YR - .06), (10.86, YR - .06), (10.86, YR + .07), (10.66, YR + .07)], FLASH, FLASH, FLASH, FLASH, 2, None)
    # ---------------- takräcke, mobilmaster, trapphuv
    rail_arc(10.5, 0, 360, YR + .01, 1.1, 0.75, end=False)
    for a in (60, 180, 300):
        s, c = cs(a)
        L = lambda r, d, y: (s * r + c * d, y, c * r - s * d)             # noqa: E731
        tube(L(11.05, 0, 24.7), L(11.05, 0, 28.6), .045, STEEL, 2, 8, None, True)
        for y in (24.95, 25.7):
            hx([L(r, d, y + e) for e in (0, .06) for r, d in ((10.78, -.05), (11.05, -.05), (11.05, .05), (10.78, .05))], STEEL, 1, None)
        hx([L(r, d, y) for y in (26.5, 28.55) for r, d in ((11.10, -.14), (11.23, -.14), (11.23, .14), (11.10, .14))], WHITE, 2, None)
        hx([L(r, d, y) for y in (25.95, 26.35) for r, d in ((11.10, -.1), (11.2, -.1), (11.2, .1), (11.10, .1))], WHITE, 1, None)
    ring([(0, 29.40), (3.3, 29.40), (3.3, 29.58), (0, 29.78)], FLASH, None, ROOF, INNER, 2, "concrete", "tak")
    ramp(180, 2.95, 1.7, .95, YT - .01, 26.40, 26.2, STAIR)
    tube((0.9, 29.7, .9), (.9, 31.6, .9), .02, STEEL, 1, 6)               # åskledare
    tube((-.9, 29.68, .9), (-.9, 30.05, .9), .06, STEEL, 1, 8)
    tube((-.9, 30.05, .9), (-.9, 30.3, .9), .1, RED, 1, 10, None, True)
    for a in (40, 75):                                                   # radioskåp på taket
        s, c = cs(a)
        L = lambda r, d, y: (s * r + c * d, y, c * r - s * d)             # noqa: E731
        hx([L(r, d, y) for y in (26.2, 27.75) for r, d in ((4.0, -.45), (4.65, -.45), (4.65, .45), (4.0, .45))], WHITE, 2, "metal", "skap")
    top_floor(RW, .20, STAIR, INNER)
    # ---------------- driftrum i söder
    AX, AZ, AT, AC = 2.5, -7.4, .3, 2.85
    add("door_ext", "metal", 180, 0, AT, F0, 1.42, 2.45, "syd", -.85, AZ + AT / 2)
    add("window", "w72", 180, 0, AT, 1.65, 1.30, .72, "syd", .75, AZ + AT / 2)
    add("window", "w72", 90, 0, AT, 1.65, 1.30, .72, "ost", AX - AT / 2, -4.6)
    add("window", "w72", 270, 0, AT, 1.65, 1.30, .72, "vast", -AX + AT / 2, -4.6)

    def flat(axis, c, u0, u1, out, wallname):
        """Rak vägg längs axeln med hål; out = utsidans tecken."""
        hs = [((o["x"] if axis == "x" else o["z"]) - o["w"] / 2, (o["x"] if axis == "x" else o["z"]) + o["w"] / 2,
               o["y"] - (.01 if o["kind"] != "window" else 0), o["y"] + o["h"]) for o in openings if o["wall"] == wallname]
        us = sorted({u0, u1, *[v for h in hs for v in h[:2]]})
        for a, b in zip(us, us[1:]):
            m, cur, sp = (a + b) / 2, -BURY, []
            for h0, h1 in sorted((h[2], h[3]) for h in hs if h[0] < m < h[1]):
                sp.append((cur, h0))
                cur = h1
            sp.append((cur, AC + .02))
            for lo, hi in sp:
                n0, n1 = c - AT / 2, c + AT / 2
                if axis == "x":
                    box(a, b, lo, hi, n0, n1, [INNER] * 4 + ([INNER, WALL] if out > 0 else [WALL, INNER]), 2, "concrete", "vagg")
                else:
                    box(n0, n1, lo, hi, a, b, ([INNER, WALL] if out > 0 else [WALL, INNER]) + [INNER] * 4, 2, "concrete", "vagg")
    flat("x", AZ + AT / 2, -AX, AX, -1, "syd")
    flat("z", AX - AT / 2, AZ + AT, -1.6, 1, "ost")
    flat("z", -AX + AT / 2, AZ + AT, -1.6, -1, "vast")

    def strips(x0, x1, z0, y0, y1, t, b, o, tag):
        """Platta från z0 in till skaftets väggmitt, i remsor som följer cirkeln."""
        kn = [bp(180 - SEG * j, RW) for j in range(-12, 13)]              # samma kordor som golvskivan
        def zc(x):
            for (xa, za), (xb, zb) in zip(kn, kn[1:]):
                if xa - 1e-9 <= x <= xb + 1e-9:
                    return za + (zb - za) * (x - xa) / (xb - xa)
        xs = [x0, *[v[0] for v in kn if x0 + .01 < v[0] < x1 - .01], x1]
        n = len(xs) - 1
        for k in range(n):
            a, q = xs[k], xs[k + 1]
            e = [zc(a), zc(q)]
            hx([(a, y0, z0), (q, y0, z0), (q, y0, e[1]), (a, y0, e[0]), (a, y1, z0), (q, y1, z0), (q, y1, e[1]), (a, y1, e[0])],
               [o if k == 0 else None, o if k == n - 1 else None, b, t, o, None], 2, "concrete", tag)
    strips(-AX + .15, AX - .15, AZ + .15, F0 - .4, F0, FLOOR, None, None, "golv")
    strips(-AX - .25, AX + .25, AZ - .3, AC, AC + .24, ROOF, INNER, FLASH, "tak")
    ramp(180, .05, 1.5, .95, F0 - .01, -.04, -BURY, FLOOR, -.85, AZ)
    # galler på driftrummet
    for k in range(6):
        box(.5, 1.05, .5 + k * .09, .56 + k * .09, AZ - .035, AZ, STEEL, 1, None)
    EXT_Y = AC
else:
    RO = 3.3
    add("door_ext", "wood", 180, 3.0, .6, F0, 1.42, 2.45)
    windows_along((240, 120, 0), ymax=12.3, rmid=3.0, t=.6)
    base = list(openings)
    # sockel i granit, skaft i tegel, invändigt putsat
    rwall(RI, 3.5, -BURY, 1.45, base, STONE, INNER, STONE)
    ring([(RW, 1.45), (3.53, 1.45), (3.44, 1.60), (RW, 1.60)], None, None, None, None, None, None)
    # väggen i två skikt: tegel i smygen utanför fönstret, puts innanför (ärende 53)
    RM = 3.05
    rwall(RM, RO, 1.45, YT - .25, base, BRICK, None, BRICK)
    rwall(RI, RM, 1.45, YT - .25, base, None, INNER, INNER)
    # hörnlist ovanpå sockeln, bruten vid dörren
    da = math.degrees(math.asin(1.09 / 3.3)) + .3
    aa = regular(180 + da, 540 - da)
    for p, q in zip(aa, aa[1:]):
        sweep([(3.28, 1.45), (3.56, 1.45), (3.50, 1.58), (3.28, 1.62)], p, q, STONE, None, STONE, STONE, STONE if p == aa[0] else None, STONE if q == aa[-1] else None, 2, None)
    for o in base:                                                       # fönsterbleck och valv
        if o["kind"] == "window":
            s, c = cs(o["a"])
            L = lambda r, d, y: (s * r + c * d, y, c * r - s * d)         # noqa: E731
            hx([L(r, d, o["y"] + e) for e in (-.12, .012) for r, d in ((3.1, -.48), (3.42, -.48), (3.42, .48), (3.1, .48))], STONE, 2, None)
            hx([L(r, d, o["y"] + 1.30 + e) for e in (.01, .22) for r, d in ((3.1, -.46), (3.345, -.46), (3.345, .46), (3.1, .46))], BRICK, 1, None)
    s, c = cs(180)
    # portal i granit runt dörren: karmen ligger i liv med den i stället för framför teglet (ärende 53)
    for x0, x1, y0, y1 in ((-1.08, -.815, -BURY, 2.71), (.815, 1.08, -BURY, 2.71), (-1.16, 1.16, 2.71, 3.02)):
        hx([(x, y, -z) for y in (y0, y1) for z, x in ((3.1, x0), (3.465, x0), (3.465, x1), (3.1, x1))], STONE, 2, "concrete", "portal")
    # ---------------- utkragning, trumma, gesims
    RD, RDI, YW = 4.6, 4.25, 21.0
    for (r0, y0), (r1, y1) in zip([(3.28, 13.7), (3.42, 13.9), (3.42, 14.15), (4.6, 15.75)], [(3.42, 13.9), (3.42, 14.15), (4.6, 15.75), (4.6, YT - .25)]):
        if y1 > y0:
            ring([(RW, y0), (r0, y0), (r1, y1), (RW, y1)], BRICK, None, None, None, 2, "brick", "skal")
    for k in range(24):                                                  # konsoler under trumman
        s, c = cs(15 * k + 7.5)
        L = lambda r, d, y: (s * r + c * d, y, c * r - s * d)             # noqa: E731
        for y0, y1, r in ((14.2, 14.6, 3.85), (14.6, 15.0, 4.18), (15.0, 15.45, 4.5)):
            hx([L(rr, d, y) for y in (y0, y1) for rr, d in ((3.3, -.13), (r, -.13), (r, .13), (3.3, .13))], BRICK, 2, None)
    ring([(4.55, 15.45), (4.70, 15.45), (4.70, 15.72), (4.55, 15.72)], BRICK, None, BRICK, BRICK, 2, None)
    drum = [add("window", "w142", 30 * k + 15, (RD + RDI) / 2, RD - RDI, YT + 1.0, 1.30, 1.42, "trumma") for k in range(12)]
    RDM = RDI + .225
    YM = YW + .5 - .3 * (RDM - RDI) / (RD - RDI)
    rwall(RDM, RD, YT - .25, YW + .2, drum, BRICK, None, BRICK, 2, "brick", YM)
    rwall(RDI, RDM, YT - .25, YM, drum, None, INNER, INNER, 2, "brick", YW + .5)
    for o in drum:
        s, c = cs(o["a"])
        L = lambda r, d, y: (s * r + c * d, y, c * r - s * d)             # noqa: E731
        hx([L(r, d, o["y"] + e) for e in (-.1, .012) for r, d in ((4.4, -.72), (4.72, -.72), (4.72, .72), (4.4, .72))], STONE, 2, None)
    ring([(4.55, 19.0), (4.68, 19.0), (4.68, 19.2), (4.55, 19.2)], BRICK, None, BRICK, BRICK, 2, None)
    for k in range(48):                                                  # tandsnitt under takfoten
        s, c = cs(7.5 * k + 3.75)
        L = lambda r, d, y: (s * r + c * d, y, c * r - s * d)             # noqa: E731
        hx([L(r, d, y) for y in (20.1, 20.62) for r, d in ((4.55, -.12), (4.76, -.12), (4.76, .12), (4.55, .12))], BRICK, 1, None)
    ring([(4.55, 20.62), (4.82, 20.62), (4.82, 20.9), (4.55, 20.9)], BRICK, None, BRICK, BRICK, 2, None)
    # ---------------- koppartak: skal, falsar, lanternin
    ut = lambda r: 20.78 + (5.15 - r) * 0.88                              # noqa: E731  undersida
    ring([(.75, ut(.75)), (5.15, ut(5.15)), (5.15, ut(5.15) + .13), (.75, ut(.75) + .13)], COPPER, None, COPPER, WOOD, 2, "metal", "tak")
    for k in range(24):
        s, c = cs(15 * k)
        L = lambda r, d, y: (s * r + c * d, y, c * r - s * d)             # noqa: E731
        hx([L(r, d, ut(r) + e) for e in (.10, .175) for r, d in ((1.0, -.02), (5.16, -.02), (5.16, .02), (1.0, .02))], COPPER, 1, None)
    for k in range(12):                                                  # sparrar
        s, c = cs(30 * k)
        L = lambda r, d, y: (s * r + c * d, y, c * r - s * d)             # noqa: E731
        hx([L(r, d, ut(r) + e) for e in (-.17, .02) for r, d in ((.8, -.05), (4.3, -.05), (4.3, .05), (.8, .05))], WOOD, 1, None)
    yl = ut(1.0)
    ring([(0, yl - .05), (1.0, yl - .05), (1.0, yl + 1.25), (0, yl + 1.25)], COPPER, None, None, WOOD, 2, None, step=22.5)
    for k in range(8):
        s, c = cs(45 * k + 22.5)
        L = lambda r, d, y: (s * r + c * d, y, c * r - s * d)             # noqa: E731
        for j in range(5):
            hx([L(r, d, yl + .42 + j * .13 + e) for e in (0, .07) for r, d in ((.85, -.24), (1.03, -.24), (1.03, .24), (.85, .24))], STEEL, 1, None)
    yc = yl + 1.22
    dome = [(1.22, yc), (1.22, yc + .08), (.95, yc + .45), (.5, yc + .75), (.12, yc + .9), (.07, yc + 1.2)]
    ring([(0, yc), (1.22, yc), (1.22, yc + .08), (0, yc + .08)], COPPER, None, None, COPPER, 2, None, step=22.5)
    for (r0, y0), (r1, y1) in zip(dome[1:], dome[2:]):
        ring([(0, y0), (r0, y0), (r1, y1), (0, y1)], COPPER, None, COPPER if (r1, y1) == dome[-1] else None, None, 2, None, step=22.5)
    ring([(0, yc + 1.15), (.16, yc + 1.15), (.16, yc + 1.4), (0, yc + 1.4)], COPPER, None, COPPER, COPPER, 1, None, step=45)
    tube((0, yc + 1.4, 0), (0, yc + 2.5, 0), .025, COPPER, 1, 6, None, True)
    # ---------------- golv, cistern på balkar
    top_floor(4.4, .25, WOOD, INNER)
    TB = YT + 2.70
    ring([(0, TB), (2.4, TB), (2.4, TB + 2.0), (0, TB + 2.0)], TANK, None, TANK, TANK, 1, "metal", "cistern")
    for y in (TB + .02, TB + 1.0, TB + 1.9):
        ring([(2.38, y), (2.44, y), (2.44, y + .08), (2.38, y + .08)], TANK, None, TANK, TANK, 1, None)
    for z in (-1.3, 1.3):                                                # två bärande I-balkar vägg till vägg
        e = math.sqrt(4.4 ** 2 - (abs(z) + .1) ** 2)
        for y0, y1, w in ((TB - .27, TB - .25, .1), (TB - .25, TB - .03, .012), (TB - .03, TB - .002, .1)):
            box(-e, e, y0, y1, z - w, z + w, STEEL, 1, None)
        box(-e, e, TB - .27, TB - .002, z - .1, z + .1, STEEL, None, "metal", "balk")
    ramp(180, 3.45, 1.5, .95, F0 - .01, -.04, -BURY, STONE)

# ---------------------------------------------------------------- rör i schaktet (stig, hög, bräddavlopp)
YE = None
if SV:
    PA = 0.0                                                             # böj ut i skålen: fri höjd över och under trappan
    ys = [y for y in stair_y(PA) if y < 19.5]
    YE = ys[-1] + 4.0
else:
    YE = YT + 2.70
for x, r in ((-.48, .16), (.48, .16)):
    z = 0.1
    tube((x, F0, z), (x, YE, z), r, PIPE, 1, 12, "metal", False, "ror")
    if SV:
        tube((x, YE, z - .16), (x, YE, 2.75), r, PIPE, 1, 12)
    for y in [F0 + .25, F0 + 1.9] + [F0 + 6.0 * k for k in range(1, 5) if F0 + 6 * k < YE - 1]:   # flänsar
        tube((x, y, z), (x, y + .07, z), r + .06, PIPE, 1, 12, None, True)
    # ventil med ratt mot dörren
    tube((x, F0 + 1.0, z), (x, F0 + 1.42, z), r + .05, STEEL, 1, 12, None, True)
    tube((x, F0 + 1.21, z - .16), (x, F0 + 1.21, z - .42), .03, STEEL, 1, 6)
    for k in range(10):
        a, b = math.radians(36 * k), math.radians(36 * (k + 1))
        q = lambda t: (x + .17 * math.cos(t), F0 + 1.21 + .17 * math.sin(t), z - .42)       # noqa: E731
        tube(q(a), q(b), .013, RED, 0, 5)
    tube((x - .17, F0 + 1.21, z - .42), (x + .17, F0 + 1.21, z - .42), .01, RED, 0, 5)
    tube((x, F0 + 1.04, z - .42), (x, F0 + 1.38, z - .42), .01, RED, 0, 5)
if SV:
    tube((0, F0, .55), (0, YE + .8, .55), .09, STEEL, 1, 10, "metal", False, "ror")
    tube((0, YE + .8, .47), (0, YE + .8, 2.75), .09, STEEL, 1, 10)
else:
    tube((0, F0, .55), (0, YE, .55), .09, STEEL, 1, 10, "metal", False, "ror")
for y in [F0 + 4.0 + 5.0 * k for k in range(4) if F0 + 4 + 5 * k < YE - 1.5]:      # rörhållare tvärs schaktet
    box(-.75, .75, y, y + .08, .27, .33, STEEL, 1, None)

# ---------------------------------------------------------------- slitage: rinnmärken som egna skikt strax utanför ytan (bara synliga, ingen kollider)
def streak(q, d, u0, u1, lod=1, v=(1.0, 0.0)):
    """q = (uppe vänster, uppe höger, nere höger, nere vänster); d = riktning utåt."""
    faces.append((list(q), STREAK, None, Vector(d), lod, [(u0, v[0]), (u1, v[0]), (u1, v[1]), (u0, v[1])]))


def streak_flat(a, r, w, y1, y0, u=0.0, lod=1, x=None, z=None):
    """Plan remsa med bredd w på avståndet r i riktningen a (eller från punkten x, z)."""
    s, c = cs(a)
    ox, oz = (0, 0) if x is None else (x, z)
    P = [(ox + s * r + c * d, y, oz + c * r - s * d) for y, d in ((y1, -w / 2), (y1, w / 2), (y0, w / 2), (y0, -w / 2))]
    streak(P, (s, 0, c), u, u + w / 3.0, lod)


for n, o in enumerate([o for o in openings if o["kind"] == "window"]):
    h, u = o["w"] / 2, (n * .37) % 1
    if o["wall"] == "rund":
        ro = 3.0 if SV else 3.3
        top = o["y"] - (.01 if SV else .13)
        streak_flat(o["a"], math.sqrt(ro * ro - h * h) + .01, o["w"] - .04, top, max(top - 2.2, .3 if SV else 1.65), u)
        streak_flat(o["a"] + 180, -(math.sqrt(RI * RI - h * h) - .008), o["w"] - .06, o["y"] - .01, o["y"] - .95, u + .5, 0)
    elif o["wall"] == "trumma":
        streak_flat(o["a"], math.sqrt(4.6 ** 2 - h * h) + .01, o["w"] - .04, o["y"] - .11, 15.8, u)
    else:
        streak_flat(o["a"], AT / 2 + .008, o["w"] - .04, o["y"] - .01, .1, u, 1, o["x"], o["z"])
if SV:
    band = [(10.8, 25.92), (10.8, 24.4), (10.6, 23.75), (10.1, 23.25), (8.3, 21.9), (6.5, 20.55), (4.7, 19.2)]
    ln = [0.0]
    for (r0, y0), (r1, y1) in zip(band, band[1:]):
        ln.append(ln[-1] + math.hypot(r1 - r0, y1 - y0))
    off = []
    for i, (r, y) in enumerate(band):                                    # hörnets normal: medel av grannytornas
        ns = [((q[1] - p[1]) / -math.dist(p, q), (q[0] - p[0]) / math.dist(p, q)) for p, q in list(zip(band, band[1:]))[max(i - 1, 0):i + 1]]
        m = [sum(v[k] for v in ns) / len(ns) for k in (0, 1)]
        e = .012 / (m[0] ** 2 + m[1] ** 2)
        off.append((r + m[0] * e, y + m[1] * e))
    for a, b in zip(regular(0, 360), regular(0, 360)[1:]):
        for i, ((r0, y0), (r1, y1)) in enumerate(zip(off, off[1:])):
            q = [(*bp(a, r0), y0), (*bp(b, r0), y0), (*bp(b, r1), y1), (*bp(a, r1), y1)]
            q = [(p[0], p[2], p[1]) for p in q]
            s, c = cs((a + b) / 2)
            streak(q, (s, -.5, c), a / 360 * 10, b / 360 * 10, 2, (1 - ln[i] / ln[-1], 1 - ln[i + 1] / ln[-1]))
    # driftrummet: under takkanten
    for a, w, x, z in ((180, 2 * AX - .02, 0, AZ), (90, -1.75 - AZ, AX, (AZ - 1.75) / 2), (270, -1.75 - AZ, -AX, (AZ - 1.75) / 2)):
        if a != 180:
            streak_flat(a, .012, w, AC - .01, 1.2, a / 100, 1, x, z)
    streak_flat(180, .012, .60, AC - .01, .9, .2, 1, -2.05, AZ)
    streak_flat(180, .012, .90, AC - .01, 1.4, .6, 1, 1.95, AZ)

# ---------------------------------------------------------------- ruin: taggig stump, rasmassor inne i skaftet och nedfallna stycken runt om
if RUIN:
    import random

    from mathutils import Euler
    for lst in (faces, solids, cols, openings):
        lst.clear()
    rnd = random.Random(1964 if SV else 1911)

    def chunk(c, dim, rot_, mat, lod=1, gm="concrete", taper=.25):
        """Oregelbundet block: låda med snedhuggna hörn, fritt vriden."""
        m = Euler([math.radians(v) for v in rot_]).to_matrix()
        P = []
        for y in (-1, 1):
            for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k = [1 - rnd.uniform(0, taper) for _ in range(2)] + [1]
                v = m @ Vector((x * dim[0] / 2 * k[0], y * dim[1] / 2, z * dim[2] / 2 * k[1]))
                P.append((c[0] + v.x, c[1] + v.y, c[2] + v.z))
        hx(P, mat, lod, gm, "ras")

    def spread(n, r0, r1, dims, mats, lod, y=0.0, tilt=25, gm="concrete", skip=None):
        for _ in range(n):
            a, r = rnd.uniform(0, 360), math.sqrt(rnd.uniform(r0 * r0, r1 * r1))
            d = [rnd.uniform(*q) for q in dims]
            px, _, pz = pol(r, a, 0)
            chunk((px, y + d[1] * rnd.uniform(-.1, .35), pz), d, (rnd.uniform(-tilt, tilt), rnd.uniform(0, 360), rnd.uniform(-tilt, tilt)), rnd.choice(mats), lod, gm)
    disc(RW, F0 - .5, F0, FLOOR, None)
    RO = 3.0 if SV else 3.3
    f1, f2 = rnd.uniform(0, 6), rnd.uniform(0, 6)
    for k in range(48):
        a, b = k * SEG, (k + 1) * SEG
        am = math.radians((a + b) / 2)
        if abs((a + b) / 2 - 180) < 15:                                  # dörröppningen
            continue
        h = max(.7, 3.6 + 2.3 * math.cos(am - 5.6) + .8 * math.sin(3 * am + f1) + .45 * math.sin(7 * am + f2) + rnd.uniform(-.45, .45))
        ym = 1.45
        if not SV:
            sweep([(RI, -BURY), (3.5, -BURY), (3.5, min(h, ym)), (RI, min(h, ym))], a, b, STONE, INNER, STONE, None, STONE, STONE, 2, "concrete", "stump")
        if SV or h > ym + .1:
            sweep([(RI, -BURY if SV else ym), (RO, -BURY if SV else ym), (RO, h + rnd.uniform(-.25, .1)), (RI, h)], a, b, OUTW, INNER, OUTW, None, OUTW, OUTW, 2,
                  "concrete", "stump")
    # rashög inne i stumpen
    hs = [.55 + .35 * math.sin(math.radians(30 * k) * 2 + f1) + rnd.uniform(0, .3) for k in range(12)]
    for k in range(12):
        a, b = 30 * k, 30 * (k + 1)
        if k in (5, 6):
            continue                                                     # fritt innanför dörren
        P = [(0, F0 - .1, 0), pol(2.66, a, F0 - .1), pol(2.66, b, F0 - .1), (0, F0 - .1, .001),
             (0, F0 + 1.35, 0), pol(2.66, a, F0 + hs[k]), pol(2.66, b, F0 + hs[(k + 1) % 12]), (0, F0 + 1.35, .001)]
        hx(P, [None, None, None, STAIR if SV else OUTW, None, None], 2, "concrete", "ras")
    spread(16, .6, 2.1, ((.4, 1.3), (.2, .5), (.3, .9)), [OUTW, STAIR, INNER], 1, F0 + .9)
    for k, (x, ln, lean) in enumerate(((-.48, 3.4, -.5), (.48, 2.3, .35))):       # avslitna rör
        tube((x, F0, .1), (x, F0 + ln, .1), .16, PIPE, 2, 10, "metal", True, "ror")
        tube((x, F0 + ln - .05, .1), (x + lean, F0 + ln + .9, .45), .15, PIPE, 1, 10, "metal", True, "ror")
    if SV:
        for a in (25, 70, 118, 235, 290, 335):                           # skålens stora skalstycken
            r = rnd.uniform(5.2, 8.2)
            chunk(pol(r, a + rnd.uniform(-8, 8), rnd.uniform(.1, .6)), (rnd.uniform(3, 4.6), rnd.uniform(.35, .55), rnd.uniform(2.2, 3.4)),
                  (rnd.uniform(-22, 22), a + rnd.uniform(-30, 30), rnd.uniform(-28, 28)), WALL, 2)
        spread(26, 3.6, 10.5, ((.7, 2.0), (.3, .8), (.6, 1.5)), [WALL, WALL, STAIR], 1)
        spread(22, 3.3, 6.0, ((.6, 1.5), (.3, .8), (.5, 1.2)), [WALL, WALL, STAIR], 1, .15)
        spread(90, 3.3, 11.5, ((.2, .7), (.15, .4), (.2, .6)), [WALL, WALL, STAIR, STAIR, INNER], 0)
        spread(5, 4.5, 10.5, ((1.2, 2.6), (.02, .04), (.9, 1.6)), [ROOF], 1, .12, 7)
        for x0, z0, x1, z1 in ((-2.35, -7.1, -2.35, -2.2), (2.35, -7.1, 2.35, -2.2), (-2.5, -7.25, 2.5, -7.25)):       # driftrummets väggstumpar
            n = 7
            for i in range(n):
                p, q = i / n, (i + 1) / n
                xa, xb, za, zb = x0 + (x1 - x0) * p, x0 + (x1 - x0) * q, z0 + (z1 - z0) * p, z0 + (z1 - z0) * q
                if x0 != x1 and -1.7 < (xa + xb) / 2 < 0:
                    continue
                e = .15
                box(min(xa, xb) - (e if x0 == x1 else 0), max(xa, xb) + (e if x0 == x1 else 0), -BURY, rnd.uniform(.5, 2.3),
                    min(za, zb) - (e if z0 == z1 else 0), max(za, zb) + (e if z0 == z1 else 0), WALL, 2, "concrete", "stump")
        box(-2.2, 2.2, F0 - .4, F0 - .02, -7.1, -3.0, FLOOR, 2, "concrete", "golv")
        spread(1, 5.0, 5.0, ((3.6, 3.7), (.2, .22), (2.4, 2.5)), [ROOF], 2, .9, 16)
    else:
        for a in (40, 100, 215, 300):                                    # murstycken ur trumman
            chunk(pol(rnd.uniform(5, 7.2), a, rnd.uniform(.1, .5)), (rnd.uniform(1.8, 3), rnd.uniform(.35, .5), rnd.uniform(1.4, 2.2)),
                  (rnd.uniform(-25, 25), rnd.uniform(0, 360), rnd.uniform(-25, 25)), BRICK, 2)
        spread(30, 3.8, 8, ((.4, 1.3), (.25, .5), (.35, .9)), [BRICK, BRICK, STONE], 1)
        spread(26, 3.6, 5.6, ((.4, 1.1), (.25, .5), (.35, .9)), [BRICK, BRICK, STONE], 1, .12)
        spread(100, 3.7, 8.5, ((.15, .5), (.12, .3), (.15, .4)), [BRICK, BRICK, BRICK, BRICK, INNER], 0)
        spread(7, 4, 8, ((1.4, 2.8), (.02, .04), (.9, 1.6)), [COPPER], 2, .14, 9, "metal")
        spread(10, 3.8, 8, ((2.0, 3.6), (.12, .16), (.1, .14)), [WOOD], 1, .16, 6, "wood")
        chunk(pol(5.6, 165, .75), (2.6, 1.5, 2.2), (28, 40, 12), TANK, 2, "metal", .12)                      # cisternen, hopslagen

# ---------------------------------------------------------------- mesh
VIS = []
for f in faces:
    if f[1] not in VIS:
        VIS.append(f[1])
VIS.sort()


def flat_uv(pts, mat):
    n = newell(pts).normalized()
    out = []
    for x, y, z in pts:
        if abs(n.y) > 0.7:
            u, v = x, z
        elif abs(n.x) > abs(n.z):
            u, v = z, y
        else:
            u, v = x, y
        out.append((u / 2, v / 2))
    return out


def mesh(name, fl, mats):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    V, F, MI, UV, NO = [], [], [], [], []
    for pts, m, nor, d, uv in fl:
        n = newell([B(p) for p in pts]).normalized()
        order = list(range(len(pts)))
        if d is not None and n.dot(Vector(B(d))) < 0:
            order.reverse()
            n = -n
        uv = uv or flat_uv(pts, m)
        base = len(V)
        for j in order:
            V.append(B(pts[j]))
            u = uv[j]
            UV.append((u[1], u[0]) if m in SWAP else u)
            NO.append(Vector(B(nor[j])).normalized() if nor else n)
        F.append(tuple(range(base, base + len(pts))))
        MI.append(mats.index(m))
    me.from_pydata(V, [], F)
    lay = me.uv_layers.new(name="UVMap")
    for i, u in enumerate(UV):
        lay.data[i].uv = u
    for p, mi in zip(me.polygons, MI):
        p.material_index = mi
        p.use_smooth = True
    me.normals_split_custom_set([tuple(n) for n in NO])
    return ob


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


def coplanar(fl, tol=0.002):
    """Överlappande ytor i samma plan med samma riktning (= flimmer)."""
    g, hits = collections.defaultdict(list), []
    for pts, m, _, d, _ in fl:
        n = newell(pts)
        if n.length < 2e-5:
            continue
        n.normalize()
        if d is not None and n.dot(Vector(d)) < 0:
            n = -n
        g[tuple(round(c, 2) + 0.0 for c in n)].append((n.dot(sum((Vector(p) for p in pts), Vector()) / len(pts)), n, pts, m))
    for it in g.values():
        it.sort(key=lambda t: t[0])
        for i, (d, n, a, ma) in enumerate(it):
            ax = max(range(3), key=lambda k: abs(n[k]))
            ks = [k for k in range(3) if k != ax]
            A = [[p[k] for k in ks] for p in a]
            lo, hi = [min(p[k] for p in A) for k in (0, 1)], [max(p[k] for p in A) for k in (0, 1)]
            for d2, _, b, mb in it[i + 1:]:
                if d2 - d > tol:
                    break
                C = [[p[k] for k in ks] for p in b]
                if any(min(p[k] for p in C) > hi[k] or max(p[k] for p in C) < lo[k] for k in (0, 1)):
                    continue
                if clip_area(A, C) > 3e-4:
                    hits.append((ma[9:], mb[9:], tuple(round(sum(p[k] for p in a) / len(a), 2) for k in range(3)),
                                 tuple(round(sum(p[k] for p in b) / len(b), 2) for k in range(3))))
    return hits


def aabb(P):
    return [min(p[k] for p in P) for k in range(3)], [max(p[k] for p in P) for k in range(3)]


def planes(P):
    c, pl = Vector([sum(p[k] for p in P) / 8 for k in range(3)]), []
    for q in QUADS:
        n = newell([P[j] for j in q])
        if n.length > 1e-7:
            n.normalize()
            a = sum((Vector(P[j]) for j in q), Vector()) / 4
            pl.append((n, n.dot(a)) if n.dot(c - a) < 0 else (-n, -n.dot(a)))
    return pl


def blocked(items):
    bad = []
    for o in openings:
        s, c = cs(o["a"])
        pts = []
        for i in range(9):
            u = (i / 8 - .5) * (o["w"] - .08)
            for j in range(9):
                y = o["y"] + .04 + (o["h"] - .08) * j / 8
                for k in range(7):
                    n = (k / 6 - .5) * (o["t"] + .25)
                    pts.append(Vector((o["x"] + s * n + c * u, y, o["z"] + c * n - s * u)))
        lo, hi = aabb(pts)
        for P in items:
            mn, mx = aabb(P)
            if all(mn[k] < hi[k] and mx[k] > lo[k] for k in range(3)):
                pl = planes(P)
                if any(all(n.dot(p) <= d - 1e-4 for n, d in pl) for p in pts):
                    bad.append((o["model"], o["a"], round(o["y"], 2), [round(v, 2) for v in mn + mx]))
    return bad


bpy.ops.wm.read_factory_settings(use_empty=True)
info = {"kind": KIND, "name": NAME, "openings": openings, "F0": F0, "YT": YT, "A0": A0, "A1": A1, "SEG": SEG, "NSEG": NSEG, "RISE": RISE, "OPENW": OPENW,
        "line": [round(yline(t / 2), 4) for t in range(2 * NSEG + 1)], "tris": {}}
short = "VTornRuin" if RUIN else "VTorn"
for lod in (0, 1, 2):
    fl = [(p, m, n, d, uv) for p, m, n, d, l, uv in faces if l >= lod]
    mesh(f"{short}_LOD{lod}", fl, VIS)
    cp, bl = coplanar(fl), blocked([P for P, l, _ in solids if l >= lod])
    print(f"LOD{lod} COPLANAR {len(cp)} HAL_BLOCKERADE {len(bl)}")
    for h in cp[:12]:
        print("  CP", h)
    for h in bl[:12]:
        print("  HAL", h)
bl = blocked([P for P, _, _ in cols])
print("KOLLIDER HAL_BLOCKERADE", len(bl))
for h in bl[:12]:
    print("  HAL", h)
cf = []
for P, m, _ in cols:
    cen = Vector([sum(p[k] for p in P) / 8 for k in range(3)])
    for q in QUADS:
        idx = []
        for j in q:
            if all((Vector(P[j]) - Vector(P[k])).length > 1e-5 for k in idx):
                idx.append(j)
        pts = [P[j] for j in idx]
        if len(pts) > 2 and newell(pts).length > 1e-7:
            cf.append((pts, m, None, sum((Vector(p) for p in pts), Vector()) / len(pts) - cen, None))
used = sorted({c[1] for c in cols})
mesh(f"UTM_{short}", cf, used)["usage"] = "Building"
mesh(f"UTM_{short}_FireGeo", cf, used)["usage"] = "FireGeo"
for n, o in enumerate([o for o in openings if o["kind"] in PRT], 1):
    s, c = cs(o["a"])
    q = [(o["x"] + c * u, y, o["z"] - s * u) for u, y in ((-o["w"] / 2, o["y"]), (o["w"] / 2, o["y"]), (o["w"] / 2, o["y"] + o["h"]), (-o["w"] / 2, o["y"] + o["h"]))]
    mesh(f"PRT_{n:02d}", [(q, PRT[o["kind"]], None, None, None)], [PRT[o["kind"]]])
for ob in bpy.context.scene.objects:
    ob.select_set(True)
    if not ob.name.startswith("PRT"):
        info["tris"][ob.name] = sum(len(p.vertices) - 2 for p in ob.data.polygons)
import os as _os, sys as _sys; _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "riktning")); import riktning  # noqa: E401,E702
riktning.vrid_scen(OUT_FBX)                          # framsidan mot +Z (pilen), se tools/riktning/riktning.py
bpy.ops.export_scene.fbx(filepath=OUT_FBX, use_selection=True, object_types={"MESH"}, use_custom_props=True,
                         add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="OFF")
info["cols"] = [[[[round(v, 4) for v in p] for p in P], t] for P, _, t in cols]
al = [p for f in faces for p in f[0]]
info["bounds"] = [min(p[k] for p in al) for k in range(3)] + [max(p[k] for p in al) for k in range(3)]
info["mats"] = VIS
json.dump(info, open(OUT_JSON, "w", encoding="utf-8"))
print("VATTENTORN OK", KIND, info["tris"], "gränser", [round(v, 2) for v in info["bounds"]], "A1", A1 % 360, "steg", NSTEP, round(RISE, 4),
      "öppningar", len(openings))

# ---------------------------------------------------------------- förhandsbilder
if PREV:
    C = {WALL: (.6, .59, .56), INNER: (.8, .79, .74), FLOOR: (.45, .45, .44), STAIR: (.55, .55, .54), STEEL: (.3, .32, .34), PIPE: (.2, .38, .55),
         ROOF: (.25, .25, .26), FLASH: (.35, .37, .39), STONE: (.42, .42, .43), BRICK: (.42, .17, .12), COPPER: (.36, .58, .5), WOOD: (.55, .42, .28),
         WHITE: (.85, .86, .86), TANK: (.35, .42, .36), RED: (.75, .08, .05), STREAK: (.3, .28, .25)}
    for m, c in C.items():
        if m in bpy.data.materials:
            bpy.data.materials[m].diffuse_color = (*c, 1)
    for ob in bpy.context.scene.objects:
        ob.hide_render = ob.name != f"{short}_LOD0"
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.color_type, sc.display.shading.light = "MATERIAL", "STUDIO"
    sc.display.shading.show_cavity = True
    sc.display.shading.show_backface_culling = True
    sc.render.resolution_x, sc.render.resolution_y = 900, 900
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.world = bpy.data.worlds.new("w")
    mid = pol(2.1, A0 + 40 * SEG + 20, 0)
    V = [("ute", (-22, 3, -36), (0, 14, 0), 28), ("entre", (-7, 2.2, -15), (0, 3, -3), 28), ("skaft", (.3, 1.75, -2.3), (0, 2.2, 1), 14),
         ("trappa", pol(2.1, A0 + 45, yline(6) + 1.7), pol(2.1, A0 + 110, yline(15) + 1.2), 16)]
    if SV:
        V += [("tak", (-9, 33, -16), (0, 26, 0), 30), ("huv", pol(2.2, A1 + 60, YT + 1.7), pol(1.5, A1 - 60, YT + .6), 14),
              ("drift", (2.0, 1.75, -3.6), (-1.2, 1.2, -7), 15), ("utsikt", (-3, YT + 1.6, -7), (0, YT + .8, 0), 20)]
    else:
        V += [("trumma", pol(3.6, A1 + 60, YT + 1.7), pol(2.5, A1 - 20, YT + 1.0), 14), ("tak", (-14, 26, -18), (0, 21, 0), 30),
              ("utifran", pol(3.5, A1 + 180, YT + 1.7), pol(3.5, A1 + 260, YT + 1.5), 14)]
    for name, loc, tgt, lens in V:
        cam.location = B(loc)
        cam.data.lens = lens
        cam.data.clip_start = .05
        cam.rotation_euler = (Vector(B(tgt)) - Vector(B(loc))).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{PREV}{KIND}_{name}.png"
        bpy.ops.render.render(write_still=True)
