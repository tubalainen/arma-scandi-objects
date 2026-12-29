r"""Etapp 1: midsommarstången, rabatterna och urnornas växter. Allt grönt vajar (vaxtbas.py).

    blender.exe -b --factory-startup --python tools\miljo\vaxter.py -- <fbx-mapp> <mats.json> <ut_vaxter.json> [delar]"""
import math, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fontan as F  # noqa: E402
from fontan import M, ALL, L0, L01, TILE, GM, sin, cos, pi, Vector, mid, kurva, ror, svarv, yta, cylkol, mo  # noqa: E402
from torget import kula, lada  # noqa: E402
import vaxtbas as X  # noqa: E402
from vaxtbas import V, UPP, kort, stjalk, kupol, L1, L2, L12  # noqa: E402
mo.coplanar = lambda *a, **q: []                                            # växtkort korsar varandra med flit


# ---------------------------------------------------------------- stenar och jord
def knol(m, c, R, rng, mat, lods=ALL, varv=((10, 6), (7, 4), (5, 3)), ojamn=.16, vrid=0., kantig=0.):
    """Rundad ojämn sten: R = (x, y, z)-halvaxlar."""
    f = [(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized(), rng.uniform(2, 5), rng.uniform(0, 6)) for _ in range(5)]
    cc, ss, c = cos(vrid), sin(vrid), Vector(c)

    def P(u, v):
        d = Vector((sin(v) * sin(u), cos(v), sin(v) * cos(u)))
        if kantig:                                                          # mot en låda
            k = max(abs(d.x), abs(d.y), abs(d.z))
            d = d * (1 - kantig) + d / k * kantig * .82
        g = 1 + ojamn * sum(math.sin(d.dot(a) * b + e) for a, b, e in f) / 3
        q = Vector((d.x * R[0], d.y * R[1], d.z * R[2])) * g
        return c + Vector((q.x * cc + q.z * ss, q.y, -q.x * ss + q.z * cc))
    for l in lods:
        nu, nv = varv[l]
        G = [[P(2 * pi * i / nu, max(1e-3, min(pi - 1e-3, pi * j / nv))) for i in range(nu)] for j in range(nv + 1)]
        N = [[Vector((0, 0, 0)) for _ in g] for g in G]                     # formens egna normaler: runda övergångar, inga platta fläckar
        for j in range(nv):
            for i in range(nu):
                k = (i + 1) % nu
                g = (G[j + 1][k] - G[j][i]).cross(G[j][k] - G[j + 1][i])
                g = g if g.dot(G[j][i] + G[j + 1][k] - 2 * c) > 0 else -g
                for a, b in ((j, i), (j, k), (j + 1, k), (j + 1, i)):
                    N[a][b] += g
        for j in (0, nv):                                                   # polerna är en enda punkt
            t = sum(N[j], Vector((0, 0, 0)))
            N[j] = [t] * nu
        N = [[p.normalized() for p in g] for g in N]
        for j in range(nv):
            for i in range(nu):
                k = (i + 1) % nu
                Q, n = [G[j][i], G[j][k], G[j + 1][k], G[j + 1][i]], [N[j][i], N[j][k], N[j + 1][k], N[j + 1][i]]
                if j == 0:
                    Q, n = Q[1:], n[1:]
                elif j == nv - 1:
                    Q, n = Q[:3], n[:3]
                mn = (Q[1] - Q[0]).cross(Q[2] - Q[0]) + ((Q[2] - Q[0]).cross(Q[3] - Q[0]) if len(Q) > 3 else Vector((0, 0, 0)))      # kartan läggs från den sida ytan vetter åt, annars dras den ut
                ax = max(range(3), key=lambda e: abs(mn[e]) * (1.15 if e == 1 else 1))
                U = [((q.z, q.y), (q.x, q.z), (q.x, q.y))[ax] for q in Q]
                U = [((a + f[0][2]) / TILE, (b + f[1][2]) / TILE) for a, b in U]      # varje sten får sin egen bit av kartan
                m.face([tuple(q) for q in Q], U, tuple(sum(n, Vector((0, 0, 0))).normalized()), mat, (l,), [tuple(q) for q in n])


# ---------------------------------------------------------------- midsommarstången
TOPP, ARM, HL, KR = 9.0, 6.75, 1.62, .47
rad = lambda y: .076 - .040 * max(0, y) / TOPP
krok = lambda y: (.020 * sin(y * .75 + .4) - .008, .016 * sin(y * .6 + 2))    # stången är aldrig spikrak


def lov(m, fot, langs, ut, h, ruta, w, lods, b=None, boj=0., seg=1, vik=0., mjuk=.55, mot=UPP):
    """Kort för lövet. I nivå 2 finns färre kort, så där är de större och plana: annars glesnar stången när spelet byter nivå."""
    kort(m, fot, langs, ut, h, ruta, w, tuple(l for l in lods if l < 2), b, boj, seg, vik, mjuk, mot)
    if 2 in lods:
        e = Vector(langs).normalized()
        kort(m, Vector(fot) - e * h * .14, langs, ut, h * 1.28, ruta, w, L2, b and b * 1.28, boj, 1, 0, mjuk, mot)


