r"""Rummens ytor (golv, bröstning, lister, slitage) och fönstren (bräda, gardiner, krukväxter). Husets koordinater: x, y = husets z, z = höjd."""
import json
from pathlib import Path
from form import *  # noqa: F401,F403
import form
import plan
from inne import FYRA, K_, B_
VG = json.loads((Path(__file__).resolve().parent / "vaggar.json").read_text())        # [axel, läge, riktning, från, till], uppmätt 0,6 m över marken
G = .119
RUM = {                                                                              # x0 x1 z0 z1, golv, bröstning, höjd
    "skot": (-7.1, -1.89, 9.42, 13.387, "golv_bla", "kakel", 1.25), "pers": (-7.1, -1.89, 5.92, 9.22, "golv_gra", None, 0),
    "E1": (1.89, 7.1, -1.366, 5.519, "golv_gul", "brost_bla", .95), "E2": (1.89, 7.1, -8.683, -1.566, "golv_gra", "brost_gul", .95), "E3": (1.89, 7.1, -15.813, -8.883, "golv_gul", "brost_rosa", .95),
    "W1": (-7.1, -1.89, -1.366, 5.719, "golv_gra", "kakel", 1.25), "W2": (-7.1, -1.89, -8.683, -1.566, "golv_gul", "brost_gron", .95), "W3": (-7.1, -1.89, -15.813, -8.883, "golv_bla", "brost_bla", .95),
    "hall": (-1.49, 7.1, 5.92, 13.387, "golv_gra", "brost_gron", .95), "korr": (-1.49, 1.49, -15.813, 5.919, "golv_gra", "brost_gron", .95)}
DORR = [(s, a, b) for s, L in ((1, ((-13.048, -11.629), (-5.791, -4.372), (1.433, 2.851))), (-1, ((-13.048, -11.629), (-5.791, -4.372), (1.433, 2.851), (7.29, 8.725), (11.01, 12.445)))) for a, b in L]


def vaggar(n):
    x0, x1, z0, z1 = RUM[n][:4]
    ut = []
    for ax, c, s, a, b in VG:
        m = (a + b) / 2
        x, z = (c + s * .1, m) if ax == 0 else (m, c + s * .1)
        if x0 < x < x1 and z0 < z < z1 and b - a > .12:
            ut.append((ax, c, s, a, b))
    return [w for w in ut if not any(v[0] == w[0] and v[2] == w[2] and 0 < (v[1] - w[1]) * w[2] < .03 and v[3] < w[4] - .05 and v[4] > w[3] + .05 for v in ut)]


def mot(ax, c, s, a, b):
    """Lokalt: x längs väggen från 0, y in i rummet."""
    rz = (-90 if s > 0 else 90) if ax == 0 else (0 if s > 0 else 180)
    o = (c, b if s > 0 else a) if ax == 0 else (a if s > 0 else b, c)
    return at(o[0], o[1], 0, rz=rz)


def golvdekal(namn, x, y, w, d, i=0, rz=0, u=(0, 1), v=(0, 1)):
    z = G + .0072 + i * .0005
    with at(x, y, 0, rz=rz):
        slitruta(namn, [(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, d / 2, z), (-w / 2, d / 2, z)], (0, 0, 1), *u, *v)


