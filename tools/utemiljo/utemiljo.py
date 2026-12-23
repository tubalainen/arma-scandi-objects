r"""Utemiljö: busskurar, hållplats, flaggstång, återvinningsstation, lekplats och dass.

    blender.exe -b --factory-startup --python tools\utemiljo\utemiljo.py -- <fbx-mapp> <mats.json> <ut.json>

Byggsatsen ligger i ..\smaobjekt\modell.py. Rekvisita har framsidan mot lokal +Z och origo på marken; dasset är en byggnad med
framsidan mot -Z. Allt som står på marken går ner under den så att det klarar lutning.
"""
import json, math, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "smaobjekt"))
from modell import ALL, GM, L0, L01, M, UVR, Plan, cos, pi, sin, spara  # noqa: E402
UVR.clear()
UVR.update(json.loads(Path(__file__).with_name("grafik.json").read_text()))
UVR["klarglas"] = (.04, .50, .46, .97)               # ren del av vanillas glasatlas
G = "GrafikUte"


def lada8(m, P, mat, lods=ALL, col=None):
    """Kropp av två lika polygoner P[0], P[1]."""
    n = len(P[0])
    m.solid([P[0], P[1]] + [[P[0][i], P[0][(i + 1) % n], P[1][(i + 1) % n], P[1][i]] for i in range(n)], mat, lods, col)


def skylt(m, x, y, z, w, h, yaw, ruta, t=.012, mat="Metall"):
    """Plåtskylt med grafik; (x, y, z) = framsidans mitt."""
    a = math.radians(yaw)
    pl = Plan(x, y, z, yaw)
    lada8(m, [[pl(u, v, q) for u, v in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))] for q in (-t, 0)], mat)
    m.bild(x + sin(a) * .002, y, z + cos(a) * .002, w - .01, h - .01, yaw, ruta, G)


# ================================================================== GLASRUTA till busskuren: lös och krossbar, mitt i origo, vänd åt +z
GW, GH = 1.10, 1.70
m = M("Busskur_Ruta")
m.usage = (("", "GlassFire"),)
m.ruta(Plan(0, 0, 0, 0), GW, GH, .012, None, 0, "Glas", "klarglas")
m.col.append(([[(x, y, z) for x, y in ((-GW / 2, -GH / 2), (GW / 2, -GH / 2), (GW / 2, GH / 2), (-GW / 2, GH / 2))] for z in (-.004, .004)]
              + [[(x, -GH / 2, -.004), (x, GH / 2, -.004), (x, GH / 2, .004), (x, -GH / 2, .004)] for x in (-GW / 2, GW / 2)]
              + [[(-GW / 2, y, -.004), (GW / 2, y, -.004), (GW / 2, y, .004), (-GW / 2, y, .004)] for y in (-GH / 2, GH / 2)], (0, 0, 0), GM["glass"]))
m.build()

# ================================================================== BUSSKUR I GLAS (öppen framsida +Z, ryggen i z = -0,7)
m = M("Busskur_Glas")
BX, BZ, Y0, Y1, SP = 1.76, .70, .32, 2.10, .035
XS = (-BX, -BX / 3, BX / 3, BX)
for x in XS:                                                              # bakre stolpar
    m.box(x - SP, x + SP, -.4, 2.28, -BZ - SP, -BZ + SP, "Mork")
for x in (-BX, BX):
    m.box(x - SP, x + SP, -.4, 2.28, BZ - .20 - SP, BZ - .20 + SP, "Mork")
for a, b in zip(XS, XS[1:]):                                              # ryggens ramar och rutor
    for y in (Y0, Y1):
        m.box(a + SP + .0005, b - SP - .0005, y - .025, y + .025, -BZ - .025, -BZ + .025, "Mork", col=None)
    m.kids.append(["ruta", (a + b) / 2, (Y0 + Y1) / 2, -BZ, 0])
    for y in (Y0 + .15, Y1 - .15):                                        # klämmor
        for x, s_ in ((a, 1), (b, -1)):
            m.box(*sorted((x + s_ * (SP + .0005), x + s_ * (SP + .035))), y - .03, y + .03, -BZ - .012, -BZ + .012, "Metall", L0, None)
for y in (Y0, Y1):                                                        # gavlarnas ramar
    for x in (-BX, BX):
        m.box(x - .025, x + .025, y - .025, y + .025, -BZ + SP + .0005, BZ - .20 - SP - .0005, "Mork", col=None)
m.kids.append(["ruta", -BX, (Y0 + Y1) / 2, -.10, 90])
m.box(BX - .045, BX + .045, Y0 + .0255, Y1 - .0255, -BZ + SP + .0005, BZ - .20 - SP - .0005, "Mork")      # reklamskåp i ena gaveln
for yw, s_ in ((90, 1), (270, -1)):
    m.bild(BX + s_ * .047, (Y0 + Y1) / 2, -.10, 1.06, 1.59, yw, "reklam", "GrafikUteLjus")
m.box(-BX - .12, BX + .12, 2.2805, 2.36, -BZ - .12, BZ + .30, {"*": "Mork", "-y": "Vit", "+y": "Skivgra"})        # tak med ljus undersida
m.box(-BX + .1, BX - .1, 2.2745, 2.2800, -.06, .06, "Lampa", L01, None)
for x in (-1.0, 0, 1.0):                                                  # bänk på ben
    m.box(x - .025, x + .025, .38, .43, -BZ + SP + .02, -.24, "Mork", L01, None)
    m.box(x - .025, x + .025, -.2, .3795, -.48, -.43, "Mork", ALL, None)
