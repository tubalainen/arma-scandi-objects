r"""Två kameror per rum i skolan, från motsatta hörn i ögonhöjd och aldrig inne i en möbel: skriver rumkam.json åt provsteget skolrum (ägarens granskningsregel 2027-01-01).
    python tools\feedback\rumkam.py"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / "tools/skola"), str(HERE), str(ROOT / "tools/vaggsaker")]
import inredning as I, krock as K  # noqa: E402,E401
L = [x for x in K.saker("SO_Skola_Tegel") if x["namn"] != "huset" and not x["namn"].startswith(("Barracks", "Glass"))]; GOLV, ut = (.90, 4.32, 7.75), {}


def fri(x, y, z, m=.28):
    return not any(q["lo"][0] - m < x < q["hi"][0] + m and q["lo"][1] - .1 < y < q["hi"][1] + .1 and q["lo"][2] - m < z < q["hi"][2] + m for q in L)


for f in range(3):
    for r, (a, b) in {**I.RUM, **(I.RUM0 if f == 0 else {})}.items():
        if f == 0 and r == "N6": continue
        n = r[0] == "N" or r == "MATSAL"; c, d = (1.30, 4.85) if n else (-6.75, -1.52); y = GOLV[f] + 1.62; X, Z = np.arange(a + .3, b - .29, .1), np.arange(c + .3, d - .29, .1)
        P = [(x, z) for x in X for z in Z if fri(x, y, z)]; hor = [(a, c), (b, d), (a, d), (b, c)]; val = []
        for hx, hz in hor:
            if P: p = min(P, key=lambda p: (p[0] - hx) ** 2 + (p[1] - hz) ** 2); val.append((round(float((p[0] - hx) ** 2 + (p[1] - hz) ** 2), 3), p, (a + b - hx, c + d - hz)))
        par = min(((0, 1), (2, 3)), key=lambda k: val[k[0]][0] + val[k[1]][0])
        for k, i in enumerate(par): _, p, m = val[i]; ut[f"v{f}_{r}_{'ab'[k]}"] = [f"{p[0]:.2f} {y:.2f} {p[1]:.2f}", f"{p[0] * .25 + m[0] * .75:.2f} {y - .75:.2f} {p[1] * .25 + m[1] * .75:.2f}"]
    for k, (x0, x1) in enumerate(((-25.2, -14), (-13, -25), (-10, 0), (9, -3), (13.5, 25), (25.2, 14))): ut[f"v{f}_korr_{k}"] = [f"{x0} {GOLV[f] + 1.62:.2f} -.1", f"{x1} {GOLV[f] + 1.1:.2f} -.1"]
    for k, (x, z, mx, mz) in enumerate(((-13.6, -2.0, -16.5, -5.5), (-17.4, -6.2, -14, -2), (-20.4, -6.2, -25, -2), (-25.6, -2.1, -21, -6))): ut[f"v{f}_tvatt_{k}"] = [f"{x} {GOLV[f] + 1.62:.2f} {z}", f"{mx} {GOLV[f] + .9:.2f} {mz}"]
(HERE / "rumkam.json").write_text(json.dumps(ut, indent=0), encoding="utf-8"); print(len(ut), "kameror")