def lovat(m, vag, tj, n, rng, w=1., storlek=1., slut=0.):
    """Klär en väg (punktlista) med björkris: täta lager som ligger längs vägen och spretar ojämnt."""
    vag = [Vector(p) for p in vag]
    d = [0.]
    for a, b in zip(vag, vag[1:]):
        d.append(d[-1] + (b - a).length)

    def vid(s):
        k = max(i for i in range(len(d) - 1) if d[i] <= s)
        t = (vag[k + 1] - vag[k]).normalized()
        return vag[k] + t * (s - d[k]), t
    puckel = [rng.uniform(.72, 1.35) for _ in range(int(d[-1] / .45) + 3)]    # buntarna: tjockt och tunt om vartannat
    inre = round(d[-1] * 72 * (1 if storlek > .8 else 1.1))
    for i in range(inre):                                                   # innersta lagret: ris som ligger tätt an och döljer virket
        p, t = vid(d[-1] * ((i * .7548777 + .3) % 1))
        u = t.orthogonal().normalized()
        a = 2 * pi * (i * .5698403 % 1) + rng.uniform(-.25, .25)            # R2-följden: jämnt över både höjd och varv, ingen bar remsa
        ut, L = u * cos(a) + t.cross(u) * sin(a), rng.uniform(.30, .44) * storlek
        rakt = t if i % 3 or slut else -t
        lov(m, p + ut * tj * rng.uniform(.95, 1.08) - rakt * L * .5, rakt + t.cross(ut) * rng.uniform(-.45, .45), ut, L, rng.choice(X.KVIST), (0, .12 * w), (0, 1, 2) if i % 5 in (0, 1) else L01 if i % 5 < 3 else L0, L * .60, -.02, 1, .16, .15, ut)
    for i in range(n):
        s = d[-1] * ((i * .618034) % 1)
        p, t = vid(s)
        k = s / .45
        tjock = puckel[int(k)] * (1 - k % 1) + puckel[int(k) + 1] * (k % 1)
        u = t.orthogonal().normalized()
        u2 = t.cross(u)
        a = rng.uniform(0, 2 * pi)
        ut = u * cos(a) + u2 * sin(a)
        sid = t.cross(ut)
        lod = ALL if i < n * .45 else L01 if i < n * .60 else L0
        typ = rng.random()
        rakt = t if rng.random() < .72 or slut else -t
        if typ < .56:                                                       # långa kvistar som binds fast längs stången
            L = rng.uniform(.40, .62) * storlek
            e = rakt + ut * rng.uniform(.04, .30) * tjock + sid * rng.uniform(-.35, .35)
            lov(m, p + ut * tj * rng.uniform(.75, 1.15) * tjock - rakt * L * .4, e, ut + sid * rng.uniform(-.5, .5), L, rng.choice(X.KVIST), (0, rng.uniform(.25, .6) * w), lod, None, rng.uniform(.02, .22), 2, .10, .30, ut)
        elif typ < .82:                                                     # tofsar som spretar
            L = rng.uniform(.11, .19) * storlek
            e = ut * rng.uniform(.5, 1.2) + rakt * rng.uniform(-.1, 1) + sid * rng.uniform(-.8, .8) - UPP * .15
            lov(m, p + ut * tj * tjock * .7, e, sid * rng.choice((-1, 1)) + ut * rng.uniform(0, .8), L, rng.choice(X.TOFS), (0, .8 * w), lod, None, .1, 1, .08, .35, ut)
        else:
            L = rng.uniform(.26, .40) * storlek
            e = rakt + ut * rng.uniform(.25, .75) + sid * rng.uniform(-.5, .5)
            lov(m, p + ut * tj * .5 * tjock, e, ut + sid * rng.uniform(-1, 1), L, rng.choice(X.RIS), (0, .9 * w), lod, None, .18, 2, .08, .35, ut)


BLOM = []                                                                   # alla blommor på stången: (plats, riktning, sort), för avståndsnivån


def langt_bort(m, H, arm, rep, kransar):
    """Fjärde nivån, under 2 000 trianglar: få och större löv, en ruta per blomma i samma färg och på samma plats. Egna slumptal, så att de andra nivåerna inte ändras."""
    rng, L3 = random.Random(9), (3,)
    A = [arm(-HL + 2 * HL * i / 4) for i in range(5)]
    R = [[pt(2 * pi * i / 24) for i in range(25)] for pt, _ in kransar]    # rör tar varannan punkt
    ror(m, H, lambda t: .125 - .03 * t, "StangSkugga", L3, (4,) * 4)      # kärnorna är tjocka: de ersätter det inre lövet
    ror(m, A, lambda t: .080, "StangSkugga", L3, (3,) * 4)
    for P in rep:
        ror(m, [tuple(p) for p in P], lambda t: .050, "StangSkugga", L3, (3,) * 4)
    for r in R:
        ror(m, r, lambda t: .056, "StangSkugga", L3, (3,) * 4)
    for i in range(6):
        a = 2 * pi * i / 6
        knol(m, (sin(a) * .30, .03, cos(a) * .30), (.14, .10, .11), rng, "RabattSten", L3, ((4, 3),) * 4, vrid=a)
    for vag, tj, n, L0_, hojd in ((H, .100, 206, .56, .8), (A, .070, 60, .48, .8), *((P, .045, 40, .39, 1.) for P in rep), *((r, .050, 44, .31, .9) for r in R)):
        vag = [Vector(p) for p in vag]
        d = [0.]
        for a, b in zip(vag, vag[1:]):
            d.append(d[-1] + (b - a).length)
        for i in range(n):
            s = d[-1] * ((i * .7548777 + .3) % 1)
            k = max(j for j in range(len(d) - 1) if d[j] <= s)
            t = (vag[k + 1] - vag[k]).normalized()
            u = t.orthogonal().normalized()
            a = 2 * pi * (i * .5698403 % 1)
            ut = u * cos(a) + t.cross(u) * sin(a)
            L = L0_ * rng.uniform(.8, 1.15)
            e = t * rng.choice((1, 1, -1)) + ut * rng.uniform(.0, .30) + t.cross(ut) * rng.uniform(-.3, .3)
            kort(m, vag[k] + t * (s - d[k]) + ut * tj * rng.uniform(1.0, 1.9) - e.normalized() * L * .5, e, ut, L, rng.choice(X.KVIST), (0, .4 * hojd), L3, L * .52, .04, 1, 0, .2, ut)
    for i, (p, e, typ) in enumerate(BLOM):
        if i % 5 < 2:                                                       # två av fem är kvar, så varje fläck är större: samma mängd färg på håll
            flack(m, p, e, typ, L3)


