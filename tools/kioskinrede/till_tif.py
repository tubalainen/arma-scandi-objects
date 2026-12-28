r"""Bakade .npy -> 8-bitars TIF (LZW) med alfa, som spelets import vill ha: python tools\kioskinrede\till_tif.py <mapp>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
UT = Path(sys.argv[1])
for n in ("InredA", "InredB", "InredC"):
    for k in ("BCR", "NMO"):
        a = np.load(UT / f"{n}_{k}.npy")
        Image.fromarray(a, "RGBA").save(UT / f"SO_Smaobjekt_{n}_{k}.tif", compression="tiff_lzw")
        print(n, k, a.shape, "medel", a.reshape(-1, 4).mean(0).round())
g = UT / "SO_Smaobjekt_InredGrafik_BCR.tif"
im = Image.open(g)
if im.info.get("compression") != "tiff_lzw":
    im = Image.fromarray(np.array(im))                       # släpper filen före skrivningen
    im.save(g, compression="tiff_lzw")
print("TIF OK")
