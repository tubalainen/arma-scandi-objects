"""Fyrarnas möblering. Husets koordinater (Enfusion): namn, x, y, z, yaw; framsidan mot +z vid yaw 0. V = föremål mot den runda väggen: vinkel medurs från dörren, väggens radie."""
import math


def V(n, v, r, y, dyaw=0, cz=0.): a = math.radians(v); return (n, round(r * math.sin(a), 3), y, round(cz + r * math.cos(a), 3), (v + 180 + dyaw) % 360)


BORT = {"m": (), "s": (), "o": ("HazardBeacon",), "b": ()}
INNE = {
    "m": [V("Rockar", 48, 2.60, .60), V("Bst_Bank", 98, 2.30, .60), V("Historia", 98, 2.63, 2.15), V("Tross", 158, 1.85, .60, 20), V("Bst_Dunkar", 132, 2.2, .60), V("Bst_Brandslackare", 24, 2.60, .60),
          V("Vaktbord", 262, 2.50, 19.92), V("Sta_Pinnstol", 262, 1.55, 19.92, 172), V("Sjokort", 262, 2.62, 21.05 + .35), V("Barometer", 236, 2.64, 21.35), V("Bst_Klocka", 290, 2.64, 21.75), V("Karaktar", 224, 2.63, 21.35), V("Elskap", 204, 2.62, 21.1), V("Foto_2", 304, 2.63, 21.3)],
    "s": [V("Gastbord", 62, 2.30, .75), V("Historia", 62, 2.36, 2.10), V("Foto_1", 92, 2.36, 2.15), V("Bst_Bank", 108, 2.02, .75), V("Foto_3", 118, 2.36, 1.98), V("Bst_Brandslackare", 30, 2.34, .75), V("Foto_2", 318, 2.36, 2.35),
          V("Livrakning", 128, 2.35, 16.25), V("Karaktar", 105, 2.36, 17.75)],
    "o": [V("Elskap", 262, .90, 1.65), V("Batterier", 268, .90, .37), V("Karaktar", 88, .92, 1.75)],
    "b": [V("Elskap", 262, .92, 1.65, cz=-.62), V("Tross", 118, .55, .33, 40, cz=-.62), V("Karaktar", 90, .95, 1.75, cz=-.62)],
}
UTE = {"m": [("Bank", 5.6, 0, 2.3, 66)], "s": [], "o": [], "b": []}
PYNT = {"m": [], "s": [], "o": [], "b": []}
LJUS = {"m": ((0, 2.9, 1.6, 30, .3, .3), (1.3, 2.5, -.6, 14, .3, .3), (-1.2, 23.2, 0, 55, .4, .4), (0, 12, 0, 40, .4, .4)), "s": ((.6, 2.9, .9, 40, .3, .3), (.9, 18.7, -1.0, 40, .3, .3)), "o": ((0, 3.6, 0, 26, .2, .2),), "b": ((0, 3.4, -.62, 26, .2, .2),)}
SOL = (50, 0, 150)
KAM = {"m_i_ner": ((-1.2, 2.15, 1.7), (1.6, 1.35, -.6), 16), "m_i_ner2": ((.2, 2.1, 1.9), (1.6, 1.0, -1.6), 18), "m_i_vakt": ((-.35, 21.55, -.9), (-2.4, 20.95, .5), 16), "m_i_n_bord": ((-1.35, 21.3, .15), (-2.25, 20.7, -.25), 26), "s_i_ner": ((-1.3, 2.3, 1.2), (1.7, 1.4, .3), 16), "s_i_n_bok": ((1.0, 2.05, .45), (1.85, 1.5, .95), 26),
       "s_i_upp": ((-.2, 17.8, -.8), (1.9, 17.1, -1.1), 16), "o_i_ner": ((.45, 1.95, .55), (-.75, 1.25, -.15), 15), "b_i_ner": ((.45, 1.9, .1), (-.7, 1.2, -.75), 15)}
KAM = {k: ((a[0], a[2], a[1]), (b[0], b[2], b[1]), l, SOL, .9) for k, (a, b, l) in KAM.items()}
