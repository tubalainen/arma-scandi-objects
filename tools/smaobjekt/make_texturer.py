r"""Texturer för småobjekten: grafikatlas (skyltar, menyer, namn) och kakel (vitt/tonbart + blommigt) med gemensam NMO.

    python tools\smaobjekt\make_texturer.py    -> Assets\Props\Nordic\Smaobjekt\Data\*.tif + tools\smaobjekt\grafik.json
Alla namn och märken är påhittade. Matbilder och kakelmotiv: kalla\*_nb3.png (Nano Banana 3 via PixelDojo, 2026-12-22).
BCR: alfa = strävhet. NMO: R/G normal (OpenGL), B metall, alfa AO.
"""
import json, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "mod/SkandinaviskaObjekt/Assets/Props/Nordic/Smaobjekt/Data"
OUT.mkdir(parents=True, exist_ok=True)
S = 2048
ROD, MROD, GUL, VIT, MORK, BLA = (190, 28, 30), (120, 14, 18), (250, 190, 30), (248, 246, 240), (26, 28, 32), (22, 70, 140)
BL, BA = "ariblk.ttf", "bahnschrift.ttf"
random.seed(4)
R = {}
atlas = Image.new("RGB", (S, S), (128, 128, 128))
rough = Image.new("L", (S, S), 130)
cur = [0, 0, 0]


def F(n, s):
    return ImageFont.truetype(f"C:/Windows/Fonts/{n}", s)


def fit(d, box, text, font=BL, fill=VIT, align="c", maxs=400):
    x0, y0, x1, y1 = box
    s = maxs
    while True:
        b = d.textbbox((0, 0), text, font=F(font, s))
        if s <= 8 or (b[2] - b[0] <= x1 - x0 and b[3] - b[1] <= y1 - y0):
            break
        s -= 2
    w, h = b[2] - b[0], b[3] - b[1]
    x = x0 if align == "l" else x1 - w if align == "r" else x0 + (x1 - x0 - w) / 2
    d.text((x - b[0], y0 + (y1 - y0 - h) / 2 - b[1]), text, font=F(font, s), fill=fill)


def slot(name, w, h, bg=VIT):
    """Ny ruta i hyllpackning, ritas i dubbel storlek."""
    if cur[0] + w > S:
        cur[0], cur[1], cur[2] = 0, cur[1] + cur[2] + 6, 0
    x, y = cur[0], cur[1]
    assert y + h <= S, name
    cur[0] += w + 6
    cur[2] = max(cur[2], h)
    R[name] = [(x + 1) / S, 1 - (y + h - 1) / S, (x + w - 1) / S, 1 - (y + 1) / S]
    im = Image.new("RGB", (w * 2, h * 2), bg)
    return im, ImageDraw.Draw(im), (x, y, w, h)


def done(im, b):
    atlas.paste(im.resize(b[2:], Image.LANCZOS), b[:2])


