r"""Fler svenska märken till skyltserien: varning, huvudled, anvisning och upplysning. Egna ritningar med de officiella märkena som förlaga.
    python tools\skyltar\fler.py <utmapp>        SO_Vagskylt_V/U_BCR.tif och _NMO.tif, ren_V/U.png och ark_V/U.png
Enheten är 500 = märkets bredd, y nedåt. Trianglarna har y 57..500 som i rita.py."""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as avst
from shapely import affinity as af
from shapely.geometry import LineString, Polygon, box
from shapely.ops import polygonize
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import serie as D  # noqa: E402
from rita import BARN, BLA, CYKEL, GUL, ROD, SS, SVART, VIT, VUXEN, brus, bruk, cirk, figur, kil, linje, mjuk, ring, stal, tri, uni  # noqa: E402,F401
GRON = (20, 112, 78)


def P(*p):
    """Yta av punkter. Korsar konturen sig själv fylls alla öglor."""
    g = Polygon(p)
    return g if g.is_valid else uni(list(polygonize(uni([LineString([*p, p[0]])]))))


spegel = lambda g, x=250: af.scale(g, -1, 1, origin=(x, 0))
slat = lambda g, r=3: g.buffer(-r).buffer(2 * r).buffer(-r)                     # mjuka hörn på figurer



def runda(g, n=2):
    """Chaikin: kantiga handritade konturer blir mjuka."""
    def q(R):
        R = list(R.coords)[:-1]
        for _ in range(n):
            R = [p for a, b in zip(R, R[1:] + R[:1]) for p in ((.8 * a[0] + .2 * b[0], .8 * a[1] + .2 * b[1]), (.2 * a[0] + .8 * b[0], .2 * a[1] + .8 * b[1]))]
        return R
    return uni([Polygon(q(p.exterior), [q(i) for i in p.interiors]).buffer(0) for p in getattr(g, "geoms", [g])])


# ------------------------------------------------------------------ varning
KURVA = linje([(321, 433), (321, 373)] + [(236 + 85 * math.cos(math.radians(a)), 373 - 85 * math.sin(math.radians(a))) for a in range(5, 76, 5)] + [(218, 280)], 49)
KURVA = uni([KURVA, P((225, 256), (212, 303), (205, 302), (189, 271), (219, 254))])
KURVOR = P((196, 372), (196, 246), (220, 222), (245, 246), (245, 326), (300, 295), *[(313 + 27 * math.cos(math.radians(a)), 318 + 27 * math.sin(math.radians(a))) for a in range(-118, 1, 10)], (340, 441), (290, 441), (290, 358), (236, 389),
           *[(221 + 25 * math.cos(math.radians(a)), 368 + 25 * math.sin(math.radians(a))) for a in range(60, 181, 10)])
SMAL = P((197, 247), (238, 247), (238, 321), (198, 371), (198, 439), (160, 439), (160, 358), (197, 309))
SMAL = uni([SMAL, spegel(SMAL)])
OJAMN = P((96, 439), (96, 399), *mjuk([(118, 399), (138, 390), (156, 360), (180, 346), (202, 357), (226, 390), (250, 402), (274, 390), (298, 357), (320, 346), (344, 360), (362, 390), (382, 399)]), (404, 399), (404, 439))
GUPP = uni([box(120, 383, 380, 424), cirk(250, 447, 99).intersection(box(0, 300, 500, 400))])
BIL = P((232, 252), (248, 250), (275, 256), (294, 265), (300, 275), (306, 302), (311, 311), (310, 325), (301, 342), (297, 356), (289, 365), (280, 362), (276, 354), (278, 344), (212, 326), (209, 337), (200, 342), (191, 336), (190, 325), (194, 315), (193, 300), (197, 285), (211, 275))
BIL = runda(BIL).difference(P((222, 277), (237, 261), (262, 263), (288, 275), (294, 299)))
SPAR = [P((198, 367), (132, 379), (125, 387), (131, 396), (193, 417), (193, 423), (130, 444), (197, 444), (232, 425), (235, 416), (229, 410), (166, 391), (163, 384), (198, 371)),
        P((281, 370), (208, 383), (205, 389), (210, 392), (349, 415), (358, 421), (354, 428), (310, 444), (383, 444), (396, 424), (397, 411), (387, 403), (246, 385), (281, 374))]
