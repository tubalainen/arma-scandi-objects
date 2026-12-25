r"""Tolv reklamaffischer (A1) för påhittade svenska produkter -> Assets/.../Station/Data/SO_Reklam_<namn>_BCR.tif

    python tools\station\make_reklam.py
Bilderna i reklam\ är gjorda med Nano Banana 3 via PixelDojo (2026-12-22). Alla märken är påhittade.
Bladet ligger i x 0..683 av 1024 i vanillas A1-textur (mätt i tools\tavlor\rekvisita2.py), alfa behålls därifrån.
"""
from pathlib import Path
from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = ROOT / "mod/SkandinaviskaObjekt/Assets/Structures/Infrastructure/Nordic/Station/Data"
NAMES = sorted(p.stem for p in (HERE / "reklam").glob("*.png"))

if __name__ == "__main__":
    van = Image.open(ROOT / ".tmp/tavlor/van2/Poster_motoservisnehoda02_BCR.png").convert("RGBA")
    for n in NAMES:
        m = ImageOps.fit(Image.open(HERE / "reklam" / f"{n}.png").convert("RGB"), (1448, 2048), Image.LANCZOS).resize((684, 1024), Image.LANCZOS)
        rgb = van.convert("RGB")
        rgb.paste(m, (0, 0))
        out = Image.merge("RGBA", (*rgb.split(), van.getchannel("A")))
        p = DATA / f"SO_Reklam_{n}_BCR.tif"
        if not p.exists() or Image.open(p).tobytes() != out.tobytes():
            out.save(p, compression="tiff_lzw")
    print(len(NAMES), NAMES)
