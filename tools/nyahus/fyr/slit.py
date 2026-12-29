"""Fyrarnas slitage: väder från havet men omskötta. Rost och salt under balkongen, blekt färg, fukt nedtill."""
import form
from form import at
import patina as p
import ute
g = lambda v: at(rz=-v)


def runtom(R, L):
    """Rinnspår: (vinkel, höjd, längd, bredd, sort)."""
    for i, (v, z, h, w, s) in enumerate(L):
        with g(v): p.rinn(i, 0, z, h, w, y=(R(z - h / 2) if callable(R) else R) + .022, sort=s)


def m():
    n = "LighthouseMedium_01"; p.stod(n, p.egen(*ute.UTE["Fasad_M"])); s = (n + "_mat0",); rM = ute.rM
    p.rund(n, s, "putsl", .47, 22.3, .017, topp=(22.3,), mork=((10.35, 15.05),)); p.rund(n, s, "putsl", 24.4, 26.6, .013, fas=.3)
    p.plan(n, s, "pgolv", lambda c, k: c[1] > 23.8 and c[1] < 24.3, 2.7, e=.004); p.plan(n, s, "pgolv", lambda c, k: -.1 < c[1] < .7, 2.2, e=.004)
    runtom(rM, ((12, 22.1, 1.5, .4, "rost"), (75, 22.1, 1.1, .4, "regn"), (160, 22.1, 1.7, .4, "rost"), (232, 22.1, 1.3, .4, "regn"), (301, 22.1, 1.5, .4, "rost"), (0, 8.9, .8, .3, "regn"), (180, 7.4, .9, .3, "regn"), (180, 15.0, .9, .3, "regn"), (0, 16.5, .9, .3, "rost"), (90, 21.0, .9, .3, "regn"), (270, 21.0, .8, .3, "rost"), (24, 2.10, .6, .4, "regn")))
    for v, z, k in ((55, 5.2, "spricka0"), (205, 7.4, "spricka1"), (330, 17.8, "spricka0"), (120, 3.0, "lag1"), (262, 4.6, "lag0")):
        with g(v): p.marke(k, 0, z, .6, .95 if "sp" in k else .5, y=rM(z) + .022)


def s():
    n = "LighthouseSmall_01"; p.stod(n, p.egen(*ute.UTE["Fasad_S"])); s_ = ("Lighthouse_Small_01_mat0",); tw = lambda c, k: (c[0] ** 2 + c[2] ** 2) ** .5 < 3.3
    p.rund(n, s_, "putsl", .75, 18.7, .003, tw, fas=.4, topp=(18.7,)); p.rund(n, s_, "putsl", .75, 1.95, .003, lambda c, k: not tw(c, k), topp=(1.95,))
    p.plan(n, s_, "pgolv", lambda c, k: -.3 < c[1] < 2.2, 2.9, e=.004); p.plan(n, ("Lighthouse_Small_01_mat2",), "pgolv", lambda c, k: 19.2 < c[1] < 19.9, 2.4, e=.004)
    runtom(2.955, ((20, 18.6, 1.3, .4, "rost"), (95, 18.6, 1.6, .4, "regn"), (170, 18.6, 1.1, .4, "rost"), (250, 18.6, 1.5, .4, "regn"), (330, 18.6, 1.2, .4, "rost"), (0, 8.75, .9, .3, "regn"), (180, 10.6, .9, .3, "rost"), (31, 2.22, .6, .4, "regn")))
    for v, z, k in ((62, 6.2, "spricka1"), (200, 4.4, "lag0"), (300, 12.8, "spricka0"), (140, 14.9, "lag1")):
        with g(v): p.marke(k, 0, z, .6, .95 if "sp" in k else .5, y=2.978)


def o():
    n = "Lighthouse_04"; p.stod(n, p.egen(*ute.UTE["Fasad_O"])); s_ = (n,); r = lambda c, k: (c[0] ** 2 + c[2] ** 2) ** .5 < 1.3
    p.rund(n, s_, "putsl", 4.4, 25.3, .015, r, fas=.7, topp=(25.3,), mork=((14.55, 25.4),)); p.rund(n, s_, "putsl", .33, 4.0, .013, lambda c, k: c[1] < 4.05, topp=(4.0,)); p.plan(n, s_, "pgolv", lambda c, k: c[1] > 25.3 and c[1] < 25.8, 2.5, e=.004)
    runtom(1.07, ((40, 25.2, 1.2, .3, "rost"), (130, 25.2, 1.5, .3, "regn"), (220, 25.2, 1.0, .3, "rost"), (310, 25.2, 1.4, .3, "regn"), (0, 5.5, .8, .24, "regn"), (180, 13.0, .8, .24, "rost"), (90, 8.0, .8, .24, "regn"), (270, 15.4, .8, .24, "rost")))


def b():
    n = "LightBeacon_01"; p.stod(n, p.egen(*ute.UTE["Fasad_B"])); s_ = ("lightbeacon_01",); p.MITT[:] = [0., -.62]
    p.rund(n, s_, "putsl", .35, 8.35, .015, lambda c, k: c[1] > .3, fas=.2, topp=(8.35,), mork=((4.15, 6.45),)); p.MITT[:] = [0., 0.]
    p.plan(n, s_, "pgolv", lambda c, k: c[1] < .8 or 8.3 < c[1] < 8.8, 2.1, e=.004)
    with at(0, -.62, 0): runtom(1.235, ((30, 8.3, 1.2, .3, "rost"), (120, 8.3, 1.5, .3, "regn"), (205, 8.3, 1.1, .3, "rost"), (300, 8.3, 1.3, .3, "regn")))


DORR = {("LighthouseMedium_01", "Door_LighthouseMedium_RIGHT_EXT_ST_B"): 1, ("LighthouseMedium_01", "Door_LighthouseMedium_LEFT_EXT_ST_B"): 1, ("LighthouseSmall_01", "Door_Lighthouse_main_RIGHT_EXT_COV_B"): -1, ("Lighthouse_04", "Door_Lightbeacon_LEFT_EXT_COV_B"): 1}          # utsidan mot +z eller -z
SLIT = {"Slit_M": (m,), "Slit_S": (s,), "Slit_O": (o,), "Slit_B": (b,), **{"Slit_" + n: ((lambda h=h, n=n, i=i, u=u: p.dorr(h, n, i, *((.97, 2.04) if 'beacon' in n else ()), ute=u)),) for i, ((h, n), u) in enumerate(DORR.items())}}
