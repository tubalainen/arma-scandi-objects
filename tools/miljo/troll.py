r"""Skogstroll i sten och rot (ärende 17): eget verk. Ett rotvälte som vuxit över ett stenblock, där man anar ett ansikte och två armar.

    blender.exe -b --factory-startup --python tools\miljo\troll.py -- [bilder]
Bygger i (x, y upp, z fram). H = nätets steg, PROV = bildkvalitet."""
import bpy, math, os, random, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import saga as s  # noqa: E402
import saga_delar as sd  # noqa: E402
from form import Falt, brus3  # noqa: E402
V_ = (sys.argv[sys.argv.index("--") + 1:] + ["fram,snett,sida,ansikte"])[0].split(",")
H = float(os.environ.get("H", .011))
rg = np.random.default_rng(17)
t0 = time.time()
S = s.scen()
# ---------------------------------------------------------------- blocket: naturlig sten, klippt av plan och rundad
B = Falt((-1.25, -.45, -1.15), (1.25, 1.45, 1.15), .016)
BC, BR = np.array((0, .42, -.08)), np.array((.88, .80, .78))
B.boll(BC, BR, .01)
for i in range(16):
    n = rg.normal(size=3) * (1, .8, 1)
    n /= np.linalg.norm(n)
    G = np.stack(np.meshgrid(*[B.lo[k] + B.h * np.arange(B.n[k]) for k in range(3)], indexing="ij"), -1)
    L = np.linalg.norm(n * BR) * rg.uniform(.80, .93)
    d = ((G - BC) @ n - L).astype(np.float32)
    h = np.clip(.5 + .5 * (B.d - d) / .07, 0, 1)
    B.d = B.d * h + d * (1 - h) + .07 * h * (1 - h)
B.slata(2)


def avst(p):
    q = (np.asarray(p) - B.lo) / B.h
    i = np.clip(q.astype(int), 0, np.array(B.n) - 2)
    f = np.clip(q - i, 0, 1)
    ut = 0
    for k in range(8):
        o = np.array([k & 1, k >> 1 & 1, k >> 2 & 1])
        ut += B.d[tuple(i + o)] * np.prod(np.where(o, f, 1 - f))
    return ut


def ut_ur(p, r):
    """Skjuter ut punkten så att en rot med radien r ligger på stenen, till en tredjedel nedsjunken."""
    p = np.array(p, float)
    for _ in range(14):
        d = avst(p) - r * .45
        if d >= 0:
            break
        g = np.array([avst(p + e) - avst(p - e) for e in np.eye(3) * .02])
        p += g / (np.linalg.norm(g) + 1e-9) * (-d + .002)
    return p


# ---------------------------------------------------------------- veden
F = Falt((-1.75, -.25, -1.45), (1.75, 2.55, 1.70), H)
SEG = []                                                                    # alla bitar: ådringen följer dem


NR = [0]                                                                    # vilken rot i ordningen


def rot(P, R, k=.05, n=7, knot=0., bort=False, vingel=0.):
    Q = s.spline(P, n)
    r = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(R)), R)
    if knot:
        r = r * (1 + knot * np.interp(np.arange(len(Q)), np.arange(0, len(Q) + 4, 3), rg.normal(size=len(np.arange(0, len(Q) + 4, 3)))))
    if vingel:
        x = np.arange(0, len(Q) + 5, 4)
        Q = Q + np.stack([np.interp(np.arange(len(Q)), x, rg.normal(size=len(x))) for _ in range(3)], -1) * vingel * np.sin(np.linspace(0, math.pi, len(Q)))[:, None]
    F.ror(Q, r, k, bort=bort)
    if not bort:
        NR[0] += 1
        u, sl, o = np.cross(Q[1] - Q[0], (.31, .2, .93)), rg.uniform(0, 9), rg.uniform(-9, 9, 3)
        for a, b, p, q in zip(Q, Q[1:], r, r[1:]):
            d = (b - a) / (np.linalg.norm(b - a) + 1e-9)
            u = u - d * (u @ d)
            u /= np.linalg.norm(u) + 1e-9
            SEG.append((a, b, max(p, q), u, np.cross(d, u), sl, o, NR[0]))
            sl += np.linalg.norm(b - a)
    return Q, r


