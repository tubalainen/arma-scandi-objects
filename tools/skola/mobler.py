r"""Skolans möbler, skrivtavlor, skyltar och anslag, med förskolans byggsats (tools\forskola\form.py) och dess material.

    blender -b --factory-startup --python tools\skola\mobler.py -- <utmapp> <mats.json> <ut.json> [namn-regex]
Lokalt: framsidan mot +y, väggsaker har ryggen i y = 0, golvsaker står på z = 0. Bänken har eleverna på -y-sidan (de tittar mot +y).
Bord och stolar är ett föremål: färre saker i huset, och de går sönder tillsammans."""
import json, math, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "forskola"))
import form  # noqa: E402
from form import *  # noqa: E402,F401,F403
from inne import smuts, skruvar, tomt  # noqa: E402,F401
sys.path.insert(0, str(Path(__file__).resolve().parent)); from ting import brannare, hammare, handsag, kantinlock, kemflaska, klubba, pappersboll, pennfodral as pennvaska, saxar, skopar, symaskin, trefot  # noqa: E402
import forrad  # noqa: E402
HERE = Path(__file__).resolve().parent
form.R.update(json.loads((HERE / "grafik.json").read_text())), form.R.update(json.loads((HERE / "slit.json").read_text()))
BOK, VERK = json.loads((HERE / "klader/bok.json").read_text()), json.loads((HERE / "verkstad.json").read_text())
form.HELA += ("a_Slitage",)
K_, B_, STAL = "farg:", "bjork", "stal"
rnd = lambda: form.MOD.rnd.random()


def stol(x, y, rz=0., f="morkgra"):
    """Skolstol i vuxenstorlek: stålrör, formpressad sits och rygg. Sitter mot +y."""
    with at(x, y, 0, rz=rz + (rnd() - .5) * 7):
        for s in (-1, 1):
            ror([(s * .185, .17, .008), (s * .175, .15, .425), (s * .175, -.16, .43), (s * .19, -.20, .008)], .0115, K_ + f, 8, .05, 3)
            ror([(s * .165, -.14, .42), (s * .16, -.20, .60), (s * .155, -.225, .80)], .0105, K_ + f, 8, .05, 3)
            for yy in (.17, -.20):
                cyl(s * (.185 if yy > 0 else .19), yy, 0, .018, .0145, K_ + "svart", 8)
        ror([(-.175, .02, .425), (.175, .02, .425)], .009, K_ + f, 6)
        platta([(a, b) for a, b in runda(.40, .39, .06, 0, -.01, 4)], .437, .449, B_, .004, adr=0)
        with at(0, -.222, .72, rx=8):
            profil(runda(.012, .20, .005, 0, 0, 2), -.195, .195, B_, .003)
            if form.LOD == 0:
                smuts("lack", (-.19, .0068, -.09), (.38, 0, 0), (0, 0, .18), (0, 1, 0), 0, 1, .2, .7)
        if form.LOD == 0:                                                            # sitsen blanknött
            smuts("lack", (-.18, -.18, .4497), (.36, 0, 0), (0, .34, 0), (0, 0, 1), .02, .98, .02, .98)
    kol(x - .20, x + .20, y - .24, y + .18, 0, .45), kol(x - .19, x + .19, y - .25, y - .20, .45, .82)


def skolslit(namn, P, U, V, n, u0=0., u1=1., v0=0., v1=1.):
    """Som smuts, ur skolans egen atlas (slit.py)."""
    a, b, c, d = form.R["skolslit_" + namn]; l = lambda s, t: tuple(P[i] + s * U[i] + t * V[i] for i in range(3)); q = lambda s, t: (a + s * (c - a), b + t * (d - b))
    form.ruta([l(0, 0), l(1, 0), l(1, 1), l(0, 1)], [q(u0, v0), q(u1, v0), q(u1, v1), q(u0, v1)], "skolslit", n)


def slitage(f):
    """Allt slitage på en vånings väggar och golv (slitplan.json), i husets koordinater med golvet i z = 0."""
    g = (.90, 4.32, 7.75)[f]
    for namn, ax, sida, z, u0, u1, w0, w1, a0, a1, b0, b1 in json.loads((HERE / "slitplan.json").read_text())[f]:
        i, j = [k for k in range(3) if k != ax]; P, U, V, n = [0., 0., 0.], [0., 0., 0.], [0., 0., 0.], [0, 0, 0]
        P[ax], P[i], P[j], U[i], V[j], n[ax] = z, u0, w0, u1 - u0, w1 - w0, sida; P[2] -= g; skolslit(namn, P, U, V, tuple(n), a0, a1, b0, b1)


def dorrslit(sida, k):
    """Slitage på ett av spelets dörrblad (Door_Village_E_A_LEFT/RIGHT_INT_COV_B), båda sidor. Blir barn till bladet i huset och följer med när dörren öppnas."""
    for y, x0, x1, h, n in ((-.009, .009, 1.300, 2.41, "ab"[k]), (.049, .028, 1.280, 2.39, "ba"[k])):
        o = 0. if sida > 0 else .004; y *= sida; skolslit("dorr" + n, (x0 + o, y, 0), (x1 - x0, 0, 0), (0, 0, h), (0, -sida if n == "ab"[k] else sida, 0))


