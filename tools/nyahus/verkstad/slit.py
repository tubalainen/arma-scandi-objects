"""Verkstädernas slitage: fukt och stänk nertill, sot under taket, olja på golven, nött färg vid portarna. Använt varje dag i trettio år men omskött."""
import form
from form import at
import patina as p
import ute
v = ute.vid


def tak(P, zf, fas=0.):
    """Smuts och bleka fläckar på plåttaket."""
    n = (-(zf(1, 0) - zf(0, 0)), -(zf(0, 1) - zf(0, 0)), 1); w = lambda q: (q[0] / 3.9 + fas, q[1] / 3.9 + fas * .7)
    for i in range(1, len(P) - 1): Q = [P[0], P[i], P[i + 1]]; form.ruta([(q[0], q[1], zf(*q) + .0495) for q in Q], [w(q) for q in Q], "pplat", n)


NAMN = {"M": "Workshop_01_Main", "G": "Workshop_01_Garage", "W": "Workshop_02"}


def inne(k, slots, g, fas):
    """Rummen: handavtryck och skrap på bröstningen, damm högre upp, oljigt golv."""
    import inne as I; n = NAMN[k]; r = p.egen(I.rum, k); f = form.MN("vbrost2" if k == "W" else "vbrost")
    p.vaggar(n, slots if k != "M" else (form.MN("vinne"),), "inne", lambda x, z: g, fas, lambda c, m: c[1] > g + 1.25, fot=False, tri=None if k != "M" else r); p.vaggar(n, (f,), "inne", lambda x, z: g, fas + 2.2, topp=False, tri=r)
    p.plan(n, slots, "pgolv", lambda c, m: g - .1 < c[1] < g + .05 and not (k == "M" and c[0] < -1.05), 2.4, e=.0035, fas=(fas * .3, .4))
    golvspar(k)
    if k == "M": p.plan(n, (form.MN("golv_gra"),), "pgolvl", lambda c, m: True, 3.0, e=.0030, fas=(.6, .1), tri=r)


def m():
    n = NAMN["M"]; f = p.egen(*ute.UTE["Fasad_M"]); p.stod(n, f); dal = lambda x: (3.12 - .160 * x - 3.49) / .159
    p.vaggar(n, ("Workshop_01_ext_walls",), "putsl", lambda x, z: .185, 0., lambda c, k: c[1] > .84, fot=False); p.vaggar(n, (form.MN("vband"),), "putsl", lambda x, z: .185, 1.3, topp=False, mitt=False, tri=f)
    tak([(-.60, dal(-.60)), (-.60, -1.72), (6.05, -1.72), (6.05, 3.95), (-6.25, 3.95), (-6.25, dal(-6.25))], ute.M1); tak([(-6.25, -3.75), (-.60, -3.75), (-.60, dal(-.60)), (-6.25, dal(-6.25))], ute.M2, .4)
    p.sockel([((-5.91, 3.67), (5.94, 3.67), .185, (0, 1)), ((5.995, -1.64), (5.995, 3.61), .185, (1, 0)), ((-.66, -1.695), (5.94, -1.695), .185, (0, -1)), ((-5.965, -3.64), (-5.965, 3.61), .185, (-1, 0)), ((-5.91, -3.695), (-.66, -3.695), .185, (0, -1))])
    inne("M", ("Workshop_01_int_walls",), .19, .7)
    with v("n", 3.61): p.rinn(0, 2.0, 3.6, 1.3, .4); p.rinn(1, -4.7, 3.7, 1.6, .4); p.rinn(2, 5.1, 3.6, 1.1, .3); p.marke("spricka0", -1.4, 1.75, .5, .9); p.marke("lag1", 4.6, 1.9, .9, .7); p.rinn(1, -3.62, 1.2, .8, .3, sort="rost"); p.rinn(0, -2.05, 1.2, .7, .3)
    with v("v", -5.905): p.rinn(3, -2.9, 3.7, 1.5, .4); p.rinn(1, 2.6, 3.7, 1.7, .4); p.marke("lag0", 2.2, 1.7, 1.0, .8); p.marke("spricka1", 1.3, 2.9, .5, .9)
    with v("o", 5.935): p.rinn(2, 1.0, 3.4, 1.5, .4); p.marke("spricka1", -2.6, 2.2, .5, 1.0); p.marke("lag1", .2, 2.35, .8, .6)
    with v("s", -1.635): p.rinn(0, -5.5, 3.1, 1.2, .4); p.rinn(1, -.02, 1.2, .8, .3, sort="rost"); p.rinn(3, -1.55, 1.2, .8, .3)
    with v("s", -3.635): p.marke("lag0", 3.2, 1.9, 1.0, .8); p.rinn(2, 4.9, 3.6, 1.6, .4); p.rinn(1, 2.0, 3.2, 1.3, .4); p.marke("spricka0", 1.5, 2.1, .5, 1.0)


