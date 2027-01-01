r"""Böckerna hemma hos folk och på förskolan: ryggar med titlar, slitna kanter och bladsnitt. Inga biblioteksetiketter.
    python tools\forskola\hembok\atlas.py <mapp för png>      -> SO_Fsk_Hembok_{BCR,NMO}.tif i mod\, hembok.json (rutor 0-1, v uppåt, och mått i meter)
Romaner, pocket, klotband, kokböcker, ett uppslagsverk i band, barnböcker, nothäften och skivomslag. Titlar, författare och förlag är påhittade."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.dont_write_bytecode = True; sys.path.insert(0, str(ROOT / "tools/skola/klader"))
import bocker as SK  # noqa: E402     skolans typsnitt, brus och slitage
UT = ROOT / "mod/SkandinaviskaObjekt/Assets/Props/Nordic/Forskola/Data"
S, PM, X = 2048, 1660, 4; r = np.random.default_rng(2005); SK.rnd = np.random.default_rng(77); F, brus = SK.F, SK.brus
BEN, SV, GULD = (204, 197, 180), (36, 34, 34), (186, 160, 104)
DOV = [(112, 48, 42), (50, 66, 88), (62, 82, 66), (148, 118, 66), (78, 56, 44), (44, 50, 60), (150, 138, 114), (98, 82, 98), (70, 96, 102), (142, 84, 56), (184, 174, 152), (58, 58, 60), (130, 66, 66), (92, 108, 78), (176, 142, 78), (106, 118, 128)]
ROMAN = "Tystnaden över viken|A. Lundin;Morfars karta|J. Rask;Vinterbrev|E. Sundh;Huset vid Norrån|M. Falk;En främling i byn|P. Öberg;Den sista färjan|R. Fors;Glasblåsaren|L. Hed;Så länge lampan brinner|K. Åkerman;Syskonen Berg|I. Dahl;Sommaren innan|T. Westman;Fyrvaktarens dotter|A. Lundin;Regnet i Lissabon|S. Ekdahl;Mannen på perrongen|G. Ståhl;Ett rum för två|H. Wikner;Skuggor i snö|J. Rask;Fallet Lindén|J. Rask;Mord på söndag|N. Grahn;Kråkornas år|M. Norén;Bröderna i Hult|B. Holm;Allt ljus|E. Lind;Kvinnan i rött|O. Brandt;Under isen|N. Grahn;Nattvakten|N. Grahn;Salt|T. Sand;Gården Ängsvik|K. Åkerman;Hemvändaren|R. Fors;Lång väg hem|L. Hed;Dagboken|E. Sundh;Torpet|B. Holm;Kapten Stark|P. Öberg".split(";")
POCK = "Lösenordet|N. Grahn;Sista tåget norrut|J. Rask;Isflaket|N. Grahn;Den tomma stugan|O. Brandt;Häxnatten|S. Ek;Ö utan hamn|P. Öberg;Spelaren|T. Sand;Vittnet från Vännäs|J. Rask;Bara en vecka|E. Sundh;Kärlek i Kivik|M. Falk;Tre dagar i juli|I. Dahl;Dimman|O. Brandt;Gränslandet|R. Fors;Ett dygn till|G. Ståhl;Lektorn|H. Wikner;Flykten över fjället|P. Öberg;Kameleonten|S. Ek;Halva sanningen|N. Grahn;Rävspel|J. Rask;Augustimord|O. Brandt;Snöblind|T. Westman;Hotell Solsidan|M. Falk;Resa med Ruth|I. Dahl;Brevbäraren|L. Hed".split(";")
KOK = "Husmanskost|;Baka bröd|K. Mjölner;Sylt och saft|;Fisk till vardag|;Stora kokboken|;Grillat|T. Sand;Sju sorters kakor och fler|;Gryta och ugn|".split(";")
FAKTA = "Trädgårdens år|;Svampar i skogen|B. Holm;Fågelboken|E. Lind;Fjällvandra|;Sveriges slott|;Vi bygger om|;Hunden hemma|;Krukväxter|;Båtar och hamnar|;Familjens läkarbok|;Kartbok|;Sticka och virka|".split(";")
BARN = "Älgen Olle|;Var är Mimmi?|;Traktorn Trulle|;God natt, Nisse|;Sagor vid sängen|;Lilla Räv|;Katten på taket|;Regnbågsbilen|;Tio små kottar|;Pelles båt|;Alla djuren|;Hej, brandbil!|;Trollets mössa|;Mu, sa kossan|;Vem bor här?|;Fia och fågeln|;Nalle bakar|;Månen och jag|;Kalle köper glass|;En dag i skogen|;Tåget till Tuna|;Ugglan Ulla|;Snart är det jul|;Mormors katt|;Hoppa, groda!|;Den gula stöveln|;Ellen på sjukhus|;Räkna med Roffe|;Boken om färger|;Stora och små|;Igelkotten Ivar|;Vi går till parken|;Valpen Vilma|;Sov gott, sol|;Anton och ankan|;Kotte söker bo|".split(";")
NOT = "Pianoskolan 1|;Visor för alla|;Sonatiner|;Etyder|;Svenska valser|;Körsång|;Stora visboken|;Jul i toner|".split(";")


def rita(w, h, bas, titel, forf, stil, k):
    """En rygg, w x h bildpunkter: omslag eller klot, titel längs eller tvärs, förlagsmärke, läsveck och nötta kanter."""
    W, H = w * X, h * X; bas = np.array(bas, float) * r.uniform(.90, 1.08); im = Image.new("RGB", (W, H), tuple(int(q) for q in bas.clip(0, 210))); d = ImageDraw.Draw(im); ljus = bas.mean() > 118; fg = SV if ljus else BEN; mork = tuple(int(q * .62) for q in bas); alt = DOV[(k * 7 + 3) % len(DOV)]; u, n = .07, .93
    if stil == "klot":                                                                                # klotband med guldtryck och upphöjda bind
        fg = GULD if not ljus else (74, 52, 36); u, n = (.42, .89) if k % 2 else (.10, .89)
        for y in (.055, .07, .925, .94): d.rectangle([0, H * y, W, H * y + X], fill=fg)
        if k % 2: d.rectangle([0, H * .20, W, H * .40], fill=mork); [d.rectangle([0, H * y, W, H * y + X], fill=fg) for y in (.205, .393)]
    elif stil == "omslag":                                                                            # skyddsomslag: bildfält nertill eller upptill
        y = (.60, .0)[k % 2]; B = gaussian_filter(r.normal(size=(int(H * .40), W)), (H * .03, W * .5)); B = (B - B.min()) / max(np.ptp(B), 1e-6); B = np.array(alt) * (.55 + .7 * B[..., None]); im.paste(Image.fromarray(B.clip(8, 205).astype("uint8")), (0, int(H * y))); u, n = ((.06, .58), (.43, .90))[k % 2]
    elif stil == "pocket": d.rectangle([0, 0, W, H * .10], fill=alt) if k % 3 else d.rectangle([0, H * .84, W, H], fill=alt); u = .13; n = .82
    elif stil == "lexikon":
        fg = GULD; [d.rectangle([0, H * y, W, H * y + X * 2], fill=mork) or d.rectangle([0, H * y + X * 2, W, H * y + X * 3], fill=GULD) for y in (.06, .17, .33, .62, .78, .93)]; d.rectangle([0, H * .18, W, H * .33], fill=(96, 34, 30))
        for t, y, s in (("NORDENS", .205, .19), ("UPPSLAGSBOK", .245, .125), (str(k + 1), .68, .50), (("A–BER", "BES–DIN", "DIO–FÅR", "FÄL–HAM", "HAN–JUL", "JÄM–LEK")[k % 6], .84, .15)): d.text((W / 2, H * y), t, font=F("timesbd.ttf", W * s), fill=GULD, anchor="mm")
        titel = ""
    elif stil == "barn": d.rectangle([0, 0, W, H * .07], fill=alt), d.rectangle([0, H * .93, W, H], fill=alt); u, n = .11, .89
    if stil in ("klot", "omslag", "pocket") and w > 30 and k % 3 == 1 and len(titel.split()) > 1:       # tjock bok: titeln tvärs över, ett ord per rad
        ord_ = titel.split(); s = min(W * .84 / max(d.textlength(o, font=F(SK.TYP[k % len(SK.TYP)], 100)) / 100 for o in ord_), W * .36); y = H * (u + .02)
        for o in ord_: d.text((W / 2, y), o, font=F(SK.TYP[k % len(SK.TYP)], s), fill=fg, anchor="ma"); y += s * 1.22
        if forf: d.text((W / 2, y + s * .7), forf.split()[-1], font=F("arial.ttf", min(s * .8, W * .19)), fill=fg, anchor="ma")
    elif titel:
        R_ = Image.new("RGBA", (int(H * (n - u)), W), (0, 0, 0, 0)); q = ImageDraw.Draw(R_); s = W * .60; t = SK.TYP[(k * 5 + 2) % len(SK.TYP)]
        while True:
            f, ff = F(t, s), F("arial.ttf", s * .62); lb, la = q.textlength(titel, font=f), q.textlength(forf, font=ff) if forf else 0
            if lb + la + s < R_.width: break
            s *= .94
        m = r.uniform(0, .4) * (R_.width - lb - la - s) if not forf else 0; q.text((m + s * .2, W / 2), titel, font=f, fill=fg, anchor="lm"); forf and q.text((R_.width - s * .2, W / 2), forf, font=ff, fill=fg, anchor="rm"); R_ = R_.rotate(90 if stil != "barn" else -90, expand=True); im.paste(R_, (0, int(H * u)), R_)
    if stil in ("omslag", "pocket") and w > 22 and k % 4 != 1:                                        # förlagens märken: ring, stapel, båt, initial
        c, y, a, m = W / 2, H * .955, W * .12, k % 4 if k % 4 else 1 + k // 4 % 3
        if m == 1: d.ellipse([c - a, y - a, c + a, y + a], outline=fg, width=X // 2), d.ellipse([c - a * .4, y - a * .4, c + a * .4, y + a * .4], fill=fg)
        elif m == 2: [d.rectangle([c - a, y + a * q_, c + a, y + a * (q_ + .35)], fill=fg) for q_ in (-.8, -.15, .5)]
        else: d.text((c, y), "NÖVH"[k // 4 % 4], font=F("georgiab.ttf", W * .26), fill=fg, anchor="mm")
    a = np.asarray(im.resize((w, h), Image.LANCZOS), float); x, y = np.linspace(-1, 1, w)[None], np.linspace(0, 1, h)[:, None]; hd = .30 * brus(h, w, .8) * (1.5 if stil in ("klot", "lexikon") else .4); ma = np.full((h, w), {"klot": .80, "lexikon": .68, "pocket": .56, "omslag": .50, "barn": .50}.get(stil, .62))
    a *= (1 + (.045 if stil in ("klot", "lexikon") else .015) * brus(h, w, .7) + .035 * brus(h, w, 7))[..., None]
    if stil == "pocket":                                                                              # läsveck i ryggen
        for xv in r.uniform(-.55, .55, int(r.integers(1, 4))): v = np.exp(-np.abs(x - xv - .03 * brus(h, 1, 20)) * w / 2 / .55) * np.clip(.55 + .6 * brus(h, 1, 9), 0, 1); a = a * (1 - .45 * v[..., None]) + 178 * .45 * v[..., None]; hd -= v * .8
    kant = np.exp(-(1 - np.abs(x)) * w / 2 / .9) * .55 + (np.exp(-y * h / 1.6) + np.exp(-(1 - y) * h / 1.8)) * .85; nt = np.clip(kant * (.45 + .45 * brus(h, w, 2.4)), 0, 1) * r.uniform(.35, .75); a = a * (1 - nt[..., None]) + (a * .35 + np.array((166, 153, 132)) * .65) * nt[..., None]; hd -= nt; ma += nt * .2
    blek = r.uniform(.02, .20); g = a.mean(-1, keepdims=True); a = a * (1 - blek) + (g * .72 + 52) * blek; a *= (1 - .10 * np.clip(brus(h, w, 9) - .9, 0, 1))[..., None]; return a, hd, ma


def main(M):
    C, H, MA, R, MATT, SL = np.zeros((S, S, 3)) + 110, np.zeros((S, S)), np.zeros((S, S)) + .8, {}, {}, {}; x = y = 4; rad = 0

    def lagg(n, q, w, h):
        nonlocal x, y, rad
        if x + w + 4 > S: x, y, rad = 4, y + rad + 6, 0
        assert y + h + 4 <= S, n; P = 2; sl = (slice(y - P, y + h + P), slice(x - P, x + w + P)); C[sl], H[sl], MA[sl] = np.pad(q[0], ((P, P), (P, P), (0, 0)), "edge"), np.pad(q[1], P, "edge"), np.pad(q[2], P, "edge"); R[n] = [x / S, 1 - (y + h) / S, (x + w) / S, 1 - y / S]; x += w + 6; rad = max(rad, h)
    def serie(sort, titlar, stil, tj, ho, dj, n=None):
        for k in range(n or len(titlar)):
            t, _, f = titlar[k % len(titlar)].partition("|"); w, h, d = r.uniform(*tj), r.uniform(*ho), r.uniform(*dj); w_, h_ = round(w * PM), round(h * PM); st = stil[k % len(stil)]; namn = f"{sort}{k}"; bas = (62, 44, 38) if sort == "lex" else DOV[(k * 5 + len(sort) * 3) % len(DOV)]
            lagg(namn, rita(w_, h_, bas, t, f, st, k), w_, h_); MATT[namn] = [round(w, 4), round(h, 4), round(d, 4)]; SL.setdefault(sort, []).append(namn)
    serie("rom", ROMAN, ("omslag", "klot", "omslag", "pocket"), (.020, .040), (.198, .226), (.135, .150)); serie("pock", POCK, ("pocket",), (.013, .030), (.176, .182), (.108, .112)); serie("lex", ["|"], ("lexikon",), (.044, .0441), (.246, .2461), (.175, .1751), 6)
    serie("kok", KOK, ("omslag", "klot"), (.018, .040), (.220, .262), (.170, .190)); serie("fakta", FAKTA, ("omslag", "omslag", "klot"), (.012, .030), (.215, .275), (.170, .200)); serie("barn", BARN, ("barn",), (.008, .013), (.195, .262), (.165, .200)); serie("not", NOT, ("barn",), (.005, .010), (.290, .305), (.215, .225))
    for k in range(8):                                                                                # skivomslag: fyra åt gången, tunna ryggar med liten text
        w, h = 4 * 6, 516; a = np.zeros((h, w, 3)); hd = np.zeros((h, w))
        for j in range(4): c = np.array(DOV[int(r.integers(len(DOV)))], float) * r.uniform(.8, 1.15); i_ = Image.new("RGB", (h * 2, 10), tuple(int(q) for q in c.clip(0, 200))); dr = ImageDraw.Draw(i_); dr.text((r.uniform(20, 120), 5), ("Storbandet Syd", "Visor i natten", "Kvartett nr 3", "Live i Folkets park", "Dansbandsfavoriter", "Orkesterverk", "Blå timmen", "Norrlåtar")[(k * 3 + j) % 8] + "   " + ("SLP 2201", "NLPS 14", "MUS 77-3")[j % 3], font=F("arialbd.ttf", 8.5), fill=BEN if c.mean() < 120 else SV, anchor="lm"); a[:, j * 6:j * 6 + 6] = np.asarray(i_.resize((h, 6), Image.LANCZOS).rotate(90, expand=True), float); a[:, j * 6] *= .35; hd[:, j * 6] = -2
        a = a * (1 + .05 * brus(h, w, 1))[..., None]; e = np.exp(-np.minimum(np.arange(h), np.arange(h)[::-1]) / 3.)[:, None, None] * .5; a = a * (1 - e) + np.array((166, 154, 134)) * e; lagg(f"lp{k}", (a, hd, np.full((h, w), .58)), w, h); SL.setdefault("lp", []).append(f"lp{k}"); MATT[f"lp{k}"] = [.0165, .314, .310]
    for k, c in enumerate(((190, 178, 150), (172, 156, 124), (196, 190, 172))): w, h = 240, 40; lagg(f"snitt{k}", ((np.array(c) * (1 + .11 * brus(1, w, .8) * np.ones((h, 1)) + .05 * brus(h, w, 8))[..., None]), .7 * brus(1, w, .7) * np.ones((h, 1)), np.full((h, w), .9)), w, h)
    import radiotex
    for n, q in radiotex.rita().items(): lagg(n, q, q[0].shape[1], q[0].shape[0])
    print("använt", y + rad, "av", S, {k: len(v) for k, v in SL.items()}); C = C.clip(6, 214); MA8 = (MA.clip(.3, .98) * 255).astype("uint8"); gy, gx = np.gradient(gaussian_filter(H, .8)); gy, gx = gy * .42, gx * .42; l = np.sqrt(1 + gx ** 2 + gy ** 2); N = (np.stack([-gx / l, gy / l, 1 / l], -1) * 127.5 + 127.5).astype("uint8"); ao = (255 * np.clip(1 - np.clip(gaussian_filter(H, 5) - H, 0, 2) * .22, .55, 1)).astype("uint8")
    BCR = np.dstack([C.astype("uint8"), (140 + MA8 * .42).astype("uint8")]); NMO = np.dstack([N[..., :2], np.zeros((S, S), "uint8"), ao])
    for n, a in (("BCR", BCR), ("NMO", NMO)): Image.fromarray(a, "RGBA").save(UT / f"SO_Fsk_Hembok_{n}.tif", compression="tiff_lzw")
    M = Path(M); M.mkdir(parents=True, exist_ok=True); Image.fromarray(BCR[..., :3]).save(M / "hembok_farg.png"), Image.fromarray(BCR[..., 3]).save(M / "hembok_matt.png"), Image.fromarray(N).save(M / "hembok_normal.png"); (HERE / "hembok.json").write_text(json.dumps(dict(rutor=R, matt=MATT, sorter=SL)) + "\n")


if __name__ == "__main__": main(sys.argv[1])
