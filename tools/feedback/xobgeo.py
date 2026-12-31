r"""Trianglar ur en modellfil (.xob) för en LOD, utan Workbench: geo(bytes, lod) -> [(materialnr, punkter Nx3, trianglar Mx3)].

LODS ligger packat med LZ4 i block, sista LOD:en först. HEAD har en post per LOD: "LZO4", antal delar, 0, skärmstorlek, 0, ?, packad längd, uppackad längd, sedan delposter."""
import itertools, re, struct, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools/tavlor")]


def lz4(src, ut):
    i, n = 0, len(src)
    while i < n:
        tok = src[i]; i += 1; lit = tok >> 4
        if lit == 15:
            while True:
                b = src[i]; i += 1; lit += b
                if b != 255:
                    break
        ut += src[i:i + lit]; i += lit
        if i >= n:
            break
        off = src[i] | src[i + 1] << 8; i += 2; ml = tok & 15
        if ml == 15:
            while True:
                b = src[i]; i += 1; ml += b
                if b != 255:
                    break
        ml += 4; s = len(ut) - off
        if off >= ml:
            ut += ut[s:s + ml]
        else:
            q = bytes(ut[s:]); ut += (q * (ml // off + 1))[:ml]


def block(b, tag):
    o = 12
    while o < len(b):
        n = struct.unpack(">I", b[o + 4:o + 8])[0]
        if b[o:o + 4] == tag:
            return b[o + 8:o + 8 + n]
        o += 8 + n


def poster(b):
    return block(b, b"HEAD").split(b"LZO4")[1:]


def rad(b, lod=0):
    P = poster(b); s = P[lod]; cs, us = struct.unpack_from("<2I", s, 20); L = block(b, b"LODS"); ut = bytearray()
    p = sum(struct.unpack_from("<I", q, 20)[0] for q in P[lod + 1:]); e = p + cs   # sista LOD:en ligger först
    while p < e:
        h = struct.unpack_from("<I", L, p)[0]; p += 4; k = h & 0x7FFFFFFF; lz4(L[p:p + k], ut); p += k
    assert len(ut) == us, (len(ut), us)
    return s, bytes(ut)


def delposter(s):
    """[(trianglar, hörn, UV-delade hörn, materialnr, UV-uppsättningar, flagga, låda)]; posten är 64 + 20 byte per UV-uppsättning"""
    ut = []; o = 28
    for _ in range(struct.unpack_from("<I", s)[0]):
        fl = s[o + 3]; g = struct.unpack_from("<6f", s, o + 4); T, W, V = struct.unpack_from("<3H", s, o + 44); k, uv = struct.unpack_from("<HB", s, o + 56); ut.append((T, W, V, k, uv, fl, g)); o += 64 + 20 * uv
    return ut


@lru_cache(4096)
def geo(b, lod=0):
    """[(materialnamn, punkter Nx3, trianglar Mx3)] i modellens koordinater (x, y upp, z).
    Per del: två indexlistor (12 byte/triangel), punkter (12 byte/hörn), 8 byte normal och tangent per hörn (ibland mer, efter flaggan), 4 + 8 per UV-uppsättning och delat hörn."""
    s, u = rad(b, lod); mat = material(b); d = delposter(s); fl = sorted({x[5] for x in d})
    for w in itertools.product((20, 24, 28, 32, 16, 12), repeat=len(fl)):
        w = dict(zip(fl, w)); n = [12 * T + w[f] * W + (4 + 8 * uv) * V for T, W, V, k, uv, f, g in d]
        if sum(n) != len(u):
            continue
        ut = []; o = 0
        for (T, W, V, k, uv, f, g), m in zip(d, n):
            P = np.frombuffer(u, "<f4", 3 * W, o + 12 * T).reshape(-1, 3)
            if not np.isfinite(P).all() or np.abs(np.r_[P.min(0), P.max(0)] - g).max() > .02:
                break
            ut.append((mat[k] if k < len(mat) else str(k), P, np.frombuffer(u, "<u2", 3 * T, o).reshape(-1, 3))); o += m
        else:
            return ut
    raise ValueError(f"okänt upplägg {len(u)} {[(*x[:5], hex(x[5])) for x in d][:6]}")


def material(b):
    return [x.decode("latin1").rsplit("/", 1)[-1][:-5] for x in re.findall(rb"\{[0-9A-F]{16}\}[^\0]+?\.emat", block(b, b"HEAD"))]


def antal(b):
    return len(poster(b))


if __name__ == "__main__":
    for f in sys.argv[1:]:
        b = Path(f).read_bytes()
        for n in range(antal(b)):
            print(Path(f).name, n, [(m, len(P), len(T), np.round(P.min(0), 3).tolist(), np.round(P.max(0), 3).tolist()) for m, P, T in geo(b, n)])
