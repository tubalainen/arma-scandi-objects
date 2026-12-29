r"""Stadskärnehusens inredning. Väggsaker har ryggen i y = 0 och framsidan mot +y, golvsaker står på z = 0. Muggar, gardiner och annat smått lånas ur brandstationens byggskript."""
import importlib.util, json, sys
from pathlib import Path
from form import *  # noqa: F401,F403
import form
H_ = Path(__file__).resolve().parent
_ut = sys.modules.pop("ute", None); sys.path.insert(0, str(H_.parent / "brand")); _s = importlib.util.spec_from_file_location("brandinne", H_.parent / "brand/inne.py"); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B); sys.path.pop(0); sys.modules.pop("ute", None)
if _ut: sys.modules["ute"] = _ut
S_, K_, RF, BJ, G_ = "platsvart", "farg:", "rostfri", "bjork", "guld"
rnd = lambda: form.MOD.rnd.random()


def kakelugn():
    """Rund kakelugn på sockel: glaserade kakelrader, mässingsluckor, krön. Ryggen i y = 0."""
    r, H = .36, 2.35
    with at(0, .40, 0):
        svarv([(.42, 0), (.42, .10), (.40, .12), (.385, .13)], K_ + "creme", 28, 40); n = 9; h = (H - .13 - .22) / n
        for i in range(n): z = .13 + i * h; svarv([(r - .008, z), (r, z + .006), (r, z + h - .006), (r - .008, z + h)], K_ + ("creme" if i != n - 3 else "ljusbla" if "farg_ljusbla" in form.R else "bla"), 28, 30, tat=False)
        for i in range(n if form.LOD == 0 else 0):                                                     # stående fogar, förskjutna varannan rad
            for k in range(9):
                v = (k + .5 * (i % 2)) * 2 * pi / 9
                if -.62 < (v - pi / 2 + pi) % (2 * pi) - pi < .62 and i < 3: continue
                with at((r + .0004) * cos(v), (r + .0004) * sin(v), .13 + i * h, rz=v * 180 / pi - 90): lada(-.0022, .0022, -.004, .0006, .004, h - .004, K_ + "ljusgra", 0)
        svarv([(r - .01, H - .22), (r + .03, H - .20), (r + .055, H - .16), (r + .055, H - .13), (r + .02, H - .11), (r - .02, H - .05), (r - .10, H - .01), (0, H)], K_ + "creme", 28, 40, tat=False)
        with at(0, r - .035, .32):                                                                     # luckor
            lada(-.17, .17, 0, .05, -.02, .37, G_, .006); [lada(a, b, .048, .060, .0, .35, G_, .005, adr=2) for a, b in ((-.155, -.004), (.004, .155))]; [klump(x, .070, .18, .011, .011, .011, G_, 0, 1) for x in (-.028, .028)]
            [ror([(x, .056, .03), (x, .056, .32)], .005, G_, 6) for x in (-.158, .158)]
        ror([(0, r - .01, H - .42), (0, r + .02, H - .42)], .014, G_, 10); klump(0, r + .03, H - .42, .018, .010, .018, G_, 0, 1)
    kol(-.38, .38, .02, .78, 0, H, "concrete")


def gardin_par(b, h, tyg, langd):
    """Gardinpar till ett fönster b x h m: mitten i x = 0, fönstrets underkant i z = 0, väggen i y = 0."""
    B.gardin(-b / 2, b / 2, 0, h, tyg, langd, "sgraf" if tyg in ("t_ros", "t_rutig") else "grafik")


def tak_lampa(typ="skarm"):
    """Taklampa i sladd, taket i z = 0."""
    svarv([(.05, 0), (.05, -.02), (.02, -.05)], K_ + "creme", 14, tat=False); ror([(0, 0, -.02), (0, 0, -.62)], .003, K_ + "svart", 5)
    if typ == "skarm":
        svarv([(.05, -.60), (.10, -.62), (.21, -.74), (.225, -.80), (.22, -.80), (.205, -.742), (.095, -.63), (.045, -.61)], K_ + "senap" if "farg_senap" in form.R else K_ + "gul", 24, 60, tat=False); klump(0, 0, -.72, .045, .045, .06, "lyse")
    else: klump(0, 0, -.76, .15, .15, .14, "lyse", 0, 3); svarv([(.05, -.60), (.05, -.64)], K_ + "svart", 14)


def spis():
    """Elspis 60 cm med fyra plattor, ugnslucka och köksfläkt ovanför; stekpanna och kastrull."""
    lada(-.298, .298, .02, .585, .06, .885, K_ + "creme", .006); lada(-.30, .30, .02, .60, .885, .905, RF, .005); lada(-.29, .29, .03, .55, 0, .06, K_ + "morkgra", 0)
    lada(-.28, .28, .584, .612, .30, .74, K_ + "creme", .008), lada(-.19, .19, .6105, .616, .42, .64, "glas", 0) if False else lada(-.19, .19, .610, .6145, .42, .64, K_ + "svart", .002); ror([(-.22, .61, .70), (-.22, .645, .70), (.22, .645, .70), (.22, .61, .70)], .008, RF, 8, .015); lada(-.28, .28, .584, .604, .08, .28, K_ + "creme", .006)
    [cyl_f(x, .585, .82, .019, .026, K_ + "svart") for x in (-.23, -.14, -.05, .05, .14, .23)]
    for x, y, r in ((-.14, .17, .075), (.14, .17, .09), (-.14, .43, .09), (.14, .43, .075)): cyl(x, y, .904, .913, r, K_ + "svart", 22)
    svarv([(.08, 0), (.085, .004), (.088, .11), (.092, .113), (.084, .113), (.080, .008), (0, .008)], K_ + "rod", 22, 50, x=-.14, y=.17, z=.913, tat=False); [ror([(-.14 + s * .087, .17, 1.0), (-.14 + s * .125, .17, 1.005), (-.14 + s * .125, .17, .985), (-.14 + s * .087, .17, .98)], .006, K_ + "svart", 6, .01) for s in (-1, 1)]; svarv([(.086, 0), (.05, .016), (.012, .02), (.012, .034), (0, .036)], K_ + "rod", 22, 50, x=-.14, y=.17, z=1.027, tat=False)
    svarv([(.09, 0), (.118, .035), (.121, .035), (.112, .031), (.086, .006), (0, .006)], K_ + "svart", 24, 50, x=.14, y=.17, z=.914, tat=False); ror([(.16, .28, .945), (.22, .44, .965)], .010, K_ + "svart", 8, ovalt=.6)
    lada(-.30, .30, 0, .48, 1.55, 1.63, K_ + "creme", .008); lada(-.24, .24, .06, .42, 1.545, 1.552, RF, .001); lada(-.30, .30, 0, .30, 1.63, 2.08, K_ + "creme", .004)
    kol(-.30, .30, 0, .61, 0, .905, "metal"), kol(-.30, .30, 0, .48, 1.55, 2.08, "metal")


