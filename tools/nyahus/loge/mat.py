"""Logens egna material, samma form som nat/mat.py. Alla namn börjar på l: tabellerna delar namnrymd. Panelen är förskolans faluröda (Verk_vpan)."""
SD = "Assets/_SharedData/"
PU, PL = SD + "Plaster/ST_Plaster_Clean_White_01", SD + "Metal/ST_MetalPaint_Mate_1m"
MAT = {
    "lputs": (PU, (.47, .44, .36), 1, 1, 0, "plaster"), "lsock": (PU, (.205, .20, .185), 1, 1, 0, "concrete"), "linne": (PU, (.42, .405, .34), 1, 1, 0, "plaster"), "lgolv": (PU, (.19, .183, .17), 1, .9, 0, "concrete"),
    "lrod": (PL, (.135, .027, .019), 1, 2.0, 0, "wood"), "lvit": (PL, (.47, .445, .375), 1, 1.5, 0, "wood"), "lstolpe": (PL, (.085, .083, .078), 1, 1.6, 0, "metal"),
    "lbrada": (SD + "Wood/ST_WoodPlanks_02", (.30, .27, .225), 1, 1.2, 0, "wood"), "lbrun": (SD + "Wood/ST_WoodPlanks_02", (.085, .075, .065), 1, 1.3, 0, "wood"),
    "lplat": (SD + "Metal/ST_metal_plates_01", (.23, .235, .235), .5, 1.1, .35, "metal"),
}
