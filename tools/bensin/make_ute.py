r"""Mackens ytor utomhus: tegelfasad och skärmtakets undertak, fräscha men inte nymålade (ägaren 2026-12-28).

    python tools\bensin\make_ute.py [mapp]   -> SO_Bensin_Tegel_BCR/_NMO.tif, SO_Bensin_Undertak_BCR/_NMO.tif

Tegel     4 x 4 m, marken (y = 0) mitt i bilden som i make_inne.py: rödbrunt fasadtegel 240 x 52 mm, löpförband, ljusgrå fog, stänk och jord nertill,
          svaga rinnspår uppifrån. Tiling 0.5.
Undertak  2 x 2 m lackerad plåt i lameller 20 cm, svagt smutsad i skarvarna. Tiling 1.
"""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_inne as mi  # noqa: E402
from make_inne import R, blanda, brus, lin, spara, steg  # noqa: E402


def nmo(namn, h, styrka, ao):
    """h = höjd i bildpunkter; normal ur lutningen (samma tecken som InneVagg)."""
    gx, gy = np.gradient(h, axis=1) * styrka, np.gradient(h, axis=0) * styrka
    nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    n = np.stack([-gx * nz * .5 + .5, gy * nz * .5 + .5, np.zeros_like(nz), ao], -1)
    Image.fromarray((n * 255 + .5).clip(0, 255).astype("uint8"), "RGBA").save(mi.UT / f"SO_Bensin_{namn}_NMO.tif", compression=None)


def tegel(S=4096, nx=16, ny=64):
    bx, by = S // nx, S // ny                                                     # 25 x 6,25 cm med fog
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    x += 5 * (brus(S, 60, 120, 3) - .5)
    y += 5 * (brus(S, 60, 120, 3) - .5)
    rad = np.floor(y / by).astype(int) % ny
    xs = x + (rad % 2) * bx / 2
    kol = np.floor(xs / bx).astype(int) % nx
    dx, dy = np.minimum(xs % bx, bx - xs % bx), np.minimum(y % by, by - y % by)
    fog = 5.2                                                                     # halva fogen, 5 mm
    d = np.minimum(dx, dy) - fog + 2.0 * (brus(S, 500, 500, 2) - .5)
    sten = steg(d, 0, 3.0)
    ton = R.random((ny, nx))[rad, kol].astype(np.float32)
    ton2 = R.random((ny, nx))[rad, kol].astype(np.float32)
    c = lin([150, 84, 62])[None, None] * np.ones((S, S, 1))
    c = blanda(c, lin([172, 104, 76]), steg(ton, .45, 1.0))
    c = blanda(c, lin([112, 62, 50]), .85 * steg(ton2, .80, .92))                 # enstaka mörkbrända
    c *= (1 + .22 * (brus(S, 300, 500, 3) - .5) + .12 * (brus(S, 24, 30, 4) - .5))[..., None]
    c = blanda(c, lin([92, 58, 50]), .5 * steg(brus(S, 520, 520, 1), .80, .90))   # sandkorn
    f = lin([168, 162, 150])[None, None] * (1 + .20 * (brus(S, 420, 420, 2) - .5))[..., None]
    c = f * (1 - sten[..., None]) + c * sten[..., None]
    h = ((S - 1 - np.arange(S)) / S * 4)[:, None]
    jord = np.array([.60, .54, .46])
    c = blanda(c, c * jord, .55 * np.clip(1 - (h - .10) / (.22 + .28 * brus(S, 12, 1, 5)[:1]), 0, 1) ** 1.3 * (.5 + .5 * brus(S, 80, 80, 3)))
    c = blanda(c, c * jord, .30 * steg(brus(S, 90, 2, 4), .58, .9) * steg(h, 1.0, 3.6))   # rinnspår under takbandet
    c = blanda(c, c * jord, .22 * steg(brus(S, 4, 4, 5), .5, .95))
    c = blanda(c, lin([198, 188, 174]), .16 * steg(brus(S, 7, 6, 6), .66, .95) * steg(2.2 - h, 0, 1.6))   # lite kalkutslag
    rulla = lambda a: np.roll(a, -S // 2, 0)                                      # marken mitt i bilden (Tiling 0.5)
    spara("Tegel", rulla(c), rulla(.80 + .10 * (1 - sten) - .06 * ton))
    hj = cv2.GaussianBlur((steg(d, -1, 6) * 7 + 1.1 * brus(S, 600, 600, 2) * sten).astype(np.float32), (0, 0), 1.0)
    nmo("Tegel", rulla(hj), .55, rulla(.72 + .27 * sten))


def undertak(S=2048, n=10):
    P = S / n
    x = np.arange(S, dtype=np.float32)
    e = np.minimum(x % P, P - x % P)[None] * np.ones((S, 1), np.float32)
    ton = (1 + .05 * (R.random(n)[(x // P).astype(int)] - .5))[None, :, None]
    c = lin([206, 203, 194])[None, None] * np.ones((S, S, 1)) * ton
    c *= (1 + .08 * (brus(S, 4, 3, 5) - .5))[..., None]
    c = blanda(c, c * np.array([.55, .50, .44]), .45 * np.exp(-(e / 16) ** 2) * (.4 + .6 * brus(S, 20, 6, 4)))
    c = blanda(c, c * np.array([.70, .65, .58]), .30 * steg(brus(S, 6, 5, 6), .55, .95))
    c = blanda(c, np.array([.05, .05, .05]), .75 * (e < 3))
    spara("Undertak", c, .42 + .12 * brus(S, 8, 8, 4))
    nmo("Undertak", cv2.GaussianBlur((steg(e, 0, 14) * 9).astype(np.float32), (0, 0), 1.5), .5, .80 + .19 * steg(e, 0, 14))


if __name__ == "__main__":
    {"tegel": tegel, "undertak": undertak}[sys.argv[2]]() if len(sys.argv) > 2 else (tegel(), undertak())
