r"""Mäter samma sorts fel i alla hus, utan Workbench (ärende 53). Kräver spelets filer.
    python tools\feedback\matt_alla.py [stolar] [handfat] [affischer] [mjukt] [hus=A,B]"""
import sys
from functools import lru_cache
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(HERE), str(ROOT / "tools/vaggsaker")]
import platt as P, spelfil as S, xobgeo as X  # noqa: E402
EXTRA = ["SO_Forskola_01"]
STOL = ("Chair", "Stool", "Bench_", "Armchair", "Pew")
BORD = ("Table", "Desk", "SO_Polis_Forhorsbord", "bord", "Bord")


@lru_cache(None)
def mesh(xob):
    """(punkter, trianglar) för LOD0 i modellens koordinater"""
    b = S.las(xob)
    if not b:
        return None
    try:
        g = X.geo(b, 0)
    except Exception:
        return None
    ps, ts, n = [], [], 0
    for _, p, t in g:
        ps.append(p); ts.append(t.astype(int) + n); n += len(p)
    return np.concatenate(ps).astype(float), np.concatenate(ts)


def namn(x):
    return x["arv"].rsplit("/", 1)[-1][:-3]


@lru_cache(None)
def hus(h):
    return P.delar(P.rel(h))


@lru_cache(None)
def varld(h):
    """Alla trianglar i huset i husets koordinater, (Nx3x3, delnummer)"""
    T, I = [], []
    for i, x in enumerate(hus(h)):
        m = x["xob"] and mesh(x["xob"])
        if m and len(m[1]):
            q = (m[0] * x["s"]) @ x["R"].T + x["t"]; T.append(q[m[1]]); I.append(np.full(len(m[1]), i))
    return (np.concatenate(T), np.concatenate(I)) if T else (np.zeros((0, 3, 3)), np.zeros(0, int))


def golv(h, x, z, y, ej=(), upp=False):
    """Höjden på närmaste yta under (x, y, z) som är någorlunda vågrät, utan delarna i ej. upp=True: närmaste ovanför."""
    T, I = varld(h); a, b, c = T[:, 0], T[:, 1], T[:, 2]
    n = (b[:, 0] - a[:, 0]) * (c[:, 2] - a[:, 2]) - (b[:, 2] - a[:, 2]) * (c[:, 0] - a[:, 0])
    with np.errstate(all="ignore"):
        u = ((x - a[:, 0]) * (c[:, 2] - a[:, 2]) - (z - a[:, 2]) * (c[:, 0] - a[:, 0])) / n
        v = ((b[:, 0] - a[:, 0]) * (z - a[:, 2]) - (b[:, 2] - a[:, 2]) * (x - a[:, 0])) / n
        yy = a[:, 1] + u * (b[:, 1] - a[:, 1]) + v * (c[:, 1] - a[:, 1])
    ok = (np.abs(n) > 1e-7) & (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1.0001) & ~np.isin(I, list(ej))
    ok &= (yy >= y) if upp else (yy <= y)
    if not ok.any():
        return None, None
    k = np.flatnonzero(ok); j = k[np.argmin(yy[k])] if upp else k[np.argmax(yy[k])]
    return float(yy[j]), int(I[j])


def straale(h, o, r, ej=(), langst=9.0):
    """Första träffen från o i riktningen r -> (avstånd, delnummer)"""
    T, I = varld(h); o, r = np.asarray(o, float), np.asarray(r, float) / np.linalg.norm(r); e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; p = np.cross(r, e2); d = (e1 * p).sum(1)
    with np.errstate(all="ignore"):
        s = o - T[:, 0]; u = (s * p).sum(1) / d; q = np.cross(s, e1); v = q @ r / d; t = (e2 * q).sum(1) / d
        ok = (np.abs(d) > 1e-10) & (u >= -1e-5) & (v >= -1e-5) & (u + v <= 1.00001) & (t > 1e-4) & (t < langst) & ~np.isin(I, list(ej))
    if not ok.any():
        return None, None
    k = np.flatnonzero(ok); j = k[np.argmin(t[k])]; return float(t[j]), int(I[j])


