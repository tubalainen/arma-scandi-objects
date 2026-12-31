r"""Etapp 3 (ärende 17): de bakade .npy från saga_spel.py blir texturer.   python tools\miljo\saga_tex.py <mapp med e3_*.npy> <ut-mapp> [karta ...]
SO_Miljo_Sg<karta>_BCR (alfa = strävhet), _NMO (R/G normal, B metall, alfa AO) och _EM för det som lyser. Bara processorn, inget grafikkort.
Tomrummet mellan bitarna fylls från närmaste bakade bildpunkt, annars blöder svart och blankt in på håll."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
IN, UT, VAL = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
UT.mkdir(parents=True, exist_ok=True)
sr = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055)
b8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype("uint8")


def fyll(fylld):
    """Index till närmaste fyllda bildpunkt, steg för steg utåt (1, 2, 4 ... räcker inte för raka kanter, därför ett steg i taget nära och glesare långt ut)."""
    h, w = fylld.shape
    ix = np.arange(h * w, dtype=np.int64).reshape(h, w)
    ix[~fylld] = -1
    for steg in (*[1] * 24, 2, 2, 4, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048):
        if (ix >= 0).all():
            break
        for ax in (0, 1):
            for d in (steg, -steg):
                g = np.roll(ix, d, ax)
                m = (ix < 0) & (g >= 0)
                ix[m] = g[m]
    return np.maximum(ix, 0)


def spara(namn, rgb, a=None):
    x = np.dstack([rgb, a]) if a is not None else rgb
    Image.fromarray(b8(x), "RGB" if a is None else "RGBA").save(UT / f"SO_Miljo_{namn}.tif", compression=None)


for f in sorted(IN.glob("e3_*_farg.npy")):
    k = f.stem[3:-5]
    if VAL and k not in VAL:
        continue
    L = lambda q: np.load(IN / f"e3_{k}_{q}.npy").astype(np.float32)
    n = L("normal")
    fylld = n.max(2) > .01                                                  # en bakad normal är aldrig helt svart
    ix = fyll(fylld)
    H = lambda x: x.reshape(-1, *x.shape[2:])[ix]
    c, ao = H(L("farg")), H(L("ao"))
    spara(f"Sg{k}_BCR", sr(c), H(L("stravt")))
    spara(f"Sg{k}_NMO", np.dstack([H(n)[..., :2], H(L("metall"))]), .35 + .65 * ao)
    if (IN / f"e3_{k}_lys.npy").exists():
        ton = c / np.maximum(c.max(2, keepdims=True), .02)                  # rött plastljus lyser rött, papperslyktan i tryckets färger
        spara(f"Sg{k}_EM", sr(H(L("lys"))[..., None] * ton * np.array((1., .74, .45), np.float32)))
    print("TEX", k, n.shape[:2], "bakat", round(float(fylld.mean()), 3), "ljushet", round(float(sr(c)[fylld].mean() * 255)))

if not VAL or "Gravljus" in VAL:                                            # sotglas: v = 0 nere, 1 uppe (saga_spel.sotuv)
    rn, N = np.random.default_rng(5), 512
    br = sum(np.asarray(Image.fromarray(rn.random((s, s)).astype(np.float32)).resize((N, N), Image.BICUBIC)) / 2 ** i for i, s in enumerate((5, 11, 23, 47))) / 1.875
    kant = np.clip(np.abs(np.arange(N) / N - .5) * 8 - 3, 0, 1)[None]        # vänster och höger kant ska passa ihop
    br = br * (1 - kant) + (br[:, :1] + br[:, -1:]) / 2 * kant
    v = 1 - (np.arange(N) + .5)[:, None] / N + (br - .5) * .55
    mj = lambda a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    sot, jord, damm = mj(.56, 1.05), mj(.26, -.06), np.clip((br - .42) / .3, 0, 1) * .5
    c = np.array((.30, .30, .27))[None, None] * np.ones((N, N, 1))
    c = c * (1 - jord[..., None]) + np.array((.17, .14, .095)) * jord[..., None]
    c = c * (1 - sot[..., None]) + np.array((.020, .018, .015)) * sot[..., None]
    spara("SgSotglas_BCR", sr(c), .12 + .6 * np.maximum(sot, jord))
    spara("SgSotglas_A", np.repeat(np.clip(.07 + .12 * damm + .66 * sot + .50 * jord, 0, 1)[..., None], 3, 2))
