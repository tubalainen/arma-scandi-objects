"""Hur tungt är varje objekt? Räknar delar, trianglar och delmodeller genom hela prefaben, med möbler, utan Workbench.

    python tools\\prestanda\\tyngd.py            skriver prestanda\\tyngd.md
Vanillas motsvarigheter (JAMFOR) räknas på samma sätt. Dörrar och annat som spelet sätter dit med skript syns inte här.
"""
from __future__ import annotations

import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools/gm"), str(ROOT / "tools/objektlista"), str(ROOT.parent / "workbench-api-baseline/tools")]
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import gen_objektlista as G  # noqa: E402
import gor_e  # noqa: E402
import xob  # noqa: E402


@lru_cache(None)
def modell(rel):
    b = G.data(rel)
    return xob.lods(b) if b else []


def rakna(rel):
    """-> dict(delar, tri0, tri_sist, delmodeller, ljus, tunga Counter) för prefaben med alla barn"""
    r = dict(delar=0, tri0=0, sist=0, del0=0, ljus=0, tunga=Counter(), antal=Counter())

    def ga(n):
        r["delar"] += 1
        k = n["klass"] or ""
        r["ljus"] += "Light" in k
        o = n["komp"].get("MeshObject", {}).get("Object", "").partition("}")[2]
        L = modell(o) if o else []
        if L:
            r["tri0"] += L[0][0]
            r["sist"] += L[-1][0]
            r["del0"] += L[0][2]
            r["tunga"][Path(o).stem] += L[0][0]
            r["antal"][Path(o).stem] += 1
        for b in n["barn"]:
            ga(b)
    ga(gor_e.las(rel))
    return r


if __name__ == "__main__":
    for a in sys.argv[1:]:
        r = rakna(a)
        print(a, {k: v for k, v in r.items() if k not in ("tunga", "antal")}, [(n, t, r["antal"][n]) for n, t in r["tunga"].most_common(8)])
