r"""Spelets material till förhandsbilderna: emat (med arv) -> färg, textur (liten jpg i .tmp\nyahus\tex), glas eller dekal.

    python tools\nyahus\spelmat.py <scen.json> [fler]   -> .tmp\nyahus\spelmat.json"""
import hashlib, io, json, re, struct, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
import vanilj as V
sys.path.insert(0, str(V.ROOT / "tools/tavlor"))
from edds2png import lz4_block  # noqa: E402
UT = V.ROOT / ".tmp/nyahus/tex"


def edds(rel, mx=1024):
    f = UT / (Path(rel).stem + "_" + hashlib.md5(rel.lower().encode()).hexdigest()[:5] + ".png")
    if f.exists(): return str(f)
    d = V.data(rel)
    if not d or d[:4] != b"DDS ": return None
    h, w = struct.unpack_from("<II", d, 12); mips = struct.unpack_from("<I", d, 28)[0] or 1; he = 128 + (20 if d[84:88] == b"DX10" else 0); tab = [(d[he + 8 * i:he + 8 * i + 4], struct.unpack_from("<I", d, he + 8 * i + 4)[0]) for i in range(mips)]
    k = mips - 1
    while k > 0 and max(h, w) >> (mips - 1 - k) > mx: k -= 1
    p = he + 8 * mips + sum(s for _, s in tab[:k]); b = d[p:p + tab[k][1]]
    if tab[k][0] == b"LZ4 ":
        n, q, ut = struct.unpack_from("<I", b, 0)[0], 4, b""
        while len(ut) < n:
            hd = struct.unpack_from("<I", b, q)[0]; q += 4; ut += lz4_block(b[q:q + (hd & 0xFFFFFF)], None, ut[-65536:]); q += hd & 0xFFFFFF
            if hd >> 31: break
        b = ut
    niva = mips - 1 - k; H = bytearray(d[:he]); struct.pack_into("<II", H, 12, max(1, h >> niva), max(1, w >> niva)); struct.pack_into("<I", H, 28, 1)
    dx = struct.unpack_from("<I", d, 128)[0] if he > 128 else 0
    im = Image.frombytes("RGBA", (max(1, w >> niva), max(1, h >> niva)), b, "raw", "BGRA" if dx in (87, 91) else "BGRX") if dx in (87, 88, 91, 93) else Image.open(io.BytesIO(bytes(H) + b)); UT.mkdir(parents=True, exist_ok=True); im.convert("RGBA" if "A" in im.mode else "RGB").save(f); return str(f)


def falt(rel, djup=0):
    d = V.data(rel)
    if not d or djup > 6: return "?", {}
    t = d.decode("utf-8", "replace"); m = re.match(r'\s*(\w+)\s*(?::\s*"\{[0-9A-Fa-f]+\}([^"]+)")?', t); K = falt(m[2], djup + 1)[1] if m and m[2] else {}
    for a, b in re.findall(r"^ (\w+) (.+?)\s*$", t, re.M): K[a] = b
    for lager, blk in re.findall(r"UVTransform(\w*) MatUVTransform[^{]*(?:\"[^\"]*\" )?\{(.*?)\}", t, re.S):
        for a in "UV":
            q = re.search(rf"Tiling{a} ([\d.]+)", blk)
            if q: K[f"Tiling{a}{lager}"] = q[1]
    return m[1] if m else "?", K


def en(namn):
    rel = namn.split("}")[-1]; typ, K = falt(rel); r = dict(typ=typ)
    for lager in ("", "_1", "_2", "_3", "_4"):
        t = K.get("BCRMap" if not lager else "BCR" + lager); c = K.get("Color" + lager)
        if t or c: r["L" + lager] = dict(tex=edds(t.strip('"').split("}")[-1]) if t and "}" in t else None, farg=[float(x) for x in c.split()[:3]] if c else [1, 1, 1], ti=[float(K.get(f"Tiling{a}{lager}", 1)) for a in "UV"])
    return namn, r


if __name__ == "__main__":
    N = set()
    for s in sys.argv[1:]:
        for o in json.loads(Path(s).read_text(encoding="utf-8")):
            if o.get("npz"): N |= {m[1] for m in json.loads(str(np.load(o["npz"])["mats"]))}
    f = V.ROOT / ".tmp/nyahus/spelmat.json"; A = json.loads(f.read_text()) if f.exists() else {}
    with ProcessPoolExecutor(5) as ex: A.update(ex.map(en, sorted(N - set(A))))
    f.write_text(json.dumps(A)); print(len(N), "material;", sum(1 for n in N if not any(k.startswith("L") for k in A[n])), "utan färg:", [n.split("/")[-1] for n in N if not any(k.startswith("L") for k in A[n])][:12])
