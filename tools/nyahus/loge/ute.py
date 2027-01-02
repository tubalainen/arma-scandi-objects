"""Logens utsida ovanpå spelets hus: faluröd lockpanel på alla fyra väggarna över den putsade nederdelen, vita knutar, vindskivor och foder, tak över den kala gaveln. x = husets x, y = husets z, z = höjd."""
import importlib.util
from pathlib import Path as _P
from form import *  # noqa: F401,F403
import form
_s = importlib.util.spec_from_file_location("verk_ute", _P(__file__).resolve().parents[1] / "verkstad/ute.py"); vk = importlib.util.module_from_spec(_s); _s.loader.exec_module(vk)
vid, lok, foder, bradkant, vagglampa, VAGG = vk.vid, vk.lok, vk.foder, vk.bradkant, vk.vagglampa, vk.VAGG
Z, XO, XV, BOT, BAND, TOPP = 8.545, 11.765, -12.315, 2.98, 7.40, 7.50                                   # väggplan: långsidor, östra och västra gaveln (stuprören börjar på 8,584)
PORT, GRIND = (-11.50, -7.10, 0, 4.10), (-2.34, 2.25, 0, 4.07)                                             # spelets portöppningar
gav_o, gav_v = (lambda y: 10.985 - .3985 * abs(y)), (lambda y: 11.095 - .406 * abs(y))                     # takets undersida i gavlarna


def panel(r, plan, a, b, z0, topp, hal=(), steg=.235, uvz=BOT):
    """Lockpanel med riktiga läkter; topp = höjdfunktion längs väggen. Baksidan är också ritad: spelets brädvägg innanför har springor."""
    lo, hi = lok(r, a, b); s = VAGG[r][1]; zt = lambda x: topp(s * x); H_ = [(*lok(r, h[0], h[1]), h[2], h[3]) for h in hal]; hv = lambda z: .11 + (z - uvz) / 5.5; fas = (abs(plan) * .37 + uvz * .21) % 1
    S = sorted({lo, hi, *([0] if lo < 0 < hi else []), *(min(max(v, lo), hi) for h in H_ for v in h[:2])}); n = max(1, round((hi - lo) / steg)); st = (hi - lo) / n
    def fria(x, d=0):
        t = [(z0, zt(x))]
        for h in H_:
            if h[0] - d < x < h[1] + d: t = [w for u, v in t for w in ((u, min(v, h[2])), (max(u, h[3]), v)) if w[1] > w[0] + .02]
        return t
    with vid(r, plan):
        for p, q in zip(S, S[1:]):
            for u, v in fria((p + q) / 2):
                w = (zt(p), zt(q)) if v == zt((p + q) / 2) else (v, v); P = [(p, 0, u), (q, 0, u), (q, 0, w[1]), (p, 0, w[0])]; nar = form.LOD == 0              # läkterna är målade från LOD1: smalare än en bildpunkt ger de ränder på håll
                ruta(P, [((c[0] / 1.2 + fas) if nar else (c[0] - lo) / (6 * st), hv(c[2])) for c in P], "vpan" if nar else "vpanf", (0, 1, 0))
                ruta([(c[0], -.02, c[2]) for c in P], [(c[0] / 1.2 + fas, hv(c[2])) for c in P], "lbrun", (0, -1, 0))
        m = max(2, round((hi - lo) / 1.4))
        for i in range(m):                                                                                 # kollision: kulhålen ska hamna i panelen
            p, q = lo + i * (hi - lo) / m, lo + (i + 1) * (hi - lo) / m
            for c0, c1 in zip(T_ := sorted({p, q, *(v for h in H_ for v in h[:2] if p < v < q)}), T_[1:]):
                for u, v in fria((c0 + c1) / 2): kol(c0, c1, -.03, .0, u, min(v, zt(c0), zt(c1)) if v > BAND else v, "wood")
        if form.LOD: return
        for i in range(n):
            x, b_ = lo + (i + .5) * st, .026 + .003 * sin(i * 2.3)
            for u, v in fria(x, b_ + .005):
                v = min(v, zt(x - b_), zt(x + b_)); o = i * .37 + fas
                if v - u < .05: continue
                if form.LOD == 0: lada(x - b_, x + b_, -.004, .021, u, v, "vpan", .003, adr=2, uv=lambda V, o=o: (V[0] / 1.2 + V[1] / 1.2 + o, hv(V[2])))
                else: [ruta(P, [(c[0] / 1.2 + o, hv(c[2])) for c in P], "vpan", N) for P, N in (([(x - b_, .021, u), (x + b_, .021, u), (x + b_, .021, v), (x - b_, .021, v)], (0, 1, 0)), ([(x - b_, 0, u), (x - b_, .021, u), (x - b_, .021, v), (x - b_, 0, v)], (-1, 0, 0)), ([(x + b_, 0, u), (x + b_, .021, u), (x + b_, .021, v), (x + b_, 0, v)], (1, 0, 0)))]


