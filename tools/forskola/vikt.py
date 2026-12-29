r"""python tools\forskola\vikt.py   Vad förskolan kostar mot skolan: delar, trianglar, ljus, texturer. Utan Workbench."""
import json, re, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
H = Path(__file__).resolve().parent
ROOT = H.parents[1]
sys.path[:0] = [str(H), str(ROOT / "tools/prestanda")]
import tyngd, plan  # noqa: E401,E402
IN, INFO = ROOT / ".tmp/forskola/in", json.loads((H / "info.json").read_text())
ur = tyngd.G.data


def data(r):
    return (IN / r).read_bytes() if (IN / r).exists() else ur(r)


data.cache_clear = lambda: None
tyngd.G.data = data
egna = {}


def lods(rel, _m=tyngd.modell):
    s = Path(rel).stem
    k = next((INFO[k] for k in (s, s.replace("SO_", "", 1)) if k in INFO), None)
    if k:
        egna[s] = k["tris"]
        return [(t, 0, len(k["mats"])) for t in k["tris"]]
    try:
        return _m(rel)
    except Exception:
        saknas.add(rel)
        return []


saknas = set()
tyngd.modell = lods
HUS = "Prefabs/Structures/Houses/Nordic/Forskola/SO_Forskola_01.et"
hitta = {f.stem: f.relative_to(IN).as_posix() for f in IN.rglob("*.et")}
hitta.update({f.stem: f.relative_to(tyngd.G.MOD).as_posix() for f in (tyngd.G.MOD / "Prefabs").rglob("SO_*.et") if f.stem not in hitta})


def summa(rels):
    T = dict(delar=0, tri0=0, sist=0, del0=0, ljus=0)
    t, a = Counter(), Counter()
    for r in rels:
        x = tyngd.rakna(r)
        for k in T:
            T[k] += x[k]
        t.update(x["tunga"]), a.update(x["antal"])
    return T, t, a


gard = []
for g, x, z, yaw in plan.GARD:
    n = {"LEKPLATS": "SO_Lekplats_01", "BREVLADA": "SO_Brevlada_01_Gron", "VIMPEL": "SO_Flaggstang_Vimpel"}.get(g, "SO_Fsk_" + g)
    gard.append(hitta[n])
for namn, R in (("Förskolan, huset", [HUS]), ("Gården", gard), ("Hus och gård", [HUS] + gard), ("Skolan (tegel)", ["Prefabs/Structures/Houses/Nordic/SO_Skola_Tegel.et"])):
    T, t, a = summa(R)
    print(f"{namn:18}", T, "olika modeller", len(t))
    print("    tyngst:", [(n, v, a[n]) for n, v in t.most_common(14)])
print("saknas:", saknas)
tot = 0
for f in sorted(IN.rglob("*.tif")) + sorted(IN.rglob("*.png")):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    w, h = Image.open(f).size
    b = w * h * 4 / 3 / 2 ** 20
    tot += b
    print(f"  {f.stem:32} {w}x{h} {b:5.1f} MB (BC7)")
print(f"egna texturer {tot:.0f} MB på grafikkortet")
