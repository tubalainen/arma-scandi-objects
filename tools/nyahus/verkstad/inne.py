"""Verkstädernas inredning. y = 0 är väggen eller föremålets mitt, framsidan mot +y, z = 0 golvet (väggsaker: mitten)."""
import importlib.util, sys
from pathlib import Path
from form import *  # noqa: F401,F403
import form, patina
import ute as vu
_n = importlib.util.spec_from_file_location("nat_ute", Path(__file__).resolve().parents[1] / "nat/ute.py"); sys.modules["ute"] = importlib.util.module_from_spec(_n); _n.loader.exec_module(sys.modules["ute"])
_s = importlib.util.spec_from_file_location("nat_inne", Path(__file__).resolve().parents[1] / "nat/inne.py"); ni = importlib.util.module_from_spec(_s); _s.loader.exec_module(ni); sys.modules["ute"] = vu; bi = ni.bi
S_, K_, BJ, G_, ST = "platsvart", "farg:", "bjork", "vgraf", "stal"
matt, dack = vu.matt, vu.dack
NAMN = {"M": "Workshop_01_Main", "G": "Workshop_01_Garage", "W": "Workshop_02"}


def klad(namn, slots, mat, z0, z1, e, bara=None):
    """Målat fält som följer spelets egna innerväggar, med hålen kvar."""
    T, N, A, S, _ = patina.las(namn)
    for t, n, s in zip(T, N, S):
        if s not in slots or abs(n[1]) > .2 or t[:, 1].max() < z0 or t[:, 1].min() > z1 or bara and not bara(t.mean(0), n): continue
        Q = patina._band(t, z0, z1)
        if len(Q) > 2: patina.lagg(Q, (lambda p: (p[2], p[1])) if abs(n[0]) > .7 else (lambda p: (p[0], p[1])), mat, n, e)


VM = (("s", 3.2, -.63, 5.53, ((1.73, 3.15, 0, 2.64),)), ("v", 5.53, -1.24, 3.2, ()), ("n", -1.24, -.63, 5.53, ((-.09, 1.61, 1.22, 2.65), (2.17, 4.92, 0, 2.64))), ("o", -.63, -1.24, 3.2, ((.36, 1.77, 0, 2.64),)),
      ("s", 3.2, -5.5, -1.05, ((-3.71, -2.0, 1.22, 2.64),)), ("v", -1.05, -3.24, 3.2, ((.36, 1.77, 0, 2.64),)), ("n", -3.24, -5.5, -1.05, ()), ("o", -5.5, -3.24, 3.2, ((-2.24, -.82, 0, 2.64), (.06, .77, 1.94, 2.67))))   # verkstans väggar inåt, med öppningar


def rum(k):
    """Oljefärg på nederdelen av väggarna med en smal list i överkant, kontoret får plastmatta. Verkstan får hel puts över spelets flagnade väggar."""
    n = NAMN[k]; s = ("workshop02_interior",) if k == "W" else ("Workshop_01_int_walls",); g = .5 if k == "W" else .19; f = "vbrost2" if k == "W" else "vbrost"
    if k != "M": klad(n, s, f, g, g + 1.25, .004); klad(n, s, S_, g + 1.25, g + 1.275, .0045); klad(n, s, "vgolvm", g, g + .085, .0060); return
    for r, pl, a, b, h in VM:
        [vu.slatt(r, pl, a, b, z0, z1, m, h, e) for z0, z1, m, e in ((g, g + 1.25, f, .004), (g + 1.25, 3.17, "vinne", .004), (g + 1.25, g + 1.275, S_, .0062), (g, g + .085, "vgolvm", .0062))]
        for q in h: q[2] == 0 and q[1] - q[0] < 2 and vu.foder(r, pl, q[0], q[1], g, q[3], "vslat", w=.07, ut=.018, inat=.13, dorr=True)
    ruta([(-1.05, -3.24, .1945), (-5.5, -3.24, .1945), (-5.5, 3.2, .1945), (-1.05, 3.2, .1945)], [(-1.05, -3.24), (-5.5, -3.24), (-5.5, 3.2), (-1.05, 3.2)], "golv_gra", (0, 0, 1))


def blad(n, w, y=.0, k="farg:creme"): h = matt(n, w); lada(-w / 2, w / 2, y - .008, y + .0095, -h / 2, h / 2, k, 0); bild(n, 0, y + .0115, 0, w, h, G_)   # putsen är ojämn: baksidan går in, bilden ligger en centimeter ut
def tavla_(n, w): h = matt(n, w); lada(-w / 2 - .02, w / 2 + .02, 0, .016, -h / 2 - .02, h / 2 + .02, S_, .003); bild(n, 0, .0185, 0, w, h, G_)
def platar(): [(lada(x - .262, x + .262, .0, .004, z - .059, z + .059, ST, .001), bild(n, x, .0065, z, .52, .1156, G_)) for n, x, z in (("r_1", -.03, .09), ("r_2", .02, -.06))]


def dackstall(L=1.9, n=6, fas=0):
    """Däckställ av rör i två plan med hjul på fälg, några utan."""
    D = .46
    for x in (-L / 2, L / 2):
        for y in (.05, D): ror([(x, y, 0), (x, y, 1.72)], .017, "vbla", 10)
        for z in (.12, .98, 1.70): ror([(x, .05, z), (x, D, z)], .013, "vbla", 8)
        for y in (.05, D): cyl(x, y, 0, .012, .032, S_, 12)
    for z in (.16, 1.02):
        for y in (.12, D - .10): ror([(-L / 2, y, z), (L / 2, y, z)], .015, "vbla", 10)
        x = -L / 2 + .13
        for i in range(n + 2):
            b = (.175, .19, .205)[(i * 2 + fas) % 3]; r = (.30, .315, .325)[(i + fas) % 3]
            if x + b > L / 2 - .02 or (i * 5 + fas + int(z)) % 9 == 7: x += b + .03; continue
            zc = z + .010 + math.sqrt(max(0, r * r - ((D - .22) / 2) ** 2)); lut = 3 * sin(i * 2.1 + fas)
            with at(x + b / 2, (.12 + D - .10) / 2, zc, rz=lut, ry=90):
                with at(0, 0, -b / 2, rz=i * 47): dack(r, b, ("rostfri", "vmotor", "rostfri", None)[(i + fas + int(z * 2)) % 4])
            x += b + .025
    kol(-L / 2, L / 2, .0, D + .06, 0, 1.72, "metal")


def dacklappar(rad, L=1.9, n=6, fas=0):
    """Lappar med plats och kund under varje hjul, och ställets skylt överst. Samma lägen som i dackstall."""
    D = .46; h = matt("hylla_" + rad, .30); lada(-.155, .155, D + .010, D + .020, 1.71 - h, 1.72, K_ + "creme", .001); bild("hylla_" + rad, 0, D + .0225, 1.715 - h / 2, .30, h, G_); j = 0
    for z in (.16, 1.02):
        x = -L / 2 + .13
        for i in range(n + 2):
            b = (.175, .19, .205)[(i * 2 + fas) % 3]
            if x + b > L / 2 - .02 or (i * 5 + fas + int(z)) % 9 == 7: x += b + .03; continue
            k = f"lapp_{rad}{j}"; j += 1; w = .125; hh = matt(k, w)
            with at(x + b / 2, D - .078, z - .012 - hh / 2, ry=2.5 * sin(i * 3.1 + z * 5)): lada(-w / 2, w / 2, -.0012, .0012, -hh / 2, hh / 2 + .012, K_ + "creme", 0); bild(k, 0, .0030, 0, w, hh, G_); cyl_nal2(0, hh / 2 + .006)
            x += b + .025


