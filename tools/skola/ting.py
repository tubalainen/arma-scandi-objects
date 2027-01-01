r"""Skolans småsaker som måste tåla en närbild: skor, symaskin, skrynkligt papper, saxar, trådrullar. Används av mobler.py; ytorna ligger i plaggatlasen (klader\atlas.py)."""
from pathlib import Path
import numpy as np
import form
from form import *  # noqa: F401,F403
S_ = 4096
RUTOR = {"lack": (2540, 3450, 340, 200), "gummi": (2540, 3670, 160, 90), "krom": (2720, 3670, 160, 90), "duk": (2720, 3920, 140, 140), "etikett": (2540, 3780, 160, 90), "kemi": (2720, 3780, 160, 90), "penn": (2100, 1400, 480, 260), **{f"sko{i}": (2900, 3440 + i * 218, 1186, 206) for i in range(3)}}


def nat(P, UV, r, ut=None, sluten=False, mat="skolplagg"):
    """Slät yta av ett rutnät P[i][j]; UV 0-1 i rutan r. ut = riktning eller punkt innanför (ytan vänder sig bort från punkten)."""
    P = np.asarray(P, float); m, n = P.shape[:2]; T_ = P[1:, :-1] - P[:-1, :-1]; du = np.zeros_like(P); dv = np.zeros_like(P); du[1:-1] = P[2:] - P[:-2]; du[0], du[-1] = P[1] - P[0], P[-1] - P[-2]; dv[:, 1:-1] = P[:, 2:] - P[:, :-2]; dv[:, 0], dv[:, -1] = P[:, 1] - P[:, 0], P[:, -1] - P[:, -2]
    if sluten: dv[:, 0] = dv[:, -1] = P[:, 1] - P[:, -2]
    N = np.cross(du, dv); l = np.linalg.norm(N, axis=-1, keepdims=True); N = np.where(l > 1e-12, N / np.maximum(l, 1e-12), 0); c = np.asarray(ut, float) if ut is not None else P.reshape(-1, 3).mean(0); s = np.sign((N * (P - c)).sum(-1).sum()) or 1; N = N * s; x, y, w, h = RUTOR[r]; X = T[-1]; R3 = X.to_3x3().normalized()
    g = (P.reshape(-1, 3).mean(0) - c); g = g / max(np.linalg.norm(g), 1e-9); N[np.linalg.norm(N, axis=-1) < .5] = g if np.linalg.norm(g) > .5 else (0, 0, 1)
    uv = lambda a: ((x + min(max(a[0], 0), 1) * w) / S_, 1 - (y + (1 - min(max(a[1], 0), 1)) * h) / S_)       # noqa: E731
    for i in range(m - 1):
        for j in range(n - 1):
            for K in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))):
                p = [Vector(P[k]) for k in K]; f = (p[1] - p[0]).cross(p[2] - p[0])
                if f.length < 1e-11: continue
                K = K if f.dot(Vector(sum(N[k] for k in K))) > 0 else K[::-1]; q = [X @ Vector(P[k]) for k in K]; f = (q[1] - q[0]).cross(q[2] - q[0]); form.MOD.fardiga.append(([form.E(v) for v in q], [uv(UV(*(np.array(k) / (m - 1, n - 1)))) for k in K], form.E(f.normalized()), form.MN(mat), (form.LOD,), [form.E(R3 @ Vector(N[k])) for k in K]))


