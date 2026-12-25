r"""Dubbla Hierarchy-komponenter, utan Workbench: "component Hierarchy cannot be combined with component Hierarchy".

    python tools\speltest\hierarchy.py
Prefabs: ett barn (eller prefaben själv) lägger till en Hierarchy med annan GUID än den som redan finns i baskedjan.
Loggar: den nyaste console.log i varje arbetsmapp under .tmp och .wbb.
"""
import re, sys
from collections import Counter
from functools import lru_cache
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/utstallning"), str(ROOT / "tools/objektlista")]
import gen_objektlista as G  # noqa: E402
from utstallning import block  # noqa: E402

MOD, TEXT = ROOT / "mod/SkandinaviskaObjekt", "Hierarchy cannot be combined with component Hierarchy"
REF = re.compile(r'"\{[0-9A-F]{16}\}([^"]+\.et)"')


def egen(sub):
    """GUID för Hierarchy direkt i blockets components."""
    for rub, s in sub or []:
        if rub == "components":
            return {m[1] for r, _ in s or [] if (m := re.match(r'Hierarchy "(\{[0-9A-F]{16}\})"', r))}
    return set()


@lru_cache(None)
def las(rel):
    b = G.data(rel)
    return block(b.decode("utf-8-sig", "replace").splitlines(), 0)[0] if b else []


@lru_cache(None)
def kedja(rel):
    """GUID för alla Hierarchy i prefaben och dess baser."""
    ut = set()
    for rub, sub in las(rel):
        ut |= egen(sub) | (kedja(m[1]) if (m := REF.search(rub)) else set())
    return frozenset(ut)


def prefabs():
    """{prefab: Counter(barnprefab)} med dubbel Hierarchy."""
    fel = {}

    def ga(sub, rub, fil):
        m = REF.search(rub)
        if m and egen(sub) and egen(sub) - kedja(m[1]) and kedja(m[1]):
            fel.setdefault(fil, Counter())[m[1]] += 1
        for r, s in sub or []:
            if s:
                ga(s, r, fil)
    for f in sorted((MOD / "Prefabs").rglob("*.et")):
        rel = f.relative_to(MOD).as_posix()
        for rub, sub in las(rel):
            ga(sub, rub, rel)
    return fel


def loggar():
    """[(logg, antal, Counter(prefabs nära felet))] för den nyaste loggen i varje mapp."""
    ut = []
    for d in [*ROOT.glob(".tmp/**/logs"), *ROOT.glob(".wbb/**/logs")]:
        senast = sorted(d.glob("logs_*/console.log"))[-1:]
        for f in senast:
            r = f.read_text(encoding="utf-8", errors="replace").splitlines()
            tr = [i for i, x in enumerate(r) if TEXT in x and "SCRIPT" not in x]
            if tr:
                nara = Counter(p for i in tr for p in {q for x in r[max(0, i - 3):i + 4] for q in re.findall(r"\}(Prefabs/[^\"]+\.et)", x)})
                ut.append((f.relative_to(ROOT).as_posix(), len(tr), nara))
    return ut


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = prefabs()
    for f, c in p.items():
        print("PREFAB", f, "|", ", ".join(f"{n} x {Path(k).stem}" for k, n in c.items()))
    for f, n, c in loggar():
        print("LOGG", n, f, "|", ", ".join(f"{k} ({v})" for k, v in c.most_common(5)))
    print(f"{len(p)} prefabs med dubbel Hierarchy av {len(list((MOD / 'Prefabs').rglob('*.et')))}")
    sys.exit(1 if p else 0)
