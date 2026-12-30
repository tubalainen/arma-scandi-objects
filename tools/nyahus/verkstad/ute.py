"""Verkstädernas utsida ovanpå spelets hus: M = Lillberga Bil & Däck (Workshop_01_Main, puts med blått band), G = garaget till den, W = Storängens Mekaniska (Workshop_02, faluröd lockpanel). x = husets x, y = husets z, z = höjd."""
import math
from form import *  # noqa: F401,F403
import form
import importlib.util
from pathlib import Path as _P
_s = importlib.util.spec_from_file_location("bst_ute", _P(__file__).resolve().parents[1] / "brand/ute.py"); bst = importlib.util.module_from_spec(_s); _s.loader.exec_module(bst); vagglampa, S_, K_, G_ = bst.vagglampa, "platsvart", "farg:", "vgraf"
VAGG = {"n": (0, 1), "s": (180, -1), "o": (-90, -1), "v": (90, 1)}                                # väderstreck: vridning, tecken för läget längs väggen


def vid(r, plan): return at(0, plan, 0, rz=VAGG[r][0]) if r in "ns" else at(plan, 0, 0, rz=VAGG[r][0])
def lok(r, a, b): s = VAGG[r][1]; return tuple(sorted((s * a, s * b)))
def matt(n, w): a, b, c, d = form.R[n]; return w * (d - b) / (c - a)


def skylt(n, x, z, w, y=0., t=.012, ram="stal"):
    h = matt(n, w); lada(x - w / 2 - .008, x + w / 2 + .008, y, y + t, z - h / 2 - .008, z + h / 2 + .008, ram, .002); bild(n, x, y + t + .002, z, w, h, G_)
    if form.LOD == 0:
        for sx in (-1, 1): klump(x + sx * (w / 2 - .02), y + t + .002, z + h / 2 - .02, .006, .003, .006, "stal")


def slatt(r, plan, a, b, z0, z1, mat, hal=(), e=.012, skala=1.):
    """Slätt målat fält på en rak vägg med hål för fönster och dörrar (a, b, z0, z1 i husets mått)."""
    lo, hi = lok(r, a, b); H_ = [(*lok(r, h[0], h[1]), h[2], h[3]) for h in hal]; S = sorted({lo, hi, *(min(max(v, lo), hi) for h in H_ for v in h[:2])})
    with vid(r, plan):
        for p, q in zip(S, S[1:]):
            t = [(z0, z1)]
            for h in H_:
                if h[0] < (p + q) / 2 < h[1]: t = [w for u, v in t for w in ((u, min(v, h[2])), (max(u, h[3]), v)) if w[1] > w[0] + .004]
            for u, v in t: ruta([(p, e, u), (q, e, u), (q, e, v), (p, e, v)], [(p / skala, u / skala), (q / skala, u / skala), (q / skala, v / skala), (p / skala, v / skala)], mat, (0, 1, 0))


def foder(r, plan, a, b, z0, z1, mat="vslat", w=.10, ut=.026, inat=.10, bleck=True, dorr=False, topp=0.):
    """Omfattning runt ett fönster eller en dörr, med fönsterbleck som lutar utåt."""
    a, b = lok(r, a, b)
    with vid(r, plan):
        for x0, x1 in ((a - w, a + .004), (b - .004, b + w)): lada(x0, x1, -inat, ut, z0 if dorr else z0 - .02, z1, mat, .004, adr=2)
        lada(a - w - .012, b + w + .012, -inat, ut + .006, z1 - .004, z1 + w + topp, mat, .004, adr=0)
        if bleck and not dorr:
            with at(0, 0, z0 - .022, rx=-7): lada(a - w - .02, b + w + .02, -inat, ut + .055, 0, .016, S_, .002)