for i in range(3):
    m.box(-1.25, 1.25, .4305, .470, -BZ + .075 + i * .128, -BZ + .075 + i * .128 + .115, "TraLark", ALL, "wood")
m.box(-1.40, -.92, 1.02, 1.70, -BZ + .036, -BZ + .066, "Metall", L01, None)        # tidtabell på ryggen
m.bild(-1.16, 1.36, -BZ + .068, .44, .62, 0, "tidtabell", G)
bx, bz = BX - .28, BZ - .02                                                # papperskorg vid stolpen
m.lathe([(.13, .28), (.15, .80)], "Mork", (18, 12, 8), "y", (bx, 0, bz), col="metal")
m.lathe([(.153, .775), (.158, .815), (.140, .815), (.128, .78)], "Pase", (18, 12, 8), "y", (bx, 0, bz), L01, caps=False)
m.box(bx - .03, bx + .03, -.3, .2795, bz - .03, bz + .03, "Mork", col=None)
m.box(-BX - .08, BX + .08, -.35, .015, -BZ - .10, BZ + .16, "Betong", col="concrete")
m.build()

# ================================================================== BUSSKUR I TRÄ: röd, vita knutar, pulpettak (öppen framsida +Z)
m = M("Busskur_Tra")
WX, WZ, T = 1.55, .85, .09
hb, hf = 2.12, 2.42                                                        # väggens höjd bak och fram
hz = lambda z: hb + (hf - hb) * (z + WZ) / (2 * WZ)
m.box(-WX, WX, -.35, .06, -WZ - .02, WZ + .02, "Betong", col="concrete")
m.box(-WX, WX, .0605, hb, -WZ, -WZ + T, {"*": "Tra", "-z": "TraRod", "-x": "TraRod", "+x": "TraRod"}, col="wood")
for x0, q, s_ in ((-WX, 0, -1), (WX - T, 1, 1)):                           # gavlar med glugg så att man ser bussen
    z0, z1, g0, g1, y0, y1 = -WZ + T + .0005, WZ, -.25, .35, 1.15, 1.75
    for a, b, c, topp in ((z0, g0, .0605, None), (g1, z1, .0605, None), (g0, g1, .0605, y0), (g0, g1, y1, None)):
        m.prism([(a, c), (b, c), (b, topp or hz(b)), (a, topp or hz(a))], x0, x0 + T, {q: "TraRod", "*": "Tra"}, col="wood")
    xu = x0 if s_ < 0 else x0 + T
    for a, b, c, d in ((g0 - .07, g1 + .07, y0 - .07, y0), (g0 - .07, g1 + .07, y1, y1 + .07), (g0 - .07, g0, y0 + .0005, y1 - .0005), (g1, g1 + .07, y0 + .0005, y1 - .0005)):
        m.box(*sorted((xu + s_ * .0005, xu + s_ * .022)), c, d, a, b, "Vit", col=None)
for i in range(1, 15):                                                     # lockpanelens läkt, bara närmaste nivån
    x = -WX + i * (2 * WX / 15)
    m.box(x - .022, x + .022, .10, hb - .03, -WZ - .018, -WZ - .0005, "TraRod", L0, None)
for sx in (-1, 1):                                                         # knutbrädor
    m.box(*sorted((sx * (WX + .022), sx * (WX - .10))), .08, hz(-WZ) - .02, -WZ - .040, -WZ - .0185, "Vit", ALL, None)
    m.box(*sorted((sx * (WX + .022), sx * (WX - .10))), .08, hf - .02, WZ + .0005, WZ + .022, "Vit", ALL, None)
m.box(-WX + .1005, WX - .1005, hf - .20, hf - .02, WZ - .05, WZ + .0215, "Vit", col="wood")
m.box(-.30, .30, hf - .155, hf - .055, WZ + .0220, WZ + .028, "Metall", L01, None)
m.bild(0, hf - .105, WZ + .030, .56, .09, 0, "hpl_namn", G)
tz = [-WZ - .22, WZ + .30]
yt = lambda z, h=0: hz(z) + .002 + h
m.prism([(tz[0], yt(tz[0])), (tz[1], yt(tz[1])), (tz[1], yt(tz[1], .05)), (tz[0], yt(tz[0], .05))], -WX - .20, WX + .20, "Tra", col="wood")
m.prism([(tz[0] - .02, yt(tz[0], .0505)), (tz[1] + .02, yt(tz[1], .0505)), (tz[1] + .02, yt(tz[1], .062)), (tz[0] - .02, yt(tz[0], .062))], -WX - .22, WX + .22, "Papp", col=None)
m.box(-WX - .20, WX + .20, yt(tz[1]) - .06, yt(tz[1], .047), tz[1] + .0005, tz[1] + .022, "Vit", col=None)
for s_ in (-1, 1):
    m.prism([(tz[0], yt(tz[0], -.06)), (tz[1], yt(tz[1], -.06)), (tz[1], yt(tz[1], .047)), (tz[0], yt(tz[0], .047))], *sorted((s_ * (WX + .2005), s_ * (WX + .222))), "Vit", col=None)
for i in range(3):                                                         # väggfast bänk
    m.box(-WX + T + .0005, WX - T - .0005, .46, .495, -WZ + T + .02 + i * .13, -WZ + T + .14 + i * .13, "Tra", ALL, "wood")
for x in (-.9, 0, .9):
    m.box(x - .03, x + .03, .0605, .4595, -WZ + T + .30, -WZ + T + .36, "Tra", ALL, None)
