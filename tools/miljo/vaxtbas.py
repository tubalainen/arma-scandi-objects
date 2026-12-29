"""Växter som vajar: kort med spelets växtatlaser och vikten för vinden i vertexfärgen (se NOTES.md, Vind).

V(namn) är som modell.M men ytorna kan bära en vikt per hörn: 0 = sitter fast, 1 = rör sig mest."""
import math, random
import bpy
from modell import M, B, ALL, L0, L01
from mathutils import Vector
import blom_tex, blom3_tex
sin, cos, pi = math.sin, math.cos, math.pi
L1, L2, L12 = (1,), (2,), (1, 2)
UPP = Vector((0, 1, 0))


lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4      # exporten räknar om till sRGB, så att spelet får det raka värdet


class NL(list):
    """Normaler per hörn, med vertexfärgen på släp."""
    farg = None


class V(M):
    usage = ()
    kanal = (1, 0, 0)                                                       # rött = hur mycket det rör sig, resten = liten fasskillnad som i spelets gräs
    fas = 0.
    skala = 1.                                                              # hela modellens vikt

    def yta(s, P, U, N, mat, vikt, lods=ALL, fas=None, ut=None):
        n = NL(N)
        fas = s.fas if fas is None else fas
        n.farg = [tuple(lin(min(1, w * s.skala)) if k else fas * .075 for k in s.kanal) + (1.,) for w in vikt]
        g = Vector(ut) if ut else sum((Vector(q) for q in N), Vector((0, 0, 0)))
        s.f.append((P, U, tuple(g.normalized()), mat, lods, n))

    def mesh(s, name, faces, mats):
        ob = super().mesh(name, faces, mats)
        if not any(isinstance(f[4], NL) for f in faces):
            return ob
        me = ob.data
        c = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        for p, f in zip(me.polygons, faces):
            if not isinstance(f[4], NL):
                for i in p.loop_indices:
                    c.data[i].color = (1, 1, 1, 1)                          # vanliga material multipliceras med vertexfärgen: svart gav kolsvarta stenar i spelet
                continue
            Q = [Vector(B(q)) for q in f[0]]
            for i in p.loop_indices:
                v = me.vertices[me.loops[i].vertex_index].co
                c.data[i].color = f[4].farg[min(range(len(Q)), key=lambda k: (Q[k] - v).length_squared)]
        me.color_attributes.active_color = c
        me.color_attributes.render_color_index = 0
        return ob


# ---------------------------------------------------------------- rutor i atlaserna: (material, hörn: fot vänster, fot höger, topp höger, topp vänster)
def r(mat, x0, y0, x1, y1, b, h=None, fot="ner"):
    h = h or b
    a, c, d, e = x0 / b, 1 - y1 / h, x1 / b, 1 - y0 / h                     # a..d i sidled, c..e i höjd
    H = {"ner": ((a, c), (d, c), (d, e), (a, e)), "upp": ((d, e), (a, e), (a, c), (d, c)), "hoger": ((d, c), (d, e), (a, e), (a, c)), "vanster": ((a, e), (a, c), (d, c), (d, e))}
    return mat, H[fot], (x1 - x0) / (y1 - y0) if fot in ("ner", "upp") else (y1 - y0) / (x1 - x0)