def fall(P, zf, langs, mat="vtak", d=.045, steg=.52, e=.02):
    """Falsat plåttak: månghörning (x, y), höjdfunktion, falsar längs 'x' eller 'y'."""
    z = lambda x, y: zf(x, y) + d; X = lambda p: (p[0], p[1], z(*p)); n = (-(zf(1, 0) - zf(0, 0)), -(zf(0, 1) - zf(0, 0)), 1); uv = lambda p: (p[0], p[1])
    for i in range(1, len(P) - 1): Q = [P[0], P[i], P[i + 1]]; ruta([X(p) for p in Q], [uv(p) for p in Q], mat, n); ruta([(p[0], p[1], z(*p) - e) for p in Q], [uv(p) for p in Q], mat, tuple(-v for v in n))
    if form.LOD > 1: return
    k = 0 if langs == "y" else 1; lo, hi = min(p[k] for p in P), max(p[k] for p in P); m = max(1, round((hi - lo) / steg))
    for i in range(m + 1):
        t = lo + .03 + i * (hi - lo - .06) / m; S = []
        for p, q in zip(P, P[1:] + P[:1]):
            if (p[k] - t) * (q[k] - t) < 0: u = (t - p[k]) / (q[k] - p[k]); S.append(p[1 - k] + (q[1 - k] - p[1 - k]) * u)
        if len(S) < 2 or max(S) - min(S) < .1: continue
        A = [(t, s) if k == 0 else (s, t) for s in (min(S), max(S))]; ror([(*A[0], z(*A[0]) + .010), (*A[1], z(*A[1]) + .010)], .013, mat, 4)


def bradkant(p, q, zf, N, h=.24, mat="vtak", d=.052, t=.022):
    """Vindskiva eller takfotsbräda från p till q, följer takets lutning. N = utåt."""
    A, B_ = [(*u, zf(*u) + d) for u in (p, q)]; L = math.dist(p, q); o = lambda P, k, dz: (P[0] + N[0] * k, P[1] + N[1] * k, P[2] + dz)
    for k, s in ((t, 1), (0, -1)): ruta([o(A, k, -h), o(B_, k, -h), o(B_, k, 0), o(A, k, 0)], [(0, 0), (L, 0), (L, h), (0, h)], mat, (s * N[0], s * N[1], 0))
    for dz, s in ((-h, -1), (0, 1)): ruta([o(A, 0, dz), o(B_, 0, dz), o(B_, t, dz), o(A, t, dz)], [(0, 0), (L, 0), (L, t), (0, t)], mat, (0, 0, s))
    for P, s in ((A, -1), (B_, 1)): ruta([o(P, 0, -h), o(P, t, -h), o(P, t, 0), o(P, 0, 0)], [(0, 0), (t, 0), (t, h), (0, h)], mat, (s * (q[0] - p[0]) / L, s * (q[1] - p[1]) / L, 0))


def sockel(r, plan, a, b, topp, hal=(), ut=.045, bot=-2.3):
    lo, hi = lok(r, a, b); S = [lo, *sorted(v for h in hal for v in lok(r, *h)), hi]
    with vid(r, plan):
        for i in range(0, len(S), 2): lada(S[i], S[i + 1], -.05, ut, bot, topp - .002 * (i % 3), "vsock", .012, adr=0); kol(S[i], S[i + 1], -.05, ut, bot, topp, "concrete")


def ventil(x, z, w=.24, h=.17):
    lada(x - w / 2, x + w / 2, 0, .02, z - h / 2, z + h / 2, "vsock", .004)
    if form.LOD < 2: [lada(x - w / 2 + .02, x + w / 2 - .02, .016, .034, z - h / 2 + .03 + i * .032, z - h / 2 + .046 + i * .032, S_, .002) for i in range(4)]


def brevlada(x, z, f="vbla"):
    lada(x - .19, x + .19, .01, .15, z - .15, z + .13, f, .012); lada(x - .20, x + .20, .0, .175, z + .12, z + .145, f, .008); lada(x - .14, x + .14, .149, .154, z + .055, z + .075, S_, 0)


