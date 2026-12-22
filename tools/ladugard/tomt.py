"""Väljer en plan, fri tomt (33 x 21 m) för ladugården ur T-raderna i probe_out.txt -> .tmp/ladugard/site.json."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TMP = ROOT / ".tmp" / "ladugard"
pts = {}
for ln in (TMP / "probe_out.txt").read_text(encoding="utf-8", errors="replace").splitlines():
    if ln.startswith("T "):
        x, z, y, top = map(float, ln[2:].split())
        pts[(x, z)] = (y, top)
taken = []
for f in (ROOT / "mod/SkandinaviskaObjekt/Worlds/SO_Test_GM_Layers").glob("*.layer"):
    if f.name != "ladugard.layer":
        taken += [(float(a), float(b)) for a, b in re.findall(r"^\s*coords (\S+) \S+ (\S+)", f.read_text(encoding="utf-8"), re.M)]
best = []
for (x, z), (y, _) in pts.items():
    if any(abs(x - a) < 46 and abs(z - b) < 28 for a, b in taken):
        continue
    c = [v for k, v in pts.items() if abs(k[0] - x) <= 17 and abs(k[1] - z) <= 11]
    if len(c) < 40 or min(v[0] for v in c) < 2:
        continue
    # bara nära de andra husen: avstånd till närmaste väger lätt
    near = min(max(abs(x - a), abs(z - b)) for a, b in taken)
    best.append((max(v[0] for v in c) - min(v[0] for v in c) + 0.4 * sum(v[1] > 0.4 for v in c) + near / 300, x, z, y))
best.sort()
print("tomter:", best[:4], "upptagna:", len(taken))
json.dump(best[0][1:], open(TMP / "site.json", "w"))
