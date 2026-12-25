r"""Mackens reklamatlas SO_Bensin_Reklam (4 x 3 rutor, 482 x 682): nio motiv från järnvägsstationen, tre från butiken CIPCA.
Stationens och butikens egna filer läses bara. Butikens CIPCA-remsa byts mot MACKAPÄR.   python tools\bensin\make_reklam.py"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
H = Path(__file__).resolve().parent; R = H.parent.parent
ST = R / "tools/station/reklam"
BU = R / "mod/SkandinaviskaObjekt/Assets/Structures/Commercial/Nordic/Lanthandel/Data/SO_Butik_Reklam_BCR.tif"
OUT = R / "mod/SkandinaviskaObjekt/Assets/Structures/Commercial/Nordic/Bensin/Data/SO_Bensin_Reklam_BCR.tif"
W, HH = 482, 682
at = Image.new("RGB", (2048, 2048), (236, 232, 220)); uv = {}
bu = Image.open(BU).convert("RGB"); reg = json.loads((H.parent / "butik/atlas.json").read_text(encoding="utf-8"))
L = [(n, None) for n in ("Algkaffe", "Bavertand", "Bergvall", "Lingona", "Myggfritt", "Polarglass", "Tallfon", "TimmerTage", "Tuffsing")]
L += [("kaffe", "Bryggkaffe 500 g"), ("bullar", "Kanelbullar"), ("falukorv", "Falukorv 800 g")]
for i, (n, vara) in enumerate(L):
    if vara is None:
        im = ImageOps.fit(Image.open(ST / f"{n}.png").convert("RGB"), (W, HH), Image.LANCZOS)
    else:
        a, b, c, d = reg["r:" + n][:4]
        im = bu.crop((round(a * 2048), round((1 - d) * 2048), round(c * 2048), round((1 - b) * 2048)))
        k = ImageDraw.Draw(im); k.rectangle((0, 640, 512, 724), fill=(12, 88, 96)); k.rectangle((0, 640, 512, 646), fill=(247, 184, 28))
        k.text((20, 685), "MACKAPÄR", font=ImageFont.truetype("arialbd.ttf", 42), fill="white", anchor="lm")
        k.text((492, 685), vara, font=ImageFont.truetype("arial.ttf", 25), fill="white", anchor="rm")
        im = im.resize((W, HH), Image.LANCZOS)
    x, y = i % 4 * 512, i // 4 * 683
    at.paste(im, (x, y)); uv["r_" + n] = [(x + 1) / 2048, 1 - (y + HH - 1) / 2048, (x + W - 1) / 2048, 1 - (y + 1) / 2048]
at.putalpha(130); at.save(OUT, compression="tiff_lzw"); at.convert("RGB").save(R / ".tmp/bensin/reklam.png")
(H / "reklam.json").write_text(json.dumps(uv, indent=1)); print("REKLAM OK", len(uv))