def hornbrada(x, y, sx, sy, z0, z1, b=.15):
    a = sorted((x - sx * b, x + sx * .034)); c = sorted((y - sy * .012, y + sy * .034)); lada(*a, *c, z0, z1, "lvit", .003, adr=2); a = sorted((x - sx * .011, x + sx * .0335)); c = sorted((y - sy * b, y - sy * .013)); lada(*a, *c, z0, z1 - .002, "lvit", .003, adr=2)


def ventil(x, z, w=.38, h=.26):
    """Ventil med jalusi, tjockare än läkterna den sitter över."""
    lada(x - w / 2, x + w / 2, -.014, .030, z - h / 2, z + h / 2, "lvit", .004)
    if form.LOD < 2: [lada(x - w / 2 + .03, x + w / 2 - .03, .026, .044, z - h / 2 + .03 + i * .034, z - h / 2 + .050 + i * .034, "lstolpe", .002) for i in range(6)]


def list_(r, plan, a, b, z, hal=(), ut=.045, h=.075, inat=.07, mat="lrod"):
    """Droppbräda nertill på panelen, lutad framkant."""
    lo, hi = lok(r, a, b); S = [lo, *sorted(v for q in hal for v in lok(r, *q[:2])), hi]
    with vid(r, plan):
        for i in range(0, len(S), 2): profil([(-inat, z - h), (ut - .012, z - h), (ut, z - h + .012), (ut, z - .018), (.0, z + .004), (-inat, z + .004)], S[i], S[i + 1], mat, .003)


def lucka(z0, z1, w=1.5):
    """Höskullens lucka: liggande bräder i rött, vit ram och snedsträva, gångjärn av smide."""
    h = w / 2; n = max(1, round((z1 - z0) / .19)); st = (z1 - z0) / n
    for i in range(n): lada(-h, h, -.012, .040, z0 + i * st + .003, z0 + (i + 1) * st - .003, "lrod", .004, adr=0)
    for a, b, c, d in ((-h - .11, -h, z0 - .11, z1 + .11), (h, h + .11, z0 - .11, z1 + .11)): lada(a, b, -.013, .052, c, d, "lvit", .004, adr=2)
    for c, d in ((z0 - .11, z0), (z1, z1 + .11)): lada(-h, h, -.0115, .050, c, d, "lvit", .004, adr=0)
    L, v = math.hypot(w, z1 - z0), math.degrees(math.atan2(z1 - z0, w)); b = .05; k = b / sin(math.radians(v)); g = b / cos(math.radians(v))
    P = [(-h, z0), (-h + k, z0), (h, z1 - g), (h, z1), (h - k, z1), (-h, z0 + g)]                           # snedsträvan kapad mot ramen
    with at(0, 0, 0, rx=90): platta([(x, z) for x, z in P], -.056, -.036, "lvit", .003, adr=0)
    for z in (z0 + .28, z1 - .28):
        lada(h - .62, h + .06, .052, .060, z - .022, z + .022, "platsvart", .002, adr=0); cyl(h + .055, .066, z - .035, z + .035, .011, "platsvart", 10)
    ror([(-h + .10, .040, (z0 + z1) / 2 - .09), (-h + .10, .085, (z0 + z1) / 2 - .07), (-h + .10, .085, (z0 + z1) / 2 + .07), (-h + .10, .040, (z0 + z1) / 2 + .09)], .009, "platsvart", 8, .02)


