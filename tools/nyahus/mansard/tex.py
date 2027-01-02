r"""python tools\nyahus\mansard\tex.py   Panelen i gråton (snitt 1,0 gånger tonen i mat.py) ur förskolans, med samma ådring och samma slitage nertill."""
from pathlib import Path
import numpy as np
from PIL import Image
RT = Path(__file__).resolve().parents[3]; A, B = RT / ".tmp/forskola/tex", RT / ".tmp/nyahus/in"
L = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); S = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)
i = Image.open(A / "SO_Fsk_Panel_BCR.tif"); k = i.getbands(); a = np.asarray(i.resize((1024, 2048), Image.LANCZOS)).astype("f4") / 255
q = L(a[..., :3]); g = q @ (.30, .59, .11); m = np.median(g); t = np.clip(g / m, .25, 1.35)                 # ljus och mörker runt mitten
v = np.stack([t ** p for p in (.55, .58, .66)], -1) * .86                                                    # målad yta: svagare kontrast än faluröd, smutsen drar åt brunt
ut = np.dstack([S(np.clip(v, 0, 1)), a[..., 3:]]) if len(k) > 3 else S(np.clip(v, 0, 1))
Image.fromarray((np.clip(ut, 0, 1) * 255 + .5).astype("u1"), i.mode).save(B / "SO_Man_Panel_BCR.tif"); n = Image.open(A / "SO_Fsk_Panel_NMO.tif"); n.resize((1024, 2048), Image.LANCZOS).save(B / "SO_Man_Panel_NMO.tif")
print("klart", i.mode, n.mode, (ut[..., :3].mean((0, 1)) * 255).round())
