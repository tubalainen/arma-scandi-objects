r"""python tools\skola\klader\tif.py <mapp>    bok_* och plagg_* -> SO_Skola_{Bok,Plagg}_{BCR,NMO}.tif i mod\ (BCR = färg + matthet i alfa; NMO = normal xy, metall, skuggning)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
M = Path(sys.argv[1]); UT = Path(__file__).resolve().parents[3] / "mod/SkandinaviskaObjekt/Assets/Structures/Houses/Nordic/Skola/Inredning/Data"
for a in ("bok", "plagg"):
    las = lambda x: Image.open(M / f"{a}_{x}.png")                                               # noqa: E731
    c, r = np.asarray(las("farg").convert("RGB")), np.asarray(las("matt").convert("L")); s = r.shape
    if a == "bok":                                                                               # höjden är 0-1 av 1/900 per enhet = pixlar / 1380 per meter. Motorn visar ytan grövre och blankare än Blender: dämpad efter bild i Workbench
        h = (np.asarray(las("hojd"), np.float32) - 32768) / 900; gy, gx = np.gradient(gaussian_filter(h, .8)); gy, gx = gy * .42, gx * .42; r = (140 + r * .42).astype("uint8"); l = np.sqrt(1 + gx ** 2 + gy ** 2); n = np.stack([-gx / l, gy / l], -1) * .5 + .5; ao = np.clip(1 - np.clip(gaussian_filter(h, 5) - h, 0, 2) * .22, .55, 1); n = (n * 255 + .5).astype("uint8"); ao = (ao * 255).astype("uint8")
    else: n, ao = np.asarray(las("normal").convert("RGB"))[..., :2], np.asarray(las("ao").convert("L"))
    for x, b in (("BCR", np.dstack([c, r])), ("NMO", np.dstack([n, np.zeros(s, "uint8"), ao]))): f = UT / f"SO_Skola_{a.capitalize()}_{x}.tif"; Image.fromarray(b, "RGBA").save(f, compression="tiff_lzw"); print(f.name, b.shape, round(f.stat().st_size / 1e6, 1), "MB")