BJ = lambda x0, y0, x1, y1, fot="hoger": r("VxBjork", x0, y0, x1, y1, 1000, 1000, fot)
KVIST = (BJ(60, 176, 300, 270), BJ(75, 284, 300, 402), BJ(134, 400, 300, 484), BJ(94, 506, 300, 620))     # långa kvistar
RIS = (BJ(262, 8, 360, 174, "ner"), BJ(364, 8, 480, 174, "ner"))                                       # upprätta ris
TOFS = (BJ(710, 193, 773, 230), BJ(595, 286, 651, 332), BJ(735, 416, 793, 492, "upp"), BJ(705, 288, 748, 332, "upp"), BJ(612, 144, 672, 168), BJ(110, 64, 246, 138, "upp"))
BEG = lambda *a, fot="ner": r("VxBegonia", *a, 2000, 2000, fot)
GR = lambda *a: r("VxGras", *a, 1024, 1024)
GRAS = (GR(298, 600, 530, 1005), GR(575, 596, 770, 1005), GR(765, 650, 1000, 1005))
AX = (GR(300, 100, 550, 1005), GR(0, 95, 130, 1005))
B_BLAD = (BEG(35, 645, 336, 988), BEG(378, 618, 682, 992), BEG(35, 645, 336, 988), BEG(726, 733, 968, 988))
B_OPPEN = {"rod": BEG(20, 82, 246, 385), "rosa": BEG(260, 80, 490, 383), "vit": BEG(502, 80, 723, 390)}
B_KLASE = {"rod": BEG(20, 412, 248, 625), "rosa": BEG(258, 412, 486, 625), "vit": BEG(498, 405, 725, 616)}
TA = lambda *a, fot="ner": r("VxTagetes", *a, 1000, 500, fot)
T_BLAD, T_VISSET = (TA(92, 198, 272, 482), TA(303, 198, 490, 482)), TA(525, 198, 700, 482)
T_BLOM, T_SIDA, T_KNOPP, T_STJALK = (TA(6, 24, 178, 189), TA(411, 18, 560, 182), TA(600, 22, 748, 184), TA(206, 24, 377, 189)), TA(818, 40, 897, 95), TA(872, 303, 910, 498), TA(942, 20, 982, 498)
PE = lambda *a: r("VxPelargon", *a, 1, 1)
P_BLAD, P_KNOPP = PE(.022, .47, .53, .975), PE(.735, .49, .985, .999)
P_BLOM = {"rod": PE(.008, .10, .322, .432), "rosa": PE(.340, .10, .660, .432), "vit": PE(.680, .10, .992, .432)}
EC = lambda *a: r("VxEchium", *a, 500)
E_TOPP, E_LANG, E_BLAD = (EC(4, 10, 153, 154), EC(183, 8, 290, 222)), (EC(4, 170, 155, 488), EC(165, 232, 302, 488)), EC(322, 66, 492, 497)
RO = lambda *a, mat="VxRollika", fot="ner": r(mat, *a, 500, 500, fot)
KL = lambda *a, fot="ner": r("VxKlover", *a, 256, 256, fot)
K_HOG, K_HUV = (KL(93, 8, 171, 254), KL(194, 8, 254, 254)), (KL(14, 168, 64, 207), KL(44, 214, 87, 247))
LJUNG = r("VxLjung", 368, 0, 662, 398, 800, 400)
PENSE = {k: ("Blom", ((lambda q: ((q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])))(blom_tex.uv(k))), 1.) for k in ("pense_bla", "pense_gul", "pense_vit", "blad", "blad2")}
EGEN = {k: ("Blom3", ((lambda q: ((q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])))(blom3_tex.uv(k))), 1.) for k in blom3_tex.NAMN}


def bland(H, x, y):
    """Punkt i rutan: x 0..1 från fotens vänstra hörn, y 0..1 uppåt."""
    a, b, c, d = H
    return tuple((a[i] * (1 - x) + b[i] * x) * (1 - y) + (d[i] * (1 - x) + c[i] * x) * y for i in (0, 1))


def kort(m, fot, langs, ut, h, ruta, w=(0., 1.), lods=ALL, b=None, boj=0., seg=1, vik=0., mjuk=.55, mot=UPP):
    """Ett kort från foten längs `langs`. ut = framsidan, boj = hur långt toppen böjer sig mot ut (del av h), vik = djup längs mitten."""
    mat, H, q = ruta
    fot, langs, ut = Vector(fot), Vector(langs).normalized(), Vector(ut)
    ut = ut - langs * ut.dot(langs)
    ut = ut.normalized() if ut.length > 1e-4 else langs.orthogonal().normalized()
    sid = langs.cross(ut)
    b = b or h * q
    kol = ((0, .5), (.5, 1)) if vik else ((0, 1),)
    P = lambda x, t: fot + langs * (h * (t - .35 * abs(boj) * t * t)) + ut * (h * boj * t * t - vik * b * (1 - abs(2 * x - 1))) + sid * ((x - .5) * b)
    N = tuple((ut * (1 - mjuk) + Vector(mot) * mjuk).normalized())
    for j in range(seg):
        t0, t1 = j / seg, (j + 1) / seg
        W = [w[0] + (w[1] - w[0]) * t for t in (t0, t0, t1, t1)]
        for x0, x1 in kol:
            Q = [P(x0, t0), P(x1, t0), P(x1, t1), P(x0, t1)]
            g = (Q[1] - Q[0]).cross(Q[3] - Q[0])
            m.yta([tuple(p) for p in Q], [bland(H, x, t) for x, t in ((x0, t0), (x1, t0), (x1, t1), (x0, t1))], [N] * 4, mat, W, lods, ut=g if g.dot(ut) > 0 else -g)


