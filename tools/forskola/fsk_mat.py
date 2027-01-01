"""Förskolans material. namn: (textur, linjär färg eller None, upprepning, strävhet x, metall x, spelets yta)"""
SD = "Assets/_SharedData/"
MAT = {
    "farg": ("Farg", None, 1, 1, 0, "plastic"), "tyg": ("Tyg", None, 1, 1, 0, "fabric"), "grafik": ("Grafik", None, 1, 1, 0, "wood"), "bilmatta": ("Bilmatta", None, 1, 1, 0, "fabric"),
    "plysch_nalle": ("Plysch", (.36, .20, .095), 1, 1, 0, "fabric"), "plysch_creme": ("Plysch", (.58, .52, .41), 1, 1, 0, "fabric"), "plysch_brun": ("Plysch", (.17, .095, .055), 1, 1, 0, "fabric"), "plysch_ljusgra": ("Plysch", (.38, .38, .37), 1, 1, 0, "fabric"),
    "stick_gul": ("Stick", (.62, .36, .075), 1, 1, 0, "fabric"), "stick_rod": ("Stick", (.42, .060, .045), 1, 1, 0, "fabric"), "stick_bla": ("Stick", (.085, .17, .33), 1, 1, 0, "fabric"), "stick_gra": ("Stick", (.34, .34, .33), 1, 1, 0, "fabric"),
    "hembok": ("Hembok", None, 1, 1, 0, "wood"), "barnplagg": ("Barnplagg", None, 1, 1, 0, "fabric"), "utkladplagg": ("Utkladplagg", None, 1, 1, 0, "fabric"),
    "gras": ("Gras", None, 1, 1, 0, "fabric"), "vaxt": ("Vaxt", None, 1, 1, 0, "fabric"), "kruka": ("Kruka", None, 1, 1, 0, "ceramic"),
    "lek": ("Lek", None, 1, 1, 0, "wood"),
    "bjork": ("Bjork", None, 1, 1, 0, "wood"),
    "malat_falu": ("Malat", (.165, .042, .030), 1, 1, 0, "wood"), "malat_ljus": ("Malat", (.40, .375, .315), 1, 1, 0, "wood"), "malat_gul": ("Malat", (.43, .29, .10), 1, 1, 0, "wood"),
    "malat_gron": ("Malat", (.12, .21, .12), 1, 1, 0, "wood"), "malat_bla": ("Malat", (.08, .17, .29), 1, 1, 0, "wood"), "malat_gra": ("Malat", (.20, .205, .20), 1, 1, 0, "wood"),
    "panel": ("Panel", (.34, .42, .42), 1, 1, 0, "wood"), "panelfar": ("Panelfar", (.34, .42, .42), 1, 1, 0, "wood"), "kakel": ("Kakel", (.60, .60, .58), 1, 1, 0, "tiles"), "slit": ("Slit", None, 1, 1, 0, "wood"), "slit2": ("Slit2", None, 1, 1, 0, "wood"),
    "golv_gra": ("Golv", (0.305, 0.325, 0.254), 1, 1, 0, "wood"), "golv_bla": ("Golv", (.155, .205, .25), 1, 1, 0, "wood"), "golv_gul": ("Golv", (.36, .28, .165), 1, 1, 0, "wood"),
    "brost_gron": ("Brost", (0.412, 0.490, 0.369), 1, 1, 0, "wood"), "brost_gul": ("Brost", (0.680, 0.540, 0.270), 1, 1, 0, "wood"), "brost_bla": ("Brost", (0.398, 0.511, 0.596), 1, 1, 0, "wood"), "brost_rosa": ("Brost", (0.653, 0.447, 0.362), 1, 1, 0, "wood"),
    "tra": (SD + "", (.45, .47, .52), 1, 1, 0, "wood"),
    "stal": (SD + "Metal/ST_Metal_Galv_01", (.40, .41, .42), 4, 1.2, .5, "metal"), "spegel": (None, (.15, .17, .178), 1, .22, 0, "glass"),
    "gummi": (SD + "Rubber/ST_Rubber_Aged01_1m", (.055, .055, .058), 2, 1.15, 0, "rubber"), "betong": ("betong", (.38, .375, .355), 1, 1, 0, "concrete"), "plat": ("plat", (.13, .135, .14), 1, 1, 0, "metal"), "sand": ("sand", None, 1, 1, 0, "sand"),
}
