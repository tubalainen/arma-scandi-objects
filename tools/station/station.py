r"""Svensk landsortsstation (1890-tal, 2000-talsskick): stationshus, godsmagasin, perrong, spår, stoppbock, ruin.

    blender.exe -b --factory-startup --python tools\station\station.py -- <ut-mapp> <ut.json> [<blend>]

Enfusion (x öst, y upp, z norr) -> Blender (x, z, y). Söder (-z) = gatan, norr (+z) = perrong och spår.
Allt är slutna konvexa solider (samma metod som radhusen), inga BOXVOL. Rutor ur grafikatlasen läggs med eget UV.
"""
import collections, json, math, random, sys
from pathlib import Path
import bmesh, bpy
from mathutils import Euler, Vector
sys.path.append(str(Path(__file__).resolve().parents[1] / "riktning")); import virke  # noqa: E401,E402,E702

HERE = Path(__file__).resolve().parent
argv = sys.argv[sys.argv.index("--") + 1:]
OUT, OUT_JSON = Path(argv[0]), argv[1]
M = "SO_Station_"
ATLAS = json.loads((HERE / "grafik.json").read_text(encoding="utf-8"))
GM = {"wood": "wood_EA270CE454C419FD", "concrete": "concrete_1A05231C3FD1627A", "roof": "tiles_roof_075A6208C03D9D6E",
      "floor": "wood_floor_C727F17C8DD315A7", "metal": "metal_CE9253778DD8FBDE", "plaster": "brick_plastered_D0043AC39640A2C5"}
PRT = {"w182": "PRT_130x182_A_EM", "w142": "PRT_130x142_A_EM_32EEDB65CD635FAA", "w72": "PRT_130x72_A_EM",
       "glass": "PRT_DOOR_EXT_GLASS_A_EM_EBB2191AB49E6C11", "metal": "PRT_DOOR_EXT_A_EM_85F26F5A188BEBB9", "inner": "PRT_DOOR_INT_A_8E55D99EDC035CEA"}
PRT["w182"] = PRT["w72"] = PRT["w142"]                 # samma portalmaterial, bara ytan skiljer
VIS = [M + n for n in ("Panel", "Trim", "Plinth", "Roof", "IntWall", "Wainscot", "Floor", "Stone", "Tile", "Wood", "Metal", "Steel",
                       "Brick", "Asphalt", "AsphaltOld", "StoneWorn", "Edge", "Line", "Ballast", "Rail", "Grafik", "GrafikLjus")]
UVM = collections.defaultdict(lambda: 2.0, {M + k: v for k, v in dict(Panel=1.2, Wainscot=1.0, Floor=1.4, Tile=1.0, Metal=1.0, Steel=1.0, Rail=1.0, Wood=1.2, Stone=1.6).items()})
VERT = {M + "Panel", M + "Wainscot"}

F0, CEIL0, SLAB, F1, CEIL1, TOP, T, BURY = 0.55, 3.2, 0.30, 4.05, 2.7, 7.05, 0.30, 0.80
X0, X1, Z0, Z1 = -9.0, 9.0, -4.5, 4.5
XI0, XI1, ZI0, ZI1 = X0 + T, X1 - T, Z0 + T, Z1 - T
TAN, RT, OV, OG = math.tan(math.radians(32)), 0.24, 0.50, 0.45
RX = 2.60                                              # frontespisens halva bredd
GX1, GZ, GTOP, GT = 16.0, 3.40, 3.55, 0.25             # godsmagasin x 9..16, z +-3.4
GTAN = math.tan(math.radians(27))
PZ1, PT, PX = 9.50, 0.53, 20.0                         # perrongkant, höjd, halva längden
P2 = 0.06

Solid = collections.namedtuple("Solid", "pts faces mats lods col tag cells")
solids = []
QF = [(0, 3, 7, 4), (1, 2, 6, 5), (0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7)]    # -x +x -y +y -z +z


def solid(pts, faces, mats, lods="012", col="wood", tag="", cells=None):
    if isinstance(mats, str):
        mats = [mats] * len(faces)
    keep = [k for k, m in enumerate(mats) if m]
    solids.append(Solid([tuple(p) for p in pts], [faces[k] for k in keep], [M + mats[k] for k in keep], lods, col, tag,
                        [(cells or {}).get(k) for k in keep]))


