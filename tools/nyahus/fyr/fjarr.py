"""Fyrarnas färger på långt håll. Färgerna är linjära och dämpade till spelets ljushet."""
import numpy as np
PRE, D = "Fyr", "Assets/Structures/Infrastructure/Naval/Lighthouse/"
VIT, GRA, SVART, ROD = (.27, .26, .225), (.12, .117, .108), (.03, .031, .032), (.17, .035, .024)
valj = lambda *r: lambda P, n: np.select([np.broadcast_to(v(P[:, 0], P[:, 1], P[:, 2], n), len(P))[:, None] for v, _ in r[:-1]], [np.array(f)[None] for _, f in r[:-1]], np.array(r[-1])[None])
FJARR = {
    "Fjarr_M": (D + "LighthouseMedium_01.xob", "MLOD", valj((lambda x, y, z, n: y > 26.4, SVART), (lambda x, y, z, n: (y > 23.2) & (n[1] > .7), GRA), (lambda x, y, z, n: y < .5, GRA), VIT)),
    "Fjarr_S": (D + "LighthouseSmall_01.xob", "MLOD", valj((lambda x, y, z, n: y > 19.3, ROD), (lambda x, y, z, n: y < .78, GRA), VIT)),
    "Fjarr_O": (D + "Lighthouse_04/Lighthouse_04.xob", "04_MLOD", valj((lambda x, y, z, n: y > 25.6, ROD), (lambda x, y, z, n: (y > 25.2) & (n[1] > .7), GRA), (lambda x, y, z, n: y < .3, GRA), VIT)),
    "Fjarr_B": (D + "LightBeacon_01.xob", "beacon_Mlod", valj((lambda x, y, z, n: y < .36, GRA), (lambda x, y, z, n: (y > 8.4) & (n[1] > .7), GRA), VIT)),
}