def cyl_nal2(x, z):
    if form.LOD == 0: lada(x - .004, x + .004, -.018, .0055, z - .004, z + .004, S_, 0)


def flaska(x, y, z, f, h=.24, r=.045, rz=0):
    with at(x, y, z, rz=rz): svarv([(r * .9, 0), (r, .008), (r, h * .72), (r * .55, h * .86), (r * .36, h * .90), (r * .36, h * .94)], K_ + f, 14, 50); cyl(0, 0, h * .93, h, r * .42, S_, 12)


def dunk(x, y, z, n, f, rz=0, w=.15, h=.24, d=.085):
    """Fyraliters dunk med handtag och etikett."""
    with at(x, y, z, rz=rz):
        lada(-w / 2, w / 2, -d / 2, d / 2, 0, h * .80, K_ + f, .012); lada(-w * .18, w * .46, -d * .3, d * .3, h * .79, h * .86, K_ + f, .008); cyl(-w * .28, 0, h * .78, h * .95, .020, S_, 12); ror([(w * .38, 0, h * .82), (w * .38, 0, h * .99), (-w * .06, 0, h * .99), (-w * .06, 0, h * .84)], .010, K_ + f, 8, .02); H_ = matt(n, w * .74); bild(n, 0, d / 2 + .0025, h * .40, w * .74, H_, G_)


def burk(x, y, z, n, f, r=.055, h=.15, rz=0):
    with at(x, y, z, rz=rz):
        cyl(0, 0, 0, h, r, K_ + f, 20, .003); svarv([(r + .002, h - .006), (r + .003, h + .002), (r - .004, h + .004), (r - .008, h - .002), (0, h - .002)], ST, 20, 40); a, b, c, d = form.R[n]
        N_ = form.nn(8, 4); W_ = 1.35; H_ = min(h * .8, r * 2 * sin(W_ / 2) * (d - b) / (c - a))
        for i in range(N_): u, v = i / N_, (i + 1) / N_; p, q = [(W_ * (t - .5)) for t in (u, v)]; P = [((r + .002) * sin(-t), (r + .002) * cos(t), z_) for t, z_ in ((p, h * .45 - H_ / 2), (q, h * .45 - H_ / 2), (q, h * .45 + H_ / 2), (p, h * .45 + H_ / 2))]; ruta(P, [(a + (c - a) * u, b), (a + (c - a) * v, b), (a + (c - a) * v, d), (a + (c - a) * u, d)], G_, (0, 1, 0))


def batteri(x, y, z, rz, n):
    """Bilbatteri: svart låda med fot, lock, cellpluggar, poler och bärhandtag."""
    with at(x, y, z, rz=rz):
        lada(-.100, .100, -.082, .082, 0, .020, S_, .004); lada(-.096, .096, -.078, .078, .018, .150, S_, .007); lada(-.100, .100, -.082, .082, .148, .172, "vmotor" if n else S_, .005); lada(-.085, .085, .012, .058, .170, .178, S_, .003)
        for i in range(6): cyl(-.070 + .028 * i, .035, .176, .183, .010, K_ + "gul" if n is None else S_, 12, .001)
        for s in (-1, 1): svarv([(.014, .168), (.013, .174), (.0095, .176), (.0085, .194), (0, .194)], ST, 14, 35, s * .072, -.045)
        ror([(-.092, -.020, .172), (-.075, -.022, .200), (.075, -.022, .200), (.092, -.020, .172)], .005, S_, 6, .02)
        if n: bild(n, 0, .0805, .085, .085, matt(n, .085), G_)


def oljehylla():
    """Plåthylla med oljor, burkar, trasor och reservdelar i lådor."""
    L, D = 1.05, .36
    for x in (-L / 2, L / 2):
        for y in (.02, D): lada(x - .016, x + .016, y - .016, y + .016, 0, 1.90, "vmotor", .002, adr=2)
    Z = (.12, .56, 1.0, 1.44, 1.86)
    for z in Z: lada(-L / 2 + .012, L / 2 - .012, .008, D + .010, z - .022, z, "vmotor", .003, adr=0)
    E_ = (("e_motor", "rod"), ("e_spolar", "bla"), ("e_kylar", "gron"), ("e_motor", "svart"))
    for i in range(5): n, f = E_[(i * 3) % 4]; dunk(-.40 + i * .19, .22 + .02 * (i % 2), Z[2], n, f, rz=6 * sin(i * 2.3))
    for i in range(6): n, f = (("e_fett", "gul"), ("e_motor", "rod"), ("e_kylar", "gron"))[(i * 2) % 3]; burk(-.42 + i * .145, .21 + .03 * (i % 2), Z[3], n, f, rz=17 * sin(i * 1.9), h=.13 + .03 * (i % 2))
    for i in range(4): flaska(-.40 + i * .115, .20 + .03 * (i % 2), Z[1], ("svart", "bla", "gul", "svart")[i], .22 + .03 * (i % 3))
    batteri(.16, .19, Z[1], 4, "e_batteri"); batteri(.385, .20, Z[1], -7, None)
    for i, (x, w, f) in enumerate(((-.32, .30, "brun"), (.05, .34, "creme"), (.36, .22, "brun"))):
        with at(x, .19, Z[0], rz=4 * (i - 1)): lada(-w / 2, w / 2, -.13, .13, 0, .20 + .05 * (i % 2), K_ + f, .004)
    lada(-.45, -.10, .07, .32, Z[4], Z[4] + .15, K_ + "brun", .004); [cyl(.12 + .16 * i, .18, Z[4], Z[4] + .16, .062, K_ + ("rod", "bla")[i], 18, .004) for i in range(2)]
    kol(-L / 2, L / 2, 0, D + .02, 0, 1.9, "metal")


def lagersaker():
    """Reservdelar på förrådets hylla: kartonger, kilremmar, avgasrör, strålkastare och burkar. x = 0 hyllans mitt."""
    H = (0.472, 0.945, 1.454, 1.93)
    for x, w, h, k, f in ((-.95, .42, .26, 0, "brun"), (-.48, .36, .20, 0, "creme"), (.52, .46, .30, 0, "brun"), (.98, .34, .22, 0, "brun"), (-.90, .34, .24, 1, "creme"), (.88, .40, .27, 1, "brun"), (.42, .30, .16, 1, "creme"), (-.20, .44, .24, 2, "brun"), (.95, .36, .18, 2, "creme"), (-.80, .50, .20, 3, "brun")):
        with at(x, .36 + .03 * sin(x * 9), H[k] + .001, rz=6 * sin(x * 13)): lada(-w / 2, w / 2, -.19, .19, 0, h, K_ + f, .004); lada(-.03, .03, -.1945, .1945, .014, h + .0040, K_ + ("gul" if f == "brun" else "brun"), 0); lada(-w * .42, -w * .12, .185, .1965, h * .35, h * .70, K_ + "creme", 0)
    for i in range(3): ror([(-.30 + .02 * i, .16 + .12 * i, H[1] + .035), (.14, .18 + .12 * i, H[1] + .035), (.26, .22 + .11 * i, H[1] + .05)], .030, (ST, "vmotor", K_ + "brun")[i], 14, .06)
    for i in range(4): burk(-.95 + .145 * i, .42 + .03 * (i % 2), H[2] + .001, ("e_fett", "e_motor", "e_kylar", "e_fett")[i], ("gul", "rod", "gron", "gul")[i], rz=20 * sin(i * 3.), h=.15)
    for i in range(3): dunk(.32 + .19 * i, .40, H[2] + .001, ("e_spolar", "e_motor", "e_motor")[i], ("bla", "svart", "rod")[i], rz=5 - 6 * i)
    for x, k in ((.30, 3), (.62, 3)):
        with at(x, .38, H[k] + .012, rz=x * 90): svarv([(.0, 0), (.10, 0), (.125, .05), (.13, .075), (.125, .08), (0, .092)], "rostfri", 26, 40)
    for i in range(4): svarv([(.10 + .012 * i, .002 + .011 * i), (.108 + .012 * i, .002 + .011 * i), (.108 + .012 * i, .012 + .011 * i), (.10 + .012 * i, .012 + .011 * i), (.10 + .012 * i, .002 + .011 * i)], "gummi", 26, 40, x=.95 + .01 * i, y=.36, z=H[3], tat=False)