mat = Image.open(HERE / "kalla/meny_nb3.png").convert("RGB")
q = mat.width // 2
FOTO = [mat.crop((i % 2 * q + 40, i // 2 * q + 40, i % 2 * q + q - 40, i // 2 * q + q - 40)) for i in range(4)]


def korv(d, x, y, w, h):
    """Glad korv i bröd."""
    d.rounded_rectangle([x + w * .06, y + h * .34, x + w * .94, y + h], h // 3, fill=(236, 178, 96))
    d.rounded_rectangle([x, y + h * .08, x + w, y + h * .66], int(h * .29), fill=(196, 70, 40))
    p = [(x + w * (.1 + .08 * i), y + h * (.2 if i % 2 else .42)) for i in range(6)]
    d.line(p, fill=GUL, width=max(4, int(h * .07)), joint="curve")
    for ex in (.70, .80):
        d.ellipse([x + w * ex - h * .06, y + h * .18, x + w * ex + h * .06, y + h * .34], fill=VIT)
        d.ellipse([x + w * ex - h * .02, y + h * .22, x + w * ex + h * .04, y + h * .32], fill=MORK)
    d.arc([x + w * .67, y + h * .22, x + w * .83, y + h * .56], 15, 165, fill=MORK, width=max(4, int(h * .05)))


# ---------------------------------------------------------------- korvkiosken
im, d, b = slot("band", 1500, 150, ROD)
W, H = im.size
d.rectangle([0, H * .88, W, H], fill=GUL)
korv(d, 90, 50, 420, 180)
fit(d, (600, 24, W - 640, H * .84), "GLADKORVEN", BL)
korv(d, W - 520, 50, 420, 180)
done(im, b)
im, d, b = slot("band_tom", 120, 150, ROD)
d.rectangle([0, im.size[1] * .88, im.size[0], im.size[1]], fill=GUL)
done(im, b)
im, d, b = slot("oppet", 300, 150, GUL)
fit(d, (30, 24, 570, 130), "ÖPPET", BL, MROD)
fit(d, (30, 150, 570, 205), "MÅN–TOR 10–22", BA, MORK)
fit(d, (30, 220, 570, 275), "FRE–LÖR 10–03", BA, MORK)
done(im, b)
MENY = [("Kokt med bröd", "12:-"), ("Grillad med bröd", "15:-"), ("Mosbricka, 2 grillade", "39:-"), ("Tunnbrödsrulle", "38:-"),
        ("Räksallad extra", "8:-"), ("Hamburgare 90 g", "25:-"), ("Ostburgare med pommes", "49:-"), ("Pommes frites", "18:-"),
        ("Bostongurka, rostad lök", "0:-"), ("Läsk 33 cl", "12:-"), ("Kaffe", "10:-")]
im, d, b = slot("meny", 840, 560, MORK)
W, H = im.size
d.rectangle([0, 0, W, 150], fill=ROD)
fit(d, (40, 22, W - 40, 128), "VARMT & GOTT", BL)
for i in range(4):
    f = FOTO[i].resize((380, 380), Image.LANCZOS)
    im.paste(f, (30 + i % 2 * 400, 180 + i // 2 * 410))
for i, (n, p) in enumerate(MENY):
    y = 176 + i * 83
    fit(d, (850, y, W - 190, y + 58), n, BA, VIT, "l", 54)
    fit(d, (W - 180, y, W - 36, y + 58), p, BL, GUL, "r", 50)
done(im, b)
im, d, b = slot("affisch_korv", 400, 560, GUL)
W, H = im.size
im.paste(FOTO[0].resize((W, W), Image.LANCZOS), (0, 170))
d.rectangle([0, 0, W, 190], fill=ROD)
fit(d, (36, 26, W - 36, 164), "GRILLAD", BL)
d.rectangle([0, 900, W, H], fill=ROD)
fit(d, (36, 920, W - 36, H - 24), "MED BRÖD 15:-", BL, GUL)
done(im, b)
im, d, b = slot("affisch_rulle", 400, 560, ROD)
im.paste(FOTO[1].resize((W, W), Image.LANCZOS), (0, 170))
d.rectangle([0, 0, W, 190], fill=BLA)
fit(d, (30, 26, W - 30, 164), "TUNNBRÖDSRULLE", BL)
d.rectangle([0, 900, W, H], fill=BLA)
fit(d, (36, 920, W - 36, H - 24), "MED MOS 38:-", BL, GUL)
done(im, b)
im, d, b = slot("kyl", 330, 700, (235, 238, 238))
W, H = im.size
d.rectangle([0, 0, W, 170], fill=BLA)
fit(d, (30, 30, W - 30, 140), "KALL LÄSK", BL)
d.rectangle([26, 196, W - 26, H - 40], fill=(206, 222, 230))
C = [(200, 40, 40), (240, 180, 30), (40, 110, 180), (40, 140, 70), (230, 110, 30), (30, 30, 34)]
for r in range(5):
    y1 = 420 + r * 226
    for k in range(9):
        c = C[(k // 2 + r) % 6]
        x = 40 + k * 65
        d.rounded_rectangle([x, y1 - 150, x + 52, y1], 10, fill=c)
        d.rectangle([x + 14, y1 - 186, x + 38, y1 - 146], fill=c)
        d.rectangle([x + 12, y1 - 192, x + 40, y1 - 180], fill=VIT)
        d.rectangle([x, y1 - 100, x + 52, y1 - 56], fill=VIT)
    d.rectangle([26, y1, W - 26, y1 + 14], fill=(130, 140, 146))
done(im, b)
# ---------------------------------------------------------------- telefonkiosken
im, d, b = slot("telefon", 540, 150)
fit(d, (110, 62, 970, 238), "TELEFON", "arialbd.ttf", (18, 18, 20))
done(im, b)
im, d, b = slot("tel_info", 300, 420)
W, H = im.size
d.rectangle([0, 0, W, 110], fill=BLA)
fit(d, (30, 20, W - 30, 92), "SÅ HÄR RINGER DU", BL)
for i, t in enumerate(("1. Lyft luren", "2. Sätt i kort eller mynt", "3. Vänta på ton", "4. Slå numret")):
    fit(d, (40, 140 + i * 74, W - 40, 192 + i * 74), t, BA, MORK, "l", 46)
d.rectangle([30, 460, W - 30, 610], fill=ROD)
fit(d, (50, 480, W - 50, 590), "SOS 112", BL)
fit(d, (40, 640, W - 40, 690), "Nödsamtal är gratis", BA, MORK)
fit(d, (40, 720, W - 40, 790), "Kiosk nr 0554-17", BA, (90, 94, 98))
done(im, b)
# ---------------------------------------------------------------- postlådor
for n, bg, fg, rub in (("post_gul", (247, 197, 0), (20, 60, 130), "HELA LANDET"), ("post_bla", (20, 82, 160), VIT, "LOKALPOST")):
    im, d, b = slot(n, 330, 330, bg)
    W, H = im.size
    d.rounded_rectangle([180, 50, W - 180, 260], 14, outline=fg, width=16)
    d.line([(190, 62), (W / 2, 176), (W - 190, 62)], fill=fg, width=16, joint="curve")
    fit(d, (60, 290, W - 60, 410), "BREV", BL, fg)
    fit(d, (60, 426, W - 60, 480), rub, BL, fg)
    d.rectangle([70, 510, W - 70, 620], fill=VIT)
    fit(d, (90, 518, W - 90, 566), "Töms vardagar kl. 17.00", BA, MORK)
    fit(d, (90, 568, W - 90, 612), "Senaste tömning före helg fre 17.00", BA, MORK)
    done(im, b)
for i, (n, k) in enumerate((("ANDERSSON", 12), ("LINDQVIST", 14), ("BERG", 16), ("NYSTRÖM", 18), ("HOLM & EK", 20), ("ÅKESSON", 22))):
    im, d, b = slot(f"namn{i}", 170, 60)
    d.rectangle([4, 4, 335, 115], outline=(110, 110, 110), width=4)
    fit(d, (16, 18, 240, 102), n, BA, MORK, "l", 70)
    fit(d, (252, 18, 326, 102), str(k), BL, MORK)
    done(im, b)
im, d, b = slot("reklam", 170, 60, GUL)
fit(d, (16, 12, 324, 60), "INGEN REKLAM", BL, MORK)
fit(d, (16, 66, 324, 108), "TACK!", BL, MORK)
done(im, b)

# anslagstavlan i telefonkiosken: taxor och prefix till vänster, livbojen till höger (egen text)
im, d, b = slot("anslag", 540, 300, (232, 226, 210))
d.rectangle([0, 0, 640, 60], fill=(214, 88, 30))
fit(d, (20, 10, 620, 50), "RIKTNUMMER OCH TAXOR", BA, VIT)
for i in range(3):
    x = 20 + i * 210
    fit(d, (x, 76, x + 190, 104), ("NORR", "MITT", "SYD")[i], BA, (170, 50, 20), "l", 30)
    for k in range(13):
        d.rectangle([x, 122 + k * 33, x + random.randint(80, 125), 132 + k * 33], fill=(96, 92, 86))
        d.rectangle([x + 140, 122 + k * 33, x + 182, 132 + k * 33], fill=(60, 58, 56))
d.rectangle([660, 20, 1060, 580], fill=(18, 84, 150))
d.ellipse([720, 60, 1000, 340], outline=VIT, width=62)
for v in (20, 110, 200, 290):
    d.arc([720, 60, 1000, 340], v, v + 40, fill=(206, 50, 26), width=62)
fit(d, (680, 380, 1040, 450), "RÖR INTE BOJEN", BL, VIT)
fit(d, (680, 460, 1040, 505), "Den räddar liv.", BA, VIT)
fit(d, (680, 520, 1040, 565), "Nödsamtal 112", BL, GUL)
done(im, b)
im, d, b = slot("katalog", 200, 290)
d.rectangle([0, 420, 400, 580], fill=(30, 130, 200))
for i in range(4):
    d.polygon([(40 + i * 90, 400), (90 + i * 90, 400), (150 + i * 90, 120), (100 + i * 90, 120)], fill=(20, 20, 24))
fit(d, (20, 20, 380, 100), "KATALOGEN", BL, (20, 20, 24))
fit(d, (20, 440, 380, 560), "2004", BL, VIT)
done(im, b)

# byanslagstavlan: projektets egna affischer, kallelse och handskrivna lappar (alla namn och nummer påhittade)
for n in ("Midsommar", "Loppis", "Dansband", "Allemansratten"):
    im, d, b = slot("aff_" + n, 180, 270)
    im.paste(Image.open(HERE / f"kalla/affisch_{n}.png"), (0, 0))
    done(im, b)
im, d, b = slot("aff_stamma", 180, 270, (250, 249, 244))
d.rectangle([0, 0, 360, 84], fill=(24, 74, 44))
fit(d, (20, 14, 340, 70), "KALLELSE", BL)
fit(d, (20, 100, 340, 160), "BYASTÄMMA", BL, MORK)
for i, t in enumerate(("Torsdag kl. 19", "i bygdegården", "Val av styrelse", "Snöröjningen", "Vägföreningen", "Kaffe och bulle")):
    fit(d, (30, 180 + i * 46, 330, 216 + i * 46), t, "arialbd.ttf" if i < 2 else "arial.ttf", MORK, "c", 34)
fit(d, (30, 474, 330, 520), "Välkomna! Byalaget", "georgiai.ttf", (24, 74, 44))
done(im, b)
im, d, b = slot("tavla_skylt", 640, 92, (250, 247, 236))
d.rectangle([8, 8, 1271, 175], outline=(120, 30, 22), width=8)
fit(d, (50, 28, 1230, 156), "BYALAGETS ANSLAGSTAVLA", BA, (30, 28, 26))
done(im, b)


def lapp(name, bg, rub, rader, fot=None, remsor=False, farg=MORK):
    im, d, b = slot("lapp_" + name, 120, 170, bg)
    fit(d, (14, 16, 226, 66), rub, "arialbd.ttf", farg)
    for i, t in enumerate(rader):
        fit(d, (18, 82 + i * 38, 222, 112 + i * 38), t, "segoepr.ttf", (34, 40, 70), "c", 30)
    if fot:
        fit(d, (18, 286, 222, 326), fot, "arialbd.ttf", farg)
    if remsor:
        for i in range(8):
            x = i * 30
            if i in (2, 5, 6):
                d.rectangle([x, 262, x + 30, 340], fill=(112, 74, 40))
            else:
                r = Image.new("RGB", (74, 26), bg)
                fit(ImageDraw.Draw(r), (2, 3, 72, 23), "0980-319 291", "arial.ttf", MORK)
                im.paste(r.rotate(90, expand=True), (x + 2, 264))
            d.line([x, 262, x, 340], fill=(150, 150, 150), width=2)
    return im, d, b


im, d, b = lapp("katt", (250, 250, 246), "BORTSPRUNGEN", (), "Murre  0980-319 292", farg=(180, 30, 24))
d.rectangle([40, 78, 200, 270], fill=(168, 190, 150))
d.ellipse([72, 150, 168, 290], fill=(70, 66, 64))
d.ellipse([80, 100, 160, 176], fill=(70, 66, 64))
for q in ([(82, 128), (86, 86), (114, 106)], [(158, 128), (154, 86), (126, 106)]):
    d.polygon(q, fill=(70, 66, 64))
for x in (98, 128):
    d.ellipse([x, 126, x + 14, 142], fill=(200, 220, 60))
d.rectangle([40, 271, 200, 284], fill=(250, 250, 246))
done(im, b)
im, d, b = lapp("ved", (252, 236, 120), "VED SÄLJES", ("Torr björk", "600 kr/m³", "Kan köras hem", "Ring Sven"), remsor=True)
done(im, b)
im, d, b = lapp("fiske", (206, 226, 240), "FISKEKORT", ("Dag 50 kr", "Vecka 150 kr", "Säljs i kiosken", "Högst 3 öringar"), "Storsjöns FVO")
done(im, b)
im, d, b = lapp("piano", (250, 250, 246), "PIANOLEKTION", ("Barn och vuxna", "Tisdagar", "Första gången", "gratis!"), remsor=True)
done(im, b)
im, d, b = lapp("stad", (196, 226, 170), "STÄDDAG", ("Badplatsen", "lördag kl. 10", "Ta med kratta", "Vi grillar korv"), "Alla hjälps åt")
done(im, b)
im, d, b = lapp("cykel", (250, 214, 190), "CYKEL SÄLJES", ("Dam, 3 växlar", "Röd, fint skick", "400 kr", "Prata med Berit"), "0980-319 293")
done(im, b)

# tätortens anslagstavla (ägarens bild): välvd skylt, tre affischer (liggande i atlasen, roterade 90 grader moturs), fyra blad
im, d, b = slot("tat_skylt", 640, 100, (176, 180, 184))
fit(d, (300, 86, 980, 170), "ANSLAGSTAVLA", "arialbd.ttf", (16, 16, 18))
done(im, b)


def ligg(name, rita, bg):
    im, d, b = slot(name, 264, 176)
    p = Image.new("RGB", (352, 528), bg)
    rita(p, ImageDraw.Draw(p))
    im.paste(p.rotate(90, expand=True), (0, 0))
    done(im, b)


def jazz(p, d):
    fit(d, (20, 18, 332, 60), "Husbandet bjuder på", "georgiai.ttf", MORK)
    d.polygon([(0, 330), (352, 210), (352, 330), (0, 450)], fill=(20, 20, 22))
    for i in range(9):
        x = i * 40
        y = 330 - x * 120 / 352
        d.polygon([(x + 3, y + 8), (x + 37, y - 4), (x + 37, y + 104), (x + 3, y + 116)], fill=VIT)
        if i % 7 not in (2, 6):
            d.polygon([(x + 27, y + 0), (x + 51, y - 8), (x + 51, y + 56), (x + 27, y + 64)], fill=(20, 20, 22))
    for x, y in ((70, 190), (160, 150), (250, 120)):
        d.ellipse([x, y, x + 34, y + 25], fill=(20, 20, 22))
        d.line([x + 31, y + 12, x + 31, y - 62], fill=(20, 20, 22), width=6)
        d.polygon([(x + 31, y - 62), (x + 58, y - 36), (x + 31, y - 42)], fill=(20, 20, 22))
    fit(d, (120, 420, 336, 470), "Jazz på", "georgia.ttf", MORK, "r")
    fit(d, (60, 470, 336, 516), "Folkets hus", "georgia.ttf", MORK, "r")


def barnens(p, d):
    d.rectangle([24, 90, 328, 410], fill=(120, 190, 226))
    d.pieslice([-40, 310, 392, 640], 180, 360, fill=(74, 156, 66))
    d.rectangle([0, 411, 352, 528], fill=(206, 36, 32))
    d.rectangle([0, 90, 23, 411], fill=(206, 36, 32))
    d.rectangle([329, 90, 352, 411], fill=(206, 36, 32))
    d.ellipse([134, 150, 180, 196], fill=(230, 60, 40))
    d.ellipse([172, 150, 218, 196], fill=(230, 60, 40))
    d.polygon([(137, 182), (215, 182), (176, 236)], fill=(230, 60, 40))
    for x, f in ((96, MORK), (256, VIT)):
        s = 1 if x < 176 else -1
        d.ellipse([x - 26, 130, x + 26, 182], fill=f)
        d.line([x, 180, x, 286], fill=f, width=40)
        d.line([x, 206, x + s * 66, 232], fill=f, width=20)
        d.line([x, 206, x - s * 44, 170], fill=f, width=20)
        d.line([x, 280, x - 28, 366], fill=f, width=22)
        d.line([x, 280, x + 28, 366], fill=f, width=22)
    fit(d, (20, 18, 332, 78), "Barnens dag", BL)
    fit(d, (20, 424, 332, 466), "Lördag i stadsparken", "arialbd.ttf")
    fit(d, (20, 474, 332, 512), "Ansiktsmålning · Fiskdamm · Saft", "arial.ttf")


def film(p, d):
    for y in range(80, 420):
        g = 210 - int((y - 80) * .33)
        d.line([0, y, 352, y], fill=(g, g, g + 4))
    d.ellipse([200, 110, 310, 220], fill=(238, 238, 236))
    k = (26, 26, 30)
    d.ellipse([150, 142, 192, 186], fill=k)
    d.line([168, 184, 150, 280], fill=k, width=46)
    d.line([160, 204, 222, 236, 250, 206], fill=k, width=17, joint="curve")
    d.line([158, 206, 104, 226, 84, 268], fill=k, width=17, joint="curve")
    d.line([152, 276, 206, 316, 190, 384], fill=k, width=22, joint="curve")
    d.line([148, 276, 112, 334, 48, 350], fill=k, width=22, joint="curve")
    d.rectangle([0, 0, 352, 80], fill=k)
    fit(d, (16, 14, 336, 68), "FILMKLUBBEN", BL)
    fit(d, (16, 430, 336, 472), "Mannen som sprang", "arialbd.ttf", MORK)
    fit(d, (16, 478, 336, 516), "Onsdag 19.00 · Biblioteket", "arial.ttf", MORK)


ligg("tat_jazz", jazz, (250, 250, 248))
ligg("tat_barn", barnens, (206, 36, 32))
ligg("tat_film", film, (250, 250, 248))


def blad(name, rub, n, rand=None):
    im, d, b = slot(name, 120, 170, (250, 250, 248))
    x0 = 20
    if rand:
        d.rectangle([0, 0, 44, 340], fill=(196, 34, 40))
        r = Image.new("RGB", (310, 34), (196, 34, 40))
        fit(ImageDraw.Draw(r), (4, 3, 306, 31), rand, "arialbd.ttf")
        im.paste(r.rotate(90, expand=True), (5, 15))
        x0 = 60
    fit(d, (x0, 20, 224, 52), rub, "arialbd.ttf", MORK)
    for i in range(n):
        d.rectangle([x0, 74 + i * 18, x0 + (224 - x0) * random.uniform(.55, 1), 80 + i * 18], fill=(120, 120, 124))
    return im, d, b


done(*(lambda q: (q[0], q[2]))(blad("tat_hyra", "Årsmöte 14 mars", 13, "HYRESGÄSTERNA")))
done(*(lambda q: (q[0], q[2]))(blad("tat_tvatt", "Info", 14)))
im, d, b = blad("tat_kurs", "Höstens kurser", 9)
for i, f in enumerate(((210, 120, 30), (70, 140, 70), (60, 100, 170))):
    d.rectangle([24 + i * 68, 250, 80 + i * 68, 318], fill=f)
done(im, b)


def save(name, rgb, a):
    im = rgb.convert("RGBA")
    im.putalpha(a)
    im.save(OUT / name, compression=None)


save("SO_Smaobjekt_Grafik_BCR.tif", atlas, rough)
atlas.save(HERE / "kalla/grafik_kontroll.png")
(HERE / "grafik.json").write_text(json.dumps(R, indent=1), encoding="utf-8")

# ---------------------------------------------------------------- kakel: 4 x 4 plattor per UV-enhet
N, K = 2048, 4
P = N // K
yy, xx = np.mgrid[0:N, 0:N]
fx, fy = np.minimum(xx % P, P - 1 - xx % P), np.minimum(yy % P, P - 1 - yy % P)
e = np.minimum(fx, fy).astype(float)             # avstånd till plattans kant i px
FOG, FAS = 5, 16
fog = np.clip((e - FOG) / 3, 0, 1)
rng = np.random.default_rng(5)
ton = rng.uniform(.955, 1.0, (K, K))[yy // P, xx // P]
low = np.asarray(Image.fromarray((rng.random((24, 24)) * 255).astype("uint8")).resize((N, N), Image.BICUBIC), float) / 255
vit = np.stack([(v * ton * (.975 + .025 * low)) for v in (240, 238, 230)], -1)
fogf = np.array([178, 172, 160.0])
a = Image.fromarray((np.where(fog > .5, 40 + 22 * low, 215)).astype("uint8"))


def kakel(name, base):
    c = base * fog[..., None] + fogf * (1 - fog[..., None])
    save(name, Image.fromarray(np.clip(c, 0, 255).astype("uint8")), a)


kakel("SO_Smaobjekt_KakelVit_BCR.tif", vit)
# motivet: jämna ut ljuset i målade plattan och lägg bara färgen (kvot mot glasyren) på vår platta
src = Image.open(HERE / "kalla/kakel_blomma_nb3.png").convert("RGB")
w = src.width
m = np.asarray(src.crop((int(.17 * w), int(.17 * w), int(.83 * w), int(.83 * w))).resize((P, P), Image.LANCZOS), float)
kv = m / np.array([222, 222, 217.0])
mask = np.clip((.90 - kv.min(-1)) / .10, 0, 1)
mask = np.asarray(Image.fromarray((mask * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.6)), float)[..., None] / 255
kv = 1 + (np.clip(kv, 0, 1) - 1) * mask
blom = vit.copy()
for i in range(K):
    for j in range(K):
        t = kv[:, ::-1] if (i + j) % 2 else kv
        blom[i * P:(i + 1) * P, j * P:(j + 1) * P] *= t
kakel("SO_Smaobjekt_KakelBlom_BCR.tif", blom)
h = np.clip((e - FOG) / FAS, 0, 1)
h = 1 - (1 - h) ** 2                              # rundad fas
gx, gy = np.gradient(h * 9, axis=1), np.gradient(h * 9, axis=0)
nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
nmo = np.stack([(-gx * nz) * .5 + .5, (gy * nz) * .5 + .5, np.zeros_like(nz), .72 + .28 * h], -1)
Image.fromarray((nmo * 255).astype("uint8"), "RGBA").save(OUT / "SO_Smaobjekt_Kakel_NMO.tif", compression=None)
Image.fromarray(np.clip(blom, 0, 255).astype("uint8")).resize((900, 900)).save(HERE / "kalla/kakel_kontroll.png")
print("TEXTURER OK", len(R), "rutor, höjd", cur[1] + cur[2])
