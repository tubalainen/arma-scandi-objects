r"""Varuatlasen SO_Butik_Varor (4096 x 4096): 96 förpackningar och frukter ur motiv\varor\ark_*.png (Nano Banana 3, påhittade märken),
prislister, färgrutor och fruktskal. RGB = färg, alfa = råhet per förpackning.

    python tools\butik\make_varor.py            -> .tmp\butik\stage\SO_Butik_Varor_BCR.tif + tools\butik\varor.json

Skriver aldrig i mod\: run_butik.py kopierar in filen i den egna köplatsen. Ersätter varudelen av make_textures.py."""
import json, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
UT = ROOT / ".tmp/butik/stage"; UT.mkdir(parents=True, exist_ok=True)
S = 4096
R = random.Random(3)
at = Image.new("RGB", (S, S), (120, 118, 112)); al = Image.new("L", (S, S), 150)
REG = {}
ARK = {  # ark: (namn i läsordning, cellbredd, cellhöjd, råhet)
    "torrt": ("knacke havregryn musli cornflakes spagetti makaroner pannkaksmix ris", 332, 428, 125),
    "kaffe": ("brygg morkrost te kakao socker vetemjol ragmjol strobrod", 332, 428, 120),
    "kakor": ("havrekakor pepparkakor skorpor digestive chips1 chips2 choklad godis", 332, 428, 100),
    "hushall": ("tvatt disk sapa schampo toapapper hushallspapper blojor tval", 332, 428, 95),
    "fryst": ("fiskpinnar artor pytt pizza glass pommes blabar kottbullar_f", 332, 428, 105),
    "kiosk": ("cigg1 cigg2 cigg3 cigg4 snus1 snus2 chokladkaka tuggummi", 332, 428, 95),
    "burk": ("artsoppa tomater majs bonor ravioli ananas kattmat fiskbullar", 403, 318, 120),
    "dricka": ("cola sockerdricka paronsoda apelsin vatten folkol lattol saft", 403, 318, 95),
    "brod": ("rostbrod graham kavring tunnbrod kanelbullar hamburger sockerkaka frallor", 403, 318, 85),
    "kyl": ("smor ost skinka bacon falukorv leverpastej agg kottbullar", 403, 318, 90),
    "mjolk": ("mjolk mellan latt fil yog1 yog2 gradde juice", 232, 464, 130),
    "frukt": ("apple banana orange tomato cucumber potato lettuce carrot", 504, 440, 110)}
cur = [0, 0, 0]          # x, y, radhöjd
P = 6                    # marginal mot grannen (mip)


def plats(w, h):
    if cur[0] + w + P > S:
        cur[0], cur[1], cur[2] = 0, cur[1] + cur[2], 0
    x, y = cur[0] + P // 2, cur[1] + P // 2
    cur[0] += w + P; cur[2] = max(cur[2], h + P)
    assert y + h <= S, (y, h)
    return x, y