def plagg(namn, x, y, z, rz=0, s=1., spegla=False, lod=None, vagg=False):
    """Tygsimulerat plagg eller väska ur klader\\plagg.npz (näten är bakade, atlasen är SO_Skola_Plagg). Origo = punkten där det hänger."""
    global PLAGG
    if PLAGG is None: import numpy as np; PLAGG = dict(np.load(HERE / "klader/plagg.npz"))
    l = form.LOD if lod is None else lod; P, U, N = (PLAGG[f"{namn}|{k}{l}"].astype(float) for k in "PUN"); m = -1 if spegla else 1
    with at(x, y, z, rz=rz, s=s):
        X = T[-1]; R3 = X.to_3x3().normalized()
        for p, u, n in zip(P.tolist(), U.tolist(), N.tolist()):
            if spegla: p, u, n = p[::-1], u[::-1], n[::-1]
            q = [X @ Vector((m * a, b_, c)) for a, b_, c in p]; g = (q[1] - q[0]).cross(q[2] - q[0])
            if g.length < 1e-10 or (vagg and (R3.transposed() @ g.normalized()).y < -.55): continue                  # ryggen mot väggen syns aldrig
            form.MOD.fardiga.append(([form.E(v) for v in q], [tuple(k) for k in u], form.E(g.normalized()), form.MN("skolplagg"), (form.LOD,), [form.E(R3 @ Vector((m * a, b_, c))) for a, b_, c in n]))


PLAGG = None


def ryggsack(x, y, z, nr=0, rz=0, lut=-9):
    """Ryggsäck som står på golvet och lutar sig bakåt."""
    with at(x, y, z + .467, rz=rz, rx=lut): plagg(("Ryggsack", "Ryggsack2")[nr], 0, 0, 0)


def korg(x, y):
    """Papperskorg av plåt med skrynkligt papper."""
    svarv([(.115, 0), (.145, .33), (.150, .335), (.140, .33), (.112, .012), (0, .012)], K_ + "morkgra", 20, x=x, y=y, z=0)
    for i in range(7): a = i * 2.4; pappersboll(x + .055 * cos(a), y + .055 * sin(a), .20 + .016 * i, .038 + .008 * (i % 3), i + int(abs(x) * 100), 'skrivet2' if i % 2 else 'skrivet')


def skiva(w, d, h, kant=.024, slit=True):
    P = runda(w, d, .035, k=3)
    platta(P, h - kant, h - .002, B_, .004, adr=0)
    platta([(x * .992, y * .985) for x, y in P], h - .002, h, K_ + "creme", 0) if not slit else None
    if form.LOD == 0:
        a = min(w, d) * .44
        u = rnd() * .3
        for k, (nm, x) in enumerate((("tusch", -w * .27), ("kladd1", w * .25), ("stank", 0))):
            smuts(nm, (x - a / 2, -a / 2, h + .0004 + k * .0002), (a, 0, 0), (0, a, 0), (0, 0, 1), u, u + .6, .2, .8)


def ben(w, d, h, f="morkgra"):
    """Stativ av fyrkantrör."""
    for s in (-1, 1):
        x = s * (w / 2 - .06)
        for y in (-d / 2 + .05, d / 2 - .05):
            lada(x - .0125, x + .0125, y - .0125, y + .0125, .012, h - .022, K_ + f, .003)
            lada(x - .017, x + .017, y - .017, y + .017, 0, .018, K_ + "svart", 0)
        lada(x - .0125, x + .0125, -d / 2 + .05, d / 2 - .05, h - .055, h - .026, K_ + f, .003)
    lada(-w / 2 + .06, w / 2 - .06, d / 2 - .062, d / 2 - .038, h - .055, h - .026, K_ + f, .003)


def bokyta(P, ruta_, UV=((0, 0), (1, 0), (1, 1), (0, 1)), ut=None):
    """Yta ur bokatlasen. P lokalt, ut = en punkt som ytan vänder sig bort från."""
    a, b, c, d = BOK["rutor"][ruta_]; P = [Vector(p) for p in P]; n = (P[1] - P[0]).cross(P[2] - P[0]).normalized(); m = sum(P, Vector()) / len(P)
    form.ruta([tuple(p) for p in P], [(a + u * (c - a), b + v * (d - b)) for u, v in UV], "skolbok", tuple(n if n.dot(m - Vector(ut)) > 0 else -n))


def bokrygg(i, x, y, z, b, lut=0., liten=False):
    """En stående bok med ryggen mot +y i y; x = vänster nederkant. lut = lutning åt vänster i radianer. Ger bredden längs hyllan."""
    t, h = BOK["matt"][f"rygg{i}"]; h = min(h, .245) if liten else h; ca, sa = cos(lut), sin(lut); f = f"rygg{i}"; x += h * sa       # överkanten vilar mot grannen till vänster
    q = lambda u, v, w: (x + u * ca - v * sa, y - w, z + u * sa + v * ca); m = q(t / 2, h / 2, b / 2)     # noqa: E731
    if form.LOD == 2: bokyta([q(0, 0, 0), q(t, 0, 0), q(t, h, 0), q(0, h, 0)], f, ((1, 0), (0, 0), (0, 1), (1, 1)), m)
    else:
        for u0, u1, w0, w1 in ((0, .22, .0035, .0006), (.22, .78, .0006, .0006), (.78, 1, .0006, .0035)): bokyta([q(u0 * t, 0, w0), q(u1 * t, 0, w1), q(u1 * t, h, w1), q(u0 * t, h, w0)], f, ((1 - u0, 0), (1 - u1, 0), (1 - u1, 1), (1 - u0, 1)), m)          # framsidan ses från +y: x växer åt vänster
    bokyta([q(0, 0, .003), q(0, 0, b), q(0, h, b), q(0, h, .003)], f, ((.10, .02), (.16, .02), (.16, .98), (.10, .98)), m), bokyta([q(t, 0, .003), q(t, 0, b), q(t, h, b), q(t, h, .003)], f, ((.90, .02), (.84, .02), (.84, .98), (.90, .98)), m)
    if form.LOD == 0:                                                                # pärmarnas kanter och bladen, 3 mm nedsänkta
        k = .0022; bokyta([q(k, h - .0035, .006), q(t - k, h - .0035, .006), q(t - k, h - .0035, b - .004), q(k, h - .0035, b - .004)], "bladkant", ((0, 0), (1, 0), (1, 1), (0, 1)), m)
        for u0, u1, w0, w1 in ((0, k, .003, b), (t - k, t, .003, b), (k, t - k, .001, .006)): bokyta([q(u0, h, w0), q(u1, h, w0), q(u1, h, w1), q(u0, h, w1)], f, ((.12, .5), (.16, .5), (.16, .52), (.12, .52)), m)
    return t * ca + h * sa


