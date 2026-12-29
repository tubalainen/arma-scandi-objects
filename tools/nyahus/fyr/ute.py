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


def skylt_rund(n, v, z, b, h, R, ram=SV):
    """Skylt som är böjd efter den runda väggen. R = väggens radie; plattan går in i putsen så att ingen springa syns."""
    k = form.nn(8, 4); hv = math.degrees((b / 2 + .012) / R); vk = [v - hv + 2 * hv * i / k for i in range(k + 1)]; q = lambda a, r: (r * sin(math.radians(a)), r * cos(math.radians(a)))
    P = [q(a, R - .03) for a in vk]; Y = [q(a, R + .016) for a in vk]; platta(P + Y[::-1], z - h / 2 - .012, z + h / 2 + .012, ram, .002)
    a0, b0, a1, b1 = form.R[n]; hb = math.degrees(b / 2 / R); w = [v - hb + 2 * hb * i / k for i in range(k + 1)]
    for i in range(k):
        A, B = q(w[i], R + .0185), q(w[i + 1], R + .0185); u0, u1 = (a1 + (a0 - a1) * j / k for j in (i, i + 1)); m = math.radians((w[i] + w[i + 1]) / 2)
        ruta([(*A, z - h / 2), (*B, z - h / 2), (*B, z + h / 2), (*A, z + h / 2)], [(u0, b0), (u1, b0), (u1, b1), (u0, b1)], "fgraf", (sin(m), cos(m), 0))
    if form.LOD == 0:
        for s_ in (-1, 1):
            with g(v + s_ * hb * .88): [cyl_y(0, R + .0185, z + t * (h / 2 - .030)) for t in (-1, 1)]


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
    with g(24): skylt("s_tarn", 0, 2.35, 1.18, .40, rM(2.12) + .022)
    with g(-19): lampa(0, rM(2.9) + .02, 2.9)
    with g(-30): livboj(0, rM(1.2) + .005, 1.55)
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
    trappa(); aska(lambda z: 2.96, 1.0, 18.6, 152); aska(lambda z: 2.96, 1.0, 18.6, 212)


STEG = ((.75, 4.64, 13.6), (.56, 4.81, 13.9), (.37, 5.40, 18.4), (.18, 5.90, 23.), (-.01, 6.41, 23.), (-.20, 6.91, 23.), (-.39, 7.41, 23.), (-.58, 7.91, 23.)) + tuple((round(-.58 - .19 * i, 2), round(7.91 + .30 * i, 2), math.degrees(math.asin(3.09 / (7.91 + .30 * i)))) for i in range(1, 11))   # de tio sista syns bara där marken faller


def trappa():
    """Kråkskär: omgjutna steg med hela kanter utanpå de gamla. De går ner i marken för sluttande tomter."""
    for j, (y1, r1, hv) in enumerate(STEG):
        n = form.nn(14, 6); hv += .055 * ((j * 7) % 18); V = [math.radians(-hv + 2 * hv * i / n) for i in range(n + 1)]; R = r1 + .068; y1 += .0015 * (j % 2)
        platta([(R * sin(a), R * cos(a)) for a in V] + [((r1 - .62) * sin(a), (r1 - .62) * cos(a)) for a in (V[-1], V[0])], min(y1 - .40, -.27 * R - 1.0), y1 + .026, "btrapp", .012)      # ner under marken också i 15 graders lutning
        if j > 7:
            for a in (-2 / 3, 0, 2 / 3):
                with at(rz=-a * hv): kol(-R * math.radians(hv) / 3 - .02, R * math.radians(hv) / 3 + .02, R - .40, R * .996, y1 - .60, y1 + .026, "concrete")


