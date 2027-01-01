"""Enplansvillans insida: rum, dörrfoder, öppen spis. Samma mått som plan.py."""
import math
from form import *  # noqa: F401,F403
import form
from plan import *  # noqa: F401,F403
import plan as P_
SKALA = {"golv_furu": .55, "golv_schack": .60, "ptapet": 2., "kakel": .88}
LI, ST, TE = "mhlist", "mhsteg", "enmur"
YTA = {"o": IX, "v": -IX, "n": IZ, "s": -IZ}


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


def hal_i(ax, c, a, b, y0):
    """Hålen i en rumsvägg: (a, b, underkant, överkant, sort). ax 'x': väggen ligger på x = c och löper längs z."""
    L = []
    for r, m, y, s in UT:
        w, h = MATT[s]; yta = RZ - T if s == "d" else YTA[r]
        if ("x" if r in "ov" else "z") == ax and abs(yta - c) < .01 and a < m < b: L.append((m - w / 2, m + w / 2, y, y + h, s))
    for rx, k, m, w, h, s in IN:
        if rx == ax and abs(k - c) < .08 and a < m < b: L.append((m - w / 2, m + w / 2, y0, y0 + h, "i"))
    if ax == "x" and abs(c - 1.35) < .01: L.append((-.55, .55, y0, T0, "fri"))                                                    # hallen går ihop med korridoren
    return L


def rum(n):
    x0, x1, z0, z1, y0, y1, mat, go = RUM[n]; HY = "plaster" if "plaster" in GM else "wood"
    for z, m, nz in ((y0, go, 1), (y1, "mhtakv", -1)): P = [(x0, z0, z), (x1, z0, z), (x1, z1, z), (x0, z1, z)]; s = SKALA.get(m, 1.); ruta(P, [(p[0] / s, p[1] / s) for p in P], m, (0, 0, nz))
    kol(x0 - .13, x1 + .13, z0 - .13, z1 + .13, y0 - .1, y0, "wood"); kol(x0 - .05, x1 + .05, z0 - .05, z1 + .05, y1, y1 + .03, HY); t = SKALA.get(mat, .60)
    for ax, c, s, a, b in (("x", x0, 1, z0, z1), ("x", x1, -1, z0, z1), ("z", z0, 1, x0, x1), ("z", z1, -1, x0, x1)):
        H_ = hal_i(ax, c, a, b, y0); nr = (s, 0, 0) if ax == "x" else (0, s, 0); pt = (lambda u, v, d=0.: (c + s * d, u, v)) if ax == "x" else (lambda u, v, d=0.: (u, c + s * d, v)); k = s * (1 if ax == "z" else -1)
        for p, q, v0, v1 in falt(a, b, y0, y1, H_):
            P = [pt(p, v0), pt(q, v0), pt(q, v1), pt(p, v1)]; U = [(p * k / t, v0 / t), (q * k / t, v0 / t), (q * k / t, v1 / t), (p * k / t, v1 / t)]; ruta(P, U, mat, nr)
            if min(abs(c - g) for g in (IX, -IX, IZ, -IZ)) > .01: kolp(P, tuple(-v * .06 for v in nr), HY)
        if form.LOD > 1: continue
        lad = lambda u0, u1, d0, d1, v0, v1, f=.004: lada(*sorted((c + s * d0, c + s * d1)), u0, u1, v0, v1, LI, f, adr=1) if ax == "x" else lada(u0, u1, *sorted((c + s * d0, c + s * d1)), v0, v1, LI, f, adr=0)
        D = [h for h in H_ if h[2] < y0 + .02]; w = .070; xs = [a]; vat = mat == "kakel"
        for h in sorted(D): v = 0 if h[4] == "fri" else w; xs += [h[0] - v, h[1] + v]
        xs += [b]; e = .0165 * (ax == "z"); xs[0] += e; xs[-1] -= e
        for p, q in zip(xs[::2], xs[1::2]):
            if q - p > .03: lad(p, q, 0, .016, y0, y0 + (.07 if not vat else .05))
        for h in H_:
            if h[4] == "fri": continue
            if h in D: lad(h[0] - w, h[0] + .002, 0, .018, y0, h[3]), lad(h[1] - .002, h[1] + w, 0, .018, y0, h[3]), lad(h[0] - w, h[1] + w, 0, .020, h[3] - .002, h[3] + w)
            else: lad(h[0] - w, h[0] + .012, 0, .018, h[2] - .02, h[3]), lad(h[1] - .012, h[1] + w, 0, .018, h[2] - .02, h[3]), lad(h[0] - w, h[1] + w, 0, .020, h[3] - .012, h[3] + w), lad(h[0] - w - .02, h[1] + w + .02, 0, .085, h[2] - .032, h[2] + .001, .006), lad(h[0] - w, h[1] + w, 0, .015, h[2] - .085, h[2] - .030)
        if not vat:
            e = .024 * (ax == "z"); F = next((h for h in H_ if h[4] == "fri"), None)
            for p, q in (((a, F[0]), (F[1], b)) if F else ((a, b),)):
                if q - p > .05: lad(p + e, q - e, 0, .022, y1 - .035, y1 + .001, .006)


