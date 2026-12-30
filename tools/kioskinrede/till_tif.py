r"""Bakade .npy -> 8-bitars TIF (LZW) med alfa, som spelets import vill ha: python tools\kioskinrede\till_tif.py <mapp> [utmapp]
Den bakade skuggan lättas här (ärende 53, A10): bakom saker blev den helt svart, och det syntes som svarta rutor när sakerna försvann på håll."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
UT = Path(sys.argv[1]); TILL = Path(sys.argv[2]) if len(sys.argv) > 2 else UT
AO_MIN, FARG_BAKAD, FARG_KVAR = .50, .28, .10            # svagaste värde i skuggkanalen; baka.py lägger .28 av skuggan i färgen, här blir det .10


def latta(bcr, nmo):
    """Samma bild med kortare, svagare kontaktskugga: 8-bitars BCR (sRGB) och NMO med skuggan i alfa."""
    ao = nmo[..., 3].astype(np.float32) / 255
    c = bcr[..., :3].astype(np.float32) / 255
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    c *= ((1 - FARG_KVAR + FARG_KVAR * ao) / (1 - FARG_BAKAD + FARG_BAKAD * ao))[..., None]
    c = np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055)
    b, n = bcr.copy(), nmo.copy()
    b[..., :3] = (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)
    n[..., 3] = ((AO_MIN + (1 - AO_MIN) * ao) * 255 + .5).astype(np.uint8)
    return b, n


for n in ("InredA", "InredB", "InredC"):
    par = latta(*(np.load(UT / f"{n}_{k}.npy") for k in ("BCR", "NMO")))
    for k, a in zip(("BCR", "NMO"), par):
        Image.fromarray(a, "RGBA").save(TILL / f"SO_Smaobjekt_{n}_{k}.tif", compression="tiff_lzw")
        print(n, k, a.shape, "medel", a.reshape(-1, 4).mean(0).round())
g = UT / "SO_Smaobjekt_InredGrafik_BCR.tif"
im = Image.open(g)
if im.info.get("compression") != "tiff_lzw":
    im = Image.fromarray(np.array(im))                       # släpper filen före skrivningen
    im.save(g, compression="tiff_lzw")
print("TIF OK")
