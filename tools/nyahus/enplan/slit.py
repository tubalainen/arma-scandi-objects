"""Enplansvillans slitage: fukt på tegel och sockel, rinnspår under blecken, lav på taket, nötta gångstråk inne. Omskött hus som är bebott varje dag."""
import form
import patina as p
import inne as I
import ute
from plan import *  # noqa: F401,F403
v, N_ = ute.vid, "Enplan"


def ute_():
    f = p.egen(ute.utsidan); p.stod(None, f); teg, pan = form.MN("entegr"), form.MN("enpan"); S = ute.SX
    p.vaggar(N_, (teg,), "tegel", lambda x, z: S - .55, .6, lambda c, k: c[1] < 2.95, mitt=False, tri=f); p.vaggar(N_, (pan,), "putsl", lambda x, z: S - .55, 1.7, lambda c, k: c[1] < 2.95, mitt=False, tri=f)
    for i, (r, c, y, s) in enumerate(UT):                                                     # rinnspår från fönsterblecken
        if s in "dp": continue
        b = MATT[s][0] / 2; c0 = ute.lok(r, c, c)[0]
        with v(r, ute.PLAN[r]):
            for k, d in enumerate((-b - .02, b + .04)): p.rinn(i * 2 + k, c0 + d, y - .045, .40 + .11 * ((i + k) % 3), .15, y=.0225)
    for r, L in (("n", (-7.2, -4.3, -1.5, 1.6, 4.1, 7.3)), ("s", (-7.1, -1.6, 1.2, 4.3, 7.4))):    # och under takfoten
        with v(r, NZ if r == "n" else -NZ):
            for i, x in enumerate(L): p.rinn(i * 3 + 1, ute.lok(r, x, x)[0], 2.90, .6 + .2 * (i % 3), .26, y=.0225)
    p.plan(N_, (form.MN("entak"),), "pplat", lambda c, n: abs(c[2]) < 5.3 and .2 < abs(n[1]) < .99, 3.9, e=.006, tri=f, lut=.30)
    G = F0 - .035; p.stig(((0, 7.6), (0, 6.2), (0, 5.52)), .012 + .0085, .9, "gang"); p.stig(((0, 5.0), (0, 4.3), (.05, 3.5)), .245 + .0065, .9, "gang", .3); p.stig(((-4.1, -7.9), (-4.4, -6.3), (-5.5, -4.85)), G + .0065, .8, "gang", .5)


VAGGAR = ("envit", "enkok", "mhgron", "tapet_c", "tapet_d", "tapet_e", "mhtakv")
STIG = (((0, 2.9), (-.1, 1.4), (-.1, 0), (-.1, -.5)), ((.1, .5), (1.2, 0), (4.5, 0), (7.1, 0)), ((-1.5, 2.38), (-2.6, 2.4), (-4.2, 2.3), (-5.2, 1.9), (-5.9, 1.35)), ((-3.9, 2.3), (-3.6, 2.15), (-2.3, 2.1)),
        ((-1.5, .22), (-2.6, .3), (-4.6, .55), (-5.9, .8)), ((-2.7, .1), (-2.9, -1.2), (-4.9, -2.9), (-5.6, -4.1)), ((-.1, -.75), (-.1, -2.0), (.1, -3.0)), ((2.05, -.75), (2.2, -1.1), (2.05, -3.9)), ((5.25, -.75), (5.7, -2.0), (6.1, -3.3)), ((2.3, .75), (2.5, 1.8), (2.4, 3.1)), ((4.75, .75), (5.0, 1.8), (6.0, 2.4)))


def inne_():
    r = p.egen(I.insidan); va = tuple(form.MN(m) for m in VAGGAR); go = tuple(form.MN(m) for m in ("golv_furu", "golv_schack"))
    p.vaggar(N_, va, "inne", lambda x, z: F0, .4, lambda c, n: F0 < c[1] < T0, fot=False, tri=r); p.plan(N_, go, "pgolv", lambda c, n: F0 - .05 < c[1] < F0 + .05, 2.4, e=.0035, fas=(.2, .4), tri=r)
    for k, P in enumerate(STIG): p.stig(P, F0 + .0078 + .0003 * (k % 4), .7, "hem" if "stig_hem" in p.J else "gang", k * .37)


SLIT = {"Slit_A": (ute_,), "Slit_I": (inne_,)}