m.box(.42, .90, 1.10, 1.78, -WZ + T + .0005, -WZ + T + .02, "Metall", L01, None)
m.bild(.66, 1.44, -WZ + T + .022, .44, .62, 0, "tidtabell", G)
m.build()

# ================================================================== HÅLLPLATSSTOLPE
m = M("Hallplats")
m.lathe([(.030, -.6), (.030, 2.75), (.024, 2.765)], "Metall", (14, 10, 6), "y", (0, 0, 0), col="metal")
for yw, z in ((0, .046), (180, -.046)):
    skylt(m, 0, 2.42, z, .45, .592, yw, "hallplats")
    skylt(m, 0, 2.06, z, .56, .09, yw, "hpl_namn")
for y in (2.24, 2.60, 2.06):
    m.box(-.05, .05, y - .015, y + .015, -.0335, .0335, "Metall", L0, None)
skylt(m, 0, 1.35, .050, .34, .478, 0, "tidtabell", .016, "Mork")
m.box(-.04, .04, 1.30, 1.40, .0, .0335, "Metall", L0, None)
m.box(-.16, .16, -.35, .025, -.16, .16, "Betong", col="concrete")
m.build()

# ================================================================== FLAGGSTÅNG 10 m (duken är vanillas animerade flagga, eget barn)
m = M("Flaggstang")
m.lathe([(.062, .06), (.062, 1.2), (.058, 3.5), (.050, 6.0), (.040, 8.3), (.030, 9.96)], "Vit", (18, 12, 8))
m.lathe([(.062, .06), (.062, 9.96)], "Vit", (8, 6, 6), lods=(), col="metal")
m.lathe([(.034, 9.9605), (.045, 9.975), (.045, 9.99), (.018, 10.0)], "Massing", (14, 10, 6))
n = 8                                                                      # förgylld knopp
m.lathe([(max(0, .085 * sin(pi * i / n)), 10.07 - .085 * cos(pi * i / n)) for i in range(n + 1)], "Massing", (16, 12, 8), caps=False)
m.box(-.32, .32, -.5, .055, -.32, .32, "Betong", col="concrete")
for s_ in (-1, 1):                                                         # fällbeslag med två bultar
    m.box(*sorted((s_ * .064, s_ * .076)), .02, 1.05, -.05, .05, "Metall", ALL, "metal")
for y in (.30, .92):
    m.lathe([(.011, -.10), (.011, .10)], "Metall", (8, 6, 6), "x", (0, y, 0), L01)
    for s_ in (-1, 1):
        m.lathe([(.020, s_ * .088 - .010), (.020, s_ * .088 + .010)], "Metall", (6, 6, 6), "x", (0, y, 0), L0)
m.box(-.012, .012, 1.20, 1.34, .055, .085, "Metall", L0, None)              # linknape
m.box(-.010, .010, 1.14, 1.40, .0855, .100, "Metall", L0, None)
for x in (-.018, .018):
    m.beam((x, 1.27, .092), (x * .8, 9.88, .062), .006, .006, "Papper", L01, None)
m.box(-.02, .02, 9.86, 9.92, .020, .085, "Metall", L01, None)
m.build()


# ================================================================== ÅTERVINNING: behållare (framsida +Z)
def behallare(namn, ruta, typ):
    m = M(namn)
    w, d = .85, .65
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.box(*sorted((sx * w, sx * (w - .14))), -.12, .10, *sorted((sz * d, sz * (d - .14))), "Mork", ALL, None)
    m.prism([(-d, .1005), (d, .1005), (d, 1.32), (d - .28, 1.78), (-d, 1.78)], -w, w, "Behallare")
    for x in (-.55, 0, .55):                                               # förstärkningsribbor
        m.box(x - .03, x + .03, .16, 1.70, -d - .025, -d - .0005, "Behallare", L01, None)
    for s_ in (-1, 1):
        for z in (-.42, 0, .42):
            m.box(*sorted((s_ * (w + .0005), s_ * (w + .025))), .16, 1.26, z - .03, z + .03, "Behallare", L01, None)
    m.box(-w - .03, w + .03, 1.7805, 1.82, -d - .03, d - .26, "Behallare", col=None)
    for x in (-.45, .45):                                                  # lyftöglor för kranbilen
        m.box(x - .015, x + .015, 1.8205, 1.94, -.24, -.20, "Metall", L01, None)
        m.box(x - .015, x + .015, 1.8205, 1.94, -.06, -.02, "Metall", L01, None)
        m.box(x - .015, x + .015, 1.9405, 1.97, -.24, -.02, "Metall", L01, None)
    k = math.hypot(.46, .28)                                               # luckor i det sneda taket
    q = lambda x, s, t: (x, 1.32 + .46 / k * s + .28 / k * t, d - .28 / k * s + .46 / k * t)

    def platta(x0, x1, s0, s1, t0, t1, mat, lods=ALL):
        lada8(m, [[q(a, b, t) for a, b in ((x0, s0), (x1, s0), (x1, s1), (x0, s1))] for t in (t0, t1)], mat, lods)
    for x in (-.42, .42):
        if typ == "lucka":
            platta(x - .33, x + .33, .06, .46, .0005, .022, "Mork")
            platta(x - .12, x + .12, .08, .11, .0225, .050, "Metall", L01)
        else:
            platta(x - .30, x + .30, .14, .34, .0005, .014, "Mork")
            platta(x - .33, x + .33, .345, .40, .0005, .075, "Behallare", L01)
    skylt(m, 0, .86, d + .013, 1.05, .644, 0, ruta)
    m.build()


