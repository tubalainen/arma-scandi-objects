r"""Egna fjärrtexturer till spelets sista modellnivåer (MLOD): läser ytorna och målar dem i husets färger efter läge, i stället för spelets bild med gamla färger.

    python tools\nyahus\mlod.py <hus>      regler i <hus>\fjarr.py: {texturnamn: (xob, materialplats, farg(lage (N,3), normal (3,)) -> (N,3))}   -> .tmp\nyahus\in\SO_<Pre>_<namn>_BCR.tif"""
import importlib, re, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE)]
import vanilj as V  # noqa: E402
UT = HERE.parents[1] / ".tmp/nyahus/in"


def niva(xob, plats):
    """Första modellnivån där materialplatsen finns -> (nivå, hörnlägen (F,3,3), uv (F,3,2))"""
    c = dict(V.chunks(V.data(xob))); hbs = c["HEAD"].split(b"LZO4")[1:]; S = V.streams(c["LODS"])[::-1]; mats = V.huvud(xob)[0]; b = V.V.bounds(xob); lo, hi = np.array(b[:3]) - .5, np.array(b[3:]) + .5; nr0 = {i for i, m in enumerate(mats) if re.search(plats, m[0], re.I)}
    for L, (hb, s) in enumerate(zip(hbs, S)):
        T_, U_, p, u, miss = [], [], 0, np.frombuffer(s[:len(s) // 2 * 2], "<u2"), 0; hb += bytes(64)
        for mm in V.X.DEL.finditer(hb):
            T, VV, W, nr = struct.unpack("<4H", b"".join(mm.groups())); n = 3 * T; j = p // 2; hit = None
            while j + 2 * n + 6 * VV <= len(u):
                a, c_ = u[j:j + n], u[j + n:j + 2 * n]; bad = np.where(a >= W)[0]
                if len(bad): j += int(bad[-1]) + 1; continue
                if c_.max() < W and {int(a.max()), int(c_.max())} == {VV - 1, W - 1}:
                    q = np.frombuffer(s, "<f4", 3 * VV, 2 * (j + 2 * n)).reshape(-1, 3)
                    if np.all((q > lo) & (q < hi)): hit = q; break
                j += 1
            if hit is None: miss += 1; continue
            p = 2 * (j + 2 * n) + 12 * VV
            if nr not in nr0: continue
            F, R = (c_ if c_.max() == VV - 1 else a).reshape(-1, 3).astype(int), struct.unpack_from("<4f", hb, mm.start() + 36); E = np.linalg.norm(hit[F[:, 1]] - hit[F[:, 0]], axis=1); bast = (9, None)
            for o in (0, 4, 8, 12):                                                             # lagringen skiljer mellan nivåerna: ta den där texturkoordinaternas skala är jämnast
                for st in (2, 4, 6):
                    for G in (a, c_):
                        q = p + o * VV
                        if G.max() >= W or q + 2 * st * W > len(s): continue
                        k = (np.frombuffer(s, "<i2", st * W, q).reshape(-1, st)[:, :2] / 32767 * [(R[1] - R[0]) / 2, (R[3] - R[2]) / 2] + [(R[0] + R[1]) / 2, (R[2] + R[3]) / 2])[G.reshape(-1, 3).astype(int)]; z = np.linalg.norm(k[:, 1] - k[:, 0], axis=1); z = np.log(np.maximum(z, 1e-5) / np.maximum(E, 1e-3)); z = np.percentile(z, 85) - np.percentile(z, 15)
                        if z < bast[0]: bast = (z, k, o, st, G is a, VV, W)
            print("   ", T, "ytor, spridning %.2f" % bast[0], bast[2:]); T_.append(hit[F]); U_.append(bast[1])
        if T_: return L, np.concatenate(T_), np.concatenate(U_), miss
    raise SystemExit(f"{xob}: hittar inte {plats}")


def mala(xob, plats, farg, n=512):
    L, T, U, miss = niva(xob, plats); im, satt = np.zeros((n, n, 3)), np.zeros((n, n), bool); r = np.random.default_rng(5); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    for t, u, nv in zip(T, U, N):
        p = (u % 1 if np.ptp(np.floor(u), axis=0).max() == 0 else u) * n; x0, y0 = np.maximum(np.floor(p.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int) + 1, n)
        if x1 <= x0 or y1 <= y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[1, 1] - p[0, 1]) * (p[2, 0] - p[0, 0])
        if abs(d) < 1e-6: continue
        a = ((gx - p[0, 0]) * (p[2, 1] - p[0, 1]) - (gy - p[0, 1]) * (p[2, 0] - p[0, 0])) / d; b = ((p[1, 0] - p[0, 0]) * (gy - p[0, 1]) - (p[1, 1] - p[0, 1]) * (gx - p[0, 0])) / d; q = (a >= -.02) & (b >= -.02) & (a + b <= 1.02)
        if not q.any(): continue
        P = t[0] + a[q][:, None] * (t[1] - t[0]) + b[q][:, None] * (t[2] - t[0]); im[y0:y1, x0:x1][q] = np.array(farg(P, nv)) * np.ones((len(P), 3)); satt[y0:y1, x0:x1][q] = True
    i = distance_transform_edt(~satt, return_indices=True)[1]; im = im[i[0], i[1]]                                       # färgen fortsätter utanför kanterna, så att nivåerna av bilden inte får skarvar
    b = sum(gaussian_filter(r.normal(size=(n, n)), k, mode="wrap") * k for k in (3, 9, 24)); im = im * (1 + .07 * b / b.std())[..., None]; print("  nivå", L, "ytor", len(T), "utan träff", miss, f"täcker {satt.mean():.0%}"); return im


if __name__ == "__main__":
    h = sys.argv[1]; sys.path[:0] = [str(HERE / h)]; f = importlib.import_module("fjarr")
    for namn, (xob, plats, farg) in f.FJARR.items():
        print(namn); im = np.clip(mala(xob, plats, farg), 0, 1); im = np.where(im <= .0031308, im * 12.92, 1.055 * im ** (1 / 2.4) - .055); Image.fromarray((im * 255).round().astype("u1")).save(UT / f"SO_{f.PRE}_{namn}_BCR.tif")