KRONA = []
# stammen: inre kärna och tolv strängar som löper upp genom halsen och huvudet, avbrutna upptill
rot([(0, .90, -.12), (.02, 1.25, -.12), (.05, 1.55, -.08), (.07, 1.84, -.06), (.05, 1.98, -.10)], [.42, .33, .31, .29, .20], .08)
for i in range(12):
    a, tw = 2 * math.pi * (i + rg.uniform(-.25, .25)) / 12, rg.uniform(-.5, .1)
    e = [(y, a + tw * t, r) for t, (y, r) in enumerate(((1.02, .44), (1.30, .32), (1.58, .30), (1.82, .28)))]
    P = [(x0 + r * math.sin(v), y, -.09 + r * .95 * math.cos(v)) for (y, v, r), x0 in zip(e, (0, .02, .05, .07))]
    fr = math.cos(a + tw * 2)
    if fr < .35:                                                            # bakåt och åt sidorna: spetsiga flisor där stammen gick av
        x, y, z = P[-1]
        P += [(x * 1.08, y + rg.uniform(.10, .22), z - .02), (x * 1.15, y + rg.uniform(.28, .52), z - .05)]
        R = [.11, .085, .08, .075, .050, .008]
    else:
        P[-1] = (P[-1][0] * .9, 1.90, -.02)
        R = [.10, .075, .07, .06]
    rot(P, R, .035, knot=.10, vingel=.012)