def kupol(m, c, axel, s, ruta, w, lods=ALL, hojd=.22, vrid=0., avlang=1.):
    """Blomma sedd uppifrån: fyra rutor med upphöjd mitt."""
    mat, H, q = ruta
    c, a = Vector(c), Vector(axel).normalized()
    u = a.orthogonal().normalized()
    v = a.cross(u)
    u, v = u * cos(vrid) + v * sin(vrid), v * cos(vrid) - u * sin(vrid)
    p = lambda x, y: c + u * ((x - .5) * s * q) + v * ((y - .5) * s * avlang) + a * (s * hojd * (1 - 2 * ((x - .5) ** 2 + (y - .5) ** 2) / .5 * .8))
    for i in (0, 1):
        for j in (0, 1):
            X = [((i + k) / 2, (j + l) / 2) for k, l in ((0, 0), (1, 0), (1, 1), (0, 1))]
            m.yta([tuple(p(*x)) for x in X], [bland(H, *x) for x in X], [tuple((a + (p(*x) - c) * (.8 / s)).normalized()) for x in X], mat, [w] * 4, lods, ut=a)


def stjalk(m, a, b, d, w=(0., 1.), lods=L01, boj=None, ruta=None):
    """Två korsade remsor. Ger toppens läge och riktning."""
    a, b = Vector(a), Vector(b)
    for k in range(2):
        l = b - a
        u = l.normalized().orthogonal()
        if k:
            u = l.normalized().cross(u)
        kort(m, a, l, u, l.length, ruta or EGEN["stjalk"], w, lods if k == 0 else L0, d, 0, 1)
    return b


def skal(m, c, axel, R, H, prof, n, bred, ruta, w, lods, kol, rad, vrid=0., inat=1., rng=None, slut=0.):
    """n kronblad kring en axel. prof = [(t, radie)] som andel av R; bred = halva vinkeln i radianer."""
    mat, U, _ = ruta
    a = Vector(axel).normalized()
    u = a.orthogonal().normalized()
    v = a.cross(u)
    c = Vector(c)

    def rp(t):
        for (t0, r0), (t1, r1) in zip(prof, prof[1:]):
            if t <= t1:
                return r0 + (r1 - r0) * (t - t0) / max(1e-6, t1 - t0)
        return prof[-1][1]
    for k in range(n):
        v0, hh, op = vrid + 2 * pi * k / n, H * (rng.uniform(.92, 1.06) if rng else 1), rng.uniform(-.06, .10) if rng else 0
        def P(x, t):
            w_ = v0 + (x * 2 - 1) * bred
            rr = R * inat * (rp(t) + op * t * t) * (1 - .10 * (2 * x - 1) ** 2 * (t > .3))
            return c + a * (hh * t) + (u * cos(w_) + v * sin(w_)) * rr, (u * cos(w_) + v * sin(w_)) * .8 + a * (.35 + slut)
        for i in range(kol):
            for j in range(rad):
                X = [((i + q) / kol, (j + z) / rad) for q, z in ((0, 0), (1, 0), (1, 1), (0, 1))]
                Q = [P(*x) for x in X]
                m.yta([tuple(q[0]) for q in Q], [bland(U, *x) for x in X], [tuple(q[1].normalized()) for q in Q], mat, [w] * 4, lods, ut=u * cos(v0) + v * sin(v0))


