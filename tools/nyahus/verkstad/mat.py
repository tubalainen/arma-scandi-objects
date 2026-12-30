"""Verkstädernas egna material, samma form som nat/mat.py. Alla namn börjar på v: tabellerna delar namnrymd."""
SD = "Assets/_SharedData/"
PU, PL = SD + "Plaster/ST_Plaster_Clean_White_01", SD + "Metal/ST_MetalPaint_Mate_1m"
MAT = {
    "vputs": (PU, (.475, .44, .345), 1, 1, 0, "plaster"), "vband": (PU, (.075, .125, .175), 1, .95, 0, "plaster"), "vsock": (PU, (.225, .22, .205), 1, 1, 0, "concrete"), "vslat": (PU, (.52, .50, .425), 1, 1, 0, "plaster"),
    "vinne": (PU, (.46, .45, .385), 1, 1, 0, "plaster"), "vbrost": (PU, (.165, .225, .215), 1, .75, 0, "plaster"), "vbrost2": (PU, (.205, .235, .165), 1, .75, 0, "plaster"), "vgolv": (PU, (.215, .213, .20), 1, .85, 0, "concrete"),
    "vtak": (PL, (.050, .051, .053), 1, 2.4, 0, "metal"), "vbla": (PL, (.055, .105, .165), 1, 1.35, 0, "metal"), "vgron": (PL, (.050, .098, .066), 1, 1.35, 0, "wood"), "vvit": (PL, (.50, .475, .40), 1, 1.35, 0, "wood"), "vrodm": (PL, (.23, .036, .026), 1, 1.2, 0, "metal"), "vgul": (PL, (.44, .27, .045), 1, 1.2, 0, "metal"), "vmotor": (PL, (.12, .13, .13), 1, 1.0, .4, "metal"),
    "vgolvm": (PL, (.075, .077, .078), 1, 1.2, 0, "plaster"), "vpan": ("Fsk_Panel", (.34, .42, .42), 1, 1, 0, "wood"), "vpanf": ("Fsk_Panelfar", (.34, .42, .42), 1, 1, 0, "wood"),
    "vgraf": ("Verk_Grafik", None, 1, 1, 0, "metal"),
}