SLIRIG = uni([BIL] + [runda(s) for s in SPAR])
FLICKA = runda(uni([box(199, 211, 240, 251).buffer(-16).buffer(16), box(208, 245, 229, 262), slat(P((212, 257), (190, 267), (168, 308), (145, 325), (136, 332), (138, 338), (148, 340), (153, 334), (176, 325), (188, 311), (178, 335), (163, 351), (182, 364), (177, 385), (176, 405), (170, 418), (155, 428), (139, 432), (139, 438),
              (176, 445), (180, 440), (180, 425), (195, 402), (199, 375), (210, 371), (222, 372), (226, 390), (237, 415), (238, 425), (222, 436), (220, 443), (258, 443), (257, 433), (251, 418), (252, 390), (245, 370), (268, 357), (255, 335), (244, 295), (264, 306), (267, 335), (266, 343), (272, 351), (280, 347), (281, 325), (278, 297), (250, 272), (227, 259)), 1.5)]))
POJKE = runda(uni([cirk(311, 269, 19, 19), box(302, 280, 322, 300), slat(P((306, 293), (296, 303), (284, 340), (272, 341), (274, 350), (283, 352), (295, 353), (301, 340), (301, 370), (290, 400), (286, 420), (268, 430), (268, 434), (298, 440), (305, 425), (312, 400), (323, 377), (334, 400), (352, 420), (352, 430), (342, 438), (341, 443), (355, 443), (374, 425),
             (360, 405), (349, 385), (346, 350), (340, 332), (350, 342), (358, 365), (363, 373), (372, 375), (377, 370), (371, 364), (367, 335), (352, 318), (340, 303), (320, 292)), 1.5)]))
CYKLIST = uni([ring(170, 396, 47.5, 34), ring(327, 396, 47.5, 34), cirk(170, 396, 7), cirk(327, 396, 7), cirk(252, 202, 17, 20), box(246, 212, 266, 236),
               runda(P((247, 232), (241, 240), (240, 275), (222, 296), (211, 300), (207, 308), (211, 317), (222, 314), (232, 306), (257, 286), (266, 309), (246, 316), (234, 327), (230, 338), (245, 362), (245, 410), (233, 419), (233, 426), (266, 425), (268, 395), (267, 354), (300, 331), (312, 318), (315, 305), (307, 280), (293, 250), (280, 230), (266, 218))),
               linje([(217, 314), (199, 352), (189, 378), (170, 396)], 7), linje([(212, 334), (238, 334)], 7), linje([(203, 350), (250, 390)], 6.5), linje([(245, 397), (327, 397)], 7), linje([(297, 334), (327, 396)], 7), linje([(293, 340), (262, 392)], 6.5)])
ALG = uni([runda(P((188, 309), (172, 314), (163, 320), (160, 327), (163, 332), (174, 333), (187, 332), (194, 341), (205, 347), (220, 350), (227, 356), (229, 368), (232, 377), (227, 392), (206, 420), (196, 432), (186, 435), (187, 438), (203, 438), (211, 433), (244, 392), (249, 379), (256, 374), (262, 380), (266, 400), (274, 411), (283, 420), (268, 427), (268, 433), (281, 435), (292, 428), (302, 435),
              (312, 439), (313, 434), (301, 420), (320, 406), (323, 392), (328, 378), (338, 384), (348, 385), (356, 383), (360, 402), (372, 424), (379, 437), (392, 438), (393, 433), (384, 412), (377, 388), (374, 364), (367, 357), (350, 361), (349, 350), (352, 339), (345, 328), (325, 320), (300, 320), (285, 315), (270, 308), (250, 307), (232, 311))).difference(P((276, 377), (295, 378), (308, 375), (307, 392), (292, 414), (279, 398))),
           P((188, 311), (172, 300), (162, 286), (179, 297), (177, 286), (190, 295), (186, 282), (197, 292), (205, 281), (205, 296), (215, 297), (214, 285), (224, 297), (231, 295), (238, 283), (238, 297), (248, 283), (247, 295), (240, 304), (230, 313))])
