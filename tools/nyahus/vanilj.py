r"""Spelets modeller och prefabs utan Workbench: geometri (LOD0), materialplatser, fästen (sockets) och barnens lägen.

    python tools\nyahus\vanilj.py <prefab.et> <ut.json> [djup]     -> scen: lista (xob, 4x3-matris, namn), modellerna i .tmp\nyahus\mesh\*.npz
Koordinater: Enfusion (x, y upp, z framåt). Bara läsning."""
import hashlib, json, math, re, struct, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools/objektlista"), str(ROOT / "tools/prestanda")]
import gen_objektlista as V  # noqa: E402
import xob as X  # noqa: E402
MESH, CACHE = ROOT / ".tmp/nyahus/mesh", ROOT / ".tmp/nyahus/cache"
_data = V.data


@lru_cache(None)
def data(rel):
    """Som gen_objektlista.data, men med kopia på disk: spelets filförteckning tar 12 s att läsa."""
    f = V.MOD / rel
    if f.exists(): return f.read_bytes()
    k = CACHE / hashlib.md5(rel.lower().encode()).hexdigest()
    if k.exists(): return k.read_bytes() or None
    b = _data(rel); CACHE.mkdir(parents=True, exist_ok=True); k.write_bytes(b or b""); return b


V.data = data


def chunks(d):
    p = 12
    while p < len(d):
        n = struct.unpack(">I", d[p + 4:p + 8])[0]; yield d[p:p + 4].decode("latin1"), d[p + 8:p + 8 + n]; p += 8 + n