def golvspar(k):
    """Där folk går och där hjulen rullar."""
    S = {"M": ((1.0, "gang", ((3.54, -1.3), (3.2, .2), (2.7, 1.6), (2.45, 3.2))), (.9, "gang", ((2.9, .6), (1.0, .9), (-.8, 1.07), (-2.0, .1), (-3.8, -.9), (-5.4, -1.52))), (.8, "gang", ((-1.4, 1.2), (-1.7, 1.9), (-2.7, 2.2))), (.34, "dack", ((2.95, -1.35), (2.95, 0.), (2.9, 1.0))), (.34, "dack", ((4.15, -1.35), (4.15, 0.), (4.1, 1.0)))),
         "G": ((.9, "gang", ((-2.69, 2.2), (-2.4, 1.0), (-1.2, .2), (1.0, 0.), (3.4, .1))), (.30, "dack", ((3.7, .85), (2.0, .85), (.2, .8))), (.30, "dack", ((3.7, -.75), (2.0, -.75), (.2, -.7)))),
         "W": ((1.0, "gang", ((0., 5.6), (.0, 3.6), (-.3, 1.0), (-.6, -1.2), (-.7, -3.6))), (.8, "gang", ((-.4, .0), (.4, .1), (1.4, .0), (2.3, -1.6), (2.1, -4.0), (1.75, -5.7))), (.8, "gang", ((1.72, -6.0), (.6, -7.2), (-1.4, -7.4), (-2.7, -7.37))), (.7, "gang", ((.1, 3.6), (1.0, 3.2), (2.2, 3.3))))}[k]
    for i, (w, sort, P) in enumerate(S): p.stig(P, (.5 if k == "W" else .19) + .0085 + .0003 * (i % 3), w, sort, i * .37)


def g():
    n = NAMN["G"]; f = p.egen(*ute.UTE["Fasad_G"]); p.stod(n, f)
    p.vaggar(n, ("Workshop_01_ext_walls",), "putsl", lambda x, z: .185, 3.3, lambda c, k: c[1] > .84, fot=False); p.vaggar(n, (form.MN("vband"),), "putsl", lambda x, z: .185, 4.1, topp=False, mitt=False, tri=f); tak([(-3.99, -2.95), (4.44, -2.95), (4.44, 2.95), (-3.99, 2.95)], ute.GT, .7)
    p.sockel([((-3.93, 2.69), (3.92, 2.69), .185, (0, 1)), ((3.975, -2.62), (3.975, 2.63), .185, (1, 0)), ((-3.93, -2.68), (3.92, -2.68), .185, (0, -1)), ((-3.985, -2.62), (-3.985, 2.63), .185, (-1, 0))])
    inne("G", ("Workshop_01_int_walls",), .19, 3.9)
    with v("n", 2.63): p.rinn(1, .4, 3.7, 1.5, .4); p.marke("lag1", 2.4, 1.9, .9, .7); p.rinn(2, 3.3, 3.7, 1.2, .3)
    with v("s", -2.62): p.marke("spricka0", -2.2, 1.9, .5, 1.0); p.rinn(0, 1.38, 1.2, .8, .3, sort="rost"); p.rinn(3, -3.1, 3.1, 1.1, .4)
    with v("v", -3.925): p.rinn(2, 1.4, 3.6, 1.6, .4); p.rinn(0, -1.5, 3.2, 1.3, .4); p.marke("lag0", -.6, 1.6, 1.0, .8)
    with v("o", 3.915): p.rinn(1, 1.95, 3.0, 1.1, .3); p.rinn(3, -1.75, 3.3, .8, .3)


