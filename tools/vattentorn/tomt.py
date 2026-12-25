"""Väljer två plana, fria tomter (radie 14 och 10 m) ur spelets egna terrängfiler (utan Workbench) -> .tmp/vattentorn/site.json."""
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TMP = ROOT / ".tmp" / "vattentorn"
sys.path.insert(0, str(ROOT / "tools/utstallning"))
import arland  # noqa: E402

H, obj = arland.las()
X, Z = range(1380, 1861, 4), range(2700, 3121, 4)
hard = [(x, z, arland.radie(p)) for x, _, z, p in obj if 1350 < x < 1890 and 2670 < z < 3150 and not arland.MJUKA.search(p)]
pts = {(x, z): (float(H[z // 2, x // 2]), 9.0 if any(math.hypot(x - a, z - b) < r + 2 for a, b, r in hard) else 0.0) for x in X for z in Z}
taken = []
for f in (ROOT / "mod/SkandinaviskaObjekt/Worlds/SO_Test_GM_Layers").glob("*.layer"):
    if f.name != "vattentorn.layer":
        taken += [(float(a), float(b)) for a, b in re.findall(r"^\s*coords (\S+) \S+ (\S+)", f.read_text(encoding="utf-8"), re.M)]
site = {}
for kind, r, clear in (("svamp", 14, 44), ("tegel", 10, 38)):
    best = []
    for (x, z), (y, _) in pts.items():
        if any(abs(x - a) < clear and abs(z - b) < clear for a, b in taken):
            continue
        c = [v for k, v in pts.items() if abs(k[0] - x) <= r and abs(k[1] - z) <= r]
        if len(c) < 20 or min(v[0] for v in c) < 2:
            continue
        h = [v[0] for v in c]
        near = min(max(abs(x - a), abs(z - b)) for a, b in taken)
        best.append((max(h) - min(h) + 0.4 * sum(v[1] > 0.4 for v in c) + near / 200, x, z, round(float(y), 2), round(max(h) - min(h), 2)))
    best.sort()
    print(kind, "tomter (poäng, x, z, höjd, höjdskillnad):", best[:4], "upptagna:", len(taken))
    site[kind] = best[0][1:4]
    taken.append((best[0][1], best[0][2]))
(TMP / "site.json").write_text(json.dumps(site))