def korg(m, c, axel, R, n, blad, disk, dr, w, rng, lods=ALL, hang=.12, rader=1, visa=(1, .5, .3)):
    """Korgblomma: n strålblad runt en välvd disk. Färre och bredare blad i de lägre nivåerna."""
    a = Vector(axel).normalized()
    u = a.orthogonal().normalized()
    v = a.cross(u)
    for l in lods:
        nn = max(5, round(n * visa[l]))
        for q in range(rader if l == 0 else 1):
            for k in range(nn):
                f = 2 * pi * (k + .5 * q + rng.uniform(-.12, .12)) / nn
                d = u * cos(f) + v * sin(f)
                L = (R - dr * .7) * rng.uniform(.90, 1.04) * (1 - .14 * q)
                kort(m, Vector(c) + d * dr * .7 + a * (.0008 * (k % 3) + .002 * q), d + a * (.10 + .25 * q - hang * rng.uniform(.3, 1.6)), a, L, EGEN[blad], (w, w), (l,), 2 * pi * R * .62 / nn * 1.25, -.10, 1, 0, .1, a)
    kupol(m, Vector(c) + a * .0005, a, dr * 2.1, EGEN[disk], w, lods, .30)


# ---------------------------------------------------------------- växterna: p = fot, s = storlek
TREV = lambda j: (ALL, L01, L0, L01, L0)[j % 5]


def riktn(rng, lut):
    a = rng.uniform(0, 2 * pi)
    return Vector((sin(a) * lut, 1, cos(a) * lut)).normalized(), a


def tagetes(m, p, s, rng, topp=.75):
    p, n = Vector(p), 11
    for j in range(n):
        a = j * 2.39996 + rng.uniform(-.4, .4)
        d = Vector((sin(a), 0, cos(a)))
        lut = .35 + 1.0 * j / n
        kort(m, p + UPP * (.095 * s * (1 - j / n)) + d * .008, d * lut + UPP * .75, UPP - d * .5, rng.uniform(.085, .115) * s, T_VISSET if rng.random() < .05 else rng.choice(T_BLAD), (.05, topp * .5), TREV(j), None, -.25, 1 if j % 2 else 2)
    for j in range(rng.choice((2, 3, 3, 4))):
        d, a = riktn(rng, rng.uniform(.10, .55))
        L = rng.uniform(.165, .215) * s
        t = p + d * L
        if rng.random() < .18:
            kort(m, p + d * L * .45, d, Vector((sin(a + 1), 0, cos(a + 1))), L * .6, T_KNOPP, (topp * .4, topp), L01)
            continue
        kort(m, p + UPP * .02, d, Vector((sin(a + 1), 0, cos(a + 1))), L, T_STJALK, (0, topp), L0, .010)
        b = rng.uniform(.042, .056) * s
        kupol(m, t, d + Vector((0, .3, 0)), b, rng.choice(T_BLOM), topp, ALL if j < 2 else L01, .20, rng.uniform(0, 6))
        for k in range(2):
            kort(m, t - d * b * .30, d, Vector((sin(a + k * 1.57), 0, cos(a + k * 1.57))), b * .52, T_SIDA, (topp, topp), L0, b * .92)


def begonia(m, p, s, rng, farg="rod", topp=.7):
    p, n = Vector(p), 13
    for j in range(n):
        a = j * 2.39996 + rng.uniform(-.3, .3)
        d = Vector((sin(a), 0, cos(a)))
        q = j / n                                                           # innerst och högst först
        fot = p + UPP * (.125 * (1 - q) + .02) * s + d * (.012 + .030 * q) * s
        kort(m, fot, d * (.55 + .5 * q) + UPP * (.55 - .45 * q), UPP * .9 + d * .25, rng.uniform(.070, .092) * s, rng.choice(B_BLAD), (topp * .15, topp * .55), TREV(j), None, -.18, 1, .10 if j % 3 == 0 else 0)
    for j in range(5):
        d, a = riktn(rng, rng.uniform(.15, .75))
        t = p + d * rng.uniform(.120, .160) * s
        for k in range(2 if j % 2 else 1):
            kort(m, t, d, Vector((sin(a + k * 1.5 + .4), .1, cos(a + k * 1.5 + .4))), rng.uniform(.050, .064) * s, B_KLASE[farg], (topp * .6, topp), ALL if j < 3 and k == 0 else L01 if k == 0 else L0)
    for j in range(5):
        d, a = riktn(rng, rng.uniform(.5, 1.4))
        kupol(m, p + UPP * .05 * s + d * rng.uniform(.115, .145) * s, d, rng.uniform(.034, .044) * s, B_OPPEN[farg], topp, ALL if j < 2 else L01, .10, rng.uniform(0, 6))


