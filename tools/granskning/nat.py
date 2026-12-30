"""Trianglarna i en modells finaste nivå, direkt ur .xob (utan Workbench): punkter() -> (n, 3), trianglar -> (m, 3).
LODS ligger grövst först; varje nivå är LZ4-block med u32 storlek (högsta biten = sista blocket): index u16, sedan punkter float32."""
import re, struct, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tavlor"))
from edds2png import lz4_block  # noqa: E402


def nat(b):
    i, h, L = 12, None, None
    while i < len(b) - 8:
        t, n = b[i:i + 4], struct.unpack(">I", b[i + 4:i + 8])[0]
        h, L = (b[i + 8:i + 8 + n] if t == b"HEAD" else h), (b[i + 8:i + 8 + n] if t == b"LODS" else L)
        i += 8 + n
    s = h.split(b"LZO4")[1]
    komp, okomp = struct.unpack("<2I", s[20:28])
    D = [struct.unpack("<3H", b"".join(m.groups())) for m in re.finditer(rb"\x00{16}(..)(..)(..)....\xff\xff", s, re.S)]
    tri, hor = sum(d[0] for d in D), sum(d[2] for d in D)
    q, ut = L[-komp:], b""
    while q:
        n = struct.unpack("<I", q[:4])[0]
        ut += lz4_block(q[4:4 + (n & 0x7FFFFFFF)], None, ut[-65536:])
        q = q[4 + (n & 0x7FFFFFFF):]
    assert len(ut) == okomp, (len(ut), okomp)
    # efter index ligger ibland ett andra indexblock (skugga): punkterna börjar där talen är rimliga koordinater
    lo, hi = np.frombuffer(s, "<f4", 6, 32).reshape(2, 3)
    T, bast = np.frombuffer(ut, "<u2", tri * 3).reshape(-1, 3), None
    hor = int(T.max()) + 1
    for o in range(tri * 6, len(ut) - hor * 12 + 1, 2):
        P = np.frombuffer(ut, "<f4", hor * 3, o).reshape(-1, 3)
        if (P[0] < lo - .01).any() or (P[0] > hi + .01).any() or 0 < abs(P[0]).max() < 1e-6 or not np.isfinite(P).all() or (P < lo - .01).any() or (P > hi + .01).any():
            continue
        kant = float(np.abs(P[T[:, 0]] - P[T[:, 1]]).sum(1).mean())          # rätt start ger kortast kanter
        if bast is None or kant < bast[0]:
            bast = kant, o, P
        elif o > bast[1] + 64:
            break
    assert bast, "hittar inte punkterna"
    P = bast[2]
    return P, T


def djup(P, T, xs, ys, tecken=1):
    """Ytans djup framifrån (+z, eller -z med tecken=-1) i rutnätet ys x xs; -9 där inget finns."""
    Z = np.full((len(ys), len(xs)), -9.)
    P = P * (1, 1, tecken)
    for a, b, c in P[T]:
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9:
            continue
        i0, i1 = np.searchsorted(xs, [min(a[0], b[0], c[0]), max(a[0], b[0], c[0])])
        j0, j1 = np.searchsorted(ys, [min(a[1], b[1], c[1]), max(a[1], b[1], c[1])])
        if i0 == i1 or j0 == j1:
            continue
        X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1])
        u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d
        v = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d
        z = np.where((u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6), a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]), -9)
        Z[j0:j1, i0:i1] = np.maximum(Z[j0:j1, i0:i1], z)
    return Z