def lz(src, out):
    i, n = 0, len(src)
    while i < n:
        t = src[i]; i += 1; l = t >> 4
        if l == 15:
            while 1:
                b = src[i]; i += 1; l += b
                if b != 255: break
        out += src[i:i + l]; i += l
        if i >= n: break
        o = src[i] | src[i + 1] << 8; i += 2; m = t & 15
        if m == 15:
            while 1:
                b = src[i]; i += 1; m += b
                if b != 255: break
        m += 4; s = len(out) - o
        if o >= m: out += out[s:s + m]
        else:
            pat = bytes(out[s:]); out += (pat * (m // o + 1))[:m]


def streams(b, sist=False):
    p, ut, cur, delar = 0, [], bytearray(), []
    while p < len(b):
        h = struct.unpack_from("<I", b, p)[0]; c = h & 0xFFFFFF; delar.append((p + 4, c)); p += 4 + c
        if h >> 31: ut.append(delar); delar = []
    r = []
    for d in (ut[-1:] if sist else ut):
        cur = bytearray()
        for q, c in d: lz(b[q:q + c], cur)
        r.append(bytes(cur))
    return r


def huvud(xob):
    """-> (materialplatser [(slot, emat)], fästen {namn: (pos, kvat)})"""
    H = dict(chunks(V.data(xob)))["HEAD"]; i = 60; namn = []
    mats = []
    while True:
        k = H.find(b"\0", i); s = H[i:k]
        if not s or not re.fullmatch(rb"[\x20-\x7e]+", s): break
        namn.append(s.decode()); i = k + 1
    j = 0
    while j + 1 < len(namn) and (namn[j + 1].startswith("{") or namn[j + 1].endswith(".emat")):
        mats.append((namn[j], namn[j + 1])); j += 2
    # namnlistan i nummerordning: materialen är par, resten räknas var för sig
    rot = next((q for q, s in enumerate(namn) if s == "Scene_Root"), None); S = {}
    if rot is not None:
        best = None
        for b in range(i, min(i + 4000, len(H) - 36)):
            a, c, n0, z = struct.unpack_from("<4H", H, b); f = struct.unpack_from("<7f", H, b + 8)
            if z == 0 and f == (0, 0, 0, 0, 0, 0, 1) and b + 72 <= len(H):
                n1 = struct.unpack_from("<4H", H, b + 36)[2]
                if n1 == n0 + 1: best = b; break
        if best is not None:
            b = best; q = rot; n0 = struct.unpack_from("<4H", H, b)[2]
            while b + 36 <= len(H) and q < len(namn) and struct.unpack_from("<4H", H, b)[2] == n0 + q - rot:
                f = struct.unpack_from("<7f", H, b + 8); S[namn[q]] = ([*f[:3]], [*f[3:]]); b += 36; q += 1
    return mats, S


def uvkarta(s, q, P, F, V, W, R):
    """Texturkoordinater per hörn (F,3,2): int16 inom delmodellens uv-ram. Går bara när varje läge har ett enda uv (V == W), annars nan."""
    nix = np.full((len(F), 3, 2), np.nan, "f4")
    if V != W: return nix
    E = np.linalg.norm(P[F[:, 1]] - P[F[:, 0]], axis=1); bast = (.6, nix); mid, halv = np.array([R[0] + R[1], R[2] + R[3]]) / 2, np.array([R[1] - R[0], R[3] - R[2]]) / 2
    for o in (4, 8):
        if q + W * (o + 8) > len(s): continue
        u = (np.frombuffer(s, "<i2", 4 * W, q + W * o).reshape(-1, 4)[:, :2] / 32767 * halv + mid)[F]; d = np.linalg.norm(u[:, 1] - u[:, 0], axis=1)
        k = np.corrcoef(d, E)[0, 1] if d.std() > 1e-6 and E.std() > 1e-6 else 0
        if k > bast[0]: bast = (k, u.astype("f4"))
    return bast[1]


def mesh(xob):
    """Skriver LOD0 till npz -> filnamn, eller None"""
    MESH.mkdir(parents=True, exist_ok=True); ut = MESH / (Path(xob).stem + "_" + hashlib.md5(xob.lower().encode()).hexdigest()[:6] + ".npz")
    if ut.exists(): return str(ut)
    d = V.data(xob)
    if not d: return None
    b = V.bounds(xob); c = dict(chunks(d)); H = c["HEAD"]; hb = H.split(b"LZO4")[1]; ms = list(X.DEL.finditer(hb)); sub = [struct.unpack("<4H", b"".join(m.groups())) for m in ms]; UV = []
    s = streams(c["LODS"], True)[-1]; u = np.frombuffer(s[:len(s) // 2 * 2], "<u2"); lo, hi = np.array(b[:3]) - .02, np.array(b[3:]) + .02; p = 0; P, F, M, a, miss = [], [], [], 0, 0
    for (T, VV, W, nr), mm in zip(sub, ms):
        n = 3 * T; hit = None; j = p // 2; stopp = 0
        while j + 2 * n + 6 * VV <= len(u):
            a_ = u[j:j + n]; bad = np.where(a_ >= W)[0]
            if len(bad): j += int(bad[-1]) + 1; continue
            c_ = u[j + n:j + 2 * n]
            if c_.max() < W and {int(a_.max()), int(c_.max())} == {VV - 1, W - 1}:
                q = np.frombuffer(s, "<f4", 3 * VV, 2 * (j + 2 * n)).reshape(-1, 3)
                if np.all((q > lo) & (q < hi)): hit = (q, (c_ if c_.max() == VV - 1 else a_).reshape(-1, 3)); break
            j += 1; stopp += 1
            if stopp > 400000: break
        if hit is None: miss += 1; continue
        P.append(hit[0]); F.append(hit[1].astype(int) + a); M += [nr] * T; a += len(hit[0]); UV.append(uvkarta(s, 2 * (j + 2 * n) + 12 * VV, hit[0], hit[1].astype(int), VV, W, struct.unpack_from('<4f', hb, mm.start() + 36))); p = 2 * (j + 2 * n) + 12 * VV
    if not P: return None
    np.savez_compressed(ut, P=np.vstack(P), F=np.vstack(F), M=np.array(M), UV=np.concatenate(UV), mats=json.dumps(huvud(xob)[0]), miss=miss); return str(ut)


# ------------------------------------------------------------------ prefabtext -> träd
TOK = re.compile(r'"[^"]*"|\{|\}|[^\s{}"]+|\n')


def trad(t):
    tk = TOK.findall(t.replace("\r", "")); i = 0

    def block():
        nonlocal i; r = []
        rad = []
        while i < len(tk):
            x = tk[i]; i += 1
            if x == "{": r.append((rad, block())); rad = []
            elif x == "}":
                if rad: r.append((rad, None))
                return r
            elif x == "\n":
                if rad: r.append((rad, None)); rad = []
            else: rad.append(x)
        return r
    return block()


def ref(rad):
    s = next((x for x in rad if x.startswith('"{') and "}" in x and ".et" in x), None)
    return s.strip('"').split("}")[1] if s else None


def falt(b, k):
    return next((r[1:] for r, u in b if r and r[0] == k and u is None), None)


def hier(b):
    for r, u in b:
        if r[:1] == ["components"]:
            for q, v in u or []:
                if q[:1] == ["Hierarchy"] and v: return (falt(v, "PivotID") or [None])[0]
    return None


@lru_cache(None)
def prefabtrad(rel):
    """-> (förälder, eget block)"""
    d = V.data(rel)
    if not d: return None, []
    t = trad(d.decode("utf-8", "replace")); t = [x for x in t if x[1] is not None]
    return (ref(t[0][0]), t[0][1]) if t else (None, [])


def barn(rel):
    """Barnen genom arvet: {id: dict(ref, coords, angles, scale, pivot)}"""
    up, b = prefabtrad(rel); K = dict(barn(up)) if up else {}

    def ta(r, u, grp=None):
        i = (falt(u, "ID") or ["?"])[0].strip('"'); o = dict(K.get(i, dict(ref=None, coords=None, angles=None, scale=1, pivot=None))); o["ref"] = ref(r) or grp or o["ref"]
        for k in ("coords", "angles"):
            v = falt(u, k)
            if v: o[k] = [float(x) for x in v]
        v = falt(u, "scale"); o["scale"] = float(v[0]) if v else o["scale"]; o["pivot"] = (hier(u) or '"%s"' % (o["pivot"] or "")).strip('"') or None
        K[i if i != "?" else f"?{len(K)}"] = o
    for r, u in b:
        if r == [] and u is not None:
            for q, v in u:
                if v is None: continue
                if q[:1] == ["$grp"]:
                    for z, w in v:
                        if w is not None:
                            for y, x in (w if z == [] and not falt(w, "ID") else [(z, w)]):
                                if x is not None: ta(y, x, ref(q))
                else: ta(q, v)
        if r[:1] == ["components"]:                                 # BaseSlotComponent
            for q, v in u or []:
                if q and "Slot" in q[0] and v:
                    e = falt(v, "EntityPrefab")
                    if e and ref(e):
                        K["slot:" + q[-1]] = dict(ref=ref(e), coords=None, angles=None, scale=1, pivot=None)
    return K


def rot(a):
    p, y, r = (math.radians(v) for v in a); c, s = math.cos, math.sin
    Rx = np.array([[1, 0, 0], [0, c(p), -s(p)], [0, s(p), c(p)]]); Ry = np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]); Rz = np.array([[c(r), -s(r), 0], [s(r), c(r), 0], [0, 0, 1]])
    return Ry @ Rx @ Rz


def kvat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


@lru_cache(None)
def fasten(xob):
    try: return huvud(xob)[1]
    except Exception: return {}


def scen(rel, R=None, p=None, djup=6, ut=None, vag=""):
    ut = [] if ut is None else ut; R = np.eye(3) if R is None else R; p = np.zeros(3) if p is None else p
    x = V.prefab(rel)[1]
    if x: ut.append(dict(xob=x, R=R.tolist(), p=p.tolist(), ref=rel, vag=vag))
    if djup <= 0 or "/Dst/" in rel: return ut
    S = fasten(x) if x else {}
    for i, o in barn(rel).items():
        if not o["ref"]: continue
        c, a = np.array(o["coords"] or [0, 0, 0]), rot(o["angles"] or [0, 0, 0]) * o["scale"]
        if o["pivot"]:
            s = next((v for k, v in S.items() if k.lower() == o["pivot"].lower()), None)
            if s: c, a = np.array(s[0]) + kvat(s[1]) @ c, kvat(s[1]) @ a
            else: ut.append(dict(xob=None, saknat_faste=o["pivot"], ref=o["ref"], R=R.tolist(), p=p.tolist(), vag=vag)); continue
        scen(o["ref"], R @ a, p + R @ c, djup - 1, ut, vag + "/" + Path(rel).stem)
    return ut


if __name__ == "__main__":
    L = scen(sys.argv[1], djup=int(sys.argv[3]) if len(sys.argv) > 3 else 6); xs = sorted({o["xob"] for o in L if o["xob"]})
    with ProcessPoolExecutor(5) as ex: N = dict(zip(xs, ex.map(mesh, xs)))
    for o in L: o["npz"] = N.get(o["xob"])
    Path(sys.argv[2]).write_text(json.dumps(L), encoding="utf-8")
    print(Path(sys.argv[1]).stem, len(L), "delar,", len(xs), "modeller, utan geometri:", [Path(x).stem for x in xs if not N[x]][:12], "saknade fästen:", {o["saknat_faste"] for o in L if "saknat_faste" in o})