def sko(x, y, z, sort=0, rz=0, sida=1, l=.272):
    """En låg gympasko (sort 0-1) eller känga (2): formad ovandel, gummisula, plös, snören och mörk insida. Tån mot +y."""
    lo = form.LOD; n, m, hog = (36, 20, 12)[lo], (7, 4, 3)[lo], .030 * (sort == 2)
    def B(t, k=1.):
        s = (1 - np.cos(t * 2 * np.pi)) / 2; v = 1 if t <= .5 else -1; e = np.sqrt(max(0, 1 - (2 * s - 1) ** 2)) ** .72; w = np.interp(s, [0, .15, .4, .72, 1], [.031, .034, .032, .046, .040]) * e; return np.array([v * w * k + sida * .010 * np.sin(np.pi * s) * s, (s - .5) * l * k, 0.])
    def O(t):
        s = (1 - np.cos(t * 2 * np.pi)) / 2; v = 1 if t <= .5 else -1; e = np.sqrt(max(0, 1 - (2 * s - 1) ** 2)); return np.array([v * .0255 * e + sida * .002, (.055 + .50 * s - .5) * l, .070 + hog + .010 * (2 * s - 1) ** 2 + .008 * s])
    def yta_(t, q):
        a = B(t, .985) + (0, 0, .024); o = O(t); s = (1 - np.cos(t * 2 * np.pi)) / 2; c = B(t, .985 if s < .5 else .93) * (1, 1, 0) + (0, 0, .062 + hog * (1 - s) - .012 * s); return a * (1 - q) ** 2 + c * 2 * q * (1 - q) + o * q * q
    ts, r = np.linspace(0, 1, n + 1), f"sko{sort}"; mitt = (0, 0, .03)
    with at(x, y, z, rz=rz):
        nat([[yta_(t, q) for t in ts] for q in np.linspace(0, 1, m + 1)], lambda a, b: (b, .24 + .74 * a), r, mitt, True)
        su = [(1.00, .002), (1.035, .006), (1.045, .018), (1.02, .026), (.985, .0265)][:: 1 if lo == 0 else 2]; nat([[B(t, k) + (0, 0, h + .012 * max(0, (1 - np.cos(t * 2 * np.pi)) / 2 - .8)) for t in ts] for k, h in su], lambda a, b: (b, .01 + .21 * a), r, mitt, True)
        nat([[O(t) * (1, 1, 1) * (1 - q * .10, 1 - q * .02, 1) - (0, 0, q * .045 * (1 + hog * 12)) for t in ts] for q in (0, 1)], lambda a, b: (b, a), "duk", None, True)          # insidan
        nat([[np.array([O(t)[0] * k, (O(t)[1] + .22 * l) * k - .22 * l, .034 if k < 1 else .036]) for t in ts] for k in (.02, 1.)], lambda a, b: (b, a), "duk", (0, 0, -1), True)
        if lo < 2:                                                                       # plösen sticker upp ur öppningen
            o = O(.5); nat([[o + (u * .021, -.004 - .010 * q - .002 * u * u, .001 + .026 * q - .007 * u * u) for u in np.linspace(-1, 1, 5)] for q in (0, .5, 1)], lambda a, b: (.46 + .08 * b, .62 + .3 * a), r, (0, .05, .04)), nat([[o + (u * .021, -.0065 - .010 * q - .002 * u * u, .001 + .026 * q - .007 * u * u) for u in np.linspace(-1, 1, 5)] for q in (0, 1)], lambda a, b: (b, a), "duk", (0, .3, .06))
        if lo == 0:
            f = ("farg:ljusgra", "farg:ljusgra", "farg:brun")[sort]
            for i in range(5):
                q = .60 + .085 * i; a, b, c = yta_(.5 - .085, q), yta_(.5 + .085, q), yta_(.5, q); ror([tuple(a + (0, 0, .0005)), tuple(c + (0, 0, .0034)), tuple(b + (0, 0, .0005))], .0021, f, 4, .3)
            c = yta_(.5, .95) + (0, 0, .005)
            for v in (-1, 1): ror([tuple(c), tuple(c + (v * .016, .012, .006)), tuple(c + (v * .031, .010, -.004)), tuple(c + (v * .020, -.002, -.001)), tuple(c)], .0016, f, 4, .5), ror([tuple(c), tuple(c + (v * .014, .020, -.002)), tuple(c + (v * .024, .034, -.014))], .0016, f, 4, .4)


def skopar(x, y, z, sort, rz=0):
    """Ett par, ställt lite slarvigt."""
    e = form.MOD.rnd.random(); sko(x - .052, y, z, sort, rz + 3 - 5 * e, -1), sko(x + .055, y - .012 + .03 * e, z, sort, rz - 4 + 7 * e, 1)


