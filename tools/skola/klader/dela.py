r"""python tools\skola\klader\dela.py <mapp>    delar varje <plagg>_hojd.png i _grov (blir verklig form) och _fin (blir normalkarta), och lägger UV i npz-filerna."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
sys.path.insert(0, str(Path(__file__).parent)); import yta, vyta, vaska  # noqa: E402
M = Path(sys.argv[1])
for f in M.glob("*_hojd.png"):
    n = f.stem[:-5]; h = np.asarray(Image.open(f), np.float32) - 32768; g = gaussian_filter(h, 5)
    for s, q in (("grov", g), ("fin", h - g)): Image.fromarray((q + 32768).clip(0, 65535).astype("uint16")).save(M / f"{n}_{s}.png")
    if (M / f"{n}.npz").exists(): d = np.load(M / f"{n}.npz"); u = d["UV"]; np.save(M / f"{n}_uv.npy", (vyta if n in {**vaska.VASKA, **vaska.KUDDE} else yta).uv(u[..., 0], u[..., 1], np.round(u[..., 2])).astype("f4"))
    print(n)
