"""Provplan för hus med egen stomme (mansard och enplan): som provgem.py, men kameror, dörrar och gångprov räknas ur husets plan.py i stället för ur spelets hus."""
import ast, re
from pathlib import Path
import numpy as np
import plan as P
import provgem
HERE = Path(__file__).resolve().parent


def gor(hus, farger, radie, start, rum_y, fard=()):
    """farger: {bokstav: objektets namn}; insidan fotas i det första. start = (x, z) där gångprovet börjar. rum_y: lägsta golvhöjd per våning."""
    f = lambda q: f"{q[0]:g} {q[2]:g} {q[1]:g}"; forst = next(iter(farger))
    U = ast.literal_eval(re.search(r"^U_ = (\{.*?\})$", (HERE / hus / "hela.py").read_text(encoding="utf-8"), re.S | re.M)[1]); U = {n: v for n, v in U.items() if not n.startswith("ruin")}
    ute = {f"{k}_{n}": (f(v[0]), f(v[1])) for k in farger for n, v in U.items() if k == forst or n in ("fram", "bak")}; inne = {f"{forst}_{n[2:]}": (f(v[0]), f(v[1])) for n, v in P.KAM.items()}
    D = []
    for i, d in enumerate(P.IN):                                                                     # rakt genom varje innerdörr
        ax, c, m = d[:3]; y = d[3] if len(d) == 4 else P.F0; a = [(c + q, m) for q in (-.85, 0, .85)] if ax == "x" else [(m, c + q) for q in (-.85, 0, .85)]; D.append((f"inne{i}@{y + .03:.2f}", " ".join(f"{x:.2f} {z:.2f}" for x, z in a)))
    provgem.kameror = lambda h: (ute, inne); provgem.dorrar = lambda scen: D if scen == "forst" else []
    HUS = {k: (n, "forst" if k == forst else "annan") for k, n in farger.items()}; PL, plan, _ = provgem.gor(hus, HUS, radie, extra={forst: list(fard)})
    n = farger[forst]; PL["ga"] = [f"g0 {n} 0.5 205 {radie}"]; x, z = start; b = max(P.BX, P.NZ) + 5
    return PL, lambda s: [f"3500 dorrar g0 oppnar 1", f"2500 ga g0 {x} {P.F0 + .1:.2f} {z} {-b} {-b} {b} {b}"] if s == "ga" else plan(s), {}


def rum(prov, prof):
    """Gångprovets facit: hur stor del av varje rums fria golv som nås, och om man kommer ut."""
    A = np.array([[float(x) for x in l.split()] for l in (prof / "ga_g0.txt").read_text().splitlines()]); fel = 0
    for n, (x0, x1, z0, z1, y, *_) in P.RUM.items():
        k = ((A[:, 0] > x0) & (A[:, 0] < x1) & (A[:, 2] > z0) & (A[:, 2] < z1) & (abs(A[:, 1] - y) < .35)).sum() * .0625; yta = (x1 - x0) * (z1 - z0); print(f"RUM {n}: {k:.1f} av {yta:.1f} m2", "" if k > .7 else "NÅS INTE"); fel += k <= .7
    ute = ((abs(A[:, 0]) > P.BX + .5) | (abs(A[:, 2]) > P.NZ + .5)).sum(); print("UTE", ute, "rutor", "" if ute > 50 else "KOMMER INTE UT"); return not fel and ute > 50