def rulle(x, y, n, R_=.31, b=.19, fas=0.):
    """Däck staplade på marken utanför, lite snett."""
    for i in range(n):
        with at(x + .02 * sin(i * 2.4 + fas), y + .02 * cos(i * 1.7 + fas), i * b - .0, rz=i * 37 + fas * 20): dack(R_, b)


def dack(R_=.31, b=.19, falg=None):
    """Däck liggande på sidan, z = 0 undersidan; mönster i slitbanan."""
    r = R_ * .60; sp = [(R_, .05)]
    if form.LOD == 0:                                                                  # två spår runt om, som på riktiga personbilsdäck
        for z in (b * .39, b * .61): sp += [(R_, z - .006), (R_ - .008, z - .004), (R_ - .008, z + .004), (R_, z + .006)]
    prof = [(r, .02), (r + .02, .004), (R_ - .05, .0), (R_ - .012, .022), *sp, (R_, b - .05), (R_ - .012, b - .022), (R_ - .05, b), (r + .02, b - .004), (r, b - .02), (r + .03, b / 2), (r, .02)] if form.LOD < 2 else [(r, .01), (R_ - .05, .0), (R_, .05), (R_, b - .05), (R_ - .05, b), (r, b - .01), (r, .01)]
    svarv(prof, "gummi", (36, 30, 24, 10)[form.LOD], 35, tat=False)          # runda även på rummets avstånd: antalet sidor hålls uppe och profilen förenklas i stället
    if form.LOD == 0:
        for i in range(28):                                                            # smala lameller i skuldrorna, snett åt var sitt håll
            for z0, z1, d in ((.030, b * .39 - .010, .07), (b * .61 + .010, b - .030, -.07)):
                a = 2 * pi * (i + (.5 if d < 0 else 0)) / 28; R1 = lambda z: R_ + .0012 - (.012 * max(0, (.05 - min(z, b - z)) / .028) ** 1.0 if min(z, b - z) < .05 else 0)
                P = [(R1(z) * cos(v), R1(z) * sin(v), z) for v, z in ((a, z0), (a + .013, z0), (a + .013 + d, z1), (a + d, z1))]; ruta(P, [(0, 0), (.1, 0), (.1, .1), (0, .1)], S_, (cos(a), sin(a), 0))
    if falg:
        svarv([(.0, b * .72), (.045, b * .72), (.055, b * .66), (r * .62, b * .60), (r * .80, b * .78), (r - .002, b * .80), (r + .004, b - .016), (r - .012, b - .012), (r - .022, b * .5), (r - .012, .02), (r + .004, .016)], falg, form.nn(22, 10), 35, tat=False)
        if form.LOD == 0:
            for i in range(5): a = 2 * pi * i / 5; cyl(.042 * cos(a) * 1.35, .042 * sin(a) * 1.35, b * .66, b * .72, .009, "stal", 6)
            for i in range(8): a = 2 * pi * (i + .5) / 8; klump(r * .70 * cos(a), r * .70 * sin(a), b * .70, .016, .016, .005, S_, n=1)


M1, M2, GT = (lambda x, y: .159 * y + 3.49), (lambda x, y: -.160 * x + 3.12), (lambda x, y: .165 * y + 3.655)
FM = {"n": [(-3.71, -2.0, 1.22, 2.64), (1.73, 3.15, .1, 2.64)], "s": [(-.09, 1.61, 1.22, 2.65), (2.17, 4.92, .1, 2.64)], "v": [(-2.24, -.82, .1, 2.64), (.06, .77, 1.94, 2.67)]}


