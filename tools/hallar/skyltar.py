"""Svenska varselskyltar (2000-tal), egenritade från grunden. Samma indelning som vanillans skyltmodeller så att de kan bytas rakt av.

    python tools\\hallar\\skyltar.py      -> mod\\...\\Industrial\\Nordic\\Skyltar\\Data\\SO_Skylt_*_BCR.tif + .tmp\\maskin\\skyltar.png
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "mod/SkandinaviskaObjekt/Assets/Structures/Industrial/Nordic/Skyltar/Data"
OUT.mkdir(parents=True, exist_ok=True)
S = 2048                                       # ritas stort, sparas mindre
GUL, BLA, RO, GRON, VIT, SV, PLAT = (238, 186, 24), (22, 82, 150), (180, 30, 34), (16, 122, 72), (228, 228, 222), (24, 24, 26), (112, 114, 116)
F = 1331                                       # skyltens framsida är 0..F av bredden (65 %)


def font(sz):
    return ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", sz)


def text(d, box, rader, col, mx=260, luft=1.18):
    x0, y0, x1, y1 = box
    sz = mx
    while sz > 20 and (max(d.textlength(r, font=font(sz)) for r in rader) > x1 - x0 or sz * luft * len(rader) > y1 - y0):
        sz -= 4
    h = sz * luft
    y = (y0 + y1) / 2 - h * (len(rader) - 1) / 2
    for r in rader:
        d.text(((x0 + x1) / 2, y), r, font=font(sz), fill=col, anchor="mm")
        y += h


def slit(im, seed, k=9):
    """Lätt smuts och solblekning: ingen skylt i en verkstad är helt ren."""
    r = np.random.default_rng(seed)
    a = np.asarray(im, float)
    n = Image.fromarray((r.random((24, 24)) * 255).astype("uint8")).resize(im.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
    a = a * (1 - k / 100 * (np.asarray(n, float)[..., None] / 255)) + r.normal(0, 1.6, a.shape[:2])[..., None]
    im = Image.fromarray(a.clip(0, 255).astype("uint8"))
    d = ImageDraw.Draw(im)
    for _ in range(70):
        x, y, q = r.integers(0, im.width), r.integers(0, im.height), r.integers(1, 3)
        d.ellipse((x, y, x + q, y + q), fill=(96, 78, 62))
    return im


def spara(im, namn, px, seed):
    im = slit(im.resize((px, px), Image.LANCZOS), seed)
    im.save(OUT / f"SO_Skylt_{namn}_BCR.tif", compression=None)
    return im


def triangel(d, cx, cy, r, fyll=GUL):
    for q, c in ((r, SV), (r * .8, fyll)):
        d.polygon([(cx + q * math.sin(a), cy - q * math.cos(a)) for a in (0, 2.0944, 4.18879)], fill=c)


def ring(d, cx, cy, r):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=RO, width=int(r * .17))


def streck(d, cx, cy, r):
    q = r * .66
    d.line((cx - q, cy - q, cx + q, cy + q), fill=RO, width=int(r * .17))


def flamma(d, cx, cy, h, col):
    p = [(0, -1), (.12, -.62), (.38, -.35), (.34, -.62), (.6, -.1), (.55, .5), (.25, .85), (-.25, .85), (-.55, .5), (-.6, .05), (-.4, -.3), (-.3, 0), (-.18, -.5)]
    d.polygon([(cx + x * h * .62, cy + y * h * .62) for x, y in p], fill=col)


def pil(d, cx, cy, l, col, ho=1):
    d.rectangle((cx - l * .3 if ho < 0 else cx - l, cy - l * .16, cx + l if ho < 0 else cx + l * .3, cy + l * .16), fill=col)
    d.polygon([(cx + ho * l, cy), (cx + ho * l * .25, cy - l * .5), (cx + ho * l * .25, cy + l * .5)], fill=col)


def staende(namn, bg, falt, rader, rita, tcol):
    im = Image.new("RGB", (S, S), PLAT)
    d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (S, 0), (S, 340), (F, 1000), (F, S), (0, S)], fill=bg)      # kanterna tar färg ur fältet till höger
    d.rectangle((0, 1350, F, S), fill=falt)
    if bg == falt:
        d.rectangle((70, 1330, F - 70, 1348), fill=VIT)
    rita(d, F / 2, 660)
    text(d, (70, 1385, F - 70, S - 60), rader, tcol)
    return spara(im, namn, 512, len(namn) * 7 + ord(namn[0]))


def blixt(d, cx, cy):
    triangel(d, cx, cy + 110, 640)
    d.polygon([(cx + x, cy + y) for x, y in ((40, -230), (-120, 130), (-10, 110), (-70, 330), (-120, 300), (-60, 420), (50, 330), (0, 330), (110, 30), (5, 50), (110, -200))], fill=SV)


def brand(d, cx, cy):
    triangel(d, cx, cy + 110, 640)
    flamma(d, cx, cy + 110, 400, SV)


def glas(d, cx, cy):
    for s in (-1, 1):
        d.ellipse((cx + s * 200 - 170, cy - 130, cx + s * 200 + 170, cy + 170), outline=VIT, width=48)
        d.line((cx + s * 360, cy - 10, cx + s * 520, cy - 90), fill=VIT, width=48)
    d.arc((cx - 70, cy - 60, cx + 70, cy + 80), 200, 340, fill=VIT, width=44)


def handskar(d, cx, cy):
    for s in (-1, 1):
        x = cx + s * 250
        d.rounded_rectangle((x - 130, cy - 60, x + 130, cy + 300), 50, fill=VIT)
        for i in range(4):
            fx = x - 130 + i * 68
            d.rounded_rectangle((fx, cy - 380 + abs(i - 1.5) * 50, fx + 56, cy + 40), 28, fill=VIT)
        d.line((x - s * 110, cy + 120, x - s * 210, cy - 60), fill=VIT, width=70)
        d.rectangle((x - 150, cy + 330, x + 150, cy + 420), fill=VIT)


def hjalm(d, cx, cy):
    d.pieslice((cx - 380, cy - 330, cx + 380, cy + 430), 180, 360, fill=VIT)
    d.rounded_rectangle((cx - 500, cy + 70, cx + 500, cy + 160), 45, fill=VIT)
    d.rectangle((cx - 45, cy - 370, cx + 45, cy + 40), fill=VIT)
    for s in (-1, 1):
        d.line((cx + s * 170, cy - 240, cx + s * 210, cy + 40), fill=BLA, width=26)


def kapor(d, cx, cy):
    d.ellipse((cx - 280, cy - 330, cx + 280, cy + 400), fill=VIT)
    d.arc((cx - 400, cy - 470, cx + 400, cy + 400), 180, 360, fill=VIT, width=60)
    for s in (-1, 1):
        d.rounded_rectangle((cx + s * 370 - 95, cy - 120, cx + s * 370 + 95, cy + 230), 80, fill=VIT, outline=BLA, width=24)


def ejvatten(d, cx, cy):
    ring(d, cx, cy, 580)
    d.polygon([(cx + 60, cy - 360), (cx + 330, cy - 240), (cx + 200, cy - 20), (cx - 10, cy - 130)], fill=SV)
    for i in range(3):
        d.arc((cx - 260 + i * 40, cy - 130 + i * 40, cx + 200, cy + 420), 185, 260, fill=SV, width=26)
    flamma(d, cx - 190, cy + 190, 330, SV)
    streck(d, cx, cy, 580)


def ejrok(d, cx, cy):
    ring(d, cx, cy, 580)
    d.rectangle((cx - 380, cy + 70, cx + 210, cy + 170), fill=SV)
    d.rectangle((cx + 235, cy + 70, cx + 350, cy + 170), outline=SV, width=22)
    d.arc((cx + 180, cy - 190, cx + 340, cy + 30), 90, 270, fill=SV, width=26)
    d.arc((cx + 200, cy - 330, cx + 360, cy - 165), 270, 90, fill=SV, width=26)
    flamma(d, cx - 140, cy - 160, 300, SV)
    streck(d, cx, cy, 580)


def kors(d, cx, cy):
    d.rectangle((cx - 130, cy - 420, cx + 130, cy + 420), fill=VIT)
    d.rectangle((cx - 420, cy - 130, cx + 420, cy + 130), fill=VIT)


def gubbe(d, x, y, s=1):
    d.ellipse((x - 290 * s, y - 290 * s, x + 290 * s, y + 290 * s), fill=VIT, outline=RO, width=int(48 * s))
    d.ellipse((x - 38 * s, y - 210 * s, x + 38 * s, y - 134 * s), fill=SV)
    d.line((x, y - 120 * s, x, y + 40 * s), fill=SV, width=int(76 * s))
    for a, b in (((0, 30), (-70, 200)), ((0, 30), (80, 200)), ((0, -90), (-110, 10)), ((0, -90), (110, 0))):
        d.line((x + a[0] * s, y + a[1] * s, x + b[0] * s, y + b[1] * s), fill=SV, width=int(40 * s))
    d.line((x - 190 * s, y - 190 * s, x + 190 * s, y + 190 * s), fill=RO, width=int(48 * s))


bilder = [
    staende("El", VIT, GUL, ["LIVSFARLIG", "SPÄNNING"], blixt, SV),
    staende("Utgang", GRON, GRON, ["UTGÅNG"], lambda d, x, y: pil(d, x, y, 430, VIT, -1), VIT),
    staende("Brand", VIT, GUL, ["BRANDFARLIGT"], brand, SV),
    staende("Glasogon", BLA, BLA, ["ANVÄND", "SKYDDSGLASÖGON"], glas, VIT),
    staende("Handskar", BLA, BLA, ["ANVÄND", "SKYDDSHANDSKAR"], handskar, VIT),
    staende("Hjalm", BLA, BLA, ["ANVÄND", "SKYDDSHJÄLM"], hjalm, VIT),
    staende("EjVatten", VIT, RO, ["SLÄCK INTE", "MED VATTEN"], ejvatten, VIT),
    staende("Rokning", VIT, RO, ["RÖKNING OCH", "ÖPPEN ELD", "FÖRBJUDEN"], ejrok, VIT),
    staende("Horselskydd", BLA, BLA, ["ANVÄND", "HÖRSELSKYDD"], kapor, VIT),
    staende("ForstaHjalpen", GRON, GRON, ["FÖRSTA", "HJÄLPEN"], kors, VIT),
    staende("Obehoriga", VIT, RO, ["TILLTRÄDE", "FÖRBJUDET FÖR", "OBEHÖRIGA"], lambda d, x, y: gubbe(d, x, y, 1.9), VIT),
]


def liggande(namn, ovre, undre):
    im = Image.new("RGB", (S, S), PLAT)
    d = ImageDraw.Draw(im)
    for (falt, bild, rader), y0, y1 in ((ovre, 0, 690), (undre, 1340, S)):
        d.rectangle((0, y0, S, y1), fill=falt)
        d.rectangle((698, y0 + 40, 712, y1 - 40), fill=VIT)
        bild(d, 350, (y0 + y1) / 2)
        text(d, (770, y0 + 60, S - 80, y1 - 60), rader, VIT)
    return spara(im, namn, 512, len(namn))


bilder += [
    liggande("UtgangLang", (GRON, lambda d, x, y: pil(d, x, y, 220, VIT, -1), ["UTGÅNG"]), (GRON, lambda d, x, y: pil(d, x, y, 220, VIT, 1), ["UTGÅNG"])),
    liggande("Tilltrade", (GRON, lambda d, x, y: text(d, (x - 100, y - 260, x + 100, y + 260), ["!"], VIT, 500, .9), ["UTRYMMET", "SKA HÅLLAS", "FRITT"]), (RO, gubbe, ["TILLTRÄDE", "FÖRBJUDET"])),
]
# ---- atlasen med textskyltar (koordinater i 1400-delar)
k = S / 1400
im = Image.new("RGB", (S, S), (214, 212, 202))
d = ImageDraw.Draw(im)
R = lambda *b: tuple(v * k for v in b)   # noqa: E731
d.rectangle(R(1030, 0, 1400, 520), fill=PLAT)


def ruta(b, ram, bg=VIT, w=9):
    d.rectangle(R(*b), fill=ram)
    d.rectangle(R(b[0] + w, b[1] + w, b[2] - w, b[3] - w), fill=bg)


d.rectangle(R(0, 0, 1012, 238), fill=VIT)
text(d, R(40, 30, 700, 205), ["PARKERING", "FÖRBJUDEN"], RO)
for b, ram, bg, rader, col in (
        ((8, 243, 512, 597), RO, VIT, ["TILLTRÄDE", "FÖRBJUDET FÖR", "OBEHÖRIGA"], RO), ((518, 243, 1028, 597), RO, VIT, ["BEVAKAT", "OMRÅDE"], RO),
        ((8, 610, 512, 966), BLA, VIT, ["ORDNING OCH REDA", "GER EN SÄKRARE", "ARBETSPLATS"], BLA), ((518, 610, 1028, 972), RO, VIT, ["STÄNG AV", "STRÖMMEN", "EFTER SKIFTET"], SV),
        ((20, 1204, 374, 1378), SV, VIT, ["HÅLL RENT", "OCH SNYGGT"], SV), ((386, 1204, 604, 1378), SV, VIT, ["WC", "DAMER"], SV),
        ((610, 1204, 822, 1378), SV, VIT, ["WC", "HERRAR"], SV), ((836, 1204, 1048, 1378), SV, VIT, ["WC"], SV)):
    ruta(b, ram, bg)
    text(d, R(b[0] + 26, b[1] + 18, b[2] - 26, b[3] - 18), rader, col)
d.rectangle(R(0, 974, 736, 1198), fill=GUL)
triangel(d, 140 * k, 1105 * k, 100 * k)
text(d, R(110, 1045, 170, 1145), ["!"], SV, 130, .9)
text(d, R(255, 990, 715, 1182), ["MAX GOLVLAST", "400 kg/m²"], SV)
d.rectangle(R(740, 974, 1112, 1165), fill=VIT)
text(d, R(765, 990, 1085, 1150), ["ALKOHOL- OCH", "DROGFRI", "ARBETSPLATS"], BLA)
bilder.append(spara(im, "Text", 1024, 5))
ark = Image.new("RGB", (1500, 1420))
for i, b in enumerate(bilder[:-1]):
    ark.paste(b.resize((290, 290)), ((i % 5) * 300, (i // 5) * 300))
ark.paste(bilder[-1].resize((900, 900)).crop((0, 0, 900, 900)).resize((820, 820)), (640, 600))
ark.save(ROOT / ".tmp/maskin/skyltar.png")
print(len(bilder), "skyltar")
