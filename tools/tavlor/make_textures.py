"""Put each motif into the canvas area of the vanilla painting atlas and write *_BCR.tif into the mod.

The vanilla painting textures are atlases: the canvas sits in the top-left rectangle, the rest
holds frame and backing pieces. The canvas rectangles were measured by diffing V1/V2/V3 of each
frame (pixels that change between variants), see NOTES.md. Only the RGB of the canvas rect is
replaced; alpha (roughness) and every other pixel stay vanilla. The atlas is scaled up 2x so the
picture is sharper; UVs are normalised, so the mapping does not change.

  python tools/tavlor/make_textures.py   (from the project root)
"""
import json, os
from PIL import Image, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
VAN = os.path.join(ROOT, '.tmp', 'tavlor', 'png')          # decoded vanilla V1 atlases (edds2png.py)
SRC = os.path.join(ROOT, '.tmp', 'tavlor', 'src')          # motifs
OUT = os.path.join(ROOT, 'mod', 'SkandinaviskaObjekt', 'Assets', 'Props', 'Decorations', 'Tavlor', 'Data')

# frame -> (atlas size, canvas rect w,h at atlas size, top-left origin)
FRAMES = {
    'PaintingBig_01':   (1024, (1024, 610)),   # 1000 x 620 mm, landscape
    'PaintingSmall_02': (512,  (512, 367)),    # 650 x 450 mm, landscape
    'PaintingSmall_01': (1024, (655, 1024)),   # 400 x 600 mm, portrait
    'PaintingBig_02':   (512,  (348, 512)),    # 550 x 770 mm, portrait
}

# name, frame, motif file, centering (x, y) for the crop
PICTURES = json.load(open(os.path.join(os.path.dirname(__file__), 'tavlor.json'), encoding='utf-8'))['pictures']


def build(p, scale=2):
    size, (cw, ch) = FRAMES[p['frame']]
    atlas = Image.open(os.path.join(VAN, f"{p['frame']}_V1_BCR.png")).convert('RGBA')
    atlas = atlas.resize((size * scale, size * scale), Image.LANCZOS)
    cw, ch = cw * scale, ch * scale
    motif = Image.open(os.path.join(SRC, p['motif'])).convert('RGB')
    motif = ImageOps.fit(motif, (cw, ch), Image.LANCZOS, centering=tuple(p.get('centering', (0.5, 0.5))))
    r, g, b, a = atlas.split()
    rgb = Image.merge('RGB', (r, g, b))
    rgb.paste(motif, (0, 0))
    out = Image.merge('RGBA', (*rgb.split(), a))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"SO_Tavla_{p['name']}_BCR.tif")
    out.save(path, compression='tiff_lzw')
    return path, out


if __name__ == '__main__':
    sheet = Image.new('RGB', (len(PICTURES) * 260, 260), 'white')
    for i, p in enumerate(PICTURES):
        path, im = build(p)
        t = im.convert('RGB'); t.thumbnail((250, 250)); sheet.paste(t, (i * 260, 0))
        print(os.path.relpath(path, ROOT), im.size)
    sheet.save(os.path.join(ROOT, '.tmp', 'tavlor', 'sheet_atlases.png'))