def w():
    n = NAMN["W"]; f = p.egen(*ute.UTE["Fasad_W"]); p.stod(n, f); B, A = ute.BX, ute.AX
    p.sockel([((-B, 6.11), (B, 6.11), .465, (0, 1)), ((B + .015, -6.07), (B + .015, 6.09), .465, (1, 0)), ((-B - .015, -6.07), (-B - .015, 6.09), .465, (-1, 0)), ((-A, -8.85), (A, -8.85), .465, (0, -1)), ((A + .015, -8.83), (A + .015, -6.07), .465, (1, 0)), ((-A - .015, -8.83), (-A - .015, -6.07), .465, (-1, 0))])
    p.plan(n, ("workshop_02_exterior",), "pplat", lambda c, k: c[1] > 2.9, 3.6, e=.004)
    inne("W", ("workshop02_interior",), .5, 1.9)
    for r, pl, a, b in (("n", ute.NY, -B, B), ("o", B, -6.07, 6.09), ("v", -B, -6.07, 6.09), ("s", ute.AY, -A, A), ("o", A, -8.8, -6.1), ("v", -A, -8.8, -6.1)):   # läkterna: rinnspår och sot
        a, b = ute.lok(r, a, b)
        with v(r, pl):
            for i in range(max(2, int((b - a) / 1.9))): x = a + .7 + i * 1.9 + .4 * ((i * 7) % 3); x < b - .3 and not (r == "n" and abs(x) < 1.75) and p.rinn(i + len(r) + int(abs(pl) * 3), x, 3.66 if abs(pl) < 8 and abs(pl) != A else 2.9, .9 + .35 * (i % 3), .34, y=.0225)
    with v("v", -B): [p.rinn(i, x, z, .7, .3, y=.0225, sort="rost" if i == 1 else "regn") for i, (x, z) in enumerate(((3.35, 2.2), (-.15, 1.5), (-2.2, 1.5)))]
    with v("o", B): [p.rinn(i, x, z, .7, .3, y=.0225, sort="rost" if i == 0 else "regn") for i, (x, z) in enumerate(((1.75, 1.5), (3.5, 1.5), (-1.45, 1.5)))]


DORR = {"Door_Village_E_A_LEFT_EXT_COV_B": ("M", 1), "Door_Village_E_A_RIGHT_EXT_COV_B": ("M", -1), "Door_Garage_E_01_A_LEFT_EXT_COV_B": ("G", -1), "Door_Garage_E_01_A_RIGHT_EXT_COV_B": ("G", 1), "Door_Village_E_A_RIGHT_INT_COV_B": ("M", 0)}      # utsidan mot bladets +z eller -z; 0 = innerdörr


def blad(i, n):
    h, u = DORR[n]; X = p.las(NAMN[h], n)[0].reshape(-1, 3)[:, 0]; p.dorr(NAMN[h], n, i, vag=1 if X.max() > -X.min() else -1, ute=u)


SLIT = {"Slit_M": (m,), "Slit_G": (g,), "Slit_W": (w,), **{"Slit_" + n: (blad, i, n) for i, n in enumerate(DORR)}}