def pelargon(m, p, s, rng, farg="rod", topp=.8, blad=13, klot=3):
    p = Vector(p)
    for j in range(blad):
        a, q = j * 2.39996 + rng.uniform(-.3, .3), j / blad
        d = Vector((sin(a), 0, cos(a)))
        c = p + UPP * (.215 - .155 * q) * s + d * (.030 + .065 * q) * s
        if j % 2 == 0:
            stjalk(m, p + UPP * .03, c, .0035, (0, topp * .4), L0)
        kupol(m, c, UPP + d * (.25 + .75 * q) + Vector((rng.uniform(-.25, .25), 0, rng.uniform(-.25, .25))), rng.uniform(.070, .100) * s, P_BLAD, topp * (.25 + .30 * (1 - q)), TREV(j), -.13, rng.uniform(0, 6))
    for j in range(klot):
        d, a = riktn(rng, rng.uniform(.10, .45))
        c = p + d * rng.uniform(.27, .345) * s
        stjalk(m, p + UPP * .06, c, .004, (.1, topp), L01)
        if rng.random() < .22:
            kort(m, c - d * .05 * s, d, Vector((sin(a), 0, cos(a))), .085 * s, P_KNOPP, (topp * .8, topp), L01)
            continue
        rr, N = rng.uniform(.030, .038) * s, 15
        for k in range(N):
            h, w = 1 - 1.5 * (k + .5) / N, k * 2.39996
            q = math.sqrt(max(0, 1 - h * h))
            e = (d * h + (Vector((1, 0, 0)) - d * d.x).normalized() * (q * sin(w)) + d.cross(Vector((1, 0, 0))).normalized() * (q * cos(w))).normalized()
            t = Vector((sin(w * 3 + j), .4, cos(w * 3)))
            f = rng.uniform(.030, .036) * s
            kort(m, c + e * rr - (t - e * t.dot(e)).normalized() * f / 2, t, e, f, P_BLOM[farg], (topp, topp), ALL if k < 6 else L01 if k < 10 else L0, None, 0, 1, 0, .25)


def ax(m, p, s, rng, topp=1.):
    """Blå ax (spelets blåeld): bladig stjälk och två korsade blomax."""
    p = Vector(p)
    for j in range(rng.choice((2, 3))):
        d, a = riktn(rng, rng.uniform(.03, .20))
        f, h1, h2 = p + Vector((sin(a), 0, cos(a))) * .018, .17 * s * rng.uniform(.85, 1.1), .20 * s * rng.uniform(.8, 1.1)
        R, B_ = rng.choice(E_LANG), rng.uniform(0, 3)
        for k in range(2):
            u = Vector((sin(B_ + k * 1.57), 0, cos(B_ + k * 1.57)))
            kort(m, f, d, u, h1, E_BLAD, (0, topp * .45), ALL if k == 0 else L01)
            kort(m, f + d * h1 * .93, d, u, h2, R, (topp * .43, topp), ALL if j == 0 or k == 0 else L01)


