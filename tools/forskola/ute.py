r"""Förskolans utsida och gård: panel på baracken (husets koordinater), entrétak, bakre altan, staket, grind, gårdssaker."""
from form import *  # noqa: F401,F403
import form
import bmesh
from inne import K_, B_, FYRA, skruvar, MOD_rnd
RO, LJ, GU, TR = "malat_falu", "malat_ljus", "malat_gul", "tra"
# mätt i spelets modell: fönsterhål (z0, z1) på långsidorna, y 1.15-2.57; höga fönster y 1.86-2.57
OST = [(-14.83, -13.52), (-11.33, -10.02), (-7.53, -6.22), (-4.03, -2.72), (-.23, 1.08), (3.27, 4.58), (7.34, 8.64), (10.83, 12.14)]
VAST = [(-14.81, -13.51), (-11.31, -10.01), (-7.51, -6.21), (-4.01, -2.71), (-.21, 1.09), (3.29, 4.59)]
VASTHOG = [(7.11, 8.62), (10.78, 12.29)]
ZF, ZB, XV, BOT = 13.787, -16.213, 7.5, .30
BR, LK, TJ = .200, .045, .034                                                      # brädans mått, läktens bredd, brädans framkant (läkten 22 mm till)


def vagg(s0, s1, topp, hal, dorr=None, bot=BOT, foder=True, gul=()):
    """Lockpanel i planet y = 0, utåt +y. topp = höjd eller funktion av s. hal = [(a, b, z0, z1)]."""
    top = topp if callable(topp) else (lambda s: topp)
    alla = list(hal) + ([dorr] if dorr else [])
    n = max(1, round((s1 - s0) / BR))
    G_ = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    S = sorted({round(v, 4) for v in G_ + [v for h in alla for v in h[:2]] + [p for p in (0.,) if callable(topp) and s0 < 0 < s1]})
    S = [a for i, a in enumerate(S) if i == 0 or a - S[i - 1] > .003]
    if form.LOD == 2:                                                               # långt bort: bara de stora fälten
        S = sorted({s0, s1, *(v for h in alla for v in h[:2]), *((0.,) if callable(topp) else ())})

    def fria(a, b):
        t = [(bot, None)]
        m = (a + b) / 2
        for h in sorted((h for h in alla if h[0] < m < h[1]), key=lambda h: h[2]):
            t[-1] = (t[-1][0], h[2])
            t.append((h[3], None))
        if callable(topp) and t[-1][0] < 1.9:                                         # gaveln: delad på 2 m så att texturens höjd räcker
            t[-1:] = [(t[-1][0], 2.), (2., None)]
        return [(p, q) for p, q in t if q is None or q > p + .01]
    for a, b in zip(S, S[1:]):
        for p, q in fria(a, b):
            za, zb = (top(a), top(b)) if q is None else (q, q)
            o = form.MOD.rnd.random(), form.MOD.rnd.random()
            X = T[-1]
            P = [Vector((a, TJ, p)), Vector((b, TJ, p)), Vector((b, TJ, zb)), Vector((a, TJ, za))]
            N = E(X.to_3x3() @ Vector((0, 1, 0)))
            form.MOD.f.append(([E(X @ v) for v in P], [(v.x / 1.2 + o[0], hojd(v.z)) for v in P] if form.LOD == 0 else [((v.x - s0) / (s1 - s0) * n / 6, hojd(v.z)) for v in P], N, "panel" if form.LOD == 0 else "panelfar", (form.LOD,), None))
            if p == bot or form.LOD == 0:                                           # underkant och överkant
                P = [Vector((a, 0, p)), Vector((b, 0, p)), Vector((b, TJ, p)), Vector((a, TJ, p))]
                form.MOD.f.append(([E(X @ v) for v in P], [(v.x / 1.2, v.y / .6) for v in P], E(X.to_3x3() @ Vector((0, 0, -1))), RO, (form.LOD,), None))
    if form.LOD == 0:                                                               # längre bort är läkterna målade i panelen
        for g in G_[1:-1]:
            for p, q in fria(g - .001, g + .001):
                if any(h[0] - .15 < g < h[1] + .15 and not (h[0] < g < h[1]) for h in alla):   # fodret ligger här: läkten delas runt fodret
                    h = next(h for h in alla if h[0] - .15 < g < h[1] + .15)
                    for u, v in ((bot, h[2] - .10), (h[3] + .10, top(g))):
                        if v > u + .02:
                            lakt(g, u, v)
                    continue
                lakt(g, p, top(g) if q is None else q)
    for h in alla:
        a, b, z0, z1 = h
        d = h is dorr
        yt = TJ + .034
        w = .12
        lada(a - w, a, TJ - .003, yt, z0 if d else z0 - .02, z1, LJ, .003, adr=2), lada(b, b + w, TJ - .003, yt, z0 if d else z0 - .02, z1, LJ, .003, adr=2)
        lada(a - w - .02, b + w + .02, TJ - .003, yt + .006, z1, z1 + w, LJ, .003, adr=0)
        lada(a - w - .035, b + w + .035, TJ - .003, yt + .040, z1 + w, z1 + w + .018, LJ, .002, adr=0)
        if not d:
            lada(a - w, b + w, TJ - .003, yt, z0 - w, z0 - .02, LJ, .003, adr=0)
            with at(0, 0, z0 - .012, rx=-7):                                        # fönsterbleck
                lada(a - .05, b + .05, -.17, yt + .03, 0, .006, "plat", .001)
            for x0, x1 in ((a, a + .014), (b - .014, b)):
                lada(x0, x1, -.185, .002, z0 + .02, z1, LJ, 0, adr=2)
            lada(a, b, -.185, .002, z1 - .014, z1, LJ, 0, adr=0)
        if h in gul:
            lada(a - w, b + w, TJ - .003, yt - .001, bot + .02, z0 - w - .004, GU, .003, adr=2)


def hojd(z):
    """Panelens v: jord nertill, blekt på mitten. Över 2 m pressas gavelspetsen ihop."""
    return (min(z, 2 + max(0, z - 2) * .52) + .1) / 3.2


def lakt(g, p, q):
    o = form.MOD.rnd.random()
    lada(g - LK / 2, g + LK / 2, TJ - .004, TJ + .022, p, q, "panel", .003, adr=2, uv=lambda v: (v[0] / 1.2 + v[1] / 1.2 + o, hojd(v[2])))