def cyl_f(x, y, z, r, L, mat):
    with at(x, y, z, rx=-90): cyl(0, 0, 0, L, r, mat, 16)


def pinnstol(f="farg:creme"):
    """Pinnstol: urgröpt sits, svarvade ben, böjt ryggbräde med pinnar."""
    platta([(-.20, -.19), (.20, -.19), (.215, .02), (.205, .19), (.0, .215), (-.205, .19), (-.215, .02)], .425, .455, f, .010)
    for s in (-1, 1): ror([(s * .15, .14, .43), (s * .20, .195, 0)], .017, f, 10, r1=.012); ror([(s * .14, -.14, .43), (s * .19, -.22, 0)], .017, f, 10, r1=.012); ror([(s * .175, .165, .17), (s * .172, -.185, .17)], .009, f, 8)
    ror([(-.175, -.005, .17), (.175, -.005, .17)], .009, f, 8)
    for i in range(6): x = -.165 + i * .066; ror([(x, -.16, .45), (x * 1.14, -.235 - .02 * (1 - (x / .165) ** 2), .86)], .0075, f, 8)
    duk(lambda u, v: ((u - .5) * .44, -.262 + .035 * (2 * u - 1) ** 2 - .01 * v, .845 + .085 * v + .012 * (1 - (2 * u - 1) ** 2) * v), f, 10, 2, .018)
    kol(-.2, .2, -.22, .20, 0, .455), kol(-.22, .22, -.28, -.18, .455, .93)


def koksbord(duk_="t_rutig"):
    """Klaffbord 1,2 x 0,75 med löpare, kaffekoppar, brödkorg och dagens tidning."""
    lada(-.60, .60, -.375, .375, .715, .742, K_ + "creme", .008, adr=0); lada(-.52, .52, -.30, .30, .63, .715, K_ + "creme", .003)
    for x in (-.53, .53):
        for y in (-.31, .31): ror([(x, y, .70), (x, y, 0)], .026, K_ + "creme", 10, r1=.018)
    a, b, c, d = form.R[duk_]; duk_yta(lambda u, v: ((u - .5) * 1.34, (v - .5) * .36, .7445 - max(0, abs(u - .5) - .4475) * 1.34 * 1.4), lambda u, v: (a + (c - a) * u, b + (d - b) * v * .3), "sgraf", 18, 4)
    B.mugg(-.34, -.22, .745, "bla", 20, 1, True), B.mugg(.32, .20, .745, "creme", 200, 1, True); [svarv([(.03, 0), (.07, .010), (.072, .012), (.03, .004), (0, .004)], K_ + "creme", 20, 50, x=x, y=y, z=.744, tat=False) for x, y in ((-.18, -.24), (.16, .22))]
    B.termos(.10, -.05, .747); B.fruktfat(-.12, .04, .747)
    kol(-.60, .60, -.375, .375, .63, .742, "wood"), kol(-.56, .56, -.34, .34, 0, .63, "wood")


def duk_yta(F_, U_, mat, n, m):
    """Tunt tyg med egen uv, båda sidor synliga."""
    n, m = form.nn(n, 4), form.nn(m, 1); A = [[F_(i / n, j / m) for j in range(m + 1)] for i in range(n + 1)]; B.remsa(A, mat, U_); B.remsa([[(p[0], p[1], p[2] - .002) for p in r] for r in A], mat, U_, True) if form.LOD == 0 else None


def bocker(x0, x1, y0, z, hmax=.27, djup=.19):
    """Rad böcker med olika höjd, tjocklek och lutning."""
    x = x0; F = ("rod", "bla", "gron", "brun", "creme", "morkgra", "senap", "gul", "ljusgra")
    if form.LOD > 0: lada(x0, x1, y0, y0 + djup * .9, z, z + hmax * .85, K_ + "brun", 0); return
    while x < x1 - .02:
        t = .016 + .026 * rnd(); h = hmax * (.68 + .32 * rnd()); f = F[int(rnd() * 9)]; f = f if f"farg_{f}" in form.R else "brun"
        if rnd() < .06: x += .05; continue
        d = djup * (.75 + .25 * rnd()); lada(x, min(x + t, x1), y0, y0 + d, z, z + h, K_ + f, .0015, adr=2); x += t + .0012