def verkstan():
    dal = lambda x: (3.12 - .160 * x - 3.49) / .159
    fall([(-.60, dal(-.60)), (-.60, -1.72), (6.05, -1.72), (6.05, 3.95), (-6.25, 3.95), (-6.25, dal(-6.25))], M1, "y"); fall([(-6.25, -3.75), (-.60, -3.75), (-.60, dal(-.60)), (-6.25, dal(-6.25))], M2, "x", d=.047)
    for p, q, f, N in (((-6.25, 3.95), (6.05, 3.95), M1, (0, 1)), ((6.05, -1.72), (6.05, 3.97), M1, (1, 0)), ((-6.25, -3.75), (-6.25, 3.97), M2, (-1, 0)), ((-6.27, -3.75), (-.60, -3.75), M2, (0, -1))): bradkant(p, q, f, N)
    for r, pl, a, b in (("n", 3.61, -5.91, 5.94), ("o", 5.935, -1.64, 3.61), ("s", -1.635, -.66, 5.94), ("v", -5.905, -3.64, 3.61), ("s", -3.635, -5.91, -.66), ("o", -.655, -3.64, -1.63)):
        h = FM.get(r, ()) if pl != -3.635 and pl != -.655 else (); slatt(r, pl, a, b, .18, 1.10, "vband", h); slatt(r, pl, a, b, 1.10, 1.14, "vslat", h, e=.0125)
        sockel(r, pl + (.015 if r in "no" else -.015), a, b, .185, [q[:2] for q in h if q[2] < .5])
    for r, pl in (("n", 3.605), ("s", -1.632), ("v", -5.90)):
        for q in FM[r]: gate = q[1] - q[0] > 2.5; foder(r, pl, *(q[:2]), .19 if q[2] < 1 else q[2], q[3], dorr=q[2] < 1, w=.10, inat=.03 if gate or q[2] < 1 else .10, mat="vslat" if not gate else "vbla")
    with vid("s", -1.635):
        vagglampa(-1.87, 0, 2.62); skylt("s_oppet", -1.890, 1.72, .275, .012)   # ryms mellan fönstrets och portens foder
    with vid("s", -3.635): skylt("s_lillb", 3.30, 2.28, 2.9, .012, t=.022); ventil(5.45, .62)
    with vid("n", 3.61):
        skylt("s_kontor", 2.44, 2.93, .62, .028); vagglampa(3.62, 0, 2.55); skylt("s_lillb", -.15, 2.35, 2.9, .012, t=.022); brevlada(3.62, 1.32); ventil(5.2, .62); ventil(-5.2, .62); [lada(x - .02, x + .02, 0, .013, 2.10, 2.60, "stal", 0) for x in (-1.2, .9)]
    with vid("v", -5.905): skylt("s_rok", 1.55, 1.75, .30, .012); vagglampa(-1.53, 0, 2.95); ventil(2.9, .62)
    with vid("o", 5.935): ventil(-3.0, 2.95); ventil(1.0, .62); skylt("p_vinter", -1.35, 1.95, .62, .013)
    rulle(5.45, -2.12, 4)


def garage():
    fall([(-3.99, -2.95), (4.44, -2.95), (4.44, 2.95), (-3.99, 2.95)], GT, "y")
    for p, q, N in (((-3.99, 2.95), (4.44, 2.95), (0, 1)), ((4.44, -2.95), (4.44, 2.97), (1, 0)), ((-3.99, -2.95), (-3.99, 2.97), (-1, 0))): bradkant(p, q, GT, N)
    H_ = {"n": [(-3.40, -1.98, .1, 2.64)], "s": [(-1.46, .25, 1.22, 2.64)], "o": [(-1.84, 1.61, .1, 2.96)], "v": []}
    for r, pl, a, b in (("n", 2.63, -3.93, 3.92), ("s", -2.62, -3.93, 3.92), ("o", 3.915, -2.62, 2.63), ("v", -3.925, -2.62, 2.63)):
        slatt(r, pl, a, b, .18, 1.10, "vband", H_[r]); slatt(r, pl, a, b, 1.10, 1.14, "vslat", H_[r], e=.0125); sockel(r, pl + (.015 if r in "no" else -.015), a, b, .185, [q[:2] for q in H_[r] if q[2] < .5])
        for q in H_[r]: foder(r, pl - (.004 if r in "no" else -.004), *(q[:2]), .19 if q[2] < 1 else q[2], q[3], dorr=q[2] < 1, inat=.03 if q[2] < 1 else .10, mat="vslat" if r != "o" else "vbla", w=.10 if r != "o" else .09)
    with vid("o", 3.915): skylt("s_hotell", .115, 3.27, 1.15, .012, t=.02); vagglampa(-2.12, 0, 2.55)
    with vid("n", 2.63): vagglampa(-1.55, 0, 2.55); ventil(1.4, 2.9); ventil(2.8, .62)
    with vid("s", -2.62): ventil(-2.4, .62); ventil(2.6, .62)
    with vid("v", -3.925): ventil(0, 3.0)