def rund_ruta(hy, hz, r, n):
    P = []
    for k in range(4):
        for i in range(n): a = np.pi / 2 * (k + i / (n - 1 or 1)); P.append((np.cos(a) * r + (hy - r) * (1 if k in (0, 3) else -1), np.sin(a) * r + (hz - r) * (1 if k < 2 else -1)))
    return P + P[:1]


def skrov(S, r, ruta_="lack", ax=0):
    """Kropp av rundade tvärsnitt (läge, y, z, halv y, halv z, radie) längs x, med välvda ändar."""
    n = (5, 3, 2)[form.LOD]; A, Z = S[0], S[-1]; S = [(A[0] + .5 * A[5], *A[1:3], A[3] - A[5], A[4] - A[5], 0), *([(A[0] + .15 * A[5], *A[1:3], A[3] - .4 * A[5], A[4] - .4 * A[5], .6 * A[5])] if form.LOD < 2 else []), (A[0] + A[5], *A[1:]), *S[1:-1], (Z[0] - Z[5], *Z[1:]), *([(Z[0] - .15 * Z[5], *Z[1:3], Z[3] - .4 * Z[5], Z[4] - .4 * Z[5], .6 * Z[5])] if form.LOD < 2 else []), (Z[0] - .5 * Z[5], *Z[1:3], Z[3] - Z[5], Z[4] - Z[5], 0)]
    S[0], S[-1] = (A[0], *S[0][1:]), (Z[0], *S[-1][1:]); G = [[(q[0], q[1] + a, q[2] + b) for a, b in rund_ruta(q[3], q[4], max(q[5], .0002), n)] for q in S]; nat(G, lambda a, b: (a, b), ruta_, None, True)
    for g in (G[0], G[-1]): c = np.mean(g[:-1], 0); nat([[c] * len(g), g], lambda a, b: (.5 + .1 * a, b), ruta_, np.mean([np.mean(k[:-1], 0) for k in G], 0), True)


