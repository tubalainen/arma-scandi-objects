"""Verkstädernas färger på långt håll (linjära, dämpade till spelets ljushet)."""
import numpy as np
PRE, D = "Verk", "Assets/Structures/Industrial/Houses/"
PUTS, BAND, SOCK, TAK, ROD, GALV = (.24, .222, .175), (.055, .09, .125), (.13, .127, .118), (.032, .033, .034), (.11, .028, .021), (.15, .155, .155)
valj = lambda *r: lambda P, n: np.select([np.broadcast_to(v(P[:, 0], P[:, 1], P[:, 2], n), len(P))[:, None] for v, _ in r[:-1]], [np.array(f)[None] for _, f in r[:-1]], np.array(r[-1])[None])
lillberga = valj((lambda x, y, z, n: (abs(n[1]) > .3) & (y > 2.7), TAK), (lambda x, y, z, n: y < .22, SOCK), (lambda x, y, z, n: y < 1.17, BAND), PUTS)
FJARR = {"Fjarr_M": (D + "Workshop_01/Workshop_01_Main.xob", "ext_MLOD", lillberga), "Fjarr_G": (D + "Workshop_01/Workshop_01_Garage.xob", "ext_MLOD", lillberga),
         "Fjarr_W": (D + "Workshop_02/workshop_02.xob", "02_MLod", valj((lambda x, y, z, n: (abs(n[1]) > .3) & (y > 2.8), GALV), (lambda x, y, z, n: y < .5, SOCK), ROD))}