hojd_ = hojd
GU_ = .026                                                                          # gavelpanelen utanför barackens egna läkter på gavelspetsen


def fasad():
    H, LH = 2.57, 1.15
    kon = lambda s: 3.965 - .119 * abs(s)
    D = (-1.36, 1.35, .125, 2.585)
    F1 = [(-z1, -z0, LH, H) for z0, z1 in OST]
    F2 = [(z0, z1, LH, H) for z0, z1 in VAST] + [(z0, z1, 1.86, H) for z0, z1 in VASTHOG]
    with at(XV, 0, 0, rz=-90):
        vagg(-ZF, -ZB, 2.985, F1, gul=F1[2:8:2] + F1[3:8:2])
    with at(-XV, 0, 0, rz=90):
        vagg(ZB, ZF, 2.985, F2, gul=F2[:6])
    with at(0, ZF + GU_, 0):
        vagg(-XV, XV, kon, [(-6.60, -5.09, 1.86, H), (-3.74, -2.23, 1.86, H)], D)
    with at(0, ZB - GU_, 0, rz=180):
        vagg(-XV, XV, kon, [], (-1.35, 1.36, .125, 2.585))
    for sx in (-1, 1):                                                              # knutbrädor
        for y, sy in ((ZF, 1), (ZB, -1)):
            x, t, tg = sx * XV, .066, .066 + GU_
            a = sorted((x - sx * .13, x + sx * t))
            b = sorted((y, y + sy * tg))
            lada(a[0], a[1], b[0], b[1], BOT - .02, 3.05, LJ, .004, adr=2)
            a, b = sorted((x, x + sx * t)), sorted((y - sy * .13, y - sy * .001))
            lada(a[0], a[1], b[0], b[1], BOT - .02, 2.985, LJ, .004, adr=2)
    skorstenar()
    # kollision: tunn skiva runt om utom hålen
    if form.LOD == 0:
        for sx, L_ in ((1, OST), (-1, VAST)):
            x0, x1 = sorted((sx * XV, sx * (XV + TJ + .01)))
            c = [ZB] + [v for h in L_ + (VASTHOG if sx < 0 else []) for v in h] + [ZF]
            for i in range(0, len(c), 2):
                kol(x0, x1, c[i], c[i + 1], BOT, 2.985)
            for z0, z1 in L_:
                kol(x0, x1, z0, z1, BOT, LH), kol(x0, x1, z0, z1, H, 2.985)
            for z0, z1 in VASTHOG if sx < 0 else ():
                kol(x0, x1, z0, z1, BOT, 1.86), kol(x0, x1, z0, z1, H, 2.985)
        for y0, y1, hh in ((ZF, ZF + TJ + GU_ + .01, [(-6.60, -5.09), (-3.74, -2.23)]), (ZB - TJ - GU_ - .01, ZB, [])):
            c = [-XV] + [v for h in hh for v in h] + [-1.36, 1.35, XV]
            for i in range(0, len(c), 2):
                kol(c[i], c[i + 1], y0, y1, BOT, 2.98)
            for a, b in hh:
                kol(a, b, y0, y1, BOT, 1.86), kol(a, b, y0, y1, H, 2.98)
            kol(-1.36, 1.35, y0, y1, 2.585, 2.98)


SKORSTEN = ((-2.09, -15.61, 5.20), (-2.09, -8.48, 5.60), (-2.09, -1.17, 5.53), (2.09, -9.08, 5.20), (2.09, -1.77, 5.80), (2.09, 5.32, 5.34), (4.38, 6.12, 4.92))      # mätta: x, z, överkant


def skorstenar():
    """Barackens murade skorstenar kläs in i mörk plåt, som ventilationshuvar i takets färg."""
    for i, (x, z, h) in enumerate(SKORSTEN):
        lada(x - .245, x + .245, z - .245, z + .245, 3.45, h + .02, "plat", .006, adr=2)
        for s in (-1, 1):                                                             # ståndfalsar
            if form.LOD == 0:
                lada(x + s * .08 - .006, x + s * .08 + .006, z - .262, z + .262, 3.45, h - .02, "plat", .001, adr=2), lada(x - .262, x + .262, z + s * .08 - .006, z + s * .08 + .006, 3.45, h - .03, "plat", .001, adr=2)
        lada(x - .30, x + .30, z - .30, z + .30, h + .02, h + .055, "plat", .008)
        kol(x - .25, x + .25, z - .25, z + .25, 3.5, h, "metal")


def platta_ramp(w, d, h, ramp, djup=1.6):
    """Betongplatta mot huset med ramp framför: barnvagnen ska kunna rullas in."""
    kon = [(0, -djup), (d + ramp, -djup), (d + ramp, .004), (d, h), (0, h)]
    profil(kon, -w / 2, w / 2, "betong", .022, adr=0)
    if form.LOD == 0:
        kol(-w / 2, w / 2, 0, d, -djup, h, "concrete")
        q = [E(T[-1] @ Vector(p)) for x in (-w / 2, w / 2) for p in ((x, d, -djup), (x, d + ramp, -djup), (x, d + ramp, .004), (x, d, h))]
        form.MOD.col.append(([[q[i] for i in f] for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))], [sum(p[i] for p in q) / 8 for i in range(3)], GM["concrete"]))


