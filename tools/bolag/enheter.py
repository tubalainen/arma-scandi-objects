r"""Systembolagets inredning, del för del. Varje enhet byggs i eget origo på golvet, framsidan mot -Y, och bakas för sig.
Blender (x, y, z) = Enfusion (x, z, y). bygg.py sätter ihop enheterna med varorna till de 13 modellerna."""
import bmesh, math
import kit
from kit import T, at, bild, grupp, kopior, lada, med, obj, platta, profil, rlada, ror, runda, svarv, sin, cos, pi
A = .6385
VAGG = [(.130, .470), (.505, .400), (.880, .360), (1.255, .340), (1.615, .320)]            # (höjd, djup) per plan
GOND = [(.130, .428), (.505, .360), (.880, .310), (1.255, .270)]
LUT = -12


def rail(dj, z):
    """Prislist i plast, lätt bakåtlutad, med läppar som håller etiketterna."""
    with at(0, -dj, z - .012, rx=LUT):
        profil([(0, -.025), (-.0085, -.025), (-.0085, -.0215), (-.0045, -.0195), (-.0045, .0195), (-.0085, .0215), (-.0085, .025), (0, .025)], -A, A, "RailPlast", 0)


def plan(z, dj, bak, vajer):
    lada(-A, A, -dj + .001, bak, z - .024, z, "BokX", .003, 2)
    rail(dj, z)
    with med(dens=.5):
        for x in (-.604, .604):
            profil([(-dj * .82, z - .0245), (bak - .02, z - .0245), (bak - .02, z - .105), (bak - .05, z - .105), (-dj * .82, z - .045)], x - .0016, x + .0016, "HyllLack", 0)
    if vajer:                                                            # tråd som hindrar flaskor från att välta ut
        with med(niva=0):
            ror([(-A + .012, -dj + .010, z), (-A + .012, -dj + .010, z + .050), (A - .012, -dj + .010, z + .050), (A - .012, -dj + .010, z)], .0015, "Trad", 6, .012, 3)
            for x in (-.21, .21):
                ror([(x, -dj + .010, z), (x, -dj + .010, z + .050)], .0014, "Trad", 5)


def stolpar(hojd, bak):
    for x in (-.604, .604):
        lada(x - .015, x + .015, bak - .032, bak, .0, hojd, "HyllLack", .003, 2)
        lada(x - .0035, x + .0035, bak - .0327, bak - .031, .14, hojd - .02, "HyllSlits", 0)


def vagghylla():
    with med(dens=.6):
        lada(-A, A, -.012, -.001, .09, 1.955, "BokZ", .001, 1)
    stolpar(2.075, -.0125)
    lada(-A, A, -.425, -.413, 0, .105, "SockelSvart", .003, 2)
    for i, (z, dj) in enumerate(VAGG):
        plan(z, dj, -.013, i > 1)
    lada(-A, A, -.337, -.317, 1.966, 2.097, "LackGron", .004, 2)                # skyltlåda med lysrör bakom
    lada(-A, A, -.3165, -.012, 2.079, 2.092, "HyllLack", .002, 1)
    for x in (-.604, .604):
        lada(x - .012, x + .012, -.316, -.046, 2.050, 2.0785, "HyllLack", .002, 1)
    lada(-.56, .56, -.255, -.185, 2.046, 2.0785, "HyllLack", .006, 2)
    with at(-.54, -.22, 2.030, ry=90):
        svarv([(.0, 0), (.013, 0), (.013, 1.08), (0, 1.08)], "Lampglas", 8)


def gondol():
    with med(dens=.8):
        lada(-A, A, -.010, .010, .09, 1.40, "BokZ", .002, 1)
    lada(-A, A, -.022, .022, 1.4005, 1.425, "LackGron", .004, 2)
    with grupp() as g:
        stolpar(1.400, -.0105)
        lada(-A, A, -.392, -.380, 0, .105, "SockelSvart", .003, 2)
        for i, (z, dj) in enumerate(GOND):
            plan(z, dj, -.011, i > 2)
    kopior(g, [(0, 0, 0, 0), (0, 0, 0, 180)])


ROND = [(.160, .765), (.530, .530), (.900, .310)]


