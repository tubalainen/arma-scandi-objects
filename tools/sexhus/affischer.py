r"""18 egna affischer (A1), tre per hus: bilder ur .tmp\sexhus\ai (Nano Banana 3), text och märken läggs på här.
    python tools\sexhus\affischer.py  -> .tmp\sexhus\in\Affisch\SO_Affisch_<namn>_BCR.tif"""
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
ROOT = Path(__file__).resolve().parents[2]; TMP = ROOT / ".tmp/sexhus"; UT = TMP / "in/Affisch"; UT.mkdir(parents=True, exist_ok=True); (TMP / "png").mkdir(exist_ok=True)
W, H = 1448, 2048
V, K, G = (248, 246, 238), (30, 32, 40), (0, 110, 54)
# namn: (hus, bild, rubrik, underrad, textfärg, titel i GM-fliken)
A = {"Vinprovning": ("systembolaget", "vin", "Lär känna\nvinerna", "Vinprovning varje torsdag. Fråga i kassan.", K, "Systembolaget, vinprovning (wine tasting)"),
     "Langning": ("systembolaget", "langning", "Köp inte ut\ntill unga", "Langning är ett brott. Säg nej.", (170, 24, 30), "Systembolaget, köp inte ut (no sale to minors)"),
     "Midsommarnubbe": ("systembolaget", "midsommar", "Glad\nmidsommar", "Handla i god tid. Stängt på midsommarafton.", (30, 70, 60), "Systembolaget, glad midsommar (midsummer)"),
     "Viinimessut": ("alko", "vin", "Tutustu\nviineihin", "Maistiaisilta joka torstai. Kysy meiltä.", K, "Alko, vinkväll (wine evening)"),
     "Ikaraja": ("alko", "langning", "Älä osta\nalaikäiselle", "Välittäminen on rikos.", (170, 24, 30), "Alko, köp inte ut (no sale to minors)"),
     "Juhannus": ("alko", "midsommar", "Hyvää\njuhannusta", "Suljettu juhannusaattona.", (30, 70, 60), "Alko, glad midsommar (midsummer)"),
     "Balte": ("polis_SE", "balte", "Bältet på,\näven där bak", "Varje resa. Varje plats.", V, "Polisen, bältet på (seat belt, Swedish)"),
     "Tips": ("polis_SE", None, "Har du\nsett något?", "Tipsa polisen: 114 14. Vid pågående brott: 112.", V, "Polisen, tipsa oss (tip line, Swedish)"),
     "Inbrott": ("polis_SE", "inbrott", "Lås om dig\noch grannen", "Grannsamverkan stoppar inbrott.", V, "Polisen, grannsamverkan (burglary, Swedish)"),
     "Belte": ("polis_NO", "balte", "Bruk belte,\nogså bak", "Hver tur. Hver plass.", V, "Politiet, bruk belte (seat belt, Norwegian)"),
     "TipsNO": ("polis_NO", None, "Har du\nsett noe?", "Tips politiet: 02800. Ved nød: 112.", V, "Politiet, tips oss (tip line, Norwegian)"),
     "Fjellvett": ("polis_NO", "fjell", "Vis fjellvett", "Meld fra hvor du går. Snu i tide.", V, "Politiet, fjellvett (mountain safety, Norwegian)"),
     "Sele": ("polis_DK", "balte", "Klik selen,\nogså bagi", "Hver tur. Hver plads.", V, "Politi, klik selen (seat belt, Danish)"),
     "Tip": ("polis_DK", None, "Har du\nset noget?", "Ring til politiet: 114. Ved akut fare: 112.", V, "Politi, tip os (tip line, Danish)"),
     "Cykellygte": ("polis_DK", "cykel", "Tænd\nlygten", "Lys på cyklen redder liv.", V, "Politi, tænd lygten (bicycle lights, Danish)"),
     "Turvavyo": ("polis_FI", "balte", "Turvavyö\nkiinni", "Joka matkalla. Joka paikalla.", V, "Poliisi, turvavyö kiinni (seat belt, Finnish)"),
     "Vihje": ("polis_FI", None, "Näitkö\njotain?", "Kerro poliisille. Hätätilanteessa 112.", V, "Poliisi, vihje (tip line, Finnish)"),
     "Hirvivaara": ("polis_FI", "alg", "Varo hirviä", "Hiljennä hämärässä.", V, "Poliisi, hirvivaara (moose warning, Finnish)")}
