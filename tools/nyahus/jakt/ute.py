"""Jakttornen ovanpå spelets älgtorn (DeerStand_01): A = obehandlat virke, korrugerat plåttak, pass 7. B = faluröd lockpanel, tak av papp, pass 12. x = tornets x, y = tornets z (stegen på +y), z = höjd."""
import math
from form import *  # noqa: F401,F403
import form
S_, K_, BJ, G_, ST = "platsvart", "farg:", "jtra", "jgraf", "stal"
VAGG = {"n": 0, "s": 180, "o": -90, "v": 90}
tak = lambda y: 7.512 - .215 * y + (.03 if y < -.9 else 0)
def vid(r, plan): return at(0, plan, 0, rz=VAGG[r]) if r in "ns" else at(plan, 0, 0, rz=VAGG[r])
def matt(n, w): a, b, c, d = form.R[n]; return w * (d - b) / (c - a)


def skylt(n, x, z, w, y, k="stal", lut=0):
    h = matt(n, w)
    with at(x, y, z, ry=lut):
        lada(-w / 2 - .004, w / 2 + .004, 0, .004, -h / 2 - .004, h / 2 + .004, k, 0); bild(n, 0, .0062, 0, w, h, G_)
        if form.LOD == 0: [klump(sx * (w / 2 - .02), .006, sz * (h / 2 - .02), .005, .003, .005, ST) for sx in (-1, 1) for sz in (-1, 1)]


def plattak():
    """Korrugerad plåt i två varv med överlapp, spikad i vågtopparna, rost i skarvar och kanter."""
    n = form.nn(4, 2) if form.LOD < 2 else 0; X0, X1 = -1.47, 1.49; V = 39; per = (X1 - X0) / V; X = [X0 + per * i / n for i in range(V * n + 1)] if n else [X0, X1]; amp = .009 if n else 0
    for y0, y1, d in ((-1.52, .08, .084), (-.06, 1.56, .068)):
        f = lambda x, y, k=0: (x, y, tak(0) - .215 * y + d + amp * sin((x - X0) / per * 2 * pi) + k)
        for a, b in zip(X, X[1:]):
            for p, q in ((y0, (y0 + y1) / 2), ((y0 + y1) / 2, y1)): g = lambda x: (-amp * 2 * pi / per * cos((x - X0) / per * 2 * pi), .215, 1); P = [(a, p), (b, p), (b, q), (a, q)]; ruta([f(*c) for c in P], [(c[0], c[1]) for c in P], "jplat", g((a + b) / 2)); ruta([f(*c, -.0015) for c in P], [(c[0], c[1]) for c in P], "jplat", tuple(-v for v in g((a + b) / 2)))
    if form.LOD == 0:
        for i, y in enumerate((-1.36, -.70, -.02, .66, 1.40)):
            for k in range(13): x = X0 + per * (3 * k + 1.25); klump(x + .002, y + .012 * sin(k * 2.7 + i), tak(0) - .215 * y + (.094 if y < .05 else .078), .012, .012, .004, "jrost")


def papptak():
    """Tre våder tjärpapp med läkt över skarvarna."""
    for i, (y0, y1) in enumerate(((-1.50, -.42), (-.50, .56), (.48, 1.54))):
        d = .062 - .006 * i; P = [(-1.45, y0), (1.47, y0), (1.47, y1), (-1.45, y1)]; h = lambda p, k=0: (*p, tak(0) - .215 * p[1] + d + k); ruta([h(p) for p in P], P, "jpapp", (0, .215, 1)); ruta([h(p, -.004) for p in P], P, "jpapp", (0, -.215, -1))
        for a, b in zip(P, P[1:] + P[:1]): n = (b[1] - a[1], a[0] - b[0], 0); ruta([h(a, -.05), h(b, -.05), h(b), h(a)], [(0, 0), (1, 0), (1, .05), (0, .05)], "jpapp", n)
    for x in (-1.40, -.47, .48, 1.42):
        with at(x, 0, tak(0) + .066, rx=-math.degrees(math.atan(.215))): lada(-.022, .022, -1.54, 1.56, 0, .022, "jlakt", .003, adr=1)


def rack():
    """Skjutstödet: mattbitar vikta över väggarnas överkant, spikade med läkt."""
    for r, pl, a, b in (("o", 1.103, -.98, .62), ("v", -1.063, -.62, .98), ("s", -1.113, -.98, .98)):
        with vid(r, pl):
            n = form.nn(14, 6); f = lambda t: .008 * sin(t * 9 + pl * 7) + .005 * sin(t * 23)
            for i in range(n):
                p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                prof = lambda t: [(-.034, 5.93 + f(t + 1)), (-.036, 6.05), (-.026, 6.068), (.026, 6.068), (.036, 6.05), (.038, 5.89 + f(t))]
                for k, (u, v) in enumerate(zip(zip(prof(p), prof(p)[1:]), zip(prof(q), prof(q)[1:]))): N = ((0, -1, .1), (0, -.7, .7), (0, 0, 1), (0, .7, .7), (0, 1, .1))[k]; s_ = k * .05; ruta([(p, *u[0]), (q, *v[0]), (q, *v[1]), (p, *u[1])], [(p, s_), (q, s_), (q, s_ + .05), (p, s_ + .05)], "jmatta", N)
            lada(a + .02, b - .02, .038, .052, 5.945, 5.975, BJ, .002, adr=0)


