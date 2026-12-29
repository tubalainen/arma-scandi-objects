r"""Mäter glappet mellan varje väggsak och stommens vägg: strålar bakåt från sakens framsida, över hela dess bredd och höjd."""
import json, math, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
sys.argv, _a = sys.argv[:1], sys.argv
import koll as K
T = K.T
A, B, C = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]


def strale(o, d):
    h = np.cross(d, C); a = (B * h).sum(1); ok = abs(a) > 1e-9; f = np.where(ok, 1 / np.where(ok, a, 1), 0)
    s = o - A; u = f * (s * h).sum(1); q = np.cross(s, B); v = f * (q @ d); t = f * (C * q).sum(1)
    t = t[ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0)]
    return t.min() if len(t) else 9.


GOLV = ("Bord", "Barnstol", "Matta", "Staffli", "Nalle", "Kloss", "Gunghast", "Dockvagn", "Vimplar", "Mobil", "Pussel", "Kalas", "Golvlek", "Koja", "Tagbana", "Sittk", "Madrass_", "lampa", "Serv", "stol", "koksbord", "litetbord", "kontors", "dator", "rock", "vaxt", "papper", "soffa", "Skylt_Valkommen", "Pelargon", "Ampel", "Saintp", "Solros", "Krasse")
for n, x, y, z, yaw in K.plan.INNE:
    if n.startswith(GOLV):
        continue
    b = K.b_(n); r = math.radians(yaw); fr = np.array([math.sin(r), 0, math.cos(r)]); hö = np.array([math.cos(r), 0, -math.sin(r)])
    g = []
    for u in np.linspace(b[0] + .03, b[3] - .03, 7):
        for h in np.linspace(max(b[1], .15 - y + .121) + .03, b[4] - .03, 4):
            o = np.array([x, y + h, z]) + hö * u + fr * (b[2] + .35)
            g.append(strale(o, -fr) - .35)
    lo, hi = min(g), max(g)
    if lo < -.012 or hi > .03:
        print(f"{n:18} {x:6.2f} {z:7.2f} yaw {yaw:3}  glapp {lo * 100:6.1f} .. {hi * 100:6.1f} cm")
