"""Stadskärnehusens fasaddelar ovanpå spelets hus. x = husets x, y = husets z, z = höjd."""
from form import *  # noqa: F401,F403
import form
S_, L_, K_, Y = "platsvart", "pljus", "farg:", 7.535
VALV = [(-5.44, 3.17), (-5.30, 3.27), (-5.13, 3.37), (-4.93, 3.445), (-4.67, 3.53), (-4.38, 3.585), (-4.1, 3.62), (-3.81, 3.635), (-3.52, 3.62), (-3.24, 3.585), (-2.95, 3.53), (-2.69, 3.445), (-2.49, 3.37), (-2.32, 3.27), (-2.18, 3.17)]


def foder(x0, x1, z0, z1, w=.14, kron=False, bleck=True):
    """Slätputsad omfattning runt ett fönster, plåtbleck under."""
    for a, b in ((x0 - w, x0 - .004), (x1 + .004, x1 + w)): lada(a, b, -.01, .034, z0 - .02, z1 + .004, L_, .004, adr=2)
    lada(x0 - w - .0, x1 + w, -.01, .036, z1 + .004, z1 + w, L_, .004, adr=0)
    if kron: lada(x0 - w - .03, x1 + w + .03, -.01, .075, z1 + w, z1 + w + .05, L_, .008, adr=0); lada(x0 - w - .045, x1 + w + .045, -.01, .10, z1 + w + .05, z1 + w + .062, S_, .002, adr=0)
    lada(x0 - w, x1 + w, -.01, .030, z0 - .15, z0 - .02, L_, .004, adr=0)
    if bleck:
        with at(0, 0, z0 - .012, rx=-7): lada(x0 - .05, x1 + .05, -.02, .155, 0, .014, S_, .002, adr=0)


def valv():
    """Portens omfattning: raka sidor och ett flackt valv med slutsten."""
    w, f = .17, .045
    for a, b in ((-5.44 - w, -5.445), (-2.175, -2.18 + w)): lada(a, b, -.01, f, .70, 3.17, L_, .004, adr=2); lada(a - .02, b + .02, -.01, f + .02, 3.10, 3.19, L_, .006, adr=0)
    P = VALV; n = len(P); C = Vector((-3.81, .9))
    ut = [(Vector(p) + (Vector(p) - C).normalized() * w) for p in P]; ut[0], ut[-1] = Vector((-5.44 - w, 3.19)), Vector((-2.18 + w, 3.19))
    for i in range(n - 1):
        a, b, c, d = Vector(P[i]), Vector(P[i + 1]), ut[i + 1], ut[i]; Q = lambda y: [(v[0], y, v[1]) for v in (a, b, c, d)]; F = Q(f)
        ruta(F, [(p[0] / 2, p[2] / 2) for p in F], L_, (0, 1, 0))
        for u, v, s in ((d, c, 1), (a, b, -1)):
            N = (Vector((v[1] - u[1], u[0] - v[0])) * s * -1).normalized(); N = N if N.dot((u + v) / 2 - C) * s > 0 else -N; ruta([(u[0], f, u[1]), (v[0], f, v[1]), (v[0], -.01, v[1]), (u[0], -.01, u[1])], [(u[0] / 2, 0), (v[0] / 2, 0), (v[0] / 2, .03), (u[0] / 2, .03)], L_, (N[0], 0, N[1]))
    platta([(-3.93, 3.60), (-3.69, 3.60), (-3.63, 3.95), (-3.99, 3.95)], -.01, .075, L_, .006) if False else None
    with at(-3.81, 0, 3.61): lada(-.11, .11, -.01, .078, 0, .30, L_, .012, adr=2)


def list_(z, h=.15, ut=.07):
    """Gördelgesims i tre steg med plåt ovanpå."""
    lada(-6.02, 6.08, -.01, ut * .55, z, z + h * .45, L_, .006, adr=0); lada(-6.03, 6.09, -.01, ut, z + h * .45, z + h, L_, .010, adr=0); lada(-6.035, 6.095, -.01, ut + .02, z + h, z + h + .012, S_, .002, adr=0)


def lisener():
    for a, b in ((-6.03, -5.72), (5.76, 6.09)):
        lada(a, b, -.01, .032, .70, 4.40, L_, .005, adr=2); lada(a, b, -.01, .032, 4.62, 8.0, L_, .005, adr=2)


def sockel():
    """Slätputsad sockel utanför spelets ojämna natursten, ner i marken."""
    for a, b in ((-6.16, -5.40), (-2.22, 6.23)): lada(a, b, -.05, .185, -4.405, .708, "psock", .012, adr=0)
    for a, b in ((-6.16, -5.40), (-2.22, 6.23)):
        with at(0, 0, .69, rx=-8): lada(a, b, -.04, .20, 0, .014, S_, .002, adr=0)


