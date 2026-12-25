"""Far-LOD (MLOD) textures for the PaintingBig_02 and PaintingSmall_02 frames.

Why: these two frames have their own MLOD texture, a baked front view of the frame whose canvas is
empty (Big_02: dark glass, Small_02: white). Without an own MLOD material a picture in these
frames shows an empty frame at a distance (reported for SO_Tavla_Big_Molnet, 2026-12-22).

The baked front sits in the lower left of the vanilla MLOD atlas; canvas rects measured on the
decoded vanilla textures (.tmp/tavlor/van3, edds2png.py):
  PaintingBig_02_Mlod_BCR    512 x 512 : canvas x 24..227, y 307..442 (landscape: the portrait
                                          picture lies rotated by 90 degrees, ROT_BIG02)
  PaintingSmall_02_BCR      1024 x1024 : canvas x 36..374, y 741..965 (landscape, not rotated)

  python tools/tavlor/mlod02.py [rot]      rot = PIL rotate angle for Big_02 (90 or -90)
Writes mod/.../Tavlor/Data/SO_Tavla_<name>_MLOD_BCR.tif for every picture in those frames.
"""
import json, os, sys
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VAN = os.path.join(ROOT, '.tmp', 'tavlor', 'van3')
SRC = os.path.join(ROOT, '.tmp', 'tavlor', 'src')
OUT = os.path.join(ROOT, 'mod', 'SkandinaviskaObjekt', 'Assets', 'Props', 'Decorations', 'Tavlor', 'Data')
ROT_BIG02 = int(sys.argv[1]) if len(sys.argv) > 1 else 90   # +90 verified in WB 2026-12-22 (Molnet upright, -90 upside down)

MLOD = {  # frame: (decoded vanilla MLOD png, scale, canvas rect x0,y0,x1,y1 inclusive, rotate)
    'PaintingBig_02': ('big02_mlod.png', 2, (0, 4, 415, 281), ROT_BIG02),
    'PaintingSmall_02': ('small02_mlod.png', 1, (36, 741, 374, 965), 0),
}


def build(p):
    png, sc, (x0, y0, x1, y1), rot = MLOD[p['frame']]
    atlas = Image.open(os.path.join(VAN, png)).convert('RGBA')
    atlas = atlas.resize((atlas.width * sc, atlas.height * sc), Image.LANCZOS)
    w, h = (x1 - x0 + 1) * sc, (y1 - y0 + 1) * sc
    m = Image.open(os.path.join(SRC, p['motif'])).convert('RGB')
    if rot:
        m = ImageOps.fit(m, (h, w), Image.LANCZOS, centering=tuple(p.get('centering', (0.5, 0.5)))).rotate(rot, expand=True)
    else:
        m = ImageOps.fit(m, (w, h), Image.LANCZOS, centering=tuple(p.get('centering', (0.5, 0.5))))
    r, g, b, a = atlas.split(); rgb = Image.merge('RGB', (r, g, b)); rgb.paste(m, (x0 * sc, y0 * sc))
    out = Image.merge('RGBA', (*rgb.split(), a))
    path = os.path.join(OUT, f"SO_Tavla_{p['name']}_MLOD_BCR.tif")
    out.save(path, compression='tiff_lzw')
    return path


if __name__ == '__main__':
    for p in json.load(open(os.path.join(HERE, 'tavlor.json'), encoding='utf-8'))['pictures']:
        if p['frame'] in MLOD:
            print(os.path.relpath(build(p), ROOT))
