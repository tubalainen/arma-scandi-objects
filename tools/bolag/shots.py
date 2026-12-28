r"""Kameror för World Editor-bilderna: samma vyer som forhand.VY men i testvärldens Systembolag. python tools\bolag\shots.py -> .tmp\bolag\shots.txt"""
import ast, json, math, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; S6 = ROOT / ".tmp/sexhus"
VY = ast.literal_eval(re.search(r"^VY = (\{.*?\})$", (HERE / "forhand.py").read_text(encoding="utf-8"), re.S | re.M).group(1))
rad = {r.split("|")[0]: [list(map(float, q.split())) for q in r.split("|")[1:]] for r in (S6 / "shots.txt").read_text(encoding="utf-8").splitlines() if r.startswith("Systembolaget_01_i_")}
A = {"i_hyllor": ((-1.2, 1.9, 1.8), (-.95, -.1, -.45)), "i_kassa": ((1.8, 1.9, 1.2), (.12, -.14, -1))}
# husets läge och vridning ur två kända kameror: världens = R(yaw) * (s*x, z) + (X, Z)
b = None
for s in (1, -1):
    for y in range(0, 360, 1):
        t = math.radians(y); v = lambda p: (s * p[0] * math.cos(t) + p[2] * math.sin(t), -s * p[0] * math.sin(t) + p[2] * math.cos(t))
        o = [(w[0][0] - v(a)[0], w[0][2] - v(a)[1]) for w, (a, _) in ((rad["Systembolaget_01_" + k], A[k]) for k in A)]
        e = math.dist(*o) + sum(math.dist((w[1][0], w[1][2]), v(d)) for w, (_, d) in ((rad["Systembolaget_01_" + k], A[k]) for k in A))
        if b is None or e < b[0]:
            b = (e, s, t, o[0], rad["Systembolaget_01_i_hyllor"][0][1] - 1.9)
e, s, t, (X, Z), Y = b; assert e < .05, b
v = lambda p: (s * p[0] * math.cos(t) + p[2] * math.sin(t), p[1], -s * p[0] * math.sin(t) + p[2] * math.cos(t))
ut = []
for n, (p, d, _) in VY.items():
    a, r = v(p), v(d); ut.append(f"{n}|{X + a[0]:.3f} {Y + .16 + a[1]:.3f} {Z + a[2]:.3f}|{r[0]:.3f} {r[1]:.3f} {r[2]:.3f}")
(ROOT / ".tmp/bolag/shots.txt").write_text("\n".join(ut) + "\n", encoding="utf-8"); print("\n".join(ut), f"\nfel {e:.3f}, sida {s}, {math.degrees(t):.0f} grader")
