r"""Den slitna, fulltapetserade anslagstavlan (ägarens andra bild): en egen textur, 2048 x 2048.

    python tools\smaobjekt\make_tavla.py   -> Data\SO_Smaobjekt_TavlaSliten_BCR.tif + tools\smaobjekt\tavla.json
Övre delen är skivan, därunder den välvda skylten. Koordinaterna i listan är ägarbildens (skivan x 372-1615, y 318-1123).
Alla namn, föreningar och nummer är påhittade; telefonnumren ligger i PTS serie för fiktion. Fotona: kalla\lappar_nb3.png (Nano Banana 3 via PixelDojo, 2026-12-22).
"""
import json, math, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "mod/SkandinaviskaObjekt/Assets/Props/Nordic/Smaobjekt/Data"
random.seed(11)
rng = np.random.default_rng(11)
S, SS = 2048, 2
BW, BH, HH = 2048, 1328, 344                     # skivan och skylten i färdiga pixlar
K = BW * SS / 1243                               # ägarbildens pixel -> ritpixel
X0, Y0 = 372, 318
MORK, VIT = (30, 30, 34), (250, 250, 247)
AB, AR, GE, GI, BA, SE, TR, CO, IM = "arialbd.ttf", "arial.ttf", "georgiab.ttf", "georgiai.ttf", "bahnschrift.ttf", "segoepr.ttf", "trebucbd.ttf", "courbd.ttf", "impact.ttf"
TXT = ("Alla är välkomna, gammal som ung. Vi träffas i föreningens lokal och bjuder på kaffe och hembakat. Ta gärna med en granne eller en vän. "
       "Anmäl dig senast på torsdag så att vi vet hur många bullar som behövs. Lokalen ligger på bottenvåningen och har ramp vid entrén. "
       "Vi hjälps åt att ställa undan stolarna efteråt. Frågor besvaras av styrelsen på kvällstid. Parkering finns bakom skolan. ").split()