# rötterna rinner ned över stenen som ett nät och ut i marken
for i in range(24):
    a = 2 * math.pi * (i + rg.uniform(-.3, .3)) / 24
    tjock = rg.choice((.045, .060, .080, .105)) * rg.uniform(.9, 1.15)
    d, ta, P = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]), []
    if d[2] > .80:
        tjock = min(tjock, .050)                                            # smalt mitt fram: stenen är magen
    sv = rg.uniform(-.42, .42)
    for j, y in enumerate((1.22, 1.00, .74, .46, .18)):
        r0 = (.34, .58, .80, .92, .98)[j]
        P.append(ut_ur(np.array([0, y, -.08]) + d * r0 * (.72 if j else 1) + ta * sv * j / 4 + ta * rg.normal() * .07, tjock * (1 - .08 * j)))
    L = rg.uniform(1.12, 1.50)
    P += [np.array([0, .0, -.05]) + d * L * .90 + ta * (sv + rg.normal() * .1), np.array([0, -.10, -.05]) + d * L * 1.08 + ta * (sv * 1.4 + rg.normal() * .14)]
    Q, r = rot(P, [tjock * 1.25, tjock * 1.1, tjock, tjock * .92, tjock * .95, tjock * .62, tjock * .25], .035, knot=.10, vingel=.030)
    for _ in range(rg.integers(1, 4)):                                      # grenar av
        j = rg.integers(len(Q) // 4, int(len(Q) * .75))
        o = ta * rg.choice((-1, 1)) * rg.uniform(.18, .45)
        q = [Q[j]] + [ut_ur(Q[min(len(Q) - 1, j + 6 * m)] + o * m / 3 * 1.1, r[j] * .4) for m in (1, 2, 3)]
        rot(q, [r[j] * .62, r[j] * .5, r[j] * .36, r[j] * .12], .028, knot=.10, vingel=.025)
# armarna: långa rötter som böjer ut, framåt och greppar om stenen, olika höga
for sx in (-1, 1):
    lyft = .13 if sx > 0 else -.02
    hl, hand = np.array((sx * .93, .88 + lyft, .22)), ut_ur((sx * .50, .66 + lyft, .72), .06)
    for q, tj in enumerate((1., .62)):                                      # två rötter tvinnade om varandra
        o = np.array((.0, .07, .05)) * q
        rot([(sx * .24, 1.32 - .05 * q, -.08), np.array((sx * .50, 1.33, -.06)) + o, np.array((sx * .78, 1.17 + lyft * .7, .02)) - o * .8, hl + o * .7, np.array((sx * .78, .70 + lyft, .56)) - o * .6, hand], [.135 * tj, .115 * tj, .098 * tj, .088 * tj, .076 * tj, .064 * tj], .035, knot=.12, vingel=.02)
    for dx, dy, l in ((-.24, .05, .22), (-.17, -.14, .30), (-.03, -.24, .34), (.10, -.20, .26)):      # fingrar som letar sig ned över stenen
        p1, p2 = ut_ur(hand + np.array([sx * dx * .5, dy * .5 + .03, .06]), .035), ut_ur(hand + np.array([sx * dx, dy, .04]), .022)
        rot([hand, p1, p2, ut_ur(hand + np.array([sx * dx * 1.3, dy - l * .42, -.01]), .012), ut_ur(hand + np.array([sx * dx * 1.5, dy - l * .8, -.03]), .006)], [.050, .038, .029, .018, .006], .022, knot=.16, vingel=.012)
    rot([hl, hl + (sx * .14, -.05, .0), hl + (sx * .25, .02, -.05)], [.055, .032, .008], .04, knot=.1)      # avbruten rotstump vid armbågen
# ansiktet: bara rötter, kvisthål och en spricka. En rot går över pannan, delar sig och blir näsa och ögonbryn
rot([(.20, 1.97, .02), (.10, 1.88, .20), (.065, 1.76, .285), (.085, 1.63, .345), (.050, 1.49, .400), (.0, 1.40, .400), (-.035, 1.335, .365)], [.05, .056, .054, .050, .052, .042, .014], .026, knot=.16)      # näsan: en krokig rot
rot([(.085, 1.56, .36), (.12, 1.475, .375), (.10, 1.425, .36)], [.03, .040, .02], .025), rot([(.02, 1.54, .38), (-.045, 1.465, .37), (-.03, 1.42, .35)], [.025, .034, .018], .025)
rot([(.07, 1.80, .25), (-.06, 1.795, .295), (-.19, 1.745, .255), (-.29, 1.62, .13), (-.32, 1.44, .02), (-.30, 1.22, .03)], [.040, .054, .052, .046, .042, .05], .028, knot=.12, vingel=.012)      # bryn som fortsätter ned längs kinden
rot([(.09, 1.83, .24), (.20, 1.855, .275), (.33, 1.80, .20), (.41, 1.65, .06), (.40, 1.45, .0), (.36, 1.24, .02)], [.040, .058, .056, .048, .044, .05], .028, knot=.12, vingel=.012)
rot([(.04, 1.90, .20), (-.10, 1.88, .235), (-.24, 1.83, .15), (-.33, 1.74, .0)], [.03, .036, .034, .03], .025, knot=.1), rot([(.14, 1.92, .16), (.27, 1.93, .16), (.38, 1.86, .04)], [.03, .036, .03], .025, knot=.1)      # rynkor i pannan
for sx, x, y, z in ((-1, -.105, 1.685, .275), (1, .235, 1.725, .255)):
    F.boll((x, y, z), (.074, .054, .115), .022, bort=True)                  # kvisthål i djup skugga
    rot([(x - .085, y - .040, z + .005), (x, y - .062, z + .030), (x + .085, y - .035, z)], [.014, .022, .014], .020)
    rot([(x + sx * .02, y - .09, z + .02), (x + sx * .085, y - .17, z - .015), (x + sx * .10, y - .30, z - .06), (x + sx * .06, y - .42, z - .08)], [.030, .046, .040, .028], .035, knot=.10)      # kindben: en rot till
M_ = [(-.215, 1.255, .185), (-.12, 1.290, .275), (.02, 1.305, .325), (.16, 1.290, .285), (.27, 1.275, .175)]
rot([tuple(np.array(p) + (0, -.048, .0)) for p in M_], [.022, .034, .038, .034, .022], .028, knot=.12)      # underläpp
rot([tuple(np.array(p) + (0, .042, .0)) for p in M_], [.02, .026, .026, .026, .02], .028, knot=.12)
F.ror(s.spline(M_, 8), np.interp(np.linspace(0, 1, 33), [0, .2, .5, .8, 1], [.008, .017, .024, .016, .006]), .010, bort=True)      # munnen är en spricka
rot([(.03, 1.22, .27), (.05, 1.12, .33), (.03, .98, .36), (.05, .82, .60)], [.085, .070, .045, .02], .045, knot=.14)      # hakan går över i en rot
# sidorna: avbrutna grenstumpar, inte öron
for P, R in (([(-.24, 1.66, -.06), (-.42, 1.70, -.08), (-.58, 1.78, -.14), (-.66, 1.90, -.16)], [.075, .055, .036, .010]), ([(.32, 1.70, -.08), (.46, 1.69, -.10), (.545, 1.72, -.14)], [.07, .055, .040]), ([(-.50, 1.735, -.10), (-.60, 1.69, -.04)], [.028, .008])):
    rot(P, R, .035, knot=.12)
# rotplattan: grövre rötter som spretar uppåt och bakåt, som på ett omkullblåst träd
for i in range(17):
    a = math.pi + rg.uniform(-1.75, 1.75)
    d = np.array([math.sin(a) * rg.uniform(.6, 1), rg.uniform(.35, 1.1), math.cos(a) * .75])
    d /= np.linalg.norm(d)
    p, l = np.array([.05 + .22 * math.sin(a), rg.uniform(1.72, 1.98), -.10 + .20 * math.cos(a)]), rg.uniform(.30, .72)
    P = [p, p + d * l * .35, p + d * l * .7 + rg.normal(size=3) * .05, p + d * l + rg.normal(size=3) * .09 - (0, .08 * l, 0)]
    r_ = rg.uniform(.030, .058)
    Q, r = rot(P, [r_ * 1.3, r_, r_ * .6, .007], .035, knot=.12, vingel=.03)
    KRONA.append((Q, r))
F.slata(1)
print("fält", round(time.time() - t0), "s", len(SEG), "bitar", flush=True)

# ---------------------------------------------------------------- barken: ådring längs varje rot
P, Fc = F.nat()
P = P.astype(np.float32)
best, tj = np.full(len(P), 9., np.float32), np.ones(len(P), np.float32)
nast = np.full(len(P), 9., np.float32)                                      # näst närmaste roten (en annan än den närmaste)
G, HOR = np.zeros((len(P), 3), np.float32), np.zeros(len(P), int)
for a, b, r, u, w, sl, o, nr in SEG:                                            # närmaste roten bestämmer ådringens riktning
    d = b - a
    L = float(np.linalg.norm(d)) + 1e-9
    m = np.where((np.abs(P - a - d / 2) < r * 1.7 + L / 2 + .03).all(1))[0]
    if not len(m):
        continue
    v = P[m] - a
    t = np.clip(v @ d / L ** 2, 0, 1)
    v = v - t[:, None] * d
    e = np.abs(np.linalg.norm(v, axis=1) - r) / (r + .03)
    k = e < best[m]
    annan = HOR[m] != nr
    nast[m] = np.where(k & annan, best[m], np.where(~k & annan, np.minimum(nast[m], e), nast[m]))
    m, v, t = m[k], v[k], t[k]
    best[m], tj[m], HOR[m] = e[k], r, nr
    G[m] = np.stack([v @ u, v @ w, (sl + t * L) * .11], -1) + o
tj = np.clip(tj / .11, .25, 1)


def normal(P, Fc):
    q = np.array([f if len(f) == 4 else (*f, f[2]) for f in Fc])
    n = np.cross(P[q[:, 2]] - P[q[:, 0]], P[q[:, 3]] - P[q[:, 1]])
    N = np.zeros_like(P)
    for k in range(4):
        np.add.at(N, q[:, k], n)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)


