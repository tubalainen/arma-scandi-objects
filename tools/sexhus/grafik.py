r"""Grafikatlaser för de sex husen: Systembolaget, Alko, polisen i fyra länder och flaskor/burkar. Påhittade varumärken på varorna.
    python tools\sexhus\grafik.py      -> .tmp\sexhus\in\Data\SO_Skylt_*_BCR.tif + tools\sexhus\grafik.json
Märken läses ur .tmp\sexhus\marken\<namn>.png om de finns; annars ritas en enkel ersättning med vanligt typsnitt."""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent
TMP = ROOT / ".tmp/sexhus"; UT = TMP / "in/Data"; MARK = TMP / "marken"
UT.mkdir(parents=True, exist_ok=True); (TMP / "png").mkdir(exist_ok=True)
S = 2048
VIT, SVART, GRA = (246, 246, 242), (28, 30, 32), (120, 122, 124)
GRON, GUL = (0, 128, 60), (255, 212, 0)
ROD = (196, 22, 38)
LAND = {"SE": dict(bas=(12, 48, 120), acc=(250, 204, 20), namn="POLIS"), "NO": dict(bas=(24, 28, 38), acc=(206, 32, 44), namn="POLITI"),
        "DK": dict(bas=(16, 30, 66), acc=(200, 20, 40), namn="POLITI"), "FI": dict(bas=(0, 62, 140), acc=(240, 240, 240), namn="POLIISI")}
REG = {}


def font(z, n="arialbd.ttf"):
    return ImageFont.truetype("C:/Windows/Fonts/" + n, int(z))