# Varje lapp har en text som hör ihop med rubriken (ärende 53). TXT är bara spår av gammal text på rivna rester.
TEXT = {
    "yoga": "Mjuka rörelser i lugn takt för kropp och andning. Vi samlas vid stora björken klockan 9. Ingen anmälan och inga förkunskaper. Ta på dig sköna kläder och oömma skor. Vid regn håller vi till i gympasalen. Ledare är Birgitta. Tjugo kronor per gång, pengarna går till parkens blommor.",
    "brev": "Hej grannar! I vår röjer vi motionsspåret bakom idrottsplatsen. Vi behöver fler som kan bära ris och laga spångerna. Samling vid elljusspåret lördag klockan 10. Handskar och såg finns att låna. Vi bjuder på korv efteråt. Hälsningar Skogsgruppen",
    "kort": "Fotvård för alla åldrar. Hembesök efter avtal.",
    "bibl": "Fyra författare från bygden läser ur sina böcker och berättar hur de skriver. Lyssna på deckare, dikter och minnen från sågverkets tid. Efteråt går det att köpa böcker och få dem signerade. Vi bjuder på kaffe. Fri entré, ingen anmälan.",
    "bat": "Båtsällskapets hus vid hamnen behöver nytt tak före vintern. Vi har virket men saknar pengar till plåten. Köp en takplåt för hundra kronor, så skriver vi ditt namn på tavlan i klubbrummet. Du kan också hjälpa till på arbetsdagarna, varje lördag i september klockan 9. Sällskapet har funnits sedan 1932 och lär varje sommar ut segling till byns barn. Hjälp oss att fortsätta!",
    "rosa": "Fler bänkar vid torget. Lampor längs hela skolvägen. Badplatsen öppen till september. Bussen ska vänta in tåget. Vi lyssnar på byn och lovar bara det som vi kan hålla. Kom och prata med oss utanför affären på lördag.",
    "rems": "Vi söker en snäll barnvakt till Elsa 4 år och Nils 6 år, två kvällar i månaden. Vi bor nära skolan. Du är minst 16 år och tycker om att läsa sagor. Ring efter klockan 17. Hälsningar Karin och Per",
    "anhor": "Hjälper eller vårdar du någon som står dig nära? Här träffar du andra i samma situation. Vi ses sex gånger under våren, högst åtta personer i varje grupp. Det som sägs i gruppen stannar i gruppen. Vi kan ordna avlösning hemma medan du är med.",
    "anhor2": "Träffarna är på tisdagar klockan 14 till 15.30 i dagcentralens samlingsrum. Det kostar ingenting. Ring kommunens växel och fråga efter anhörigstödet.",
    "cykel": "Vi lagar punkteringar, byter kedja och ställer in växlar medan du väntar. Vårservice med smörjning och ny bromsvajer. Vi slipar också sågklingor och sågkedjor. Lämna in före klockan 10 så är det klart samma dag.",
    "forsk2": "Varje vecka går vi till skogen och följer årstiderna. Vi odlar egna grönsaker, gör kompost och lär oss vad djuren heter. Barnen lagar mat över öppen eld tillsammans med oss vuxna. Kom på öppet hus torsdag klockan 15.",
    "flask1": "En hel dag med pincett, lim och tålamod. Allt material ingår. Du får med dig skeppet hem.",
    "flask2": "Sjömannen Rune visar hur masterna fälls upp inne i flaskan. Lördag klockan 10 till 16 i hamnmagasinet. Tio platser, 250 kronor. Anmäl dig i föreningens kiosk.",
    "bostad": "Ljus lägenhet på 58 kvadratmeter, en trappa upp i lugnt hus nära centrum. Balkong mot söder, nytt kök och egen tvättmaskin. Förråd i källaren. Fem minuters promenad till affär, busshållplats och vårdcentral. Hyran är 4 200 kronor i månaden med värme och vatten. Ledig från 1 maj. Inga husdjur.",
    "teater": "Komedin Grannens tupp spelas i bygdegården fredag och lördag klockan 19. Tio amatörer från byn gör alla roller. Biljetter för 80 kronor i kiosken eller i dörren. Paus med kaffe och kaka.",
    "Digital": "Har du svårt att ta dig hemifrån? Vi träffas över nätet och pratar om vardagen, böcker och minnen. Du behöver dator eller surfplatta. Vi hjälper dig att komma i gång första gången. Anmäl dig till dagcentralen.",
    "Café Livsglädje": "Ett café för dig som är hemma på dagarna eller vill ha sällskap. Vi dricker kaffe, spelar kort och sjunger ihop. Ibland kommer en gäst och berättar. Kaffe och smörgås för tjugo kronor. Du hittar oss i dagcentralen vid ån.",
    "Livsglädje": "Lugn gymnastik på stol till musik, sedan kaffe och bulle. Alla kan vara med efter egen förmåga. Vi håller till i dagcentralens stora sal. Ingen anmälan och ingen avgift.",
    "BINGO": "Första lotten klockan 18. Fulla brickor och fyra hörn. Vinster från byns handlare. Kaffe, våfflor och korv. Vid regn flyttar vi in i logen.",
    "LOPPIS": "Porslin, böcker, leksaker, verktyg och kläder. Söndag klockan 10 till 15 i ladan. Bord för 50 kronor. Kaffe och våfflor. Kontant betalning.",
    "HÖSTROCK": "Tre band på samma kväll i Folkets park. Dörrarna öppnar klockan 19. Entré 90 kronor. Ingen åldersgräns.",
    "KNEKTARNA": "Dans till levande musik lördag klockan 20 till 01. Entré 100 kronor.",
    "SIMSKOLA": "Från 6 år. Två veckor i juli.",
    "Höst på Bystugan": "Tisdagar väver vi mattor. Onsdagar bakar vi tunnbröd i bagarstugan. Torsdagar är det studiecirkel om byns gårdar. Alla kvällar börjar klockan 18.30. Ta med inneskor och egen kopp.",
    "Hus uthyres": "Tre rum och kök i lugnt läge. Vedspis och jordkällare. Stor tomt med äppelträd. Ledigt från 1 oktober. Ring efter klockan 18.",
    "Strandgården": "Rum och frukost vid sjön. Roddbåt och bastu finns att hyra.",
    "Båt säljes": "Snipa, 5,5 meter, byggd 1978. Går bra, nymålad i våras. Kapell och trailer ingår. Pris 14 000 kronor.",
    "Fiberstämma": "Föreningen möts den 12 oktober klockan 19 i bygdegården. Vi beslutar om grävning och anslutningsavgift.",
    "Ny väg?": "Kommunen visar förslaget till ny väg förbi skolan. Titta på kartan i biblioteket och lämna synpunkter före den 1 november.",
    "Sopkort": "Nya kort till återvinningen hämtas i affären. Ta med legitimation. Det gamla kortet slutar gälla vid nyår.",
    "svin": "Lär dig stycka och laga vildsvin. Vi grillar, provar korv och berättar om jakten. Fredag klockan 18 vid jaktstugan. Anmäl dig till jaktlaget senast onsdag. Kostnad 60 kronor, barn gratis.",
    "foton": "Sommarens båttur till Gråholmen blev en fin dag. Trettiotvå personer följde med och solen sken hela vägen. Tack till alla som körde båt, bar korgar och kokade kaffe på klipporna.",
    "foton2": "Nästa tur går till fyren. Vi åker lördag den 9 september klockan 9 från gästbryggan. Ta med matsäck, flytväst och varm tröja. Barn åker med en vuxen. Anmäl dig på listan i affären.",
    "foton3": "Föreningen söker också bilder från förr. Har du gamla fotografier av hamnen, sågen eller skolan? Vi kopierar dem och lämnar tillbaka dem samma dag. Bilderna visas på hembygdsdagen.",
    "ficka": "Gästbryggan är avstängd för reparation till och med den 15 maj. Plankorna är ruttna. Gå inte ut på bryggan. Lägg till vid norra kajen så länge. Hamnföreningen",
}
sheet = Image.open(HERE / "kalla/lappar_nb3.png").convert("RGB")
q = sheet.width / 3
FOTO = [sheet.crop([int(v) for v in (i % 3 * q + q * .04, i // 3 * q + q * .04, i % 3 * q + q * .96, i // 3 * q + q * .96)]) for i in range(9)]
F = {}


def font(n, s):
    return F.setdefault((n, s), ImageFont.truetype(f"C:/Windows/Fonts/{n}", s))


def fit(d, box, text, fo=AB, fill=MORK, al="c", maxs=200):
    x0, y0, x1, y1 = box
    s = maxs
    while True:
        b = d.textbbox((0, 0), text, font=font(fo, s))
        if s <= 7 or (b[2] - b[0] <= x1 - x0 and b[3] - b[1] <= y1 - y0):
            break
        s -= 1
    w, h = b[2] - b[0], b[3] - b[1]
    x = x0 if al == "l" else x0 + (x1 - x0 - w) / 2
    d.text((x - b[0], y0 + (y1 - y0 - h) / 2 - b[1]), text, font=font(fo, s), fill=fill)


def rader(d, f, ord_, bredd):
    ut, rad = [], ""
    for o in ord_:
        if rad and d.textlength(rad + o, font=f) >= bredd:
            ut.append(rad)
            rad = ""
        rad += o + " "
    return ut + [rad]


def brod(d, box, size=15, fill=(60, 60, 64), start=None, fo=AR, text=None):
    """Brödtext i rutan: en egen text (nyckel i TEXT) i den största storlek som ryms, annars löpande utfyllnad."""
    x0, y0, x1, y1 = box
    i, y = random.randrange(len(TXT)) if start is None else start, y0
    if text:
        s = size + 8
        while s > 9 and len(rader(d, font(fo, s), TEXT[text].split(), x1 - x0)) * int(s * 1.35) > y1 - y0:
            s -= 1
        R = rader(d, font(fo, s), TEXT[text].split(), x1 - x0)
        if len(R) * int(s * 1.35) > y1 - y0 + 4:
            print("RYMS INTE", text)
        for r in R:
            d.text((x0, y), r, font=font(fo, s), fill=fill)
            y += int(s * 1.35)
        return
    f = font(fo, size)
    while y + size < y1:
        rad = ""
        while d.textlength(rad + TXT[i % len(TXT)], font=f) < x1 - x0:
            rad += TXT[i % len(TXT)] + " "
            i += 1
        d.text((x0, y), rad, font=f, fill=fill)
        y += int(size * 1.35)


def foto(im, i, box):
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0, y1 - y0
    p = FOTO[i]
    k = max(w / p.width, h / p.height)
    p = p.resize((math.ceil(p.width * k), math.ceil(p.height * k)), Image.LANCZOS)
    a, b = (p.width - w) // 2, (p.height - h) // 2
    im.paste(p.crop((a, b, a + w, b + h)), (x0, y0))


def ruta2d(d, x, y, n):
    """Liten rutkod (slumpmönster, går inte att läsa av)."""
    c = max(2, n // 17)
    for i in range(17):
        for j in range(17):
            hk = [(0, 0), (12, 0), (0, 12)]
            ihk = next(((i - a, j - b) for a, b in hk if 0 <= i - a < 5 and 0 <= j - b < 5), None)
            on = (max(abs(ihk[0] - 2), abs(ihk[1] - 2)) != 1) if ihk else random.random() < .48
            if on:
                d.rectangle([x + i * c, y + j * c, x + i * c + c - 1, y + j * c + c - 1], fill=(20, 20, 22))


def riv(w, h, grad, sidor="lrtb"):
    """Mask för ett papper med rivna kanter; grad = hur djupt rivningen går."""
    P = []
    n = 26
    for sida, (a, b) in zip("trbl", (((0, 0), (w, 0)), ((w, 0), (w, h)), ((w, h), (0, h)), ((0, h), (0, 0)))):
        dj = random.random() * grad
        for i in range(n):
            t = i / n
            if sida in sidor:
                dj = min(max(dj + random.gauss(0, grad * .22), 0), grad)
            else:
                dj = 0
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            nx, ny = {"t": (0, 1), "r": (-1, 0), "b": (0, -1), "l": (1, 0)}[sida]
            P.append((x + nx * dj, y + ny * dj))
    m = Image.new("L", (int(w), int(h)), 0)
    ImageDraw.Draw(m).polygon(P, fill=255)
    return m


W2, H2 = BW * SS, BH * SS
bas = np.ones((H2 // 8, W2 // 8, 3)) * np.array([62, 64, 73.0])
bas *= (1 + (rng.random((H2 // 8, W2 // 8, 1)) - .5) * .10)
tavla = Image.fromarray(bas.clip(0, 255).astype("uint8")).resize((W2, H2), Image.BICUBIC)


def lagg(im, cx, cy, vr=0.0, mask=None, skugga=.55, matt=0.0):
    """Lägg ett papper med skugga, skrynkla och åldrande."""
    w, h = im.size
    lo = rng.random((max(3, h // 90), max(3, w // 90)))
    ton = np.asarray(Image.fromarray((lo * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
    a = np.asarray(im, float)
    a = a * (.90 + .10 * ton[..., None])
    a = a * (1 - matt) + np.array([214, 212, 206.0]) * matt * (.85 + .2 * ton[..., None])
    im = Image.fromarray(a.clip(0, 255).astype("uint8"))
    mask = mask or Image.new("L", (w, h), 255)
    im, mask = im.rotate(vr, Image.BICUBIC, expand=True), mask.rotate(vr, Image.BICUBIC, expand=True)
    p = (int(cx - im.width / 2), int(cy - im.height / 2))
    sk = Image.new("L", (im.width + 40, im.height + 40), 0)
    sk.paste(mask.point(lambda v: int(v * skugga)), (20, 20))
    sk = sk.filter(ImageFilter.GaussianBlur(6))
    tavla.paste((14, 14, 18), (p[0] - 20 + 4, p[1] - 20 + 8), sk)
    tavla.paste(im, p, mask)


def rest(cx, cy, w, h, grad=None, sidor="lrtb", ljus=None):
    """Riven pappersrest med grå fiberstruktur."""
    w, h = int(max(w, 8)), int(max(h, 8))
    v = ljus or random.randint(196, 240)
    a = np.ones((h, w, 3)) * np.array([v, v, v - 3.0]) + rng.normal(0, 6, (h, w, 1))
    im = Image.fromarray(a.clip(0, 255).astype("uint8"))
    if min(w, h) > 90 and random.random() < .7:                        # spår av gammal text
        d = ImageDraw.Draw(im)
        brod(d, (14, 14, w - 14, h - 14), random.choice((13, 15, 18)), (170, 170, 174))
    lagg(im, cx, cy, random.uniform(-9, 9), riv(w, h, grad or min(w, h) * .32, sidor), .4)


# gamla rester: först stora ark, sedan hundratals småbitar längs kanterna av lapparna
for _ in range(70):
    rest(random.uniform(0, W2), random.uniform(0, H2), random.uniform(120, 460), random.uniform(90, 420))
for _ in range(16):                                                    # skivan syns igenom på några ställen
    w, h = random.randint(150, 420), random.randint(130, 340)
    im = tavla.crop((0, 0, 1, 1)).resize((w, h))
    im = Image.fromarray((np.ones((h, w, 3)) * np.array([60, 62, 71.0]) * (.95 + .1 * rng.random((h, w, 1)))).astype("uint8"))
    cx, cy = random.uniform(200, W2 - 200), random.uniform(150, H2 - 150)
    tavla.paste(im, (int(cx - w / 2), int(cy - h / 2)), riv(w, h, 60))
for _ in range(1100):
    s = random.choice((10, 14, 20, 30, 46))
    rest(random.uniform(0, W2), random.uniform(0, H2), s * random.uniform(.6, 2.2), s * random.uniform(.5, 1.6))


d = ImageDraw.Draw(tavla, "RGBA")
for _ in range(900):                                                   # gamla klamrar i skivan
    x, y, v = random.uniform(0, W2), random.uniform(0, H2), random.uniform(-.6, .6)
    d.line([x, y, x + 15 * math.cos(v), y + 15 * math.sin(v)], fill=(120, 112, 104, 200) if random.random() < .7 else (150, 86, 50, 200), width=3)


# ------------------------------------------------------------------ lapparna: funktion(im, d, w, h)
def L_yoga(im, d, w, h):
    foto(im, 0, (0, 0, w, h * .6))
    fit(d, (20, 40, w - 20, 110), "QIGONG", BA, VIT)
    fit(d, (20, 116, w - 20, 146), "I PARKEN VARJE MÅNDAG", BA, VIT)
    brod(d, (24, h * .64, w - 24, h - 20), 17, text="yoga")


def L_el(im, d, w, h):
    d.rectangle([14, 14, w - 15, h - 15], fill=(24, 62, 160))
    for i, (t, a, b) in enumerate((("Björnflods Elteknik", .08, .27), ("Elinstallation", .28, .50), ("Belysning, Datorstöd", .52, .64), ("i hela länet", .65, .76), ("0980-319 210", .77, .93))):
        fit(d, (28, h * a, w - 28, h * b), t, AB if i in (0, 1, 4) else AR, VIT)


def L_cafe(im, d, w, h):
    for y in range(h):
        t = y / h
        d.line([0, y, w, y], fill=(int(226 - 150 * t), int(78 - 40 * t), int(92 + 10 * t)))
    fit(d, (20, 24, w - 20, 100), "Café Hoppsan", GI, VIT)
    fit(d, (24, 108, w - 24, 132), "SOPPA, SMÖRGÅS", BA, VIT)
    fit(d, (24, 138, w - 24, 162), "OCH KAFFE ELLER TE", BA, VIT)
    r = int(w * .44)
    m = Image.new("L", (r, r), 0)
    ImageDraw.Draw(m).ellipse([0, 0, r - 1, r - 1], fill=255)
    k = Image.new("RGB", (r, r))
    foto(k, 1, (0, 0, r, r))
    im.paste(k, (10, int(h * .44)), m)
    for i, t in enumerate(("Församlings-", "hemmet", "Tisdagar", "11.45-13", "Välkommen!")):
        fit(d, (w * .52, h * .46 + i * 38, w - 14, h * .46 + 30 + i * 38), t, AR, VIT)


def kommun(rub, f, i, tid):
    def g(im, d, w, h):
        d.rectangle([0, 0, w, h], fill=f)
        foto(im, i, (0, 0, w, h * .43))
        fit(d, (22, h * .46, w - 22, h * .53), rub[0], TR, (18, 60, 60), "l", 52)
        if len(rub) > 1:
            fit(d, (22, h * .53, w - 22, h * .60), rub[1], TR, (18, 60, 60), "l", 52)
        fit(d, (22, h * .62, w - 22, h * .655), tid, AB, MORK, "l", 24)
        brod(d, (22, h * .675, w - 22, h * .87), 15, text=rub[0])
        ruta2d(d, 22, int(h * .88), int(w * .13))
        fit(d, (w * .5, h * .90, w - 20, h * .95), "Näsbro kommun", AB, MORK)
    return g


def L_dodsbo(im, d, w, h):
    for i, (t, fo) in enumerate((("Behöver ni hjälp", AB), ("med dödsbo?", AB), ("TÖMNINGSGRABBARNA", AR), ("KAN HJÄLPA DIG!", AB), ("RING IDAG FÖR ETT", AR), ("GRATIS HEMBESÖK", AR), ("0980-319 217", AR), ("0980-319 224", AR))):
        y = 40 + i * (h - 70) / 8
        fit(d, (22, y, w - 22, y + (44 if i > 5 else 32)), t, fo, MORK, "l")


def L_brev(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(226, 240, 246))
    brod(d, (20, 26, w * .48, h * .72), 17, (50, 56, 70), 0, "cour.ttf", text="brev")
    foto(im, 0, (w * .5, h * .2, w - 20, h - 24))
    ruta2d(d, 24, int(h * .74), 70)


def L_kor(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(244, 226, 170))
    d.rectangle([0, 0, w, h * .10], fill=(20, 20, 22))
    fit(d, (30, 14, w - 30, h * .085), "Näsbro Spelmanslag", GI, (240, 230, 200))
    fit(d, (24, h * .115, w - 24, h * .25), "LÅTAR FRÅN BYN", IM, (222, 104, 40))
    foto(im, 2, (0, h * .27, w, h * .74))
    d.rectangle([0, h * .74, w, h * .92], fill=(150, 196, 60))
    fit(d, (40, h * .76, w - 40, h * .84), "Vill du sjunga?", GI, (190, 40, 30))
    fit(d, (40, h * .86, w - 40, h * .90), "Vi övar på onsdagar i bygdegården", AR)
    d.rectangle([0, h * .92, w, h], fill=(20, 20, 22))
    fit(d, (60, h * .935, w - 60, h * .985), "0980-319 231", AB, (240, 230, 200))


def L_kort(im, d, w, h):
    d.rectangle([14, 14, 84, 84], fill=(26, 40, 74))
    fit(d, (18, 30, 80, 68), "FAS", AB, VIT)
    brod(d, (94, 16, w - 10, 90), 13, text="kort")
    d.rectangle([14, h * .5, w - 14, h - 16], outline=MORK, width=3)
    fit(d, (22, h * .55, w - 22, h * .72), "FOTVÅRD", AB)
    fit(d, (22, h * .76, w - 22, h * .90), "Torget 2", AR)


def L_bibl(im, d, w, h):
    for y in range(int(h * .54)):
        t = y / (h * .54)
        d.line([0, y, w, y], fill=(int(250 - 110 * t), int(150 - 110 * t), int(196 - 70 * t)))
    d.rectangle([0, h * .54, w, h], fill=(172, 220, 240))
    fit(d, (40, 26, w * .6, 62), "Biblioteket", TR, MORK, "l")
    for i, (u, v) in enumerate(((.22, .19), (.52, .17), (.80, .20), (.35, .39), (.67, .40))):        # böcker i cirklar
        r = w * .135
        x, y = u * w, v * h
        d.ellipse([x - r, y - r, x + r, y + r], fill=(246, 196, 214))
        c = ((190, 50, 50), (40, 90, 150), (60, 130, 80), (230, 150, 40), (110, 60, 130))[i]
        d.polygon([(x - r * .5, y - r * .62), (x + r * .45, y - r * .55), (x + r * .5, y + r * .62), (x - r * .45, y + r * .55)], fill=c)
        d.rectangle([x - r * .28, y - r * .34, x + r * .28, y - r * .10], fill=VIT)
        d.line([x - r * .5, y - r * .62, x - r * .45, y + r * .55], fill=VIT, width=5)
    fit(d, (34, h * .57, w - 34, h * .625), "Möt lokala författare", TR, MORK, "l")
    brod(d, (34, h * .65, w - 34, h * .79), 17, text="bibl")
    d.rounded_rectangle([w * .62, h * .81, w - 40, h * .93], 14, fill=(96, 20, 50))
    fit(d, (w * .65, h * .825, w - 56, h * .865), "Lördag 28 mars", AB, VIT)
    fit(d, (w * .65, h * .875, w - 56, h * .915), "13.00-15.00", AB, VIT)
    ruta2d(d, 40, int(h * .83), 92)


def L_bat(im, d, w, h):
    fit(d, (24, 20, w - 24, 62), "Rädda Näsbro", AB, (20, 70, 130))
    fit(d, (24, 66, w - 110, 106), "Båtsällskap!", AB, (20, 70, 130), "l")
    ruta2d(d, w - 92, 70, 70)
    brod(d, (24, 150, w - 24, h * .62), 16, text="bat")
    foto(im, 5, (14, h * .65, w - 14, h - 16))


def L_rosa(im, d, w, h):
    d.rectangle([0, 0, w * .55, h], fill=(232, 40, 92))
    d.arc([-w * .1, -h * .1, w * .6, h * .8], 0, 130, fill=VIT, width=12)
    fit(d, (14, 26, w * .52, 66), "KNAPPLISTAN", AB, VIT)
    fit(d, (14, 74, w * .52, 104), "100% BYAPOLITIK", AB, VIT)
    fit(d, (w * .58, 24, w - 10, 50), "Rösta på knappen", AB)
    brod(d, (w * .58, 64, w - 10, h - 60), 13, text="rosa")
    fit(d, (w * .60, h - 48, w - 14, h - 18), "KNAPPLISTAN", AB)


def L_rems(im, d, w, h):
    fit(d, (20, 20, w - 20, 66), "Barnvakt sökes", SE, (30, 50, 120))
    brod(d, (30, 90, w - 30, h * .52), 18, fo=SE, text="rems")
    n = 9
    for i in range(n):
        x = i * w / n
        if i in (1, 4, 5, 7):
            d.rectangle([x, h * .74, x + w / n, h], fill=(150, 152, 158))
        else:
            r = Image.new("RGB", (int(h * .24), int(w / n - 4)), VIT)
            fit(ImageDraw.Draw(r), (4, 6, r.width - 4, r.height - 6), "0980-319 238", AR)
            im.paste(r.rotate(90, expand=True), (int(x + 2), int(h * .75)))
        d.line([x, h * .74, x, h], fill=(120, 120, 124), width=2)


def L_pump(im, d, w, h):
    fit(d, (24, 20, w - 24, 80), "Luftvärme", BA, (120, 124, 140), "l")
    fit(d, (24, 84, w - 60, 110), "Varmt och skönt hela vintern", AR, (190, 90, 120), "l")
    d.ellipse([w * .55, h * .22, w * .82, h * .36], fill=(150, 152, 156))
    d.rounded_rectangle([w * .14, h * .30, w * .72, h * .42], 14, outline=(150, 152, 156), width=5)
    for i in range(6):
        y = h * .55 + i * 34
        fit(d, (24, y, w * .5, y + 20), f"Polar NV{25 + i * 7}", AR, MORK, "l")
        fit(d, (w * .54, y, w * .72, y + 20), f"{5 + i * .5:.1f} kW".replace(".", ","), AR, MORK, "l")
        fit(d, (w * .76, y, w - 20, y + 20), f"{16 + i * 2} 900:-", AB, MORK, "l")
    fit(d, (50, h - 62, w - 50, h - 24), "BYNS VVS", TR, (110, 114, 126))


def L_anhor(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(160, 220, 206))
    d.rectangle([26, 60, w - 26, h - 34], fill=VIT)
    d.rectangle([0, 0, w, 44], fill=(70, 34, 110))
    fit(d, (40, 78, w * .66, 116), "Samtalsgrupper", TR, (30, 120, 110), "l")
    fit(d, (40, 120, w * .6, 154), "för anhöriga", TR, (30, 120, 110), "l")
    r = 104
    m = Image.new("L", (r, r), 0)
    ImageDraw.Draw(m).ellipse([0, 0, r - 1, r - 1], fill=255)
    k = Image.new("RGB", (r, r))
    foto(k, 3, (0, 0, r, r))
    im.paste(k, (w - r - 34, 74), m)
    brod(d, (40, 196, w - 44, h * .62), 16, text="anhor")
    d.rectangle([40, h * .64, w - 44, h * .72], fill=(30, 130, 110))
    fit(d, (50, h * .655, w - 54, h * .705), "Näsbro kommun, vård och stöd", AB, VIT)
    brod(d, (40, h * .75, w - 44, h * .88), 16, text="anhor2")


def L_second(im, d, w, h):
    d.ellipse([20, 18, 62, 60], fill=(40, 120, 70))
    fit(d, (72, 24, w * .7, 54), "Hjälpande händer", AR, MORK, "l")
    for i, (t, fo) in enumerate((("Hjälpande händers", AB), ("Secondhandbutik", AB), ("Syrenvägen 5B", AB), ("Öppet lördagar kl. 10-14", AR), ("Kaffe med hembakat bröd", AR), ("", AR), ("Onsdagar kl. 13-15", AR), ("Stickcafé", AB), ("Pysselgrupp", AB), ("", AR), ("Torsdagar kl. 11-13", AR), ("Soppkök", AB), ("Butiken är öppen", AB))):
        y = 92 + i * (h - 120) / 13
        t and fit(d, (30, y, w - 30, y + 27), t, fo, (50, 34, 40))


def L_cykel(im, d, w, h):
    foto(im, 4, (w * .16, 10, w * .84, h * .30))
    fit(d, (24, h * .31, w - 24, h * .355), "I behov av cykelservice", AR)
    fit(d, (24, h * .365, w - 24, h * .405), "eller reparation?", AR)
    fit(d, (24, h * .43, w - 24, h * .485), "Näsbro Cykel & Såg", AB)
    brod(d, (40, h * .52, w - 40, h * .72), 17, text="cykel")
    ruta2d(d, w - 124, int(h * .78), 94)
    fit(d, (30, h * .80, w * .66, h * .86), "NÄSBRO", TR)
    fit(d, (30, h * .87, w * .66, h * .93), "CYKEL & SÅG", TR)


def L_forsk(im, d, w, h):
    d.polygon([(w * .4, 0), (w, 0), (w, h * .25)], fill=(110, 180, 224))
    d.polygon([(0, h), (0, h * .78), (w * .3, h)], fill=(244, 190, 150))
    fit(d, (20, 44, w - 20, 84), "ÄR NI NYFIKNA PÅ", BA)
    fit(d, (20, 92, w - 20, 132), "FÖRSKOLAN GRODDEN?", BA)
    d.ellipse([w * .27, h * .31, w * .73, h * .52 + 22], outline=(110, 180, 224), width=6)
    d.line([w * .5, h * .36, w * .5, h * .50], fill=(60, 130, 90), width=9)
    d.ellipse([w * .36, h * .36, w * .5, h * .42], fill=(90, 170, 110))
    d.ellipse([w * .5, h * .39, w * .64, h * .45], fill=(90, 170, 110))
    for i, t in enumerate(("TVEKA INTE ATT HÖRA AV", "ER SÅ VISAR VI GÄRNA", "VÅRA LOKALER OCH GER", "MER INFORMATION")):
        fit(d, (30, h * .62 + i * 46, w - 30, h * .62 + 32 + i * 46), t, BA)
    fit(d, (30, h - 56, w - 30, h - 26), "0980-319 245", AB, (40, 110, 160))


def L_forsk2(im, d, w, h):
    foto(im, 6, (0, 0, w, h * .47))
    d.ellipse([w * .30, h * .36, w * .70, h * .36 + w * .4], fill=VIT, outline=(110, 180, 224), width=6)
    fit(d, (w * .34, h * .44, w * .66, h * .50), "GRODDEN", BA, (60, 130, 90))
    fit(d, (30, h * .665, w - 30, h * .705), "NATUREN SOM KLASSRUM", BA)
    brod(d, (24, h * .73, w - 24, h * .93), 15, text="forsk2")


def L_flask(im, d, w, h):
    d.rectangle([14, 14, w - 14, h - 14], fill=(22, 110, 200))
    fit(d, (30, 30, w - 90, 62), "Workshop", GI, VIT, "l")
    fit(d, (30, 70, w - 30, 108), "Bygg ditt eget", GE, VIT, "l")
    fit(d, (30, 112, w - 30, 186), "flaskskepp", GE, VIT, "l")
    foto(im, 7, (w * .42, h * .32, w - 34, h * .55))
    brod(d, (32, h * .33, w * .38, h * .56), 14, VIT, text="flask1")
    brod(d, (32, h * .60, w - 40, h * .74), 16, VIT, text="flask2")
    d.pieslice([-w * .3, h * .76, w * .46, h * 1.2], 180, 360, fill=VIT)
    d.rectangle([0, h - 14, w, h], fill=VIT)
    d.rectangle([0, 0, 14, h], fill=VIT)
    fit(d, (24, h * .84, w * .36, h * .92), "SNB", AB, (22, 110, 200))
    fit(d, (w * .5, h * .78, w - 34, h * .84), "VÄLKOMMEN!", GE, VIT)


def L_bostad(im, d, w, h):
    fit(d, (30, 40, w - 30, 66), "Behov av mindre boende?", GE)
    fit(d, (30, 72, w - 30, 98), "Tvåa med balkong uthyres", GE)
    brod(d, (34, 124, w - 34, h * .40), 15, text="bostad")
    for i in range(4):
        foto(im, 8 if i in (0, 3) else (3 if i == 1 else 0), (w * (.17 + .35 * (i % 2)), h * (.45 + .19 * (i // 2)), w * (.49 + .35 * (i % 2)), h * (.62 + .19 * (i // 2))))
    fit(d, (30, h - 66, w * .6, h - 40), "Ring Gunnel 0980-319 252", AR, MORK, "l")


def L_teater(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(24, 24, 28))
    fit(d, (16, 40, w - 16, 84), "TEATER FÖR DIG", BA, VIT)
    brod(d, (22, 104, w - 22, h * .72), 14, (200, 200, 204), text="teater")
    ruta2d(d, w // 2 - 32, int(h * .72), 60)


def L_tvatt(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(178, 214, 178))
    fit(d, (12, 16, w - 12, 50), "MATTVÄTT PÅ PLATS", AB)
    fit(d, (12, 58, w - 12, 90), "Vi hämtar och lämnar", AR)
    fit(d, (12, 98, w - 12, 134), "0980-319 259", AB)


# (ritare, ruta i ägarens bild, vridning, solblekning, rivna sidor, rivdjup)
LAPP = [
    (L_pump, (1280, 560, 1435, 770), 1.0, .30, "", 0), (L_yoga, (378, 332, 534, 575), -1.2, .62, "rb", 60), (L_tvatt, (990, 520, 1057, 570), -3, .25, "", 0),
    (L_el, (548, 341, 695, 449), .8, .05, "", 0), (L_cafe, (565, 458, 668, 603), -.6, .04, "", 0), (L_brev, (880, 370, 1095, 515), -1.0, .10, "", 0),
    (L_kort, (1293, 362, 1355, 440), .5, .10, "", 0), (L_bibl, (1367, 322, 1582, 622), -.4, 0, "", 0), (L_kor, (1099, 345, 1252, 600), .5, .03, "", 0),
    (L_rems, (1103, 602, 1262, 765), 1.2, .10, "", 0), (L_bat, (388, 580, 525, 775), .7, .10, "", 0), (L_dodsbo, (835, 495, 970, 700), 1.2, .02, "", 0),
    (kommun(("Digital", "samtalsgrupp"), (150, 218, 190), 0, "Onsdagar 17.00-18.30"), (685, 490, 835, 697), -.8, .02, "", 0),
    (kommun(("Café Livsglädje",), (150, 222, 206), 3, "Fredagar 9.30-11.00"), (948, 606, 1095, 820), .6, .02, "", 0),
    (L_rosa, (722, 708, 865, 815), .8, .05, "", 0), (L_teater, (575, 1000, 672, 1115), .6, .05, "", 0), (L_anhor, (393, 808, 545, 1017), -1.0, .03, "", 0),
    (L_second, (553, 803, 705, 1015), .6, .02, "", 0), (L_cykel, (697, 876, 845, 1087), .3, 0, "", 0), (L_forsk, (845, 857, 985, 1065), .8, .02, "", 0),
    (L_forsk2, (985, 855, 1127, 1065), -.6, .02, "", 0), (kommun(("Livsglädje",), (150, 222, 206), 1, "Onsdagar 10.00-11.00"), (1125, 872, 1275, 1087), -.4, 0, "", 0),
    (L_flask, (1275, 877, 1422, 1087), -.4, 0, "", 0), (L_bostad, (1430, 878, 1582, 1115), .8, .02, "", 0)]
P = lambda x, y: ((x - X0) * K, (y - Y0) * K)
for i, (f, (a, b, c, e), vr, blek, sidor, djup) in enumerate(LAPP):
    w, h = int((c - a) * K), int((e - b) * K)
    cx, cy = P((a + c) / 2, (b + e) / 2)
    im = Image.new("RGB", (w, h), VIT)
    f(im, ImageDraw.Draw(im), w, h)
    lagg(im, cx, cy, vr, riv(w, h, djup, sidor) if djup else None, .6, blek)
    d = ImageDraw.Draw(tavla)
    for sx in (-1, 1):                                                 # häftklamrar
        x, y = cx + sx * (w / 2 - 34), cy - h / 2 + 18
        d.line([x - 11, y + 1, x + 11, y - 1], fill=(170, 172, 176), width=4)
    if i % 3 == 0:                                                     # små rester ovanpå
        for _ in range(6):
            rest(cx + random.choice((-1, 1)) * w / 2 * random.uniform(.92, 1.08), cy + random.uniform(-.5, .5) * h, random.uniform(16, 60), random.uniform(10, 36))
for a, b, c, e in ((1436, 640, 1592, 860), (1236, 790, 1398, 868), (880, 715, 945, 785), (866, 798, 926, 842), (1290, 455, 1322, 556)):   # stora rivna ark
    cx, cy = P((a + c) / 2, (b + e) / 2)
    rest(cx, cy, (c - a) * K, (e - b) * K, 70, "lrb", 232)
d = ImageDraw.Draw(tavla, "RGBA")
for _ in range(26):                                                    # rost och regnränder
    x, y, n = random.uniform(0, W2), random.uniform(H2 * .3, H2 * .9), random.randint(60, 260)
    for k in range(n):
        d.line([x, y + k, x + 5, y + k], fill=(120, 78, 48, int(60 * (1 - k / n))))

# ------------------------------------------------------------------ skylten
HW, HT = BW * SS, HH * SS
v = np.asarray(Image.fromarray((rng.random((9, 60)) * 255).astype("uint8")).resize((HW, HT), Image.BICUBIC), float)[..., None] / 255
sky = Image.fromarray((np.array([206, 205, 200.0]) * (.90 + .12 * v)).clip(0, 255).astype("uint8"))
m = Image.new("L", (HW, HT), 0)
fit(ImageDraw.Draw(m), ((688 - X0) * K, HT - 262, (1305 - X0) * K, HT - 34), "ANSLAGSTAVLA", AR, 255, maxs=420)
n = np.asarray(Image.fromarray((rng.random((HT // 16, HW // 16)) * 255).astype("uint8")).resize((HW, HT), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)), float)
bort = Image.fromarray(np.where(n > 176, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1))
hel = Image.new("L", (HW, HT), 255)                                    # bara N, S och G är hårt slitna, resten nästan hela
hd = ImageDraw.Draw(hel)
for a, b in ((740, 860), (945, 1010)):
    hd.rectangle([(a - X0) * K, 0, (b - X0) * K, HT], fill=0)
bort = ImageChops.lighter(bort, hel)
sky.paste((24, 24, 26), (0, 0), ImageChops.multiply(m, bort))
board, tavla = tavla, sky                                              # lagg() ritar nu på skylten


def S_elek(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(70, 68, 62))
    for i, t in enumerate(("ELEKTRIKER", "som kommer snabbt", "hem till dig", "0980-319 210")):
        fit(d, (14, 10 + i * (h - 16) / 4, w - 14, 4 + (i + 1) * (h - 16) / 4 - 4), t, AB if i in (0, 3) else AR, (232, 226, 206))


def S_bla(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(52, 146, 200))
    for i, t in enumerate(("Björnflods Elteknik", "Elinstallation", "och datorstöd", "i hela länet", "0980-319 210")):
        fit(d, (10, 6 + i * (h - 10) / 5, w - 10, (i + 1) * (h - 10) / 5), t, AB if i in (0, 1, 4) else AR, VIT)


def S_tak(im, d, w, h):
    d.rectangle([4, 4, w - 5, h - 5], outline=MORK, width=4)
    fit(d, (12, 8, w - 12, h * .5), "NÄSBRO TAK", AB)
    fit(d, (12, h * .55, w - 12, h - 10), "& PLÅT", AB)


for f, (a, b, c, e), vr in ((S_elek, (447, 200, 553, 282), 0), (S_bla, (1295, 156, 1403, 240), -1.5), (S_tak, (637, 178, 706, 208), 1)):
    w, h = int((c - a) * K), int((e - b) * K)
    im = Image.new("RGB", (w, h), VIT)
    f(im, ImageDraw.Draw(im), w, h)
    lagg(im, ((a + c) / 2 - X0) * K, HT - (286 - (b + e) / 2) * K, vr, None, .35, .05)
rest((1465 - X0) * K, HT - 56 * K, 104 * K, 92 * K, 60, ljus=212)
rest((928 - X0) * K, HT - 88 * K, 36 * K, 20 * K)
rest((1355 - X0) * K, HT - 38 * K, 100 * K, 12 * K, ljus=190)
for _ in range(26):
    rest(random.uniform(200, HW - 200), HT - random.uniform(10, 360), random.uniform(10, 50), random.uniform(8, 30))
d = ImageDraw.Draw(sky)
x, y = (598 - X0) * K, HT - 22 * K
d.ellipse([x - 58, y - 58, x + 58, y + 58], fill=(52, 34, 50))
fit(d, (x - 44, y - 30, x + 44, y - 6), "Mobil", AB, VIT)
fit(d, (x - 44, y + 2, x + 44, y + 26), "& Service", AB, VIT)

ut = Image.new("RGB", (S, S), (62, 64, 73))
ut.paste(board.resize((BW, BH), Image.LANCZOS), (0, 0))
ut.paste(sky.resize((BW, HH), Image.LANCZOS), (0, BH + 8))
rgba = ut.convert("RGBA")
rgba.putalpha(Image.new("L", (S, S), 165))
rgba.save(OUT / "SO_Smaobjekt_TavlaSliten_BCR.tif", compression=None)
ut.save(HERE / "kalla/tavla_kontroll.png")
uv = lambda y0, y1: [1 / S, 1 - (y1 - 1) / S, 1 - 1 / S, 1 - (y0 + 1) / S]
(HERE / "tavla.json").write_text(json.dumps({"tavla": uv(0, BH), "skylt": uv(BH + 8, BH + 8 + HH)}, indent=1), encoding="utf-8")
print("TAVLA OK")

# ================================================================== LANDSBYGDSTAVLAN (ägarens tredje bild): inramad affisch till vänster, tjocka papperslager till höger
random.seed(23)
sheet = Image.open(HERE / "kalla/lappar2_nb3.png").convert("RGB")
q = sheet.width / 2
FOTO += [sheet.crop([int(v) for v in (i % 2 * q + q * .06, i // 2 * q + q * .06, i % 2 * q + q * .94, i // 2 * q + q * .94)]) for i in range(4)]    # 9 band, 10 jul, 11 lastbil, 12 vildsvin


def duk(w, h, farg):
    a = np.ones((h // 8, w // 8, 3)) * np.array(farg, float) * (1 + (rng.random((h // 8, w // 8, 1)) - .5) * .25)
    return Image.fromarray(a.clip(0, 255).astype("uint8")).resize((w, h), Image.BICUBIC)


def enkel(bg, fg, rader, f=None, fr=(0, 0), brodtext=None, fo=AB):
    """Affisch av rader (text, överkant, underkant) i andelar, ev. foto i höjdled fr och brödtext i höjdled brodtext."""
    def g(im, d, w, h):
        d.rectangle([0, 0, w, h], fill=bg)
        if f is not None:
            foto(im, f, (0, h * fr[0], w, h * fr[1]))
        for r in rader:
            fit(d, (w * .05, h * r[1], w * .95, h * r[2]), r[0], r[3] if len(r) > 3 else fo, r[4] if len(r) > 4 else fg)
        if brodtext:
            brod(d, (w * .07, h * brodtext[0], w * .93, h * brodtext[1]), 16, fg, text=rader[0][0])
    return g


def G_oval(im, d, w, h):
    for i, (c, x) in enumerate((((60, 160, 80), .1), ((50, 130, 200), .4), ((60, 160, 80), .15))):
        y = h * (.08 + i * .30)
        d.ellipse([w * x, y, w * (x + .5), y + h * .11], fill=c)
        fit(d, (w * (x + .06), y + h * .025, w * (x + .44), y + h * .085), ("Fiberstämma", "Ny väg?", "Sopkort")[i], AB, VIT)
        brod(d, (w * .08, y + h * .13, w * .92, y + h * .27), 14, text=("Fiberstämma", "Ny väg?", "Sopkort")[i])


def G_hand(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(236, 238, 242))
    for i, t in enumerate(("MIDSOMMAR", "VID BYSTUGAN", "", "Kl 13 klär vi stången", "Folkdans från Näsbro", "Dans med och för barnen", "Fika  Glass  Lotteri", "Ta med filt!", "", "VÄLKOMMEN!")):
        t and fit(d, (w * .07, h * (.04 + i * .094), w * .93, h * (.115 + i * .094)), t, SE, (60, 110, 190), "c", 74)


def G_program(im, d, w, h):
    fit(d, (30, 90, w - 30, 126), "Höstmarknad i Näsbro", AB)
    fit(d, (30, 134, w - 30, 162), "Lördag 28 oktober kl. 10-15", AR)
    foto(im, 11, (w * .3, 14, w * .7, 84))
    for i, t in enumerate(("Marknaden öppnar", "Hästskjuts från skolan", "Barnens fiskdamm", "Dragspel på logen", "Prova tova ull", "Korv och kolbullar", "Auktion på hembakt", "Skogens dag för barn", "Prisutdelning", "Vi städar ihop")):
        y = 190 + i * (h - 240) / 10
        fit(d, (30, y, w * .24, y + 24), f"{10 + i // 2}.{'00' if i % 2 == 0 else '30'}", AB, MORK, "l")
        fit(d, (w * .28, y, w - 24, y + 24), t, AR, MORK, "l")


def G_svin(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(246, 214, 40))
    foto(im, 12, (12, 12, w - 12, h * .42))
    fit(d, (20, h * .46, w - 20, h * .58), "VILTKVÄLL", IM)
    fit(d, (20, h * .61, w - 20, h * .69), "Jaktlaget bjuder", AB)
    brod(d, (24, h * .73, w - 24, h * .94), 15, MORK, text="svin")


def G_foton(im, d, w, h):
    brod(d, (30, 24, w - 30, h * .34), 16, text="foton")
    foto(im, 5, (30, h * .38, w * .5, h * .66))
    d.rectangle([w * .55, h * .36, w - 30, h * .68], fill=(150, 206, 130))
    brod(d, (w * .58, h * .39, w - 44, h * .66), 14, text="foton2")
    brod(d, (30, h * .73, w - 30, h * .95), 16, text="foton3")


W2, H2 = 4096, 2406
tavla = duk(W2, H2, (38, 32, 28))
K, X0, Y0 = 4096 / 800, 462, 180
P = lambda x, y: ((x - X0) * K, (y - Y0) * K)
FARG = ((240, 150, 90), (40, 40, 46), (90, 170, 210), (150, 200, 130), (200, 60, 60), (246, 214, 60), (120, 90, 60))
for _ in range(190):                                                   # decennier av papper: täcker nästan allt utom underkanten
    rest(random.uniform(20, W2 - 60), random.uniform(60, H2 - 330), random.uniform(320, 760), random.uniform(260, 620), 60, ljus=random.randint(206, 244))
for _ in range(70):                                                    # färgade rester som sticker fram
    w, h = random.randint(90, 420), random.randint(70, 330)
    im = Image.new("RGB", (w, h), random.choice(FARG))
    if random.random() < .5:
        fit(ImageDraw.Draw(im), (6, 6, w - 6, h - 6), random.choice(("DANS", "30 JUNI", "ROCK", "LOTTERI", "FEST", "LÖRDAG", "BINGO", "KL 19")), IM, random.choice((VIT, MORK)))
    lagg(im, random.uniform(100, W2 - 100), random.uniform(80, H2 - 420), random.uniform(-7, 7), riv(w, h, min(w, h) * .3), .4, .15)
for _ in range(60):
    rest(random.uniform(0, W2), random.uniform(60, H2 - 260), random.uniform(120, 420), random.uniform(80, 360))
LAND = [
    (enkel((236, 238, 200), MORK, (("ROCK'N'ROLL", .03, .20, IM), ("logdans", .20, .30, GI), ("Göte & Taggarna", .42, .56), ("Hanks Trio", .60, .74), ("Tommy Lind", .78, .93, SE))), (468, 235, 572, 332), -1, .15, "b", 40),
    (enkel((240, 156, 96), MORK, (("BINGO", .04, .30, IM), ("I PARKEN", .32, .46, IM), ("30 JUNI", .50, .66, IM)), brodtext=(.72, .94)), (610, 203, 697, 312), 1, .1, "rl", 50),
    (enkel((60, 160, 90), VIT, (("LOPPIS", .05, .25, IM),), brodtext=(.35, .9)), (588, 240, 632, 338), -2, .15, "lb", 40),
    (enkel(VIT, (30, 130, 190), (("LOG", .04, .34, IM), ("DANS", .36, .66, IM), ("i Näsbro", .70, .84, GI), ("lördag 20-01", .87, .96))), (468, 392, 546, 512), -.5, .12, "r", 40),
    (enkel(VIT, MORK, (("GÄSTANDE SLÖJDARE", .06, .24), ("+ SE HUR MAN SMIDER", .28, .44), ("+ HEMBYGDSMUSEUM", .48, .64), ("+ SLIPA DIN KNIV", .68, .84))), (512, 338, 598, 392), .8, .1, "", 0),
    (enkel(VIT, MORK, (("lastbilsträffen", .04, .24, IM), ("Näsbro grustag 5 augusti", .26, .38)), 11, (.42, 1)), (468, 516, 586, 588), .4, .15, "b", 30),
    (G_oval, (545, 395, 627, 512), 1.0, .08, "", 0),
    (enkel((34, 34, 40), VIT, (("HÖSTROCK", .04, .20, IM), ("SVARTA GRANEN", .24, .36, BA), ("VRÅL", .40, .52, IM), ("MOSSE", .56, .68, IM)), brodtext=(.74, .94)), (843, 238, 895, 372), 1.5, .1, "rb", 40),
    (enkel((34, 34, 40), VIT, (("KNEKTARNA", .05, .22, IM), ("Folkets park", .26, .38, GI)), 9, (.44, .84)), (843, 410, 890, 538), -.8, .08, "", 0),
    (enkel((70, 150, 200), VIT, (("SIMSKOLA", .05, .22), ("vid Storbadet", .26, .38, GI)), 5, (.44, .8)), (893, 248, 935, 350), 1, .15, "b", 40),
    (enkel(VIT, MORK, (("Höst på Bystugan", .03, .13, GE),), 0, (.40, .72), (.16, .37)), (945, 230, 1032, 382), -.8, .06, "", 0),
    (enkel((30, 30, 34), VIT, (("DANSKVÄLLAR", .12, .50, IM), ("hela hösten i Folkets park", .58, .86, AR))), (1058, 232, 1148, 284), 0, .08, "", 0),
    (enkel((206, 70, 64), VIT, (("JULMARKNAD", .08, .36, IM), ("vid kyrkan", .42, .60, GI), ("3 december", .66, .88))), (1152, 214, 1238, 290), 1.2, .2, "rb", 40),
    (enkel(VIT, MORK, (("Hus uthyres", .04, .16, GE),), 8, (.42, .84), (.20, .40)), (1066, 286, 1146, 376), .6, .06, "", 0),
    (G_foton, (916, 400, 1030, 545), .4, .04, "", 0),
    (enkel(VIT, MORK, (("Skogsvandring", .84, .95, TR),), 0, (0, .8)), (1080, 378, 1137, 512), -.8, .28, "", 0),
    (G_program, (1130, 405, 1242, 598), .8, .02, "", 0),
    (enkel(VIT, MORK, (("Strandgården", .80, .94, GI),), 3, (0, .42), (.48, .78)), (1055, 510, 1127, 618), 1, .06, "", 0),
    (G_hand, (650, 385, 765, 578), -1.0, .10, "", 0),
    (enkel(VIT, MORK, (("Båt säljes", .05, .18), ("TA EN LAPP", .74, .92, IM, (220, 90, 130))), 5, (.22, .55), (.58, .72)), (765, 415, 838, 545), .8, .06, "", 0),
    (enkel((250, 214, 62), (40, 30, 20), (("AUKTION", .05, .19), ("NÄSBRO", .21, .34), ("Logvägen 11", .36, .42, AR), ("SÖNDAG 19 nov.", .45, .55), ("Kl. 11.00", .57, .66), ("Visning från kl. 10.00", .69, .745, AR), ("Välkommen!", .78, .88, "arialbi.ttf"), ("SKOGSBYNS AUKTIONER", .91, .97, GE))), (725, 250, 841, 415), .8, 0, "", 0),
    (G_svin, (1150, 291, 1226, 405), 1.2, 0, "", 0),
]
for i, (f, (a, b, c, e), vr, blek, sidor, djup) in enumerate(LAND):
    w, h = int((c - a) * K), int((e - b) * K)
    cx, cy = P((a + c) / 2, (b + e) / 2)
    im = Image.new("RGB", (w, h), VIT)
    f(im, ImageDraw.Draw(im), w, h)
    lagg(im, cx, cy, vr, riv(w, h, djup, sidor) if djup else None, .55, blek)
    d = ImageDraw.Draw(tavla)
    for sx in (-1, 1):
        x, y = cx + sx * (w / 2 - 30), cy - h / 2 + 18
        d.line([x - 12, y + 1, x + 12, y - 1], fill=(120, 122, 126), width=5)
    for _ in range(3):
        rest(cx + random.choice((-1, 1)) * w / 2 * random.uniform(.94, 1.1), cy + random.uniform(-.5, .5) * h, random.uniform(24, 90), random.uniform(16, 70))
for _ in range(9):                                                     # kladdigt papper längs underkanten
    rest(random.uniform(100, W2 - 300), H2 - random.uniform(330, 390), random.uniform(260, 700), random.uniform(90, 200), 70, "rbl", 236)
for _ in range(240):
    rest(random.uniform(0, W2), random.uniform(0, H2), random.uniform(10, 50), random.uniform(8, 36))
hoger = tavla

# affischskåpet: konsertaffisch i botten, blad ovanpå
tavla = Image.new("RGB", (1080, 1606), (226, 224, 220))
K, X0, Y0 = 1080 / 257, 185, 185
d = ImageDraw.Draw(tavla)
foto(tavla, 9, (0, 0, 1080, 1390))
for y in range(330):
    d.line([0, y, 1080, y], fill=(150 + y // 8, 170 + y // 10, 214))
fit(d, (440, 30, 1050, 210), "Flamingos", GI, (222, 60, 60))
fit(d, (30, 1410, 700, 1560), "ÖN NÄSBRO", SE, (20, 20, 24), "l")
fit(d, (730, 1400, 1050, 1480), "TIS 1/8", SE, (20, 20, 24))
fit(d, (760, 1500, 1050, 1590), "20-02", SE, (20, 20, 24))


def J_konsert(im, d, w, h):
    d.rectangle([0, 0, w, h * .82], fill=(66, 84, 150))
    fit(d, (20, 200, w - 20, 270), "LYDNAD", BA, VIT)
    r = w * .30
    d.ellipse([w * .5 - r, h * .44, w * .5 + r, h * .44 + 2 * r], fill=(250, 210, 40), outline=(210, 40, 40), width=24)
    d.line([w * .5 - r * .7, h * .44 + r * .3, w * .5 + r * .7, h * .44 + r * 1.7], fill=(210, 40, 40), width=22)
    fit(d, (20, h * .85, w - 20, h * .91), "Musikhuset, Näsbro", AR)
    fit(d, (20, h * .92, w - 20, h * .98), "Lördag 11 november 17.00", AR)


def J_meny(im, d, w, h):
    fit(d, (w * .3, 30, w - 24, 80), "Restaurang", AR)
    fit(d, (w * .3, 84, w - 24, 134), "Strandladan", AR)
    for i, t in enumerate(("Fredag kl. 17-19", "Räkafton 129:-", "", "Lördag kl. 12-17", "Dagens fisk 95:-", "", "Söndag kl. 12-17", "Söndagsstek 110:-")):
        t and fit(d, (w * .1, 160 + i * 40, w * .9, 192 + i * 40), t, AB if i % 3 == 0 else AR)
    fit(d, (w * .2, h - 130, w * .8, h - 70), "Strandladan", GI, (30, 130, 110))


def J_jul(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(110, 200, 236))
    foto(im, 10, (0, 0, w, h * .42))
    fit(d, (30, 16, w - 30, 74), "Sånger till jul", GI, VIT)
    d.rectangle([18, h * .45, w - 18, h * .78], fill=VIT)
    fit(d, (30, h * .47, w - 30, h * .53), "ÅRETS JULBORD & SHOW", BA)
    fit(d, (30, h * .55, w - 30, h * .60), "13, 14, 15, 20 december", AR)
    d.rectangle([50, h * .64, w - 50, h * .75], outline=MORK, width=3)
    fit(d, (60, h * .655, w - 60, h * .735), "ENDAST 395:-", BA)
    fit(d, (20, h * .82, w - 20, h * .96), "Strandladan", GI, (20, 90, 80))


P = lambda x, y: ((x - X0) * K, (y - Y0) * K)
for f, (a, b, c, e), vr, sidor in ((J_konsert, (328, 262, 441, 430), 0, ""), (J_meny, (188, 205, 284, 366), 2, "lt"), (J_jul, (284, 206, 396, 368), .4, "")):
    w, h = int((c - a) * K), int((e - b) * K)
    im = Image.new("RGB", (w, h), VIT)
    f(im, ImageDraw.Draw(im), w, h)
    lagg(im, *P((a + c) / 2, (b + e) / 2), vr, riv(w, h, 50, sidor) if sidor else None, .5, .03)
skap = tavla

ut = Image.new("RGB", (S, S), (38, 32, 28))
ut.paste(hoger.resize((2048, 1203), Image.LANCZOS), (0, 0))
ut.paste(skap.resize((540, 803), Image.LANCZOS), (0, 1211))
im = Image.new("RGB", (400, 640), (232, 236, 238))                     # två plastfickor som hänger utanför kanten
d = ImageDraw.Draw(im)
foto(im, 5, (40, 180, 360, 460))
fit(d, (40, 60, 360, 130), "Bryggan stängd", AB)
brod(d, (40, 480, 360, 624), 18, text="ficka")
ut.paste(im.resize((200, 320), Image.LANCZOS), (560, 1220))
im = Image.new("RGB", (560, 640), (196, 216, 222))
d = ImageDraw.Draw(im)
foto(im, 3, (40, 40, 520, 600))
im = Image.blend(im, Image.new("RGB", im.size, (206, 226, 230)), .55)
ut.paste(im.resize((280, 320), Image.LANCZOS), (780, 1220))
rgba = ut.convert("RGBA")
rgba.putalpha(Image.new("L", (S, S), 170))
rgba.save(OUT / "SO_Smaobjekt_TavlaLand_BCR.tif", compression=None)
ut.save(HERE / "kalla/tavla_land_kontroll.png")
J = json.loads((HERE / "tavla.json").read_text(encoding="utf-8"))
r4 = lambda x, y, w, h: [(x + 1) / S, 1 - (y + h - 1) / S, (x + w - 1) / S, 1 - (y + 1) / S]
J |= {"land": r4(0, 0, 2048, 1203), "skap": r4(0, 1211, 540, 803), "ficka0": r4(560, 1220, 200, 320), "ficka1": r4(780, 1220, 280, 320)}
(HERE / "tavla.json").write_text(json.dumps(J, indent=1), encoding="utf-8")
print("TAVLA LAND OK")
