"""Transformatorstationernas utsida ovanpå spelets hus: T = torn i puts, R = torn i rött tegel, S = stort ställverk (E_01), N = ställverk med torn (E_02). x = husets x, y = husets z, z = höjd."""
import math
from form import *  # noqa: F401,F403
import form
import importlib.util
from pathlib import Path as _P
_s = importlib.util.spec_from_file_location("bst_ute", _P(__file__).resolve().parents[1] / "brand/ute.py"); bst = importlib.util.module_from_spec(_s); _s.loader.exec_module(bst); vagglampa = bst.vagglampa
S_, K_, G_ = "platsvart", "farg:", "ngraf"


def matt(n, w): a, b, c, d = form.R[n]; return w * (d - b) / (c - a) / 2


def skylt(n, x, z, w, y=0., t=.006):
    """Plåtskylt med rundade hörn och skruvar, baksidan i y."""
    h = matt(n, w); lada(x - w / 2, x + w / 2, y, y + t, z - h / 2, z + h / 2, "stal", .001); bild(n, x, y + t + .002, z, w - .004, h - .004, G_)
    if form.LOD == 0:
        for sx in (-1, 1): klump(x + sx * (w / 2 - .016), y + t + .002, z + h / 2 - .016, .005, .003, .005, "stal")


def triangel(x, z, w, y=0.):
    """Varningstriangeln som egen plåt, ingen fyrkant bakom."""
    h = matt("s_blixt", w); a, b, c, d = form.R["s_blixt"]; k = .03; P = [(x + w * (.5 - k), z - h * .46), (x - w * (.5 - k), z - h * .46), (x, z + h * .46)]; U = lambda p: (a + (c - a) * (.5 - (p[0] - x) / w), b + (d - b) * (.5 + (p[1] - z) / h))
    ruta([(p[0], y + .006, p[1]) for p in P], [U(p) for p in P], G_, (0, 1, 0))
    for p, q in zip(P, P[1:] + P[:1]): m = ((q[1] - p[1]), -(q[0] - p[0])); L = (m[0] ** 2 + m[1] ** 2) ** .5; s = 1 if (p[0] + q[0] - 2 * x) * m[0] + (p[1] + q[1] - 2 * z + .3 * h) * m[1] > 0 else -1; ruta([(p[0], y - .005, p[1]), (q[0], y - .005, q[1]), (q[0], y + .006, q[1]), (p[0], y + .006, p[1])], [(.5, .5)] * 4, "stal", (s * m[0] / L, 0, s * m[1] / L))


def pyramid(a, z0, z1, mat, falsar=.46):
    """Falsat plåttak med fyra fall, nockspira, takfot med list och underbräda."""
    for rz in (0, 90, 180, 270):
        with at(rz=rz):
            P = [(a, a, z0), (-a, a, z0), (0, 0, z1)]; L = (a * a + (z1 - z0) ** 2) ** .5; ruta(P, [(a, 0), (-a, 0), (0, L)], mat, (0, z1 - z0, a))
            ruta([(a, a, z0 - .05), (-a, a, z0 - .05), (-a, a, z0), (a, a, z0)], [(a, 0), (-a, 0), (-a, .05), (a, .05)], mat, (0, 1, 0)); ruta([(a, a, z0 - .05), (-a, a, z0 - .05), (-a + .5, a - .5, z0 - .05), (a - .5, a - .5, z0 - .05)], [(a, 0), (-a, 0), (-a + .5, .5), (a - .5, .5)], "nljus", (0, 0, -1))
            n = int(a / falsar)
            if form.LOD < 2:
                for k in range(-n, n + 1):
                    x = k * falsar; t = abs(x) / a; h = z0 + (z1 - z0) * (1 - t)
                    if a - abs(x) > .12: ror([(x, a + .004, z0 - .01), (x, a, z0 + .012), (x, max(abs(x), .05), h + .012 if x else z1 - .02)], .011, mat, 4)
            ror([(a, a, z0 + .006), (0, 0, z1 + .01)], .022, mat, 6)
    svarv([(.10, -.10), (.085, .0), (.035, .06), (.026, .16), (.055, .20), (.066, .245), (.050, .29), (.014, .33), (.008, .52), (0, .56)], mat, 14, 40, z=z1)


