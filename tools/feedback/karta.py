"""Kontaktkartor av provbilder: python tools/feedback/karta.py <ut.jpg> <kolumner> <bredd per bild> namn[=text] ...   (bilder ur .tmp/fb/spel/shots, bara spelrutan)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
SHOTS = Path(__file__).resolve().parents[2] / ".tmp/fb/spel/shots"; RUTA = (354, 120, 1895, 778)


def karta(ut, kol, b, namn):
    h = round(b * (RUTA[3] - RUTA[1]) / (RUTA[2] - RUTA[0])); t = 26; rad = -(-len(namn) // kol); f = ImageFont.truetype("arial.ttf", 18)
    ark = Image.new("RGB", (kol * (b + 6) - 6, rad * (h + t)), (24, 24, 24)); d = ImageDraw.Draw(ark)
    for i, n in enumerate(namn):
        n, _, text = n.partition("="); x, y = i % kol * (b + 6), i // kol * (h + t)
        ark.paste(Image.open(SHOTS / f"{n}.png").convert("RGB").crop(RUTA).resize((b, h), Image.LANCZOS), (x, y + t)); d.text((x + 6, y + 3), text or n, fill="white", font=f)
    Path(ut).parent.mkdir(parents=True, exist_ok=True); ark.save(ut, quality=86); print(ut, ark.size, round(Path(ut).stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__": karta(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:])