GUBBE = uni([runda(figur([(199, 212), (203, 195), (214, 185), (229, 187), (239, 200), (238, 222), (228, 236), (214, 244), (205, 232), (205, 218)], 1.5)),
             runda(P((219, 240), (219, 262), (230, 287), (230, 312), (222, 330), (238, 400), (249, 404), (247, 412), (240, 418), (240, 424), (262, 421), (269, 411), (260, 385), (252, 353), (280, 327), (288, 365), (298, 403), (299, 414), (290, 420), (292, 426), (315, 424), (326, 413), (327, 405), (318, 401), (318, 292), (325, 288), (325, 281), (316, 274), (314, 256), (306, 243), (288, 233), (268, 230), (245, 236), (232, 230)))
            .difference(uni([P((254, 282), (258, 287), (252, 302), (241, 316), (246, 298)), P((284, 253), (297, 254), (306, 278), (303, 280), (294, 270))]))])
ARBETE = uni([GUBBE, linje([(230, 332), (190, 352), (152, 372)], 7), linje([(232, 318), (205, 340)], 12, 1), runda(P((97, 433), (112, 401), (125, 381), (135, 362), (145, 358), (158, 366), (170, 380), (182, 405), (196, 420), (240, 422), (320, 424), (326, 412), (338, 404), (348, 399), (355, 402), (362, 415), (375, 427), (404, 427), (404, 434), (97, 434)))])
ARBETE = af.translate(af.scale(ARBETE, .93, .93, origin=(250, 434)), 3, 0)
MOTE = [P((171, 274), (202, 274), (202, 386), (244, 386), (187, 443), (130, 386), (171, 386)), P((300, 262), (356, 318), (316, 318), (316, 430), (285, 430), (285, 318), (244, 318))]
KORS = uni([linje([(180, 281), (320, 421)], 57), linje([(320, 281), (180, 421)], 57)])
KORSHUV = P((250, 203), (287, 240), (287, 305), (337, 305), (337, 336), (287, 336), (287, 440), (213, 440), (213, 336), (163, 336), (163, 305), (213, 305), (213, 240))


def rondell():
    c, q = (250, 342), lambda r, a: (250 + r * math.cos(math.radians(a)), 342 - r * math.sin(math.radians(a)))
    pil = uni([ring(*c, 97, 60).intersection(Polygon([c] + [q(200, a) for a in range(106, 181, 5)])), P(q(122, 180), q(35, 180), q(83, 207))])
    return uni([af.rotate(pil, 120 * i, origin=c) for i in range(3)])


SYMBOL = {"Kurva_Vanster": KURVA, "Kurva_Hoger": spegel(KURVA), "Kurvor": KURVOR, "Avsmalnande_Vag": SMAL, "Ojamn_Vag": OJAMN, "Farthinder": GUPP, "Slirig_Vag": SLIRIG, "Barn": uni([FLICKA, POJKE]), "Cyklande": CYKLIST, "Alg": ALG, "Vagarbete": ARBETE,
          "Gaende": af.translate(af.scale(uni([VUXEN, BARN]), .62, .62, origin=(262, 250)), -8, 78), "Motande_Trafik": uni(MOTE), "Vagkorsning": KORS, "Korsning_Huvudled": KORSHUV, "Cirkulation": rondell(), "Annan_Fara": linje([(250, 234), (250, 396)], 56, 1)}

# ------------------------------------------------------------------ anvisning
def motorvag():
    v = [P((216, 51), (236, 51), (231, 230), (186, 230)), box(42, 246, 458, 267), P((104, 267), (138, 267), (146, 308), (97, 308)), P((172, 308), (228, 308), (217, 611), (121, 611))]
    return uni(v + [spegel(g) for g in v])


def bilfront():
    k = P((97, 291), (139, 206), (153, 199), *mjuk([(160, 197), (205, 190), (250, 187), (295, 190), (340, 197)]), (347, 199), (361, 206), (403, 291), *mjuk([(420, 308), (432, 335), (433, 360), (428, 385), (419, 418)]), (419, 456), *[(390 + 29 * math.cos(math.radians(a)), 456 + 29 * math.sin(math.radians(a))) for a in range(0, 181, 15)], (361, 427), (139, 427),
          *[(110 + 29 * math.cos(math.radians(a)), 456 + 29 * math.sin(math.radians(a))) for a in range(0, 181, 15)], (81, 418), *mjuk([(81, 418), (72, 385), (67, 360), (68, 335), (80, 308)]))
    hal = [P((125, 292), (155, 235), *mjuk([(155, 235), (200, 225), (250, 221), (300, 225), (345, 235)]), (375, 292)), cirk(118, 352, 33), cirk(382, 352, 33), P((162, 401), (162, 371), *mjuk([(162, 371), (205, 361), (250, 358), (295, 361), (338, 371)]), (338, 401))]
    return af.translate(k.difference(uni(hal)), 0, -3)


