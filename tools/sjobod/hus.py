r"""Sjöbod, båthus och eka: egna modeller i 2000-talsskick.

    blender.exe -b --factory-startup --python tools\sjobod\hus.py -- <utmapp> <ut.json> [bildmapp]

Sjöbod 5.2 x 7.0 m, två plan: redskap nere, sovloft uppe, brygga på pålar mot vattnet (-z), landsidan +z.
Båthus 8 x 10 m: vattenbassäng med bryggor längs väggarna, port mot vattnet (-z), landsidan +z. Origo = vattenytan.
Eka 4.6 m, origo = vattenlinjen (durken ligger 5 cm över vattnet så att vattenytan inte syns i båten).
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bas  # noqa: E402
from bas import QF, B, Model, export  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, OUTJ, PREV = Path(argv[0]), argv[1], argv[2] if len(argv) > 2 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
T = 0.20
INFO = {}


# ================================================================ SJÖBOD
def sjobod():
    m = Model("Sjobod")
    X, Z, F0, CEIL, LOFT, WT = 2.6, 3.5, 0.35, 2.98, 3.16, 4.70
    XI, ZI, TAN = X - T, Z - T, math.tan(math.radians(42))
    cf, cb, cs = -Z + T / 2, Z - T / 2, X - T / 2
    m.opening("door_ext", "door", "x", cf, T, 0.85, F0, 1.42, 2.45, 180)
    m.opening("door_ext", "door", "x", cb, T, 0.60, F0, 1.42, 2.45, 0)
    m.opening("window", "w142", "x", cf, T, -1.35, F0 + 0.95, 1.30, 1.42, 0)
    m.opening("window", "w72", "x", cb, T, -1.45, F0 + 1.45, 1.30, 0.72, 180)
    m.opening("window", "w142", "z", cs, T, -1.30, F0 + 0.95, 1.30, 1.42, 270)
    m.opening("window", "w72", "z", -cs, T, -2.35, F0 + 1.30, 1.30, 0.72, 90)
    m.opening("window", "w142", "x", cf, T, 0, LOFT + 0.75, 1.30, 1.42, 0)
    m.opening("window", "w142", "x", cb, T, 0, LOFT + 0.75, 1.30, 1.42, 180)
    f = m.roof(X, WT - 0.02, TAN, -Z, Z, 0.25, 0.30, 0.14, "Tegel", xi=XI, zi=(-ZI, ZI))

    def top(x):
        return f(x) + 0.03
    # stengrund, väggar med locklistpanel, gavelspetsar
    for x0, x1, z0, z1 in ((-X - .06, X + .06, -Z - .06, -ZI), (-X - .06, X + .06, ZI, Z + .06), (-X - .06, -XI, -ZI, ZI), (XI, X + .06, -ZI, ZI)):
        m.box(x0, x1, -1.4, 0.16, z0, z1, "Stone", "012", "concrete", "grund")
    for c, out in ((cf, -1), (cb, 1)):
        m.wall("x", c, T, -X, X, 0.16, WT, "Panel", "Raw", out, lakt=0.17)
        m.wall("x", c, T, -X, X, WT, 99, "Panel", "Raw", out, top=top, extra=(0,), lakt=WT)
    for c, out in ((-cs, -1), (cs, 1)):
        m.wall("z", c, T, -ZI, ZI, 0.16, WT, "Panel", "Raw", out, lakt=0.17)
    # golv, loft med trapphål, loftbjälkar
    m.box(-XI, XI, 0.0, F0, -ZI, ZI, ["Beam", "Beam", "Beam", "Golv", "Beam", "Beam"], "012", "floor", "golv")
    HX, HZ0, ST0, ST1 = -1.36, -0.60, -1.30, 2.30
    G = ["Raw", "Raw", "Raw", "Golv", "Raw", "Raw"]
    m.box(HX, XI, CEIL, LOFT, -ZI, ZI, G, "012", "floor", "loft")
    m.box(-XI, HX, CEIL, LOFT, -ZI, HZ0, G, "012", "floor", "loft")
    m.box(-XI, HX, CEIL, LOFT, ST1, ZI, G, "012", "floor", "loft")
    for z in (-2.45, -1.35, -0.25, 0.85, 1.95):
        m.box(HX + .01, XI, CEIL - .13, CEIL - .001, z - .05, z + .05, "Beam", "01", None)
    # trappa 38 grader, 90 cm bred, räcken med spjälor
    N = 12
    rise, run = (LOFT - F0) / N, (ST1 - ST0) / N
    sx0, sx1 = -XI + .01, -1.44
    for k in range(N - 1):
        y = F0 + (k + 1) * rise
        m.box(sx0 + .045, sx1 - .045, y - .045, y, ST0 + k * run - .02, ST0 + (k + 1) * run, "Golv", "01", None)
    for xa in (sx0, sx1 - .045):
        m.tilt("z", ST0, ST1 - .003, xa, xa + .045, (F0 + .001, LOFT - .27), (F0 + .24, LOFT - .004), "Beam", "01", None)
    m.tilt("z", ST0 - run / 2, ST1, sx0, sx1, (F0 - .2, LOFT - .25), (F0, LOFT), "Golv", "", "floor", "trappa")
    m.rail_slope(-1.40, ST0, ST1, F0, LOFT, 0.75)
    m.rail("z", HX + .045, HZ0 - .09, ST1 - .01, LOFT)
    m.rail("x", HZ0 - .045, -XI + .01, HX, LOFT)
    for z in (-2.0, 0.0, 2.0):                                   # hanband
        m.box(-1.22, 1.22, 5.78, 5.90, z - .04, z + .04, "Beam", "01", None)
    m.casings()
    for c, out in ((cf, -1), (cb, 1)):                           # knutbräder
        for s in (-1, 1):
            m.board("x", c, T, out, *sorted((s * (X + .03), s * (X - .13))), 0.17, WT - .28)
    for c, out in ((-cs, -1), (cs, 1)):
        for s in (-1, 1):
            m.board("z", c, T, out, *sorted((s * Z, s * (Z - .13))), 0.17, WT - .08, 0.029)
    # fönsterluckor vid loftets fönster mot vattnet
    for s in (-1, 1):
        a, b = sorted((s * .80, s * 1.46))
        for i in range(4):
            m.box(a + i * .165 + .003, a + i * .165 + .162, LOFT + .75, LOFT + 2.17, -Z - .05, -Z - .024, "Tjara", "01", None)
        for y in (LOFT + .98, LOFT + 1.86):
            m.box(a + .02, b - .02, y, y + .1, -Z - .075, -Z - .051, "Tjara", "01", None)
        m.board("x", cf, T, -1, a + .003, b - .003, LOFT + .75, LOFT + 2.17, .05, "Tjara", "2")
    # lyftbom med block och rep
    m.box(-.07, .07, 6.05, 6.21, -Z - 1.15, -Z + T + .25, "Beam", "012", "wood", "bom")
    m.tilt("z", -Z - .75, -Z - .024, -.04, .04, (5.97, 5.60), (6.05, 5.68), "Beam", "01", None)
    m.box(-.03, .03, 5.86, 6.05, -Z - 1.02, -Z - .96, "Metal", "01", None)
    m.box(-.05, .05, 5.70, 5.86, -Z - 1.04, -Z - .94, "Tjara", "01", None)
    m.cyl(0, -Z - .99, 3.3, 5.70, .012, "Deck", 5, "01", None)
    # brygga mot vattnet, landtrappa i sten
    y = F0 - .02
    m.planks("x", -X, X, -Z - 2.4, -Z - .07, y, seed=3)
    for x in (-X + .12, -.05, X - .22):
        m.box(x, x + .1, y - .22, y - .046, -Z - 2.35, -Z - .08, "Beam", "01", None, "dack")
    for z in (-Z - 2.25, -Z - .75):
        m.cyl(0, z, -3.2, y - .222, .10, "Deck", 8, "012", "wood", "dack")
        for x in (-X + .17, X - .17):                            # pollare i bryggans ytterhörn
            m.cyl(x, z, -3.2, y + .50 if z < -Z - 2 else y - .05, .10, "Deck", 8, "012", "wood", "dack")
    m.box(-.35, 1.55, -.8, .18, Z + .07, Z + .80, "Stone", "012", "concrete", "grund")
    inf = m.finish()
    m.ruin(F0, ("grund", "golv", "dack"), 11, 3, "Tegel", (-XI, XI), (-ZI, ZI))
    return m, {**inf, "F0": F0, "LOFT": LOFT, "CEIL": CEIL, "XI": XI, "ZI": ZI}


# ================================================================ BÅTHUS
def bathus():
    m = Model("Bathus")
    X, Z, F0, WT = 4.0, 5.0, 0.50, 3.30
    XI, ZI, TAN = X - T, Z - T, math.tan(math.radians(36))
    cf, cb, cs = -Z + T / 2, Z - T / 2, X - T / 2
    BX, BZ = 2.0, 2.0                                            # bassängen: |x| < 2, z < 2
    m.opening("gate", "gate", "x", cf, T, 0, 0.12, 4.30, 3.98, 180)
    m.opening("door_ext", "door", "x", cb, T, -2.40, F0, 1.42, 2.45, 0)
    m.opening("window", "w142", "x", cb, T, 1.90, F0 + .95, 1.30, 1.42, 180)
    m.opening("window", "w142", "x", cb, T, 0, 3.75, 1.30, 1.42, 180)
    m.opening("window", "w72", "x", cf, T, 0, 4.62, 1.30, .72, 0)
    for z in (-3.0, 0.2, 3.3):
        for s in (-1, 1):
            m.opening("window", "w72", "z", s * cs, T, z, F0 + 1.40, 1.30, .72, 270 if s > 0 else 90)
    f = m.roof(X, WT - 0.02, TAN, -Z, Z, 0.30, 0.35, 0.12, "Papp", xi=XI, zi=(-ZI, ZI))

    def top(x):
        return f(x) + 0.03
    m.box(-X - .05, X + .05, -1.6, .20, ZI, Z + .06, "Stone", "012", "concrete", "grund")
    for c, out, lo in ((cf, -1, .06), (cb, 1, .20)):
        m.wall("x", c, T, -X, X, lo, WT, "Panel", "Raw", out, lakt=lo + .01)
        m.wall("x", c, T, -X, X, WT, 99, "Panel", "Raw", out, top=top, extra=(0,), lakt=WT)
    for s in (-1, 1):
        m.wall("z", s * cs, T, -ZI, ZI, .06, WT, "Panel", "Raw", s, lakt=.07)
    # inre bryggor (trall på bärlinor och pålar) runt bassängen
    for s in (-1, 1):
        a, b = sorted((s * BX, s * XI))
        m.planks("x", a, b, -ZI, BZ, F0, seed=5 + s)
        e0, e1 = sorted((s * (BX + .02), s * (BX + .12)))
        m.box(e0, e1, F0 - .28, F0 - .046, -ZI, BZ, "Beam", "012", "wood", "dack")
        for z in (-4.55, -2.4, -.2, 1.85):
            m.cyl(s * (BX - .11), z, -3.2, F0 + (.55 if z in (-2.4, 1.85) else -.03), .10, "Deck", 8, "012", "wood", "dack")
        for z in (-4.6, -1.6, 1.4, 4.4):
            m.cyl(s * (X - .1), z, -3.2, .055, .11, "Deck", 8, "012", "wood", "dack")
    m.planks("x", -XI, XI, BZ, ZI, F0, seed=9)
    m.box(-BX - .02, BX + .02, F0 - .28, F0 - .046, BZ + .02, BZ + .12, "Beam", "012", "wood", "dack")
    # badtrappa ned i bassängen (väg upp ur vattnet)
    x0, x1, N, run, rise = .86, 1.76, 10, .30, .20
    for k in range(N):
        yt = F0 - (k + 1) * rise
        m.box(x0 + .045, x1 - .045, yt - .045, yt, BZ - (k + 1) * run, BZ - k * run - .004, "Deck", "01", None, "dack")
    zl, yl = BZ - N * run, F0 - N * rise
    for xa in (x0, x1 - .045):
        m.tilt("z", zl, BZ - .002, xa, xa + .045, (yl - .16, F0 - .26), (yl + .06, F0 - .03), "Beam", "012", None, "dack")
    m.tilt("z", zl, BZ, x0, x1, (yl - .2, F0 - .2), (yl, F0), "Deck", "", "floor", "dack")
    m.rail_slope(x0 - .03, BZ - .05, zl, F0 - .03, yl, BZ - 2.1, .85)
    # bindbjälkar med kungsstolpar, foder, knutar
    for z in (-2.4, 0.0, 2.4):
        m.box(-XI + .005, XI - .005, WT + .02, WT + .18, z - .07, z + .07, "Beam", "012", "wood", "")
        m.box(-.06, .06, WT + .18, f(.06) - .16, z - .06, z + .06, "Beam", "01", None)
    m.casings()
    for c, out, lo in ((cf, -1, .08), (cb, 1, .22)):
        for s in (-1, 1):
            m.board("x", c, T, out, *sorted((s * (X + .03), s * (X - .13))), lo, WT - .3)
    for s in (-1, 1):
        for q in (-1, 1):
            m.board("z", s * cs, T, s, *sorted((q * Z, q * (Z - .13))), .08 if q < 0 else .22, WT - .08, .029)
    # landtrappa i två stensteg, takpappens trekantläkt
    m.box(-3.35, -1.45, -.8, .34, Z + .07, Z + .85, "Stone", "012", "concrete", "grund")
    m.box(-3.35, -1.45, -.8, .17, Z + .851, Z + 1.25, "Stone", "012", "concrete", "grund")
    v = .12 * math.sqrt(1 + TAN * TAN)
    for s in (-1, 1):
        a, b = sorted((s * .2, s * (X + .28)))
        for i in range(12):
            z = -Z - .1 + i * (2 * Z + .2) / 11
            m.tilt("x", a, b, z - .02, z + .02, (f(a) + v - .01, f(b) + v - .01), (f(a) + v + .025, f(b) + v + .025), "Papp", "01", None, "tak")
    inf = m.finish()
    m.ruin(F0, ("grund", "dack"), 23, 2, "Papp", (-XI, XI), (BZ, ZI))
    return m, {**inf, "F0": F0, "XI": XI, "ZI": ZI, "BX": BX, "BZ": BZ}


# ================================================================ EKA (akter -z, för +z)
def eka():
    m = Model("Eka")
    L, n, K = 4.6, 10, 3
    S = [-L / 2 + L * i / n for i in range(n + 1)]

    def q(z):
        return z / (L / 2)

    def beam(z):                                                 # halva bredden vid relingen
        return .80 * (1 - .10 * max(0, -q(z)) ** 2 - .50 * max(0, q(z)) ** 2.4)

    def chine(z):
        return beam(z) - .20 - .03 * abs(q(z))

    def keel(z):
        return -.10 + .20 * max(0, q(z)) ** 2.2 + .09 * max(0, -q(z)) ** 2.2

    def gun(z):
        return .42 + .16 * max(0, q(z)) ** 2 + .05 * max(0, -q(z)) ** 2

    def pt(s, z, t, d):                                          # t 0..1 uppför bordläggningen, d = utåt
        return (s * (chine(z) + .20 * t + .03 * abs(q(z)) * t + .03 * math.sin(math.pi * t) + d), keel(z) + (gun(z) - keel(z)) * t - d * .3, z)
    for a, b in zip(S, S[1:]):
        P = [(-chine(a), keel(a), a), (chine(a), keel(a), a), (chine(b), keel(b), b), (-chine(b), keel(b), b)]
        P += [(p[0], p[1] + .03, p[2]) for p in P]
        m.solid(P, QF, ["Eka", "Eka", "Eka", "EkaIn", "Eka", "Eka"], "012", "wood", "skrov")
        for s in (-1, 1):
            for k in range(K):                                   # klinkbyggda bord
                t0, t1, lap = k / K - (.02 if k else 0), (k + 1) / K, .014
                P = [pt(s, a, t0, -.02 + lap), pt(s, a, t0, lap), pt(s, b, t0, lap), pt(s, b, t0, -.02 + lap),
                     pt(s, a, t1, -.02), pt(s, a, t1, 0), pt(s, b, t1, 0), pt(s, b, t1, -.02)]
                m.solid(P, QF, ["EkaIn", "Eka", "Eka", "Eka", "Eka", "Eka"], "012", "wood", "skrov")
            P = [pt(s, a, 1, -.045), pt(s, a, 1, .03), pt(s, b, 1, .03), pt(s, b, 1, -.045)]      # reling
            m.solid([(p[0], p[1] + dy, p[2]) for dy in (-.004, .031) for p in P], QF, "Tjara", "012", "wood", "skrov")
    for z, d in ((S[0] - .008, .035), (S[-1] + .008, -.035)):    # akter- och förspegel
        w0, w1, y0, y1 = chine(z), beam(z), keel(z), gun(z) + .02
        P = [(-w0, y0, z), (w0, y0, z), (w0, y0, z + d), (-w0, y0, z + d), (-w1, y1, z), (w1, y1, z), (w1, y1, z + d), (-w1, y1, z + d)]
        m.solid(P, QF, "Eka", "012", "wood", "skrov")
        m.box(-w1 - .02, w1 + .02, y1 + .012, y1 + .04, *sorted((z - d * .6, z + d * 1.2)), "Tjara", "01", None)
    for z in S[1:-1:2]:                                          # spant
        for s in (-1, 1):
            y0, y1, x0, x1 = keel(z) + .03, gun(z) - .01, chine(z), beam(z)
            P = [(s * (x0 - .04), y0, z - .02), (s * x0, y0, z - .02), (s * x0, y0, z + .02), (s * (x0 - .04), y0, z + .02),
                 (s * (x1 - .06), y1, z - .02), (s * (x1 - .012), y1, z - .02), (s * (x1 - .012), y1, z + .02), (s * (x1 - .06), y1, z + .02)]
            m.solid(P, QF, "EkaIn", "0", None)
    def fl(z, h):                                                # halva bredden innanför bordläggningen på höjden h
        return pt(1, z, (h - keel(z)) / (gun(z) - keel(z)), -.012)[0]
    for a, b in zip(S, S[1:]):                                   # tät durk 13 cm över vattenlinjen: annars syns havet inne i båten
        P = [(k * fl(z, h), h, z) for h in (.115, .13) for k, z in ((-1, max(a, S[0] + .02)), (1, max(a, S[0] + .02)), (1, min(b, S[-1] - .02)), (-1, min(b, S[-1] - .02)))]
        m.solid(P, QF, "EkaIn", "012", "wood", "skrov")
    for i in range(5):
        x = -.41 + i * .165
        m.box(x, x + .150, .1305, .147, -1.75, 1.25, "EkaIn", "01", None)
    for z, w in ((-1.85, .34), (-.45, .24), (.85, .24)):         # tofter
        h = beam(z) - .06
        m.box(-h, h, .25, .28, z - w / 2, z + w / 2, "EkaIn", "012", "wood", "skrov")
    for s in (-1, 1):                                            # årtullar, åror på tofterna
        m.box(*sorted((s * (beam(-.05) - .035), s * (beam(-.05) + .02))), gun(-.05) + .031, gun(-.05) + .10, -.12, .02, "Tjara", "01", None)
        x = s * .30
        m.tilt("z", -1.35, 1.05, x - .02, x + .02, (.285, .285), (.325, .325), "Trim", "012", None)
        m.box(x - .07, x + .07, .297, .312, 1.05, 1.70, "Trim", "012", None)
    z = S[0] - .16                                               # utombordare
    m.box(-.11, .11, .55, .86, z - .20, z + .13, "Metal", "012", "metal", "motor")
    m.box(-.085, .085, .861, .90, z - .16, z + .09, "Metal", "01", None)
    m.box(-.05, .05, -.32, .55, z - .06, z + .06, "Metal", "012", "metal", "motor")
    m.box(-.04, .04, -.45, -.32, z - .16, z + .12, "Metal", "01", None)
    m.box(-.07, .07, .34, .52, z + .061, z + .24, "Metal", "01", None)
    m.tilt("z", z + .131, z + .55, .02, .055, (.60, .66), (.635, .695), "Metal", "01", None)
    return m, m.finish()


OUT.mkdir(parents=True, exist_ok=True)
SNITT = {}
for fn, tag in ((sjobod, "Sjobod"), (bathus, "Bathus"), (eka, "Eka")):
    before = {o.name for o in bpy.context.scene.objects}
    model, inf = fn()
    INFO[tag] = inf
    new = {o.name for o in bpy.context.scene.objects} - before
    export(str(OUT / f"SO_{tag}_01.fbx"), {k for k in new if "Ruin" not in k})
    if any("Ruin" in k for k in new):
        export(str(OUT / f"SO_{tag}_01_Ruin.fbx"), {k for k in new if "Ruin" in k})
    print(tag, "gränser", [round(v, 2) for v in inf["bounds"]])
    if PREV:
        model.mesh("Snitt_" + tag, [p for p in model.parts if "0" in p[3] and p[4] != "tak" and bas.aabb(p[0])[0][1] < 2.6 and bas.aabb(p[0])[1][1] < 3.4 and p[4] != "loft"])
Path(OUTJ).write_text(json.dumps(INFO, indent=1), encoding="utf-8")
print("SJOBOD OK")

if PREV:
    for k, c in bas.COLORS.items():
        if (bas.PRE + k) in bpy.data.materials:
            bpy.data.materials[bas.PRE + k].diffuse_color = (*c, 1)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.color_type, sc.display.shading.light = "MATERIAL", "STUDIO"
    sc.display.shading.show_cavity = True
    sc.render.resolution_x, sc.render.resolution_y = 900, 600
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera, sc.world = cam, bpy.data.worlds.new("w")
    for name, obn, loc, tgt, lens in (
            ("s_vatten", "Sjobod_LOD0", (-9, 4, -13), (0, 3, 0), 35), ("s_land", "Sjobod_LOD0", (8, 4, 12), (0, 3, 0), 35),
            ("s_plan", "Snitt_Sjobod", (-3, 13, -8), (0, 0, 0), 35), ("s_inne", "Sjobod_LOD0", (2.1, 1.9, -3.0), (-1.6, 1.8, 1.5), 18),
            ("s_loft", "Sjobod_LOD0", (2.0, 4.8, -3.0), (-1.6, 3.7, 1.6), 18), ("s_ruin", "Sjobod_Ruin_LOD0", (-9, 5, -11), (0, .5, 0), 40),
            ("b_vatten", "Bathus_LOD0", (-10, 4, -17), (0, 2.5, 0), 35), ("b_land", "Bathus_LOD0", (11, 5, 15), (0, 2.5, 0), 35),
            ("b_plan", "Snitt_Bathus", (-4, 17, -10), (0, 0, 0), 35), ("b_inne", "Bathus_LOD0", (-3.3, 2.2, 4.4), (1.2, .8, -3), 18),
            ("b_ruin", "Bathus_Ruin_LOD0", (-10, 6, -14), (0, .5, 0), 40),
            ("e_sida", "Eka_LOD0", (-4, 2.2, -4.2), (0, .1, 0), 40), ("e_for", "Eka_LOD0", (3, 1.8, 4.5), (0, .1, 0), 40)):
        for o in bpy.context.scene.objects:
            o.hide_render = o.name != obn
        cam.location, cam.data.lens = B(loc), lens
        cam.rotation_euler = (Vector(B(tgt)) - Vector(B(loc))).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{PREV}/{name}.png"
        bpy.ops.render.render(write_still=True)