Fc = s.vanda(P, Fc)
N = normal(P, Fc)
G = G + np.stack([brus3(P, 1.6, 3, 2), brus3(P, 1.6, 4, 2), np.zeros(len(P))], -1).astype(np.float32) * .018      # ådringen slingrar lite
r1 = 1 - np.abs(np.clip(brus3(G, 7.5, 5, 3), -1.4, 1.4)) / 1.4               # åsar
r2 = 1 - np.abs(np.clip(brus3(G, 19, 8, 2), -1.4, 1.4)) / 1.4
knol = np.clip(brus3(P, 3.2, 11, 2), 0, 2)
fara = np.clip((r1 ** 1.5) * .7 + r2 * .3, 0, 1)
P2 = P + N * (((r1 ** 1.6 - .5) * .020 + (r2 - .5) * .008 + knol * .008) * tj)[:, None]
# i skarven mellan två rötter får varje yta en enda rots ådring, annars töjs den till grå band
Q4 = np.array([f if len(f) == 4 else (*f, f[2]) for f in Fc])
h4 = HOR[Q4]
valj = (h4[:, :, None] == h4[:, None, :]).sum(2).argmax(1)
ratt = h4 == h4[np.arange(len(Q4)), valj][:, None]
GH = np.where(ratt[:, :, None], G[Q4], G[Q4[np.arange(len(Q4)), valj]][:, None, :])
fara = fara.copy()
sk = np.clip((nast - best) / .55, 0, 1)
for _ in range(6):                                                          # jämnas ut över grannarna
    su, an_ = np.zeros(len(P)), np.zeros(len(P))
    me_ = sk[Q4].mean(1)
    for k_ in range(4):
        np.add.at(su, Q4[:, k_], me_), np.add.at(an_, Q4[:, k_], 1)
    sk = su / np.maximum(an_, 1)
