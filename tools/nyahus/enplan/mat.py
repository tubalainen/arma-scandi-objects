"""Enplansvillans egna material. Alla namn börjar på en: tabellerna delar namnrymd. Resten lånas av de andra husen (mh = huset med brutet tak)."""
SD = "Assets/_SharedData/"
PU, PL, TT = SD + "Plaster/ST_Plaster_Clean_White_01", SD + "Metal/ST_MetalPaint_Mate_1m", SD + "Roof/ST_roofing_tiles_ceramic_02"
MAT = {
    "entegr": ("Enp_TegelRod", None, 1, 1, 0, "concrete"), "entegg": ("Enp_TegelGul", None, 1, 1, 0, "concrete"), "entegv": ("Enp_TegelVit", None, 1, 1, 0, "concrete"),
    "enmur": ("Enp_TegelRod", None, 1, 1, 0, "concrete"), "enspis": ("Enp_TegelRod", None, 1, 1, 0, "concrete"), "enhall": (PU, (.20, .195, .185), 1, .9, 0, "concrete"), "enbrad": ("Enp_Brada", (.205, .245, .185), 1, 1, 0, "wood"), "enbradg": ("Enp_Brada", (.52, .375, .170), 1, 1, 0, "wood"),
    "enpan": ("Man_Panel", (.120, .066, .036), 1, 1, 0, "wood"), "enpans": ("Man_Panel", (.060, .062, .064), 1, 1, 0, "wood"), "enfodb": (PU, (.085, .050, .030), 1, .8, 0, "wood"),
    "entak": (TT, (.40, .36, .34), 1, 1, 0, "roof"), "entakr": (TT, (.80, .56, .47), 1, 1, 0, "roof"), "endorrt": (PL, (.125, .060, .027), 1, 1.35, 0, "wood"), "endorrb": (PL, (.040, .075, .120), 1, 1.35, 0, "wood"), "endorrv": (PL, (.42, .40, .34), 1, 1.35, 0, "wood"),
    "enaltan": (PU, (.300, .265, .215), 1, 1, 0, "wood"), "enkok": (PU, (.50, .47, .37), 1, 1, 0, "plaster"), "envit": (PU, (.55, .53, .47), 1, 1, 0, "plaster"),
}
