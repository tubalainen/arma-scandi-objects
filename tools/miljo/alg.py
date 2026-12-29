r"""Älgen i brons, liggande på en klippa. Egen skulptur, inget lån från någon annans staty.
    blender.exe -b --factory-startup --python tools\miljo\alg.py -- <ut.npz> [skiss <bildprefix> [grov]]
Kroppen ligger längs X med bogen mot +X; huvudet är vänt mot betraktaren (+Z). Klippans ovansida är y = 0 här."""
import math, os, sys
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from form import Falt, brus3, enhet
ARG = sys.argv[sys.argv.index("--") + 1:]
GROV = "grov" in ARG
A = np.array


def kropp(h):
    f = Falt((-1.45, -.12, -.85), (1.75, 2.15, 1.15), h)
    # bålen: tung framtill med pucklad manke, smalare länd
    f.boll((.36, .50, 0), (.46, .45, .30), .05)
    f.boll((-.10, .43, 0), (.60, .39, .325), .10)
    f.boll((-.72, .47, 0), (.42, .38, .29), .10)
    f.ror([(.52, .93, 0), (.22, .92, 0), (-.18, .74, 0), (-.75, .74, 0), (-1.04, .60, 0)], [.13, .135, .13, .12, .10], .12)
    f.boll((.62, .42, 0), (.24, .30, .22), .08)
    # bog, överarm, lår: tydliga former under pälsen
    for s in (1, -1):
        f.boll((.42, .60, .20 * s), (.17, .32, .13), .05, [enhet((.94, -.34, 0)), enhet((.34, .94, 0)), (0, 0, 1)])
        f.ror([(.52, .40, .24 * s), (.30, .22, .30 * s)], [.135, .115], .05)
        f.boll((-.70, .40, .24 * s), (.36, .31, .17), .05, [enhet((.93, -.36, 0)), enhet((.36, .93, 0)), (0, 0, 1)])
        f.ror([(-.62, .36, .30 * s), (-.33, .22, .37 * s)], [.17, .105], .05)
    f.ror([(-1.06, .56, 0), (-1.15, .47, .01), (-1.16, .39, .01)], [.055, .05, .02], .04)
    # vänster framben vikt under sig (mot betraktaren), höger sträckt framåt
    f.ror([(.30, .22, .30), (.60, .16, .37), (.83, .115, .40)], [.115, .080, .070], .035)
    f.boll((.85, .11, .405), (.085, .075, .068), .03)
    f.ror([(.84, .085, .42), (.58, .062, .485), (.40, .058, .50)], [.054, .042, .050], .02)
    f.ror([(.40, .058, .50), (.31, .050, .505)], [.043, .032], .015)
    klov(f, (.31, .050, .505), (-1, -.05, .05))
    f.ror([(.36, .24, -.28), (.72, .20, -.30), (1.00, .150, -.27)], [.115, .080, .070], .035)
    f.boll((1.02, .145, -.268), (.085, .072, .068), .03)
    f.ror([(1.02, .135, -.265), (1.30, .072, -.23), (1.42, .068, -.215)], [.054, .041, .049], .02)
    f.ror([(1.42, .068, -.215), (1.49, .055, -.205)], [.043, .032], .015)
    klov(f, (1.49, .055, -.205), (1, -.12, .12))
    # bakben: knät framåt, hasen bakåt, foten under buken
    for s, dz in ((1, 0), (-1, .02)):
        z = lambda v: (v + dz) * s
        f.ror([(-.33, .22, z(.37)), (-.62, .155, z(.44)), (-.93, .125, z(.46))], [.105, .078, .058], .035)
        f.boll((-.97, .115, z(.462)), (.085, .068, .052), .025)
        f.ror([(-.96, .085, z(.475)), (-.66, .060, z(.52)), (-.45, .056, z(.535))], [.052, .041, .049], .02)
        f.ror([(-.45, .056, z(.535)), (-.37, .050, z(.54))], [.042, .032], .015)
        klov(f, (-.37, .050, z(.54)), (1, -.05, .04 * s))
    # halsen: lyft och vriden mot betraktaren, med man
    f.ror([(.50, .72, .0), (.74, .92, .05), (.96, 1.12, .14)], [.27, .205, .160], .08, ((-.35, 0, 1), .80))
    f.ror([(.35, .98, 0), (.62, 1.08, .03), (.90, 1.24, .10)], [.10, .085, .07], .07)
    return f