def rond():
    svarv([(.0, .0), (.70, .0), (.70, .128), (0, .128)], "SockelSvart", 40)
    for i, (z, r) in enumerate(ROND):
        svarv([(0, z - .030), (r - .006, z - .030), (r, z - .025), (r, z - .006), (r - .005, z), (0, z)], ("BokX", "BokY", "BokX")[i], 48)
        svarv([(r - .002, z - .024), (r + .0025, z - .024), (r + .0025, z - .008), (r - .002, z - .008)], "Alu", 48, slut=False)
    for r, z0, z1, n in ((.46, .160, .500, 30), (.245, .530, .870, 16)):          # spaljé av ribbor runt stommen
        svarv([(r - .012, z0), (r - .012, z1)], "SockelSvart", 30, slut=False)
        b = 2 * pi * r / n * .80
        with grupp() as g:
            lada(-b / 2, b / 2, -r, -r + .012, z0 + .002, z1 - .001, "BokZ", .002, 1)
        kopior(g[:1], [(0, 0, 0, 360 * k / n) for k in range(n)])
    svarv([(.060, .900), (.060, .908), (.016, .914), (.013, .920), (.013, 1.60), (0, 1.60)], "Alu", 14)
    skylthallare(1.835, "i_nytt")


def skylthallare(z, n, bada=True):
    """A3-ram på stolpe, mitten på höjden z."""
    for s in (1, -1):
        lada(min(s * .1485, s * .163), max(s * .1485, s * .163), -.010, .010, z - .2245, z + .2245, "Alu", .003, 2)
        lada(-.1484, .1484, -.010, .010, min(z + s * .2100, z + s * .2245), max(z + s * .2100, z + s * .2245), "Alu", .003, 2)
    lada(-.1484, .1484, -.004, .004, z - .2099, z + .2099, "PlastGra", 0)
    for r in (0, 180) if bada else (0,):
        with at(0, 0, z, rz=r):
            bild(n, .294, .4158, y=-.0055)


def flak():
    h = .022
    for x, b in ((-.3275, .145), (0, .145), (.3275, .145)):                       # bottenbrädor
        lada(x - b / 2, x + b / 2, -.598, .598, 0, h, "PallY", .003, 1)
        for y in (-.525, 0, .525):
            lada(x - b / 2 + .002, x + b / 2 - .002, y - .0725, y + .0725, h, .100, "PallX", .003, 1)
    for y in (-.525, 0, .525):
        lada(-.399, .399, y - .0725, y + .0725, .100, .122, "PallX", .003, 1)
    for i, (x, b) in enumerate(((-.3275, .145), (-.168, .095), (0, .145), (.168, .095), (.3275, .145))):
        lada(x - b / 2, x + b / 2, -.599 + .002 * (i % 2), .599 - .003 * (i % 3), .122, .144, "PallY", .003, 1)
    with med(niva=0), grupp() as g:
        svarv([(.0042, 0), (.0042, .0008), (0, .0012)], "Alu", 6)
    kopior(g, [(x + dx, y + dy, .1437, 0) for x in (-.3275, 0, .3275) for y in (-.525, 0, .525) for dx, dy in ((-.04, .03), (.04, -.03))])
    with at(0, .6135):
        lada(-.09, .09, -.012, .012, 0, .010, "HyllLack", .002, 1)
        svarv([(.010, .010), (.010, 1.60), (0, 1.60)], "Alu", 12)
        skylthallare(1.820, "i_ol")


BROS = [.36, .69, 1.02, 1.35]


def broschyr():
    a = .398
    lada(-a, a, -.024, -.003, .06, 1.795, "BokZ", .004, 2)
    for s in (-1, 1):
        lada(min(s * a, s * (a - .022)), max(s * a, s * (a - .022)), -.156, -.0245, 0, .055, "SockelSvart", .004, 2)
        lada(min(s * a, s * (a - .018)), max(s * a, s * (a - .018)), -.135, -.0245, .0555, 1.62, "BokZ", .004, 2)
    lada(-a + .019, a - .019, -.150, -.0245, .070, .092, "BokX", .003, 2)
    for z in BROS:
        lada(-a + .019, a - .019, -.115, -.0245, z - .016, z, "BokX", .003, 2)
        lada(-a + .019, a - .019, -.1185, -.1155, z - .018, z + .052, "HyllLack", .001, 1)      # läpp av plåt
        with med(niva=1):
            for x in (-.1805, 0, .1805):
                lada(x - .0015, x + .0015, -.115, -.025, z, z + .11, "HyllLack", 0)
    lada(-.300, .300, -.042, -.0245, 1.640, 1.770, "LackGron", .004, 2)
    with at(z=1.705):
        bild("i_bros", .54, .1061, y=-.0428)