STAD = P((14, 236), (14, 161), (28, 161), (28, 146), (74, 119), (121, 146), (121, 187), (129, 187), (129, 166), (164, 33), (199, 166), (199, 184), (207, 184), (207, 152), (222, 139), (248, 139), (248, 127), (272, 127), (272, 139), (297, 139), (312, 152), (312, 166), (320, 166), (320, 138), (361, 119), (402, 138), (402, 171), (410, 171), (410, 95), (440, 84), (471, 95), (471, 160), (486, 160), (486, 236))
BUSS = uni([P((77, 158), (77, 112), (95, 71), (102, 66), (417, 66), (423, 72), (423, 154), (417, 160), (83, 160)), cirk(126, 168, 28), cirk(342, 168, 28)]).difference(uni([P((92, 115), (106, 84), (124, 84), (124, 115))] + [box(x, 84, x + 50, 115) for x in (131, 188, 245, 303)] + [box(361, 84, 404, 115)]))
TAXI = uni([box(44, 102, 128, 127), box(74, 102, 98, 235), P((181, 102), (205, 102), (266, 235), (236, 235), (226, 210), (172, 210), (163, 235), (145, 235)).difference(uni([P((206, 128), (219, 187), (186, 187))])),
            P((289, 102), (320, 102), (340, 142), (361, 102), (391, 102), (355, 167), (391, 235), (360, 235), (339, 193), (317, 235), (288, 235), (324, 167)), box(417, 102, 443, 235)])
TAXI = TAXI.difference(P((205, 126), (224, 187), (186, 187)))
KAMERA = uni([P((364, 64), (390, 78), (432, 156), (425, 184), (190, 318), (166, 305), (117, 221), (124, 196)).buffer(-8).buffer(8), P((58, 274), (124, 256), (143, 290), (94, 337)), P((281, 285), (306, 271), (306, 441), (281, 441))])
M_ = P((88, 63), (174, 63), (250, 168), (326, 63), (412, 63), (412, 436), (343, 436), (343, 156), (250, 284), (157, 156), (157, 436), (88, 436))
P_ = uni([box(145, 63, 300, 284), cirk(290, 173.5, 110.5)]).difference(uni([box(213, 131, 290, 216), cirk(290, 173.5, 42.5)])).difference(box(213, 131, 290, 216))
P_ = uni([P_, box(145, 63, 213, 436)])

