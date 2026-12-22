"""Opacitetskarta (1024², L) för skolans text: SKOLA-skylt + klotter i vit sprayfärg.
Texterna läggs i samma rutor som vanilla Graffiti_01_A använder, så att vanilla-meshernas UV
(Pamatujeme, FIA, Peace, Everon) visar dem. Rutorna är mätta ur vanilla-atlasen (dilaterade kluster)."""
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "mod/SkandinaviskaObjekt/Assets/Structures/Houses/Nordic/Skola/Data/SO_Skola_Text_A.tif"
F = "C:/Windows/Fonts/"
random.seed(2002)
W = 1024
img = Image.new("L", (W, W), 0)

def fit(text, font_file, box, lines=None, spacing=0.15):
    x0, y0, x1, y1 = box
    rows = lines or [text]
    size = 300
    while size > 8:
        f = ImageFont.truetype(F + font_file, size)
        ws = [f.getbbox(r) for r in rows]
        tw = max(b[2] - b[0] for b in ws); lh = max(b[3] - b[1] for b in ws)
        th = lh * len(rows) + lh * spacing * (len(rows) - 1)
        if tw <= x1 - x0 and th <= y1 - y0:
            return f, rows, ws, lh, th
        size -= 2

def draw_text(layer, text, font_file, box, lines=None):
    f, rows, ws, lh, th = fit(text, font_file, box, lines)
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box
    y = y0 + ((y1 - y0) - th) / 2
    for r, b in zip(rows, ws):
        x = x0 + ((x1 - x0) - (b[2] - b[0])) / 2 - b[0]
        d.text((x, y - b[1]), r, font=f, fill=255)
        y += lh * 1.15