def disk():
    """Kassadisk för Kassa_H: kunden på +X, kassörskan på -X, varorna rör sig från +Y mot -Y."""
    lada(-.030, .385, -1.300, 1.300, 0, .100, "SockelSvart", .004, 2)
    for y0, y1 in ((-1.312, -.660), (-.656, -.004), (0, .652), (.656, 1.312)):       # fanérade fält med springor
        lada(-.042, .400, y0, y1, .1005, .790, "BokZ", .003, 2)
    lada(.4003, .407, -1.306, 1.306, .115, .270, "Rostfri", .002, 1)                 # sparkplåt
    lada(.386, .432, -1.316, 1.316, .7905, .872, "RostfriY", .010, 3)               # stötlist mot kunden
    lada(-.052, -.020, -.300, 1.316, .7905, .866, "RostfriY", .006, 2)
    lada(-.0195, .3855, 1.262, 1.316, .7905, .862, "Rostfri", .008, 3)
    lada(-.0195, .3855, -.0, 1.2615, .7905, .820, "SockelSvart", 0)
    lada(-.0155, .3815, .026, 1.240, .8205, .8480, "Band", .012, 4)
    lada(-.0195, .3855, -.300, .010, .7905, .8490, "Rostfri", .003, 2)              # vågplatta med skanner
    rlada(.085, .285, -.245, -.045, .8490, .8515, .012, "PlastSvart", .001, 4, 1)
    lada(.105, .265, -.225, -.065, .8515, .8520, "Skanglas", 0)
    lada(-.052, .3855, -1.316, -.3005, .7905, .8060, "Laminat", .002, 1)             # packyta
    lada(-.052, .3855, -1.316, -1.290, .8062, .905, "RostfriX", .006, 2)
    lada(-.052, -.030, -1.2895, -.3005, .8062, .880, "RostfriY", .006, 2)
    with at(.12, -.62, .8062, rz=14):                                                # delare mellan två kunders varor
        lada(-.006, .006, -.30, .26, 0, .055, "RostfriY", .004, 2)
    with at(.4002, .656, .690, rz=90):
        bild("i_band", 1.2, .10, y=-.0012)
    # kassörskans sida
    for y0, y1, lador in ((.300, 1.316, True), (-1.316, -.560, False)):
        lada(-.418, -.0525, y0, y1, .842, .868, "Laminat", .005, 2)
        lada(-.400, -.0430, y0 + .012, y0 + .030, .02, .8415, "BokZ", .003, 1)
        lada(-.400, -.0430, y1 - .030, y1 - .012, .02, .8415, "BokZ", .003, 1)
        if lador:
            lada(-.375, -.0430, y0 + .031, y1 - .031, .10, .8415, "HyllLack", .002, 1)
            for k, (z0, z1) in enumerate(((.105, .43), (.436, .64), (.646, .835))):
                lada(-.394, -.3752, y0 + .034, y1 - .034, z0, z1, "HyllLack", .004, 2)
                with med(niva=0):
                    ror([(-.394, .74, z1 - .045), (-.416, .74, z1 - .045), (-.416, .88, z1 - .045), (-.394, .88, z1 - .045)], .005, "Alu", 8, .010, 3)
        else:
            for z in (.12, .45):
                lada(-.395, -.0430, y0 + .031, y1 - .031, z - .018, z, "BokY", .002, 1)
            with grupp() as g:
                kasstrave("kasse_p", "Kassett", 9)
            kopior(g, [(-.225, -1.10, .4502, 88), (-.215, -.77, .4502, 93), (-.22, -1.09, .1202, 91), (-.215, -.98, .8682, 84)])
    with at(-.17, -.71, .8682), med(niva=0):                                          # pennmugg
        svarv([(.032, 0), (.034, .004), (.036, .092), (.033, .092), (.031, .006), (0, .006)], "PlastBla", 16)
        for k, m in enumerate(("PlastRod", "PlastSvart", "PlastBla")):
            with at(.010 * cos(k * 2.1), .010 * sin(k * 2.1), .008, rx=8 * sin(k * 2.1) - 3, ry=9 * cos(k * 2.1)):
                svarv([(.0035, 0), (.0035, .125), (.0015, .140), (0, .140)], m, 7)


