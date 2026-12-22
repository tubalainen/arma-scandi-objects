"""Väljer en plan, fri tomt för stationen med spår (62 x 24 m) ur ladugårdens markmätning -> .tmp/station/site.json.

    python tools\\station\\tomt.py        kräver ingen Workbench: T-raderna i .tmp/ladugard/probe_out.txt täcker hela provområdet
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TMP = ROOT / ".tmp" / "station"
SRC = TMP / "probe_out.txt"
if not SRC.exists():
    SRC = ROOT / ".tmp/ladugard/probe_out.txt"
pts = {}
for ln in SRC.read_text(encoding="utf-8", errors="replace").splitlines():
    if ln.startswith("T "):
        x, z, y, top = map(float, ln[2:].split())
        pts[x, z] = (y, top)
xs, zs = sorted({k[0] for k in pts}), sorted({k[1] for k in pts})
STEP = xs[1] - xs[0]
taken = []
for f in (ROOT / "mod/SkandinaviskaObjekt/Worlds/SO_Test_GM_Layers").glob("*.layer"):
    if f.name != "station.layer":
        taken += [(float(a), float(b), f.stem) for a, b in re.findall(r"^\s*coords (\S+) \S+ (\S+)", f.read_text(encoding="utf-8"), re.M)]


def ground(x, z):
    a, b = (x - xs[0]) // STEP * STEP + xs[0], (z - zs[0]) // STEP * STEP + zs[0]
    u, v = (x - a) / STEP, (z - b) / STEP
    q = [pts.get((a + i * STEP, b + j * STEP), pts[a, b])[0] for i, j in ((0, 0), (1, 0), (0, 1), (1, 1))]
    return (q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[2] * (1 - u) + q[3] * u) * v


if __name__ == "__main__":
    best = []
    for x, z in pts:
        if any(x - 58 < a < x + 48 and z - 32 < b < z + 36 for a, b, _ in taken):
            continue
        c = [v for k, v in pts.items() if -32 <= k[0] - x <= 31 and -9 <= k[1] - z <= 14]
        if len(c) < 21 * 7 or min(v[0] for v in c) < 2:
            continue
        h = [v[0] for v in c]
        near = min(max(abs(x - a), abs(z - b)) for a, b, _ in taken)
        best.append((max(h) - min(h) + 0.15 * sum(v[1] > 0.4 for v in c) + near / 300, x, z, round(sum(h) / len(h), 2), round(max(h) - min(h), 2),
                     sum(v[1] > 0.4 for v in c)))
    best.sort()
    print("tomter (poäng, x, z, höjd, höjdskillnad, hinder):", best[:5], "upptagna:", len(taken))
    TMP.mkdir(parents=True, exist_ok=True)
    (TMP / "site.json").write_text(json.dumps(best[0][1:5]))