def torn(tegel):
    T_ = "ntakrod" if not tegel else "ntaksvart"; W_, FA = "ntegel" if tegel else "nljus", 1.752
    pyramid(2.26, 7.985, 9.80, T_, .47)
    for a, z0, z1 in ((1.955, 7.72, 7.95),):                                 # profilerad taklist runt spelets platta takfot
        for q in ((-a, a, a - .10, a), (-a, a, -a, -a + .10), (a - .10, a - .001, -a + .1, a - .1), (-a + .001, -a + .10, -a + .1, a - .1)): lada(*q, z0, z1, "nljus", .02, adr=0)
    for q in ((-1.98, 1.98, 1.90, 1.98), (-1.98, 1.98, -1.98, -1.90), (1.90, 1.979, -1.90, 1.90), (-1.979, -1.90, -1.90, 1.90)): lada(*q, 3.66, 3.80, "nljus", .02, adr=0)     # mellanlist
    for rz in (0, 90, 180, 270):
        with at(rz=rz): ruta([(1.99, 1.99, 3.79), (-1.99, 1.99, 3.79), (-1.50, 1.50, 3.985), (1.50, 1.50, 3.985)], [(1.99, 0), (-1.99, 0), (-1.5, .53), (1.5, .53)], T_, (0, .37, .93)); ruta([(1.99, 1.99, 3.765), (-1.99, 1.99, 3.765), (-1.99, 1.99, 3.79), (1.99, 1.99, 3.79)], [(1.99, 0), (-1.99, 0), (-1.99, .02), (1.99, .02)], T_, (0, 1, 0))
    if tegel:                                                                             # tandsnitt under taklisten, stickbåge över dörren
        for rz in (0, 90, 180, 270):
            with at(rz=rz):
                for k in range(11): lada(-1.46 + k * .28, -1.34 + k * .28, 1.53, 1.60, 7.40, 7.585, "ntegel_mork", .004, adr=2) if form.LOD < 2 else None
                lada(-1.575, 1.575, 1.53, 1.578, 7.34 + .0025 * (rz // 90), 7.41 + .0025 * (rz // 90), "ntegel_mork", .004, adr=0)
        n = 17
        for k in range(n):
            if form.LOD > 1: break
            t0 = math.radians((k - n / 2) * 4.75 + .24); t1 = math.radians((k + 1 - n / 2) * 4.75 - .24); q_ = lambda r, t: (r * sin(t), 1.243 + r * cos(t))
            with at(rx=90): platta([q_(1.252, t0), q_(1.252, t1), q_(1.498, t1), q_(1.498, t0)], -(FA + .010 + .003 * (k * 7 % 3)), -(FA - .018 - .002 * (k % 2)), ("nsten", "nsten2", "nsten")[k * 5 % 3], .004)
        P = [(r * sin(math.radians(v)), r * cos(math.radians(v))) for r, V in ((1.25, range(-40, 41, 5)), (1.50, range(40, -41, -5))) for v in V]
        with at(rx=90): platta([(x, 1.243 + z) for x, z in P], -(FA + .004), -(FA - .03), "nbruk" if form.LOD < 2 else "nsten", 0)
    else:
        for x0, x1 in ((-.90, -.72), (.72, .90)): lada(x0, x1, FA - .03, FA + .026, .38, 2.28, W_, .006, adr=2)                          # slät omfattning
        lada(-.90, .90, FA - .03, FA + .027, 2.28, 2.46, W_, .006, adr=0); lada(-.95, .95, FA - .03, FA + .07, 2.46, 2.51, W_, .008, adr=0)
        for rz in (0, 90, 180, 270):
            with at(rz=rz):
                for s in (-1, 1):
                    q = sorted((s * 1.774, s * 1.40)); lada(*q, FA - .04, FA + .024, .385, 3.665, W_, .006, adr=2) if rz or s > 0 else lada(-1.545, -1.40, FA - .04, FA + .024, .385, 3.665, W_, .006, adr=2)
                    q = sorted((s * 1.566, s * 1.24)); lada(*q, 1.50, 1.566, 3.97, 7.62, W_, .006, adr=2) if rz not in (0, 270) else None
    sk = "s_t087" if tegel else "s_t214"
    with at(0, FA, 0): skylt(sk, 1.16, 1.86, .44); skylt("s_fara", 1.16, 1.545, .44); vagglampa(0, .0, 2.95)
    with at(0, -FA, 0, rz=180): triangel(0, 1.75, .34); skylt("s_obehorig", 0, 1.44, .36)
    with at(FA, 0, 0, rz=-90): skylt("s_fara", 1.05, 1.95, .40)
    for s in (-1, 1): q = sorted((s * .662, s * .738)); lada(*q, 1.655, 1.698, .02, 2.27 if tegel else 2.47, "ngron", .004, adr=2)                                   # rak karm utanpå spelets
    lada(-.95, .95, 1.72, 2.62, -1.2, .019, "nbetong", .015); kol(-.95, .95, 1.72, 2.62, -1.2, .019, "concrete")                                 # trappsten


def ranna(x0, x1, y, z, ner, zn=.12):
    """Halvrund hängränna med stuprör, böj vid väggen och utkastare. Baksidan (-y) av huset."""
    v = [pi + pi * k / 8 for k in range(9)]; r = .062
    for a, b in zip(v, v[1:]):
        for q, s in ((r, 1), (r - .004, -1)): P = [(x0, y + q * cos(a), z + q * sin(a)), (x1, y + q * cos(a), z + q * sin(a)), (x1, y + q * cos(b), z + q * sin(b)), (x0, y + q * cos(b), z + q * sin(b))]; m = (a + b) / 2; ruta(P, [(x0, 0), (x1, 0), (x1, .03), (x0, .03)], S_, (0, s * cos(m), s * sin(m)))
    for x in (x0, x1): lada(x - .003, x + .003, y - r, y + r, z - r, z, S_, 0)
    for x, yv in ner:
        ror([(x, y, z - .05), (x, y, z - .16), (x, yv - .075, z - .42), (x, yv - .075, zn + .10), (x, yv - .20, zn)], .040, S_, 12, .07)
        for h in (z - .75, z - 2.2, zn + .55): lada(x - .05, x + .05, yv - .12, yv + .01, h, h + .025, S_, .002)


def smutsband(p, q, z0, z1, N, i=0, e=.005):
    """Svag smutston nertill på putsen, stadskärnehusens ruta."""
    if form.LOD > 1: return
    a, b, c, d = form.R["s_band"]; L = ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) ** .5; w = min(.95, L / 4); u = (i * .37) % (1 - w); o = (N[0] * e, N[1] * e)
    ruta([(p[0] + o[0], p[1] + o[1], z0), (q[0] + o[0], q[1] + o[1], z0), (q[0] + o[0], q[1] + o[1], z1), (p[0] + o[0], p[1] + o[1], z1)], [(a + (c - a) * s, b + (d - b) * t) for s, t in ((u, 0), (u + w, 0), (u + w, 1), (u, 1))], "fasadsmuts", (*N, 0))


def regn(i, x, y, z, h, w=.34):
    if form.LOD > 1: return
    a, b, c, d = form.R[f"s_regn{i % 4}"]; ruta([(x - w / 2, y, z - h), (x + w / 2, y, z - h), (x + w / 2, y, z), (x - w / 2, y, z)], [(a, b), (c, b), (c, d), (a, d)], "fasadsmuts", (0, 1, 0))


def galler(x0, x1, z0, z1, mat="ngron", ut=.075, s=.10):
    """Helt ventilationsgaller i plåt framför spelets trasiga nät. Baksidan i y = 0."""
    for a, b in ((x0 - .06, x0), (x1, x1 + .06)): lada(a, b, -.01, ut + .008, z0 - .06, z1 + .06, mat, .003, adr=2)
    for a, b in ((z0 - .06, z0), (z1, z1 + .06)): lada(x0 - .058, x1 + .058, -.01, ut + .012, a, b, mat, .003, adr=0)
    ruta([(x1, .055, z0), (x0, .055, z0), (x0, .055, z1), (x1, .055, z1)], [(x1, z0), (x0, z0), (x0, z1), (x1, z1)], S_, (0, 1, 0))
    if form.LOD < 2:
        n = max(2, round((z1 - z0) / s)); h = (z1 - z0) / n
        for k in range(n): a, b = z0 + k * h, z0 + (k + 1) * h; ruta([(x1, ut + .006, a + .012), (x0, ut + .006, a + .012), (x0, .057, b - .004), (x1, .057, b - .004)], [(x1, 0), (x0, 0), (x0, h), (x1, h)], mat, (0, h, .03)); ruta([(x1, ut + .009, a + .013), (x0, ut + .009, a + .013), (x0, .060, b - .003), (x1, .060, b - .003)], [(x1 / 4 + z0, a / 4), (x0 / 4 + z0, a / 4), (x0 / 4 + z0, b / 4), (x1 / 4 + z0, b / 4)], "pplat", (0, h, .03)); ruta([(x1, ut + .006, a + .012), (x0, ut + .006, a + .012), (x0, .058, a + .006), (x1, .058, a + .006)], [(x1, 0), (x0, 0), (x0, .02), (x1, .02)], mat, (0, 0, -1))
        if x1 - x0 > 1.6: m = (x0 + x1) / 2; lada(m - .025, m + .025, .02, ut + .010, z0, z1, mat, .002, adr=2)


def sockel(B_, mat="nsock"):
    """Slät putsad sockel utanpå spelets flagade kant. (axel, a, b, utsida, tecken, överkant, underkant)"""
    for i, (ax, a, b, u, s, t, *n) in enumerate(B_):
        n = n[0] if n else -4.4; lo, hi = sorted((u - .05 * s, u + .045 * s)); q = (a, b, lo, hi) if ax == "y" else (lo, hi, a, b); e = .002 * (i % 5); lada(*q, n + e, t - e, mat, .012, adr=0 if ax == "y" else 1)
        if form.LOD == 0: kol(*q, n, t, "concrete")


def stort():
    """E_01: rött tegel, slät sockel, stöd under lastkajen, skyltar."""
    f, r, b, l = 3.75, 11.25, -3.75, -11.15
    sockel([("y", -11.20, -10.33, f, 1, .37), ("y", -7.66, 3.18, f, 1, .37), ("y", 3.16, 3.47, f, 1, .40), ("y", 3.45, 3.76, f, 1, .60, 0), ("y", 3.74, 4.05, f, 1, .78, .1), ("y", 4.03, 4.35, f, 1, .97, .2), ("y", 4.33, 4.89, f, 1, 1.06, .4), ("y", 7.50, 7.89, f, 1, 1.06, .7), ("y", 10.51, 11.30, f, 1, 1.06),
            ("x", -1.76, 3.79, r, 1, 1.06), ("x", -3.79, -3.24, r, 1, 1.06), ("x", -3.79, 3.79, l, -1, .37), ("y", -11.19, -9.03, b, -1, .37), ("y", -7.46, -6.00, b, -1, .37), ("y", -5.53, -4.25, b, -1, .37), ("y", -3.76, -2.49, b, -1, .37), ("y", -2.0, 11.29, b, -1, .37), ("y", -6.01, -5.52, b, -1, .125), ("y", -4.26, -3.75, b, -1, .125), ("y", -2.50, -1.99, b, -1, .125)])
    lada(4.95, 10.66, 4.98, 5.20, -4.4, .60, "nbetong", .012, adr=0); kol(4.95, 10.66, 4.98, 5.20, -4.4, .60, "concrete")                      # mur under kajen
    for a, c in ((4.95, 5.17), (10.44, 10.66)): lada(a, c, 3.76, 5.0, -4.4, .598, "nbetong", .012, adr=1); kol(a, c, 3.76, 5.0, -4.4, .60, "concrete")
    with at(0, f, 0):
        skylt("s_elverk", -3.6, 4.08, 3.5, t=.02); [lada(x - .02, x + .02, -.01, .02, 3.9, 4.27, S_, 0) for x in (-5.0, -3.6, -2.2)]
        skylt("s_stv1", -7.02, 2.02, .50); skylt("s_fara", -7.02, 1.66, .44); skylt("t1", 7.70, 2.45, .22); skylt("t2", 4.62, 2.45, .22); skylt("s_fara", 2.2, 1.95, .55)
        for x in (1.6, -.2): vagglampa(x, 0, 3.05)
    with at(0, b, 0, rz=180): skylt("s_obehorig", 7.10, 1.75, .40); skylt("s_fara", 7.10, 1.50, .40); vagglampa(8.25, 0, 2.72); triangel(-3.4, 1.9, .42)
    with at(r, 0, 0, rz=-90): skylt("s_obehorig", 1.35, 1.80, .40); triangel(1.35, 2.13, .30)
    with at(l, 0, 0, rz=90): triangel(0, 1.95, .45)
    for x0, x1, y0, y1 in ((-10.33, -7.66, 3.60, 3.775), (11.10, 11.275, -3.30, -1.72), (-9.05, -7.44, -3.775, -3.60)): lada(x0, x1, y0, y1, -.4, .047, "nbetong", .006)          # trösklar
    ranna(-10.72, 10.82, -4.05, 4.12, [(-10.45, b), (.6, b), (10.62, b)])


def norra():
    """E_02: gult tegel, hela galler, slät sockel, skyltar."""
    f, r, b, l = 5.01, 7.01, -5.01, -6.61
    sockel([("y", 2.37, 4.13, f, 1, .47), ("y", 5.68, 7.055, f, 1, .47), ("x", -5.05, 5.05, r, 1, .465), ("x", -5.05, 5.05, l, -1, .465), ("y", -6.65, -1.20, b, -1, .47), ("y", .35, 7.055, b, -1, .47)])
    with at(0, f, 0): galler(-.70, 1.90, 3.77, 4.82); galler(-5.29, -2.69, 3.77, 4.82); skylt("s_stv2", -1.70, 2.75, .62); skylt("s_fara", -1.70, 2.34, .52); skylt("t2", -5.62, 2.7, .24); skylt("t1", 2.22, 2.7, .24); skylt("s_obehorig", 3.50, 1.80, .42)
    with at(0, b, 0, rz=180):
        galler(-.42, 1.27, 6.17, 9.05, s=.12); galler(-4.90, -3.30, 3.46, 4.51); galler(-.37, 1.20, 3.46, 4.51); galler(2.21, 3.79, 3.46, 4.51)
        skylt("s_obehorig", 1.62, 1.85, .40); skylt("s_fara", 1.62, 1.60, .40); vagglampa(-1.35, 0, 2.62)
    for x0, x1, y0, y1 in ((4.12, 5.69, 4.86, 5.035), (-1.21, .36, -5.035, -4.86)): lada(x0, x1, y0, y1, -.4, .058, "nbetong", .006)
    with at(0, 2.215, 0): skylt("s_elverk", -1.80, 7.35, 5.2, t=.02)
    with at(r, 0, 0, rz=-90): triangel(-2.1, 2.0, .42)


UTE = {"Fasad_T": (torn, False), "Fasad_R": (torn, True), "Fasad_S": (stort,), "Fasad_N": (norra,)}