sk = sk * sk * (3 - 2 * sk)
P2 = P2 - N * ((1 - sk) * .007 * tj)[:, None]                               # en mjuk ränna mellan rötterna
print("bark", len(P), round(time.time() - t0), "s", flush=True)

# ---------------------------------------------------------------- material
m = s.Nod("rot")
q = m.attr("adra", True)
djup = m.attr("fara")
fin = m.brus(q, 38, 6, .6)
fin2 = m.brus(q, 130, 4, .6)
Pp = m.pos()
ved = m.mix(m.ramp(fin, .35, .68), (.040, .026, .017), (.165, .118, .078))
ved = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(Pp, 2.6, 4), .45, .62), .75), ved, m.mix(fin, (.105, .092, .078), (.30, .275, .235)))      # solblekt grått
ved = m.mix(m.ma("MULTIPLY", m.ramp(djup, .46, .20), .85), ved, (.014, .010, .007))
ved = m.mix(m.ma("MULTIPLY", m.ma("SUBTRACT", 1., m.attr("skarv")), .62), ved, (.026, .020, .014))
ao = m.n("AmbientOcclusion")
ao.inputs["Distance"].default_value = .12
ved = m.mix(m.ma("MULTIPLY", m.ma("SUBTRACT", 1., ao.outputs["AO"]), .8), ved, (.018, .014, .010))
lav = m.ma("MULTIPLY", m.ramp(m.brus(Pp, 16, 6, .65), .60, .64), m.ramp(m.brus(Pp, 2.1, 2), .5, .6))
ved = m.mix(lav, ved, (.30, .33, .25))
h = m.ma("ADD", m.ma("MULTIPLY", fin, 1., k=False), m.ma("MULTIPLY", fin2, .45, k=False), k=False)
fuk = m.ramp(m.ma("ADD", sd.zled(m, Pp), m.ma("MULTIPLY", m.brus(Pp, 6, 5), -.4, k=False), k=False), .16, -.18)      # mörkt och fuktigt närmast marken
ved = m.mix(m.ma("MULTIPLY", fuk, .75), ved, m.mix(m.brus(Pp, 30), (.022, .018, .011), (.050, .050, .022)))
f_, h_, _ = s.mossa(m, ved, h, .25, .62)
f_ = m.mix(m.ma("MULTIPLY", sd.spillning(m, Pp, 6.5, .09, .13), .75), f_, (.36, .355, .32))
ROT = m.ut(f_, .82, h_, .014)
OGA = s.Nod("oga")
OGA = OGA.ut(OGA.mix(OGA.brus(OGA.pos(), 60, 4), (.010, .009, .008), (.050, .046, .040)), .95, OGA.brus(OGA.pos(), 90, 4), .004)
STEN = s.stenmat("block", 1.15, .62)
tr = s.objekt("troll", P2, Fc, ROT, {"fara": fara, "skarv": sk})
me = tr.data
at = me.attributes.new("adra", "FLOAT_VECTOR", "CORNER")
at.data.foreach_set("vector", np.concatenate([GH[i, :len(f)] for i, f in enumerate(Fc)]).astype(np.float32).ravel())
Pb, Fb = B.nat()
Fb = s.vanda(Pb, Fb)
Nb = normal(Pb, Fb)
s.objekt("block", Pb + Nb * (brus3(Pb, 2.2, 2, 4) * .016 + brus3(Pb, 9, 4, 3) * .004)[:, None], Fb, STEN)
# ---------------------------------------------------------------- tunna rötter: håret, skägget och trådar på stenen
delar = []