def tulpan(m, p, s, rng, farg, topp=.8):
    p = Vector(p)
    d, a = riktn(rng, rng.uniform(0, .16))
    H = rng.uniform(.27, .37) * s
    c = p + d * H
    stjalk(m, p, c, .0075, (0, topp), ALL)
    for j in range(rng.choice((2, 3, 3))):
        v = a + j * 2.3 + rng.uniform(-.4, .4)
        e = Vector((sin(v), 0, cos(v)))
        L = rng.uniform(.17, .25) * s
        ar = (p + e * .004, UPP + e * rng.uniform(.18, .42), e, L, EGEN["tulpblad"], (0, topp * .55))
        b, boj = rng.uniform(.038, .056) * s, rng.uniform(.18, .55)
        kort(m, *ar, L0, b, boj, 2, .22, .35), kort(m, *ar, L1, b, boj, 2, 0, .35), kort(m, *ar, L2, b, boj, 1, 0, .35) if j < 2 else None
    axel = d + Vector((rng.uniform(-.12, .12), 0, rng.uniform(-.12, .12)))
    R, HB, op = rng.uniform(.021, .026) * s, rng.uniform(.050, .062) * s, rng.uniform(-.12, .22)
    if rng.random() < .10:                                                  # knopp
        R, op = R * .62, -.35
    prof = [(0, .22), (.12, .66), (.38, 1.), (.72, .97), (1, .74 + op)]
    for l, kol, rad in ((L0, 2, 3), (L1, 1, 2)):
        skal(m, c, axel, R, HB, prof, 3, .98, EGEN[farg], topp, l, 1, 2, a, .90, rng)
        skal(m, c, axel, R, HB, prof, 3, 1.02, EGEN[farg], topp, l, kol, rad, a + pi / 3, 1., rng)
    skal(m, c, axel, R, HB, prof, 3, 1.35, EGEN[farg], topp, L2, 1, 2, a, 1.)


def narciss(m, p, s, rng, topp=.85):
    p = Vector(p)
    d, a = riktn(rng, rng.uniform(.02, .16))
    c = p + d * rng.uniform(.21, .28) * s
    stjalk(m, p, c, .005, (0, topp), L01)
    for j in range(5):
        v = j * 2.4 + rng.uniform(-.4, .4)
        e = Vector((sin(v), 0, cos(v)))
        kort(m, p + e * .010, UPP + e * rng.uniform(.08, .35), e, rng.uniform(.17, .26) * s, EGEN["tulpblad"], (0, topp * .6), TREV(j), .013 * s, rng.uniform(.05, .35), 2, 0, .3)
    v = rng.uniform(0, 6.28)
    x = Vector((sin(v), rng.uniform(-.12, .30), cos(v))).normalized()        # blomman tittar åt sidan
    kort(m, c, UPP + x * .4, x, .014 * s, EGEN["stjalk"], (topp, topp), L0, .008)
    c = c + UPP * .008 * s + x * .010 * s
    u = x.orthogonal().normalized()
    w = x.cross(u)
    for k in range(6):
        f = pi / 3 * k + rng.uniform(-.1, .1)
        e = u * cos(f) + w * sin(f)
        kort(m, c, e + x * (.10 if k % 2 else -.06), x, .031 * s * rng.uniform(.92, 1.06), EGEN["narc"], (topp, topp), ALL, .023 * s, rng.uniform(-.1, .15), 1, .12, .2, x)
    skal(m, c, x, .0125 * s, .024 * s, [(0, .55), (.7, .80), (1, 1.12)], 4, pi / 4, EGEN["tratt"], topp, L01, 2, 2)
    skal(m, c, x, .0125 * s, .024 * s, [(0, .55), (1, 1.12)], 3, pi / 3, EGEN["tratt"], topp, L2, 1, 1)


def parlhyacint(m, p, s, rng, topp=.6):
    p = Vector(p)
    for j in range(7):
        v = j * 2.4 + rng.uniform(-.4, .4)
        e = Vector((sin(v), 0, cos(v)))
        kort(m, p + e * .012, UPP * .8 + e * rng.uniform(.3, 1.1), UPP * .3 + e, rng.uniform(.09, .14) * s, EGEN["tulpblad"], (0, topp * .7), TREV(j), .009 * s, .35, 2, 0, .4)
    for j in range(rng.choice((3, 4, 5))):
        d, a = riktn(rng, rng.uniform(.05, .35))
        f = p + Vector((sin(a), 0, cos(a))) * .018
        H = rng.uniform(.085, .125) * s
        stjalk(m, f, f + d * H, .003, (0, topp), L01)
        skal(m, f + d * H * .93, d, .0095 * s, rng.uniform(.036, .048) * s, [(0, .75), (.25, 1), (.7, .72), (1, .12)], 5, pi / 5, EGEN["musc"], topp, L0, 1, 3)
        if j < 3:
            skal(m, f + d * H * .93, d, .0095 * s, .042 * s, [(0, .9), (.5, .9), (1, .1)], 3, pi / 3, EGEN["musc"], topp, L12, 1, 2)


