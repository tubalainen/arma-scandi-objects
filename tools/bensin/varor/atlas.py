r"""Bensinmackens varor -> en 4096-textur + varor.json (rutor, mått i meter, profiler och konturer till inredning.py).

    python tools\bensin\varor\atlas.py [ut.tif]     (förval .tmp\bensin\varor\SO_Bensin_Varor_BCR.tif)

Läser klippen från klipp.py. Alfa = strävhet per vara. Rättar bildmodellens feltryck och ritar hyllrubriker och prislappar.
"""
import json, sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
K = ROOT / ".tmp/bensin/varor/klipp"
UT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".tmp/bensin/varor/SO_Bensin_Varor_BCR.tif"
N, PAD = 4096, 4
FONT = "C:/Windows/Fonts/bahnschrift.ttf"


def font(s, v="Bold SemiCondensed"):
    f = ImageFont.truetype(FONT, s)
    f.set_variation_by_name(v)
    return f


# verkliga mått: ("h" | "w", meter); strävhet; upplösning relativt grunden; form ("p" = svarvad profil, "k" = kontur, "" = ruta)
M = {}


def satt(namn, led, m, ra, rel=1., form=""):
    for n in namn.split():
        M[n] = (led, m, ra, rel, form)


satt("cola solfall paron hallon troll citron lattcola must spurt", "h", .236, .22, 1, "p")
satt("vatten vattenc iste", "h", .242, .22, 1, "p")
satt("varg blixt alg", "h", .134, .30, 1.15, "p")
satt("norrsken tallar", "h", .168, .30, 1.1, "p")
satt("mellan latt juice", "h", .235, .55)
satt("kalle yoghurt", "h", .185, .35, 1, "p")
satt("fil", "h", .15, .45, 1, "p")
satt("ch_grill ch_dill ch_salt ch_onion ch_ost ch_popcorn ch_tortilla ch_sval ch_lins", "h", .30, .35, .8)
satt("ch_pinnar ch_not ch_jord", "h", .24, .35, .9)
satt(" ".join("g_" + x for x in "grodor fiskar hjartan kola banan batar vin mint hallon persika knapp klubb tomte cola ratt".split()), "h", .20, .35)
satt(" ".join("k_" + x for x in "tuff knaster smaland nott krokant vidder dubbel ris mint kokos pipa bond fjall jord mork".split()), "w", .125, .35, 1.5)
satt("t_tutti", "w", .07, .4, 1.6)
satt("x_havre x_choklad x_citron x_marie x_peppar", "w", .22, .35)
satt("o_10w40 o_5w30", "h", .30, .4, .95, "k")
satt("spolar", "h", .33, .3, .85, "k")
satt("o_2takt o_15w40", "h", .24, .4, 1, "k")
satt("glykol schampo vax", "h", .25, .3, 1, "p")
satt("avfett insekt", "h", .26, .4, 1, "k")
satt("sp_rost sp_las sp_silikon sp_start sp_dack", "h", .22, .3, 1, "p")
satt("s_jord s_chok s_paron", "h", .17, .4, 1.2)
satt("i_vanilj i_mandel i_hallon", "h", .175, .35, 1.2)
satt("i_puck", "w", .085, .35, 1.2)
satt("grillkol", "h", .56, .75, .6)
satt("brikett", "h", .44, .75, .6)
satt("ved", "h", .58, .8, .65)
satt("tandv", "h", .27, .25, 1, "p")
satt("lampa batteri", "h", .15, .35)
satt("doft", "h", .13, .7, 1, "k")
satt("skrapa", "h", .25, .45, .9, "k")
satt(" ".join("n_" + x for x in "grans knalle skuta bruket tjarn ladan kapten norrland fjall sotare vinter stan".split()), "w", .07, .4, 1.6)
satt(" ".join("c_" + x for x in "prarie nord kobolt silver mentola jan hamn ebba riddar torg svarta latta".split()), "h", .088, .4, 1.7)
satt("m_bulle m_kard m_wiener m_munk m_socker", "w", .11, .75, 1.2)
satt("m_muffin", "w", .08, .8, 1.2)
satt("m_boll", "w", .06, .85, 1.3)
satt("m_dammsug", "w", .09, .55, 1.2)
satt("m_korv m_brat m_brod", "w", .17, .5)
satt("m_macka", "h", .20, .3)
satt("m_bag_ost m_bag_rak", "w", .25, .3)
satt("m_sallad", "w", .15, .3)
satt("m_tunn", "w", .16, .7)
satt("u_kaffe1 u_kaffe2", "h", .80, .4, .6)
satt("u_skarm", "w", .34, .35)
satt("u_kort", "h", .17, .45)
satt("u_tangent", "w", .34, .6, .7)
satt("u_mugg", "h", .12, .7, 1, "p")
satt("u_ketchup u_senap", "h", .23, .4, 1, "p")
satt("u_mikro", "w", .46, .4, .7)
satt("u_lott", "w", .10, .5, 1.6)
satt("u_servett", "w", .12, .85, .7)
satt("u_grill", "w", .54, .4, .7)
satt(" ".join("j_" + x for x in "algjakt korsord husvagn stugliv snickra fiske knep moped honsliv sylt skargard hemmafix hast tradgard".split()), "h", .285, .4, .85)
satt(" ".join("l_" + x for x in "hallon fisk banan groda bil toffee svamp persika cola knapp skalle mint".split()), "w", .20, .5, .9)