@lru_cache(None)
def rygg(xob):
    """Riktningen ryggstödet -> framsidan i modellens x, z och hur säker den är"""
    m = mesh(xob)
    if not m:
        return None
    T = m[0][m[1]]; A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); c = T.mean(1); y0, y1 = m[0][:, 1].min(), m[0][:, 1].max()
    o = c[:, 1] > y0 + .68 * (y1 - y0); r = (c[o] * A[o, None]).sum(0) / A[o].sum(); mitt = (m[0].min(0) + m[0].max(0)) / 2; d = mitt - r
    return np.array([d[0], d[2]])


def stolar(h):
    d = hus(h); bord = [(i, x) for i, x in enumerate(d) if x["b"] and any(k in namn(x) for k in BORD) and "Light" not in namn(x) and "Clock" not in namn(x)]
    for i, x in enumerate(d):
        if not x["xob"] or not any(k in namn(x) for k in STOL) or "Table" in namn(x):
            continue
        r = rygg(x["xob"])
        if r is None or np.hypot(*r) < .04:
            continue
        f = x["R"] @ np.array([r[0], 0, r[1]]); f /= np.linalg.norm(f); b = None
        for j, q in bord:
            lo, hi = np.array(q["b"][:3]) * q["s"], np.array(q["b"][3:]) * q["s"]; l = q["R"].T @ (x["t"] - q["t"]); p = np.clip(l, lo, hi)
            if abs(x["t"][1] - q["t"][1]) > .5:
                continue
            a = np.hypot(l[0] - p[0], l[2] - p[2]); v = q["R"] @ (p - l)
            if a < .02:
                v = q["R"] @ ((lo + hi) / 2 - l)
            if a < .9 and (b is None or a < b[0]):
                b = (a, q, v)
        if b:
            v = b[2] * [1, 0, 1]; c = float(v @ f / (np.linalg.norm(v) + 1e-9)); yield i, x, c, b[0], b[1]


def main():
    arg = [a for a in sys.argv[1:] if "=" not in a]; hh = next((a[4:].split(",") for a in sys.argv if a.startswith("hus=")), P.HUS + EXTRA)
    if "stolar" in arg:
        sedda = {}
        for h in hh:
            for x in hus(h):
                if x["xob"] and any(k in namn(x) for k in STOL):
                    sedda[x["xob"]] = rygg(x["xob"])
        for k, v in sorted(sedda.items()):
            print("fram i modellen (x, z)", k.rsplit("/", 1)[-1], None if v is None else np.round(v / max(np.hypot(*v), 1e-9), 2).tolist(), None if v is None else round(float(np.hypot(*v)), 3))
    for h in hh:
        d = hus(h)
        if "stolar" in arg:
            for i, x, c, a, q in stolar(h):
                if c < .5:
                    print(h, "STOL", namn(x), np.round(x["t"], 2).tolist(), "mot", namn(q), f"cos {c:+.2f} avstånd {a:.2f}")
        if "handfat" in arg:
            for i, x in enumerate(d):
                if "Sink" in namn(x) and x["b"]:
                    top = x["t"][1] + x["b"][4] * x["s"]; p = x["t"] + x["R"] @ np.array([0, 0, x["b"][5] + .2]); g, j = golv(h, p[0], p[2], x["t"][1] + 1.0, (i,))
                    print(h, "HANDFAT", namn(x), np.round(x["t"], 2).tolist(), "golv", g and round(g, 3), j is not None and namn(d[j]), "överkant över golv", g and round(top - g, 2), "luft bakom fatet", (lambda a: a[0] and (round(a[0] - .3, 3), namn(d[a[1]])))(straale(h, x["t"] + x["R"] @ np.array([.3, .85, .3]), x["R"] @ np.array([0, 0, -1.]), (i,))))
        if "affischer" in arg:
            for i, x in enumerate(d):
                if P.VAGG.search(x["arv"]) and x["b"] and "Flag" not in namn(x):
                    b = np.array(x["b"]) * x["s"]; p = x["t"] + x["R"] @ np.array([(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, b[5] + .35]); g, j = golv(h, p[0], p[2], p[1], (i,)); q = x["t"] + x["R"] @ np.array([(b[0] + b[3]) / 2, 0, b[5] + .35])
                    g2 = g
                    print(h, "VÄGG", namn(x), x["id"], np.round(x["t"], 2).tolist(), "mitt över yta", g is not None and round(p[1] - g, 2), j is not None and namn(d[j]), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); main()
