"""Runstenarnas mått och slingor. Delas av runsten_tex.py (ritar) och runsten.py (bygger). x åt höger, y upp från marken, i meter."""
import math
import numpy as np
#          halv bredd på slingan, slingans start, toppens höjd, sned topp, form (2 = rund, högre = kantigare), texten
STEN = {
    "01": dict(a=.385, y0=.36, topp=2.02, sned=.05, p=2.3, tj=.150, fro=3, text="ulfr:raisti:stain:þina:iftiR:stain:bruþur:sin"),
    "02": dict(a=.450, y0=.36, topp=1.52, sned=-.10, p=2.9, tj=.175, fro=5, text="kunhiltr:lit:kiara:bru:ifiR:sunt"),
    "03": dict(a=.340, y0=.36, topp=1.82, sned=.08, p=1.75, tj=.135, fro=9, text="hakun:fur:uistr:ok:kam:haim:aftr"),
}
B = .135                                                                    # slingans bredd


def bage(s, ut=0., n=90, y0=None):
    """Bågen nedifrån vänster över toppen och ned till höger; ut = så långt utanför slingans mitt."""
    a, topp = s["a"] + ut, s["topp"] - B / 2 + ut
    y0 = s["y0"] if y0 is None else y0
    r = min(.62, topp - y0 - .3)
    P = [(-a, y0 + (topp - r - y0) * i / 25) for i in range(25)]
    for i in range(n + 1):
        v = math.pi * (1 - i / n)
        c, q = math.cos(v), math.sin(v)
        P.append((a * abs(c) ** (2 / s["p"]) * (1 if c > 0 else -1), topp - r + r * abs(q) ** (2 / s["p"])))
    P += [(a, y0 + (topp - r - y0) * (24 - i) / 25) for i in range(25)]
    return np.array([(x, y + s["sned"] * x / a * max(0, (y - y0) / (topp - y0)) ** 1.5) for x, y in P])


def jamn(P, steg):
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.linspace(0, l[-1], max(4, int(l[-1] / steg)))
    return np.stack([np.interp(t, l, P[:, 0]), np.interp(t, l, P[:, 1])], 1)