def larobok(i, x=0, y=0, z=0, rz=0, t=.014, w=.200, h=.281):
    """Lärobok som ligger, framsidan uppåt och ryggen mot -x: två pärmar, rundad rygg, blad som sitter innanför."""
    o, k = f"omslag{i}", .0018; c = (0, 0, t / 2); W, H = w / 2, h / 2
    with at(x, y, z, rz=rz):
        bokyta([(-W, -H, t), (W, -H, t), (W, H, t), (-W, H, t)], o, ut=c)
        kant = ((.02, .955), (.98, .955), (.98, .975), (.02, .975))
        for z0, z1 in ((t - k, t), (0, k)) if form.LOD < 2 else ((0, t),):
            for P in (((-W, -H), (W, -H)), ((W, -H), (W, H)), ((W, H), (-W, H))): bokyta([(*P[0], z0), (*P[1], z0), (*P[1], z1), (*P[0], z1)], o, kant, c)
        R_ = [(-W, 0), (-W - .0022, t * .25), (-W - .0022, t * .75), (-W, t)]
        for (x0, z0), (x1, z1) in zip(R_, R_[1:]) if form.LOD < 2 else ((R_[0], R_[3]),): bokyta([(x0, -H, z0), (x0, H, z0), (x1, H, z1), (x1, -H, z1)], o, kant, c)
        if form.LOD < 2:
            d = .0032
            for P in (((-W + .001, -H + d), (W - d, -H + d)), ((W - d, -H + d), (W - d, H - d)), ((W - d, H - d), (-W + .001, H - d))): bokyta([(*P[0], k), (*P[1], k), (*P[1], t - k), (*P[0], t - k)], "bladkant", ((0, 0), (0, 1), (1, 1), (1, 0)), c)
    return t


def ark(ruta_, x, y, z, rz=0, w=.205, h=.29, bukt=.012, hjorn=0, tjock=0.):
    """Papper eller häfte med lyfta hörn, inte en platta."""
    n = (6, 3, 1)[form.LOD]; f = lambda u, v: bukt * max(0, ((u if hjorn % 2 else 1 - u) + (v if hjorn < 2 else 1 - v) - 1.25) / .75) ** 2 + .0012 * sin(u * 5 + v * 3) ** 2                                # noqa: E731
    with at(x, y, z, rz=rz):
        q = lambda u, v, e=0.: ((u - .5) * w, (v - .5) * h, .0019 + tjock + e + f(u, v))     # noqa: E731
        for i in range(n):
            for j in range(n): u0, u1, v0, v1 = i / n, (i + 1) / n, j / n, (j + 1) / n; bokyta([q(u0, v0), q(u1, v0), q(u1, v1), q(u0, v1)], ruta_, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)), (0, 0, -1))
        if tjock:
            for i in range(n):
                e0, e1 = i / n, (i + 1) / n
                for A_, B__ in (((e0, 0), (e1, 0)), ((e0, 1), (e1, 1)), ((0, e0), (0, e1)), ((1, e0), (1, e1))): bokyta([q(*A_, -tjock), q(*B__, -tjock), q(*B__), q(*A_)], "bladkant", ((0, 0), (0, 1), (1, 1), (1, 0)), (0, 0, 0))


def blyerts(x, y, z, rz=0, f="gul", l=.165):
    """Sexkantig blyertspenna med vässad spets och suddgummi."""
    with at(x, y, z + .0036, rz=rz):
        ror([(0, -l / 2, 0), (0, l / 2, 0)], .0036, K_ + f, 6)
        if form.LOD < 2: ror([(0, l / 2, 0), (0, l / 2 + .016, 0)], .0035, "bjork", 6, r1=.0011), ror([(0, l / 2 + .0155, 0), (0, l / 2 + .0195, 0)], .0011, K_ + "svart", 5, r1=.0003), ror([(0, -l / 2 - .011, 0), (0, -l / 2, 0)], .0037, STAL, 8), ror([(0, -l / 2 - .019, 0), (0, -l / 2 - .011, 0)], .0034, K_ + "rod", 8)


def bocker(x, y, z, n=3, rz=0):
    """En liten trave läroböcker, olika tjocka, lite förskjutna."""
    with at(x, y, z, rz=rz):
        q, i = 0., int(rnd() * 12)
        for k in range(n): q += larobok((i + k * 5) % 12, (rnd() - .5) * .03, (rnd() - .5) * .03, q, (rnd() - .5) * 26, .010 + .010 * rnd()) + .0004
        if n > 2: ark(f"hafte{i % 4}", (rnd() - .5) * .03, .01, q, 18 * (rnd() - .5), .165, .21, .006, i % 4, .0022)


def papper(x, y, z, rz=0, penna=True):
    """Skrivet blad och ett skrivhäfte."""
    with at(x, y, z, rz=rz):
        k = int(rnd() * 4); ark(("skrivet", "skrivet2")[k % 2], 0, 0, 0, 0, bukt=.014, hjorn=k), ark(f"hafte{k}", -.02, -.03, .0022, 11, .165, .21, .007, (k + 1) % 4, .0022) if rnd() < .55 else None
        if penna: blyerts(.128, .0, 0, 8, ("gul", "rod", "gron", "bla")[k])