def oljefat():
    """Tvåhundralitersfat med handpump, dropptråg och tratt."""
    R_ = .29; svarv([(0, 0), (R_ - .02, 0), (R_, .012), (R_, .28), (R_ + .012, .295), (R_, .31), (R_, .57), (R_ + .012, .585), (R_, .60), (R_, .868), (R_ - .008, .88), (R_ - .022, .872), (R_ - .024, .855), (0, .855)], "vbla", 32, 35, z=.05); lada(-.36, .36, -.36, .36, 0, .05, "vmotor", .008)
    cyl(.14, 0, .90, .935, .030, S_, 14); ror([(.14, 0, .92), (.14, 0, 1.32)], .018, ST, 12); lada(.10, .18, -.04, .04, 1.28, 1.40, "vrodm", .010); ror([(.14, .0, 1.34), (.14, .16, 1.34), (.14, .21, 1.24)], .013, ST, 10, .04); ror([(.14, 0, 1.36), (.02, 0, 1.50), (-.13, 0, 1.44)], .011, S_, 8, .03); bild("e_motor", 0, R_ + .006, .52, .22, matt("e_motor", .22), G_)
    with at(-.13, .06, .905, rx=8): svarv([(.012, 0), (.014, .05), (.075, .12), (.080, .135), (.070, .12), (.008, .05)], K_ + "rod", 18, 40, tat=False)
    kol(-.30, .30, -.30, .30, 0, .93, "metal")


def _skruv(x, y, z, r=.007, h=.006, ax="z", s=1, m=ST):
    """Sexkantskruv med bricka."""
    if form.LOD: return
    with at(x, y, z, **{"z": dict(rx=0 if s > 0 else 180), "x": dict(ry=90 * s), "y": dict(rx=-90 * s)}[ax]): svarv([(r, -.002), (r, h * .8), (r * .8, h)], m, 6, 30)


def _tvar(P, y0, y1, mat, f=.004):
    """Kontur i (x, z), utdragen längs y."""
    with at(rz=90): profil([(-x, z) for x, z in P], y0, y1, mat, f)


def _skiva(x, y, z, r, mat, h=.024):
    """Remskiva med spår, nav och mittskruv, axeln längs y framåt."""
    with at(x, y, z, rx=-90): svarv([(0, 0), (r * .30, 0), (r * .36, .006), (r - .014, .006), (r - .004, 0), (r, .002), (r, .005), (r - .010, .010), (r - .010, .013), (r, .018), (r, .021), (r - .004, h), (r - .014, .016), (r * .40, .013), (r * .30, .022), (r * .16, .024), (0, .024)], mat, 26, 30)
    _skruv(x, y + .023, z, .009, .008, "y")
    if form.LOD == 0:
        for i in range(4): a = pi / 4 + i * pi / 2; _skruv(x + r * .56 * cos(a), y + .012, z + r * .56 * sin(a), .0045, .004, "y") if r > .045 else None


def _rem(C, y0, y1, t=.007):
    """Kilrem runt skivorna C = [(x, z, r)...]: det konvexa höljet, med tjocklek."""
    n = nn(28, 12); P = sorted({(round(x + r * cos(2 * pi * i / n), 5), round(z + r * sin(2 * pi * i / n), 5)) for x, z, r in C for i in range(n)})
    def halva(P):
        H = []
        for p in P:
            while len(H) > 1 and (H[-1][0] - H[-2][0]) * (p[1] - H[-2][1]) - (H[-1][1] - H[-2][1]) * (p[0] - H[-2][0]) <= 0: H.pop()
            H.append(p)
        return H[:-1]
    H = halva(P) + halva(P[::-1]); cx, cz = (sum(p[i] for p in H) / len(H) for i in (0, 1)); N = []
    for i, p in enumerate(H): a, b = H[i - 1], H[(i + 1) % len(H)]; d = (b[1] - a[1], a[0] - b[0]); L = math.hypot(*d); N.append((p[0] - d[0] / L * t, p[1] - d[1] / L * t))
    u = 0
    for i in range(len(H)):
        j = (i + 1) % len(H); L = math.dist(H[i], H[j]); m = ((H[i][0] + H[j][0]) / 2, (H[i][1] + H[j][1]) / 2); n_ = (H[j][1] - H[i][1], 0, H[i][0] - H[j][0]); k = [(u, 0), (u + L, 0), (u + L, .02), (u, .02)]; u += L
        ruta([(H[i][0], y0, H[i][1]), (H[j][0], y0, H[j][1]), (H[j][0], y1, H[j][1]), (H[i][0], y1, H[i][1])], k, "gummi", n_); ruta([(N[i][0], y0, N[i][1]), (N[j][0], y0, N[j][1]), (N[j][0], y1, N[j][1]), (N[i][0], y1, N[i][1])], k, "gummi", tuple(-v for v in n_))
        for y, s in ((y0, -1), (y1, 1)): ruta([(H[i][0], y, H[i][1]), (H[j][0], y, H[j][1]), (N[j][0], y, N[j][1]), (N[i][0], y, N[i][1])], k, "gummi", (0, s, 0))


