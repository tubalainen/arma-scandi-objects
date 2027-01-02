"""Mansardhusets insida: rum, trappa, räcken, dörrfoder. Samma mått som plan.py."""
import math
from form import *  # noqa: F401,F403
import form
from plan import *  # noqa: F401,F403
import plan as P_
SKALA = {"golv_furu": .55, "golv_schack": .60, "ptapet": 2., "kakel": .88}
LI, ST = "mhlist", "mhsteg"


def kolp(*a, **k): import ute; ute.kolp(*a, **k)


def falt(a, b, y0, y1, H_):
    X = sorted({a, b, *[min(b, max(a, h[i])) for h in H_ for i in (0, 1)]}); U = []
    for p, q in zip(X, X[1:]):
        if q - p < .004: continue
        v = y0
        for h in sorted((h for h in H_ if h[0] < (p + q) / 2 < h[1]), key=lambda h: h[2]):
            if h[2] - v > .004: U.append((p, q, v, h[2]))
            v = max(v, h[3])
        if y1 - v > .004: U.append((p, q, v, y1))
    return U


def hal_i(ax, c, s, a, b, y0, y1):
    """Hålen i en rumsvägg: fönster och dörrar i ytterväggen, och innerdörrar. ax 'x': väggen ligger på x = c och löper längs z."""
    L = []
    for r, m, y, sort in UT:
        w, h = MATT[sort]; rx = "x" if r in "ov" else "z"; yta = {"o": IX, "v": -IX, "n": IZ, "s": -IZ}[r]
        if rx == ax and abs(yta - c) < .01 and a < m < b and y0 - .01 <= y < y1: L.append((m - w / 2, m + w / 2, y, y + h))
    for rx, k, m, y in IN:
        if rx == ax and abs(k - c) < .08 and a < m < b and abs(y - y0) < .01: L.append((m - IB / 2, m + IB / 2, y, y + IH))
    return L


