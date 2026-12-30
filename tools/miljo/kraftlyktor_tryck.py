"""Trycket på kräftskivelyktorna (ärende 17): tre egna månansikten och två randiga mönster, i två färger på gult papper som billigt offsettryck. x = runt lyktan, y = uppifrån och ned."""
from PIL import Image, ImageDraw, ImageFilter
import math, os, random
W, H, Q = 2048, 1024, 2
UT = os.path.join(os.environ.get("MILJOTMP", "Q:/Claude/skandinaviska objekt/.tmp/miljo"), "e3")
SV, RO = (38, 26, 22), (176, 38, 26)


def ark(c):
    b = Image.new("RGB", (W * Q, H * Q), c)
    return b, ImageDraw.Draw(b)


def P(l):
    return [(x * Q, y * Q) for x, y in l]


def kurva(p, n=40):
    """Mjuk kurva genom punkterna."""
    q = [p[0]] + list(p) + [p[-1]]
    u = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for k in range(n):
            t = k / n
            u.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return u + [p[-1]]


def pensel(d, p, bredd, c):
    """Streck som är smalt i ändarna och tjockast på mitten."""
    k = kurva(p)
    for i, (x, y) in enumerate(k):
        r = max(1.2, bredd * math.sin(math.pi * (.06 + .88 * i / (len(k) - 1))) ** .8) * Q
        d.ellipse((x * Q - r, y * Q - r, x * Q + r, y * Q + r), fill=c)


def oval(d, x, y, a, b, c, v=0):
    d.polygon(P([(x + a * math.cos(t) * math.cos(v) - b * math.sin(t) * math.sin(v), y + a * math.cos(t) * math.sin(v) + b * math.sin(t) * math.cos(v)) for t in [i * math.pi / 40 for i in range(80)]]), fill=c)


def stralar(d, x, y, r0, r1, n, c, fas=0.):
    for i in range(n):
        v = 2 * math.pi * (i + fas) / n
        w = math.pi / n * .72
        boj = .10
        d.polygon(P(kurva([(x + r0 * math.cos(v - w), y + r0 * math.sin(v - w)), (x + (r0 + r1) / 2 * math.cos(v - w * .55 + boj * .6), y + (r0 + r1) / 2 * math.sin(v - w * .55 + boj * .6)), (x + r1 * math.cos(v + boj), y + r1 * math.sin(v + boj)), (x + (r0 + r1) / 2 * math.cos(v + w * .55 + boj * .3), y + (r0 + r1) / 2 * math.sin(v + w * .55 + boj * .3)), (x + r0 * math.cos(v + w), y + r0 * math.sin(v + w))], 10)), fill=c)


def oga(d, x, y, s, blick=0, iris=(58, 92, 120)):
    d.polygon(P(kurva([(x - 62 * s, y + 8), (x - 30 * s, y - 30 * s), (x + 12 * s, y - 36 * s), (x + 60 * s, y + 2), (x + 20 * s, y + 24 * s), (x - 24 * s, y + 24 * s), (x - 62 * s, y + 8)], 12)), fill=(244, 236, 214))
    oval(d, x + blick, y - 5 * s, 25 * s, 29 * s, iris), oval(d, x + blick, y - 5 * s, 12 * s, 15 * s, SV), oval(d, x + blick + 9 * s, y - 15 * s, 5 * s, 6 * s, (250, 245, 230))
    pensel(d, [(x - 68 * s, y + 12), (x - 30 * s, y - 32 * s), (x + 14 * s, y - 40 * s), (x + 68 * s, y + 0)], 7 * s, SV)
    pensel(d, [(x - 40 * s, y + 22 * s), (x, y + 30 * s), (x + 40 * s, y + 18 * s)], 3 * s, SV)


def slut(b, namn):
    b.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.5)).save(f"{UT}/lykta_{namn}.png")


CX, CY = W / 2, H / 2
# 1: glad farbror med mustasch
b, d = ark((226, 158, 44))
stralar(d, CX, CY, 330, 560, 22, RO)
for x in (0, W):
    stralar(d, x, CY, 40, 420, 16, RO)
oval(d, CX, CY, 345, 355, (236, 186, 82))
for sx in (-1, 1):
    oval(d, CX + sx * 205, CY + 75, 72, 58, (216, 104, 60)), oval(d, CX + sx * 205, CY + 75, 48, 38, (206, 82, 52))
    pensel(d, [(CX + sx * 60, CY - 158), (CX + sx * 130, CY - 206), (CX + sx * 215, CY - 160)], 17, SV)
    oga(d, CX + sx * 128, CY - 78, .95, 6)
pensel(d, [(CX + 22, CY - 90), (CX + 38, CY - 10), (CX + 62, CY + 38), (CX + 20, CY + 62), (CX - 34, CY + 50)], 7, SV)
for sx in (-1, 1):
    pensel(d, [(CX + sx * 6, CY + 96), (CX + sx * 80, CY + 84), (CX + sx * 150, CY + 128), (CX + sx * 212, CY + 98)], 27, SV)
