"""Mansardhusets slitage: fukt och stänk nertill, rinnspår under fönsterblecken, sot och mossa på taket, nötta gångstråk inne. Omskött hus som är bebott varje dag."""
import form
import patina as p
import inne as I
import ute
from plan import *  # noqa: F401,F403
v, N_ = ute.vid, "Mansard"


def ute_():
    f = p.egen(ute.utsidan); p.stod(None, f); pan = form.MN("mhpan")
    p.vaggar(N_, (pan,), "putsl", lambda x, z: .42, .6, lambda c, k: c[1] < 7.2, mitt=False, tri=f)
    p.sockel([((-BX - .02, NZ + .035), (-1.32, NZ + .035), .395, (0, 1)), ((1.32, NZ + .035), (BX + .02, NZ + .035), .395, (0, 1)), ((-BX - .02, -NZ - .035), (1.54, -NZ - .035), .395, (0, -1)), ((3.18, -NZ - .035), (BX + .02, -NZ - .035), .395, (0, -1)),
              ((BX + .035, -NZ + .02), (BX + .035, NZ - .02), .39, (1, 0)), ((-BX - .035, -NZ + .02), (-BX - .035, NZ - .02), .39, (-1, 0))])
    for i, (r, c, y, s) in enumerate(UT):                                                     # rinnspår från fönsterblecken
        if s not in "fg": continue
        b = MATT[s][0] / 2; c0 = ute.lok(r, c, c)[0]
        with v(r, ute.PLAN[r]):
            for k, d in enumerate((-b - .02, b + .05)): p.rinn(i * 2 + k, c0 + d, y - .135, .55 + .13 * ((i + k) % 3), .18, y=.0225)
    for r, L in (("n", (-4.9, -3.2, -1.72, 1.75, 3.3, 4.85)), ("s", (-4.7, -2.2, 1.8, 3.5, 4.9))):    # och under takfoten
        with v(r, NZ if r == "n" else -NZ):
            for i, x in enumerate(L): p.rinn(i * 3 + 1, ute.lok(r, x, x)[0], 3.12, .8 + .2 * (i % 3), .28, y=.0225)
    tak_ = (form.MN("mhtak"),); p.plan(N_, tak_, "pplat", lambda c, n: abs(c[2]) < 4.7 and abs(n[1]) < .99, 3.9, e=.006, tri=f, lut=.30)
    p.plan(N_, (form.MN("mhplat"),), "pplat", lambda c, n: n[1] > .6, 3.1, e=.004, fas=(.3, .1), tri=f)
    p.stig(((0, 6.3), (0, 5.2), (0, 4.28)), F0 - .03 + .0065, .9, "gang"); c = next(q[1] for q in UT if q[3] == "b"); p.stig(((c, -5.35), (c, -4.9), (c, -4.30)), F0 - .03 + .0065, .8, "gang", .4)


VAGGAR = ("mhgul", "mhgron", "tapet_a", "tapet_b", "tapet_c", "tapet_d", "tapet_e", "mhtakv")
STIG = {0: (((0, 3.6), (.45, 2.6), (.45, 1.0), (.55, -.6), (.55, -1.35)), ((1.15, -.68), (2.1, -1.1), (2.5, -2.3), (2.36, -3.8)), ((2.3, -1.2), (3.2, -1.0), (4.0, -1.0)), ((-1.45, 3.18), (-2.5, 3.0), (-3.1, 2.3), (-3.5, .3), (-3.2, -1.4)), ((1.45, 2.05), (2.6, 2.1), (3.6, 1.9)), ((.55, -1.6), (.2, -2.4), (.05, -2.9))),
        1: (((-.78, -1.6), (.1, -1.9), (.45, -1.0), (.45, 1.2), (.1, 2.6), (.1, 3.3)), ((-1.2, -2.15), (-.3, -2.1), (1.1, -1.55)), ((-1.45, -2.15), (-2.7, -1.9), (-3.6, -1.7)), ((-1.45, 2.42), (-2.2, 2.2), (-2.3, 1.4)), ((1.45, -1.55), (2.6, -1.2), (3.3, .2), (3.0, 1.6)))}


def inne_():
    r = p.egen(I.insidan); va = tuple(form.MN(m) for m in VAGGAR); go = tuple(form.MN(m) for m in ("golv_furu", "golv_schack"))
    for i, (g, t) in enumerate(((F0, T0), (F1, T1))):
        p.vaggar(N_, va, "inne", lambda x, z, g=g: g, 1.3 * i + .4, lambda c, n, g=g, t=t: g < c[1] < t, fot=False, tri=r)
        p.plan(N_, go, "pgolv", lambda c, n, g=g: g - .05 < c[1] < g + .05, 2.4, e=.0035, fas=(.2 + i * .3, .4), tri=r)
        for k, P in enumerate(STIG[i]): p.stig(P, g + .0078 + .0003 * (k % 4), .7, "hem" if "stig_hem" in p.J else "gang", k * .37)


SLIT = {"Slit_A": (ute_,), "Slit_I": (inne_,)}
