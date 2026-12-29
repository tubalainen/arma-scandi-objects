"""Fyrarnas utsidor: målade band, lyktor, skyltar och beslag. Husets koordinater: x, y = husets z, z = höjd. M = Tärnholmen (vit med svart band), S = Kråkskär (vit med röd lykta), O = Måsklippan (vit nedtill, röd upptill), B = Lillhällan (vit med rött bälte)."""
from form import *  # noqa: F401,F403
import form, math
import numpy as np
import patina as p
SV, RO, VI, GR, S_ = "fsvartm", "frodm", "fvitm", "fgram", "platsvart"
g = lambda v: at(rz=-v)                                                              # v = vinkel från framsidan, medurs sedd uppifrån; framsidan blir mot +y


def skruvar(x, z, b, h, y):
    if form.LOD == 0: [cyl_y(x + sx * (b / 2 - .035), y, z + sz * (h / 2 - .035)) for sx in (-1, 1) for sz in (-1, 1)]


def cyl_y(x, y, z, r=.009, l=.007, m="stal"):
    with at(x, y, z, rx=-90): cyl(0, 0, 0, l, r, m, 10)


def skylt(n, x, z, b, h, y, ram=SV): lada(x - b / 2 - .012, x + b / 2 + .012, y, y + .02, z - h / 2 - .012, z + h / 2 + .012, ram, .004, adr=0); bild(n, x, y + .0215, z, b, h, "fgraf"); skruvar(x, z, b, h, y + .0215)


def lampa(x, y, z):
    """Skeppslampa i galler på vägg."""
    lada(x - .07, x + .07, y - .05, y + .03, z - .09, z + .09, SV, .008); ror([(x, y + .02, z + .03), (x, y + .13, z + .03), (x, y + .13, z - .01)], .016, SV, 10, .03)
    svarv([(.0, .0), (.075, .0), (.080, -.025), (.062, -.030)], SV, 20, x=x, y=y + .13, z=z); svarv([(.052, -.03), (.055, -.09), (.045, -.14), (.0, -.155)], "lyse", 16, x=x, y=y + .13, z=z)
    if form.LOD == 0:
        for i in range(6): a = i * pi / 3; ror([(x + .064 * cos(a), y + .13 + .064 * sin(a), z - .03), (x + .066 * cos(a), y + .13 + .066 * sin(a), z - .10), (x + .02 * cos(a), y + .13 + .02 * sin(a), z - .172)], .0035, SV, 6, .02)
        ring(x, y + .13, z - .09, .066, .0035, SV)


def ring(x, y, z, r, t, mat, n=28): n = form.nn(n, 12); ror([(x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z) for i in range(n + 1)], t, mat, 6)


def aska(r_, z0, z1, v, steg=2.2):
    """Åskledare längs tornet: kopparlina i klammer. r_(z) = väggens radie."""
    with g(v):
        Z = [z0 + (z1 - z0) * i / 12 for i in range(13)] if form.LOD == 0 else [z0, (z0 + z1) / 2, z1]; ror([(0, r_(z) + .035, z) for z in Z], .008, "farg:brun", 6)
        if form.LOD == 0: z = z0 + .5; [lada(-.02, .02, r_(z0 + i * steg) - .02, r_(z0 + i * steg) + .046, z0 + i * steg - .012, z0 + i * steg + .012, "stal", .003) for i in range(1, int((z1 - z0) / steg))]
        lada(-.045, .045, r_(z0) - .02, r_(z0) + .06, z0 - .1, z0 + 1.5, "stal", .006)


