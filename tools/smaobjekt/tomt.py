"""Plan, fri tomt 27 x 24 m för småobjekten ur probe_out.txt (T-rader, 3 m rutnät) -> tomt.json med markhöjder."""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
UT = HERE / "tomt.json"
if UT.exists() and "ny" not in sys.argv:
    sys.exit("tomt.json finns redan")
P = {}
for ln in (ROOT / ".tmp/smaobjekt/probe_out.txt").read_text(encoding="utf-8", errors="replace").splitlines():
    if ln.startswith("T "):
        x, z, y, top = map(float, ln.split()[1:5])
        P[(x, z)] = (y, top)
taken = []
for f in (ROOT / "mod/SkandinaviskaObjekt/Worlds/SO_Test_GM_Layers").glob("*.layer"):
    if f.name != "smaobjekt.layer":
        taken += [(float(a), float(b)) for a, b in re.findall(r"^\s*coords (\S+) \S+ (\S+)", f.read_text(encoding="utf-8"), re.M)]
C = []
for (x, z), (y, _) in P.items():
    if any(abs(x - a) < 34 and abs(z - b) < 32 for a, b in taken):
        continue
    ks = [(x + i * 3, z + j * 3) for i in range(-5, 6) for j in range(-5, 5)]
    if any(k not in P for k in ks) or min(P[k][0] for k in ks) < 2:
        continue
    ys = [P[k][0] for k in ks]
    C.append((max(ys) - min(ys) + .5 * sum(P[k][1] > .4 for k in ks), x, z, y))
C.sort()
print("kandidater", len(C), C[:4])
s, x, z, y = C[0]
UT.write_text(json.dumps({"x": x, "z": z, "y": y, "betyg": s, "gx": x, "gz": z,
                          "hojd": {f"{x + i * 3} {z + j * 3}": P[(x + i * 3, z + j * 3)][0] for i in range(-5, 6) for j in range(-5, 5)}}, indent=1))
print("tomt", x, z, y)
