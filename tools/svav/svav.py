r"""Letar svävande föremål i möbelfilerna, utan Workbench.

Mått per delmodell läses ur .xob (LOD0). Höbalarnas hela låda räknar in lösa strån (0,36 m under origo), så staplar
som bygger på den svävar. Här används den största delmodellens tillförlitliga kropp i stället: den delmodell som har flest trianglar per
volym är okänd, så vi tar den HÖGSTA underkanten bland delmodeller som täcker minst 60 % av fotytan.
    python tools\svav\svav.py <möbelfil.et> [min lucka i m]
"""
import json, math, re, struct, sys
from functools import lru_cache
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MOD = ROOT / "mod/SkandinaviskaObjekt"
sys.path[:0] = [str(ROOT / "tools/hallar"), str(ROOT / "tools/prestanda")]
import matt  # noqa: E402
from xob import DEL  # noqa: E402


def fil(p):
    q = MOD / p
    return q if q.exists() else matt.get(p)


def modell(p, djup=0):
    f = fil(p)
    if not f or djup > 7:
        return None
    t = f.read_text(encoding="utf-8-sig", errors="replace")
    m = re.search(r'MeshObject "[^"]*" \{[^}]*?Object "\{[0-9A-F]+\}([^"]+\.xob)"', t, re.S)
    if m:
        return m[1]
    m = re.match(r'\s*\w+ : "\{[0-9A-F]+\}([^"]+)"', t)
    return modell(m[1], djup + 1) if m else None


@lru_cache(None)
def delar(p):
    """[(x0,y0,z0,x1,y1,z1)] för delmodellerna i LOD0"""
    x = modell(p)
    f = x and fil(x)
    if not f:
        return []
    b = f.read_bytes()
    i = b.find(b"HEAD")
    n = struct.unpack(">I", b[i + 4:i + 8])[0]
    s = b[i + 8:i + 8 + n].split(b"LZO4")
    if len(s) < 2:
        return []
    ut = []
    for m in DEL.finditer(s[1]):
        if m.start() >= 24:
            v = struct.unpack("<6f", s[1][m.start() - 24:m.start()])
            if all(abs(q) < 200 for q in v) and all(v[k] <= v[k + 3] for k in range(3)):
                ut.append(v)
    return ut


@lru_cache(None)
def kropp(p):
    d = delar(p)
    if not d:
        return None
    a = lambda v: (v[3] - v[0]) * (v[5] - v[2])   # noqa: E731
    st = max(map(a, d))
    s = [v for v in d if a(v) >= 0.35 * st]
    return min(v[0] for v in s), max(v[1] for v in s) if "Hay" in p else min(v[1] for v in d), min(v[2] for v in s), max(v[3] for v in s), \
        min(v[4] for v in s) if "Hay" in p else max(v[4] for v in d), max(v[5] for v in s)


def poster(f):
    t = Path(f).read_text(encoding="utf-8-sig")
    rad = t.splitlines()
    stack, ut = [], []
    for l in rad:
        s = l.strip()
        if s.endswith("{"):
            m = re.search(r': "\{\w+\}([^"]+\.et)"', s)
            grp = s.startswith("$grp")
            ref = m[1] if m else (stack[-1]["ref"] if s == "{" and stack and stack[-1]["grp"] else None)
            stack.append({"ref": ref, "grp": grp, "pos": None, "ang": (0, 0, 0), "sc": 1.0, "djup": len(stack)})
        elif s == "}" and stack:
            e = stack.pop()
            if e["ref"] and e["pos"] and not e["grp"]:
                ut.append(e)
        elif stack and s.startswith("coords "):
            stack[-1]["pos"] = tuple(map(float, s.split()[1:4]))
        elif stack and s.startswith("angles "):
            stack[-1]["ang"] = tuple(map(float, s.split()[1:4]))
        elif stack and s.startswith("scale "):
            stack[-1]["sc"] = float(s.split()[1])
    return ut


def lada(e):
    k = kropp(e["ref"])
    if not k:
        return None
    y, sc = math.radians(e["ang"][1]), e["sc"]
    xs, zs = [], []
    for a in (k[0], k[3]):
        for c in (k[2], k[5]):
            xs.append(a * math.cos(y) + c * math.sin(y)); zs.append(-a * math.sin(y) + c * math.cos(y))
    p = e["pos"]
    return p[0] + min(xs) * sc, p[1] + k[1] * sc, p[2] + min(zs) * sc, p[0] + max(xs) * sc, p[1] + k[4] * sc, p[2] + max(zs) * sc


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    grans = float(sys.argv[2]) if len(sys.argv) > 2 else 0.03
    es = [(e, lada(e)) for e in poster(sys.argv[1])]
    for e, b in es:
        if not b:
            print("OKÄNT MÅTT", Path(e["ref"]).stem, e["pos"]); continue
        tops = [(c[4], Path(o["ref"]).stem) for o, c in es if c and o is not e and c[4] <= b[1] + 0.25
                and min(b[3], c[3]) - max(b[0], c[0]) > 0.02 and min(b[5], c[5]) - max(b[2], c[2]) > 0.02]
        t = max(tops, default=(None, "-"))
        lucka = b[1] - t[0] if t[0] is not None else None
        print(f"{Path(e['ref']).stem:34s} pos {e['pos']} y {b[1]:.3f}..{b[4]:.3f} x {b[0]:.2f}..{b[3]:.2f} z {b[2]:.2f}..{b[5]:.2f} under: {t[1]} {'' if lucka is None else f'lucka {lucka:+.3f}'}")


if __name__ == "__main__":
    main()
