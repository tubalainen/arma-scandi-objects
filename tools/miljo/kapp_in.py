r"""Ärende 17, rättning: lägger järnkroken (Kraftkapp) och lyktornas nya prefabs i modden i ett arbetsträd, aldrig i den delade mod\.

    python tools\miljo\kapp_in.py <arbetsträd>     efter gen_e3.py in med E3_BARA=Kraftlyktor"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e3_prov as T  # noqa: E402
K, X, g = T.K, T.X, T.K.gor_e
IN, rot = K.TMP / "in3", Path(sys.argv[1]).resolve()
mod = rot / "mod/SkandinaviskaObjekt"
assert (rot / ".git").exists() and rot != K.ROOT
ut = {}
for f in IN.rglob("*"):
    if f.is_file() and ("Kraftkapp" in f.name or f.suffix == ".et" or "_Hang_" in f.name):
        ut[f.relative_to(IN).as_posix()] = f.read_bytes()
g.kalla(mod)
ur = g.G.data
g.G.data = lambda r: (IN / r).read_bytes() if (IN / r).exists() else ur(r)
g.las.cache_clear()
I = {k: v["bounds"] for n in ("Kraftlyktor", "Kraftkapp") for k, v in json.loads((K.TMP / f"e3spel/ut_{n}.json").read_text()).items()}
mt, B = (rot / "tools/gm/matt.txt"), I["Kraftkapp"]
m = mt.read_bytes().decode("utf-8")
for i in range(1, 6):
    so, L = f"SO_Kraftlykta_{i}", I[f"Kraftlykta_{i}"]
    d = (.322, 1.467, 0, .322, 1.467, 0)
    L = [a + b for a, b in zip(L, d)]
    lo, hi = [min(a, b) for a, b in zip(L[:3], B[:3])], [max(a, b) for a, b in zip(L[3:], B[3:])]
    rel, e = T.rel(so[3:]), T.erel(so[3:])
    bild = re.search(r'm_Image "([^"]+)"', (mod / e).read_bytes().decode("utf-8"))[1]
    ut[e] = g.gor(K.gref(rel, IN), {**X.STRUCTURES, **X.PROPS}[so], 107, bild, lo, hi, 401100).encode("utf-8")
    m, n = re.subn(rf"(/{so}\.et\|StaticModelEntity\|1\|)[^\r\n]*", lambda q: q[1] + "|".join(" ".join(f"{v:.4f}" for v in x) for x in (lo, hi)), m)
    assert n == 1, so
mt.write_bytes(m.encode("utf-8"))
for r, b in ut.items():
    (mod / r).parent.mkdir(parents=True, exist_ok=True)
    (mod / r).write_bytes(b)
print("skrivet", len(ut))
