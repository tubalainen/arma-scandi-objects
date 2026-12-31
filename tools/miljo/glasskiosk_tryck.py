r"""Etiketter till varorna i glasskiosken: ett ark med egna påhittade namn, inga riktiga märken.

    python tools\miljo\glasskiosk_tryck.py <ut.png>
RUTOR (u0, v0, u1, v1, v uppåt) läses av glasskiosk.py."""
import random, sys
B = 2048
_px = {"kort0": (20, 20, 320, 200), "kort1": (350, 20, 650, 200), "kort2": (680, 20, 980, 200), "kort3": (1010, 20, 1310, 200), "kort4": (1340, 20, 1640, 200), "kort5": (1670, 20, 1970, 200),
       "sirap0": (20, 230, 820, 470), "sirap1": (850, 230, 1650, 470), "kakao": (20, 500, 1020, 900), "kaffe": (1050, 500, 2028, 900), "strut": (20, 930, 900, 1290), "servett": (930, 930, 1550, 1290),
       "bagare": (20, 1320, 1220, 1560), "klocka": (1580, 930, 2028, 1378), "lapp": (1250, 1400, 1550, 1800), "almanacka": (1580, 1400, 1980, 1980), "tejp": (20, 1600, 420, 1660), "mjolk": (20, 1690, 620, 2020)}
RUTOR = {k: (a / B, 1 - d / B, c / B, 1 - b / B) for k, (a, b, c, d) in _px.items()}


