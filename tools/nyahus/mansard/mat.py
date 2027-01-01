"""Mansardhusets egna material, samma form som nat/mat.py. Alla namn börjar på mh: tabellerna delar namnrymd. Panelen är en gråtonad kopia av förskolans, så att samma bild kan målas vit och gul; det röda huset tar verkstadens falurödfärg."""
SD = "Assets/_SharedData/"
PU, PL, TT = SD + "Plaster/ST_Plaster_Clean_White_01", SD + "Metal/ST_MetalPaint_Mate_1m", SD + "Roof/ST_roofing_tiles_ceramic_02"
MAT = {
    "mhpan": ("Man_Panel", (.60, .575, .49), 1, 1, 0, "wood"), "mhpang": ("Man_Panel", (.515, .380, .185), 1, 1, 0, "wood"),
    "mhfod": (PU, (.55, .53, .455), 1, .8, 0, "wood"), "mhfodg": (PU, (.235, .27, .275), 1, .8, 0, "wood"), "mhsock": (PU, (.235, .23, .215), 1, 1, 0, "concrete"),
    "mhtak": (TT, (.92, .74, .66), 1, 1, 0, "roof"), "mhplat": (PL, (.060, .061, .062), 1, 1.6, 0, "metal"), "mhtra": (PU, (.285, .255, .205), 1, 1, 0, "wood"),
    "mhdorr": (PL, (.045, .090, .062), 1, 1.35, 0, "wood"), "mhdorrb": (PL, (.155, .072, .036), 1, 1.35, 0, "wood"), "mhdorrg": (PL, (.085, .135, .165), 1, 1.35, 0, "wood"),
    "mhgul": (PU, (.52, .445, .285), 1, 1, 0, "plaster"), "mhgron": (PU, (.37, .42, .36), 1, 1, 0, "plaster"),
    "mhtakv": (PU, (.52, .505, .44), 1, 1, 0, "plaster"), "mhlist": (PL, (.50, .48, .41), 1, 1.35, 0, "wood"), "mhsteg": (PL, (.17, .105, .060), 1, 1.0, 0, "wood"),
}