def tak(x0, x1, zf, e=.030, d=.028):
    """Plåttaket dras ut över den kala gaveln: ovansida, undersida av bräder och nockplåt."""
    for s in (-1, 1):
        q = [(x0, 0), (x1, 0), (x1, s * 8.95), (x0, s * 8.95)]; L = lambda p: abs(p[1]) * 1.08
        ruta([(*p, zf(*p) + d) for p in q], [(p[0], L(p)) for p in q], "lplat", (0, s * .4, 1)); ruta([(*p, zf(*p) + d - e) for p in q], [(p[0] / 1.2, L(p) / 2.4) for p in q], "lrod", (0, -s * .4, -1))
        a, b = (x0, s * 8.95), (x1, s * 8.95); ruta([(*a, zf(*a) + d - e), (*b, zf(*b) + d - e), (*b, zf(*b) + d), (*a, zf(*a) + d)], [(0, 0), (.6, 0), (.6, .03), (0, .03)], "lplat", (0, s, 0))
        if form.LOD < 2:
            n = [(0, .0), (s * .17, .0)]; ruta([(x0, 0, zf(0, 0) + d + .035), (x1, 0, zf(0, 0) + d + .035), (x1, s * .17, zf(0, .17) + d + .022), (x0, s * .17, zf(0, .17) + d + .022)], [(0, 0), (.6, 0), (.6, .18), (0, .18)], "lplat", (0, s * .4, 1))


def sockel(r, plan, a, b, hal=(), d=0.):
    lo, hi = lok(r, a, b); S = [lo, *sorted(v for h in hal for v in lok(r, *h)), hi]
    with vid(r, plan):
        for i in range(0, len(S), 2): lada(S[i], S[i + 1], -.04, .055, -.6 - d, .30 - d - .002 * (i % 3), "lsock", .010, adr=0)


def vindskivor(x, N, zf, zmax=8.97):
    for s in (-1, 1):
        bradkant((x, 0), (x, s * zmax), zf, N, h=.25, mat="lvit", d=.045, t=.026)
        p, q = (x + N[0] * .034, 0), (x + N[0] * .034, s * (zmax + .01)); A = [(x - N[0] * .12, 0), p, q, (x - N[0] * .12, s * (zmax + .01))]                                       # täckbräda ovanpå
        for dz, n in ((.066, (0, s * .4, 1)), (.046, (0, -s * .4, -1))): ruta([(*v, zf(*v) + dz) for v in A], [(v[1] / 1.2, v[0]) for v in A], "lvit", n)
        for u, v, n in ((p, q, (N[0], 0, 0)), (A[3], q, (0, s, 0))): ruta([(*u, zf(*u) + .046), (*v, zf(*v) + .046), (*v, zf(*v) + .066), (*u, zf(*u) + .066)], [(0, 0), (1, 0), (1, .02), (0, .02)], "lvit", n)