def symaskin(x, y, z):
    """Symaskin av skolmodell från 80-talet: gjuten kropp i ett stycke, huvud, pelare, frambräde, ratt, reglage, tråd och pressarfot."""
    g, st = "farg:morkgra", "stal"
    with at(x, y, z):
        skrov([(-.205, 0, .034, .088, .032, .010), (.205, 0, .034, .088, .032, .010)], 0)
        skrov([(-.192, 0, .236, .046, .074, .018), (-.150, 0, .234, .050, .080, .020), (-.108, 0, .244, .050, .068, .020), (-.088, 0, .266, .049, .044, .020), (.070, 0, .266, .050, .045, .020), (.092, 0, .238, .053, .073, .020), (.108, 0, .186, .056, .126, .020), (.192, 0, .183, .056, .128, .018)], 0)
        lada(-.200, -.105, -.080, .062, .0655, .0668, st, 0), cyl(-.150, -.004, .0668, .0674, .013, g, 14), cyl(-.150, 0, .092, .160, .0036, st, 8), cyl(-.158, .012, .110, .162, .0036, st, 8), ror([(-.150, 0, .092), (-.150, 0, .0675)], .0011, st, 5, r1=.0004)
        lada(-.160, -.152, -.026, .012, .0685, .0705, st, .0008), lada(-.146, -.138, -.026, .012, .0685, .0705, st, .0008), lada(-.160, -.138, .004, .016, .0700, .094, st, .001)                # pressarfoten, två tår
        for x1, r_, b in ((.192, .034, .014), (.206, .029, .012)):
            with at(x1, 0, .242, ry=90): cyl(0, 0, 0, b, r_, g, 28)
        for i in range(9 if form.LOD == 0 else 0): ror([(.207, .030 * cos(i * .698), .242 + .030 * sin(i * .698)), (.217, .030 * cos(i * .698), .242 + .030 * sin(i * .698))], .0022, g, 5)
        for v in (-.057,):                                                                # reglagen på framsidan
            for zz, r_ in ((.262, .021), (.205, .017)):
                with at(.146, v, zz, rx=90): cyl(0, 0, -.001, .010, r_, g, 24), lada(-.0015, .0015, .002, r_ - .003, .010, .0112, "farg:ljusgra", 0)
            nat([[(-.060 + .11 * a, v + .0062, .252 + .024 * b) for b in (0, 1)] for a in (0, 1)], lambda a, b: (a, b), "etikett", (0, 1, .26)), lada(.128, .164, v - .004, v + .002, .115, .150, g, .001), lada(.142, .150, v - .009, v - .003, .126, .134, st, .001)
        ror([(-.128, -.050, .262), (-.128, -.062, .262)], .010, st, 16), ror([(-.128, -.056, .262), (-.128, -.066, .262)], .0125, g, 16)
        for px, fa in ((.030, "rod"), (.066, None)):                                       # trådrullar på pinnar
            cyl(px, .012, .308, .372, .0018, st, 6)
            if fa: cyl(px, .012, .312, .316, .0125, "farg:creme", 18), cyl(px, .012, .316, .350, .0105, "farg:" + fa, 18, .002), cyl(px, .012, .350, .354, .0125, "farg:creme", 18)
        if form.LOD < 2: ror([(.030, .002, .338), (-.060, -.010, .313), (-.126, -.040, .311), (-.128, -.066, .270), (-.150, -.049, .205), (-.150, -.004, .098)], .0006, "farg:rod", 4), ror([(.20, .05, .03), (.235, .08, .012), (.255, .16, .006), (.255, .206, .005), (.255, .212, -.03), (.25, .205, -.36), (.25, .13, -.64), (.25, .13, -.66)], .0034, "farg:svart", 6, .03), cyl(.25, .13, -.6798, -.655, .019, "farg:svart", 16, .003), [cyl(.25 - k * .055, .13, -.6798, -.6785, .018, "farg:ljusgra", 14, 0) for k in (1, 2)]


def saxar(x, y, z, rz=0):
    """Tygsax: två skänklar som korsas, ögon med olika form."""
    with at(x, y, z, rz=rz):
        for s in (-1, 1):
            with at(0, 0, .002 + .0016 * (s > 0), rz=s * 7): profil_ = [(-.006 * s, -.004), (.004 * s, -.004), (.0045 * s, .040), (.0005 * s, .108), (-.003 * s, .040)]; platta(profil_ if s > 0 else profil_[::-1], 0, .0016, "stal", .0004), ror([(0, 0, .001), (-.010 * s, -.022, .003), (-.026 * s, -.030, .003), (-.032 * s, -.056, .003), (-.018 * s, -.078, .003), (-.004 * s, -.058, .003), (-.006 * s, -.030, .003), (0, 0, .001)], .0038, "farg:svart", 6, .3)
        cyl(0, 0, .003, .0062, .0035, "stal", 10)


