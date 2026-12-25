r"""CIPCA: reklamatlas SO_Butik_Reklam (8 stående affischer 512x724, 4 banderoller 1024x300).
Motiven i tools\butik\motiv\ är gjorda med Nano Banana 3 via PixelDojo (2026-12-22), utan text och varumärken; all text läggs på här.
    python tools\butik\make_reklam.py     (kör även make_textures.py och lägger till "r:..." i atlas.json)"""
import json, math
from PIL import Image, ImageDraw, ImageOps
import make_textures as M

S, K = 2048, 2
GREEN, RED, WHITE, DARK = M.GREEN, M.RED, M.WHITE, (40, 34, 30)
atlas = Image.new("RGB", (S, S), WHITE)
REG = {}


class Pic:
    """Ritytan i atlaspixlar, dubbelt förstorad för mjuka kanter."""
    def __init__(self, w, h, photo, ph):
        self.w, self.h = w, h
        self.im = Image.new("RGB", (w * K, h * K), WHITE)
        src = Image.open(M.HERE / "motiv" / f"{photo}.png").convert("RGB")
        self.im.paste(ImageOps.fit(src, (w * K, ph * K), Image.LANCZOS, centering=(0, .5)), (0, 0))
        self.d = ImageDraw.Draw(self.im)

    def s(self, v):
        return [c * K for c in v]

    def text(self, box, t, col, mx=200, shadow=None):
        if shadow:
            M.fit(self.d, self.s([c + 2 for c in box]), t, shadow, mx=mx * K)
        M.fit(self.d, self.s(box), t, col, mx=mx * K)

    def price(self, cx, cy, r, t, sub=""):
        for rr, col in ((r + 5, WHITE), (r, RED)):
            self.d.polygon([((cx + (rr if i % 2 else rr * .88) * math.cos(i * math.pi / 14)) * K,
                             (cy + (rr if i % 2 else rr * .88) * math.sin(i * math.pi / 14)) * K) for i in range(28)], fill=col)
        self.text((cx - r * .72, cy - r * .42, cx + r * .72, cy + r * (.25 if sub else .42)), t, WHITE, 120)
        if sub:
            self.text((cx - r * .55, cy + r * .28, cx + r * .55, cy + r * .6), sub, WHITE, 40)

    def brand(self, x, y, w):
        g = w * .015; b = (w - 4 * g) / 5
        for i, t in enumerate("CIPCA"):
            a = x + i * (b + g)
            self.d.rounded_rectangle(self.s((a, y, a + b, y + b * .95)), radius=b * .16 * K, fill=GREEN if i % 2 == 0 else RED)
            self.text((a + b * .14, y + b * .12, a + b * .86, y + b * .83), t, WHITE)

    def save(self, name, x, y):
        atlas.paste(self.im.resize((self.w, self.h), Image.LANCZOS), (x, y))
        REG["r:" + name] = [x / S, 1 - (y + self.h) / S, (x + self.w) / S, 1 - y / S, self.w, self.h]


# namn, rubrik, färg, skugga, vara, pris, enhet, prisbubblans plats
POST = [("falukorv", "MIDDAGEN\nÄR RÄDDAD", RED, None, "Falukorv i ring 800 g", "25:-", "ringen", (425, 215)),
        ("kaffe", "DAGS FÖR\nPÅTÅR?", WHITE, None, "Bryggkaffe mellanrost 500 g", "19:90", "paketet", (400, 250)),
        ("sill", "SILL OCH\nFÄRSKPOTATIS", GREEN, None, "Inlagd löksill, burk", "29:90", "burken", (84, 290)),
        ("bullar", "NYBAKAT\nVARJE DAG", WHITE, None, "Kanelbullar från bageriet", "5:-", "styck", (80, 225)),
        ("mjolk", "ETT GLAS\nOM DAGEN", WHITE, (20, 50, 20), "Färsk mjölk 1 liter", "7:50", "litern", (84, 235)),
        ("applen", "SVENSKA\nÄPPLEN", GREEN, None, "Klass 1, röda och gröna", "14:90", "per kilo", (84, 235)),
        ("glass", "SOMMAREN\nÄR HÄR", RED, None, "Glass i strut och på pinne", "9:-", "från", (428, 215)),
        ("knacke", "KNÄCK\nHELA DAGEN", WHITE, None, "Rågknäcke, runda kakor", "16:90", "paketet", (80, 215))]
BAN = [("konserver", "TA 3 BETALA FÖR 2", "Gäller alla konserver", WHITE, "3 för 2", ""),
       ("godis", "LÖRDAGSGODIS", "Plocka själv, över 60 sorter", RED, "6:90", "per hekto"),
       ("pant", "PANTA HÄR", "Lämna burkar och flaskor i kassan", WHITE, "50 öre", "burken"),
       ("fredagsmys", "FREDAGSMYS!", "Tacos, chips och dipp", WHITE, "10:-", "från")]
for i, (n, head, c, sh, vara, pr, en, pos) in enumerate(POST):
    p = Pic(512, 724, n, 640)
    p.text((30, 18, 482, 142), head, c, 90, sh)
    p.price(*pos, 66, pr, en)
    p.d.rectangle(p.s((0, 640, 512, 724)), fill=WHITE); p.d.rectangle(p.s((0, 640, 512, 645)), fill=RED if i % 2 else GREEN)
    p.brand(20, 660, 220); p.text((262, 656, 494, 712), vara, DARK, 30)
    p.save(n, i % 4 * 512, i // 4 * 724)
for i, (n, head, sub, c, pr, en) in enumerate(BAN):
    p = Pic(1024, 300, n, 300)
    p.text((385, 26, 800, 142), head, c, 100); p.text((385, 150, 800, 200), sub, c, 42)
    p.d.rounded_rectangle(p.s((464, 218, 722, 288)), radius=8 * K, fill=WHITE); p.brand(474, 230, 238)
    p.price(908, 150, 98, pr, en)
    p.save(n, i % 2 * 1024, 1448 + i // 2 * 300)

M.save(atlas, "SO_Butik_Reklam", 140)
f = M.HERE / "atlas.json"
f.write_text(json.dumps(json.loads(f.read_text(encoding="utf-8")) | REG, indent=1), encoding="utf-8")
print("REKLAM OK", len(REG))
