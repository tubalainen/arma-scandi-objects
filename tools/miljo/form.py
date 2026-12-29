"""Formar kroppar som avståndsfält (mjuka hopslagningar) och gör nät av dem med Blenders openvdb. Y upp, fram +Z."""
import math
import numpy as np


class Falt:
    def __init__(s, lo, hi, h):
        s.lo, s.h = np.array(lo, np.float32), h
        s.n = tuple(int(math.ceil((b - a) / h)) + 1 for a, b in zip(lo, hi))
        s.d = np.full(s.n, .2, np.float32)

    def ruta(s, a, b, k):
        """Bara nära delen räknas: resten av fältet påverkas ändå inte."""
        i0 = [max(0, int((min(p, q) - k - o) / s.h)) for p, q, o in zip(a, b, s.lo)]
        i1 = [min(n, int((max(p, q) + k - o) / s.h) + 2) for p, q, o, n in zip(a, b, s.lo, s.n)]
        if any(x >= y for x, y in zip(i0, i1)):
            return None, None
        S = tuple(slice(x, y) for x, y in zip(i0, i1))
        G = np.meshgrid(*[s.lo[i] + s.h * np.arange(x, y, dtype=np.float32) for i, (x, y) in enumerate(zip(i0, i1))], indexing="ij")
        return S, np.stack(G, -1)

    def lagg(s, S, d, k, bort=False):
        a = s.d[S]
        if bort:
            d = -d
            h = np.clip(.5 - .5 * (a - d) / k, 0, 1)
            s.d[S] = a * (1 - h) + d * h + k * h * (1 - h)
        else:
            h = np.clip(.5 + .5 * (a - d) / k, 0, 1)
            s.d[S] = a * (1 - h) + d * h - k * h * (1 - h)

    def ror(s, P, R, k=.03, platt=None, bort=False):
        """Rundad kon genom punkterna P med radierna R. platt = (axel, faktor): tillplattad längs axeln."""
        for a, b, ra, rb in zip(P, P[1:], R, R[1:]):
            a, b = np.array(a, np.float32), np.array(b, np.float32)
            r = max(ra, rb)
            S, X = s.ruta(np.minimum(a, b) - r, np.maximum(a, b) + r, k + .02)
            if S is None:
                continue
            v, w = X - a, b - a
            if platt is not None:
                ax, f = np.array(platt[0], np.float32), platt[1]
                ax /= np.linalg.norm(ax)
                v = v + (v @ ax)[..., None] * ax * (1 / f - 1)
                w = w + (w @ ax) * ax * (1 / f - 1)
            t = np.clip(v @ w / max(1e-9, w @ w), 0, 1)
            d = np.linalg.norm(v - t[..., None] * w, axis=-1) - (ra + (rb - ra) * t)
            s.lagg(S, d * (platt[1] if platt is not None and platt[1] < 1 else 1), k, bort)

    def boll(s, c, r, k=.03, bas=None, bort=False):
        """Ellipsoid med halvaxlarna r längs bas (rader), annars x, y, z."""
        c, r = np.array(c, np.float32), np.array(r, np.float32)
        B = np.eye(3, dtype=np.float32) if bas is None else np.array(bas, np.float32)
        m = np.sqrt((B ** 2 * (r ** 2)[:, None]).sum(0))
        S, X = s.ruta(c - m, c + m, k + .02)
        if S is None:
            return
        q = (X - c) @ B.T
        k0 = np.linalg.norm(q / r, axis=-1)
        k1 = np.linalg.norm(q / (r * r), axis=-1)
        s.lagg(S, k0 * (k0 - 1) / np.maximum(k1, 1e-6), k, bort)

    def skiva(s, poly, bas, c, tj, k=.02, boj=None):
        """Platt form med rundad kant: poly i (u, v), boj(u, v) = hur långt plattan böjer sig längs normalen, tj(u, v) = halva tjockleken."""
        B, c, P = np.array(bas, np.float32), np.array(c, np.float32), np.array(poly, np.float32)
        hx = c + P @ B[:2]
        m = .35
        S, X = s.ruta(hx.min(0) - m, hx.max(0) + m, k)
        q = (X - c) @ B.T
        u, v = q[..., 0], q[..., 1]
        d2, inne = np.full(u.shape, 1e9, np.float32), np.zeros(u.shape, bool)
        for (ax, ay), (bx, by) in zip(P, np.roll(P, -1, 0)):
            ex, ey = bx - ax, by - ay
            t = np.clip(((u - ax) * ex + (v - ay) * ey) / (ex * ex + ey * ey), 0, 1)
            d2 = np.minimum(d2, (u - ax - t * ex) ** 2 + (v - ay - t * ey) ** 2)
            kors = (ay > v) != (by > v)
            inne ^= kors & (u < (bx - ax) * (v - ay) / np.where(abs(by - ay) < 1e-9, 1e-9, by - ay) + ax)
        dd = np.sqrt(d2) * np.where(inne, -1, 1)
        T = tj(u, v) if callable(tj) else tj
        w = np.abs(q[..., 2] - (boj(u, v) if boj else 0)) - T * np.clip(.45 - dd / .05, .45, 1)
        s.lagg(S, np.where((dd > 0) & (w > 0), np.sqrt(np.maximum(dd, 0) ** 2 + np.maximum(w, 0) ** 2), np.maximum(dd, w)) * .8, k)

    def slata(s, n=1):
        for _ in range(n):
            for ax in range(3):
                a = s.d
                s.d = .5 * a + .25 * (np.roll(a, 1, ax) + np.roll(a, -1, ax))

    def nat(s):
        import openvdb as vdb
        g = vdb.FloatGrid(1.)
        g.copyFromArray(np.clip(s.d, -.2, .2).astype(np.float32))
        P, T, Q = g.convertToPolygons(0., 0.)
        return P * s.h + s.lo, [tuple(int(i) for i in q) for q in Q] + [tuple(int(i) for i in t) for t in T]


def brus3(X, sk, fro=0, okt=3):
    """Mjukt brus för punkter (..., 3): summan av sinusvågor i slumpade riktningar."""
    rg, ut, amp = np.random.default_rng(fro), 0, 1.
    for o in range(okt):
        for _ in range(7):
            v = rg.normal(size=3)
            v *= sk * 2 ** o * 2 * math.pi / np.linalg.norm(v)
            ut = ut + amp / 3.7 * np.sin(X @ v.astype(np.float32) + rg.uniform(0, 6.283))
        amp *= .5
    return ut


def enhet(v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)