# ------------------------------------------------------------------ upplysning, symbol i vit ruta 95..405
i_ = uni([cirk(250, 167, 46.5), P((178, 224), (297, 224), (297, 345), (302, 354), (311, 358), (322, 358), (322, 368), (178, 368), (178, 358), (190, 357), (200, 350), (203, 342), (203, 250), (199, 241), (190, 236), (178, 235))])
PUMP = uni([box(225, 117, 364, 384).buffer(-24).buffer(24), box(225, 250, 364, 384)]).difference(box(256, 144, 332, 193))
PUMP = uni([PUMP, linje(mjuk([(228, 155), (200, 155), (176, 167), (160, 195), (128, 305), (135, 330), (162, 343), (188, 332), (197, 305), (197, 215)]), 22, 2), P((186, 226), (186, 211), (211, 187), (228, 187), (228, 225), (205, 225))])
KOPP = uni([P((169, 146), (330, 146), *mjuk([(326, 250), (318, 285), (305, 314)]), *mjuk([(194, 314), (181, 285), (173, 250)])), box(325, 176, 373, 230), cirk(323, 228, 50).intersection(box(310, 225, 400, 290)), P((110, 313), (390, 313), (394, 320), *mjuk([(390, 329), (360, 347), (322, 357)]), *mjuk([(178, 357), (140, 347), (110, 329)]), (106, 320))])
KOPP = KOPP.difference(uni([box(328, 196, 353, 228), cirk(325, 228, 28).intersection(P((327, 226), (353, 226), (353, 262), (324, 262)))]))
SKED = uni([af.rotate(cirk(182, 182, 30, 62), -45, origin=(182, 182)), linje([(200, 200), (350, 346)], 46, 1)])
GAFFEL = uni([linje([(150, 350), (305, 200)], 46, 1), af.rotate(uni([box(297, 170, 359, 205).buffer(-4).buffer(4), cirk(328, 200, 31)] + [linje([(x, 190), (x, 118)], 17, 1) for x in (305.5, 328, 350.5)]), 45, origin=(312, 196))])
SANG = uni([linje([(132, 129), (132, 301)], 36, 1), linje([(252, 129), (252, 200)], 36, 1), box(140, 152, 252, 215), P((150, 206), (183, 234), *mjuk([(183, 236), (215, 219), (250, 215), (300, 222), (345, 245), (378, 290), (389, 320)]), (389, 368), (353, 368), (353, 324), (254, 324), (254, 368), (218, 368), (218, 322), (150, 267)), cirk(236, 368, 18), cirk(371, 368, 18)])
SANG = SANG.difference(P(*mjuk([(150, 207), (180, 193), (212, 188), (252, 196), (292, 221)]), *mjuk([(292, 221), (250, 214), (215, 219), (183, 234)]), (150, 207)))
gran = lambda x, y0, b, h: uni([P((x, y0), (x + b * .46, y0 + h * .62), (x + b * .15, y0 + h * .57), (x + b * .55, y0 + h), (x - b * .55, y0 + h), (x - b * .15, y0 + h * .57), (x - b * .46, y0 + h * .62)), box(x - 8, y0 + h - 2, x + 8, y0 + h + 40)])
HEM = uni([gran(163, 166, 94, 146), box(120, 350, 390, 372), P((300, 124), (398, 225), (377, 225), (377, 352), (223, 352), (223, 225), (202, 225)).difference(box(279, 282, 321, 352))])
STUGA = P((250, 138), (392, 262), (350, 262), (350, 362), (150, 362), (150, 262), (108, 262)).difference(box(218, 290, 282, 362))
STUGA = uni([P((250, 138), (392, 262), (362, 262), (362, 362), (138, 362), (138, 262), (108, 262)).difference(box(214, 284, 286, 330))])
TALT = uni([P((196, 115), (238, 115), (250, 137), (262, 115), (304, 115), (271, 173), (390, 380), (348, 380), (250, 210), (152, 380), (110, 380), (229, 173)), P((250, 252), (324, 380), (176, 380))])
RAST = uni([P((284, 119), (322, 185), (302, 185), (348, 231), (328, 231), (374, 277), (192, 277), (238, 231), (218, 231), (264, 185), (246, 185)), box(270, 270, 296, 360), box(114, 301, 202, 323), box(145, 320, 174, 360), box(114, 354, 372, 379)])


def vag(y, t):
    o = lambda x: y + 6.5 - 6.5 * math.cos((x - 203) / 95 * 2 * math.pi)
    X = list(range(110, 391, 5))
    return Polygon([(x, o(x)) for x in X] + [(x, o(x) + t) for x in X[::-1]])


