"""Logens slitage: fukt och stänk på putsen, rinnspår och solblekt färg på panelen, jord och halm på golvet. Använd varje dag men omskött."""
import form
import patina as p
import ute
v, Z, N_ = ute.vid, ute.Z, "Hayloft_E_01_wood"


def a():
    f = p.egen(*ute.UTE["Fasad_A"]); p.stod(N_, f)
    p.vaggar(N_, ("Hayloft_01_Wood_EXT_Walls",), "putsl", lambda x, z: .30, .6, lambda c, k: .06 < c[1] < 8 and (abs(c[2]) > 8.44 or c[0] > 11.6 or c[0] < -12.15), topp=False)
    p.sockel([((-12.27, 8.59), (11.72, 8.59), .30, (0, 1)), ((-12.27, -8.59), (11.72, -8.59), .30, (0, -1)), ((11.82, -8.52), (11.82, 8.52), .30, (1, 0)), ((-12.37, -8.52), (-12.37, 8.52), .30, (-1, 0))])
    for r, pl, lo, hi in (("n", Z, -11.5, 11.2), ("s", -Z, -11.2, 11.5), ("o", ute.XO, -8.0, 8.0), ("v", ute.XV, -8.0, 8.0)):          # läkterna: rinnspår under takfoten och bandet
        with v(r, pl):
            for i in range(int((hi - lo) / 2.1)): p.rinn(i * 3 + len(r) + int(pl), lo + .6 + i * 2.1 + .5 * ((i * 7) % 3), 7.28, 1.0 + .5 * (i % 3), .36, y=.0225)
    with v("n", 8.50): p.rinn(3, -9.4, 2.94, 1.0, .3); p.marke("spricka0", 3.6, 1.7, .5, .9); p.marke("lag1", -8.3, 1.4, .9, .7); p.rinn(0, 4.56, .38, .3, .25)
    with v("s", -8.50): p.rinn(0, 4.6, 2.94, .9, .3); p.marke("lag0", 1.0, 1.5, 1.0, .8); p.marke("spricka1", -5.6, 1.9, .5, 1.0)
    with v("o", 11.70): p.rinn(1, 3.0, 2.9, 1.3, .4); p.marke("lag1", -3.9, 1.5, .9, .7); p.marke("spricka0", 5.6, 1.9, .5, .9)
    with v("v", -12.25): p.rinn(3, -2.2, 2.9, 1.5, .4); p.rinn(1, 5.2, 2.9, 1.2, .4); p.marke("lag0", 1.4, 1.4, 1.0, .8); p.marke("spricka1", -5.2, 1.7, .5, 1.0); p.marke("lag1", -6.9, 1.1, .8, .6)
    for i, (w, s, P) in enumerate(((.34, "dack", ((-10.3, -8.0), (-10.25, -5.2), (-10.1, -2.2))), (.34, "dack", ((-8.3, -8.0), (-8.25, -5.2), (-8.1, -2.2))), (1.0, "gang", ((-4.75, 7.9), (-4.9, 5.0), (-5.0, 1.0), (-5.4, -4.0), (-7.0, -7.6))), (.9, "gang", ((9.1, -7.9), (9.0, -5.4), (8.3, -2.9), (6.9, -2.2), (5.2, -1.6))), (.9, "gang", ((5.4, 7.2), (5.5, 3.0), (5.3, -1.6), (5.5, -6.5))))): p.stig(P, ute.GOLV + .0045 + .0003 * (i % 3), w, s, i * .37)


SLIT = {"Slit_A": (a,)}
