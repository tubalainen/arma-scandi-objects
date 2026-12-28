"""Korvkioskens inredning, ritad i husets ritningskoordinater: luckan mot -Y, bakväggen mot +Y, dörren i +X."""
import json, math, random
from pathlib import Path
from kit import *  # noqa: F401,F403
import kit, material as _m  # noqa: F401,E401
kit.RUTOR.update(json.load(open(Path(__file__).with_name("grafik.json"))))
random.seed(12)
F, G0, BZ, TAK = .15, .158, 1.05, 2.55
XI, YI = 2.18, 1.28
LUCKA = (-1.75, .95, 1.10, 2.25)
KOL = []                                                              # kollision: (x0, x1, y0, y1, z0, z1)
kol = lambda *a: KOL.append(a)


def skruv(x, z, y=0, r=.004):
    with at(x, y, z, rx=90), med(niva=0, dens=.7):
        svarv([(r, 0), (r, .001), (r * .6, .002), (0, .002)], "Krom", 8)


def vred(x, z, y, r=.021, skala="vred_temp", vinkel=-40, plats="PlastSvart"):
    """Vred på en front mot -Y, med skala bakom."""
    if skala:
        with at(x, y - .0006, z):
            bild(skala, r * 4.4, r * 5.0, cz=r * .55)
    with at(x, y, z, rx=90), med(niva=0):
        svarv([(r * 1.12, 0), (r * 1.12, .004), (r, .006), (r * .92, .020), (r * .80, .023), (0, .023)], plats, 20)
        with at(rz=vinkel):
            lada(-r * .16, r * .16, -r * .85, r * .85, .020, .030, plats, .002, 1)
            lada(-r * .05, r * .05, r * .25, r * .84, .0302, .0308, "PlastVit", 0)


def lampa(x, z, y, mat):
    with at(x, y, z, rx=90), med(niva=0):
        svarv([(.008, 0), (.008, .002), (.0055, .003), (.0055, .006), (.003, .008), (0, .0085)], mat, 12)


def fotter(xs, ys, h=.022, r=.016):
    for x in xs:
        for y in ys:
            with at(x, y, 0), med(niva=0):
                svarv([(r * .8, 0), (r, .004), (r, h)], "Gummi", 12)


def sladd(P, r=.0036, mat="PlastSvart"):
    with med(niva=0, dens=.5):
        ror(P, r, mat, 7, .05, 5)


def uttag(x, z, y, stickad=1):
    with at(x, y, z), med(niva=0):
        lada(-.042, .042, -.012, 0, -.042, .042, "PlastVit", .005, 3)
        with at(0, -.012, 0, rx=90):
            svarv([(.026, 0), (.024, .0015), (.0225, -.004), (0, -.004)], "PlastVit", 18, False)
            if stickad:
                svarv([(.018, -.004), (.019, .018), (.014, .030), (.006, .036), (0, .036)], "PlastSvart", 14)


# ================================================================== RUMMET
def rum():
    with med(atlas="A", niva=2):
        T_ = .006
        lada(-XI, XI, -.86, .90, F - .002, G0, "Klinker", 0)              # under bänkarna syns golvet aldrig
        lada(1.08, XI, -YI, -.86, F - .002, G0, "Klinker", 0)
        with med(dens=.55):
            lada(-XI + .0005, XI - .0005, -YI + .0005, YI - .0005, TAK - .006, TAK + .001, "Tak", 0)
        x0, x1, z0, z1 = LUCKA
        K = 2.10                                                      # kakel upp till fjortonde raden, målat ovanför
        lada(-XI, XI, YI - T_, YI, BZ - .02, K, "Kakel", 0)
        lada(-XI, XI, YI - .003, YI, K, TAK, "VaggFarg", 0)
        for a, b in ((-XI, x0 - .05), (x1 + .05, XI)):
            lada(a, b, -YI, -YI + T_, G0 if a > 0 else BZ - .02, K, "Kakel", 0)
            lada(a, b, -YI, -YI + .003, K, TAK, "VaggFarg", 0)
        lada(x0 - .05, x1 + .05, -YI, -YI + .003, z1 + .052, TAK, "VaggFarg", 0)
        lada(-XI, -XI + T_, -YI + T_, YI - T_, G0, K, "KakelY", 0)
        lada(-XI, -XI + .003, -YI + .003, YI - .003, K, TAK, "VaggFarg", 0)
        for a, b in ((-YI + T_, -.572), (.572, .72)):
            lada(XI - T_, XI, a, b, G0, K, "KakelY", 0)
        for a, b, c in ((-YI + .003, -.572, K), (.572, YI - .003, K), (-.572, .572, 2.292)):
            lada(XI - .003, XI, a, b, c, TAK, "VaggFarg", 0)
        # aluminiumlist över kaklet och hålkärl mot golvet
        with med(niva=1, dens=.6):
            lada(-XI + .006, XI - .006, YI - .010, YI, K - .004, K + .010, "Alu", .002, 1)
            lada(-XI, -XI + .010, -YI + .01, YI - .01, K - .004, K + .010, "Alu", .002, 1)
            for a, b in ((-YI + .01, -.575), (.575, .70)):
                lada(XI - .014, XI, a, b, G0, G0 + .09, "Klinker", .004)
            lada(-XI, -XI + .014, -.70, .74, G0, G0 + .09, "Klinker", .004)
            lada(1.16, XI - .014, -YI, -YI + .014, G0, G0 + .09, "Klinker", .004)
    # golvbrunn och halkmatta
    with at(.35, .10, G0), med(niva=0):
        platta(runda(.17, .17, .012), 0, .004, "RostfriZ", .001, 1, [runda(.008, .11, .004, -.05 + i * .02, 0, 2) for i in range(6)])
    with at(-.62, .02, G0), med(niva=1, dens=.55):
        hal = [runda(.050, .050, .022, -.63 + i * .105, -.24 + j * .096, 2) for i in range(13) for j in range(6)]
        with at(rz=1.5):
            platta(runda(1.42, .62, .03), 0, .011, "Gummi", .004, 1, hal)


# ================================================================== BÄNKAR (lokalt: vägg i y = 0, front mot -Y)
def handtag(x, z, y, b=.13):
    with med(niva=1):
        ror([(x - b / 2, y, z), (x - b / 2, y - .030, z), (x + b / 2, y - .030, z), (x + b / 2, y, z)], .0055, "Krom", 8, .014, 4)


def bank(x0, moduler, D, top):
    """moduler: (bredd, sort). D = stommens djup, top = skivans undersida."""
    x = x0
    X1 = x0 + sum(b for b, _ in moduler)
    with med(atlas="A", niva=2):
        lada(x0, X1, -(D - .07), -(D - .085), G0, F + .10, "Sockel", .001, 1)
        for i, (b, sort) in enumerate(moduler):
            z0, z1, f = F + .105, top - .003, -(D - .020)
            if i == 0 or 1:
                with med(niva=1):
                    lada(x - .009 if i else x, x + .009, f + .004, -.02, F + .10, top, "Stomme", .001, 1)
            if sort == "hylla":
                with med(niva=1):
                    lada(x, x + b, f + .004, -.02, F + .10, F + .118, "Stomme", .001, 1)
                    lada(x, x + b, f + .05, -.02, F + .46, F + .478, "Stomme", .001, 1)
                    lada(x, x + b, -.03, -.02, F + .10, top, "Stomme", 0)
            elif sort == "lador":
                h = [.14, .24, z1 - z0 - .38]
                z = z1
                for k in h:
                    s = (random.random() < .4) * .006
                    lada(x + .002, x + b - .002, f - .019 - s, f - s, z - k + .002, z - .002, "Bjork", .002, 2)
                    handtag(x + b / 2, z - .045, f - .019 - s)
                    z -= k
            else:
                n = 2 if sort == "dubbel" else 1
                lada(x + .001, x + b - .001, f + .0025, f + .0035, z0, z1, "Sockel", 0)            # mörkt bakom dörrspringorna
                for k in range(n):
                    a, c = x + k * b / n + .002, x + (k + 1) * b / n - .002
                    snett = random.uniform(-.25, .25)
                    with at((a + c) / 2, f, (z0 + z1) / 2, ry=snett):
                        lada(-(c - a) / 2, (c - a) / 2, -.019, 0, -(z1 - z0) / 2, (z1 - z0) / 2, "Bjork", .002, 2)
                    s_ = (1 if k == 0 else -1) if n == 2 else (1 if i % 2 else -1)
                    hx = c - .045 if s_ > 0 else a + .045
                    with at(hx, f - .019, z1 - .11, ry=90):
                        handtag(0, 0, 0)
            x += b
        lada(X1 - .018, X1, -(D - .004), -.004, F, top, "Bjork", .002, 2)          # gavelsida