VIT, SV = (250, 250, 248), (25, 25, 28)
RATT = [  # vara, ruta (andel av klippet), ny text, färg, linjering
    ("o_10w40", (.50, .835, .66, .89), "4 liter", SV, "rm"), ("o_5w30", (.50, .835, .66, .89), "4 liter", SV, "rm"),
    ("o_5w30", (.14, .679, .41, .727), "Helsyntet", VIT, "lm"),
    ("o_2takt", (.62, .835, .86, .90), "1 liter", VIT, "rm"), ("o_15w40", (.62, .835, .86, .90), "1 liter", VIT, "rm"),
    ("glykol", (.64, .78, .885, .85), "1 liter", VIT, "rm"), ("schampo", (.64, .79, .885, .86), "1 liter", SV, "rm"), ("vax", (.64, .79, .885, .86), "1 liter", VIT, "rm"),
    ("avfett", (.63, .85, .85, .915), "1 liter", VIT, "rm"), ("insekt", (.63, .85, .85, .915), "1 liter", VIT, "rm"),
    ("spolar", (.17, .745, .37, .82), None, VIT, "lm"), ("spolar", (.66, .745, .83, .82), "5 liter", VIT, "rm"),
    ("mellan", (.67, .945, .96, .995), "1 liter", SV, "rm"), ("latt", (.67, .945, .96, .995), "1 liter", SV, "rm"),
    ("juice", (.70, .945, .97, .995), "1 liter", VIT, "rm"), ("fil", (.62, .865, .83, .935), "1 liter", VIT, "rm")]


def ratta(a, r):
    _, (x0, y0, x1, y1), t, c, al = r
    H, W = a.shape[:2]
    X0, Y0, X1, Y1 = int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)
    m = np.zeros((H, W), np.uint8)
    m[Y0:Y1, X0:X1] = 255
    b = Image.fromarray(cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA))
    if t:
        ImageDraw.Draw(b).text((X1 - 6 if al == "rm" else X0 + 6, (Y0 + Y1) / 2), t, font=font(int((Y1 - Y0) * .62), "SemiBold SemiCondensed"), fill=c, anchor=al)
    return np.asarray(b)


def profil(m, n=60):
    """Halva bredden (andel av hela bredden) från botten till toppen, förenklad."""
    H, W = m.shape
    r = []
    for i in range(n + 1):
        y = min(H - 1, int((1 - i / n) * (H - 1)))
        x = np.where(m[y])[0]
        r.append((i / n, (x[-1] - x[0] + 1) / W / 2 if len(x) else .02))
    p = np.array(r, np.float32)
    p[:, 1] *= W / H
    q = cv2.approxPolyDP(p.reshape(-1, 1, 2), .009, False).reshape(-1, 2)
    return [[round(float(a), 4), round(float(b) * H / W, 4)] for a, b in q]