def rum(n):
    x0, x1, z0, z1, y0, y1, mat, go = RUM[n]; HL = (TR["x0"], TR["x1"] + .02, TR["z1"], TR["hal"])
    def yta(z, m, nz, hl=None):
        R_ = [(x0, x1, z0, z1)]
        if hl: a, b, c, d = hl; R_ = [q for q in ((x0, a, z0, z1), (b, x1, z0, z1), (a, b, z0, c), (a, b, d, z1)) if q[1] - q[0] > .01 and q[3] - q[2] > .01]
        for a, b, c, d in R_: P = [(a, c, z), (b, c, z), (b, d, z), (a, d, z)]; s = SKALA.get(m, 1.); ruta(P, [(p[0] / s, p[1] / s) for p in P], m, (0, 0, nz))
        return R_
    for a, b, c, d in yta(y0, go, 1, HL if n == "uhall" else None):
        if y0 > 1: kol(a - .13, b + .13, c - .13, d + .13 * (n != "uhall"), y0 - .24, y0, "wood")
        else: kol(a - .13, b + .13, c - .13, d + .13, y0 - .1, y0, "wood")
    for a, b, c, d in yta(y1, "mhtakv", -1, HL if n == "hall" else None):
        if y1 > 4: kol(a, b, c, d, y1, y1 + .05, "plaster" if "plaster" in GM else "wood")
    t = SKALA.get(mat, .60)
    for ax, c, s, a, b in (("x", x0, 1, z0, z1), ("x", x1, -1, z0, z1), ("z", z0, 1, x0, x1), ("z", z1, -1, x0, x1)):
        H_ = hal_i(ax, c, s, a, b, y0, y1); nr = (s, 0, 0) if ax == "x" else (0, s, 0); pt = (lambda u, v, d=0.: (c + s * d, u, v)) if ax == "x" else (lambda u, v, d=0.: (u, c + s * d, v)); k = s * (1 if ax == "z" else -1)
        for p, q, v0, v1 in falt(a, b, y0, y1, H_):
            P = [pt(p, v0), pt(q, v0), pt(q, v1), pt(p, v1)]; U = [(p * k / t, v0 / t), (q * k / t, v0 / t), (q * k / t, v1 / t), (p * k / t, v1 / t)]; ruta(P, U, mat, nr)
            if min(abs(c - g) for g in (IX, -IX, IZ, -IZ)) > .01: d = tuple(-v * (.06 if n not in ("uhall",) or abs(c) < 1.3 else .06) for v in nr); kolp(P, d, "plaster" if "plaster" in GM else "wood")
        if form.LOD > 1: continue
        lad = lambda u0, u1, d0, d1, v0, v1, f=.004: lada(*sorted((c + s * d0, c + s * d1)), u0, u1, v0, v1, LI, f, adr=1) if ax == "x" else lada(u0, u1, *sorted((c + s * d0, c + s * d1)), v0, v1, LI, f, adr=0)
        D = [h for h in H_ if h[2] < y0 + .02]; w = .078; xs = [a]
        for h in sorted(D): xs += [h[0] - w, h[1] + w]
        xs += [b]; e = .0165 * (ax == "z"); xs[0] += e; xs[-1] -= e; trappa = (n == "hall" and ax == "x" and s > 0)
        for p, q in zip(xs[::2], xs[1::2]):
            if trappa: p = max(p, TR["z0"] + .03)
            if n == "uhall" and ax == "x" and s > 0:
                for u, v in ((p, min(q, TR["z1"])), (max(p, TR["hal"] + .03), q)):
                    if v - u > .03: lad(u, v, 0, .016, y0, y0 + .105)
                continue
            if q - p > .03: lad(p, q, 0, .016, y0, y0 + (.105 if n != "bad" else .06))
        for h in H_:
            if h in D: lad(h[0] - w, h[0] + .002, 0, .022, y0, h[3]), lad(h[1] - .002, h[1] + w, 0, .022, y0, h[3]), lad(h[0] - w - .006, h[1] + w + .006, 0, .026, h[3] - .002, h[3] + w)
            else: lad(h[0] - w, h[0] + .002, 0, .020, h[2] - .02, h[3]), lad(h[1] - .002, h[1] + w, 0, .020, h[2] - .02, h[3]), lad(h[0] - w - .004, h[1] + w + .004, 0, .023, h[3] - .002, h[3] + w), lad(h[0] - w - .02, h[1] + w + .02, 0, .075, h[2] - .032, h[2] + .001, .006), lad(h[0] - w, h[1] + w, 0, .016, h[2] - .10, h[2] - .030)
        if n != "bad": e = .036 * (ax == "z"); lad(a + e, b - e, 0, .035, y1 - .045, y1 + .001, .010)


def smygar():
    """Innerdörrarnas smygar genom den tunna väggen och tröskeln."""
    for ax, c, m, y in IN:
        a, b = m - IB / 2, m + IB / 2; d = P2 / 2 + .001; pt = (lambda u, v, e: (c + e, u, v)) if ax == "x" else (lambda u, v, e: (u, c + e, v)); nr = (lambda k: (0, k, 0)) if ax == "x" else (lambda k: (k, 0, 0))
        for u, k in ((a, 1), (b, -1)): ruta([pt(u, y, -d), pt(u, y, d), pt(u, y + IH, d), pt(u, y + IH, -d)], [(0, y), (.12, y), (.12, y + IH), (0, y + IH)], LI, nr(k))
        ruta([pt(a, y + IH, -d), pt(b, y + IH, -d), pt(b, y + IH, d), pt(a, y + IH, d)], [(a, 0), (b, 0), (b, .12), (a, .12)], LI, (0, 0, -1)); q = sorted((pt(a, 0, -d)[:2], pt(b, 0, d)[:2])); X, Y = sorted((q[0][0], q[1][0])), sorted((q[0][1], q[1][1])); lada(*X, *Y, y - .02, y + .010, ST, .004)