def kasstrave(n, mat, antal):
    """Platt trave med papperskassar, tryck uppåt."""
    for k in range(antal):
        with at(.003 * sin(k * 2.3), .003 * cos(k * 1.7), k * .0032, rz=1.2 * sin(k * 3.1)):
            lada(-.150, .150, -.180, .180, 0, .0029, mat, 0)
            if k == antal - 1:
                with at(z=.0035, rx=-90):
                    bild(n, .298, .3576)


def nasta():
    """Trekantig avdelare: Nästa kund."""
    profil([(-.022, 0), (.022, 0), (0, .036)], -.165, .165, "PlastGul", .003, 2)
    for r in (0, 180):
        with at(0, 0, 0, rz=r), at(0, -.0118, .0170, rx=-31.4):
            bild("i_nasta", .22, .0264, y=-.0010)


def legskylt():
    with at(0, 0, .004):
        lada(-.108, .108, -.032, .032, -.004, 0, "PlastGra", .001, 1)
        lada(-.108, .108, -.004, .004, 0, .156, "PlastGra", .001, 1)
        for r in (0, 180):
            with at(0, 0, .079, rz=r):
                bild("i_leg", .208, .1466, y=-.0048)


def fotter(xs, ys, h, r):
    for x in xs:
        for y in ys:
            with at(x, y), med(niva=0):
                svarv([(r, 0), (r, h), (0, h)], "Gummi", 10)


def kassaapparat():
    """Butiksdator från tidigt 2000-tal: kassalåda, tangentbord, skärm på fot, kvittoskrivare och kunddisplay."""
    b, dj = .340, .360
    fotter((-.14, .14), (-.15, .15), .008, .012)
    lada(-b / 2, b / 2, -dj / 2 + .006, dj / 2, .006, .098, "PlastMork", .006, 3)
    lada(-b / 2 + .010, b / 2 - .010, -dj / 2 - .006, -dj / 2 + .012, .014, .090, "PlastMork", .005, 3)
    with at(0, -dj / 2 - .006, .052, rx=90), med(niva=0):
        svarv([(.012, 0), (.012, .003), (.009, .004), (.009, .002), (0, .002)], "Krom", 14)
    with at(-.012, -.095, .099, rx=7):                                                # tangentbord
        lada(-.150, .110, -.072, .072, 0, .022, "PlastBeige", .005, 3)
        KN = [["7", "8", "9", "X", "ID", "RETUR"], ["4", "5", "6", "C", "PANT", "KASSE"], ["1", "2", "3", ",", "KORT", "SUMMA"], ["0", "00"]]
        with grupp() as g, med(niva=0, dens=1.3):
            lada(-.0090, .0090, -.0078, .0078, 0, .008, "Tangent", .0024, 2)
        L = [(-.130 + k * .0205 + (.012 if k > 2 else 0), .050 - r * .0195, .0215, t) for r, rad in enumerate(KN) for k, t in enumerate(rad)]
        kopior(g, [(x, y, z, 0) for x, y, z, _ in L] + [(.020 + k * .0205, -.0085 - r * .0195, .0215, 0) for k in range(4) for r in (1, 2)])
        for x, y, z, t in L:
            with at(x, y, z + .0083, rx=-90), med(niva=0):
                bild("kn_" + t, .0132, .01084)
    with at(-.030, .070, .098):                                                       # skärm på fot
        rlada(-.080, .080, -.055, .060, 0, .012, .02, "PlastBeige", .003, 4, 2)
        lada(-.022, .022, .010, .035, .012, .090, "PlastBeige", .006, 2)
        with at(0, .004, .185, rx=-14):
            lada(-.142, .142, -.012, .022, -.112, .112, "PlastBeige", .009, 3)
            lada(-.110, .110, .0221, .050, -.080, .080, "PlastBeige", .014, 3)
            lada(-.127, .127, -.0128, -.0118, -.0955, .0965, "PlastSvart", 0)
            bild("skarm", .248, .1865, "Ljus", y=-.0136)
    with at(.128, .080, .099):                                                        # kvittoskrivare med remsa
        lada(-.042, .042, -.085, .085, 0, .105, "PlastBeige", .010, 3)
        lada(-.034, .034, -.050, -.040, .1045, .1062, "PlastSvart", 0)
        bm = bmesh.new()
        u = bm.loops.layers.uv.new("UVMap")
        q, rr = kit.RUTOR["kvitto"], []
        for i in range(9):
            t = i / 8
            rr.append((bm.verts.new((-.030, -.046 - .040 * (1 - cos(t * 1.9)), .104 + .060 * sin(t * 1.9))), bm.verts.new((.030, -.046 - .040 * (1 - cos(t * 1.9)), .104 + .060 * sin(t * 1.9))), q[1] + (q[3] - q[1]) * (.22 + .78 * t)))
        for v in (0, 1):
            for (p, r_, s), (p2, r2, t) in zip(rr, rr[1:]):
                if v:
                    p, r_, p2, r2 = (bm.verts.new(x.co) for x in (p, r_, p2, r2))
                f = bm.faces.new([p2, r2, r_, p] if v else [p, r_, r2, p2])
                for l, uv in zip(f.loops, ((q[0], t), (q[2], t), (q[2], s), (q[0], s)) if v else ((q[0], s), (q[2], s), (q[2], t), (q[0], t))):
                    l[u].uv = uv
        bm.transform(T[-1])
        kit._obj(bm, "Varor", 80)["atlas"] = "G"