def kontur(m):
    H, W = m.shape
    c, h = cv2.findContours(np.pad(m.astype(np.uint8), 1), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    ut = []
    for i, k in enumerate(c):
        if cv2.contourArea(k) > .004 * H * W:
            q = cv2.approxPolyDP(k, .006 * H, True).reshape(-1, 2) - 1
            ut.append({"hal": bool(h[0][i][3] >= 0), "p": [[round(float(x) / W, 4), round(1 - float(y) / H, 4)] for x, y in q]})
    return ut


def skylt(t, w, h, bg, fg, s=.62, rand=None, snitt="Bold SemiCondensed"):
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    if rand:
        d.rectangle((0, h - h // 10, w, h), fill=rand)
    f = font(int(h * s), snitt)
    while d.textlength(t, font=f) > w * .92:
        f = font(f.size - 2, snitt)
    d.text((w / 2, h * (.46 if rand else .5)), t, font=f, fill=fg, anchor="mm")
    return np.asarray(im)


TEAL, GUL = (22, 84, 92), (246, 178, 24)
bild, info = {}, {}
for n, (led, mm, ra, rel, form) in M.items():
    im = np.asarray(Image.open(K / f"{n}.png"))
    a, m = im[..., :3].copy(), im[..., 3] > 127
    for r in RATT:
        if r[0] == n:
            a = ratta(a, r).copy()
    if n == "u_grill":                                        # magenta botten syntes mellan rullarna
        f = a.astype(int)
        q = np.minimum(f[..., 0], f[..., 2]) - f[..., 1] > 40
        a[q] = (46, 44, 44)
    H, W = m.shape
    if n[:2] in ("m_", "u_") or n in ("mellan", "latt"):       # lila sken från botten i klar plast och stål
        hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
        q = (hsv[..., 0] > 125) & (hsv[..., 0] < 172) & (hsv[..., 1] < 70)
        hsv[..., 1][q] = hsv[..., 1][q] // 6
        a = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    if n == "ved":                                            # nätsäckens kant drog åt magenta
        hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
        q = (hsv[..., 0] > 140) & (hsv[..., 1] > 60)
        hsv[..., 0][q] = 1
        a = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    if n == "u_skarm":                                        # kvittot: riktiga ord i stället för bildmodellens
        im2 = Image.fromarray(a)
        d = ImageDraw.Draw(im2)
        d.rectangle((W * .075, H * .125, W * .92, H * .80), fill=(236, 240, 244))
        for i, (t, p) in enumerate((("Bryggkaffe", "10,00"), ("Kanelbulle", "8,00"), ("Korv med bröd", "15,00"), ("Kvällstidning", "10,00"), ("Skogskola 50 cl", "14,90"), ("Spolarvätska", "29,60"))):
            y = H * (.17 + i * .085)
            d.text((W * .10, y), t, font=font(int(H * .062), "Regular"), fill=SV, anchor="lm")
            d.text((W * .89, y), p, font=font(int(H * .062), "Regular"), fill=SV, anchor="rm")
        a = np.asarray(im2).copy()
    w, h = (mm * W / H, mm) if led == "h" else (mm, mm * H / W)
    info[n] = {"m": [round(w, 4), round(h, 4)]}
    if form == "p":
        info[n]["prof"] = profil(m)
    if form == "k":
        info[n]["kont"] = kontur(m)
    bild[n] = (a, w * rel, h * rel, ra)
for n, t, bg, fg in (("dryck", "KALL DRYCK", TEAL, VIT), ("mejeri", "MEJERI & FRUKT", TEAL, VIT), ("macka", "SMÖRGÅSAR", TEAL, VIT), ("energi", "ENERGI", TEAL, VIT),
                     ("snacks", "SNACKS", GUL, SV), ("godis", "GODIS", (200, 36, 60), VIT), ("losgodis", "LÖSGODIS 7,90/hg", (200, 36, 60), VIT), ("kex", "KEX & CHOKLAD", GUL, SV),
                     ("bilvard", "BILVÅRD", TEAL, VIT), ("tidning", "TIDNINGAR", TEAL, VIT), ("snus", "SNUS & TOBAK", TEAL, VIT), ("glass", "GLASS", (30, 110, 190), VIT),
                     ("fika", "KAFFE 10:-  BULLE 8:-", (92, 52, 30), VIT), ("korv", "KORV MED BRÖD 15:-", (196, 40, 32), VIT), ("alder", "18 ÅR? VISA LEG!", (250, 250, 248), (190, 30, 30)),
                     ("ved", "GRILLKOL & VED", GUL, SV)):
    info["h_" + n] = {"m": [.8, .1]}
    bild["h_" + n] = (skylt(t, 960, 120, bg, fg, rand=GUL if bg == TEAL else None, snitt="Bold" if n == "alder" else "Bold SemiCondensed"), .42, .0525, .4)
# 18-årsskylten på disken: egen ruta i skyltens rätta proportioner (42 x 20 cm)
S4 = Image.new("RGB", (1680, 800), (250, 250, 248))
d = ImageDraw.Draw(S4)
ROD = (190, 30, 30)
d.rounded_rectangle((24, 24, 1656, 776), 50, outline=ROD, width=16)
d.ellipse((84, 130, 624, 670), outline=ROD, width=56)
d.text((354, 402), "18", font=font(300, "Bold"), fill=SV, anchor="mm")
for y, t, st, sn, fa in ((235, "Fyllt 18 år?", 150, "Bold", SV), (415, "Visa leg!", 200, "Bold", ROD), (600, "Gäller tobak, snus och lotter", 66, "Regular", SV)):
    f = font(st, sn)
    assert d.textlength(t, font=f) < 920, (t, d.textlength(t, font=f))
    d.text((690, y), t, font=f, fill=fa, anchor="lm")
info["s_alder"] = {"m": [.42, .20]}
bild["s_alder"] = (np.asarray(S4), .42, .20, .4)
# kassadiskens och kampanjbordets småbilder
def tavla(n, w, h, pw, bg, rader, rund=False, ram=None, ra=.4):
    """rader: (y-andel, text, höjd-andel, snitt, färg[, x-andel, ankare]); storlek i meter."""
    W, H = pw, round(pw * h / w)
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    if ram:
        (d.ellipse if rund else d.rectangle)((W * .025, H * .025, W * .975, H * .975), outline=ram, width=max(2, W // 45))
    for y, t, st, sn, fa, *r in rader:
        f = font(int(H * st), sn)
        gr = W * (.96 if not rund else .96 * (1 - (2 * y - 1) ** 2) ** .5)
        while d.textlength(t, font=f) > gr:
            f = font(f.size - 1, sn)
        d.text((W * (r[0] if r else .5), H * y), t, font=f, fill=fa, anchor=r[1] if r else "mm")
    info[n] = {"m": [w, h]}
    bild[n] = (np.asarray(im), w, h, ra)


GRON = (120, 255, 190)
tavla("s_vfd", .20, .05, 640, (6, 20, 18), ((.30, "ATT BETALA", .36, "Regular", GRON, .06, "lm"), (.70, "87,90 kr", .42, "Bold", GRON, .94, "rm")), ra=.15)
tavla("s_kvitto", .07, .16, 280, (244, 243, 238), ((.07, "MACKAPÄR", .07, "Bold", SV), (.14, "Välkommen åter!", .045, "Regular", SV), *((.25 + .07 * q, a, .045, "Regular", SV, .08, "lm") for q, a in enumerate(("Kaffe", "Bulle", "Korv", "Glass", "Snus"))),
      *((.25 + .07 * q, a, .045, "Regular", SV, .92, "rm") for q, a in enumerate(("10,00", "8,00", "15,00", "12,00", "35,00"))), (.68, "SUMMA", .065, "Bold", SV, .08, "lm"), (.68, "80,00", .065, "Bold", SV, .92, "rm"), (.82, "Kortköp 80,00", .045, "Regular", SV), (.92, "Tack för besöket", .045, "Regular", SV)), ra=.7)
tavla("s_lotter", .36, .09, 900, (24, 120, 70), ((.52, "Dagens lott 25:-", .62, "Bold", (255, 236, 150)),))
tavla("s_kampanj", .34, .34, 900, (200, 36, 50), ((.27, "Kampanj", .15, "Bold", VIT), (.52, "2 för", .15, "Bold", (255, 224, 90)), (.72, "20:-", .24, "Bold", (255, 224, 90))), True, VIT)
tavla("s_iskall", .52, .13, 900, (12, 78, 92), ((.52, "ISKALL LÄSK 10:-", .62, "Bold", (255, 224, 90)),))
tavla("s_kaffe", .34, .34, 900, (92, 52, 30), ((.25, "Kaffe", .17, "Bold", VIT), (.45, "+ bulle", .15, "Bold", VIT), (.70, "18:-", .24, "Bold", (255, 224, 90))), True, (240, 214, 170))
tavla("s_godis", .34, .34, 900, (246, 178, 24), ((.27, "Lördags-", .13, "Bold", SV), (.42, "godis", .16, "Bold", SV), (.68, "7,90/hg", .18, "Bold", (180, 24, 50))), True, SV)
tavla("s_matta", 1.8, 1.0, 900, (38, 40, 42), ((.46, "Välkommen", .26, "Bold", (196, 186, 160)), (.70, "till Mackapär", .11, "Regular", (196, 186, 160))), ra=.95)
bild["s_matta"] = (bild["s_matta"][0], .50, .278, .95)
tavla("kort_karta", .11, .20, 330, (30, 96, 150), ((.16, "BIL-", .13, "Bold", VIT), (.28, "ATLAS", .13, "Bold", VIT), (.55, "Sverige", .10, "Bold", (255, 224, 90)), (.88, "1:250 000", .06, "Regular", VIT)))
tavla("kort_vykort", .105, .148, 330, (120, 170, 205), ((.18, "Hälsningar från", .07, "Regular", VIT), (.34, "Mackapär", .13, "Bold", VIT), (.80, "Skogen, sjön, macken", .055, "Regular", VIT)), ram=VIT)
for i, p in enumerate(("7:90", "9:90", "12:-", "14:90", "15:-", "17:90", "19:90", "24:90", "29:-", "35:-", "39:90", "49:-", "59:-", "89:-", "2 för 20:-", "EXTRAPRIS")):
    rea = i > 13
    info[f"p{i}"] = {"m": [.052, .030]}
    bild[f"p{i}"] = (skylt(p, 208, 120, GUL if rea else VIT, (190, 25, 25) if rea else SV, .6), .062, .036, .6)
g = np.linspace(.75, 1, 64)[None, :, None] * np.array([255, 253, 246])      # ljusramp: lysrör bakom front
bild["ljus"] = (np.repeat(g, 32, 0).astype(np.uint8), .02, .01, .4)
info["ljus"] = {"m": [.02, .01]}


def packa(sk):
    """Skyline: högsta först, lägsta läge vinner."""
    L = sorted(((n, int(round(b[1] * sk)) + 2 * PAD, int(round(b[2] * sk)) + 2 * PAD) for n, b in bild.items()), key=lambda t: (-t[2], -t[1]))
    sky = np.zeros(N, int)
    ut = {}
    for n, w, h in L:
        best = None
        xs = np.unique(np.r_[0, np.where(np.diff(sky))[0] + 1])
        for x in xs:
            for x in (x, x - w):
                if 0 <= x <= N - w:
                    y = sky[x:x + w].max()
                    if y + h <= N:
                        k = (y, int((y - sky[x:x + w]).sum()))
                        if best is None or k < best[0]:
                            best = (k, x, y)
        if best is None:
            return None
        _, x, y = best
        sky[x:x + w] = y + h
        ut[n] = (int(x), int(y), w, h)
    return ut


lo, hi = 1000., 3500.
while hi - lo > 15:
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if packa(mid) else (lo, mid)
R = packa(lo)
at = np.zeros((N, N, 4), np.uint8)
at[..., :3], at[..., 3] = 128, 140
for n, (x, y, w, h) in R.items():
    a, ra = bild[n][0], bild[n][3]
    b = cv2.resize(a, (w - 2 * PAD, h - 2 * PAD), interpolation=cv2.INTER_AREA)
    at[y:y + h, x:x + w, :3] = np.pad(b, ((PAD, PAD), (PAD, PAD), (0, 0)), "edge")
    at[y:y + h, x:x + w, 3] = int(ra * 255)
    e = .5
    info[n]["uv"] = [round(v, 6) for v in ((x + PAD + e) / N, 1 - (y + h - PAD - e) / N, (x + w - PAD - e) / N, 1 - (y + PAD + e) / N)]
Image.fromarray(at).save(UT, compression="tiff_lzw")
Image.fromarray(at[..., :3]).save(UT.with_suffix(".png"))
Image.fromarray(at[..., :3]).resize((2048, 2048), Image.LANCZOS).save(UT.parent / "atlas.jpg", quality=90)
(HERE / "varor.json").write_text(json.dumps(info, separators=(",", ":")), encoding="utf-8")
print(f"{len(R)} rutor, {lo:.0f} px/m, fyllt {sum(r[2] * r[3] for r in R.values()) / N / N:.0%}")