def racke(P, x, mat="stal", steg=1.3, mitt=.45):
    """Rörräcke i husets längdled. P = [(y, golv, handledare)], stolpar var steg meter, mittföljare där det är högt nog."""
    lang = lambda y, k: next(a[k] + (b[k] - a[k]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(P, P[1:]) if a[0] - 1e-6 <= y <= b[0] + 1e-6)
    ror([(x, y, h) for y, _, h in P], .021, mat, 10, .06)
    y0, y1 = P[0][0], P[-1][0]
    k = max(1, round((y1 - y0) / steg))
    for i in range(k + 1):
        y = y0 + (y1 - y0) * i / k
        if lang(y, 2) - lang(y, 1) > .12:
            cyl(x, y, lang(y, 1) - .03, lang(y, 2), .019, mat, 10, 0)
    M = [(y0 + (y1 - y0) * i / (k * 4)) for i in range(k * 4 + 1)]
    M = [(x, y, (lang(y, 1) + lang(y, 2)) / 2) for y in M if lang(y, 2) - lang(y, 1) > .6]
    if len(M) > 1:
        ror([M[0], M[-1]] if len(P) == 2 else M, .014, mat, 8)


def trappracke(w, n):
    """Räcket ligger minst 30 cm under rampens nederkant där trappan är grund, så att det inte syns på plan mark. Längre ner är det 90 cm över stegen."""
    L, G, y1 = .25 * n, -.30, (.90 + .30 - .05) / .72                                 # i husen för backe sticker det upp ur trappan efter ett par steg
    for s in (-1, 1):
        racke([(.02, -.05, G), (y1, -.05 - .72 * y1, G), (L, -.05 - .72 * L, -.05 - .72 * L + .9)], s * (w / 2 - .07))


def trappa(w, n=46):
    """Trappa under marken utanför rampen: på plan mark syns den inte, i en nedförsbacke på högst 15 grader når den ner till marken. Origo = första steget."""
    H, D = .18, .25                                                                   # 36 grader: marken faller 15, så trappan möter den efter ungefär 11 meter
    for i in range(n):
        z = -.05 - H * i
        lada(-w / 2, w / 2, D * i + .001 * i, D * i + D + .04, z - .5, z, "betong", .008, adr=0)
    trappracke(w, n)
    if form.LOD == 0:
        q = [E(T[-1] @ Vector((x, p, z))) for x in (-w / 2, w / 2) for p, z in ((0, -.53), (D * n, -.53 - H * n), (D * n, -.03 - H * n), (0, -.03))]
        form.MOD.col.append(([[q[i] for i in f] for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))], [sum(p[i] for p in q) / 8 for i in range(3)], GM["concrete"]))


def entre():
    """Entrétak 5,2 x 2,5 m med skylten i framkant, platta och ramp. Origo = marken vid husets vägg."""
    W, D = 5.2, 2.5
    platta_ramp(3.4, 2.7, .115, 1.5, 8.6)                                             # ner till trappans botten: i en brant backe syns sidan
    for s in (-1, 1):
        racke([(1.0, .115, 1.015), (2.7, .115, 1.015), (4.14, .008, .908)], s * 1.62)
        kol(s * 1.62 - .03, s * 1.62 + .03, 1.0, 4.14, 0, .98, "metal")
    for x, y in ((s * (W / 2 - .16), y) for s in (-1, 1) for y in (.22, D - .2)):
        lada(x - .15, x + .15, y - .15, y + .15, -8.6, -.02, "betong", .012, adr=0, k="concrete")      # plintar under stolparna
    for x, y, f in ((-W / 2 + .16, D - .2, "malat_bla"), (W / 2 - .16, D - .2, GU), (-W / 2 + .16, .22, GU), (W / 2 - .16, .22, "malat_bla")):
        lada(x - .07, x + .07, y - .07, y + .07, -1.4, 2.62, f, .012, adr=2, k="wood")
        lada(x - .085, x + .085, y - .085, y + .085, .0, .14, "stal", .004)
        for s in (-1, 1):
            if abs(x + s * .5) < W / 2:
                beam((x, y, 2.18), (x + s * .42, y, 2.60), .055, .07, f)
    for y in (.22, D - .2):
        lada(-W / 2 - .02, W / 2 + .02, y - .045, y + .045, 2.62, 2.79, LJ, .006, adr=0, k="wood")
    for i in range(9):
        x = -W / 2 + .08 + i * (W - .16) / 8
        beam((x, .02, 2.90), (x, D + .02, 2.83), .045, .12, LJ)
    with at(0, .0, 2.963, rx=-1.6):
        lada(-W / 2 - .06, W / 2 + .06, .0, D + .10, -.006, .016, TR, .002, adr=0)
        lada(-W / 2 - .08, W / 2 + .08, .0, D + .12, .017, .032, "plat", .002)
        for i in range(12):
            x = -W / 2 + .1 + i * (W - .2) / 11
            lada(x - .012, x + .012, .0, D + .118, .030, .056, "plat", .002)
    for s in (-1, 1):
        lada(s * (W / 2 + .10) - .012, s * (W / 2 + .10) + .012, .0, D + .14, 2.76, 2.99, LJ, .004, adr=1)
    lada(-W / 2 - .115, W / 2 + .115, D + .14, D + .165, 2.74, 2.97, LJ, .004, adr=0)
    kol(-W / 2 - .1, W / 2 + .1, 0, D + .16, 2.80, 2.99)
    lada(-1.62, 1.62, D + .166, D + .192, 2.63, 3.29, LJ, .006, adr=0, k="wood")
    for s in (-1, 1):
        lada(s * 1.2 - .03, s * 1.2 + .03, D + .08, D + .166, 2.75, 3.24, "stal", .004)
    bild("skylt", 0, D + .1945, 2.96, 3.10, .62)
    if form.LOD == 0:                                                                 # lera och hjulspår framför dörren
        for i, (x, y, w, d) in enumerate(((-.2, 1.75, 2.6, 1.8), (.5, .75, 2.2, 1.4))):
            z = .1158 + i * .0004
            slitruta("lera", [(x - w / 2, y - d / 2, z), (x + w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z), (x - w / 2, y + d / 2, z)], (0, 0, 1))
    lada(-1.15, 1.15, .34, 1.24, .1155, .128, "gummi", .004)                          # skrapgaller
    for i in range(11):
        lada(-1.10, 1.10, .39 + i * .08, .405 + i * .08, .127, .136, "stal", .001)


def beam(a, b, w, h, mat):
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    rz, ry = math.degrees(math.atan2(d.y, d.x)), -math.degrees(math.asin(d.z / L))
    with at(*a, rz=rz, ry=ry):
        lada(0, L, -w / 2, w / 2, -h / 2, h / 2, mat, .004, adr=0)