def box(x0, x1, y0, y1, z0, z1, mats, lods="012", col="wood", tag="", cells=None):
    x0, x1 = sorted((x0, x1)); z0, z1 = sorted((z0, z1))
    if min(x1 - x0, y1 - y0, z1 - z0) < 1e-4:
        return
    solid([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
          QF, mats, lods, col, tag, cells)


def prism(ax, a0, a1, prof, mats, lods="012", col="wood", tag="", cells=None):
    """konvex profil utdragen längs x (profil [(z, y)]) eller z (profil [(x, y)]). mats: [ände0, ände1, kant0, ...]"""
    n = len(prof)
    a0, a1 = sorted((a0, a1))
    P = (lambda a, q: (a, q[1], q[0])) if ax == "x" else (lambda a, q: (q[0], q[1], a))
    pts = [P(a, q) for a in (a0, a1) for q in prof]
    faces = [tuple(range(n)), tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    solid(pts, faces, mats, lods, col, tag, cells)


def nob(mat, k):
    return [None if j == k else mat for j in range(6)]


def slab_uv(cell, x, y, z, w, h, face, t=0.03, lods="01", mat="Metal", lit=False, col=None, tag="skylt", back=None):
    """Skylt: tunn låda vars baksida ligger i (x, y, z)-planet, mitt i (x, y); face: "+z" "-z" "+x" "-x" (dit bilden vetter)."""
    k = {"-x": 0, "+x": 1, "-z": 4, "+z": 5}[face]
    m = [mat] * 6
    m[k] = "GrafikLjus" if lit else "Grafik"
    cells = {k: cell}
    o = k ^ 1
    if back:
        m[o], cells[o] = m[k], back
    else:
        m[o] = None
    s = 1 if face[0] == "+" else -1
    if face[1] == "z":
        box(x - w / 2, x + w / 2, y - h / 2, y + h / 2, z, z + s * t, m, lods, col, tag, cells)
    else:
        box(x, x + s * t, y - h / 2, y + h / 2, z - w / 2, z + w / 2, m, lods, col, tag, cells)


# ------------------------------------------------------------------ öppningar
DIM = {"w182": (1.30, 1.82), "w142": (1.30, 1.42), "w72": (1.30, 0.72), "glass": (1.42, 2.45), "metal": (2.02, 2.45), "inner": (1.02, 2.06)}
WALLC = {"front": ("z", Z0 + T / 2, T), "back": ("z", Z1 - T / 2, T), "left": ("x", X0 + T / 2, T), "right": ("x", X1 - T / 2, T),
         "gfront": ("z", -GZ + GT / 2, GT), "gback": ("z", GZ - GT / 2, GT), "gright": ("x", GX1 - GT / 2, GT)}
openings = []


def op(kind, wall, u, sill, lev=0, yaw=0, w=None, h=None, leaf=""):
    ax, c, t = WALLC[wall] if isinstance(wall, str) else (wall[0], wall[1], 2 * P2)
    w0, h0 = DIM.get(kind, (w, h))
    openings.append(dict(kind=kind, wall=wall if isinstance(wall, str) else f"{ax}{c}{'' if lev == 0 else 'u'}", ax=ax, c=c, t=t, u=u,
                         y=(F0, F1)[lev] + sill, w=w or w0, h=h or h0, yaw=yaw, level=lev, leaf=leaf))


for x in (-7.0, -3.70, 3.70, 7.0):
    if x != 7.0:
        op("w182", "front", x, 0.90)
    op("w182", "back", x, 0.90, yaw=180)
    op("w142", "front", x, 0.85, 1)
    op("w142", "back", x, 0.85, 1, 180)
op("w72", "front", 7.0, 2.00)
for x in (-0.95, 0.95):
    op("w142", "front", x, 0.85, 1)
    op("w142", "back", x, 0.85, 1, 180)
for z, k in ((-2.4, "w182"), (2.1, "w182")):
    op(k, "left", z, 0.90, yaw=90)
for z in (-2.4, 2.4):
    op("w142", "left", z, 0.85, 1, 90)
    op("w142", "right", z, 0.85, 1, 270)
for x, l in ((-0.78, "L"), (0.78, "R")):               # dubbla glasdörrar, slår utåt (dörrset öppnar mot lokal +Z)
    op("glass", "front", x, 0, yaw=180, leaf=l)
    op("glass", "back", x, 0, yaw=0, leaf=l)
op("metal", "gfront", 12.5, 0, yaw=180)
op("metal", "gback", 12.5, 0, yaw=0)
for x in (10.3, 14.7):
    op("w72", "gfront", x, 1.70)
    op("w72", "gback", x, 1.70, yaw=180)
op("w72", "gright", 0.0, 1.70, yaw=270)
op("inner", "right", 2.45, 0, yaw=90)                  # förvaring -> godsmagasin
XA, XB, XC = -4.90, 2.94, 4.46                         # plan 1: kontor|hall, hall|trappa, trappa|wc och förvaring
op("open", ("x", XA), -2.5, 1.00, w=2.20, h=1.65)      # kioskdisk
op("inner", ("x", XA), 3.35, 0, yaw=270)               # kontor
op("inner", ("z", -0.55), -5.65, 0, yaw=0)             # kiosk -> kontor, slår in i kontoret
op("open", ("x", XB), -3.50, 0, w=1.25, h=2.40)        # hall -> trappa/wc
op("open", ("x", XB), 3.10, 0, w=1.40, h=2.40)         # hall -> förvaring
op("inner", ("x", XC), -3.40, 0, yaw=90)               # wc
XU, XE, XK = 2.94, 5.66, -2.88                         # plan 2
op("inner", ("x", XU), 3.10, 0, 1, 270)                # vardagsrum
op("inner", ("x", XE), -2.40, 0, 1, 90)                # badrum
op("inner", ("x", XE), 1.00, 0, 1, 90)                 # sovrum
op("open", ("x", XK), -1.60, 0, 1, w=1.30, h=2.25)     # kök
op("inner", ("x", XK), 1.40, 0, 1, 270)                # arbetsrum
WALLS = [("x", XA, ZI0, ZI1, 0), ("z", -0.55, XI0, XA - P2, 0), ("x", XB, ZI0, ZI1, 0), ("x", XC, ZI0, 2.0, 0), ("z", -1.16, XC + P2, XI1, 0),
         ("x", XU, ZI0, ZI1, 1), ("x", XE, ZI0, ZI1, 1), ("z", -0.84, XE + P2, XI1, 1), ("x", XK, ZI0, ZI1, 1), ("z", -0.24, XI0, XK - P2, 1)]


def hole(o, grow=0.0):
    b = 0 if o["kind"][0] == "w" else 0.01
    return o["u"] - o["w"] / 2 - grow, o["u"] + o["w"] / 2 + grow, o["y"] - (grow if o["kind"][0] == "w" else b), o["y"] + o["h"] + grow


def on(wall, lev=None):
    return [o for o in openings if o["wall"] == wall and (lev is None or o["level"] == lev)]


def pieces(a0, a1, y0, y1, holes):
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


def wbox(ax, c0, c1, a, b, y0, y1, m, **kw):
    """låda i en vägg: ax = normalaxel, m = [normal-, normal+, ändar, y-, y+]"""
    if ax == "x":
        box(c0, c1, y0, y1, a, b, [m[0], m[1], m[3], m[4], m[2], m[2]], **kw)
    else:
        box(a, b, y0, y1, c0, c1, [m[2], m[2], m[3], m[4], m[0], m[1]], **kw)


def under(z):
    return TOP + (Z1 - abs(z)) * TAN


def gunder(z):
    return GTOP + (GZ - abs(z)) * GTAN


def xunder(x):
    return TOP + (RX - abs(x)) * TAN


# ------------------------------------------------------------------ ytterväggar
def outer(name, a0, a1, y1, inner, base=-BURY, end="Trim"):
    ax, c, t = WALLC[name]
    out = 0 if c < 0 or name == "gfront" else 1
    if name in ("right", "gright"):
        out = 1
    for ya, yb, skin, inn in ((base, F0, "Plinth", "Plinth"), (F0, y1, "Panel", inner)):
        for a, b, lo, hi in pieces(a0, a1, ya, yb, [hole(o) for o in on(name)]):
            m = [inn, inn, "Trim" if skin == "Panel" else skin, "Trim", "Trim"]
            m[out] = skin
            if skin == "Panel" and (a == a0 or b == a1):          # synliga ändar (hörn) täcks av hörnbrädor
                m[2] = "Trim"
            wbox(ax, c - t / 2, c + t / 2, a, b, lo, hi, m, col="concrete" if skin == "Plinth" else "wood", tag="ext")


outer("front", X0, X1, TOP, "IntWall")
outer("back", X0, X1, TOP, "IntWall")
outer("left", ZI0, ZI1, TOP, "IntWall")
outer("right", ZI0, ZI1, TOP, "IntWall")
outer("gfront", X1, GX1, GTOP, "Wainscot")
outer("gback", X1, GX1, GTOP, "Wainscot")
outer("gright", -GZ + GT, GZ - GT, GTOP, "Wainscot")
for x in (X0, XI1):
    prism("x", x, x + T, [(Z0, TOP), (Z1, TOP), (0, under(0))], "Panel", tag="gable")
prism("x", GX1 - GT, GX1, [(-GZ, GTOP), (GZ, GTOP), (0, gunder(0))], "Panel", tag="gable")
for z in (Z0, ZI1):
    prism("z", z, z + T, [(-RX, TOP), (RX, TOP), (0, xunder(0))], "Panel", tag="gable")

# innerväggar
for ax, c, a0, a1, lev in WALLS:
    F, H = (F0, F1)[lev], (CEIL0, CEIL1)[lev]
    nm = f"{ax}{c}{'' if lev == 0 else 'u'}"
    for a, b, lo, hi in pieces(a0, a1, F, F + H, [hole(o) for o in on(nm)]):
        wbox(ax, c - P2, c + P2, a, b, lo, hi, ["IntWall"] * 3 + ["Trim", "Trim"], col="plaster", tag="inner")

# bjälklag
ST0, ST1, SX0, SX1, NR = -2.80, 2.00, XB + P2, XC - P2, 19     # trappa längs z, 1.40 bred
RISE, TREAD, WELL = (F1 - F0) / NR, (ST1 - ST0) / (NR - 1), -2.00
fl = lambda m: ["IntWall", "IntWall", "IntWall", m, "IntWall", "IntWall"]      # noqa: E731
box(XI0, XA, F0 - SLAB, F0, ZI0, ZI1, fl("Floor"), col="floor", tag="slab0")
box(XA, XI1, F0 - SLAB, F0, ZI0, ZI1, fl("Stone"), col="concrete", tag="slab0")
box(X1, GX1 - GT, F0 - SLAB, F0, -GZ + GT, GZ - GT, fl("Edge"), col="concrete", tag="slab0")
for x0, x1, z0, z1 in ((XI0, SX0, ZI0, ZI1), (SX0, SX1, ZI0, WELL), (SX0, SX1, ST1, ZI1), (SX1, XI1, ZI0, ZI1)):
    box(x0, x1, F1 - SLAB, F1, z0, z1, fl("Floor"), col="floor", tag="slab1")
box(XI0, XI1, TOP - SLAB, TOP, ZI0, ZI1, "IntWall", tag="attic")
box(X1, GX1 - GT, GTOP - SLAB, GTOP, -GZ + GT, GZ - GT, "Wainscot", tag="attic")

# trappa: täta steg, kollider = ramp, räcken med spjälor
for k in range(NR - 1):
    box(SX0, SX1, F0, F0 + (k + 1) * RISE, ST0 + k * TREAD, ST0 + (k + 1) * TREAD, ["IntWall"] * 3 + ["Floor", "Trim", "IntWall"], col=None, tag="stair")
prism("x", SX0, SX1, [(ST0 - TREAD, F0), (ST1, F0), (ST1, F1)], "Floor", lods="", col="floor", tag="ramp")


def nose(z):
    return F0 + (z - ST0) / TREAD * RISE + RISE


for x in (SX0 + 0.07, SX1 - 0.07):                              # ledstänger på båda väggarna
    prism("x", x - 0.02, x + 0.02, [(ST0, nose(ST0) + 0.86), (ST1, nose(ST1) + 0.86), (ST1, nose(ST1) + 0.91), (ST0, nose(ST0) + 0.91)], "Wood", "01", None, "rail")


def rail(ax, c, a0, a1, y, h=1.0, mat="Trim", top="Wood", gap=0.12, slope=0.0, col="wood", lods="01"):
    """räcke med spjälor längs x eller z; slope = höjdändring per meter"""
    yy = lambda a: y + (a - a0) * slope                          # noqa: E731
    pr = "z" if ax == "x" else "x"                               # räcket går längs ax, profilen dras tvärs
    band = lambda lo, hi, t, m, l, cc: prism(pr, c - t, c + t, [(a0, yy(a0) + lo), (a1, yy(a1) + lo), (a1, yy(a1) + hi), (a0, yy(a0) + hi)], m, l, cc, "rail")  # noqa: E731
    band(h - 0.05, h, 0.03, top, lods, None)
    band(0.07, 0.11, 0.015, mat, lods, None)
    band(0.0, h, 0.02, mat, "", col)
    n = max(1, round((a1 - a0 - 0.05) / gap))
    for k in range(n + 1):
        a = a0 + 0.025 + k * (a1 - a0 - 0.05) / n
        q = 0.022 if k in (0, n) else 0.010
        if ax == "x":
            box(a - q, a + q, yy(a) - 0.01, yy(a) + h - 0.04, c - q, c + q, mat, "01" if k in (0, n) else "0", None, "rail")
        else:
            box(c - q, c + q, yy(a) - 0.01, yy(a) + h - 0.04, a - q, a + q, mat, "01" if k in (0, n) else "0", None, "rail")


rail("z", SX1 + 0.05, WELL - 0.03, ST1, F1)
rail("x", WELL - 0.05, SX0 + 0.005, SX1 + 0.02, F1)

# ------------------------------------------------------------------ inklädnad per rum
ROOMS = [("hall", 0, XA + P2, XB - P2, ZI0, ZI1, "Wainscot", 1.15), ("trapp", 0, SX0, SX1, ZI0, ST0 - 0.02, "Wainscot", 1.15),
         ("kiosk", 0, XI0, XA - P2, ZI0, -0.61, "Trim", 0.10), ("kontor", 0, XI0, XA - P2, -0.49, ZI1, "Trim", 0.10),
         ("wc", 0, XC + P2, XI1, ZI0, -1.22, "Tile", 2.10),
         ("kok", 1, XI0, XK - P2, ZI0, -0.30, "Trim", 0.10), ("arbetsrum", 1, XI0, XK - P2, -0.18, ZI1, "Trim", 0.10),
         ("vardagsrum", 1, XK + P2, XU - P2, ZI0, ZI1, "Trim", 0.10), ("bad", 1, XE + P2, XI1, ZI0, -0.90, "Tile", 2.10),
         ("sovrum", 1, XE + P2, XI1, -0.78, ZI1, "Trim", 0.10)]
for nm, lev, x0, x1, z0, z1, mat, h in ROOMS:
    F, t = (F0, F1)[lev], 0.012
    for side, c, s in (("x", x0, 1), ("x", x1, -1), ("z", z0, 1), ("z", z1, -1)):
        if nm == "trapp" and side == "z" and s < 0:
            continue
        hs = [hole(o, 0.0 if mat == "Tile" else 0.08) for o in openings if o["level"] == lev and o["ax"] == side and abs(o["c"] - c) < 0.2]
        a0, a1 = (z0, z1) if side == "x" else (x0 + t, x1 - t)
        for a, b, lo, hi in pieces(a0, a1, F + 0.001, F + h, hs):
            wbox(side, c, c + s * t, a, b, lo, hi, [mat, mat, mat, mat, "Trim"], lods="0", col=None, tag="clad")
            if mat == "Wainscot" and hi == F + h:
                if side == "z":
                    a, b = max(a, x0 + 0.03), min(b, x1 - 0.03)
                wbox(side, c, c + s * 0.03, a, b, hi, hi + 0.05, ["Trim"] * 5, lods="0", col=None, tag="clad")
    if mat == "Tile":
        box(x0 + t, x1 - t, F - 0.01, F + 0.006, z0 + t, z1 - t, "Tile", "01", None, "clad")


# ------------------------------------------------------------------ tak
def saddle(ax, a0, a1, half, base, tan, over, e0="Trim", e1="Trim", inner=None, col="roof", mat="Roof", rt=RT):
    """sadeltak längs ax. inner: börja vid |t| = inner i stället för takfoten"""
    f = lambda t: base + (half - abs(t)) * tan                   # noqa: E731
    e = half + over if inner is None else inner
    for s in (-1, 1):
        prism(ax, a0, a1, [(s * e, f(e)), (0, f(0)), (0, f(0) + rt), (s * e, f(e) + rt)], [e0, e1, "Trim", None, mat, "Trim"], col=col, tag="roof")


# huvudtaket: takfoten bryts vid frontespiserna
saddle("x", X0 - OG, -RX, Z1, TOP, TAN, OV)
saddle("x", RX, X1 + OG, Z1, TOP, TAN, OV)
saddle("x", -RX, RX, Z1, TOP, TAN, 0, e0=None, e1=None, inner=Z1 - 0.12)
ZV = Z1 - RX                                                       # där frontespisens nock möter huvudtaket
for s in (-1, 1):
    a, b = sorted((s * (ZV - 0.3), s * (Z1 + OV + 0.05)))
    saddle("z", a, b, RX, TOP, TAN, 0.40)
    n0, n1 = sorted((s * (ZV - 0.05), s * (Z1 + OV + 0.07)))
    prism("z", n0, n1, [(-0.15, xunder(0.15) + RT - 0.02), (0.15, xunder(0.15) + RT - 0.02), (0, xunder(0) + RT + 0.05)], "Roof", col=None, tag="roof")
    # vindskivor på frontespisen
    zf = s * (Z1 + OV + 0.05)
    for q in (-1, 1):
        e = RX + 0.42
        prism("z", zf, zf + s * 0.03, [(q * e, xunder(e) - 0.05), (0, xunder(0) - 0.05), (0, xunder(0) + RT + 0.03), (q * e, xunder(e) + RT + 0.03)],
              ["Trim", "Trim", "Trim", None, "Trim", "Trim"], col=None, tag="roof")
ry = under(0) + RT
prism("x", X0 - OG - 0.02, X1 + OG + 0.02, [(-0.16, ry - 0.12), (0.16, ry - 0.12), (0, ry + 0.05)], "Roof", col=None, tag="roof")
for x, d in ((X0 - OG, -1), (X1 + OG, 1)):
    for q in (-1, 1):
        e = Z1 + OV + 0.02
        prism("x", x, x + d * 0.03, [(q * e, under(e) - 0.05), (0, under(0) - 0.05), (0, under(0) + RT + 0.03), (q * e, under(e) + RT + 0.03)],
              ["Trim", "Trim", "Trim", None, "Trim", "Trim"], col=None, tag="roof")
saddle("x", X1, GX1 + 0.35, GZ, GTOP, GTAN, 0.40, e0=None)
gy = gunder(0) + RT
prism("x", X1, GX1 + 0.37, [(-0.15, gy - 0.10), (0.15, gy - 0.10), (0, gy + 0.05)], ["Roof", "Roof", None, "Roof", "Roof"], col=None, tag="roof")
for q in (-1, 1):
    e = GZ + 0.42
    prism("x", GX1 + 0.35, GX1 + 0.38, [(q * e, gunder(e) - 0.05), (0, gunder(0) - 0.05), (0, gunder(0) + RT + 0.03), (q * e, gunder(e) + RT + 0.03)],
          ["Trim", "Trim", "Trim", None, "Trim", "Trim"], col=None, tag="roof")
# hängrännor och stuprör
for s in (-1, 1):
    ze, y = s * (Z1 + OV), under(Z1 + OV) + RT - 0.13
    for x0, x1 in ((X0 - OG + 0.01, -RX - 0.42), (RX + 0.42, X1 + OG - 0.01)):
        box(x0, x1, y, y + 0.10, ze + s * 0.004, ze + s * 0.12, "Metal", col=None, tag="gutter")
    ze, y = s * (GZ + 0.40), gunder(GZ + 0.40) + RT - 0.13
    box(X1 + 0.03, GX1 + 0.34, y, y + 0.10, ze + s * 0.004, ze + s * 0.12, "Metal", col=None, tag="gutter")
for x in (X0 + 0.22, X1 - 0.22):                                   # stuprör, bara på gatusidan ända ned (perrongsidan går genom skärmtaket)
    for s in (-1, 1):
        box(x - 0.04, x + 0.04, -0.05 if s < 0 else PT, under(Z1 + 0.1) - 0.02, s * (Z1 + 0.07), s * (Z1 + 0.15), "Metal", "01", None, "gutter")
# skorstenar
for x, z in ((-4.9, 0.75), (5.0, -0.75)):
    box(x - 0.35, x + 0.35, TOP + 1.2, ry + 0.75, z - 0.35, z + 0.35, "Brick", col="concrete", tag="chimney")
    box(x - 0.43, x + 0.43, ry + 0.75, ry + 0.87, z - 0.43, z + 0.43, "Brick", col="concrete", tag="chimney")
    box(x - 0.30, x + 0.30, ry + 0.87, ry + 0.95, z - 0.30, z + 0.30, "Metal", "01", None, "chimney")

# ------------------------------------------------------------------ utvändiga snickerier
BAND = [(F0, F0 + 0.10), (F1 - 0.32, F1 - 0.14)]


def facade(ax, face, d, a0, a1, top, wall, keep0=(), bands=BAND, corners=(True, True), low=F0):
    """foder, hörnbrädor, band och lockläkt på en fasad. face = väggytan, d = utåtriktning, top(a) = höjd"""
    k = 1 if d < 0 else 0
    def p(a, b, y0, y1, t, mat, lods="01"):
        m = [mat] * 5
        m[k] = None
        wbox(ax, min(face, face + d * t), max(face, face + d * t), a, b, y0, y1, m, lods=lods, col=None, tag="trim")
    keep, cas = list(keep0), []
    for o in on(wall):
        a, b, y0, y1 = hole(o)
        if o["leaf"] == "L":                                       # dubbeldörr: ett gemensamt foder och en mittpost
            p(b, -b, F0, y1, 0.035, "Trim")
            continue
        if o["leaf"] == "R":
            a = -b
        w, c = o["kind"][0] == "w", 0.12
        if o["kind"] == "inner":
            continue
        y0 = o["y"] if not w else y0
        p(a - c, a, y0 - (c if w else 0), y1 + c, 0.035, "Trim")
        p(b, b + c, y0 - (c if w else 0), y1 + c, 0.035, "Trim")
        p(a, b, y1, y1 + c, 0.032, "Trim")
        p(a - c - 0.04, b + c + 0.04, y1 + c, y1 + c + 0.05, 0.07, "Trim")
        if w:
            p(a, b, y0 - c, y0, 0.032, "Trim")
            p(a - 0.15, b + 0.15, y0 - c - 0.03, y0 - c, 0.07, "Metal", "0")
        cas.append((a - c, b + c, y0 - (c + 0.03 if w else 0.6), y1 + c + 0.05))
    keep += cas
    for on_, a in zip(corners, (a0, a1)):
        if on_:
            b0, b1 = (a, a + 0.15) if a == a0 else (a - 0.15, a)
            p(b0, b1, low, top((b0 + b1) / 2) - 0.02 if top(a) == top(b0) == top(b1) else top(a), 0.045, "Trim")
            keep.append((b0, b1, -9, 99))
    for y0, y1 in bands:
        for a, b, lo, hi in pieces(a0, a1, y0, y1, keep):
            if hi - lo > 0.02:
                p(a, b, lo, hi, 0.04, "Trim")
    keep += [(a0, a1, y0, y1) for y0, y1 in bands]
    for j in range(math.ceil((a0 + 0.02) / 0.3), math.floor((a1 - 0.02) / 0.3) + 1):
        a = j * 0.3
        hs = [(a - 1, a + 1, h[2], h[3]) for h in keep if h[0] - 0.03 < a < h[1] + 0.03]
        for _, _, lo, hi in pieces(a - 0.02, a + 0.02, low, min(top(a - 0.02), top(a + 0.02)), hs):
            if hi - lo > 0.03:
                p(a - 0.02, a + 0.02, lo, hi, 0.022, "Panel", "0")


ftop = lambda x: TOP + (0 if abs(x) >= RX else xunder(x) - TOP)    # noqa: E731
facade("z", Z0, -1, X0, X1, ftop, "front")
facade("z", Z1, 1, X0, X1, ftop, "back", keep0=[(X0 - 1, X1 + 1, 4.10, 4.42)])     # skärmtakets anslutning
facade("x", X0, -1, Z0, Z1, under, "left")
gk = [(z / 10, (z + 1) / 10, -9, gunder(max(abs(z), abs(z + 1)) / 10 if abs(z) < 38 else 3.8) + RT + 0.06) for z in range(-38, 38)]
facade("x", X1, 1, Z0, Z1, under, "right", keep0=gk, bands=[BAND[1]])
facade("z", -GZ, -1, X1, GX1, lambda x: GTOP, "gfront", bands=[BAND[0]], corners=(False, True))
facade("z", GZ, 1, X1, GX1, lambda x: GTOP, "gback", bands=[BAND[0]], corners=(False, True))
facade("x", GX1, 1, -GZ, GZ, gunder, "gright", bands=[BAND[0], (GTOP - 0.08, GTOP + 0.08)])
for s in (-1, 1):                                                  # rombiskt fönster i frontespisen (dekor) + pilastrar
    zf = s * Z1
    q = 0.34
    prism("z", zf + s * 0.023, zf + s * 0.06, [(0, TOP + 0.62 - q), (q, TOP + 0.62), (0, TOP + 0.62 + q), (-q, TOP + 0.62)], "Trim", "01", None, "trim")
    q = 0.22
    prism("z", zf + s * 0.061, zf + s * 0.07, [(0, TOP + 0.62 - q), (q, TOP + 0.62), (0, TOP + 0.62 + q), (-q, TOP + 0.62)], "Metal", "01", None, "trim")
    for x in (-RX, RX):
        box(x - 0.07, x + 0.07, F1 - 0.13, TOP - 0.05, zf, zf + s * 0.044, nob("Trim", 5 if s < 0 else 4), "01", None, "trim")

# ------------------------------------------------------------------ gatusidan: trappa, ramp, skärmtak
box(-2.2, 2.2, -BURY, PT, -6.4, Z0, ["Plinth", "Plinth", "Plinth", "Edge", "Plinth", None], col="concrete", tag="porch")
for k in range(2):
    box(-2.2, 2.2, -BURY, PT - (k + 1) * PT / 3, -6.4 - (k + 1) * 0.34, -6.4 - k * 0.34, ["Plinth", "Plinth", "Plinth", "Edge", "Plinth", None], col="concrete", tag="porch")
prism("z", -6.2, -4.75, [(-8.0, -BURY), (-2.2, -BURY), (-2.2, PT), (-8.0, 0.0)], ["Plinth", "Plinth", "Plinth", None, "Edge", "Plinth"], col="concrete", tag="porch")
rail("x", -6.12, -7.9, -2.35, 0.01, 0.95, "Steel", "Steel", slope=PT / 5.8, col="metal")
rail("z", 2.12, -6.17, Z0 - 0.05, PT, 0.95, "Steel", "Steel", col="metal")
prism("x", -2.35, 2.35, [(-6.55, 3.50), (Z0, 3.72), (Z0, 3.72 + 0.001 - 0.12), (-6.55, 3.38)][::-1], ["Trim", "Trim", "Trim", None, "Metal", "Trim"], col="metal", tag="canopy")
for x in (-2.1, 2.1):
    box(x - 0.06, x + 0.06, PT - 0.01, 3.42, -6.32, -6.20, "Trim", col="wood", tag="post")
    prism("x", x - 0.04, x + 0.04, [(Z0, 2.75), (Z0, 2.9), (-5.2, 3.5), (-5.35, 3.5)], "Trim", "01", None, "canopy")
box(-2.04, 2.04, 3.20, 3.36, -6.30, -6.22, "Trim", "01", None, "canopy")


# godsmottagningen på gatusidan: vilplan i nivå med golvet så att båda portbladen kan slå ut, två steg ned
box(11.10, 13.90, -BURY, PT, -4.75, -GZ, ["Plinth", "Plinth", "Plinth", "Edge", "Plinth", None], col="concrete", tag="porch")
for k in range(2):
    box(11.10, 13.90, -BURY, PT - (k + 1) * PT / 3, -4.75 - (k + 1) * 0.34, -4.75 - k * 0.34, ["Plinth", "Plinth", "Plinth", "Edge", "Plinth", None], col="concrete", tag="porch")


# ------------------------------------------------------------------ perrong
def platform(x0, x1, z0=Z1, ends=(True, True), z1=PZ1):
    e = [("Plinth" if v else None) for v in ends]
    box(x0, x1, -BURY, PT, z0, z1 - 0.45, e + ["Plinth", "Asphalt", "Plinth", None], col="concrete", tag="platform")
    box(x0, x1, -BURY, PT - 0.14, z1 - 0.45, z1 - 0.08, e + ["Plinth", None, None, "Plinth"], col="concrete", tag="platform")
    box(x0, x1, PT - 0.14, PT, z1 - 0.45, z1, [("Edge" if v else None) for v in ends] + ["Edge", "Edge", None, "Edge"], col="concrete", tag="platform")
    box(x0, x1, PT - 0.01, PT + 0.004, z1 - 0.85, z1 - 0.73, [None, None, None, "Line", None, None], "01", None, "platform")


platform(-PX, PX)
# slitage: lagningar i asfalten och upptrampade stråk i väntsalen (tunna plattor, 5 mm)
for x0, x1, z0, z1 in ((-15.6, -13.9, 6.1, 7.3), (-7.4, -5.9, 6.3, 8.2), (2.2, 5.3, 6.8, 7.4), (9.8, 11.2, 5.4, 7.9), (15.1, 18.7, 7.2, 8.1)):
    box(x0, x1, PT - 0.01, PT + 0.005, z0, z1, [None, None, None, "AsphaltOld", None, None], "01", None, "platform")
for x0, x1, z0, z1 in ((-1.35, 1.35, ZI0 + 0.35, ZI1 - 0.35), (1.35, 2.20, -3.95, -3.05), (-3.90, -1.35, -3.10, -1.90)):
    box(x0, x1, F0 - 0.01, F0 + 0.004, z0, z1, [None, None, None, "StoneWorn", None, None], "0", None, "clad")
box(X1, GX1, -BURY, PT, GZ, Z1, [None, "Plinth", "Plinth", "Asphalt", None, None], col="concrete", tag="platform")
for x0, x1 in ((-13.2, -10.7), (17.0, 19.5)):                      # ramper från marken söder om perrongen
    prism("x", x0, x1, [(Z1, -BURY), (-0.7, -BURY), (-0.7, -0.01), (Z1, PT)], ["Plinth", "Plinth", "Plinth", "Plinth", "Asphalt", None], col="concrete", tag="platform")
for x0, x1 in ((-PX + 0.1, -13.25), (-10.65, X0 - 0.1), (GX1 + 0.1, 16.95), (19.55, PX - 0.05)):
    rail("x", Z1 + 0.08, x0, x1, PT, 1.0, "Steel", "Steel", col="metal")
# skärmtak på gröna stålstolpar
CY = lambda z: 4.24 - (z - Z1) * 0.10                              # noqa: E731  undersida
prism("x", X0 + 0.05, X1 - 0.05, [(Z1, CY(Z1)), (8.35, CY(8.35)), (8.35, CY(8.35) + 0.10), (Z1, CY(Z1) + 0.10)], ["Steel", "Steel", "Trim", "Steel", "Metal", None], col="metal", tag="canopy")
box(X0 + 0.02, X1 - 0.02, CY(8.35) - 0.10, CY(8.35) + 0.13, 8.352, 8.392, "Steel", col=None, tag="canopy")
PX_ = (-8.4, -5.04, -1.8, 1.8, 5.04, 8.4)
for x in PX_:
    box(x - 0.06, x + 0.06, PT - 0.01, CY(7.7) - 0.15, 7.64, 7.76, "Steel", col="metal", tag="post")
    box(x - 0.13, x + 0.13, PT, PT + 0.05, 7.57, 7.83, "Steel", "01", None, "post")
    prism("x", x - 0.045, x + 0.045, [(Z1 + 0.05, CY(Z1 + 0.05) - 0.14), (8.3, CY(8.3) - 0.14), (8.3, CY(8.3) - 0.001), (Z1 + 0.05, CY(Z1 + 0.05) - 0.001)], "Steel", col=None, tag="canopy")
    for s in (-1, 1):
        prism("x", x - 0.03, x + 0.03, [(7.7 + s * 0.06, 2.95), (7.7 + s * 0.06, 3.09), (7.7 + s * 0.44, CY(7.7 + s * 0.44) - 0.142), (7.7 + s * 0.56, CY(7.7 + s * 0.56) - 0.142)], "Steel", "01", None, "canopy")
box(X0 + 0.1, X1 - 0.1, CY(7.7) - 0.15 + 0.012, CY(7.76) - 0.002, 7.66, 7.74, "Steel", col=None, tag="canopy")

# ------------------------------------------------------------------ skyltar och klocka
G = ATLAS["cells"]
R_ = lambda n: G[n][2] / G[n][3]                                   # noqa: E731  bredd/höjd


def sign(cell, x, y, z, h, face, **kw):
    slab_uv(cell, x, y, z, h * R_(cell), h, face, **kw)


sign("namn", 0, 6.75, -(Z1 + 0.045), 0.46, "-z")
sign("namn", 0, 6.75, Z1 + 0.045, 0.46, "+z")
sign("namn", X0 - 0.045, 5.35 - 1.05, 0, 0.55, "-x")
sign("vanthall", 0, 3.32, -(Z1 + 0.04), 0.25, "-z")
sign("vanthall", 0, 3.32, Z1 + 0.04, 0.25, "+z")
sign("gods", 12.5, 3.325, -(GZ + 0.045), 0.26, "-z")
sign("gods", 12.5, 3.325, GZ + 0.045, 0.26, "+z")
for x in (-6.7, 6.7):                                              # hängande namnskylt på tvären under skärmtaket
    z = 6.05
    slab_uv("namn", x, 3.25, z, 1.7, 1.7 / R_("namn"), "+x", 0.06, "01", "Steel", back="namn")
    for dz in (-0.7, 0.7):
        box(x + 0.02, x + 0.04, 3.25 + 0.85 / R_("namn"), CY(z + dz) + 0.01, z + dz - 0.01, z + dz + 0.01, "Steel", "0", None, "skylt")
CLK = [(6.0 + 0.36 * math.cos(math.radians(a)), 3.18 + 0.36 * math.sin(math.radians(a))) for a in range(0, 360, 15)]
prism("x", 2.95, 3.09, CLK, ["Grafik", "Grafik"] + ["Metal"] * 24, "01", None, "skylt", {0: "klocka", 1: "klocka"})
box(3.0, 3.04, 3.53, CY(6.0) + 0.01, 5.98, 6.02, "Metal", "01", None, "skylt")
for x, c in ((-8.4, "spar1"), (8.4, "spar1")):
    slab_uv(c, x, 2.62, 7.761, 0.34, 0.34, "+z")
sign("varning", -17.0, PT + 0.75, Z1 + 0.115, 0.42, "+z")
for x, cs in ((-5.35, ("avgang", "ankomst")), (5.35, ("karta", "info"))):    # informationstavlor på perrongväggen
    box(x - 0.58, x + 0.58, 1.45, 2.38, Z1 + 0.046, Z1 + 0.08, "Metal", "01", None, "skylt")
    for k, c in enumerate(cs):
        sign(c, x - 0.27 + 0.54 * (1 - k if True else k), 1.915, Z1 + 0.08, 0.72, "+z", t=0.006, lods="0")

for x in (-8.15, -2.25, 2.25, 8.15):                               # reklamtavlor (affischerna är möbler: detaljer.py)
    box(x - 0.33, x + 0.33, PT + 1.55 - 0.455, PT + 1.55 + 0.455, Z1 + 0.046, Z1 + 0.08, "Metal", "01", None, "skylt")
for x in (-5.35, -2.25, 2.25, 5.35):
    box(x - 0.33, x + 0.33, PT + 1.55 - 0.455, PT + 1.55 + 0.455, -(Z1 + 0.08), -(Z1 + 0.046), "Metal", "01", None, "skylt")

# ------------------------------------------------------------------ fast inredning
H = XB - P2                                                        # hallens östra vägg
slab_uv("tavla", H, 3.17, -0.35, 1.90, 1.90 / R_("tavla"), "-x", 0.10, "01", "Metal", lit=True)
for z in (-2.15, -1.35):                                           # två biljettautomater
    box(H - 0.55, H - 0.013, F0, F0 + 1.75, z - 0.35, z + 0.35, ["Grafik", None, "Metal", "Metal", "Metal", "Metal"], "01", "metal", "inred", {0: "automat"})
sign("biljetter", H, F0 + 1.95, -1.75, 0.22, "-x")
sign("forvaring", H, F0 + 2.63, 3.10, 0.22, "-x")
sign("wc", H, F0 + 2.63, -3.50, 0.24, "-x")
for k, c in enumerate(("avgang", "ankomst", "karta", "info")):
    sign(c, H - 0.031, F0 + 1.68, 1.95 - k * 0.58, 0.74, "-x", t=0.012, lods="0")
W = XA + P2                                                        # hallens västra vägg: kiosk
slab_uv("kiosk", W, F0 + 2.98, -2.50, 2.05, 2.05 / R_("kiosk"), "+x", 0.06, "01", "Metal", lit=True)
box(XA - 0.42, XA + 0.30, F0 + 0.96, F0 + 1.004, -3.595, -1.405, "Wood", "01", "wood", "inred")
box(XA - 0.40, XA - P2 - 0.013, F0, F0 + 0.96, -3.59, -1.41, ["Wainscot", None, None, None, "Wainscot", "Wainscot"], "01", "wood", "inred")
box(W + 0.013, W + 0.24, F0 + 0.10, F0 + 0.90, -3.45, -2.35, ["Metal", "Grafik", "Metal", "Metal", "Metal", "Metal"], "01", "metal", "inred", {1: "tidningar"})
box(W + 0.013, W + 0.24, F0 + 0.10, F0 + 0.90, -2.33, -1.55, ["Metal", "Grafik", "Metal", "Metal", "Metal", "Metal"], "01", "metal", "inred", {1: "hylla"})
sign("biljettlucka", W, F0 + 1.75, 1.35, 0.26, "+x", lods="0")
box(W, W + 0.028, F0 + 1.92, F0 + 2.72, 0.70, 2.00, nob("Trim", 0), "0", None, "clad")
for j in range(9):
    box(W + 0.028, W + 0.04, F0 + 1.96 + j * 0.08, F0 + 2.025 + j * 0.08, 0.76, 1.94, nob("Metal", 0), "0", None, "clad")
for z in (-3.72, -1.02):                                           # kioskens varuhyllor mot västväggen, på var sida om fönstret
    box(XI0 + 0.013, XI0 + 0.36, F0, F0 + 2.05, z - 0.36, z + 0.36, ["Wood", "Grafik", "Wood", "Wood", "Wood", "Wood"], "01", "wood", "inred", {1: "hylla"})
for k in range(4):                                                 # förvaringsboxar mot förvaringsrummets södra vägg
    x = XC + P2 + 0.55 + k * 0.95
    box(x - 0.47, x + 0.47, F0, F0 + 1.88, -1.10 + 0.013, -1.10 + 0.55, ["Metal", "Metal", "Metal", "Metal", "Metal", "Grafik"], "01", "metal", "inred", {5: "boxar"})
sign("affisch", XK + P2 + 0.0, F1 + 1.55, 3.2, 0.85, "+x", t=0.02, lods="0")
sign("affisch", W, F0 + 2.0, 2.45, 0.80, "+x", t=0.02, lods="0")


# ------------------------------------------------------------------ mesh
def B(p):
    return (p[0], p[2], p[1])


TRA = {M + k for k in ("Wood", "Panel")}


def uvs(pts, n, mat, cell):
    if cell:                                                       # ruta i atlasen: u åt betraktarens höger
        x, y, w, h = ATLAS["cells"][cell]
        S = ATLAS["size"]
        r = {0: -1, 1: 1}[n[0] > 0] if abs(n[0]) > 0.7 else (-1 if n[2] > 0 else 1)
        ax = 2 if abs(n[0]) > 0.7 else 0
        us, vs = [p[ax] * r for p in pts], [p[1] for p in pts]
        return [((x + w * (a - min(us)) / (max(us) - min(us))) / S, 1 - (y + h * (max(vs) - b) / (max(vs) - min(vs))) / S) for a, b in zip(us, vs)]
    s, out = UVM[mat], []
    for x, y, z in pts:
        if abs(n[1]) > 0.3:
            a, b = (x, z / abs(n[1])) if abs(n[0]) < abs(n[2]) or abs(n[1]) > 0.99 else (z, x / abs(n[1]))
        else:
            a, b = (z if abs(n[0]) > abs(n[2]) else x), y
        out.append((b / s, a / s) if mat in VERT and abs(n[1]) < 0.3 else (a / s, b / s))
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
        for f, m, c in zip(s.faces, s.mats, s.cells):
            face = bm.faces.new([bm.verts.new(B(s.pts[k])) for k in f])
            face.normal_update()
            if face.normal.dot(face.calc_center_median() - mid) < 0:
                face.normal_flip()
            face.normal_update()
            face.material_index = mats.index(GM[s.col] if gm else m)
            n, loops = face.normal, list(face.loops)
            P, N = [(l.vert.co.x, l.vert.co.z, l.vert.co.y) for l in loops], (n.x, n.z, n.y)
            for l, uv in zip(loops, (virke.uv(s.pts, P, N, UVM[m]) if m in TRA and not c else None) or uvs(P, N, m, None if gm else c)):
                l[uvl].uv = uv
    bm.to_mesh(me)
    bm.free()
    return ob


def overlap(p, q, eps=0.005):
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
    me, g, hits = ob.data, collections.defaultdict(list), []
    for p in me.polygons:
        g[tuple(round(c, 3) + 0.0 for c in p.normal)].append((p.normal.dot(p.center), p))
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


def aabb(s):
    return [min(p[k] for p in s.pts) for k in range(3)], [max(p[k] for p in s.pts) for k in range(3)]


def blocked(items):
    bad = []
    for o in openings:
        u, a = (2, 0) if o["ax"] == "x" else (0, 2)
        lo, hi = [0, o["y"] + 0.05, 0], [0, o["y"] + o["h"] - 0.05, 0]
        lo[u], hi[u] = o["u"] - o["w"] / 2 + 0.05, o["u"] + o["w"] / 2 - 0.05
        lo[a], hi[a] = o["c"] - o["t"] / 2 - 0.02, o["c"] + o["t"] / 2 + 0.02
        for s in items:
            if o["wall"] == "right" and s.tag == "roof":           # magasinstakets låda är större än taket: räknat för hand, 27 cm fritt
                continue
            mn, mx = aabb(s)
            if all(mn[k] < hi[k] and mx[k] > lo[k] for k in range(3)):
                bad.append((o["kind"], o["wall"], o["u"], s.tag))
    return bad


bpy.ops.wm.read_factory_settings(use_empty=True)
info = {"tris": {}}


def asset(name, items, check=True, ops=()):
    for lod in "012":
        it = [s for s in items if lod in s.lods]
        used = [m for m in VIS if any(m in s.mats for s in items)]
        ob = build(f"{name}_LOD{lod}", it, used)
        info["tris"][ob.name] = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        if check:
            h, bl = coplanar(ob), blocked(it) if ops else []
            print(f"{ob.name}: {len(it)} solider {info['tris'][ob.name]} tri, i samma plan {len(h)}, blockerade hål {len(bl)}")
            for x in h[:30]:
                print("   CP", x)
            for x in bl[:12]:
                print("   HÅL", x)
    col = [s for s in items if s.col]
    used = [GM[k] for k in GM if any(s.col == k for s in col)]
    build("UTM_" + name, col, used, True)["usage"] = "Building"
    build(f"UTM_{name}_FireGeo", col, used, True)["usage"] = "FireGeo"
    for n, o in enumerate(ops, 1):
        if o["kind"] == "open":
            continue
        u, w, y, h, c = o["u"], o["w"] / 2, o["y"], o["h"], o["c"]
        q = [(u - w, y, c), (u + w, y, c), (u + w, y + h, c), (u - w, y + h, c)]
        if o["ax"] == "x":
            q = [(p[2], p[1], p[0]) for p in q]
        me = bpy.data.meshes.new(f"PRT_{n:02d}")
        me.from_pydata([B(p) for p in q], [], [(0, 1, 2, 3)])
        for l, uv in zip(me.uv_layers.new(name="UVMap").data, ((0, 0), (1, 0), (1, 1), (0, 1))):
            l.uv = uv
        me.materials.append(bpy.data.materials.get(PRT[o["kind"]]) or bpy.data.materials.new(PRT[o["kind"]]))
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(me.name, me))
    pre = (f"{name}_LOD", f"UTM_{name}") + (("PRT_",) if ops else ())
    for ob in bpy.context.scene.objects:
        ob.select_set(ob.name.startswith(pre) and not (ob.name.startswith(f"UTM_{name}") and ob.name not in (f"UTM_{name}", f"UTM_{name}_FireGeo")))
    OUT.mkdir(parents=True, exist_ok=True)
    import os as _os, sys as _sys; _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "riktning")); import riktning  # noqa: E401,E702
    riktning.vrid_scen(str(OUT / f"SO_{name}.fbx"))                          # framsidan mot +Z (pilen), se tools/riktning/riktning.py
    bpy.ops.export_scene.fbx(filepath=str(OUT / f"SO_{name}.fbx"), use_selection=True, object_types={"MESH"}, use_custom_props=True,
                             add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")


asset("Station_01", solids, ops=openings)
intact = solids
print("KOLLIDER blockerade hål", blocked([s for s in intact if s.col and s.tag != "ramp"]))

# ------------------------------------------------------------------ ruin
solids, rnd = [], random.Random(1890)
for s in intact:
    lo, hi = aabb(s)
    if s.tag in ("slab0", "porch", "platform") or (s.tag == "ext" and hi[1] <= F0 + 1e-6) or (s.tag == "rail" and lo[2] > Z1 and hi[1] < 2):
        solids.append(s)
        continue
    if s.tag == "chimney" and "Brick" in s.mats[0] and hi[1] - lo[1] > 1:          # murstockarna står kvar
        box(lo[0], hi[0], F0 - 0.05, F0 + (5.6 if lo[0] < 0 else 4.1), lo[2], hi[2], "Brick", col="concrete", tag="ext")
        continue
    if s.tag not in ("ext", "inner") or lo[1] > F1 - 0.01:
        continue
    a = 0 if hi[0] - lo[0] > hi[2] - lo[2] else 2
    n = max(1, round((hi[a] - lo[a]) / 0.45))
    for k in range(n):
        t = lo[a] + (hi[a] - lo[a]) * (k + 0.5) / n
        end = min(abs(t - e) for e in ((X0, X1, GX1) if a == 0 else (Z0, Z1, -GZ, GZ)))
        top = F0 + max(0.15, 0.5 + 2.2 * math.exp(-end / 1.1) + rnd.uniform(-0.4, 0.4))
        if top <= lo[1] + 0.05:
            continue
        b0, b1 = list(lo), list(hi)
        b0[a], b1[a] = lo[a] + (hi[a] - lo[a]) * k / n, lo[a] + (hi[a] - lo[a]) * (k + 1) / n
        b1[1] = min(hi[1], top)
        box(b0[0], b1[0], b0[1], b1[1], b0[2], b1[2], [m[len(M):] for m in s.mats], col=s.col, tag=s.tag)


def barande(items):
    """Tar bort väggbitar utan stöd: kvar blir det som når golvet, står på något kvarvarande eller sitter fast i sidan på en bit som gör det (ärende 80)."""
    bx = [(s, *aabb(s)) for s in items]
    lap = lambda p, q, i: min(p[2][i], q[2][i]) - max(p[1][i], q[1][i])      # noqa: E731
    fast = [s.tag not in ("ext", "inner") or lo[1] <= F0 + 0.1 for s, lo, hi in bx]
    for sida in (False, True, False):                                        # står på, hänger i sidan (ett led), står på
        nya = [not fast[i] and any(fast[j] and q[0].tag in ("ext", "inner") and (
            lap(p, q, 1) > 0.15 and max(lap(p, q, 0), lap(p, q, 2)) > 0.05 and min(lap(p, q, 0), lap(p, q, 2)) > -0.01 if sida else
            lap(p, q, 0) > 0.05 and lap(p, q, 2) > 0.05 and -0.01 < p[1][1] - q[2][1] < 0.01) for j, q in enumerate(bx)) for i, p in enumerate(bx)]
        fast = [a or b for a, b in zip(fast, nya)]
    print("RUIN bitar utan stöd borttagna:", [tuple(round(v, 2) for v in (*lo, *hi)) for (s, lo, hi), ok in zip(bx, fast) if not ok])
    return [s for (s, lo, hi), ok in zip(bx, fast) if ok]


solids = barande(solids)
for cx, cz, n in [(x, z, 26) for x in (-6.6, -2.4, 2.0, 6.4) for z in (-2.0, 2.1)] + [(11.0, 0, 20), (14.0, 0.4, 20), (-4.5, 6.6, 12), (4.4, 6.4, 12)]:
    g = F0 if cz < Z1 else PT
    a, b, h = rnd.uniform(1.4, 1.9), rnd.uniform(1.1, 1.6), rnd.uniform(0.45, 0.9) * (1 if n > 15 else 0.35)
    solid([(cx + sx * a * q, g - 0.02 + (h if q < 1 else 0), cz + sz * b * q) for q in (1, 0.45) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
          QF, "Plinth", col="concrete", tag="debris")
    for _ in range(n):
        r, w = rnd.uniform(0, 1.5), rnd.uniform(0, 6.28)
        m, cm, dim = rnd.choice([("Panel", "wood", (rnd.uniform(0.9, 2.6), 0.03, 0.15)), ("Wood", "wood", (rnd.uniform(1.0, 3.4), 0.12, 0.07)),
                                 ("Trim", "wood", (rnd.uniform(0.6, 1.8), 0.03, 0.12)), ("Roof", "roof", (rnd.uniform(0.5, 1.3), 0.05, rnd.uniform(0.4, 0.9))),
                                 ("IntWall", "plaster", (rnd.uniform(0.4, 1.1), 0.05, rnd.uniform(0.4, 0.8)))] if n > 15 else
                                [("Steel", "metal", (rnd.uniform(1.0, 3.2), 0.1, 0.1)), ("Metal", "metal", (rnd.uniform(1.0, 2.2), 0.03, rnd.uniform(0.6, 1.1)))])
        mid = Vector((cx + r * math.cos(w), g + h * max(0.15, 1 - r / 1.9) + rnd.uniform(0, 0.18), cz + r * math.sin(w)))
        e = Euler((rnd.uniform(-0.35, 0.35), rnd.uniform(0, 6.28), rnd.uniform(-0.45, 0.45)), "XYZ").to_matrix()
        solid([tuple(mid + e @ Vector((sx * dim[0] / 2, sy * dim[1] / 2, sz * dim[2] / 2))) for sy in (-1, 1) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
              QF, m, "01" if dim[0] > 1.2 else "0", cm if dim[0] > 1.6 else None, "debris")
asset("Station_01_Ruin", solids, check=False)

# ------------------------------------------------------------------ moduler: perrong 20 m, perrongslut, spår 20 m, stoppbock
off = lambda it, dz: [s._replace(pts=[(p[0], p[1], p[2] + dz) for p in s.pts]) for s in it]      # noqa: E731
solids = []
platform(-10, 10, z0=PZ1 - 4.0)
for x in (-1.15, 1.15):                                            # namnskylt på stolpar vid bakkanten
    box(x - 0.04, x + 0.04, PT - 0.01, 3.1, 6.06, 6.14, "Steel", "012", "metal", "post")
slab_uv("namn", 0, 2.78, 6.07, 2.2, 2.2 / R_("namn"), "+z", 0.06, "012", "Steel", back="namn")
rail("x", 5.60, -9.95, 9.95, PT, 1.0, "Steel", "Steel", col="metal")
asset("Perrong_20m", off(solids, -PZ1))                            # origo: perrongkanten, mitt på längden
solids = []
Z_ = PZ1 - 4.0
prism("z", Z_, PZ1 - 0.08, [(0, -BURY), (5.0, -BURY), (5.0, -0.02), (0, PT)], ["Plinth", "Plinth", "Plinth", "Plinth", "Asphalt", None], col="concrete", tag="platform")
asset("Perrong_Ramp", off(solids, -PZ1))                           # origo: perrongkanten, ansluter vid x = 0 och går ned mot +x
solids = []
prism("x", -10, 10, [(-1.85, -0.5), (1.85, -0.5), (1.85, -0.04), (1.45, 0.08), (-1.45, 0.08), (-1.85, -0.04)], [None, None, None, "Ballast", "Ballast", "Ballast", "Ballast", "Ballast"], col="concrete", tag="track")
for k in range(33):
    x = -10 + (k + 0.5) * 20 / 33
    prism("x", x - 0.13, x + 0.13, [(-1.25, 0.02), (1.25, 0.02), (1.25, 0.11), (-1.25, 0.11)], "Edge", "01", None, "track")
    for s in (-1, 1):
        for q in (0.665, 0.855):
            box(x - 0.05, x + 0.05, 0.109, 0.145, s * q - 0.03, s * q + 0.03, "Rail", "0", None, "track")
for s in (-1, 1):                                                  # spårvidd 1435 mm mellan rälernas insidor
    c = s * (1.435 / 2 + 0.036)
    box(-10, 10, 0.105, 0.122, c - 0.07, c + 0.07, "Rail", "01", None, "track")
    box(-10, 10, 0.122, 0.225, c - 0.01, c + 0.01, "Rail", "01", None, "track")
    box(-10, 10, 0.225, 0.262, c - 0.036, c + 0.036, ["Rail", "Rail", "Rail", "Metal", "Rail", "Rail"], "012", None, "track")
    box(-10, 10, 0.07, 0.262, c - 0.07, c + 0.07, "Rail", "", "metal", "track")
asset("Spar_20m", solids)
solids = []
for s in (-1, 1):
    c = s * 0.7535
    box(-0.12, 0.12, 0.05, 1.25, c - 0.12, c + 0.12, "Rail", "012", "metal", "stop")
    prism("z", c - 0.08, c + 0.08, [(0.10, 0.10), (0.10, 1.0), (0.24, 1.0), (1.6, 0.24), (1.6, 0.10)], "Rail", "012", "metal", "stop")
box(-0.36, -0.12, 0.85, 1.22, -1.30, 1.30, "Wood", "012", "wood", "stop")
for k in range(5):
    box(-0.375, -0.36, 0.90, 1.17, -1.2 + k * 0.52, -0.88 + k * 0.52, nob("Line", 1), "01", None, "stop")
asset("Stoppbock", solids)

allp = [p for s in intact for p in s.pts]
info |= dict(F0=F0, F1=F1, PT=PT, CEIL0=CEIL0, CEIL1=CEIL1, openings=openings, ST0=ST0, ST1=ST1, SX0=SX0, SX1=SX1, WELL=WELL,
             bounds=[[min(p[k] for p in allp) for k in range(3)], [max(p[k] for p in allp) for k in range(3)]],
             solids=[[*[round(v, 3) for v in aabb(s)[0] + aabb(s)[1]], s.tag] for s in intact if s.col])
json.dump(info, open(OUT_JSON, "w", encoding="utf-8"), indent=1)
if len(argv) > 2:
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(argv[2]).resolve()))
print("STATION OK", info["tris"], info["bounds"])