def motorbock():
    """Fyrcylindrig bilmotor på rullbock, med droppfat under. Vevaxeln längs y, remmarna framåt (+y), avgassidan mot -x."""
    CY = [-.145 + .11 * i for i in range(4)]
    # bocken: rör, ledad infästning, snedstag och länkhjul
    for s in (-1, 1):
        lada(s * .30 - .025, s * .30 + .025, -.42, .40, .105, .155, "vrodm", .006); lada(s * .30 - .027, s * .30 + .027, .398, .406, .103, .157, S_, .003); ror([(s * .285, -.375, .15), (s * .03, -.385, .52)], .014, "vrodm", 10); lada(s * .30 - .035, s * .30 + .035, .30, .37, .099, .105, ST, .001)
        for y in (-.38, .335):
            hjul(s * .30, y, .045, .045, .030, S_, ST); [lada(s * .30 + k * .023 - .002, s * .30 + k * .023 + .002, y - .018, y + .018, .040, .102, ST, .001) for k in (-1, 1)]; _skruv(s * .30 + s * .025, y, .045, .007, .006, "x", s)
    lada(-.30, .30, -.405, -.355, .106, .154, "vrodm", .006); lada(-.032, .032, -.415, -.35, .12, .90, "vrodm", .006); lada(-.075, .075, -.44, -.32, .10, .108, "vrodm", .002)
    with at(0, -.43, .76, rx=-90): svarv([(0, 0), (.046, 0), (.046, .150), (.041, .150), (.041, .004)], "vrodm", 18, 35); cyl(0, 0, .15, .185, .038, ST, 20)
    ror([(-.17, -.425, .76), (.17, -.425, .76)], .010, ST, 10); [klump(s * .17, -.425, .76, .016, .016, .016, S_) for s in (-1, 1)]; _skruv(0, -.35, .809, .008, .02)
    with at(0, -.247, .76, rx=-90): svarv([(0, 0), (.072, 0), (.074, .002), (.074, .010), (0, .010)], "vrodm", 20, 35)
    for i in range(4):
        a = pi / 4 + i * pi / 2; x, z = .118 * cos(a) * .95, .76 + .118 * sin(a) * 1.1; ror([(.050 * cos(a), -.236, .76 + .050 * sin(a)), (x, -.234, z)], .010, "vrodm", 8); ror([(x, -.244, z), (x, -.205, z)], .011, ST, 10); _skruv(x, -.244, z, .009, .008, "y", -1); _skruv(.050 * cos(a), -.246, .76 + .05 * sin(a), .008, .007, "y", -1)
    # blocket: vevhus, vattenmantel runt cylindrarna, ribbor, frostpluggar och skruvrad
    _tvar([(-.112, .582), (-.126, .600), (-.126, .690), (-.092, .742), (-.092, .898), (.092, .898), (.092, .742), (.126, .690), (.126, .600), (.112, .582)], -.200, .238, "bgjut", .007)
    _tvar([(-.140, .575), (-.150, .64), (-.142, .82), (-.112, .885), (.112, .885), (.142, .82), (.150, .64), (.140, .575)], -.205, -.188, "bgjut", .005)                     # svänghjulskåpans fläns
    for s in (-1, 1):
        for i, y in enumerate(CY):
            with at(s * .066, y, 0): svarv([(0, .735), (.040, .737), (.046, .746), (.046, .884), (.042, .896), (0, .897)], "bgjut", 22, 40)
            if i < 3:
                lada(s * .109 - .014, s * .109 + .014, y + .051, y + .059, .592, .725, "bgjut", .003)
                if form.LOD < 2:
                    with at(s * .1105, y + (0 if i else .0), .815, ry=90 * s): svarv([(0, .0005), (.013, .0005), (.0155, .0035), (.0175, .0035), (.0175, -.004)], "brost" if (i + s) % 2 else ST, 18, 35)
        lada(s * .127 - .005, s * .127 + .005, -.185, .232, .652, .660, "bgjut", .003); lada(s * .098 - .007, s * .098 + .007, -.186, .232, .744, .752, "bgjut", .003); lada(s * .124 - .010, s * .124 + .010, -.196, .236, .574, .588, "bgjut", .003)
        for i in range(7): _skruv(s * .126, -.170 + .064 * i, .572, .006, .005, "z", -1)
    lada(.090, .098, .02, .12, .70, .73, "bgjut", .002)
    # oljetråg i pressad plåt, packningar och avtappningsplugg
    lada(-.134, .134, -.196, .236, .5695, .5745, S_, .001); lada(-.130, .130, -.194, .234, .563, .5695, "bmotbla", .001)
    with at(0, 0, 0): profil([(-.186, .565), (.226, .565), (.226, .535), (.200, .520), (.045, .508), (.010, .488), (-.010, .440), (-.030, .428), (-.165, .428), (-.186, .446)], -.106, .106, "bmotbla", .013)
    with at(0, -.187, .455, rx=90): cyl(0, 0, 0, .004, .015, ST, 16); _skruv(0, 0, .003, .009, .009)
    # topplock i lättmetall, topplockspackning, ventilkåpa med flänsar och lock
    lada(-.099, .099, -.198, .236, .8965, .9005, S_, 0); _tvar([(-.097, .900), (-.106, .912), (-.106, .960), (-.088, .986), (.088, .986), (.106, .960), (.106, .912), (.097, .900)], -.196, .234, "balu", .005)
    for y in CY[:3]: lada(-.110, -.096, y + .051, y + .059, .902, .970, "balu", .002); lada(.096, .110, y + .051, y + .059, .902, .970, "balu", .002)
    lada(-.090, .090, -.188, .226, .9845, .9885, S_, 0); lada(-.092, .092, -.190, .228, .988, .996, "balu", .003); _tvar([(-.080, .994), (-.080, 1.030), (-.070, 1.050), (-.048, 1.062), (.048, 1.062), (.070, 1.050), (.080, 1.030), (.080, .994)], -.178, .216, "bmotgron", .012)
    for i in range(5): lada(-.044 + .022 * i - .003, -.044 + .022 * i + .003, -.150, .100 if i in (1, 2, 3) else .186, 1.058, 1.068, "balu", .002)
    for s in (-1, 1): [_skruv(s * .085, -.165 + .122 * i, .996, .0055, .005) for i in range(4)]
    with at(.0, .148, 1.060): svarv([(.0, 0), (.026, 0), (.026, .008), (.022, .010), (.030, .011), (.031, .014), (.031, .026), (.028, .030), (.012, .031), (.011, .036), (0, .036)], S_, 20, 35)
    if form.LOD == 0:
        for i in range(12): a = 2 * pi * i / 12; svarv([(.003, 1.072), (.003, 1.086)], S_, 5, 30, .031 * cos(a), .148 + .031 * sin(a))
    ror([(.055, -.14, 1.055), (.075, -.14, 1.085), (.12, -.13, 1.08), (.165, -.10, 1.035)], .009, "gummi", 10, .03)
    # kamkedjekåpa och vevtätning
    _tvar([(-.070, .584), (-.096, .612), (-.096, .70), (-.074, .80), (-.074, .975), (-.060, .990), (.060, .990), (.074, .975), (.074, .80), (.096, .70), (.096, .612), (.070, .584)], .232, .258, "balu", .008)
    for s in (-1, 1): [_skruv(s * x, .2575, z, .0055, .005, "y") for x, z in ((.082, .625), (.083, .70), (.066, .80), (.064, .885), (.060, .968))]
    with at(0, .256, .640, rx=-90): svarv([(0, 0), (.046, 0), (.042, .010), (.030, .012), (0, .012)], "balu", 20, 35)
    with at(0, .256, .815, rx=-90): svarv([(0, 0), (.050, 0), (.050, .006), (.036, .012), (.026, .020), (0, .020)], "balu", 20, 35)
    # generator på fäste, remskivor och kilrem
    with at(-.178, .118, .742, rx=-90):
        svarv([(0, 0), (.030, 0), (.050, .010), (.055, .022), (.055, .044), (.052, .046), (.052, .070), (.055, .072), (.055, .100), (.046, .116), (.020, .122), (.012, .150), (0, .150)], "balu", 30, 35)
        if form.LOD == 0:
            for i in range(12): a = 2 * pi * i / 12; ruta([(.0555 * cos(a + u), .0555 * sin(a + u), z) for u, z in ((-.09, .080), (.09, .080), (.09, .096), (-.09, .096))], [(0, 0), (.1, 0), (.1, .1), (0, .1)], S_, (cos(a), sin(a), 0))
    ror([(-.115, .150, .678), (-.178, .150, .686)], .010, "bgjut", 8); ror([(-.115, .205, .678), (-.178, .205, .686)], .010, "bgjut", 8); ror([(-.07, .262, .86), (-.13, .250, .835), (-.178, .242, .797)], .007, ST, 8); _skruv(-.178, .248, .797, .007, .006, "y"); klump(-.205, .128, .775, .010, .010, .010, S_)
    SK = ((0, .640, .066), (0, .815, .054), (-.178, .742, .034)); _skiva(0, .268, .640, .066, "brost"); _skiva(0, .275, .815, .054, ST); _skiva(-.178, .272, .742, .034, ST)
    _rem([(x, z, r + .001) for x, z, r in SK], .2785, .2885)
    # avgassidan: fläns, grenrör som går ihop, nedre fläns med pinnbultar
    for i, y in enumerate(CY):
        with at(-.106, y, .932, rz=90): platta(runda(.082, .010, .004, 0, .005, 2), -.024, .024, "brost", .002)
        for d in (-.031, .031): _skruv(-.116, y + d, .932 + .010 * (1 if d > 0 else -1), .0065, .008, "x", -1, "brost")
        k = (i - 1.5) * .017; ror([(-.110, y, .932), (-.150, y, .930), (-.176, y * .55 - .02, .880), (-.180, -.045 + k, .800)], .0185, "brost", 12, .035, 4); ror([(-.112, y, .932), (-.121, y, .932)], .023, "brost", 14)
    with at(-.180, -.045, 0): loft([(0, 0, .822, .026, .050), (0, 0, .795, .027, .050), (0, 0, .755, .025, .034), (0, 0, .700, .023, .023), (0, 0, .668, .023, .023)], "brost", 22); platta(runda(.092, .060, .022, 0, 0, 4), .660, .670, "brost", .002); [(_skruv(s * .034, 0, .670, .007, .008, m="brost"), cyl(s * .034, 0, .640, .670, .004, "brost", 8, .001)) for s in (-1, 1)]
    # insugssidan: grenrör, plenum och förgasare
    for i, y in enumerate(CY): ror([(.104, y, .940), (.150, y, .945), (.182, y * .8, .985)], .0165, "balu", 12, .03); _skruv(.110, y + .030, .948, .006, .006, "x"); lada(.1045, .1115, y - .036, y + .036, .915, .966, "balu", .003)
    with at(.186, 0, .995): ror([(0, -.15, 0), (0, .16, 0)], .027, "balu", 18); [klump(0, y, 0, .027, .012, .027, "balu") for y in (-.15, .16)]
    with at(.186, .02, 1.018): platta(runda(.066, .076, .012), 0, .008, "balu", .002); platta(runda(.056, .066, .014), .008, .046, "balu", .004); svarv([(0, .046), (.034, .046), (.034, .062), (.029, .062), (.026, .050), (0, .050)], "balu", 20, 35); lada(-.044, -.026, -.020, .020, .012, .034, "balu", .004); ror([(.030, -.036, .030), (.046, -.038, .030), (.046, -.038, .055)], .003, ST, 6); [_skruv(sx * .026, sy * .031, .008, .005, .005) for sx in (-1, 1) for sy in (-1, 1)]
    # oljefilter, bränslepump och oljesticka
    with at(.120, .150, .665, ry=90): svarv([(0, 0), (.040, 0), (.040, .006), (.037, .008), (.037, .012), (.0385, .014), (.0385, .078), (.036, .086), (.030, .090), (0, .090)], K_ + "creme", 20, 35)
    if form.LOD == 0: [lada(.196, .2095, .150 + .036 * cos(a) - .0025, .150 + .036 * cos(a) + .0025, .665 + .036 * sin(a) - .0025, .665 + .036 * sin(a) + .0025, K_ + "creme", 0) for a in (i * pi / 5 for i in range(10))]
    with at(.118, -.06, .690, ry=90): svarv([(0, 0), (.028, 0), (.028, .010), (.034, .014), (.034, .022), (.024, .034), (.010, .038), (0, .038)], "balu", 18, 35)
    ror([(.13, -.125, .60), (.142, -.13, .72), (.135, -.135, .90)], .004, ST, 6, .04); ror([(.135, -.135, .90), (.135, -.120, .925), (.135, -.140, .93), (.135, -.135, .90)], .0025, K_ + "gul", 6)
    # tändstift, kablar och fördelare
    with at(-.128, -.165, .930, rx=14): svarv([(0, -.075), (.016, -.075), (.018, -.02), (.029, -.010), (.030, .010), (0, .010)], "balu", 18, 35); svarv([(0, .009), (.034, .009), (.035, .014), (.033, .032), (.024, .040), (0, .041)], K_ + "brun", 24, 35); [cyl(.021 * cos(a), .021 * sin(a), .030, .052, .0055, K_ + "brun", 10, .001) for a in (.6 + pi / 2 * i for i in range(4))]; cyl(0, 0, .035, .056, .0055, K_ + "brun", 10, .001)
    for i, y in enumerate(CY):
        y += .030
        with at(-.094, y, .972, ry=-38): cyl(0, 0, -.006, .006, .011, ST, 6, .001); cyl(0, 0, .004, .020, .0065, K_ + "creme", 12, .001); svarv([(0, .012), (.009, .012), (.0085, .040), (.0065, .046), (0, .047)], "gummi", 12, 40)
        a = .6 + pi / 2 * i; f = (-.128 + .021 * cos(a), -.177 + .021 * sin(a), .984); ror([(-.122, y, 1.008), (-.132, y - .012, 1.022), (-.112 - .007 * (i % 2), y - .045 - .02 * i, 1.030 - .008 * (i % 2)), (-.118 + .004 * i, -.135 + .004 * i, 1.036), (f[0], f[1], 1.018), f], .0036, "gummi", 5, .03, 2)
    # termostathus och avkapad kylarslang med klämma
    with at(.045, .234, .945, rx=-90): svarv([(0, 0), (.026, 0), (.026, .008), (.020, .012), (.018, .030), (0, .030)], "balu", 18, 35)
    ror([(.045, .258, .945), (.045, .292, .950), (.060, .318, .975), (.078, .330, 1.012)], .021, "gummi", 16, .03); ror([(.045, .264, .945), (.045, .274, .9455)], .0225, ST, 16)
    # droppfat med spillolja
    with at(0, .02, 0): svarv([(0, .004), (.205, .004), (.222, .012), (.238, .056), (.246, .060), (.250, .057), (.249, .053), (.243, .053), (.228, .008), (.208, 0), (0, 0)], "balu", 40, 30); platta([((.150 + .022 * sin(3 * a + 1) + .014 * sin(5 * a)) * cos(a) + .015, (.140 + .020 * sin(2 * a) + .012 * sin(7 * a)) * sin(a) - .02) for a in (2 * pi * i / nn(40, 12) for i in range(nn(40, 12)))], .0042, .0062, "bolja", 0)
    if form.LOD == 0: [platta(rund(r, x, y, 12), .0042, .0058, "bolja", 0) for x, y, r in ((.17, .08, .008), (-.16, .10, .012), (.10, .17, .006), (-.12, -.13, .009))]
    kol(-.33, .33, -.42, .40, 0, .16, "metal"); kol(-.17, .20, -.44, .30, .42, 1.08, "metal"); kol(-.04, .04, -.42, -.34, .1, .9, "metal")


