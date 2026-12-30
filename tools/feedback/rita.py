r"""Snabba kontrollbilder av prefabs och hus utan Workbench: rätt form och läge, materialens medelfärg i stället för textur.
    python tools\feedback\rita.py <ut.png> <hus eller prefabväg> kamera=x,y,z mot=x,y,z [fov=60] [tak=y] [bild=1200x800]     tak: visa bara det under höjden y
    python tools\feedback\rita.py <ut.png> rad <prefabnamn> <prefabnamn> ...      prefabs i rad, framifrån snett"""
import json, re, subprocess, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(HERE), str(ROOT / "tools/vaggsaker"), str(ROOT / "tools/ljus")]
import spelfil as S, xobgeo as X  # noqa: E402
BL = next(p for p in ROOT.parents if (p / ".tmp/blender").exists()) / ".tmp/blender/blender-4.5.18-windows-x64/blender.exe"
TMP = ROOT / ".tmp/fb/rita"


@lru_cache(None)
def farg(emat):
    t = S.text(emat); led = [t]; r = emat
    for _ in range(5):
        m = re.match(r'\s*\w+ : "\{\w+\}([^"]+)"', led[-1])
        if not m:
            break
        led.append(S.text(m[1]))
    if re.search(r"glass", emat, re.I):
        return (.45, .55, .6)
    c = next((np.array([float(v) for v in m[1].split()[:3]]) for q in led if (m := re.search(r"^ Color(?:_1)? ([\d. ]+)", q, re.M))), np.ones(3)); b = None
    for q in led:
        m = re.search(r'^ BCR(?:Map|_1)? "\{\w+\}([^"]+)"', q, re.M)
        if m:
            try:
                import dampa; b = dampa.medel(m[1])
            except Exception:
                b = None
            break
    v = c * (b if b is not None else .6); return tuple(float(x) for x in np.clip(v, 0, 1))


def emats(b):
    return [x.decode("latin1").split("}")[1] for x in re.findall(rb"\{[0-9A-F]{16}\}[^\0]+?\.emat", X.block(b, b"HEAD"))]


@lru_cache(None)
def modell(xob, lod=0):
    b = S.las(xob)
    if not b:
        return []
    nm = {e.rsplit("/", 1)[-1][:-5]: e for e in emats(b)}
    for l in range(lod, X.antal(b)):
        try:
            return [(farg(nm[m]) if m in nm else (.5, .5, .5), p.astype(float), t.astype(int)) for m, p, t in X.geo(b, l)]
        except Exception:
            continue
    return []


def rita(ut, delar, kam, mot, fov=60, tak=None, bild=(1200, 800), lod=0):
    """delar: [(xob, R, t, s)]"""
    TMP.mkdir(parents=True, exist_ok=True); fargs, F, P, C, n = {}, [], [], [], 0
    for xob, R, t, s in delar:
        for c, p, tr in modell(xob, lod):
            q = (p * s) @ np.asarray(R).T + t
            if tak is not None:
                tr = tr[q[tr][:, :, 1].min(1) < tak]
            if len(tr):
                P.append(q); F.append(tr + n); C.append(np.full(len(tr), fargs.setdefault(c, len(fargs)))); n += len(q)
    npz = TMP / (Path(ut).stem + ".npz"); np.savez(npz, p=np.concatenate(P)[:, [0, 2, 1]], f=np.concatenate(F), c=np.concatenate(C), farg=np.array(list(fargs)))
    (TMP / (Path(ut).stem + ".json")).write_text(json.dumps(dict(npz=str(npz), ut=str(Path(ut).resolve()), kam=kam, mot=mot, fov=fov, bild=bild)))
    r = subprocess.run([str(BL), "-b", "--factory-startup", "--python", str(HERE / "rita_bl.py"), "--", str(TMP / (Path(ut).stem + ".json"))], capture_output=True, text=True, errors="replace")
    if not Path(ut).exists():
        print(r.stdout[-1500:], r.stderr[-1500:])


def prefab(rel):
    import platt as PL; return [(x["xob"], x["R"], x["t"], x["s"]) for x in PL.delar(rel) if x["xob"]]


def hitta(n):
    if n.endswith(".et"):
        return n
    a = [r for r in list(S.index()) + [f.relative_to(S.MOD).as_posix() for f in (S.MOD / "Prefabs").rglob("*.et")] if r.endswith("/" + n + ".et")]; return a[0]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); o = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a); arg = [a for a in sys.argv[2:] if "=" not in a]; v3 = lambda s: [float(q) for q in s.split(",")]
    if arg[0] == "rad":
        d, x = [], 0.0
        for n in arg[1:]:
            r = hitta(n); q = S.modell(r); g = S.granser(q); x -= g[0]; d.append((q, np.eye(3), np.array([x, 0, 0]), 1.0)); print(n, g); x += g[3] + .3
        b = o.get("fran", "fram"); w = x + .4; z = {"fram": 1, "bak": -1}[b]; rita(sys.argv[1], d, [x / 2 + z * w * .25, 1.3, z * (w * .8 + 1)], [x / 2, .5, 0], 50, bild=(1400, 700))
    else:
        rita(sys.argv[1], prefab(hitta(arg[0])), v3(o["kamera"]), v3(o["mot"]), float(o.get("fov", 60)), float(o["tak"]) if "tak" in o else None, tuple(map(int, o.get("bild", "1200x800").split("x"))), int(o.get("lod", 0)))