def inrede(n):
    """Sittbräda med dyna, hylla med termos och mugg, krok, skiss och passlista."""
    lada(-1.03, .62, -1.08, -.76, 5.215, 5.245, BJ, .004, adr=0); [lada(x - .022, x + .022, -1.06, -.79, 4.802, 5.215, BJ, .003, adr=2) for x in (-.98, .55)]; lada(-.98, .55, -.94, -.90, 5.10, 5.21, BJ, .003, adr=0)
    with at(-.32, -.92, 5.245, rz=5): lada(-.21, .21, -.145, .145, 0, .045, "jdyna", .018)
    lada(.86, 1.07, -.20, .42, 5.60, 5.62, BJ, .003, adr=1); [ror([(1.075, y, 5.45), (.90, y, 5.598)], .008, ST, 6) for y in (-.12, .34)]
    svarv([(.0, 0), (.040, 0), (.042, .01), (.042, .205), (.036, .222), (.034, .222)], "jgron", 20, 40, x=.97, y=.05, z=5.62); svarv([(.036, .220), (.038, .225), (.036, .285), (.030, .292), (0, .292)], K_ + "svart", 20, 40, x=.97, y=.05, z=5.62)
    svarv([(.0, 0), (.032, 0), (.037, .075), (.034, .075), (.029, .006), (0, .006)], K_ + "brun", 18, 40, x=.95, y=.26, z=5.62, tat=False)
    with at(1.085, .0, 0, rz=90): skylt("p_skiss", -.62, 5.72, .26, .001, BJ, 2)
    with at(-1.045, 0, 0, rz=-90): skylt("p_lista", -.25, 5.68, .16, .001, K_ + "creme", -3)
    for s in (-1, 1): ror([(-1.045, .60 + s * .07, 5.80), (-1.00, .60 + s * .07, 5.79), (-.992, .60 + s * .07, 5.82)], .004, ST, 6)
    with at(-.995, .67, 5.795, rz=90): ror([(0, 0, 0), (.02, .01, -.22), (.0, .02, -.42), (-.02, .01, -.22), (0, 0, 0)], .006, K_ + "brun", 6, .03)                          # hundkoppel eller rep på kroken


def inrede_12():
    """Pass 12: egen pall, fast låda under fönstret mot väster, matlåda, blå mugg, vikt filt och ett rep. Inget är samma uppställning som i pass 7."""
    with at(.18, -.42, 0, rz=20):
        lada(-.19, .19, -.15, .15, 5.175, 5.205, BJ, .004, adr=0); [lada(a * .15 - .02, a * .15 + .02, b * .11 - .02, b * .11 + .02, 4.802, 5.175, BJ, .003, adr=2) for a in (-1, 1) for b in (-1, 1)]; [lada(-.13, .13, b * .11 - .010, b * .11 + .010, 4.93, 4.97, BJ, .003, adr=0) for b in (-1, 1)]; lada(-.17, .17, -.14, .14, 5.205, 5.248, "jdyna", .018)
    lada(-1.045, -.74, -.98, -.10, 5.50, 5.522, BJ, .003, adr=1); [lada(-1.04, -.77, y - .011, y + .011, 5.30, 5.50, BJ, .003, adr=2) for y in (-.92, -.16)]; lada(-.752, -.74, -.98, -.10, 5.522, 5.552, BJ, .002, adr=1)
    with at(-.90, -.78, 5.522, rz=8): lada(-.09, .09, -.13, .13, 0, .060, K_ + "bla", .014); lada(-.094, .094, -.134, .134, .060, .078, K_ + "ljusgra", .008)                    # matlåda
    svarv([(.0, 0), (.032, 0), (.037, .075), (.034, .075), (.029, .006), (0, .006)], K_ + "creme", 18, 40, x=-.88, y=-.50, z=5.522, tat=False); ror([(-.88, -.463, 5.585), (-.88, -.438, 5.578), (-.88, -.438, 5.548), (-.88, -.464, 5.540)], .004, K_ + "creme", 6)
    with at(-.90, -.26, 5.522, rz=-6): [lada(-.10 + i * .003, .10 - i * .004, -.11 + i * .004, .11 - i * .002, i * .022, i * .022 + .021, K_ + ("morkgra" if i % 2 else "gron"), .009) for i in range(3)]          # vikt filt
    lada(-.62, .70, -1.08, -1.045, 5.40, 5.44, BJ, .003, adr=0); [ror([(x, -1.045, 5.425), (x, -.99, 5.415), (x, -.982, 5.445)], .004, ST, 6) for x in (-.45, .05, .52)]
    with at(.05, -.985, 5.415): [ror([((.055 + .008 * j) * sin(t / 14 * 2 * pi) + j * .012, .006 * j, -.17 - .012 * j + (.17 + .012 * j) * cos(t / 14 * 2 * pi)) for t in range(15)], .007, K_ + "brun", 6, .03) for j in range(3)]
    with at(1.085, .0, 0, rz=90): lada(-.06, .28, -.02, .024, 5.50, 5.80, BJ, .003, adr=0); skylt("p_lista", .11, 5.65, .17, .024, K_ + "creme", 2)