def altan():
    """Trätrall vid dörren mot gården, med ramp och ett litet skärmtak. Origo = marken vid husets vägg."""
    W, D = 4.4, 1.9
    for x in (-W / 2, -.75, .75, W / 2 - .045):
        lada(x, x + .045, .04, D, -.9, .083, TR, .003, adr=1)
    lada(-W / 2 - .001, W / 2, D, D + .028, -.9, .085, TR, .003, adr=0)
    for i in range(16):
        y = .035 + i * (D - .0) / 16
        lada(-W / 2 - .03, W / 2 + .03, y, y + .112, .085, .113, TR, .004, adr=0)
    lada(-W / 2 + .06, W / 2 - .06, .0, D - .05, -8.6, -.03, "betong", .012, adr=0, k="concrete")      # grund som bara syns i brant backe
    lada(-.80, .80, D - .049, D + 1.24, -8.6, -.03, "betong", .012, adr=0, k="concrete")
    kol(-W / 2, W / 2, 0, D + .03, -.9, .113)
    for s in (-1, 1):                                                                # träräcke runt trallen, öppet mot rampen
        for x, y in ((W / 2 - .05, .10), (W / 2 - .05, D / 2), (W / 2 - .05, D - .03), (.93, D - .03)):
            lada(s * x - .035, s * x + .035, y - .035, y + .035, .08, .98, TR, .004, adr=2)
        for z in (.42, .70):
            lada(s * (W / 2 - .05) - .012, s * (W / 2 - .05) + .012, .07, D - .066, z, z + .09, TR, .003, adr=1)
            lada(min(s * .966, s * (W / 2 - .086)), max(s * .966, s * (W / 2 - .086)), D - .042, D - .018, z, z + .09, TR, .003, adr=0)
        lada(s * (W / 2 - .05) - .05, s * (W / 2 - .05) + .05, .06, D - .081, .982, 1.01, TR, .004, adr=1)
        lada(min(s * .88, s * W / 2), max(s * .88, s * W / 2), D - .08, D + .02, .982, 1.01, TR, .004, adr=0)
        kol(s * (W / 2 - .05) - .04, s * (W / 2 - .05) + .04, .06, D, .1, 1.01), kol(min(s * .9, s * W / 2), max(s * .9, s * W / 2), D - .07, D + .01, .1, 1.01)
    for i in range(10):
        with at(0, D + .035, .113, rx=-math.degrees(math.atan(.105 / 1.25))):
            lada(-.85, .85, i * .124, i * .124 + .118, -.028, 0, TR, .004, adr=0)
    if form.LOD == 0:
        q = [E(T[-1] @ Vector(p)) for x in (-.85, .85) for p in ((x, D, -.5), (x, D + 1.3, -.5), (x, D + 1.3, .004), (x, D, .113))]
        form.MOD.col.append(([[q[i] for i in f] for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))], [sum(p[i] for p in q) / 8 for i in range(3)], GM["wood"]))
    with at(0, .0, 2.88, rx=-5):                                                     # skärmtak på konsoler
        lada(-1.75, 1.75, .04, 1.15, 0, .022, TR, .002, adr=0), lada(-1.78, 1.78, .04, 1.18, .023, .036, "plat", .002)
        lada(-1.78, 1.78, 1.151, 1.176, -.10, .022, LJ, .004, adr=0)
    for x in (-1.6, 1.6):
        lada(x - .035, x + .035, .058, .11, 2.05, 2.86, LJ, .004, adr=2)
        beam((x, .10, 2.12), (x, .95, 2.78), .054, .07, LJ), beam((x, .06, 2.845), (x, 1.12, 2.75), .06, .07, LJ)
    kol(-1.78, 1.78, .04, 1.17, 2.78, 2.92)


# ---------------------------------------------------------------- staket
def spjala(x, z0, z1, mat, y=.034, w=.072, penna=None):
    if penna:                                                                        # färgpenna: kropp, trä, stift
        with at(x, y + .010, 0):
            P = rund(.040, n=8) if form.LOD else rund(.040, n=6)
            platta(P, z0, z1 - .02, penna, .003, adr=2)
            if form.LOD == 0:
                svarv([(.0412, z0 + .02), (.0412, z1 - .03)], "slit:flagor", 6, 20, tat=False)
            svarv([(.0385, z1 - .02), (.012, z1 + .075)], K_ + "hud", 12, 60, tat=False), svarv([(.012, z1 + .075), (.0, z1 + .105)], penna if penna.startswith(K_) else {"malat_bla": K_ + "bla", GU: K_ + "gul", RO: K_ + "rod", "malat_gron": K_ + "gron"}[penna], 10, 60, tat=False)
        return
    h = z1 - w * .35
    P = [(-w / 2, z0), (w / 2, z0), (w / 2, h), (w * .30, z1 - .006), (0, z1 + .002), (-w * .30, z1 - .006), (-w / 2, h)]
    with at(x, 0, 0, rz=90):
        profil([(-a, b) for a, b in P], y, y + .021, mat, .002, adr=2)
    if form.LOD == 0 and z0 < .1:
        u = form.MOD.rnd.random() * .97
        slitruta("jord", [(x - w / 2, y + .0217, z0), (x + w / 2, y + .0217, z0), (x + w / 2, y + .0217, z0 + .42), (x - w / 2, y + .0217, z0 + .42)], (0, 1, 0), u, u + w / 4, .06, .9)


def stolpe(x, h=1.22, y=0, b=.045):
    lada(x - b, x + b, y - b, y + b, -.60, h, TR, .006, adr=2)
    with at(x, y, h):
        svarv([(.075, 0), (.075, .012), (.0, .042)], TR, 4, 30) if False else None
        lada(-b - .010, b + .010, -b - .010, b + .010, .001, .020, "plat", .004)
    kol(x - .045, x + .045, y - .045, y + .045, -.6, h)


def staket(L, pennor=(), fi=0):
    """Rakt stycke med en stolpe i vänstra änden (-x), framsidan med spjälorna mot +y. Stolpe finns för sig till slutet."""
    stolpe(-L / 2)
    n = round(L / .1111)
    for z in (.28, .92):
        lada(-L / 2 + .044, L / 2 - .044, -.018, .033, z - .042, z + .042, TR, .005, adr=0)
    for i in range(n):
        x = -L / 2 + (i + .5) * L / n
        pen = pennor[i] if isinstance(pennor, dict) and i in pennor else None
        spjala(x, .045, 1.10 + (.05 if pen else 0), TR, penna=pen)
    kol(-L / 2, L / 2, -.018, .058, .0, 1.12)