def livboj(x, y, z):
    """Livboj på en liten vit tavla med lina."""
    lada(x - .40, x + .40, y, y + .03, z - .42, z + .46, "fvitm", .006); R, r = .285, .058; n = form.nn(36, 14)
    for i in range(4):
        for k, (a0, a1, m) in enumerate(((i * 90 - 32, i * 90 + 32, "farg:rod"), (i * 90 + 32, i * 90 + 58, "farg:creme"))): st = max(3, n // 8 if k == 0 else n // 16); ror([(x + R * cos(math.radians(a0 + (a1 - a0) * j / st)), y + .03 + r * .82, z + R * sin(math.radians(a0 + (a1 - a0) * j / st))) for j in range(st + 1)], r - .002 * k, m, 12)
    if form.LOD < 2:
        for i in range(4): a = math.radians(45 + i * 90); b = math.radians(135 + i * 90); ror([(x + (R + .07 - .03 * math.sin(math.pi * t)) * cos(a + (b - a) * t), y + .09, z + (R + .07 - .03 * math.sin(math.pi * t)) * sin(a + (b - a) * t) - .02 * math.sin(math.pi * t)) for t in (0, .25, .5, .75, 1)], .006, "farg:creme", 6)
        cyl_y(x, y + .03, z + .24, .012, .13, "stal"); ror([(x + .30, y + .05, z - .30), (x + .32, y + .07, z - .5), (x + .24, y + .07, z - .62), (x + .30, y + .06, z - .5)], .007, "farg:creme", 6, .03)


def bank(L=1.5):
    """Enkel träbänk på gjutna klossar, grånad och nött. Fötterna går djupt så att den står på ojämn mark."""
    for i, y in enumerate((-.17, 0, .17)): lada(-L / 2 + .01 * i, L / 2 - .008 * i, y - .078, y + .078, .42, .465, "malat_gra", .008, adr=0)
    for x in (-L / 2 + .28, L / 2 - .28): lada(x - .09, x + .09, -.21, .21, -.6, .42, "fsten", .015)
    if form.LOD == 0: kol(-L / 2, L / 2, -.25, .25, -.6, .465, "wood")


rM = lambda z: float(np.interp(z, (.5, 2.2, 4.2, 6.2, 8.2, 10.2, 12.2, 22.2), (4.62, 4.39, 4.14, 3.92, 3.74, 3.59, 3.49, 3.08)))


def ute_m():
    n = "LighthouseMedium_01"; s = (n + "_mat0",)
    p.malat(n, s, "fsvart", 10.4, 15.0, .014); p.malat(n, s, "fsten", -4.0, .47, .010); p.malat(n, s, "fsvart", 24.0, 24.42, .010)
    with at(0, 4.40, 0):
        pass
    with g(24): skylt("s_tarn", 0, 2.35, 1.18, .40, rM(2.55) - .03)
    with g(-19): lampa(0, rM(2.9) + .02, 2.9)
    with g(-30): livboj(0, rM(1.2) - .02, 1.55)
    aska(rM, .3, 23.1, 141); aska(rM, .3, 23.1, 318)
    for v in (8, -8):                                                                 # ledstänger vid trappan
        s_ = 1 if v > 0 else -1; ror([(s_ * .80, 4.72, .05), (s_ * .80, 4.72, .98), (s_ * .80, 4.02 + .35, 1.42), (s_ * .80, 4.02 + .35, .5)], .021, SV, 12, .07)
        if form.LOD < 2: ror([(s_ * .80, 4.72, .58), (s_ * .80, 4.37, 1.0)], .014, SV, 10)


def ute_s():
    n = "LighthouseSmall_01"; s = ("Lighthouse_Small_01_mat0",)
    p.malat(n, s, "fsten", -4.0, .60, .010); p.malat(n, s, "frod", 18.72, 19.33, .010)
    with g(31): skylt("s_krak", 0, 2.45, 1.10, .373, 2.965)
    with g(-27): skylt("s_oppet", 0, 2.10, .46, .612, 2.965)
    with g(-19.5): lampa(0, 2.99, 3.05)
    with g(38): livboj(0, 4.60, 1.30)
    aska(lambda z: 2.96, 1.0, 18.6, 152); aska(lambda z: 2.96, 1.0, 18.6, 212)


def lykta_o():
    """Måsklippan: ny lagad huv av plåt utanpå den gamla, och åtta hela rutor i lyktan."""
    N = 24
    svarv([(1.50, 28.36), (1.545, 28.36), (1.545, 28.44), (1.42, 28.63), (1.27, 28.82), (1.07, 28.98), (.84, 29.11), (.45, 29.20), (.20, 29.225), (.18, 29.225)], RO, form.nn(N, 12), 25, tat=False)
    if form.LOD < 2:
        for i in range(8):                                                            # falsar
            with g(i * 45 + 22.5): ror([(0, 1.545, 28.45), (0, 1.425, 28.64), (0, 1.275, 28.83), (0, 1.075, 28.99), (0, .845, 29.12), (0, .45, 29.21), (0, .19, 29.235)], .012, RO, 6)
    for i in range(8):
        with g(i * 45 + 22.5):
            b = .345
            for t in (1, -1): ruta([(-b, .965 + t * .003, 26.96), (b, .965 + t * .003, 26.96), (b, .965 + t * .003, 28.33), (-b, .965 + t * .003, 28.33)], [(0, 0), (1, 0), (1, 1), (0, 1)], "glas", (0, t, 0))
            for q in ((-b, b, 26.93, 26.985), (-b, b, 28.30, 28.36), (-b, -b + .035, 26.98, 28.31), (b - .035, b, 26.98, 28.31)): lada(q[0], q[1], .945, .985, q[2], q[3], RO, .003)


def ute_o():
    n = "Lighthouse_04"; s = ("Lighthouse_04",)
    p.malat(n, s, "frod", 14.6, 25.36, .012, lambda c, m: abs(c[0]) + abs(c[2]) < 1.7); p.malat(n, s, "fsten", -4.0, .33, .010); p.malat(n, s, "frod", 25.62, 26.95, .012, lambda c, m: math.hypot(c[0], c[2]) < 1.1)
    lykta_o()
    with at(0, 1.285, 0): skylt("s_mask", 0, 2.575, .72, .168, 0)
    with g(90): skylt("s_obeh", 0, 1.75, .40, .252, 1.10)
    aska(lambda z: 1.10 if z < 4.3 else 1.07, .5, 25.2, 135)


def ute_b():
    n = "LightBeacon_01"; p.MITT[:] = [0., -.62]
    p.malat(n, ("lightbeacon_01",), "frod", 4.2, 6.4, .012, lambda c, m: math.hypot(c[0], c[2] + .62) < 1.45)
    p.MITT[:] = [0., 0.]
    with at(0, -.62, 0):
        with g(33): skylt("s_lill", 0, 2.35, .60, .14, 1.225)
        with g(-90): skylt("s_obeh", 0, 1.9, .40, .252, 1.235)


UTE = {"Fasad_M": (ute_m,), "Fasad_S": (ute_s,), "Fasad_O": (ute_o,), "Fasad_B": (ute_b,), "Bank": (bank,)}