def bank(v=0, w=1.1, d=.5, h=.72):
    """Tvåsitsig bänk: skiva, fack under, två stolar. v = vad som ligger på."""
    skiva(w, d, h), ben(w, d, h)
    lada(-w / 2 + .075, w / 2 - .075, -d / 2 + .06, d / 2 - .07, h - .135, h - .125, K_ + "ljusgra", .002)
    for x in (-w / 2 + .08, 0, w / 2 - .08):
        lada(x - .004, x + .004, -d / 2 + .06, d / 2 - .07, h - .125, h - .024, K_ + "ljusgra", 0)
    kol(-w / 2, w / 2, -d / 2, d / 2, h - .13, h)
    for s in (-1, 1):
        kol(s * (w / 2 - .06) - .02, s * (w / 2 - .06) + .02, -d / 2 + .03, d / 2 - .03, 0, h - .13)
    dy = ((.0, -.06), (-.05, .02), (.01, -.02), (-.02, .0))[v]
    for i, s in enumerate((-1, 1)):
        stol(s * .265, -d / 2 - .17 + dy[i], (0, 9, -7, 4, 0, -5, 8, 0)[v * 2 + i])
    if form.LOD == 0:                                                                # klotter och ristat, olika på varje sort
        x, a, k = ((-.12, .40, 0), (.02, .44, 1), (-.42, .42, 0), (.10, .40, 1))[v]
        skolslit("klotter", (x + a * k, -.23, h + .0012), (a * (1 - 2 * k), 0, 0), (0, a, 0), (0, 0, 1)) if k == 0 else skolslit("klotter", (x, -.23, h + .0012), (a, 0, 0), (0, a, 0), (0, 0, 1), .25, 1, 0, .75)
    if v in (0, 1):
        ryggsack((.27, -.25)[v], .03, 0, v, (14, -20)[v])
    if v == 0:
        bocker(-.32, .04, h, 3, 8), papper(.24, -.04, h, -9)
    elif v == 1:
        papper(-.25, -.03, h, 6), papper(.30, .0, h, 14, False), pennfodral(.05, .12, h)
    elif v == 2:
        bocker(.33, .05, h, 2, -12), pennfodral(-.30, .10, h, -20)
    else:                                                                            # NO: stativ, bägare, brännare
        brannare(-.30, .02, h), trefot(-.12, .07, h), kemflaska(.06, .12, h, 0), kemflaska(.135, .09, h, 1, .8)
        papper(.36, -.05, h, 5)


def pennfodral(x, y, z, rz=12):
    """Mjukt pennfodral av tyg med dragkedja, och en penna bredvid."""
    pennvaska(x, y, z, rz), blyerts(x + .02, y - .075, z, rz + 74, "gron")


def skapbank(w=1.92, d=.42, H=.98, n=4):
    """Låga materialskåp med luckor i de stora salarna, täcker det ställ för vapen som sitter fast i spelets husmodell. Ryggen i y = 0."""
    for s in (-1, 1):
        lada(s * (w / 2 - .011) - .011, s * (w / 2 - .011) + .011, 0, d - .02, 0, H - .03, B_, .002, adr=2)
    lada(-w / 2 - .01, w / 2 + .01, 0, d + .01, H - .03, H, B_, .005, adr=0)
    lada(-w / 2 + .02, w / 2 - .02, d - .06, d - .045, 0, .08, K_ + "morkgra", .002)
    lada(-w / 2 + .02, w / 2 - .02, .012, d - .03, .08, .10, B_, 0, adr=0)
    b = (w - .044) / n; lada(-w / 2 + .02, w / 2 - .02, d - .040, d - .024, .08, H - .031, K_ + "morkgra", 0)
    for i in range(n):
        x = -w / 2 + .022 + i * b; h = 1 if i % 2 == 0 else -1
        lada(x + .002, x + b - .002, d - .022, d - .002, .085, H - .034, B_, .003, adr=2)
        xg = x + b - .05 if h > 0 else x + .05
        ror([(xg, d - .004, H - .20), (xg, d + .024, H - .19), (xg, d + .024, H - .09), (xg, d - .004, H - .08)], .0045, STAL, 6, .008)
    bocker(.62, .20, H, 4, 12), papper(.10, .20, H, 14)
    kol(-w / 2, w / 2, 0, d, 0, H)


def kateder():
    """Lärarens bord 1,4 x 0,65 med hurts och stol. Läraren sitter på -y-sidan och tittar mot +y."""
    w, d, h = 1.4, .65, .74
    skiva(w, d, h, .028), ben(w, d, h)
    lada(-w / 2 + .10, w / 2 - .10, d / 2 - .075, d / 2 - .063, h - .40, h - .03, B_, .002)
    for i in range(3):
        lada(w / 2 - .50, w / 2 - .09, -d / 2 + .045, -d / 2 + .06, h - .19 - i * .16, h - .04 - i * .16, B_, .003)
        ror([(w / 2 - .35, -d / 2 + .03, h - .10 - i * .16), (w / 2 - .24, -d / 2 + .03, h - .10 - i * .16)], .005, STAL, 6)
    lada(w / 2 - .505, w / 2 - .085, -d / 2 + .06, d / 2 - .09, h - .53, h - .03, K_ + "ljusgra", .002)
    kol(-w / 2, w / 2, -d / 2, d / 2, h - .03, h), kol(w / 2 - .5, w / 2 - .06, -d / 2 + .03, d / 2 - .06, 0, h - .03), kol(-w / 2 + .04, w / 2 - .06, d / 2 - .08, d / 2 - .04, 0, h - .03)
    stol(-.12, -d / 2 - .22, 11), korg(-w / 2 + .07, -d / 2 - .20)
    if form.LOD == 0:
        skolslit("hand", (-.35, -d / 2 + .02, h + .0012), (.6, 0, 0), (0, .5, 0), (0, 0, 1))
    bocker(.45, .08, h, 5, 6), papper(-.10, -.06, h, -5), bocker(-.50, .14, h, 2, 20)
    svarv([(.036, 0), (.040, .09), (.037, .09), (.033, .006), (0, .006)], K_ + "gron", 14, x=.16, y=.20, z=h)
    for i in range(5):
        ror([(.16 + .012 * cos(i * 1.3), .20 + .012 * sin(i * 1.3), h + .012), (.16 + .034 * cos(i * 1.3), .20 + .034 * sin(i * 1.3), h + .165)], .0038, K_ + ("rod", "gul", "bla", "svart", "gul")[i], 6)