def domkraft():
    """Garagedomkraft med långt handtag."""
    for s in (-1, 1): profil([(-.32, .05), (.30, .05), (.30, .12), (.10, .17), (-.20, .16), (-.32, .11)], s * .13 - .005, s * .13 + .005, "vrodm", .002); hjul(s * .145, .27, .055, .055, .035, ST, S_); hjul(s * .11, -.30, .038, .038, .025, ST, S_)
    lada(-.12, .12, -.06, .20, .07, .14, "vrodm", .008); ror([(0, .10, .13), (0, -.28, .17)], .028, "vrodm", 12); cyl(0, -.28, .17, .195, .055, S_, 20); [lada(-.045 + .03 * i, -.035 + .03 * i, -.32, -.24, .195, .205, S_, 0) for i in range(4)]
    ror([(0, .20, .14), (0, .34, .34), (0, .62, .92)], .015, "vrodm", 10, .06); ror([(0, .59, .86), (0, .655, .995)], .020, S_, 12); kol(-.16, .16, -.34, .32, 0, .20, "metal")


def kassadisk():
    """Mottagningsdisk: kassa, bokning, orderblock, ringklocka och pennmugg. Kundens sida är +y."""
    lada(-.82, .82, -.30, .32, .96, 1.0, BJ, .008, adr=0); lada(-.78, .78, .20, .235, .06, .962, "malat_ljus", .004, adr=0); [lada(x - .015, x + .015, -.27, .205, 0, .962, "malat_ljus", .004, adr=2) for x in (-.77, 0, .77)]; lada(-.76, .76, -.25, .20, .46, .48, "malat_ljus", .003, adr=0); lada(-.755, .755, .17, .215, .003, .062, S_, .003)
    for i in range(6): lada(-.76 + .254 * i + .004, -.76 + .254 * (i + 1) - .004, .234, .246, .10, .93, BJ, .003, adr=2)
    with at(-.52, -.02, 1.0, rz=184):                                                                                  # kassan vänd mot personalen
        lada(-.19, .19, -.20, .20, 0, .10, K_ + "ljusgra", .010); profil([(-.17, .10), (.17, .10), (.17, .13), (-.02, .20), (-.17, .20)], -.18, .18, K_ + "ljusgra", .006); lada(-.13, .13, -.165, -.150, .20, .27, S_, .006)
        if form.LOD < 2:
            for r in range(4):
                for c in range(5):
                    y = .02 + .034 * r; z = .20 - (y + .02) * .368
                    with at(-.12 + .05 * c, y, z + .004, rx=-20): lada(-.019, .019, -.013, .013, 0, .010, K_ + ("creme", "creme", "rod", "ljusgra", "gron")[c if r else 3], .003)
    with at(.20, -.04, 1.0, rz=176): ni.G_ = G_; ni.bok("bokning", 0, 0, 0, .42)
    ni.penna(.46, -.10, 1.0, 62, "bla")
    with at(.60, .02, 1.0, rz=186): lada(-.075, .075, -.105, .105, 0, .012, K_ + "creme", .001); a, b, c, d = form.R["p_order"]; ruta([(.073, .102, .0145), (-.073, .102, .0145), (-.073, -.102, .0145), (.073, -.102, .0145)], [(a, b), (c, b), (c, d), (a, d)], G_, (0, 0, 1))
    svarv([(.045, 0), (.047, .006), (.040, .012), (.036, .030), (.012, .044), (.006, .046), (.006, .056), (.0, .058)], "rostfri", 20, 40, x=-.12, y=.20, z=1.0); bi.mugg(.72, -.20, 1.0, "bla", 30, kaffe=True)
    kol(-.82, .82, -.30, .32, 0, 1.0, "wood")


