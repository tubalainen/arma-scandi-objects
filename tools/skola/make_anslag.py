"""Anslagstavlornas papper: vanilla NoticeBoard_Motor_Pool-meshen visar rutor ur NoticeBoardCork_01_US_BCR.
Vi ritar om den texturen med våra affischer/tavlor i samma rutor (tre varianter A, B, C)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / ".tmp/skola/post/us.png"                      # avkodad vanilla-textur (edds2png)
T = ROOT / "mod/SkandinaviskaObjekt/Assets/Props/Decorations/Tavlor/Data/"
OUT = ROOT / "mod/SkandinaviskaObjekt/Assets/Structures/Houses/Nordic/Skola/Data/"
R = {"banner": (63, 38, 566, 165), "sheet": (617, 38, 976, 522), "p1": (62, 188, 309, 354), "p2": (319, 191, 565, 354),
     "p3": (64, 364, 309, 521), "p4": (319, 364, 565, 521), "map": (63, 546, 669, 992), "logo": (701, 546, 863, 706)}


def motif(name):
    im = Image.open(T / f"SO_Tavla_{name}_BCR.tif").convert("RGB")
    W, H = im.size
    edge = 0.641 if name.startswith("Small_") else 0.68
    return im.crop((0, 0, int(W * edge), H))


def fill(base, box, img, align="center"):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    iw, ih = img.size
    s = max(w / iw, h / ih)
    img = img.resize((max(w, round(iw * s)), max(h, round(ih * s))), Image.LANCZOS)
    ox = (img.width - w) // 2
    oy = 0 if align == "top" else (img.height - h) // 2
    base.paste(img.crop((ox, oy, ox + w, oy + h)), (x0, y0))


def banner(base, text):
    x0, y0, x1, y1 = R["banner"]
    paper = base.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(25))
    d = ImageDraw.Draw(paper)
    size = 90
    while size > 10:
        f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", size)
        b = f.getbbox(text)
        if b[2] - b[0] < (x1 - x0) * 0.9 and b[3] - b[1] < (y1 - y0) * 0.62:
            break
        size -= 2
    d.text(((x1 - x0 - (b[2] - b[0])) / 2 - b[0], (y1 - y0 - (b[3] - b[1])) / 2 - b[1]), text, font=f, fill=(60, 85, 135))
    base.paste(paper, (x0, y0))


VARIANTS = {
    "A": dict(banner="ELEVRÅDET INFORMERAR", sheet="Big_AffischArvikafestivalen2004",
              map=("Big_AffischDansband", "Big_AffischMidsommar"),
              photos=("Big_Molnet", "Big_Tuvstarr", "Small_RottHus", "Small_AlgSkogsbryn"), logo="Small_Dalahast"),
    "B": dict(banner="SKOLAN INFORMERAR", sheet="Big_AffischNationaldag",
              map=("Big_AffischNorrland", "Small_AffischFika"),
              photos=("Small_Midsommardans", "Big_Molnet", "Small_AlgSkogsbryn", "Big_Tuvstarr"), logo="Small_AffischAllemansratten"),
    "C": dict(banner="AKTUELLT", sheet="Big_AffischSocialmoderaterna",
              map=("Small_AffischKraftskiva", "Small_AffischLoppis"),
              photos=("Small_RottHus", "Small_Midsommardans", "Big_Tuvstarr", "Big_Molnet"), logo="Small_Dalahast"),
}
for v, c in VARIANTS.items():
    base = Image.open(SRC).convert("RGB")
    ImageDraw.Draw(base).rectangle((880, 540, 960, 610), fill=(128, 128, 128))   # "US"-texten bort
    banner(base, c["banner"])
    fill(base, R["sheet"], motif(c["sheet"]))
    x0, y0, x1, y1 = R["map"]
    mid = (x0 + x1) // 2
    ImageDraw.Draw(base).rectangle(R["map"], fill=(128, 128, 128))
    fill(base, (x0, y0, mid - 4, y1), motif(c["map"][0]))
    fill(base, (mid + 4, y0, x1, y1), motif(c["map"][1]))
    for k, n in zip(("p1", "p2", "p3", "p4"), c["photos"]):
        fill(base, R[k], motif(n))
    fill(base, R["logo"], motif(c["logo"]), "top")
    rgba = base.convert("RGBA")
    rgba.save(OUT / f"SO_Skola_Anslag{v}_BCR.tif", compression=None)
    base.resize((512, 512)).save(ROOT / f".tmp/skola/post/anslag_{v}.png")
    print("wrote", v)
