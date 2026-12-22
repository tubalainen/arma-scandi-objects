r"""Utkast till Workshop-omslag 1920x1080 av befintliga provbilder. Byt mot nya bilder när alla hus är klara."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[2]
B = [(".tmp/ladugard/shots/U_nordost.png", .5, .55), ("skarmbilder/B_syd_oversikt.png", .5, .5), (".tmp/kyrka/shots/K_ute_torn.png", .75, .45),
     (".tmp/skola/run/shots/front.png", .5, .5), ("skarmbilder/A_trahus_syd.png", .5, .6), ("skarmbilder/villa/E_TegelRod_NV.png", .5, .55)]
ut = Image.new("RGB", (1920, 1080), (20, 24, 28))
for i, (f, cx, cy) in enumerate(B):
    im = Image.open(ROOT / f).convert("RGB")
    if im.width > 1600:                                   # hela Workbench-fönstret: klipp ut 3D-vyn
        im = im.crop((357, 122, 1262, 760))
    im = im.crop((60, 70, im.width - 20, im.height - 50))
    w = min(im.width, int(im.height * 638 / 478)); h = int(w * 478 / 638)
    x, y = int((im.width - w) * cx), int((im.height - h) * cy)
    ut.paste(im.crop((x, y, x + w, y + h)).resize((638, 478), Image.LANCZOS), (i % 3 * 641, i // 3 * 602))
d = ImageDraw.Draw(ut)
f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", 84)
d.text((960, 540), "ARMA SCANDI OBJECTS", font=f, fill=(244, 240, 228), anchor="mm")
ut.save(ROOT / "tools/publicering/omslag_utkast.jpg", quality=92)