def trad(p, d, l, r, tyngd, lock=.25, n=16, av=.28):
    p, d = np.array(p, float), np.array(d, float)
    d /= np.linalg.norm(d)
    Q, v = [p], rg.normal(size=3)
    for i in range(n):
        v = v * .60 + rg.normal(size=3) * .75
        d = d + np.array([0, -tyngd, 0]) / n * 2.2 + v * lock / math.sqrt(n)
        d /= np.linalg.norm(d)
        Q.append(Q[-1] + d * l / n)
    t = np.linspace(0, 1, n + 1)
    x = np.arange(0, n + 4, 2)
    R = r * (1 - t ** 1.2 * (.45 if rg.random() < av else .90)) * (1 + .22 * np.interp(np.arange(n + 1), x, rg.normal(size=len(x))))      # ojämn, ibland tvärt avbruten
    v_, f_, _ = s.ror(Q, np.maximum(R, .0007), 7)
    f_ += [tuple(range(7))[::-1], tuple(range(len(v_) - 7, len(v_)))]
    o = rg.uniform(-9, 9, 3)
    delar.append((v_, f_, [o + (math.cos(k % 7) * r, math.sin(k % 7) * r, k // 7 * l / n * .11) for k in range(len(v_))]))
    return Q


for Q, r in KRONA:                                                          # rottrådar från rotplattan
    for _ in range(26):
        j = rg.integers(2, len(Q) - 1)
        d = (Q[j] - Q[j - 1]) / np.linalg.norm(Q[j] - Q[j - 1]) * rg.uniform(.2, 1.1) + rg.normal(size=3) * .75
        gr = rg.choice((.0014, .0024, .0045, .009), p=(.36, .34, .20, .10)) * rg.uniform(.7, 1.3)
        q = trad(Q[j], d, rg.uniform(.05, .20) + gr * 26 * rg.random(), min(gr, r[j] * .55), rg.uniform(.5, 1.6), .62)
        for _ in range(rg.integers(0, 4)):
            i_ = rg.integers(3, 14)
            trad(q[i_], rg.normal(size=3) * .8 + d, rg.uniform(.03, .13), min(gr * .55, .003), 1.0, .7, 9)
for i in range(120):                                                        # skägget
    x = rg.uniform(-.20, .27)
    trad((x, 1.235 + abs(x - .03) * .2 + rg.uniform(-.03, .02), .31 - abs(x - .03) * .55), (rg.normal() * .2, -1, .35), rg.uniform(.12, .42), rg.uniform(.003, .009), .6, .26)
for i in range(60):                                                         # trådar från armarna och öronen
    j = rg.integers(0, len(SEG))
    a, b, r = SEG[j][:3]
    if a[1] < .8 or r < .03:
        continue
    trad(a + (0, -r * .7, 0), (rg.normal() * .3, -1, rg.normal() * .3), rg.uniform(.08, .26), rg.uniform(.003, .007), .8, .25, 9)
V, Ff, G2 = s.ihop(delar)
s.objekt("tradar", V, s.vanda(V, Ff), ROT, {"adra": G2, "fara": np.full(len(V), .6), "skarv": np.ones(len(V))})
for x, y, z in ((-.100, 1.676, .186), (.232, 1.714, .168)):
    import bpy
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=.036, location=(x, -z, y))
    o = bpy.context.object
    for q_ in o.data.vertices:                                              # en ojämn sten, inte en kula
        n_ = q_.co.normalized()
        q_.co *= .92 + .16 * float(brus3(np.array([[n_.x * .8 + x * 9, n_.y * .8, n_.z * .8]], np.float32), 1.3, 7, 2)[0])
    o.scale = (1.1, .8, .78)
    o.data.shade_smooth(), o.data.materials.append(OGA)
rl = random.Random(6)
YT = sd.landa([bpy.data.objects["troll"], bpy.data.objects["block"]], [(rl.uniform(-1.05, 1.05), rl.uniform(-1.0, .75)) for _ in range(900)], brant=.80)
sd.skrap("skrap", [q for q in YT if q[0].z > .05][:190], 12, sd.lovmat(), .62)      # löv och barr som lagt sig på axlarna, armarna och stenen
sd.gras("gras", [(r * math.cos(a), -.05 + r * math.sin(a) * .85, -.01) for r, a in ((rl.uniform(.85, 1.35), rl.uniform(0, 6.3)) for _ in range(48))], 5, sd.grasmat(), (.09, .25))
bpy.ops.wm.save_as_mainfile(filepath=s.UTB + "/troll.blend", compress=True)
K = {"fram": ((0, -6.2, 1.65), (0, 0, 1.10), 50), "snett": ((3.0, -5.0, 1.7), (0, 0, 1.08), 50), "sida": ((-5.9, -1.4, 1.7), (0, 0, 1.08), 50), "ansikte": ((.35, -2.7, 1.72), (.04, 0, 1.55), 62), "bak": ((-1.6, 5.8, 1.8), (0, 0, 1.08), 50)}
for v in V_:
    s.bild.ta(f"{s.UTB}/troll_{v}.png", *K[v])
s.ark([f"{s.UTB}/troll_{v}.png" for v in V_], s.UTB + "/troll.jpg", 2)
print("KLAR", round(time.time() - t0), "s")
