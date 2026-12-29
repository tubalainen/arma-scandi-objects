"""Slitaget på transformatorstationerna, olika på de fyra husen: T putsat torn, R tegeltorn, S stort ställverk, N ställverk med torn. Skött i 30 till 40 år, varken nytt eller övergivet."""
import form, math
from form import ruta, at
import patina as p
import ute

v = lambda x, z, yaw: at(x, z, 0, rz=-yaw)


def pyramid(a, z0, z1, fas):
    for i, rz in enumerate((0, 90, 180, 270)):
        L = (a * a + (z1 - z0) ** 2) ** .5; n = (0, z1 - z0, a); e = .004; w = lambda x, l: (x / 3.68 + fas + i * .29, l / 4 + i * .4)
        with at(rz=rz): ruta([(a, a + e, z0 + e), (-a, a + e, z0 + e), (0, e, z1 + e)], [w(a, 0), w(-a, 0), w(0, L)], "pplat", n); ruta([(1.99, 1.99 + e, 3.79 + e), (-1.99, 1.99 + e, 3.79 + e), (-1.50, 1.50 + e, 3.985 + e), (1.50, 1.50 + e, 3.985 + e)], [w(1.99, 0), w(-1.99, 0), w(-1.5, .53), w(1.5, .53)], "pplat", (0, .37, .93))