# ---- Storängens Mekaniska: lockpanel
hojd = lambda z: .02 + .94 * max(0, min(1, (z - .45) / 4.4))
BX, NY, SY, AX, AY = 4.115, 6.095, -6.075, 3.065, -8.835                                              # panelens plan
FW = {"v": [(3.28, 4.99, 2.23, 2.95), (-.22, 1.48, 1.53, 2.95), (-3.82, -2.11, 1.53, 2.95)], "o": [(-3.63, -1.67, 1.52, 3.0), (1.38, 3.34, 1.53, 3.0)], "n": [(-.70, .71, .4, 2.95)], "va": [(-8.04, -6.70, .4, 2.96)]}


def panel(r, plan, a, b, z0, topp, hal=(), steg=.21):
    """Lockpanel med riktiga lockläkter. topp = höjdfunktion längs väggen i husets mått."""
    lo, hi = lok(r, a, b); s = VAGG[r][1]; zt = lambda x: topp(s * x); H_ = [(*lok(r, h[0], h[1]), h[2], h[3]) for h in hal]; bryt = [lok(r, 0, 0)[0]] if lo < 0 < hi and zt(0) > zt(lo) + .1 else []
    S = sorted({lo, hi, *bryt, *(min(max(v, lo), hi) for h in H_ for v in h[:2])}); fas = (abs(plan) * .37) % 1; n = max(1, round((hi - lo) / steg)); st = (hi - lo) / n
    def fria(x, d=0):
        t = [(z0, zt(x))]
        for h in H_:
            if h[0] - d < x < h[1] + d: t = [w for u, v in t for w in ((u, min(v, h[2])), (max(u, h[3] + .4 * d), v)) if w[1] > w[0] + .02]
        return t
    with vid(r, plan):
        for p, q in zip(S, S[1:]):
            for u, v in fria((p + q) / 2):
                w = [zt(p), zt(q)] if v > min(zt(p), zt(q)) - .3 and v == zt((p + q) / 2) else [v, v]; P = [(p, 0, u), (q, 0, u), (q, 0, w[1]), (p, 0, w[0])]
                ruta(P, [((x[0] / 1.2 + fas, hojd(x[2])) if form.LOD < 2 else ((x[0] - lo) / 1.26, hojd(x[2]))) for x in P], "vpan" if form.LOD < 2 else "vpanf", (0, 1, 0))
        if form.LOD < 2:
            for i in range(n):
                x = lo + (i + .5) * st
                for u, v in fria(x, .03):
                    if v - u < .05: continue
                    o = i * .37 + fas; v = min(v, zt(x - .03), zt(x + .03)); b_ = .024
                    if form.LOD == 0: lada(x - b_, x + b_, -.004, .021, u, v, "vpan", .003, adr=2, uv=lambda V, o=o: (V[0] / 1.2 + V[1] / 1.2 + o, hojd(V[2])))
                    else: [ruta(P, [(c[0] / 1.2 + o, hojd(c[2])) for c in P], "vpan", N) for P, N in (([(x - b_, .021, u), (x + b_, .021, u), (x + b_, .021, v), (x - b_, .021, v)], (0, 1, 0)), ([(x - b_, 0, u), (x - b_, .021, u), (x - b_, .021, v), (x - b_, 0, v)], (-1, 0, 0)), ([(x + b_, 0, u), (x + b_, .021, u), (x + b_, .021, v), (x + b_, 0, v)], (1, 0, 0)))]