def skiva(x0, x1, y0, y1, z0, z1, hal=(), upp=.05, fram="-", mat="Rostfri"):
    """Rostfri bänkskiva med rullad framkant och uppvikt bakkant (vid y1 när fram är -)."""
    with med(atlas="A", niva=2):
        platta([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, mat, .007, 3, hal)
        if upp:
            lada(x0, x1, y1 - .012, y1 - .0005, z1 - .002, z1 + upp, mat, .003, 2)


# ================================================================== FÖREMÅL (lokalt: golvplan z = 0, front mot -Y, mitten i origo)
def mikro():
    b, dj, h = .52, .40, .305
    fotter((-.20, .20), (-.14, .14), .016)
    with at(0, 0, .014):
        # skåp med rundade kanter; fronten ligger 2 cm framför
        lada(-b / 2, b / 2, -dj / 2 + .020, dj / 2, 0, h, "RostfriZ", .010, 4)
        with med(niva=0):                                             # ventilation på sidorna och ovansidan
            for s in (-1, 1):
                for k in range(9):
                    lada(*sorted((s * (b / 2 - .001), s * (b / 2 + .0022))), .04 + k * .013, .046 + k * .013, .15, .25, "PlastSvart", .001, 1)
        f = -dj / 2
        # lucka: ram runt ett försänkt mörkt fönster med hålplåt bakom
        dw = .375
        with at(-b / 2 + dw / 2 + .002, 0, h / 2):
            with at(rx=90, z=0, y=0):
                platta(runda(dw - .004, h - .008, .014), -f - .019, -f, "PlastMork", .005, 3, [runda(dw - .092, h - .085, .018, -.008, 0)])
            lada(-dw / 2 + .035, dw / 2 - .050, f + .009, f + .0115, -h / 2 + .035, h / 2 - .035, "Glasflaska", 0)
            with med(niva=0):
                for k in range(15):                                   # nätmönster som skymtar i glaset
                    lada(-dw / 2 + .046, dw / 2 - .062, f + .0080, f + .0086, -.094 + k * .0134, -.0915 + k * .0134, "PlastMork", 0)
                bild("marke", .058, .0145, cx=-dw / 2 + .070, cz=-.1255, y=f - .0008)
            ror([(dw / 2 - .022, f + .002, -.100), (dw / 2 - .022, f - .034, -.100), (dw / 2 - .022, f - .034, .100), (dw / 2 - .022, f + .002, .100)], .0085, "Krom", 12, .022, 6)
        # panel
        pw = b - dw - .004
        with at(b / 2 - pw / 2 - .001, 0, h / 2):
            with at(rx=90):
                platta(runda(pw - .002, h - .008, .010), -f - .019, -f, "PlastMork", .004, 3)
            bild("mikropanel", .112, .262, cz=.004, y=f - .0010)
            with med(niva=0):
                for r in range(3):                                # upphöjda knappar exakt ovanpå de ritade i mikropanel (460 x 1120 px)
                    for k in range(2):
                        u0, v1 = (20 + k * 215) / 460, 1 - (.20 + r * .075)
                        u1, v0 = u0 + 200 / 460, v1 - .060
                        x0, x1, z0, z1 = (u0 - .5) * .112, (u1 - .5) * .112, .004 + (v0 - .5) * .262, .004 + (v1 - .5) * .262
                        lada(x0, x1, f - .0030, f, z0, z1, "PlastMork", .0008, 1)
                        bild("mikropanel", x1 - x0, z1 - z0, cx=(x0 + x1) / 2, cz=(z0 + z1) / 2, y=f - .0036, hela=(u0, u1, v0, v1))
    sladd([(.18, .18, .10), (.20, .23, .10), (.26, .235, .02), (.33, .20, .006)])


def stekbord():
    b, dj = .80, .47
    fotter((-.36, .36), (-.19, .19), .03, .02)
    with at(0, 0, .028):
        lada(-b / 2, b / 2, -dj / 2 + .03, dj / 2, 0, .118, "RostfriFett", .006, 3)
        # sluttande manöverpanel
        profil([(-dj / 2 + .032, .004), (-dj / 2, .012), (-dj / 2 + .012, .095), (-dj / 2 + .032, .108)], -b / 2 + .001, b / 2 - .001, "RostfriFett", .003, 2)
        with at(0, -dj / 2 + .0035, .050, rx=-8):
            for x, v in ((-.24, 30), (.10, 75)):
                vred(x, 0, -.0015, .022, "vred_temp", v)
                lampa(x + .085, .012, -.0015, "PlastRod")
                lampa(x + .085, -.016, -.0015, "Lampglas")
            with med(niva=0):
                bild("elskylt", .030, .030, cx=.34, y=-.0014)
        # tjock stekhäll med fettränna fram och stänkskydd på tre sidor
        lada(-b / 2 + .022, b / 2 - .022, -dj / 2 + .085, dj / 2 - .020, .112, .133, "Stekyta", .004, 2)
        with med(niva=0):
            lada(.010, .016, -dj / 2 + .088, dj / 2 - .022, .1331, .1338, "Gjutjarn", 0)
        lada(-b / 2 + .03, b / 2 - .03, -dj / 2 + .036, -dj / 2 + .080, .1150, .1195, "Halslang", .001, 1)
        with at(z=.118):
            K = [(-b / 2, -dj / 2 + .06), (-b / 2 + .004, -dj / 2 + .06), (-b / 2 + .004, dj / 2 - .012), (b / 2 - .004, dj / 2 - .012), (b / 2 - .004, -dj / 2 + .06), (b / 2, -dj / 2 + .06), (b / 2, dj / 2), (-b / 2, dj / 2)]
            platta(K, -.004, .105, "RostfriFett", .0015, 2)
        lada(-.10, .10, -dj / 2 - .002, -dj / 2 + .02, .004, .010, "RostfriFett", .002, 1)
        # mat på hällen: hamburgare, lök, korv
        with at(z=.133), med(niva=0):
            with grupp() as g:
                svarv([(0, 0), (.046, 0), (.053, .004), (.054, .009), (.049, .014), (.030, .016), (0, .0165)], "Patty", 18)
            kopior(g, [(-.27, .03, 0, 10), (-.155, .05, 0, 80), (-.26, .145, 0, 200), (-.14, .165, 0, 130, 0, 0, .96), (-.045, .10, 0, 20)])
            with grupp() as g:
                rlada(-.045, .045, -.045, .045, 0, .003, .006, "Senap", .001, 2, 1)
            kopior(g, [(-.27, .03, .0162, 25), (-.155, .05, .0162, 60)])
            with grupp() as g:
                svarv([(.017, 0), (.021, .001), (.0215, .005), (.017, .006), (.0165, .003), (.017, 0)], "Lok", 12, False)
            kopior(g, [(.10 + .018 * (i % 7) + random.uniform(-.012, .012), .05 + .026 * (i // 7) + random.uniform(-.01, .01), .001 + .003 * (i % 3), i * 40, random.uniform(-14, 14), 0, random.uniform(.6, 1.1)) for i in range(26)])
            with grupp() as g:
                korvform(.165, .0135, "Korv", 12, .006)
            kopior(g, [(.26, -.06 + i * .034, .0135, 4 - i * 5, i * 60) for i in range(4)])
            # stekspade
            with at(.30, .125, .004, rz=-70):
                lada(-.05, .05, -.085, .015, 0, .002, "Rostfri", .0006, 1)
                ror([(0, .010, .002), (0, .05, .018), (0, .11, .034)], .005, "Rostfri", 8, .02)
                with at(0, .165, .042, rz=90, ry=-8):
                    korvform(.12, .012, "PlastSvart", 10, 0, 3, .75)


def fritos():
    b, dj, h = .42, .47, .205
    fotter((-.17, .17), (-.18, .18), .02, .018)
    with at(z=.018):
        # hölje med två öppna kar
        Y0, Y1 = -.125, .165
        K = [runda(.155, Y1 - Y0, .02, s * .095, (Y0 + Y1) / 2) for s in (-1, 1)]
        platta(runda(b, dj - .03, .012, 0, .015), 0, h, "RostfriFett", .004, 2, K)
        profil([(-dj / 2 + .032, .004), (-dj / 2 + .004, .010), (-dj / 2 + .012, h - .055), (-dj / 2 + .032, h - .03)], -b / 2 + .001, b / 2 - .001, "RostfriFett", .003, 2)
        for s in (-1, 1):
            lada(s * .095 - .076, s * .095 + .076, Y0 + .002, Y1 - .002, h - .062, h - .060, "Olja", 0)
            with at(s * .095, -dj / 2 + .0085, .075, rx=-3.5):
                vred(0, 0, -.004, .020, "vred_temp", 60 if s > 0 else -20)
                lampa(.058, .012, -.004, "PlastRod")
        # elpatron och kåpa baktill
        lada(-b / 2 + .01, b / 2 - .01, .175, dj / 2 - .004, h - .003, h + .085, "RostfriFett", .008, 3)
        with med(niva=0):
            for s in (-1, 1):
                for k in range(3):
                    x = s * .095 - .04 + k * .04
                    ror([(x, .176, h + .02), (x, .150, h + .02), (x, .150, h - .058)], .004, "Krom", 7, .02)
        # korgar: en i oljan, en upphängd med pommes
        def korg(full):
            w, l, hh = .125, .235, .105
            R = lambda q, z: [(x, y, z) for x, y in runda(w * q, l * q, .015, 0, 0, 2)]
            for q, z in ((1, hh), (.97, hh * .72), (.94, hh * .44), (.91, hh * .16), (.88, 0)):
                P = R(q, z)
                ror(P + [P[0]], .0032 if z == hh else .0013, "Krom", 6 if z == hh else 4, 0, slut=False)
            with med(niva=0):
                for i in range(9):
                    x = -.5 + (i + .5) / 9
                    for s in (-1, 1):
                        ror([(x * w * .95, s * l / 2, hh), (x * w * .84, s * l / 2 * .88, 0)], .0011, "Krom", 4)
                    ror([(x * w * .84, -l / 2 * .88, 0), (x * w * .84, l / 2 * .88, 0)], .0011, "Krom", 4)
                for i in range(15):
                    y = -.5 + (i + .5) / 15
                    for s in (-1, 1):
                        ror([(s * w / 2, y * l * .96, hh), (s * w / 2 * .88, y * l * .86, 0)], .0011, "Krom", 4)
            ror([(-.018, -l / 2, hh), (-.010, -l / 2 - .05, hh + .030), (-.008, -l / 2 - .16, hh + .060)], .0032, "Krom", 7, .02)
            ror([(.018, -l / 2, hh), (.010, -l / 2 - .05, hh + .030), (.008, -l / 2 - .16, hh + .060)], .0032, "Krom", 7, .02)
            with at(0, -l / 2 - .175, hh + .064, rz=90, ry=14):
                korvform(.125, .0135, "PlastSvart", 12, 0, 3, .8)
            if full:
                with grupp() as g, med(niva=0):
                    lada(-.036, .036, -.0045, .0045, -.0045, .0045, "Pommes", .0012, 1)
                kopior(g, [(random.uniform(-.034, .034), random.uniform(-.085, .085), .018 + .0011 * i, random.uniform(0, 180), random.uniform(-25, 25), random.uniform(-25, 25), random.uniform(.7, 1.15)) for i in range(64)])
        with at(-.095, .015, h - .125):
            korg(False)
        with at(.095, .025, h - .002, rx=0):
            korg(True)


def grill():
    """Rullgrill för korv: kromade rullar i ett rostfritt hölje med sidogavlar och välvt andningsskydd."""
    b, dj = .68, .42
    fotter((-.30, .30), (-.16, .16), .028, .018)
    with at(z=.026):
        profil([(-dj / 2 + .010, 0), (dj / 2, 0), (dj / 2, .150), (-dj / 2 + .035, .100), (-dj / 2, .085), (-dj / 2, .012)], -b / 2 + .012, b / 2 - .012, "Rostfri", .005, 3)
        for s in (-1, 1):                                            # gavlar
            with at(s * (b / 2 - .012)):
                profil([(-dj / 2 - .004, -.004), (dj / 2 + .004, -.004), (dj / 2 + .004, .225), (dj / 2 - .05, .240), (-dj / 2 + .02, .160), (-dj / 2 - .004, .125)], -.010, .010, "RostfriZ", .005, 3)
                with med(niva=0):
                    for y, z in ((-.16, .02), (.17, .02), (.17, .20)):
                        with at(s * .0101, y, z, ry=90 * s):
                            svarv([(.006, 0), (.005, .003), (0, .0035)], "Krom", 10)
        n = 8
        with grupp() as g:
            with at(ry=90):
                svarv([(.004, -b / 2 + .024), (.0165, -b / 2 + .024), (.0165, b / 2 - .024), (.004, b / 2 - .024)], "Krom", 20, False)
        Y = [-.140 + i * .041 for i in range(n)]
        Z = [.124 + i * .0098 for i in range(n)]
        kopior(g, [(0, y, z, 0) for y, z in zip(Y, Z)])
        lada(-b / 2 + .025, b / 2 - .025, -.17, .17, .104, .106, "Gjutjarn", 0)
        with grupp() as g, med(niva=0):
            korvform(.175, .0145, "Korv", 14, .003)
        L = []
        for i in range(n - 1):
            for k in range(3):
                if (i * 3 + k * 5) % 7 != 3:
                    L.append((-.205 + k * .20 + random.uniform(-.008, .008), (Y[i] + Y[i + 1]) / 2, (Z[i] + Z[i + 1]) / 2 + .0218, random.uniform(-1.5, 1.5), random.uniform(0, 360)))
        kopior(g, L)
        with at(0, -dj / 2, .048):
            vred(-.20, 0, 0, .020, "vred_effekt", 40)
            vred(-.06, 0, 0, .020, "vred_effekt", -10)
            lampa(.05, .008, 0, "PlastRod")
            with at(.12, 0, .004), med(niva=0):
                lada(-.016, .016, -.004, 0, -.012, .012, "PlastSvart", .002, 1)
                with at(rx=12):
                    lada(-.012, .012, -.008, -.002, -.009, .009, "PlastRod", .002, 1)
            with med(niva=0):
                bild("marke", .08, .020, cx=.23, y=-.0008, cz=.004)
        # tång över gaveln
        with at(.27, -.12, .172, rz=100, rx=-10), med(niva=0):
            for s in (-1, 1):
                ror([(0, 0, 0), (s * .016, .07, .004), (s * .013, .17, 0), (s * .006, .23, -.004)], .0042, "Krom", 8, .03, platt=.45)


def gryta():
    """Vattenbad med två kantiner: en under lock, en öppen med kokta korvar."""
    b, dj, h = .50, .36, .215
    fotter((-.21, .21), (-.13, .13), .022, .016)
    with at(z=.020):
        K = [runda(.205, .275, .03, s * .118, .012) for s in (-1, 1)]
        platta(runda(b, dj, .028), 0, h, "Rostfri", .007, 3, K)
        lada(-b / 2 + .012, b / 2 - .012, -dj / 2 - .0015, -dj / 2 + .01, .012, .075, "PlastSvart", .003, 2)
        vred(-.15, .044, -dj / 2 - .0015, .019, None, 60)
        with med(niva=0):
            bild("vred_temp", .075, .058, cx=-.065, cz=.043, y=-dj / 2 - .0022)
        lampa(.02, .048, -dj / 2 - .0015, "PlastRod")
        # tappkran
        with at(.19, -dj / 2, .045, rx=90):
            svarv([(.013, 0), (.013, .008), (.008, .010), (.008, .045), (.011, .047), (.011, .062), (0, .064)], "Krom", 14)
        with at(.19, -dj / 2 - .054, .045):
            svarv([(.006, -.028), (.0075, -.026), (.0075, 0), (.010, .004), (.010, .014), (0, .016)], "Krom", 12)
            lada(-.022, .022, -.004, .004, .016, .022, "PlastRod", .002, 2)
        # öppen kantin: krage, vatten, korvar
        with at(.118, .012, h):
            platta(runda(.232, .302, .035), -.003, .005, "Hink", .002, 2, [runda(.190, .260, .03)])
            with med(niva=1):
                lada(-.099, .099, -.134, .134, -.030, -.028, "Vatten", 0)
            with grupp() as g, med(niva=0):
                korvform(.20, .0125, "KorvKokt", 12, .010)
            kopior(g, [(-.078 + i * .0195 + random.uniform(-.003, .003), random.uniform(-.018, .018), -.026 + (i % 3) * .004, 90 + random.uniform(-7, 7), random.uniform(0, 360)) for i in range(9)])
        # lock på den andra, och ett lutat mot väggen
        def lock():
            platta(runda(.232, .302, .035), 0, .006, "Hink", .002, 2)
            with at(z=.005):
                bm = bmesh.new()
                N_ = 5
                rr = []
                for k in range(N_ + 1):
                    t = k / N_
                    rr.append([bm.verts.new((x, y, .026 * sin(t * pi / 2))) for x, y in runda(.205 * (1 - .45 * t ** 2.2), .275 * (1 - .35 * t ** 2.2), .03, 0, 0, 4)])
                for a, c in zip(rr, rr[1:]):
                    for i in range(len(a)):
                        bm.faces.new([a[i], a[(i + 1) % len(a)], c[(i + 1) % len(a)], c[i]])
                bm.faces.new(rr[-1])
                obj(bm, "Hink", 50)
            ror([(-.045, 0, .028), (-.045, 0, .058), (.045, 0, .058), (.045, 0, .028)], .006, "PlastSvart", 10, .016, 5)
        with at(-.118, .012, h + .001):
            lock()
        with at(.118, .185, h + .010, rx=74), at(0, .150, 0):
            lock()


def kassa():
    """Elektronisk kassa från tidigt 2000-tal: låda, sluttande tangentbord, uppfälld skärm, kvittoskrivare och kunddisplay."""
    b, dj = .40, .42
    fotter((-.17, .17), (-.17, .17), .008, .014)
    with at(z=.006):
        lada(-b / 2, b / 2, -dj / 2 + .006, dj / 2, 0, .098, "PlastMork", .006, 3)
        lada(-b / 2 + .010, b / 2 - .010, -dj / 2 - .006, -dj / 2 + .012, .010, .088, "PlastMork", .006, 3)          # lådans front
        with at(.0, -dj / 2 - .006, .052, rx=90), med(niva=0):
            svarv([(.012, 0), (.012, .003), (.009, .004), (.009, .002), (0, .002)], "Krom", 16)
            lada(-.0012, .0012, -.005, .005, .002, .0026, "PlastSvart", 0)
        lada(-.11, .11, -dj / 2 - .010, -dj / 2, .080, .092, "PlastMork", .004, 2)
        with at(z=.100):
            # kropp: sluttande tangentbordsdel och högre bakdel
            profil([(-dj / 2 + .015, 0), (dj / 2 - .01, 0), (dj / 2 - .01, .128), (dj / 2 - .035, .145), (.055, .145), (.030, .100), (-dj / 2 + .03, .042), (-dj / 2 + .015, .030)], -b / 2 + .012, b / 2 - .012, "PlastBeige", .008, 4)
            a = math.degrees(math.atan2(.058, .210))
            with at(0, -dj / 2 + .030, .042, rx=a):
                rlada(-b / 2 + .024, b / 2 - .024, .004, .206, -.004, .0022, .010, "PlastMork", .0015, 4, 1)
                KN = [["7", "8", "9", "KORV", "GRILL", "MOS", "X"], ["4", "5", "6", "RULLE", "HAMB", "OST", "C"], ["1", "2", "3", "POMM", "SALLAD", "LÄSK", "SUBT"], ["0", "00", ",", "KAFFE", "GLASS", "GODIS", "KORT"]]
                mt = lambda t: "PlastRod" if t in "CX" and len(t) == 1 else "PlastBla" if t in ("SUBT", "KORT") else "Tangent"
                gr = {}
                for r, rad in enumerate(KN):
                    for k, t in enumerate(rad):
                        gr.setdefault(mt(t), []).append((-.141 + k * .044 + (.010 if k > 2 else 0) + (.004 if k > 5 else 0), .172 - r * .043, .002, 0, t))
                for mm, L in gr.items():
                    with grupp() as g, med(niva=0, dens=1.6):
                        bm = bmesh.new()
                        V = [[bm.verts.new((x, y, z)) for x, y in runda(w, h_, rr, 0, 0, 2)] for w, h_, rr, z in ((.038, .036, .004, 0), (.036, .034, .005, .009), (.029, .027, .005, .0125))]
                        for p, q in zip(V, V[1:]):
                            for i in range(len(p)):
                                bm.faces.new([p[i], p[(i + 1) % len(p)], q[(i + 1) % len(p)], q[i]])
                        bm.faces.new(V[-1])
                        obj(bm, mm, 50)
                    kopior(g, [l[:4] for l in L])
                    for x, y, z, _, t in L:
                        with at(x, y, z + .0129, rx=-90), med(niva=0):
                            bild("kn_" + t, .027, .0235)
            # operatörsskärm på ryggen, lutad bakåt
            with at(-.075, .075, .146, rx=-24):
                lada(-.105, .105, -.010, .022, -.006, .105, "PlastBeige", .009, 4)
                with at(rx=90, y=0):
                    platta(runda(.185, .084, .006, 0, .052), .009, .0125, "PlastSvart", .0012, 1, [runda(.158, .066, .004, 0, .054)])
                bild("lcd", .160, .068, "Ljus", cz=.054, y=-.0106)
            # kvittoskrivare med kvittoremsa som buktar
            with at(.115, .10, .146):
                lada(-.060, .060, -.070, .080, -.004, .048, "PlastBeige", .012, 4)
                lada(-.045, .045, -.042, -.034, .0465, .0500, "PlastSvart", .001, 1)
                with at(0, -.038, .049):
                    bm = bmesh.new()
                    u = bm.loops.layers.uv.new("UVMap")
                    q = kit.RUTOR["kvitto"]
                    rr = []
                    for i in range(13):
                        t = i / 12
                        an = t * 2.0
                        y, z = -.050 * (1 - cos(an)), .070 * sin(an)
                        rr.append((bm.verts.new((-.038, y, z)), bm.verts.new((.038, y, z)), q[1] + (q[3] - q[1]) * (.40 + .60 * t)))
                    for (p, r_, s), (p2, r2, t) in zip(rr, rr[1:]):
                        for f, om in ((bm.faces.new([p, r_, r2, p2]), 0),):
                            for l, uv in zip(f.loops, ((q[0], s), (q[2], s), (q[2], t), (q[0], t))):
                                l[u].uv = uv
                    bm.transform(T[-1])
                    kit._obj(bm, "Grafik", 80)["atlas"] = "G"
            # kunddisplay på stång, vänd mot kunden
            with at(-.13, .185, .10):
                svarv([(.020, 0), (.020, .006), (.011, .012), (.011, .185)], "PlastMork", 14)
                with at(0, 0, .20, rz=180, rx=-8):
                    lada(-.092, .092, -.018, .018, -.026, .032, "PlastMork", .008, 4)
                    bild("kunddisplay", .150, .036, "Ljus", cz=.004, y=-.0187)
            with med(niva=0):
                bild("dekal", .085, .042, cx=.10, cz=.018, y=-dj / 2 + .0143)
    sladd([(.12, .20, .06), (.12, .235, .05), (.20, .24, .008), (.27, .20, .006)])


def kortterminal():
    with at(rx=0):
        with at(0, 0, .024, rx=22):
            with at(z=0):
                P = [(x * (1 + .10 * (y > 0)), y) for x, y in runda(.080, .165, .018, 0, 0, 4)]
                platta(P, 0, .034, "PlastMork", .008, 4)
                rlada(-.034, .034, .022, .070, .032, .0365, .006, "PlastSvart", .001, 3, 1)
                with at(0, .046, .0370, rx=-90):
                    bild("korttext", .052, .036, "Ljus")
                with grupp() as g, med(niva=0):
                    rlada(-.0085, .0085, -.006, .006, 0, .0045, .004, "PlastGra", .0015, 3, 2)
                kopior(g, [(-.021 + k * .021, .006 - r * .0165, .033, 0) for r in range(4) for k in range(3)])
                for k, m in enumerate(("PlastRod", "PlastGul", "PlastGron")):
                    with at(-.021 + k * .021, -.065, .033), med(niva=0):
                        rlada(-.0085, .0085, -.0055, .0055, 0, .0045, .004, m, .0015, 3, 2)
                lada(.040, .056, -.055, .072, .006, .026, "PlastMork", .004, 3)
                with med(niva=0):
                    lada(.0465, .0495, -.056, .073, .012, .0265, "PlastSvart", 0)
        profil([(-.07, 0), (.075, 0), (.075, .05), (.060, .056), (-.07, .006)], -.034, .034, "PlastMork", .004, 2)
    sladd([(0, .07, .03), (0, .12, .010), (.04, .17, .005), (.12, .18, .005)], .0032)


def kaffebryggare():
    b, dj, h = .205, .32, .40
    lada(-b / 2, b / 2, -dj / 2, dj / 2, .004, .055, "PlastSvart", .010, 4)
    lada(-b / 2, b / 2, .035, dj / 2, .045, h, "Rostfri", .012, 4)
    lada(-b / 2 - .003, b / 2 + .003, -dj / 2 + .01, dj / 2 + .003, h - .125, h + .003, "Rostfri", .014, 4)
    lada(-b / 2 + .006, b / 2 - .006, -dj / 2 + .016, dj / 2 - .008, h - .002, h + .014, "PlastSvart", .008, 3)
    with at(0, -.055, h - .125):
        svarv([(.030, -.035), (.062, -.030), (.070, .004)], "PlastSvart", 20)
        ror([(0, -.066, -.012), (0, -.120, -.010), (0, -.135, -.018)], .009, "PlastSvart", 8, .02, platt=.7)
    with at(0, -.055, .056):
        svarv([(.066, 0), (.066, .004), (0, .004)], "Gjutjarn", 24)
        with at(z=.005, rz=-70):
            svarv([(.055, 0), (.066, .008), (.074, .045), (.066, .090), (.048, .118), (.046, .130)], "Kaffe", 24)          # glaskanna, kaffet syns
            svarv([(.0485, .116), (.052, .119), (.052, .128), (.048, .131)], "Krom", 24, False)
            svarv([(.048, .130), (.046, .140), (.014, .145), (.012, .153), (0, .155)], "PlastSvart", 20)
            ror([(0, -.047, .124), (0, -.100, .120), (0, -.108, .060), (0, -.076, .034)], .0085, "PlastSvart", 10, .03, 5)
    with med(niva=0):
        lada(-.075, -.045, -dj / 2 - .003, -dj / 2 + .003, .020, .040, "PlastRod", .002, 1)
        lampa(-.02, .030, -dj / 2, "PlastRod")
        bild("marke", .06, .015, cx=.05, cz=.030, y=-dj / 2 - .0008)


def pumphink(mat, etikett, innehall):
    svarv([(.074, 0), (.078, .004), (.088, .185), (.092, .188), (.092, .196), (.086, .198)], "PlastVit", 26)
    svarv([(.0935, .190), (.0935, .206), (.088, .212), (.030, .216), (.024, .222), (.022, .240), (0, .240)], mat, 26)
    with med(niva=0):
        with at(z=.10):
            bild(etikett, .165, .115, boj=.0843, n=12, kon=.0032)
    svarv([(.008, .238), (.008, .285), (.017, .287), (.019, .300), (.012, .307), (0, .308)], "Krom", 14)
    ror([(0, 0, .292), (0, -.060, .296), (0, -.115, .280), (0, -.128, .250)], .0065, "Krom", 9, .03, 5)
    with at(0, -.1275, .249), med(niva=0):
        svarv([(.004, -.012), (.0052, -.004), (.004, .002)], innehall, 8)


def klamflaska(mat):
    svarv([(.024, 0), (.030, .003), (.031, .010), (.031, .125), (.027, .142), (.021, .150), (.021, .154), (.0225, .155), (.0225, .168), (.010, .176), (.0035, .215), (0, .216)], mat, 18)


def mugg(mat="Papper"):
    svarv([(0, .004), (.027, .004), (.0275, 0), (.0385, .088), (.0400, .0895), (.0385, .091), (.0370, .0885), (.0265, .006), (0, .006)], mat, 16, False)


def muggtorn(n):
    with grupp() as g, med(niva=0):
        mugg()
    with grupp() as t:
        pass
    kopior(g, [(random.uniform(-.0008, .0008), 0, .091 + i * .0105, i * 50, 180, 0) for i in range(n)])


def servettstall():
    lada(-.062, .062, -.052, .052, 0, .012, "Krom", .004, 3)
    for s in (-1, 1):
        lada(*sorted((s * .056, s * .062)), -.05, .05, .006, .125, "Krom", .002, 2)
    with at(z=.012), med(niva=0):
        for i in range(9):
            with at(rz=random.uniform(-2.5, 2.5)):
                lada(-.050, .050, -.048, .048, i * .0105, i * .0105 + .0092, "Papper", .003, 2)


def flaskset():
    """Fem olika läskflaskor (50 cl) byggda i origo; ger lista av grupper."""
    ut = []
    for i, (m, lock) in enumerate((("Kaffe", "PlastRod"), ("PetOrange", "PlastGul"), ("PetGron", "PlastGron"), ("Kaffe", "PlastVit"), ("PetKlar", "PlastBla"), ("PetRod", "PlastVit"))):
        with grupp() as g, med(niva=1):
            svarv([(.022, .0), (.0325, .007), (.0325, .061), (.0305, .066), (.0305, .118), (.0325, .124), (.0325, .144), (.026, .175), (.0125, .204), (.0125, .212)], m, 12, False)
            svarv([(.0148, .208), (.0148, .222), (.0135, .2245), (0, .2245)], lock, 8)
            with at(z=.092):
                bild(f"dryck{i}", .194, .054, boj=.0313, n=12)
        ut.append(g)
    return ut


def burk(i):
    with grupp() as g, med(niva=1):
        svarv([(.0235, 0), (.0255, .002), (.0325, .012), (.0325, .102), (.0265, .113), (.0268, .115), (.0255, .115), (.0245, .111), (0, .111)], "Alu", 16)
        with at(z=.057):
            bild(f"dryck{i}", .208, .088, boj=.0332, n=16)
    return g


def hinkburk(etik, mat, h=.24, r=.115, lock="PlastVit"):
    svarv([(r * .88, 0), (r * .90, .004), (r, h - .02), (r * 1.05, h - .018), (r * 1.05, h - .006), (r * 1.0, h - .004)], mat, 26)
    svarv([(r * 1.06, h - .008), (r * 1.06, h + .006), (r * .98, h + .010), (r * .94, h + .004), (0, h + .004)], lock, 26)
    with at(z=h * .43):
        bild(etik, r * 1.75, h * .56, boj=r * .9465 + .0012, n=12, kon=r * .10 * .28 * h / (h - .024))
    ror([(-r * 1.06, 0, h - .03), (-r * .96, r * .60, h - .045), (0, r * 1.12, h - .06), (r * .96, r * .60, h - .045), (r * 1.06, 0, h - .03)], .0022, "Krom", 6, .06, 5)


def bricka(n=1):
    """Pappersbricka (korvtråg)."""
    for i in range(n):
        with at(z=i * .0045, rz=random.uniform(-1.5, 1.5)):
            bm = bmesh.new()
            Y, I = runda(.21, .13, .016, 0, 0, 2), runda(.165, .088, .010, 0, 0, 2)
            R = [[bm.verts.new((x * q, y * q, z)) for x, y in K] for K, z, q in ((I, 0, 1), (Y, .0232, 1.008), (Y, .024, 1), (I, .0014, .996))]
            for a, c in zip(R, R[1:]):
                for k in range(len(a)):
                    bm.faces.new([a[k], a[(k + 1) % len(a)], c[(k + 1) % len(a)], c[k]])
            bm.faces.new(R[0]); bm.faces.new(R[-1])
            obj(bm, "Papper", 40)


def brodpase():
    """Genomskinlig påse visas som bröd i rader med etikett."""
    with grupp() as g, med(niva=0):
        korvform(.145, .024, "Brod", 10, 0, 3, .85)
    kopior(g, [(-.08 + k * .155, -.052 + r * .046, .021 + z * .038, random.uniform(-3, 3)) for z in range(2) for r in range(3) for k in range(2)])


def lask_back():
    b, dj, h = .40, .30, .27
    for s in (-1, 1):
        with at(rx=90):
            platta([(-b / 2, 0), (b / 2, 0), (b / 2, h), (-b / 2, h)], s * (dj / 2) - .006, s * (dj / 2) + .006, "PlastRod", .003, 2, [runda(.11, .035, .012, 0, h - .045), runda(.30, .085, .012, 0, h * .42)])
        with at(rx=90, rz=0), at(ry=90):
            platta([(-dj / 2, 0), (dj / 2, 0), (dj / 2, h), (-dj / 2, h)], s * (b / 2) - .006, s * (b / 2) + .006, "PlastRod", .003, 2, [runda(.10, .035, .012, 0, h - .045), runda(.20, .085, .012, 0, h * .42)])
    lada(-b / 2, b / 2, -dj / 2, dj / 2, 0, .012, "PlastRod", .003, 1)


# ================================================================== LÄSKKYL (lokalt: golv z = 0, front mot -Y i y = 0)
def laskkyl(flaskor):
    b, dj, h = .70, .545, 1.95
    with med(niva=2, dens=.5):
        for s in (-1, 1):
            lada(*sorted((s * b / 2, s * (b / 2 - .035))), .030, dj, .07, h, "LackVit", .008, 3)
        lada(-b / 2 + .034, b / 2 - .034, dj - .03, dj, .10, h, "KylVit", 0)
        lada(-b / 2 + .034, b / 2 - .034, .035, dj, h - .17, h - .001, "LackVit", .004, 2)
        lada(-b / 2 + .034, b / 2 - .034, .035, dj, .10, .20, "KylVit", .004, 2)
        lada(-b / 2 + .002, b / 2 - .002, .050, dj, 0, .12, "PlastSvart", .004, 1)                        # sockel med galler
    with med(niva=0):
        for k in range(7):
            lada(-b / 2 + .03, b / 2 - .03, .044, .052, .018 + k * .014, .025 + k * .014, "PlastSvart", .002, 1)
    # lysande huvud, välvt
    with med(niva=2):
        profil([(.034, h - .165), (.004, h - .160), (-.012, h - .085), (.004, h - .008), (.034, h - .002)], -b / 2, b / 2, "LackVit", .004, 2)
    with at(0, 0, h - .084), med(niva=2):
        for a, c, y0, y1 in ((-.066, 0, .0055, -.0108), (0, .066, -.0108, .0045)):
            bm = bmesh.new()
            u = bm.loops.layers.uv.new("UVMap")
            q = kit.RUTOR["kylhuvud"]
            f = bm.faces.new([bm.verts.new(p) for p in ((-.32, y0 - .0042, a), (.32, y0 - .0042, a), (.32, y1 - .0042, c), (-.32, y1 - .0042, c))])
            v = [q[1] + (q[3] - q[1]) * (z + .066) / .132 for z in (a, c)]
            for l, uv in zip(f.loops, ((q[0], v[0]), (q[2], v[0]), (q[2], v[1]), (q[0], v[1]))):
                l[u].uv = uv
            bm.transform(T[-1])
            kit._obj(bm, "Ljus", 60)["atlas"] = "G"
    # hyllor med galler och varor
    HZ = [.215, .515, .815, 1.115, 1.415]
    for i, z in enumerate(HZ):
        with med(niva=1):
            for y in (.075, .20, .33, .48):
                ror([(-b / 2 + .036, y, z), (b / 2 - .036, y, z)], .003, "Krom", 6)
            lada(-b / 2 + .036, b / 2 - .036, .062, .066, z - .018, z + .014, "PlastVit", .001, 1)
        with med(niva=0):
            with grupp() as g:
                ror([(0, .068, .002), (0, .50, .002)], .0014, "Krom", 4)
            kopior(g, [(-.30 + k * .025, 0, z, 0) for k in range(25)])
    # dörr: aluminiumram, gummilist, glas, handtag
    y0, y1 = -.012, .028
    X, Z0, Z1 = b / 2 - .003, .125, h - .175
    with med(niva=2):
        for s in (-1, 1):
            lada(*sorted((s * X, s * (X - .042))), y0, y1, Z0, Z1, "PlastMork", .005, 3)
        lada(-X + .041, X - .041, y0, y1, Z0, Z0 + .055, "PlastMork", .005, 3)
        lada(-X + .041, X - .041, y0, y1, Z1 - .045, Z1, "PlastMork", .005, 3)
    glas(-X + .04, X - .04, y0 + .012, Z0 + .05, Z1 - .04)
    ror([(-X + .021, y0 + .002, .80), (-X + .021, y0 - .038, .80), (-X + .021, y0 - .038, 1.20), (-X + .021, y0 + .002, 1.20)], .010, "Krom", 12, .025, 6)
    with med(niva=0):
        bild("alder", .13, .087, cx=.18, cz=1.50, y=y0 + .0105)
        bild("elskylt", .05, .05, cx=.235, cz=.155, y=y0 - .0008)
    lagg = {i: [] for i in range(6)}
    for i, z in enumerate(HZ[:4]):
        for k in range(8):
            n = (k // 2 + i * 2) % 6
            for r in range(3 if (k + i) % 3 else 2):
                if not (i == 2 and k in (4, 5) and r == 0):                                          # några är sålda
                    lagg[n].append((-.265 + k * .0757, .118 + r * .072, z + .003, random.uniform(-40, 40)))
    return lagg, HZ


# ================================================================== FLÄKTKÅPA (husets koordinater)
def flakt():
    x0, x1, y0, y1, z0, z1 = -1.60, -.15, YI - .55, YI - .006, 2.03, 2.36
    with med(atlas="A", niva=2):
        profil([(y0, z0), (y0 + .012, z0), (y0 + .012, z0 + .087), (y0 + .283, z1 - .012), (y1, z1 - .012), (y1, z1), (y0 + .28, z1), (y0, z0 + .092)], x0 + .002, x1 - .002, "RostfriFett", 0)
        for x in (x0, x1 - .010):
            profil([(y0 + .001, z0), (y1, z0), (y1, z1 - .001), (y0 + .281, z1 - .001), (y0 + .001, z0 + .091)], x, x + .010, "RostfriFett", .002, 2)
        lada(x0 + .002, x1 - .002, y0 + .003, y0 + .030, z0 - .002, z0 + .010, "RostfriFett", .003, 2)           # fettränna
        rlada(-1.05, -.75, YI - .24, YI - .008, z1 - .002, TAK - .006, .02, "RostfriZ", 0)
        lada(-1.07, -.73, YI - .26, YI - .006, z1 - .001, z1 + .018, "RostfriZ", .003, 2)
    # fettfilter: fyra kassetter med lameller, lutade
    n = 4
    w = (x1 - x0 - .06) / n
    with grupp() as g, med(atlas="A", niva=1):
        L = .44
        for a in (-w / 2 + .006, w / 2 - .020):
            lada(a, a + .014, 0, L, 0, .022, "RostfriFett", .002, 1)
        for a in (0, L - .014):
            lada(-w / 2 + .006, w / 2 - .006, a, a + .014, 0, .022, "RostfriFett", .002, 1)
        with med(niva=0):
            for k in range(13):
                with at(0, .022 + k * .0315, .004, rx=28):
                    lada(-w / 2 + .019, w / 2 - .019, 0, .026, 0, .002, "RostfriFett", 0)
        lada(-w / 2 + .012, w / 2 - .012, .008, L - .008, .020, .021, "Gjutjarn", 0)
        ror([(-.04, .06, 0), (-.04, .06, -.016), (.04, .06, -.016), (.04, .06, 0)], .003, "Krom", 7, .008, 3)
    kopior(g, [(x0 + .03 + w * (i + .5), y0 + .045, z0 + .035, 0, 24) for i in range(n)])
    with med(niva=1):                                                                               # lampa och knappar
        with at(-.88, y0 + .075, z0 + .055, rx=24):
            lada(-.20, .20, -.028, .028, -.030, .002, "Lampglas", .012, 3)
        with med(niva=0):
            for k, m in enumerate(("PlastSvart", "PlastSvart", "PlastRod")):
                lada(-.36 + k * .045, -.33 + k * .045, y0 - .004, y0 + .002, z0 + .035, z0 + .055, m, .002, 1)
            bild("marke", .10, .025, cx=-1.42, cz=z0 + .045, y=y0 - .0008)


# ================================================================== DISKHO, HYLLA, VÄGG
def diskho():
    """Nedsänkt ho i bakre bänken, mitten i lokalt origo = hålets mitt, z = 0 vid skivan."""
    w, l, dd = .44, .36, .17
    platta(runda(w + .034, l + .034, .052), -.0005, .0022, "Hink", .0012, 1, [runda(w - .004, l - .004, .036)])
    bm = bmesh.new()
    R = [(1, 0, .034), (.985, -.02, .034), (.95, -dd + .022, .040), (.91, -dd + .004, .046), (.84, -dd, .05)]
    V = [[bm.verts.new((x, y, z)) for x, y in runda(w * q, l * q, r, 0, 0, 5)] for q, z, r in R]
    for a, c in zip(V, V[1:]):
        for i in range(len(a)):
            bm.faces.new([a[i], c[i], c[(i + 1) % len(a)], a[(i + 1) % len(a)]])
    bm.faces.new(V[-1])
    bm.transform(T[-1])
    bm.normal_update()
    for f in bm.faces:                                                                              # normalerna inåt/uppåt
        c = f.calc_center_median() - (T[-1] @ Vector((0, 0, -dd / 2)))
        if f.normal.dot(c) > 0:
            f.normal_flip()
    kit._obj(bm, "Hink", 50)
    with at(0, 0, -dd + .0008):
        svarv([(.042, 0), (.041, .0025), (.030, .003), (.028, .0005), (0, .0005)], "Krom", 20, False)
    with at(0, l / 2 + .034, 0):                                                                     # blandare
        svarv([(.026, 0), (.026, .006), (.019, .010), (.019, .075), (.015, .082), (0, .083)], "Krom", 18)
        ror([(0, 0, .07), (0, 0, .27), (0, -.10, .325), (0, -.19, .29), (0, -.20, .235)], .0105, "Krom", 12, .09, 8)
        with at(0, -.20, .232):
            svarv([(.0125, -.012), (.0125, .010), (.0105, .012)], "Krom", 14)
        with at(0, 0, .078, rx=22):
            ror([(0, 0, 0), (0, -.030, .014), (0, -.085, .020)], .0065, "Krom", 9, .02, platt=.6)
    with med(niva=0):                                                                                # disk i hon
        with at(-.09, .02, -dd + .004, rx=6):
            svarv([(0, .001), (.060, 0), (.066, .003), (.105, .020), (.107, .022), (.104, .0225), (.066, .006), (0, .005)], "PlastVit", 24, False)
        with at(.10, -.05, -dd + .010, rz=30, rx=10):
            svarv([(.045, 0), (.050, .004), (.052, .060), (.050, .061), (.048, .006), (0, .005)], "Rostfri", 20, False)
            ror([(0, .05, .05), (0, .16, .085)], .006, "PlastSvart", 8)


def sprej(etik, mat, spruta=True):
    svarv([(.030, 0), (.034, .004), (.034, .115), (.028, .140), (.013, .160), (.012, .172)], mat, 18)
    with med(niva=0), at(z=.068):
        bild(etik, .062, .080, boj=.0347, n=8)
    if spruta:
        lada(-.011, .011, -.045, .030, .172, .200, "PlastVit", .006, 3)
        lada(-.007, .007, -.058, -.044, .184, .196, "PlastRod", .002, 2)
        ror([(0, -.020, .176), (0, -.034, .158), (0, -.030, .138)], .0045, "PlastRod", 7, .01)
    else:
        svarv([(.014, .170), (.014, .186), (.006, .190), (.006, .204), (0, .205)], "PlastRod", 14)


def hyllplan():
    """Vägghylla ovanför mikron och diskhon, med varor."""
    x0, x1, z, dj = -.06, 1.40, 1.70, .27
    with med(atlas="A", niva=2):
        lada(x0, x1, YI - .006 - dj, YI - .007, z - .022, z, "Bjork", .002, 2)
    for x in (x0 + .15, (x0 + x1) / 2, x1 - .15):
        with med(niva=1):
            lada(x - .010, x + .010, YI - .012, YI - .006, z - .20, z - .022, "LackVit", .002, 1)
            profil([(YI - .012, z - .19), (YI - .012, z - .175), (YI - .03 - dj * .72, z - .0225), (YI - .04 - dj * .78, z - .0225)], x - .004, x + .004, "LackVit", 0)
            for q in (.05, .15):
                skruv(x, z - q, YI - .012)
    y = YI - .006 - dj / 2
    with at(.065, y, z):
        hinkburk("gurka", "PlastVit", .235, .108, "PlastGron")
    with at(.300, y, z, rz=8):
        hinkburk("lok", "PlastVit", .205, .100, "PlastGul")
    with at(.475, y - .02, z):
        muggtorn(14)
    with at(.560, y + .02, z):
        muggtorn(10)
    with at(.72, y, z, rz=-4):                                                                       # potatismos och kaffe i kartong/påse
        lada(-.075, .075, -.055, .055, 0, .225, "Kartong", .003, 2)
        bild("mos", .142, .142, cz=.115, y=-.0560)
    with grupp() as g, med(niva=0):
        lada(-.045, .045, -.030, .030, 0, .125, "Halslang", .010, 3)
        with at(z=.060):
            bild("kaffe", .080, .092, y=-.0308)
    with at(.89, y - .03, z):
        kopior(g, [(0, 0, 0, 5), (.105, .01, 0, -6), (.05, .075, 0, 2), (.052, -.0, .127, 14)])
    kartong(1.215, y, z, .27, .22, .19, 3, "korvkartong")


def kartong(x, y, z, b, dj, h, rz=0, etik=None, oppen=False):
    with at(x, y, z, rz=rz):
        if oppen:
            for s in (-1, 1):
                lada(*sorted((s * b / 2, s * (b / 2 - .005))), -dj / 2, dj / 2, 0, h, "Kartong", .001, 1)
                lada(-b / 2, b / 2, *sorted((s * dj / 2, s * (dj / 2 - .005))), 0, h, "Kartong", .001, 1)
                with at(0, s * dj / 2, h, rx=s * -128):
                    lada(-b / 2 + .002, b / 2 - .002, *((-dj * .42, 0) if s > 0 else (0, dj * .42)), -.002, .002, "Kartong", .001, 1)
            lada(-b / 2, b / 2, -dj / 2, dj / 2, 0, .005, "Kartong", 0)
        else:
            lada(-b / 2, b / 2, -dj / 2, dj / 2, 0, h, "Kartong", .004, 2)
            with med(niva=0):
                lada(-b / 2 - .0006, b / 2 + .0006, -.024, .024, h - .05, h + .0008, "Papper", .0005, 1)          # tejp
        if etik:
            bild(etik, min(b * .78, .24), min(b * .78, .24) * .68, cz=h * .50, y=-dj / 2 - .0008)


def pappershallare():
    """Handduksrulle på väggen: rulle, bygel och en hängande flik. Origo på väggen, front -Y."""
    for s in (-1, 1):
        lada(*sorted((s * .130, s * .136)), -.105, 0, -.03, .03, "LackVit", .002, 2)
    lada(-.136, .136, -.005, 0, -.03, .03, "LackVit", .002, 1)
    with at(0, -.075, 0, ry=90):
        svarv([(.018, -.118), (.056, -.118), (.056, .118), (.018, .118)], "Papper", 28, False)
        svarv([(.018, -.126), (.018, .126)], "Kartong", 14)
    with med(niva=3):
        duk(.23, .2, "Papper", lambda u, v: (-.115 + .23 * u, -.1315 + .004 * sin(v * 5) + .003 * sin(u * 9) * v, -.0 - .15 * v), 8, 8, .0008)


def krokar():
    """Kroklist med förkläde och handduk på västra väggen. Lokalt: vägg y = 0, front -Y."""
    lada(-.32, .32, -.018, 0, -.035, .035, "Bjork", .004, 2)
    for x in (-.24, -.08, .08, .24):
        ror([(x, -.018, .010), (x, -.050, .006), (x, -.058, -.018), (x, -.040, -.026)], .0045, "Krom", 8, .015, 4)
        skruv(x, .022, -.018)

    def f(u, v):
        b = .10 + .36 * min(1, v * 1.7) ** .8
        x = (u - .5) * b
        return (x - .16, -.045 - .018 * sin(u * 15 + v * 2) * min(1, v * 2) - .012 * sin(u * 31) * v, -.015 - .80 * v + .02 * abs(u - .5))
    with med(niva=3):                                       # 3 = LOD0 och 1, förenklas aldrig (tunna tyg går sönder)
        duk(1, 1, "Forklade", f, 24, 9, .0016)
    ror([(-.205, -.045, -.02), (-.24, -.050, .008), (-.275, -.046, -.05)], .0035, "Forklade", 6, .03)
    with med(niva=3):
        duk(1, 1, "Handduk", lambda u, v: (.16 + (u - .5) * (.07 + .17 * min(1, v * 2)) + .0, -.042 - .015 * sin(u * 13 + 1) * min(1, v * 2.5), -.010 - .46 * v), 18, 7, .0016)
    with at(.24, -.050, -.02), med(niva=0):                                                            # nycklar
        with at(rx=90):
            svarv([(.0135, -.001), (.015, 0), (.0135, .001), (.012, 0), (.0135, -.001)], "Krom", 14, False)
        for k, a in enumerate((-14, 4, 18)):
            with at(0, -.004 * k, -.012, ry=a):
                lada(-.010, .010, -.0012, .0012, -.026, -.002, "Krom", .001, 1)
                lada(-.0035, .0035, -.001, .001, -.058, -.024, "Krom", .0004, 1)
        rlada(-.020, .020, -.020, -.017, -.085, -.050, .001, "PlastRod", .001, 2, 1)


def flugfangare():
    """Insektsfälla med blått lysrör och galler. Vägg y = 0."""
    lada(-.24, .24, -.10, 0, .135, .16, "LackVit", .005, 3)
    lada(-.24, .24, -.10, 0, -.16, -.135, "LackVit", .005, 3)
    for s in (-1, 1):
        lada(*sorted((s * .24, s * .222)), -.10, 0, -.14, .14, "LackVit", .004, 2)
    lada(-.225, .225, -.012, 0, -.14, .14, "Alu", 0)
    for z in (-.06, .06):
        with at(0, -.045, z, ry=90):
            svarv([(.013, -.215), (.013, .215)], "Lila", 14)
    with med(niva=0):
        with grupp() as g:
            ror([(0, -.092, -.137), (0, -.092, .137)], .0016, "Krom", 5)
        kopior(g, [(-.21 + k * .0175, 0, 0, 0) for k in range(25)])


def elcentral():
    lada(-.15, .15, -.085, 0, -.20, .20, "PlastGra", .010, 3)
    lada(-.135, .135, -.094, -.080, -.185, .185, "PlastGra", .005, 3)
    with med(niva=0):
        bild("elskylt", .05, .05, cx=-.09, cz=.14, y=-.0948)
        lada(.112, .124, -.104, -.092, -.03, .03, "PlastSvart", .003, 2)
        for x in (-.06, 0, .06):
            ror([(x, -.04, .20), (x, -.04, .34)], .009, "PlastGra", 10)


def godishylla():
    """Trappställ med godis och cigarettfack. Front -Y."""
    for s in (-1, 1):
        profil([(-.13, 0), (.13, 0), (.13, .33), (.10, .33), (-.13, .06)], *sorted((s * .205, s * .199)), "PlastMork", .002, 1)
    for r in range(4):
        y, z = -.105 + r * .058, .030 + r * .072
        lada(-.20, .20, y - .024, y + .034, z - .006, z, "PlastMork", .001, 1)
        lada(-.20, .20, y - .027, y - .024, z - .006, z + .018, "PlastVit", .001, 1)
        for k in range(3):
            i = (r * 2 + k) % 6
            for q in range(3):
                with at(-.132 + k * .132, y - .013 + q * .013, z + .002, rx=-16, rz=random.uniform(-2, 2)), med(niva=0):
                    lada(-.058, .058, 0, .009, 0, .042, "PlastMork", .003, 1)
                    bild(f"godis{i}", .114, .040, cz=.021, y=-.0006)
    with at(0, .10, .33):
        lada(-.205, .205, -.03, .035, -.006, .0, "PlastMork", .001, 1)
        lada(-.200, .200, -.012, .030, 0, .085, "PlastMork", .002, 1)
        bild("cig", .398, .084, cz=.0425, y=-.0128)


def skarbrada_mm():
    with at(rz=3):
        rlada(-.20, .20, -.14, .14, 0, .018, .02, "Skarbrada", .003, 4, 2)
        with at(z=.018), med(niva=0):
            with grupp() as g:                                                                      # tomatskivor
                svarv([(0, 0), (.026, 0), (.029, .002), (.029, .005), (.026, .0065), (0, .006)], "Tomat", 18)
            kopior(g, [(-.13 + k * .018, .055 - .004 * k, .001 + .0045 * k, k * 30, 14) for k in range(6)])
            for k in range(7):
                with at(.02 + random.uniform(-.035, .035), .055 + random.uniform(-.03, .03), .008 + k * .003, rz=k * 51, rx=random.uniform(-14, 14)):
                    duk(1, 1, "Sallad", lambda u, v: ((u - .5) * .09, (v - .5) * .075, .010 * sin(u * 14 + k) * abs(v - .5) * 2 + .008 * sin(v * 17) * abs(u - .5) * 2), 9, 8, .0012)
            with at(.125, .06, .022):
                klump(.031, "Lok", 1, 1, .85, .08, 3)
            with at(-.02, -.075, .003, rz=8):                                                      # kockkniv
                platta([(-.02, -.018), (.10, -.018), (.165, -.004), (.185, .012), (-.02, .012)], 0, .0018, "Rostfri", .0005, 1)
                lada(-.135, -.018, -.012, .012, -.003, .015, "PlastSvart", .005, 3)
                for q in (-.11, -.075, -.04):
                    with at(q, 0, .0148):
                        svarv([(.003, 0), (.003, .0006), (0, .0007)], "Krom", 8)


def soptunna():
    svarv([(.125, 0), (.130, .005), (.160, .46), (.168, .465), (.168, .485), (.160, .488)], "PlastGra", 26, True)
    svarv([(.170, .480), (.170, .500), (.150, .545), (.085, .575), (.075, .572), (.070, .560)], "PlastMork", 26, False)
    duk(1, 1, "Halslang", lambda u, v: ((.169 + .006 * sin(u * 60) * v) * cos(u * 2 * pi), (.169 + .006 * sin(u * 60) * v) * sin(u * 2 * pi), .482 - .055 * v - .010 * sin(u * 19)), 48, 4)
    svarv([(.0, .555), (.080, .555)], "Halslang", 20, False)


# ================================================================== UTSIDAN (samma mått som KORVKIOSK i smaobjekt.py, som hoppar över just de här ytorna)
KX, KY, HX0, HX1, HY0, HY1, DW, DT = 2.30, 1.40, -1.75, .95, F + .95, F + 2.10, 1.14, F + 2.135


def yta(P, mat):
    """En plan yta, moturs sedd utifrån."""
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in P])
    return kit._obj(bm, mat, 40, False)


def fasader():
    with med(atlas="C", niva=3):
        for a, b, c, e in ((-KX, HX0, F, TAK), (HX1, KX, F, TAK), (HX0, HX1, F, HY0), (HX0, HX1, HY1, TAK)):
            yta([(a, -KY, c), (b, -KY, c), (b, -KY, e), (a, -KY, e)], "Fasad")
        yta([(KX, KY, F), (-KX, KY, F), (-KX, KY, TAK), (KX, KY, TAK)], "Fasad")
        yta([(-KX, KY, F), (-KX, -KY, F), (-KX, -KY, TAK), (-KX, KY, TAK)], "FasadY")
        for a, b, c in ((-KY, -DW / 2, F), (DW / 2, KY, F), (-DW / 2, DW / 2, DT)):
            yta([(KX, a, c), (KX, b, c), (KX, b, TAK), (KX, a, TAK)], "FasadY")
        x, y, z = KX + .10, KY + .10, TAK + .0005                                                    # takfotens undersida
        for a, b, c, e in ((-x, x, -y, -KY), (-x, x, KY, y), (-x, -KX, -KY, KY), (KX, x, -KY, KY)):
            yta([(a, e, z), (b, e, z), (b, c, z), (a, c, z)], "Skarm")
        fy, fz = -KY - .03, HY1 + .055                                                                # uppfälld lucka
        profil([(fy, fz), (fy - 1.0, fz + .16), (fy - 1.0, fz + .195), (fy, fz + .035)], HX0 - .05, HX1 + .05, "Skarm", 0)
        lada(HX0 - .10, HX1 + .10, -KY - .34, -KY - .0125, HY0 - .045, HY0 - .001, "Rostfri", .003, 2)       # serveringsdisken och fönsterblecket
        lada(HX0 + .002, HX1 - .002, -KY - .012, -KY + .14, HY0 + .0005, HY0 + .02, "Rostfri", .002, 1)


# ================================================================== ALLT PÅ PLATS
def bygg():
    rum()
    top = F + .86
    # främre bänken: lokalt x speglas eftersom den vrids 180 grader
    with at(0, -YI + .006, 0, rz=180):
        bank(-1.10, [(.45, "lador"), (.60, "dubbel"), (.62, "hylla"), (.60, "dubbel"), (1.005, "dubbel")], .56, top)
    with at(0, YI - .006, 0):
        bank(-2.175, [(.60, "dorr"), (.80, "dubbel"), (.60, "hylla"), (.50, "lador"), (1.10, "dubbel")], .51, top)
    kol(-XI, 1.10, -YI, -YI + .60, F, BZ)
    kol(-XI, 1.44, YI - .55, YI, F, BZ)
    with at(0, 0, 0, rz=180):
        skiva(-1.14, XI - .006, YI - .60, YI - .0065, top, BZ, upp=0)
    HX, HY = .98, YI - .285
    skiva(-XI + .006, 1.44, YI - .55, YI - .0065, top, BZ, [runda(.44, .36, .034, HX, HY)], upp=.055)
    # --- främre bänken (föremålen vänder fronten mot gången, +Y)
    fram = lambda x, y, rz=0: at(x, y, BZ, rz=180 + rz)
    with fram(-1.36, -YI + .305):
        grill()
    with fram(-.70, -YI + .285):
        gryta()
    with fram(.30, -YI + .315, 4):
        kassa()
    with fram(.665, -YI + .36, -10):
        kortterminal()
    with fram(-1.93, -YI + .30):
        godishylla()
    with fram(.93, -YI + .24, 6):
        kaffebryggare()
    # brickor, servetter och såser mellan grytan och kassan
    with fram(-.23, -YI + .20, 88):
        bricka(9)
    with fram(-.10, -YI + .47, 12), med(niva=0):
        bricka(1)
        with at(0, .012, .004):
            korvform(.165, .030, "Brod", 14, .004, 4, .75)
            with at(0, -.004, .024):
                korvform(.20, .0135, "Korv", 14, .008)
                for k in range(9):
                    with at(-.075 + k * .0175, 0, .0135, rz=50 if k % 2 else -50):
                        korvform(.026, .0034, "Senap", 6, 0, 2)
    for x, m in ((-.36, "PlastGul"), (-.29, "PlastRod")):
        with at(x, -YI + .545, BZ):
            klamflaska(m)
    # --- serveringsdisken utanför luckan: pumphinkar och servettställ
    UZ = 1.0998
    for x, m, e, i in ((.80, "PlastRod", "ketchup", "Ketchup"), (.60, "PlastGul", "senap", "Senap")):
        with at(x, -1.545, UZ, s=.80):
            pumphink(m, e, i)
    with at(-1.62, -1.55, UZ, s=.80):
        pumphink("PlastRod", "ketchup", "Ketchup")
    for x in (.40, -1.38):
        with at(x, -1.55, UZ, rz=5):
            servettstall()
    # --- bakre bänken
    bak = lambda x, y, rz=0: at(x, y, BZ, rz=rz)
    with bak(-1.90, YI - .30):
        skarbrada_mm()
    with bak(-1.10, YI - .265):
        stekbord()
    with bak(-.42, YI - .265):
        fritos()
    with bak(.31, YI - .245, -2):
        mikro()
    with bak(HX, HY):
        diskho()
    with bak(.655, YI - .115, 14):
        sprej("diskmedel", "PlastGron", False)
    with bak(.725, YI - .085, -8):
        sprej("sprit", "PetKlar")
    with bak(1.30, YI - .30, 5), med(niva=1):                                                         # diskställ med tallrikar och muggar
        for y in (-.13, 0, .13):
            ror([(-.075, y, .012), (.075, y, .012)], .0028, "Krom", 6)
        for s in (-1, 1):
            ror([(s * .075, -.15, .012), (s * .075, .15, .012), (s * .075, .15, .10), (s * .075, -.15, .10), (s * .075, -.15, .012)], .0032, "Krom", 7, .02)
        with grupp() as g, med(niva=0):
            svarv([(0, .001), (.055, 0), (.062, .003), (.100, .016), (.102, .018), (.099, .0185), (.062, .006), (0, .005)], "PlastVit", 22, False)
        kopior(g, [(0, -.10 + k * .036, .105, 0, 82 + k) for k in range(5)])
    with bak(-.10, YI - .43), med(niva=0):                                                            # saltströare vid fritösen
        svarv([(.028, 0), (.030, .003), (.027, .085), (.029, .087), (.029, .105), (.020, .116), (0, .119)], "Rostfri", 18)
    with bak(-1.60, YI - .47, 20), med(niva=0):                                                       # disktrasa
        duk(1, 1, "Handduk", lambda u, v: ((u - .5) * .20, (v - .5) * .15, .004 + .007 * (1 + sin(u * 9 + v * 5)) * (.4 + v)), 16, 12, .0025)
    for x, y, m in ((-1.585, YI - .10, "PlastGul"), (-1.660, YI - .11, "PlastRod")):
        with at(x, y, BZ):
            klamflaska(m)
    flakt()
    hyllplan()
    # rostfri plåt på väggen bakom stekbord och fritös
    with med(atlas="A", niva=2):
        lada(-1.62, -.13, YI - .009, YI - .006, BZ + .055, 2.04, "RostfriFett", 0)
    for x in (-1.60, -.88, -.15):
        for z in (1.16, 1.60, 2.0):
            skruv(x, z, YI - .009, .005)
    # --- läskkylen i hörnet
    fl = None
    with at(1.82, .705, F + .004):
        lagg, HZ = laskkyl(fl)
    for i, g in enumerate(flaskset()):
        if lagg[i]:
            with at(1.82, .705, F + .004):
                kopior(g, lagg[i])
    bu = [burk(i) for i in (0, 1, 3)]
    with at(1.82, .705, F + .004):
        for i, g in enumerate(bu):
            kopior(g, [(-.268 + k * .0765, .115 + r * .072, HZ[4] + .003, random.uniform(-60, 60)) for k in range(8) for r in range(3) if (k // 3) == i])
    kol(1.46, XI, .70, YI, F, F + 1.95)
    with at(1.83, 1.0, F + 1.956):
        kartong(0, 0, 0, .40, .30, .20, 9, "brodpase")
    # --- öppna hyllorna under bänkarna
    with at(0, -YI + .006, 0, rz=180):                                                                # främre: hylla på lokalt x -.05...57
        zz = F + .118
        kartong(.10, -.30, zz, .26, .32, .24, 0, "korvkartong")
        kartong(.41, -.31, zz, .27, .30, .21, 2, None, True)
        with at(.41, -.31, zz + .06):
            brodpase()
        with at(.09, -.30, F + .478):
            brodpase()
        with at(.36, -.32, F + .478, rz=2):
            kartong(0, 0, 0, .28, .26, .17, 0, "brodpase")
    with at(0, YI - .006, 0):                                                                         # bakre: lokalt x -.775..-.175
        for x, r in ((-.65, 4), (-.42, -6)):
            with at(x, -.28, F + .118, rz=r):
                rlada(-.095, .095, -.085, .085, 0, .245, .025, "PlastGul", .008, 4, 3)
                svarv([(.022, .243), (.022, .268), (0, .269)], "PlastRod", 14)
                ror([(0, .02, .243), (0, .03, .275), (0, .075, .275), (0, .078, .24)], .008, "PlastGul", 9, .02)
                bild("frityr", .15, .15, cz=.115, y=-.0858)
        with at(-.60, -.27, F + .478):
            for k in range(3):
                with at(z=k * .012):
                    platta(runda(.30, .22, .02), 0, .010, "Alu", .002, 1)
        with at(-.33, -.26, F + .478):
            muggtorn(16)
        with at(-.24, -.24, F + .478):
            muggtorn(9)
    # --- väggar
    with at(-XI + .006, .10, 1.86, rz=90):                                                           # västra väggen, vänd mot +X
        with at(0, 0, .30 - .08):
            lada(-.465, .465, -.024, 0, -.235, .235, "Alu", .004, 2)
            with med(niva=2):
                bild("meny", .90, .435, "Ljus", y=-.0248)
        with at(-.02, 0, -.215):
            krokar()
    with at(-XI + .006, .10, 1.0, rz=90), med(niva=1):
        for n, x, z, w, h, rz in (("schema", .55, .52, .30, .214, 1.5), ("egenkontroll", -.62, .46, .21, .294, -1), ("vykort0", .50, .29, .15, .10, -4), ("vykort1", .63, .20, .15, .10, 3), ("vykort3", .49, .16, .15, .10, 2)):
            with at(x, -.0008 - .0007 * (n[-1] in "13"), z, ry=rz):
                bild(n, w, h)
    with at(1.30, -YI + .006, 0, rz=180), med(niva=1):                                                # framväggen bredvid dörren (vänd mot +Y)
        with at(0, -.0008, 1.78):
            bild("lopsedel", .42, .60)
        with at(-.42, -.0008, 1.84, ry=1.5):
            bild("tvatta", .21, .294)
        with at(-.42, -.0008, 1.50, ry=-2):
            bild("kalender", .20, .30)
        with at(-.70, 0, 1.95):
            elcentral()
        with at(-.02, 0, 1.27):
            uttag(0, 0, 0, 0)
    with at(0, YI - .006, 0), med(niva=1):                                                            # bakväggen
        uttag(-.075, 1.27, 0)
        uttag(.60, 1.40, 0, 0)
        with at(1.24, 0, 1.435):                                                                        # till höger om blandaren, fritt från pipen
            pappershallare()
        for n, x, z, w in (("notis0", -.08, 1.50, .078), ("notis1", .80, 1.51, .078), ("notis2", .87, 1.42, .078)):
            with at(x, -.0009, z, ry=random.uniform(-5, 5)):
                bild(n, w, w)
        for n, x, w, h in (("alder", -1.92, .22, .147),):
            with at(x, -.0009, 1.86):
                bild(n, w, h)
        with at(-1.90, 0, 2.29):
            flugfangare()
    sladd([(-.075, YI - .045, 1.27), (-.075, YI - .055, 1.16), (.02, YI - .055, 1.10), (.12, YI - .05, 1.12)])
    # bongar på en list över luckan
    x0, x1, z0, z1 = LUCKA
    with at(-.10, -YI + .012, z1 + .075, rz=180):
        lada(-.40, .40, -.022, 0, -.012, .012, "Alu", .004, 2)
        with med(niva=0):
            for k, x in enumerate((-.30, -.17, .05, .22, .31)):
                with at(x, -.0235 - .0006 * k, -.075 - .004 * k, rx=2 + k):
                    bild("bong", .068, .172)
    with at(-1.955, -YI + .006, 0, rz=180), med(niva=1):
        with at(0, -.0009, 1.72):
            bild("glass", .27, .338)
    # --- golvet
    with at(1.30, -1.06, G0):
        soptunna()
        kol(1.13, 1.47, -1.23, -.89, F, F + .56)
    fasader()
    return KOL
