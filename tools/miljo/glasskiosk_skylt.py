r"""Glasskioskens prislista: egna påhittade glassar, egna bilder, inga riktiga märken.

    python tools\miljo\glasskiosk_skylt.py <ut.png>"""
import math, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, Q = 1200, 1680, 2
rng = random.Random(4)
B = Image.new("RGB", (W * Q, H * Q), (222, 211, 178))
D = ImageDraw.Draw(B)
f = lambda n, st: ImageFont.truetype(rf"C:\Windows\Fonts\{n}", st * Q)
MORK, ROD = (52, 60, 48), (138, 44, 38)
T = lambda x, y, t, ty, c=MORK, a="lm": D.text((x * Q, y * Q), t, font=ty, fill=c, anchor=a)
for i, (d, w) in enumerate(((28, 7), (44, 2))):
    D.rounded_rectangle([d * Q, d * Q, (W - d) * Q, (H - d) * Q], 34 * Q, outline=(70, 104, 80), width=w * Q)
T(W / 2, 128, "Dagens glass", f("georgiab.ttf", 104), ROD, "mm")
D.line([(300 * Q, 208 * Q), (900 * Q, 208 * Q)], fill=(70, 104, 80), width=4 * Q)


def oval(x, y, rx, ry, c, v=0, n=60):
    P = [(rx * math.cos(2 * math.pi * i / n), ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
    D.polygon([((x + a * math.cos(v) - b * math.sin(v)) * Q, (y + a * math.sin(v) + b * math.cos(v)) * Q) for a, b in P], fill=c)


ljus = lambda c, k: tuple(min(255, int(x * k)) for x in c)


def pinne(x, y, c, c2=None):
    D.rounded_rectangle([(x - 9) * Q, (y + 30) * Q, (x + 9) * Q, (y + 84) * Q], 8 * Q, fill=(190, 150, 98))
    D.rounded_rectangle([(x - 36) * Q, (y - 76) * Q, (x + 36) * Q, (y + 42) * Q], 32 * Q, fill=c)
    if c2:
        D.rounded_rectangle([(x - 36) * Q, (y - 14) * Q, (x + 36) * Q, (y + 42) * Q], 14 * Q, fill=c2)
    D.rounded_rectangle([(x - 24) * Q, (y - 58) * Q, (x - 15) * Q, (y + 18) * Q], 4 * Q, fill=ljus(c, 1.28))


def strut(x, y, cc):
    D.polygon([((x - 38) * Q, (y - 6) * Q), ((x + 38) * Q, (y - 6) * Q), (x * Q, (y + 90) * Q)], fill=(198, 146, 84))
    for i in range(-3, 4):
        for s in (-1, 1):
            a, b = (x + i * 13, y - 6), (x + i * 13 + s * 26, y + 40)
            if abs(b[0] - x) < 38 * (1 - 46 / 96) + 2:
                D.line([(a[0] * Q, a[1] * Q), (b[0] * Q, b[1] * Q)], fill=(160, 108, 56), width=2 * Q)
    for i, c in enumerate(cc):
        px, py = ((x, y - 24),) [0] if len(cc) == 1 else ((x - 22, y - 22), (x + 22, y - 22), (x, y - 58))[i]
        oval(px, py, 34, 32, c), oval(px - 11, py - 12, 9, 6, ljus(c, 1.22), -.6)


def bagare(x, y, c):
    for i, k in enumerate(((-24, -14), (24, -14), (0, -38))):
        oval(x + k[0], y + k[1], 31, 30, c[i % len(c)]), oval(x + k[0] - 9, y + k[1] - 11, 8, 5, ljus(c[i % len(c)], 1.2), -.6)
    D.polygon([((x - 56) * Q, y * Q), ((x + 56) * Q, y * Q), ((x + 40) * Q, (y + 74) * Q), ((x - 40) * Q, (y + 74) * Q)], fill=(104, 136, 112))
    D.rectangle([(x - 60) * Q, (y - 5) * Q, (x + 60) * Q, (y + 9) * Q], fill=(132, 162, 138))


HAL, BLA, VAN, LAK, PAR, SMU, CHO = (186, 62, 80), (92, 74, 134), (238, 218, 160), (58, 52, 54), (186, 190, 104), (206, 98, 92), (96, 58, 40)
RAD = [("Hallonvinden", "isglass på pinne", "18 kr", lambda x, y: pinne(x, y, HAL)), ("Päronstenen", "isglass på pinne", "18 kr", lambda x, y: pinne(x, y, PAR, (210, 206, 150))),
       ("Lakritsgrottan", "gräddglass på pinne", "24 kr", lambda x, y: pinne(x, y, LAK, VAN)), ("Klippstruten", "vanilj och choklad", "28 kr", lambda x, y: strut(x, y, (CHO,))),
       ("Tre kulor i strut", "välj själv", "42 kr", lambda x, y: strut(x, y, (SMU, VAN, BLA))), ("Blåbärsbryggan", "bägare med blåbär", "38 kr", lambda x, y: bagare(x, y, (BLA, VAN, BLA)))]
n1, n2, pr = f("georgiab.ttf", 62), f("georgia.ttf", 42), f("georgiab.ttf", 66)
for i, (a, b, c, g) in enumerate(RAD):
    y = 322 + i * 206
    g(152, y)
    T(262, y - 26, a, n1), T(262, y + 40, b, n2, (92, 92, 74)), T(1110, y - 4, c, pr, ROD, "rm")
    assert 262 + n1.getlength(a) / Q < 1110 - pr.getlength(c) / Q - 40, a
    if i:
        D.line([(100 * Q, (y - 108) * Q), (1100 * Q, (y - 108) * Q)], fill=(176, 166, 130), width=2 * Q)
T(W / 2, 1568, "Fråga gärna om allergi", f("georgiai.ttf", 48), (92, 92, 74), "mm")
B = B.resize((W, H), Image.LANCZOS)
sl = Image.effect_noise((W // 6, H // 6), 60).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
sl = sl.point(lambda v: max(0, min(110, int((v - 168) * 3))))               # solblekt och lite nött färg
B.paste((214, 205, 178), (0, 0), sl)
B.save(sys.argv[1])