def spray(layer):
    """Sprayad kant: mjuk kant, overspray-prickar och några rinnande droppar."""
    soft = layer.filter(ImageFilter.GaussianBlur(2.2))
    halo = layer.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.35))
    noise = Image.effect_noise((W, W), 60).point(lambda v: 255 if v > 205 else 0)
    dots = ImageChops.multiply(layer.filter(ImageFilter.MaxFilter(15)), noise).point(lambda v: v // 3)
    out = ImageChops.lighter(ImageChops.lighter(soft, halo), dots)
    d = ImageDraw.Draw(out)
    px = layer.load()
    bbox = layer.getbbox()
    for _ in range(6):  # droppar från botten av bokstäverna
        for _t in range(200):
            x = random.randint(bbox[0], bbox[2] - 1); y = random.randint(bbox[1], bbox[3] - 1)
            if px[x, y] > 200 and (y + 3 >= W or px[x, y + 3] == 0):
                L = random.randint(12, 45)
                d.line([(x, y), (x, y + L)], fill=200, width=random.choice((2, 3)))
                d.ellipse([x - 2, y + L - 2, x + 2, y + L + 2], fill=200)
                break
    return out

# SKOLA: rak, tydlig skylttext (bokstäver på fasad) i Pamatujeme-rutan 621-986 x 555-712
sk = Image.new("L", (W, W), 0)
draw_text(sk, "SKOLA", "arialbd.ttf", (640, 575, 968, 692))
img = ImageChops.lighter(img, sk)
# klotter
for text, font, box, lines in [
    ("snopp", "Inkfree.ttf", (780, 80, 992, 230), None),                       # FIA 756-1012 x 52-256
    ("snippa", "segoeprb.ttf", (392, 720, 642, 890), None),                    # Peace 370-662 x 639-968
    ("Tubalainen", "Inkfree.ttf", (70, 40, 440, 290), ["Tubalainen", "was here", "2002"]),  # Everon
]:
    lay = Image.new("L", (W, W), 0)
    draw_text(lay, text, font, box, lines)
    lay = lay.filter(ImageFilter.MaxFilter(7))  # tjockare spraydrag
    img = ImageChops.lighter(img, spray(lay))
# Hjärta med pil, ritat med kulspetspenna, i Anarchy-rutan 683-1002 x 710-1020 (eget mörkt material)
import math
pen = Image.new("L", (W, W), 0)
d = ImageDraw.Draw(pen)
cx, cy, R = 842, 862, 118
pts = []
for i in range(0, 361, 3):
    t = math.radians(i)
    x = 16 * math.sin(t) ** 3
    y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
    pts.append((cx + x * R / 17 + random.uniform(-1.2, 1.2), cy + y * R / 17 - 8 + random.uniform(-1.2, 1.2)))
for k in range(2):  # dragen två gånger, lite ojämnt, som med penna
    d.line([(x + k * 1.5, y + k) for x, y in pts], fill=245, width=5)
# pil genom hjärtat, nere till vänster -> uppe till höger
ax0, ay0, ax1, ay1 = 700, 965, 990, 745
d.line([(ax0, ay0), (ax1, ay1)], fill=235, width=4)
ang = math.atan2(ay1 - ay0, ax1 - ax0)
for s_ in (+1, -1):
    a2 = ang + math.pi - s_ * 0.45
    d.line([(ax1, ay1), (ax1 + 28 * math.cos(a2), ay1 + 28 * math.sin(a2))], fill=235, width=4)
for j in range(3):  # fjädrar
    bx, by = ax0 + 14 * j * math.cos(ang), ay0 + 14 * j * math.sin(ang)
    for s_ in (+1, -1):
        a2 = ang + math.pi - s_ * 0.7
        d.line([(bx, by), (bx + 20 * math.cos(a2), by + 20 * math.sin(a2))], fill=235, width=3)
f = ImageFont.truetype(F + "segoeprb.ttf", 40)
for txt, yy in (("Mattsson", 812), ("Anissa", 900)):
    b = f.getbbox(txt); d.text((cx - (b[2] - b[0]) / 2 - b[0], yy - b[1]), txt, font=f, fill=235)
# litet hjärta mellan namnen
hp = [(cx + 16 * math.sin(math.radians(i)) ** 3 * 1.1, 870 - (13 * math.cos(math.radians(i)) - 5 * math.cos(2 * math.radians(i)) - 2 * math.cos(3 * math.radians(i)) - math.cos(4 * math.radians(i))) * 1.1) for i in range(0, 361, 10)]
d.polygon(hp, fill=235)
pen = pen.filter(ImageFilter.GaussianBlur(0.8))
img = ImageChops.lighter(img, pen)
img.convert("RGB").save(OUT, compression=None)
img.resize((512, 512)).save(ROOT / ".tmp/skola/graf/my_atlas.png")
print("wrote", OUT)


# --- Easter eggs: fler atlaser med samma fem rutor (B, C, D) -------------------------------------
SLOTS = {"PAM": (640, 575, 968, 692), "FIA": (780, 80, 992, 230), "PEACE": (392, 690, 642, 920),
         "EVERON": (70, 40, 440, 290), "ANAR": (700, 730, 985, 1005)}
EGGS = {
    "B": [("PAM", ["ImCrimson åker", "inte buss!"], "segoeprb.ttf", "spray"),
          ("EVERON", ["Manfred", "älskar julmust!"], "Inkfree.ttf", "spray"),
          ("FIA", ["Ares kan", "inte cykla!"], "segoeprb.ttf", "spray"),
          ("PEACE", ["Walish", "är på", "rymmen!"], "Inkfree.ttf", "spray"),
          ("ANAR", ["Kontrolldon", "grillar", "fläskfilé"], "segoeprb.ttf", "spray")],
    "C": [("PAM", ["Weasel gillar", "trehjulingar"], "Inkfree.ttf", "spray"),
          ("EVERON", ["Kefflo dricker", "aldrig RedBull!"], "segoeprb.ttf", "spray"),
          ("FIA", ["William gillar", "inte koldolmar"], "Inkfree.ttf", "pen"),
          ("PEACE", ["Anton", "tror han", "är tysk"], "Inkfree.ttf", "pen"),
          ("ANAR", ["Lukas", "är en", "mjukis"], "segoeprb.ttf", "pen")],
    "D": [("PAM", ["Basun kan inte", "reglementet"], "Inkfree.ttf", "pen")],
}
# personal-klottret (tools\skola\personal_klotter.json, gjort av personal.py): fler atlaser D..O
import json, textwrap
PK = ROOT / "tools/skola/personal_klotter.json"
if PK.exists():
    for o in json.load(open(PK, encoding="utf-8")):
        n = 2 if o["ruta"] in ("PAM", "EVERON") else 3
        w = max(8, -(-len(o["text"]) // n))
        lines = textwrap.wrap(o["text"], w, break_long_words=False, break_on_hyphens=False) or [o["text"]]
        while len(lines) > n:
            w += 2
            lines = textwrap.wrap(o["text"], w, break_long_words=False, break_on_hyphens=False)
        EGGS.setdefault(o["atlas"], []).append((o["ruta"], lines, o["font"], o["stil"]))
for atlas, items in EGGS.items():
    a = Image.new("L", (W, W), 0)
    for slot, lines, font, style in items:
        lay = Image.new("L", (W, W), 0)
        draw_text(lay, lines[0], font, SLOTS[slot], lines if len(lines) > 1 else None)
        if style == "spray":
            lay = spray(lay.filter(ImageFilter.MaxFilter(3)))
        else:
            lay = lay.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
        a = ImageChops.lighter(a, lay)
    o = OUT.with_name(f"SO_Skola_Klotter{atlas}_A.tif")
    a.convert("RGB").save(o, compression=None)
    a.resize((512, 512)).save(ROOT / f".tmp/skola/graf/atlas_{atlas}.png")
    print("wrote", o)
