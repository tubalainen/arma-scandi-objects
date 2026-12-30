"""Brandstationens material. namn: (textur, linjär färg eller None, upprepning, strävhet x, metall x, spelets yta). Texturer som börjar på Fsk_ är förskolans filer (samma material används i spelet)."""
SD = "Assets/_SharedData/"
FSK = ("farg", "bjork", "malat_falu", "malat_ljus", "malat_gra", "golv_gra", "golv_bla", "golv_gul", "kakel", "brost_gron", "brost_bla", "slit", "gummi", "betong", "tyg", "vaxt", "kruka", "lek")
MAT = {
    **{"p" + n: ("Bst_P" + n, None, 1, 1, 0, "plaster") for n in ("tegel", "puts", "plat", "golv", "dekal", "inne", "mobel", "ute", "stig")},                       # gemensamt slitage, ../tex_patina.py
    "ptegell": ("Bst_Ptegel", None, 1, 1, 0, "plaster"), "pputsl": ("Bst_Pputs", None, 1, 1, 0, "plaster"), "pgolvl": ("Bst_Pgolv", None, 1, 1, 0, "plaster"), "pinnel": ("Bst_Pinne", None, 1, 1, 0, "plaster"), "pmur": ("Bst_Pute", None, 1, 1, 0, "plaster"),                                  # samma bilder, svagare: se STYRKA
    "bgjut": ("Bst_Gjut", (.60, .58, .55), 1, 1, 0, "metal"), "brost": ("Bst_Gjut", (.52, .27, .17), 1, 1.15, 0, "metal"), "bmotgron": ("Bst_Gjut", (.19, .34, .24), 1, .8, 0, "metal"), "bmotbla": ("Bst_Gjut", (.18, .29, .42), 1, .8, 0, "metal"), "balu": ("Bst_Galv", (.60, .58, .54), 1, .85, .3, "metal"), "bolja": (SD + "Metal/ST_MetalPaint_Mate_1m", (.012, .010, .008), 1, .35, 0, "metal"),
    "bgalv": ("Bst_Galv", None, 1, 1, .3, "metal"), "bvit": ("Bst_Vit", None, 1, 1, 0, "wood"), "btrapp": ("Bst_Betong", None, 1, 1, 0, "concrete"),
    "grafik": ("Bst_Grafik", None, 1, 1, 0, "metal"), "larm": ("Bst_Larm", (.030, .034, .046), 1, 1, 0, "fabric"), "larm_gul": ("Bst_Larm", (.36, .24, .075), 1, 1, 0, "fabric"),
    "tegel": (SD + "Brick/ST_Bricks_Clean_01", (.47, .40, .235), 1, 1, 0, "brick"), "puts": (SD + "Plaster/ST_Plaster_Clean_White_01", (.56, .545, .475), 1, 1, 0, "plaster"),
    "tputs": (SD + "Plaster/ST_Plaster_Clean_White_01", (.30, .283, .232), 1, 1, 0, "plaster"), "tband": (SD + "Plaster/ST_Plaster_Clean_White_01", (.115, .150, .128), 1, .8, 0, "plaster"),       # tillbyggnadens insida
    "platrod": (SD + "Metal/ST_MetalPaint_Mate_1m", (.205, .030, .022), 1, 2.7, 0, "metal"), "platsvart": (SD + "Metal/ST_MetalPaint_Mate_1m", (.035, .037, .04), 1, 2.4, 0, "metal"),
    "stal": (SD + "Metal/ST_Metal_Galv_01", (.40, .41, .42), 1, 1.2, .5, "metal"), "rostfri": (SD + "Metal/ST_MetalPaint_Mate_1m", (.40, .405, .40), 1, .85, .75, "metal"), "element": (SD + "Metal/ST_MetalPaint_Mate_1m", (.47, .445, .375), 1, 1.4, 0, "metal"), "lyse": (None, (.80, .77, .68), 1, .6, 0, "glass"),
    "fonster": (SD + "Metal/ST_MetalPaint_Mate_1m", (.43, .405, .33), 1, 1.3, 0, "wood"),                              # spelets vita fönsterbågar, brutet vitt
    "glas": (None, (.6, .7, .7), 1, .05, 0, "glass"),
}
STYRKA = {"pmur": .85, "ptegell": .62, "pputsl": .52, "pgolvl": .58, "pinnel": .42, "pinne": .58, "pmobel": .48}                                                          # andel av genomskinlighetskartan; i spelet samma siffra i materialet
