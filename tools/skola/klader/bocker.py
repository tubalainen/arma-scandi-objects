r"""Bokatlasen: ryggar med titel, band och hylletikett, läroboksomslag, häften och bladkanter.
    python tools\skola\klader\bocker.py <utmapp>      -> bok_{farg,hojd,matt}.png (2048) och bok.json med rutorna (0-1, v uppåt)
Titlar och författare är påhittade; signum på etiketterna följer det svenska SAB-systemet."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter
S, PM = 2048, 1380                                                                               # pixlar, pixlar per meter för ryggarna
rnd = np.random.default_rng(5); FT = "C:/Windows/Fonts/"
F = lambda n, s: ImageFont.truetype(FT + n, max(6, int(s)))                                       # noqa: E731
TYP = ["georgia.ttf", "georgiab.ttf", "arialbd.ttf", "arial.ttf", "times.ttf", "timesbd.ttf", "verdanab.ttf", "calibrib.ttf", "GARABD.TTF", "pala.ttf", "framd.ttf", "trebucbd.ttf"]; TYP = [t for t in TYP if Path(FT + t).exists()]
# urblekta klot- och papperspärmar: många bruna, grå, blågrå och benvita, få starka
KLOT = [(94, 52, 46), (58, 66, 80), (62, 74, 60), (112, 96, 74), (134, 122, 102), (74, 70, 68), (152, 142, 122), (44, 50, 62), (104, 72, 50), (86, 94, 98), (122, 58, 48), (68, 84, 92), (142, 116, 72), (164, 156, 140), (52, 60, 52), (96, 84, 92), (176, 168, 150), (118, 112, 104), (78, 60, 50), (128, 94, 62)]
BOK = """Nordens fåglar|E. Lind;Sveriges historia|K. Åkerman;Skogens träd|B. Holm;Svensk ordlista|;Atlas över Norden|;Vikingarnas värld|S. Ekdahl;Havets djur|M. Norén;Väder och klimat|T. Sand;Människokroppen|;Fysikens grunder|H. Wikner;Sagor från norr|;Resan till månen|P. Öberg;Vintern på ön|A. Lundin;Den gömda dalen|R. Fors;Båtbyggarens son|L. Hed;Mossa och lavar|;Kemi i vardagen|G. Ståhl;Det gamla Rom|;Europas länder|;Insekter|O. Brandt;Lilla kokboken|;Snickra själv|;Musikens historia|I. Dahl;Stjärnhimlen|;Bergen brinner|E. Sundh;Tystnaden|M. Falk;Ett år i skogen|;Fotboll för alla|;Hästar|;Uppfinnare|N. Grahn;Kusten|T. Westman;Dikter i urval|;Samer förr och nu|;Medeltiden|K. Åkerman;Flickan i fyren|A. Lundin;Bondens år|;Sju dagar i maj|J. Rask;Norrsken|L. Hed;Geologi|;Svenska växter|B. Holm;Hundens bok|;Engelsk ordbok|;Tysk ordbok|;Isfiskaren|R. Fors;Stormvarning|P. Öberg;Broar och hus|;Gamla lekar|;Vargen kommer|S. Ek""".split(";")
SIG = "Hc Uf K Oa Ge Pb Hcf Ub N Ij Qc Y Cm Gu Fd".split()


def brus(h, w, g, fro=None):
    q = gaussian_filter(rnd.normal(size=(h, w)), g, mode="wrap"); return q / q.std()


def text(d, xy, t, f, farg, w): d.text((xy[0] - d.textlength(t, font=f) / 2, xy[1]), t, font=f, fill=farg)


def rygg(i, w, h):
    """En bokrygg, w x h pixlar. Titeln löper nedifrån och upp eller tvärs, som på svenska böcker."""
    X = 3; W, H = w * X, h * X; bas = np.array(KLOT[int(rnd.integers(len(KLOT)))]) * rnd.uniform(.88, 1.1); im = Image.new("RGB", (W, H), tuple(int(q) for q in bas.clip(0, 235))); d = ImageDraw.Draw(im); ljus = bas.mean() > 105; fg = tuple(int(q) for q in ((np.array((40, 36, 34)) if ljus else np.array([(196, 172, 116), (206, 200, 186), (184, 160, 110)][i % 3])) * rnd.uniform(.9, 1.05)))
    typ = i % 6; titel, _, forf = BOK[i % len(BOK)].partition("|")
    if typ in (0, 3):
        for y in (.06, .075, .90, .885): d.rectangle([0, H * y, W, H * y + X * 1.2], fill=fg)
    if typ == 1: b = KLOT[int(rnd.integers(len(KLOT)))]; d.rectangle([0, H * .10, W, H * .52], fill=tuple(int(q * .8) for q in b)); fg = (214, 206, 188); d.rectangle([0, H * .52, W, H], fill=tuple(int(q * .52) for q in bas)) if ljus else None
    if typ == 4: d.rectangle([0, 0, W, H * .16], fill=tuple(int(q * .72) for q in bas)); d.rectangle([0, H * .80, W, H], fill=tuple(int(q * .72) for q in bas))
    if typ == 5:
        for y in np.linspace(.08, .92, 6): d.rectangle([0, H * y - X, W, H * y + X * 2], fill=tuple(int(q * .7) for q in bas)); d.rectangle([0, H * y + X * 2, W, H * y + X * 2.7], fill=fg)
    r = Image.new("RGBA", (int(H * .66), W), (0, 0, 0, 0)); q = ImageDraw.Draw(r); s = W * (.62 if w > 36 else .66)
    while True:
        f = F(TYP[(i * 5) % len(TYP)], s); lb = q.textlength(titel, font=f); ff = F(TYP[(i * 5) % len(TYP)], s * .66); la = q.textlength(forf, font=ff) if forf else 0
        if lb + la + s < r.width: break
        s *= .93
    q.text((0, (W - s * 1.25) / 2), titel, font=f, fill=fg)
    if forf: q.text((r.width - la, (W - s * .66 * 1.25) / 2), forf, font=ff, fill=fg)
    r = r.rotate(90, expand=True); im.paste(r, (0, int(H * .13)), r)
    if rnd.random() < .72:                                                                        # bibliotekets etikett
        y = int(H * .845); e = int(W * 1.); d.rectangle([W * .06, y, W * .94, y + H * .085], fill=(206, 200, 184)); f = F("arialbd.ttf", min(W * .36, H * .04)); text(d, (W / 2, y + H * .008), SIG[i % len(SIG)], f, (40, 40, 42), W); f = F("arial.ttf", min(W * .30, H * .032)); text(d, (W / 2, y + H * .044), (forf.split()[-1] if forf else titel)[:3], f, (50, 50, 52), W)
    a = np.asarray(im.resize((w, h), Image.LANCZOS), float); hd = np.zeros((h, w)); x = np.linspace(-1, 1, w)[None, :]; y = np.linspace(0, 1, h)[:, None]
    a *= (1 + .05 * brus(h, w, .7) + .05 * brus(h, w, 6))[..., None]; kant = np.exp(-(1 - np.abs(x)) / .10) + np.exp(-y / .012) + np.exp(-(1 - y) / .012); n = np.clip(kant * (.6 + .5 * brus(h, w, 2.2)), 0, 1) * .55; a = a * (1 - n[..., None]) + (a * .4 + np.array((172, 160, 140)) * .6) * n[..., None]; a *= (1 - .10 * np.exp(-((x + rnd.uniform(-.4, .4)) / .12) ** 2) * (brus(h, w, 5) > .2))[..., None]; hd += .45 * brus(h, w, .8) - n * 1.2
    blek = rnd.uniform(0, .22); g = a.mean(-1, keepdims=True); a = a * (1 - blek) + (g * .7 + 60) * blek; return a, hd, np.full((h, w), rnd.uniform(.52, .82)) + .10 * n


AMNE = [("Matematik", "7", (70, 98, 122)), ("Svenska", "språk och text", (126, 62, 52)), ("Engelska", "Workbook 8", (66, 92, 74)), ("Biologi", "för årskurs 7–9", (92, 108, 62)), ("Historia", "från forntid till nutid", (118, 88, 58)), ("Geografi", "Sverige och Norden", (60, 104, 112)), ("Fysik", "kraft och rörelse", (62, 66, 96)), ("Kemi", "för årskurs 7–9", (120, 76, 92)), ("Samhälle", "så fungerar Sverige", (142, 112, 62)), ("Matematik", "8 övningsbok", (150, 92, 52)), ("Musik", "sångbok", (84, 70, 98)), ("Slöjd", "trä, metall och textil", (112, 92, 72))]


def omslag(i, w, h):
    """Framsidan av en lärobok: fältbild, titel, årskurs, slitna hörn."""
    X = 3; W, H = w * X, h * X; am, under, c = AMNE[i]; c = np.array(c); im = Image.new("RGB", (W, H), tuple(int(q) for q in c)); d = ImageDraw.Draw(im); r = np.random.default_rng(i + 60); lj = tuple(int(q) for q in (c * .35 + 140)); mo = tuple(int(q * .62) for q in c); y0 = int(H * .36)
    # bilden: enkla fotolika fält med korn, olika per ämne
    B = np.zeros((H - y0 - int(H * .08), W, 3)); hh, ww = B.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww] / hh
    lag = lambda g, z=(0, 0): (lambda q: (q - q.min()) / np.ptp(q))(gaussian_filter(r.normal(size=(hh, ww)), g))                              # noqa: E731
    motiv = Image.new("L", (ww, hh), 0); m = ImageDraw.Draw(motiv); B[:] = c * .62
    if i in (3, 4):                                                                                # skogslandskap i dis, granar i förgrunden
        B[:] = np.array((178, 186, 186)) - yy[..., None] * 26
        for k in range(5):
            kant = .34 + k * .12 + 1.6 * (gaussian_filter(r.normal(size=ww * 2), 34 - k * 5)[:ww]); toppar = np.abs((np.arange(ww) / (9 + k * 5) + r.uniform(0, 1)) % 1 - .5) * (.02 + .022 * k) * (r.uniform(.6, 1.3, ww // 20 + 2).repeat(20)[:ww]); B[yy > (kant + toppar)[None, :]] = np.array([(140, 150, 152), (112, 126, 122), (84, 100, 88), (60, 76, 60), (42, 54, 42)][k])
        B *= np.array((1.08, .98, .84)) if i == 4 else 1
    elif i == 5:                                                                                   # karta med höjdkurvor, vatten och vägar
        q = lag(44); B[:] = np.array((196, 190, 160)) - (q[..., None] > .45) * np.array((14, 4, 26)) - (q[..., None] > .62) * np.array((18, 16, 22)); B[q < .30] = (134, 164, 176); kurva = np.abs((q * 13) % 1 - .5) > .455; B[kurva] = B[kurva] * .72
        for _ in range(2): fr, f0 = r.uniform(2, 5), r.uniform(0, 6); P = [(x_, hh * (.5 + .3 * np.sin(x_ / ww * fr + f0))) for x_ in range(0, ww + 20, 20)]; m.line(P, fill=255, width=5)
        B[np.asarray(motiv) > 0] = (166, 74, 58)
    elif i in (0, 9):                                                                              # rutat papper med graf och triangel
        B[:] = (204, 202, 188); ru = ((np.arange(hh) % 26 < 2)[:, None] | (np.arange(ww) % 26 < 2)[None, :]); B[ru] = (166, 184, 196); m.line([(ww * .12, hh * .08), (ww * .12, hh * .82), (ww * .92, hh * .82)], fill=120, width=5); m.line([(ww * (.12 + .75 * t), hh * (.82 - .66 * t * t)) for t in np.linspace(0, 1, 40)], fill=255, width=8); m.polygon([(ww * .50, hh * .74), (ww * .84, hh * .74), (ww * .84, hh * .48)], outline=180, width=6); q = np.asarray(motiv)[..., None] / 255; B = np.where(q > 0, c * (.45 + .5 * (1 - q)), B)
    elif i in (1, 2):                                                                              # stora blyertsbokstäver som går ur bild
        for t, x_, y_, g, v_ in ([("Å", -.05, -.10, .62, 70), ("ä", .42, .20, .55, 110), ("ö", .70, -.05, .42, 50)] if i == 1 else [("Th", -.04, .22, .52, 100), ("w", .60, -.06, .44, 60), ("&", .52, .34, .42, 45)]): m.text((ww * x_, hh * y_), t, font=F("georgiab.ttf", ww * g), fill=v_)
        q = np.asarray(motiv, float)[..., None] / 255; B = B + q * (np.array((226, 214, 190)) - B)
    elif i in (6, 7):                                                                              # ljusspår respektive molekylmodell
        B[:] = (c * .42) * (1.35 - np.hypot(xx - .4, yy - .45)[..., None] * .7)
        if i == 6: [m.arc([ww * (.5 - w_), hh * (.45 - w_ * .32), ww * (.5 + w_), hh * (.45 + w_ * .32)], 20, 330, fill=int(230 - w_ * 260), width=5) for w_ in np.linspace(.08, .46, 9)]
        else:
            P = [(ww * (.5 + .20 * np.cos(a_)), hh * (.46 + .20 * np.sin(a_))) for a_ in np.radians(range(30, 390, 60))]; Y = [(ww * (.5 + .37 * np.cos(a_)), hh * (.46 + .37 * np.sin(a_))) for a_ in np.radians(range(30, 390, 60))]; [m.line([P[k], P[(k + 1) % 6]], fill=130, width=12) or m.line([P[k], Y[k]], fill=100, width=8) for k in range(6)]
            for q_, ra in [(k, 30) for k in P] + [(k, 19) for k in Y]: [m.ellipse([q_[0] - e_ - ra * .0, q_[1] - e_, q_[0] + e_, q_[1] + e_], fill=int(110 + 130 * (1 - e_ / ra))) for e_ in range(ra, 2, -2)]
        q = np.asarray(motiv.filter(ImageFilter.GaussianBlur(1.6)), float)[..., None] / 255; B = B + q * (np.array((206, 200, 190)) - B)
    elif i == 8:                                                                                   # stadssiluett i motljus
        B[:] = np.array((190, 172, 140)) - yy[..., None] * 40
        for k in range(3):
            x_ = 0
            while x_ < ww: b_ = int(r.uniform(30, 80)); h_ = r.uniform(.25, .62) - k * .10; m.rectangle([x_, hh * (1 - h_), x_ + b_, hh], fill=90 + 70 * k); x_ += b_ + int(r.uniform(0, 8))
        q = np.asarray(motiv, float)[..., None] / 255; B = B * (1 - q) + np.array((52, 50, 54)) * q
    elif i == 10:                                                                                  # noter i svep
        for k in range(5): m.line([(x_, hh * (.36 + .055 * k + .10 * np.sin(x_ / ww * 5))) for x_ in range(0, ww + 9, 9)], fill=150, width=4)
        for x_ in np.linspace(.12, .86, 7): y_ = hh * (.36 + .055 * r.integers(0, 5) + .10 * np.sin(x_ * 5)); m.ellipse([ww * x_ - 17, y_ - 11, ww * x_ + 17, y_ + 11], fill=235); m.line([(ww * x_ + 15, y_), (ww * x_ + 15, y_ - hh * .19)], fill=235, width=5)
        q = np.asarray(motiv, float)[..., None] / 255; B = B * (1 - q) + np.array((214, 204, 190)) * q
    else:                                                                                          # hyvlad träyta med årsringar
        q = gaussian_filter(r.normal(size=(hh, ww)), (46, 9)); q = (q - q.min()) / np.ptp(q) + .10 * np.sin(yy * 3); ring = np.abs((q * 9) % 1 - .5) * 2; B[:] = np.array((172, 134, 90)) - ring[..., None] ** 3 * np.array((46, 44, 38)) + gaussian_filter(r.normal(size=(hh, ww)), (14, .7))[..., None] * 34
    B = B * (1 + .05 * gaussian_filter(r.normal(size=(hh, ww)), 1.2)[..., None] * 3); im.paste(Image.fromarray(B.clip(8, 226).astype("uint8")), (0, y0)); d.rectangle([0, y0 - X * 2, W, y0], fill=lj); d.rectangle([0, H - int(H * .08), W, H], fill=mo)
    s = W * .19
    while d.textlength(am, font=F("trebucbd.ttf", s)) > W * .84: s *= .95
    d.text((W * .08, H * .09), am, font=F("trebucbd.ttf", s), fill=(222, 216, 202)); d.text((W * .085, H * .235), under, font=F("trebuc.ttf", W * .066), fill=lj)
    if i % 3 != 2: d.rectangle([W * .52, H * .80, W * .93, H * .895], fill=(208, 203, 188)); d.text((W * .54, H * .81), "Tillhör skolan", font=F("arial.ttf", W * .045), fill=(60, 60, 62)); d.line([W * .55, H * .875, W * .90, H * .875], fill=(110, 110, 112), width=X)
    a = np.asarray(im.resize((w, h), Image.LANCZOS), float); return slitna(a, w, h)


def slitna(a, w, h):
    y, x = np.mgrid[0:h, 0:w].astype(float); k = np.minimum.reduce([x, y, w - 1 - x, h - 1 - y]); horn = np.minimum.reduce([np.hypot(x - a_, y - b_) for a_ in (0, w - 1) for b_ in (0, h - 1)]); n = np.clip(np.exp(-k / .7) * (.34 + .16 * brus(h, w, 7)) + np.exp(-horn / 3.2) * (.75 + .25 * brus(h, w, 2)), 0, .85); a = a * (1 + .03 * brus(h, w, 14))[..., None]; a = a * (1 - n[..., None]) + np.array((178, 168, 150)) * n[..., None]; v = np.exp(-np.abs(x - w * .055) / 1.2) * .3; a *= (1 - v)[..., None]
    rep = np.zeros((h, w)); im = Image.new("L", (w, h)); d = ImageDraw.Draw(im); [d.line([*(p := rnd.uniform(0, 1, 2) * (w, h)), *(p + rnd.normal(0, 26, 2))], fill=70, width=1) for _ in range(9)]; rep = np.asarray(im, float) / 255; a = a * (1 - rep[..., None]) + 190 * rep[..., None]; return a, -v * 3 - n * .8 + .12 * brus(h, w, 1), np.full((h, w), .46) + n * .4


def hafte(i, w, h):
    """Skrivhäfte med etikett, eller linjerat uppslag med handstil."""
    c = np.array([(108, 122, 134), (150, 136, 96), (124, 92, 82), (112, 126, 100)][i]); X = 3; im = Image.new("RGB", (w * X, h * X), tuple(int(q) for q in c)); d = ImageDraw.Draw(im); W, H = w * X, h * X; d.rectangle([W * .2, H * .16, W * .8, H * .36], fill=(204, 199, 184)); f = F("arial.ttf", W * .05); namn = ("Matte", "Svenska", "Glosor", "NO")[i]; hf = F("segoesc.ttf", W * .075)
    for k, (a, b) in enumerate((("Namn:", ("Emma L", "Johan S", "Sara", "Ali H")[i]), ("Ämne:", namn), ("Klass:", ("7B", "8A", "9C", "7A")[i]))): y = H * (.185 + k * .055); d.text((W * .23, y), a, font=f, fill=(70, 70, 74)); d.line([W * .38, y + W * .055, W * .76, y + W * .055], fill=(130, 130, 130), width=X); d.text((W * .40, y - W * .045), b, font=hf, fill=(44, 52, 92))
    return slitna(np.asarray(im.resize((w, h), Image.LANCZOS), float), w, h)


def main(ut):
    C = np.zeros((S, S, 3)) + 128; H = np.zeros((S, S)); M = np.zeros((S, S)) + .8; R = {}; x, y, rad = 4, 4, 0

    def lagg(n, q, w, h):
        nonlocal x, y, rad
        if x + w + 4 > S: x, y, rad = 4, y + rad + 6, 0
        a, hd, m = q
        P = 2; sl = (slice(y - P, y + h + P), slice(x - P, x + w + P)); C[sl], H[sl], M[sl] = np.pad(a, ((P, P), (P, P), (0, 0)), "edge"), np.pad(hd, P, "edge"), np.pad(m, P, "edge"); R[n] = [x / S, 1 - (y + h) / S, (x + w) / S, 1 - y / S]; x += w + 6; rad = max(rad, h)
    matt = {}
    for i in range(80): t, h = rnd.uniform(.016, .042), rnd.uniform(.185, .262); w, hp = round(t * PM), round(h * PM); lagg(f"rygg{i}", rygg(i, w, hp), w, hp); matt[f"rygg{i}"] = [round(t, 4), round(h, 4)]
    x, y, rad = 4, y + rad + 6, 0
    for i in range(len(AMNE)): lagg(f"omslag{i}", omslag(i, 222, 311), 222, 311)
    for i in range(4): lagg(f"hafte{i}", hafte(i, 176, 229), 176, 229)
    blad = lambda w, h: ((np.array((196, 186, 162)) * (1 + .10 * brus(1, w, .8) * np.ones((h, 1)) + .03 * brus(h, w, 9))[..., None]), .7 * brus(1, w, .7) * np.ones((h, 1)), np.full((h, w), .9))        # noqa: E731
    lagg("bladkant", blad(240, 40), 240, 40); w, h = 240, 300; im = Image.new("RGB", (w * 3, h * 3), (206, 201, 186)); d = ImageDraw.Draw(im)
    for k in range(24): d.line([20, 60 + k * 35, w * 3 - 20, 60 + k * 35], fill=(158, 172, 188), width=2)
    for k in range(15): d.text((60, 30 + k * 35), ["Skriv av och lös uppgifterna", "1.  45 + 28 = 73", "2.  Vad händer med vattnet när", "det fryser till is? Det utvidgas.", "3.  Sveriges största sjö är Vänern", "", "Glosor till fredag:", "bridge - bro", "weather - väder", "between - mellan", "enough - tillräckligt", "", "Läs sidan 34 till 41", "Prov på torsdag!", ""][k], font=F("segoesc.ttf", 27), fill=(48, 56, 96))
    lagg("skrivet", slitna(np.asarray(im.resize((w, h), Image.LANCZOS), float), w, h), w, h)
    im = Image.new("RGB", (720, 900), (206, 201, 186)); d = ImageDraw.Draw(im); [d.line([20, 60 + k * 35, 700, 60 + k * 35], fill=(158, 172, 188), width=2) for k in range(24)]
    for k, t in enumerate(["Min sommar", "", "I somras var vi hos mormor i", "Härnösand. Vi badade varje dag", "fast det var kallt i vattnet.", "En dag åkte vi båt till en ö och", "grillade korv. Min bror ramlade i!", "Sen fick vi åskväder och hela", "tältet blev blött."]): d.text((60, 30 + k * 35), t, font=F("segoepr.ttf", 26), fill=(62, 60, 66))
    lagg("skrivet2", slitna(np.asarray(im.resize((w, h), Image.LANCZOS), float), w, h), w, h)
    im = Image.new("RGB", (720, 900), (208, 203, 188)); d = ImageDraw.Draw(im); d.text((360, 60), "Visa vid midsommartid", font=F("georgiai.ttf", 40), fill=(40, 38, 38), anchor="mm")
    for r in range(6):
        y0 = 140 + r * 125; [d.line([40, y0 + j * 13, 680, y0 + j * 13], fill=(70, 68, 66), width=2) for j in range(5)]; [d.line([a, y0, a, y0 + 52], fill=(60, 58, 58), width=3) for a in (40, 270, 480, 680)]
        for k in range(12):
            a, b = 95 + k * 49, y0 + 6.5 * int(rnd.integers(1, 8)); d.ellipse([a - 9, b - 6, a + 9, b + 6], fill=(38, 36, 36)); upp = b > y0 + 26; d.line([a + (8 if upp else -8), b, a + (8 if upp else -8), b + (-44 if upp else 44)], fill=(38, 36, 36), width=3)
        d.text((60, y0 + 74), ["Kom, så går vi ut i den ljusa natt", "där dimman ligger på ängen", "och göken gal i en avlägsen skog", "", "Kom, så går vi ut i den ljusa natt", ""][r], font=F("georgia.ttf", 20), fill=(60, 58, 58))
    lagg("noter", slitna(np.asarray(im.resize((w, h), Image.LANCZOS), float), w, h), w, h)
    for i, c in enumerate(KLOT[:12]): lagg(f"klot{i}", ((np.array(c) * (1 + .05 * brus(110, 110, .7) + .04 * brus(110, 110, 9))[..., None]), .4 * brus(110, 110, .8), np.full((110, 110), .74)), 110, 110)
    print("använt till", y + rad, "av", S); ut = Path(ut); Image.fromarray(C.clip(6, 232).astype("uint8")).save(ut / "bok_farg.png"); Image.fromarray((H * 900 + 32768).clip(0, 65535).astype("uint16")).save(ut / "bok_hojd.png"); Image.fromarray((M.clip(.2, .98) * 255).astype("uint8")).save(ut / "bok_matt.png"); (ut / "bok.json").write_text(json.dumps(dict(rutor=R, matt=matt)))


if __name__ == "__main__": main(sys.argv[1])
