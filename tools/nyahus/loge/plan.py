"""Logens möblering i husets koordinater (Enfusion): namn, x, y, z, yaw; framsidan mot +z vid yaw 0. Porten mot gården ligger i +z. Spelets hö, lastpallar och trappa står kvar."""
BORT = ("BeerBottle", "SackUniversal")
R, P = "Prefabs/Props/Nordic/Redskap/", "Prefabs/Props/"
V = -12.005                                                                                    # västra väggen, inåt
RED = lambda f, d, dy=.03: (f, V + .030, dy, -4.6 - d, 90)                                       # d = pinnparets plats på brädan
INNE = [
    ("Redskapsbrada", V, 0, -4.6, 90), ("Repkrokar", V, 1.75, -1.75, 90), ("Bst_Stege", V, 2.15, -4.6, 90), ("Brador", V, 0, 1.43, 90), ("Verk_Oljefat", 5.36, 0, -7.58, 20),
    ("Bst_Pall", 5.55, 0, 7.50, 4),
    ("Verk_Skylt_Rokning", 6.655, 1.85, -.72, 270), ("Bst_Brandslackare", 6.655, .55, -.72, 270), ("Verk_Skylt_Rokning", -6.35, 1.85, 8.045, 180),
    ("Verk_Verktygstavla", 11.235, 1.12, -4.85, 270), ("Bst_Klocka", 9.25, 2.28, -.242, 180), ("Fyr_Rockar", 10.45, 0, -.235, 180), ("Verk_Kalender", 7.072, 1.72, -5.50, 90),
    ("Fyr_Pinnstol", 8.55, 0, -4.25, 262), ("Nat_Verktygslada", 10.62, 0, -5.05, 275),
]
PYNT = [
    RED(R + "SO_Grep_01.et", -1.15), RED(R + "SO_Hotjuga_01.et", -.70), RED(R + "SO_Skyffel_01.et", -.25, .05), RED(R + "SO_Spade_01.et", .65, .12), RED(R + "SO_Hotjuga_01.et", 1.10),
    (P + "Agriculture/MilkCan_01.et", -11.70, 0, -2.45, 20), (P + "Agriculture/MilkCan_01.et", -11.66, 0, -2.02, 75), (P + "Agriculture/MilkCan_01.et", -11.27, 0, -2.28, 130), (P + "Civilian/Bucket_02.et", -11.55, 0, -1.25, 40),
    (P + "Civilian/Wheelbarrow_01.et", -9.55, 0, 1.35, 215), (P + "Civilian/Broom_01.et", 6.59, .0, -6.55, 90), (P + "Industrial/BarrelMetal_01_blue.et", 6.18, 0, -7.56, 60),
]
GOLV = .055                                                                                    # vår betongplatta ovanpå spelets golv (ute.golv): allt som står på golvet höjs lika mycket
VAGGFAST = ("Redskapsbrada", "Brador")                                                         # mäts från spelets golv men hänger på väggen
INNE = [(n, x, GOLV if y == 0 and n not in VAGGFAST else y, z, w) for n, x, y, z, w in INNE]; PYNT = [(n, x, y + GOLV if y < .2 and "/Redskap/" not in n else y, z, w) for n, x, y, z, w in PYNT]
UTE = []
LJUS = ((-8, 6.4, -3, 260, .8, .8), (-8, 6.4, 4, 220, .8, .8), (1, 6.8, 0, 260, .8, .8), (7.5, 6.4, 5, 220, .8, .8), (9, 2.75, -5, 60, .5, .5), (9, 2.75, -2, 40, .5, .5), (9, 5.6, -5, 120, .6, .6))


def bort(n, p): return n.startswith(BORT)


SOL = (50, 0, 150)
KAM = {"i_vast": ((-4.6, 1.9, 5.4), (-11, 1.2, -4), 15), "i_vast2": ((-5.0, 1.9, -6.4), (-10.5, 1.3, 2.5), 15), "i_ost": ((5.0, 1.9, 7.0), (10.5, 1.2, .5), 15), "i_rum": ((7.3, 1.85, -1.0), (10.6, 1.0, -7.2), 15), "i_rum2": ((10.9, 1.9, -7.8), (7.6, 1.0, -2.0), 15), "i_loft": ((11.0, 4.8, -2.6), (8.0, 3.6, -7.5), 15), "i_mitt": ((5.6, 1.9, -6.6), (-.5, 1.5, 2.0), 15),
       "i_n_red": ((-9.1, 1.6, -4.2), (-12, 1.15, -4.5), 24), "i_n_rep": ((-10.2, 1.6, -1.3), (-12, 1.2, -1.95), 24), "i_n_fat": ((5.2, 1.6, -4.7), (5.8, .8, -7.8), 24), "i_n_slack": ((4.9, 1.6, -1.4), (6.65, 1.3, -.8), 24), "i_n_bord": ((9.6, 1.65, -3.4), (7.3, 1.0, -4.9), 20), "i_n_tavla": ((8.9, 1.65, -4.5), (11.2, 1.3, -4.5), 20), "i_n_rock": ((9.3, 1.6, -2.7), (10.1, 1.2, -.3), 20), "i_n_brador": ((-9.6, 1.6, 3.4), (-12, .3, 1.7), 24)}
KAM = {k: ((a[0], a[2], a[1]), (b[0], b[2], b[1]), l, SOL, 1.0) for k, (a, b, l) in KAM.items()}