BAD = uni([P(*mjuk([(236, 104), (212, 113), (202, 138), (207, 160), (205, 180), (211, 202), (226, 208), (226, 222), (196, 238), (176, 253), (157, 270)]), *[(x, 257 + 6.5 - 6.5 * math.cos((x - 203) / 95 * 2 * math.pi)) for x in range(160, 346, 5)], *mjuk([(345, 270), (325, 246), (300, 232), (281, 221), (279, 208), (293, 178), (293, 150), (284, 118), (262, 105), (236, 104)])), vag(273, 36), vag(335, 36)])
HJARTA = runda(P((250, 243), (238, 229), (227, 220), (223, 208), (228, 198), (238, 196), (246, 199), (250, 206), (254, 199), (262, 196), (272, 198), (277, 208), (273, 220), (262, 229)))
DASS = uni([P((170, 124), (330, 124), (313, 179), (306, 179), (306, 146), (194, 146), (194, 179), (187, 179)), box(198, 149, 302, 353).difference(HJARTA), box(114, 357, 388, 379)])
OGLA = uni([cirk(168.5, 168.5, 58.5), box(168.5, 168.5, 227, 227)]).difference(uni([cirk(168.5, 168.5, 27.5), box(168.5, 168.5, 196, 196)]))
SLINGA = uni([af.rotate(OGLA, 90 * i, origin=(250, 250)) for i in range(4)] + [box(196, 168.5, 227, 331.5), box(273, 168.5, 304, 331.5), box(168.5, 196, 331.5, 227), box(168.5, 273, 331.5, 304)])
FLYG = P((130, 250), (151, 235), (202, 235), (274, 140), (302, 140), (265, 203), (265, 235), (310, 237), (338, 241), (357, 209), (370, 209), (363, 243), (371, 250))
FLYG = uni([FLYG, af.scale(FLYG, 1, -1, origin=(0, 250))])
FABRIK = uni([P((115, 375), (115, 262), (194, 307), (194, 262), (273, 307), (273, 262), (352, 307), (354, 174), (375, 174), (377, 375)), linje(mjuk([(186, 149), (204, 164), (228, 169), (248, 165), (258, 160)]), 16, 2), linje(mjuk([(276, 147), (296, 137), (314, 134), (334, 138), (358, 157)]), 16, 2)])
KORSET = uni([box(206, 118, 294, 382), box(118, 206, 382, 294)])
SERVICE = {"Sjukhus": (KORSET, ROD), "Industriomrade": (FABRIK, SVART), "Flygplats": (FLYG, SVART), "Information": (i_, SVART), "Bensinstation": (PUMP, SVART), "Servering": (KOPP, SVART), "Restaurang": (uni([SKED, GAFFEL]), SVART), "Hotell": (SANG, SVART), "Vandrarhem": (HEM, SVART),
           "Stuga": (STUGA, SVART), "Campingplats": (TALT, SVART), "Rastplats": (RAST, SVART), "Badplats": (BAD, SVART), "Toalett": (DASS, SVART), "Sevardhet": (SLINGA, SVART)}


def rund(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, 24) if r > .1 else box(x0, y0, x1, y1)


def marke(n):
    form, b, h, *_ = D.FLER[n]
    H = 500 * h / b
    if form == "triangel":
        y, i = tri()
        L, k = [(y, ROD), (i, GUL)], n[8:]
        if k == "Trafiksignal":
            return L + [(ring(250, y_, 41, 29), SVART) for y_ in (221, 306, 391)] + [(cirk(250, 221, 29.5), ROD), (cirk(250, 391, 29.5), GRON)]
        return L + [(SYMBOL[k], SVART)]
    if form == "romb":                                                      # ritad som kvadrat, ställs på hörn i modellen
        L = [(rund(0, 0, 500, 500, 14), SVART), (rund(20, 20, 480, 480, 6), VIT), (box(64, 64, 436, 436), GUL)]
        return L + [(box(10, 200, 490, 300), SVART)] if n.endswith("Upphor") else L
    r = D.HORN * (.6 if b > 1 else 1)
    yt, k = rund(0, 0, 500, H, r), 15 if b < 1 else 7
    falt = rund(k, k, 500 - k, H - k, r * .7)
    if n.startswith("Motor"):
        L = [(yt, VIT), (falt, GRON), (motorvag() if "vag" in n else af.translate(bilfront(), 0, 5), VIT)]
        return L + [(linje([(255 - .714 * 400, 333 + 400), (255 + .714 * 400, 333 - 400)], 81).intersection(falt), ROD)] if "Upphor" in n else L
    if n.startswith("Tatort"):
        L = [(yt, VIT), (falt, SVART), (rund(15, 15, 485, 235, 6), VIT), (STAD, SVART)]
        return L + [(linje([(0, 245), (500, 5)], 13).intersection(box(14, 14, 486, 236)), ROD)] if "Upphor" in n else L
    L = [(yt, VIT), (falt, BLA)]
    if n in SERVICE:
        return L + [(box(95, 95, 405, 405), VIT), SERVICE[n]]
    if n == "Gagata":
        return L + [(rund(60, 60, 440, 440, 4), VIT), (rund(80, 80, 420, 420, 3), BLA), (af.translate(af.scale(uni([VUXEN, BARN]), .78, .78, origin=(262, 250)), -12, 0), VIT)]
    if n == "Atervandsvag":
        return L + [(uni([box(150, 93, 350, 181), box(224, 175, 276, 528)]), VIT), (box(157, 100, 343, 174), ROD)]
    if n == "Enkelriktat":
        return L + [(uni([box(94, 88, 346, 112), P((342, 38), (404, 100), (342, 162))]), VIT)]
    return L + [({"Motesplats": M_, "Parkering": P_, "Busshallplats": BUSS, "Taxi": af.translate(TAXI, 6, -2), "Fartkamera": KAMERA}[n], VIT)]