def bokhylla():
    """Hylla på väggen med gavlar i svart tråd och björkplan: böcker, krukor, radio, foto."""
    W = 1.62
    for x in (-W / 2, 0, W / 2):
        for y in (.012, .218): ror([(x, y, .55), (x, y, 2.05)], .004, S_, 6)
        for k in range(14 if form.LOD == 0 else 5): z = .56 + k * (1.48 / (13 if form.LOD == 0 else 4)); ror([(x, .012, z), (x, .218, z)], .0028, S_, 4)
    Z = ((.72, 1.06, 1.42, 1.80), (.72, 1.14, 1.52, 1.86))
    for s, zz in zip((-1, 0), Z):
        for z in zz: lada(s * W / 2 + .006, (s + 1) * W / 2 - .006, .008, .222, z, z + .018, BJ, .003, adr=0)
    bocker(-.79, -.10, .02, .738, .29), bocker(-.79, -.36, .02, 1.078), bocker(-.55, -.05, .02, 1.438), bocker(.03, .60, .02, .738), bocker(.25, .77, .02, 1.158, .30), bocker(-.79, -.40, .02, 1.818, .20)
    with at(-.20, .12, 1.078): lada(-.13, .13, -.05, .05, 0, .155, K_ + "rod", .012); lada(-.12, -.02, .049, .054, .02, .135, K_ + "ljusgra", .002); cyl_f(.055, .05, .095, .022, .012, K_ + "creme"), cyl_f(.055, .05, .040, .012, .010, K_ + "creme"); ror([(.10, -.03, .15), (.17, -.03, .40)], .002, RF, 5)
    svarv([(.035, 0), (.05, .02), (.055, .07), (.03, .12), (.022, .15), (.028, .165)], K_ + "bla", 18, x=.13, y=.12, z=1.158); svarv([(.06, 0), (.075, .05), (.072, .055), (.055, .01), (0, .01)], K_ + "gron", 18, x=.40, y=.12, z=1.538, tat=False)
    with at(.62, .10, 1.538, rx=8): lada(-.075, .075, 0, .012, 0, .20, BJ, .002); lada(-.06, .06, .0115, .0135, .015, .185, K_ + "creme", 0); klump(0, .013, .10, .03, .002, .045, K_ + "brun", 0, 1)
    ljusstake(.22, .12, 1.878), ljusstake(.36, .12, 1.878, .8); kol(-W / 2, W / 2, 0, .23, .55, 2.05, "wood")


def ljusstake(x, y, z, s=1.):
    svarv([(.036, 0), (.036, .006), (.010, .014), (.007, .05), (.014, .07 * s), (.013, .085 * s)], G_, 16, 50, x=x, y=y, z=z); cyl(x, y, z + .085 * s, z + .085 * s + .11 * s, .0095, K_ + "creme", 12)


def byra():
    """Lackad byrå med tre lådor, spetsduk, spegel, ljusstakar och en skål."""
    W, D = .92, .44; lada(-W / 2, W / 2, 0, D - .02, .08, .80, K_ + "creme", .004); lada(-W / 2 - .02, W / 2 + .02, 0, D + .015, .80, .828, BJ, .008, adr=0)
    [ror([(x, y, .09), (x * 1.02, y, 0)], .022, K_ + "creme", 10, r1=.015) for x in (-W / 2 + .05, W / 2 - .05) for y in (.05, D - .06)]
    for i in range(3): z = .11 + i * .23; lada(-W / 2 + .03, W / 2 - .03, D - .021, D - .002, z, z + .215, K_ + "creme", .005, adr=0); [klump(x, D + .010, z + .108, .014, .013, .014, G_, 0, 1) for x in (-.24, .24)]
    a, b, c, d = form.R["t_spets"]; duk_yta(lambda u, v: ((u - .5) * .62, D / 2 + (v - .5) * .30 + .006 * sin(u * 30), .8305), lambda u, v: (a + (c - a) * u, b + (d - b) * v), "sgraf", 12, 3)
    ljusstake(-.33, .20, .829), ljusstake(-.24, .27, .829, .75); svarv([(.04, 0), (.08, .03), (.095, .055), (.090, .055), (.036, .008), (0, .008)], K_ + "bla", 22, 50, x=.18, y=.22, z=.832, tat=False)
    lada(-.30, .30, .001, .022, 1.02, 1.72, BJ, .006); lada(-.262, .262, .021, .0245, 1.058, 1.682, "spegel" , 0)
    kol(-W / 2, W / 2, 0, D, 0, .828, "wood")


def sang(tyg="t_overkast", W=.92):
    """Säng med gavlar, bäddad med virkat överkast som hänger ojämnt, kuddar. Huvudändan mot y = 0."""
    L = 2.02
    for y0, h in ((.0, .95), (L, .62)):
        lada(-W / 2, W / 2, y0, y0 + .035, .22, h, K_ + "creme", .012); [ror([(x, y0 + .017, h + .02), (x, y0 + .017, 0)], .026, K_ + "creme", 12) for x in (-W / 2, W / 2)]; [klump(x, y0 + .017, h + .035, .03, .03, .03, K_ + "creme", 0, 2) for x in (-W / 2, W / 2)]
    for x in (-W / 2 + .01, W / 2 - .04): lada(x, x + .03, .03, L, .24, .36, K_ + "creme", .004, adr=1)
    a, b, c, d = form.R[tyg]; f = rnd() * 6; hw = W / 2 + .035

    def F_(u, v):
        s = (u - .5) * 2; q = abs(s); y = .10 + (L - .14) * v; topp = .56 + .10 * max(0, 1 - ((v - .10) / .13) ** 2) * (1 - .25 * q) + .010 * sin(v * 9 + f) * (1 - q)
        if q < .72: return (s / .72 * (hw - .03), y, topp - .02 * (q / .72) ** 4)
        k = (q - .72) / .28; return ((1 if s > 0 else -1) * (hw - .03 + .03 * min(1, k * 3) + .012 * k * sin(v * 24 + f)), y, topp - .02 - (.27 + .03 * sin(v * 5 + f)) * k)
    n, m = form.nn(20, 8), form.nn(22, 5); A = [[F_(i / n, j / m) for j in range(m + 1)] for i in range(n + 1)]; B.remsa(A, "sgraf", lambda u, v: (a + (c - a) * u, b + (d - b) * v)); lada(-W / 2 + .02, W / 2 - .02, .04, L - .01, .36, .53, K_ + "creme", .03)
    e = form.R["t_rutig"]; mj_kudde(-.02, .20, .665, .30, .19, .07, e, 12), mj_kudde(.10, .33, .69, .19, .17, .06, form.R["t_ros"], 40, -9)
    kol(-W / 2, W / 2, 0, L, 0, .56, "wood"), kol(-W / 2, W / 2, 0, .04, .56, .95, "wood")