def grindstolpar():
    """Öppning 1,20 m mellan stolparna; gångjärnen till vänster (-x), haken till höger."""
    for x in (-.655, .655):
        stolpe(x, 1.52, b=.062)
    lada(.560, .611, -.005, .012, .10, 1.18, TR, .003, adr=2) if False else None
    for z in (.30, .95):                                                             # gångjärnens fästen
        lada(-.612, -.600, -.03, .03, z - .05, z + .05, "stal", .002)
    lada(.590, .612, -.025, .025, 1.355, 1.41, "stal", .003)                          # låskista: haken högt upp
    lada(-.60, .60, -.05, .05, -.35, .004, "betong", .004)


def grindblad():
    """Grindblad 1,17 m, gångjärn i origo, åt +x. Tjockleken ligger åt +y. Barnsäker hake 1,38 m upp."""
    x0, x1 = .018, 1.175
    for z in (.28, .95):
        lada(x0, x1, .004, .040, z - .045, z + .045, TR, .005, adr=0)
    beam((x0 + .05, .022, .325), (x1 - .05, .022, .905), .028, .075, TR)
    n = 10
    F_ = {2: "malat_bla", 7: GU}
    for i in range(n):
        x = x0 + (i + .5) * (x1 - x0) / n
        spjala(x, .06, 1.10 + (.05 if i in F_ else 0), TR, y=.041, w=.076, penna=F_.get(i))
    for z in (.30, .95):
        cyl(0.004, .0, z - .05, z + .05, .011, "stal", 12)
        lada(.004, .40, -.002, .0035, z - .020, z + .020, "stal", .001)
    lada(x1 - .055, x1 - .012, .004, .040, .235, 1.44, TR, .005, adr=2)               # hög stolpe för haken
    lada(x1 - .070, x1 + .012, -.012, .0035, 1.365, 1.40, "stal", .003)
    ror([(x1 - .035, -.012, 1.385), (x1 - .035, -.045, 1.385), (x1 - .035, -.050, 1.47)], .007, "stal", 10, .015), klump(x1 - .035, -.050, 1.475, .017, .017, .017, K_ + "rod", 0, 1)
    ror([(x1 - .10, .0, .80), (x1 - .10, -.04, .80), (x1 - .10, -.04, 1.0), (x1 - .10, .0, 1.0)], .008, "stal", 10, .02)
    for s in (0, 1):                                                                  # skylten på båda sidor
        with at(.56, .064 if s == 0 else .003, .70, rz=0 if s == 0 else 180):
            lada(-.232, .232, .021 if s == 0 else .0, .026 if s == 0 else .005, -.132, .132, K_ + "morkgra", .001)
            bild("grind", 0, .0285 if s == 0 else .0072, 0, .45, .25)
    kol(x0, x1, .0, .062, .06, 1.12), kol(x1 - .06, x1, 0, .04, 1.12, 1.44)


# ---------------------------------------------------------------- gårdens saker
def barnvagn(f, niva=1):
    with slitet("plast", niva, zoner=((0, -.64, 1.0, .24, 1),)):
        barnvagn_(f)


def barnvagn_(f):
    mat = "tyg:" + f
    for s in (-1, 1):
        for y, r in ((-.30, .145), (.33, .115)):
            hjul(s * .245, y, r, r, .046, K_ + "svart", K_ + "ljusgra", "x", .74)
        ror([(s * .205, -.30, .145), (s * .20, .10, .50), (s * .20, .28, .62)], .011, K_ + "svart", 10, .05)
        ror([(s * .205, .33, .115), (s * .20, -.10, .50), (s * .20, -.50, .93), (s * .20, -.60, 1.0)], .011, K_ + "svart", 10, .05)
    for y, z in ((-.30, .145), (.33, .115)):
        ror([(-.245, y, z), (.245, y, z)], .009, "stal", 8)
    ror([(-.20, -.60, 1.0), (-.19, -.64, 1.01), (.19, -.64, 1.01), (.20, -.60, 1.0)], .015, K_ + "svart", 10, .03)
    lada(-.19, .19, -.24, .27, .235, .25, K_ + "svart", .003)
    for a in ((-.19, .19, -.24, -.232), (-.19, .19, .262, .27), (-.19, -.182, -.24, .27), (.182, .19, -.24, .27)):
        lada(*a, .25, .34, K_ + "svart", .002)
    n = 26                                                                            # liggdel
    S = [(0, .02, .50, .135, .33), (0, .02, .53, .165, .37), (0, .02, .66, .190, .405), (0, .02, .765, .196, .415)]
    loft(S, mat, n), loft([(0, .02, .765, .200, .419), (0, .02, .785, .200, .419)], K_ + "svart", n)
    duk(lambda u, v: (.196 * cos(pi * (1 - u)) * (1 if v < .5 else (1 - (2 * v - 1) ** 3 * .72)) , -.02 + .44 * v - .0 , .787 + .055 * sin(pi * u) * (1 - .5 * v)), mat, 12, 8, .010)
    H_ = 5                                                                            # sufflett i bågar
    duk(lambda u, v: (.203 * cos(pi * (1 - u)), -.02 - (.385 * sin(v * pi / 2 * .98)) * (sin(pi * u) ** .35 if 0 < u < 1 else 0) , .785 + .27 * cos(v * pi / 2 * .98) * sin(pi * u) ** .8 + .006 * sin(v * 5 * pi) ** 2 * sin(pi * u)), mat, 18, 10, .008)
    ror([(.203 * cos(pi * (1 - i / 14)), -.018, .785 + .272 * max(0, sin(pi * i / 14)) ** .8) for i in range(15)], .008, K_ + "svart", 8)
    kol(-.22, .22, -.40, .44, .0, .80, "metal"), kol(-.21, .21, -.42, 0, .8, 1.03, "metal")