def klov(f, p, d):
    """Kluven klöv: två smala, spetsiga halvor med platt sula och en springa som vidgas framåt, och två lättklövar bakom."""
    d = enhet((d[0], 0, d[2]))
    s = enhet(np.cross(d, (0, 1, 0)))
    n = A((0, 1., 0))
    sula = A((p[0], .003, p[2])) - d * .012
    hojd = lambda u, v: .5 * (.014 + .080 * np.clip(1 - u / .185, 0, 1) ** .75)
    for t in (1, -1):
        P = [(0, .006), (.060, .006), (.120, .009), (.165, .014), (.184, .021), (.180, .029), (.150, .044), (.100, .056), (.045, .060), (0, .052)]
        f.skiva([(u, v * t) for u, v in P], [d, s, n], sula, hojd, .003, hojd)
        b = A((p[0], .060, p[2])) - d * .105 + s * .048 * t                  # lättklöven: liten kägla snett bakåt och nedåt
        f.ror([b, b - d * .034 + s * .010 * t - n * .030], [.024, .011], .004)
    f.ror([A((p[0], .070, p[2])) + d * .012, A((p[0], .040, p[2])) + d * .075, A((p[0], .008, p[2])) + d * .19], [.003, .003, .005], .003, bort=True)     # springan


# huvudets egna axlar: fram (mulen), upp, sida
HB = A((.99, 1.215, .17))
FR = enhet((.50, -.40, .77))
SI = enhet(np.cross(FR, (0, 1, 0)))
UP = np.cross(SI, FR)
L = lambda a, u=0., s=0.: HB + FR * a + UP * u + SI * s                     # längs, upp, sida


def huvud(f):
    B = [FR, UP, SI]
    f.boll(L(.02, .01), (.185, .150, .125), .06, B)                          # skallen
    f.ror([L(.05, .02), L(.30, .035), L(.47, .020)], [.120, .092, .090], .05, (SI, .80))        # nosryggen, lätt böjd uppåt
    f.ror([L(.02, -.07), L(.26, -.065), L(.45, -.070)], [.105, .066, .055], .05, (SI, .85))     # käken
    f.boll(L(.555, -.004), (.135, .100, .084), .05, B)                         # stora mjuka överläppen
    f.boll(L(.625, -.070), (.068, .070, .071), .035, B)
    f.boll(L(.500, -.112), (.075, .030, .050), .02, B)                       # underläppen
    f.ror([L(.64, -.112, .05), L(.52, -.088, .075), L(.40, -.075, .078)], [.007, .008, .005], .010, bort=True)
    f.ror([L(.64, -.112, -.05), L(.52, -.088, -.075), L(.40, -.075, -.078)], [.007, .008, .005], .010, bort=True)
    for s in (1, -1):
        f.boll(L(.645, .014, .053 * s), (.030, .017, .020), .012, [enhet(FR - UP * .55), enhet(UP + FR * .55), SI], True)    # näsborrar
        f.boll(L(.612, .046, .048 * s), (.045, .014, .022), .018, B)
        f.boll(L(.115, .060, .103 * s), (.052, .024, .026), .022, B)         # ögonbrynsbåge
        f.boll(L(.130, .030, .108 * s), (.030, .022, .016), .012, B, True)
        f.boll(L(.130, .030, .094 * s), (.022, .021, .020), .003, B)         # öga
        f.boll(L(.130, .012, .101 * s), (.032, .008, .013), .008, B)
        f.boll(L(.06, -.05, .085 * s), (.10, .085, .035), .04, B)            # kind
        # öra: skålformat, bakåt och utåt
        r = enhet(SI * s * .85 - FR * .42 + UP * .34)
        n = enhet(FR * .75 + SI * s * .35 + UP * .1 - r * ((FR * .75 + SI * s * .35 + UP * .1) @ r))
        t = np.cross(r, n)
        c = L(-.105, .075, .115 * s)
        f.boll(c + r * .11, (.135, .058, .030), .015, [r, t, n])
        f.boll(c + r * .115 + n * .026, (.105, .036, .022), .010, [r, t, n], True)
        horn(f, s)
    f.ror([L(.20, -.10), L(.215, -.20), L(.235, -.30), L(.250, -.39), L(.262, -.45)], [.050, .046, .042, .034, .012], .035, (SI, .7))   # skägget under halsen