def mj_kudde(x, y, z, a, b, h, e, lut=0, rz=0):
    """Stoppad kudde med spetsiga hörn."""
    n = form.nn(12, 4); U_ = lambda u, v: (e[0] + (e[2] - e[0]) * u, e[1] + (e[3] - e[1]) * v)
    with at(x, y, z, rx=lut, rz=rz):
        for s in (1, -1):
            g = lambda u, v: ((2 * u - 1) * a * (1 - .07 * (1 - (2 * v - 1) ** 2)), (2 * v - 1) * b * (1 - .07 * (1 - (2 * u - 1) ** 2)), s * h * (max(0, (1 - (2 * u - 1) ** 4) * (1 - (2 * v - 1) ** 4))) ** .6); B.remsa([[g(i / n, j / n) for j in range(n + 1)] for i in range(n + 1)], "sgraf", U_, s < 0)


def golvlampa():
    svarv([(.13, 0), (.135, .008), (.12, .02), (.02, .03)], G_, 24); ror([(0, 0, .02), (0, 0, 1.36)], .010, G_, 10); a, b, c, d = form.R["t_ros"]; n = form.nn(24, 8)
    A = [[((.20 - .09 * v) * cos(2 * pi * u), (.20 - .09 * v) * sin(2 * pi * u), 1.28 + .26 * v) for v in (0, .5, 1)] for u in (i / n for i in range(n + 1))]; B.remsa(A, "sgraf", lambda u, v: (a + (c - a) * ((u * 2) % 1.0001), b + (d - b) * (.3 + .4 * v))); klump(0, 0, 1.40, .04, .04, .055, "lyse"); kol(-.06, .06, -.06, .06, 0, 1.5, "metal")


def hatthylla():
    """Hatthylla 1 m med krokar: rockar, halsduk, paraply, mössa; skor på golvet."""
    for y in (.06, .14, .22): ror([(-.5, y, 1.80), (.5, y, 1.80)], .008, RF, 8)
    for x in (-.46, .46): lada(x - .012, x + .012, .031, .25, 1.76, 1.79, BJ, .004); lada(x - .014, x + .014, .004, .030, 1.55, 1.795, BJ, .004)
    lada(-.5, .5, .011, .026, 1.58, 1.66, BJ, .004, adr=0); [ror([(x, .02, 1.63), (x, .07, 1.61), (x, .075, 1.655)], .006, RF, 6, .02) for x in (-.40, -.24, -.08, .08, .24, .40)]
    for x, f, nr, h in ((-.29, "morkgra", 1, 1.12), (.0, "brun", 3, 1.18), (.27, "morkbla" if "farg_morkbla" in form.R else "svart", 2, .98)): B.larmjacka(x, .15, 1.64, nr, (6, -8, 4)[nr - 1], K_ + f, False, (.60, .80, h))
    B.handduk(.42, .05, 1.61, .16, .85, "t_rand"); klump(-.22, .14, 1.86, .10, .11, .065, K_ + "rod", .004, 3), klump(-.22, .14, 1.93, .025, .025, .025, K_ + "creme", .004)
    for i, (x, f) in enumerate(((-.36, "svart"), (-.10, "brun"), (.18, "svart"))):
        for s in (-.055, .055): 
            with at(x + s, .16, 0, rz=s * 90): loft([(0, 0, 0, .044, .130), (0, 0, .018, .043, .128), (0, -.02, .045, .038, .098), (0, -.055, .085, .032, .055)], K_ + f, 14)
    kol(-.5, .5, 0, .25, 1.5, 1.86, "wood")


def rock(x, z, f, b, h):
    """Rock på krok: samlad vid kragen, vidgar sig nedåt i veck."""
    p0 = rnd() * 6

    def F_(u, v): w = 2 * pi * u; k = min(1, v * 3.5) ** .6; rx, ry = b * (.18 + .30 * k + .06 * v), .035 + .055 * k + .02 * v; q = 1 + .10 * sin(w * 5 + p0) * min(1, v * 2); return (x + rx * q * cos(w), .115 + ry * q * sin(w), z + .02 - h * v)
    n, m = form.nn(30, 8), form.nn(9, 3); A = [[F_(i / n, j / m) for j in range(m + 1)] for i in range(n + 1)]; c = form.R["farg_" + f]; u0, v0 = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2; B.remsa(A, K_ + f, lambda u, v: (u0 + (u - .5) * .3 * (c[2] - c[0]), v0 + (v - .5) * .3 * (c[3] - c[1])))
    for s in (-1, 1): ror([(x + s * b * .40, .125, z - .10), (x + s * b * .60, .135, z - .34), (x + s * b * .60, .15, z - .62)], .048, K_ + f, 10, .12, r1=.040)