# täckt fläck i blommans egen färg: (ruta, punkt i rutan, blommans radie). Bladen är genomskinliga vid kanten och tunnas ut på håll, det gör inte fläcken
FLACK = {"prast": ("krage", .5, .6, .040), "kex": ("krage", .3, .7, .044), "klint": ("klint", .5, .60, .025), "smor": ("narc", .5, .6, .026), "klover": ("aster", .5, .6, .030)}
FLACKSKALA = ((.62, -.0015, 6), (1.05, .002, 6), (1.5, .014, 5), (2.2, .026, 5))      # per nivå: storlek, läge längs blommans riktning, hörn


def flack(m, p, axel, typ, lods):
    ruta, x, y, R = FLACK[typ]
    a = Vector(axel).normalized()
    u = a.orthogonal().normalized()
    v = a.cross(u)
    H = X.EGEN[ruta][1]
    for l in lods:
        s, dy, n = FLACKSKALA[l]
        W = [2 * pi * k / n + .4 for k in range(n)]
        m.yta([tuple(Vector(p) + a * dy + (u * cos(w) + v * sin(w)) * R * s) for w in W], [X.bland(H, x + .03 * cos(w), y + .03 * sin(w)) for w in W], [tuple(a)] * n, "Blom3", [.3] * n, (l,), ut=a)


def styv_blomma(m, i0, axel, vikt=.30):
    """Hela blomman får en och samma normal, vikt och fas. Vinden flyttar varje hörn efter dem: olika värden drog isär kronbladen i spelet."""
    n = tuple(Vector(axel).normalized())
    for k in range(i0, len(m.f)):
        P, U, g, mat, lods, N = m.f[k]
        ny = X.NL([n] * len(N))
        c = N.farg[0]
        if k == i0:
            farg = (X.lin(vikt * m.skala),) + tuple(c[1:])
        ny.farg = [farg] * len(N)
        m.f[k] = (P, U, g, mat, lods, ny)


def strodd(m, p, ut, rng, w, i, tat=True):
    """En ängsblomma instucken bland löven."""
    ut = Vector(ut).normalized()
    lod = ALL if i % 3 == 0 else L01
    s = rng.random()
    a = ut + Vector((rng.uniform(-.4, .4), rng.uniform(-.1, .5), rng.uniform(-.4, .4)))
    BLOM.append((Vector(p), a, "prast" if s < .46 else "klint" if s < .78 else "klover" if s < .93 else "kex"))
    i0 = len(m.f)
    if s < .46:
        X.prastkrage(m, p, a, rng, w, lod)
    elif s < .78:
        X.blaklint(m, p, a, rng, w, lod)
    elif s < .93:
        kupol(m, p, a, rng.uniform(.038, .050), rng.choice(X.K_HUV), w, lod, .35, rng.uniform(0, 6))
    else:
        kupol(m, p, a, rng.uniform(.08, .11), X.r("VxRollika", 128, 125, 256, 269, 500), w, lod, .15, rng.uniform(0, 6))
    flack(m, p, a, BLOM[-1][2], lod)
    styv_blomma(m, i0, a)


def pynt(m, vag, r0, r1, rng, avst, n0, n1, glest=False):
    """Sommarblommor i oregelbundna klasar längs en väg och runt om den, instuckna bland löven. avst = klasarnas medelavstånd, r0..r1 = hur långt ut de sitter."""
    vag = [Vector(p) for p in vag]
    d = [0.]
    for a, b in zip(vag, vag[1:]):
        d.append(d[-1] + (b - a).length)
    SORT = (("prast", "klint", "prast"), ("kex", "klint", "klint"), ("klover", "smor", "smor"), ("prast", "smor"), ("kex", "klover", "prast"), ("klint", "klint", "smor"), ("klover", "prast", "klover"), ("prast", "klint", "klover"))
    s0, k, varv = avst * rng.uniform(.2, .8), 0, rng.uniform(0, 6)
    while s0 < d[-1]:
        sort = SORT[(k * 3 + rng.randrange(2)) % len(SORT)]
        varv += 2.4 + rng.uniform(-.7, .7)                                  # nästa klase hamnar på en annan sida
        for i in range(rng.randint(n0, n1)):
            s = min(d[-1] - .01, max(.01, s0 + rng.gauss(0, .075)))
            q = max(e for e in range(len(d) - 1) if d[e] <= s)
            t = (vag[q + 1] - vag[q]).normalized()
            u = t.orthogonal().normalized()
            f = varv + rng.gauss(0, .55)
            ut = u * cos(f) + t.cross(u) * sin(f)
            typ = rng.choice(sort) if i else sort[0]
            p = vag[q] + t * (s - d[q]) + ut * rng.uniform(r0, r1)
            e = ut + Vector((rng.uniform(-.35, .35), rng.uniform(-.05, .45), rng.uniform(-.35, .35)))
            m.fas, w, lod = rng.uniform(0, .028), rng.uniform(.45, .8), L01 if glest and i % 3 == 2 else ALL
            BLOM.append((p, e, typ))
            i0 = len(m.f)
            if typ == "prast":
                X.korg(m, p, e, rng.uniform(.034, .048), 12, "krage", "disk", .0120, w, rng, lod, .12, 1, (1, .55, .42))
            elif typ == "klint":
                X.blaklint(m, p, e, rng, w, lod, rng.uniform(1.15, 1.5))
            elif typ == "smor":
                X.smorblomma(m, p, e, rng, w, lod)
            elif typ == "klover":
                kupol(m, p, e, rng.uniform(.054, .072), rng.choice(X.K_HUV), w, lod, .40, rng.uniform(0, 6))
            else:
                kupol(m, p + ut * .012, e, rng.uniform(.075, .115), rng.choice(X.HUNDKEX), w, lod, .14, rng.uniform(0, 6))
            flack(m, p, e, typ, lod)
            styv_blomma(m, i0, e)
        s0 += avst * rng.uniform(.55, 1.5)
        k += 1


