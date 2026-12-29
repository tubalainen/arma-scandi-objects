r"""Förskolans texturer. Källor: kalla\*.jpg (Nano Banana 3, 2026-12-28); texter, skyltar och färgkartor ritas här.

    python tools\forskola\tex.py [grafik tyg farg bjork malat matta slit rum]   -> .tmp\forskola\in\Data\SO_Fsk_*_{BCR,NMO}.tif och tools\forskola\rutor.json
BCR: alfa = strävhet. NMO: R/G = normal (OpenGL), B = metall, alfa = AO. Rutor: (u0, v0, u1, v1) med v uppåt."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from scipy.ndimage import gaussian_filter as G
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bruk import bruk  # noqa: E402
ROOT = HERE.parents[1]
UT = ROOT / ".tmp/forskola/tex"
UT.mkdir(parents=True, exist_ok=True)
VAL = sys.argv[1:] or ["grafik", "tyg", "farg", "bjork", "malat", "matta", "slit", "slit2", "rum", "plysch", "lek", "stick"]
las = lambda n: Image.open(HERE / f"kalla/{n}.jpg").convert("RGB")
F = lambda n, s: ImageFont.truetype(f"C:/Windows/Fonts/{n}.ttf", s)
RF = HERE / "rutor.json"
R = json.loads(RF.read_text()) if RF.exists() else {}


def brus(n, s, seed):
    b = G(np.random.default_rng(seed).normal(size=(n, n)).astype(np.float32), s, mode="wrap")
    return b / b.std()


def spara(namn, rgb, rough, h=None, styrka=1., ao=1., metall=0.):
    rgb, rough = bruk(namn, np.asarray(rgb, np.float32), rough, R)                      # lätt slitage, se bruk.py
    Image.fromarray(np.dstack([rgb, np.broadcast_to(np.asarray(rough, np.float32), rgb.shape[:2]) * 255]).clip(0, 255).astype("uint8"), "RGBA").save(UT / f"SO_Fsk_{namn}_BCR.tif", compression=None)
    if h is not None:
        dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * styrka, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * styrka
        L = np.sqrt(dx * dx + dy * dy + 1)
        n = np.dstack([-dx / L * .5 + .5, dy / L * .5 + .5, np.broadcast_to(np.float32(metall), h.shape), np.broadcast_to(np.float32(ao), h.shape)]) * 255
        Image.fromarray(n.round().clip(0, 255).astype("uint8"), "RGBA").save(UT / f"SO_Fsk_{namn}_NMO.tif", compression=None)
    print(namn, rgb.shape)


def skarvfri(a, n):
    """Korsblandar kanterna i båda led."""
    for ax in (0, 1):
        a = np.moveaxis(a, ax, 0)
        H = len(a) - n
        w = np.linspace(0, 1, n, dtype=np.float32).reshape(-1, 1, 1)
        w = w * w * (3 - 2 * w)
        ut = a[:H].copy()
        ut[:n] = a[H:] * (1 - w) + a[:n] * w
        a = np.moveaxis(ut, 0, ax)
    return a


# ------------------------------------------------------------------------------------------------ grafik
NAMN = "Alva Nils Signe Omar Ebba Leo Tuva Elias Maja Sixten Leila Hugo Iris Ali Stina Vilgot".split()
GRON, BRUN, GUL, CREME, MORK, ROD, BLA = (47, 84, 62), (120, 78, 46), (226, 178, 74), (240, 232, 212), (44, 46, 44), (160, 58, 44), (62, 98, 138)


def text(d, xy, t, f, s, c, ank="mm", maxb=None):
    while maxb and d.textlength(t, F(f, s)) > maxb:
        s -= 1
    d.text(xy, t, font=F(f, s), fill=c, anchor=ank)
    return s


def rutnat(im, k, r, i, inn=.012):
    W, H = im.size[0] / k, im.size[1] / r
    x, y = i % k * W, i // k * H
    return im.crop((round(x + W * inn), round(y + H * inn), round(x + W * (1 - inn)), round(y + H * (1 - inn))))


def duk(w, h, c=(238, 233, 220)):
    im = Image.new("RGB", (w * 2, h * 2), c)
    return im, ImageDraw.Draw(im)


def klar(im):
    return im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS)


def last(im, i):
    """Bokomslag som är läst många gånger: vita kanter, veck, hundöra, ibland tejp."""
    q, (w, h) = np.random.default_rng(300 + i), im.size
    a = np.asarray(im, np.float32)
    a = a * .90 + a.mean() * .06 + 8
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n = G(q.normal(size=(h, w)).astype(np.float32), 1.6); n /= n.std()
    st = G(q.normal(size=(h, w)).astype(np.float32), 14); st /= st.std()
    d = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
    hd = np.minimum.reduce([np.hypot(x - cx, y - cy) for cx in (0, w) for cy in (0, h)])
    m = np.clip((5 + 2.4 * n + 2.5 * st - d) / 3, 0, 1) * .75
    m = np.maximum(m, np.clip((15 + 4 * n + 3 * st - hd) / 5, 0, 1) * .85)
    for _ in range(2 + i % 3):                                                      # veck
        r, c = q.uniform(-.5, .5) + (1.57 if q.random() < .5 else 0), q.uniform(.2, .8)
        L = np.abs((x - w * c) * np.cos(r) + (y - h * c) * np.sin(r) + 2 * st)
        m = np.maximum(m, np.clip(1.4 - L, 0, 1) * np.clip(.35 + .3 * st, 0, .6))
    a = a * (1 - m[..., None]) + np.array((226, 219, 202), np.float32) * m[..., None]
    if i % 3 != 1:                                                                  # hundöra i nedre eller övre högra hörnet
        s, o = 24 + 6 * (i % 4), (h - 1 - y) if i % 2 else y
        t = (w - 1 - x) + o
        a[t < s] = (214, 206, 188)
        a[(t >= s) & (t < s + 4)] *= .62
    if i % 4 == 2:                                                                  # tejpad rygg
        k = x < 24 + n * .4
        a[k] = a[k] * .62 + np.array((206, 190, 146), np.float32) * .38
    if i % 5 == 3:
        k = np.abs((x - w * .7) * .5 + (y - h * .2) * .86) < 11
        k &= np.abs((x - w * .7) * .86 - (y - h * .2) * .5) < 46
        a[k] = a[k] * .66 + np.array((214, 200, 160), np.float32) * .34
    return Image.fromarray(a.clip(0, 255).astype("uint8"))


def papper():
    """Alla blad och skyltar: {namn: bild}"""
    B, djur, tk, vb, bk = {}, las("djur"), las("teckning"), las("vaggbild"), las("bocker") if (HERE / "kalla/bocker.jpg").exists() else None
    D = [rutnat(djur, 4, 4, i, .03) for i in range(16)]

    def klipp(i, s, bg):
        """Djuret med den ljusa botten bytt mot bg (multiplicerat)."""
        a = np.asarray(D[i].resize((s, s), Image.LANCZOS), np.float32)
        kant = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), 0)
        return Image.fromarray((np.clip(a / kant, 0, 1) * np.array(bg, np.float32)).astype("uint8"))
    # husets skylt
    im, d = duk(2900, 580, CREME)
    lo = las("logga"); q = np.asarray(lo, np.float32)
    lo = lo.crop((120, 60, 2160, 2980)); a = np.asarray(lo, np.float32)
    lo = Image.fromarray((np.clip(a / q[40:400, 3600:5000].reshape(-1, 3).mean(0), 0, 1) * np.array(CREME)).astype("uint8")).resize((round(1080 * 2040 / 2920), 1080), Image.LANCZOS)
    im.paste(lo, (90, 40))
    d.text((1010, 370), "Förskolan", font=F("trebucbd", 360), fill=GRON, anchor="ls")
    s = text(d, (1000, 1010), "Älgkalven", "trebucbd", 720, BRUN, "ls", 3700)
    for n, (i, x) in enumerate(((4, 5140),)):
        im.paste(klipp(i, 560, CREME), (x, 330))
    d.rectangle((14, 14, 5785, 1145), outline=GRON, width=20)
    B["skylt"] = klar(im)
    im, d = duk(900, 500, (232, 184, 70))
    d.rounded_rectangle((24, 24, 1776, 976), 60, outline=MORK, width=16)
    text(d, (900, 235), "Stäng grinden!", "trebucbd", 230, MORK, maxb=1580)
    im.paste(klipp(0, 520, (232, 184, 70)), (110, 400))
    for i, t in enumerate(("Barn leker här.", "Lyft haken högst upp,", "stäng och lås efter dig.")):
        text(d, (690, 480 + i * 150), t, "trebucbd" if i == 0 else "trebuc", 108, MORK, "lm", 1010)
    B["grind"] = klar(im)
    for i in range(12):
        B[f"teckning{i + 1}"] = rutnat(tk, 4, 3, i).resize((456, 342), Image.LANCZOS)
    for i in range(8):
        B[f"vagg{i + 1}"] = rutnat(vb, 4, 2, i).resize((372, 558), Image.LANCZOS)
    FARG = [(214, 226, 214), (240, 222, 190), (214, 224, 234), (236, 214, 204)]
    for i in range(16):
        im, d = duk(300, 380, FARG[i % 4])
        d.rounded_rectangle((16, 16, 584, 744), 40, fill=(244, 240, 228))
        im.paste(klipp(i, 500, (244, 240, 228)), (50, 40))
        text(d, (300, 640), NAMN[i], "trebucbd", 136, MORK, maxb=520)
        B[f"namn{i + 1}"] = klar(im)
    if bk:
        for i in range(15):
            B[f"bok{i + 1}"] = last(rutnat(bk, 5, 3, i, .025).resize((224, 308), Image.LANCZOS), i)
    # alfabetet med djur och saker som barnen känner igen
    ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
    PF = [ROD, BLA, GRON, (196, 134, 40), (110, 72, 124)]
    im, d = duk(3400, 236, (243, 238, 224))
    for i, c in enumerate(ABC):
        x = 10 + i * 6780 / 29
        d.rounded_rectangle((x + 8, 16, x + 226, 456), 26, fill=PF[i % 5])
        d.text((x + 117, 160), c, font=F("trebucbd", 190), fill=(246, 242, 230), anchor="mm")
        d.text((x + 117, 350), c.lower(), font=F("trebucbd", 150), fill=(246, 242, 230), anchor="mm")
    B["alfabet"] = klar(im)
    im, d = duk(1600, 236, (243, 238, 224))
    for i in range(10):
        x = 8 + i * 318.4
        d.rounded_rectangle((x + 8, 16, x + 310, 456), 26, fill=(250, 246, 234), outline=PF[i % 5], width=12)
        d.text((x + 159, 160), str(i + 1), font=F("trebucbd", 220), fill=PF[i % 5], anchor="mm")
        for k in range(i + 1):
            px, py = x + 159 + (k % 5 - (min(i + 1 - k // 5 * 5, 5) - 1) / 2) * 50, 345 + k // 5 * 54
            d.ellipse((px - 19, py - 19, px + 19, py + 19), fill=PF[i % 5])
    B["siffror"] = klar(im)
    # veckoschema
    im, d = duk(960, 660)
    text(d, (960, 90), "Det här gör vi i veckan", "trebucbd", 110, GRON)
    DAG = (("Måndag", (176, 200, 170), "Samling", "Skogsutflykt", "Vila och saga"), ("Tisdag", (232, 204, 140), "Samling", "Måla och klistra", "Lek på gården"), ("Onsdag", (176, 196, 218), "Samling", "Musik och dans", "Bygglek"),
           ("Torsdag", (222, 182, 164), "Samling", "Baka tillsammans", "Lek på gården"), ("Fredag", (206, 190, 214), "Samling", "Egen lek", "Fredagsmys"))
    for i, (n, c, *g) in enumerate(DAG):
        x = 36 + i * 374
        d.rounded_rectangle((x, 180, x + 354, 1280), 30, fill=c)
        text(d, (x + 177, 250), n, "trebucbd", 72, MORK, maxb=320)
        for k, (kl, t) in enumerate(zip(("9.00", "9.30", "13.00"), g)):
            y = 330 + k * 312
            d.rounded_rectangle((x + 20, y, x + 334, y + 290), 22, fill=(246, 242, 232))
            im.paste(klipp((i * 3 + k * 5 + 1) % 16, 150, (246, 242, 232)), (x + 102, y + 12))
            text(d, (x + 177, y + 194), kl, "trebucbd", 48, BRUN)
            text(d, (x + 177, y + 246), t, "trebuc", 46, MORK, maxb=296)
    B["schema"] = klar(im)
    im, d = duk(620, 880)
    d.rectangle((0, 0, 1240, 210), fill=GRON)
    text(d, (620, 105), "Veckans matsedel", "trebucbd", 128, (244, 240, 226), maxb=1120)
    for i, (n, a, b) in enumerate((("Måndag", "Fiskgratäng med potatis", "Ärtor och riven morot"), ("Tisdag", "Köttbullar med makaroner", "Lingon och gurka"), ("Onsdag", "Grönsakssoppa", "Bröd, ost och frukt"),
                                   ("Torsdag", "Ärtsoppa", "Pannkakor med sylt"), ("Fredag", "Tacos med bönor", "Majs och tomat"))):
        y = 262 + i * 272
        text(d, (70, y + 40), n, "trebucbd", 80, ROD, "lm")
        text(d, (70, y + 120), a, "trebuc", 70, MORK, "lm", 1100), text(d, (70, y + 198), b, "trebuc", 58, (92, 88, 78), "lm", 1100)
        d.line([(70, y + 252), (1170, y + 252)], fill=(196, 188, 168), width=5)
    text(d, (620, 1690), "Säg till oss om allergier.", "trebuc", 60, GRON)
    B["matsedel"] = klar(im)
    BREV = {"brev1": ("Föräldramöte", ("Välkomna till föräldramöte", "tisdag 14 maj klockan 18.00", "på avdelning Blåbäret.", "", "Vi berättar om våren,", "utflykterna och gården.", "", "Fika finns!"), GRON),
            "brev2": ("Extrakläder", ("Kom ihåg att fylla på", "barnens lådor:", "", "Strumpor och underkläder", "Varm tröja", "Regnkläder och stövlar", "Vantar", "", "Märk allt med namn."), BLA),
            "brev3": ("Sjukt barn?", ("Barnet ska orka vara med", "hela dagen, inne och ute.", "", "Vid magsjuka: stanna hemma", "två dygn efter sista gången.", "", "Ring oss före klockan 8.", "0980-319 250"), ROD),
            "hander": ("Tvätta händerna", ("Blöt händerna", "Ta tvål", "Gnugga länge", "Skölj", "Torka torrt"), BLA), "tofflor": ("Ta av skorna", ("Här inne leker vi", "på golvet.", "", "Skor och stövlar ställs", "på hyllan. Tack!"), (196, 134, 40))}
    for i, (n, (rub, rader, c)) in enumerate(BREV.items()):
        im, d = duk(400, 560, (244, 241, 232))
        d.rectangle((0, 0, 800, 150), fill=c)
        text(d, (400, 75), rub, "trebucbd", 96, (246, 242, 230), maxb=720)
        stor = n in ("hander", "tofflor")
        for k, t in enumerate(rader):
            text(d, (400 if not stor else 60, (215 if stor else 235) + k * (84 if stor else 76)), (f"{k + 1}. " if n == "hander" else "") + t, "trebuc", 66 if stor else 56, MORK, "lm" if stor else "mm", 700)
        if i in (0, 3, 4):
            im.paste(klipp((6, 0, 0, 6, 1)[i], 400, (244, 241, 232)), (330 if stor else 200, 700))
        B[n] = klar(im)
    im, d = duk(980, 660, (226, 234, 236))
    text(d, (980, 90), "Vi fyller år!", "trebucbd", 130, ROD)
    MAN = "januari februari mars april maj juni juli augusti september oktober november december".split()
    for i, m in enumerate(MAN):
        x, y = 40 + i % 6 * 318, 190 + i // 6 * 560
        d.rounded_rectangle((x, y, x + 298, y + 430), 36, fill=[(222, 178, 160), (234, 206, 142), (180, 204, 172), (178, 198, 220)][i % 4])
        text(d, (x + 149, y + 54), m, "trebucbd", 58, MORK, maxb=276)
        for k, nn in enumerate([v for j, v in enumerate(NAMN) if j * 7 % 12 == i][:3]):
            d.rounded_rectangle((x + 28, y + 110 + k * 98, x + 270, y + 194 + k * 98), 20, fill=(246, 242, 232))
            text(d, (x + 149, y + 152 + k * 98), nn, "segoeprb", 56, MORK, maxb=220)
        for w in (70, 228):
            d.ellipse((x + w - 38, y + 416, x + w + 38, y + 492), fill=MORK), d.ellipse((x + w - 14, y + 440, x + w + 14, y + 468), fill=(200, 200, 196))
    B["fodelsedag"] = klar(im)
    for n, t, i, c in (("rum_blabaret", "Blåbäret", 7, (196, 208, 226)), ("rum_lingonet", "Lingonet", 2, (232, 200, 188)), ("rum_kok", "Kök", 13, (234, 214, 160)), ("rum_personal", "Personal", 5, (220, 216, 204)),
                       ("rum_vila", "Vilrum", 14, (206, 200, 222)), ("rum_skot", "Skötrum och toalett", 10, (190, 214, 210)), ("rum_hall", "Välkommen in!", 0, (204, 220, 196)), ("rum_atelje", "Ateljé", 9, (236, 206, 170))):
        im, d = duk(560, 200, c)
        im.paste(klipp(i, 340, c), (24, 30))
        text(d, (735, 200), t, "trebucbd", 150, MORK, maxb=700)
        d.rounded_rectangle((8, 8, 1111, 391), 30, outline=(98, 92, 82), width=8)
        B[n] = klar(im)
    im, d = duk(300, 170, (52, 56, 58))
    d.rounded_rectangle((40, 40, 330, 180), 12, fill=(24, 40, 32))
    text(d, (185, 110), "1:20", "bahnschrift", 120, (120, 220, 140))
    text(d, (40, 270), "TORKSKÅP  45 °C", "bahnschrift", 54, (214, 214, 208), "lm")
    for x, c in ((430, (190, 60, 50)), (530, (90, 150, 90))):
        d.ellipse((x - 34, 76, x + 34, 144), fill=c, outline=(20, 20, 20), width=5)
    B["torkpanel"] = klar(im)
    return B


if "grafik" in VAL:
    B = papper()
    for n in [k for k in B if k.startswith('namn')]:
        B[n] = B[n].resize((256, 324), Image.LANCZOS)
    N, x, y, rad = 4096, 0, 0, 0
    A = Image.new("RGB", (N, N), (228, 222, 206))
    kvar = sorted(B.items(), key=lambda t: (-t[1].size[1], -t[1].size[0]))
    hyllor = []                                                                                     # [y, höjd, x]
    for n, im in kvar:
        w, h = im.size
        s = next((s for s in hyllor if h <= s[1] and s[2] + w + 16 <= N), None)
        if s is None:
            s = [y, h, 0]
            hyllor.append(s)
            y += h + 16
            assert y <= N + 16, ("atlasen full", n, y)
        A.paste(ImageOps.expand(im, 0), (s[2], s[0]))
        # kantbild utanför rutan mot mipblödning
        A.paste(im.crop((w - 1, 0, w, h)).resize((8, h)), (s[2] + w, s[0])), A.paste(im.crop((0, h - 1, w, h)).resize((w, 8)), (s[2], s[0] + h))
        R[n] = [round((s[2] + 1) / N, 6), round(1 - (s[0] + h - 1) / N, 6), round((s[2] + w - 1) / N, 6), round(1 - (s[0] + 1) / N, 6)]
        s[2] += w + 16
    a = np.asarray(A, np.float32)
    a = a * (1 + brus(N, 1.1, 3) * .012 + brus(N, 60, 4) * .015)[..., None]
    spara("Grafik", a, .72)
    A.resize((1400, 1400), Image.LANCZOS).save(ROOT / ".tmp/forskola/atlas.jpg")
    print("grafik, använd höjd", y)

if "tyg" in VAL:                                                              # 4 x 4 rutor à 1024
    K, T = 1024, np.zeros((4096, 4096, 3), np.float32)
    s = las("tyg")
    TN = "svamp rander blad prick stjarnor faglar vagor ravar gront rott blatt trasmatta galonbla galongron senap frotte".split()
    rf = np.full((4096, 4096), .93, np.float32)
    n = np.arange(K, dtype=np.float32)
    vav = (np.sin(n * 2 * np.pi / 8)[None] * np.sin(n * 2 * np.pi / 8 + np.pi * (np.arange(K) // 4 % 2))[:, None] + brus(K, .8, 5) * .4) * .16
    h = np.tile(vav, (4, 4)).astype(np.float32)
    veck = b_(K) if False else np.clip(brus(K, (46, 11), 71), -2, 2) * 1.5 + np.clip(brus(K, (14, 60), 72), -2, 2) * 1.1
    ENKEL = {"galonbla": (74, 112, 156), "galongron": (92, 134, 98), "senap": (196, 152, 66), "frotte": (222, 216, 204)}
    for i, t in enumerate(TN):
        x, y = i % 4 * K, i // 4 * K
        if t in ENKEL:
            b = np.ones((K, K, 3), np.float32) * ENKEL[t] * (1 + brus(K, 50, i) * .02 + (brus(K, 1.2, i + 40) * .05 if t in ("senap", "frotte") else 0))[..., None]
            if t.startswith("galon"):
                rf[y:y + K, x:x + K] = .5
                h[y:y + K, x:x + K] = brus(K, 2.2, i) * .12
            if t == "frotte":
                h[y:y + K, x:x + K] = brus(K, 2.0, i) * .7
        else:
            b = np.asarray(rutnat(s, 4, 3, i, .008).resize((K, K), Image.LANCZOS), np.float32)
            import tygmonster
            b = b if (q_ := tygmonster.tyg(t, b, i)) is None else q_
        if t not in ("trasmatta", "frotte"):                                     # tvättat tyg: veck, blekta ryggar och nopprig yta
            h[y:y + K, x:x + K] += veck
            b = b * (1 + np.clip(brus(K, (46, 11), 71), -2, 2) * .020 + brus(K, 70, i + 90) * .025)[..., None]
            nopp = np.clip((brus(K, 1.7, i + 130) - 2.1) / .7, 0, 1)                                # noppor, blekning och någon urtvättad fläck
            b = b * .85 + b.mean() * .11 + 6
            b = b * (1 + nopp * .10 - .10 * np.clip((brus(K, 26, i + 150) - 1.7) / .5, 0, 1))[..., None]
            h[y:y + K, x:x + K] += nopp * 1.2
        T[y:y + K, x:x + K] = b
        R["tyg_" + t] = [x / 4096, 1 - (y + K) / 4096, (x + K) / 4096, 1 - y / 4096]
    spara("Tyg", T, rf, h, 1.0)

if "plysch" in VAL:                                                            # kort lockig päls, 25 cm, färgen kommer ur materialet
    b3 = lambda s, seed: (lambda a: a / a.std())(G(np.random.default_rng(seed).normal(size=(1024, 1024)).astype(np.float32), s, mode="wrap"))
    lock = np.clip(b3((5.5, 1.1), 1) * .55 + b3((2.6, 1.0), 2) * .45 + b3((4, 3), 3) * .25, -2, 2)          # korta strån åt ett håll, inga stora fläckar
    slit = np.clip((b3(34, 5) + b3(7, 6) * .30 - .75) / .7, 0, 1)                    # hoptovade och nötta fläckar där väven syns
    tova = np.clip((b3((11, 8), 7) - .4) / 1.2, 0, 1)
    n_ = np.arange(1024, dtype=np.float32)
    vav = np.sin(n_ * 2 * np.pi / 8)[None] * np.sin(n_ * 2 * np.pi / 8)[:, None]
    v = 205 * (1 + lock * (.045 + .015 * tova) * (1 - .8 * slit) + b3(90, 4) * .010 - .045 * tova * (1 - slit) + slit * (.07 + vav * .03))
    spara("Plysch", np.dstack([v * (1 + .01 * slit), v, v * (1 - .05 * slit)]), .99, lock * (.38 + .55 * tova) * (1 - .8 * slit) + vav * .30 * slit - slit * 2.0 + tova * 1.2)

if "stick" in VAL:                                                            # slätstickning, 8 cm: 16 maskor i bredd och 20 varv
    N = 1024
    b3 = lambda s, seed: (lambda a: a / a.std())(G(np.random.default_rng(seed).normal(size=(N, N)).astype(np.float32), s, mode="wrap"))
    X, Y = np.meshgrid(np.arange(N, dtype=np.float32) / N, np.arange(N, dtype=np.float32) / N)
    X, Y = X + b3(26, 1) * .0011, Y + b3(26, 2) * .0014                          # ojämna maskor, handstickat
    u, w = np.abs((X * 16) % 1 - .5) * 2, Y * 20                                 # u: 0 mitt i maskan, 1 mellan maskorna
    garn = .5 + .5 * np.cos(2 * np.pi * (w + u * .75))
    form_ = np.clip(1 - np.abs(u - .5) * 1.7, 0, 1) ** .6
    fiber = np.cos(2 * np.pi * (w * 5 - u * 4)) * .10 + b3(1.0, 3) * .07
    h = garn ** .7 * form_ + fiber * form_
    ludd = np.clip((b3(5, 4) - 1.1) / 1.2, 0, 1)
    v = 212 * (.60 + .40 * np.clip(h, 0, 1.1)) * (1 + b3(60, 5) * .018 + ludd * .06)
    spara("Stick", np.dstack([v, v, v * .985]), .96, h * 7 * (1 - .4 * ludd), 1.0)

if "farg" in VAL:                                                             # 4 x 4 rutor à 512
    K = 512
    FN = {"rod": (166, 48, 38), "gul": (224, 172, 48), "bla": (52, 98, 152), "gron": (86, 134, 74), "orange": (206, 112, 44), "creme": (219, 214, 201), "ljusgra": (182, 184, 180), "morkgra": (74, 78, 80),
          "svart": (34, 35, 37), "brun": (108, 72, 46), "rosa": (208, 146, 142), "turkos": (92, 158, 156), "hud": (218, 172, 138), "nalle": (166, 118, 72), "porslin": (226, 226, 219), "lila": (124, 100, 146)}
    T, rf, h = np.zeros((2048, 2048, 3), np.float32), np.zeros((2048, 2048), np.float32), np.zeros((2048, 2048), np.float32)
    q = np.random.default_rng(8)
    for i, (t, c) in enumerate(FN.items()):
        x, y = i % 4 * K, i // 4 * K
        im = Image.new("L", (K, K), 0)
        d = ImageDraw.Draw(im)
        for _ in range(26):
            a, b, v, L = q.uniform(0, K), q.uniform(0, K), q.uniform(0, 6.28), 22 * q.lognormal(0, .7)
            d.line((a, b, a + L * np.cos(v), b + L * np.sin(v)), fill=int(q.integers(40, 170)))
        rep = np.asarray(im, np.float32) / 255
        lj = 1 + brus(K, 40, i) * .011 + brus(K, 6, i + 20) * .010 - rep * .10
        T[y:y + K, x:x + K] = np.array(c, np.float32) * lj[..., None]
        rf[y:y + K, x:x + K] = (.22 if t == "porslin" else .93 if t == "nalle" else .46) + rep * .15 + brus(K, 24, i + 60) * .03
        h[y:y + K, x:x + K] = brus(K, .8, i + 80) * .05 if t == "nalle" else brus(K, 9, i + 80) * .12 - rep * .3
        R["farg_" + t] = [x / 2048, 1 - (y + K) / 2048, (x + K) / 2048, 1 - y / 2048]
    spara("Farg", T, rf, h)

if "lek" in VAL:                                                              # 8 x 8 rutor à 512, 30 cm: samma märken i alla nivåer, bara fler, så att gränsen mellan två rutor inte syns
    K = 512
    for k_ in [k_ for k_ in R if k_.startswith("lek_")]:
        del R[k_]
    FN = {"rod": (158, 50, 40), "gul": (214, 164, 54), "bla": (58, 98, 146), "gron": (86, 128, 76), "orange": (196, 110, 50), "creme": (208, 199, 176), "turkos": (92, 148, 144), "brun": (104, 71, 47),
          "ljusgra": (170, 172, 167), "morkgra": (76, 79, 80), "svart": (40, 41, 42), "rosa": (194, 140, 134), "lila": (118, 98, 138), "porslin": (208, 206, 194), "hud": (204, 162, 130)}
    RAD = [("tra", c, n) for c in ("rod", "gul", "bla", "gron", "orange", "creme", "turkos", "brun") for n in (0, 1, 2)] + [("bar", "", n) for n in (0, 1)]
    RAD += [("plast", c, n) for c in [c for c in FN if c not in ("brun", "hud", "lila")] for n in (0, 1)] + [("tyg", c, 0) for c in ("rosa", "morkgra", "ljusgra", "gul")] + [("plat", c, n) for c in ("rod", "gul", "bla", "gron", "turkos") for n in (0, 1)]
    assert len(RAD) <= 64, len(RAD)
    T, rf, h = np.zeros((4096, 4096, 3), np.float32) + 128, np.full((4096, 4096), .7, np.float32), np.zeros((4096, 4096), np.float32)
    sm = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
    virke = np.asarray(Image.open(UT / "SO_Fsk_Bjork_BCR.tif").convert("RGB").resize((4096, 4096), Image.LANCZOS), np.float32)
    virke = virke / virke.mean((0, 1)) * (212, 186, 126)

    def streck(antal, langd, bredd, seed, lo=60, hi=255):
        q, im = np.random.default_rng(seed), Image.new("L", (K * 2, K * 2), 0)
        d = ImageDraw.Draw(im)
        for _ in range(antal):
            x, y, r, L = q.uniform(0, K * 2), q.uniform(0, K * 2), q.uniform(0, 6.28), langd * 2 * q.lognormal(0, .6)
            b = q.normal(0, .35)
            P = [(x + L * t * np.cos(r + b * t), y + L * t * np.sin(r + b * t)) for t in (0, .33, .66, 1)]
            d.line(P, fill=int(q.integers(lo, hi)), width=max(1, int(bredd * 2 * q.uniform(.6, 1.6))))
        return np.asarray(im.resize((K, K), Image.LANCZOS), np.float32) / 255
    for c in dict.fromkeys((s, c) for s, c, n in RAD):
        s, c = c
        i0 = sum(map(ord, s + c))
        flag = brus(K, (1.5, 2.6), i0) * .50 + brus(K, 9, i0 + 1) * .72 + brus(K, .8, i0 + 2) * .14            # var färgen släpper
        fett, blek = brus(K, 22, i0 + 3), brus(K, 70, i0 + 4)
        for s_, c_, n in RAD:
            if (s_, c_) != (s, c):
                continue
            j = RAD.index((s, c, n))
            x, y = j % 8 * K, j // 8 * K
            tr = virke[y:y + K, x:x + K] * (.90 + .05 * np.clip(fett, -2, 1))[..., None]
            rep = streck((34, 90, 170)[n], 26, 1.0, i0 + 9)
            if s == "tyg":                                                          # urtvättat bomullstyg med noppor och blekta veck
                n_ = np.arange(K, dtype=np.float32)
                vav = np.sin(n_ * 2 * np.pi / 4)[None] * np.sin(n_ * 2 * np.pi / 4)[:, None]
                veck = np.clip(brus(K, (22, 6), i0 + 40), -2, 2) + np.clip(brus(K, (7, 26), i0 + 41), -2, 2) * .8
                nopp = sm(brus(K, 1.5, i0 + 42), 1.9, 2.7)
                f = np.array(FN[c], np.float32) * .86 + 22
                T[y:y + K, x:x + K] = f[None, None] * (1 + vav * .035 + veck * .035 + nopp * .10 + blek * .04 - .07 * sm(fett, 1., 2.2))[..., None]
                rf[y:y + K, x:x + K], h[y:y + K, x:x + K] = .95, vav * .25 + veck * 1.6 + nopp * 1.2
            elif s == "bar":
                b = tr * 1.0 * (1 - .13 * sm(fett, .2, 1.8) - .30 * rep)[..., None]
                m = streck(2 + 2 * n, 60, 2.6, i0 + 31, 150, 210)
                b = b * (1 - m[..., None] * .62) + np.array(((52, 78, 128), (150, 58, 50))[n], np.float32) * m[..., None] * .62      # tusch
                T[y:y + K, x:x + K], rf[y:y + K, x:x + K] = b, .60 - .10 * sm(fett, 0, 1.5)
                h[y:y + K, x:x + K] = -rep * .8 - sm(brus(K, 5, i0 + 5), 2.0, 2.6) * 2.4
            else:
                f = np.array(FN[c], np.float32)
                g = f.mean()
                f = (f * (1 - .05 * n) + g * .05 * n)[None, None] * (1 + blek * .03 + fett * .018)[..., None]
                gran = {"tra": (2.25, 1.30, .45), "plat": (2.3, 1.35), "plast": (9, 9)}[s][n]
                bort = np.maximum(sm(flag, gran, gran + .07), sm(rep, .62, .80) * (s != "plast"))
                kant = np.maximum(sm(flag, gran - .16, gran - .02), bort)                                    # blek grundfärg syns runt flagan
                smuts = np.array((74, 64, 52), np.float32)
                b = f * (1 - .07 * sm(fett, .2, 2.4))[..., None]
                b = b * (1 - .30 * kant[..., None]) + (f * .5 + 104) * .30 * kant[..., None]
                if s == "tra":
                    under = tr * (.93 - .10 * sm(blek, 0, 2))[..., None]
                elif s == "plat":
                    ros = sm(brus(K, 4, i0 + 7) + brus(K, 14, i0 + 8) * .6, .1, 1.1)[..., None]
                    under = np.array((108, 109, 107), np.float32) * (1 - ros) + np.array((112, 66, 40), np.float32) * ros * (1 + brus(K, 2, i0 + 6) * .10)[..., None]
                else:
                    under = b
                b = b * (1 - bort[..., None]) + under * bort[..., None]
                if s == "plast":                                                                        # vita repor, blekta fält, svarta skavmärken
                    ljus = np.clip(rep * (.34 + .16 * n) + sm(blek, .6, 2.) * (.05 + .10 * n), 0, .6)[..., None]
                    b = b * (1 - ljus) + (b * .35 + 142) * ljus
                    sk = G(streck(3 + 5 * n, 34, 3.5, i0 + 15, 90, 200), 1.2) * sm(brus(K, 3, i0 + 16), -.8, .8)
                    b = b * (1 - .55 * sk[..., None]) + smuts * .75 * .55 * sk[..., None]
                else:
                    b = b * (1 - .20 * rep * (1 - bort))[..., None]
                prick = np.maximum(sm(brus(K, 1.6, i0 + 17), 2.5, 3.1) * .5, sm(brus(K, 30, i0 + 19) + brus(K, 4, i0 + 20) * .35, .7, 2.) * (.10, .24, .24)[n] * (s == "plast"))[..., None]
                T[y:y + K, x:x + K] = b * (1 - prick) + smuts * prick
                rf[y:y + K, x:x + K] = np.clip((.50 if s != "plast" else .44 + .10 * n) + rep * .14 + bort * .20 - .06 * sm(fett, .3, 1.8) + .02 * blek, .3, .95)
                h[y:y + K, x:x + K] = -bort * 1.5 - rep * .55 + brus(K, 9, i0 + 18) * .12
            R[f"lek_{s}{c}{n}"] = [x / 4096, 1 - (y + K) / 4096, (x + K) / 4096, 1 - y / 4096]
    spara("Lek", T, rf, h)
    Image.fromarray(T.clip(0, 255).astype("uint8")).resize((1600, 1600), Image.LANCZOS).save(ROOT / ".tmp/forskola/lekatlas.jpg")

if "bjork" in VAL:                                                            # ådring längs u; en upprepning = 1 m
    a = np.rot90(np.asarray(las("bjork"), np.float32), 1)
    a = skarvfri(a[:, :], 400)
    a = np.asarray(Image.fromarray(a.clip(0, 255).astype("uint8")).resize((2048, 2048), Image.LANCZOS), np.float32)
    l = a.mean(2)
    lag = G(l, 200, mode="wrap")
    a = a * (1 - .6 + .6 * l.mean() / lag)[..., None]
    hp = l - G(l, 12, mode="wrap")
    spara("Bjork", a, .52 + np.clip(hp / 60, -.08, .08), G(hp, .8, mode="wrap") * .02)

if "malat" in VAL:                                                            # målat virke, färgen kommer ur materialet; ådring längs u, 1,2 x 0,6 m
    a = np.asarray(Image.open(ROOT / "mod/SkandinaviskaObjekt/Assets/Props/Nordic/Utemiljo/Data/SO_Utemiljo_LekTra_BCR.tif").convert("RGB"), np.float32)
    l = a.mean(2)
    hp = l - G(l, 14, mode="wrap")
    spr = np.clip(-(l - G(l, 40, mode="wrap")) - 46, 0, 60) / 60
    q = np.random.default_rng(4).normal(size=l.shape).astype(np.float32)
    dis = G(q, (60, 200), mode="wrap"); dis /= dis.std()
    v = 212 * (1 + np.clip(hp / 255, -.12, .10) * .55 + dis * .022) * (1 - .35 * G(spr, 1.0, mode="wrap"))
    spara("Malat", np.dstack([v, v * .995, v * .985]), .78 + dis * .02, G(hp, 1., mode="wrap") * .022 - G(spr, 1.2, mode="wrap") * 2.2, 1., 1 - .4 * G(spr, 2, mode="wrap"))

if "matta" in VAL:                                                            # 2,4 x 1,8 m i en kvadratisk bild
    b = np.asarray(las("bilmatta").resize((2048, 2048), Image.LANCZOS), np.float32)
    st = np.clip((brus(2048, 60, 12) - .8) / 1., 0, 1)[..., None]
    b = b * .80 + b.mean() * .13 + 10                                              # blekt, nött längs vägarna, några fläckar
    b = b * (1 - .13 * st) * (1 + np.clip(brus(2048, 1.6, 13), -2, 2) * .025)[..., None]
    spara("Bilmatta", b * .94, .95, brus(2048, 1.0, 9) * .5)

if "slit" in VAL:                                                             # dekaler: färg + täckning. 1 rad = 4096 bildpunkter
    N = 4096
    q = np.random.default_rng(77)
    C, A = np.zeros((N, N, 3), np.float32) + 60, np.zeros((N, N), np.float32)
    TR_, SM = np.array((158, 124, 84), np.float32), np.array((52, 44, 36), np.float32)
    ruta_ = lambda n, x, y, w, h: R.__setitem__("slit_" + n, [x / N, 1 - (y + h) / N, (x + w) / N, 1 - y / N])

    def b2(w, h, s, seed, wrap="wrap"):
        a = G(np.random.default_rng(seed).normal(size=(h, w)).astype(np.float32), s, mode=wrap)
        return a / a.std()

    def lagg(n, x, y, f, a):
        h, w = a.shape
        C[y:y + h, x:x + w], A[y:y + h, x:x + w] = f, np.clip(a, 0, 1)
        ruta_(n, x, y, w, h)
    sm = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)

    def rit(w, h, fn, sk=2):
        im = Image.new("L", (w * sk, h * sk), 0)
        fn(ImageDraw.Draw(im), sk)
        return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255
    # kanter: v = 0,5 är själva kanten, slitaget avtar åt båda hållen
    v = np.abs(np.linspace(-1, 1, 96, dtype=np.float32))[:, None]
    for n, y, f, trosk, tack in (("kanttra", 0, TR_, .72, .8), ("kantsmuts", 128, SM * 1.35, .35, .24)):
        lag = b2(N, 96, (2.5, 5), 1 + y) * .55 + b2(N, 96, (30, 60), 2 + y) * .8
        a = sm(lag - trosk - v * 2.6 + .5, 0, .35 if tack == 1 else 1.6) * tack
        lagg(n, 0, y, f * (1 + b2(N, 96, 1.2, 5) * .05)[..., None], a)
    # sulmärken och repor i sockelhöjd, 4 x 0,25 m
    def sulor(d, s):
        for _ in range(150):
            x, y, L = q.uniform(20, N - 200), q.uniform(40, 250), q.lognormal(3.6, .6)
            d.line([(x * s, y * s), ((x + L * .5) * s, (y - q.uniform(0, 7)) * s), ((x + L) * s, (y + q.uniform(-4, 6)) * s)], fill=int(q.integers(50, 190)), width=int(q.integers(2, 9)))
    lagg("sula", 0, 256, SM * .6, G(rit(N, 256, sulor), (1.5, 2.5)) * (1 + b2(N, 256, 3, 9) * .35) * .8)
    # gångstråk 4 x 1 m, skarvfritt längs u
    v = np.abs(np.linspace(-1, 1, 1024, dtype=np.float32))[:, None]
    def repor(d, s):
        for _ in range(420):
            x, y, L, r = q.uniform(150, N - 150), np.clip(q.normal(512, 190), 60, 960), q.lognormal(3.4, .7), q.normal(0, .5)
            d.line([(x * s, y * s), ((x + min(L, 140) * np.cos(r)) * s, (y + min(L, 140) * np.sin(r)) * s)], fill=int(q.integers(30, 120)), width=int(q.integers(1, 4)))
    a = (1 - sm(v + b2(N, 1024, 60, 11) * .10, .25, .95)) * (.09 + .025 * b2(N, 1024, 22, 12) + .03 * b2(N, 1024, 3, 13)) + G(rit(N, 1024, repor), .7) * .45 * (1 - v)
    lagg("strak", 0, 512, SM * 1.1, a)
    # fyra rutor à 0,8 m på väggen
    def hand(d, x, y, s, sk, rot, f):
        P = [(0, 0, 34, 30)] + [(-30 + i * 19, -56 + abs(i - 1.6) * 7, 9, 25) for i in range(4)] + [(44, -8, 9, 22)]
        co, si = np.cos(rot), np.sin(rot)
        for i, (px, py, rx, ry) in enumerate(P):
            K = [(x + s * ((px + rx * np.cos(t)) * co - (py + ry * np.sin(t)) * si), y + s * ((px + rx * np.cos(t)) * si + (py + ry * np.sin(t)) * co)) for t in np.linspace(0, 6.28, 20)]
            d.polygon([(a_ * sk, b_ * sk) for a_, b_ in K], fill=f)
    for k in range(2):
        def hander(d, sk):
            for _ in range(13):
                hand(d, q.uniform(140, 880), np.clip(q.normal(520, 150), 150, 880), q.uniform(.75, 1.05), sk, q.normal(0, .5), int(q.integers(60, 150)))
        def drag(d, sk):
            for _ in range(26):
                x, y, L, r = q.uniform(160, 780), np.clip(q.normal(540, 150), 150, 860), q.uniform(40, 190), q.normal(.2, .5)
                for j in range(3):
                    d.line([(x * sk, (y + j * 15) * sk), ((x + L * np.cos(r)) * sk, (y + j * 15 + L * np.sin(r)) * sk)], fill=int(q.integers(30, 90)), width=11 * sk)
        g = np.hypot(*np.meshgrid(np.linspace(-1, 1, 1024), np.linspace(-1.1, 1.1, 1024))).astype(np.float32)
        a = (G(rit(1024, 1024, hander), 2.2) * (.85 + .12 * b2(1024, 1024, 7, 21 + k)) * .42 + G(rit(1024, 1024, drag), 7) * .5 + .10 * sm(b2(1024, 1024, 60, 31 + k), -.6, 1.4)) * (1 - sm(g, .62, .98))
        lagg(f"kladd{k + 1}", k * 1024, 1536, SM * 1.25, a * .48)
    KR = [(150, 40, 36), (44, 76, 140), (60, 110, 60), (40, 38, 40), (190, 120, 40), (110, 60, 120)]

    def farglager(n, x, y, fn, antal, sudd=.6, tack=.85):
        f, a = np.zeros((1024, 1024, 3), np.float32) + 90, np.zeros((1024, 1024), np.float32)
        for i in range(antal):
            m = G(rit(1024, 1024, lambda d, sk: fn(d, sk, i)), sudd)
            brett = G(m, 3) > .004
            f[brett] = KR[i % 6]
            a = np.maximum(a, m)
        lagg(n, x, y, f, a * tack)

    def klotter(d, sk, i):                                                      # barnets linjer: slingor, sol, gubbe
        x, y = 170 + (i * 317) % 660, 220 + (i * 211) % 560
        if i == 3:
            d.ellipse([(x - 60) * sk, (y - 60) * sk, (x + 60) * sk, (y + 60) * sk], outline=210, width=5 * sk)
            for s in (-1, 1):
                d.line([((x + s * 25) * sk, (y + 60) * sk), ((x + s * 40) * sk, (y + 170) * sk)], fill=210, width=5 * sk), d.line([((x + s * 58) * sk, y * sk), ((x + s * 130) * sk, (y - 20) * sk)], fill=210, width=5 * sk)
                d.ellipse([(x + s * 22 - 7) * sk, (y - 22) * sk, (x + s * 22 + 7) * sk, (y - 8) * sk], fill=210)
            d.arc([(x - 28) * sk, (y - 10) * sk, (x + 28) * sk, (y + 34) * sk], 20, 160, fill=210, width=5 * sk)
            return
        t_ = np.linspace(0, 6.28 * (2 + i % 3), 140)
        P = [((x + 85 * np.cos(u * 1.03 + i) + u * 7 + 9 * np.sin(u * 5)) * sk, (y + (34 + i * 6) * np.sin(u) + 7 * np.cos(u * 3)) * sk) for u in t_]
        d.line(P, fill=200, width=5 * sk, joint="curve")
    farglager("tusch", 2048, 1536, klotter, 6, .7, .8)
    f, a = np.zeros((1024, 1024, 3), np.float32) + (206, 194, 160), np.zeros((1024, 1024), np.float32)
    for i in range(12):                                                         # tejprester och avdragen färg
        w, h_ = int(q.integers(60, 130)), int(q.integers(30, 42))
        im = Image.new("L", (w + 60, w + 60), 0)
        ImageDraw.Draw(im).rectangle((30, 30 + w // 2 - h_ // 2, 30 + w, 30 + w // 2 + h_ // 2), fill=255)
        m = np.asarray(im.rotate(float(q.uniform(-60, 60)), Image.BICUBIC), np.float32) / 255
        x, y = int(q.integers(60, 820)), int(q.integers(60, 820))
        m = m * (b2(m.shape[1], m.shape[0], 9, 50 + i) > -.5 + .5 * (i % 3 == 0)) * (.55 if i % 3 else .8)
        a[y:y + m.shape[0], x:x + m.shape[1]] = np.maximum(a[y:y + m.shape[0], x:x + m.shape[1]], m)
        if i % 3 == 0:
            f[y:y + m.shape[0], x:x + m.shape[1]] = (150, 146, 134)
    lagg("tejp", 3072, 1536, f, G(a, .7))
    # golv: lera, färgstänk, under bordet
    def spar(d, sk):
        for i in range(17):
            x, y, r = 230 + (i % 2) * 90 + q.normal(0, 90) + (i * 131 % 400), 80 + i * 53, q.normal(0, .3)
            co, si = np.cos(r), np.sin(r)
            for py in range(-46, 47, 13):
                b_ = 21 - abs(py + 8) * .16
                d.line([((x + (-b_ * co - py * si)) * sk, (y + (-b_ * si + py * co)) * sk), ((x + (b_ * co - py * si)) * sk, (y + (b_ * si + py * co)) * sk)], fill=int(q.integers(110, 230)), width=6 * sk)
        for _ in range(700):
            x, y, r = q.normal(512, 210), q.normal(420, 230), q.uniform(1, 4)
            d.ellipse([(x - r) * sk, (y - r) * sk, (x + r) * sk, (y + r) * sk], fill=int(q.integers(120, 255)))
    g = np.hypot(*np.meshgrid(np.linspace(-1, 1, 1024), np.linspace(-1, 1, 1024))).astype(np.float32)
    a = (G(rit(1024, 1024, spar), 1.) * (.7 + .35 * b2(1024, 1024, 5, 61)) * .75 + .22 * sm(b2(1024, 1024, 40, 62), -.5, 1.5)) * (1 - sm(g, .7, 1.))
    lagg("lera", 0, 2560, np.array((84, 66, 46), np.float32) * (1 + b2(1024, 1024, 2, 63) * .10)[..., None], a)

    def stank(d, sk, i):
        for _ in range(26):
            x, y, r = q.uniform(70, 950), q.uniform(70, 950), min(26, q.lognormal(1.5, .8))
            d.ellipse([(x - r) * sk, (y - r * .9) * sk, (x + r) * sk, (y + r * .9) * sk], fill=235)
            if r > 9:
                d.line([(x * sk, y * sk), ((x + q.normal(0, 60)) * sk, (y + q.normal(0, 60)) * sk)], fill=120, width=int(r * .6 * sk))
    farglager("stank", 1024, 2560, stank, 6, .8, .9)

    def stol(d, sk):
        for _ in range(170):
            x, y, r, L = np.clip(q.normal(512, 200), 90, 930), np.clip(q.normal(512, 200), 90, 930), q.uniform(0, 6.28), q.uniform(12, 90)
            d.arc([(x - L) * sk, (y - L) * sk, (x + L) * sk, (y + L) * sk], np.degrees(r), np.degrees(r) + 40, fill=int(q.integers(50, 170)), width=int(q.integers(2, 5)))
        for _ in range(170):
            x, y, r = q.uniform(120, 900), q.uniform(120, 900), q.uniform(1, 3.4)
            d.ellipse([(x - r) * sk, (y - r) * sk, (x + r) * sk, (y + r) * sk], fill=210)
    a = (G(rit(1024, 1024, stol), .8) * .45 + .07 + .03 * b2(1024, 1024, 30, 71)) * (1 - sm(g + b2(1024, 1024, 60, 72) * .06, .45, .95))
    lagg("under", 2048, 2560, SM * 1.1, a)
    a = sm(b2(1024, 1024, 7, 81) * .7 + b2(1024, 1024, 34, 82) * .8, .75, 1.0)
    lagg("flagor", 3072, 2560, np.array((150, 134, 110), np.float32) * (1 + b2(1024, 1024, 1.5, 83) * .06)[..., None], a)
    # stänkt jord nedtill, 4 x 0,5 m, skarvfritt
    v = np.linspace(1, 0, 512, dtype=np.float32)[:, None]
    def droppar(d, s):
        for _ in range(2600):
            x, y, r = q.uniform(0, N), 512 - abs(q.normal(0, 150)), q.uniform(1, 4.5)
            d.ellipse([(x - r) * s, (y - r * 1.3) * s, (x + r) * s, (y + r * 1.3) * s], fill=int(q.integers(60, 200)))
    a = (1 - sm(v + b2(N, 512, (20, 40), 91) * .07, .02, .62)) ** 1.7 * (.62 + .1 * b2(N, 512, 6, 92)) + G(rit(N, 512, droppar), .8) * .55 * (1 - sm(v, .3, .95))
    lagg("jord", 0, 3584, np.array((88, 72, 52), np.float32) * (1 + b2(N, 512, 3, 93) * .07)[..., None], a)
    spara("Slit", C, .8)
    Image.fromarray((np.clip(A, 0, 1) * 255).astype("uint8"), "L").convert("RGB").save(UT / "SO_Fsk_Slit_A.tif", compression=None)
    k = np.array((190, 180, 160), np.float32)
    Image.fromarray((k * (1 - A[..., None]) + C * A[..., None]).clip(0, 255).astype("uint8")).resize((1600, 1600), Image.LANCZOS).save(ROOT / ".tmp/forskola/slitatlas.jpg")

if "rum" in VAL:                                                              # golv, bröstning, kakel och panel
    q = np.random.default_rng(5)
    b3 = lambda w, h, s, seed: (lambda a: a / a.std())(G(np.random.default_rng(seed).normal(size=(h, w)).astype(np.float32), s, mode="wrap"))
    # marmorerad linoleum, 2 x 2 m, färgen kommer ur materialet
    n1, n2, n3 = b3(2048, 2048, (5, 34), 1), b3(2048, 2048, (2.2, 15), 2), b3(2048, 2048, .8, 3)
    n4 = b3(2048, 2048, (30, 8), 4)
    im = Image.new("L", (2048, 2048), 0); d = ImageDraw.Draw(im)
    for _ in range(320):
        x, y, L, r = q.uniform(0, 2048), q.uniform(0, 2048), q.lognormal(3.3, .8), q.uniform(0, 6.28)
        d.line((x, y, x + L * np.cos(r), y + L * np.sin(r)), fill=int(q.integers(40, 150)), width=1)
    rep = np.asarray(im, np.float32) / 255
    slitet = b3(2048, 2048, 120, 6)
    # homogen plastmatta: täta korn i flera toner utan riktning, svetsad skarv var annan meter
    prick = np.ones((2048, 2048), np.float32)
    for s_, gr, styrka, fro in ((1.7, 1.15, .10, 41), (2.4, 1.35, -.13, 42), (1.2, 1.5, .16, 43), (3.0, 1.7, -.09, 44)):
        prick += np.clip((b3(2048, 2048, s_, fro) - gr) / .25, 0, 1) * styrka
    skarv = np.clip(1 - np.abs(np.arange(2048) - 1024) / 2.6, 0, 1).astype(np.float32)[None]
    v = 200 * (prick + slitet * .016 + b3(2048, 2048, 34, 45) * .010 - rep * .07) * (1 - skarv * .16)
    spara("Golv", np.dstack([v * 1.008, v, v * .99]), .30 + slitet * .05 + rep * .25 + skarv * .15, n3 * .02 - rep * .25 - skarv * .8)
    # målad väv i brösthöjd: u 4 m, v 0,95 m uppifrån golvet; nedtill skavt, i handhöjd flottigt
    W, H_ = 4096, 1024
    z = np.linspace(.95, 0, H_, dtype=np.float32)[:, None]
    vav = np.sin(np.arange(W) * 2 * np.pi / 8)[None] * np.sin(np.arange(H_) * 2 * np.pi / 8 + 0)[:, None]
    fl, st = b3(W, H_, (50, 110), 11), b3(W, H_, (9, 26), 12)
    smuts = np.clip(1 - z / .22, 0, 1) ** 1.5 * (.22 + .03 * st) + np.exp(-((z - .62) / .16) ** 2) * np.clip(.028 + .018 * fl, 0, .09)
    im = Image.new("L", (W, H_), 0); d = ImageDraw.Draw(im)
    for _ in range(150):
        x, y, L = q.uniform(60, W - 260), H_ - abs(q.normal(0, 330)), min(240, q.lognormal(3.7, .7))
        d.line((x, y, x + L, y + q.normal(0, 8)), fill=int(q.integers(40, 170)), width=int(q.integers(1, 4)))
    rep = G(np.asarray(im, np.float32) / 255, .6)
    bas = np.dstack([np.full((H_, W), c, np.float32) for c in (212, 210, 205)]) * (1 + b3(W, H_, 60, 14) * .012 + vav * .012)[..., None]
    k = np.clip(smuts, 0, .6)[..., None]
    spara("Brost", (bas * (1 - k) + np.array((84, 74, 60)) * k) * (1 - rep * .22)[..., None], .5 + smuts * .5 + rep * .2, vav.astype(np.float32) * .32 + b3(W, H_, 6, 15) * .05 - rep * .8)
    # kakel 10 x 10 cm, 1 x 1 m
    N = 2048; r_ = N / 10
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    kx, ky = np.abs((xx % r_) / r_ - .5), np.abs((yy % r_) / r_ - .5)
    fog = np.clip((np.maximum(kx, ky) - .478) / .008, 0, 1)
    ton = np.random.default_rng(3).normal(0, .018, (10, 10)).astype(np.float32)[(yy // r_).astype(int), (xx // r_).astype(int)]
    a = np.array((206, 208, 200), np.float32) * (1 + ton + b3(N, N, 30, 21) * .006)[..., None]
    fg = np.array((138, 130, 116), np.float32) * (1 + b3(N, N, 20, 22) * .10)[..., None]
    spara("Kakel", a * (1 - fog[..., None]) + fg * fog[..., None], .2 + fog * .6, -G(fog, 1.6, mode="wrap") * 5 + b3(N, N, 26, 23) * .5)
    # faluröd lockpanel efter höjden: u 1,2 m, v -0,1..3,1 m; ådring längs v
    a = np.asarray(Image.open(UT / "SO_Fsk_Malat_BCR.tif").convert("RGB"), np.float32).mean(2) / 212
    a = np.rot90(a)                                                            # nu löper ådringen på höjden: 1,2 m hög, 0,6 m bred
    h0, w0 = a.shape
    H_, W = 4096, 2048
    rep_ = np.tile(a, (3, 2))[:round(h0 * 3.2 / 1.2), :]
    a = np.asarray(Image.fromarray((rep_ * 180).clip(0, 255).astype("uint8")).resize((W, H_), Image.LANCZOS), np.float32) / 180
    z = np.linspace(3.1, -.1, H_, dtype=np.float32)[:, None]
    lod, fl = b3(W, H_, (170, 5), 31), b3(W, H_, (60, 24), 32)
    blek = np.clip((z - .3) / 1.6, 0, 1) * np.clip((2.9 - z) / .5, 0, 1)
    falu = np.array((138, 56, 44), np.float32) * (a * (1 + fl * .035 + lod * .05 + blek * .10))[..., None]
    jord = np.clip(1 - (z + .1 + fl * .035) / .62, 0, 1) ** 1.4 * .72
    nott = np.clip((lod * .5 + b3(W, H_, (40, 2.4), 33) * .7 - 1.6 + .5 * np.clip(1 - z / .8, 0, 1)) / .5, 0, 1) * .55
    ut_ = falu * (1 - nott[..., None]) + np.array((132, 112, 92), np.float32) * nott[..., None]
    ut_ = ut_ * (1 - jord[..., None]) + np.array((92, 76, 58), np.float32) * jord[..., None]
    spara("Panel", ut_, .84 + jord * .1, (a - G(a, 8)) * 10 - nott * .5)
    # på håll: samma panel med läkterna målade, så att de tonas bort i stället för att hackas upp
    x_ = np.abs(((np.arange(W, dtype=np.float32) + .5) / W * 6 + .5) % 1 - .5) * .2                  # meter till närmaste läkts mitt
    skugga = np.clip((x_ - .0225) / .002, 0, 1) * np.clip((.040 - x_) / .012, 0, 1)
    pf = ut_ * (1 - .42 * skugga)[None, :, None]
    small = np.stack([np.asarray(Image.fromarray(pf[..., i].astype(np.float32)).resize((1024, 2048), Image.BOX)) for i in range(3)], 2)
    spara("Panelfar", small, .88, np.zeros((2048, 1024), np.float32))
    im = [Image.open(UT / f"SO_Fsk_{n}_BCR.tif").convert("RGB").resize((700, 700)) for n in ("Golv", "Brost", "Kakel", "Panel")]
    ark = Image.new("RGB", (2800, 700)); [ark.paste(b, (i * 700, 0)) for i, b in enumerate(im)]; ark.save(ROOT / ".tmp/forskola/rumtex.jpg")
RF.write_text(json.dumps(R, indent=0), encoding="utf-8")

if "slit2" in VAL:                                                            # kalk, tvål, nött lack och lera för våtrum, stolar och cyklar
    N, q = 2048, np.random.default_rng(311)
    C, A = np.zeros((N, N, 3), np.float32) + 110, np.zeros((N, N), np.float32)
    sm = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)

    def bb(w, h, s, seed):
        a = G(np.random.default_rng(seed).normal(size=(h, w)).astype(np.float32), s, mode="wrap")
        return a / a.std()

    def streck(w, h, antal, fn):                                              # repor, ritade i dubbel storlek
        im = Image.new("L", (w * 2, h * 2), 0)
        d = ImageDraw.Draw(im)
        for _ in range(antal):
            P, f, b = fn()
            d.line([(x * 2, y * 2) for x, y in P], fill=int(f), width=int(b))
        return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255

    STYRKA = dict(kalk=.38, rinn=.18, ring=.30, damm=.85, hinna=.22, lack=.66, lera=.75)              # lätt bruksslitage: motorn visar ungefär hälften mot Blender, högre ser vanskött ut

    def lagg2(n, x, y, f, a):
        h, w = a.shape
        C[y:y + h, x:x + w], A[y:y + h, x:x + w] = f, np.clip(a, 0, .92) * STYRKA[n]
        R["slit2_" + n] = [x / N, 1 - (y + h) / N, (x + w) / N, 1 - y / N]
    KALK, TVAL, MORK_ = np.array((150, 136, 104), np.float32), np.array((112, 108, 92), np.float32), np.array((74, 66, 50), np.float32)
    ram = lambda w, h, m: np.minimum(sm(np.minimum(*np.broadcast_arrays(np.arange(w)[None], np.arange(w)[::-1][None])), 0, m), sm(np.minimum(np.arange(h), np.arange(h)[::-1])[:, None], 0, m)).astype(np.float32)
    # kalkränder i ringar runt kranens fot, mitt i rutan
    yy, xx = np.mgrid[0:512, 0:1024].astype(np.float32)
    g = np.hypot((xx - 512) / 300, (yy - 256) / 210) + bb(1024, 512, 26, 1) * .05 + bb(1024, 512, 7, 2) * .018
    a = np.zeros_like(g)
    for r, b, t in ((.36, .035, .55), (.55, .022, .42), (.74, .018, .34), (.93, .014, .28)):
        a = np.maximum(a, np.exp(-((g - r) / b) ** 2) * t * sm(bb(1024, 512, 40, int(r * 100)), -1.3, .4))
    a += (1 - sm(g, .2, .62)) * .46 * (.75 + .25 * bb(1024, 512, 4, 4)) + (1 - sm(g, .5, 1.1)) * .13
    m = (1 - sm(g, .16, .42))[..., None]
    lagg2("kalk", 0, 0, KALK * (1 - m) + MORK_ * m, a * ram(1024, 512, 40))
    # ränder som runnit neråt från överkanten
    L_ = np.zeros((512, 1024), np.float32)
    for i in range(46):
        x, w, l, t = q.uniform(20, 1004), q.lognormal(1.5, .6), q.uniform(90, 470), q.uniform(.12, .5)
        v = np.arange(512, dtype=np.float32)[:, None]
        L_ = np.maximum(L_, np.exp(-((xx - x - 5 * np.sin(yy / 90 + i)) / w) ** 2) * t * (1 - sm(v, l * .35, l)))
    a = L_ * (.85 + .15 * bb(1024, 512, (18, 2), 6)) + (1 - sm(yy / 512 + bb(1024, 512, 30, 7) * .04, .02, .30)) * .22
    lagg2("rinn", 1024, 0, KALK * .84, a * np.minimum(1, ram(1024, 512, 30) + (yy < 200) * sm(np.minimum(xx, 1023 - xx), 0, 30)))
    # ring runt avloppet
    y5, x5 = np.mgrid[0:512, 0:512].astype(np.float32)
    g = np.hypot(x5 - 256, y5 - 256) / 256 + bb(512, 512, 20, 8) * .03
    lagg2("ring", 0, 512, MORK_ * 1.1, (np.exp(-((g - .30) / .10) ** 2) * .62 + (1 - sm(g, .2, .95)) * .30) * (.85 + .15 * bb(512, 512, 5, 9)) * (1 - sm(g, .8, .98)))
    # damm: mjukt och matt
    lagg2("damm", 512, 512, np.array((140, 126, 102), np.float32), (.26 + .07 * bb(512, 512, 16, 10) + .03 * bb(512, 512, 2, 11)).clip(0, 1))
    # tvålhinna och intorkade droppar, kant där vattnet stått
    D_ = np.zeros((512, 1024), np.float32)
    for _ in range(260):
        x, y, r = q.uniform(10, 1014), q.uniform(10, 502), min(15, q.lognormal(1.5, .5))
        X, Y = slice(max(0, int(y - 20)), int(y + 20)), slice(max(0, int(x - 20)), int(x + 20))
        e = np.hypot(xx[X, Y] - x, (yy[X, Y] - y) * .85)
        D_[X, Y] = np.maximum(D_[X, Y], np.exp(-((e - r) / 1.3) ** 2) * q.uniform(.12, .42))
    v = yy / 512 + bb(1024, 512, 40, 12) * .03
    a = D_ + .13 + .05 * bb(1024, 512, 22, 13) + np.exp(-((v - .42) / .06) ** 2) * .22
    lagg2("hinna", 1024, 512, TVAL * 1.08, a * sm(np.minimum(yy, 511 - yy), 0, 40))
    # sits: lacken bortnött i mitten så att gråare, matt trä syns, runt om repor
    y1, x1 = np.mgrid[0:1024, 0:1024].astype(np.float32)
    g = np.hypot((x1 - 512) / 400, (y1 - 540) / 370) + bb(1024, 1024, 60, 14) * .09 + bb(1024, 1024, (3, 22), 15) * .05
    matt = 1 - sm(g, .55, 1.02)

    def repa():
        x, y, l, r = q.normal(512, 230), q.normal(520, 230), q.lognormal(4.1, .7), q.normal(0, .8)
        k = q.normal(0, 4)
        return [(x, y), (x + l * np.cos(r) / 2, y + l * np.sin(r) / 2 + k), (x + l * np.cos(r), y + l * np.sin(r))], q.integers(60, 235), q.integers(2, 6)
    S_ = G(streck(1024, 1024, 130, repa), .6)
    prick = sm(bb(1024, 1024, 3.2, 16), 3.1, 3.7)
    a = matt * (.46 + .07 * bb(1024, 1024, (2, 30), 17) + .06 * bb(1024, 1024, 18, 18)) + np.exp(-((g - .93) / .10) ** 2) * .14 + S_ * .55 + prick * .4
    f = np.array((124, 108, 82), np.float32) * (1 + bb(1024, 1024, (1.5, 26), 19)[..., None] * .06)
    k = np.clip(S_ * 1.3 + prick, 0, 1)[..., None]
    lagg2("lack", 0, 1024, f * (1 - k) + np.array((96, 80, 58), np.float32) * k, a * ram(1024, 1024, 30))
    # torr lera och stänk
    st = np.zeros((1024, 1024), np.float32)
    for s_, t_, seed in ((2., 2.5, 20), (4., 2.3, 21), (8., 2.0, 22)):
        st = np.maximum(st, sm(bb(1024, 1024, s_, seed), t_, t_ + .5))
    a = st * .85 + sm(bb(1024, 1024, 34, 23), -.7, 1.8) * (.52 + .10 * bb(1024, 1024, 3, 24)) + .16
    lagg2("lera", 1024, 1024, np.array((128, 116, 94), np.float32) * (1 + bb(1024, 1024, 5, 25)[..., None] * .07), a)
    spara("Slit2", C, .95)
    Image.fromarray((np.clip(A, 0, 1) * 255).astype("uint8"), "L").convert("RGB").save(UT / "SO_Fsk_Slit2_A.tif", compression=None)
    RF.write_text(json.dumps(R, indent=0), encoding="utf-8")
    k = np.array((206, 202, 192), np.float32)
    Image.fromarray((k * (1 - A[..., None]) + C * A[..., None]).clip(0, 255).astype("uint8")).resize((1200, 1200), Image.LANCZOS).save(ROOT / ".tmp/forskola/slitatlas2.jpg")