for namn, ruta, typ in (("Atervinning_Papper", "av_papper", "lucka"), ("Atervinning_Plast", "av_plast", "lucka"), ("Atervinning_Metall", "av_metall", "springa"), ("Atervinning_Tidningar", "av_tidning", "springa")):
    behallare(namn, ruta, typ)


def igloo(namn, ruta, farg):
    """Glasigloo med runda inkast och gummikrage."""
    m = M(namn)
    seg = (28, 18, 12)
    m.lathe([(.66, .02), (.72, .10), (.74, .55), (.72, .95), (.64, 1.30), (.50, 1.55), (.30, 1.70), (.12, 1.745)], farg, seg)
    m.lathe([(.72, -.12), (.72, 1.0)], farg, (8, 6, 6), lods=(), col="metal")
    m.lathe([(.55, 1.0005), (.55, 1.62)], farg, (8, 6, 6), lods=(), col="metal")
    m.lathe([(.58, -.12), (.62, .0195)], "Mork", seg)
    m.lathe([(.05, 1.7455), (.05, 1.86)], "Metall", (10, 8, 6), lods=L01)
    m.box(-.09, .09, 1.8605, 1.885, -.012, .012, "Metall", L01, None)
    for yw in (0, 125, 235):                                               # inkast
        a = math.radians(yw)
        p2 = Plan(sin(a) * .585, 1.29, cos(a) * .585, yw)
        m.ring(p2, .17, .17, .0849, .035, -.04, .100, "Mork")
        m.ruta(p2, .17, .17, .0849, None, .084, "Svart")
    ry = lambda y: .72 + .02 * (y - .10) / .45 if y < .55 else .74 - .02 * (y - .55) / .40      # kroppens radie på höjden y
    for w, h, ut, inn, mat, rt in ((.78, .478, .005, .035, "Metall", None), (.77, .468, .0075, None, G, ruta)):     # etiketten följer formen
        m.valvd(0, 0, [(ry(y) + ut, y) for y in (.70 - h / 2, .55, .70 + h / 2)], 0, -w / 2, w / 2, inn, mat, rt)
    m.build()


igloo("Atervinning_Glas_Fargat", "av_fglas", "Behallare")
igloo("Atervinning_Glas_Ofargat", "av_oglas", "Vit")

m = M("Atervinning_Plank")                                                 # plank i sektion 3 m, bräderna mot +Z
for x in (-1.45, 0, 1.45):
    m.box(x - .05, x + .05, -.6, 1.60, -.10, -.0005, "Tra", ALL, "wood")
for y in (.35, 1.45):
    m.box(-1.5, 1.5, y - .045, y + .045, .0, .045, "Tra", ALL, None)
for i in range(20):
    x = -1.5 + i * .15
    m.box(x + .006, x + .144, .06 + (i * 7 % 3) * .008, 1.68 + (i * 5 % 4) * .007, .0455, .068, "Tra", ALL, None)
m.box(-1.5, 1.5, .06, 1.70, 0, .068, "Tra", (), "wood")
m.build()

m = M("Atervinning_Tavla")
for x in (-.55, .55):
    m.lathe([(.030, -.6), (.030, 2.10), (.024, 2.115)], "Metall", (14, 10, 6), "y", (x, 0, 0), col="metal")
skylt(m, 0, 1.58, .044, 1.30, .934, 0, "av_tavla")
m.box(-.65, .65, 1.113, 2.047, .031, .044, "Metall", (), "metal")
m.build()

m = M("Atervinning_Skrap")                                                 # det som alltid blir stående bredvid
m.box(-.32, .16, .001, .36, -.20, .18, "Kartong", ALL, "wood")
m.box(-.31, -.09, .3605, .366, -.36, -.05, "Kartong", L01, None)
c, s_ = cos(.5), sin(.5)
lada8(m, [[(.44 + a * c - b * s_, y, .05 + a * s_ + b * c) for a, b in ((-.17, -.13), (.17, -.13), (.17, .13), (-.17, .13))] for y in (.001, .24)], "Kartong")
m.lathe([(.10, .0), (.19, .05), (.21, .16), (.16, .27), (.05, .34), (.07, .40)], "Pase", (14, 10, 8), "y", (-.05, 0, .46))
for x, z in ((.18, .42), (.27, .50), (.24, .33)):
    m.lathe([(.036, .0), (.036, .17), (.014, .23), (.014, .29)], "Behallare", (10, 8, 6), "y", (x, 0, z), L01)
m.build()

# ================================================================== LEKPLATS
m = M("Lek_Gungor")                                                        # två gungor, gungriktning z
YB = 2.25
for s_ in (-1, 1):
    x = s_ * 1.75
    for q in (-1, 1):
        m.beam((x + s_ * .18, -.5, q * 1.12), (x, YB - .06, q * .03), .11, .11, "TraLark")
    m.box(x - .03, x + .03, .95, 1.05, -.52, .52, "TraLark", ALL, None)
    m.box(x - .08, x + .08, YB - .16, YB + .08, -.09, .09, "Metall", L01, None)
m.lathe([(.065, -2.0), (.065, 2.0)], "TraLark", (14, 10, 8), "x", (0, YB, 0), col="wood")
for g, sv in ((-.80, .10), (.80, -.06)):
    ys = .46
    for x in (g - .23, g + .23):
        m.box(x - .02, x + .02, YB - .105, YB + .075, -.075, .075, "Metall", L01, None)
        m.beam((x, YB - .10, 0), (x, ys + .02, sv), .012, .012, "Metall", ALL, None)
    m.box(g - .25, g + .25, ys, ys + .035, sv - .09, sv + .09, "Mork", ALL, "metal")
m.build()