def fjarrblom(m, vag, r0, r1, rng, avst, n0, n1):
    """Täckta stjärnformade blommor i klasar längst ut i lövet, från nivå 1. Nivå 0 (nära håll) är godkänd och rörs inte."""
    vag = [Vector(p) for p in vag]
    d = [0.]
    for a, b in zip(vag, vag[1:]):
        d.append(d[-1] + (b - a).length)
    s0, k, j = avst * .5, 0, 0
    while s0 < d[-1]:
        varv, sort = k * 2.39996 + rng.uniform(-.5, .5), (("prast", "prast", "klint"), ("kex", "prast", "smor"), ("klint", "klover", "prast"), ("smor", "prast", "kex"))[k % 4]
        for i in range(rng.randint(n0, n1)):
            s = min(d[-1] - .01, max(.01, s0 + rng.gauss(0, .085)))
            q = max(e for e in range(len(d) - 1) if d[e] <= s)
            t = (vag[q + 1] - vag[q]).normalized()
            u = t.orthogonal().normalized()
            f = varv + rng.gauss(0, .55)
            ut = u * cos(f) + t.cross(u) * sin(f)
            p, e, typ = vag[q] + t * (s - d[q]) + ut * rng.uniform(r0, r1), ut + t * rng.uniform(-.3, .3), rng.choice(sort)
            ruta, x, y, R = FLACK[typ]
            a = e.normalized()
            u = a.orthogonal().normalized()
            v, H, g = a.cross(u), X.EGEN[ruta][1], rng.uniform(0, 6)
            for l, sk, n in ((1, 1.15, 10), (2, 1.5, 6), (3, 2.3, 5)):
                if l == 2 and j % 5 == 4 or l == 3 and j % 3:
                    continue
                W = [2 * pi * c / n + g for c in range(n)]
                m.yta([tuple(p + (u * cos(w) + v * sin(w)) * R * sk * (.70 if l == 1 and c % 2 else 1)) for c, w in enumerate(W)], [X.bland(H, x + .03 * cos(w), y + .03 * sin(w)) for w in W], [tuple(a)] * n, "Blom3", [.3] * n, (l,), ut=a)
            j += 1
        s0 += avst * rng.uniform(.7, 1.3)
        k += 1


def band(m, p, L, b, farg, rng, w0=.05, w1=1.):
    """Sidenband som hänger, vrider sig och är klippt snett."""
    p, v = Vector(p), rng.uniform(0, 6)
    f1, f2 = rng.uniform(3, 5), rng.uniform(0, 6)
    for l, n in ((0, 12), (1, 6), (2, 3), (3, 1)):
        G = []
        for j in range(n + 1):
            t = j / n
            a = v + 1.5 * sin(2.2 * t + f2) + .8 * t
            c = p + Vector((.05 * sin(f1 * t) * t, -L * t, .05 * sin(f1 * .8 * t + f2) * t))
            s = Vector((cos(a), 0, sin(a))) * b / 2
            G.append((c - s + UPP * .02 * (t == 1), c + s, t))
        for (a, b_, t), (c, d, q) in zip(G, G[1:]):
            H = X.EGEN[farg][1]
            nn = (b_ - a).cross(c - a).normalized()
            m.yta([tuple(z) for z in (a, b_, d, c)], [X.bland(H, x, y) for x, y in ((0, t), (1, t), (1, q), (0, q))], [tuple(nn)] * 4, "Blom3", [w0 + (w1 - w0) * z ** 1.5 for z in (t, t, q, q)], (l,))