RUMDATA = json.loads((H_ / "rum.json").read_text())
STIL = {"b_stor": "tapet_a", "b_hall": "tapet_b", "b_u_stor": "tapet_b", "b_u_sov": "tapet_c", "b_u_hall": "tapet_a", "k_kafe": "ptapet", "k_u_stor": "tapet_b", "k_u_sov": "tapet_a", "k_u_hall": "ptapet"}
GOLV = {"b_stor": (("golv_gul", -1.55, 2.32, 3.08, 7.24), ("golv_furu", 2.32, 5.76, -3.02, 7.24)), "b_hall": (("golv_gra", -1.55, 2.02, -.19, 2.79),), "k_kafe": (("golv_schack", -1.55, 5.76, -.29, 7.24), ("golv_schack", .79, 5.76, -3.02, -.29))}
for _k in "bk": GOLV.update({_k + "_u_stor": (("golv_gul", -1.69, 2.76, 3.08, 7.24), ("golv_furu", 2.76, 5.76, -3.02, 7.24)), _k + "_u_sov": (("golv_furu", -5.70, -1.99, 3.21, 7.24),), _k + "_u_hall": (("golv_gra", -5.70, 2.46, -.19, 2.91),)})
SKALA = {"golv_furu": .55, "golv_schack": .60, "golv_gul": 2., "golv_gra": 2.}


def falt(a, b, y0, y1, H_l):
    """Väggytan utan öppningar: lista av (u0, u1, v0, v1)."""
    X = sorted({a, b, *[min(b, max(a, h[i])) for h in H_l for i in (0, 1)]}); U = []
    for p, q in zip(X, X[1:]):
        if q - p < .004: continue
        v = y0
        for h in sorted((h for h in H_l if h[0] < (p + q) / 2 < h[1]), key=lambda h: h[2]):
            if h[2] - v > .004: U.append((p, q, v, h[2]))
            v = max(v, h[3])
        if y1 - v > .004: U.append((p, q, v, y1))
    return U


def rum(hus):
    """Golv och tapeter i husets rum, tunna ytor strax utanför spelets väggar."""
    for n, (y0, y1, V_) in RUMDATA.items():
        if n[0] != hus: continue
        for m, x0, x1, z0, z1 in GOLV[n]: s = SKALA[m]; P = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; ruta([(x, z, y0 + .004) for x, z in P], [(x / s, z / s) for x, z in P], m, (0, 0, 1))
        for ax, c, s, a, b, H_l in V_:
            c += .004 * s; mat = STIL[n]; pt = (lambda u, v, d=0.: (c + s * d, u, v)) if ax == 0 else (lambda u, v, d=0.: (u, c + s * d, v)); nn_ = (s, 0, 0) if ax == 0 else (0, s, 0); t = .60 if mat != "ptapet" else 2.
            for p, q, v0, v1 in ((p - .005 * (p == a), q + .005 * (q == b), v0, v1) for p, q, v0, v1 in falt(a, b, y0, y1 + .01, H_l)): ruta([pt(p, v0), pt(q, v0), pt(q, v1), pt(p, v1)], [(p * s * (1 if ax else -1) / t, v0 / t), (q * s * (1 if ax else -1) / t, v0 / t), (q * s * (1 if ax else -1) / t, v1 / t), (p * s * (1 if ax else -1) / t, v1 / t)], mat, nn_)
            if n == "k_kafe":                                                                      # bröstpanel med speglar, sockel och list
                for p, q, v0, v1 in falt(a, b, y0, y0 + 1.05, H_l):
                    ruta([pt(p, v0, .026), pt(q, v0, .026), pt(q, v1, .026), pt(p, v1, .026)], [(p, v0), (q, v0), (q, v1), (p, v1)], "port_gron", nn_)
                    for e, k_ in ((p, -1), (q, 1)): ruta([pt(e, v0, 0), pt(e, v0, .026), pt(e, v1, .026), pt(e, v1, 0)], [(0, v0), (.03, v0), (.03, v1), (0, v1)], "port_gron", (0, k_, 0) if ax == 0 else (k_, 0, 0))
                    if form.LOD > 1: continue
                    lad = lambda u0, u1, d0, d1, z0, z1, f=.004: lada(*sorted((c + s * d0, c + s * d1)), u0, u1, z0, z1, "port_gron", f, adr=1) if ax == 0 else lada(u0, u1, *sorted((c + s * d0, c + s * d1)), z0, z1, "port_gron", f, adr=0)
                    lad(p, q, 0, .040, v1 - .012, v1 + .022, .006); lad(p, q, .020, .036, v0 + .002, v0 + .13)
                    N = max(1, round((q - p) / .62)); w = (q - p) / N
                    if v1 - v0 > .5 and form.LOD == 0: [lad(p + i * w + .07, p + (i + 1) * w - .07, .020, .033, v0 + .20, v1 - .09) for i in range(N) if w > .3]


def kupol(x, y, z, P, tyg, rz=0, n=18, sx=1., sy=1.):
    """Rund bakverkskropp, P = [(r, z)...] nerifrån till mitten, med bilden rakt uppifrån."""
    a, b, c, d = form.R[tyg]; n = form.nn(n, 8); R1 = max(p[0] for p in P) * 1.02; m = len(P) - 1; L = [0]; V = [2 * pi * i / n for i in range(n + 1)]
    with at(x, y, z, rz=rz): B.remsa([[(r * sx * cos(v), r * sy * sin(v), h) for r, h in (P if P[-1][0] else [*P[:-1], (2e-4, P[-1][1])])] for v in V], "sgraf", lambda u, w: (lambda r, v: ((a + c) / 2 + .48 * (c - a) * r / R1 * cos(v), (b + d) / 2 + .48 * (d - b) * r / R1 * sin(v)))(P[round(w * m)][0], 2 * pi * u))


# konditoriet
def bulle(x, y, z, r=.045):
    """Kanelbulle: snurra med pärlsocker."""
    with at(x, y, z, rz=rnd() * 360): kupol(0, 0, 0, [(r * .84, 0), (r * .98, r * .22), (r, r * .42), (r * .88, r * .66), (r * .60, r * .80), (r * .55, r * .76), (r * .28, r * .90), (0, r * .93)], "t_bulle", 0, 16, 1 + .05 * rnd(), 1 - .05 * rnd())


