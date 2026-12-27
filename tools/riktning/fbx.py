r"""Läser och skriver binär FBX (det Blender exporterar) utan Blender. Används för att vrida en färdig modell kring origo
och för att jämföra två filer punkt för punkt."""
import struct, zlib, array

class Nod:
    __slots__ = ("namn", "p", "barn", "tom")
    def __init__(s, namn, p, barn, tom): s.namn, s.p, s.barn, s.tom = namn, p, barn, tom
    def alla(s, namn):
        for b in s.barn:
            if b.namn == namn: yield b
            yield from b.alla(namn)

ARR = {"f": "f", "d": "d", "l": "q", "i": "i", "b": "b", "c": "B"}
SKAL = {"Y": "<h", "C": "<B", "I": "<i", "F": "<f", "D": "<d", "L": "<q"}

def las(b):
    ver = struct.unpack_from("<I", b, 23)[0]; H = "<QQQB" if ver >= 7500 else "<IIIB"; hs = struct.calcsize(H)
    def nod(o):
        slut, n, _, ln = struct.unpack_from(H, b, o)
        if slut == 0: return None, o + hs
        o += hs; namn = b[o:o + ln].decode(); o += ln; p = []
        for _ in range(n):
            t = chr(b[o]); o += 1
            if t in SKAL:
                v = struct.unpack_from(SKAL[t], b, o)[0]; o += struct.calcsize(SKAL[t])
            elif t in "SR":
                k = struct.unpack_from("<I", b, o)[0]; v = b[o + 4:o + 4 + k]; o += 4 + k
            else:
                k, enc, cl = struct.unpack_from("<III", b, o); d = b[o + 12:o + 12 + cl]; o += 12 + cl
                v = array.array(ARR[t]); v.frombytes(zlib.decompress(d) if enc else d); assert len(v) == k
            p.append([t, v])
        barn, tom = [], False
        while o < slut:
            x, o = nod(o)
            if x is None:
                tom = True
                break
            barn.append(x)
        return Nod(namn, p, barn, tom), slut
    o, rot = 27, []
    while True:
        x, o = nod(o)
        if x is None: break
        rot.append(x)
    return ver, rot, b[:27], b[o:]


FOT_ID = bytes([0xfa, 0xbc, 0xab, 0x09, 0xd0, 0xc8, 0xd4, 0x66, 0xb1, 0x76, 0xfb, 0x83, 0x1c, 0xf7, 0x26, 0x7e])
FOT_MAGI = bytes([0xf8, 0x5a, 0x8c, 0x6a, 0xde, 0xf5, 0xd9, 0x7e, 0xec, 0xe9, 0x0c, 0xe3, 0x75, 0x8f, 0x29, 0x0b])


def skriv(ver, rot, huvud):
    """Samma upplägg som Blenders exportör (encode_bin.py), med 32- eller 64-bitars huvuden efter versionen."""
    H = "<QQQB" if ver >= 7500 else "<IIIB"; noll = b"\0" * struct.calcsize(H)
    ut = bytearray(huvud)

    def nod(n, sist):
        start = len(ut); ut.extend(noll); nb = n.namn.encode(); ut.extend(nb); p0 = len(ut)
        for t, v in n.p:
            ut.extend(t.encode())
            if t in SKAL: ut.extend(struct.pack(SKAL[t], v))
            elif t in "SR": ut.extend(struct.pack("<I", len(v))); ut.extend(v)
            else:
                d = v.tobytes(); e = 0
                if len(d) > 128:
                    c = zlib.compress(d, 6)
                    if len(c) < len(d): d, e = c, 1
                ut.extend(struct.pack("<III", len(v), e, len(d))); ut.extend(d)
        pl = len(ut) - p0
        for b in n.barn: nod(b, False)
        if n.tom: ut.extend(noll)
        struct.pack_into(H, ut, start, len(ut), len(n.p), pl, len(nb))
    for n in rot: nod(n, False)
    ut.extend(noll); ut.extend(FOT_ID); ut.extend(b"\0" * 4)
    o = len(ut); pad = ((o + 15) & ~15) - o or 16
    ut.extend(b"\0" * pad); ut.extend(struct.pack("<I", ver)); ut.extend(b"\0" * 120); ut.extend(FOT_MAGI)
    return bytes(ut)


def vrid(b, g):
    """FBX-filen med alla hörn och normaler vridna g grader kring origo (90, 180 eller 270). Allt annat är orört."""
    ver, rot, huvud, _ = las(b)
    ob = next(n for n in rot if n.namn == "Objects")
    for m in ob.barn:
        if m.namn == "Model":
            for p in m.alla("P"):
                v = [q[1] for q in p.p[4:]]
                if p.p[0][1] == b"Lcl Translation" and any(v): raise ValueError("förskjutet nät")
                if p.p[0][1] == b"Lcl Rotation" and any(abs(a - c) > 1e-3 for a, c in zip(v, (-90, 0, 0))): raise ValueError("vridet nät")
    c, s = {90: (0, 1), 180: (-1, 0), 270: (0, -1)}[g]
    for ge in ob.barn:
        if ge.namn != "Geometry": continue
        for n in [*ge.alla("Vertices"), *ge.alla("Normals")]:
            a = n.p[0][1]; x, y = a[0::3], a[1::3]
            a[0::3] = array.array(a.typecode, [c * i + s * j + 0.0 for i, j in zip(x, y)])
            a[1::3] = array.array(a.typecode, [-s * i + c * j + 0.0 for i, j in zip(x, y)])
        if any(ge.alla("Tangents")): raise ValueError("har tangenter")
    return skriv(ver, rot, huvud)


def nat(b):
    """{nätets namn: (hörn, polygonindex, normaler, uv)}"""
    _, rot, _, _ = las(b)
    ob = next(n for n in rot if n.namn == "Objects"); ut = {}

    def f(g, k):
        v, i = (next((n.p[0][1] for n in g.alla(q)), None) for q in (k, k + ("Index" if k != "Vertices" else "?")))
        m = 3 if k == "Normals" else 2
        return v if v is None or i is None or k not in ("Normals", "UV") else [q for j in i for q in v[j * m:j * m + m]]          # Blender skriver varje normal och UV en gång + index
    for g in ob.barn:
        if g.namn == "Geometry":
            ut[g.p[1][1].split(b"\0")[0].decode()] = tuple(f(g, k) for k in ("Vertices", "PolygonVertexIndex", "Normals", "UV", "Materials"))
    return ut


def lika(a, b, tol=2e-4):
    """Lista med skillnader mellan två filer (tom = samma modell)."""
    A, B, fel = nat(a), nat(b), []
    if A.keys() != B.keys(): return [f"olika nät {A.keys() ^ B.keys()}"]
    for n in A:
        for k, x, y in zip(("hörn", "polygoner", "normaler", "uv", "material"), A[n], B[n]):
            if (x is None) != (y is None) or (x is not None and (len(x) != len(y) or max(map(lambda p, q: abs(p - q), x, y), default=0) > tol)):
                fel.append(f"{n}: {k}")
    return fel
