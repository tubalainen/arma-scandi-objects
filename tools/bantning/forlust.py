r"""Vad syns av att halvera en bild? Jämför varje bild med en halverad och uppskalad kopia, i rutor om 64 pixlar, bara där någon yta använder bilden.

    python tools\bantning\forlust.py     -> .tmp\bantning\forlust.json: {bild: [w, h, MB, medel, p95, p99.5, värsta rutans x, y]}   (skillnad i steg av 255)
"""
import json, struct, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import underlag as U, fyll as F  # noqa: E402


def en(a):
    b, l = a; im = Image.open((U.MOD / b).with_suffix(".tif")); im = im.convert("RGB") if im.mode != "L" else im; w, h = im.size
    x = np.asarray(im, "f4"); y = np.asarray(im.resize((w // 2, h // 2), Image.BOX).resize((w, h), Image.BILINEAR), "f4"); d = (x - y) ** 2; d = d if d.ndim == 2 else d.mean(2)
    m = F.karta(l, w, h) if l else None; v = np.ones((h, w), "f4") if m is None else np.repeat(np.repeat(m, 4, 0), 4, 1).astype("f4")
    s = lambda q: q[:h // 64 * 64, :w // 64 * 64].reshape(h // 64, 64, w // 64, 64).sum((1, 3))
    n = s(v); e = np.sqrt(s(d * v) / np.maximum(n, 1)); e[n < 400] = 0; k = e[n >= 400]
    if not len(k): k = np.zeros(1)
    j = int(e.argmax()); return b, [w, h, (U.MOD / b).stat().st_size / 1e6, float(np.sqrt((k ** 2).mean())), float(np.percentile(k, 95)), float(np.percentile(k, 99.5)), j % e.shape[1] * 64, j // e.shape[1] * 64]


if __name__ == "__main__":
    Z, _ = U.anvandning(); J = []
    for p in sorted(U.MOD.rglob("*.edds"), key=lambda p: -p.stat().st_size):
        b = p.relative_to(U.MOD).as_posix()
        if p.stat().st_size > 6e5 and not b.startswith("UI/"): J.append((b, Z.get(b, [])))
    with ProcessPoolExecutor(6) as ex: o = dict(ex.map(en, J))
    (U.TMP / "forlust.json").write_text(json.dumps(o, indent=0)); print(len(o))
