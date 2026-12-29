r"""Gravstenarnas framsidor, minneslundens sten, korsets namnplåt och skylten vid vattenposten. Alla namn är påhittade.

    python tools\miljo\grav_tex.py <ut-mapp> [<titt.png>]      1000 bildpunkter per meter"""
import sys
from pathlib import Path
import numpy as np
try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:                                                         # Blender behöver bara RUTA och uv()
    Image = None
W, H, SS = 4096, 2048, 2
RUTA = {"svart": (0, 0, 700, 1200), "gra": (700, 0, 1700, 900), "rod": (1700, 0, 2700, 800), "kalk": (2700, 0, 3400, 1200), "natur": (3400, 0, 4096, 900),
        "minne": (0, 1200, 1300, 2048), "platta": (1300, 900, 2100, 1500), "plat": (2100, 900, 2420, 1300), "skylt": (2440, 900, 2690, 1080),
        **{f"{n}_ren": (1300 + 512 * i, 1536, 1812 + 512 * i, 2048) for i, n in enumerate(("svart", "gra", "rod", "kalk", "natur"))}}


def uv(n, x, y):
    """x, y = 0..1 i rutan, nedifrån vänster."""
    a, b, c, d = RUTA[n]
    return (a + 2 + (c - a - 4) * x) / W, 1 - (d - 2 - (d - b - 4) * y) / H