def stang(lov):
    BLOM.clear()
    F.VARV = (14, 9, 6)
    m, rng, T = V("Midsommarstang" if lov else "Midsommarstang_Kal"), random.Random(4), "StangTra"
    m.usage, m.kanal = M.usage, V.kanal
    Y = (-1.25, -.4, 0, .5, 1, 1.8, 2.7, 3.6, 4.5, 5.4, 6.2, 7, 7.8, 8.5, TOPP)
    for a, b, mat in ((0, 3, T), (3, len(Y) - 1, "StangSkugga")) if lov else ((0, len(Y) - 1, T),):      # innanför lövet är virket mörkt
        ror(m, [(krok(max(0, y))[0], y, krok(max(0, y))[1]) for y in Y[a:b + 1]], lambda t, a=a, b=b: rad(Y[a] + (Y[b] - Y[a]) * t) * (1.02 if a else 1) * (1 + .03 * sin(40 * t) + .02 * sin(97 * t)), mat, kant=(12, 8, 5))
    T2 = "StangSkugga" if lov else T
    x0, z0 = krok(ARM)
    zb = z0 + rad(ARM) + .030
    arm = lambda x: (x + x0, ARM + .022 * sin(1.3 * x + .5) - .012 * abs(x), zb + .010 * sin(2 * x))
    ror(m, [arm(-HL + 2 * HL * i / 10) for i in range(11)], lambda t: .034 - .009 * abs(2 * t - 1), T2, kant=(9, 6, 4))
    for v0 in (.75, -.75):                                                  # korslagd surrning
        for q in range(4):
            ror(m, [(x0 + (rad(ARM) + .010) * cos(a) * 1.05, ARM + (.045 * sin(a) + .010 * (q - 1.5)) * (1 if v0 > 0 else -1), z0 + .020 + (rad(ARM) + .042) * sin(a)) for a in (2 * pi * i / 14 for i in range(15))], lambda t: .0055, "GardVidja", L01 if q % 2 else L0, (5, 3, 3))
    for i in range(4):                                                      # träkilar, inslagna mellan stången och stenarna
        a = 2 * pi * i / 4 + .5
        s, c = sin(a), cos(a)
        r0, r1, w = .078, .070 + .05 + .012 * (i % 3), .020 + .006 * (i % 2)
        P = [Vector((s * r + c * q, y, c * r - s * q)) for r, y, q in ((r0, -.22, -w), (r0, -.22, w), (r0 + .010, .15 + .05 * sin(i * 5), -w), (r0 + .010, .14 + .05 * sin(i * 5), w), (r1, .125 + .05 * sin(i * 5), -w * .9), (r1, .115 + .05 * sin(i * 5), w * .9))]
        m.solid([[tuple(P[k]) for k in f] for f in ((2, 3, 5, 4), (0, 1, 5, 4), (0, 2, 4), (1, 3, 5), (0, 1, 3, 2))], T, L01, None)
    for i in range(17):                                                     # stenarna som håller fast foten
        a = i * 2.39996 + rng.uniform(-.25, .25)
        q = i / 17
        R = rng.uniform(.075, .135) * (1.15 - .35 * q)
        knol(m, (sin(a) * (.20 + .20 * q), R * (.12 if q > .35 else .42), cos(a) * (.20 + .20 * q)), (R * rng.uniform(.95, 1.4), R * rng.uniform(.6, .95), R), rng, "RabattSten" if i % 3 else "StangStenMork", ALL if i % 2 else L01, ((14, 9), (9, 6), (6, 4)), vrid=a + rng.uniform(-.6, .6), ojamn=.17, kantig=rng.uniform(.08, .30))
    H = [(krok(y)[0], y, krok(y)[1]) for y in (.34, 1.5, 3, 4.5, 6, 7.2, 8.2, TOPP + .02)]
    kransar = []
    for sg in (1, -1):                                                      # ringen hänger i tre snören längst ut på armen
        ax_, ay, az = arm(sg * (HL - .16))
        cy = ay - .17 - KR
        R = KR * (1 + .02 * sg)
        w0 = .10 * sg                                                       # hänger lite på sned
        pt = lambda a, r=R, dz=0., ax_=ax_, cy=cy, az=az, w0=w0, sg=sg: (ax_ + r * sin(a) * cos(w0), cy + r * cos(a) * (1.02 if sg > 0 else .98), az + r * sin(a) * sin(w0) + dz + .015 * sin(2 * a + sg))
        kransar.append((pt, sg))
        ring = [pt(2 * pi * i / 36) for i in range(37)]
        if lov:
            ror(m, ring, lambda t: .013, "StangSkugga", kant=(6, 4, 3))
        else:
            for k in range(4):                                              # vridna vidjor
                P = [pt(w, R + .015 * cos(w * 8 + k * pi / 2), .015 * sin(w * 8 + k * pi / 2)) for w in (2 * pi * i / 64 for i in range(65))]
                ror(m, P, lambda t: .0085 + .002 * sin(20 * t + k), "GardVidja", ALL if k == 0 else L01, (6, 4, 3))
            for k in range(12):                                             # avklippta ändar
                a = k * .55
                e = Vector(pt(a, R + .05, rng.uniform(-.04, .04)))
                ror(m, [pt(a - .12, R), tuple(e)], lambda t: .004, "GardVidja", L0, (4, 3, 3))
        for a in (-.42, .42):
            ror(m, [pt(a, R + .01), (ax_ + a * .10, ay + .034, az)], lambda t: .0045, "GardVidja", L01, (5, 3, 3))
        ror(m, [(ax_ - .045, ay - .005 + .038 * cos(q), az + .038 * sin(q)) for q in (2 * pi * i / 10 for i in range(11))], lambda t: .0045, "GardVidja", L0, (4, 3, 3))
    if lov:
        lovat(m, H, .088, 560, rng, .8)
        lovat(m, [arm(-HL + 2 * HL * i / 8) for i in range(9)], .058, 190, rng, .8, .88)
        rep = []
        for sg in (1, -1):                                                  # lövrepen från toppen ut till armens ändar
            a, b = Vector((krok(TOPP)[0], TOPP - .12, krok(TOPP)[1])), Vector(arm(sg * (HL - .03)))
            P = [a.lerp(b, i / 8) - UPP * (.16 * sin(pi * i / 8)) for i in range(9)]
            ror(m, [tuple(p) for p in P], lambda t: .010, "GardVidja", L01, (5, 3, 3))
            lovat(m, P, .036, 125, rng, 1., .72)
            rep.append(P)
        for pt, sg in kransar:
            lovat(m, [pt(2 * pi * i / 24) for i in range(25)], .042, 175, rng, .9, .62, 1)
            for i in range(17):
                a = 2 * pi * (i + rng.uniform(-.45, .45)) / 17
                e = Vector((sin(a) * rng.uniform(-.5, 1), cos(a) * rng.uniform(-.5, 1), rng.choice((-1, 1, 1))))
                strodd(m, Vector(pt(a)) + e.normalized() * rng.uniform(.075, .10), e, rng, .5, i)
            pynt(m, [pt(2 * pi * i / 36) for i in range(37)], .078, .108, random.Random(77 + sg), .118, 5, 8)
            for k in range(2):
                band(m, Vector(pt(pi + .10 * (k * 2 - 1))) - UPP * .02, rng.uniform(.55, .85), .036, ("gult", "blatt")[k], rng)
        for i in range(46):                                                 # glest och ojämnt uppför stången
            y, a = .7 + 8.0 * ((i * .618034 + rng.uniform(-.02, .02)) % 1), rng.uniform(0, 2 * pi)
            e = Vector((sin(a), .1, cos(a)))
            strodd(m, Vector((krok(y)[0], y, krok(y)[1])) + e * rng.uniform(.13, .185), e, rng, .4, i)
        for i in range(14):
            q, a = rng.uniform(-1.5, 1.5), rng.uniform(0, 2 * pi)
            e = Vector((0, cos(a), sin(a)))
            strodd(m, Vector(arm(q)) + e * rng.uniform(.09, .13), e, rng, .4, i)
        b = random.Random(2026)
        pynt(m, H, .130, .185, b, .205, 5, 8, True)                         # hela stången
        pynt(m, [arm(-HL + 2 * HL * i / 8) for i in range(9)], .088, .130, b, .195, 5, 8, True)
        for P in rep:
            pynt(m, P, .058, .090, b, .200, 4, 7, True)
        fr = random.Random(30)                                              # ärende 30: egna slumptal, så att inget annat flyttas
        fjarrblom(m, H, .165, .205, fr, .135, 4, 7)
        fjarrblom(m, [arm(-HL + 2 * HL * i / 8) for i in range(9)], .115, .145, fr, .19, 3, 5)
        for P in rep:
            fjarrblom(m, P, .078, .100, fr, .22, 3, 5)
        t = Vector((krok(TOPP)[0], TOPP, krok(TOPP)[1]))
        for i in range(9):                                                  # toppens ris
            a = i * 1.9
            kort(m, t - UPP * .08, UPP + Vector((sin(a), 0, cos(a))) * (.12 + .07 * i), Vector((sin(a + 1), 0, cos(a + 1))), rng.uniform(.30, .44), rng.choice(X.RIS), (0, .8), ALL if i < 4 else L01, None, .1, 2)
        for k in range(4):
            band(m, t + Vector((sin(k * 1.6) * .07, -.03, cos(k * 1.6) * .07)), rng.uniform(.9, 1.35), .040, ("gult", "blatt")[k % 2], rng)
    if lov:
        langt_bort(m, H, arm, rep, kransar)
    cylkol(m, .34, .26, -.6, .10, 8, "concrete")
    cylkol(m, .10, .075, .10, 4.5, 8, "wood"), cylkol(m, .08, .05, 4.5, TOPP, 8, "wood")
    lada(m, -HL, HL, ARM - .05, ARM + .05, zb - .04, zb + .04, "wood")
    nivaer, mo.ALL = mo.ALL, mo.ALL + (3,) * lov
    m.build()
    mo.ALL = nivaer


