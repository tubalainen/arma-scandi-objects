r"""python tools\forskola\barnplagg\dela.py <mapp>    höjd -> grov form och fin normalkarta, UV i barnplaggens skala (som skolans dela.py)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import importlib.util as U
s = U.spec_from_file_location("barnyta", Path(__file__).with_name("yta.py")); B = U.module_from_spec(s); s.loader.exec_module(B); M = Path(sys.argv[1])
for n in B.FARG:
    h = np.asarray(Image.open(M / f"{n}_hojd.png"), np.float32) - 32768; g = gaussian_filter(h, 5)
    for k, q in (("grov", g), ("fin", h - g)): Image.fromarray((q + 32768).clip(0, 65535).astype("uint16")).save(M / f"{n}_{k}.png")
    d = np.load(M / f"{n}.npz")["UV"]; np.save(M / f"{n}_uv.npy", B.Y.uv(d[..., 0], d[..., 1], np.round(d[..., 2])).astype("f4")); print(n)