def gasvagn():
    """Gassvets: två flaskor på kärra, slangar på krok och brännare."""
    for x, r, h, f in ((-.13, .105, 1.35, "vbla"), (.13, .115, 1.05, "vrodm")): svarv([(0, 0), (r - .012, 0), (r, .015), (r, h - .16), (r * .82, h - .07), (r * .38, h - .015), (r * .32, h)], f, 26, 40, x=x, y=0, z=.10); cyl(x, 0, .10 + h - .005, .10 + h + .055, .022, "guld", 12); ror([(x, .0, .10 + h + .03), (x, .09, .10 + h + .03)], .014, "guld", 10); [visare_(x + s * .045, .10, .10 + h + .055) for s in (-1, 1)]; klump(x, 0, .10 + h + .075, .030, .030, .010, S_)
    lada(-.28, .28, -.14, .14, .075, .10, "vmotor", .006)
    for s in (-1, 1): hjul(s * .31, -.13, .14, .14, .045, S_, "vgul"); ror([(s * .26, -.14, .09), (s * .26, -.17, 1.10), (s * .18, -.30, 1.22)], .013, "vmotor", 10, .06)
    ror([(-.18, -.30, 1.22), (.18, -.30, 1.22)], .013, S_, 10); ror([(-.26, -.16, .75), (.26, -.16, .75)], .012, "vmotor", 8); ror([(-.26, -.16, .76), (-.25, .13, .76), (.25, .13, .76), (.26, -.16, .76)], .005, ST, 6, .03)
    for x, f, k in ((.29, K_ + "rod", 0), (.31, K_ + "bla", 1)):
        with at(x, -.05, 0, rz=-90): ni.slinga(0, 1.02, .19, f, 4, k * 1.7, 1.5)
    kol(-.30, .30, -.18, .16, 0, 1.45, "metal")


def visare_(x, y, z):
    with at(x, y, z, rx=-90): svarv([(0, 0), (.027, 0), (.030, .004), (.030, .018), (.026, .020), (.025, .016), (0, .016)], "guld", 16, 40); svarv([(0, .0165), (.024, .0165)], K_ + "creme", 16, tat=False)


def pelarborr():
    """Pelarborrmaskin på fot, med remkåpa, ratt och borrbord."""
    lada(-.20, .20, -.24, .26, 0, .06, "vgron", .012); cyl(0, -.14, .05, 1.62, .040, "rostfri", 20); lada(-.055, .055, -.20, -.08, .80, .92, "vgron", .012); lada(-.16, .16, -.09, .23, .85, .885, "vmotor", .008); [lada(-.12, .12, y - .006, y + .006, .884, .888, S_, 0) for y in (.0, .07, .14)]
    lada(-.085, .085, -.21, .20, 1.24, 1.50, "vgron", .026); lada(-.115, .115, -.30, .22, 1.50, 1.62, "vgron", .034); cyl(0, -.27, 1.16, 1.50, .075, "vmotor", 22, .008); cyl(0, .10, 1.10, 1.25, .030, "rostfri", 16); svarv([(.0, .98), (.012, 1.01), (.024, 1.05), (.024, 1.11), (0, 1.11)], ST, 16, y=.10); ror([(0, .10, .93), (0, .10, 1.01)], .005, ST, 8)
    for a in (80, 200, 320): v = math.radians(a); ror([(.085, .10, 1.32), (.115, .10, 1.32), (.135, .10 + .17 * cos(v), 1.32 + .17 * sin(v))], .007, ST, 8, .01); klump(.137, .10 + .18 * cos(v), 1.32 + .18 * sin(v), .016, .016, .016, S_)
    with at(-.05, .20, 1.40, rx=-90): cyl(0, 0, 0, .008, .012, K_ + "gron", 12)
    with at(.0, .20, 1.40, rx=-90): cyl(0, 0, 0, .012, .014, K_ + "rod", 12)
    lada(-.05, .05, .06, .15, .888, .935, "vmotor", .006); lada(-.07, .02, .165, .18, .888, .90, ST, .002); kol(-.20, .20, -.30, .26, 0, 1.62, "metal")


