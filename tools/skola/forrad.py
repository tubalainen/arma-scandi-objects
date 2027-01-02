r"""Det som ligger på spelets hyllor (Rack_01) i skolans förråd och materialrum: kartonger, pappersbuntar, pärmar, böcker, toalettpapper, städsaker, kritor och färg.

Används av mobler.py. En modell per hylla, i hyllans egna koordinater, så att sakerna hör ihop med just den hyllan. Bilderna kommer från forrad_tex.py.
Hyllorna fylls plan för plan från vänster (sett framifrån) och mellanrummen blir olika stora: inget kan hamna i något annat."""
import json, random, sys
from math import cos, pi, sin
from pathlib import Path
import form
from form import T, E, MN, Vector, at, kol, lada, ror, svarv
RUT = json.loads((Path(__file__).resolve().parent / "forrad.json").read_text()); BW, BH = 2048, 1024
HOJD = json.loads((Path(__file__).resolve().parent / "hyllplan.json").read_text())       # brädornas ovansidor, uppmätta i spelets modell (hyllplan.py)
FRAM, BAK = .600, .095                                                            # planen är fria mellan listerna
LANG, KORT = (-2.300, -.100), (-1.690, -.100)
RND = random.Random()                                                             # egen slump: byggsatsen drar olika många tal i olika detaljnivåer
slump = lambda a=0., b=1.: a + (b - a) * RND.random()                             # noqa: E731


def uv(r, u, v):
    x, y, w, h = RUT[r]; return (x + u * w) / BW, 1 - (y + (1 - v) * h) / BH


def raw(P, U, N):
    """En yta med egna normaler i hörnen, vänd åt det håll normalerna pekar."""
    P, N = [Vector(p) for p in P], [Vector(n) for n in N]; X = T[-1]; n = sum(N, Vector()).normalized()
    if (P[1] - P[0]).cross(P[2] - P[0]).dot(n) < 0: P, U, N = P[::-1], U[::-1], N[::-1]
    R = X.to_3x3().normalized(); form.MOD.fardiga.append(([E(X @ p) for p in P], list(U), E(R @ n), MN("skolforrad"), (form.LOD,), [E(R @ q.normalized()) for q in N]))


