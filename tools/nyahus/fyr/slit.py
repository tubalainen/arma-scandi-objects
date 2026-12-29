"""Fyrarnas slitage: väder från havet men omskötta. Rost och salt under balkongen, blekt färg, fukt nedtill."""
import math
import form
from form import at
import patina as p
import ute
g = lambda v: at(rz=-v)


def runtom(R, L):
    """Rinnspår: (vinkel, höjd, längd, bredd, sort)."""
    for i, (v, z, h, w, s) in enumerate(L):
        with g(v): p.rinn(i, 0, z, h, w, y=(R(z - h / 2) if callable(R) else R) + .022, sort=s)


def fler(R, zt, n, fas, fri=()):
    """Glesa rinnspår under balkongen, längst på vädersidan, och rost från fästen i det målade fältet."""
    runtom(R, [((i * 360 / n + fas + 13 * (i * 5 % 3)) % 360, zt - .05 - .4 * (i % 4 == 3), .9 + .45 * ((i * 3) % 4), .30 + .08 * (i % 3), ("regn", "regn", "rost")[(i + int(fas)) % 3]) for i in range(n)])


def huv(n, f, z1, cz=0.):
    """Lanterninens plåt: blekt och strimmigt av regn. De röda och svarta fälten: solblekta strimmor nedåt."""
    p.plan(n, tuple(form.MN(k) for k in ("frodm", "fsvartm", "fgronm")), "pplat", lambda c, m: c[1] > 8, 1.9, e=.0025, fas=(.2, .6), tri=f, lut=.12); T, N, A, S, _ = p.las(n); p.plan(n, tuple(set(S) - {"Lighthouse_04_Metal_EXT"}), "pplat", lambda c, m: c[1] > z1, 1.7, e=.0025, fas=(.5, .3), lut=.12)
    T, N, A, S, _ = f; fa = [form.MN(k) for k in ("frod", "fsvart")]
    for t, m, a, s_ in zip(T, N, A, S):
        if s_ not in fa or abs(m[1]) > .3 or a < .002: continue
        c = t.mean(0); k = math.atan2(c[0], c[2] - cz); R = max(1, round(2 * math.pi * math.hypot(c[0], c[2] - cz) / 2.4))
        def uv(q): d = (math.atan2(q[0], q[2] - cz) - k + math.pi) % (2 * math.pi) - math.pi; return ((k + d) / (2 * math.pi) * R, q[1] / 4.7)
        p.lagg([tuple(q) for q in t], uv, "pplat", m, .0035)


def m():
    n = "LighthouseMedium_01"; f = p.egen(*ute.UTE["Fasad_M"]); p.stod(n, f); huv(n, f, 28.3); s = (n + "_mat0",); rM = ute.rM
    p.rund(n, s, "puts", .47, 22.3, .017, topp=(22.3,), mork=((10.35, 15.05),)); p.rund(n, s, "putsl", 24.4, 26.6, .013, fas=.3)
    p.plan(n, s, "pute", lambda c, k: c[1] > 23.8 and c[1] < 24.3, 2.7, e=.004); p.plan(n, s, "pute", lambda c, k: -.1 < c[1] < .7, 2.2, e=.004)
    fler(rM, 22.1, 11, 17); runtom(rM, ((12, 22.1, 1.5, .4, "rost"), (75, 22.1, 1.1, .4, "regn"), (160, 22.1, 1.7, .4, "rost"), (232, 22.1, 1.3, .4, "regn"), (301, 22.1, 1.5, .4, "rost"), (0, 8.9, .8, .3, "regn"), (180, 7.4, .9, .3, "regn"), (180, 15.0, .9, .3, "regn"), (0, 16.5, .9, .3, "rost"), (90, 21.0, .9, .3, "regn"), (270, 21.0, .8, .3, "rost"), (24, 2.10, .6, .4, "regn")))
    p.stig([(0, 3.7), (-.2, 2.4), (-1.2, 1.7), (-2.3, .6)], .6065, 1.0, "gang"); p.stig([(1.6, .9), (.2, 1.9), (-1.2, 1.7)], 19.9065, .8, "gang", .4)
    for v, z, k in ((55, 5.2, "spricka0"), (205, 7.4, "spricka1"), (330, 17.8, "spricka0")):
        with g(v): p.marke(k, 0, z, .6, .95 if "sp" in k else .5, y=rM(z) + .022)