m = M("Lek_Torn")                                                          # lektorn: plattform 1,2 m, rutschkana åt +Z, stege i -Z
TW, PH = .60, 1.20
for sx in (-1, 1):
    for sz in (-1, 1):
        m.box(*sorted((sx * TW, sx * (TW + .10))), -.6, 2.45, *sorted((sz * TW, sz * (TW + .10))), "TraLark", ALL, "wood")
m.box(-TW + .0005, TW - .0005, PH - .10, PH - .0005, -TW, TW, "TraLark", ALL, None)
for i in range(6):
    m.box(-TW + .002, TW - .002, PH, PH + .028, -TW + .005 + i * .199, -TW + .195 + i * .199, "TraLark", ALL, None)
m.box(-TW, TW, PH - .10, PH + .028, -TW, TW, "TraLark", (), "wood")
for s_, mt in ((-1, "Gul"), (1, "Bla")):                                   # sidopaneler
    m.box(*sorted((s_ * (TW + .02), s_ * (TW + .05))), PH + .06, PH + .74, -TW + .0005, TW - .0005, mt)
for sz in (-1, 1):                                                         # smala paneler bredvid öppningarna
    for s_ in (-1, 1):
        m.box(*sorted((s_ * .32, s_ * (TW - .0005))), PH + .06, PH + .74, *sorted((sz * (TW + .02), sz * (TW + .05))), "Rod")
k = .62                                                                    # sadeltak med nock längs z
yn = 2.45 + .02 + k * .5
for s_ in (-1, 1):
    m.prism([(s_ * (TW + .30), 2.36), (s_ * .0003, yn), (s_ * .0003, yn + .045), (s_ * (TW + .30), 2.405)], -TW - .28, TW + .28, "Rod", axis="z")
m.prism([(-.27, 2.58), (.27, 2.58), (0, 2.735)], TW + .055, TW + .075, "Gul", ALL, None, axis="z")
x0, z0, z1 = .27, TW + .02, TW + 2.35                                      # rutschkanan
sy = lambda z: PH + .02 - (z - z0) * (PH - .28) / (z1 - z0)
m.prism([(z0, sy(z0) - .03), (z1, sy(z1) - .03), (z1, sy(z1)), (z0, sy(z0))], -x0, x0, "Rostfri")
m.prism([(z1 + .0005, sy(z1) - .03), (z1 + .42, sy(z1) - .05), (z1 + .42, sy(z1) - .02), (z1 + .0005, sy(z1))], -x0, x0, "Rostfri")
for s_ in (-1, 1):
    X = sorted((s_ * (x0 + .0005), s_ * (x0 + .035)))
    m.prism([(z0 + .06, sy(z0) - .12), (z1, sy(z1) - .06), (z1, sy(z1) + .13), (z0 + .06, sy(z0 + .06) + .19)], *X, "Gul")
    m.prism([(z1 + .0005, sy(z1) - .06), (z1 + .42, sy(z1) - .08), (z1 + .42, sy(z1) + .06), (z1 + .0005, sy(z1) + .13)], *X, "Gul")
for z, y in ((z0 + 1.1, sy(z0 + 1.1) - .11), (z1 + .30, sy(z1) - .09)):       # rutschkanans ben med tvärjärn
    for s_ in (-1, 1):
        m.box(*sorted((s_ * .22, s_ * .27)), -.4, y - .0405, z - .025, z + .025, "Metall", ALL, None)
    m.box(-.30, .30, y - .04, y, z - .03, z + .03, "Metall", ALL, None)
for s_ in (-1, 1):                                                         # stege
    m.beam((s_ * .28, -.2, -TW - .55), (s_ * .28, PH + .02, -TW - .12), .045, .09, "TraLark", ALL, None)
for i in range(5):
    y = .16 + i * .235
    z = -TW - .55 + (y + .2) / (PH + .22) * .43
    m.box(-.2555, .2555, y - .02, y + .02, z - .045, z + .045, "TraLark", ALL, "wood")
m.build()

m = M("Lek_Sandlada")
R_, h = 1.25, .26
for s_ in (-1, 1):
    m.box(-R_, R_, -.3, h, *sorted((s_ * R_, s_ * (R_ - .10))), "TraLark", ALL, "wood")
    m.box(*sorted((s_ * R_, s_ * (R_ - .10))), -.3, h, -R_ + .1005, R_ - .1005, "TraLark", ALL, "wood")
for sx in (-1, 1):                                                         # hörnsitsar
    for sz in (-1, 1):
        lada8(m, [[(sx * (R_ + .02 - a), y, sz * (R_ + .02 - b)) for a, b in ((0, 0), (.50, 0), (0, .50))] for y in (h + .0005, h + .035)], "TraLark")