def trappan():
    x0, x1, z0, z1, n = (TR[k] for k in ("x0", "x1", "z0", "z1", "n")); H_ = F1 - F0; r, g = H_ / n, (z0 - z1) / (n - 1)
    for i in range(n - 1):
        y = F0 + (i + 1) * r; a = z0 - (i + 1) * g; lada(x0 + .004, x1 + .018, a - .005, a + g + .028, y - .034, y, ST, .006, adr=0); P = [(x0, a + g, y - r), (x1, a + g, y - r), (x1, a + g, y - .03), (x0, a + g, y - .03)]; ruta(P, [(p[0], p[2]) for p in P], LI, (0, 1, 0))
    P = [(x0, z1, F1 - r), (x1, z1, F1 - r), (x1, z1, F1 - .0), (x0, z1, F1 - .0)]; ruta(P, [(p[0], p[2]) for p in P], LI, (0, 1, 0))
    V_ = [(x1, z0, F0)]                                                                                                 # inklädd sida med vangstycke
    for i in range(n - 1): y = F0 + (i + 1) * r - .03; a = z0 - i * g; V_ += [(x1, a, y), (x1, a - g, y)]
    for i in range(n - 1): a = z0 - i * g; y = F0 + (i + 1) * r - .03; P = [(x1, a, F0), (x1, a - g, F0), (x1, a - g, y), (x1, a, y)]; ruta(P, [(p[1], p[2]) for p in P], LI, (1, 0, 0))
    P = [(x1, z1, F1 - .25), (x1, z1 + .001, F1)]; kolp([(x0, z0 + .03, F0), (x0, z1, F1), (x0, z1, F0)], (x1 - x0, 0, 0), "wood")
    D = Vector((0, z1 - z0, H_)).normalized(); nr = Vector((0, D.z, D.y)) * 1
    if form.LOD < 2:                                                                                                    # städskåpets dörr under trappan
        a, b = -.98, -.28; lada(x1 - .004, x1 + .016, a - .06, b + .06, F0 + .02, F0 + 1.63, LI, .003); lada(x1 + .010, x1 + .024, a, b, F0 + .05, F0 + 1.57, LI, .004); lada(x1 + .020, x1 + .028, a + .09, b - .09, F0 + .17, F0 + .70, LI, .004); lada(x1 + .020, x1 + .028, a + .09, b - .09, F0 + .82, F0 + 1.45, LI, .004); klump(x1 + .050, b - .05, F0 + .86, .016, .016, .016, "stal"); ror([(x1 + .02, b - .05, F0 + .86), (x1 + .05, b - .05, F0 + .86)], .006, "stal", 6)
    # räcke: nedre stolpe, spjälor, handledare som slutar mot hallens tak; uppe runt hålet
    X = x1 - .035; zf = lambda y_: F0 + (z0 - y_) / g * r + r; rk = .88
    lada(X - .045, X + .045, z0 - .05, z0 + .045, F0, F0 + 1.10, LI, .008, adr=2); lada(X - .060, X + .060, z0 - .065, z0 + .060, F0 + 1.09, F0 + 1.125, ST, .012); ytop = TR["hal"] - .05
    a, b = z0 - .03, z1 + .05; ror([(X, a, zf(a) + rk - .06), (X, b, zf(b) + rk - .06)], .026, ST, 10)
    if form.LOD < 2:
        for i in range(n - 1):
            for k in (.25, .75): y_ = z0 - (i + k) * g; h0 = F0 + (i + 1) * r; lada(X - .014, X + .014, y_ - .014, y_ + .014, h0, zf(y_) + rk - .07, LI, .003, adr=2)
    Y0, Y1 = z1 + .01, TR["hal"] + .03; X2 = x1 + .045
    for x, y in ((X2, Y0 + .035), (X2, Y1)): lada(x - .045, x + .045, y - .045, y + .045, F1, F1 + 1.02, LI, .008, adr=2); lada(x - .058, x + .058, y - .058, y + .058, F1 + 1.01, F1 + 1.045, ST, .012)
    lada(X2 - .03, X2 + .03, Y0 + .08, Y1 - .045, F1 + .90, F1 + .945, ST, .010, adr=1); lada(x0 + .002, X2 - .045, Y1 - .03, Y1 + .03, F1 + .90, F1 + .945, ST, .010, adr=0); lada(X2 - .02, X2 + .02, Y0 + .08, Y1 - .045, F1 + .07, F1 + .105, LI, .004, adr=1); lada(x0 + .002, X2 - .045, Y1 - .02, Y1 + .02, F1 + .07, F1 + .105, LI, .004, adr=0)
    if form.LOD < 2:
        m = 24; [lada(X2 - .013, X2 + .013, y - .013, y + .013, F1 + .10, F1 + .905, LI, .003, adr=2) for y in (Y0 + .14 + i * (Y1 - Y0 - .24) / m for i in range(m + 1))]; [lada(x - .013, x + .013, Y1 - .013, Y1 + .013, F1 + .10, F1 + .905, LI, .003, adr=2) for x in (x0 + .08 + i * .118 for i in range(8))]
    kol(X2 - .03, X2 + .03, Y0, Y1, F1, F1 + .96, "wood"); kol(x0, X2, Y1 - .03, Y1 + .03, F1, F1 + .96, "wood"); kolp([(X - .025, z0, F0), (X - .025, z0, F0 + 1.05), (X - .025, z1, F1 + .9), (X - .025, z1, F1)], (.05, 0, 0), "wood")
    # hålets kanter: bjälklagets tjocklek
    a, b, c, d = x0, x1 + .02, z1, TR["hal"]
    for P, N in (([(b, c, T0), (b, d, T0), (b, d, F1), (b, c, F1)], (-1, 0, 0)), ([(a, d, T0), (b, d, T0), (b, d, F1), (a, d, F1)], (0, -1, 0)), ([(a, c, T0), (a, d, T0), (a, d, F1), (a, c, F1)], (1, 0, 0))): ruta(P, [(p[0] + p[1], p[2]) for p in P], LI, N)


