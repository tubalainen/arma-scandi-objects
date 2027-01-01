"""Köksradio, 26 x 15,5 x 10 cm: lackerad trälåda med rundade hörn, infälld front ur hembok-atlasen (radiotex.py), räfflade rattar, gummifötter och nedfälld antenn. Origo = mitten på undersidan, framsidan mot +y."""
import math
from mathutils import Vector
import form
from bocker import RUTA
B, H, D = .130, .155, .050


def _yta(P, UV, namn, n, N=None):
    a, b, c, d = RUTA[namn]; g = form.T[-1]; uv = [(a + u * (c - a), b + v * (d - b)) for u, v in UV]; L = form.T[-1].to_3x3().normalized()
    for t in ((0, 1, 2), (0, 2, 3)) if len(P) == 4 else ((0, 1, 2),):
        q = [g @ Vector(P[i]) for i in t]; f = (q[1] - q[0]).cross(q[2] - q[0])
        if f.length < 1e-12: continue
        m = L @ Vector(n); f = f.normalized() * (1 if f.dot(m) > 0 else -1); form.MOD.fardiga.append(([form.E(v) for v in q], [uv[i] for i in t], form.E(f), "hembok", (form.LOD,), [form.E((L @ Vector(N[i] if N else n)).normalized()) for i in t]))


def _ram(dx, r, k):
    """Rundad rektangel i xz, medurs från nederkanten: (x, z, normal x, normal z)."""
    ut = []
    for cx, cz, v0 in ((B - dx - r, dx + r, -90), (B - dx - r, H - dx - r, 0), (-B + dx + r, H - dx - r, 90), (-B + dx + r, dx + r, 180)):
        for i in range(k + 1): a = math.radians(v0 + 90 * i / k); ut.append((cx + r * math.cos(a), cz + r * math.sin(a), math.cos(a), math.sin(a)))
    return ut


def radio():
    L = form.LOD; k = (6, 3, 1, 1)[L]; R = [(_ram(0, .016, k), -D, 0.), (_ram(0, .016, k), D - .004, 0.)]; R += [(_ram(.0012, .015, k), D - .0012, .7), (_ram(.004, .012, k), D, 1.)] if L < 2 else [(_ram(.002, .014, k), D, 1.)]
    if L < 2: R += [(_ram(.0075, .009, k), D, 1.), (_ram(.0085, .008, k), D - .0035, .2)]
    n = len(R[0][0])
    for j, ((A, ya, na), (C, yc, nc)) in enumerate(zip(R, R[1:])):
        s = 0.
        for i in range(n):
            a0, a1, c1, c0 = A[i], A[(i + 1) % n], C[(i + 1) % n], C[i]; l = math.hypot(a1[0] - a0[0], a1[1] - a0[1]); P = [(a0[0], ya, a0[1]), (a1[0], ya, a1[1]), (c1[0], yc, c1[1]), (c0[0], yc, c0[1])]; m = -1 if j == 4 else 1
            N = [(m * q[2] * (1 - w), w, m * q[3] * (1 - w)) for q, w in ((a0, na), (a1, na), (c1, nc), (c0, nc))]; u0, u1 = (s / .30) % 1, (s / .30) % 1 + l / .30; u0, u1 = (u0, u1) if u1 <= 1 else (0, l / .30); v = ((ya + D) / .1 * .92 + .04, (yc + D) / .1 * .92 + .04)
            u0, u1 = .07 + .86 * u0, .07 + .86 * u1
            if j == 0: _yta(P, ((u0, v[0]), (u1, v[0]), (u1, v[1]), (u0, v[1])), "radio_lada", N[0], N)
            else: fr = lambda p: ((B - p[0]) / (2 * B), p[2] / H); _yta(P, [fr(p) for p in P], "radio_fram", (m * a0[2] * .5, .5, m * a0[3] * .5), N)                # noqa: E731
            s += l
    A, y = R[-1][0], R[-1][1]; bak = R[0][0]
    for i in range(1, n - 1): _yta([(q[0], y, q[1]) for q in (A[0], A[i], A[i + 1])], [((B - q[0]) / (2 * B), q[1] / H) for q in (A[0], A[i], A[i + 1])], "radio_fram", (0, 1, 0)); _yta([(q[0], -D, q[1]) for q in (bak[0], bak[i], bak[i + 1])], [(.5 + q[0] * 1.5, .1 + q[1] * 4) for q in (bak[0], bak[i], bak[i + 1])], "radio_lada", (0, -1, 0))
    if L > 2: return
    m = (28, 14, 8)[L]
    for cx in (181, 224):                                                            # rattarna: räfflad sida, fasad kant, streck som visar läget
        x0, z0, v = B - cx / 1000, H - .106, math.radians(-50 if cx == 181 else 35); rk = .0165; yy = (y, y + .013, y + .0145)
        ring = lambda r_, y_: [(x0 + r_ * math.cos(2 * math.pi * i / m), y_, z0 + r_ * math.sin(2 * math.pi * i / m)) for i in range(m + 1)]; a, b, c = ring(rk, yy[0]), ring(rk * .97, yy[1]), ring(rk * .88, yy[2])                # noqa: E731
        ut = lambda i, w=0.: (math.cos(2 * math.pi * i / m), w, math.sin(2 * math.pi * i / m)); tu = lambda p: (.5 - ((p[0] - x0) * math.cos(v) + (p[2] - z0) * math.sin(v)) / rk / 2, .5 + ((p[2] - z0) * math.cos(v) - (p[0] - x0) * math.sin(v)) / rk / 2)                # noqa: E731
        for i in range(m): _yta([a[i], a[i + 1], b[i + 1], b[i]], ((i / m, 0), ((i + 1) / m, 0), ((i + 1) / m, 1), (i / m, 1)), "radio_raffla", ut(i + .5), (ut(i), ut(i + 1), ut(i + 1), ut(i))); _yta([b[i], b[i + 1], c[i + 1], c[i]], [tu(p) for p in (b[i], b[i + 1], c[i + 1], c[i])], "radio_ratt", ut(i + .5, 1.)); _yta([(x0, yy[2], z0), c[i], c[i + 1]], [tu(p) for p in ((x0, yy[2], z0), c[i], c[i + 1])], "radio_ratt", (0, 1, 0))
