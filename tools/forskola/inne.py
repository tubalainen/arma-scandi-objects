r"""Förskolans inredning. Väggsaker har ryggen i y = 0 och framsidan mot +y, golvsaker står på z = 0."""
from form import *  # noqa: F401,F403
import form
from contextlib import nullcontext; import sys as _s; from pathlib import Path as _P; _s.path.append(str(_P(__file__).resolve().parent / "hembok")); import bocker as HB  # noqa: E402,E702
B_, K_ = "bjork", "farg:"
SN = lambda i: "namn%d" % (i % 16 + 1)
FYRA = ("rod", "gul", "bla", "gron", "orange", "turkos")


def skruvar(P, y):
    if form.LOD == 0:
        for x, z in P:
            with at(x, y, z, rx=-90):
                svarv([(.006, 0), (.006, .0015), (.003, .003)], "stal", 8)


# ---------------------------------------------------------------- bord och stolar
def smuts(namn, P, U, V, n, u0=0., u1=1., v0=0., v1=1.):
    """Dekal ur slitageatlasen på en plan yta: hörn, två sidor och normal."""
    A, B = [P[i] + U[i] for i in range(3)], [P[i] + V[i] for i in range(3)]
    slitruta(namn, [tuple(P), tuple(A), tuple(A[i] + V[i] for i in range(3)), tuple(B)], n, u0, u1, v0, v1)


@sliten("plat", bar=False)
def barnstol(f):
    for x in (-.135, .135):
        for y, z1, dy in ((-.13, .56, -.045), (.12, .285, .015)):
            ror([(x * 1.08, y + dy, .008), (x, y, .285)] + ([(x * .97, y - .045, z1)] if z1 > .3 else []), .0125, K_ + f, 10, .06)
            cyl(x * 1.08, y + dy, 0, .012, .015, K_ + "svart", 10)
            if form.LOD == 0:                                                        # avskavd färg där skor och bord slår i
                ror([(x * 1.08, y + dy, .015), (x * 1.045, y + dy * .55, .16)], .0131, "slit:flagor", 10)
                if z1 > .3:
                    ror([(x * .99, y - .018, .40), (x * .972, y - .043, .552)], .0131, "slit:flagor", 10)
    for y in (-.12, .11):
        ror([(-.135, y, .27), (.135, y, .27)], .009, K_ + f, 8)
    platta([(x, y) for x, y in runda(.32, .31, .05, 0, 0)], .283, .299, B_, .006, adr=0)
    with at(0, -.158, .50, rx=8):
        profil(runda(.012, .13, .005, 0, 0, 2), -.16, .16, B_, .003)
        if form.LOD == 0:                                                            # ryggen: nött där barnen lutar sig och drar i stolen
            w = form.MOD.rnd.random() * .3
            smuts("lack", (-.155, .0066, -.060), (.31, 0, 0), (0, 0, .120), (0, 1, 0), .0, 1., .28 - w * .2, .72 - w * .2), smuts("lack", (-.155, -.0066, -.060), (.31, 0, 0), (0, 0, .120), (0, -1, 0), 1., .0, .25, .75)
            smuts("stank", (.03, .0069, -.03), (.09, 0, 0), (0, 0, .07), (0, 1, 0), w, w + .22, .5, .67)
    if form.LOD == 0:                                                                # sitsen: blanknött och kladdig, kritor och märken olika på varje stol
        u = form.MOD.rnd.random() * .35
        s = 1 if form.MOD.rnd.random() < .5 else -1                                  # rutan vänds, så att stolarna blir olika
        smuts("lack", (-.15 * s, -.145 * s, .2997), (.30 * s, 0, 0), (0, .29 * s, 0), (0, 0, 1), .02, .98, .02, .98), smuts("kladd1", (-.14, -.14, .2999), (.28, 0, 0), (0, .28, 0), (0, 0, 1))
        smuts("stank", (-.12 + u * .3, -.10, .3003), (.13, 0, 0), (0, .16, 0), (0, 0, 1), u, u + .3, .1 + u, .45 + u)
        if u < .17:
            smuts("tusch", (-.02, -.10, .3001), (.14, 0, 0), (0, .14, 0), (0, 0, 1), u, u + .3, .5, .8)
    kol(-.16, .16, -.17, .155, 0, .30), kol(-.16, .16, -.20, -.14, .30, .57)


def bord(w, d, h=.52, rund_=False):
    P = rund(w / 2, n=44) if rund_ else runda(w, d, .07, k=6)
    platta(P, h - .026, h - .0025, B_, .008, adr=0)
    platta([(x * .984, y * .984) for x, y in P], h - .0025, h, K_ + "creme", .001)
    if form.LOD == 0:                                                               # skivan: pennstreck, kladd och nött kant
        for namn, a, b, s in (("tusch", -.22, .06, .30), ("kladd1", .24, -.08, .32), ("stank", .05, .10, .30)):
            s = min(s, d * .36)
            slitruta(namn, [(a * w - s, b * d - s, h + .0006), (a * w + s, b * d - s, h + .0006), (a * w + s, b * d + s, h + .0006), (a * w - s, b * d + s, h + .0006)], (0, 0, 1))
        L = 0
        for i in range(len(P)):
            A, B = P[i], P[(i + 1) % len(P)]
            l = math.dist(A, B)
            if l > 1e-6:
                nx, ny = (B[1] - A[1]) / l, -(B[0] - A[0]) / l
                if nx * A[0] + ny * A[1] < 0:
                    nx, ny = -nx, -ny
                e = .0007
                slitruta("kantsmuts", [(A[0] + nx * e, A[1] + ny * e, h - .024), (B[0] + nx * e, B[1] + ny * e, h - .024), (B[0] + nx * e, B[1] + ny * e, h - .008), (A[0] + nx * e, A[1] + ny * e, h - .008)], (nx, ny, 0), L / 4 % 1, L / 4 % 1 + l / 4, .2, .6)
                L += l
    ix, iy = (w * .30, w * .30) if rund_ else (w / 2 - .09, d / 2 - .09)
    for a in (-1, 1):
        lada(a * ix - .011, a * ix + .011, -iy, iy, h - .085, h - .024, B_, .002)
        lada(-ix, ix, a * iy - .011, a * iy + .011, h - .087, h - .024, B_, .002)
        for b in (-1, 1):
            svarv([(.017, .006), (.024, h - .1), (.024, h - .024)], B_, 16, x=a * (ix + .012), y=b * (iy + .012))
            cyl(a * (ix + .012), b * (iy + .012), 0, .008, .019, K_ + "svart", 12)
    kol(-w / 2 * (.72 if rund_ else 1), w / 2 * (.72 if rund_ else 1), -d / 2 * (.72 if rund_ else 1), d / 2 * (.72 if rund_ else 1), 0, h)


@sliten("plast", 1)
def pennburk(x, y, z):
    svarv([(.034, 0), (.036, .09), (.033, .09), (.031, .006), (0, .006)], K_ + "turkos", 16, x=x, y=y, z=z)
    H_ = [-.03 + .075 * MOD_rnd() for _ in range(9)]                                   # nya och stumpiga om vartannat
    for i in range(9):
        a, r = i * 2.4, .010 + .015 * (i % 3) / 2
        c = FYRA[i % 6]
        X, Y = x + r * cos(a), y + r * sin(a)
        ror([(X, Y, z + .012), (X + .018 * cos(a), Y + .018 * sin(a), z + .125 - H_[i])], .0042, K_ + c, 6)
        ror([(X + .018 * cos(a), Y + .018 * sin(a), z + .125 - H_[i]), (X + .020 * cos(a), Y + .020 * sin(a), z + .139 - H_[i])], .0042, K_ + "hud", 6, r1=.0008)


def tomt(m):
    """Ett ark som ingen har ritat på än."""
    lada(-.145, .145, 0, .0008, -.1085, .1085, m, 0)


def ritbord():
    """Lågt bord med papper, teckningar som håller på att bli till, pennor."""
    bord(1.2, .8)
    for i, (x, y, r, t) in enumerate(((-.36, .22, 8, 0), (.02, .25, -12, 7), (.38, .2, 5, 0), (-.34, -.2, 188, 4), (.12, -.24, 172, 2), (.42, -.2, 191, 0))):
        with at(x, y, .522 + i * .0016 * (i % 2), rz=r + 180, rx=-90):
            bild(f"teckning{t}", 0, 0, 0, .29, .217) if t else tomt(K_ + ("gul", "creme", "rosa")[i % 3])
    pennburk(-.08, .02, .52), pennburk(.2, 0, .52)
    for i, (x, y, r) in enumerate(((-.2, .05, 20), (.3, .02, 70), (-.44, .02, -30), (.08, .1, 140), (.5, .03, 100))):
        with at(x, y, .525, rz=r):
            ror([(-.05, 0, 0), (.05, 0, 0)], .0042, K_ + FYRA[i], 6), ror([(.05, 0, 0), (.063, 0, 0)], .0042, K_ + "hud", 6, r1=.0008)


@sliten("plast", bar=False)
def matbord():
    """Dukat för mellanmål: mugg, tallrik, frukt."""
    bord(1.2, .8)
    for i, (x, y) in enumerate(((-.36, .24), (.04, .25), (.4, .24), (-.36, -.24), (.04, -.25), (.4, -.24))):
        c = FYRA[(i * 2 + 1) % 6]
        svarv([(.05, .0), (.055, .004), (.085, .014), (.084, .017), (.05, .006), (0, .006)], K_ + c, 24, x=x, y=y, z=.52)
        sy = .10 if y < 0 else -.10
        svarv([(.024, 0), (.031, .07), (.029, .07), (.023, .005), (0, .005)], K_ + FYRA[i], 18, x=x + .11, y=y + sy, z=.52)
        if i % 2 == 0:
            for k in range(4):
                klump(x + .03 * cos(k * 1.6), y + .03 * sin(k * 1.6), .54, .024, .010, .012, K_ + "creme")
    svarv([(.07, 0), (.12, .06), (.116, .06), (.066, .006), (0, .006)], K_ + "gron", 28, x=.0, y=0, z=.52)
    for i in range(7):
        a = i * 2 * pi / 6
        klump(.055 * cos(a) * (i < 6), .055 * sin(a) * (i < 6), .565 + .045 * (i == 6), .036, .036, .033, K_ + ("rod", "gron", "orange")[i % 3])
    loft([(-.17, .02, .52, .045, .045), (-.17, .02, .66, .045, .045), (-.17, .02, .70, .032, .034), (-.17, .02, .72, .036, .036)], K_ + "bla", 18)
    ror([(-.13, .02, .67), (-.09, .02, .66), (-.09, .02, .58), (-.128, .02, .56)], .007, K_ + "bla", 8, .03)


# ---------------------------------------------------------------- kapprummet
PLAGG = {}


def rak(n, g):
    """Hörnets ljusriktning i djupa veck vrids mot ytan tills den pekar åt samma håll som den."""
    for _ in range(12):
        if n.normalized().dot(g) >= .25: break
        n = n.normalized() + g * .3
    return n.normalized()


def ytterplagg(namn, x, y, z, rz=0., spegla=False, djup=None, galge=False, mat="barnplagg"):
    """Barnplagg ur barnplagg\\plagg.npz (sytt i barnstorlek, hängt med tygsimulering, atlasen SO_Fsk_Barnplagg). Hanken på kroken i x, y = väggen, z = kroken."""
    if not PLAGG: import numpy as np; PLAGG.update(np.load(_P(__file__).resolve().parent / "barnplagg/plagg.npz"))
    m = -1 if spegla else 1; P, U, N = (PLAGG[f"{namn}|{k}{form.LOD}"].astype(float).tolist() for k in "PUN")
    if not galge: krok(x, y, z)
    if form.LOD < 2 and not galge: r = form.MOD.rnd.getstate(); ror([(x - .013, y + .016, z - .020), (x - .009, y + .020, z + .006), (x, y + .022, z + .0085), (x + .009, y + .020, z + .006), (x + .013, y + .016, z - .020)], .0021, K_ + "svart", 6, .006); form.MOD.rnd.setstate(r)          # hanken över kroken
    if not galge: z -= .010
    if djup:                                                                     # stövlar framför: nederdelen trycks in mot väggen
        d_ = max(v[1] for t in P for v in t if v[2] < -.20); P = [[(a, b_ * (1 - min(1, max(0, (-.08 - c) / .12)) * max(0, 1 - djup / d_)), c) for a, b_, c in t] for t in P]
    with at(x, y, z, rz=rz):
        X = form.T[-1]; R3 = X.to_3x3().normalized(); Ri = R3.transposed()
        for p, u, n in zip(P, U, N):
            if spegla: p, u, n = p[::-1], u[::-1], n[::-1]
            q = [X @ Vector((m * a, b_, c)) for a, b_, c in p]; g = (q[1] - q[0]).cross(q[2] - q[0])
            if g.length < 1e-10 or not galge and (Ri @ g.normalized()).y < -.55: continue                                       # ryggen mot väggen syns aldrig
            form.MOD.fardiga.append(([form.E(v) for v in q], [tuple(k) for k in u], form.E(g.normalized()), mat, (form.LOD,), [form.E(rak(R3 @ Vector((m * a, b_, c)), g.normalized())) for a, b_, c in n]))


def krok(x, y, z):
    """Mittkroken i facket, som plagget hänger på. Syns bara när hanken glider åt sidan."""
    r = form.MOD.rnd.getstate(); ror([(x, y, z + .005), (x, y + .038, z - .010), (x, y + .043, z + .015)], .005, "stal", 8, .02); form.MOD.rnd.setstate(r)