def pense(m, p, s, rng, farg, topp=.45):
    p = Vector(p)
    for j in range(10):
        a = j * 2.39996 + rng.uniform(-.4, .4)
        q = j / 10
        e = Vector((sin(a), 0, cos(a)))
        kort(m, p + UPP * (.055 * (1 - q)) * s + e * (.006 + .02 * q), e * (.4 + .7 * q) + UPP * (.8 - .5 * q), UPP + e * .3, rng.uniform(.045, .065) * s, PENSE[rng.choice(("blad", "blad2"))], (.05, topp * .5), TREV(j), None, -.2, 1, .1 if j % 3 == 0 else 0)
    for j in range(rng.choice((4, 5, 6))):
        a = j * 2.1 + rng.uniform(-.5, .5)
        e = Vector((sin(a), 0, cos(a)))
        d = (UPP * rng.uniform(.8, 1.1) + e * rng.uniform(.4, .9)).normalized()
        t = p + d * rng.uniform(.075, .105) * s
        stjalk(m, p + UPP * .02, t, .0025, (0, topp), L0)
        f = rng.uniform(.043, .055) * s
        n = (e + UPP * rng.uniform(.2, .7)).normalized()
        up = (UPP - n * n.y).normalized()
        kort(m, t - up * f * .5 + n * .004, up, n, f, PENSE[farg], (topp, topp), ALL if j < 3 else L01, None, .12, 2 if j < 3 else 1, .07, .3)


def ljung(m, p, s, rng, topp=.35):
    p, v = Vector(p), rng.uniform(0, 3)
    for j in range(6):
        a = v + j * 2.39996
        d = Vector((sin(a), 0, cos(a)))
        kort(m, p - UPP * .015 + d * .012, UPP + d * (.10 + .10 * j), Vector((sin(a + 1.2), .1, cos(a + 1.2))), rng.uniform(.20, .27) * s * (1 - .03 * j), LJUNG, (0, topp), TREV(j), None, .08, 2 if j < 2 else 1)


def gras(m, p, s, rng, ax=0, topp=.35):
    """Grästuva: korta blad åt alla håll, ibland ett strå med ax. s = höjden i meter."""
    p, v = Vector(p), rng.uniform(0, 3)
    for j in range(5):
        a = v + j * 2.39996
        d = Vector((sin(a), 0, cos(a)))
        kort(m, p - UPP * .02 + d * .02, UPP + d * rng.uniform(.15, .55), Vector((sin(a + 1.3), .1, cos(a + 1.3))), s * rng.uniform(.75, 1.15), rng.choice(GRAS), (0, topp), TREV(j), None, rng.uniform(.05, .25), 2 if j < 2 else 1)
    for j in range(ax):
        a = rng.uniform(0, 6)
        kort(m, p - UPP * .02, UPP + Vector((sin(a), 0, cos(a))) * .12, Vector((sin(a + 1.3), 0, cos(a + 1.3))), s * rng.uniform(1.7, 2.3), rng.choice(AX), (0, topp * 1.4), L01, None, .08, 2)