def torn(tegel):
    n = "TransformerSubstation_01"; p.stod(n, p.egen(*ute.UTE["Fasad_R" if tegel else "Fasad_T"])); s = "tegel" if tegel else "puts"; F = 1.752; U = 1.552; fas = 4.3 if tegel else 0
    p.vaggar(n, ("Walls",), s, lambda x, z: .385, fas, lambda c, m: c[0] * m[0] + c[2] * m[2] > 1.2); pyramid(2.26, 7.985, 9.80, fas / 7); p.runt(n, None, 3.1, .02, .004, ("Concrete",), lambda c, m: c[1] > 3.0 and abs(m[1]) < .9)
    for rz in (0, 90, 180, 270):                                                                    # listerna: smuts i underkant
        with at(rz=rz): [p.rinn(i + rz // 90, x, 3.795, .13, .5, y=1.983) for i, x in enumerate((-1.5, -.6, .4, 1.4))]; [p.rinn(i + rz // 45, x, 7.94, .2, .6, y=1.958) for i, x in enumerate((-1.3, -.2, 1.1))]
    p.sockel([((-1.79, 1.795), (-.80, 1.795), .38, (0, 1)), ((.80, 1.795), (1.79, 1.795), .38, (0, 1)), ((-1.79, -1.795), (1.79, -1.795), .38, (0, -1)), ((-1.795, -1.79), (-1.795, 1.79), .38, (-1, 0)), ((1.795, -1.79), (1.795, 1.79), .38, (1, 0))])
    p.plan(n, ("Concrete", "Interior"), "pgolv", lambda c, m: c[1] < .3 and abs(c[0]) < 1.6 and abs(c[2]) < 1.6, 3.); p.stig([(0, 2.4), (.05, 1.75)], .0225, 1.0, "gang"); p.stig([(0, 1.45), (.1, .5), (.05, -.6)], .0145, 1.1, "gang", .4); p.flack("olja1" if tegel else "olja0", -.55, -.35, .0150, .55, .5, 40)
    with at(0, U, 0):                                                                               # under reglar och isolatorer
        for i, (x, z) in enumerate(((-1.1, 6.62), (-.35, 6.95), (.5, 6.9), (1.12, 6.60), (.02, 5.55))): p.rinn(i + tegel, x, z, .95 if i % 2 else 1.25, .30, sort="rost" if i in (1, 3) else "regn")
    with at(0, F, 0):
        p.rinn(2, 1.16, 1.40, .62, .36); p.rinn(1, 0, 2.86, .30, .16, sort="rost"); p.rinn(3 - tegel, -1.25, 3.65, .9, .34)
        if not tegel: p.marke("spricka0", -1.05, 2.9, .42, .75); p.rinn(0, .86, 2.40, .8, .16, y=.030)
        else: p.rinn(0, 1.2, 2.7, .8, .3, sort="kalk"); p.marke("lag0", -1.2, 1.5, .5, .36)
    for rz, L in ((90, ((-.7, 3.64, 1.2, "regn"), (.8, 3.64, .8, "regn"), (1.05, 7.35, 1.3, "regn"))), (180, ((-.9, 3.64, .7, "regn"), (.95, 3.64, 1.3, "kalk" if tegel else "regn"))), (270, ((-1.0, 3.64, 1.0, "regn"), (.3, 3.64, .7, "rost")))):
        with at(rz=rz):
            for i, (x, z, h, r) in enumerate(L): p.rinn(i + rz // 90, x, z, h, .34, y=(U if z > 4 else F) + .0065, sort=r)
    if not tegel:
        with at(0, -U, 0, rz=180): p.marke("spricka1", .5, 6.2, .55, 1.0)
        with at(0, -F, 0, rz=180): p.marke("lag1", -.75, 1.75, .8, .55); p.marke("mossa0", .55, .47, 1.3, .22, vand=True)
        with at(-F, 0, 0, rz=90): p.marke("spricka1", -.7, 2.7, .5, .95); p.marke("lag0", .8, 2.2, .7, .5)
    else:
        with at(0, -F, 0, rz=180): p.marke("mossa1", -.2, .50, 2.0, .28); p.marke("lag0", .6, 2.2, .8, .5)
    for x, z, yaw in ((-1.485, 0, 90), (0, -1.485, 0), (1.485, 0, 270)):                              # inne: skavt i axelhöjd, händer vid dörren
        with v(x, z, yaw): p.marke(f"skav{(yaw // 90 + tegel) % 2}", .1 * (yaw // 90 - 1), .92, 2.2, .34, y=.009); p.marke(f"lag{yaw // 90 % 2}", -.5, 2.35, .62, .42, y=.004)
    p.vaggar(n, ("Interior",), "inne", lambda x, z: .02, fas + 1.1, lambda c, m: c[0] * m[0] + c[2] * m[2] < 0)
    with v(-1.485, 1.15, 90): p.marke("hand0", 0, 1.25, .5, .5, y=.009)


def glas(x, z0, b, h): p.marke("glas", x, z0, b, h, y=.0)


def stort():
    n = "TransformerStation_E_01"; p.stod(n, p.egen(*ute.UTE["Fasad_S"])); f, r, b, l = 3.752, 11.252, -3.752, -11.152; g = lambda x, z: 1.065 if (z > 3.5 and x > 3.4) or x > 11 else .375
    p.vaggar(n, ("TransformerStation_01_EXT_Walls",), "tegel", g, 1.7, lambda c, m: not (c[2] > 3.78 and c[1] > 2.6)); p.plan(n, ("TransformerStation_01_EXT_Roof", "TransformerStation_01_EXT_Details", "TransformerStation_01_EXT_Walls"), "pplat", lambda c, m: c[1] > 2.4)
    p.runt(n, None, 3.1, .02, .004, None, lambda c, m: (c[2] > 3.78 or c[2] < -3.9) and (c[1] > 2.6 or c[1] < 1.3 and m[1] < .5))
    p.plan(n, None, "pute", lambda c, m: c[1] < 1.6 and (c[2] > 3.7 or c[2] < -3.8), 2.7, fas=(.3, .1)); p.plan(n, ("TransformerStation_01_INT_Walls", "TransformerStation_01_INT_Details"), "pgolv", lambda c, m: c[1] < 1.0 and abs(c[2]) < 3.7)
    e = .045; p.sockel([((-11.2, f + e), (-10.33, f + e), .37, (0, 1)), ((-7.66, f + e), (3.16, f + e), .37, (0, 1)), ((3.76, f + e), (4.95, f + e), 1.0, (0, 1)), ((7.5, f + e), (7.89, f + e), 1.06, (0, 1)), ((10.51, f + e), (11.3, f + e), 1.06, (0, 1)), ((r + e, -3.79), (r + e, -3.24), 1.06, (1, 0)), ((r + e, -1.76), (r + e, 3.79), 1.06, (1, 0)), ((l - e, -3.79), (l - e, 3.79), .37, (-1, 0)), ((-11.19, b - e), (-9.03, b - e), .37, (0, -1)), ((-7.46, b - e), (-6., b - e), .37, (0, -1)), ((-2., b - e), (11.29, b - e), .37, (0, -1)), ((4.95, 5.2), (10.66, 5.2), .6, (0, 1)), ((4.95, 3.8), (4.95, 5.2), .6, (-1, 0)), ((10.66, 3.8), (10.66, 5.2), .6, (1, 0))])
    with at(0, f, 0):
        for i, (x, z, h, s) in enumerate(((-4.95, 3.86, .8, "rost"), (-2.25, 3.86, 1.0, "rost"), (-3.6, 3.86, .7, "regn"), (-7.02, 1.47, .8, "regn"), (2.2, 1.80, .8, "regn"), (1.6, 2.95, .9, "rost"), (-.2, 2.95, .7, "rost"), (-6.35, 1.0, .5, "regn"), (-4.95, 1.0, .6, "regn"), (-4.3, 1.0, .5, "regn"), (-2.9, 1.0, .6, "regn"), (-.85, 1.0, .5, "regn"), (.7, 3.2, 1.6, "kalk"), (2.9, 3.3, 1.2, "regn"), (7.7, 2.32, .6, "regn"))): p.rinn(i, x, z, h, .30, sort=s)
        p.marke("lag0", .6, 1.5, .9, .55); p.marke("mossa0", -5.2, .45, 1.6, .20); p.marke("mossa1", 2.4, .46, 1.3, .24)
        for x in (-5.69, -3.62, -1.56): glas(x, 2.21, 1.5, 2.25); glas(x + .01, 5.09, 1.5, .5)
    with at(0, b, 0, rz=180):
        for i, x in enumerate((-10.15, -9.4, -8.5, -7.7, -6.75, -6.05)): p.rinn(i, x, 2.38, .8 + .15 * (i % 3), .28)
        p.marke("mossa0", -3.6, .47, 2.6, .30); p.marke("mossa1", 3.0, .47, 1.7, .24); p.rinn(1, 8.25, 2.6, .8, .3, sort="rost"); p.marke("lag1", 1.3, 1.7, 1.1, .7); p.rinn(0, -4.6, 3.4, 1.5, .4, sort="kalk")
    with at(l, 0, 0, rz=90): p.rinn(1, 1.6, 3.2, 1.4, .4, sort="kalk"); p.marke("mossa1", -1.4, .48, 2.4, .3); p.marke("lag0", -.9, 2.4, 1.0, .6)
    with at(r, 0, 0, rz=-90): p.rinn(2, 1.35, 1.66, .6, .34); p.rinn(0, -2.2, 3.3, 1.2, .4)
    for i, (w, P) in enumerate(((1.1, ((-8.2, -3.5), (-8.3, -1.6), (-8.9, .4), (-9.0, 3.4))), (1.2, ((-8.0, .9), (-5.6, .9), (-3.0, .8), (-.6, .7))), (.9, ((-.1, 1.0), (.15, -.8), (.3, -2.7))), (.95, ((.8, -2.5), (2.8, -2.0), (5.4, -2.0), (8.0, -1.75), (10.9, -2.5))))): p.stig(P, .0455 + .0003 * (i % 2), w, "gang", i * .29)
    for x in (-9.7, -8.25): p.stig([(x, 3.5), (x + .03, 2.0), (x - .02, .5)], .0459, .34, "dack", x)
    for i, (x, z, s) in enumerate(((-9.4, .3, 1.0), (-3.0, 1.7, .7), (-1.0, 2.4, .5), (-10.0, -2.2, .7))): p.flack(f"olja{i % 3}", x, z, .0462, s, s * .9, i * 70)
    for i, x in enumerate((6.12, 9.22)): p.flack(f"olja{i}", x + .5, 1.35, .9565, 1.3, 1.0, 20 + i * 120); p.flack(f"olja{i + 1}", x - .8, -.35, .9567, .8, .7, i * 50)
    p.vaggar(n, ("TransformerStation_01_INT_Walls",), "inne", lambda x, z: .95 if x > 4.6 and z > -.9 else .045, 2.3, lambda c, m: abs(c[0]) < 11.1 and abs(c[2]) < 3.72)
    for x, z, yaw, L in ((-6.735, 1.6, 90, ((0, 0),)), (5.4, -.87, 180, ((-3.9, 1), (3.6, 0))), (7.0, -3.50, 0, ((-3.6, 1), (.2, 0), (2.9, 1))), (.485, -2.4, 270, ((0, 1),))):
        with v(x, z, yaw):
            for t, k in L: p.marke(f"skav{k}", t, .90, 2.4, .32, y=.010); p.marke(f"lag{k}", t + .5, 2.30, .8, .5, y=.005)
    p.flack("bord0", 8.05, -2.93, .7768, 1.12, .62, 0)
    for x, z, yaw in ((1.95, -.87, 180), (10.75, -2.2, 270), (-6.735, 3.2, 90)):
        with v(x, z, yaw): p.marke("hand1", 0, 1.25, .55, .55, y=.010)


def norra():
    n = "TransformerStation_E_02"; p.stod(n, p.egen(*ute.UTE["Fasad_N"])); f, r, b, l = 5.012, 7.012, -5.012, -6.612; g = lambda x, z: 1.21 if z > 4.9 and x < 2.2 else .47; fr = lambda c, m: abs(c[0]) > 6.4 or abs(c[2]) > 4.7 or c[1] > 5.4
    p.vaggar(n, ("TransformerStation_E_02_EXT_Walls",), "tegel", g, 6.1, lambda c, m: c[2] > -5.03 and fr(c, m)); p.plan(n, ("TransformerStation_E_02_EXT_Roof", "TransformerStation_E_02_EXT_Details", "TransformerStation_E_02_EXT_Walls"), "pplat", lambda c, m: c[1] > 2.4, fas=(.4, .2))
    p.runt(n, None, 3.1, .02, .004, None, lambda c, m: c[2] > 5.03 and c[1] < 1.3 and m[1] < .5)
    p.plan(n, None, "pute", lambda c, m: .5 < c[1] < 1.6 and c[2] > 5.0, 2.7, fas=(.1, .6)); p.plan(n, ("TransformerStation_E_02_INT_Walls",), "pgolv", lambda c, m: (.03 < c[1] < 1.4 or 5.1 < c[1] < 5.4) and abs(c[2]) < 4.8, fas=(.5, .2))
    e = .045; p.sockel([((2.37, f + e), (4.13, f + e), .47, (0, 1)), ((5.68, f + e), (7.055, f + e), .47, (0, 1)), ((r + e, -5.05), (r + e, 5.05), .465, (1, 0)), ((l - e, -5.05), (l - e, 5.05), .465, (-1, 0)), ((-6.65, b - e), (-1.2, b - e), .47, (0, -1)), ((.35, b - e), (7.055, b - e), .47, (0, -1))])
    with at(0, f, 0):
        for i, (x, z, h, s) in enumerate(((-1.7, 2.18, .8, "regn"), (3.5, 1.72, .7, "regn"), (4.96, 3.6, 1.0, "rost"), (2.22, 2.56, .7, "regn"), (-5.62, 2.56, .8, "regn"), (6.4, 4.2, 1.5, "kalk"), (2.6, 4.3, 1.1, "regn"))): p.rinn(i, x, z, h, .30, sort=s)
        p.marke("lag0", 6.3, 1.4, .8, .5); p.marke("mossa1", 6.3, .56, 1.2, .24)
    with at(0, b, 0, rz=180):
        for i, (x, z, h, s) in enumerate(((-4.6, 3.4, 1.0, "regn"), (-3.7, 3.4, .7, "regn"), (.1, 3.4, .9, "regn"), (.95, 3.4, .6, "regn"), (2.6, 3.4, 1.1, "regn"), (3.4, 3.4, .7, "regn"), (.0, 6.1, 1.2, "regn"), (.9, 6.1, .8, "rost"), (1.62, 1.47, .7, "regn"), (-1.35, 2.5, .8, "rost"), (5.6, 4.4, 1.6, "kalk"), (-2.2, 8.6, 1.8, "kalk"))): p.rinn(i + 1, x, z, h, .30, sort=s)
        p.marke("mossa0", -5.6, .57, 2.2, .30); p.marke("mossa1", 4.7, .57, 2.6, .34); p.marke("lag1", 1.5, 5.0, 1.2, .7)
        for x, z, B, h in ((3.01, 1.62, 1.5, 1.75), (-4.1, 1.62, 1.5, 1.75)): glas(x, z, B, h)
    with at(r, 0, 0, rz=-90): p.marke("lag1", 1.6, 2.5, 1.2, .8); p.rinn(0, -1.0, 4.2, 1.7, .4, sort="kalk"); p.marke("mossa0", 2.6, .57, 2.4, .3)
    with at(l, 0, 0, rz=90): p.marke("lag0", -1.6, 2.1, 1.1, .7); p.rinn(1, 2.2, 4.2, 1.4, .4); p.marke("mossa1", -2.6, .57, 2.8, .34)
    for i, (w, P) in enumerate(((1.1, ((-5.4, -3.2), (-2.6, -3.1), (.4, -3.1), (1.5, -3.0))), (1.0, ((-.4, -4.6), (-.3, -3.9), (-.1, -3.2))), (1.1, ((4.95, 4.6), (4.9, 2.2), (4.95, -.4), (4.8, -2.4))))): p.stig(P, .0555 + .0003 * (i % 2), w, "gang", i * .29)
    p.stig([(-4.2, -3.0), (-2.0, -3.2), (.4, -3.1)], 5.2555, .95, "gang", .3)
    for i, (x, z, y, s) in enumerate(((.6, 2.6, 1.2065, 1.2), (-4.0, 2.5, 1.2065, 1.4), (-.5, 1.5, 1.2067, .8), (-2.8, -1.5, .0567, .7), (1.6, -1.4, .0567, .6), (4.4, -1.0, .0567, .45))): p.flack(f"olja{i % 3}", x, z, y, s, s * .85, i * 65)
    p.vaggar(n, ("TransformerStation_E_02_INT_Walls",), "inne", lambda x, z: .055, 4.9, lambda c, m: c[1] < 5.1); p.vaggar(n, ("TransformerStation_E_02_INT_Walls",), "inne", lambda x, z: 5.255, 7.9, lambda c, m: c[1] > 5.1)
    for x, z, yaw, L in ((3.215, 1.4, 90, ((0, 0), (-3.4, 1))), (6.585, 1.2, 270, ((-2.6, 1), (.3, 0))), (2.785, -3.4, 270, ((0, 1),)), (-1.7, -4.585, 0, ((-2.9, 0), (2.6, 1)))):
        with v(x, z, yaw):
            for t, k in L: p.marke(f"skav{k}", t, .95, 2.4, .34, y=.010); p.marke(f"lag{k}", t - .4, 2.35, .9, .55, y=.005)
    with v(3.215, -3.11, 90): p.marke("hand1", .22, 1.62, .34, .34, y=.112); p.marke("glas", 0, 1.66, .68, .90, y=.1105); p.rinn(1, -.12, 1.72, .5, .2, y=.1115)
    p.flack("bord1", 3.7, -1.46, 1.0525, 1.18, .80, 90)
    for x, z, yaw in ((3.6, 4.585, 180), (.95, -4.585, 0)):
        with v(x, z, yaw): p.marke("hand0", 0, 1.25, .55, .55, y=.010)


SLIT = {"Slit_T": (torn, False), "Slit_R": (torn, True), "Slit_S": (stort,), "Slit_N": (norra,)}