def jacka(x, y, z, mat, L=.42, regn=False):
    """Liten jacka på krok: z = kroken."""
    v = MOD_rnd() * .02
    q, fas = form.MOD.rnd, MOD_rnd() * 6
    S = [(x, y, z - L, .086, .036 + v), (x, y, z - L + .012, .094, .043 + v)]
    for i in range(1, 9):                                                         # tyget hänger i veck
        t = i / 9
        S.append((x + v * (1 - t) + .005 * sin(i * 1.9 + fas), y + .005 * sin(i * 2.7 + fas), z - L + .012 + (L - .11) * t, (.094 - .008 * t) * (1 + (.045 if i % 2 else -.035) * (.6 + .6 * q.random())), .044 * (1 + (.10 if i % 2 else -.10) * q.random())))
    S += [(x, y, z - .085, .086, .043), (x, y - .006, z - .045, .062, .032), (x, y - .012, z - .025, .035, .022)]
    loft(S, mat, 24)
    for s in (-1, 1):
        k_ = (.90 + .14 * q.random(), .012 * q.random())
        ror([(x + s * .060, y, z - .072), (x + s * .090, y + .008, z - .15), (x + s * (.098 + k_[1]), y + .016, z - .22), (x + s * .094, y + .024 + k_[1], z - .29), (x + s * .100, y + .030, z - L * .93)], .029, mat, 12, .03, 3, ovalt=.86, r1=.024)
        loft([(x + s * .100, y + .030, z - L * .93 - .022, .021, .020), (x + s * .100, y + .030, z - L * .93, .026, .025)], K_ + "morkgra", 12)
    lx = x + .006 * sin(fas)                                                         # luvan: hänger platt med öppningen framåt
    loft([(lx, y + .030, z - .175, .022, .012), (lx, y + .036, z - .165, .050, .022), (lx, y + .040, z - .135, .066, .030), (lx, y + .038, z - .100, .067, .031), (lx, y + .030, z - .070, .056, .027), (lx, y + .022, z - .052, .034, .018)], mat, 24)
    ror([(x, y + .057, z - .12), (x + v, y + .061, z - L * .6), (x, y + .056 + v, z - L + .015)], .0035, K_ + ("creme" if not regn else "svart"), 6)
    for s in (-1, 1):
        lada(x + s * .06 - .028, x + s * .06 + .028, y + .044, y + .052, z - L * .82, z - L * .70, mat, .003)


def MOD_rnd():
    return form.MOD.rnd.random()


@sliten("plast")
def stovel(x, y, z, f, rz=0, s=1.):
    with at(x, y, z, rz=rz, s=s):
        platta([(px, py + .035) for px, py in runda(.062, .165, .03, k=5)], 0, .012, K_ + "creme", .003)
        loft([(0, .035, .012, .029, .079), (0, .036, .03, .030, .078), (0, .024, .055, .029, .062), (0, .0, .08, .030, .038), (0, -.008, .11, .032, .036), (0, -.008, .184, .037, .038)], K_ + f, 20)
        svarv([(.034, 0), (.0405, .002), (.0405, .016), (.037, .018), (.033, .016)], K_ + "creme", 20, x=0, y=-.008, z=.172, tat=False)
        loft([(0, -.008, .184, .0345, .0345), (0, -.008, .1862, .0345, .0345)], K_ + "svart", 20)          # mörkt skaft


@sliten("plast")
def sko(x, y, z, f, rz=0):
    with at(x, y, z, rz=rz):
        platta([(px, py) for px, py in runda(.06, .16, .028, k=5)], 0, .014, K_ + "creme", .004)
        loft([(0, 0, .014, .027, .074), (0, -.003, .03, .027, .070), (0, -.018, .05, .024, .048), (0, -.03, .066, .022, .032)], K_ + f, 18)
        for i in range(3):
            lada(-.015, .015, .012 + i * .013, .018 + i * .013, .040 - i * .005, .052 - i * .005, K_ + "ljusgra", .001)