def buske(m, p, s, rng, slag, topp=.7):
    """Höstaster (slag aster) och rudbeckia (rudb): förgrenade stjälkar med smala blad och 3D-blommor i toppen."""
    p, n = Vector(p), rng.choice((5, 6, 7))
    R, blad, disk, dr = (.019, 13, "disk", .0068) if slag == "aster" else (.031, 11, "diskmork", .0085)
    for j in range(n):
        d, a = riktn(rng, rng.uniform(.05, .55))
        L = rng.uniform(.24, .33) * s * (1.12 if slag == "rudb" else 1)
        stjalk(m, p, p + d * L, .0035, (0, topp), L01)
        for k in range(5):
            t, v = .12 + .16 * k, a + k * 2.4 + rng.uniform(-.4, .4)
            e = Vector((sin(v), 0, cos(v)))
            kort(m, p + d * L * t, e + UPP * .5, UPP, rng.uniform(.045, .075) * s * (1.25 - .6 * t), EGEN["tulpblad"], (topp * t, topp * (t + .15)), TREV(k + j), rng.uniform(.012, .018) * s * (1.5 if slag == "rudb" else 1), -.35, 1, 0, .4)
        korg(m, p + d * L, d + Vector((0, .25, 0)), R * s * rng.uniform(.88, 1.1), blad, slag, disk, dr * s, topp, rng, ALL if j < 3 else L01, .05 if slag == "aster" else .45)


def karleksort(m, p, s, rng, topp=.45):
    """Kärleksört: spelets flockblomster i mörkrosa ton över breda köttiga blad."""
    p = Vector(p)
    for j in range(rng.choice((3, 4, 5))):
        d, a = riktn(rng, rng.uniform(.08, .42))
        L = rng.uniform(.19, .26) * s
        stjalk(m, p, p + d * L, .006, (0, topp), L01)
        for k in range(6):
            v = k * 1.57 + j + rng.uniform(-.2, .2)
            e = Vector((sin(v), 0, cos(v)))
            kort(m, p + d * L * (.2 + .12 * k), e + UPP * .45, UPP, rng.uniform(.045, .06) * s, B_BLAD[1], (topp * .3, topp * .5), TREV(k), .032 * s, -.1, 1, .12)
        b = rng.uniform(.085, .12) * s
        kupol(m, p + d * (L + .006), d, b, r("VxSedum", 128, 125, 256, 269, 500), topp, ALL, .16, rng.uniform(0, 6))
        for k in range(2):
            kort(m, p + d * (L - .055 * s), d, Vector((sin(a + k * 1.57), 0, cos(a + k * 1.57))), .072 * s, r("VxSedum", 12, 7, 158, 90, 500), (topp * .8, topp), L01, b)


def prastkrage(m, c, axel, rng, w, lods=ALL):
    korg(m, c, axel, rng.uniform(.023, .029), 19, "krage", "disk", .0085, w, rng, lods, .12)


def smorblomma(m, c, axel, rng, w, lods=ALL):
    """Fem runda, blanka kronblad i en grund skål."""
    R = rng.uniform(.024, .031)
    skal(m, c, axel, R, R * .55, ((0, .15), (.5, .80), (1, 1.)), 5, .66, EGEN["narc"], w, lods, 1, 1, rng.uniform(0, 1), 1., rng, .5)
    kupol(m, Vector(c) + Vector(axel).normalized() * R * .16, axel, R * .5, EGEN["disk"], w, lods, .35)


HUNDKEX = (r("VxRollika", 128, 125, 256, 269, 500), r("VxRollika", 285, 140, 388, 238, 500))


def blaklint(m, c, axel, rng, w, lods=ALL, s=1.):
    """Tratten av tandade kantblommor och en mörkare mitt."""
    a = Vector(axel).normalized()
    u = a.orthogonal().normalized()
    v = a.cross(u)
    for ring, (n, L, up) in enumerate(((9, .021 * s, .55), (7, .013 * s, 1.3))):
        for k in range(n):
            f = 2 * pi * (k + .3 * ring + rng.uniform(-.15, .15)) / n
            kort(m, c, u * cos(f) + v * sin(f) + a * up, a, L * rng.uniform(.9, 1.1), EGEN["klint"], (w, w), lods if ring == 0 and k % 2 else L01 if ring == 0 else L0, L * .85, .15, 1, 0, .2, a)
    kort(m, Vector(c) - a * .013, a, u, .016, B_BLAD[0], (w, w), L0, .010)
