"""Väljer en plan, fri tomt för radhuslängan (28 x 24 m) ur T-raderna i probe_out.txt -> .tmp/radhus/site.json."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TMP = ROOT / ".tmp" / "radhus"
pts = {}
for ln in (TMP / "probe_out.txt").read_text(encoding="utf-8", errors="replace").splitlines():
    if ln.startswith("T "):
        x, z, y, top = map(float, ln[2:].split())
        pts[x, z] = (y, top)
taken = []
for f in (ROOT / "mod/SkandinaviskaObjekt/Worlds/SO_Test_GM_Layers").glob("*.layer"):
    if f.name != "radhus.layer":
        taken += [(float(a), float(b)) for a, b in re.findall(r"^\s*coords (\S+) \S+ (\S+)", f.read_text(encoding="utf-8"), re.M)]
best = []
for (x, z), (y, _) in pts.items():
    if any(abs(x - a) < 42 and abs(z - b) < 34 for a, b in taken):
        continue
    c = [v for k, v in pts.items() if abs(k[0] - x) <= 15 and abs(k[1] - z) <= 12]
    if len(c) < 40 or min(v[0] for v in c) < 2:
        continue
    h = [v[0] for v in c]
    near = min(max(abs(x - a), abs(z - b)) for a, b in taken)
    best.append((max(h) - min(h) + 0.4 * sum(v[1] > 0.4 for v in c) + near / 200, x, z, round(sum(h) / len(h), 2), round(max(h) - min(h), 2)))
best.sort()
print("tomter (poäng, x, z, höjd, höjdskillnad):", best[:5], "upptagna:", len(taken))
(TMP / "site.json").write_text(json.dumps(best[0][1:]))
