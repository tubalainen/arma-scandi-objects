r"""Det som ligger på spelets hyllor (Rack_01) i skolans förråd och materialrum: kartonger, pappersbuntar, pärmar, böcker, toalettpapper, städsaker, kritor och färg.

Används av mobler.py. En modell per hylla, i hyllans egna koordinater, så att sakerna hör ihop med just den hyllan. Bilderna kommer från forrad_tex.py.
Hyllorna fylls plan för plan från vänster (sett framifrån) och mellanrummen blir olika stora: inget kan hamna i något annat."""
import json
from math import cos, pi, sin
from pathlib import Path
import form
from form import T, E, MN, Vector, at, kol, lada, ror, svarv
RUT = json.loads((Path(__file__).resolve().parent / "forrad.json").read_text()); BW, BH = 2048, 1024
HOJD = json.loads((Path(__file__).resolve().parent / "hyllplan.json").read_text())       # brädornas ovansidor, uppmätta i spelets modell (hyllplan.py)
FRAM, BAK = .600, .095                                                            # planen är fria mellan listerna
LANG, KORT = (-2.300, -.100), (-1.690, -.100)
slump = lambda a=0., b=1.: a + (b - a) * form.MOD.rnd.random()                     # noqa: E731


def uv(r, u, v):
    x, y, w, h = RUT[r]; return (x + u * w) / BW, 1 - (y + (1 - v) * h) / BH


def raw(P, U, N):
    """En yta med egna normaler i hörnen, vänd åt det håll normalerna pekar."""
    P, N = [Vector(p) for p in P], [Vector(n) for n in N]; X = T[-1]; n = sum(N, Vector()).normalized()
    if (P[1] - P[0]).cross(P[2] - P[0]).dot(n) < 0: P, U, N = P[::-1], U[::-1], N[::-1]
    R = X.to_3x3().normalized(); form.MOD.fardiga.append(([E(X @ p) for p in P], list(U), E(R @ n), MN("skolforrad"), (form.LOD,), [E(R @ q.normalized()) for q in N]))