A = {k: v for k, v in A.items() if v[0] in ("systembolaget", "polis_SE")}      # Alko, Norge, Danmark och Finland borttagna 2026-12-27


def f(z, n):
    return ImageFont.truetype("C:/Windows/Fonts/" + n, int(z))


def ruta(d, box, t, col, z, n):
    while True:
        b = d.multiline_textbbox((0, 0), t, font=f(z, n), align="center", spacing=z * .12)
        if (b[2] - b[0] <= box[2] - box[0] and b[3] - b[1] <= box[3] - box[1]) or z < 20:
            break
        z -= 4
    d.multiline_text(((box[0] + box[2] - b[0] - b[2]) / 2, (box[1] + box[3] - b[1] - b[3]) / 2), t, font=f(z, n), fill=col, align="center", spacing=z * .12)


def main():
    at = Image.open(ROOT / ".tmp/tavlor/van2/Poster_motoservisnehoda02_BCR.png").convert("RGBA"); at = at.resize((at.width * 2, at.height * 2), Image.LANCZOS)
    ark = Image.new("RGB", (6 * 330, 3 * 470))
    for i, (n, (m, bild, rub, und, col, _)) in enumerate(A.items()):
        polis = m.startswith("polis"); bas = {"polis_SE": (12, 48, 120), "polis_NO": (24, 28, 38), "polis_DK": (16, 30, 66), "polis_FI": (0, 62, 140), "systembolaget": G, "alko": (196, 22, 38)}[m]
        if bild:
            a = Image.open(TMP / f"ai/{bild}.png").convert("RGB"); k = 70 if bild in ("balte", "inbrott", "fjell", "cykel", "alg") else 0
            p = ImageOps.fit(a.crop((k, k, a.width - k, a.height - k)), (W, H - 238), Image.LANCZOS, centering=(.5, .9)); im = Image.new("RGB", (W, H), p.getpixel((W // 3, 12)) if bild == "balte" else V); im.paste(p, (0, 190 if bild == "balte" else 0))      # handen får inte ligga bakom rubriken
        else:                                                   # tipsaffischen: förstoringsglas över en karta i husets färg
            im = Image.new("RGB", (W, H), bas); d = ImageDraw.Draw(im); R = random.Random(n); lj = tuple(min(255, c + 26) for c in bas)
            for _ in range(26):
                x, y = R.randint(-200, W), R.randint(600, H); d.line((x, y, x + R.randint(300, 900), y + R.randint(-300, 300)), fill=lj, width=R.choice((8, 14, 26)))
            d.line((900, 1300, 1190, 1590), fill=(20, 20, 26), width=110); d.ellipse((330, 700, 1010, 1380), fill=(214, 226, 232), outline=(30, 32, 40), width=56)
            for k in range(3):
                d.arc((470 + k * 62, 860 + k * 62, 870 - k * 62, 1260 - k * 62 + 40), 190, 530, fill=bas, width=26)
        d = ImageDraw.Draw(im)
        ruta(d, (90, 70, W - 90, 480 if bild else 560), rub, col, 250, "ROCKB.TTF" if m == "systembolaget" else "bahnschrift.ttf" if polis else "arialbd.ttf")
        d.rectangle((0, H - 250, W, H), fill=V); d.rectangle((0, H - 250, W, H - 238), fill=bas)
        mk = Image.open(TMP / f"marken/{m}.png").convert("RGBA"); k = min(330 / mk.width, 200 / mk.height); mk = mk.resize((int(mk.width * k), int(mk.height * k)), Image.LANCZOS)
        im.paste(mk, (50, H - 125 + 6 - mk.height // 2), mk); ruta(d, (90 + mk.width, H - 215, W - 50, H - 25), und.replace(". ", ".\n"), K, 74, "arialbd.ttf")
        im = im.point(lambda v: int(14 + v * .92))                # tryckt papper, inte kritvitt
        out = at.copy(); r, g, b, al = out.split(); rgb = Image.merge("RGB", (r, g, b)); rgb.paste(im.resize((1368, 2048), Image.LANCZOS), (0, 0)); Image.merge("RGBA", (*rgb.split(), al)).save(UT / f"SO_Affisch_{n}_BCR.tif", compression="tiff_lzw")
        ark.paste(im.resize((324, 458)), ((i % 6) * 330, (i // 6) * 470))
    ark.save(TMP / "png/_affischer.png"); print(len(A), "affischer")


if __name__ == "__main__":
    main()