@sliten("plat", 0, zoner=((.2, .14, .545, .07, 1), (-.2, .14, .545, .07, 1), (0, .08, .27, .10, 1), (0, -.27, .17, .16, 1)))
def trehjuling(f):
    hjul(0, .27, .15, .15, .042, K_ + "svart", K_ + "ljusgra", "x", .76)
    for s in (-1, 1):
        hjul(s * .20, -.27, .105, .105, .045, K_ + "svart", K_ + "ljusgra", "x", .7)
        ror([(s * .034, .27, .15), (s * .034, .225, .36)], .010, K_ + f, 10)
        ror([(s * .035, .27, .15), (s * .07, .27, .15 + s * .055), (s * .075, .27, .15 + s * .055)], .006, "stal", 8)
        lada(s * .11 - .04, s * .11 + .04, .24, .30, .143 + s * .055, .160 + s * .055, K_ + "svart", .004)
        ror([(s * .05, .19, .535), (s * .20, .14, .545)], .010, "stal", 10), ror([(s * .15, .157, .5417), (s * .235, .128, .547)], .016, K_ + f, 12)
    ror([(-.034, .225, .36), (.034, .225, .36)], .010, K_ + f, 10), ror([(0, .23, .33), (0, .185, .54)], .015, K_ + f, 12)
    ror([(-.05, .19, .535), (.05, .19, .535)], .012, "stal", 10)
    ror([(0, .215, .38), (0, .08, .27), (0, -.27, .16)], .019, K_ + f, 14, .08)
    ror([(-.20, -.27, .105), (.20, -.27, .105)], .011, "stal", 10), lada(-.14, .14, -.33, -.20, .165, .18, K_ + f, .006)
    ror([(0, -.10, .22), (0, -.12, .335)], .013, "stal", 10)
    loft([(0, -.13, .335, .055, .085), (0, -.13, .355, .085, .115), (0, -.13, .375, .08, .11), (0, -.13, .383, .05, .075)], K_ + "svart", 20)
    kol(-.22, .22, -.36, .40, 0, .38)


@sliten("plast", 1)
def hink(x, y, z, f, rz=0, sand=True, s=1.):
    with at(x, y, z, rz=rz, s=s):
        svarv([(.054, 0), (.058, .003), (.078, .128), (.083, .130), (.0845, .1335), (.083, .137), (.075, .137), (.056, .005), (0, .005)], K_ + f, 40)
        if sand:
            svarv([(.070, .105), (.04, .122), (0, .128)], "sand", 18, 60, tat=False)
        ror([(.081, 0, .125), (.075, .03, .17), (0, .06, .215), (-.075, .03, .17), (-.081, 0, .125)], .004, K_ + "creme", 6, .05)


@sliten("plast", 1)
def spade(x, y, z, f, rz=0, rx=0):
    with at(x, y, z, rz=rz, rx=rx):
        ror([(0, -.02, .012), (0, .20, .016)], .009, K_ + f, 10), ror([(-.04, .20, .016), (.04, .20, .016)], .010, K_ + f, 10)
        duk(lambda u, v: ((u - .5) * .085 * (1 - .35 * v ** 3), -.13 * v, .010 + .018 * (2 * u - 1) ** 2), K_ + f, 8, 6, .004)