def rita(lager, w, h, k):
    b = Image.new("RGB", (w * SS, h * SS), lager[0][1])
    q = lambda R: [((x * k + D.MARG) * SS, (y * k + D.MARG) * SS) for x, y in R]
    for g, f in lager:
        for p in getattr(g, "geoms", [g]):
            if p.geom_type != "Polygon":
                continue
            m = Image.new("L", b.size)
            e = ImageDraw.Draw(m)
            e.polygon(q(p.exterior.coords), fill=255)
            for i in p.interiors:
                e.polygon(q(i.coords), fill=0)
            b.paste(f, mask=m)
    return b.resize((w, h), Image.LANCZOS)


def ark(ut, T, fro):
    B, R = np.zeros((D.H, D.W, 3), np.float32) + .4, np.zeros((D.H, D.W), np.float32) + .6
    ren = Image.new("RGB", (D.W, D.H), (110, 110, 110))
    for i, (n, (form, b, h, t, (x, y, w, hh))) in enumerate(D.FLER.items()):
        if t != T:
            continue
        L, k = marke(n), (w - 2 * D.MARG) / 500
        a = rita(L, w, hh, k)
        ren.paste(a, (x, y))
        m = Image.new("L", (w, hh))
        ImageDraw.Draw(m).polygon([(px * k + D.MARG, py * k + D.MARG) for px, py in L[0][0].exterior.coords], fill=255)
        grad, kant = .85 + .3 * ((i * 7) % 5) / 4, avst(np.asarray(m) > 0) / w
        if form == "romb":                                                  # slitaget läggs på märket som det sitter, så att regnstrimmorna rinner rakt ner
            p = w // 2
            snett = lambda q, f: np.asarray(q.rotate(f, Image.BICUBIC))
            c, d = bruk(snett(Image.fromarray(np.pad(np.asarray(a), ((p, p), (p, p), (0, 0)), "edge")), 45), fro + 17 * i, snett(Image.fromarray(np.pad(kant.astype(np.float32), p)), 45), grad)
            ater = lambda q: snett(Image.fromarray(q.astype(np.float32)), -45)[p:-p, p:-p]
            B[y:y + hh, x:x + w], R[y:y + hh, x:x + w] = np.dstack([ater(c[..., j]) for j in range(3)]), ater(d)
            continue
        B[y:y + hh, x:x + w], R[y:y + hh, x:x + w] = bruk(np.asarray(a), fro + 17 * i, kant, grad)
    u8 = lambda q: np.clip(q * 255 + .5, 0, 255).astype(np.uint8)
    Image.fromarray(np.dstack([u8(B), u8(R)]), "RGBA").save(ut / f"SO_Vagskylt_{T}_BCR.tif", compression="tiff_lzw")
    h_ = brus(D.H, D.W, 260, fro, 3) * 5 + brus(D.H, D.W, 6, fro + 1, 2) * .25
    gy, gx = np.gradient(h_)
    nx, ny = np.clip(-gx * .8, -.25, .25), np.clip(gy * .8, -.25, .25)
    Image.fromarray(np.dstack([u8(nx * .5 + .5), u8(ny * .5 + .5), u8(np.zeros_like(nx)), u8(np.ones_like(nx))]), "RGBA").resize((D.W // 2, D.H // 2), Image.LANCZOS).save(ut / f"SO_Vagskylt_{T}_NMO.tif", compression="tiff_lzw")
    ren.resize((2048, 1024), Image.LANCZOS).save(ut / f"ren_{T}.png")
    Image.fromarray(u8(B)).resize((2048, 1024), Image.LANCZOS).save(ut / f"ark_{T}.png")


if __name__ == "__main__":
    U = Path(sys.argv[1])
    for T in sys.argv[2:] or "VU":
        ark(U, T, {"V": 2000, "U": 4000}[T])
