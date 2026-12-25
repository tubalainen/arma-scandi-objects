r"""Slitna färgytor för korvkioskens och bensinmackens fasader (ägaren 2026-12-23: "inte helt nymålade och kritvita",
men välskött: "inte lika slitna och nedgångna som vanillahusen, detta är Sverige").

    python tools\slitage\make_slitage.py    -> Assets\Structures\Commercial\Nordic\Slitage\Data\SO_Slitage_*_BCR.tif

Vagg   4 x 4 m, mitten = marken: svag smuts vid sockeln, svaga rinnmärken, matt färg. Modellernas UV är meter / 2,
       så materialet ska ha TilingU/V 0.5.
Allman 4 x 4 m utan upp och ner: samma färg utan sockelsmuts, för band, tak och småytor.
Ljusheten sitter i materialets Color, texturerna är nära vita. Alfa = strävhet. Importeras med import_asset.py --texture.
"""
from pathlib import Path
import numpy as np
from PIL import Image
OUT = Path(__file__).resolve().parents[2] / "mod/SkandinaviskaObjekt/Assets/Structures/Commercial/Nordic/Slitage/Data"
S = 2048
R = np.random.default_rng(7)


def brus(fx, fy, okt=4):
    """Sömlöst brus 0..1 med fx, fy vågor per sida."""
    ut, amp = np.zeros((S, S)), 1.0
    for _ in range(okt):
        g = R.random((fy, fx))
        g = np.pad(g, ((0, 1), (0, 1)), mode="wrap")
        y, x = np.arange(S) * fy / S, np.arange(S) * fx / S
        i, j = y.astype(int), x.astype(int)
        t = lambda v: v * v * (3 - 2 * v)
        a, b = t(y - i)[:, None], t(x - j)[None]
        ut += amp * ((g[i][:, j] * (1 - b) + g[i][:, j + 1] * b) * (1 - a) + (g[i + 1][:, j] * (1 - b) + g[i + 1][:, j + 1] * b) * a)
        amp, fx, fy = amp * .5, min(fx * 2, S), min(fy * 2, S)
    ut -= ut.min()
    return ut / ut.max()


steg = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))


def yta(sockel):
    c = np.ones((S, S, 3)) * .90
    blek = brus(3, 3, 5)
    c *= (1 - .16 * (blek - .5))[..., None]
    c *= (1 - .07 * (brus(40, 40, 4) - .5))[..., None]
    smuts = np.array([.40, .34, .26])
    def lagg(m, f=smuts):
        nonlocal c
        c = c * (1 - m[..., None]) + c * f * m[..., None]
    lagg(.12 * steg(brus(6, 5, 6), .45, .95))                                   # allmän smutsfilm i fläckar
    rinn = steg(brus(70, 2, 4), .56, .82) * steg(brus(5, 2, 2), .35, .75)        # lodräta rinnmärken
    lagg(.17 * rinn)
    h = (S - 1 - np.arange(S)) / S * 4                                           # höjd i meter
    if sockel:
        kant = .25 + .30 * brus(9, 1, 5)[0]                                      # sockelsmutsens överkant längs väggen
        m = np.clip(1 - h[:, None] / kant[None], 0, 1) ** 1.3
        lagg(.40 * m * (.55 + .45 * brus(60, 60, 4)))
        sta = steg(brus(260, 260, 2), .74, .82) * np.clip(1 - h[:, None] / .95, 0, 1)   # stänk
        lagg(.25 * sta)
    flaga = steg(brus(55, 55, 5), .80, .82) * steg(brus(4, 4, 3), .6, .8)         # små färgsläpp
    c = c * (1 - .4 * flaga[..., None]) + np.array([.36, .33, .30]) * .4 * flaga[..., None]
    ra = np.clip(.62 + .18 * (blek - .5) + .22 * (1 - c.mean(2) / .9), 0, 1)
    s = np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055)
    if sockel:                                                                   # modellernas V är 1 - höjd/2: marken hamnar mitt i bilden
        s, ra = np.roll(s, -S // 2, 0), np.roll(ra, -S // 2, 0)
    return Image.fromarray((np.dstack([s, ra]) * 255 + .5).clip(0, 255).astype("uint8"), "RGBA"), c.mean((0, 1))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n, k in (("Vagg", True), ("Allman", False)):
        im, m = yta(k)
        im.save(OUT / f"SO_Slitage_{n}_BCR.tif")
        print(n, "linjärt medel", m.round(3))