def rum():
    q = form.MOD.rnd
    for k, (n, (x0, x1, z0, z1, golv, br, hh)) in enumerate(RUM.items()):
        o = q.random()
        P = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        ruta([(a, b, G + .005) for a, b in P], [((b if k % 2 else a) / 2 + o, (a if k % 2 else b) / 2 + o) for a, b in P], golv, (0, 0, 1))
        ritat = False
        for w in vaggar(n):
            L, dz = w[4] - w[3], .0014 * w[0]                                        # väggar åt olika håll: listerna möts inte i samma plan
            with mot(*w):
                u = q.random()
                if br:
                    y = .004
                    sk = (4., .95) if br != "kakel" else (1., 1.)
                    ruta([(0, y, G), (L, y, G), (L, y, G + hh), (0, y, G + hh)], [(a / sk[0] + (u if br != "kakel" else 0), b / sk[1]) for a, b in ((0, 0), (L, 0), (L, hh), (0, hh))], br, (0, 1, 0))
                    if form.LOD < 2:
                        lada(0, L, 0, .012 if br != "kakel" else .007, G + hh + dz, G + hh + dz + (.034 if br != "kakel" else .012), B_ if br != "kakel" else K_ + "ljusgra", .004, adr=0)
                if n in ("hall", "skot") and form.LOD < 2:                              # mattan är uppvikt mot väggen
                    q_ = [(.034, G + .0052), (.020, G + .008), (.0105, G + .018), (.0075, G + .034), (.0072 + dz, G + .105)]
                    for (y0, z0_), (y1, z1_) in zip(q_, q_[1:]):
                        ruta([(0, y0, z0_), (L, y0, z0_), (L, y1, z1_), (0, y1, z1_)], [(a / 2, b / 2 + .1) for a, b in ((0, z0_ - y0), (L, z0_ - y0), (L, z1_ - y1), (0, z1_ - y1))], golv, (0, 1, 0) if z1_ - z0_ > y0 - y1 else (0, 0, 1))                   # golvets eller väggens normal: 45 grader gav en vit blänkstrimma av lampan
                elif form.LOD < 2 and br != "kakel":
                    lada(0, L, 0, .014, G + .004 + dz, G + .092 + dz, "malat_ljus", .005, adr=0)
                if form.LOD == 0 and br and br != "kakel":
                    if n in ("hall", "korr") or L > 3:                               # sulmärken längs sockeln
                        for i in range(math.ceil(L / 4)):
                            l = min(4, L - i * 4)
                            slitruta("sula", [(i * 4, .0062, G + .10), (i * 4 + l, .0062, G + .10), (i * 4 + l, .0062, G + .37), (i * 4, .0062, G + .37)], (0, 1, 0), 0, l / 4)
                    if L > 1.1:
                        T_ = [("kladd1", .45), ("kladd2", L - .45)] + ([("tusch", L * (.3 + .4 * q.random()))] if n in ("E1", "E2") and L > 3 and not ritat else []) + ([("tejp", L * (.25 + .5 * q.random()))] if L > 2 else [])
                        ritat = ritat or any(d_ == "tusch" for d_, _ in T_)
                        for i, (d_, x) in enumerate(T_):
                            s, h = .40, G + (.50 if d_ == "tusch" else .53)
                            x = min(max(x, s), L - s)
                            y = .0066 + i * .0004
                            halv = d_ == "tusch" and n == "E2"                                 # i ateljén bara slingorna, ingen gubbe
                            slitruta(d_, [(x - s, y, h - s), (x + s, y, h - s), (x + s, y, h + s * (0 if halv else 1)), (x - s, y, h + s * (0 if halv else 1))], (0, 1, 0), 0, 1, 0, .5 if halv else 1)
    for s, a, b in DORR:                                                             # trösklar
        x0, x1 = sorted((s * 1.49, s * 1.89))
        golv = "golv_gra"
        ruta([(x0, a, G + .005), (x1, a, G + .005), (x1, b, G + .005), (x0, b, G + .005)], [(x0 / 2, a / 2), (x1 / 2, a / 2), (x1 / 2, b / 2), (x0 / 2, b / 2)], golv, (0, 0, 1))
        if form.LOD < 2:
            x = s * 1.885
            lada(x - .02, x + .02, a + .002, b - .002, G + .003, G + .0085, "stal", .002, adr=1)
        if form.LOD == 0:
            with at(s * 1.49, a - .17, 0, rz=90 if s > 0 else -90):                   # strömbrytare
                lada(-.041, .041, 0, .010, G + 1.02, G + 1.102, K_ + "creme", .005), lada(-.027, .027, .010, .014, G + 1.034, G + 1.088, K_ + "creme", .002)
            for i, x in enumerate((1.15, 2.35)):
                golvdekal("under", s * x, (a + b) / 2, 1.25, 1.25, i, 90 * i)
    if form.LOD == 0:                                                               # golvens slitage där man går och sitter
        for i in range(6):
            a = -15.8 + i * 4
            l = min(4, 13.38 - a) if i == 5 else 4
            golvdekal("strak", 0, a + l / 2, l, 1.7, 2, 90, (0, l / 4))
        a = 13.38 - (-15.8 + 24)
        golvdekal("strak", 0, 8.2 + a / 2, a, 1.7, 2, 90, (0, a / 4))
        golvdekal("strak", 3.6, 11.75, 4, 1.3, 3), golvdekal("strak", 3.6, 7.75, 4, 1.3, 3)
        golvdekal("lera", .0, 12.35, 2.3, 2.0, 4), golvdekal("lera", 4.4, 12.65, 3.4, 1.2, 4, 0), golvdekal("lera", .2, -14.9, 2.0, 1.7, 4, 180)
        for n, x, y, z, yaw in plan.INNE:
            if n.startswith("Bord"):
                golvdekal("under", x, z, 2.5, 2.3, 1, 0)
                if n == "Bord_Rit":
                    golvdekal("stank", x + .3, z + .1, 2.2, 2.2, 3, 0)
            elif n == "Staffli":
                golvdekal("stank", x, z, 1.5, 1.5, 3, yaw)
        for x, z in ((-6.6, 11.35), (-4.4, -.5)):
            golvdekal("under", x, z, 1.6, 1.6, 1)