def mossa(x, y, z, f="gul", rz=0, boll="plysch_creme"):
    """Barnmössa som ligger och slaknar: uppvikt ribbad mudd, stickad kulle som sjunkit åt sidan, garnboll."""
    n = form.nn(56, 14)
    fas, q = MOD_rnd() * 6, MOD_rnd()
    lut = .020 + .016 * q
    #    höjd, halvbredd, halvdjup, ribba
    S = [(.004, .074, .060, .5), (.0, .080, .066, 1), (.012, .087, .072, 1), (.030, .088, .073, 1), (.044, .084, .070, 1), (.047, .078, .064, .7), (.045, .076, .062, 0),
         (.060, .083, .070, 0), (.080, .082, .069, 0), (.100, .071, .059, 0), (.114, .050, .042, 0), (.120, .026, .022, 0), (.121, .006, .006, 0)]
    if form.LOD:
        S = S[1::2] + S[-1:]
    bm = bmesh.new()
    R_ = []
    for h, a, b, r in S:
        k = max(0, h - .046) / .075                                                 # kullen lutar och får mjuka bucklor, mudden är styv
        rad = []
        for i in range(n):
            v = 2 * pi * i / n
            m = 1 + (.030 * (1 if sin(v * 14) > 0 else -1) * r if form.LOD == 0 else 0) + k * (.07 * sin(2 * v + fas) + .045 * sin(3 * v + 2 * fas) + .02 * sin(7 * v + fas))
            hh = h + k * (.012 * sin(v + fas) + .006 * sin(3 * v + fas))
            rad.append(bm.verts.new((a * m * cos(v) + lut * k * k * 1.6, b * m * sin(v) + .010 * k * sin(fas), hh)))
        R_.append(rad)
    for a, b in zip(R_, R_[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(R_[0][::-1]), bm.faces.new(R_[-1])
    with at(x, y, z, rz=rz):
        form.obj(bm, "stick_" + f, 60, adr=2)
        klump(lut * 1.6 + .004, .010 * sin(fas), .134, .023, .023, .020, boll, .45, 3)


@sliten("plast", bar=False)
def kapprad(n0, tom=()):
    """Fem platser à 30 cm: hatthylla med lådor, namnskylt med djur, krokar, bänk, skohylla."""
    n, b = 5, .30
    W = n * b
    for i in range(n + 1):
        x = -W / 2 + i * b
        lada(x - .009, x + .009, .008, .34, 0 if i in (0, n) else .30, 1.22, B_, .002, adr=2)
    lada(-W / 2 - .009, W / 2 + .009, 0, .012, .28, 1.24, B_, .001, adr=0)
    lada(-W / 2 - .02, W / 2 + .02, .004, .36, 1.22, 1.24, B_, .003)
    lada(-W / 2 - .02, W / 2 + .02, .004, .352, .98, .996, B_, .002)
    lada(-W / 2 - .02, W / 2 + .02, .0, .40, .28, .302, B_, .004)
    for z in (.035, .15):
        for y in (.06, .15, .24, .33):
            ror([(-W / 2, y, z), (W / 2, y, z)], .007, "stal", 8)
    for i in range(n):
        x = -W / 2 + (i + .5) * b
        k = n0 + i
        with at(x, .3535, 1.115 - .235):
            pass
        tavla(SN(k), x, .012, .90, .115, .1455, .004)
        for s in (-.075, .075):
            ror([(x + s, .012, .79), (x + s, .05, .775), (x + s, .055, .80)], .005, "stal", 8, .02)
            svarv([(.012, 0), (.012, .004), (.005, .006)], "stal", 12, x=x + s, y=.012, z=.79) if form.LOD == 9 else None
        c = FYRA[k * 5 % 6]
        lada(x - .125, x + .125, .035, .325, 1.0, 1.15, K_ + c, .010)
        if form.LOD < 2:
            lada(x - .045, x + .045, .3252, .3275, 1.085, 1.105, K_ + "svart", .004)
        if i in tom:
            continue
        r = k % 4
        mat = ("tyg:galonbla", "tyg:rott", "tyg:senap", "tyg:galongron", "tyg:rott", "tyg:blatt")[k % 6]
        with HB.utan(): jacka(x + (-.008, .008)[k % 2], .10, .80, mat, .37 + .03 * (k % 2), k % 3 == 0)          # den första versionen: byggs och kastas, för slumpföljdens skull
        ytterplagg(("Vinterjacka", "Galonjacka2", "Fleecetroja", "Skaljacka_barn2", "Galonjacka", "Vinterjacka2", "Skaljacka_barn", "Fleecetroja2")[k * 3 % 8], x, .012, .785, (0, 4, -3, 2, -5)[k * 2 % 5], k // 8 % 2 == 1, .145 if r == 0 else None)
        if r == 0:
            stovel(x - .05, .228, .309, "gron", 4), stovel(x + .045, .233, .309, "gron", -6)
        elif r == 1:
            sko(x - .045, .2, .158, "bla", 3), sko(x + .035, .205, .158, "bla", -4)
        elif r == 2:
            stovel(x - .05, .15, .043, "rod", 0), stovel(x + .04, .155, .043, "rod", 7), mossa(x, .235, .303, ("gul", "bla", "rod", "gra")[k // 4 % 4], 25 * (k % 5) - 50, ("plysch_creme", "plysch_ljusgra")[k // 4 % 2])
        else:
            sko(x - .045, .2, .043, "orange", 5), sko(x + .04, .2, .158, "morkgra", -4)
    if form.LOD == 0:
        for i, d_ in enumerate(("lera", "under", "kladd1", "lera")):                # bänken: grus och blöta kläder
            smuts(d_, (-W / 2 + .02 + i * .37, .02, .3027), (.35, 0, 0), (0, .37, 0), (0, 0, 1))
        for s in (-1, 1):
            x = s * (W / 2 + .0098)
            smuts("kladd2", (x, .02, .45), (0, .31, 0), (0, 0, .40), (s, 0, 0)), smuts("jord", (x + s * .0003, .012, .002), (0, .32, 0), (0, 0, .15), (s, 0, 0), .3, .6), smuts("tejp", (x + s * .0005, .06, .72), (0, .24, 0), (0, 0, .24), (s, 0, 0), .1, .7, .1, .7)
    kol(-W / 2, W / 2, 0, .36, 0, .30), kol(-W / 2, W / 2, 0, .36, .97, 1.24), kol(-W / 2, W / 2, 0, .02, .30, .97)


def torkskap():
    f = K_ + "creme"
    lada(-.30, .30, 0, .56, .06, 1.90, f, .006, k="metal")
    lada(-.28, .28, .03, .54, 0, .06, K_ + "morkgra", .002)
    lada(-.297, .297, .562, .587, .075, 1.70, f, .006)
    lada(-.297, .297, .562, .583, 1.71, 1.895, f, .006)
    bild("torkpanel", .10, .5850, 1.80, .24, .136)
    ror([(.12, .30, 1.90), (.12, .30, 2.16), (.12, .002, 2.16)], .052, "stal", 16, .07)                            # evakueringsröret för den fuktiga luften, in i väggen bakom
    svarv([(.060, 1.898), (.060, 1.912), (.053, 1.914)], "stal", 16, x=.12, y=.30)
    lada(.045, .195, 0, .006, 2.085, 2.235, "stal", .002)
    for i in range(7):
        lada(-.22, -.04, .583, .5855, 1.745 + i * .018, 1.752 + i * .018, K_ + "morkgra", 0)
    if form.LOD == 0:                                                                # händer runt handtaget, klistermärken som rivits bort, damm nertill
        smuts("kladd1", (-.29, .5877, .86), (.30, 0, 0), (0, 0, .46), (0, 1, 0))
        smuts("tejp", (-.02, .5881, .62), (.26, 0, 0), (0, 0, .30), (0, 1, 0), .1, .8, .1, .8)
        smuts("jord", (-.297, .5879, .076), (.594, 0, 0), (0, 0, .11), (0, 1, 0), .1, .45)
        for s in (-1, 1):
            smuts("jord", (s * .3008, .01, .062), (0, .54, 0), (0, 0, .12), (s, 0, 0), .5, .8)
    ror([(-.25, .587, .95), (-.25, .625, .95), (-.25, .625, 1.25), (-.25, .587, 1.25)], .008, "stal", 10, .02)
    for i in range(12):                                                              # luftgaller nertill i dörren
        lada(-.2, .2, .587, .591, .11 + i * .022, .121 + i * .022, K_ + "morkgra", 0)


@sliten("plast", bar=False)
def stovelhylla():
    """Fristående stövelställ, 1,2 m."""
    for x in (-.59, .59):
        lada(x - .011, x + .011, 0, .34, 0, .62, B_, .003, adr=2)
    for j, z in enumerate((.06, .34)):
        for y in (.05, .13, .21, .29):
            ror([(-.58, y, z), (.58, y, z)], .007, "stal", 8)
        for i in range(6):
            if (i + j * 2) % 5 == 4:
                continue
            x = -.49 + i * .196
            f = FYRA[(i * 2 + j * 3) % 6]
            a = MOD_rnd() * 8 - 4
            stovel(x - .042, .13, z + .007, f, a), stovel(x + .036, .135, z + .007, f, a - 5)
    lada(-.61, .61, 0, .354, .60, .628, B_, .004)
    if form.LOD == 0:
        smuts("lera", (-.45, .02, .6287), (.31, 0, 0), (0, .31, 0), (0, 0, 1)), smuts("kladd1", (.05, .02, .6285), (.40, 0, 0), (0, .31, 0), (0, 0, 1))
        for s in (-1, 1):
            smuts("jord", (s * .6008, .01, .002), (0, .32, 0), (0, 0, .13), (s, 0, 0), .2, .5), smuts("tejp", (s * .6011, .04, .28), (0, .24, 0), (0, 0, .24), (s, 0, 0), .1, .7, .1, .7)
    kol(-.60, .60, 0, .35, 0, .622)


# ---------------------------------------------------------------- lek
@sliten("tra", 0)
def kloss(x, y, z, a, b, c, m, rz=0):
    with at(x, y, z, rz=rz):
        lada(-a / 2, a / 2, -b / 2, b / 2, 0, c, m, .003 + .003 * MOD_rnd())


@sliten("plast")
def leklada(x, y, z, w, d, h, f):
    lada(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + .008, K_ + f, 0)
    for s in (-1, 1):
        lada(x + s * w / 2 - .006, x + s * w / 2 + .006, y - d / 2, y + d / 2, z, z + h, K_ + f, .003)
        lada(x - w / 2 + .006, x + w / 2 - .006, y + s * d / 2 - .006, y + s * d / 2 + .006, z, z + h - .002, K_ + f, .003)
    if form.LOD == 0:                                                                  # etikett som någon har pillat på
        e_, g_ = .05 + .04 * MOD_rnd(), (MOD_rnd() - .5) * .10
        with at(x + g_, y + d / 2 + .0064, z + h * .55, ry=8 * MOD_rnd() - 4):
            platta([(-e_ / 2, -.014), (e_ / 2, -.015), (e_ / 2 - .012, .002), (e_ / 2 - .006, .013), (-e_ / 2, .015)], 0, .0006, K_ + "creme", 0) if False else profil([(0, -.015), (.0006, -.015), (.0006, .015), (0, .015)], -e_ / 2, e_ / 2, K_ + "creme", 0)


@sliten("plast")
def innehall(x, y, z, w, d, sort, n=16):
    q = form.MOD.rnd
    for i in range(n if sort < 2 else 5):
        a, b, r = x + (q.random() - .5) * (w - .07), y + (q.random() - .5) * (d - .07), q.random() * 180
        c = FYRA[q.randrange(6)]
        if sort == 0:
            kloss(a, b, z - .02 + i * .0032, .05, .05, .05 if i % 3 else .025, B_ if i % 4 == 0 else K_ + c, r)
        elif sort == 1:
            klump(a, b, z + .02 + i * .002, .036, .036, .036, K_ + c)
        else:
            with at(a, b, z + i * .012, rz=r, rx=6 * i - 12):
                bil(c)


@sliten("plat", 1)
def bil(f, s=1., borta=None):
    with at(s=s):
        platta(runda(.09, .042, .008, k=2), .010, .028, K_ + f, .003)
        loft([(-.004, 0, .028, .028, .018), (-.004, 0, .045, .020, .015)], K_ + "morkgra", 10)
        for x in (-.028, .028):
            for y in (-.021, .021):
                hjul(x, y, .011, .011, .008, K_ + "svart", K_ + "ljusgra", "y") if form.LOD == 0 and (x, y) != borta else None


@sliten("plast")
def burkar(x, y, z):
    for i, f in enumerate(("rod", "gul", "bla")):
        svarv([(.030, 0), (.034, .09), (.031, .09), (.028, .006), (0, .006)], K_ + f, 16, x=x - .085 + i * .085, y=y + .012 * (-1) ** i, z=z)
        for k in range(5):
            a = k * 1.26 + i
            ror([(x - .085 + i * .085 + .010 * cos(a), y + .012 * (-1) ** i + .010 * sin(a), z + .008), (x - .085 + i * .085 + .026 * cos(a), y + .012 * (-1) ** i + .026 * sin(a), z + .135 + .012 * (k % 3))], .0038, K_ + FYRA[(k + i) % 6], 6)


@sliten("plast", 1)
def bokrad(x, y, z, n=9, v=0):
    """Barnböcker, 30 cm."""
    with HB.utan(): gamla_bokrad(x, y, z, n, v)
    HB.rad(x - .15, x + .145, y - .07, z, .245, .17, ("barn",), stapel=False)


def gamla_bokrad(x, y, z, n, v):
    """Byggs och kastas: drar samma slumptal som förut, så att resten av modellen inte ändras."""
    p = x - .15
    for i in range(n):
        t, h, d = .012 + .018 * MOD_rnd(), .17 + .07 * MOD_rnd(), .14 + .04 * MOD_rnd()
        with at(p + t / 2, y + .02, z, ry=(0 if i < n - 2 else -9 - 4 * (i - n + 2))):
            lada(-t / 2, t / 2, -d / 2, d / 2, 0, h, K_ + FYRA[(i * 5 + v) % 6], .0015), lada(-t / 2 + .0015, t / 2 - .0015, -d / 2 + .003, d / 2 - .001, h - .001, h + .0035, K_ + "creme", 0)
        p += t + .002
        if p > x + .14:
            break


@sliten("plast")
def pappershog(x, y, z):
    for i in range(6):
        with at(x + .008 * MOD_rnd(), y + .008 * MOD_rnd(), z + i * .0065, rz=8 * MOD_rnd() - 4):
            lada(-.12, .12, -.09, .09, 0, .006, K_ + ("creme", "rosa", "gul", "creme", "turkos", "creme")[i], 0)


def flatkorg(x, y, z, f):
    svarv([(.095, 0), (.125, .10), (.129, .108), (.122, .108), (.092, .008), (0, .008)], "bjork", 22, x=x, y=y, z=z)
    for i in range(7):
        a = i * 2.4
        klump(x + .062 * cos(a) * (i > 0), y + .062 * sin(a) * (i > 0), z + .085 + .018 * (i % 2), .036, .034, .030, "tyg:" + ("rott", "senap", "blatt", "gront")[(i + f) % 4], .35, 2)


HYLLOR = (
    (("lada", "bla", 0), ("lada", "rod", 1), ("lada", "gul", 0), ("lada", "gron", 2), ("spel",), ("nalle",)),
    (("korg", 0), ("bocker", 1), ("lada", "orange", 2), ("spel",), ("lada", "turkos", 1), ("bocker", 3)),
    (("lada", "gul", 1), ("papper",), ("korg", 2), ("burkar",), ("bocker", 2), ("lada", "rod", 0)),
    (("djur",), ("lada", "turkos", 0), ("bocker", 4), ("nalle", "ljusgra"), ("korg", 1), ("lada", "orange", 1)),
    (("bocker", 5), ("spel",), ("lada", "gron", 2), ("burkar",), ("djur",), ("papper",)),
    (("lada", "rosa", 1), ("nalle", "brun"), ("lada", "bla", 0), ("korg", 3), ("bocker", 0), ("djur",)))
SILU = {                                                                             # trädjur i genomskärning (x, z), ungefär 10 cm
    "anka": ((-.045, .0), (.03, .0), (.05, .025), (.052, .045), (.03, .04), (.012, .042), (.014, .06), (.004, .08), (-.018, .084), (-.034, .072), (-.052, .066), (-.036, .056), (-.03, .042), (-.048, .025)),
    "hare": ((-.04, 0), (.035, 0), (.045, .02), (.036, .045), (.01, .052), (-.008, .058), (-.004, .10), (-.014, .102), (-.02, .066), (-.028, .10), (-.037, .098), (-.036, .06), (-.05, .045), (-.04, .03)),
    "hast": ((-.045, 0), (-.03, 0), (-.026, .034), (.022, .034), (.026, 0), (.041, 0), (.044, .055), (.02, .064), (-.018, .062), (-.028, .098), (-.036, .104), (-.062, .08), (-.056, .070), (-.042, .074), (-.046, .04)),
    "gran": ((-.008, 0), (.008, 0), (.008, .02), (.042, .02), (.02, .05), (.032, .05), (.012, .078), (.020, .078), (0, .11), (-.020, .078), (-.012, .078), (-.032, .05), (-.02, .05), (-.042, .02), (-.008, .02))}


@sliten("tra", 1)
def tradjur(x, y, z, sort, f, rz=0, s=1.):
    with at(x, y, z, rz=rz, s=s):
        with at(0, -.011, 0, rx=90, s=1):
            with at(0, 0, -.022):
                platta([(a, b) for a, b in SILU[sort]], 0, .022, B_ if f == "bjork" else K_ + f, .0012)



def hyllslitage(x0=-.6, x1=.6, d=.39, z=.799, h=.70):
    """Använd björkhylla: tusch, muggringar och skrap på skivan, klistermärkesrester och kludd på gavlarna."""
    if form.LOD:
        return
    q, e_ = form.MOD.rnd, .0007
    for namn, b, (u, v) in (("stank", .30, (.30, .10)), ("under", .36, (.30, .30)), ("tusch", .34, (.05, .55))):
        x, w = x0 + .02 + (x1 - x0 - .04 - b) * q.random(), min(d - .03, b)
        slitruta(namn, [(x, .012, z + e_), (x + b, .012, z + e_), (x + b, .012 + w, z + e_), (x, .012 + w, z + e_)], (0, 0, 1), u, u + .36, v, v + .36 * w / b)
        e_ += .0004
    for s in (-1, 1):
        x = (x1 if s > 0 else -x1) + s * .0098
        smuts("jord", (x + s * .0002, .01, .012), (0, .36, 0), (0, 0, .12), (s, 0, 0), .2, .55)
        for namn, b, y, zz in (("tejp", .30, .03, .16 + (h - .50) * q.random()), ("kladd1" if s > 0 else "kladd2", .34, .02, .12), ("tusch", .28, .06, .10 + .2 * q.random())):
            o = s * {"tejp": .0008, "tusch": .0004}.get(namn, 0)
            slitruta(namn, [(x + o, y, zz), (x + o, y + b, zz), (x + o, y + b, zz + b), (x + o, y, zz + b)], (s, 0, 0), .15, .75, .15, .75)


def hylla_lek(v=0):
    """Låg öppen hylla 1,2 x 0,38 x 0,8 med lådor, klossar, spel, böcker."""
    for x in (-.6, -.2, .2, .6):
        lada(x - .009, x + .009, .008, .38, .06, .78, B_, .002, adr=2)
    for z, d in ((.05, .38), (.41, .378), (.78, .39)):
        lada(-.61, .61, 0, d, z, z + .019, B_, .003)
    lada(-.6, .6, 0, .008, .069, .78, B_, 0)
    lada(-.57, .57, .03, .35, 0, .05, B_, .002)
    for k, (typ, *a) in enumerate(HYLLOR[v]):
        x, z = (k % 3 - 1) * .4, (.069, .429)[k // 3]
        if typ == "lada":
            leklada(x, .20 + .02 * MOD_rnd(), z, .34, .30, .17, a[0]), innehall(x, .20, z + .10, .34, .30, a[1], 14)
        elif typ == "spel":
            for i in range(6):                                                      # spel och pussel
                with at(x - .02, .2, z + i * .036, rz=(3, -2, 1, -4, 2, 0)[i]):
                    lada(-.14, .14, -.12, .12, 0, .034, K_ + ("orange", "creme", "turkos", "lila", "gul", "rod")[(i + v * 2) % 6], .002)
                    bild(("bok7", "bok2", "bok8", "bok10", "bok14", "bok5")[(i + v * 2) % 6], 0, .1225, .017, .12, .024)
                    if form.LOD == 0 and i % 2 == v % 2:
                        s_ = 1 if i % 4 < 2 else -1
                        lada(s_ * .1408 - .0006, s_ * .1408 + .0006, .085, .1206, .004, .030, K_ + "creme", 0), lada(s_ * .125 - .0165, s_ * .125 + .0165, .1206, .1218, .004, .030, K_ + "creme", 0)
        elif typ == "nalle":                                                        # staplingsringar och nalle
            for i in range(3):
              with slitet("tra", 1):
                svarv([(.012, 0), (.052 - i * .01, .004), (.055 - i * .01, .014), (.052 - i * .01, .024), (.012, .028)], K_ + FYRA[i], 20, x=x - .08, y=.2, z=z + i * .028)
            cyl(x - .08, .2, z + .084, z + .131, .011, B_, 12), klump(x - .08, .2, z + .141, .02, .02, .02, K_ + "gul")
            with at(x + .08, .22, z, rz=10, s=.62):
                nalle(a[0] if a else "nalle", FYRA[v % 6])
        elif typ == "djur":
            for i, (d_, f, u, w, r) in enumerate((("hast", "brun", -.12, .20, 12), ("anka", "gul", -.01, .25, -18), ("hare", "bjork", .10, .22, 8), ("gran", "gron", .05, .13, 0), ("hast", "bjork", -.07, .12, -160))):
                tradjur(x + u, w, z, d_, f, r)
        elif typ == "bocker":
            bokrad(x, .2, z, 10, a[0])
        elif typ == "korg":
            flatkorg(x, .2, z, a[0])
        elif typ == "papper":
            pappershog(x, .2, z), pappershog(x - .01, .2, z + .042)
        elif typ == "burkar":
            burkar(x, .22, z)
    hyllslitage()
    if v == 0:
        with at(-.38, .2, .799, rz=20, s=2.4):
            bil("rod")
        kloss(.05, .2, .799, .06, .06, .06, K_ + "gul", 12), kloss(.13, .19, .799, .06, .06, .06, B_, -8), kloss(.09, .195, .859, .12, .06, .03, K_ + "bla", 4)
        with at(.42, .18, .799, rx=-14):
            bild("teckning11", 0, .0, .1, .22, .165, rygg=True)
    elif v == 1:
        with at(-.40, .19, .799, rz=-14):
            nalle("nalle", "bla")
        with at(.08, .2, .799, rz=9):
            lada(-.12, .12, -.09, .09, 0, .022, K_ + "turkos", .002), lada(-.10, .11, -.085, .08, .0225, .040, K_ + "rod", .002)
        with at(.42, .2, .799, rz=-35, s=2.2):
            bil("gul")
    elif v == 3:
        for i, (d_, f) in enumerate((("hast", "bla"), ("gran", "gron"), ("anka", "gul"), ("hare", "rod"))):
            tradjur(-.40 + i * .13, .19 + .03 * (i % 2), .799, d_, f, (10, 0, -25, 14)[i], 1.25)
        leklada(.34, .2, .799, .26, .22, .12, "gul"), innehall(.34, .2, .85, .26, .22, 0, 12)
    elif v == 4:
        flatkorg(-.38, .2, .799, 2), bokrad(.02, .2, .799, 8, 3)
        with at(.42, .18, .799, rx=-14):
            bild("teckning8", 0, .0, .1, .22, .165, rygg=True)
    elif v == 5:
        with at(.38, .19, .799, rz=16):
            nalle("creme", "bla")
        with at(-.34, .2, .799, rz=-16, s=2.3):
            bil("gron")
        svarv([(.05, 0), (.058, .10), (.053, .10), (.045, .006), (0, .006)], K_ + "orange", 18, x=.03, y=.2, z=.799)
    else:
        burkar(-.38, .2, .799), pappershog(.02, .2, .799)
        for i in range(4):
            kloss(.36 + (i % 2) * .062, .2 + .004 * i, .799 + (i // 2) * .06, .06, .06, .06, K_ + FYRA[i] if i else B_, 7 * i - 9)
    kol(-.61, .61, 0, .39, 0, .80)


@sliten("plast")
def oppen_bok(x, y, rz, a, b):
    with at(x, y, 0, rz=rz):
        for s, r in ((-1, a), (1, b)):
            duk(lambda u, v: (s * (.004 + .17 * u), -.12 + .24 * v, .012 + .010 * sin(pi * min(1, u * 1.1)) - .008 * u), K_ + "creme", 5, 1, .008)
        lada(-.180, .180, -.124, .124, 0, .0035, K_ + "bla", .001)


@sliten("plast")
def golvlek(v=0):
    """Saker som ligger framme på golvet, ungefär 1 x 0,9 m."""
    q = form.MOD.rnd
    if v == 0:
        klump(-.30, .18, .11, .11, .11, .11, K_ + "rod", 0, 4), oppen_bok(.12, .20, 24, 0, 0)
        with at(.34, -.10, 0, rz=150):
            nalle("creme", "rod")
        with at(-.10, -.24, 0, rz=35, s=2.0):
            bil("bla")
        with at(.05, -.30, 0, rz=70, s=1.8):
            bil("gron")
        for i in range(7):
            kloss(-.42 + .13 * i + .05 * q.random(), -.06 + .16 * (q.random() - .5), 0, .06, .06, .06 if i % 2 else .03, B_ if i % 3 == 0 else K_ + FYRA[i % 6], q.random() * 90)
    else:
        for i, (x, y, r, t) in enumerate(((-.22, .10, 14, 10), (.12, .20, -22, 6), (.20, -.16, 40, 0))):
            with at(x, y, .0008 + i * .0006, rz=r, rx=-90):
                bild(f"teckning{t}", 0, 0, 0, .29, .217) if t else tomt(K_ + "creme")
        for i in range(8):
            x, y, r = -.36 + .10 * i, -.05 + .22 * (q.random() - .5), q.random() * 6
            l = .030 + .062 * q.random()
            ror([(x, y, .005), (x + l * cos(r), y + l * sin(r), .005)], .0045, K_ + FYRA[i % 6], 8)
        with at(-.30, -.22, 0, rz=20):
            leklada(0, 0, 0, .26, .18, .09, "turkos"), innehall(0, 0, .055, .26, .18, 0, 12)
        kudde(.40, .26, .0, .36, .34, .11, "senap", 33)


def hyllplan():
    """Väggfast hyllplan på konsoler, 1 m, överkant 0. Hängs över barnens räckhåll."""
    lada(-.5, .5, 0, .22, -.02, 0, B_, .003)
    for x in (-.36, .36):
        lada(x - .012, x + .012, 0, .004, -.20, -.02, "stal", .001), lada(x - .012, x + .012, .004, .19, -.0245, -.0205, "stal", .001)
        ror([(x, .006, -.17), (x, .10, -.055), (x, .17, -.025)], .005, "stal", 8)
    if form.LOD == 0:
        smuts("kladd1", (.02, .01, .0007), (.30, 0, 0), (0, .20, 0), (0, 0, 1), 0, 1, .2, .8), smuts("under", (-.22, .01, .0005), (.24, 0, 0), (0, .20, 0), (0, 0, 1))
    leklada(-.34, .11, .0, .24, .18, .12, "gul"), bokrad(-.02, .10, 0, 9, 2), flatkorg(.33, .11, 0, 1)


@sliten("plast", bar=False)
def whiteboard():
    """Skrivtavla 1,2 x 0,8 m med magneter, teckning och pennhylla. Origo mitt på."""
    lada(-.58, .58, 0, .012, -.38, .38, K_ + "creme", 0)
    for a in ((-.6, .6, .38, .40), (-.6, .6, -.40, -.38)):
        lada(a[0], a[1], 0, .020, a[2], a[3], "stal", .002, adr=0)
    for s in (-1, 1):
        lada(s * .59 - .01, s * .59 + .01, 0, .020, -.38, .38, "stal", .002, adr=2)
    lada(-.30, .30, .0205, .075, -.405, -.397, "stal", .002)
    for i, f in enumerate(("rod", "bla", "gron")):
        ror([(-.22 + i * .14, .046, -.389), (-.10 + i * .14, .050, -.389)], .0075, K_ + f, 10)
    tavla("teckning12", .36, .0122, .02, .29, .217, .0012)
    for i, (x, z) in enumerate(((.27, .21), (.45, .21), (.34, -.08), (-.50, .30), (-.42, .31))):
        svarv([(.013, 0), (.013, .005), (0, .007)], K_ + FYRA[i], 14, x=x, y=0, z=0) if False else klump(x, .0165, z, .013, .006, .013, K_ + FYRA[i], 0, 2)
    if form.LOD == 0:
        slitruta("tusch", [(-.52, .0126, -.30), (.16, .0126, -.30), (.16, .0126, .30), (-.52, .0126, .30)], (0, 1, 0))
        smuts("kladd2", (-.56, .0123, -.36), (.62, 0, 0), (0, 0, .62), (0, 1, 0)), smuts("strak", (-.57, .0121, -.37), (1.14, 0, 0), (0, 0, .30), (0, 1, 0))


@sliten("plast")
def nalle(m="nalle", rosett="rod"):
    """Sittande nalle, 30 cm: en mjuk kropp i ett stycke, inte hopsatta kulor."""
    c = "plysch_" + m
    D = [(0, 0, .080, .058, .048, .066), (0, .004, .130, .040, .035, .038), (0, .012, .212, .054, .049, .048)]
    for s in (-1, 1):
        D += [(s * .054, .006, .146, .022, .021, .022), (s * .078, .026, .118, .019, .019, .024), (s * .092, .050, .092, .019, .022, .021)]
        D += [(s * .042, .040, .034, .029, .032, .028), (s * .060, .080, .031, .025, .032, .025), (s * .068, .112, .037, .025, .017, .030)]
    mjuk(D, c, som=True)
    lost = {"creme": 1, "ljusgra": -1}.get(m, 0)                                       # örat som sitter löst
    for s in (-1, 1):                                                                # öron med ljus insida, tassar, ögon
        with at(s * .046, .002, .244, ry=s * 62 if s == lost else 0, rx=20 if s == lost else 0):
            klump(0, 0, .018, .022, .012, .022, c, 0, 3), klump(0, .008, .017, .014, .007, .014, K_ + "hud", 0, 2)
        klump(s * .069, .126, .040, .017, .007, .020, K_ + "hud", 0, 2), (klump(s * .023, .064, .223, .0052, .004, .0058, K_ + "svart", 0, 2) if (m, s) not in (("nalle", 1), ("ljusgra", 1)) else knapp(s * .0235, .0625, .223, "bla" if m == "nalle" else "brun"))
        klump(s * .022, .058, .160 - (.006 if s > 0 else 0), .021, .008, .013, "tyg:" + {"rod": "rott", "gul": "senap", "bla": "blatt", "gron": "gront"}.get(rosett, "rott"), 0, 2)
    klump(0, .061, .198, .026, .019, .020, K_ + "hud", 0, 3), klump(0, .079, .206, .009, .006, .0065, K_ + "svart", 0, 2), klump(0, .062, .158, .007, .008, .007, "tyg:" + {"rod": "rott", "gul": "senap", "bla": "blatt", "gron": "gront"}.get(rosett, "rott"), 0, 1)
    ror([(0, .0815, .200), (0, .0805, .191), (.007, .078, .186)], .0010, K_ + "svart", 4) if form.LOD == 0 else None
    if m in ("nalle", "creme"):                                                      # påsydd lapp
        x, y, z, t = (.022, .0475, .098, "tyg:prick") if m == "nalle" else (-.026, .0455, .076, "tyg:rander")
        with at(x, y, z, rz=-24 if x > 0 else 28, ry=9):
            klump(0, 0, 0, .0185, .0045, .0185, t, 0, 3)
            for k in range(9 if form.LOD == 0 else 0):
                a = k * 2 * pi / 9
                ror([(.0155 * cos(a), .0035, .0155 * sin(a)), (.0215 * cos(a), .0008, .0215 * sin(a))], .0007, K_ + "svart", 3)
    elif form.LOD == 0:                                                                # lagad söm på magen
        for k in range(7):
            z = .062 + k * .011
            ror([(-.006, .0475 - .10 * abs(z - .085) ** 1.1, z - .002), (0, .0495 - .10 * abs(z - .085) ** 1.1, z), (.006, .0475 - .10 * abs(z - .085) ** 1.1, z + .002)], .0008, K_ + "creme", 3)


def knapp(x, y, z, f):
    """Ett öga som någon har bytt mot en knapp."""
    with at(x, y, z, rx=-90):
        svarv([(.0075, 0), (.0080, .0015), (.0070, .0030), (.0050, .0024), (0, .0024)], K_ + f, 12)
        for s in (-1, 1):
            cyl(s * .0020, 0, .0024, .0030, .0010, K_ + "svart", 6)


@sliten("tra")
def klossar():
    """Ett bygge på golvet: torn, port, vägg och lösa klossar."""
    q = form.MOD.rnd
    z = 0
    for i, (a, f) in enumerate(((.12, "rod"), (.11, "gul"), (.10, "bla"), (.09, "gron"), (.08, "orange"), (.07, "gul"))):
        kloss(-.25, .1, z, a, a, .07, B_ if i % 2 else K_ + f, q.random() * 16 - 8)
        z += .07
    svarv([(.04, 0), (.0, .07)], K_ + "rod", 20, x=-.25, y=.1, z=z)
    for x in (.0, .22):
        for i in range(3):
            kloss(x, .12, i * .06, .06, .06, .06, K_ + FYRA[(i + int(x * 10)) % 6], q.random() * 12 - 6)
    kloss(.11, .12, .18, .30, .06, .03, B_, 2), kloss(.11, .12, .21, .12, .06, .06, K_ + "bla", -4)
    for i in range(5):
        kloss(-.05 + i * .068, -.12, 0, .06, .03, .06, B_ if i % 2 else K_ + FYRA[i], q.random() * 8 - 4)
    for i in range(3):
        kloss(-.02 + i * .068, -.12, .06, .06, .03, .06, K_ + FYRA[i + 2], q.random() * 8 - 4)
    for x, y, r, f in ((-.42, -.1, 20, "gul"), (-.30, -.24, 60, "bla"), (.36, -.04, 40, "rod"), (.40, .25, 10, "gron"), (-.05, .32, 75, "orange"), (-.45, .28, 33, "turkos")):
        kloss(x, y, 0, .06, .06, .06 if r % 2 else .03, K_ + f if r != 60 else B_, r)
    with at(.16, -.27, 0, rz=24, s=1.9):
        bil("rod")
    with at(-.15, -.30, 0, rz=-40, s=1.9):
        bil("gul", borta=(.028, .021))


def matta(kind):
    if kind == "bil":
        P, v = runda(2.4, 1.8, .06, k=5), .20
        P = [(x, y) for x, y in P if x + y < 2.1 - v] + [(1.2, .9 - v), (1.2 - v, .9)]
        P = sorted(P, key=lambda p: math.atan2(p[1], p[0]))
        c45 = math.sqrt(.5)

        def flik(a, b):                                                                # viker sig tillbaka över mattan
            w, l = v * c45 * (1 - b), b * v * c45
            t = b * 2.5
            o = .055 * sin(t) if t < pi else 0
            h_ = .004 + .055 * (1 - cos(t)) * .5
            x0, y0 = 1.2 - v / 2 + o * c45, .9 - v / 2 + o * c45
            s_ = (2 * a - 1) * w
            return (x0 - s_ * c45, y0 + s_ * c45, h_)
        duk(flik, "bilmatta", 6, 8, .006, uv=lambda p: (min(p[0] / 2.4 + .5, .995), min(p[1] / 1.8 + .5, .995)))
        platta(P, 0, .008, "bilmatta", .003, uv=lambda p: (p[0] / 2.4 + .5, p[1] / 1.8 + .5))
    else:
        r = R["tyg_vagor" if kind == "vagor" else "tyg_trasmatta"]
        if kind == "rund":
            for i, (a, c) in enumerate(((1.0, "tyg:gront"), (.82, "tyg:senap"), (.62, "tyg:gront"), (.42, "tyg:rott"), (.22, "tyg:senap"))):
                platta(rund(a, n=48), i * .002, .008 + i * .0022, c, .003)
        else:
            for i in range(4):                                                       # trasmatta i längder, samma väv
                platta(runda(.798 if i < 3 else .798, .9, .004, -1.2 + i * .8, 0, 1), 0, .007, "tyg:trasmatta", .002, uv=lambda p, i=i: (min(max((p[0] + 1.6 - i * .8) / .8, .004), .996), min(max((p[1] + .45) / .9, .004), .996)))


@sliten("plast", 1, bar=False)
def bokhylla():
    """Låg bokhylla med böckerna framåtvända, 1,1 m."""
    for x in (-.56, .56):
        platta([(0, 0), (.34, 0), (.34, .12), (.10, .92), (0, .92)], 0, .018, B_, .002) if False else None
        with at(x - .009, 0, 0):
            profil([(0, 0), (.34, 0), (.34, .10), (.12, .92), (0, .92)], 0, .018, B_, .002, adr=2)
    lada(-.55, .55, 0, .008, .05, .92, B_, 0)
    for i, (y, z) in enumerate(((.24, .05), (.165, .34), (.09, .63))):
        lada(-.55, .55, .008, y + .085, z, z + .012, B_, .002)
        lada(-.55, .55, y + .073, y + .085, z + .012, z + .075, B_, .002)
        for k in range(5):
            b = (i * 5 + k) + 1
            x = -.43 + k * .215
            with at(x + MOD_rnd() * .02, y + .045, z + .013, rx=14, rz=0):
                t = .009 + .006 * MOD_rnd()
                lada(-.093, .093, -t, 0, 0, .256, K_ + "creme", 0)
                bild(f"bok{b}", 0, .0026, .128, .19, .26)
                lada(-.096, -.0935, -t - .001, .0005, -.001, .258, K_ + FYRA[b % 6], 0)
    if form.LOD == 0:
        for q_ in (-1, 1):
            x = q_ * .5698
            for namn, w, y, z, o in (("kladd1" if q_ > 0 else "kladd2", .22, .02, .10, 0), ("tejp", .19, .03, .34, .0005), ("tusch", .20, .02, .22, .0003)):
                slitruta(namn, [(x + q_ * o, y, z), (x + q_ * o, y + w, z), (x + q_ * o, y + w, z + w), (x + q_ * o, y, z + w)], (q_, 0, 0), .2, .7, .2, .7)
    kol(-.57, .57, 0, .26, 0, .92)


def kudde(x, y, z, w, d, h, tyg, rz=0, rx=0):
    with at(x, y, z, rz=rz, rx=rx):
        n = 14 if form.LOD == 0 else 6 if form.LOD == 1 else 4
        bm = bmesh.new()
        fas = form.MOD.rnd.random() * 6
        skr = lambda a, b: 1 + (.10 * sin(a * 9 + fas) * sin(b * 7 + fas * 2) + .07 * sin((a + b) * 13 + fas) + .05 * sin((a - b) * 17)) * (1 if h > .05 else .5)     # skrynklor
        for s in (0, 1):
            V = [[bm.verts.new((w * (i / n - .5) * (1 - .06 * (1 - abs(2 * j / n - 1) ** 2)), d * (j / n - .5) * (1 - .06 * (1 - abs(2 * i / n - 1) ** 2)),
                                h * (.5 + (s - .5) * ((1 - (2 * i / n - 1) ** 4) * (1 - (2 * j / n - 1) ** 4)) ** .45 * (skr(i / n, j / n) if s else 1)))) for j in range(n + 1)] for i in range(n + 1)]
            for i in range(n):
                for j in range(n):
                    q = [V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]]
                    bm.faces.new(q if s else q[::-1])
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        obj(bm, "tyg:" + tyg, 100, adr=0)


def lasvra():
    """Läshörna: låg soffa av skumblock, kuddar, nalle och en uppslagen bok."""
    lada(-.65, .65, .0, .62, .0, .24, "tyg:galongron", .035, k="wood")
    lada(-.65, .65, .0, .17, .245, .56, "tyg:galongron", .035, k="wood")
    for i, (x, t, r) in enumerate(((-.42, "svamp", 6), (-.05, "prick", -9), (.38, "ravar", 8))):
        kudde(x, .25, .42, .36, .36, .13, t, r, 74)
    with at(.16, .40, .245, rz=-14):
        nalle("nalle", "bla")
    with at(-.28, .47, .252, rz=16):
        for s in (-1, 1):
            with at(0, 0, 0, ry=s * 7):
                lada(s * .098 - .096, s * .098 + .096, -.13, .13, 0, .008, K_ + "creme", 0)
                with at(s * .098, 0, .0086, rx=-90, rz=180):
                    bild("bok4" if s > 0 else "bok12", 0, 0, 0, .18, .25)
    kudde(.95, .35, .0, .52, .52, .16, "blad", 12), kudde(.98, .33, .13, .50, .50, .15, "faglar", 31)


@sliten("plast", 0, bar=False, zoner=((-.25, .35, .44, .20, 1), (-.25, .1, .50, .3, 1), (.2, .36, .27, .09, 1)))
def lekspis():
    """Lekkök i björk: spis med plattor, ugn, diskho, kran, hylla och grytor."""
    lada(-.45, .45, .0, .34, .05, .48, B_, .004, adr=0)
    lada(-.43, .43, .02, .31, 0, .05, K_ + "morkgra", .001)
    lada(-.465, .465, .0, .36, .48, .502, K_ + "ljusgra", .004)
    for x, r in ((-.33, .062), (-.16, .062)):
        for dy in (.10, .245):
            cyl(x, dy, .502, .506, r * (.85 if dy < .2 else 1), K_ + "svart", 24, .001)
    lada(-.44, -.055, .341, .355, .10, .40, K_ + "creme", .005), lada(-.39, -.105, .355, .3575, .15, .32, K_ + "svart", .003)
    ror([(-.38, .355, .365), (-.38, .38, .365), (-.115, .38, .365), (-.115, .355, .365)], .007, "stal", 8, .015)
    for i in range(4):
        with at(-.40 + i * .10, .341, .44, rx=-90):
            svarv([(.018, 0), (.018, .012), (.014, .018)], K_ + ("rod", "gul", "bla", "gron")[i], 14)
    lada(-.035, .20, .341, .355, .08, .46, K_ + "turkos", .005), lada(.21, .44, .341, .355, .08, .46, K_ + "turkos", .005)
    klump(.17, .362, .27, .012, .012, .012, B_), klump(.24, .362, .27, .012, .012, .012, B_)
    svarv([(.105, .012), (.105, .016), (.098, .016), (.09, .005), (0, .005)], "stal", 26, x=.22, y=.19, z=.497)
    ror([(.22, .05, .50), (.22, .05, .66), (.22, .15, .67), (.22, .15, .62)], .009, "stal", 10, .05)
    for x in (-.45, .432):
        lada(x, x + .018, .004, .12, .502, 1.0, B_, .003, adr=2)
    lada(-.45, .45, 0, .008, .502, 1.0, B_, 0), lada(-.43, .43, .008, .14, .80, .815, B_, .003)
    svarv([(.055, 0), (.058, .055), (.054, .055), (.05, .005), (0, .005)], K_ + "rod", 24, x=-.16, y=.245, z=.507)
    for s in (-1, 1):
        ror([(-.16 + s * .057, .235, .548), (-.16 + s * .075, .235, .548), (-.16 + s * .075, .255, .548), (-.16 + s * .057, .255, .548)], .004, K_ + "svart", 6)
    klump(-.17, .24, .545, .018, .018, .016, K_ + "orange"), klump(-.14, .25, .545, .018, .016, .016, K_ + "gron")
    svarv([(.05, 0), (.054, .018), (.051, .018), (.047, .004), (0, .004)], K_ + "morkgra", 24, x=-.33, y=.10, z=.507), ror([(-.33, .152, .518), (-.33, .26, .53)], .007, B_, 8)
    for i, c in enumerate(("gul", "bla", "rod")):
        svarv([(.02, 0), (.027, .05), (.025, .05), (.019, .005), (0, .005)], K_ + c, 16, x=-.32 + i * .085, y=.075, z=.815)
    for i in range(4):
        svarv([(.03, 0), (.062, .008), (.061, .011), (.03, .004), (0, .004)], K_ + ("turkos", "creme", "orange", "gron")[i], 24, x=.25, y=.075, z=.815 + i * .007)
    kol(-.465, .465, 0, .36, 0, .50), kol(-.45, .45, 0, .13, .50, 1.0)


@sliten("tra", 1)
def docksang():
    for x in (-.29, .29):
        profil(runda(.30, .34, .06, .17, .17, 5), x - .008, x + .008, B_, .003, adr=1)
    lada(-.28, .28, .03, .31, .09, .10, B_, 0)
    for y in (.035, .305):
        lada(-.282, .282, y - .007, y + .007, .10, .19, B_, .003)
    kudde(0, .17, .10, .54, .26, .06, "frotte"), kudde(-.18, .17, .15, .16, .22, .06, "stjarnor")
    klump(-.17, .17, .225, .046, .046, .05, K_ + "hud")
    klump(-.182, .17, .236, .049, .050, .05, K_ + "brun", .1)
    for s in (-1, 1):
        klump(-.132, .17 + s * .018, .237, .005, .005, .005, K_ + "svart", 0, 1)
    duk(lambda u, v: (-.11 + .37 * u, .06 + .22 * v, .19 + .035 * (1 - (2 * v - 1) ** 4) * (1 - .5 * u) + .004 * sin(u * 19 + v * 7)), "tyg:svamp", 12, 8, .008)
    kol(-.30, .30, .02, .32, 0, .30)


@sliten("plast", 1)
def staffli(fram=7, bak=3):
    """Tvåsidigt staffli med teckningar, burkar och pensel."""
    for s, t in ((1, fram), (-1, bak)):
        with at(0, 0, 0, rz=0 if s > 0 else 180):
            with at(0, .27, 0, rx=13.5):
                for x in (-.30, .30):
                    lada(x - .014, x + .014, -.012, .012, 0, 1.12, B_, .003)
                lada(-.286, .286, -.004, .004, .42, 1.08, K_ + "creme", .001)
                bild(f"vagg{t}", 0, .0055, .76, .40, .60)
                for x in (-.13, .13):
                    lada(x - .018, x + .018, .004, .016, 1.045, 1.085, "stal", .002)
                lada(-.286, .286, .004, .09, .36, .372, B_, .002), lada(-.286, .286, .08, .09, .372, .40, B_, .002)
                for i, c in enumerate(("rod", "gul", "bla", "gron")):
                    svarv([(.03, 0), (.03, .07), (.027, .07), (.026, .05), (0, .05)], K_ + c, 16, x=-.2 + i * .13, y=.043, z=.372)
                ror([(-.2, .043, .43), (-.185, .035, .60)], .004, B_, 6)
    kol(-.31, .31, -.27, .27, 0, 1.1)


# ---------------------------------------------------------------- skötrum
def tvattstall():
    """Lågt tvättställ för barn: ho i 50 cm höjd, spegel, tvål, pappershanddukar. 1,2 m brett med två hoar."""
    W, h = .60, .54
    for x in (-.30, .30):
        P = runda(.54, .40, .07, x, .21, 6)
        Q = runda(.40, .24, .09, x, .235, 6)
        n = len(P)
        bm = bmesh.new()
        ytter, inre = [[bm.verts.new((a, b, z)) for a, b in P] for z in (h - .122, h)], []
        for f_, z in ((1, h), (.94, h - .02), (.75, h - .10), (.25, h - .115)):
            inre.append([bm.verts.new((x + (a - x) * f_, .235 + (b - .235) * f_, z)) for a, b in Q])
        for A, B in (ytter, (ytter[1], inre[0]), *zip(inre, inre[1:])):
            for i in range(n):
                bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
        bm.faces.new(ytter[0][::-1]), bm.faces.new(inre[-1])
        obj(bm, K_ + "porslin", 40)
        cyl(x, .235, h - .1145, h - .112, .022, "stal", 16, .001)
        ror([(x, .06, h - .002), (x, .06, h + .09), (x, .16, h + .10), (x, .165, h + .075)], .012, "stal", 12, .035)
        ror([(x, .06, h + .095), (x, .055, h + .115), (x, .11, h + .128)], .006, "stal", 8, .01)
        ror([(x, .235, h - .121), (x, .235, h - .22), (x, .12, h - .24), (x, .12, h - .19), (x, .01, h - .19)], .018, K_ + "creme", 10, .035)
        lada(x - .22, x + .22, .001, .008, h + .20, h + .62, K_ + "ljusgra", .001)
        MOD_ruta("spegel", x, .0105, h + .41, .43, .41)
        kol(x - .27, x + .27, 0, .41, h - .12, h, "tiles")
        if form.LOD == 0:                                                            # kalk och tvålrester bakom kranen och på framkanten
            smuts("kalk", (x - .20, .012, h + .0007), (.40, 0, 0), (0, .098, 0), (0, 0, 1), .08, .92, .12, .88)
            smuts("rinn", (x - .20, .4107, h - .119), (.40, 0, 0), (0, 0, .118), (0, 1, 0), .0, 1., .30, 1.)
            hor = lambda f_, z, l: [(x + (a - x) * f_, .235 + (b - .235) * f_, z + l) for a, b in Q]          # hons insida, strax innanför godset
            I = hor(.252, h - .1138, 0)                                              # bottenplattan runt avloppet
            for i in range(n // 2 - 1):
                K = [I[i], I[i + 1], I[n - 2 - i], I[n - 1 - i]]
                yta("ring", K, [(.5 + (p[0] - x) / .34, .5 + (p[1] - .235) / .22) for p in K], (0, 0, 1))
            for (f1, z1), (f2, z2), rad in (((.932, h - .0205), (.745, h - .098), 0), ((.745, h - .0988), (.25, h - .1138), 1)):
                O, I = hor(f1, z1, .0), hor(f2, z2, .0)
                for i in range(n):
                    j = (i + 1) % n
                    K = [I[i], I[j], O[j], O[i]]
                    m = Vector((x, .235, h + .15)) - sum((Vector(p) for p in K), Vector()) / 4
                    yta("ring", K, [(.5 + (p[0] - x) / .34, .5 + (p[1] - .235) / .22) for p in K], m) if rad else yta("hinna", K, [(i / n, .12), ((i + 1) / n, .12), ((i + 1) / n, .9), (i / n, .9)], m)
            smuts("kladd1" if x < 0 else "under", (x - .15, .0118, h + .21), (.30, 0, 0), (0, 0, .18), (0, 1, 0), .1, .9, .1, .9)
    lada(-.045, .045, .0, .075, h + .16, h + .34, K_ + "creme", .012), lada(-.02, .02, .075, .082, h + .19, h + .23, K_ + "bla", .003)
    lada(.63, .87, .0, .10, h + .10, h + .40, K_ + "creme", .012), lada(.66, .84, .055, .085, h + .06, h + .101, K_ + "ljusgra", .002)
    tavla("hander", 0, .0, h + .57, .15, .21)


def MOD_ruta(mat, x, y, z, w, h):
    """Slät ruta mot +y i eget material."""
    X = T[-1]
    P = [E(X @ Vector((x + s * w / 2, y, z + t * h / 2))) for s, t in ((1, -1), (-1, -1), (-1, 1), (1, 1))]
    form.MOD.f.append((P, [(0, 0), (1, 0), (1, 1), (0, 1)], E(X.to_3x3().normalized() @ Vector((0, 1, 0))), mat, (form.LOD,), None))


def toalett():
    """Barntoalett, sitthöjd 30 cm."""
    p = K_ + "porslin"
    loft([(0, .30, 0, .10, .20), (0, .30, .03, .09, .185), (0, .31, .13, .10, .19), (0, .33, .22, .145, .215), (0, .335, .275, .155, .225)], p, 28)
    platta([(.158 * cos(a) * (1 - .10 * max(0, -sin(a))), .335 + .228 * sin(a)) for a in (2 * pi * i / nn(32, 10) for i in range(nn(32, 10)))], .275, .298, K_ + "creme", .008)
    platta([(.152 * cos(a), .335 + .22 * sin(a)) for a in (2 * pi * i / nn(32, 10) for i in range(nn(32, 10)))], .299, .312, K_ + "bla", .006)
    lada(-.165, .165, .0, .16, .27, .60, p, .025), lada(-.17, .17, .0, .167, .60, .625, p, .012)
    cyl(0, .085, .625, .633, .022, "stal", 16, .002)
    if form.LOD == 0:
        smuts("rinn", (-.140, .1608, .30), (.28, 0, 0), (0, 0, .298), (0, 1, 0), .0, 1.)
        smuts("under", (-.125, .22, .3127), (.25, 0, 0), (0, .24, 0), (0, 0, 1), .1, .9, .1, .9), smuts("kalk", (-.14, .008, .6257), (.28, 0, 0), (0, .15, 0), (0, 0, 1), .05, .95, .1, .9)
        S = [(.30, .0, .10, .20), (.30, .03, .09, .185), (.31, .13, .10, .19), (.33, .22, .145, .215), (.335, .272, .1545, .2245)]      # samma snitt som foten
        for namn, a0, a1, v0, v1 in (("jord", 0, 2, .42, .95), ("rinn", 1, 4, .1, 1.)):                                 # städrand nertill, ränder från ringen och ner
            zz = [s[1] for s in S[a0:a1 + 1]]
            for i in range(28):
                for (y0, z0, r0, q0), (y1, z1, r1, q1) in zip(S[a0:a1], S[a0 + 1:a1 + 1]):
                    w0, w1 = 2 * pi * i / 28, 2 * pi * (i + 1) / 28
                    K = [((r + .0012) * cos(w), y_ + (q_ + .0012) * sin(w), z) for y_, z, r, q_, w in ((y0, z0, r0, q0, w0), (y0, z0, r0, q0, w1), (y1, z1, r1, q1, w1), (y1, z1, r1, q1, w0))]
                    va, vb = [v0 + (v1 - v0) * (z - zz[0]) / (zz[-1] - zz[0]) for z in (z0, z1)]
                    yta(namn, K, [(i / 28, va), ((i + 1) / 28, va), ((i + 1) / 28, vb), (i / 28, vb)], (cos(w0 + .112) / r0, sin(w0 + .112) / q0, 0))
    kol(-.16, .16, 0, .54, 0, .31, "tiles"), kol(-.17, .17, 0, .165, .27, .625, "tiles")
    ror([(.32, .0, .52), (.32, .06, .52)], .006, "stal", 8), ror([(.32, .055, .52), (.44, .055, .52)], .006, "stal", 8)
    with at(.325, .055, .52, ry=90):
        svarv([(.02, 0), (.05, .001), (.05, .1), (.02, .101)], K_ + "creme", 22)


def skotbord():
    """Skötbord med utdragbar trappa, madrass, blöjor och korgar."""
    for x in (-.45, .432):
        lada(x, x + .018, 0, .72, 0, .90, B_, .003, adr=2)
    lada(-.45, .45, 0, .72, .885, .905, B_, .003), lada(-.432, .432, 0, .012, .0, .885, B_, 0)
    for x0, x1, y0, y1 in ((-.45, .45, 0, .018), (-.45, -.432, .018, .72), (.432, .45, .018, .72)):
        lada(x0, x1, y0, y1, .905, 1.06, B_, .003)
    kudde(0, .37, .905, .84, .66, .085, "galonbla")
    if form.LOD == 0:
        for s, d_ in ((-1, "kladd1"), (1, "kladd2")):
            x = -.4508 if s < 0 else .4508
            smuts(d_, (x, .12, .42), (0, .50, 0), (0, 0, .46), (s, 0, 0)), smuts("jord", (x + s * .0003, .01, .002), (0, .70, 0), (0, 0, .13), (s, 0, 0), .2, .7), smuts("tejp", (x + s * .0005, .20, .50), (0, .28, 0), (0, 0, .28), (s, 0, 0), .1, .7, .1, .7)
    lada(-.432, .06, .012, .70, .44, .456, B_, .002)
    lada(.06, .078, .012, .70, .0, .885, B_, .002, adr=2)
    for i in range(4):                                                               # trappan
        lada(.085, .425, .34 + (3 - i) * .11, .34 + (3 - i) * .11 + .16, .05 + i * .19, .072 + i * .19, B_, .003)
    lada(.082, .098, .36, .82, .0, .10, B_, .003), lada(.412, .428, .36, .82, .0, .10, B_, .003)
    for i, (z, f) in enumerate(((.02, "turkos"), (.456, "gul"))):
        for x in (-.31, -.07):
            leklada(x, .42, z, .22, .46, .17, f)
            for k in range(7):
                kudde(x, .24 + k * .055, z + .06, .19, .13, .028, "frotte", 0, 84) if form.LOD < 2 else None
    svarv([(.03, 0), (.032, .13), (.012, .155), (.012, .175)], K_ + "creme", 18, x=.37, y=.08, z=.905)
    lada(.17, .33, .03, .13, .905, .965, K_ + "bla", .010)
    kol(-.45, .45, 0, .72, 0, 1.0)


def krokrad():
    """Handdukar på låga krokar med djurskylt, 1,2 m."""
    lada(-.6, .6, 0, .016, .86, 1.06, B_, .003)
    for i in range(6):
        x = -.5 + i * .2
        tavla(SN(i + 8), x, .016, .975, .10, .1266, .003)
        ror([(x, .016, .885), (x, .05, .875), (x, .055, .895)], .004, "stal", 8, .015)
        t = ("rott", "blatt", "gront", "senap", "prick", "vagor")[i]
        L = .40 + .02 * (i % 3)
        duk(lambda u, v: (x + (u - .5) * (.03 + .13 * min(1, v * 2.2)), .036 + .012 * sin(u * 12 + i) * min(1, v * 2) + .010 * (1 - v), .895 - L * v), "tyg:" + t, 10, 8, .005)
    kol(-.6, .6, 0, .02, .86, 1.06)


# ---------------------------------------------------------------- vila
def madrass(t1="galonbla", t2="svamp", t3="stjarnor", djurm=True):
    lada(-.32, .32, -.65, .65, 0, .08, "tyg:" + t1, .022)
    kudde(0, .47, .078, .44, .28, .09, t3, 3)
    duk(lambda u, v: (-.31 + .63 * u + .012 * sin(v * 9), -.60 + .86 * v, .088 + .05 * (max(0, 1 - (2 * u - 1) ** 2)) ** .6 * (.6 + .4 * sin(v * 3)) + .010 * sin(u * 14 + v * 5) * sin(v * 8)), "tyg:" + t2, 16, 16, .014, uv=lambda p: (.03 + (p[0] + .33) / .92, .03 + (p[1] + .62) / .92))   # ett helt mönster, ingen skarv
    if djurm:
        with at(.17, .33, .115, rz=200, rx=-62, s=.72):
            nalle("nalle", "gul")
    kol(-.32, .32, -.65, .65, 0, .10)


def madrasstapel():
    for i in range(6):
        with at((.012, -.01, .006, -.014, .008, 0)[i], .33, i * .082, rz=(0, 1, -1.2, .6, -.5, 1)[i]):
            lada(-.65, .65, -.32, .32, 0, .08, "tyg:" + ("galonbla", "galongron")[i % 2], .022)
    for i, t in enumerate(("svamp", "blad", "ravar", "faglar")):
        kudde(-.36, .33, .50 + i * .055, .46, .40, .062, t, i * 3 - 4)
    for i, t in enumerate(("stjarnor", "prick", "rander")):
        kudde(.30, .33, .495 + i * .085, .44, .30, .10, t, 6 - i * 5)
    kol(-.65, .65, 0, .66, 0, .72)


# ---------------------------------------------------------------- väggen
def teckningsrad(v):
    """Teckningar i klädnypor på ett snöre, 2,4 m. Nollpunkten mitt i raden: med snöret i noll hamnade allt under marken när raden sattes ut i Game Master."""
    with at(0, 0, .11):
        ror([(-1.2 + 2.4 * i / 12, .012, .02 - .05 * (1 - (i / 6 - 1) ** 2)) for i in range(13)], .0022, K_ + "creme", 5)
        for s in (-1, 1):
            klump(s * 1.2, .008, .02, .008, .008, .008, "stal", 0, 1)
        A, B = (2, 7, 10, 4, 12, 6), (3, 8, 1, 11, 5, 9)                                  # två rader utan gemensamma teckningar: inga dubbletter i ett rum
        M_ = (A, B, A[2:] + A[:2], B[::-1], B[3:] + B[:3], A[::-1])[v]
        for i, t in enumerate(M_):
            x = -1.0 + i * .40
            z = .02 - .05 * (1 - (x / 1.2) ** 2)
            with at(x, .014, z, ry=(2, -3, 1, 3, -2, 0, -1)[i]):
                tavla(f"teckning{t}", 0, -.004, -.118, .29, .217, .0015)
                for s in (-.10, .10):
                    lada(s - .005, s + .005, -.008, .010, -.030, .030, B_, .001)


def vaggbilder(v):
    """Barnens stora målningar i två rader, 1,55 x 1,05 m."""
    for i, t in enumerate(((1, 4, 7, 2), (5, 8, 3, 6), (8, 1, 6, 4), (2, 7, 5, 3))[v]):
        tavla(f"vagg{t}", -.585 + i * .39, 0, (0, .05, -.03, .02)[i], .34, .51, .003)
        for s in (-1, 1):
            lada(-.585 + i * .39 + s * .14 - .012, -.585 + i * .39 + s * .14 + .012, .0066, .0076, (0, .05, -.03, .02)[i] + .235, (0, .05, -.03, .02)[i] + .262, K_ + FYRA[i], 0)


def skylt(r, w, h):
    tavla(r, 0, 0, 0, w, h, .006)


def anslagstavla():
    """Föräldrarnas tavla: kork i björkram med brev, matsedel, födelsedagar och en teckning."""
    lada(-.80, .80, 0, .010, -.50, .50, K_ + "nalle", 0)
    for a in ((-.83, .83, .5, .535), (-.83, .83, -.535, -.5), (-.835, -.8, -.5, .5), (.8, .835, -.5, .5)):
        lada(a[0], a[1], 0, .022, a[2], a[3], B_, .003)
    L = (("matsedel", -.57, .02, .36, .511, 0), ("brev1", -.20, .23, .21, .294, 2), ("brev2", .05, .20, .21, .294, -3), ("brev3", -.19, -.19, .21, .294, -1), ("fodelsedag", .50, .25, .50, .337, 0), ("teckning1", .12, -.22, .28, .21, 4), ("teckning6", .50, -.22, .30, .225, -2))
    for i, (r, x, z, w, h, v) in enumerate(L):
        with at(x, .010, z, ry=v):
            tavla(r, 0, 0, 0, w, h, .0015)
            for s in (-1, 1):
                klump(s * w * .42, .004, h / 2 - .02, .007, .006, .007, K_ + FYRA[(i + (s > 0)) % 6], 0, 1)
    kol(-.83, .83, 0, .022, -.53, .53)


def serveringsvagn():
    """Köksvagn med kantiner, tallrikar och muggar."""
    for x in (-.40, .40):
        for y in (-.24, .24):
            ror([(x, y, .09), (x, y, .86)], .0125, "stal", 12)
            hjul(x, y, .045, .045, .026, K_ + "morkgra", K_ + "ljusgra", "x")
        ror([(x, -.24, .86), (x, .24, .86)], .0125, "stal", 12)
    for z in (.20, .50, .80):
        platta(runda(.80, .48, .02, k=3), z, z + .012, "stal", .002)
    if form.LOD == 0:
        for z, u in ((.20, .0), (.50, .15), (.80, .3)):
            smuts("under", (-.38, -.22, z + .0128), (.44, 0, 0), (0, .44, 0), (0, 0, 1), u, u + .7), smuts("kladd2", (-.04, -.22, z + .0126), (.42, 0, 0), (0, .44, 0), (0, 0, 1))
    for i, (x, f) in enumerate(((-.24, "orange"), (.03, "creme"))):
        lada(x - .125, x + .125, -.17, .17, .812, .90, "stal", .012), kudde(x, 0, .885, .235, .32, .04, "senap" if i == 0 else "frotte")
    for i in range(12):
        svarv([(.05, 0), (.095, .010), (.093, .013), (.05, .004), (0, .004)], K_ + ("creme", "ljusgra")[i % 2], 26, x=.28, y=-.08, z=.812 + i * .0085)
    for i in range(6):
        for k in range(2):
            svarv([(.024, 0), (.032, .07), (.030, .07), (.023, .005), (0, .005)], K_ + FYRA[(i + k) % 6], 16, x=-.27 + (i % 3) * .08, y=-.05 + i // 3 * .08, z=.512 + k * .022)
    loft([(.2, 0, .512, .06, .06), (.2, 0, .69, .06, .06), (.2, 0, .73, .04, .045), (.2, 0, .75, .048, .048)], K_ + "bla", 20)
    ror([(.255, 0, .71), (.30, 0, .70), (.30, 0, .60), (.258, 0, .57)], .008, K_ + "bla", 8, .03)
    kol(-.42, .42, -.26, .26, 0, .88, "metal")


def kuddring():
    """Samlingen: sju sittkuddar i ring, 2,2 m."""
    for i, t_ in enumerate(("rott", "blatt", "senap", "gront", "svamp", "faglar", "blad")):
        a = 2 * pi * i / 7
        kudde(.92 * cos(a), .92 * sin(a), 0, .40, .40, .09, t_, math.degrees(a))


def skarm():
    """Låg skärmvägg mellan barntoaletterna, 1,1 x 1,25 m, ryggen i väggen."""
    profil(runda(1.09, 1.13, .09, .55, .685, 6), -.014, .014, K_ + "turkos", .005)
    if form.LOD == 0:
        for s, d_, y, z in ((1, "kladd1", .62, .72), (-1, "kladd2", .60, .70), (1, "tejp", .45, .85)):
            x, r = s * (.0146 + .0004 * (d_ == "tejp")), .36
            slitruta(d_, [(x, y - r, z - r), (x, y + r, z - r), (x, y + r, z + r), (x, y - r, z + r)], (s, 0, 0))
    lada(-.022, .022, 1.06, 1.105, 0, 1.27, B_, .004, adr=2)
    kol(-.02, .02, 0, 1.1, 0, 1.25)


def koja():
    """Lekkoja: fyra störar, tygduk med öppning framåt, kudde och matta inuti. 1,25 m bred, 1,6 m hög."""
    H_, r0 = 1.36, .60
    for i in range(4):
        a = pi / 4 + i * pi / 2
        ror([(r0 * 1.04 * cos(a), r0 * 1.04 * sin(a), 0), (-.09 * cos(a + .25), -.09 * sin(a + .25), 1.62)], .0125, B_, 10)

    def F_(u, v):
        a = pi / 2 + .42 + u * (2 * pi - .84)
        h = .03 + (H_ - .03) * v
        r = r0 * (1 - v) + .07 * v
        kant = abs(((a - pi / 4) / (pi / 2)) % 1 - .5) * 2                              # 1 vid stören, 0 mitt emellan
        r *= .80 + .20 * kant ** 1.6 + .03 * (1 - v)
        r += .010 * sin(a * 21) * (1 - v) + .007 * sin(v * 9 + a * 5)
        return (r * cos(a) * 1.02, r * sin(a) * 1.02, h + .012 * sin(a * 11) * (1 - v))
    duk(F_, "tyg:blad", 56, 12, .004)
    if form.LOD == 0:                                                                  # smutsig fåll, kludd i barnhöjd och en lagning
        def yta(u, v, o):
            p = Vector(F_(u, v)); m = Vector((p.x, p.y, 0)).normalized()
            return p + m * o
        def pa(namn, u0, u1, v0, v1, o, c=(0, 0, 1, 1)):
            for i in range(12):
                for j in range(4):
                    a, b, k, l = u0 + (u1 - u0) * i / 12, u0 + (u1 - u0) * (i + 1) / 12, v0 + (v1 - v0) * j / 4, v0 + (v1 - v0) * (j + 1) / 4
                    P = [yta(a, k, o), yta(b, k, o), yta(b, l, o), yta(a, l, o)]
                    n_ = (P[1] - P[0]).cross(P[3] - P[0]).normalized()
                    n_ = -n_ if n_.dot(Vector((P[0].x, P[0].y, 0))) < 0 else n_
                    f_ = lambda t, x, y: x + (y - x) * t
                    slitruta(namn, P, tuple(n_), f_(i / 12, c[0], c[2]), f_((i + 1) / 12, c[0], c[2]), f_(j / 4, c[1], c[3]), f_((j + 1) / 4, c[1], c[3]))
        for i in range(5):
            pa("jord", i / 5, (i + 1) / 5, .004, .20, .0062, (i / 5, .0, (i + 1) / 5, .55))
        pa("kladd1", .02, .20, .16, .52, .0066, (.1, .1, .9, .9)), pa("kladd2", .80, .98, .14, .50, .0066, (.1, .1, .9, .9)), pa("tusch", .66, .80, .10, .36, .0070, (.1, .1, .8, .7))
    for s in (-1, 1):                                                                  # uppknuten flik i öppningen
        ror([(s * .20, .50, .42), (s * .27, .47, .40)], .006, K_ + "rod", 6)
    svarv([(.085, 1.30), (.095, 1.34), (.085, 1.38)], "tyg:rott", 16, 60, tat=False)
    platta(rund(.46, n=36), 0, .012, "tyg:senap", .004)
    kudde(-.16, -.16, .012, .40, .40, .13, "ravar", 24), kudde(.17, -.14, .012, .36, .36, .12, "prick", -18, 10)
    with at(.12, .12, .012, rz=-20, s=.8):
        nalle("ljusgra", "gul")
    def pa_duk(a, z, ut):                                                              # punkt på duken i riktningen a på höjden z, ut meter utanför; öppningen spänns över rakt
        U = lambda b: (b - pi / 2 - .42) / (2 * pi - .84)                              # noqa: E731
        da = a - pi / 2; v = (z - .03) / (H_ - .03)
        if abs(da) < .42:
            p = Vector(F_(1, v)).lerp(Vector(F_(0, v)), (da + .42) / .84); n = Vector((0, 1, .25))
        else:
            u = U(a) % (2 * pi / (2 * pi - .84)); p = Vector(F_(u, v)); n = Vector((cos(a), sin(a), .25))
        return Vector((p.x, p.y, z)) + n.normalized() * ut
    lina = lambda a: .93 - .022 * abs(sin((a - pi / 2) / .32 * pi / 2)) ** 1.5         # noqa: E731     knuten i duken vid varje vimpels mitt, svagt häng emellan
    ror([pa_duk(pi / 2 + k * .08, lina(pi / 2 + k * .08), .010) for k in range(-18, 19)], .0025, K_ + "creme", 5)
    for i in range(9):                                                                 # vimplarna sitter på snöret och ligger mot duken
        a0 = pi / 2 + (i - 4) * .32
        duk(lambda u, v: tuple(pa_duk(a0 + (u - .5) * .30 * (1 - .92 * v), lina(a0 + (u - .5) * .30) - .10 * v, .010 + .004 * sin(v * pi))), "tyg:" + ("rott", "senap", "blatt", "gront")[i % 4], 4, 4, .0015)
    kol(-.42, .42, -.42, .30, 0, .9)


@sliten("tyg")
def klanning(liv, kjol, L=.60):
    """Prinsessklänning på galge: puffärmar, vid kjol i två lager och skärp. Origo = galgens krok, framsidan mot +y."""
    q = form.MOD.rnd.random() * 6
    loft([(0, 0, -.27, .062, .036), (0, 0, -.20, .072, .042), (0, 0, -.12, .084, .044), (0, 0, -.075, .078, .036), (0, -.004, -.055, .046, .026)], liv, 22)
    for k, (b, l, m) in enumerate(((.15, L, kjol), (.165, L * .72, liv))):
        duk(lambda u, v: ((.064 + .004 * k + b * v ** .75 + .012 * sin(u * 2 * pi * 9 + q + k) * v) * cos(u * 2 * pi), (.040 + .004 * k + b * .52 * v ** .75 + .012 * sin(u * 2 * pi * 9 + q + k) * v) * sin(u * 2 * pi), -.262 - (l - .27) * v + (.018 * abs(sin(u * 2 * pi * 4.5)) * v if k else 0)), m, 54, 6, .003)
    for s in (-1, 1):
        mjuk([(s * .098, 0, -.100, .034, .032, .030), (s * .112, .004, -.122, .028, .028, .024)], kjol, .012)
    ror([(.068 * cos(a), .041 * sin(a), -.262) for a in [i * 2 * pi / 20 for i in range(21)]], .008, K_ + "gul", 8)
    for s in (-1, 1):
        klump(s * .018, .046, -.262, .017, .007, .012, K_ + "gul", 0, 2)


def stjarna(x, y, z, r, f, n=5, inre=.42, t=.004):
    """Stjärna i tyg, framsidan mot +y."""
    with at(x, y, z, rx=-90):
        platta([((r if k % 2 == 0 else r * inre) * sin(k * pi / n), -(r if k % 2 == 0 else r * inre) * cos(k * pi / n)) for k in range(2 * n)], 0, t, f, .001)


@sliten("tyg")
def brandjacka():
    """Mörk brandjacka med gula reflexband."""
    jacka(0, 0, -.005, K_ + "morkgra", .50)
    for z in (-.455, -.33, -.20):
        for h, r, f in ((0, .0075, "ljusgra"), (.013, .0075, "gul"), (-.013, .0075, "gul")):
            ror([(.103 * cos(a), .056 * sin(a), z + h) for a in [k * 2 * pi / 22 for k in range(23)]], r, K_ + f, 6)


@sliten("tyg")
def riddare():
    """Riddartunika: grå brynja, röd vapenrock med gul stjärna."""
    q = 1.3
    jacka(0, 0, -.005, K_ + "ljusgra", .40)
    for s in (0, 1):
        duk(lambda u, v: ((u - .5) * (.155 + .05 * v), (1 - 2 * s) * (.066 + .010 * v + .006 * sin(u * 9 + q)), -.055 - .47 * v), "tyg:rott", 12, 5, .003)
    stjarna(0, .083, -.20, .052, K_ + "gul"), ror([(.104 * cos(a), .080 * sin(a), -.33) for a in [k * 2 * pi / 20 for k in range(21)]], .009, K_ + "brun", 8)


def mantel(tyg, foder, L=.62):
    """Slängkappa på krok, bred framtill synlig rygg, med krage."""
    q = form.MOD.rnd.random() * 6
    for d, t in ((0, tyg), (.007, foder)):
        duk(lambda u, v: ((u - .5) * (.15 + .25 * v ** .7), .035 - d + (.018 + .016 * v) * sin(u * 2 * pi * 3.5 + q) - .05 * (2 * u - 1) ** 2, -.06 - .02 * (2 * u - 1) ** 2 - (L - .06) * v), "tyg:" + t, 28, 8, .003)
    ror([(-.075, .0, -.075), (-.05, .038, -.055), (0, .05, -.05), (.05, .038, -.055), (.075, .0, -.075)], .013, "tyg:" + foder, 10, .02)


def with_stjarna():
    """Stjärnan på manteln: ena spetsen har släppt och hänger framåt."""
    with at(.004, .076, -.275, ry=13, rx=-9):
        with slitet("tyg"):
            stjarna(0, 0, 0, .075, K_ + "gul")


@sliten("plast", 1)
def utkladning():
    """Utklädningsställ: prinsessa, hjälte, brandman och riddare på galgar, trollkarlshatt, krona, hjälm, sköld och träsvärd."""
    for x in (-.62, .62):
        ror([(x, -.19, .01), (x, 0, .36), (x, 0, 1.08)], .014, B_, 10, .1), ror([(x, .19, .01), (x, 0, .36)], .014, B_, 10)
    ror([(-.67, 0, 1.04), (.67, 0, 1.04)], .013, B_, 12), ror([(-.62, 0, .30), (.62, 0, .30)], .010, B_, 10)
    for i, (x, r) in enumerate(((-.43, 24), (-.12, -16), (.17, 14), (.44, -10))):
        with at(x, .015, 1.015, rz=r):
            ror([(0, 0, .035), (0, .012, .050), (0, .022, .030), (0, 0, .004)], .0025, "stal", 6)
            with HB.utan() if i > 1 else nullcontext(): ror([(-.085, 0, -.055), (0, 0, -.018), (.085, 0, -.055)], .006, B_, 8, .02)
            if i == 0:
                klanning(K_ + "rosa", "tyg:prick")
            elif i == 1:                                                              # hjältemantel
                mantel("blatt", "rott"), with_stjarna()
            elif i == 2:
                with HB.utan(): brandjacka()
            else:
                with HB.utan(): riddare()
    for namn, x, r in (("Brandrock", .16, 52), ("Riddarrock", .42, 56)):                  # sydda som kapprummets jackor, hängda på breda barngalgar
        s_ = form.MOD.rnd.getstate()
        with at(x, .015, 1.015, rz=r): ror([(-.096, 0, -.0305), (0, 0, .005), (.096, 0, -.0305)], .0055, B_, 8, .02); ytterplagg(namn, 0, -.042, 0, galge=True, mat="utkladplagg")
        form.MOD.rnd.setstate(s_)
    svarv([(.13, 0), (.165, .17), (.170, .185), (.160, .185), (.125, .01), (0, .01)], "bjork", 24, x=-.36, y=.02, z=.012)
    mossa(-.41, .04, .11, "rod", 40)
    with at(-.31, -.02, .10, rx=12, ry=10):                                           # trollkarlshatt
        svarv([(.115, 0), (.118, .004), (.070, .012), (.046, .10), (.024, .19), (.0, .26)], "tyg:blatt", 26, 60, tat=False)
        for a, h in ((.4, .05), (1.5, .10), (2.4, .045), (3.3, .13)):
            klump(.058 * (1 - h * 3) * cos(a) + .016 * cos(a), .058 * (1 - h * 3) * sin(a) + .016 * sin(a), h, .010, .010, .010, K_ + "gul", 0, 1)
    with at(-.06, .06, .012, rz=20):                                                  # krona
        svarv([(.062, 0), (.066, .004), (.066, .030), (.060, .030), (.060, .004)], K_ + "gul", 24, tat=False)
        for k in range(8):
            a = k * pi / 4
            with at(.063 * cos(a), .063 * sin(a), .028, rz=math.degrees(a)):
                svarv([(.017, 0), (.0, .038)], K_ + "gul", 8), klump(0, 0, .040, .006, .006, .006, K_ + ("rod", "bla")[k % 2], 0, 2)
    with at(.18, .03, .012, rz=-25):                                                  # brandhjälm
        loft([(0, -.01, 0, .118, .150), (0, -.01, .008, .118, .150), (0, 0, .014, .090, .108), (0, 0, .055, .088, .104), (0, 0, .092, .070, .084), (0, 0, .115, .040, .050), (0, 0, .122, .012, .016)], K_ + "rod", 26)
        lada(-.010, .010, -.085, .085, .108, .128, K_ + "gul", .006), klump(0, .100, .055, .026, .010, .030, K_ + "gul", 0, 3)
    with at(.45, .10, .015, rx=14), slitet("tra", 1):                                 # sköld och svärd lutade mot stången
        with at(0, 0, .17, rx=-90):
            platta([(.12, -.15), (.12, .02), (.09, .10), (0, .17), (-.09, .10), (-.12, .02), (-.12, -.15)], 0, .012, K_ + "bla", .004)
            platta([(.02, -.145), (.02, .15), (-.02, .15), (-.02, -.145)], .0122, .0145, K_ + "gul", .001), platta([(.115, -.05), (.115, -.01), (-.115, -.01), (-.115, -.05)], .0146, .0165, K_ + "gul", .001)
    with at(.565, .10, .012, rx=13, ry=4), slitet("tra", 1):
        lada(-.017, .017, -.005, .005, .14, .50, B_, .003, adr=2), lada(-.062, .062, -.009, .009, .115, .14, K_ + "rod", .003), cyl(0, 0, .0, .115, .012, B_, 12)
    kol(-.65, .65, -.17, .17, 0, 1.05)


@sliten("tra", 0, zoner=((.225, .12, .59, .06, 2), (.225, -.12, .59, .06, 2), (.40, 0, .59, .07, 2), (.0, 0, .47, .15, 2), (.42, .14, .17, .10, 3), (.42, -.14, .17, .10, 3), (-.42, .14, .17, .10, 3), (-.42, -.14, .17, .10, 3), (0, .14, 0, .13, 2), (0, -.14, 0, .13, 2)))
def gunghast():
    """Gunghäst i trä med mjuk sadel och garnman. 85 cm lång, 70 cm hög, nosen mot +x."""
    for s in (-1, 1):
        ror([(-.42 + .84 * t, s * .14, .014 + .16 * (2 * t - 1) ** 2) for t in [k / 14 for k in range(15)]], .018, K_ + "rod", 10)
        for x in (-.17, .17):
            ror([(x * 1.25, s * .14, .014 + .16 * (x * 1.25 / .42) ** 2), (x, s * .085, .34)], .019, B_, 12)
    for x in (-.30, .30):
        ror([(x, -.14, .014 + .16 * (x / .42) ** 2), (x, .14, .014 + .16 * (x / .42) ** 2)], .012, B_, 10)
    mjuk([(-.15, 0, .39, .12, .10, .098), (0, 0, .385, .14, .092, .085), (.13, 0, .40, .10, .088, .095), (.21, 0, .47, .070, .056, .085), (.265, 0, .555, .056, .046, .080), (.305, 0, .625, .056, .044, .050), (.365, 0, .600, .055, .036, .038), (.40, 0, .585, .032, .032, .032)], B_, .017)
    for s in (-1, 1):
        mjuk([(.262, s * .030, .690, .014, .012, .032)], B_, .010), klump(.335, s * .044, .640, .009, .006, .010, K_ + "svart", 0, 2), klump(.415, s * .020, .592, .005, .005, .005, K_ + "svart", 0, 1)
        ror([(.40, s * .036, .60), (.32, s * .052, .575), (.20, s * .075, .52), (.09, s * .06, .50)], .005, K_ + "rod", 6)
    ror([(.225, -.12, .59), (.225, .12, .59)], .013, B_, 12)
    q = form.MOD.rnd
    for i in range(26 if form.LOD == 0 else 9):                                         # man och svans i garn
        t = i / (25 if form.LOD == 0 else 8)
        x, z, s = .29 - .16 * t, .685 - .20 * t, 1 if i % 2 else -1
        ror([(x, 0, z), (x - .030, s * .030, z + .004), (x - .040, s * (.058 + .012 * q.random()), z - .060 - .075 * q.random())], .0065 if form.LOD == 0 else .016, "tyg:senap", 5, .02)
    for i in range(9 if form.LOD == 0 else 3):
        a = i * 2.4
        ror([(-.255, 0, .43), (-.31, .012 * cos(a), .42), (-.335 + .02 * cos(a), .035 * sin(a), .22 + .04 * q.random())], .008 if form.LOD == 0 else .02, "tyg:senap", 5, .03)
    duk(lambda u, v: (-.135 + .24 * u, .100 * sin((v - .5) * 2.7), .392 + .100 * cos((v - .5) * 2.7) + .022 * (2 * u - 1) ** 2), "tyg:rott", 10, 12, .010)
    kol(-.42, .42, -.16, .16, 0, .5), kol(.17, .42, -.08, .08, .5, .70)


@sliten("plast", 1)
def dockvagn():
    """Dockvagn med nalle: vår barnvagn i barnens storlek."""
    from ute import barnvagn
    with at(s=.56):
        barnvagn("rott", 1)
        def lapp(u, v):                                                                # följer korgens rundning
            z = .565 + .10 * v + .008 * sin(u * 5)
            t, a = (z - .53) / .13, .02 + .27 * u + .03 * v
            return ((.165 + .025 * t + .0035) * cos(a), .02 + (.37 + .035 * t + .0035) * sin(a), z)
        duk(lapp, "tyg:senap", 6, 3, .002)
        if form.LOD == 0:                                                              # stygn runt om, som på nallen
            for k in range(26):
                t = k / 26 * 4
                u, v = ((t, 0), (1, t - 1), (3 - t, 1), (0, 4 - t))[int(t)]
                du, dv = ((0, 1), (-1, 0), (0, -1), (1, 0))[int(t)]
                ror([Vector(lapp(u + du * .10, v + dv * .16)) * 1.004, Vector(lapp(u - du * .06, v - dv * .10)) * 1.001], .0016, K_ + "svart", 3)
    with at(0, .02, .315, s=.62):
        nalle("creme", "bla")


def vimplar():
    """Vimpelrad i tyg som hänger i taket, 3,6 m. Origo = taket mitt på."""
    kedja = lambda t: (-1.8 + 3.6 * t, 0, -.05 - .30 * (1 - (2 * t - 1) ** 2))
    ror([kedja(k / 24) for k in range(25)], .003, K_ + "creme", 5)
    for s in (0, 1):
        svarv([(.012, -.055), (.012, -.012), (.022, -.004), (.022, 0)], "stal", 10, x=(-1.8, 1.8)[s])
    TY = ("tyg:rott", "tyg:senap", "tyg:blatt", "tyg:gront", "tyg:prick", "tyg:blad")
    for i in range(15):
        x, _, z = kedja((i + .5) / 15)
        f = form.MOD.rnd.random() * 6
        duk(lambda u, v: (x + (u - .5) * .19 * (1 - .94 * v), .010 * sin(v * 3 + f) * v, z - .002 - .22 * v), TY[i % 6], 4, 4, .002)


def mobil():
    """Pappersstjärnor och moln i taket. Origo = taket."""
    ror([(0, 0, 0), (0, 0, -.16)], .0015, K_ + "creme", 4)
    ror([(.26 * cos(a), .26 * sin(a), -.24) for a in [k * 2 * pi / 28 for k in range(29)]], .006, B_, 8)
    for k in range(3):
        a = k * 2 * pi / 3
        ror([(0, 0, -.16), (.26 * cos(a), .26 * sin(a), -.238)], .0012, K_ + "creme", 4)
    for k in range(7):
        a, l = k * 2 * pi / 7, (.18, .34, .24, .40, .20, .30, .37)[k]
        x, y = .26 * cos(a), .26 * sin(a)
        ror([(x, y, -.245), (x, y, -.245 - l)], .0010, K_ + "creme", 4)
        with at(x, y, -.245 - l - .06, rz=k * 57):
            if k % 3 == 1:
                mjuk([(0, 0, 0, .05, .020, .032), (.042, 0, -.006, .034, .017, .024), (-.044, 0, -.008, .032, .016, .022)], "tyg:frotte", .011)
            else:
                stjarna(0, -.003, 0, .062, K_ + ("gul", "orange", "turkos", "rosa")[k % 4], 5, .45, .006)


@sliten("plast", 1)
def pusselmatta():
    """Mjuk pusselmatta i skum, 1,5 x 1,2 m, med ringar, bollar och trädjur."""
    F_ = ("rod", "gul", "bla", "gron", "orange", "turkos")
    for i in range(5):
        for j in range(4):
            x, y, c = -.6 + i * .3, -.45 + j * .3, K_ + F_[(i + 2 * j) % 6]
            if (i, j) == (4, 0):                                                        # en bit är borta sedan länge
                continue
            if (i, j) == (0, 3):                                                        # och en har lossnat
                with at(x - .028, y + .034, .0015, rz=11, rx=1.2):
                    platta(runda(.292, .292, .012, k=2), 0, .011, c, .003)
                continue
            if form.LOD == 0:
                for a, b in ((1, 0), (0, 1)):                                           # fogarnas tungor
                    if i + a < 5 and j + b < 4 and (i + a, j + b) not in ((4, 0), (0, 3)):
                        platta(rund(.034, x + a * .150, y + b * .150, 14), .006, .0126, c, .001)
            platta([(a + x, b + y) for a, b in runda(.292, .292, .012, k=2)], 0, .011 - .0006 * ((i + j) % 2), c, .003)
    for i in range(4):
        svarv([(.014, 0), (.072 - i * .012, .004), (.076 - i * .012, .017), (.072 - i * .012, .030), (.014, .034)], K_ + FYRA[i], 24, x=.42, y=.25, z=.012 + i * .034)
    cyl(.42, .25, .148, .185, .012, B_, 12), klump(.42, .25, .195, .022, .022, .022, K_ + "gul", 0, 3)
    klump(-.38, .22, .102, .09, .09, .09, "tyg:prick", 0, 4), klump(-.20, -.30, .062, .05, .05, .05, K_ + "bla", 0, 3)
    for d_, f, x, y, r in (("hast", "bjork", .05, -.05, 30), ("anka", "gul", .19, -.18, -40), ("gran", "gron", -.06, .16, 10), ("hare", "rod", .28, -.02, 170), ("gran", "gron", .08, .24, 60)):
        tradjur(x, y, .012, d_, f, r, 1.3)


@sliten("plast", 1)
def kalas():
    """Dockkalas på en filt: två nallar, muggar, fat och en kanna."""
    platta(runda(1.05, .95, .03, k=3), 0, .006, "tyg:svamp", .002)
    with at(-.32, -.12, .006, rz=-70):
        nalle("brun", "gul")
    with at(.30, .20, .006, rz=130, s=1.12):
        nalle("creme", "bla")
    for x, y, f in ((-.06, -.16, "rod"), (.10, .13, "bla"), (.02, -.02, "gul")):
        svarv([(.05, 0), (.062, .008), (.058, .010), (.046, .004), (0, .004)], K_ + f, 22, x=x, y=y, z=.006)
        svarv([(.020, 0), (.026, .040), (.023, .040), (.017, .004), (0, .004)], K_ + "creme", 16, x=x + .085, y=y - .03, z=.006)
    svarv([(.034, 0), (.050, .025), (.044, .060), (.030, .078), (.032, .084), (.012, .094), (.010, .106), (0, .108)], K_ + "turkos", 22, x=.20, y=-.22, z=.006)
    ror([(.245, -.22, .035), (.275, -.22, .055), (.285, -.22, .080)], .007, K_ + "turkos", 8, .02), ror([(.155, -.22, .070), (.128, -.22, .062), (.130, -.22, .034), (.153, -.22, .030)], .005, K_ + "turkos", 8, .02)


@sliten("tra", 1)
def tagbana():
    """Träjärnväg i ring med bro, lok och två vagnar. 1,1 m."""
    r0, N_ = .42, nn(28, 14)
    for i in range(N_):
        a, b = 2 * pi * i / N_, 2 * pi * (i + .985) / N_
        platta([(r * cos(t), r * sin(t) * .82) for r, t in ((r0 - .022, a), (r0 + .022, a), (r0 + .022, b), (r0 - .022, b))], 0, .013, B_, .0015, adr=0)
        for d in (-.010, .010):
            r = r0 + d
            slitruta("kantsmuts", [((r - .003) * cos(a), (r - .003) * sin(a) * .82, .0134), ((r + .003) * cos(a), (r + .003) * sin(a) * .82, .0134), ((r + .003) * cos(b), (r + .003) * sin(b) * .82, .0134), ((r - .003) * cos(b), (r - .003) * sin(b) * .82, .0134)], (0, 0, 1), .30, .33, .48, .52) if form.LOD == 0 else None
    for i, f in enumerate(("rod", "gul", "bla")):
        a = .9 + i * .235
        with at(r0 * cos(a), r0 * sin(a) * .82, .013, rz=math.degrees(math.atan2(.82 * cos(a), -sin(a)))):
            platta(runda(.082, .034, .008, k=3), .008, .020, K_ + f, .003)
            for x in (-.025, .025):
                for y in (-.017, .017):
                    hjul(x, y, .009, .009, .006, K_ + "svart", K_ + "ljusgra", "y") if form.LOD < 2 else None
            if i == 0:
                ror([(-.036, 0, .034), (.012, 0, .034)], .013, K_ + f, 14, stangd=True), lada(.012, .038, -.016, .016, .020, .060, K_ + "bla", .004), cyl(-.026, 0, .044, .062, .005, K_ + "svart", 10)
            else:
                for k in range(3):
                    klump(-.024 + k * .024, 0, .030, .011, .011, .011, K_ + FYRA[(i + k) % 6])
    for x, y, f, r in ((.05, .04, "gron", 0), (-.12, -.06, "gron", 1), (.02, -.14, "gron", 0)):       # träd av trä
        cyl(x, y, 0, .035, .008, B_, 10), svarv([(.034, .035), (.0, .125)], K_ + f, 16, x=x, y=y)
    kloss(-.02, .14, 0, .07, .05, .05, K_ + "gul", 14)
    with at(-.02, .14, .05, rz=14):
        profil([(-.03, 0), (.03, 0), (0, .032)], -.038, .038, K_ + "rod", .002)


INNE = {
    "Koja": (koja,), "Utkladning": (utkladning,), "Tagbana": (tagbana,), "Gunghast": (gunghast,), "Dockvagn": (dockvagn,), "Vimplar": (vimplar,), "Mobil": (mobil,), "Pusselmatta": (pusselmatta,), "Kalas": (kalas,), "Hylla_Leksaker_04": (hylla_lek, 3), "Hylla_Leksaker_05": (hylla_lek, 4), "Hylla_Leksaker_06": (hylla_lek, 5), "Teckningar_05": (teckningsrad, 4), "Teckningar_06": (teckningsrad, 5), "Malningar_03": (vaggbilder, 2), "Malningar_04": (vaggbilder, 3), "Nalle_02": (nalle, "creme", "bla"), "Nalle_03": (nalle, "brun", "gul"),
    "Sittkuddar": (kuddring,), "Skarmvagg": (skarm,),
    **{f"Barnstol_{n}": (barnstol, f) for n, f in (("Rod", "rod"), ("Gul", "gul"), ("Bla", "bla"), ("Gron", "gron"))},
    "Bord": (bord, 1.2, .8), "Bord_Runt": (bord, 1.1, 1.1, .52, True), "Bord_Rit": (ritbord,), "Bord_Mellanmal": (matbord,),
    "Kapprad_01": (kapprad, 0), "Kapprad_02": (kapprad, 5, (3,)), "Kapprad_03": (kapprad, 10, (1,)), "Torkskap": (torkskap,), "Stovelhylla": (stovelhylla,),
    "Hylla_Leksaker": (hylla_lek,), "Hylla_Leksaker_02": (hylla_lek, 1), "Hylla_Leksaker_03": (hylla_lek, 2), "Golvlek_01": (golvlek, 0), "Golvlek_02": (golvlek, 1), "Hyllplan": (hyllplan,), "Whiteboard": (whiteboard,), "Nalle": (nalle,), "Klossar": (klossar,), "Matta_Bilar": (matta, "bil"), "Matta_Rund": (matta, "rund"), "Matta_Trasa": (matta, "trasa"),
    "Bokhylla": (bokhylla,), "Lashorna": (lasvra,), "Lekspis": (lekspis,), "Docksang": (docksang,), "Staffli": (staffli,), "Staffli_02": (staffli, 2, 5),
    "Tvattstall": (tvattstall,), "Toalett": (toalett,), "Skotbord": (skotbord,), "Handdukar": (krokrad,),
    "Madrass_01": (madrass,), "Madrass_02": (madrass, "galongron", "ravar", "prick", False), "Madrass_03": (madrass, "galonbla", "faglar", "blad", True), "Madrasstapel": (madrasstapel,),
    "Teckningar_01": (teckningsrad, 0), "Teckningar_02": (teckningsrad, 1), "Teckningar_03": (teckningsrad, 2), "Teckningar_04": (teckningsrad, 3), "Malningar_01": (vaggbilder, 0), "Malningar_02": (vaggbilder, 1),
    "Alfabet": (skylt, "alfabet", 3.4, .236), "Siffror": (skylt, "siffror", 1.6, .236), "Veckoschema": (skylt, "schema", .96, .66), "Matsedel": (skylt, "matsedel", .42, .596),
    "Fodelsedagar": (skylt, "fodelsedag", .98, .66), "Affisch_Hander": (skylt, "hander", .30, .42), "Affisch_Skor": (skylt, "tofflor", .30, .42),
    **{"Skylt_" + n: (skylt, "rum_" + r, .42, .15) for n, r in (("Blabaret", "blabaret"), ("Lingonet", "lingonet"), ("Kok", "kok"), ("Personal", "personal"), ("Vilrum", "vila"), ("Skotrum", "skot"), ("Valkommen", "hall"), ("Atelje", "atelje"))},
    "Anslagstavla": (anslagstavla,), "Serveringsvagn": (serveringsvagn,),
}
