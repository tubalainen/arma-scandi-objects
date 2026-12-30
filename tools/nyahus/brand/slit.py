"""Slitaget på brandstationen: skött i 30 till 40 år. Utsidan mest, inne bara golv och väggar där folk går."""
import form
from form import at, MN
import patina as p
import ute
n_ = "FireStation_E_01"; v = lambda x, z, yaw: at(x, z, 0, rz=-yaw)


def hus():
    p.stod(n_, p.egen(ute.fasad), p.egen(ute.tillbygge))
    g = lambda x, z: .345; U = (abs, )
    # teglet runt om; tornets övre del har vår röda plåt och får sitt eget
    p.vaggar(n_, ("Firestation_external_walls",), "tegell", g, 3.1, lambda c, m: c[1] > -.6 and c[1] < 4.7 and (c[0] < -7.7 and c[2] > 4.2 or c[0] > 7.3 or c[2] < -7.4 or c[2] > 4.4) and abs(c[0]) < 8 and not (c[2] > 4.7 and c[1] > 3.66) and c[0] * m[0] + c[2] * m[2] > 1.9)
    F = p.egen(ute.fasad); B = p.egen(ute.tillbygge); rod, sva, bet, teg = MN(ute.R_), MN(ute.S_), MN("betong"), MN("tegel")
    rak = lambda c, m: max(abs(m[0]), abs(m[2])) > .97; p.vaggar("tornplat", (rod,), "putsl", lambda x, z: 3.7, 5.2, rak, fot=False, mitt=False, tri=F); p.runt("tornplat", None, 5.4, .02, .0015, (rod,), rak, tri=F, mat="pgolvl")
    p.vaggar("tillbygge", (teg,), "tegell", g, 7.4, lambda c, m: c[1] > .3 and (c[0] < -13.7 or c[2] > 4.25 or c[2] < -7.15), tri=B); p.runt("krans", None, 5.1, .02, .0015, (rod,), rak, tri=B)
    p.plan(n_, ("firestation_external_details", "Firestation_external_walls"), "pplat", lambda c, m: c[1] > 4.2, fas=(.2, .5)); p.plan("tillbygge", (sva,), "pplat", lambda c, m: c[1] > 4.7, fas=(.7, .1), tri=B)
    for q in (F, B): p.runt("betong", None, 2.7, .02, .003, (bet,), lambda c, m: c[1] > -.5 and (m[1] > .5 or abs(m[1]) < .2 and (abs(c[0]) > 7.4 or c[2] > 4.2 or c[2] < -7.1)), tri=q)
    p.sockel([((2.23, 4.72), (2.23, 7.6), .34, (1, 0)), ((-2.63, 4.72), (-2.63, 7.6), .34, (-1, 0)), ((-13.74, 4.32), (-13.2, 4.32), .35, (0, 1)), ((-8.7, 4.32), (-8.16, 4.32), .35, (0, 1)), ((-7.9, 4.67), (-7.45, 4.67), .34, (0, 1)), ((-2.95, 4.67), (-2.66, 4.67), .34, (0, 1)), ((ute.TORN[0] - .03, 7.62), (-1.72, 7.62), .34, (0, 1)), ((1.32, 7.62), (2.23, 7.62), .34, (0, 1)), ((2.23, 4.67), (7.53, 4.67), .34, (0, 1)), ((7.53, -7.59), (7.53, 4.67), .34, (1, 0)), ((-7.93, -7.59), (-1.0, -7.59), .34, (0, -1)), ((.60, -7.59), (7.53, -7.59), .34, (0, -1)), ((-13.77, -7.22), (-8.13, -7.221), .35, (0, -1)), ((-13.77, -7.22), (-13.77, 4.32), .35, (-1, 0))])
    with at(0, 7.59, 0):                                                                            # tornets front: under fönsterbleck, skylt och beslag
        for i, (x, z, h, s) in enumerate(((-.62, 4.18, .46, "regn"), (.24, 4.18, .5, "regn"), (-.60, 7.18, 1.2, "regn"), (.22, 7.18, .9, "rost"), (-1.9, 9.5, 1.7, "regn"), (1.5, 9.5, 1.3, "regn"), (-1.95, 2.72, .8, "regn"), (-1.3, 2.92, .55, "regn"), (1.95, 2.92, .7, "regn"), (1.73, 1.34, .6, "rost"))): p.rinn(i, x, z, h, .30, y=.049 if z > 3.7 else .0075, sort=s)
    with at(2.20, 0, 0, rz=-90): p.rinn(1, -6.2, 9.5, 1.8, .4, y=.049); p.rinn(0, -4.0, 9.5, 1.4, .4, y=.049)
    with at(-2.60, 0, 0, rz=90): p.rinn(3, 6.5, 9.5, 1.6, .4, y=.049); p.rinn(1, 3.9, 9.5, 1.2, .3, y=.049, sort="rost")
    with at(0, 4.655, 0):
        for i, (x, z, h, s) in enumerate(((3.22, 1.18, .7, "regn"), (4.20, 1.18, .6, "regn"), (5.24, 1.18, .5, "regn"), (6.14, 1.18, .75, "regn"), (2.6, 3.9, 1.4, "kalk"), (4.7, 3.9, 1.1, "regn"))): p.rinn(i, x, z, h, .28, sort=s)
        p.marke("mossa1", 4.6, .44, 1.6, .24)
    with at(7.515, 0, 0, rz=-90):
        for i, (x, z, h, s) in enumerate(((6.36, 1.86, .9, "regn"), (4.95, 1.86, .7, "regn"), (2.98, 1.18, .7, "regn"), (2.15, 1.18, .6, "regn"), (1.50, 1.18, .5, "regn"), (.65, 1.18, .7, "regn"), (-2.44, 1.18, .7, "regn"), (-3.25, 1.18, .55, "regn"), (-.9, 4.3, 1.6, "kalk"), (4.0, 3.9, 1.3, "regn"))): p.rinn(i + 1, x, z, h, .28, sort=s)
        p.marke("mossa0", 5.8, .45, 2.2, .28)
    with at(0, -7.575, 0, rz=180):
        for i, (x, z, h, s) in enumerate(((7.2, 2.58, 1.1, "regn"), (5.4, 2.58, .8, "regn"), (4.7, 2.58, .9, "regn"), (2.9, 2.58, 1.2, "regn"), (-1.05, 2.83, .9, "rost"), (1.45, 2.83, .7, "rost"), (-3.4, 4.0, 1.5, "kalk"), (-5.6, 4.0, 1.8, "regn"), (-1.37, 1.44, .5, "regn"))): p.rinn(i, x, z, h, .32, sort=s)
        p.marke("mossa0", -5.2, .46, 2.8, .32); p.marke("mossa1", 3.6, .46, 2.2, .28); p.marke("mossa0", -2.5, .44, 1.4, .22, vand=True)
    with at(0, 4.30, 0):
        for i, (x, s) in enumerate(((-13.45, "regn"), (-8.5, "regn"), (-10.2, "rost"))): p.rinn(i, x, 4.52, .42 if i == 2 else 1.2, .26, sort=s)
    with at(0, -7.20, 0, rz=180):
        for i, x in enumerate((12.25, 10.95, 10.45, 9.15)): p.rinn(i + 1, x, 2.58, .7 + .2 * (i % 3), .28)
        p.marke("mossa1", 11.4, .47, 2.4, .3)
    with at(-13.75, 0, 0, rz=90): p.marke("mossa0", 2.0, .47, 2.6, .3); p.rinn(0, -2.2, 4.4, 1.6, .4, sort="kalk"); p.rinn(2, 4.6, 4.4, 1.2, .3)
    # inne
    p.plan(n_, ("firestation_internal_floor", "firestation_internal_walls"), "pgolv", lambda c, m: c[1] < .2 and c[0] < -2.6, 2.9, fas=(.3, .2)); p.plan("tillbygge", (bet,), "pgolv", lambda c, m: 0 < c[1] < .2 and c[2] < 4.2, 3.0, fas=(.6, .4), tri=B)
    for i, (x, z, s) in enumerate(((-5.9, -2.3, .8), (-4.2, .9, .6), (-6.1, 1.8, .5), (-10.6, -2.0, .9), (-11.9, 1.1, .6), (-9.9, .6, .5))): p.flack(f"olja{i % 3}", x, z, .0565 + .0004 * i, s, s * .85, i * 67)
    for x in (-5.95, -4.35, -11.75, -10.15): p.stig([(x, 4.25), (x + .02, 2.2), (x - .03, .4), (x + .02, -1.7)], .0550 + .0002 * (x < -9), .36, "dack", x * .37)            # däckspår från portarna
    p.stig([(-3.35, 3.7), (-3.3, 1.4), (-3.1, -1.4), (-3.4, -4.2), (-4.4, -6.2)], .0554, 1.0, "gang", .2); p.stig([(-2.75, -2.19), (-3.25, -2.1), (-4.0, -2.2)], .0556, 1.3, "gang", .6); p.stig([(-9.0, 3.6), (-8.95, 1.6), (-9.3, -1.2), (-10.4, -4.2), (-11.8, -5.6)], .0554, 1.0, "gang", .4)
    G_ = .05 + .0120                                                                               # larmhallen, dagrummet och ledningsrummet: mellan dörrarna och runt bänkar och bord
    for i, (w, P) in enumerate(((1.35, ((-.2, -7.05), (-.15, -5.4), (.15, -3.6), (.1, -1.6), (-.1, .6), (-.17, 2.75))), (1.7, ((-2.1, -2.19), (-1.2, -2.15), (.0, -1.9))), (.95, ((.1, -.9), (1.0, -.6), (2.0, -.55))), (.95, ((.0, 1.0), (.9, 1.4), (2.0, 1.46))), (.9, ((.1, -4.4), (.9, -4.95), (1.9, -5.05))),
                                (.9, ((2.25, -.55), (3.0, -.9), (3.5, -2.1), (3.7, -2.9))), (.8, ((3.1, -2.95), (4.1, -3.02), (5.2, -2.95))), (.9, ((2.25, 1.46), (3.3, 1.55), (4.4, 1.75), (5.1, 1.6))), (.8, ((3.0, 1.3), (3.05, 2.4), (3.6, 3.4))))): p.stig(P, G_ + .0003 * (i % 5 > 0), w, "gang" if i < 5 else "hem", i * .31)
    from inne import RUM, G, rum
    p.vaggar(n_, ("firestation_internal_walls",), "inne", lambda x, z: .05, 1.3, lambda c, m: abs(c[0]) < 7.4 and c[1] < 8); p.vaggar("rum", ("brost_gron", "brost_bla"), "inne", lambda x, z: .05, 3.1, topp=False, mitt=False, tri=p.egen(rum)); inom = lambda c, m: -13.6 < c[0] < -8.2 and -7.1 < c[2] < 4.2; p.vaggar("tillbygge", (MN("tputs"),), "inne", lambda x, z: 1.38, 5.3, inom, fot=False, tri=B); p.vaggar("tillbygge", (MN("tband"),), "inne", lambda x, z: .05, 5.7, inom, topp=False, mitt=False, tri=B)
    for k, (n, (golv, br, (x0, x1, z0, z1), V_)) in enumerate(RUM.items()):
        s = 3.3; f = lambda x, z: (x / s + k * .37, z / s + k * .21)
        if form.LOD < 2: form.ruta([(x0, z0, G + .0112), (x1, z0, G + .0112), (x1, z1, G + .0112), (x0, z1, G + .0112)], [f(x0, z0), f(x1, z0), f(x1, z1), f(x0, z1)], "pgolvl", (0, 0, 1))
    for x, z, yaw, L in ((-2.6, -1.4, 270, ((0, 0),)), (-7.5, -1.0, 90, ((-1.6, 1), (2.4, 0)))):
        with v(x, z, yaw):
            for t, k in L: p.marke(f"skav{k}", t, .92, 2.4, .34, y=.010); p.marke(f"lag{k}", t + .6, 2.5, .8, .5, y=.005)


def blad(sida, i): p.portblad(p.egen(ute.port, sida), (MN(ute.R_),), i, 2.15, 3.9)


SLIT = {"Slit": (hus,), "Slit_Port_H": (blad, "h", 0), "Slit_Port_V": (blad, "v", 1)}
