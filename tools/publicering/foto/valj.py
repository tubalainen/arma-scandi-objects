r"""Väljer, beskär (16:9, 1920x1080) och numrerar Workshop-bilderna ur .tmp\foto. Omslaget görs av omslag.py. python valj.py publicering_1.0.4"""
import sys
from pathlib import Path
from PIL import Image, ImageFilter
ROOT = Path(__file__).resolve().parents[3]; F, UT = ROOT / ".tmp/foto", ROOT / sys.argv[1]
# namn: (bild, vänsterkant 0-1 av det lediga utrymmet, zoom, höjdläge 0-1)
B = {"mack": ("butiker/foto_mack_a", .5, 1.25, .55), "mack_inne": ("butiker/foto_mack_i_kassa", .5, 1, 0),
     "systembolaget": ("butiker/foto_bolag_a", .72, 1.32, .4), "systembolaget_inne": ("butiker/foto_bolag_i_hyllor", .5, 1, 0),
     "cipca": ("butiker/foto_butik_a", .62, 1.2, .45), "cipca_inne": ("butiker/foto_butik_i_mejeri", .5, 1, 0),
     "polis_se": ("nya/foto_Polishus_SE_entre", .85, 1.15, .8), "polis_inne": ("nya/foto_Polishus_SE_i_reception", .1, 1, 0),
     "station": ("butiker/foto_omslag_a", .53, 1.3, .5), "arrest": ("nya/foto_Polishus_SE_i_arrest", .5, 1, 0),
     "radhus": ("gamla/foto_radhus_2", .45, 1.1, .7), "lamellhus": ("gamla/foto_lamellhus_1", .9, 1.1, .8)}


def bild(n):
    p, x, z, y = B[n]; im = Image.open(F / (p + ".png")).convert("RGB"); h = im.height / z; b = h * 16 / 9
    l, t = (im.width - b) * x, (im.height - h) * y
    return im.crop((round(l), round(t), round(l + b), round(t + h))).resize((1920, 1080), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 50, 2))


ut = UT / "skarmbilder"; ut.mkdir(parents=True, exist_ok=True)
for f in ut.glob("*.jpg"):
    f.unlink()
for i, n in enumerate(B, 1):
    bild(n).save(ut / f"{i:02}_{n}.jpg", quality=92)