def smygar():
    """Innerdörrarnas och passagernas smygar genom den tunna väggen och tröskeln."""
    for ax, c, m, w, h, s in IN:
        a, b = m - w / 2, m + w / 2; d = P2 / 2 + .001; y = F0; pt = (lambda u, v, e: (c + e, u, v)) if ax == "x" else (lambda u, v, e: (u, c + e, v)); nr = (lambda k: (0, k, 0)) if ax == "x" else (lambda k: (k, 0, 0))
        for u, k in ((a, 1), (b, -1)): ruta([pt(u, y, -d), pt(u, y, d), pt(u, y + h, d), pt(u, y + h, -d)], [(0, y), (.12, y), (.12, y + h), (0, y + h)], LI, nr(k))
        ruta([pt(a, y + h, -d), pt(b, y + h, -d), pt(b, y + h, d), pt(a, y + h, d)], [(a, 0), (b, 0), (b, .12), (a, .12)], LI, (0, 0, -1)); q = sorted((pt(a, 0, -d)[:2], pt(b, 0, d)[:2])); X, Y = sorted((q[0][0], q[1][0])), sorted((q[0][1], q[1][1])); lada(*X, *Y, y - .02, y + .010, ST, .004)


def spisen():
    """Öppen spis i tegel med eldstad, hylla av trä och järnkupa ovanför."""
    x0, x1, z0, z1 = SPIS; uv = lambda V: ((V[0] + V[1]) / 1.2, V[2] / 1.2); c, b, h0, h1 = (z0 + z1) / 2, .42, F0 + .34, F0 + 1.02
    lada(x0, x1, z0, z1, F0 - .01, h0, TE, .006, uv=uv); lada(x0 - .36, x0 + .02, z0, z1, F0 - .01, F0 + .28, TE, .006, uv=uv); lada(x0 - .385, x0 + .30, z0 - .02, z1 + .02, F0 + .275, h0 + .005, "mhsock", .008)
    for a, d in ((z0, c - b), (c + b, z1)): lada(x0, x1, a, d, h0 - .01, h1 + .01, TE, .006, uv=uv)
    lada(x0, x1, z0, z1, h1, T0 + .005, TE, .006, uv=uv); lada(x0 - .006, x0 + .16, c - b - .10, c + b + .10, h1 - .02, h1 + .05, "mhplat", .004); lada(x0 - .17, x0 + .02, z0 - .03, z1 + .03, h1 + .28, h1 + .345, ST, .008, adr=1)
    S_ = "gummi"; Y = (c - b, c + b); xi = x0 + .52                                                                              # sotig eldstad: rygg, sidor, tak
    for P, N in (([(xi, Y[0], h0), (xi, Y[1], h0), (xi, Y[1], h1), (xi, Y[0], h1)], (-1, 0, 0)), ([(x0, Y[0] + .001, h0), (xi, Y[0] + .001, h0), (xi, Y[0] + .001, h1), (x0, Y[0] + .001, h1)], (0, 1, 0)), ([(x0, Y[1] - .001, h0), (xi, Y[1] - .001, h0), (xi, Y[1] - .001, h1), (x0, Y[1] - .001, h1)], (0, -1, 0)), ([(x0, Y[0], h1 - .001), (xi, Y[0], h1 - .001), (xi, Y[1], h1 - .001), (x0, Y[1], h1 - .001)], (0, 0, -1))): ruta(P, [(p[0] + p[1], p[2]) for p in P], S_, N)
    kol(x0, x1, z0, z1, F0, T0, "concrete"); kol(x0 - .36, x0, z0, z1, F0, h0, "concrete")
    if form.LOD < 2:
        for i, (y, r) in enumerate(((-.16, 4), (.0, -6), (.15, 8))):                                                              # järnrist och vedträn
            with at(x0 + .26, c + y * .4, h0 + .07 + .085 * (i == 1), rz=90 + r): cyl_ = ror([(-.20, 0, 0), (.20, 0, .01)], .048, "nvirke" if "nvirke" in form.modell.__dict__.get("MATS", {}) else "mhtra", 10)
        for y in (-.16, .16): ror([(x0 + .05, c + y, h0 + .015), (x0 + .46, c + y, h0 + .015)], .009, "mhplat", 6)


def insidan():
    for n in RUM: rum(n)
    smygar(); spisen()


INNE = {}