def svetsbord():
    """Tungt stålbord med skruvstycke, vinkelslip, svetshjälm och bitar av stål."""
    lada(-.70, .70, -.36, .36, .80, .825, "vmotor", .004)
    for x in (-.62, .62):
        for y in (-.29, .29): lada(x - .03, x + .03, y - .03, y + .03, 0, .80, "vmotor", .003)
    lada(-.60, .60, -.28, .28, .24, .255, "vmotor", .003); [ror([(-.60 + .02 * i, -.2 + .09 * i, .27), (.58 - .10 * i, -.2 + .085 * i, .27)], .013, (ST, K_ + "brun")[i % 2], 8) for i in range(5)]
    with at(-.45, .20, .825, rz=8): lada(-.075, .075, -.10, .06, 0, .035, "vgron", .008); lada(-.05, .05, -.09, .02, .03, .13, "vgron", .014); lada(-.06, .06, .05, .085, .05, .14, "vgron", .008); lada(-.055, .055, .022, .05, .125, .142, ST, .002); ror([(0, .06, .075), (0, .21, .075)], .011, ST, 10); ror([(-.08, .20, .075), (.08, .20, .075)], .006, ST, 8)
    with at(.10, .10, .868, rz=-35): ror([(-.14, 0, 0), (.08, 0, 0)], .031, K_ + "bla", 14); ror([(.07, 0, 0), (.15, 0, 0)], .026, "vmotor", 12); ror([(.13, .02, .0), (.13, .11, .0)], .014, S_, 10); svarv([(.0, 0), (.060, 0), (.060, .004), (0, .004)], K_ + "brun", 24, 30, x=.13, z=-.040); ror([(-.14, 0, 0), (-.28, .03, -.035), (-.34, -.20, -.038), (-.10, -.40, -.036)], .005, S_, 6, .05)
    with at(.45, -.08, .825, rz=20):                                                                                                              # svetshjälm
        loft([(0, 0, .0, .115, .13), (0, 0, .06, .125, .14), (0, -.01, .14, .118, .13), (0, -.03, .20, .085, .095), (0, -.04, .225, .03, .035)], K_ + "svart", 22); lada(-.055, .055, .128, .146, .085, .14, ST, .004); lada(-.045, .045, .144, .149, .092, .133, S_, 0)
    for i in range(4): lada(-.14 + .03 * i, .06 + .02 * i, -.24 + .045 * i, -.215 + .045 * i, .825, .837, (ST, K_ + "brun")[i % 2], .001)
    kol(-.70, .70, -.36, .36, .78, .83, "metal"); [kol(s * .62 - .04, s * .62 + .04, -.32, .32, 0, .78, "metal") for s in (-1, 1)]


def stangstall():
    """Stålställ på väggen: rör, plattjärn och vinkelstång på konsoler."""
    for x in (-1.0, 0, 1.0):
        lada(x - .025, x + .025, 0, .04, .55, 1.95, "vmotor", .003)
        for z in (.70, 1.10, 1.50, 1.86): lada(x - .018, x + .018, .035, .34, z - .035, z, "vmotor", .003); lada(x - .018, x + .018, .325, .34, z, z + .05, "vmotor", .002)
    for k, z in enumerate((.70, 1.10, 1.50, 1.86)):
        for i in range((7, 6, 5, 4)[k]):
            y = .065 + .038 * i; a, b = -1.45 + .09 * ((i * 3 + k) % 5), 1.40 - .11 * ((i * 2 + k) % 6); m = (ST, "vmotor", K_ + "brun")[(i + k) % 3]
            if k % 2: ror([(a, y, z + .017), (b, y + .006, z + .017)], .016, m, 10)
            else: lada(a, b, y - .015, y + .015, z + .001, z + .010 + .012 * (i % 2), m, .001)
    kol(-1.2, 1.2, 0, .34, .60, 1.95, "metal")


def nyckel(x, y, z, L, k=1.):
    """Blocknyckel som hänger i ringen: öppen gap nertill."""
    with at(x, y, z, rx=90):
        platta([(-.006 * k, .012 * (1 if L > 0 else -1)), (.006 * k, .012 * (1 if L > 0 else -1)), (.006 * k, L), (-.006 * k, L)][::1 if L > 0 else -1], -.0024, .0024, "rostfri", 0)
        for s in (-1, 1):
            Q = [(0, L + .012 * k), (s * .018 * k, L), (s * .017 * k, L - .018 * k), (s * .008 * k, L - .022 * k), (s * .007 * k, L - .004 * k), (0, L + .002 * k)]; [platta([Q[i] for i in q][::s], -.0042, .0042, "rostfri", 0) for q in ((0, 5, 4, 1), (1, 4, 3, 2))]
        svarv([(.008 * k, -.0050), (.015 * k, -.0050), (.015 * k, .0050), (.008 * k, .0050), (.008 * k, -.0050)], "rostfri", 14, 40, tat=False)


def verktygstavla():
    """Tavla med blocknycklar i fallande storlek, skruvmejslar, tänger, hammare, momentnyckel och slangrulle."""
    W, H = 1.9, 1.05; lada(-W / 2, W / 2, 0, .020, 0, H, "vmotor", .003); [lada(-W / 2, W / 2, 0, .032, z, z + .025, S_, .002, adr=0) for z in (-.008, H - .017)]
    N = 11
    for i in range(N): k = 1.45 - .075 * i; x = -.84 + .068 * i; i != 7 and form.LOD < 2 and nyckel(x, .034, .93, -.30 * k, k); cyl_(x, .93)
    for i in range(6): x = -.82 + .075 * i; cyl_(x, .40); svarv([(.0, 0), (.011, .004), (.014, .03), (.012, .085), (.006, .10), (.006, .105)], K_ + ("rod", "gul", "rod", "svart", "gul", "rod")[i], 12, 40, x=x, y=.040, z=.36); ror([(x, .040, .365), (x, .040, .25 - .012 * i)], .0035, "rostfri", 8)
    for i, f in enumerate(("rod", "bla", "svart")):                                                                         # tänger
        x = -.30 + .11 * i; cyl_(x, .42); klump(x, .038, .40, .034, .012, .034, "vmotor")
        for s in (-1, 1): ror([(x + s * .004, .038, .39), (x + s * .024, .038, .33), (x + s * .016, .038, .24)], .0065, K_ + f, 8, .02); ror([(x + s * .005, .038, .41), (x + s * .003, .038, .465)], .0055, "vmotor", 8)
    ror([(.10, .045, .14), (.10, .045, .48)], .012, BJ, 10, ovalt=.75); lada(.035, .165, .030, .060, .475, .515, "vmotor", .006); ror([(.24, .045, .12), (.24, .045, .46)], .012, K_ + "svart", 10); lada(.185, .295, .028, .062, .455, .505, "vmotor", .008)
    ror([(.36, .042, .16), (.36, .042, .60)], .010, "rostfri", 10); ror([(.36, .042, .14), (.36, .042, .28)], .014, S_, 10); klump(.36, .042, .61, .034, .020, .045, "rostfri")
    for i in range(5):
        with at(.68, .030 + i * .011, .62 - .004 * i, rx=90, rz=i * 9): svarv([(.150, -.006), (.157, 0), (.150, .006), (.143, 0), (.150, -.006)], K_ + ("rod", "rod", "svart")[i % 3], 24, 80, tat=False)
    klump(.68, .045, .76, .05, .06, .03, S_); lada(.46, .92, .02, .13, .12, .135, "vmotor", .002); lada(.46, .92, .118, .13, .135, .18, "vmotor", .002); [flaska(.52 + .10 * i, .072, .135, ("bla", "gul", "svart", "rod")[i], .19 + .02 * (i % 2), .030) for i in range(4)]
    kol(-W / 2, W / 2, 0, .10, 0, H, "metal")


def cyl_(x, z): ror([(x, .018, z), (x, .046, z), (x, .050, z + .012)], .0028, ST, 6, .004)


