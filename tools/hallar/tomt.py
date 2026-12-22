"""Väljer plana, fria tomter för hallarna ur terrängmätningen (T-raderna i probe_out.txt) -> site.json."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TMP = ROOT / ".tmp" / "maskin"
pts = {}
for ln in (TMP / "probe_out.txt").read_text(encoding="utf-8", errors="replace").splitlines():
    if ln.startswith("T "):
        x, z, y, top = map(float, ln[2:].split())
        pts[(x, z)] = (y, top)
taken = []
for f in (ROOT / "mod/SkandinaviskaObjekt/Worlds/SO_Test_GM_Layers").glob("*.layer"):
    if f.name != "hallar.layer":
        taken += [(float(a), float(b)) for a, b in re.findall(r"^\s*coords (\S+) \S+ (\S+)", f.read_text(encoding="utf-8"), re.M)]
HX, HZ = 27, 22
cand = []
for (x, z) in pts:
    if any(abs(x - a) < HX + 14 and abs(z - b) < HZ + 14 for a, b in taken):
        continue
    c = [(k, v) for k, v in pts.items() if abs(k[0] - x) <= HX and abs(k[1] - z) <= HZ]
    if len(c) < 80:
        continue
    ys = [v[0] for _, v in c]
    if min(ys) < 2:       # vatten
        continue
    cand.append((max(ys) - min(ys) + 0.3 * sum(v[1] > 0.4 for _, v in c), x, z, pts[(x, z)][0]))
cand.sort()
out = []
for s, x, z, y in cand:
    if all(abs(x - a) >= 2 * HX or abs(z - b) >= 2 * HZ for a, b, _ in out):
        out.append((x, z, y))
        print(f"tomt {x} {z} höjd {y} poäng {s:.2f}")
    if len(out) == 5:
        break
(TMP / "site.json").write_text(json.dumps(out))