def kunddisplay():
    svarv([(.028, 0), (.028, .006), (.010, .012), (.010, .205), (0, .205)], "PlastMork", 12)
    with at(0, 0, .232, rx=-8):
        lada(-.092, .092, -.016, .016, -.028, .030, "PlastMork", .007, 3)
        bild("kunddisp", .160, .036, "Ljus", cz=.002, y=-.0168)


def terminalstolpe():
    svarv([(.045, 0), (.045, .004), (.012, .008), (.012, .056), (0, .056)], "Alu", 14)


def kortterminal():
    with at(0, 0, .020, rx=22):
        platta([(x * (1 + .10 * (y > 0)), y) for x, y in runda(.080, .165, .018, 0, 0, 4)], 0, .034, "PlastMork", .008, 3)
        rlada(-.034, .034, .022, .070, .032, .0365, .006, "PlastSvart", .001, 3, 1)
        with at(0, .046, .0372, rx=-90):
            bild("lcd", .052, .034, "Ljus")
        with grupp() as g, med(niva=0):
            rlada(-.0085, .0085, -.006, .006, 0, .0045, .004, "PlastGra", .0015, 3, 1)
        kopior(g, [(-.021 + k * .021, .006 - r * .0165, .033, 0) for r in range(4) for k in range(3)])
        for k, m in enumerate(("PlastRod", "PlastGul", "PlastGron")):
            with at(-.021 + k * .021, -.065, .033), med(niva=0):
                rlada(-.0085, .0085, -.0055, .0055, 0, .0045, .004, m, .0015, 3, 1)
        lada(.040, .056, -.055, .072, .006, .026, "PlastMork", .004, 2)
    lada(-.034, .034, -.070, .075, 0, .020, "PlastMork", .004, 2)


ENHETER = {"vagg": (vagghylla, "A"), "gondol": (gondol, "A"), "bros": (broschyr, "A"), "rond": (rond, "B"), "flak": (flak, "B"), "disk": (disk, "B"), "kassa": (kassaapparat, "B"), "terminal": (kortterminal, "B"), "display": (kunddisplay, "B"), "terminalstolpe": (terminalstolpe, "B"),
           "nasta": (nasta, "B"), "leg": (legskylt, "B")}