# ---------------------------------------------------------------- fönster
def tygnat(F_, delu, delv, n, m, tyg, um, vm, u0=0.):
    """Tyget i delar som var och en får en hel mönsterruta: motiven klipps aldrig av. um, vm = hur stor del av rutan en del visar."""
    from vaxter import nat
    a, b, c, d = form.R["tyg_" + tyg]
    k = 3 / 4096                                                                # grannrutan blöder inte in i skarven
    a, b, c, d = a + k, b + k, c - k, d - k
    n, m = form.nn(n, 2), form.nn(m, 1)
    for i in range(delu):
        for j in range(delv):
            form.R["_g"] = [a + u0 * (c - a), d - vm * (d - b), a + (u0 + um) * (c - a), d]
            nat(lambda u, v: F_((i + u) / delu, (j + 1 - v) / delv), n, m, "tyg", "_g", glatt=True, vand=True, langd=lambda u, i=i: F_((i + u) / delu, .5))


def gardin(a, b, z0, z1, tyg):
    """Två längder och en kappa på stång, fria från fönsterbrädan."""
    zt = z1 + .11
    fas = form.MOD.rnd.random() * 6
    Y = .118
    ror([(a - .30, Y, zt), (b + .30, Y, zt)], .010, "stal", 10)
    for x in (a - .30, b + .30):
        klump(x, Y, zt, .017, .017, .017, "stal", 0, 1)
        ror([(x + (.05 if x < a else -.05), 0, zt), (x + (.05 if x < a else -.05), Y, zt)], .006, "stal", 8)
    for s in (-1, 1):
        x0 = a - .27 if s < 0 else b - .07
        w, dj = .34, .55 if tyg == "ravar" else 1                                  # grundare veck: djupa veck skymmer halva rävar från sidan
        def F_(u, v, x0=x0, s=s):
            bredd = 1 - .16 * sin(pi * min(1, v * 1.15)) + .05 * v
            return (x0 + w / 2 + (u - .5) * w * bredd + .008 * sin(v * 5 + fas), Y + .003 + dj * (.009 + .008 * v) * sin(u * 2 * pi * 2.4 + fas + s + .5 * sin(v * 3)) + .002 * sin(u * 17 + v * 6), zt + .012 - (zt - z0 + .13) * v + .006 * sin(u * 9 + fas) * v)
        tygnat(F_, 1, 3, 40, 2, tyg, .80, 1, .10)
    W = b - a + .56
    k = max(1, round(W / .46))
    tygnat(lambda u, v: (a - .28 + W * u, Y + .036 + (.012 + .010 * v) * sin(u * 2 * pi * W * 3 + fas), zt + .016 - .27 * v + .005 * sin(u * 2 * pi * W * 1.2) * v), k, 1, 22, 2, tyg, 1, .5)


def fonster():
    from ute import OST, VAST, VASTHOG
    TYG = {"E1": "blad", "E2": "rander", "E3": "ravar", "W1": "rander", "W2": "blad", "W3": "stjarnor", "hall": "prick"}
    for s, L in ((1, OST), (-1, VAST)):
        for i, (z0, z1) in enumerate(L):
            m = (z0 + z1) / 2
            n = next(k for k, r in RUM.items() if r[2] < m < r[3] and (r[1] > 7 if s > 0 else r[0] < -7))
            with mot(0, s * 7.1, -s, z0, z1):
                b = z1 - z0
                # egen bräda ovanpå spelets flagnade: i ett stycke, ut över kanten och in mot karmen
                platta([(-.045, .003), (.004, .003), (.004, -.145), (b - .004, -.145), (b - .004, .003), (b + .045, .003), (b + .045, .082), (-.045, .082)], 1.149, 1.1855, "malat_ljus", .005, adr=0)
                if form.LOD < 2:
                    if n in TYG:
                        gardin(0, b, 1.15, 2.57, TYG[n])


RUMSDEL = {"Rum": (rum,), "Fonster": (fonster,)}