# ---------------------------------------------------------------- rabatter
HB, RB, RR = .42, .90, 1.10                                                 # halv bredd, hörnets radie, rundelns radie
KANT = .055


def form_(namn):
    """linjer(d) -> [(punktfunktion s -> (x, z), längd, sluten)]: linjen d meter innanför kanten."""
    if namn == "Rund":
        return lambda d: [(lambda s, r=max(1e-6, RR - d): (r * sin(s / r), r * cos(s / r)), 2 * pi * (RR - d), True)] if d < RR else []
    if namn == "Rak":
        return lambda d: [(lambda s, z=z: (s - 1, z), 2., False) for z in ((HB - d, d - HB) if abs(HB - d) > .02 else (0.,))]
    if namn == "Horn":
        return lambda d: [(lambda s, r=r: (-RB + r * sin(s / r), RB - r * cos(s / r)), pi / 2 * r, False) for r in ((RB + HB - d, RB - HB + d) if abs(HB - d) > .02 else (RB,))]
    return lambda d: [(lambda s, r=max(1e-6, HB - d): (r * sin(s / r), r * cos(s / r)), pi * (HB - d), False)] if d < HB else []


def jordhojd(namn):
    topp = .150 if namn == "Rund" else .085
    return lambda d: .052 + topp * (1 - math.exp(-max(0, d) / (.40 if namn == "Rund" else .15)))


SKROV = lambda x, z: .011 * sin(11 * x + 2.1 * sin(7 * z)) * sin(9 * z + 1.3) + .007 * sin(23 * x + 1) * sin(27 * z + 5 * x)


