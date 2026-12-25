"""Ur probe_out.txt: plana, fria tomter (site.json), hyllhöjder (rack.json) och dörrarnas öppningsriktning (dorr.json)."""
import json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TMP = ROOT / ".tmp/butik"
pts, racks, doors = {}, set(), []
po = TMP / "probe_out.txt"
for ln in (TMP / "terrang.txt").read_text().splitlines() + (po.read_text(encoding="utf-8", errors="replace").splitlines() if po.exists() else []):
    if ln.startswith("T "):
        x, z, y, top = map(float, ln[2:].split()); pts[(x, z)] = (y, top)
    elif ln.startswith("M "):
        racks |= {round(float(v), 3) for v in ln.split()[2:]}
    elif ln.startswith("ROOT "):
        doors.append([ln.split("|")[0].rsplit("/", 1)[1], []])
    elif ln.startswith("K 0|"):
        doors[-1][1].append(ln)
print("hyllhojder", sorted(racks))
lv = [y for y in sorted(racks) if .02 < y < 2.1]
lv = [y for i, y in enumerate(lv) if i == 0 or y - lv[i - 1] > .15]
(HERE / "rack.json").write_text(json.dumps([.385, .88, 1.38]))      # avlästa i provbilden; översta planet 1,876 stämmer med mätningen
res = {}
for n, ks in doors:
    for k in ks:
        p = k.split("|")
        if "RIGHT" in p[1].upper():      # AngleRange -90: bladets +x vrids mot dess egen +z
            res[n] = float(p[5].split()[2]); print(n, "hoger blad, framataxel", p[5], "lage", p[2], "hogeraxel", p[3])
(HERE / "dorr.json").write_text(json.dumps(res))
taken = []
for f in (ROOT / "mod/SkandinaviskaObjekt/Worlds/SO_Test_GM_Layers").glob("*.layer"):
    if f.name != "butik.layer":
        taken += [(float(a), float(b)) for a, b in re.findall(r"^\s*coords (\S+) \S+ (\S+)", f.read_text(encoding="utf-8"), re.M)]
HX, HZ = 15, 14
cand = []
for (x, z), (y0, _) in pts.items():
    if any(abs(x - a) < HX + 34 and abs(z - b) < HZ + 34 for a, b in taken):
        continue
    c = [v for k, v in pts.items() if abs(k[0] - x) <= HX and abs(k[1] - z) <= HZ]
    if len(c) < 90 or min(v[0] for v in c) < 2:
        continue
    ys = [v[0] for v in c]
    cand.append((max(ys) - min(ys) + .3 * sum(v[1] > .4 for v in c), x, z, y0, max(ys) - min(ys)))
cand.sort(); out = []
for c in cand:
    if all(abs(c[1] - o[1]) >= 34 or abs(c[2] - o[2]) >= 34 for o in out):
        out.append(c); print("tomt", c)
    if len(out) == 4:
        break
(TMP / "site.json").write_text(json.dumps({"hus": out[0][1:4], "ruin": out[1][1:4]}))