if __name__ == "__main__":
    rng = np.random.default_rng(31)
    F = "C:/Windows/Fonts/"
    T = Image.new("L", (W * SS, H * SS), 0)
    D = ImageDraw.Draw(T)

    def text(n, rader, font):
        """rader = (y i meter från rutans överkant, höjd i mm, text)."""
        a, b, c, d = RUTA[n]
        for y, h, s in rader:
            f = ImageFont.truetype(F + font, int(h * SS * 1.38))
            D.text(((a + c) / 2 * SS, (b + y * 1000) * SS), s, 255, f, "mm")

    def rak(n, P, b):
        a, y0, c, _ = RUTA[n]
        D.line([(((a + c) / 2 + x * 1000) * SS, (y0 + y * 1000) * SS) for x, y in P], 255, int(b * 1000 * SS), "curve")

    def kors(n, y, h, b=.016):
        rak(n, [(0, y - h / 2), (0, y + h / 2)], b), rak(n, [(-h * .30, y - h * .18), (h * .30, y - h * .18)], b)

    def kvist(n, x, y, s, sg):
        """Liten lagerkvist."""
        P = [(x + sg * s * t, y - s * .35 * np.sin(t * 2.2)) for t in np.linspace(0, 1, 14)]
        rak(n, P, .004)
        for i in range(2, 14, 2):
            for q in (-1, 1):
                (px, py), l = P[i], s * .20
                rak(n, [(px, py), (px + sg * l * .75, py + q * l * .55)], .011 * s / .16)
    kors("svart", .21, .15)
    text("svart", ((.38, 34, "LANTBRUKAREN"), (.47, 50, "ELOF TALLHED"), (.555, 38, "* 1868   † 1931"), (.665, 34, "HUSTRUN"), (.75, 50, "HULDA"), (.835, 38, "* 1874   † 1952"), (.98, 34, "SOLHAGA")), "BOOKOSB.TTF")
    kvist("svart", .03, 1.08, .15, 1), kvist("svart", -.03, 1.08, .15, -1)
    kvist("gra", .06, .22, .20, 1), kvist("gra", -.06, .22, .20, -1)
    text("gra", ((.36, 40, "FAMILJEN"), (.47, 74, "MÅSVIK"), (.62, 36, "AUGUST  1891 – 1963"), (.70, 36, "ANNA  1896 – 1978")), "georgiab.ttf")
    text("rod", ((.27, 58, "SVEN RÖNNHED"), (.36, 36, "1911 – 1984"), (.49, 58, "MÄRTA"), (.58, 36, "1914 – 1987")), "georgia.ttf")
    kors("rod", .13, .10, .010)
    text("kalk", ((.26, 40, "Här hvilar"), (.36, 34, "Nämndemannen"), (.46, 50, "Anders"), (.535, 50, "i Stenhult"), (.64, 34, "född 1788"), (.70, 34, "död 1851"), (.82, 28, "Saliga äro de"), (.87, 28, "som hafva frid")), "GARABD.TTF")
    kors("kalk", .14, .11, .012)
    text("natur", ((.30, 32, "SMEDEN"), (.39, 46, "KARL JÄRNVIK"), (.475, 34, "* 1902   † 1971"), (.585, 32, "VILA I FRID")), "BOOKOSB.TTF")
    text("minne", ((.42, 84, "MINNESLUND"),), "georgia.ttf")
    kvist("minne", .05, .27, .24, 1), kvist("minne", -.05, .27, .24, -1)
    rak("minne", [(-.22, .54), (.22, .54)], .006)
    text("platta", ((.22, 44, "GRETA GRANÅS"), (.32, 34, "1902 – 1977"), (.44, 28, "ALLTID SAKNAD")), "georgiab.ttf")
    text("plat", ((.11, 24, "E. M."), (.17, 27, "TALLHED"), (.235, 21, "1839 – 1902"), (.29, 18, "Frid")), "BOOKOSB.TTF")
    text("skylt", ((.052, 21, "HÄNG GÄRNA"), (.090, 21, "TILLBAKA"), (.128, 21, "KANNAN")), "arialbd.ttf")
    if len(sys.argv) > 2 and sys.argv[2] == "text":                         # bara var texten står, med marginal: där får ingen lav växa (slitage.py)
        T.resize((W // 2, H // 2), Image.BOX).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(3)).save(Path(sys.argv[1]) / "gravtext.png")
        raise SystemExit
    m = np.asarray(T.resize((W, H), Image.BOX), np.float32) / 255
    djup = np.asarray(T.resize((W, H), Image.BOX).filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255

    def g(sk, det=1):
        ut, amp, tot = 0, 1., 0
        for o in range(det):
            n = max(2, int(W / (sk / 2 ** o)))
            ut = ut + amp * np.asarray(Image.fromarray(rng.random((max(2, n // 2), n)).astype("f4")).resize((W, H), Image.BICUBIC))
            tot, amp = tot + amp, amp * .55
        return ut / tot
    n_ = lambda s: (lambda k: (k - k.mean()) / k.std())(np.asarray(Image.fromarray((rng.random((H, W)) * 255).astype("u1")).filter(ImageFilter.GaussianBlur(s)), "f4"))
    k1, k2, stor, mel, fin = n_(1.3), n_(2.4), g(700, 5), g(150, 4), g(40, 3)
    Y = np.zeros((H, W), "f4")                                              # 0 överst i varje ruta, 1 nederst
    f, ru, me, h = np.zeros((H, W, 3), "f4"), np.zeros((H, W), "f4"), np.zeros((H, W), "f4"), np.zeros((H, W), "f4")
    BAS = {"svart": ((.026, .027, .030), (.055, .056, .060), (.010, .010, .012), .24, .05), "gra": ((.215, .208, .195), (.32, .31, .295), (.05, .05, .05), .74, .5), "rod": ((.150, .070, .055), (.215, .125, .100), (.035, .028, .028), .46, .15),
           "kalk": ((.205, .188, .152), (.235, .215, .18), (.14, .128, .10), .90, .8), "natur": ((.155, .148, .138), (.23, .22, .205), (.06, .06, .058), .84, .9), "minne": ((.170, .162, .150), (.25, .24, .225), (.07, .068, .066), .80, .8), "platta": ((.10, .10, .105), (.17, .17, .175), (.03, .03, .03), .36, .1)}
    # texten: (färg, strävhet, metall, djup)
    TXT = {"svart": ((.44, .30, .095), .50, .35, 3.), "gra": ((.022, .030, .032), .7, 0, 5.), "rod": ((.44, .30, .095), .50, .35, 3.), "kalk": ((.062, .055, .044), .95, 0, 5.), "natur": ((.040, .040, .040), .8, 0, 5.), "minne": ((.050, .050, .048), .8, 0, 6.), "platta": ((.50, .49, .46), .8, 0, 3.)}
    PAT = {"svart": .10, "gra": .45, "rod": .16, "kalk": 1., "natur": .7, "minne": .5, "platta": .35}
    for n, (a, b, c, d) in RUTA.items():
        q = np.s_[b:d, a:c]
        s = n.replace("_ren", "")
        yy = np.linspace(0, 1, d - b)[:, None] if "_ren" not in n else np.full((d - b, 1), .35)
        if s in ("plat", "skylt"):
            t = m[q][..., None]
            bas, tx = ((.030, .031, .033), (.52, .50, .44)) if s == "plat" else ((.62, .60, .52), (.035, .10, .055))
            ram = np.zeros((d - b, c - a))
            if s == "skylt":
                ram[8:-8, 8:-8] = 1
                ram[13:-13, 13:-13] = 0
            t = np.maximum(t, ram[..., None])
            f[q] = (np.array(bas) * (1 - t) + np.array(tx) * t) * (.82 + .3 * mel[q])[..., None]
            ru[q], h[q] = .55, 2.5 * djup[q] + .25 * fin[q]
            continue
        A, B, C, r, gr = BAS[s]
        l, mk = np.clip((k1[q] - .3) * 1.1, 0, 1)[..., None], np.clip((-k2[q] - .8) * 1.3, 0, .85)[..., None]
        F_ = np.array(A) * (1 - l) + np.array(B) * l
        F_ = (F_ * (1 - mk) + np.array(C) * mk) * (.72 + .56 * stor[q])[..., None]
        t = np.clip(m[q] * (1 - np.clip((mel[q] - .58) * 5, 0, .32) * PAT[s] ** .5), 0, 1)[..., None]      # målningen är lite nött
        tc, tr, tm, tj = TXT[s]
        F_ = F_ * (1 - t) + np.array(tc) * (.8 + .4 * fin[q])[..., None] * t
        p = PAT[s]
        lav = np.clip((mel[q] - .60) / .05, 0, 1) * np.clip((stor[q] - .50) / .08, 0, 1) * p * .75
        gron = np.clip((yy - .72) / .30 + (fin[q] - .55) * 1.2, 0, 1) * p * .55
        rinn = np.clip(1 - yy * 6 + (fin[q] - .5) * 2, 0, 1) * .25 * p                              # mörkare överst där regnet står på
        for a_, c_ in ((lav, (.25, .255, .215)), (gron, (.075, .085, .045)), (rinn, (.06, .06, .05))):
            F_ = F_ * (1 - a_[..., None]) + np.array(c_) * a_[..., None]
        f[q] = F_
        ru[q] = np.clip(r + .10 * (mel[q] - .5) + .35 * (lav + gron), .1, 1) * (1 - t[..., 0]) + tr * t[..., 0]
        me[q] = tm * t[..., 0] * (1 - lav)
        h[q] = gr * (1.0 * mel[q] + .8 * fin[q] + .30 * np.clip(k1[q], -2, 2)) * 1.4 - tj * djup[q]
    dx, dy = np.gradient(h, axis=1), np.gradient(h, axis=0)
    l = np.sqrt(dx * dx + dy * dy + 1)
    sr = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055)
    b8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype("uint8")
    ut = Path(sys.argv[1])
    Image.fromarray(b8(np.dstack([sr(f), ru])), "RGBA").save(ut / "SO_Miljo_Grav_BCR.tif", compression=None)
    Image.fromarray(b8(np.dstack([.5 - dx / l * .5, .5 + dy / l * .5, me, 1 - .3 * djup])), "RGBA").save(ut / "SO_Miljo_Grav_NMO.tif", compression=None)
    if len(sys.argv) > 2:
        Image.fromarray(b8(sr(f))).resize((2048, 1024)).save(sys.argv[2])
    print("GRAV OK")