def horn(f, s):
    """Skovelhorn: stången rakt ut, sedan en kupad skovel med taggar utåt och framåt."""
    ut = enhet(SI * s + UP * .12 - FR * .10)
    rot = L(-.045, .115, .070 * s)
    f.ror([rot, rot + ut * .05], [.045, .040], .012)
    f.ror([rot + ut * .03, rot + ut * .15 - UP * .012, rot + ut * .27 + UP * .02], [.036, .031, .040], .02)
    # plattans axlar: u utåt, v uppåt-bakåt; normalen vänd inåt-framåt så att skoveln syns framifrån
    u = enhet(SI * s * .90 + UP * .42 - FR * .08)
    v = UP * .58 - FR * .82
    v = enhet(v - u * (v @ u))
    n = np.cross(u, v)
    n = n * (1 if n @ UP > 0 else -1)
    c = rot + ut * .22 + UP * .01
    P = [(-.03, -.035), (.08, -.062), (.155, -.10), (.185, -.19), (.200, -.275), (.228, -.280), (.245, -.17), (.285, -.10), (.375, -.17), (.440, -.235), (.462, -.218), (.425, -.10), (.440, -.03), (.560, -.050), (.655, -.055), (.660, -.026), (.500, .050),
         (.500, .110), (.620, .130), (.690, .150), (.685, .178), (.500, .195), (.488, .260), (.590, .335), (.640, .385), (.620, .405), (.450, .335), (.415, .385), (.470, .490), (.485, .555), (.460, .560), (.355, .430), (.305, .450), (.310, .560), (.300, .625), (.274, .624),
         (.225, .450), (.175, .400), (.120, .300), (.070, .185), (.030, .080)]
    f.skiva(P, [u, v, n], c, lambda a, b: .018 + .012 * np.exp(-((a - .05) ** 2 + b * b) / .03) + .003 * np.sin(30 * np.arctan2(b, a + .1)), .014,
            lambda a, b: .50 * np.clip(a - .06, 0, 1) ** 2 + .35 * (b - .12) ** 2 - .05 * np.clip(-b, 0, 1))


def pals(f):
    """Skulptörens penseldrag: raggen följer kroppen bakåt och nedåt, grövst på hals och manke."""
    i = np.argwhere(abs(f.d) < .03)
    X = f.lo + f.h * i.astype(np.float32)
    x, y, z = X.T
    fr = np.clip((X - HB) @ FR.astype(np.float32), 0, .6)
    hu = np.linalg.norm(X - HB.astype(np.float32) - fr[:, None] * FR.astype(np.float32), axis=1)      # avstånd till huvudet: det är slätt
    for s in (1, -1):                                                       # öron och horn också
        e = L(-.045, .115, .070 * s) - (enhet(SI * s) * .02)
        w = (X - e.astype(np.float32)) @ enhet(SI * s * .8 + UP * .6).astype(np.float32)
        hu = np.where((w > 0) & (y > 1.2), 0, hu)
    hals = np.clip((x - .20) / .35, 0, 1) * np.clip((y - .45) / .3, 0, 1)
    lang = np.clip((hu - .15) / .13, 0, 1) * np.clip((1.40 - y) / .08, 0, 1) * np.clip((y - .13) / .12, 0, 1)
    v1, v2 = enhet((-.88, -.47, 0)), enhet((-.45, -.88, 0))
    g = np.where((x < .15)[:, None], v1, v2 * hals[:, None] + v1 * (1 - hals[:, None])).astype(np.float32)
    boj = .05 * brus3(X, 1.3, 5, 1)[:, None]
    Q = X - g * (X * g).sum(1)[:, None] * .84 + boj
    n = brus3(Q, 13, 3, 2)
    n = np.abs(n) ** .8 * np.sign(n)
    f.d[tuple(i.T)] -= (n * (.0030 + .0050 * hals) * lang).astype(np.float32)