def korktavla():
    """Anslagstavla med arbetsorder, prislista, ritning och kalenderblad."""
    lada(-.62, .62, 0, .018, -.42, .42, BJ, .004); lada(-.585, .585, .018, .0195, -.385, .385, K_ + "brun", 0)
    for i, (n, x, z, w, v) in enumerate((("p_order", -.42, .15, .20, 3), ("p_order2", -.40, -.16, .20, -5), ("p_pris", -.12, .06, .26, 1), ("p_ritning", .25, .19, .38, -2), ("p_order3", .16, -.18, .19, 6), ("p_vinter", .44, -.14, .19, -3))):
        h = matt(n, w)
        with at(x, .0205, z, ry=v): lada(-w / 2, w / 2, 0, .0006 + .0002 * i, -h / 2, h / 2, K_ + "creme", 0); bild(n, 0, .0024 + .0002 * i, 0, w, h, G_); [cyl_nal(s * w * .42, h * .44, K_ + ("rod", "bla", "gul")[(i + s) % 3]) for s in ((-1, 1) if i % 2 else (1,))]


def cyl_nal(x, z, m):
    with at(x, .002, z, rx=-90): cyl(0, 0, 0, .008, .005, m, 8)


def skrivbord():
    """Kontorsbord med lådhurts, arbetsorder, bokningsbok, telefon, lampa och kaffemugg. Sittplatsen på +y."""
    lada(-.72, .72, 0, .70, .715, .745, BJ, .006, adr=0); lada(.30, .70, .04, .66, .06, .715, "malat_ljus", .004, adr=2); [(lada(.315, .685, .658, .674, z, z + .195, BJ, .003, adr=0), ror([(.45, .674, z + .13), (.45, .692, z + .13), (.55, .692, z + .13), (.55, .674, z + .13)], .004, ST, 8, .008)) for z in (.08, .285, .49)]; lada(-.70, -.67, .04, .66, 0, .715, "malat_ljus", .004, adr=2); lada(-.67, .30, .05, .066, .35, .715, "malat_ljus", .003, adr=0)
    with at(-.12, .40, .745, rz=176): ni.G_ = G_; ni.bok("bokning", 0, 0, 0, .40)
    a, b, c, d = form.R["p_order"]
    for i, (x, y, v) in enumerate(((.42, .40, 12), (.45, .37, -6), (.40, .36, 3))):
        with at(x, y, .745 + .0032 * i, rz=180 + v): lada(-.075, .075, -.105, .105, 0, .001, K_ + "creme", 0); ruta([(.073, .102, .0024), (-.073, .102, .0024), (-.073, -.102, .0024), (.073, -.102, .0024)], [(a, b), (c, b), (c, d), (a, d)], G_, (0, 0, 1))
    ni.penna(.14, .52, .745, 40, "rod"); bi.mugg(-.46, .46, .745, "gron", 70, kaffe=True)
    with at(-.50, .20, .745, rz=170): lada(-.09, .09, -.10, .10, 0, .045, K_ + "morkgra", .014); lada(-.105, -.045, -.10, .10, .050, .085, K_ + "morkgra", .014); [lada(-.015 + .03 * c_, .007 + .03 * c_, -.05 + .03 * r, -.028 + .03 * r, .044, .049, K_ + "ljusgra", 0) for c_ in range(3) for r in range(4)] if form.LOD == 0 else None
    parmar(.10, .12, .745, 5); svarv([(.07, 0), (.072, .012), (.016, .020), (.0, .020)], S_, 22, x=.58, y=.16, z=.745); ror([(.58, .16, .76), (.58, .16, 1.10), (.50, .24, 1.20)], .007, S_, 8, .05)
    with at(.48, .26, 1.13, rx=-18): svarv([(.085, 0), (.080, .02), (.040, .075), (.016, .09), (0, .09)], S_, 22, 40, tat=False)
    kol(-.72, .72, 0, .70, .70, .745, "wood"); kol(.30, .70, .04, .66, 0, .70, "wood")


def parmar(x, y, z, n, fas=0):
    for i in range(n):
        f = ("rod", "svart", "bla", "svart", "gron")[(i * 2 + fas) % 5]; w = .058 + .008 * (i % 2); x1 = x + w; lada(x, x1 - .002, y - .10, y + .13 - .008 * (i % 2), z, z + .315, K_ + f, .003); lada(x + .010, x1 - .012, y + .131 - .008 * (i % 2), y + .1325 - .008 * (i % 2), z + .17, z + .27, K_ + "creme", 0); x = x1


def parmhylla():
    """Bokhylla med pärmar, kataloger och kartonger med reservdelar."""
    W, D, H = 1.0, .32, 1.85
    for x in (-W / 2, W / 2): lada(x - .011, x + .011, 0, D, 0, H, BJ, .002, adr=2)
    lada(-W / 2 + .011, W / 2 - .011, 0, .008, .05, H, BJ, 0, adr=2); Z = (.06, .50, .92, 1.34)
    for z in (*Z, H - .022): lada(-W / 2 + .011, W / 2 - .011, .008, D - .003, z, z + .02, BJ, .002, adr=0)
    parmar(-.47, .14, Z[3] + .02, 8); parmar(-.47, .14, Z[2] + .02, 5, 2); parmar(.10, .14, Z[2] + .02, 5, 1); [lada(-.46 + .33 * i, -.17 + .33 * i, .04, .29, Z[1] + .02, Z[1] + .20 + .06 * (i % 2), K_ + ("brun", "creme", "brun")[i], .004) for i in range(3)]; [lada(-.44, -.10, .05, .28, Z[0] + .02 + .035 * i, Z[0] + .053 + .035 * i, K_ + ("bla", "creme", "rod", "gul", "creme")[i], .001) for i in range(5)]; lada(.02, .42, .04, .30, Z[0] + .02, Z[0] + .32, K_ + "brun", .004)
    kol(-W / 2, W / 2, 0, D, 0, H, "wood")


def _anv(fn, sort, niva):
    def g(*a, **k):
        with form.slitet(sort, niva, kant=0, bar=True): fn(*a, **k)
    return g


INNE = {"Verktygstavla": (verktygstavla,), "Korktavla": (korktavla,), "Skrivbord": (skrivbord,), "Parmhylla": (parmhylla,), "Dackstall": (dackstall,), "Dackstall_2": (dackstall, 1.9, 6, 4), **{f"Dacklappar_{r}": (dacklappar, r, 1.9, 6, f) for r, f in (("A", 0), ("B", 4), ("C", 4), ("D", 0))}, "Oljehylla": (oljehylla,), "Lagersaker": (lagersaker,), "Oljefat": (oljefat,), "Motorbock": (motorbock,), "Domkraft": (domkraft,), "Kassadisk": (kassadisk,), "Gasvagn": (gasvagn,), "Pelarborr": (pelarborr,), "Svetsbord": (svetsbord,), "Stangstall": (stangstall,), "Platar": (platar,),
        "Affisch_Pris": (tavla_, "p_pris", .50), "Affisch_Vinter": (blad, "p_vinter", .55), "Kalender": (blad, "p_kalender", .32), "Ritning": (blad, "p_ritning", .60), "Affisch_Oga": (blad, "p_oga", .42), "Skylt_Glasogon": (blad, "s_glasogon", .28, 0., "stal"), "Skylt_Rokning": (blad, "s_rok", .26, 0., "stal")}
INNE = {n: (_anv(v[0], "plast", 1), *v[1:]) for n, v in INNE.items()}; INNE.update({"Rum_" + k: (rum, k) for k in "MGW"})