def pappersboll(x, y, z, r, fro, ruta_=None):
    """Hopknycklat papper: skarpa veck, varje fält en egen yta med riktig papperstextur."""
    import bmesh, json
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=(3, 2, 1)[form.LOD], radius=1); q = np.random.default_rng(fro); D = q.normal(size=(16, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; d = q.uniform(.68, 1.02, 16); K = json.loads((Path(__file__).with_name("klader") / "bok.json").read_text())["rutor"][ruta_ or "skrivet"]; X = T[-1]
    for v in b.verts: p = np.array(v.co); k = D @ p; t = np.min(np.where(k > .15, d / np.maximum(k, .15), 9)); v.co = Vector(p * min(t, 1.15) * r * (1 + .07 * np.sin(p @ D[0] * 13) * np.sin(p @ D[1] * 11)))
    for f in b.faces: P = [X @ (v.co + Vector((x, y, z))) for v in f.verts]; n = (P[1] - P[0]).cross(P[2] - P[0]).normalized(); form.MOD.fardiga.append(([form.E(v) for v in P], [(K[0] + (K[2] - K[0]) * (.5 + .42 * v.co.x / r / 1.2), K[1] + (K[3] - K[1]) * (.5 + .42 * v.co.z / r / 1.2)) for v in f.verts], form.E(n), form.MN("skolbok"), (form.LOD,), [form.E(n)] * 3))
    b.free()


def kantinlock(x, y, z, w, d, rz=0):
    """Rostfritt lock på värmekantin: fals, upphöjd mitt med rundad kant, bygelhandtag."""
    with at(x, y, z, rz=rz):
        platta(runda(w, d, .022, k=4), 0, .006, "stal", .002), platta(runda(w - .034, d - .034, .030, k=4), .005, .026, "stal", .009), platta(runda(w - .080, d - .080, .030, k=4), .025, .030, "stal", .003)
        ror([(-.045, 0, .028), (-.045, 0, .052), (.045, 0, .052), (.045, 0, .028)], .0042, "farg:svart", 8, .012)


def hammare(x, y, z, rz=0):
    """Snickarhammare: smidet huvud med rund bana och kilformad pen, ovalt skaft som smalnar mot huvudet."""
    with at(x, y, z + .0145, rz=rz):
        ror([(-.21, 0, 0), (-.08, 0, -.001), (.0, 0, .0), (.095, 0, 0), (.135, 0, 0)], .0135, "bjork", 10, .02, ovalt=.72, r1=.0095)
        ror([(.122, .012, 0), (.122, .036, 0)], .0100, "stal", 14), ror([(.122, .034, 0), (.122, .050, 0)], .0140, "stal", 18), ror([(.122, .050, 0), (.122, .0525, 0)], .0140, "stal", 18, r1=.0120), lada(.1105, .1335, -.016, .016, -.0125, .0125, "stal", .003)
        with at(.122, -.014, 0): P = [(-.0115, 0), (.0115, 0), (.0035, -.046), (-.0035, -.046)]; platta(P[::-1], -.0125, .0125, "stal", .002)


def klubba(x, y, z, rz=0):
    """Träklubba: tungt fasat huvud, runt skaft."""
    with at(x, y, z + .036, rz=rz): lada(-.035, .035, -.062, .062, -.036, .036, "bjork", .007, adr=1), ror([(.03, 0, 0), (.13, 0, -.006), (.25, 0, -.018)], .0125, "bjork", 12, .02, r1=.0155)


def handsag(x, y, z, rz=0):
    """Handsåg: avsmalnande blad med tänder, trähandtag med grepphål, tre bultar."""
    with at(x, y, z, rz=rz):
        n = (46, 16, 0)[form.LOD]; T_ = [(.02 + .44 * (k / 2) / n, -.052 + .012 * k / 2 / n + (.0032 if k % 2 else 0)) for k in range(2 * n + 1)] if n else [(.02, -.052), (.46, -.040)]
        platta([*T_, (.462, -.002), (.440, .006), (.02, .056)], .0088, .0100, "stal", 0)
        ror([(.030, -.036, .0095), (.018, .040, .0095), (-.030, .052, .0095), (-.075, .034, .0095), (-.066, .008, .0095), (-.072, -.024, .0095), (-.060, -.050, .0095), (-.018, -.046, .0095), (.030, -.036, .0095)], .0125, "farg:brun", 10, .018, ovalt=.76)
        platta(runda(.044, .085, .012, cx=.030, cy=.002, k=3), .0015, .0175, "farg:brun", .003)
        for a, b in ((.030, .030), (.036, .002), (.030, -.026)): cyl(a, b, .0165, .0187, .0055, "stal", 12)


def brannare(x, y, z):
    """Bunsenbrännare med luftring, kran och gasslang."""
    with at(x, y, z):
        svarv([(.042, 0), (.042, .006), (.036, .012), (.014, .018), (.011, .030)], "farg:morkgra", 26), cyl(0, 0, .028, .046, .0088, "stal", 16), cyl(0, 0, .046, .064, .0105, "stal", 18), svarv([(.0068, .064), (.0068, .148), (.0078, .149), (.0078, .154), (.0055, .154), (.0055, .10)], "stal", 16)
        cyl(.0096, 0, .051, .058, .0030, "farg:svart", 8), ror([(-.008, 0, .024), (-.034, 0, .024)], .0040, "stal", 8), ror([(-.022, 0, .034), (-.022, 0, .024)], .0030, "stal", 6), lada(-.030, -.014, -.002, .002, .033, .037, "farg:rod", .001)
        ror([(-.030, 0, .024), (-.075, .012, .018), (-.115, .070, .0065), (-.09, .150, .0065), (-.13, .20, .0065)], .0058, "farg:orange", 10, .04)


def trefot(x, y, z):
    """Trefot med keramiknät."""
    with at(x, y, z):
        R_ = [(.052 * cos(a * .5236), .052 * sin(a * .5236), .150) for a in range(13)]; ror(R_, .0034, "farg:morkgra", 6)
        for a in (.4, 2.494, 4.589): ror([(.052 * cos(a), .052 * sin(a), .150), (.066 * cos(a), .066 * sin(a), .002)], .0036, "farg:morkgra", 6)
        with at(0, 0, .1545, rz=17): platta(runda(.125, .125, .004, k=2), 0, .0014, "stal", 0), platta(rund(.040), .0013, .0026, "farg:ljusgra", 0)


def kemflaska(x, y, z, k=0, s=1.):
    """Brun kemikalieflaska med skruvlock och tryckt etikett."""
    with at(x, y, z, s=s, rz=20 - 45 * k):
        svarv([(0, .001), (.027, 0), (.0295, .004), (.0295, .088), (.026, .101), (.0125, .112), (.0125, .120)], "farg:brun", 26), cyl(0, 0, .117, .138, .0158, "farg:svart", 22, .002)
        nat([[(.0299 * np.sin(a), -.0299 * np.cos(a), q) for a in np.linspace(-1.05, 1.05, (10, 6, 3)[form.LOD])] for q in (.022, .074)], lambda a, b: (b, a), "kemi", (0, 0, .05))


def pennfodral(x, y, z, rz=0):
    """Mjukt pennfodral av nylon: rund säck som sjunkit ihop, platta sydda ändar, dragkedja längs ryggen med löpare och tamp."""
    n, m = ((22, 26), (12, 14), (6, 8))[form.LOD]; f = form.MOD.rnd.random() * 6
    with at(x, y, z, rz=rz):
        G = []
        for i in range(n + 1):
            s = i / n; e = max(0., 1 - abs(2 * s - 1) ** 5) ** .5; b, h = .034 * (.72 + .28 * e) * (1 + .05 * np.sin(s * 9 + f)), .0225 * (.10 + .90 * e) * (1 + .09 * np.sin(s * 13 + f * 2)); rad = []
            for j in range(m + 1):
                a = 2 * np.pi * j / m - np.pi / 2; c_, s_ = np.cos(a), np.sin(a); v = b * np.sign(c_) * abs(c_) ** .85; q = h * (1 + np.sign(s_) * abs(s_) ** .8); q += .0016 * np.sin(s * 31 + 2 * a + f) * e * (s_ > -.6) - .0035 * e * np.exp(-((v - .004) / .010) ** 2) * (s_ > 0) * (np.sin(s * 6 + f) > .2); rad.append(((s - .5) * .215, v + .004 * np.sin(s * 5 + f), max(.0004, q)))
            G.append(rad)
        nat(G, lambda a, b: (a, b), "penn", None, True)
        for g in (G[0], G[-1]): c = np.mean(g[:-1], 0); nat([[c] * len(g), g], lambda a, b: (.02 + .02 * a, .2 + .1 * b), "penn", (0, 0, .015), True)
        if form.LOD < 2: k = int(n * .82); t = G[k][m // 2]; ror([tuple(np.array(t) + (0, 0, .0005)), tuple(np.array(t) + (.012, .002, .0035)), tuple(np.array(t) + (.027, .005, .001))], .0017, "stal", 6, .3)
