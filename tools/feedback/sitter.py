r"""Sitter allt på väggen och står allt på golvet? Utan Workbench, på riktiga trianglar (ägarens regler 2027-01-01, se NOTES.md "Stående regel").
    python tools\feedback\sitter.py <hus>[,hus] [alla]        alla: även spelets egna saker i spelets egna hus
GOLV   undersidan (ben för ben) mot ytan under: svävar, eller står halvvägs utanför
VÄGG   baksidan mot väggen i ett rutnät: på en list, utanför kanten, svävar, sitter bakom väggytan
SKYMD  synlig yta rakt framifrån (5 cm till 1 m) skyms av något som står framför
FÖNSTER  hög sak framför ett fönster"""
import re, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / "tools/vaggsaker"), str(HERE), str(ROOT / "tools/skola")]
import platt as P, krock as K  # noqa: E402,E401
INTE = re.compile(r"Glass_|^(Lamp|Light)|Slitage|Dorrslit|Door|Win|Curtain|Gardin|Debris|Decal|Stairs|Railing|Roof|Chimney|Gutter|Wire|Cable|Ladder|Vent|Pipe|Tak|Snoras|Innertak|Golv|Yttervagg|Fasad|Mossa|Toilet|ShowerDrain|ToolRack_01_tool|Guitar")
NER = []                                                            # (sak, hur långt ned till ytan, vad som är under)
LUFT = []                                                           # (sak, vektor fram till väggen i husets koordinater, andel med vägg bakom, tunn): läses av tillvagg.py
TUNN = .075                                                         # så grunt är ett föremål som räknas som väggsak


def stralar(o, r, T, I, langd):
    """Närmaste träff för varje stråle: (avstånd, delnummer), inf utan träff"""
    ut = np.full(len(o), np.inf); nr = np.full(len(o), -1)
    if not len(T): return ut, nr
    e1, e2, v0 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], T[:, 0]
    for i in range(len(o)):
        p = np.cross(r[i], e2); d = (e1 * p).sum(1)
        with np.errstate(all="ignore"):
            w = o[i] - v0; u = (w * p).sum(1) / d; q = np.cross(w, e1); v = (q @ r[i]) / d; t = (e2 * q).sum(1) / d
            k = (np.abs(d) > 1e-12) & (u >= -1e-5) & (v >= -1e-5) & (u + v <= 1.00001) & (t >= 0) & (t <= langd)
        if k.any(): j = np.flatnonzero(k)[np.argmin(t[k])]; ut[i], nr[i] = t[j], I[j]
    return ut, nr


def kring(L, x, m):
    T, I = [], []
    for i, y in enumerate(L):
        if y is x or (y["lo"] > x["hi"] + m).any() or (y["hi"] < x["lo"] - m).any(): continue
        t = y["T"]; y["a"] = y["a"] if "a" in y else t.min(1); y["b"] = y["b"] if "b" in y else t.max(1); k = ((y["a"] <= x["hi"] + m) & (y["b"] >= x["lo"] - m)).all(1); T.append(t[k]); I.append(np.full(k.sum(), i))
    return (np.concatenate(T), np.concatenate(I)) if T else (np.zeros((0, 3, 3)), np.zeros(0, int))


def ben(x):
    """Punkter på undersidan, en per 6 cm-ruta: [(x, y, z)]"""
    p = x["T"].reshape(-1, 3); p = p[p[:, 1] < x["lo"][1] + .02]; c = np.round(p[:, [0, 2]] / .06).astype(int); _, k = np.unique(c, axis=0, return_index=True); return p[k]


