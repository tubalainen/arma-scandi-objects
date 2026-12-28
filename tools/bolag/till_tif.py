"""Bakade .npy -> TIF (LZW) med alfa: python tools\\bolag\\till_tif.py <mapp>"""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
U = Path(sys.argv[1])
for n in "AB":
    for k in ("BCR", "NMO"):
        a = np.load(U / f"Inred{n}_{k}.npy"); Image.fromarray(a, "RGBA").save(U / f"SO_Bolag_Inred{n}_{k}.tif", compression="tiff_lzw"); print(n, k, a.shape, a.reshape(-1, 4).mean(0).round())
shutil.copyfile(Path(__file__).resolve().parents[2] / ".tmp/bolag/ut/SO_Bolag_Varor_BCR.tif", U / "SO_Bolag_Varor_BCR.tif")