def form_(x, y, f):
    """Sandform som ligger upp och ned: rundad blomma med åtta mjuka blad."""
    n = 64 if form.LOD == 0 else 16 if form.LOD == 1 else 8
    bm = bmesh.new()
    Q = [[bm.verts.new((x + r * (1 + b * cos(8 * a)) * cos(a), y + r * (1 + b * cos(8 * a)) * sin(a), z)) for a in (2 * pi * i / n for i in range(n))] for r, z, b in ((.052, 0, .03), (.0525, .004, .03), (.048, .006, .07), (.044, .028, .07), (.040, .034, .06), (.032, .036, .04))]
    for a, b in zip(Q, Q[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(Q[-1])
    form.obj(bm, f, 50, adr=2)


@sliten("plast", 1)
def sandleksaker():
    hink(0, 0, 0, "rod"), hink(.30, .16, .078, "bla", 40, False) if False else None
    with at(.27, .13, .083, rx=90, rz=30):
        hink(0, 0, -.07, "bla", 0, False)
    spade(-.05, -.24, 0, "gul", 70), spade(.20, -.16, 0, "gron", -25)
    svarv([(.075, 0), (.05, .03), (.056, .034), (.05, .06), (.035, .064), (.04, .070), (0, .085)], "sand", 22, x=-.25, y=.12)
    svarv([(.072, 0), (.052, .055), (.0, .060)], "sand", 20, x=-.36, y=-.03)
    for i, (x, y, f, r) in enumerate(((-.16, .26, "orange", 5), (.06, .28, "turkos", 40), (.42, -.08, "gul", 12))):
        form_(x, y, K_ + f)
    with at(-.38, .32, 0, rz=30, s=3.0):
        from inne import bil
        bil("gul")
    svarv([(.085, .030), (.092, .034), (.092, .042), (.082, .042), (.070, .006), (0, .004)], K_ + "gron", 24, x=.42, y=.30)


def picknickbord():
    """Barnhöjd: bordet 56 cm, bänkarna 32 cm, 1,5 m långt."""
    for i in range(5):
        y = -.29 + i * .145
        lada(-.75, .75, y - .066, y + .066, .53, .56, TR, .006, adr=0)
    for s in (-1, 1):
        for i in range(2):
            y = s * (.56 + i * .135)
            lada(-.75, .75, y - .062, y + .062, .295, .325, TR, .006, adr=0)
        x = s * .55
        beam((x - .023 * s, -.70, .27), (x - .023 * s, .70, .27), .045, .07, TR), beam((x - .023 * s, -.33, .50), (x - .023 * s, .33, .50), .045, .06, TR)
        for k in (-1, 1):
            beam((x + .024 * s, k * .23, .53), (x + .024 * s, k * .60, -.02), .045, .08, TR)
        beam((x - .05 * s, 0, .29), (s * .12, 0, .515), .045, .06, TR)
        kol(-.75, .75, *sorted((s * .50, s * .76)), 0, .325)
    kol(-.75, .75, -.36, .36, .40, .56), kol(-.6, .6, -.2, .2, 0, .4)
    hink(-.30, .08, .56, "bla", 20, False, .8)


def cykelstall():
    """Lågt cykelställ för sex cyklar, 2,2 m."""
    for y in (-.22, .22):
        ror([(-1.1, y, .03), (1.1, y, .03)], .02, "stal", 12)
    for s in (-1, 1):
        ror([(s * 1.08, -.22, .03), (s * 1.08, .22, .03)], .02, "stal", 12)
    for i in range(6):
        for d in (-.035, .035):
            x = -.92 + i * .368 + d
            ror([(x, -.22, .03), (x, -.10, .42), (x, .10, .42), (x, .22, .03)], .009, "stal", 10, .09)
    kol(-1.1, 1.1, -.24, .24, 0, .40, "metal")


@sliten("plat", 1, zoner=((0, .24, .47, .09, 1), (0, -.04, .2, .10, 1)))
def barncykel(f):
    for y in (-.36, .36):
        hjul(0, y, .20, .20, .038, K_ + "svart", K_ + "ljusgra", "x", .84)
    P = dict(vev=(0, -.04, .20), sadel=(0, -.17, .47), styr=(0, .24, .47), bak=(0, -.36, .20))
    for a, b, r in (("vev", "sadel", .014), ("vev", "styr", .017), ("sadel", "styr", .014), ("vev", "bak", .009), ("sadel", "bak", .008)):
        ror([P[a], P[b]], r, K_ + f, 12)
    for s in (-1, 1):
        ror([(s * .03, .25, .43), (s * .032, .36, .20)], .010, K_ + f, 10), ror([(s * .03, .21, .60), (s * .20, .15, .62)], .010, "stal", 10), ror([(s * .15, .166, .6165), (s * .235, .138, .626)], .016, K_ + "svart", 12)
        ror([(0, -.04, .20), (s * .05, -.04, .20), (s * .06, -.04 + s * .075, .20 - s * .03)], .007, "stal", 8), lada(s * .10 - .035, s * .10 + .035, -.065 + s * .075, -.015 + s * .075, .192 - s * .03, .208 - s * .03, K_ + "svart", .003)
        ror([(s * .06, -.36, .20), (s * .11, -.37, .09)], .008, "stal", 8), hjul(s * .125, -.37, .06, .06, .022, K_ + "svart", K_ + "creme", "x")
    ror([(-.03, .21, .60), (.03, .21, .60)], .011, "stal", 10), ror([(0, .245, .44), (0, .205, .60)], .013, "stal", 10), ror([(0, -.17, .47), (0, -.185, .54)], .011, "stal", 10)
    cyl(0, 0, 0, 0, 0, "stal") if False else None
    loft([(0, -.20, .54, .05, .09), (0, -.20, .562, .07, .115), (0, -.20, .585, .055, .10)], K_ + "svart", 18)
    lada(.030, .036, -.38, -.02, .16, .245, K_ + f, .003)
    for y, a in ((.36, (.10, 2.2)), (-.36, (.7, 3.0))):
        duk(lambda u, v, y=y, a=a: ((v - .5) * .055, y + .225 * cos(a[0] + (a[1] - a[0]) * u), .20 + .225 * sin(a[0] + (a[1] - a[0]) * u) + .006 * (1 - (2 * v - 1) ** 2)), K_ + f, 14, 3, .003)
    if form.LOD == 0:                                                                # torr lera nertill, matt damm på resten och skavd lack på ramen
        L_, D_ = "slit2:lera", "slit2:damm"
        for y, a in ((.36, (.10, 2.2)), (-.36, (.7, 3.0))):
            duk(lambda u, v, y=y, a=a: ((v - .5) * .053, y + .2292 * cos(a[0] + (a[1] - a[0]) * u), .20 + .2292 * sin(a[0] + (a[1] - a[0]) * u) + .006 * (1 - (2 * v - 1) ** 2)), L_, 14, 3, 0)
            with at(0, y, .20, ry=90):
                svarv([(.1765, -.0202), (.1945, -.0122), (.2008, 0), (.1945, .0122), (.1765, .0202)], L_, 26, 60, tat=False)
                for s in (-1, 1):
                    svarv([(.158, s * .0108), (.05, s * .0088)] if s < 0 else [(.05, .0088), (.158, .0108)], D_, 18, 35, tat=False)
        for a, b, r, m in (("vev", "sadel", .014, D_), ("vev", "styr", .017, L_), ("sadel", "styr", .014, D_), ("vev", "bak", .009, L_)):
            ror([P[a], P[b]], r + .0006, m, 12)
        for a, b, r, t0, t1 in (("sadel", "styr", .014, .30, .72), ("vev", "styr", .017, .10, .42), ("vev", "sadel", .014, .55, .9)):
            p, q = Vector(P[a]), Vector(P[b])
            ror([p + (q - p) * t0, p + (q - p) * t1], r + .0010, "slit:flagor", 12)
        for x, n in ((.0366, 1), (.0294, -1)):
            slitruta("jord", [(x, -.378, .162), (x, -.022, .162), (x, -.022, .243), (x, -.378, .243)], (n, 0, 0), .2, .55, .0, .75)
        with at(0, -.20, 0):
            slitruta("under", [(-.03, -.05, .5862), (.03, -.05, .5862), (.03, .05, .5862), (-.03, .05, .5862)], (0, 0, 1), .3, .6, .3, .7)
    kol(-.10, .10, -.55, .55, 0, .60, "metal")


def forrad():
    """Lekförråd 2,4 x 1,8 m i samma panel, pardörr stängd med hasp, pulpettak. Framsidan +y."""
    W, D, HF, HB = 2.4, 1.8, 2.25, 2.0
    lada(-W / 2 + .02, W / 2 - .02, -D / 2 + .02, D / 2 - .02, -.5, .16, "betong", .006)
    hojd = lambda y: HB + (HF - HB) * (y + D / 2) / D
    with at(0, D / 2, 0):
        vagg(-W / 2, W / 2, HF, [], (-.75, .75, .16, 1.98), bot=.12)
        for s in (-1, 1):
            a, b = sorted((s * .003, s * .745))
            lada(a, b, -.03, .012, .17, 1.97, LJ, .003, adr=2)
            for k in range(6):
                x = a + (k + .5) * (b - a) / 6
                lada(x - .058, x + .058, .010, .022, .18, 1.96, GU if s < 0 else "malat_bla", .004, adr=2)
            for z in (.42, 1.70):
                lada(a + .02, b - .02, .021, .040, z - .05, z + .05, LJ, .004, adr=0), lada(*sorted((s * .42, s * .76)), .040, .045, z - .018, z + .018, "plat", .001)
        lada(-.09, .09, .040, .048, 1.10, 1.135, "stal", .001), lada(.02, .07, .046, .070, 1.04, 1.10, "stal", .006)
    with at(0, -D / 2, 0, rz=180):
        vagg(-W / 2, W / 2, HB, [], bot=.12)
    for s in (-1, 1):
        with at(s * W / 2, 0, 0, rz=-90 * s):
            f = (lambda q: HB + (HF - HB) * (-q * s + D / 2) / D)
            n = 9
            for i in range(n):
                a, b = -D / 2 + D * i / n, -D / 2 + D * (i + 1) / n
                X = T[-1]
                P = [Vector((a, TJ, .12)), Vector((b, TJ, .12)), Vector((b, TJ, f(b))), Vector((a, TJ, f(a)))]
                form.MOD.f.append(([E(X @ v) for v in P], [(v.z / 1.2 + i * .37, (v.x - a) / .6 + i * .21) for v in P] if form.LOD == 0 else [((v.x + D / 2) / D * n / 6, hojd_(v.z)) for v in P], E(X.to_3x3() @ Vector((0, 1, 0))), RO if form.LOD == 0 else "panelfar", (form.LOD,), None))
                if i and form.LOD == 0:
                    lakt(a, .12, f(a))
        for t in (-1, 1):
            x, y = s * W / 2, t * D / 2
            a, b = sorted((x - s * .10, x + s * .06)), sorted((y, y + t * .066))
            lada(*a, *b, .10, hojd(y), LJ, .004, adr=2)
            a, b = sorted((x, x + s * .06)), sorted((y - t * .10, y - t * .001))
            lada(*a, *b, .10, hojd(y) - .015, LJ, .004, adr=2)
    v = math.degrees(math.atan((HF - HB) / D))
    with at(0, 0, (HF + HB) / 2 + .012, rx=v):
        lada(-W / 2 - .16, W / 2 + .16, -D / 2 - .20, D / 2 + .24, 0, .022, TR, .002, adr=0), lada(-W / 2 - .18, W / 2 + .18, -D / 2 - .22, D / 2 + .26, .023, .038, "plat", .002)
        for s in (-1, 1):
            lada(s * (W / 2 + .17) - .011, s * (W / 2 + .17) + .011, -D / 2 - .20, D / 2 + .24, -.10, .022, LJ, .003, adr=1)
        lada(-W / 2 - .18, W / 2 + .18, D / 2 + .241, D / 2 + .263, -.10, .022, LJ, .003, adr=0)
        for i in range(8 if form.LOD == 0 else 0):
            x = -W / 2 - .10 + i * (W + .2) / 7
            lada(x - .012, x + .012, -D / 2 - .218, D / 2 + .258, .037, .060, "plat", .002)
    kol(-W / 2 - .05, W / 2 + .05, -D / 2 - .05, D / 2 + .05, -.5, 2.02), kol(-W / 2 - .18, W / 2 + .18, -D / 2 - .2, D / 2 + .25, 2.02, 2.28)


def vagntak():
    """Öppet skärmtak för barnvagnar, 3,2 x 2,0 m, spjälvägg bak och på sidorna."""
    W, D = 3.2, 2.0
    for x in (-W / 2 + .05, W / 2 - .05):
        for y, h in ((-D / 2 + .05, 1.98), (D / 2 - .05, 2.18)):
            lada(x - .045, x + .045, y - .045, y + .045, -.8, h, TR, .006, adr=2, k="wood")
        beam((x, -D / 2 - .18, 1.985), (x, D / 2 + .22, 2.225), .045, .12, TR)
        for i in range(9):
            y = -D / 2 + .16 + i * .21
            lada(*sorted((x - math.copysign(.045, x) * .4, x + math.copysign(.0, x))), y - .045, y + .045, .12, 1.62, RO, .003, adr=2)
        for z in (.35, 1.40):
            lada(*sorted((x + math.copysign(.001, x), x + math.copysign(.040, x))), -D / 2 + .09, D / 2 - .09, z - .04, z + .04, TR, .004, adr=1)
        kol(x - .03, x + .045, -D / 2, D / 2, .1, 1.62)
    for i in range(20):
        x = -W / 2 + .19 + i * (W - .38) / 19
        lada(x - .058, x + .058, -D / 2 + .052, -D / 2 + .073, .12, 1.72, RO, .003, adr=2)
    for z in (.35, 1.50):
        lada(-W / 2 + .09, W / 2 - .09, -D / 2 + .012, -D / 2 + .051, z - .04, z + .04, TR, .004, adr=0)
    kol(-W / 2, W / 2, -D / 2, -D / 2 + .08, .1, 1.72)
    v = math.degrees(math.atan(.24 / 2.4))
    with at(0, .02, 2.168, rx=v):
        lada(-W / 2 - .12, W / 2 + .12, -D / 2 - .20, D / 2 + .20, 0, .022, TR, .002, adr=0), lada(-W / 2 - .14, W / 2 + .14, -D / 2 - .22, D / 2 + .22, .023, .038, "plat", .002)
        lada(-W / 2 - .14, W / 2 + .14, D / 2 + .201, D / 2 + .224, -.13, .022, LJ, .004, adr=0)
        for i in range(9):
            x = -W / 2 - .06 + i * (W + .12) / 8
            lada(x - .012, x + .012, -D / 2 - .218, D / 2 + .218, .037, .060, "plat", .002)
    kol(-W / 2 - .14, W / 2 + .14, -D / 2 - .2, D / 2 + .22, 2.08, 2.30)
    lada(-W / 2 + .02, W / 2 - .02, -D / 2 + .02, D / 2 - .02, -.35, .012, "betong", .004, k="concrete")


BLAP, GUP, ROP, GRP = "malat_bla", GU, RO, "malat_gron"
UTE = {
    "Fasad": (fasad,), "Entre": (entre,), "Altan": (altan,), "Trappa_Fram": (trappa, 3.4), "Trappa_Bak": (trappa, 1.7),
    "Staket_2m": (staket, 2., {4: BLAP, 13: GUP}), "Staket_2m_B": (staket, 2., {6: ROP, 11: GRP}), "Staket_1m": (staket, 1., {4: GUP}), "Staket_Stolpe": (stolpe, 0.),
    "Grind_Stolpar": (grindstolpar,), "Grind_Blad": (grindblad,),
    "Barnvagn_Bla": (barnvagn, "blatt"), "Barnvagn_Gron": (barnvagn, "gront"), "Trehjuling_Rod": (trehjuling, "rod"), "Trehjuling_Gul": (trehjuling, "gul"), "Sandleksaker": (sandleksaker,),
    "Picknickbord": (picknickbord,), "Cykelstall": (cykelstall,), "Barncykel_Rod": (barncykel, "rod"), "Barncykel_Turkos": (barncykel, "turkos"), "Forrad": (forrad,), "Vagntak": (vagntak,),
}