def lagg(namn, im, rough, inset=1.5):
    w, h = im.size
    x, y = plats(w, h)
    ut = Image.new("RGB", (w + P, h + P)); ut.paste(im.resize((w + P, h + P)), (0, 0)); ut.paste(im, (P // 2, P // 2))
    at.paste(ut, (x - P // 2, y - P // 2)); al.paste(rough, (x - P // 2, y - P // 2, x + w + P // 2, y + h + P // 2))
    REG[namn] = [(x + inset) / S, 1 - (y + h - inset) / S, (x + w - inset) / S, 1 - (y + inset) / S]


KALLOR = {}
DELA = {"kiosk": .588}
for ark in ("torrt", "kaffe", "kakor", "hushall", "fryst", "kiosk", "burk", "dricka", "brod", "kyl", "frukt", "mjolk"):
    namn, w, h, rough = ARK[ark]
    im = Image.open(HERE / f"motiv/varor/ark_{ark}.png").convert("RGB")
    cw, ch = im.width / 4, im.height / 2
    for i, n in enumerate(namn.split()):
        c, r = i % 4, i // 4
        m = .012 if ark != "frukt" else .03
        d = DELA.get(ark, .5) * im.height                   # radernas gräns
        y0, y1 = (0, d) if r == 0 else (d, im.height)
        cell = im.crop((round((c + m) * cw), round(y0 + m * ch), round((c + 1 - m) * cw), round(y1 - m * ch)))
        KALLOR[n] = cell
        lagg(n, cell.resize((w, h), Image.LANCZOS), rough)


# ryggplåt: ljusast mitt på, mörkare upp mot hyllan ovanför och ned mot varorna. Stolpe med urtag var 25:e mm (0,25 m hög)
im = Image.new("RGB", (72, 256)); px = im.load()
for y in range(256):
    t = y / 255; v = .50 + .5 * min(1, t / .45) if t < .45 else 1 - .22 * (t - .45) / .55
    for x in range(72):
        px[x, y] = tuple(int(c * v) for c in (202, 196, 181))
lagg("rygg", im, 140, 8)
im = Image.new("RGB", (40, 256), (188, 188, 183)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 4, 256), fill=(214, 214, 208)); d.rectangle((35, 0, 40, 256), fill=(150, 150, 146))
for i in range(10):
    d.rectangle((16, 8 + i * 25.6, 23, 22 + i * 25.6), fill=(28, 28, 28))
lagg("stolpe", im, 120, 2)


def font(sz, n="arialbd.ttf"):
    return ImageFont.truetype("C:/Windows/Fonts/" + n, sz)


# hyllkantens prislappar: en lapp per vara (hyllor.py sätter den mitt under varugruppen), några gula extrapriser och röda medlemspriser.
# 1 lapp = 114 x 66 px = 70 x 41 mm. Remsorna ligger på samma platser i atlasen som de gamla färdiga prislisterna, så inga andra rutor flyttas
LAPP = {"knacke": ("Knäckebröd", "14:90"), "havregryn": ("Havregryn 1 kg", "12:50"), "musli": ("Müsli 750 g", "26:90"), "cornflakes": ("Cornflakes", "24:90"), "spagetti": ("Spagetti 1 kg", "9:90"),
        "makaroner": ("Makaroner", "11:90"), "pannkaksmix": ("Pannkaksmix", "13:90"), "ris": ("Ris 1 kg", "17:90"), "brygg": ("Bryggkaffe", "24:90"), "morkrost": ("Mörkrost", "24:90"), "te": ("Te 50 påsar", "19:90"),
        "kakao": ("Kakao 200 g", "21:50"), "socker": ("Strösocker 1 kg", "10:90"), "vetemjol": ("Vetemjöl 2 kg", "11:90"), "ragmjol": ("Rågmjöl 2 kg", "14:90"), "strobrod": ("Ströbröd", "8:90"),
        "havrekakor": ("Havrekakor", "15:90"), "pepparkakor": ("Pepparkakor", "18:90"), "skorpor": ("Skorpor", "16:50"), "digestive": ("Digestive", "12:90"), "chips1": ("Chips 250 g", "19:90"),
        "chips2": ("Chips 250 g", "19:90"), "choklad": ("Choklad", "13:90"), "godis": ("Godispåse", "15:90"), "tvatt": ("Tvättmedel", "49:90"), "disk": ("Diskmedel", "18:90"), "sapa": ("Såpa 1 l", "29:90"),
        "schampo": ("Schampo", "24:90"), "toapapper": ("Toapapper 8-p", "34:90"), "hushallspapper": ("Hushållspapper", "27:90"), "blojor": ("Blöjor", "59:-"), "tval": ("Tvål", "9:90"),
        "artsoppa": ("Ärtsoppa", "12:90"), "tomater": ("Krossad tomat", "6:90"), "majs": ("Majs 340 g", "7:90"), "bonor": ("Vita bönor", "8:50"), "ravioli": ("Ravioli", "15:90"), "ananas": ("Ananas", "11:90"),
        "kattmat": ("Kattmat", "9:90"), "fiskbullar": ("Fiskbullar", "16:90"), "cola": ("Cola 1,5 l", "15:90"), "sockerdricka": ("Sockerdricka", "13:90"), "paronsoda": ("Päronsoda", "13:90"),
        "apelsin": ("Apelsin 1,5 l", "13:90"), "vatten": ("Kolsyrat vatten", "9:90"), "saft": ("Hallonsaft", "19:90"), "folkol": ("Folköl 33 cl", "9:90"), "lattol": ("Lättöl 33 cl", "5:90"),
        "rostbrod": ("Rostbröd", "14:90"), "graham": ("Grahamslimpa", "17:90"), "kavring": ("Kavring", "16:90"), "tunnbrod": ("Tunnbröd", "15:90"), "kanelbullar": ("Kanelbullar", "22:90"),
        "hamburger": ("Hamburgerbröd", "12:90"), "sockerkaka": ("Sockerkaka", "19:90"), "frallor": ("Frallor 6-p", "18:90"), "smor": ("Smör 500 g", "21:90"), "ost": ("Hushållsost", "44:90"),
        "skinka": ("Kokt skinka", "16:90"), "bacon": ("Bacon", "12:90"), "falukorv": ("Falukorv", "19:90"), "leverpastej": ("Leverpastej", "11:90"), "agg": ("Ägg 12-p", "22:90"), "kottbullar": ("Köttbullar", "24:90"),
        "mjolk": ("Mjölk 1 l", "7:50"), "mellan": ("Mellanmjölk", "6:90"), "latt": ("Lättmjölk", "6:50"), "fil": ("Filmjölk 1 l", "9:90"), "yog1": ("Yoghurt 1 l", "15:90"), "yog2": ("Yoghurt 1 l", "15:90"),
        "gradde": ("Vispgrädde", "13:90"), "juice": ("Juice 1 l", "12:90"),
        "fiskpinnar": ("Fiskpinnar", "19:90"), "artor": ("Gröna ärtor", "11:90"), "pytt": ("Pytt i panna", "21:90"), "pizza": ("Pizza 2-p", "29:90"), "glass": ("Vaniljglass 2 l", "24:90"),
        "pommes": ("Pommes frites", "14:90"), "blabar": ("Blåbär 500 g", "27:90"), "kottbullar_f": ("Köttbullar 1 kg", "39:90"), "cigg1": ("Cigaretter", "42:-"), "cigg2": ("Cigaretter", "42:-"),
        "cigg3": ("Cigaretter", "40:-"), "cigg4": ("Cigaretter", "39:-"), "snus1": ("Snus", "34:-"), "snus2": ("Snus", "34:-"), "chokladkaka": ("Chokladkaka", "8:-"), "tuggummi": ("Tuggummi", "7:-")}
GULA, RODA = {"cornflakes", "brygg", "majs", "cola", "tvatt", "kanelbullar", "falukorv", "yog1", "chips1"}, {"makaroner", "vetemjol", "ravioli", "toapapper", "rostbrod", "ost"}
KO = list(LAPP)
for k in ("kons", "torr", "hush", "kyl", "bröd", "dryck", "frys"):
    W, H, LB = 2040, 66, 114
    im = Image.new("RGB", (W, H), (214, 214, 208)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 5), fill=(240, 240, 236)); d.rectangle((0, H - 6, W, H), fill=(150, 150, 146))
    har, x = [], 40                                                       # de första 40 px är tom list
    while KO and x + LB <= W:
        n, w = KO.pop(0), 106
        bg, fg = ((252, 214, 40), (20, 20, 20)) if n in GULA else ((200, 26, 32), (250, 250, 246)) if n in RODA else ((250, 250, 246), (22, 22, 22))
        X = x + 4
        d.rectangle((X + 1, 9, X + w + 1, H - 8), fill=(120, 120, 116)); d.rectangle((X, 7, X + w, H - 10), fill=bg)
        d.text((X + 5, 8), LAPP[n][0], font=font(13, "arial.ttf"), fill=fg)
        d.text((X + w - 5, 22), LAPP[n][1], font=font(26), fill=fg, anchor="ra")
        bx = X + 4
        while bx < X + 25:
            s = R.choice((1, 1, 2)); d.rectangle((bx, 34, bx + s - 1, 48), fill=fg); bx += s + R.choice((1, 2))
        har.append((n, x)); x += LB
    lagg("lapp:" + k, im, 85)
    u0, v0, u1, v1 = REG["lapp:" + k]
    REG.setdefault("list:", [u0 + 6 / S, v0, u0 + 26 / S, v1])
    for n, x in har:
        REG["list:" + n] = [u0 + (x - 1.5) / S, v0, u0 + (x + LB - 1.5) / S, v1]
assert not KO, KO
FARG = {"vit": (214, 209, 195), "gra": (168, 164, 154), "tenn": (186, 188, 190), "svart": (26, 26, 28), "rod": (178, 28, 32), "bla": (28, 70, 140), "gron": (34, 104, 58),
        "gul": (238, 196, 50), "vatska_cola": (46, 20, 12), "vatska_klar": (196, 212, 214), "vatska_gron": (168, 190, 104), "vatska_orange": (214, 118, 30), "vatska_bla": (150, 182, 196),
        "vatska_ol": (96, 52, 18), "vatska_rod": (150, 22, 34), "vatska_disk": (226, 214, 70), "vatska_sapa": (150, 104, 40), "vatska_schampo": (160, 204, 150), "kartong": (168, 130, 88),
        "agg": (150, 152, 146), "lime": (60, 74, 30), "skaft": (92, 78, 44)}
for n, c in FARG.items():
    im = Image.new("RGB", (72, 72), c)
    lagg("f:" + n, im, 70 if "vatska" in n else 60 if n == "tenn" else 110, 8)
im = Image.new("RGB", (256, 128), (54, 55, 57)); d = ImageDraw.Draw(im)          # luftgaller
for i in range(16):
    d.rectangle((0, i * 8, 256, i * 8 + 3), fill=(18, 18, 19)); d.line((0, i * 8 + 4, 256, i * 8 + 4), fill=(104, 106, 108))
lagg("galler", im, 90, 2)
for n, t in (("apple", "ÄPPLEN"), ("banana", "BANANER"), ("orange", "APELSINER"), ("tomato", "TOMATER"), ("cucumber", "GURKA"), ("potato", "POTATIS"), ("lettuce", "SALLAD"), ("carrot", "MORÖTTER")):
    im = Image.new("RGB", (172, 88), (24, 92, 54)); d = ImageDraw.Draw(im); d.rectangle((3, 3, 168, 84), outline=(240, 240, 232), width=2)
    d.text((86, 9), t, font=font(23), fill=(250, 250, 244), anchor="ma"); st = n in ("cucumber", "lettuce")
    d.text((86, 34), {"apple": "14:90", "banana": "16:90", "orange": "12:90", "tomato": "24:90", "cucumber": "9:90", "potato": "6:90", "lettuce": "10:-", "carrot": "8:90"}[n], font=font(34), fill=(252, 214, 40), anchor="ma")
    d.text((160, 66), "/st" if st else "/kg", font=font(15), fill=(250, 250, 244), anchor="ra")
    lagg("pris:" + n, im, 100)
# strävhet: 2026-12-28 i Workbench speglade varorna himlen (bleka gurkor, lila ovansidor), så allt utom blank plåt och vätskor görs mattare
al = al.point(lambda v: v if v <= 72 else round(255 - (255 - v) * .42))
at.putalpha(al)
at.save(UT / "SO_Butik_Varor_BCR.tif", compression="tiff_lzw")
at.convert("RGB").save(UT / "SO_Butik_Varor.png")
json.dump(REG, open(HERE / "varor.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
at.convert("RGB").resize((1600, 1600)).save(UT.parent / "v3.png")
print("OK", len(REG), "rader till", cur[1] + cur[2])