def sockel_runt(butik):
    """Samma släta sockel längs gavlarna och baksidan, utanpå naturstenen. Husets koordinater. Lucka för portgången och butikens bakdörr."""
    B_ = [("x", 6.00, 6.235, -8.42, 7.72, 1), ("x", -6.175, -5.97, -6.68, 7.72, -1), ("x", -2.09, -1.86, -8.745, -6.50, -1), ("y", -8.755, -8.50, -2.09, 2.85, -1), ("x", 2.74, 2.87, -8.755, -8.40, 1), ("y", -6.69, -6.48, -6.175, -5.40, -1), ("y", -6.69, -6.48, -2.24, -2.05, -1)]
    B_ += [("y", -8.425, -8.20, 2.86, 3.52, -1), ("y", -8.425, -8.20, 5.28, 6.235, -1)] if butik else [("y", -8.425, -8.20, 2.86, 6.235, -1)]
    for ax, a, b, c, d, s in B_:
        q = (a, b, c, d) if ax == "x" else (c, d, a, b); i_ = B_.index((ax, a, b, c, d, s)); lada(*q, -4.4 + .003 * i_, .690 - .003 * i_, "psock", .012, adr=1 if ax == "x" else 0)
        yt = b if s > 0 else a                                                              # fallplåt med droppkant
        for (y0, y1, z0, z1) in ((yt - .19 * s, yt + .016 * s, .688, .702), (yt + .014 * s, yt + .018 * s, .672, .702)): lo, hi = sorted((y0, y1)); lada(*((lo, hi, c, d) if ax == "x" else (c, d, lo, hi)), z0 - .003 * i_, z1 - .003 * i_, S_, .001, adr=1 if ax == "x" else 0)
        if form.LOD == 0: kol(*q, -4.4, .70, "concrete")


def smutsruta(n, p, q, z0, z1, N, u0=0., u1=1.):
    a, b, c, d = form.R[n]; ruta([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], [(a + (c - a) * u, b + (d - b) * v) for u, v in ((u0, 0), (u1, 0), (u1, 1), (u0, 1))], "fasadsmuts", (*N, 0))


def smuts(butik):
    """Svag smutston ovanför sockeln runt huset och små regnspår under fönsterbleckens ändar."""
    if form.LOD > 1: return
    e = .006; i = 0
    for p, q, N in (((-5.72, 7.533), (-5.62, 7.533), (0, 1)), ((-2.0, 7.533), (5.76, 7.533), (0, 1)), ((6.05, -8.2), (6.05, 7.45), (1, 0)), ((-6.03, -6.5), (-6.03, 7.45), (-1, 0)), ((-1.91, -8.5), (-1.91, -6.5), (-1, 0)), ((-1.9, -8.53), (2.76, -8.53), (0, -1)), *((((2.78, -8.23), (3.52, -8.23), (0, -1)), ((5.30, -8.23), (6.04, -8.23), (0, -1))) if butik else (((2.78, -8.23), (6.04, -8.23), (0, -1)),))):
        if butik and N == (0, 1) and p[0] > -3: q = (-.20, q[1])
        L = ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) ** .5; k = max(1, round(L / 4.)); o = (N[0] * e, N[1] * e)
        for j in range(k): f = lambda t: (p[0] + (q[0] - p[0]) * t + o[0], p[1] + (q[1] - p[1]) * t + o[1]); w = min(.98, L / k / 4.); u = (i * .37) % (1 - w + .001); smutsruta("s_band", f(j / k), f((j + 1) / k), .70, 1.55 + .12 * (i % 3), N, u, u + w); i += 1
    F_ = [(x, 5.18, .85 if not butik else 1.02) for x in (-3.92, .27, 3.89)] + ([] if butik else [(x, 1.08, .85) for x in (.27, 3.89)])
    for x, z, w in F_:
        for sd in (-1, 1): c = x + sd * (w - .02); h = .62 if z > 2 else .36; smutsruta(f"s_regn{i % 4}", (c - .19, 7.533 + e + .002), (c + .19, 7.533 + e + .002), z - h, z, (0, 1)); i += 1
    for x0, x1, z, y in ((4.52, 5.50, 5.29, -8.23), (-.23, 1.15, 3.20, -8.53), (-.23, 1.15, 7.37, -8.53), *(() if butik else ((4.52, 5.50, 1.19, -8.23),))):
        for c in (x0 + .06, x1 - .06): smutsruta(f"s_regn{i % 4}", (c - .17, y - e - .002), (c + .17, y - e - .002), z - (.60 if z > 2 else .42), z, (0, -1)); i += 1