N, RI = 8, R_ - .1005                                                      # sand med mjuka gropar
ys = lambda x, z: .11 + .035 * sin(x * 3.1 + .6) * cos(z * 2.7) + .02 * sin(5.3 * z + x)
for i in range(N):
    for j in range(N):
        X = [(-RI + 2 * RI * (i + a) / N, -RI + 2 * RI * (j + b) / N) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
        for T3 in ((0, 1, 2), (0, 2, 3)):
            P = [(X[q][0], ys(*X[q]), X[q][1]) for q in T3]
            nn = [((ys(p[0] - .02, p[2]) - ys(p[0] + .02, p[2])) / .04, 1, (ys(p[0], p[2] - .02) - ys(p[0], p[2] + .02)) / .04) for p in P]
            m.face(P, [(p[0] / 2, p[2] / 2) for p in P], (sum(q[0] for q in nn), 3, sum(q[2] for q in nn)), "Sand", ALL, nn)
m.box(-RI, RI, -.2, .11, -RI, RI, "Sand", (), "concrete")
m.lathe([(.062, .10), (.082, .25)], "Rod", (14, 10, 8), "y", (.35, 0, .25), L01)            # hink, sandkaka och spade
m.lathe([(.090, .15), (.066, .27)], "Sand", (12, 8, 6), "y", (-.15, -.06, .10), L01)
m.beam((-.45, .165, -.30), (-.17, .175, -.42), .022, .016, "Bla", L01, None)
m.beam((-.17, .175, -.42), (-.05, .160, -.47), .075, .010, "Bla", L01, None)
m.build()

m = M("Lek_Alg")                                                           # gungdjur på fjäder: älg
for i in range(7):
    m.lathe([(.085, .03 + i * .055), (.100, .045 + i * .055), (.085, .060 + i * .055)], "Rod", (14, 10, 6), "y", (.006 * (-1) ** i, 0, 0))
m.lathe([(.10, .0), (.10, .43)], "Rod", (8, 6, 6), lods=(), col="metal")
m.box(-.20, .20, -.3, .028, -.20, .20, "Betong", col="concrete")
m.box(-.10, .10, .4305, .455, -.24, .24, "Metall", ALL, None)
AL = [([(-.42, .4555), (.24, .4555), (.30, .78), (-.36, .80)], .105), ([(.10, .70), (.32, .60), (.52, 1.02), (.28, 1.10)], .060),      # kropp, hals, huvud (z, y)
      ([(.28, 1.00), (.70, .84), (.76, .95), (.60, 1.12), (.34, 1.20)], .080)]
for P, b in AL:
    m.prism(P, -b, b, "Brun")
for s_ in (-1, 1):                                                          # hornen sitter utanpå huvudet
    m.prism([(.36, 1.08), (.46, 1.06), (.54, 1.34), (.40, 1.47), (.24, 1.44), (.18, 1.30)], *sorted((s_ * .0805, s_ * .105)), "Gul", ALL, None)
m.box(-.16, .16, .8005, .83, -.32, .04, "Mork", ALL, "metal")                 # sits, handtag, fotstöd, ögon
m.lathe([(.016, -.24), (.016, .24)], "Rod", (10, 8, 6), "x", (0, .96, .33))
m.lathe([(.016, -.24), (.016, .24)], "Rod", (10, 8, 6), "x", (0, .55, .12))
for a, b in ((.0805, .086), (-.086, -.0805)):
    m.lathe([(.016, a), (.016, b)], "Svart", (10, 8, 6), "x", (0, 1.03, .57), L01)
m.build()

m = M("Lek_Skylt")
m.lathe([(.030, -.6), (.030, 1.95), (.024, 1.965)], "Metall", (14, 10, 6), col="metal")
skylt(m, 0, 1.58, .046, .55, .70, 0, "lek_skylt")
m.build()

# ================================================================== DASS (byggnad, dörren mot -Z)
DX, DZ, T, F = .80, .90, .06, .22
DW, DH = .92, 1.98                                                         # dörröppning, mitt på
XD = -DW / 2                                                               # gångjärnssidan
HT = lambda z: 2.46 - (z + DZ) * .16                                       # pulpettak, högst fram


def hjarta(t):
    """Hjärtats radie (cirka 0,16 m brett) i riktning t."""
    lo, hi = 0.0, .2
    for _ in range(30):
        r = (lo + hi) / 2
        a, b = r * cos(t) / .070, r * sin(t) / .070 + .10
        if (a * a + b * b - 1) ** 3 - a * a * b ** 3 < 0:
            lo = r
        else:
            hi = r
    return lo


def grund(m):
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.box(*sorted((sx * (DX - .02), sx * (DX - .24))), -.4, F - .10, *sorted((sz * (DZ - .02), sz * (DZ - .24))), "Betong", col="concrete")
    m.box(-DX, DX, F - .0995, F - .030, -DZ, DZ, "Tra", ALL, "wood")
    m.box(-.45, .45, -.3, F - .115, -DZ - .42, -DZ - .03, "Betong", col="concrete")     # trappsten


m = M("Dass")
grund(m)
for i in range(9):
    b = (2 * DZ - 2 * T) / 9
    z = -DZ + T + .003 + i * b
    m.box(-DX + T + .0005, DX - T - .0005, F - .0295, F - (i % 3) * .0015, z, z + b - .006, "Tra", ALL, None)
m.box(XD + .0005, -XD - .0005, F - .0295, F - .001, -DZ, -DZ + T, "Tra", ALL, None)                          # tröskel
m.box(-DX + T, DX - T, F - .0295, F, -DZ, DZ - T, "Tra", (), "wood")
y0 = F - .0295
for a, b in ((-DX, XD), (-XD, DX)):                                        # front
    m.box(a, b, y0, HT(-DZ), -DZ, -DZ + T, {"*": "TraRod", "+z": "Tra"}, col="wood")
m.box(XD, -XD, F + DH, HT(-DZ), -DZ, -DZ + T, {"*": "Tra", "-z": "TraRod"}, col="wood")
m.box(-DX, DX, y0, HT(DZ), DZ - T, DZ, {"*": "TraRod", "-z": "Tra"}, col="wood")
for x0, ut in ((-DX, 0), (DX - T, 1)):                                     # sidor
    P = [(-DZ + T + .0005, y0), (DZ - T - .0005, y0), (DZ - T - .0005, HT(DZ - T)), (-DZ + T + .0005, HT(-DZ + T))]
    m.prism(P, x0, x0 + T, {ut: "TraRod", "*": "Tra"}, col="wood")
for i in range(1, 9):                                                      # läkt på sidor och rygg
    z = -DZ + i * .2
    for s_ in (-1, 1):
        m.box(*sorted((s_ * (DX + .0005), s_ * (DX + .018))), F - .02, HT(z) - .04, z - .020, z + .020, "TraRod", L0, None)
for i in range(1, 8):
    x = -DX + i * .2
    m.box(x - .020, x + .020, F - .02, HT(DZ) - .03, DZ + .0005, DZ + .018, "TraRod", L0, None)
for sx in (-1, 1):                                                         # vita knutar
    m.box(*sorted((sx * (DX + .022), sx * (DX - .08))), F - .03, HT(-DZ) - .02, -DZ - .022, -DZ - .0005, "Vit", ALL, None)
    m.box(*sorted((sx * (DX + .022), sx * (DX - .08))), F - .03, HT(DZ) - .02, DZ + .0185, DZ + .038, "Vit", ALL, None)
for a, b, c, d in ((XD - .085, XD - .0005, F - .03, F + DH + .085), (-XD + .0005, -XD + .085, F - .03, F + DH + .085), (XD, -XD, F + DH + .0005, F + DH + .085)):
    m.box(a, b, c, d, -DZ - .0215, -DZ - .0005, "Vit", ALL, None)           # dörrfoder
zt = (-DZ - .28, DZ + .18)
yt = lambda z, h=0: HT(z) + .001 + h
m.prism([(zt[0], yt(zt[0])), (zt[1], yt(zt[1])), (zt[1], yt(zt[1], .045)), (zt[0], yt(zt[0], .045))], -DX - .16, DX + .16, "Tra", col="wood")
m.prism([(zt[0] - .03, yt(zt[0], .0455)), (zt[1] + .02, yt(zt[1], .0455)), (zt[1] + .02, yt(zt[1], .056)), (zt[0] - .03, yt(zt[0], .056))], -DX - .19, DX + .19, "Papp", col=None)
m.box(-DX - .16, DX + .16, yt(zt[0], -.05), yt(zt[0], .040), zt[0] - .022, zt[0] - .0005, "Vit", col=None)
for s_ in (-1, 1):
    m.prism([(zt[0], yt(zt[0], -.05)), (zt[1], yt(zt[1], -.05)), (zt[1], yt(zt[1], .042)), (zt[0], yt(zt[0], .042))], *sorted((s_ * (DX + .1605), s_ * (DX + .182))), "Vit", col=None)
# sittbänk med hål, lock mot väggen, tidningar, papper och barkhink
BZ0, BY, ZB = DZ - T - .52, F + .46, DZ - T - .0005
xi = DX - T - .0005
hx, hz_, hr, hk = -.14, DZ - T - .27, .13, .1695
m.box(-xi, xi, F + .0005, BY - .0305, BZ0, BZ0 + .025, "Tra", ALL, "wood")
for a, b, c, d in ((-xi, hx - hk - .0005, BZ0 - .02, ZB), (hx + hk + .0005, xi, BZ0 - .02, ZB), (hx - hk, hx + hk, BZ0 - .02, hz_ - hk), (hx - hk, hx + hk, hz_ + hk, ZB)):
    m.box(a, b, BY - .03, BY, c, d, "Tra", ALL, None)
m.box(-xi, xi, BY - .03, BY, BZ0 - .02, ZB, "Tra", (), "wood")


def halplatta(pt, r, k, n, z, mat, l, vand):
    """Kvadrat med hål: r(t) = hålets radie, k = halva sidan; pt(u, v, d) ger 3D-punkten, vand = normalen utåt."""
    V = [2 * pi * i / n for i in range(n + 1)]
    for a, b in zip(V, V[1:]):
        H = [(r(t) * cos(t), r(t) * sin(t)) for t in (a, b)]
        Y = [(k * cos(t) / max(abs(cos(t)), abs(sin(t))), k * sin(t) / max(abs(cos(t)), abs(sin(t)))) for t in (a, b)]
        P = [H[0], H[1], Y[1], Y[0]]
        m.face([pt(*p, z) for p in P], [(p[0] / 2, p[1] / 2) for p in P], vand, mat, (l,))
    return [(r(t) * cos(t), r(t) * sin(t)) for t in V]


for l, n in ((0, 24), (1, 16), (2, 8)):
    H = halplatta(lambda u, v, d: (hx + u, d, hz_ + v), lambda t: hr, hk, n, BY, "Tra", l, (0, 1, 0))
    for p, q in zip(H, H[1:]):
        P = [(hx + p[0], BY - .20, hz_ + p[1]), (hx + q[0], BY - .20, hz_ + q[1]), (hx + q[0], BY, hz_ + q[1]), (hx + p[0], BY, hz_ + p[1])]
        m.face(P, [(0, 0), (.02, 0), (.02, .1), (0, .1)], (-p[0] - q[0], 0, -p[1] - q[1]), "Svart", (l,))
m.box(hx - .16, hx + .16, BY - .215, BY - .20, hz_ - .16, hz_ + .16, "Svart", ALL, None)
m.lathe([(.155, DZ - T - .035), (.155, DZ - T - .012)], "TraRod", (20, 12, 8), "z", (hx, BY + .16, 0))              # locket
m.box(hx - .03, hx + .03, BY + .145, BY + .175, DZ - T - .06, DZ - T - .0355, "Tra", L0, None)
for i in range(3):
    m.box(.36 - i * .008, .57 - i * .005, BY + .001 + i * .012, BY + .0125 + i * .012, DZ - T - .36 + i * .01, DZ - T - .07 + i * .006, "Papper", L01, None)
u = UVR["tidning0"]
yb = BY + .0390
m.face([(.344, yb, DZ - T - .338), (.558, yb, DZ - T - .338), (.558, yb, DZ - T - .06), (.344, yb, DZ - T - .06)],
       [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])], (0, 1, 0), G, L01)