def matbord(n=3, w=1.8, d=.8, v=0, h=.72):
    """Bord med n stolar per långsida. v = 1: framdukat efter lunch, 2: böcker, 3: tyg och symaskin."""
    skiva(w, d, h), ben(w, d, h)
    kol(-w / 2, w / 2, -d / 2, d / 2, h - .06, h)
    for s in (-1, 1):
        kol(s * (w / 2 - .06) - .02, s * (w / 2 - .06) + .02, -d / 2 + .03, d / 2 - .03, 0, h - .06)
    X = [(i - (n - 1) / 2) * (w - .2) / n for i in range(n)]
    for i, x in enumerate(X):
        stol(x, -d / 2 - .12 - .08 * rnd(), 0), stol(x, d / 2 + .12 + .08 * rnd(), 180)
    if v == 1:
        for x, y in ((X[0], -.24), (X[-1], .24)):
            tallrik(x, y, h)
        kanna(.05, .02, h), saltkar(-.14, .05, h)
    elif v == 2:
        bocker(X[0], -.12, h, 3, 15), papper(X[-1], .16, h, 185), bocker(X[-1] + .12, -.16, h, 1, -30)


def tallrik(x, y, z):
    svarv([(.055, 0), (.105, .016), (.108, .019), (.052, .004), (0, .004)], K_ + "porslin", 24, x=x, y=y, z=z)
    for k, dx in enumerate((-.135, .135)):
        lada(x + dx - .006, x + dx + .006, y - .085, y + .085, z, z + .002, STAL, 0)
    svarv([(.030, 0), (.034, .095), (.031, .095), (.028, .004), (0, .004)], "spegel", 14, x=x + .15, y=y + .15 * (1 if y < 0 else -1), z=z)


def kanna(x, y, z):
    svarv([(.055, 0), (.060, .02), (.052, .17), (.056, .20), (.052, .20), (.048, .17), (.054, .02), (0, .008)], STAL, 20, x=x, y=y, z=z)
    ror([(x + .053, y, z + .17), (x + .10, y, z + .15), (x + .09, y, z + .06), (x + .056, y, z + .04)], .006, STAL, 8, .03)


def saltkar(x, y, z):
    for i, f in enumerate(("creme", "morkgra")):
        svarv([(.019, 0), (.017, .055), (.011, .068), (0, .07)], K_ + f, 12, x=x + i * .05, y=y, z=z)


def bokhylla(v=0, w=.98, H=1.86, d=.30, plan=6):
    """Bibliotekshylla av björk med böcker i rader, glest och med luckor. Ryggen i y = 0."""
    for s in (-1, 1):
        lada(s * (w / 2 - .011) - .011, s * (w / 2 - .011) + .011, 0, d, 0, H, B_, .002, adr=2)
    lada(-w / 2 + .008, w / 2 - .008, .002, .012, .06, H - .004, B_, 0)
    lada(-w / 2 + .02, w / 2 - .02, d - .03, d - .015, 0, .07, B_, .002)
    F, dz = ("bla", "rod", "gron", "brun", "lila", "morkgra", "creme", "brun", "morkgra", "bla", "ljusgra", "orange"), (H - .10) / plan
    for p in range(plan + 1):
        z = .07 + p * dz
        lada(-w / 2 + .02, w / 2 - .02, .012, d - .004, z, z + .020, B_, .002, adr=0)
        if p == plan:
            break
        x, slut = -w / 2 + .024, w / 2 - .03 - rnd() * .34; i, y0, b0 = int(rnd() * 80), d - .035, .15 + .03 * rnd()
        while x < slut - .05:
            i = (i + 1 + int(rnd() * 3)) % 80; r1, r2, r3 = rnd(), rnd(), rnd(); x += bokrygg(i, x, y0 - .012 * r2, z + .020, b0 + .03 * r3, .10 + .12 * r2 if r1 < .05 and x < slut - .15 else 0., True) + .0006 + .0014 * r3
        a_ = .14 + .14 * rnd()
        if x + .245 * sin(a_) + .045 < w / 2 - .025: x += bokrygg((i + 7) % 80, x, y0 - .006, z + .020, b0, a_, True)                  # sista boken lutar mot raden
        if x < w / 2 - .30: q = larobok(i % 12, w / 2 - .155, d / 2, z + .020, 90 + 5 * rnd(), .016, .19, .235); larobok((i + 5) % 12, w / 2 - .161, d / 2, z + .0205 + q, 84, .012, .185, .225)
    kol(-w / 2, w / 2, 0, d, 0, H)