def klots(x0, x1, y0, y1, z0, z1, fram, ovriga, topp=None, f=.004, bukt=0., bak=None, varp=None, k=3, utan=(), vrid=False):
    """Låda med rundade kanter. Sidorna kan bukta lite, som på en kartong som stått länge. fram vänder sig mot +y.
    varp(p) flyttar punkter (nötta hörn), utan = sidor som inte ritas, t.ex. (2, 1) för ovansidan, vrid = ovansidans bild ett kvarts varv."""
    f = f if form.LOD == 0 else 0.; lo, hi = (x0, y0, z0), (x1, y1, z1); m = [(a + b) / 2 for a, b in zip(lo, hi)]; vp = varp or (lambda p: p); kk = k if (bukt or varp) and form.LOD == 0 else 1
    def pk(ax, s):                                                                # hörnet som det ser ut på sidan vinkelrät mot ax
        return Vector([(hi if s[k] > 0 else lo)[k] - (0 if k == ax else f * s[k]) for k in range(3)])
    for ax, v, horn, r in ((1, 1, ((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)), fram), (1, -1, ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)), bak or ovriga), (0, -1, ((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)), ovriga),
                           (0, 1, ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), ovriga), (2, 1, ((1, 1, 1), (-1, 1, 1), (-1, -1, 1), (1, -1, 1)), topp or ovriga), (2, -1, ((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)), ovriga)):
        if (ax, v) in utan: continue
        a, b, c, d = (pk(ax, s) for s in horn); n = Vector([v if k == ax else 0 for k in range(3)]); k = kk if (ax, v) != (2, -1) else 1; g = bukt * (-.8 if ax == 2 else 1)
        def q(u, w): p = a + (b - a) * u + (d - a) * w; return vp(p + n * g * sin(pi * u) * sin(pi * w))
        def no(u, w):
            if not (g or varp): return n
            h = .02; e = (q(u + h, w) - q(u - h, w)).cross(q(u, w + h) - q(u, w - h)); return e if e.dot(n) > 0 else -e
        bild = (lambda u, w: uv(r, w, 1 - u)) if vrid and ax == 2 else (lambda u, w: uv(r, u, w))
        for i in range(k):
            for j in range(k):
                K = ((i / k, j / k), ((i + 1) / k, j / k), ((i + 1) / k, (j + 1) / k), (i / k, (j + 1) / k)); raw([q(*o) for o in K], [bild(*o) for o in K], [no(*o) for o in K])
    if not f: return
    en = lambda ax, s: Vector([s[k] if k == ax else 0 for k in range(3)]); fl = [uv(ovriga, *o) for o in ((.02, .3), (.02, .7), (.04, .7), (.04, .3))]              # noqa: E731
    for c in range(3):
        a, b = [k for k in range(3) if k != c]
        for sa in (-1, 1):
            for sb in (-1, 1):
                s = [0, 0, 0]; s[a], s[b] = sa, sb; s0, s1 = s[:], s[:]; s0[c], s1[c] = -1, 1
                if (c != 2 and sb == 1 and (2, 1) in utan): continue
                A0, A1, B0, B1 = pk(a, s0), pk(a, s1), pk(b, s0), pk(b, s1); kn = kk if varp and not (c != 2 and sb == -1) else 1
                for i in range(kn): t0, t1 = i / kn, (i + 1) / kn; raw([vp(A0.lerp(A1, t0)), vp(A0.lerp(A1, t1)), vp(B0.lerp(B1, t1)), vp(B0.lerp(B1, t0))], fl, [en(a, s), en(a, s), en(b, s), en(b, s)])
    for s in [(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]:
        if s[2] < 0 or (2, 1) not in utan: raw([vp(pk(k, s)) for k in range(3)], fl[:3], [en(k, s) for k in range(3)])


def skylt(P, ruta_, n, t=.0024, U=((0, 0), (1, 0), (1, 1), (0, 1))):
    """Tunn skiva med två sidor: kartongflik, tejp, pappersände."""
    n = Vector(n).normalized(); P = [Vector(p) for p in P]; raw(P, [uv(ruta_, *u) for u in U], [n] * 4); raw([p - n * t for p in P], [uv(ruta_, *u) for u in U], [-n] * 4)


def band(r, z0, z1, ruta_, n=16, r1=None, varv=1., start=0., del_=(0., 1.)):
    """Mantelyta med bild runt om; varv = hur stor del av varvet som bilden täcker, resten upprepar den."""
    n = form.nn(n, 6); r1 = r1 or r
    for i in range(n):
        a, b = (2 * pi * (i + k) / n + start for k in (0, 1)); u = [((i + k) / n / varv) % 1. for k in (0, 1)]; u[1] = u[1] if u[1] > u[0] else 1.; A, B = (cos(a), sin(a), 0), (cos(b), sin(b), 0)
        raw([(r * A[0], r * A[1], z0), (r * B[0], r * B[1], z0), (r1 * B[0], r1 * B[1], z1), (r1 * A[0], r1 * A[1], z1)], [uv(ruta_, u[0], del_[0]), uv(ruta_, u[1], del_[0]), uv(ruta_, u[1], del_[1]), uv(ruta_, u[0], del_[1])], [A, B, B, A])


def skiva(r, z, ruta_, n=16, ned=False):
    n = form.nn(n, 6); K = [(cos(2 * pi * i / n), sin(2 * pi * i / n)) for i in range(n)]; raw([(r * a, r * b, z) for a, b in K], [uv(ruta_, .5 + .49 * a, .5 + .49 * b) for a, b in K], [(0, 0, -1 if ned else 1)] * n)


# ---------------------------------------------------------------- sakerna: (bredd, rita(z)) där rita utgår från sakens mitt i x och hyllans framkant
def kartong(r, w, h, d, skymd=0., oppen=None, vinkel=4.):
    """Kartong som använts: intryckta hörn, sidor som buktar, lite sned. Varannan bild är det nötta exemplaret. oppen = funktion som lägger innehållet: uppvikta flikar."""
    def g(z):
        y = FRAM - .016 - slump(0, .03) - skymd; v = slump(-vinkel, vinkel); lut = slump(-.005, .005), slump(-.004, .003); tryck = [slump(0, 1) ** 2 * .024 for _ in range(4)]; bb = slump(.0035, .0075); q = slump(); tejp = slump(); lp = slump(.6, 1); fl = [slump(0, 1) for _ in range(4)]
        ru = r + "b" if r + "b" in RUT and q < .5 else r; to = "topp_damm" if q > .3 or h < .27 else "topp"; horn = [(sx * w / 2, sy * d / 2) for sx in (-1, 1) for sy in (-1, 1)]
        def varp(p):
            p = p.copy(); t = p.z / h; p.x += lut[0] * t; p.y += lut[1] * t
            if not oppen:
                for (hx, hy), c in zip(horn, tryck):
                    e = max(0., 1 - ((p.x - hx) ** 2 + (p.y - hy) ** 2 + (p.z - h) ** 2) ** .5 / .13) ** 2 * c; p -= Vector((.55 if hx > 0 else -.55, .55 if hy > 0 else -.55, 1.)) * e
            return p
        with at(0, y - d / 2, z, rz=v):
            klots(-w / 2, w / 2, -d / 2, d / 2, .0005, h, ru, "kraft", to, .006, bb, varp=varp, k=4, utan=((2, 1),) if oppen else (), vrid=r.startswith("lapp")); kol(-w / 2, w / 2, -d / 2, d / 2, 0, h)
            if oppen: flikar(w, h, d, varp, fl), oppen(w - .012, d - .012, h)
            elif r.startswith("lapp") and tejp < .6 and form.LOD < 2:            # tejpen har släppt i framkanten och står ut
                K = [(d / 2 - .09, h - .0005), (d / 2 - .004, h + .0016), (d / 2 + .010, h - .012 * lp), (d / 2 + .020 * lp, h - .034), (d / 2 + .031 * lp, h - .049)]
                for i, ((y0, z0), (y1, z1)) in enumerate(zip(K, K[1:])): skylt([varp(Vector((x, yy, zz))) for x, yy, zz in ((.023, y0, z0), (-.023, y0, z0), (-.023, y1, z1), (.023, y1, z1))], "tejp", (0, z0 - z1, y1 - y0), .0008, ((i / 4, 0), (i / 4, 1), (i / 4 + .25, 1), (i / 4 + .25, 0)))
        return h
    g.djup = d + .03 + skymd; return w + (.10 if oppen else .035), g


def flikar(w, h, d, varp, fl):
    """Insidan av en öppnad kartong och tre flikar som står upp, var och en åt sitt håll. Den främre är nedvikt innanför väggen."""
    t, L_ = .005, .125; X, Y = w / 2 - t, d / 2 - t
    for P, n in (([(-X, Y), (X, Y)], (0, -1, 0)), ([(-X, -Y), (X, -Y)], (0, 1, 0)), ([(-X, -Y), (-X, Y)], (1, 0, 0)), ([(X, -Y), (X, Y)], (-1, 0, 0))):
        raw([varp(Vector((*P[0], h - .16))), varp(Vector((*P[1], h - .16))), varp(Vector((*P[1], h))), varp(Vector((*P[0], h)))], [uv("kraft", *u) for u in ((.1, .1), (.9, .1), (.9, .9), (.1, .9))], [n] * 4)
    raw([(-X, -Y, h - .158), (X, -Y, h - .158), (X, Y, h - .158), (-X, Y, h - .158)], [uv("kraft", *u) for u in ((.1, .1), (.9, .1), (.9, .9), (.1, .9))], [(0, 0, 1)] * 4)
    W_, D_ = w / 2, d / 2                                                         # kanten runt öppningen
    for x0, x1, y0, y1 in ((-W_, W_, Y, D_), (-W_, W_, -D_, -Y), (-W_, -X, -Y, Y), (X, W_, -Y, Y)): raw([varp(Vector(p)) for p in ((x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h))], [uv("kraft", *u) for u in ((.1, .1), (.3, .1), (.3, .2), (.1, .2))], [(0, 0, 1)] * 4)
    for (ax, s), v in zip((((1, -1)), ((0, -1)), ((0, 1))), fl):
        a = (.06 + .24 * v); u_, l = Vector((0, s * sin(a), cos(a))) if ax == 1 else Vector((s * sin(a), 0, cos(a))), L_ * (.93 + .07 * v); A, B = [varp(Vector(p)) for p in (((-X, s * (D_ - .002), h), (X, s * (D_ - .002), h)) if ax == 1 else ((s * (W_ - .002), -Y, h), (s * (W_ - .002), Y, h)))]
        m = u_ * l; b_ = (B - A) * .02; n = Vector((0, -s * cos(a), sin(a))) if ax == 1 else Vector((-s * cos(a), 0, sin(a)))
        mitt = lambda p, q_, f_: p.lerp(q_, f_) + n * .006 * sin(pi * f_)         # fliken är lite böjd  # noqa: E731
        k = 3 if form.LOD == 0 else 1
        for i in range(k): f0, f1 = i / k, (i + 1) / k; skylt([mitt(A, A + m + b_, f0), mitt(B, B + m - b_, f0), mitt(B, B + m - b_, f1), mitt(A, A + m + b_, f1)], "kraft", n, .0035, ((.1, .1 + .8 * f0), (.9, .1 + .8 * f0), (.9, .1 + .8 * f1), (.1, .1 + .8 * f1)))


def o_rullar(w, d, h):
    """Öppnad kartong med toalettpapper, några rullar är tagna."""
    for i in range(3):
        for j in range(3):
            v, q, a = slump(), slump(-.003, .003), slump(0, 360)
            if v < .36: continue
            with at(-.112 + i * .112 + q, -.108 + j * .108 - q, h - .158 + .0006 * (i + j), rz=a): band(.0535, .0005, .0975, "rulle", 12, varv=.5), skiva(.0535, .0975, "ande", 12)


def o_ris(w, d, h):
    a, c, e = slump(-3, 3), slump(-6, 6), slump(.02, .05)
    with at(.045, .0, h - .157, rz=a): klots(-.149, .149, -.105, .105, .0005, .052, "ris0_sida", "ris0_sida", "ris0_topp", .005, .0015)
    with at(.035, .01, h - .1045, rz=c): klots(-.149, .149, -.105, .105, .0005, e, "ris0_bruten", "ris0_bruten", "etikettlos", .004)


def o_kulor(w, d, h):
    """Julpynt: kulor i tre färger i en bädd av papper."""
    a = slump(-8, 8)
    with at(0, 0, h - .157, rz=a): klots(-.125, .125, -.15, .15, .0005, .045, "blad", "blad", "etikettlos", .004, .006)
    for i in range(3):
        for j in range(4):
            v, x, y, q = slump(), slump(-.010, .010), slump(-.010, .010), slump(0, .018); R_ = .030
            if v < .2: continue
            with at(-.082 + i * .082 + x, -.12 + j * .08 + y, h - .108 + q): svarv([(0, -R_)] + [(R_ * cos(u), R_ * sin(u)) for u in (-.9, -.3, .3, .9)] + [(.007, R_), (.007, R_ + .008), (0, R_ + .008)], "farg:" + ("rod", "gul", "rod", "bla")[(i + j) % 4], 10, 60)


def o_blad(w, d, h):
    t = h - .157
    for i in range(4): a, q, x = slump(-7, 7), slump(.018, .034), slump(-.02, .02); rita_bunt(x, x * .8, t, a, q); t += q


def rita_bunt(x, y, z, a, h):
    with at(x, y, z, rz=a): klots(-.105, .105, -.148, .148, .0004, h, "blad", "blad", "etikettlos", .0015)


def stapel(*S):
    """Saker ovanpå varandra, den bredaste nederst, varje lite snett på den under."""
    def g(z):
        t = 0.
        for i, (w, r) in enumerate(S):
            x = slump(-.02, .02)
            with at(x * (i > 0), 0, 0): t += r(z + t) - .0015
        return t
    g.djup = getattr(S[0][1], "djup", .30); return max(w for w, r in S) + .02, g


def ris(sort, n, bruten=False):
    """Buntar kopieringspapper med långsidan utåt, slarvigt travade. bruten: den översta är öppnad och halv."""
    def g(z):
        for i in range(n):
            x, y, v, h = slump(-.014, .014), slump(-.012, .006), slump(-5, 5), .052 if not bruten or i < n - 1 else slump(.026, .040); s = f"ris{sort}_sida" if h == .052 else f"ris{sort}_bruten"
            with at(x, FRAM - .130 + y, z + i * .0525, rz=v): klots(-.149, .149, -.105, .105, .0005, h, s, s, f"ris{sort}_topp" if h == .052 else "etikettlos", .005, .0015)
        kol(-.15, .15, FRAM - .23, FRAM - .02, z, z + n * .0525); return n * .0525
    g.djup = .25; return .345, g


def bunt(n=3):
    """Löst papper i buntar, utan omslag."""
    def g(z):
        t = 0.
        for i in range(n): h, x, y, a = slump(.012, .032), slump(-.016, .016), slump(-.018, .004), slump(-9, 9); rita_bunt(x, FRAM - .172 + y, z + t, a, h); t += h
        return t
    return .27, g


def parmar(nr, luta=False):
    """Pärmar i rad med ryggen utåt, olika långt inskjutna. None = lucka där en pärm är tagen. Den sista kan luta mot de andra."""
    B, H, D = .078, .318, .285; l = 9 if luta else 0; extra = H * sin(pi * l / 180) if luta else 0
    def g(z):
        x = (B * len(nr) + extra) / 2
        for j, i in enumerate(nr):
            sist = luta and j == len(nr) - 1; y, h, e = FRAM - .015 - slump(0, 1) ** 2 * .04, H - slump(.016, .024), slump(0, .03)
            if i is not None:
                with at(x - (extra if sist else 0), y, z), at(0, 0, 0, ry=l if sist else 0):
                    x0, x1 = -B + .0008, -.0008
                    if form.LOD == 2: klots(x0, x1, -D, 0, 0, H, f"parm{i}", "marmor", "blad")
                    else: klots(x0, x1, -.004, 0, 0, H, f"parm{i}", "marmor", None, .0018), klots(x0, x0 + .0032, -D, -.0042, 0, H, "marmor", "marmor", None, .0012), klots(x1 - .0032, x1, -D, -.0042, 0, H, "marmor", "marmor", None, .0012), klots(x0 + .0034, x1 - .0034 - e, -D + .012, -.016, .004, h, "blad", "blad", "etikettlos", 0)
            x -= B
        kol(-(B * len(nr) + extra) / 2, (B * len(nr) + extra) / 2, FRAM - .3, FRAM - .015, z, z + H); return H
    return B * len(nr) + extra + .004, g


def arkiv(nr):
    """Arkivboxar av grå papp, olika långt inskjutna och lite buktiga. None = lucka."""
    def g(z):
        x = .116 * len(nr) / 2
        for i in nr:
            y, q, bb = slump(0, 1) ** 2 * .035, slump(.0008, .0035), slump(.001, .003)
            if i is not None: klots(x - .1152, x - q, FRAM - .32 - y, FRAM - .02 - y, z, z + .305, f"arkiv{i}", "gra", None, .004, bb)
            x -= .116
        kol(-.116 * len(nr) / 2, .116 * len(nr) / 2, FRAM - .3, FRAM - .02, z, z + .305); return .305
    return .116 * len(nr) + .008, g


def rullar(nx, ny, lager, lost=True):
    """Toalettpapper i travar; lager = antal rullar per lager längs framkanten. Några är tagna och en ligger på sidan ovanpå med lös ände."""
    R_, H, st = .0535, .098, .1125
    def g(z):
        hog = {(i, j): k + 1 for k in range(len(lager)) for j in range(ny if k == 0 else max(1, ny - 1)) for i in range(lager[k])}
        for c in sorted(hog):
            if slump() < .22 and hog[c] > (c[1] == 0): hog[c] -= 1                 # en tagen ur travens topp
        X = lambda i: (nx - 1) * st / 2 - i * st; Y = lambda j: FRAM - .078 - j * st                                                                # noqa: E731, E702
        for (i, j), n in sorted(hog.items()):
            for k in range(n):
                x, y, a = slump(-.004, .004), slump(-.005, .005), slump(0, 360)
                with at(X(i) + x, Y(j) + y, z + k * H + egen(X(i), Y(j), R_), rz=a):
                    band(R_, .0005, H - .0005, "rulle", 14, varv=.5)
                    if k == n - 1 or form.LOD == 0: skiva(R_, H - .0005, "ande", 14)
        (i, j), a = min((c for c in hog if c[1] == 0), key=lambda c: (hog[c], c)), slump(-25, 25)
        if lost and hog[i, j]:
            with at(X(i), Y(j), z + hog[i, j] * H + egen(X(i), Y(j), R_) + R_ - .001, rz=a), at(0, 0, 0, ry=90):
                band(R_, -H / 2, H / 2, "rulle", 14, varv=.5), skiva(R_, H / 2, "ande", 14), skiva(R_, -H / 2, "ande", 14, True)
            if form.LOD < 2:
                with at(X(i), Y(j), z + hog[i, j] * H + egen(X(i), Y(j), R_) + R_ - .001, rz=a): skylt([(-.047, R_ + .0006, .004), (.047, R_ + .0006, .004), (.046, R_ + .005, -.062), (-.045, R_ + .008, -.055)], "rulle", (0, 1, .05), .0006, ((0, 1), (.25, 1), (.25, .2), (0, .2)))
        kol(-nx * st / 2, nx * st / 2, FRAM - .02 - ny * st, FRAM - .02, z, z + H * len(lager)); return H * len(lager)
    g.djup = ny * st + .03; return nx * st + .014, g


def flaska(etikett, farg, kork, r=.036, h=.235, spill=None, oppen=False):
    """spill = genomskinlig flaska där innehållet syns, med torkade rinn från korken. oppen = korken är borta."""
    def rita():
        P = [(r - .003, .0005), (r, .004), (r, h * .67), (r * .86, h * .76), (r * .36, h * .87), (r * .36, h * .90)]
        if spill:
            for (r0, z0), (r1, z1) in zip(P, P[1:]): band(r0, z0, z1, "spill_" + spill, 12, r1, del_=(z0 / (h * .9), z1 / (h * .9)))
        else: svarv(P, "farg:" + farg, 12, 70, tat=False)
        if oppen: skiva(r * .36, h * .90, "ande", 9) if form.LOD < 2 else None
        elif form.LOD < 2: svarv([(r * .44, h * .895), (r * .44, h - .002), (r * .38, h)], "farg:" + kork, 9, 50)
        band(r + .0006, h * .16, h * .56, "et_" + etikett, 12, varv=.5)
    return rita


def flaskor(n, rader, *a, sorter=(None,), **k):
    """Flaskor som plockats av och ställts tillbaka: ojämna avstånd, luckor, etiketterna åt olika håll. sorter = (innehåll, etikett, kork) som blandas."""
    r, h = k.get("r", .036), k.get("h", .235); st = 2 * r + .022
    def g(z):
        for j in range(rader):
            for i in range(n):
                v, x, y, q, o, t = slump(), slump(-.010, .010), slump(-.009, .009), slump(-50, 50), slump() < .14, sorter[int(slump(0, len(sorter) - .001))]
                if v < (.16, .45)[j > 0]: continue
                X, Y = (n - 1) * st / 2 - i * st, FRAM - .032 - r - j * (st + .006); e = (t[1] or a[0], a[1], t[2] or a[2]) if t else a
                with at(X + x, Y + y, z + egen(X, Y, r), rz=q): flaska(*e, spill=t and t[0], oppen=o, **k)()
        kol(-n * st / 2, n * st / 2, FRAM - .02 - rader * st, FRAM - .02, z, z + h * .8); return h
    g.djup = rader * (st + .006) + .04; return n * st + .008, g


def dunk(etikett="allrent", farg="creme", niva=.7):
    """Femlitersdunk med handtag. niva = hur mycket som är kvar, det skymtar genom plasten."""
    def g(z):
        a, y = slump(-22, 22), slump(0, .03)
        with at(0, FRAM - .13 - y, z, rz=a):
            lada(-.092, .092, -.065, .065, .0005, .215, "farg:" + farg, .016), svarv([(.05, .2145), (.034, .232), (.021, .238), (.021, .246)], "farg:" + farg, 14, 60, .042, 0), svarv([(.025, .244), (.025, .262), (.022, .265)], "farg:rod", 14, 45, .042, 0)
            for P, n in (([(.074, .0654), (-.074, .0654)], (0, 1, 0)), ([(.0924, -.047), (.0924, .047)], (1, 0, 0)), ([(-.0924, .047), (-.0924, -.047)], (-1, 0, 0))): raw([(*P[0], .018), (*P[1], .018), (*P[1], .197), (*P[0], .197)], [uv("spill_lim", u, w * .66 / niva) for u, w in ((0, 0), (1, 0), (1, min(1, .9 * niva / .6)), (0, min(1, .9 * niva / .6)))], [n] * 4)
            ror([(-.070, 0, .212), (-.066, 0, .243), (-.030, 0, .250), (.012, 0, .236)], .0095, "farg:" + farg, 8, .02); raw([(.070, .0662, .045), (-.070, .0662, .045), (-.070, .0662, .129), (.070, .0662, .129)], [uv("et_" + etikett, *o) for o in ((0, 0), (1, 0), (1, 1), (0, 1))], [(0, 1, 0)] * 4)
            kol(-.092, .092, -.065, .065, 0, .22)
        return .265
    g.djup = .22; return .235, g


def askar(ruta_, rad, w=.115, h=.07, d=.085, oppen=None):
    """Små askar i trave; rad = antal askar per lager, nerifrån. Den översta står på sned. oppen = bild av innehållet i en ask utan lock bredvid traven."""
    N = rad[0] + bool(oppen); B = N * (w + .006)
    def g(z):
        X = lambda i: B / 2 - (i + .5) * (w + .006)                              # noqa: E731
        for k, n in enumerate(rad):
            for i in range(n):
                sist = k == len(rad) - 1 and i == n - 1 and k; x, y, v = slump(-.002, .002), slump(0, .014), slump(-3, 3) if not sist else slump(12, 24)
                with at(X(i) + x + (.02 if sist else 0), FRAM - .032 - d / 2 - y, z + k * h, rz=v): klots(-w / 2, w / 2, -d / 2, d / 2, .0004, h - .0004, ruta_, ruta_, None, .0035, .0015)
        if oppen:
            v, y = slump(-16, 16), slump(.0, .02)
            with at(X(N - 1), FRAM - .045 - d / 2 - y, z, rz=v): klots(-w / 2 + .004, w / 2 - .004, -d / 2, d / 2, .0004, h * .8, ruta_, ruta_, oppen, .003, .001)
        return h * len(rad)
    g.djup = d + .05; return B + .014, g


def bocker(i0, n, steg=7, luta=0):
    """Läroböcker i rad, samma sort bredvid varandra. Ryggarna ur bokatlasen."""
    import mobler as Q
    M = Q.BOK["matt"]; L = [(i0 + steg * (j // 4)) % 80 for j in range(n)]; B = sum(M[f"rygg{i}"][0] * (1 if j < n - luta else cos(.16)) for j, i in enumerate(L)) + (.26 * sin(.16) if luta else 0)
    def g(z):
        x = -B / 2                                                                # lutar åt den sida där de andra står
        for j, i in enumerate(L):
            q = luta and j >= n - luta; e = Q.bokrygg(i, x, FRAM - .018 - slump(0, 1) ** 2 * .035, z, .20, .16 if q else 0.); x += e if not q or j == n - 1 else M[f"rygg{i}"][0] * cos(.16) + .0015
        m, q, a, v = slump(-.5, .3) * B / 2, slump(-12, 12), slump(), 0                              # några böcker är lagda ovanpå raden
        if n > 15:
            t = max(M[f"rygg{i}"][1] for i in L[:n - luta])
            for _ in range(2): v += Q.larobok(1 + int(a * 8), m + v, FRAM - .15 - v, z + t + .0006 + v, 90 + q + 300 * v, .014)
        kol(-B / 2, B / 2, FRAM - .23, FRAM - .018, z, z + .22); return .26
    return B + .03, g


def trave(i, n, t=.014):
    """Läroböcker i hög, samma bok, ryggarna omväxlande."""
    import mobler as Q
    def g(z):
        y = 0.
        for k in range(n): y += Q.larobok(i, slump(-.011, .011), FRAM - .172 + slump(-.012, .006), z + y, 180 * (k // 4 % 2) + slump(-7, 7) + (k == n - 1) * slump(6, 16), t) + .0003
        kol(-.1, .1, FRAM - .3, FRAM - .02, z, z + y); return y
    return .255, g


def back(farg, innehall):
    """Öppen plastback med småsaker i."""
    w, d, h = .36, .27, .135
    def g(z):
        with at(0, FRAM - .02 - d / 2, z, rz=slump(-2, 2)):
            c, t = "farg:" + farg, .006
            lada(-w / 2, w / 2, -d / 2, d / 2, .0005, .007, c, .002), lada(-w / 2, w / 2, d / 2 - t, d / 2, .007, h, c, .002), lada(-w / 2, w / 2, -d / 2, -d / 2 + t, .007, h, c, .002), lada(-w / 2, -w / 2 + t, -d / 2 + t, d / 2 - t, .007, h, c, .002), lada(w / 2 - t, w / 2, -d / 2 + t, d / 2 - t, .007, h, c, .002)
            for s in (-1, 1): lada(-w / 2 - .006, w / 2 + .006, s * (d / 2 + .003) - .004, s * (d / 2 + .003) + .004, h - .014, h, c, .002)
            innehall(w - .03, d - .03); kol(-w / 2, w / 2, -d / 2, d / 2, 0, h)
        return h
    return w + .03, g


def i_askar(ruta_):
    def f(w, d):
        for i in range(3):
            for j in range(2):
                if (i, j) != (2, 0):
                    with at(-w / 2 + .055 + i * .108, -d / 2 + .06 + j * .115, .0075, rz=slump(-5, 5)): klots(-.048, .048, -.05, .05, 0, .11 + .03 * slump(), ruta_, ruta_, None, .0025)
    return f


def i_flaskor(w, d):
    for i in range(4):
        for j in range(3):
            if slump() < .72:
                x, y, a = slump(-.006, .006), slump(-.006, .006), slump(0, 360); c = ("rod", "bla", "gul", "gron")[(i + 2 * j) % 4]
                with at(-w / 2 + .042 + i * .08 + x, -d / 2 + .04 + j * .078 + y, .0075, rz=a): flaska("farg", "creme", c, .030, .165 + .004 * (j % 2), spill=c)()


# ---------------------------------------------------------------- hyllorna: vad som finns var, olika i varje rum
def vilar(sort, p, x, w, d, fram=None):
    """Höjden där en sak med bredden w och djupet d ligger an: den bräda under den som ligger högst."""
    i0, i1 = (int((q - HOJD["x0"][sort]) / HOJD["steg"]) for q in (x - w / 2, x + w / 2)); j0, j1 = (int((q - HOJD["y0"]) / HOJD["steg"]) for q in (FRAM - d, fram or FRAM - .02)); G = HOJD[sort][p]
    return max(v for r in G[max(i0, 0):i1 + 1] for v in r[max(j0, 0):j1 + 1] if v is not None) / 1e4 - .0008


SLUT = {}
LAGE = [None]                                                                     # (hylla, plan, x, z) för saken som ritas just nu


def egen(dx, y, r):
    """Hur mycket lägre än gruppen en enskild rulle eller flaska står, på sina egna brädor."""
    sort, p, x, z = LAGE[0]; return vilar(sort, p, x + dx, 2 * r, FRAM - y + r, y + r) - z if y + r < FRAM else 0.


def hylla(spann, *plan):
    """plan = lista per hyllplan nerifrån. Ledigt utrymme delas slumpvis mellan sakerna, mest i högra änden."""
    namn = sys._getframe(1).f_code.co_name; RND.seed(namn)
    for z, S in enumerate(plan):
        fri = spann[1] - spann[0] - sum(w for w, r in S); assert fri >= 0, (form.MOD.n if hasattr(form.MOD, "n") else "", z, round(fri, 3)); v = [slump(.15, 1) for _ in S] + [slump(.6, 2.4)]; v[0] *= .4; v = [fri * q / sum(v) for q in v]; x = spann[1] - v[0]
        for (w, r), m in zip(S, v[1:]):
            sort = "Long" if spann is LANG else "Short"; h = vilar(sort, z, x - w / 2, w - .02, getattr(r, "djup", .30)); LAGE[0] = (sort, z, x - w / 2, h)
            with at(x - w / 2, 0, 0): r(h)
            x -= w + m
    v = slump(); assert SLUT.setdefault(namn, v) == v, 'slumpen skiljer mellan detaljnivåerna: sakerna skulle hoppa på avstånd'


K = lambda i, h=.285, w=.43, d=.36: kartong(f"kart{i}", w, h, d)                    # noqa: E731
L = lambda i, s=1., **k: kartong(f"lapp{i}", .335 * s, .30 * s, .40, **k)           # noqa: E731
Ö = lambda i, fn, h=.235: kartong(f"kart{i}", .41, h, .36, oppen=fn)                # noqa: E731
ÖL = lambda i, fn: kartong(f"lapp{i}", .335, .235, .38, oppen=fn)                   # noqa: E731
SAPA, GLANS, LIM, FARG = ("sapa", "gul", "brun"), ("glans", "bla", "creme"), ("lim", "creme", "rod"), ("farg", "creme", "svart")
BLANDAT = dict(sorter=(("rod", "farg1", "rod"), ("bla", "farg2", "bla"), ("gul", None, "gul"), ("gron", None, "gron"), ("bla", None, "bla"), ("rod", None, "rod"))); LIMSORT = dict(sorter=(("lim", None, None),))


def forrad(): hylla(LANG, [K(1), Ö(1, o_rullar), K(2), L(2)], [rullar(4, 3, (4, 4, 2)), K(2), ris(0, 4, True), ris(0, 3)], [flaskor(4, 2, *SAPA), dunk(), K(1, .27), rullar(3, 2, (3, 2))], [K(1, .27), stapel(K(2, .25), K(2, .25, .40)), L(1)])
def stad(): hylla(KORT, [dunk(), dunk(niva=.35), K(2), Ö(1, o_rullar)], [flaskor(4, 2, *SAPA), flaskor(3, 2, *GLANS, r=.033, h=.25), rullar(4, 3, (4, 2))], [rullar(5, 3, (5, 4, 2)), back("bla", i_askar("blad"))], [K(1, .27), K(2, .25)])
def papper(): hylla(LANG, [K(0), Ö(0, o_ris), ris(0, 6), ris(1, 4, True)], [trave(0, 11), trave(0, 5), trave(4, 12), trave(7, 8), bunt(4), askar("krita", (3, 2), oppen="krita_oppen")], [bocker(3, 18, luta=2), trave(9, 6), askar("pennor", (3, 2)), back("gron", i_askar("krita"))], [L(0), K(0, .27), L(4, .85), bunt(3)])
def arkivet(): hylla(LANG, [arkiv((1, 1, None, 2, 0)), L(0), ÖL(0, o_blad), L(4)], [parmar((2, 2, 5, None, 2, 7)), parmar((3, 4, 6), True), arkiv((1, 2)), bunt(5)], [parmar((0, 0, 1, 1, 5), True), K(0, .27), ris(1, 3, True), arkiv((0, 0))], [L(1), L(1, .9), L(3), K(1, .26)])
def bockerna(): hylla(LANG, [trave(2, 13), trave(2, 8), trave(5, 14), trave(5, 11), trave(8, 6), K(0)], [bocker(11, 20, luta=3), trave(10, 7), parmar((0, 1, 1), True)], [parmar((0, 0, None, 1, 1)), bocker(40, 18, 9, luta=2), bunt(3), askar("pennor", (2, 2, 1))], [K(0, .27), L(4), trave(3, 10), L(2, .9)])
def scen(): hylla(LANG, [L(3), L(3, 1.05), K(2), ÖL(1, o_kulor)], [L(1, .95), L(3, .95), back("rod", i_flaskor), parmar((6, 7), True)], [L(4, .85), bocker(60, 14, 11, luta=2), rullar(3, 2, (3, 2)), arkiv((0, 1, 2)), ris(1, 2, True)], [L(3), stapel(L(1, .8), L(2, .7)), K(1, .26)])
def bild(): hylla(LANG, [ris(1, 6), ris(1, 3, True), Ö(0, o_ris), L(0), dunk(niva=.45)], [flaskor(6, 2, *FARG, r=.034, h=.19, **BLANDAT), back("gul", i_flaskor), bunt(5), askar("krita", (3, 3, 1), oppen="krita_oppen")], [back("bla", i_askar("pennor")), flaskor(4, 2, *LIM, r=.030, h=.17, **LIMSORT), trave(6, 8), askar("krita", (2, 1)), parmar((3, 4, 7), True)], [L(4), K(0, .27), L(3, .9), bunt(2)])


HYLLOR = {"Forrad": (forrad, "Long"), "Stad": (stad, "Short"), "Papper": (papper, "Long"), "Arkiv": (arkivet, "Long"), "Bocker": (bockerna, "Long"), "Scen": (scen, "Long"), "Bild": (bild, "Long")}