def prova(hus, alla=False, bara=""):
    L = K.saker(hus); fel = []; N = K.nyckel() if hus.startswith("SO_Skola") else None                                  # i skolan är resten av inredningen spelets egen kasern
    forled = {}                                                                                                        # spelets egna ID:n i ett hus delar början, våra är slumpade
    for x in L:
        for v in set(x["vag"]): forled.setdefault(str(v)[:6], set()).add(v)
    for x in L: x["spelets"] = len(x["vag"]) > 1 and len(forled[str(x["vag"][1])[:6]]) > 2 and not x["namn"].startswith("SO_")
    for x in L: x["eget"] = not N or any(v in N for v in x["vag"]) or x["namn"].startswith("SO_")
    eget = lambda x: (alla or not x["spelets"]) and (alla or x["furn"] and x["eget"] or x["namn"].startswith("SO_") or any("SO_" in v for v in x["vag"])) and x["namn"] != "huset" and not INTE.search(x["namn"]) and not x["namn"].startswith("SO_Skola_Text")
    for x in L:
        if not eget(x) or (bara and not re.search(bara, x["namn"])): continue
        dim = np.ptp((x["T"].reshape(-1, 3) - x["t"]) @ x["R"], axis=0); B = ben(x); T, I = kring(L, x, .25); a, b = x["lo"] - .5, x["hi"] + .5
        if abs(x["lo"][1]) < .2: T = np.concatenate([T, [[[a[0], 0, a[2]], [b[0], 0, a[2]], [b[0], 0, b[2]]], [[a[0], 0, a[2]], [b[0], 0, b[2]], [a[0], 0, b[2]]]]]); I = np.r_[I, 0, 0]              # marken utanför huset
        o = B + (0, .03, 0); d, nr = stralar(o, np.tile((0., -1., 0.), (len(o), 1)), T, I, .28); gap = d - .03; stod = np.isfinite(gap)
        star = stod.any() and gap[stod].min() < .012
        lod = dim.min() < TUNN and abs(x["R"][1, int(np.argmin(dim))]) < .5                                            # tunn och står på högkant
        if star:
            n = B[:, [0, 2]]; bredd = np.ptp(n, 0).max() if len(n) else 0
            if bredd > .15 and not lod:
                ute = ~stod | (gap > .03)
                if ute.mean() > .30: fel.append(("GOLV utanför", x["namn"], f"{ute.mean():.0%} av undersidan saknar stöd", x["t"].round(2).tolist()))
            continue
        # inte på något: då ska den sitta mot en vägg eller i taket
        q = (x["T"].reshape(-1, 3) - x["t"]) @ x["R"]; lo, hi = q.min(0), q.max(0); bast = None
        for ax in ((int(np.argmin(dim)),) if lod else [a for a in range(3) if abs(x["R"][1, a]) < .5]):
            n = x["R"][:, ax]; andra = [a for a in range(3) if a != ax]
            for s in (1, -1):
                G = []
                for a in np.linspace(.01, .99, 9):
                    for b in np.linspace(.01, .99, 9):
                        p = np.zeros(3); p[andra[0]] = lo[andra[0]] + a * (hi - lo)[andra[0]]; p[andra[1]] = lo[andra[1]] + b * (hi - lo)[andra[1]]; p[ax] = lo[ax] if s > 0 else hi[ax]; G.append(x["R"] @ p + x["t"])
                G = np.array(G); d, nr = stralar(G + n * s * .06, np.tile(-n * s, (len(G), 1)), T, I, .30); g = d - .06; k = np.isfinite(g); v = (k.mean() < .5, round(float(np.median(np.abs(g[k]))), 2) if k.any() else 9, s < 0, ax)
                if bast is None or v < bast[0]: bast = v, g, nr, s, G, ax, n
        _, g, nr, s, G, ax, n = bast; g = np.where([j >= 0 and len(x["vag"]) > 2 and L[j]["vag"][:3] == x["vag"][:3] for j in nr], 0., g); ok = np.isfinite(g); tak, _ = stralar(np.array([[(x["lo"][0] + x["hi"][0]) / 2, x["hi"][1] - .01, (x["lo"][2] + x["hi"][2]) / 2]]), np.array([[0., 1., 0.]]), T, I, .2)
        minst = g[ok].min() if ok.any() else np.inf; lage = x["t"].round(2).tolist()
        if np.isfinite(tak[0]) and minst > .03 and not (lod and ok.mean() > .5): continue                                                                # hänger i taket
        if stod.mean() > .3 and .012 <= gap[stod].min() < .20 and not lod: NER.append((x, float(gap[stod].min()), L[int(nr_(B, T, I))]["namn"], float(minst)))
        if stod.any(): under = f", {gap[stod].min() * 100:.1f} cm över {L[int(nr_(B, T, I))]['namn'] if len(T) else '?'}"
        else: under = ""
        if minst > .02: fel.append(("SVÄVAR", x["namn"], ("ingen vägg bakom" if not ok.any() else f"{minst * 100:.1f} cm från väggen") + under, lage)); LUFT.append((x, -n * s * minst, float(ok.mean()), lod)); continue
        if lod or dim[ax] < .5:
            if (~ok | (g > .05)).mean() > .08: fel.append(("VÄGG utanför kanten", x["namn"], f"{(~ok | (g > .05)).mean():.0%} utan vägg bakom", lage))
            elif (g[ok] < -.012).mean() > .05: fel.append(("VÄGG i något", x["namn"], f"{(g[ok] < -.012).mean():.0%} bakom " + ", ".join(sorted({L[j]['namn'] for j in nr[ok][g[ok] < -.012]})), lage))
            elif g[ok].max() - g[ok].min() > .015 or any("Door" in L[j]["namn"] for j in nr[ok]): fel.append(("VÄGG på kant", x["namn"], f"ytan bakom skiljer {(g[ok].max() - g[ok].min()) * 100:.1f} cm: " + ", ".join(sorted({L[j]['namn'] for j in nr[ok]})), lage))
        if lod:                                                                                                          # skymd rakt framifrån
            T2, I2 = kring(L, x, .55); F = G + n * s * (dim[ax] + .012); d, j = stralar(F, np.tile(n * s, (len(F), 1)), T2, I2, .5); h = np.isfinite(d)
            if h.mean() > .12: fel.append(("SKYMD", x["namn"], f"{h.mean():.0%} bakom " + ", ".join(sorted({L[i]['namn'] for i in j[h]})), lage))
    F = [x for x in L if re.search(r"^Win_", x["namn"])]
    for x in L:
        if not eget(x) or np.ptp(x["T"].reshape(-1, 3)[:, 1]) < .9: continue
        for y in F:
            a, b = np.maximum(x["lo"] - .5, y["lo"]), np.minimum(x["hi"] + .5, y["hi"]); v = int(np.argmin((y["hi"] - y["lo"])[[0, 2]])) * 2; h = 2 - v
            lo, hi = max(x["lo"][h], y["lo"][h]), min(x["hi"][h], y["hi"][h]); up = min(x["hi"][1], y["hi"][1]) - max(x["lo"][1], y["lo"][1])
            if (b > a).all() and hi - lo > .2 and up > .3: fel.append(("FÖNSTER", x["namn"], f"skymmer {hi - lo:.1f} x {up:.1f} m av {y['namn']}", x["t"].round(2).tolist())); break
    return fel


def nr_(B, T, I):
    d, nr = stralar(B + (0, .03, 0), np.tile((0., -1., 0.), (len(B), 1)), T, I, .28); return nr[int(np.argmin(d))]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); tot = 0
    for h in sys.argv[1].split(","):
        f = prova(h, "alla" in sys.argv, next((a[5:] for a in sys.argv if a.startswith("bara=")), "")); tot += len(f); print("==", h, len(f), flush=True)
        for r in sorted(f, key=lambda r: (r[0], r[1], r[3][1])): print("  ", *r, sep=" | ")
    raise SystemExit(bool(tot))