def hornbrada(x, y, sx, sy, z0, z1, b=.115):
    a = sorted((x - sx * b, x + sx * .034)); c = sorted((y + sy * -.01, y + sy * .034)); lada(*a, *c, z0, z1, "bvit", .003, adr=2); a = sorted((x - sx * .01, x + sx * .0335)); c = sorted((y - sy * b, y - sy * .011)); lada(*a, *c, z0, z1 - .002, "bvit", .003, adr=2)


def mekaniska():
    gav, sid, bak = (lambda x: 4.735 - .2405 * abs(x)), (lambda y: 3.715), (lambda y: .2414 * y + 5.279 - .10)
    panel("o", BX, SY, NY, .47, sid, FW["o"]); panel("v", -BX, SY, NY, .47, sid, FW["v"]); panel("n", NY, -BX, BX, .47, gav, FW["n"])
    panel("s", SY, -BX, -AX - .02, .47, gav); panel("s", SY, AX + .02, BX, .47, gav); panel("s", SY, -AX - .02, AX + .02, 3.80, gav); panel("s", AY, -AX, AX, .47, lambda x: 3.04); panel("o", AX, AY, SY, .47, bak); panel("v", -AX, AY, SY, .47, bak, FW["va"])
    for x, y, sx, sy, t in ((BX, NY, 1, 1, 3.66), (-BX, NY, -1, 1, 3.66), (BX, SY, 1, -1, 3.66), (-BX, SY, -1, -1, 3.66), (AX, AY, 1, -1, 2.99), (-AX, AY, -1, -1, 2.99)): hornbrada(x, y, sx, sy, .455, t)
    for r, pl, L in (("o", BX, FW["o"]), ("v", -BX, FW["v"]), ("n", NY, FW["n"]), ("v", -AX, FW["va"])):
        for q in L: foder(r, pl, q[0], q[1], .50 if q[2] < 1 else q[2], q[3], "bvit", .105, .032, .12, dorr=q[2] < 1, topp=.015)
    for r, pl, a, b, h in (("o", BX, SY, NY, ()), ("v", -BX, SY, NY, ()), ("n", NY, -BX, BX, FW["n"]), ("s", SY, -BX, -AX, ()), ("s", SY, AX, BX, ()), ("s", AY, -AX, AX, ()), ("o", AX, AY, SY, ()), ("v", -AX, AY, SY, FW["va"])): sockel(r, pl - (.035 if r in "no" else -.035), a, b, .465, [q[:2] for q in h], ut=.05, bot=-2.95)
    with vid("n", NY): skylt("s_storang", 0, 3.52, 2.9, .022, t=.022, ram="bvit"); vagglampa(-1.15, .02, 2.62); skylt("s_glasogon", 1.18, 1.95, .27, .022); brevlada(1.25, 1.35, "vgron")
    with vid("v", -AX): vagglampa(-6.35, .02, 2.72); skylt("s_rok", -6.28, 1.9, .24, .022)
    with vid("o", BX):
        with at(-.22, .02, 1.55): elskap_()
    with vid("s", AY - .005): ventil(1.6, 2.35); ventil(-1.6, 2.35)


def elskap_():
    lada(-.21, .21, 0, .15, -.30, .30, "stal", .008); lada(-.185, .185, .146, .158, -.275, .275, "stal", .004); ror([(-.08, .06, -.29), (-.08, .06, -1.35)], .016, "stal", 10); ror([(.08, .06, .29), (.08, .06, 1.6), (.08, .02, 2.05)], .013, "stal", 8, .05)
    with at(.14, .158, 0, rx=-90): svarv([(.018, 0), (.018, .006), (0, .008)], S_, 16, 40)


UTE = {"Fasad_M": (verkstan,), "Fasad_G": (garage,), "Fasad_W": (mekaniska,)}