def skrivtavla(namn, w=2.4, h=1.143):
    """Väggfast grön skrivtavla med aluminiumlist, kritlåda, kritor och sudd. Origo mitt på, i väggen."""
    lada(-w / 2, w / 2, 0, .016, -h / 2, h / 2, K_ + "morkgra", 0)
    bild("tavla_" + namn, 0, .0178, 0, w - .02, h - .02, "skolgrafik")
    for s in (-1, 1):
        lada(-w / 2 - .015, w / 2 + .015, 0, .026, s * (h / 2 + .004) - .014, s * (h / 2 + .004) + .014, STAL, .002, adr=0)
        lada(s * (w / 2 + .004) - .014, s * (w / 2 + .004) + .014, 0, .025, -h / 2, h / 2, STAL, .002, adr=2)
    lada(-w / 2 + .1, w / 2 - .1, .022, .095, -h / 2 - .022, -h / 2 - .014, STAL, .001, adr=0), lada(-w / 2 + .1, w / 2 - .1, .088, .095, -h / 2 - .014, -h / 2 + .004, STAL, .001, adr=0)
    for x, f in ((-.42, "creme"), (-.31, "creme"), (-.22, "gul"), (.36, "turkos")):
        ror([(x, .05, -h / 2 - .008), (x + .05, .056, -h / 2 - .008)], .0055, K_ + f, 8)
    lada(.55, .69, .032, .078, -h / 2 - .014, -h / 2 + .012, B_, .003), lada(.552, .688, .034, .076, -h / 2 + .012, -h / 2 + .026, K_ + "morkgra", .003)
    kol(-w / 2, w / 2, 0, .03, -h / 2, h / 2)


def skylt(r, w=.34, h=.0985):
    lada(-w / 2, w / 2, 0, .006, -h / 2, h / 2, K_ + "morkgra", .0015)
    bild("skylt_" + r, 0, .0078, 0, w - .004, h - .004, "skolgrafik")
    skruvar([(s * (w / 2 - .012), 0) for s in (-1, 1)], .0082)


def blad(r, w=.50, h=.743):
    lada(-w / 2, w / 2, 0, .003, -h / 2, h / 2, K_ + "creme", 0)
    bild("blad_" + r, 0, .0048, 0, w, h, "skolgrafik")


def sliten_yta(fn, *a, topp=None, vrid=1, **k):
    """Kör fn och flyttar björkytorna som den lägger till verkstadsatlasen (verkstad.py). Formen rörs inte.
    topp = [(lägsta z, ruta)] för vågräta ytor, uppifrån; övriga får en list med ådringen längs ytans längsta sida."""
    q = (form.MOD.f, form.MOD.fardiga); i = [len(x) for x in q]; fn(*a, **k); form.MOD.nr_s = nr = getattr(form.MOD, "nr_s", 0) + 1; X = T[-1].inverted()
    sida, R_ = VERK["sida"], VERK["rutor"]
    for x, i0 in zip(q, i):
        for j in range(i0, len(x)):
            P, U, n, mat, *rest = x[j]
            if mat != "bjork": continue
            L = [X @ Vector((p[0], p[2], p[1])) for p in P]; z = sum(p.z for p in L) / len(L); r_ = next((m for z0, m in topp or () if z >= z0), None) if abs(n[1]) > .5 else None
            if r_:
                ax, ay, w, d, x0, y0 = R_[r_]; V_ = [(ax + min(w, max(0, p.x * vrid - x0)), ay + min(d, max(0, y0 + d - p.y * vrid))) for p in L]
            else:
                ax, ay, w, d, *_ = R_["list_b" if z < .7 else "list_a"]; g = max(range(3), key=lambda e: abs((n[0], n[2], n[1])[e])); e = sorted((e for e in range(3) if e != g), key=lambda e: min(p[e] for p in L) - max(p[e] for p in L))
                lo = [min(p[c] for p in L) for c in e]; st = [max(p[c] for p in L) - l for c, l in zip(e, lo)]; ou, ov = nr * .377 % 1 * max(0, w - st[0]), (nr * .618 + g * .29) % 1 * max(0, d - st[1]); V_ = [(ax + min(w, ou + p[e[0]] - lo[0]), ay + min(d, ov + p[e[1]] - lo[1])) for p in L]
            x[j] = (P, [(u / sida, 1 - v / sida) for u, v in V_], n, "skolverkstad", *rest)


def hyvelbank():
    """Hyvelbänk 1,5 x 0,62 med fram- och baktång, verktyg och en påbörjad skärbräda."""
    h = .84; tp = [(h - .06, "bank"), (0, "bord")]; lada_ = lambda *a, **k: sliten_yta(lada, *a, topp=tp, **k); ror_ = lambda *a, **k: sliten_yta(ror, *a, **k)          # noqa: E731
    lada_(-.75, .75, -.12, .31, h - .075, h, B_, .005, k="wood"), lada_(-.75, .75, -.31, -.27, h - .075, h, B_, .004), lada_(-.75, .75, -.27, -.12, h - .075, h - .055, B_, .001)
    for s in (-1, 1):
        for y in (-.24, .24):
            lada_(s * .52 - .04, s * .52 + .04, y - .035, y + .035, .05, h - .075, B_, .004, adr=2)
        lada_(s * .52 - .045, s * .52 + .045, -.31, .31, 0, .07, B_, .006, adr=1)
        kol(s * .52 - .045, s * .52 + .045, -.31, .31, 0, h - .07)
    for y in (-.24, .24):
        lada_(-.48, .48, y - .018, y + .018, .20, .32, B_, .003, adr=0)
    lada_(-.48, .48, -.22, .22, .32, .335, B_, .001, adr=0)
    kol(-.75, .75, -.31, -.12, h - .075, h)
    for x, y, a in ((-.55, .31, 1), (.75, .06, 0)):                                  # tängerna: back, skruv och handtag
        if a:
            lada_(x - .17, x + .17, y + .02, y + .075, h - .13, h, B_, .006, k="wood"), cyl2((x, y, h - .07), (x, y + .17, h - .07), .015), ror_([(x - .11, y + .16, h - .07), (x + .11, y + .16, h - .07)], .010, B_, 8)
        else:
            lada_(x + .015, x + .08, y - .18, y + .20, h - .12, h, B_, .006, k="wood"), cyl2((x, y, h - .07), (x + .18, y, h - .07), .015), ror_([(x + .17, y - .11, h - .07), (x + .17, y + .11, h - .07)], .010, B_, 8)
    with at(.17, .195, h, rz=8): sliten_yta(platta, runda(.30, .18, .02, k=3), 0, .018, B_, .002, adr=0, topp=[(-1, "skiva")])
    hammare(-.40, .17, h, 14), handsag(-.08, -.035, h, 4), klubba(.52, .02, h, 58), blyerts(.10, .19, h + .018, 12, "rod")
    if form.LOD == 0:
        for k, (nm, x) in enumerate((("kladd1", -.4), ("lack", .1), ("stank", .5))):
            smuts(nm, (x - .18, -.10, h + .0004 + k * .0002), (.36, 0, 0), (0, .36, 0), (0, 0, 1))