def tarta(x, y, z, r=.105, bit=True):
    """Prinsesstårta: grön marsipankupol, rosa ros, florsocker, en bit uttagen."""
    with at(x, y, z):
        svarv([(r + .03, 0), (r + .035, .004), (.0, .005)], K_ + "creme", 26, 50, tat=False); kupol(0, 0, 0, [(r, .005), (r * 1.01, .035), (r * .97, .056), (r * .86, .074), (r * .66, .087), (r * .38, .094), (0, .097)], "t_marsipan", 40, 30)
        for k in range(5): v = k * 1.256; klump(.014 * cos(v), .014 * sin(v), .102, .012, .012, .009, K_ + "rosa", 0, 1)
        klump(0, 0, .106, .010, .010, .010, K_ + "rosa", 0, 1); [klump(r * .985 * cos(v), r * .985 * sin(v), .010, .012, .012, .008, K_ + "creme", 0, 1) for v in (i * 2 * pi / 16 for i in range(16 if form.LOD == 0 else 0))]


def dammsugare(x, y, z, rz=0):
    with at(x, y, z, rz=rz): ror([(-.032, 0, .012), (.032, 0, .012)], .012, K_ + "gron", 10); [ror([(s * .030, 0, .012), (s * .040, 0, .012)], .0125, K_ + "brun", 10) for s in (-1, 1)]


def fat(x, y, z, w=.30, d=.22): lada(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + .008, RF, .003)


