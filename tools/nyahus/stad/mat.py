"""Stadskärnehusens egna material, samma form som brand/mat.py. Brandstationens och förskolans material används också."""
SD = "Assets/_SharedData/"
PU, PL = SD + "Plaster/ST_Plaster_Clean_White_01", SD + "Metal/ST_MetalPaint_Mate_1m"
MAT = {
    "pgul": (PU, (.60, .43, .185), 1, 1, 0, "plaster"), "pgron": (PU, (.41, .47, .355), 1, 1, 0, "plaster"), "pljus": (PU, (.60, .575, .49), 1, 1, 0, "plaster"), "psock": (PU, (.255, .25, .235), 1, 1, 0, "plaster"),
    "ptapet": (PU, (.52, .50, .42), 1, 1, 0, "plaster"), "tak": (None, (.27, .082, .043), 1, 1.5, 0, "brick"), "skorsten": (PU, (.42, .40, .35), 1, 1, 0, "plaster"),
    "port_gron": (PL, (.040, .085, .058), 1, 1.3, 0, "wood"), "port_brun": (PL, (.135, .062, .030), 1, 1.3, 0, "wood"),
    "sgraf": ("Stad_Grafik", None, 1, 1, 0, "metal"), "guld": (PL, (.19, .13, .058), 1, .8, .7, "metal"),
    "tapet_a": ("Stad_TapetA", None, 1, 1, 0, "plaster"), "tapet_b": ("Stad_TapetB", None, 1, 1, 0, "plaster"), "tapet_c": ("Stad_TapetC", None, 1, 1, 0, "plaster"), "golv_furu": ("Stad_GolvFuru", None, 1, 1, 0, "wood"), "golv_schack": ("Stad_GolvSchack", None, 1, 1, 0, "wood"),
    "spegel": (None, (.62, .66, .67), 1, .06, 1, "glass"),
}
