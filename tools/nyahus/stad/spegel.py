r"""Spegelns bild: ett rum av samma sort, spegelvänt och suddat, ur vår egen skärmbild.   python tools\nyahus\stad\spegel.py   -> .tmp\nyahus\in\SO_Stad_Spegel_BCR.tif"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
ROOT = Path(__file__).resolve().parents[3]; T = ROOT / ".tmp/nyahus"; N = 256
im = Image.open(T / "spel/stad/shots/i_b_i_tv.png").convert("RGB"); w, h = im.size; x0, y0, bw, bh = w * .1505, h * .109, w * .653, h * .584
a = np.asarray(im.crop((int(x0 + bw * .37), int(y0 + bh * .04), int(x0 + bw * .37 + bh * .84 * .72), int(y0 + bh * .76))).transpose(Image.FLIP_LEFT_RIGHT).resize((524, 624), Image.LANCZOS).crop((8, 112, 238, 386)).resize((N, N), Image.LANCZOS), "f4")          # bara dörr, hörn och vägg: passar alla rum
a = np.dstack([G(a[..., i], 5, mode="nearest") for i in range(3)]); L = a @ (.299, .587, .114); a = (a * .55 + L[..., None] * .45) * (.62, .645, .64)
y, x = np.mgrid[:N, :N] / (N - 1); kant = np.minimum.reduce([x, y, 1 - x, 1 - y]); a *= (1 - .30 * np.exp(-kant / .025))[..., None]          # åldrad kant
p = G(np.random.default_rng(5).normal(size=(N, N)), 14); a += (p / p.std() * 2.2)[..., None]                                              # svag dimma av damm
Image.fromarray(np.dstack([a, np.full((N, N), .38 * 255)]).clip(0, 255).astype("uint8"), "RGBA").save(T / "in/SO_Stad_Spegel_BCR.tif"); print(a.mean((0, 1)).round(), a.max().round())