def muren():
    """Murstocken: inklädd i köket, vitputsad i rummen."""
    x0, x1, z0, z1 = MUR
    for y0, y1 in ((F0, T0), (F1, T1)):
        for a, b in (((z0, .41), (.51, z1)) if y0 < 1 else ((z0, z1),)):
            P = [(x1, a, y0), (x1, b, y0), (x1, b, y1), (x1, a, y1)]; ruta(P, [(p[1], p[2]) for p in P], "mhtakv", (1, 0, 0))
            for z, k in ((a, -1), (b, 1)):
                if z in (.41, .51): continue
                P = [(x0, z, y0), (x1, z, y0), (x1, z, y1), (x0, z, y1)]; ruta(P, [(p[0], p[2]) for p in P], "mhtakv", (0, k, 0))
        kol(x0, x1, z0, z1, y0, y1, "concrete")


def insidan():
    for n in RUM: rum(n)
    smygar(); trappan(); muren()


def _brand():
    """Brandstationens inredningsmodul har gardinerna; dess ute får inte skymma vår."""
    import importlib.util, sys
    from pathlib import Path
    H_ = Path(__file__).resolve().parents[1]; u = sys.modules.pop("ute", None); sys.path.insert(0, str(H_ / "brand")); s = importlib.util.spec_from_file_location("brandinne", H_ / "brand/inne.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.path.pop(0); sys.modules.pop("ute", None)
    if u: sys.modules["ute"] = u
    return m


def gardin(b, h, tyg):
    """Gardinpar med kappa till ett fönster b x h: mitten i x = 0, underkanten i z = 0, väggen i y = 0."""
    _brand().gardin(-b / 2, b / 2, 0, h, tyg, .10, "sgraf" if tyg in ("t_ros", "t_rutig") else "grafik")


def plafond():
    """Rund takplafond med opalglas, taket i z = 0."""
    svarv([(.155, 0), (.160, -.006), (.160, -.022), (.150, -.028)], "stal", 28, tat=False); svarv([(.146, -.020), (.150, -.045), (.128, -.078), (.080, -.098), (.0, -.104)], "lyse", 28, 60)


def handdukar():
    """Krokbräda i trä med tre handdukar: kroken i z = 0, väggen i y = 0."""
    B = _brand(); lada(-.36, .36, 0, .018, -.04, .045, "mhsteg", .005)
    for x, h, w, t in ((-.25, .62, .30, "t_rand"), (0, .54, .27, "t_handduk"), (.25, .66, .30, "t_filt")):
        ror([(x, .016, .012), (x, .050, .006), (x, .058, .028)], .005, "stal", 8, .008); B.handduk(x, .030, .010, w, h, t)


INNE = {"Plafond": (plafond,), "Handdukar": (handdukar,)} | {f"Gardin_{n}": (gardin, FB, FH, "t_" + n.lower()) for n in ("Ros", "Rutig", "Blad", "Rand")}