def s():
    n = "LighthouseSmall_01"; f = p.egen(*ute.UTE["Fasad_S"]); p.stod(n, f); huv(n, f, 21.5); s_ = ("Lighthouse_Small_01_mat0",); tw = lambda c, k: (c[0] ** 2 + c[2] ** 2) ** .5 < 3.3
    p.rund(n, s_, "puts", .75, 18.7, .003, tw, fas=.4, topp=(18.7,)); p.rund(n, s_, "putsl", .75, 1.95, .003, lambda c, k: not tw(c, k), topp=(1.95,))
    p.plan(n, s_, "pute", lambda c, k: -.3 < c[1] < 2.2, 2.9, e=.004); p.plan(n, ("Lighthouse_Small_01_mat2",), "pute", lambda c, k: 19.2 < c[1] < 19.9, 2.4, e=.004); p.plan(n, None, "pgolv", lambda c, k: 16.0 < c[1] < 16.6 and tw(c, k), 2.0, e=.004)
    p.rund(n, s_, "putsl", -.55, .62, .014, lambda c, k: c[1] < .70, fas=.6, lut=.7); st = (form.MN("fsten"),); p.plan(n, st, "pute", lambda c, k: c[1] > -1, 2.4, e=.003, fas=(.3, .1), tri=f)          # sockeln och trappan lika gamla som väggen
    for y1, r1, hv in ute.STEG: p.rund(n, st, "putsl", y1 - .40, y1 - .004, .003, lambda c, k, y1=y1, r1=r1: abs(math.hypot(c[0], c[2]) - r1 - .04) < .10 and y1 - .45 < c[1] < y1, tri=f, fas=r1)
    fler(2.955, 18.6, 9, 41); fler(2.955, 11.4, 4, 100); runtom(2.955, ((20, 18.6, 1.3, .4, "rost"), (95, 18.6, 1.6, .4, "regn"), (170, 18.6, 1.1, .4, "rost"), (250, 18.6, 1.5, .4, "regn"), (330, 18.6, 1.2, .4, "rost"), (0, 8.75, .9, .3, "regn"), (180, 10.6, .9, .3, "rost"), (31, 2.22, .6, .4, "regn")))
    p.stig([(0, 2.6), (.1, 1.6), (.9, .5)], .8065, .9, "gang")
    for v, z, k in ((62, 6.2, "spricka1"), (300, 12.8, "spricka0")):
        with g(v): p.marke(k, 0, z, .6, .95 if "sp" in k else .5, y=2.978)


def o():
    n = "Lighthouse_04"; f = p.egen(*ute.UTE["Fasad_O"]); p.stod(n, f); huv(n, f, 26.8); s_ = (n,); r = lambda c, k: (c[0] ** 2 + c[2] ** 2) ** .5 < 1.3
    p.rund(n, s_, "puts", 4.4, 25.3, .015, r, fas=.7, topp=(25.3,), mork=((14.55, 25.4),)); p.rund(n, s_, "putsl", .33, 4.0, .013, lambda c, k: c[1] < 4.05, topp=(4.0,)); p.plan(n, s_, "pute", lambda c, k: c[1] > 25.3 and c[1] < 25.8, 2.5, e=.004)
    p.rund(n, s_, "putsl", -.45, .335, .014, lambda c, k: c[1] < .34, fas=.2, lut=.7)
    fler(1.07, 25.2, 6, 8); fler(1.07, 18.2, 4, 77); runtom(1.07, ((40, 25.2, 1.2, .3, "rost"), (130, 25.2, 1.5, .3, "regn"), (220, 25.2, 1.0, .3, "rost"), (310, 25.2, 1.4, .3, "regn"), (0, 5.5, .8, .24, "regn"), (180, 13.0, .8, .24, "rost"), (90, 8.0, .8, .24, "regn"), (270, 15.4, .8, .24, "rost")))


def b():
    n = "LightBeacon_01"; p.stod(n, p.egen(*ute.UTE["Fasad_B"])); s_ = ("lightbeacon_01",); p.MITT[:] = [0., -.62]
    p.vaggar(n, s_, "puts", lambda x, z: -.24, .4, lambda c, m: c[1] < .34, topp=False, mitt=False); p.plan(n, s_, "pute", lambda c, m: c[1] < .4, 2.1, e=.004)
    p.rund(n, s_, "puts", .35, 8.35, .015, lambda c, k: c[1] > .3, fas=.2, topp=(8.35,), mork=((4.15, 6.45),)); p.MITT[:] = [0., 0.]
    p.plan(n, s_, "pute", lambda c, k: c[1] < .8 or 8.3 < c[1] < 8.8, 2.1, e=.004)
    if form.LOD == 0:
        i_ = ("lightbeacon_interior",); p.malat(n, s_, "pplat", 4.2, 6.4, .0155, lambda c, k: math.hypot(c[0], c[2] + .62) < 1.45); p.malat(n, i_, "pplat", .36, 3.4, .0025, lambda c, k: math.hypot(c[0], c[2] + .62) > .9, skala=2.6)
        p.plan(n, i_, "pgolv", lambda c, k: c[1] < .5, 1.6, e=.004)
    with at(0, -.62, 0): fler(1.235, 8.3, 6, 60); fler(1.235, 6.3, 4, 20); runtom(1.235, ((30, 8.3, 1.2, .3, "rost"), (120, 8.3, 1.5, .3, "regn"), (205, 8.3, 1.1, .3, "rost"), (300, 8.3, 1.3, .3, "regn")))


DORR = {("LighthouseMedium_01", "Door_LighthouseMedium_RIGHT_EXT_ST_B"): 1, ("LighthouseMedium_01", "Door_LighthouseMedium_LEFT_EXT_ST_B"): 1, ("LighthouseSmall_01", "Door_Lighthouse_main_RIGHT_EXT_COV_B"): -1, ("Lighthouse_04", "Door_Lightbeacon_LEFT_EXT_COV_B"): 1}          # utsidan mot +z eller -z
SLIT = {"Slit_M": (m,), "Slit_S": (s,), "Slit_O": (o,), "Slit_B": (b,), **{"Slit_" + n: ((lambda h=h, n=n, i=i, u=u: p.dorr(h, n, i, *((.97, 2.04) if 'beacon' in n else ()), ute=u)),) for i, ((h, n), u) in enumerate(DORR.items())}}