def torn_a():
    plattak(); rack(); inrede("s_7")
    with vid("s", -1.140): skylt("s_7", .42, 5.45, .30, .002, lut=1)
    with vid("n", 1.078): skylt("s_risk", .90, 5.60, .26, .002)


def panel(r, plan, a, b, z0, z1, hal=()):
    """Lockpanel utanpå hyttens bräder."""
    hojd = lambda z: .03 + .90 * (z - 4.5) / 1.7; fas = abs(plan) * .7 % 1; n = max(1, round((b - a) / .19)); st = (b - a) / n
    with vid(r, plan):
        P = [(a, 0, z0), (b, 0, z0), (b, 0, z1), (a, 0, z1)]; ruta(P, [(p[0] / 1.2 + fas, hojd(p[2])) for p in P], "jpan" if form.LOD < 2 else "jpanf", (0, 1, 0)); lada(a, b, -.03, -.0005, z0 - .001, z1 + .001, "jgron", 0)
        if form.LOD < 2:
            for i in range(n):
                x = a + (i + .5) * st; o = i * .41 + fas; u = z0 - .012 * (i % 3) + .004; lada(x - .023, x + .023, .001, .021, u, z1 - .004, "jpan", .003, adr=2, uv=lambda V, o=o: (V[0] / 1.2 + V[1] / 1.2 + o, hojd(V[2])))


def gavel(r, plan, a, b, sy):
    """Panelen i gaveln följer takets lutning ända upp under takstolen. sy = hur väggens x går längs tornets y."""
    hojd = lambda z: .03 + .90 * (z - 4.5) / 1.7 - .9; fas = abs(plan) * .7 % 1; n = max(1, round((b - a) / .19)); st = (b - a) / n; topp = lambda x: 7.512 - .215 * sy * x - .135
    with vid(r, plan):
        P = [(a, 0, 7.06), (b, 0, 7.06), (b, 0, topp(b)), (a, 0, topp(a))]; uv = [(p[0] / 1.2 + fas, hojd(p[2])) for p in P]; ruta(P, uv, "jpan" if form.LOD < 2 else "jpanf", (0, 1, 0)); B = [(p[0], -.030, p[2]) for p in P]; ruta(B, uv, "jgron", (0, -1, 0))
        for i in range(4): p, q = i, (i + 1) % 4; N = ((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0))[i]; ruta([P[p], P[q], B[q], B[p]], [(0, 0), (1, 0), (1, .02), (0, .02)], "jgron", N)
        if form.LOD < 2:
            for i in range(n):
                x = a + (i + .5) * st; o = i * .41 + fas; lada(x - .023, x + .023, .001, .021, 7.052 - .008 * (i % 3), topp(x) - .006, "jpan", .003, adr=2, uv=lambda V, o=o: (V[0] / 1.2 + V[1] / 1.2 + o, hojd(V[2])))


def torn_b():
    papptak(); rack(); inrede_12()
    for r, pl, a, b in (("o", 1.150, -1.10, 1.17), ("v", -1.112, -1.17, 1.10), ("s", -1.168, -1.10, 1.07)): panel(r, pl, a, b, 4.62, 5.86)
    panel("s", -1.168, -1.10, 1.07, 7.06, 7.62); gavel("o", 1.150, -1.10, 1.17, -1); gavel("v", -1.112, -1.17, 1.10, 1)
    for a, b in ((-1.10, -.72), (.75, 1.17)): panel("n", 1.090, a, b, 4.62, 5.86)
    for x, y, sx, sy in ((1.150, -1.168, 1, -1), (-1.112, -1.168, -1, -1), (1.150, 1.090, 1, 1), (-1.112, 1.090, -1, 1)): c = sorted((x - sx * .09, x + sx * .030)); d = sorted((y + sy * .002, y + sy * .030)); lada(*c, *d, 4.60, 5.88, "jknut", .003, adr=2); c = sorted((x + sx * .002, x + sx * .0295)); d = sorted((y - sy * .09, y + sy * .001)); lada(*c, *d, 4.60, 5.879, "jknut", .003, adr=2)
    with vid("s", -1.168): skylt("s_12", .42, 5.40, .30, .0235, lut=-1)
    with vid("n", 1.090): skylt("s_risk", .90, 5.55, .26, .0235)


UTE = {"Fasad_A": (torn_a,), "Fasad_B": (torn_b,)}