def nummer(n, x, z): lada(x - .135, x + .135, 0, .012, z - .105, z + .105, K_ + "bla", .003); bild(f"nr{n}s", x, .0145, z, .25, .192, "sgraf")


def gata(x, z): lada(x - .40, x + .40, 0, .012, z - .09, z + .09, K_ + "bla", .003); bild("gata", x, .0145, z, .78, .165, "sgraf")


def porttelefon(x, z): lada(x - .085, x + .085, 0, .022, z - .125, z + .125, "stal", .005); bild("porttel", x, .0245, z, .155, .2325, "sgraf")


def lykta(x, z):
    """Vägglykta i svartlackad plåt med glas på smidesarm."""
    with at(x, 0, z):
        lada(-.045, .045, 0, .02, -.16, .10, S_, .006); ror([(0, .02, .05), (0, .16, .12), (0, .28, .06), (0, .28, .0)], .010, S_, 8, .05); ror([(0, .02, -.12), (0, .12, -.04), (0, .20, .07)], .007, S_, 6, .04)
        with at(0, .28, 0):
            svarv([(.012, .03), (.05, .0), (.125, -.055), (.128, -.065), (.02, -.05)], S_, 6, 20, tat=False)
            for k in range(6):
                v = radians_(k * 60 + 30); w = radians_(k * 60 + 90); P = [(.105 * cos(v), .105 * sin(v), -.065), (.105 * cos(w), .105 * sin(w), -.065), (.07 * cos(w), .07 * sin(w), -.285), (.07 * cos(v), .07 * sin(v), -.285)]; m = (v + w) / 2; ruta(P, [(0, 1), (1, 1), (1, 0), (0, 0)], "glas", (cos(m), sin(m), -.1)); ror([P[0], P[3]], .006, S_, 5)
            svarv([(.072, -.283), (.076, -.30), (.02, -.325), (.0, -.33)], S_, 6, 20); klump(0, 0, -.17, .028, .028, .05, "lyse")


def radians_(v): return v * pi / 180


def tak():
    """Snörasskydd och takstege: svensk taksäkerhet."""
    h = lambda y: 8.27 + (7.93 - y) * TAKL
    for a, b in ((-5.7, 5.8),):
        for d in (.05, .15): ror([(a, 7.15, h(7.15) + d + .03), (b, 7.15, h(7.15) + d + .03)], .014, S_, 8)
        for k in range(9): x = a + .3 + k * (b - a - .6) / 8; ror([(x, 7.30, h(7.30) + .0), (x, 7.13, h(7.15) + .20)], .010, S_, 6); ror([(x, 6.88, h(6.88) + .02), (x, 7.13, h(7.15) + .19)], .008, S_, 6)
    y0, y1 = 7.6, .75
    for x in (3.35, 3.70): ror([(x, y0, h(y0) + .10), (x, y1, h(y1) + .10)], .014, S_, 6)
    n = 24 if form.LOD < 2 else 0
    for k in range(n): y = y0 - .12 - k * (y0 - y1 - .24) / (n - 1); ror([(3.35, y, h(y) + .105), (3.70, y, h(y) + .105)], .010, S_, 5)


TAKL = .645


def kringla(x, z):
    """Förgylld kringla på smidesarm, det gamla bagarskyltet."""
    with at(x, 0, z):
        lada(-.03, .03, 0, .015, -.20, .16, S_, .004); ror([(0, .01, .10), (0, .72, .10)], .012, S_, 8); ror([(0, .01, -.16), (0, .18, -.10), (0, .40, .06), (0, .46, .10)], .009, S_, 8, .06); klump(0, .735, .10, .022, .022, .022, "guld")
        for y in (.30, .56): ror([(0, y, .10), (0, y, .015)], .005, S_, 5)
        P = [(.11, -.19), (.04, -.06), (-.06, .08), (-.17, .12), (-.25, .03), (-.22, -.11), (-.12, -.19), (0, -.215), (.12, -.19), (.22, -.11), (.25, .03), (.17, .12), (.06, .08), (-.04, -.06), (-.11, -.19)]
        with at(0, .43, -.125, rz=90): ror([(a, .017 * (1 if i < 3 else -1 if i > 11 else 0), b) for i, (a, b) in enumerate(P)], .031, "guld", 10, .06)