m.lathe([(.055, .30), (.055, .41)], "Papper", (14, 10, 8), "x", (0, F + .86, DZ - T - .11), L01)                 # pappersrulle på pinne
m.box(.262, .2995, F + .853, F + .867, DZ - T - .117, DZ - T - .103, "Tra", L0, None)
m.box(.240, .2615, F + .80, F + .92, DZ - T - .13, DZ - T - .0005, "Tra", L0, None)
m.lathe([(.11, F + .002), (.14, F + .27)], "Metall", (16, 12, 8), "y", (.58, 0, BZ0 - .17), L01, col="metal")            # hink med bark
m.lathe([(.1335, F + .2705), (.10, F + .30), (.02, F + .32)], "Brun", (12, 8, 6), "y", (.58, 0, BZ0 - .17), L0)
m.bild(-DX + T + .003, F + 1.45, .10, .25, .356, 90, "dass_regler", G, L01)
m.bild(DX - T - .003, F + 1.45, .15, .25, .358, 270, "dass_almanacka", G, L01)
m.prt.append(("door_ext", [(XD, F, -DZ + T / 2), (-XD, F, -DZ + T / 2), (-XD, F + DH, -DZ + T / 2), (XD, F + DH, -DZ + T / 2)], (0, 0, 1)))
m.kids.append(["ddorr", XD + .005, F + .008, -DZ - .002, 0])
m.build()