def loge():
    lang = lambda x: TOPP
    hal = lambda p: [(*p[:3], p[3] + .03)]
    panel("s", -Z, XV, XO, BOT, lang, hal(PORT)); panel("n", Z, XV, XO, BOT, lang, hal(GRIND))
    for r, pl, g in (("o", XO, gav_o), ("v", XV, gav_v)):
        kn = (g(0) - BAND) / (g(0) - g(1)); kn = min(Z, kn)
        panel(r, pl, -Z, Z, BOT, lambda y, g=g: min(BAND - .03, g(y))); panel(r, pl, -Z, Z, BAND, g, uvz=BAND - .9); list_(r, pl, -Z, Z, BAND + .03, h=.08, inat=.02, ut=.05); list_(r, pl, -Z - .03, Z + .03, BOT + .006, h=.088)
        with vid(r, pl): lucka(7.86, 9.46); [ventil(x, 8.02) for x in (-3.6, 3.6)]
    vidg = lambda q: [(q[0] - .149, q[1] + .149)]; list_("s", -Z, XV - .03, XO + .03, BOT, vidg(PORT)); list_("n", Z, XV - .03, XO + .03, BOT, vidg(GRIND))
    with vid("s", -Z): [lada(x, x + .232, .0, .034 + d, 4.30 - u, 5.56 + u, "vpan", .004, adr=2) for x, d, u in ((-5.64, 0, .02), (-5.404, .003, 0), (-5.168, .001, .035))]          # lagning där spelets lösa bräda annars sticker ut
    for x, sx in ((XO, 1), (XV, -1)):
        for sy in (-1, 1): hornbrada(x, sy * Z, sx, sy, BOT + .01, TOPP - .01, .153)
    tak(-12.68, -12.08, lambda x, y: 11.12 - .406 * abs(y)); vindskivor(-12.68, (-1, 0), lambda x, y: 11.12 - .406 * abs(y)); vindskivor(12.60, (1, 0), lambda x, y: 11.065 - .400 * abs(y))
    foder("s", -Z, *PORT, "lvit", .15, .034, .17, dorr=True); foder("n", Z, *GRIND, "lvit", .15, .034, .17, dorr=True)
    for r, pl, *q, d in (("s", -8.50, 8.38, 9.78, 0, 2.46, True), ("s", -8.50, 7.40, 8.08, 1.05, 2.46, False), ("n", 8.50, -5.45, -4.05, 0, 2.46, True)): foder(r, pl, *q, "lvit", .095, .030, .05, dorr=d)
    sockel("s", -8.50, -12.27, 11.72, [(PORT[0] - .03, PORT[1] + .03), (8.28, 9.88)]); sockel("n", 8.50, -12.27, 11.72, [(GRIND[0] - .03, GRIND[1] + .03), (-5.55, -3.95)]); sockel("o", 11.71, -8.52, 8.52, d=.005); sockel("v", -12.275, -8.52, 8.52, d=.005)
    with vid("s", -8.50): vagglampa(-10.25, 0, 2.55); vagglampa(6.55, 0, 2.62)
    with vid("n", 8.50): vagglampa(-3.55, 0, 2.55)


GOLV = .055                                                                                            # spelets golv har upphöjningar på 5 cm


def golv():
    """Betongplatta ovanpå spelets golv, som ligger i höjd med marken så att gräs och jord lyser igenom. Kanten är fasad och slutar i väggarna och innanför portarna."""
    x0, x1, y0, y1, k = -12.08, 11.55, -8.10, 8.10, .10; A = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; B = [(x0 - k, y0 - k), (x1 + k, y0 - k), (x1 + k, y1 + k), (x0 - k, y1 + k)]; kol(x0, x1, y0, y1, -.12, GOLV, "concrete")
    nx, ny = (8, 6) if form.LOD == 0 else (1, 1); X, Y = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)], [y0 + (y1 - y0) * i / ny for i in range(ny + 1)]
    for a, b in zip(X, X[1:]):
        for c, d in zip(Y, Y[1:]): ruta([(a, c, GOLV), (b, c, GOLV), (b, d, GOLV), (a, d, GOLV)], [(a, c), (b, c), (b, d), (a, d)], "lgolv", (0, 0, 1))
    for i, n in enumerate(((0, -1, 1), (1, 0, 1), (0, 1, 1), (-1, 0, 1))): j = (i + 1) % 4; P = [(*A[i], GOLV), (*A[j], GOLV), (*B[j], -.02), (*B[i], -.02)]; ruta(P, [p[:2] for p in P], "lgolv", n)


UTE = {"Fasad_A": (loge,), "Golv_A": (golv,)}
