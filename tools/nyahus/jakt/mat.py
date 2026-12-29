"""Jakttornens egna material, samma form som nat/mat.py. Alla namn börjar på j: tabellerna delar namnrymd."""
SD = "Assets/_SharedData/"
PU, PL = SD + "Plaster/ST_Plaster_Clean_White_01", SD + "Metal/ST_MetalPaint_Mate_1m"
MAT = {
    "jplat": (PL, (.150, .152, .146), 1, 1.0, .35, "metal"), "jrost": (PL, (.150, .072, .036), 1, 1.5, 0, "metal"), "jpapp": (PU, (.052, .055, .048), 1, 1.2, 0, "asphalt"), "jgron": (PL, (.062, .086, .050), 1, 1.35, 0, "wood"), "jvit": (PL, (.36, .34, .285), 1, 1.35, 0, "wood"),
    "jmatta": (PU, (.085, .098, .060), 1, 1.4, 0, "fabric"), "jdyna": (PU, (.105, .115, .070), 1, 1.3, 0, "fabric"), "jpan": ("Fsk_Panel", (.32, .40, .40), 1, 1, 0, "wood"), "jpanf": ("Fsk_Panelfar", (.32, .40, .40), 1, 1, 0, "wood"),
    "jknut": ("Fsk_Bjork", (.40, .44, .50), 1, 1.1, 0, "wood"),
    "jtra": ("Fsk_Bjork", (.34, .36, .40), 1, 1, 0, "wood"),
    "jgraf": ("Jakt_Grafik", None, 1, 1, 0, "metal"),
}