def rita(ut):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    import numpy as np
    I = Image.new("RGB", (B, B), (128, 120, 100))
    D, rng = ImageDraw.Draw(I), random.Random(7)
    f = lambda n, s: ImageFont.truetype(rf"C:\Windows\Fonts\{n}", s)
    mitt = lambda r: ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)

    def ruta(k, c):
        D.rectangle([_px[k][0] - 8, _px[k][1] - 8, _px[k][2] + 8, _px[k][3] + 8], fill=c)
        return _px[k]

    def rad(x, y, t, ty, c, a="mm"):
        D.text((x, y), t, font=ty, fill=c, anchor=a)
    for i, t in enumerate(("Hallon", "Vanilj", "Blåbär", "Choklad", "Päron", "Lakrits")):      # griffelkort med krita, textade för hand
        r = ruta(f"kort{i}", (34, 35, 34))
        x, y = mitt(r)
        rad(x + rng.uniform(-8, 8), y - 14, t, f("Inkfree.ttf", 82), (214, 210, 196))
        D.line([(x - 95, y + 48), (x + rng.uniform(70, 110), y + rng.uniform(42, 52))], fill=(168, 164, 150), width=4)
    for i, (t, u, c, c2) in enumerate((("CHOKLADSÅS", "1 liter", (72, 42, 30), (226, 206, 168)), ("JORDGUBBSSÅS", "1 liter", (150, 40, 44), (238, 222, 196)))):
        r = ruta(f"sirap{i}", c2)
        for q in (0, 1):                                                    # två likadana sidor runt flaskan
            x = r[0] + 200 + q * 400
            D.rectangle([x - 185, r[1] + 34, x + 185, r[3] - 34], outline=c, width=5)
            rad(x, r[1] + 100, t, f("georgiab.ttf", 33), c), rad(x, r[1] + 160, u, f("georgiai.ttf", 32), c)
    for k, c, c2, t, u in (("kakao", (118, 38, 34), (232, 210, 160), "KAKAO", "Näsbodals"), ("kaffe", (40, 68, 58), (228, 212, 172), "KAFFE", "Lillhamns rosteri")):
        r = ruta(k, c)
        for y in (r[1] + 22, r[3] - 34):
            D.rectangle([r[0] - 8, y, r[2] + 8, y + 12], fill=c2)
        for q in (0, 1):
            x = r[0] + (r[2] - r[0]) * (.25 + .5 * q)
            D.ellipse([x - 170, r[1] + 80, x + 170, r[3] - 80], fill=c2)
            rad(x, r[1] + 175, t, f("georgiab.ttf", 74), c), rad(x, r[1] + 245, u, f("georgiai.ttf", 36), c)
    r = ruta("strut", (164, 126, 84))                                       # kartongens tryck, en färg på brun papp
    x, y = mitt(r)
    rad(x, r[1] + 80, "RÅNSTRUTAR", f("arialbd.ttf", 92), (70, 44, 30)), rad(x, r[1] + 170, "200 st", f("arialbd.ttf", 62), (70, 44, 30)), rad(x, r[1] + 270, "ÖMTÅLIGT    FÖRVARAS TORRT", f("arial.ttf", 40), (84, 56, 38))
    r = ruta("servett", (206, 200, 182))
    rad(mitt(r)[0], r[1] + 130, "Servetter", f("georgiai.ttf", 92), (74, 96, 104)), rad(mitt(r)[0], r[1] + 230, "2-lags, 250 st", f("arial.ttf", 42), (74, 96, 104))
    r = ruta("bagare", (214, 206, 184))                                     # bägarens tryck: våg och prickar i två färger
    for i in range(0, 1200, 60):
        D.ellipse([r[0] + i + 16, r[1] + 60, r[0] + i + 44, r[1] + 88], fill=(176, 84, 74))
    P = [(r[0] - 8 + i, r[1] + 150 + 16 * __import__("math").sin(i / 1216 * 2 * 3.14159 * 9)) for i in range(0, 1217, 4)]
    D.polygon(P + [(r[2] + 8, r[3] + 8), (r[0] - 8, r[3] + 8)], fill=(92, 134, 118))
    r = ruta("klocka", (216, 208, 186))
    x, y = mitt(r)
    m = __import__("math")
    for i in range(60):
        a, L = i * m.pi / 30, 34 if i % 5 == 0 else 14
        D.line([(x + 205 * m.sin(a), y - 205 * m.cos(a)), (x + (205 - L) * m.sin(a), y - (205 - L) * m.cos(a))], fill=(40, 38, 34), width=8 if i % 5 == 0 else 3)
    for i in range(1, 13):
        rad(x + 142 * m.sin(i * m.pi / 6), y - 142 * m.cos(i * m.pi / 6), str(i), f("georgia.ttf", 46), (40, 38, 34))
    for a, L, w in ((m.radians(312), 100, 13), (m.radians(144), 160, 8)):
        D.line([(x - 22 * m.sin(a), y + 22 * m.cos(a)), (x + L * m.sin(a), y - L * m.cos(a))], fill=(28, 26, 24), width=w)
    D.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(28, 26, 24))
    r = ruta("lapp", (222, 214, 186))                                       # handskriven lapp
    for i, t in enumerate(("Beställ:", "vanilj x3", "strutar", "servetter", "Ring Maj!")):
        rad(r[0] + 26 + rng.uniform(-5, 5), r[1] + 60 + i * 70, t, f("Inkfree.ttf", 54), (40, 52, 92), "lm")
    r = ruta("almanacka", (220, 214, 196))
    D.rectangle([r[0] - 8, r[1] - 8, r[2] + 8, r[1] + 250], fill=(96, 128, 138))
    D.polygon([(r[0] - 8, r[1] + 190), (r[0] + 130, r[1] + 110), (r[0] + 250, r[1] + 170), (r[2] + 8, r[1] + 120), (r[2] + 8, r[1] + 250), (r[0] - 8, r[1] + 250)], fill=(70, 88, 62))
    rad(mitt(r)[0], r[1] + 300, "JULI", f("georgiab.ttf", 54), (120, 40, 36))
    for i in range(31):
        rad(r[0] + 40 + (i + 2) % 7 * 54, r[1] + 366 + (i + 2) // 7 * 44, str(i + 1), f("arial.ttf", 27), (130, 40, 36) if (i + 2) % 7 == 6 else (50, 50, 48))
    ruta("tejp", (176, 146, 98))
    r = ruta("mjolk", (210, 206, 192))
    D.rectangle([r[0] - 8, r[1] + 200, r[2] + 8, r[3] + 8], fill=(82, 108, 134))
    rad(mitt(r)[0], r[1] + 105, "GRÄDDE", f("arialbd.ttf", 100), (62, 86, 112)), rad(mitt(r)[0], r[1] + 265, "till vispning  5 dl", f("arial.ttf", 44), (222, 218, 206))
    a = np.asarray(I.filter(ImageFilter.GaussianBlur(.8)), np.float32)      # tryck är aldrig alldeles jämnt
    n = np.asarray(Image.fromarray(np.random.default_rng(3).integers(0, 255, (128, 128), np.uint8)).resize((B, B), Image.BICUBIC), np.float32)[..., None] / 255
    Image.fromarray(np.clip(a * (.90 + .12 * n), 0, 255).astype(np.uint8)).save(ut)


if __name__ == "__main__":
    rita(sys.argv[1])