def racke_o():
    """Måsklippan: räcke och lykta i hel plåt. Ersätter spelets metalldel, där en vajer är av och huven är trasig."""
    ring(0, 0, 26.555, 2.295, .024, RO, 48)
    for i in range(12):
        with g(i * 30): lada(-.022, .022, 2.250, 2.294, 25.41, 26.55, RO, .003, adr=2); lada(-.06, .06, 2.21, 2.33, 25.402, 25.418, RO, .003)
    if form.LOD < 2:
        for z in (25.80, 26.17): ring(0, 0, z, 2.272, .009, "stal", 36)
    svarv([(.86, 26.90), (1.005, 26.90), (1.005, 26.955), (.86, 26.955)], RO, 32, 30, tat=False)
    for i in range(8):
        with g(i * 45): lada(-.030, .030, .915, .975, 26.94, 28.42, RO, .004, adr=2)
    svarv([(.93, 28.32), (1.52, 28.40), (1.52, 28.43), (.93, 28.43)], RO, 24, 25, tat=False)
    svarv([(.155, 29.18), (.155, 29.42), (.215, 29.43), (.205, 29.47), (.10, 29.58), (.02, 29.615)], RO, 20, 30); cyl(0, 0, 29.6, 30.19, .010, "stal", 8)


def fyrlykta_b():
    """Lillhällan: en tydlig fyrlykta på stolpe på däckets framkant."""
    with at(.34, .66, 8.585):
        cyl(0, 0, 0, .025, .17, VI, 20); svarv([(.075, .02), (.060, .06), (.060, .62), (.10, .68), (.10, .70)], VI, 18, 40); [ror([(.15 * cos(a), .15 * sin(a), .02), (.055 * cos(a), .055 * sin(a), .30)], .012, VI, 6) for a in (.6, 2.7, 4.8)]
        svarv([(.02, .69), (.215, .69), (.225, .70), (.225, .745), (.20, .755), (.02, .755)], RO, 28, 35); cyl(0, 0, .75, .80, .10, SV, 16); svarv([(.0, .80), (.055, .81), (.065, .90), (.05, 1.0), (.0, 1.02)], "lyse", 16)
        svarv([(.170, .755), (.182, .80), (.178, .84), (.190, .88), (.186, .915), (.190, .95), (.178, .99), (.182, 1.03), (.170, 1.075)], "glas", 28, 20, tat=False)
        for i in range(6): a = i * pi / 3; ror([(.208 * cos(a), .208 * sin(a), .74), (.208 * cos(a), .208 * sin(a), 1.09)], .0075, SV, 8)
        svarv([(.02, 1.075), (.235, 1.075), (.240, 1.085), (.225, 1.115), (.13, 1.19), (.05, 1.215), (.05, 1.25), (.028, 1.27), (.0, 1.275)], RO, 28, 35); ror([(0, 0, 1.26), (0, 0, 1.46)], .005, "stal", 6)
        ror([(.0, -.06, .60), (.0, -.13, .50), (.0, -.13, .06), (0, -.30, .012), (0, -.62, .012)], .011, "stal", 8, .05)


def sockelplat_b():
    """Lillhällan inne: målad plåtsockel runt golvet, täcker springan under elskåpet."""
    n = form.nn(18, 7); V = [math.radians(205 + 118 * i / n) for i in range(n + 1)]
    with at(0, -.62, 0):
        platta([(1.052 * sin(a), 1.052 * cos(a)) for a in V] + [(1.036 * sin(a), 1.036 * cos(a)) for a in V[::-1]], .33, .66, "finne", .002)
        if form.LOD == 0:
            for v in range(210, 322, 15):
                with g(v): [cyl_y(0, 1.036, z) if False else klump(0, 1.034, z, .007, .004, .007, "stal") for z in (.39, .61)]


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
    lykta_o(); racke_o()
    with at(0, 1.285, 0): skylt("s_mask", 0, 2.575, .72, .168, 0)
    with g(90): skylt("s_obeh", 0, 1.75, .40, .252, 1.135)
    aska(lambda z: 1.10 if z < 4.3 else 1.07, .5, 25.2, 135)


def ute_b():
    n = "LightBeacon_01"; p.MITT[:] = [0., -.62]
    p.malat(n, ("lightbeacon_01",), "frod", 4.2, 6.4, .012, lambda c, m: math.hypot(c[0], c[2] + .62) < 1.45)
    p.MITT[:] = [0., 0.]
    with at(0, -.62, 0):
        fyrlykta_b(); skylt_rund("s_lill", 57, 2.12, .60, .14, 1.106)
        skylt_rund("s_obeh", -52, 1.85, .40, .252, 1.106)
    sockelplat_b()


UTE = {"Fasad_M": (ute_m,), "Fasad_S": (ute_s,), "Fasad_O": (ute_o,), "Fasad_B": (ute_b,), "Bank": (bank,)}
