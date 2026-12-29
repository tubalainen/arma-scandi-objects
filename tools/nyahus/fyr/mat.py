"""Fyrarnas egna material, samma form som nat/mat.py. Alla namn börjar på f: tabellerna delar namnrymd."""
SD = "Assets/_SharedData/"
PU, PL = SD + "Plaster/ST_Plaster_Clean_White_01", SD + "Metal/ST_MetalPaint_Mate_1m"
MAT = {
    "fvit": (PU, (.56, .535, .465), 1, 1, 0, "plaster"), "fsvart": (PU, (.052, .052, .054), 1, .95, 0, "plaster"), "frod": (PU, (.36, .062, .042), 1, 1, 0, "plaster"), "fsten": (PU, (.215, .21, .195), 1, 1, 0, "concrete"),
    "finne": (PU, (.49, .475, .41), 1, 1, 0, "plaster"), "fbrost": (PU, (.155, .205, .235), 1, .8, 0, "plaster"),
    "fsvartm": (PL, (.040, .042, .044), 1, 1.3, 0, "metal"), "frodm": (PL, (.27, .045, .030), 1, 1.3, 0, "metal"), "fvitm": (PL, (.50, .485, .43), 1, 1.3, 0, "metal"), "fgronm": (PL, (.040, .085, .060), 1, 1.3, 0, "metal"), "fgram": (PL, (.17, .185, .185), 1, 1.4, 0, "metal"),
    "frock": (PL, (.235, .150, .040), 1, 1.6, 0, "fabric"),
    "fgraf": ("Fyr_Grafik", None, 1, 1, 0, "metal"),
}
