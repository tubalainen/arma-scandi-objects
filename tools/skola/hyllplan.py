r"""Brädorna på spelets förrådshyllor ligger ojämnt, upp till tre centimeter fel mot ett rakt plan. Mäter dem ur spelets modell, så att forrad.py kan ställa varje sak på den bräda som ligger högst under den.

    python tools\skola\hyllplan.py        skriver hyllplan.json: {hylla: [per plan: [per 2 cm längs hyllan: [höjd i 0,1 mm per 2 cm inåt]]]}"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / "feedback")]
import spelfil as S, xobgeo as X  # noqa: E402,E401
PLAN = (.4245, .9025, 1.4025, 1.8745); ut = {}
for k, x0 in (("Long", -2.44), ("Short", -1.84)):
    T = np.concatenate([p[t.astype(int)] for _, p, t in X.geo(S.las(f"Assets/Props/Furniture/Rack_01/Rack_01_{k}.xob"), 0)]).astype(float); gx, gy = np.arange(x0, .001, .02) + .01, np.arange(.08, .64, .02) + .01
    a, b, d = T[:, 0], T[:, 1], T[:, 2]; det = (b[:, 2] - d[:, 2]) * (a[:, 0] - d[:, 0]) + (d[:, 0] - b[:, 0]) * (a[:, 2] - d[:, 2]); ok = abs(det) > 1e-9; a, b, d, det = a[ok], b[ok], d[ok], det[ok]; G = np.full((4, len(gx), len(gy)), np.nan)
    for i, x in enumerate(gx):
        for j, y in enumerate(gy):
            l1 = ((b[:, 2] - d[:, 2]) * (x - d[:, 0]) + (d[:, 0] - b[:, 0]) * (y - d[:, 2])) / det; l2 = ((d[:, 2] - a[:, 2]) * (x - d[:, 0]) + (a[:, 0] - d[:, 0]) * (y - d[:, 2])) / det; l3 = 1 - l1 - l2; m = (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
            h = (l1 * a[:, 1] + l2 * b[:, 1] + l3 * d[:, 1])[m]
            for p, z in enumerate(PLAN):
                q = h[abs(h - z) < .06]
                if len(q): G[p, i, j] = q.max()
    ut[k] = [[[None if np.isnan(v) else round(float(v) * 1e4) for v in r] for r in g] for g in G]
    print(k, [(round(float(np.nanmin(g[:, 2:26])), 3), round(float(np.nanmedian(g[:, 2:26])), 3), round(float(np.nanmax(g[:, 2:26])), 3)) for g in G])
(HERE / "hyllplan.json").write_text(json.dumps({"x0": {"Long": -2.44, "Short": -1.84}, "y0": .08, "steg": .02, **ut}, separators=(",", ":")))