def klippa(h):
    """Låg häll med brottytor. Ovansidan nästan plan i y = 0, sidorna ned till marken 0,75 m under och grunden 1 m till."""
    MARK = .75
    f = Falt((-1.75, -MARK - 1.05, -1.2), (2.05, .12, 1.25), h)
    G = np.stack(np.meshgrid(*[f.lo[i] + h * np.arange(f.n[i], dtype=np.float32) for i in range(3)], indexing="ij"), -1)
    rg = np.random.default_rng(21)
    d = np.full(f.n, -9., np.float32)
    for i in range(15):                                                     # sidorna: plana brott med olika lutning
        a = 2 * math.pi * (i + rg.uniform(-.3, .3)) / 15
        n = enhet((math.cos(a), rg.uniform(.05, .42), math.sin(a)))
        r = 1 / (abs(math.cos(a) / 1.62) ** 2.6 + abs(math.sin(a) / .98) ** 2.6) ** (1 / 2.6) * rg.uniform(.97, 1.04)
        q = np.where(G[..., 1] < -MARK, -MARK, G[..., 1])
        dd = (G[..., 0] - .10) * n[0] + (q + .25) * n[1] + G[..., 2] * n[2] - r * math.hypot(n[0], n[2])
        d = np.maximum(d, dd)
    for i in range(9):                                                      # avslag i överkanten
        a = 2 * math.pi * (i + rg.uniform(-.3, .3)) / 9 + .3
        n = enhet((math.cos(a) * .7, rg.uniform(.7, 1.3), math.sin(a) * .7))
        r = 1 / (abs(math.cos(a) / 1.62) ** 2.6 + abs(math.sin(a) / .98) ** 2.6) ** (1 / 2.6)
        d = np.maximum(d, (G[..., 0] - .10) * n[0] + G[..., 1] * n[1] + G[..., 2] * n[2] - r * math.hypot(n[0], n[2]) * rg.uniform(.93, .98))
    d = np.maximum(d, G[..., 1] - .035)
    d = np.maximum(d, -MARK - 1.0 - G[..., 1])
    nara = abs(d) < .15
    X = G[nara]
    # sprickor och trappsteg: lager i stenen, plus fin yta
    djup = np.clip((-.10 - X[:, 1]) / .12, 0, 1)
    v = np.arctan2(X[:, 2], X[:, 0])
    for fas, sk, amp in ((0, 2.6, .075), (3, 3.4, .045)):                   # block som släppt olika djupt, med ojämna gränser
        l = X[:, 1] * sk + X[:, 0] * (.5 - .3 * fas) + X[:, 2] * .25 + .55 * brus3(X, .45, 2 + fas, 2) + fas
        s = np.floor(v * 1.6 + .5 * brus3(X, .4, 11 + fas, 2))
        i = np.floor(l)
        sl = lambda a, b: np.mod(np.sin(a * 12.9898 + b * 78.233 + fas) * 43758.5453, 1)
        g = np.clip((l - i) / .10, 0, 1)
        d[nara] += (amp * (sl(i, s) * g + sl(i - 1, s) * (1 - g)) * djup).astype(np.float32)
    d[nara] += .026 * brus3(X, .9, 7, 4) * np.clip(.35 + (-X[:, 1]) * 4, .35, 1) + .006 * brus3(X, 7, 9, 2)
    f.d = np.clip(d, -.2, .2)
    f.slata(1)
    return f.nat()


def klovprov(h):
    f = Falt((-.30, -.05, -.2), (.35, .3, .2), h)
    f.ror([(-.30, .062, 0), (-.08, .056, 0)], [.040, .049], .02)
    f.ror([(-.08, .056, 0), (0, .050, 0)], [.042, .032], .015)
    klov(f, (0, .050, 0), (1, 0, 0))
    f.slata(1)
    return f.nat()


def alg(h):
    f = kropp(h)
    huvud(f)
    f.slata(1)
    pals(f)
    P, F = f.nat()
    return P, F


if __name__ == "__main__":
    import bpy
    import bild
    P, F = alg(.018 if GROV else .0062)
    P = P.astype(np.float32)
    print("ÄLG", len(P), len(F), P.min(0).round(2), P.max(0).round(2))
    KV, KF = klippa(.03 if GROV else .016)
    qu = lambda F: np.array([t if len(t) == 4 else (*t, t[-1]) for t in F], np.int32)
    np.savez(ARG[0], v=P, f=qu(F), kv=KV, kf=qu(KF))
    if "skiss" in ARG:
        pre = ARG[ARG.index("skiss") + 1]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bild.scen((900, 700), 40, .8)
        B = lambda p: (p[0], -p[2], p[1])
        k = bpy.data.meshes.new("k")
        k.from_pydata([B(p) for p in KV], [], KF)
        k.materials.append(bild.material("s", (.17, .165, .155), 0, .85))
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("k", k))
        me = bpy.data.meshes.new("a")
        me.from_pydata([B(p) for p in P], [], F)
        me.shade_smooth()
        me.materials.append(bild.material("b", (.16, .10, .06), .6, .45))
        o = bpy.data.objects.new("a", me)
        bpy.context.scene.collection.objects.link(o)
        bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -.75))
        bpy.context.object.data.materials.append(bild.material("g", (.25, .25, .25)))
        for n, a, m, l in (("fram", (.3, -6.4, .9), (.15, 0, .55), 50), ("snett", (4.0, -4.4, 1.0), (.2, 0, .55), 50), ("bak", (-3.2, 5.0, 1.2), (.1, 0, .5), 50), ("huvud", (2.6, -2.2, 1.55), (1.15, -.35, 1.15), 70), ("klov", (.75, -1.9, .75), (.0, -.52, .04), 55), ("klov2", (2.6, -.6, .7), (1.52, .2, .05), 70)):
            bild.ta(f"{pre}{n}.png", a, m, l)