def cyl2(a, b, r):
    ror([a, b], r, STAL, 10)


def sybord(v=0):
    """Sybord 1,2 x 0,6 med symaskin, tyg och stol."""
    w, d, h = 1.2, .6, .72
    sliten_yta(skiva, w, d, h, topp=[(0, "bord")], vrid=(1, 1, -1)[v]), ben(w, d, h), symaskin(.12, .10, h), stol(.02, -d / 2 - .17, 6 - 14 * v)
    ty = ("tyg:ravar", "tyg:blatt", "tyg:svamp")[v]
    duk(lambda u, q: (-.55 + u * .455, -.24 + q * .42 + .015 * sin(u * 9), h + .012 + .007 * sin(u * 11 + q * 5)), ty, 14, 8, .003)
    saxar(-.30, .22, h, 74), lada(.16, .42, .202, .258, 0, .040, K_ + "ljusgra", .004)          # grenuttaget på golvet, där sladden slutar
    kol(-w / 2, w / 2, -d / 2, d / 2, h - .06, h)
    for s in (-1, 1):
        kol(s * (w / 2 - .06) - .02, s * (w / 2 - .06) + .02, -d / 2 + .03, d / 2 - .03, 0, h - .06)


def tygrullar():
    """Hylla med tygrullar, ryggen i y = 0."""
    w, H, d = 1.2, 1.5, .36
    for s in (-1, 1):
        lada(s * (w / 2 - .012) - .012, s * (w / 2 - .012) + .012, 0, d, 0, H, B_, .002, adr=2)
    T_ = ("tyg:rander", "tyg:blad", "tyg:prick", "tyg:blatt", "tyg:gront", "tyg:rott", "tyg:senap", "tyg:vagor", "tyg:stjarnor", "tyg:svamp")
    for p in range(4):
        z = .06 + p * .36
        lada(-w / 2 + .02, w / 2 - .02, .005, d, z, z + .02, B_, .002, adr=0)
        for i in range(3 if p < 3 else 2):
            r = .055 + .02 * rnd()
            ror([(-.52 + .03 * rnd(), .08 + i * .125 - (.02 if i == 2 else 0), z + .02 + r), (.52 - .06 * rnd(), .08 + i * .125 - (.02 if i == 2 else 0), z + .02 + r)], min(r, .056 if i else .06), T_[(p * 3 + i) % 10], 14)
    lada(-w / 2 + .02, w / 2 - .02, .0, .005, .06, H - .02, B_, 0)
    kol(-w / 2, w / 2, 0, d, 0, H)


def notstall(x, y, rz=0):
    with at(x, y, 0, rz=rz):
        for a in (90, 210, 330):
            ror([(0, 0, .17), (.27 * cos(math.radians(a)), .27 * sin(math.radians(a)), .012)], .008, K_ + "svart", 6)
        cyl(0, 0, .10, 1.02, .009, K_ + "svart", 8)
        with at(0, .015, 1.10, rx=18):
            lada(-.24, .24, -.004, .004, -.15, .17, K_ + "svart", .002), lada(-.24, .24, -.05, 0, -.158, -.15, K_ + "svart", .001)
            for s in (-1, 1):
                q = [(s * .107 + a, -.0062 - .004 * b * b, z) for z in (-.148, .13) for a, b in ((-.10, -s), (0, 0), (.10, s))]; [bokyta([q[k], q[k + 1], q[k + 4], q[k + 3]], "noter", ((k / 2, 0), (k / 2 + .5, 0), (k / 2 + .5, 1), (k / 2, 1)), (0, 1, 0)) for k in (0, 1)]


def musikplats():
    """Stol och notställ."""
    stol(0, 0), notstall(0, .58)