def klots(x0, x1, y0, y1, z0, z1, fram, ovriga, topp=None, f=.004, bukt=0., bak=None):
    """Låda med rundade kanter. Sidorna kan bukta lite, som på en kartong som stått länge. fram vänder sig mot +y."""
    f = f if form.LOD == 0 else 0.; lo, hi = (x0, y0, z0), (x1, y1, z1); m = [(a + b) / 2 for a, b in zip(lo, hi)]
    def pk(ax, s):                                                                # hörnet som det ser ut på sidan vinkelrät mot ax
        return Vector([(hi if s[k] > 0 else lo)[k] - (0 if k == ax else f * s[k]) for k in range(3)])
    for ax, v, horn, r in ((1, 1, ((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)), fram), (1, -1, ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)), bak or ovriga), (0, -1, ((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)), ovriga),
                           (0, 1, ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), ovriga), (2, 1, ((1, 1, 1), (-1, 1, 1), (-1, -1, 1), (1, -1, 1)), topp or ovriga), (2, -1, ((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)), ovriga)):
        a, b, c, d = (pk(ax, s) for s in horn); n = Vector([v if k == ax else 0 for k in range(3)]); k = 3 if bukt and form.LOD == 0 and (ax, v) != (2, -1) else 1; g = bukt * (-.8 if ax == 2 else 1)
        def q(u, w):
            p = a + (b - a) * u + (d - a) * w; p += n * g * sin(pi * u) * sin(pi * w); e = n - (b - a) / (b - a).length_squared * (g * pi * cos(pi * u) * sin(pi * w)) - (d - a) / (d - a).length_squared * (g * pi * sin(pi * u) * cos(pi * w)); return p, e
        for i in range(k):
            for j in range(k):
                K = ((i / k, j / k), ((i + 1) / k, j / k), ((i + 1) / k, (j + 1) / k), (i / k, (j + 1) / k)); Q = [q(*o) for o in K]; raw([o[0] for o in Q], [uv(r, *o) for o in K], [o[1] for o in Q])
    if not f: return
    en = lambda ax, s: Vector([s[k] if k == ax else 0 for k in range(3)]); fl = [uv(ovriga, *o) for o in ((.02, .3), (.02, .7), (.04, .7), (.04, .3))]              # noqa: E731
    for c in range(3):
        a, b = [k for k in range(3) if k != c]
        for sa in (-1, 1):
            for sb in (-1, 1):
                s = [0, 0, 0]; s[a], s[b] = sa, sb; s0, s1 = s[:], s[:]; s0[c], s1[c] = -1, 1; raw([pk(a, s0), pk(a, s1), pk(b, s1), pk(b, s0)], fl, [en(a, s), en(a, s), en(b, s), en(b, s)])
    for s in [(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]: raw([pk(k, s) for k in range(3)], fl[:3], [en(k, s) for k in range(3)])


def band(r, z0, z1, ruta_, n=16, r1=None, varv=1., start=0.):
    """Mantelyta med bild runt om; varv = hur stor del av varvet som bilden täcker, resten upprepar den."""
    n = form.nn(n, 6); r1 = r1 or r
    for i in range(n):
        a, b = (2 * pi * (i + k) / n + start for k in (0, 1)); u = [((i + k) / n / varv) % 1. for k in (0, 1)]; u[1] = u[1] if u[1] > u[0] else 1.; A, B = (cos(a), sin(a), 0), (cos(b), sin(b), 0)
        raw([(r * A[0], r * A[1], z0), (r * B[0], r * B[1], z0), (r1 * B[0], r1 * B[1], z1), (r1 * A[0], r1 * A[1], z1)], [uv(ruta_, u[0], 0), uv(ruta_, u[1], 0), uv(ruta_, u[1], 1), uv(ruta_, u[0], 1)], [A, B, B, A])


def skiva(r, z, ruta_, n=16, ned=False):
    n = form.nn(n, 6); K = [(cos(2 * pi * i / n), sin(2 * pi * i / n)) for i in range(n)]; raw([(r * a, r * b, z) for a, b in K], [uv(ruta_, .5 + .49 * a, .5 + .49 * b) for a, b in K], [(0, 0, -1 if ned else 1)] * n)


# ---------------------------------------------------------------- sakerna: (bredd, rita(z)) där rita utgår från sakens mitt i x och hyllans framkant
def kartong(r, w, h, d, skymd=0.):
    def g(z):
        y = FRAM - .012 - slump(0, .025) - skymd; v = slump(-2.2, 2.2)
        with at(0, y - d / 2, z, rz=v): klots(-w / 2, w / 2, -d / 2, d / 2, .0005, h, r, "kraft", "topp", .005, .0035); kol(-w / 2, w / 2, -d / 2, d / 2, 0, h)
        return h
    g.djup = d + .03 + skymd; return w + .022, g


def stapel(*S):
    """Saker ovanpå varandra, den bredaste nederst, varje lite snett på den under."""
    def g(z):
        t = 0.
        for i, (w, r) in enumerate(S):
            with at(slump(-.012, .012) * (i > 0), 0, 0): t += r(z + t)
        return t
    g.djup = getattr(S[0][1], "djup", .30); return max(w for w, r in S) + .01, g


def ris(sort, n):
    """Buntar kopieringspapper med långsidan utåt."""
    def g(z):
        for i in range(n):
            with at(slump(-.008, .008), FRAM - .125 + slump(-.008, .004), z + i * .0525, rz=slump(-2.5, 2.5)): klots(-.149, .149, -.105, .105, .0005, .052, f"ris{sort}_sida", f"ris{sort}_sida", f"ris{sort}_topp", .005, .0015)
        kol(-.15, .15, FRAM - .23, FRAM - .02, z, z + n * .0525); return n * .0525
    g.djup = .24; return .325, g


def bunt(n=3):
    """Löst papper i buntar, utan omslag."""
    def g(z):
        t = 0.
        for i in range(n):
            h = slump(.014, .034)
            with at(slump(-.012, .012), FRAM - .16 + slump(-.012, .006), z + t, rz=slump(-5, 5)): klots(-.105, .105, -.148, .148, .0004, h, "blad", "blad", "etikettlos", .0015)
            t += h
        return t
    return .245, g


def parmar(nr, luta=False):
    """Pärmar i rad med ryggen utåt. Den sista kan luta mot de andra."""
    B, H, D = .078, .318, .285; l = 9 if luta else 0; extra = H * sin(pi * l / 180) if luta else 0
    def g(z):
        x = (B * len(nr) + extra) / 2
        for j, i in enumerate(nr):
            sist = luta and j == len(nr) - 1; y = FRAM - .015 - slump(0, .012)
            with at(x - (extra if sist else 0), y, z), at(0, 0, 0, ry=l if sist else 0):
                x0, x1 = -B + .0008, -.0008
                if form.LOD == 2: klots(x0, x1, -D, 0, 0, H, f"parm{i}", "marmor", "blad")
                else:
                    klots(x0, x1, -.004, 0, 0, H, f"parm{i}", "marmor", None, .0018), klots(x0, x0 + .0032, -D, -.0042, 0, H, "marmor", "marmor", None, .0012), klots(x1 - .0032, x1, -D, -.0042, 0, H, "marmor", "marmor", None, .0012)
                    h = H - slump(.016, .024); klots(x0 + .0034, x1 - .0034 - slump(0, .02), -D + .012, -.016, .004, h, "blad", "blad", "etikettlos", 0)
            x -= B
        kol(-(B * len(nr) + extra) / 2, (B * len(nr) + extra) / 2, FRAM - .3, FRAM - .015, z, z + H); return H
    return B * len(nr) + extra + .004, g


def arkiv(nr):
    """Arkivboxar av grå papp."""
    def g(z):
        x = .116 * len(nr) / 2
        for i in nr: klots(x - .1152, x - .0008, FRAM - .29 - slump(0, .01), FRAM - .02 - slump(0, .012), z, z + .305, f"arkiv{i}", "gra", None, .004, .0012); x -= .116
        kol(-.116 * len(nr) / 2, .116 * len(nr) / 2, FRAM - .3, FRAM - .02, z, z + .305); return .305
    return .116 * len(nr) + .006, g


def rullar(nx, ny, lager):
    """Toalettpapper i travar; lager = antal rullar i översta lagret längs framkanten."""
    R_, H = .0535, .098
    def g(z):
        for k in range(len(lager)):
            for j in range(ny if k == 0 else max(1, ny - 1)):
                for i in range(lager[k]):
                    with at((nx - 1) * .109 / 2 - i * .109 + slump(-.0015, .0015), FRAM - .075 - j * .109 + slump(-.0015, .0015), z + k * H + egen((nx - 1) * .109 / 2 - i * .109, FRAM - .075 - j * .109, R_), rz=slump(0, 360)):
                        band(R_, .0005, H - .0005, "rulle", 14, varv=.5)
                        if k == len(lager) - 1 or i >= lager[k + 1] or j >= max(1, ny - 1): skiva(R_, H - .0005, "ande", 14)
        kol(-nx * .109 / 2, nx * .109 / 2, FRAM - .02 - ny * .109, FRAM - .02, z, z + H * len(lager)); return H * len(lager)
    g.djup = ny * .109 + .02; return nx * .109 + .01, g


def flaska(etikett, farg, kork, r=.036, h=.235):
    def rita():
        svarv([(r - .003, .0005), (r, .004), (r, h * .67), (r * .86, h * .76), (r * .36, h * .87), (r * .36, h * .90)], "farg:" + farg, 12, 70, tat=False); form.LOD < 2 and svarv([(r * .44, h * .895), (r * .44, h - .002), (r * .38, h)], "farg:" + kork, 9, 50)
        band(r + .0006, h * .16, h * .56, "et_" + etikett, 12, varv=.5)
    return rita


def flaskor(n, rader, *a, **k):
    """Flaskor på rad, etiketten åt lite olika håll; n längs hyllan, rader inåt. Några är förbrukade: raden är ojämn."""
    r, h = k.get("r", .036), k.get("h", .235); st = 2 * r + .009
    def g(z):
        for j in range(rader):
            for i in range(n):
                if j and slump() < .25: continue
                with at((n - 1) * st / 2 - i * st + slump(-.003, .003), FRAM - .02 - r - j * st + slump(-.003, .003), z + egen((n - 1) * st / 2 - i * st, FRAM - .02 - r - j * st, r), rz=slump(-35, 35)): flaska(*a, **k)()
        kol(-n * st / 2, n * st / 2, FRAM - .02 - rader * st, FRAM - .02, z, z + h * .8); return h
    g.djup = rader * st + .02; return n * st + .008, g


def dunk(etikett="allrent", farg="creme"):
    """Femlitersdunk med handtag."""
    def g(z):
        with at(0, FRAM - .12, z, rz=slump(-6, 6)):
            lada(-.092, .092, -.065, .065, .0005, .215, "farg:" + farg, .016), svarv([(.05, .2145), (.034, .232), (.021, .238), (.021, .246)], "farg:" + farg, 14, 60, .042, 0), svarv([(.025, .244), (.025, .262), (.022, .265)], "farg:rod", 14, 45, .042, 0)
            ror([(-.070, 0, .212), (-.066, 0, .243), (-.030, 0, .250), (.012, 0, .236)], .0095, "farg:" + farg, 8, .02); raw([(.070, .0656, .045), (-.070, .0656, .045), (-.070, .0656, .129), (.070, .0656, .129)], [uv("et_" + etikett, *o) for o in ((0, 0), (1, 0), (1, 1), (0, 1))], [(0, 1, 0)] * 4)
            kol(-.092, .092, -.065, .065, 0, .22)
        return .265
    g.djup = .19; return .212, g


def askar(ruta_, rad, w=.115, h=.07, d=.085):
    """Små askar i trave; rad = antal askar per lager, nerifrån."""
    def g(z):
        for k, n in enumerate(rad):
            for i in range(n):
                with at((rad[0] - 1) * (w + .003) / 2 - i * (w + .003), FRAM - .03 - d / 2 - slump(0, .008), z + k * h, rz=slump(-1.3, 1.3)): klots(-w / 2, w / 2, -d / 2, d / 2, .0004, h - .0004, ruta_, ruta_, None, .0025, .0008)
        return h * len(rad)
    g.djup = d + .035; return rad[0] * (w + .003) + .012, g


def bocker(i0, n, steg=7, luta=0):
    """Läroböcker i rad, samma sort bredvid varandra. Ryggarna ur bokatlasen."""
    import mobler as Q
    M = Q.BOK["matt"]; L = [(i0 + steg * (j // 4)) % 80 for j in range(n)]; B = sum(M[f"rygg{i}"][0] * (1 if j < n - luta else cos(.16)) for j, i in enumerate(L)) + (.26 * sin(.16) if luta else 0)
    def g(z):
        x = -B / 2                                                                # lutar åt den sida där de andra står
        for j, i in enumerate(L):
            q = luta and j >= n - luta; e = Q.bokrygg(i, x, FRAM - .018 - slump(0, .010), z, .20, .16 if q else 0.); x += e if not q or j == n - 1 else M[f"rygg{i}"][0] * cos(.16) + .0015
        kol(-B / 2, B / 2, FRAM - .23, FRAM - .018, z, z + .22); return .26
    return B + .03, g


def trave(i, n, t=.014):
    """Läroböcker i hög, samma bok, ryggarna omväxlande."""
    import mobler as Q
    def g(z):
        y = 0.
        for k in range(n): y += Q.larobok(i, slump(-.006, .006), FRAM - .165 + slump(-.006, .004), z + y, 180 * (k // 4 % 2) + slump(-3, 3), t) + .0003
        kol(-.1, .1, FRAM - .3, FRAM - .02, z, z + y); return y
    return .235, g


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
            if slump() < .85:
                with at(-w / 2 + .042 + i * .08, -d / 2 + .04 + j * .078, .0075, rz=slump(0, 360)): flaska("lim", "creme", ("rod", "bla")[i % 2], .030, .165 + .004 * (j % 2))()


# ---------------------------------------------------------------- hyllorna: vad som finns var, olika i varje rum
def vilar(sort, p, x, w, d, fram=None):
    """Höjden där en sak med bredden w och djupet d ligger an: den bräda under den som ligger högst."""
    i0, i1 = (int((q - HOJD["x0"][sort]) / HOJD["steg"]) for q in (x - w / 2, x + w / 2)); j0, j1 = (int((q - HOJD["y0"]) / HOJD["steg"]) for q in (FRAM - d, fram or FRAM - .02)); G = HOJD[sort][p]
    return max(v for r in G[max(i0, 0):i1 + 1] for v in r[max(j0, 0):j1 + 1] if v is not None) / 1e4 - .0008


LAGE = [None]                                                                     # (hylla, plan, x, z) för saken som ritas just nu


def egen(dx, y, r):
    """Hur mycket lägre än gruppen en enskild rulle eller flaska står, på sina egna brädor."""
    sort, p, x, z = LAGE[0]; return vilar(sort, p, x + dx, 2 * r, FRAM - y + r, y + r) - z if y + r < FRAM else 0.


def hylla(spann, *plan):
    """plan = lista per hyllplan nerifrån. Ledigt utrymme delas slumpvis mellan sakerna, mest i högra änden."""
    for z, S in enumerate(plan):
        fri = spann[1] - spann[0] - sum(w for w, r in S); assert fri >= 0, (form.MOD.n if hasattr(form.MOD, "n") else "", z, round(fri, 3)); v = [slump(.15, 1) for _ in S] + [slump(.6, 2.4)]; v[0] *= .4; v = [fri * q / sum(v) for q in v]; x = spann[1] - v[0]
        for (w, r), m in zip(S, v[1:]):
            sort = "Long" if spann is LANG else "Short"; h = vilar(sort, z, x - w / 2, w - .02, getattr(r, "djup", .30)); LAGE[0] = (sort, z, x - w / 2, h)
            with at(x - w / 2, 0, 0): r(h)
            x -= w + m


K = lambda i, h=.285, w=.43, d=.36: kartong(f"kart{i}", w, h, d)                    # noqa: E731
L = lambda i, s=1.: kartong(f"lapp{i}", .335 * s, .30 * s, .40)                     # noqa: E731
SAPA, GLANS, LIM, FARG = ("sapa", "gul", "brun"), ("glans", "bla", "creme"), ("lim", "creme", "rod"), ("farg", "creme", "svart")


def forrad(): hylla(LANG, [K(1), K(1), K(2), K(0), L(2)], [rullar(5, 3, (5, 5, 3)), K(2), ris(0, 5), stapel(ris(0, 4))], [flaskor(4, 2, *SAPA), dunk(), K(1, .27), rullar(3, 2, (3, 2)), L(2, .9)], [K(1, .27), stapel(K(2, .25), K(2, .25)), L(1)])
def stad(): hylla(KORT, [dunk(), dunk(), K(2), K(1, .27)], [flaskor(5, 2, *SAPA), flaskor(4, 2, *GLANS, r=.033, h=.25), rullar(4, 3, (4, 3))], [rullar(6, 3, (6, 6, 4)), back("bla", i_askar("blad"))], [K(1, .27), K(2, .25)])
def papper(): hylla(LANG, [K(0), K(0), stapel(ris(0, 6)), ris(1, 5), ris(0, 3)], [trave(0, 11), trave(0, 7), trave(4, 12), trave(7, 9), bunt(4), askar("krita", (4, 3, 2))], [bocker(3, 20, luta=2), trave(9, 6), askar("pennor", (3, 3)), back("gron", i_askar("krita"))], [L(0), K(0, .27), L(4, .85), bunt(3)])
def arkivet(): hylla(LANG, [arkiv((1, 1, 2, 2, 0)), L(0), L(0), L(4)], [parmar((2, 2, 5, 7, 2, 7)), parmar((3, 4, 6), True), arkiv((1, 2)), bunt(5)], [parmar((0, 0, 1, 1, 5), True), K(0, .27), ris(1, 3), arkiv((0, 0))], [L(1), L(1, .9), L(3), K(1, .26)])
def bockerna(): hylla(LANG, [trave(2, 13), trave(2, 9), trave(5, 14), trave(5, 14), trave(8, 8), K(0)], [bocker(11, 24, luta=3), trave(10, 7), parmar((0, 1, 1), True)], [parmar((0, 0, 0, 1, 1)), bocker(40, 20, 9, luta=2), bunt(3), askar("pennor", (2, 2, 1))], [K(0, .27), L(4), trave(3, 10), L(2, .9)])
def scen(): hylla(LANG, [L(3), L(3), K(2), L(1)], [L(1, .95), L(3, .95), back("rod", i_flaskor), parmar((6, 7), True)], [L(4, .85), bocker(60, 14, 11, luta=2), rullar(3, 2, (3, 3)), arkiv((0, 1, 2)), ris(1, 2)], [L(3), stapel(L(1, .8), L(2, .7)), K(1, .26)])
def bild(): hylla(LANG, [stapel(ris(1, 6)), ris(1, 4), K(0), L(0), dunk()], [flaskor(7, 2, *FARG, r=.034, h=.19), back("gul", i_flaskor), bunt(5), askar("krita", (3, 3, 3, 1))], [back("bla", i_askar("pennor")), flaskor(5, 2, *LIM, r=.030, h=.17), trave(6, 8), askar("krita", (2, 2)), parmar((3, 4, 7), True)], [L(4), K(0, .27), L(3, .9), bunt(2)])


HYLLOR = {"Forrad": (forrad, "Long"), "Stad": (stad, "Short"), "Papper": (papper, "Long"), "Arkiv": (arkivet, "Long"), "Bocker": (bockerna, "Long"), "Scen": (scen, "Long"), "Bild": (bild, "Long")}