def disk():
    """Konditoridisk 2,4 m: panelad front, glasmonter med bakverk på två plan, kassa, kaka på fot, prislappar. Kunderna står på +y-sidan."""
    W, D = 2.4, .72
    lada(-W / 2, W / 2, 0, D - .03, .08, .88, "port_gron", .004); lada(-W / 2 + .02, W / 2 - .02, .03, D - .07, 0, .08, K_ + "svart", 0)
    for i in range(6): a = -W / 2 + .03 + i * .391; lada(a, a + .385, D - .031, D - .012, .12, .84, "port_gron", .004), lada(a + .05, a + .335, D - .013, D - .004, .18, .78, "port_gron", .006)
    lada(-W / 2 - .01, W / 2 + .01, -.02, D + .02, .88, .915, BJ, .008, adr=0)
    x0, x1 = -.55, 1.15                                                                              # montern
    for x in (x0, x1): lada(x - .012, x + .012, .06, .60, .915, .94, RF, .002); ror([(x, .07, .93), (x, .07, 1.35), (x, .42, 1.35), (x, .59, 1.12), (x, .59, .93)], .008, RF, 8, .04); P = [(x, .07, .93), (x, .59, .93), (x, .59, 1.12), (x, .42, 1.35), (x, .07, 1.35)]; [ruta(P if s > 0 else P[::-1], [(p[1], p[2]) for p in (P if s > 0 else P[::-1])], "glas", (s, 0, 0)) for s in ((1,) if x > 0 else (-1,))]
    for q in (((x0, .59, .93), (x1, .59, .93), (x1, .59, 1.12), (x0, .59, 1.12)), ((x0, .59, 1.12), (x1, .59, 1.12), (x1, .42, 1.35), (x0, .42, 1.35)), ((x0, .42, 1.35), (x1, .42, 1.35), (x1, .07, 1.35), (x0, .07, 1.35))):
        N = (Vector(q[1]) - Vector(q[0])).cross(Vector(q[2]) - Vector(q[0])).normalized(); N = N if N.y + N.z > 0 else -N
        ruta(list(q), [(0, 0), (1, 0), (1, 1), (0, 1)], "glas", tuple(N))
    [ror([(x0, y, z), (x1, y, z)], .007, RF, 8) for y, z in ((.59, .93), (.59, 1.12), (.42, 1.35), (.07, 1.35))]; lada(x0 + .01, x1 - .01, .10, .40, 1.135, 1.143, "glas", 0), lada(x0 + .01, x1 - .01, .08, .575, .915, .925, RF, .001)
    fat(-.36, .34, .926), fat(.0, .34, .926), fat(.36, .34, .926)
    [bulle(-.36 + (i % 3 - 1) * .092, .34 + (i // 3 - .5) * .095, .935) for i in range(6)]; [dammsugare(.0 + (i % 3 - 1) * .09, .28 + (i // 3) * .036, .935, (rnd() - .5) * 14) for i in range(12)]; [kupol(.36 + (i % 3 - 1) * .092, .34 + (i // 3 - .5) * .095, .935, [(.028, 0), (.043, .012), (.042, .030), (.028, .045), (0, .050)], "t_brod", i * 70, 14, 1.12, .92) for i in range(5)]
    tarta(.72, .35, .926), tarta(.98, .33, .926, .10)
    [klump(-.42 + i % 4 * .062, .20 + i // 4 * .062, 1.166, .024, .024, .023, K_ + "brun", .002, 2) for i in range(11)]
    for i in range(7): x = -.10 + i % 4 * .085; y = .20 + i // 4 * .09; svarv([(.026, 0), (.036, .022), (.033, .026), (0, .025)], K_ + "orange", 14, 40, x=x, y=y, z=1.144); svarv([(.030, 0), (0, .002)], K_ + "creme", 12, x=x, y=y, z=1.170, tat=False)
    for i in range(5): x = .42 + i * .14; lada(x - .045, x + .045, .18, .26, 1.144, 1.186, K_ + "creme", .004), lada(x - .046, x + .046, .179, .261, 1.186, 1.192, K_ + "rosa", .002), klump(x, .22, 1.200, .010, .010, .010, K_ + "rod", 0, 1)
    for i, (n, x, z) in enumerate(((1, -.36, .926), (3, .0, .926), (6, .36, .926), (2, .85, .926), (7, -.33, 1.144), (4, .03, 1.144), (5, .70, 1.144))):
        with at(x, .545 if z < 1 else .385, z, rx=14): lada(-.042, .042, 0, .0015, 0, .050, K_ + "creme", 0); bild(f"pris{n}", 0, .0042, .026, .080, .045, "sgraf")
    with at(-.90, .30, .915):                                                                         # kassa, vänd mot personalen
        lada(-.20, .20, -.20, .20, 0, .09, K_ + "ljusgra", .008); lada(-.18, .18, -.12, .18, .09, .16, K_ + "morkgra", .012)
        with at(0, .04, .16, rx=28): lada(-.15, .15, -.015, .015, .0, .19, K_ + "morkgra", .008)
        with at(0, .17, .16): lada(-.07, .07, -.01, .01, 0, .16, K_ + "morkgra", .005)
    with at(-.90, .60, .915): svarv([(.055, 0), (.060, .03), (.052, .03), (.045, .008), (0, .008)], K_ + "bla", 16, tat=False)
    with at(-1.10, .62, .915): svarv([(.03, 0), (.045, .02), (.045, .10), (.028, .14)], K_ + "creme", 16); [ror([(0, 0, .12), ((k - 2) * .016, (k % 2) * .02, .26)], .002, K_ + "gron", 4) for k in range(5)]; [klump((k - 2) * .017, (k % 2) * .021, .27, .016, .016, .012, K_ + ("rod", "gul", "rosa")[k % 3], 0, 1) for k in range(5)]
    kol(-W / 2, W / 2, 0, D, 0, .915, "wood"), kol(x0, x1, .06, .60, .915, 1.35, "glass" if "glass" in form.GM else "metal")


def limpa(x, y, z, L=.27, r=.055, rz=0, f="brun"):
    with at(x, y, z, rz=rz): loft_x([(-L / 2, r * .25), (-L * .42, r * .75), (-L * .2, r), (L * .2, r), (L * .42, r * .75), (L / 2, r * .25)], r, f)


def loft_x(S, r, f):
    n = form.nn(16, 6); L = S[-1][0]; X = [-cos(pi * i / form.nn(10, 5)) for i in range(form.nn(10, 5) + 1)]; a, b, c, d = form.R[{"brun": "t_rag"}.get(f, "t_brod")]
    A = [[(L * u, r * 1.05 * max(0, 1 - abs(u) ** 2.8) ** .5 * cos(2 * pi * i / n - pi / 2), max(0, r * .70 + r * .84 * max(0, 1 - abs(u) ** 2.8) ** .5 * sin(2 * pi * i / n - pi / 2)) * max(.25, 1 - abs(u) ** 6)) for u in X] for i in range(n + 1)]
    B.remsa(A, "sgraf", lambda u, v: (a + (c - a) * (.5 + .5 * X[round(v * (len(X) - 1))]), b + (d - b) * u), True)


def brodhylla():
    """Brödhylla bakom disken: lutande hyllplan med limpor, frallor i korgar, kakburkar överst."""
    W = 1.9; [lada(x - .015, x + .015, 0, .38, 0, 2.0, BJ, .004, adr=2) for x in (-W / 2, 0, W / 2)]; [lada(a, b, .006, .0092, .845, 1.978, BJ, 0, adr=0) for a, b in ((-W / 2 + .004, -.004), (.004, W / 2 - .004))]; lada(-W / 2 + .003, W / 2 - .003, .006, .37, .08, .82, "port_gron", .004); B.skapluckor(-W / 2, W / 2, 4, .371, .10, .81, "port_gron"); lada(-W / 2 - .01, W / 2 + .01, 0, .42, .82, .85, BJ, .006, adr=0)
    for z in (1.12, 1.44, 1.76):
        with at(0, 0, z, rx=0): lada(-W / 2 + .012, -.012, .01, .36, 0, .018, BJ, .003, adr=0), lada(.012, W / 2 - .012, .01, .36, 0, .018, BJ, .003, adr=0), ror([(-W / 2, .355, .055), (W / 2, .355, .055)], .006, G_, 8)
    for i in range(6): limpa(-.80 + i * .145, .19, 1.138, .27, .052, 90 + (rnd() - .5) * 8, ("brun", "orange")[i % 2] if i % 3 else "brun")
    for i in range(5): limpa(.13 + i * .165, .19, 1.138, .24, .060, 90 + (rnd() - .5) * 10, "brun")
    for kx in (-.72, -.27):
        svarv([(.14, 0), (.185, .10), (.190, .10), (.146, .006), (0, .006)], "bjork", 18, 50, x=kx, y=.19, z=1.458, tat=False); [kupol(kx + R_k * cos(k * 1.05 + o), .19 + R_k * sin(k * 1.05 + o), zz, [(.030, 0), (.046, .014), (.045, .032), (.030, .048), (0, .054)], "t_brod", k * 50, 12, 1.12, .92) for R_k, zz, o, N_ in ((.112, 1.520, 0, 6), (.045, 1.548, .5, 4)) for k in range(N_)]
    for i in range(4): limpa(.20 + i * .19, .19, 1.458, .30, .050, 90 + (rnd() - .5) * 8, "orange" if i % 2 else "brun")
    for i in range(6): x = -.82 + i * .30; f = ("rod", "creme", "bla", "gron", "creme", "gul")[i]; cyl(x, .18, 1.778, 1.93, .075, K_ + f, 20, .004), cyl(x, .18, 1.93, 1.945, .078, RF, 20)
    [(tavla_s(f"pris{n}", x, .362, z, .085, .048)) for n, x, z in ((8, -.45, 1.128), (8, .48, 1.128), (6, -.50, 1.448), (8, .50, 1.448))]
    kol(-W / 2, W / 2, 0, .38, 0, 2.0, "wood")


def tavla_s(n, x, y, z, w, h): lada(x - w / 2, x + w / 2, y, y + .002, z - h / 2, z + h / 2, K_ + "creme", 0); bild(n, x, y + .0035, z, w, h, "sgraf")


def meny(): lada(-.80, .80, 0, .022, -.50, .50, BJ, .005); bild("meny", 0, .0245, 0, 1.52, .9456, "sgraf")


def kafebord(n=0):
    """Runt cafébord med marmorerad skiva på gjutjärnsfot: kaffe, bulle på assiett, blomma."""
    cyl(0, 0, .705, .73, .34, K_ + "creme", 44, .006); svarv([(.338, .7035), (.347, .705), (.348, .712), (.348, .726), (.345, .7315), (.338, .732)], RF, 44, 50, tat=False); ror([(0, 0, .05), (0, 0, .71)], .028, S_, 12); [ror([(0, 0, .16), (.12 * cos(v), .12 * sin(v), .07), (.27 * cos(v), .27 * sin(v), .012)], .016, S_, 8, .08) for v in (.4, .4 + 2.094, .4 + 4.189)]
    for i in range(2 if n % 2 == 0 else 1): s = 1 - 2 * i; B.mugg(.16 * s, .10 * s, .7315, "creme", 40 + 180 * i, 1, True); svarv([(.05, 0), (.085, .010), (.087, .013), (.05, .004), (0, .004)], K_ + "creme", 22, 50, x=.03 * s, y=.20 * s, z=.731, tat=False); bulle(.03 * s, .20 * s, .736) if (n + i) % 2 == 0 else tartbit(.03 * s, .20 * s, .736)
    svarv([(.020, 0), (.028, .012), (.031, .032), (.029, .055), (.020, .076), (.0165, .086), (.019, .093), (.016, .090)], K_ + "bla", 20, 60, x=-.05, y=-.02, z=.731); [ror([(-.05, -.02, .80), (-.05 + (k - 1) * .02, -.02 + (k % 2) * .015, .90)], .0016, K_ + "gron", 4) for k in range(3)]; [klump(-.05 + (k - 1) * .021, -.02 + (k % 2) * .016, .905, .013, .013, .009, K_ + ("rod", "gul", "rod")[k], .0015, 2) for k in range(3)]
    kol(-.30, .30, -.30, .30, .70, .733, "wood"), kol(-.08, .08, -.08, .08, 0, .70, "metal")


def tartbit(x, y, z):
    with at(x, y, z, rz=30): platta([(0, 0), (.095, -.03), (.10, 0), (.095, .03)], 0, .055, K_ + "creme", .003); platta([(-.001, 0), (.096, -.031), (.102, 0), (.096, .031)], .055, .066, K_ + "gron", .003); platta([(.004, -.001), (.0965, -.0312), (.0965, .0312), (.004, .001)], .022, .026, K_ + "rod", 0)


def kafestol():
    """Böjträstol: rund sits, böjd rygg."""
    f = "port_brun"; svarv([(.19, .435), (.205, .445), (.205, .462), (.17, .468), (0, .460)], f, 28, 50); [ror([(.15 * cos(v), .15 * sin(v), .44), (.185 * cos(v), .185 * sin(v), 0)], .015, f, 10, r1=.012) for v in (.7, 2.44)]
    ror([(-.155, -.215, 0), (-.135, -.165, .44), (-.165, -.225, .80), (-.09, -.265, .90), (.09, -.265, .90), (.165, -.225, .80), (.135, -.165, .44), (.155, -.215, 0)], .0145, f, 12, .10); ror([(-.085, -.185, .46), (-.10, -.225, .70), (0, -.245, .80), (.10, -.225, .70), (.085, -.185, .46)], .011, f, 10, .09)
    n = 20; ror([(.155 * cos(2 * pi * i / n), .155 * sin(2 * pi * i / n), .24) for i in range(n + 1)], .009, f, 8); kol(-.2, .2, -.2, .2, 0, .465), kol(-.18, .18, -.28, -.19, .465, .91)


INNE = {"Rummen_B": (rum, "b"), "Rummen_K": (rum, "k"), "Trasmatta_Bla": (B.trasmatta, "t_trasa_bla", 2.0, 1.32, "sgraf"), "Trasmatta_Rod": (B.trasmatta, "t_trasa_rod", 2.0, 1.32, "sgraf"), "Soffa_Rod": (B.soffa, 1.95, "t_soffrod", "sgraf"), "Soffa_Gron": (B.soffa, 1.95, "t_soffgron", "sgraf"), "Kakelugn": (kakelugn,), "Lampa_Skarm": (tak_lampa, "skarm"), "Lampa_Klot": (tak_lampa, "klot"), "Spis": (spis,), "Pinnstol": (pinnstol,), "Pinnstol_Rod": (pinnstol, "farg:rod"), "Koksbord": (koksbord,), "Bokhylla": (bokhylla,), "Byra": (byra,), "Sang": (sang,), "Golvlampa": (golvlampa,), "Hatthylla": (hatthylla,),
        "Gardin_170_Ros": (gardin_par, 1.70, 1.42, "t_ros", .10), "Gardin_170_Rutig": (gardin_par, 1.70, 1.42, "t_rutig", .10), "Gardin_170_Blad": (gardin_par, 1.70, 1.42, "t_blad", .10), "Gardin_170_Rand": (gardin_par, 1.70, 1.42, "t_rand", .10), "Gardin_195_Rutig": (gardin_par, 1.95, 1.42, "t_rutig", .10), "Gardin_195_Blad": (gardin_par, 1.95, 1.42, "t_blad", .10), "Gardin_195_Ros": (gardin_par, 1.95, 1.42, "t_ros", .10),
        "Disk": (disk,), "Brodhylla": (brodhylla,), "Meny": (meny,), "Kafebord_01": (kafebord, 0), "Kafebord_02": (kafebord, 1), "Kafestol": (kafestol,)}