# dörrblad med riktigt hjärthål: gångjärn i origo på yttersidan, bladet åt +x, tjockleken inåt (+z), öppnas mot -z
m = M("Dass_Dorr")
m.usage = (("", "DoorFireView"),)
BW, BH, tj = DW - .012, DH - .014, .030
cx, cy, hk = BW / 2, 1.52, .15
for a, b, c, d in ((0, cx - hk, 0, BH), (cx + hk, BW, 0, BH), (cx - hk, cx + hk, 0, cy - hk), (cx - hk, cx + hk, cy + hk, BH)):
    m.box(a, b, c, d, 0, tj, {"*": "Tra", "-z": "TraRod"}, col="wood")
for l, n in ((0, 48), (1, 24), (2, 16)):
    pt = lambda u, v, d: (cx + u, cy + v, d)
    halplatta(pt, hjarta, hk, n, 0, "TraRod", l, (0, 0, -1))
    H = halplatta(pt, hjarta, hk, n, tj, "Tra", l, (0, 0, 1))
    for p, q in zip(H, H[1:]):
        e = (q[1] - p[1], p[0] - q[0])
        if math.hypot(*e) > 1e-5:                                            # moturs runt hålet: normalen in mot hålets mitt
            m.face([pt(*p, 0), pt(*q, 0), pt(*q, tj), pt(*p, tj)], [(0, 0), (.01, 0), (.01, .015), (0, .015)], (-e[0], -e[1], 0), "Tra", (l,))
for x in (.15, .30, .61, .76):                                              # brädskarvar
    m.box(x - .003, x + .003, .01, BH - .01, -.0025, -.0005, "Mork", L0, None)
for y in (.25, 1.76):                                                       # tvärslåar inne och gångjärn ute
    m.box(.05, BW - .05, y - .05, y + .05, tj + .0005, tj + .024, "Tra", ALL, None)
    m.box(.005, .42, y - .018, y + .018, -.0085, -.0030, "Mork", L01, None)
m.beam((.14, .32, tj + .012), (BW - .20, 1.28, tj + .012), .021, .09, "Tra", L01, None)
for z0, z1 in ((-.045, -.0005), (tj + .0005, tj + .045)):                    # trähandtag
    m.box(BW - .09, BW - .06, .90, 1.06, z0, z1, "Tra", L01, None)
m.build()

m = M("Dass_Ruin")
grund(m)
m.box(-DX, -DX + T, F - .0295, F + .8, -.2, DZ, {"*": "Tra", "-x": "TraRod"}, col="wood")
m.box(-DX + T + .0005, .1, F - .0295, F + .45, DZ - T, DZ, {"*": "Tra", "+z": "TraRod"}, col="wood")
m.prism([(-.75, F + .02), (-.72, F - .02), (.62, F + .56), (.60, F + .60)], -.60, .85, {"*": "Tra", 5: "Papp"}, col="wood")
m.prism([(DX + .05, .30), (DX + .08, .26), (DX + 1.25, .012), (DX + 1.25, .06)], -.7, .6, "TraRod", ALL, "wood", axis="z")
m.prism([(-DX - 1.15, .012), (-DX - .12, .10), (-DX - .12, .14), (-DX - 1.15, .050)], -.8, .3, "TraRod", ALL, "wood", axis="z")
for i in range(12):
    x, z, a = -.7 + (i * .61) % 1.5, -1.5 + (i * .83) % 2.6, i * 1.9
    r = .28 + .08 * (i % 3)
    y = F + .03 if abs(x) < DX and abs(z) < DZ else .03
    m.beam((x - cos(a) * r, y + .02 * (i % 2), z - sin(a) * r), (x + cos(a) * r, y + .05 + .03 * (i % 3), z + sin(a) * r), .10, .020, ("Tra", "TraRod", "Vit")[i % 3], ALL, None)
m.build()
spara()
