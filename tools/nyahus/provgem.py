"""Gemensam provplan för hustyper med flera hus: bilder dag och natt, dörrar, gångvägar genom varje dörr, flytt och rivning. Kamerorna är samma som i Blenderbilderna."""
import ast, importlib, json, re
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; T = HERE.parents[1] / ".tmp/nyahus"


def vy(o, d, t=2300): return [x for n, (a, b) in d.items() for x in (f"{t} kam {o} {a} {b}", f"500 bild {n}")]


def kameror(hus):
    """-> (ute, inne): {vy: (från, till)} i husets koordinater, ur hela.py och plan.py."""
    t = (HERE / hus / "hela.py").read_text(encoding="utf-8"); m = re.search(r"^KAM = (\{\".*?\})$", t, re.S | re.M); f = lambda q: f"{q[0]:g} {q[2]:g} {q[1]:g}"
    ute = {k: (f(v[0]), f(v[1])) for k, v in (ast.literal_eval(m[1]) if m else {}).items() if k != "gata"}; inne = {}
    try: P = importlib.import_module("plan")
    except ModuleNotFoundError: return ute, inne
    for k, v in P.KAM.items(): (inne if "_i_" in k else ute)[k] = (f(v[0]), f(v[1]))
    return ute, inne


def dorrar(stam):
    """Rakt genom varje dörr, 1,1 m åt vardera hållet, i golvhöjd: [(namn@höjd, väg)]"""
    ut = []
    for i, o in enumerate(json.loads((T / f"s_{stam}.json").read_text())):
        n = (o.get("ref") or "").split("/")[-1][:-3]
        if not (n.startswith("DoorSet") or n.startswith("Door_") and o["vag"].count("/") == 1) or not o.get("npz"): continue                 # dörrar med karm och lösa dörrblad direkt i huset
        P = np.load(o["npz"])["P"]; R, p = np.array(o["R"]), np.array(o["p"]); m = (P.min(0) + P.max(0)) / 2; c = p + R @ m; ax = R @ np.array([0, 0, 1.] if np.ptp(P[:, 0]) > np.ptp(P[:, 2]) else [1., 0, 0]); y = (p + R @ np.array([m[0], P[:, 1].min(), m[2]]))[1]
        a, b = c - ax * 1.1, c + ax * 1.1; ut.append((f"{n[n.index("_") + 1:][:18]}_{i}@{y + .08:.2f}", f"{a[0]:.2f} {a[2]:.2f} {c[0]:.2f} {c[2]:.2f} {b[0]:.2f} {b[2]:.2f}"))
    return ut


def gor(hus, HUS, radie, extra={}, vanilj={}, avst=None):
    """HUS: {bokstav: (objekt, spelets scen)} -> (PLATS, plan)"""
    globals()["HUS"] = HUS; ute, inne = kameror(hus); vin = [205, 120, 300, 30]
    PL = {"ute": [f"{k}0 {o} 0.5 {vin[i % 4]} {radie}" for i, (k, (o, _)) in enumerate(HUS.items())] + [f"w{i} v_{n} 0.5 205 {radie}" for i, n in enumerate(vanilj)], "flytt": [f"{k}0 {o} 0.5 120 {radie}" for k, (o, _) in list(HUS.items())[:1]], "riv": [f"{k}0 {o} 0.5 205 {radie}" for k, (o, _) in HUS.items()]}
    PL["hall"] = [r for r in PL["ute"] if r[1] == "0"]                                                       # samma platser, kameran på flera avstånd
    av = lambda D, k: {n: v for n, v in D.items() if n[0] == k}; fram = {k: next(v for n, v in ute.items() if n == f"{k}_fram") for k in HUS}; bak = {k: ute.get(f"{k}_bak", fram[k]) for k in HUS}

    nara = lambda v: ((lambda a, b: (" ".join(f"{x:.2f}" for x in (b[0] + (a[0] - b[0]) * .5, 2.2, b[2] + (a[2] - b[2]) * .5)), f"{b[0]:.2f} .6 {b[2]:.2f}"))(*[[float(x) for x in q.split()] for q in v]))          # ruinen på nära håll

    def plan(steg):
        L = []
        if steg == "ute":
            for k in HUS:
                q = f"{k}0"; L += vy(q, {f"varm_{k}": fram[k]}, 6000) + vy(q, {"u_" + n: v for n, v in av(ute, k).items()}) + [f"300 dorrar {q} stangd -9"] + vy(q, {"i_" + n: v for n, v in av(inne, k).items()}) + [f"3500 dorrar {q} oppnar 1", f"300 dorrar {q} oppen -9"]
                L += [f"200 gang {q} {n} {p}" for n, p in dorrar(HUS[k][1]) + extra.get(k, [])] + vy(q, {f"o_{k}_fram": fram[k], f"o_{k}_bak": bak[k]})
            for i, (n, k) in enumerate(vanilj.items()): L += vy(f"w{i}", {f"v_{n}": fram[k[1]]}, 5000)
            L += ["13000 tid 23"]
            for k in HUS: L += vy(f"{k}0", {f"n_{k}_fram": fram[k], **{"n_" + n: v for n, v in list(av(inne, k).items())[:3]}, **{"n_" + n: v for n, v in av(ute, k).items() if n.endswith("_skylt")}}, 3500)
            return L
        if steg == "hall":
            for k in HUS:
                a, b = ([float(x) for x in q.split()] for q in fram[k]); l = ((a[0] - b[0]) ** 2 + (a[2] - b[2]) ** 2) ** .5
                for d in (12, 30, 60, 110, 200, 350): L += vy(f"{k}0", {f"h_{k}_{d}": (f"{b[0] + (a[0] - b[0]) / l * d:.2f} {2 + d * .06:.2f} {b[2] + (a[2] - b[2]) / l * d:.2f}", f"{b[0]:.2f} {b[1]:.2f} {b[2]:.2f}")}, 2500)
            return L
        if steg == "flytt":
            k = next(iter(HUS)); return [f"4000 flytta {k}0 9 -7 35"] + vy(f"{k}0", {"l_flytt": fram[k], **{f"l_flytt_in{i}": v for i, v in enumerate(list(av(inne, k).values())[:2])}}, 5000)
        for k in HUS: L += vy(f"{k}0", {f"r_{k}_fore": fram[k]}, 5000) + [f"300 kvar {k}0 fore", f"300 riv {k}0"] + [f"6000 bild r_{k}_strax", f"14000 bild r_{k}_efter"] + [f"300 kvar {k}0 rivet"] + vy(f"{k}0", {f"r_{k}_bak": bak[k], f"r_{k}_nara": nara(fram[k])})
        return L
    return PL, plan, {n: v[0] for n, v in vanilj.items()}
