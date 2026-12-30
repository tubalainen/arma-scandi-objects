"""Stadskärnehusens egna material, samma form som brand/mat.py. Brandstationens och förskolans material används också."""
SD = "Assets/_SharedData/"
PU, PL = SD + "Plaster/ST_Plaster_Clean_White_01", SD + "Metal/ST_MetalPaint_Mate_1m"
MAT = {
    "pgul": (PU, (.60, .43, .185), 1, 1, 0, "plaster"), "pgron": (PU, (.41, .47, .355), 1, 1, 0, "plaster"), "pljus": (PU, (.52, .49, .405), 1, 1, 0, "plaster"), "psock": (PU, (.255, .25, .235), 1, 1, 0, "plaster"),
    "ptapet": (PU, (.385, .365, .30), 1, 1, 0, "plaster"), "tak": (None, (.27, .082, .043), 1, 1.5, 0, "brick"), "skorsten": (PU, (.42, .40, .35), 1, 1, 0, "plaster"),
    "port_gron": (PL, (.040, .085, .058), 1, 1.3, 0, "wood"), "port_brun": (PL, (.135, .062, .030), 1, 1.3, 0, "wood"),
    "sgraf": ("Stad_Grafik", None, 1, 1, 0, "metal"), "guld": (PL, (.19, .13, .058), 1, .8, .7, "metal"),
    "tapet_a": ("Stad_TapetA", None, 1, 1, 0, "plaster"), "tapet_b": ("Stad_TapetB", None, 1, 1, 0, "plaster"), "tapet_c": ("Stad_TapetC", None, 1, 1, 0, "plaster"), "golv_furu": ("Stad_GolvFuru", None, 1, 1, 0, "wood"), "golv_schack": ("Stad_GolvSchack", None, 1, 1, 0, "wood"),
    "jgron": ("Bst_Larm", (.075, .098, .062), 1, 1, 0, "fabric"), "jbla": ("Bst_Larm", (.055, .078, .125), 1, 1, 0, "fabric"), "jrod": ("Bst_Larm", (.20, .042, .032), 1, 1, 0, "fabric"), "jgul": ("Bst_Larm", (.34, .22, .055), 1, 1, 0, "fabric"), "jgra": ("Bst_Larm", (.095, .095, .092), 1, 1, 0, "fabric"), "jbrun": ("Bst_Larm", (.135, .082, .048), 1, 1, 0, "fabric"), "jsvart": ("Bst_Larm", (.034, .035, .038), 1, 1, 0, "fabric"), "jrosa": ("Bst_Larm", (.27, .135, .125), 1, 1, 0, "fabric"),
    "tapet_e": ("Stad_TapetE", None, 1, 1, 0, "plaster"), "tapet_d": ("Stad_TapetD", None, 1, 1, 0, "plaster"), "hgraf": ("Stad_Hem", None, 1, 1, 0, "fabric"), "fasadsmuts": ("Stad_Smuts", None, 1, 1, 0, "plaster"), "fonstervit": (PL, (.43, .405, .33), 1, 1.3, 0, "wood"),
    "frost": ("Stad_Frost", None, 1, 1, 0, "glass"), "spegel": ("Stad_Spegel", None, 1, 1, 0, "glass"),
}