def markis(x0, x1, z, djup=1.15, fall=.55):
    """Randig väv på stomme, lätt nedsjunken mellan armarna, våglig kant."""
    a, b, c, d = form.R["markis"]; n, m = form.nn(28, 7), 4 if form.LOD < 2 else 1; W = x1 - x0; st = 2.8
    U = lambda s, t: (a + (c - a) * min(1, s * W / 4.8), b + (d - b) * (1 - t))
    f = lambda s, t: (x0 + W * s, .05 + djup * t, z - fall * t - .035 * sin(pi * t) * (.6 + .4 * abs(cos(s * pi * 3))))
    for s_, dz in ((1, 0), (-1, -.004)):
        for i in range(n):
            for j in range(m):
                q = [(i / n, j / m), ((i + 1) / n, j / m), ((i + 1) / n, (j + 1) / m), (i / n, (j + 1) / m)]; P = [(p[0], p[1], p[2] + dz) for p in (f(*k) for k in q)]; ruta(P, [U(*k) for k in q], "sgraf", (0, .43 * s_, .9 * s_))
        for i in range(n):                                                                  # hängande kappa
            e = lambda s: (x0 + W * s, .05 + djup + .004 * s_, z - fall); v = lambda s: .16 + .03 * abs(sin(s * W / .30 * pi / 2)); p, r = e(i / n), e((i + 1) / n); hv = lambda s: (a + (c - a) * min(1, s * W / 4.8))
            ruta([p, r, (r[0], r[1] + .01, r[2] - v((i + 1) / n)), (p[0], p[1] + .01, p[2] - v(i / n))], [(hv(i / n), b + .06), (hv((i + 1) / n), b + .06), (hv((i + 1) / n), b), (hv(i / n), b)], "sgraf", (0, s_, 0))
    lada(x0 - .02, x1 + .02, .0, .10, z - .02, z + .07, S_, .01, adr=0); ror([(x0, .05 + djup, z - fall - .012), (x1, .05 + djup, z - fall - .012)], .016, "stal", 8)
    for x in (x0 + .12, x1 - .12): ror([(x, .02, z - .62), (x, .05 + djup, z - fall - .03)], .012, "stal", 8)


def fasad(butik=False):
    with at(0, Y, 0):
        lisener(), list_(4.44), sockel(), valv()
        for x in (-3.92, .27, 3.89): w = 1.02 if butik else .85; foder(x - w, x + w, 5.33, 6.75, kron=True)
        if not butik:
            for x in (.27, 3.89): foder(x - .85, x + .85, 1.23, 2.65)
            nummer(12, -1.55, 2.36), porttelefon(-1.62, 1.62), lykta(-1.60, 3.35), gata(5.12, 3.98) if False else gata(4.98, 3.72)
        else:
            foder(-.03, 4.18, .67, 3.21, bleck=False, w=.13)
            lada(-.20, 4.36, -.01, .07, 3.50, 4.16, "port_gron", .012, adr=0); bild("kond", 2.08, .0725, 3.83, 4.30, .602, "sgraf")
            markis(-.16, 4.32, 3.40), kringla(-1.02, 3.66), nummer(14, -1.55, 2.36), porttelefon(-1.62, 1.62), lada(-1.30, -.90, .0, .014, 1.40, 1.875, "port_gron", .003), bild("oppet", -1.10, .0165, 1.6375, .37, .436, "sgraf")
            for x in (.7, 3.45): vagg_(x, 4.30)
    tak(), sockel_runt(butik), smuts(butik)
    if form.LOD == 0: kol(-6.16, -5.40, Y - .05, Y + .185, -4.4, .70, "concrete"), kol(-2.22, 6.23, Y - .05, Y + .185, -4.4, .70, "concrete")


def vagg_(x, z):
    """Svanhalslampa över skylten."""
    with at(x, 0, z): lada(-.04, .04, 0, .025, -.05, .05, S_, .004); ror([(0, .02, .0), (0, .18, .07), (0, .36, .03), (0, .40, -.03)], .010, S_, 8, .06); svarv([(.018, 0), (.04, -.015), (.095, -.085), (.092, -.088), (.03, -.02)], S_, 18, 60, x=0, y=.40, z=-.03, tat=False); klump(0, .40, -.085, .03, .03, .035, "lyse")


def pratare():
    """Gatupratare, hopfällbar A-skylt."""
    for s in (1, -1):
        with at(0, s * .22, .012, rx=s * 13): lada(-.33, .33, -.012, .012, 0, 1.0, "port_brun", .005, adr=2); bild("pratare", 0, .0145, .53, .56, .84, "sgraf") if s > 0 else [lada(-.28, .28, -.0135, -.012, .11, .95, K_ + "svart", 0), bild_bak("pratare", -.0155, .53, .56, .84)]
    for x in (-.335, .335): ror([(x, -.12, .45), (x, .12, .45)], .005, "stal", 6)


def bild_bak(n, y, z, w, h):
    with at(0, y, 0, rz=180): bild(n, 0, 0, z, w, h, "sgraf")


UTE = {"Fasad_B": (fasad, False), "Fasad_K": (fasad, True), "Pratare": (pratare,)}