def rabatt(namn):
    m, rng, L_, HO = M("Rabatt_" + namn), random.Random(namn), form_(namn), jordhojd(namn)
    for pt, lang, sluten in L_(-KANT):                                      # smågatsten: huggen, olika stor, lite på sned
        s, sista = rng.uniform(0, .02), None
        steg = []
        while s < lang - .035:
            b = rng.uniform(.082, .118)
            steg.append((s, b))
            s += b + rng.uniform(.004, .013)
        k = lang / s
        for s, b in steg:
            s, b = s * k, b * k
            (x, z), (x2, z2) = pt(s + b / 2), pt(s + b / 2 + .01)
            v = math.atan2(-(z2 - z), x2 - x) + rng.uniform(-.09, .09)
            h = rng.uniform(.046, .064)
            knol(m, (x + rng.uniform(-.007, .007), .010 + rng.uniform(-.016, .012), z + rng.uniform(-.007, .007)), (b / 2 * 1.10, h, rng.uniform(.046, .056)), rng, "RabattSten" if rng.random() < .72 else "StangStenMork", ALL, ((8, 6), (6, 4), (4, 3)), .07, v, .93)
    for l, dr, ds in ((0, .055, .07), (1, .10, .14), (2, .21, .30)):          # jorden
        djup = RR if namn == "Rund" else HB
        n = round(djup / dr)
        sidor = L_(.0)
        for q in range(len(sidor)):
            lang = sidor[q][1]
            nu = max(6, round(lang / ds))
            G = []
            for j in range(n + 1):
                d = -.02 + (djup + .02) * j / n
                pr = L_(min(d, djup - 1e-4))
                pt, la, sl = pr[min(q, len(pr) - 1)]
                rad_ = []
                for i in range(nu + (0 if sluten else 1)):
                    x, z = pt(la * i / nu)
                    if not sluten and i in (0, nu):                         # bitarna möts exakt: samma höjd i skarven
                        e = 0.
                    else:
                        e = SKROV(x, z) * min(1, max(0, d) / .1 + .2)
                    rad_.append((x, HO(d) + e, z))
                G.append(rad_)
            e1, e2 = Vector(G[0][1]) - Vector(G[0][0]), Vector(G[1][0]) - Vector(G[0][0])
            yta(m, G, "RabattJord", l, 1 if e2.cross(e1).y > 0 else -1, sluten)      # framsidan uppåt: spelet ritar bara den, och bara den håller borta gräset
    pts = [(pt, la, d) for d in (-.13, -.115, .02, .05, .11, .17, .24, .31, .38) for pt, la, _ in L_(d)]
    for i in range(int(sum(p[1] for p in pts) * 4)):                         # jordklumpar, några har hamnat utanför
        pt, la, d = rng.choice(pts)
        x, z = pt(rng.uniform(.02, la - .02))
        r = rng.uniform(.006, .019) * (.6 if d < 0 else 1)
        knol(m, (x, (HO(d) + SKROV(x, z) if d > 0 else 0) + r * .2, z), (r * rng.uniform(.9, 1.4), r * .75, r), rng, "RabattJord", L0, ((5, 3),) * 3, .3)
    if namn == "Rund":
        cylkol(m, 1.21, 1.19, -.2, .09, 16, "concrete")
    elif namn == "Rak":
        lada(m, -1, 1, -.2, .09, -HB - .10, HB + .10, "concrete")
    else:
        k, c, r0, r1 = (4, (-RB, RB), RB - HB - .10, RB + HB + .10) if namn == "Horn" else (4, (0, 0), 0, HB + .10)
        for i in range(k):
            a, b = (pi / 2 * i / k, pi / 2 * (i + 1) / k) if namn == "Horn" else (pi * i / k, pi * (i + 1) / k)
            pk = lambda r, w: (c[0] + r * sin(w), c[1] - r * cos(w))
            Q = [pk(r1, a), pk(r1, b)] + ([pk(r0, b), pk(r0, a)] if r0 else [pk(0, 0)])
            P = [[(x, y, z) for x, z in Q] for y in (-.2, .09)]
            n = len(Q)
            m.col.append(([P[0], P[1]] + [[P[0][i], P[0][(i + 1) % n], P[1][(i + 1) % n], P[1][i]] for i in range(n)], mid(P[0] + P[1]), GM["concrete"]))
    m.build()


