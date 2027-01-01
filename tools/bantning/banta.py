r"""Genomför plan.json: skriver MaxSize i .edds.meta och fyller bildernas tomma delar i .tif. Workbench bygger sedan om .edds (bygg.py).

    python tools\bantning\banta.py meta      bara importinställningarna (går att köra om)
    python tools\bantning\banta.py fyll      bara de tomma delarna (kräver underlag.py)
    python tools\bantning\banta.py kolla     exit 1 om någon .edds är större än planen säger, t.ex. efter en ny import
"""
import json, re, struct, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); MOD = HERE.parents[1] / "mod/SkandinaviskaObjekt"
PLAN = {k: v for k, v in json.loads((HERE / "plan.json").read_text(encoding="utf-8")).items()}
PC = re.compile(r'(TIFFResourceClass PC : "[^"]+" \{\r?\n)((?:(?!  \}).*\n)*)(  \})')


def satt(t, **v):
    """Sätter egenskaper i PC-blocket i en .edds.meta; övriga rader behålls. XBOX och PS ärver sina egna inställningar."""
    m = PC.search(t); assert m, t[:200]; nl = "\r\n" if "\r\n" in t else "\n"
    kvar = [r for r in m[2].splitlines() if r.split()[:1] and r.split()[0] not in v]
    return t[:m.start()] + m[1] + "".join(r + nl for r in kvar + [f"   {k} {x}" for k, x in v.items() if x is not None]) + m[3] + t[m.end():]


def matt(b, mod=MOD):
    h, w = struct.unpack("<2I", (mod / b).open("rb").read(20)[12:20]); return max(w, h)


def meta():
    n = 0
    for b, (s, skal, _, _) in PLAN.items():
        p = MOD / (b + ".meta"); t = p.read_bytes().decode("utf-8"); ny = satt(t, MaxSize=s if skal else None)
        if ny != t: p.write_bytes(ny.encode("utf-8")); n += 1
    print(n, "av", len(PLAN), ".meta ändrade")


def en(a):
    import fyll as F
    b, l, halv = a; p = (MOD / b).with_suffix(".tif"); im = Image.open(p); x = np.array(im); im.close(); F.MARG = 8 * halv
    m = F.karta(l, x.shape[1], x.shape[0]); y, tom = F.fyll(x if x.ndim == 3 else x[..., None], m); y = y.reshape(x.shape); u = np.repeat(np.repeat(m, 4, 0), 4, 1)
    assert y.dtype == x.dtype and np.array_equal(x[u], y[u]), b
    Image.fromarray(y).save(p, compression="tiff_lzw"); return b, float(tom)


def fyll():
    import underlag as U
    Z, fri = U.anvandning(); J = [(b, Z[b], 2 if v[1] else 1) for b, v in PLAN.items() if v[3] and b not in fri]
    with ProcessPoolExecutor(6) as ex: o = list(ex.map(en, J))
    print(len(o), "bilder fyllda, i snitt", round(float(np.mean([t for _, t in o])), 2))


def stora(mod=MOD):
    return [f"{b}: {matt(b, mod)} i stället för {v[0]}" for b, v in PLAN.items() if (mod / b).exists() and matt(b, mod) > v[0]]


def kolla():
    f = stora(); print(len(f), "bilder större än planen", *f[:20], sep="\n  "); return not f


if __name__ == "__main__":
    r = {"meta": meta, "fyll": fyll, "kolla": kolla}[sys.argv[1]](); sys.exit(r is False)