def serveringsdisk():
    """Matsalens serveringsdisk 2,1 x 0,7: björkfront, rostfri skiva med värmekantiner, brickbana, glasskydd, tallrikar och brickor. Eleverna på +y-sidan."""
    w, d, h = 2.1, .62, .88
    lada(-w / 2, w / 2, -d / 2, d / 2, .10, h - .03, K_ + "ljusgra", .002, k="wood"), lada(-w / 2 + .05, w / 2 - .05, -d / 2 + .05, d / 2 - .05, 0, .10, K_ + "svart", 0)
    for i in range(4):
        x = -w / 2 + (i + .5) * w / 4
        lada(x - w / 8 + .004, x + w / 8 - .004, d / 2, d / 2 + .016, .12, h - .04, B_, .003, adr=2)
    lada(-w / 2 - .02, w / 2 + .02, -d / 2 - .02, d / 2 + .03, h - .03, h, STAL, .003, adr=0)
    for i in range(4):
        x = -.40 + i * .345
        lada(x - .16, x + .16, -.17, .14, h, h + .012, STAL, .002)
        kantinlock(x, -.015, h + .012, .285, .275, 4 * (i % 2) - 2)
    for i in range(4):                                                                # brickbana
        ror([(-w / 2, d / 2 + .07 + i * .075, h - .06), (w / 2, d / 2 + .07 + i * .075, h - .06)], .010, STAL, 8)
    for x in (-w / 2 + .15, 0, w / 2 - .15):
        lada(x - .012, x + .012, d / 2 + .01, d / 2 + .31, h - .10, h - .072, STAL, .002)
    kol(-w / 2, w / 2, d / 2, d / 2 + .31, h - .11, h - .04)
    for i in range(12):
        svarv([(.07, 0), (.12, .010), (.122, .013)], K_ + "porslin", 20, x=-.84, y=-.05, z=h + i * .009)
    for i in range(9):
        with at(.0, 0, 0):
            platta(runda(.42, .30, .03, cx=-.80, cy=d / 2 + .185, k=3), h - .05 + i * .011, h - .042 + i * .011, K_ + ("brun" if i % 3 else "gron"), .002)
    for x in (-.62, .86):
        ror([(x, .22, h), (x, .22, h + .36), (x, .05, h + .42)], .010, STAL, 8, .05)
    lada(-.64, .88, .10, .245, h + .372, h + .380, "spegel", 0)


def krokrad(v=0):
    """Hängare i korridoren, 1,6 m: hatthylla, krokar, ytterkläder, väskor och skor. Ryggen i y = 0."""
    lada(-.8, .8, 0, .02, 1.42, 1.54, B_, .003, adr=0)
    for s in (-.7, 0, .7):
        ror([(s, .01, 1.52), (s, .25, 1.70)], .008, K_ + "morkgra", 6)
    for i in range(4):
        ror([(-.8, .05 + i * .065, 1.70), (.8, .05 + i * .065, 1.70)], .008, K_ + "morkgra", 8)
    H_ = ((("Parkas", 0), ("Skaljacka2", 2), ("Ryggsack", 4), ("Huvtroja", 6)), (("Ullrock", 0), ("Gympapase", 2), ("Tackjacka2", 4), ("Parkas2", 6)))[v]     # några krokar är alltid tomma
    for i in range(8):
        x = -.70 + i * .2; ror([(x, .02, 1.50), (x, .062, 1.485), (x, .075, 1.505), (x, .072, 1.525)], .0045, STAL, 6, .015)
    for n, i in H_:
        x, z = -.70 + i * .2, 1.497; plagg(n, x, .02, z, rz=(i * 37 % 7) - 3, vagg=True)
        if n.startswith(("Rygg", "Gymp")) and form.LOD < 2: [ror([(x - .02, .045, z - .012), (x - .012 + e, .066, z + .004), (x + .012 + e, .066, z + .004), (x + .02, .045, z - .012)], .0032, K_ + "svart", 5, .01) for e in (-.003, .003)]
    lada(-.8, .8, .03, .33, .40, .425, B_, .004, adr=0)                               # sittbänk med skohylla
    for s in (-.76, 0, .76):
        lada(s - .012, s + .012, .05, .31, 0, .40, K_ + "morkgra", .003)
    for i in range(3):
        ror([(-.75, .08 + i * .10, .13), (.75, .08 + i * .10, .13)], .008, K_ + "morkgra", 6)
    for i, (x, so) in enumerate((((-.52, 0), (.14, 2), (.50, 1)), ((-.30, 1), (.36, 0)))[v]): skopar(x, .185, .139, so, 4 - 5 * i)
    kol(-.8, .8, 0, .33, 0, .43), kol(-.8, .8, 0, .06, .43, 1.75)


MOBLER = {
    **{f"Bank_{c}": (bank, i) for i, c in enumerate(("A", "B", "C", "NO"))}, "Kateder": (kateder,),
    "Matbord_A": (matbord, 3, 1.8, .8, 1), "Matbord_B": (matbord, 3, 1.8, .8, 0), "Grupprumsbord": (matbord, 2, 1.2, .8, 2),
    "Bokhylla_A": (bokhylla, 0), "Bokhylla_B": (bokhylla, 1), "Bokhylla_Lag": (bokhylla, 2, .98, 1.02, .30, 3),
    **{f"Slitage_{f}": (slitage, f) for f in range(3)}, "Dorrslit_V_A": (dorrslit, 1, 0), "Dorrslit_H_B": (dorrslit, -1, 1), "Skapbank": (skapbank,), "Hyvelbank": (hyvelbank,), "Sybord_A": (sybord, 0), "Sybord_B": (sybord, 1), "Sybord_C": (sybord, 2), "Tygrullar": (tygrullar,), "Musikplats": (musikplats,), "Serveringsdisk": (serveringsdisk,),
    **{"Hyllsaker_" + k: (fn,) for k, (fn, r) in forrad.HYLLOR.items()},
    "Krokrad_A": (krokrad, 0), "Krokrad_B": (krokrad, 1),
    **{"Tavla_" + n.capitalize(): (skrivtavla, n) for n in ("matte", "svenska", "engelska", "natur", "sverige", "slojd")},
    **{"Skylt_" + k[6:].capitalize(): (skylt, k[6:]) for k in form.R if k.startswith("skylt_")},
    **{"Blad_" + k[5:].capitalize(): (blad, k[5:], *((.98, .66) if k == "blad_grundamnen" else ())) for k in form.R if k.startswith("blad_")},
}
if __name__ == "__main__":
    sys.modules["mobler"] = sys.modules["__main__"]                              # forrad.py lånar böckerna härifrån
    arg = sys.argv[sys.argv.index("--") + 1:]
    for n, (fn, *a) in MOBLER.items():
        if len(arg) < 4 or re.search(arg[3], n):
            bygg("Skola_" + n, fn, *a)
    form.modell.spara()