d.polygon(P(kurva([(CX - 118, CY + 146), (CX, CY + 176), (CX + 118, CY + 146), (CX + 62, CY + 224), (CX, CY + 240), (CX - 62, CY + 224), (CX - 118, CY + 146)], 14)), fill=RO)
d.polygon(P(kurva([(CX - 92, CY + 158), (CX, CY + 182), (CX + 92, CY + 158), (CX + 40, CY + 196), (CX - 40, CY + 196), (CX - 92, CY + 158)], 14)), fill=(244, 236, 214))
slut(b, "farbror")
# 2: blinkande måne, halva ansiktet i blått
b, d = ark((222, 196, 128))
for i in range(16):
    x = (i + .5) * W / 16
    d.polygon(P([(x - 44, 0), (x + 44, 0), (x + 4, 330), (x - 4, 330)]), fill=(52, 84, 120)), d.polygon(P([(x - 44, H), (x + 44, H), (x + 4, H - 330), (x - 4, H - 330)]), fill=(52, 84, 120))
oval(d, CX, CY, 330, 345, (236, 214, 148))
d.polygon(P(kurva([(CX - 40, CY - 345), (CX + 190, CY - 285), (CX + 318, CY - 90), (CX + 318, CY + 100), (CX + 180, CY + 290), (CX - 40, CY + 345), (CX + 40, CY + 190), (CX - 6, CY + 90), (CX + 66, CY + 34), (CX + 26, CY - 90), (CX + 50, CY - 210), (CX - 40, CY - 345)], 14)), fill=(112, 142, 164))
oga(d, CX - 140, CY - 70, 1.0, 10, (120, 74, 34))
pensel(d, [(CX + 78, CY - 62), (CX + 142, CY - 34), (CX + 212, CY - 70)], 9, SV)
for k in range(4):
    pensel(d, [(CX + 96 + k * 32, CY - 48 + 8 * (k in (1, 2))), (CX + 92 + k * 38, CY - 20 + 8 * (k in (1, 2)))], 3.5, SV)
pensel(d, [(CX - 214, CY - 146), (CX - 146, CY - 186), (CX - 62, CY - 150)], 13, SV), pensel(d, [(CX + 74, CY - 128), (CX + 148, CY - 150), (CX + 222, CY - 112)], 13, SV)
pensel(d, [(CX + 26, CY - 90), (CX + 44, CY - 10), (CX + 66, CY + 34), (CX + 18, CY + 60), (CX - 22, CY + 48)], 7, SV)
oval(d, CX - 212, CY + 78, 56, 46, (214, 112, 78)), oval(d, CX + 214, CY + 78, 56, 46, (164, 108, 112))
pensel(d, [(CX - 168, CY + 112), (CX - 90, CY + 176), (CX + 30, CY + 194), (CX + 146, CY + 146), (CX + 186, CY + 92)], 11, RO), pensel(d, [(CX - 58, CY + 226), (CX + 10, CY + 238), (CX + 70, CY + 222)], 6, SV)
slut(b, "blink")
# 3: förvånad, sjungande gumma
b, d = ark((186, 52, 34))
for i in range(30):
    d.rectangle((i * W / 30 * Q, 0, (i * W / 30 + W / 60) * Q, H * Q), fill=(228, 172, 60))
oval(d, CX, CY, 350, 350, (186, 52, 34)), oval(d, CX, CY, 322, 326, (238, 192, 96))
for sx in (-1, 1):
    oga(d, CX + sx * 126, CY - 84, 1.02, -4, (76, 104, 58))
    for k in range(3):
        pensel(d, [(CX + sx * (160 + k * 18), CY - 118 + k * 14), (CX + sx * (178 + k * 24), CY - 150 + k * 20)], 4, SV)
    pensel(d, [(CX + sx * 66, CY - 176), (CX + sx * 132, CY - 226), (CX + sx * 206, CY - 192)], 9, SV)
    oval(d, CX + sx * 202, CY + 62, 62, 62, (214, 92, 66))
    pensel(d, [(CX + sx * 60, CY - 316), (CX + sx * 190, CY - 270), (CX + sx * 292, CY - 130), (CX + sx * 300, CY + 6), (CX + sx * 270, CY - 6)], 22, (104, 54, 30))
pensel(d, [(CX - 16, CY - 34), (CX - 30, CY + 20), (CX, CY + 36), (CX + 28, CY + 20)], 6, SV)
oval(d, CX, CY + 146, 74, 88, RO), oval(d, CX, CY + 150, 48, 60, (74, 20, 20)), oval(d, CX, CY + 186, 34, 22, (206, 92, 76))
slut(b, "gumma")
# randiga
for namn, c in (("rand1", ((206, 64, 38), (230, 176, 66), (66, 108, 84), (232, 214, 160))), ("rand2", ((58, 92, 130), (228, 206, 150), (190, 58, 40), (228, 206, 150)))):
    b, d = ark(c[0])
    n = 24
    for i in range(n):
        d.rectangle((i * W / n * Q, 0, (i + 1) * W / n * Q, H * Q), fill=c[i % 4])
    d.rectangle((0, 0, W * Q, 90 * Q), fill=c[0]), d.rectangle((0, (H - 90) * Q, W * Q, H * Q), fill=c[0])
    slut(b, namn)
if __name__ == "__main__":
    A = Image.new("RGB", (1536, 512))
    for i, n in enumerate(("farbror", "blink", "gumma")):
        A.paste(Image.open(f"{UT}/lykta_{n}.png").crop((512, 0, 1536, 1024)).resize((512, 512)), (i * 512, 0))
    A.save(f"{UT}/koll2.jpg")