class Atlas:
    def __init__(s, key, fil, bg=(200, 200, 196)):
        s.key, s.fil = key, fil; s.im = Image.new("RGB", (S, S), bg); s.d = ImageDraw.Draw(s.im); REG[key] = {}

    def reg(s, n, x, y, w, h, bg):
        assert x >= 0 and y >= 0 and x + w <= S and y + h <= S, (s.key, n)
        REG[s.key][n] = [x / S, 1 - (y + h) / S, (x + w) / S, 1 - y / S, w, h]
        s.d.rectangle((x, y, x + w - 1, y + h - 1), fill=bg)
        return x, y, w, h

    def t(s, box, text, col, mx=400, n="arialbd.ttf", an="m"):
        x0, y0, x1, y1 = box; z = mx
        while z > 8:
            f = font(z, n); b = s.d.multiline_textbbox((0, 0), text, font=f, align="center", spacing=z * .18)
            if b[2] - b[0] <= x1 - x0 and b[3] - b[1] <= y1 - y0:
                break
            z -= 2
        x = (x0 + x1 - b[2] - b[0]) / 2 if an == "m" else x0 - b[0]
        s.d.multiline_text((x, (y0 + y1 - b[3] - b[1]) / 2), text, font=f, fill=col, align="center" if an == "m" else "left", spacing=z * .18)

    def marke(s, namn, box, ers):
        """Klistrar in märket centrerat i rutan med bibehållna proportioner, annars ritas ersättningen."""
        f = MARK / f"{namn}.png"; x0, y0, x1, y1 = map(int, box)
        if not f.exists():
            print("ersättning ritas för märket", namn); ers(box); return
        m = Image.open(f).convert("RGBA"); k = min((x1 - x0) / m.width, (y1 - y0) / m.height)
        m = m.resize((max(1, int(m.width * k)), max(1, int(m.height * k))), Image.LANCZOS)
        s.im.paste(m, (x0 + (x1 - x0 - m.width) // 2, y0 + (y1 - y0 - m.height) // 2), m)

    def spara(s, rough=140):
        s.im.save(TMP / f"png/SO_Skylt_{s.fil}.png")
        a = s.im.copy(); a.putalpha(Image.new("L", a.size, rough)); a.save(UT / f"SO_Skylt_{s.fil}_BCR.tif", compression="tiff_lzw")


# =================================================================== butikerna
def butik(key):
    B = key == "Bolag"; bas, acc = (GRON, GUL) if B else (ROD, VIT)
    A = Atlas(key, key)

    def bolagmark(box):
        x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0; hh = min(h, w * .62); y0 = (y0 + y1 - hh) / 2; y1 = y0 + hh; c = hh * .24
        P = lambda q: [(x0 + c, y0 + q), (x1 - c, y0 + q), (x1 - q, y0 + c), (x1 - q, y1 - c), (x1 - c, y1 - q), (x0 + c, y1 - q), (x0 + q, y1 - c), (x0 + q, y0 + c)]
        A.d.polygon(P(0), fill=GRON); q = P(hh * .06); A.d.line(q + q[:2], fill=GUL, width=max(2, int(hh * .025)))
        A.t((x0 + w * .15, y0 + hh * .18, x1 - w * .15, y1 - hh * .18), "SYSTEM\nBOLAGET", GUL, n="ROCKB.TTF")

    def alkomark(box):
        x0, y0, x1, y1 = box; r = min(x1 - x0, y1 - y0) / 2; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        A.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ROD); A.d.ellipse((cx - r * .84, cy - r * .84, cx + r * .84, cy + r * .84), fill=VIT)
        A.t((cx - r * .68, cy - r * .4, cx + r * .68, cy + r * .4), "Alko", ROD, n="BRUSHSCI.TTF")
    ers = bolagmark if B else alkomark; mk = "systembolaget" if B else "alko"
    x, y, w, h = A.reg("huvud", 0, 0, 2048, 340, (198, 200, 200) if B else (240, 238, 232))
    if B:
        A.marke(mk, (50, 40, 480, 300), ers); A.t((530, 40, 1990, 300), "Systembolaget", (44, 46, 48), 260, "ROCKB.TTF")
    else:
        A.marke(mk, (60, 20, 380, 320), ers); A.t((440, 50, 1980, 290), "ALKO", ROD, 260)
    x, y, w, h = A.reg("logo", 0, 350, 512, 512 if not B else 400, (240, 240, 236) if not B else (225, 226, 222)); A.marke(mk, (x + 16, y + 16, x + w - 16, y + h - 16), ers)
    x, y, w, h = A.reg("oppet", 520, 350, 380, 540, VIT); A.d.rectangle((x, y, x + w - 1, y + 105), fill=bas)
    A.t((x + 20, y + 14, x + w - 20, y + 92), "ÖPPETTIDER" if B else "AUKIOLOAJAT", VIT, 60)
    for i, (a, b) in enumerate((("Mån–ons", "10–18"), ("Torsdag", "10–19"), ("Fredag", "10–19"), ("Lördag", "10–14"), ("Söndag", "stängt")) if B else (("ma–to", "9–18"), ("pe", "9–20"), ("la", "9–18"), ("su", "suljettu"))):
        A.d.text((x + 26, y + 135 + i * 64), a, font=font(38), fill=SVART); A.d.text((x + w - 26, y + 135 + i * 64), b, font=font(38), fill=SVART, anchor="ra")
    A.t((x + 20, y + 465, x + w - 20, y + 525), "Välkommen!" if B else "Tervetuloa!", bas, 46)
    x, y, w, h = A.reg("legitim", 910, 350, 380, 540, VIT); A.d.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=bas, width=10)
    A.t((x + 30, y + 30, x + w - 30, y + 170), "Under 25?" if B else "Alle 30?", SVART, 80); A.t((x + 30, y + 180, x + w - 30, y + 330), "Visa\nlegitimation" if B else "Näytä\npaperit", bas, 90)
    A.d.rounded_rectangle((x + 85, y + 350, x + w - 85, y + 480), 12, fill=(214, 226, 234), outline=SVART, width=4); A.d.rectangle((x + 100, y + 368, x + 160, y + 450), fill=GRA)
    for k in range(4):
        A.d.line((x + 178, y + 378 + k * 24, x + 280, y + 378 + k * 24), fill=GRA, width=6)
    TXT = {"VIN": "VIN", "OL": "ÖL & CIDER", "SPRIT": "SPRIT", "ALKOHOLFRITT": "ALKOHOLFRITT", "KASSA1": "KASSA 1", "KASSA2": "KASSA 2", "PERSONAL": "PERSONAL"} if B else \
          {"VIN": "VIINIT", "OL": "OLUET JA SIIDERIT", "SPRIT": "VÄKEVÄT", "ALKOHOLFRITT": "ALKOHOLITTOMAT", "KASSA1": "KASSA 1", "KASSA2": "KASSA 2", "PERSONAL": "HENKILÖKUNTA"}
    for i, (k, t) in enumerate(TXT.items()):
        x, y, w, h = A.reg("h:" + k, 1300 + (i % 2) * 374, 350 + (i // 2) * 128, 370, 120, bas); A.d.rectangle((x + 5, y + 5, x + w - 6, y + h - 6), outline=acc, width=4); A.t((x + 20, y + 20, x + w - 20, y + h - 20), t, acc if B else VIT, 70, "ROCKB.TTF" if B else "arialbd.ttf")
    R = random.Random(5)
    x, y, w, h = A.reg("etikett", 0, 900, 2048, 64, (226, 226, 220))
    for i in range(16):
        q = i * 128 + 14; A.d.rectangle((q, y + 6, q + 100, y + 57), fill=VIT, outline=GRA); A.d.text((q + 50, y + 32), (f"{R.randint(49, 289)}:-" if B else f"{R.randint(5, 29)},{R.choice(('90', '50', '29'))}"), font=font(30), fill=SVART, anchor="mm")
    x, y, w, h = A.reg("skarm", 0, 980, 260, 200, (18, 40, 36)); A.t((x + 20, y + 20, x + w - 20, y + h - 20), "SUMMA\n158:00" if B else "YHTEENSÄ\n17,49", (120, 240, 150), 60)
    x, y, w, h = A.reg("tangent", 0, 1190, 260, 344, (58, 58, 60))
    for i in range(24):
        a, b = x + 16 + (i % 4) * 58, y + 16 + (i // 4) * 54; A.d.rectangle((a, b, a + 46, b + 40), fill=ROD if i == 23 else (215, 215, 205))
    x, y, w, h = A.reg("broschyr", 270, 980, 500, 208, VIT)
    for i, (t, c) in enumerate(zip(("Vin till\nfisk", "Lär känna\nrött", "Öl från\nNorden", "Festens\ndryck") if B else ("Viini ja\nkala", "Punaviinit", "Pohjolan\noluet", "Juhlan\njuomat"), ((40, 90, 130), (120, 24, 40), (190, 130, 30), (60, 110, 70)))):
        a = x + i * 125; A.d.rectangle((a, y, a + 124, y + h - 1), fill=c); A.d.ellipse((a + 25, y + 95, a + 100, y + 170), fill=tuple(min(255, v + 70) for v in c)); A.t((a + 8, y + 14, a + 117, y + 84), t, VIT, 34)
    for n, yy, t, u, c in (("banderoll", 980, "Vad passar till maten?" if B else "Mitä ruoan kanssa?", "Fråga oss i butiken" if B else "Kysy meiltä", (36, 62, 110) if B else ROD),
                           ("banderoll2", 1290, "Tack för att du\nvisar legitimation" if B else "Kiitos, että näytät\npaperit", "", bas if B else (90, 60, 40))):
        x, y, w, h = A.reg(n, 780, yy, 1200, 300, c); A.t((x + 40, y + 30, x + w - 40, y + (200 if u else 270)), t, VIT, 130, "ROCK.TTF" if B else "arialbd.ttf")
        if u:
            A.t((x + 40, y + 215, x + w - 40, y + 275), u, acc if B else VIT, 56, "ROCK.TTF" if B else "arial.ttf")
    x, y, w, h = A.reg("lada", 780, 1600, 400, 270, (170, 30, 34) if not B else (24, 84, 60)); A.d.rounded_rectangle((x + 130, y + 24, x + 270, y + 64), 18, fill=(12, 14, 14)); A.t((x + 40, y + 90, x + w - 40, y + 200), "NORDBRYGG", VIT, 80); A.t((x + 40, y + 205, x + w - 40, y + 250), "24 x 33 cl", VIT, 36)
    x, y, w, h = A.reg("pris", 270, 1200, 400, 560, GUL if B else VIT); A.d.rectangle((x, y, x + w - 1, y + 130), fill=bas); A.t((x + 20, y + 20, x + w - 20, y + 112), "NYHET" if B else "UUTUUS", VIT, 90)
    A.t((x + 20, y + 150, x + w - 20, y + 290), "Nordbrygg\nLjus lager" if B else "Nordbrygg\nvaalea lager", SVART, 60); A.t((x + 20, y + 300, x + w - 20, y + 460), "11:90" if B else "1,89", bas, 150); A.t((x + 20, y + 475, x + w - 20, y + 540), "33 cl burk" if B else "0,33 l tölkki", SVART, 40)
    A.spara()


# =================================================================== polisen
DORR = {"SE": dict(KONTOR="Kontor", RECEPTION="Reception", FORHOR="Förhör", UTRUSTNING="Utrustning", ARKIV="Omklädning", PERSONAL="Personalrum", WC="WC", ARREST1="Arrest 1", ARREST2="Arrest 2"),
        "NO": dict(KONTOR="Kontor", RECEPTION="Resepsjon", FORHOR="Avhør", UTRUSTNING="Utstyr", ARKIV="Garderobe", PERSONAL="Pauserom", WC="WC", ARREST1="Arrest 1", ARREST2="Arrest 2"),
        "DK": dict(KONTOR="Kontor", RECEPTION="Reception", FORHOR="Afhøring", UTRUSTNING="Udstyr", ARKIV="Omklædning", PERSONAL="Personalestue", WC="WC", ARREST1="Detention 1", ARREST2="Detention 2"),
        "FI": dict(KONTOR="Toimisto", RECEPTION="Neuvonta", FORHOR="Kuulustelu", UTRUSTNING="Varusteet", ARKIV="Pukuhuone", PERSONAL="Taukotila", WC="WC", ARREST1="Selli 1", ARREST2="Selli 2")}
TX = {"SE": dict(op="ÖPPETTIDER", d=("Mån–fre", "Lör–sön"), st="stängt", vid="Vid akuta lägen", nr="Annars 114 14", an="INFORMATION", lap=("BÄLTET\nPÅ!", "PASS OCH\nID-KORT", "HITTEGODS", "MÄRK DINA\nÄGODELAR", "CYKEL\nSTULEN?", "VAPEN\nLICENS", "GRANN\nSAMVERKAN", "VILT\nOLYCKA?"), sp="POLIS  AVSPÄRRAT", wb="VECKAN"),
      "NO": dict(op="ÅPNINGSTIDER", d=("Man–fre", "Lør–søn"), st="stengt", vid="Ved nødstilfelle", nr="Ellers 02800", an="INFORMASJON", lap=("BRUK\nBELTE!", "PASS OG\nID-KORT", "HITTEGODS", "MERK DINE\nEIENDELER", "STJÅLET\nSYKKEL?", "VÅPEN\nTILLATELSE", "NABO\nHJELP", "PÅKJØRT\nVILT?"), sp="POLITI  SPERRET", wb="UKEN"),
      "DK": dict(op="ÅBNINGSTIDER", d=("Man–fre", "Lør–søn"), st="lukket", vid="Ved akut fare", nr="Ellers 114", an="INFORMATION", lap=("BRUG\nSELEN!", "PAS OG\nKØREKORT", "HITTEGODS", "MÆRK DINE\nEJENDELE", "STJÅLET\nCYKEL?", "VÅBEN\nTILLADELSE", "NABO\nHJÆLP", "PÅKØRT\nVILDT?"), sp="POLITI  AFSPÆRRET", wb="UGEN"),
      "FI": dict(op="AUKIOLOAJAT", d=("ma–pe", "la–su"), st="suljettu", vid="Hätätilanteessa", nr="Lupapalvelut 9–16", an="TIEDOTTEET", lap=("KÄYTÄ\nTURVAVYÖTÄ", "PASSIT", "LÖYTÖ\nTAVARAT", "MERKITSE\nOMAISUUTESI", "PYÖRÄ\nVARASTETTU?", "ASELUVAT", "NAAPURI\nAPU", "HIRVI\nKOLARI?"), sp="POLIISI  SULJETTU", wb="VIIKKO")}


LEDIG = {"SE": ("KLAR", "PÅ VÄG"), "NO": ("LEDIG", "PÅ VEI"), "DK": ("LEDIG", "PÅ VEJ"), "FI": ("VAPAA", "MATKALLA")}


def polis(l):
    A = Atlas(l, "Polis" + l); q, x_ = LAND[l], TX[l]; bas, acc = q["bas"], q["acc"]; R = random.Random(l)

    def skold(box):
        x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0; m = (x0 + x1) / 2
        A.d.polygon([(x0 + w * .12, y0 + h * .1), (x1 - w * .12, y0 + h * .1), (x1 - w * .12, y0 + h * .58), (m, y1 - h * .04), (x0 + w * .12, y0 + h * .58)], fill=bas, outline=acc, width=int(w * .03))
        A.t((x0 + w * .22, y0 + h * .25, x1 - w * .22, y0 + h * .55), q["namn"], VIT)
    mk = "polis_" + l; MB = (232, 232, 226)
    x, y, w, h = A.reg("huvud", 0, 0, 1536, 300, bas); A.d.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=acc if l != "FI" else VIT, width=6)
    if l == "FI":
        A.t((60, 40, 800, 260), "POLIISI", VIT, 220); A.t((860, 40, 1476, 260), "POLIS", VIT, 220); A.d.rectangle((826, 60, 832, 240), fill=VIT)
    elif l == "DK" and (MARK / "polis_DK.png").exists():
        m = Image.open(MARK / "polis_DK.png").getchannel("A").resize((1040, 236), Image.LANCZOS); A.im.paste(Image.new("RGB", m.size, VIT), (248, 32), m)
    else:
        A.t((90, 36, 1446, 264), q["namn"], VIT, 260)
    x, y, w, h = A.reg("vapen", 1536, 0, 512, 512, (232, 232, 226)); A.marke(mk, (x + 24, y + 24, x + w - 24, y + h - 24), skold)
    for i, (k, t) in enumerate(DORR[l].items()):
        x, y, w, h = A.reg("d:" + k, (i % 5) * 305, 310 + (i // 5) * 106, 300, 100, VIT); A.d.rectangle((x, y, x + 16, y + h - 1), fill=bas); A.t((x + 34, y + 16, x + w - 14, y + h - 16), t, SVART, 58)
    x, y, w, h = A.reg("anslag", 0, 540, 900, 600, (122, 88, 54)); A.d.rectangle((x + 14, y + 14, x + w - 15, y + h - 15), fill=(184, 146, 98)); A.d.rectangle((x + 14, y + 14, x + w - 15, y + 82), fill=bas); A.t((x + 30, y + 22, x + w - 30, y + 76), x_["an"], VIT, 50)
    for i, t in enumerate(x_["lap"]):
        a, b = x + 32 + (i % 4) * 212 + R.randint(-5, 5), y + 100 + (i // 4) * 244 + R.randint(-4, 4); c = R.choice([(250, 250, 242), (250, 240, 180), (212, 230, 248), (250, 222, 216)])
        A.d.rectangle((a, b, a + 190, b + 224), fill=c); A.d.rectangle((a, b, a + 190, b + 26), fill=bas); A.t((a + 10, b + 36, a + 180, b + 116), t, (30, 34, 48), 40)
        for k in range(5):
            A.d.line((a + 16, b + 134 + k * 17, a + R.randint(110, 174), b + 134 + k * 17), fill=GRA, width=3)
        A.d.ellipse((a + 89, b + 6, a + 101, b + 18), fill=(200, 30, 36))
    x, y, w, h = A.reg("matt", 910, 540, 360, 1060, (236, 236, 230))              # längdmått 0-210 cm, 5 px per cm
    for cm in range(0, 211, 5):
        yy = y + h - 1 - cm * 5; g = 170 if cm % 10 == 0 else 80; A.d.line((x, yy, x + g, yy), fill=SVART, width=4 if cm % 10 == 0 else 2); A.d.line((x + w - g, yy, x + w - 1, yy), fill=SVART, width=4 if cm % 10 == 0 else 2)
        if cm % 10 == 0 and cm:
            A.d.text((x + w / 2, yy), str(cm), font=font(34), fill=SVART, anchor="mm", stroke_width=6, stroke_fill=(236, 236, 230))
    x, y, w, h = A.reg("disk", 1280, 540, 760, 260, bas); A.d.rectangle((x, y + h - 26, x + w - 1, y + h - 14), fill=acc); A.t((x + 40, y + 30, x + w - 40, y + h - 50), q["namn"] if l != "FI" else "POLIISI  POLIS", VIT, 150)
    x, y, w, h = A.reg("sparr", 1280, 810, 760, 150, VIT)
    for i in range(-2, 12):
        a = x + i * 76; A.d.polygon([(max(x, a), y + (0 if a >= x else 0)), (min(x + w - 1, max(x, a + 38)), y), (min(x + w - 1, max(x, a + 88)), y + h - 1), (min(x + w - 1, max(x, a + 50)), y + h - 1)], fill=(206, 26, 34))
    A.d.rectangle((x + 90, y + 28, x + w - 90, y + h - 29), fill=bas); A.t((x + 110, y + 40, x + w - 110, y + h - 40), x_["sp"], VIT, 60)
    x, y, w, h = A.reg("stolpe", 1280, 970, 420, 1000, bas); A.d.rounded_rectangle((x + 60, y + 30, x + w - 61, y + 410), 20, fill=MB); A.marke(mk, (x + 84, y + 46, x + w - 84, y + 394), skold); A.t((x + 30, y + 430, x + w - 30, y + 560), q["namn"], VIT, 130)
    if l == "FI":
        A.t((x + 30, y + 570, x + w - 30, y + 680), "POLIS", VIT, 110)
    A.d.rectangle((x + 40, y + 720, x + w - 41, y + 728), fill=acc); A.t((x + 40, y + 750, x + w - 40, y + 830), x_["vid"], VIT, 60); A.t((x + 40, y + 840, x + w - 40, y + 960), "112", VIT, 130)
    x, y, w, h = A.reg("oppet", 1710, 970, 330, 460, VIT); A.d.rectangle((x, y, x + w - 1, y + 90), fill=bas); A.t((x + 16, y + 14, x + w - 16, y + 78), x_["op"], VIT, 50)
    for i, (a, b) in enumerate(zip(x_["d"], ("8–16", x_["st"]))):
        A.d.text((x + 20, y + 130 + i * 62), a, font=font(34), fill=SVART); A.d.text((x + w - 20, y + 130 + i * 62), b, font=font(34), fill=SVART, anchor="ra")
    A.t((x + 20, y + 270, x + w - 20, y + 320), x_["vid"] + " 112", (190, 24, 34), 34); A.t((x + 20, y + 340, x + w - 20, y + 420), x_["nr"], SVART, 34)
    x, y, w, h = A.reg("flagga", 0, 1640, 640, 400, VIT)
    F = {"SE": ((0, 82, 147), None, (254, 204, 0)), "NO": ((186, 12, 47), VIT, (0, 32, 91)), "DK": ((200, 16, 46), None, VIT), "FI": (VIT, None, (0, 47, 108))}[l]
    A.d.rectangle((x, y, x + w - 1, y + h - 1), fill=F[0]); cx = x + 230
    for c, b in ((F[1], 40), (F[2], 20 if l == "NO" else 32)):
        if c:
            A.d.rectangle((cx - b, y, cx + b, y + h - 1), fill=c); A.d.rectangle((x, y + h // 2 - b, x + w - 1, y + h // 2 + b), fill=c)
    x, y, w, h = A.reg("skarm", 650, 1640, 340, 260, (10, 26, 40))
    for i in range(8):
        A.d.text((x + 16, y + 14 + i * 30), f"{8 + i:02d}:{R.randint(10, 59)}  {R.randint(10, 99)}-{R.randint(1000, 9999)}  {LEDIG[l][0 if i % 3 else 1]}", font=font(20, "consola.ttf"), fill=(120, 230, 160) if i % 3 else (250, 200, 90))
    x, y, w, h = A.reg("whiteboard", 0, 1150, 900, 480, (244, 246, 246)); A.t((x + 30, y + 14, x + 330, y + 70), x_["wb"], (30, 60, 140), 48, "segoeuib.ttf")
    for i in range(6):
        A.d.line((x + 30, y + 90 + i * 66, x + w - 30, y + 90 + i * 66), fill=(60, 80, 130), width=3)
    for i in range(6):
        a = x + 30 + i * 168; A.d.line((a, y + 90, a, y + 420), fill=(60, 80, 130), width=3)
    for i in range(15):
        a, b = x + 44 + (i % 5) * 168, y + 104 + (i // 5) * 66; A.d.text((a, b), R.choice(("7–15", "15–23", "23–7", "–", "Kurssi" if l == "FI" else "Kurs")), font=font(28, "segoeui.ttf"), fill=R.choice(((180, 30, 40), (30, 60, 140), (30, 110, 60))))
    A.spara()


# =================================================================== flaskor
def flaskor():
    A = Atlas("Flaskor", "Flaskor", (40, 40, 40)); d, C = A.d, 256; R = random.Random(8)
    N = [["Casa Rubra", "Viña Norte", "Monte Alto", "Château Lind", "Rocca", "Terra Nera", "Dos Rios", "Bodega 7"], ["Weisshof", "Sol Blanco", "Kap Vit", "Riva", "Lys", "Bel Air", "Alba", "Nordan"],
         ["Perla", "Étoile", "Rosée", "Fête", "Cava Mar", "Brut 21", "Bolle", "Sirén"], ["NORDBRYGG", "ÄLGÖL", "FJORD", "KARHUNEN", "HUMLE", "SUND", "LAGER 5", "CIDER"],
         ["Bryggar", "Porter", "Veteöl", "Mörk Bock", "Pilsner", "Kvarnöl", "Ale 9", "Julöl"], ["Skärgård", "Kyla", "Vinter", "Björk", "Is", "Klar", "Norr", "Frost"],
         ["Glen Torv", "Eken 12", "Kummin", "Malört", "Punsch", "Rom Sol", "Konjak V", "Likör"], ["Äppel 0,0", "Alkoholfri", "Must", "Fläder", "Lingon", "Tonic", "Druva 0,0", "Hallon"]]
    GLAS = [(22, 34, 22), (120, 130, 60), (44, 70, 44), None, (72, 38, 16), (196, 212, 220), (150, 84, 26), (170, 176, 110)]
    PAL = [(150, 24, 34), (28, 70, 124), (206, 160, 44), (34, 98, 62), (90, 40, 96), (210, 96, 34), (40, 44, 52), (60, 130, 140)]
    for r in range(8):
        for c in range(8):
            x, y = c * C, r * C; col = PAL[(c * 3 + r) % 8]; g = GLAS[r]
            if r == 3:                                      # burk: hela rutan är etikett
                d.rectangle((x, y, x + C - 1, y + C - 1), fill=col); d.rectangle((x, y, x + C - 1, y + 14), fill=(190, 192, 194)); d.rectangle((x, y + C - 14, x + C - 1, y + C - 1), fill=(180, 182, 184))
                d.ellipse((x + 58, y + 50, x + 198, y + 190), fill=VIT); A.t((x + 66, y + 88, x + 190, y + 152), N[r][c], col, 44); d.rectangle((x, y + 206, x + C - 1, y + 216), fill=PAL[(c + 2) % 8]); continue
            if r == 1 and c % 3 == 1:
                g = (188, 180, 110)
            if r == 2 and c in (2, 6):
                g = (214, 120, 110)
            if r == 0 and c % 4 == 3:
                g = (40, 24, 22)
            d.rectangle((x, y, x + C - 1, y + C - 1), fill=g)
            for k in (.12, .88):                            # ljusare stråk i glaset
                d.line((x + C * k, y, x + C * k, y + C), fill=tuple(min(255, v + 45) for v in g), width=8)
            d.rectangle((x, y, x + C - 1, y + 38), fill=col if r != 5 else (210, 212, 214))      # kapsyl
            lj = c % 3 != 2; bg, fg = (VIT, col) if lj else (col, VIT)
            d.rectangle((x + 40, y + 108, x + C - 40, y + 226), fill=bg); d.rectangle((x + 40, y + 108, x + C - 40, y + 118), fill=PAL[(c * 5 + r + 3) % 8])
            A.t((x + 48, y + 124, x + C - 48, y + 168), N[r][c], fg if lj else VIT, 40, "ROCKB.TTF" if r in (0, 1, 6) else "arialbd.ttf")
            m = (c + r) % 3; cx = x + C / 2
            if m == 0:
                d.polygon([(cx - 40, y + 216), (cx, y + 176), (cx + 40, y + 216)], fill=fg)
            elif m == 1:
                d.ellipse((cx - 20, y + 176, cx + 20, y + 216), fill=fg)
            else:
                [d.line((cx - 44, y + 182 + k * 10, cx + 44, y + 182 + k * 10), fill=fg, width=3) for k in range(4)]
    A.spara(110)


butik("Bolag"); butik("Alko")
for l_ in LAND:
    polis(l_)
flaskor(); REG.pop("Flaskor")
for k, v in REG.items():                                    # inga rutor får gå in i varandra
    q = [(n, r[0], 1 - r[3], r[2], 1 - r[1]) for n, r in v.items()]
    for i, a in enumerate(q):
        for b in q[i + 1:]:
            if min(a[3], b[3]) - max(a[1], b[1]) > 1e-6 and min(a[4], b[4]) - max(a[2], b[2]) > 1e-6:
                print("RUTOR KROCKAR", k, a[0], b[0])
(HERE / "grafik.json").write_text(json.dumps(REG, indent=1), encoding="utf-8")
print("OK", {k: len(v) for k, v in REG.items()})
