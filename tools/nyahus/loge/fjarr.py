"""Logens färger på långt håll (linjära, dämpade till spelets ljushet)."""
import numpy as np
PRE, D = "Loge", "Assets/Structures/Agriculture/Hayloft/Hayloft_E_01/"
PUTS, SOCK, TAK, ROD, VIT = (.205, .192, .157), (.125, .122, .113), (.085, .087, .087), (.10, .022, .016), (.25, .237, .20)
valj = lambda *r: lambda P, n: np.select([np.broadcast_to(v(P[:, 0], P[:, 1], P[:, 2], n), len(P))[:, None] for v, _ in r[:-1]], [np.array(f)[None] for _, f in r[:-1]], np.array(r[-1])[None])
port = lambda x, y, z, n: (y < 4.05) & (((z < -8) & (x > -11.5) & (x < -7.1)) | ((z > 8) & (x > -2.34) & (x < 2.25)))
knut = lambda x, y, z, n: (y > 2.98) & (((abs(n[2]) > .7) & ((x > 11.6) | (x < -12.1))) | ((abs(n[0]) > .7) & (abs(z) > 8.37)))
FJARR = {"Fjarr_A": (D + "Hayloft_E_01_wood.xob", "Exterior_Mlod", valj((lambda x, y, z, n: (abs(n[1]) > .3) & (y > 5), TAK), (port, ROD), (knut, VIT), (lambda x, y, z, n: y < .30, SOCK), (lambda x, y, z, n: y < 2.98, PUTS), ROD))}