def plantor(namn, tid):
    m, rng = V(f"Rabatt_{namn}_{tid}"), random.Random(namn + tid)
    L_, HO = form_(namn), jordhojd(namn)
    djup = RR if namn == "Rund" else HB

    def rader(D, sp, plantera, bort=.03):
        """Förskjutna rader längs kanten. Skarvarna mellan delarna får halva avståndet på var sida."""
        for j, d in enumerate(D):
            if d > djup + .001:
                break
            for pt, la, sl in L_(min(d, djup - 1e-4)):
                n = max(1, round(la / sp))
                for i in range(n):
                    if rng.random() < bort:                                 # någon har dött
                        continue
                    s = la * ((i + (.5 if not sl else .5 * (j % 2))) / n) + rng.uniform(-.18, .18) * sp + (0 if sl else (.22 if j % 2 else -.22) * sp * (0 < i < n - 1))
                    x, z = pt(min(la - .01, max(.01, s)))
                    x, z = x + rng.uniform(-.014, .014), z + rng.uniform(-.014, .014)
                    m.fas = rng.uniform(0, .028)
                    plantera(i, (x, HO(d) - .004, z), rng.uniform(.80, 1.16), x, z, d)
    falt = lambda x, z: sin(3.1 * x + 1.7 * z + 1) + sin(2.3 * z - 1.9 * x)
    inne = [.46 + .13 * i for i in range(6)]
    if tid == "Var":
        rader([.055], .088, lambda i, p, s, x, z, d: X.parlhyacint(m, p, s, rng) if i % 4 != 2 else X.pense(m, p, s, rng, rng.choice(("pense_vit", "pense_gul", "pense_bla"))))
        rader([.145], .105, lambda i, p, s, x, z, d: X.narciss(m, p, s, rng) if rng.random() < .75 else X.pense(m, p, s * 1.1, rng, "pense_bla"))
        rader([.235, .33, *[.42 + .11 * i for i in range(7)]], .118, lambda i, p, s, x, z, d: X.tulpan(m, p, s, rng, ("tulp_rod" if falt(x, z) > .45 else "tulp_gul" if falt(x, z) > -.5 else "tulp_lila") if rng.random() < .84 else rng.choice(("tulp_rod", "tulp_gul", "tulp_lila"))))
        rader([.28, .42, .62, .84], .17, lambda i, p, s, x, z, d: X.pense(m, p, s, rng, ("pense_bla", "pense_gul", "pense_bla", "pense_vit")[i % 4]))
    elif tid == "Sommar":
        rader([.045], .092, lambda i, p, s, x, z, d: X.tagetes(m, p, s * .86, rng))
        rader([.145, .25], .125, lambda i, p, s, x, z, d: X.begonia(m, p, s, rng, "vit" if rng.random() < .22 else "rosa" if falt(x, z) < -.3 else "rod"))
        rader([.365, .50, .64], .165, lambda i, p, s, x, z, d: X.pelargon(m, p, s, rng, "rod" if rng.random() < .8 else "rosa") if i % 3 != 1 or d > .5 else X.ax(m, p, s, rng))
        rader([.78, .91, 1.04], .14, lambda i, p, s, x, z, d: X.ax(m, p, s * 1.1, rng) if (i + round(d * 8)) % 3 else X.pelargon(m, p, s * 1.05, rng, "rosa"))
    else:
        rader([.050], .092, lambda i, p, s, x, z, d: X.ljung(m, p, s * .85, rng) if rng.random() < .55 else X.pense(m, p, s * 1.1, rng, ("pense_vit", "pense_bla", "pense_gul")[i % 3]))
        rader([.155], .112, lambda i, p, s, x, z, d: X.buske(m, p, s * .72, rng, "aster") if i % 4 else X.ljung(m, p, s * 1.05, rng))
        rader([.27, .39], .135, lambda i, p, s, x, z, d: X.karleksort(m, p, s * 1.05, rng) if (i + round(d * 9)) % 2 else X.buske(m, p, s * .98, rng, "aster"))
        rader([.51, .65, .80, .94, 1.06], .17, lambda i, p, s, x, z, d: X.buske(m, p, s * 1.12, rng, "rudb") if rng.random() < .62 else X.karleksort(m, p, s * 1.15, rng))
    m.build()


# ---------------------------------------------------------------- urnorna: jord på 0,80, kanten på 0,83 m med radien 0,31 m
def urna(namn):                                                             # nollpunkten ligger vid jorden (0,8 m upp i prefaben): vinden böjer från modellens origo
    m, rng = V("Blomurna_" + namn), random.Random(namn + "3")

    def ut(n, R, f, hoj=0., start=0.):
        for i in range(n):
            a, q = i * 2.39996 + start + rng.uniform(-.2, .2), R * math.sqrt((i + .5) / n)
            m.fas = rng.uniform(0, .028)
            f(i, (q * sin(a), hoj, q * cos(a)), rng.uniform(.88, 1.14), a)
    if namn == "Pense":
        ut(34, .285, lambda i, p, s, a: X.pense(m, p, s, rng, ("pense_bla", "pense_gul", "pense_bla", "pense_vit", "pense_bla")[i % 5]))
    elif namn == "Pelargon":
        ut(9, .215, lambda i, p, s, a: X.pelargon(m, p, s, rng, "rod", blad=15, klot=3))
        ut(9, .27, lambda i, p, s, a: X.pelargon(m, p, s * .80, rng, "rod", blad=11, klot=1), 0, 1.1)
    else:
        ut(13, .245, lambda i, p, s, a: X.ljung(m, p, s * 1.05, rng))
        ut(7, .27, lambda i, p, s, a: X.pense(m, p, s * .8, rng, "pense_vit"), 0, 2)
    m.build()


if __name__ == "__main__":
    VAL = sys.argv[sys.argv.index("--") + 4:]
    FORMER, TIDER = ("Rund", "Rak", "Horn", "Ande"), ("Var", "Sommar", "Host")
    JOBB = [("stang", lambda: stang(True)), ("kal", lambda: stang(False))] + [("urnor", lambda n=n: urna(n)) for n in ("Pense", "Pelargon", "Ljung")]
    JOBB += [(k, lambda n=n: rabatt(n)) for n in FORMER for k in ("rab", "rab" + n)] + [(k, lambda n=n, t=t: plantor(n, t)) for n in FORMER for t in TIDER for k in ("vaxt", "vaxt" + n)]
    gjort = set()
    for i, (n, f) in enumerate(JOBB):
        if n in VAL or not VAL and n not in ["rab" + x for x in FORMER] + ["vaxt" + x for x in FORMER]:
            f()
    mo.spara()
