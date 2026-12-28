"""Sömlösa tygmönster: hela motiv ur bilden läggs ut på en ring åt båda hållen, så att inget klipps i kartans kant."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd

#        rader, kolumner, tätt mellan varven, varannan liten
LAGG = {"ravar": (4, 2, False), "blad": (8, 4, True), "stjarnor": (8, 4, False), "prick": (8, 4, False), "svamp": (6, 3, True), "faglar": (6, 3, False)}


def stamplar(b, bg):
    G = lambda x, k: nd.gaussian_filter(x, (k, k, 0) if x.ndim == 3 else k, mode="nearest")
    mj = G(b, 1.6)
    f = (np.abs(mj - bg).max(2) < 30).astype(np.float32)                        # först grovt, sedan mot tygets egen ton på platsen
    lok = G(b * f[..., None], 45) / (G(f, 45)[..., None] + 1e-3)
    d = np.abs(mj - lok).max(2)
    m = nd.binary_fill_holes(nd.binary_closing(np.pad(d > 17, 8), iterations=5))[8:-8, 8:-8]
    m = nd.binary_opening(m, iterations=2)
    l, n = nd.label(m)
    H, W = m.shape
    ar = nd.sum(m, l, range(1, n + 1))
    ut = []
    for i, s in enumerate(nd.find_objects(l)):
        y, x = s
        if y.start < 6 or x.start < 6 or y.stop > H - 6 or x.stop > W - 6 or ar[i] < .10 * ar.max():
            continue
        yy, xx = slice(y.start - 5, y.stop + 5), slice(x.start - 5, x.stop + 5)
        a = nd.gaussian_filter(nd.binary_dilation(l[yy, xx] == i + 1, iterations=1).astype(np.float32), 1.2)
        ut.append((int(ar[i]), b[yy, xx] - lok[yy, xx], a[..., None]))
    ut.sort(key=lambda t: -t[0])
    return ut


def tyg(namn, b, fro=0):
    """b = rutan (K, K, 3). Ger en ruta som sluter tätt åt båda hållen."""
    K = len(b)
    q = np.random.default_rng(fro)
    if namn == "rander":
        n = np.arange(K, dtype=np.float32) / K
        v = 6 * n[None] + .035 * np.sin(2 * np.pi * n[:, None]) + .02 * np.sin(2 * np.pi * (3 * n[:, None] + .2)) + .008 * np.sin(2 * np.pi * (7 * n[:, None] + n[None]))
        t = np.clip((np.abs((v % 1) - .5) - .25) / .012 + .5, 0, 1)[..., None]
        return np.array((226, 199, 118), np.float32) * (1 - t) + np.array((236, 233, 224), np.float32) * t
    if namn == "vagor":                                                         # hitta mönstrets egen upprepning på höjden och bredden, klipp där
        for ax in (0, 1):
            g = nd.gaussian_filter(b.mean(2), 2)
            g = g if ax == 0 else g.T
            n, w = len(g), 24
            L = min(range(int(n * .55), n - w), key=lambda L: float(np.abs(g[L:L + w] - g[:w]).mean()))
            a = b if ax == 0 else b.transpose(1, 0, 2)
            t = np.linspace(0, 1, w, dtype=np.float32)[:, None, None]
            u = a[:L].copy()
            u[:w] = a[L:L + w] * (1 - t) + a[:w] * t
            b = u if ax == 0 else u.transpose(1, 0, 2)
            print("   vagor", ax, L)
        return np.asarray(Image.fromarray(b.clip(0, 255).astype("uint8")).resize((K, K), Image.LANCZOS), np.float32)
    bg = np.median(b.reshape(-1, 3), 0)
    S = stamplar(b, bg)
    if namn not in LAGG or not S:
        return None
    rad, kol, par = LAGG[namn]
    med = np.median([s[0] for s in S])
    print('  ', namn, len(S), 'motiv', [s[0] for s in S][:12])
    stor = [s for s in S if s[0] >= med * (.8 if par else .6)]
    liten = [s for s in S if s[0] < med * .8] or stor
    if namn in ("stjarnor", "prick"):
        stor = [s for s in S if abs(s[0] - med) < .12 * med] or S
    ut = np.ones_like(b) * bg
    i = 0
    for r in range(rad):
        for c in range(kol * (2 if par else 1)):
            st = (stor if (r + c) % 2 == 0 else liten) if par else stor
            _, d, a = st[int(q.integers(len(st)))]
            i += 1
            px = K / (kol * (2 if par else 1))
            cx = (c + .5 + (.5 * (r % 2) if not par or namn == 'svamp' else 0)) * px + q.normal(0, .025 if namn != "prick" else .12) * px
            cy = (r + .5) * K / rad + q.normal(0, .03 if namn != "prick" else .12) * K / rad
            h, w = d.shape[:2]
            yy, xx = (np.arange(h) + int(cy - h / 2)) % K, (np.arange(w) + int(cx - w / 2)) % K
            ix = np.ix_(yy, xx)
            ut[ix] = ut[ix] * (1 - a) + (bg + d) * a
    return ut
