"""Round 2 of Swedish props, all own designs drawn here (no source images):
posters (A1, A3), postcards for the table photo frame, and rag rugs (trasmattor).
Writes PNG motifs into argv[1].   python tools/tavlor/omgang2.py .tmp/tavlor/src2
"""
import sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
F = 'C:/Windows/Fonts/'
rnd = random.Random(2026)


def font(name, size):
    return ImageFont.truetype(F + name, size)


def ctext(d, y, text, f, fill, W, stroke=0, sfill=None):
    b = d.textbbox((0, 0), text, font=f, stroke_width=stroke)
    d.text(((W - (b[2] - b[0])) / 2 - b[0], y - b[1]), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return y + (b[3] - b[1])


def fit_font(d, text, name, W, maxsize):
    s = maxsize
    while s > 10:
        f = font(name, s)
        b = d.textbbox((0, 0), text, font=f)
        if b[2] - b[0] <= W:
            return f
        s -= 2
    return font(name, 10)


def paper(im, amount=14, seed=0):
    """Printed-paper look: grain + slight vignette + soft blur."""
    w, h = im.size
    n = Image.effect_noise((w, h), amount).convert('L')
    n = n.point(lambda v: 128 + (v - 128) // 3)
    im = ImageChops.overlay(im.convert('RGB'), Image.merge('RGB', [n] * 3))
    v = Image.new('L', (w, h), 0)
    ImageDraw.Draw(v).ellipse([-w * 0.2, -h * 0.15, w * 1.2, h * 1.15], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(w // 8))
    dark = Image.new('RGB', (w, h), (60, 50, 40))
    im = Image.composite(im, Image.blend(im, dark, 0.25), v)
    return im.filter(ImageFilter.GaussianBlur(0.7))


def red_house(d, x, y, s, door=True):
    """Falu-red cottage with white corners, own simple drawing. (x,y) = bottom left, s = width."""
    w, h = s, s * 0.55
    red, white, roof = (150, 32, 26), (240, 236, 226), (52, 44, 42)
    d.rectangle([x, y - h, x + w, y], fill=red)
    d.polygon([(x - s * 0.05, y - h), (x + w / 2, y - h - s * 0.32), (x + w + s * 0.05, y - h)], fill=roof)
    d.rectangle([x, y - h, x + s * 0.04, y], fill=white)
    d.rectangle([x + w - s * 0.04, y - h, x + w, y], fill=white)
    for wx in (0.16, 0.66):
        d.rectangle([x + w * wx, y - h * 0.72, x + w * wx + s * 0.16, y - h * 0.3], fill=white)
        d.rectangle([x + w * wx + s * 0.02, y - h * 0.69, x + w * wx + s * 0.14, y - h * 0.33], fill=(70, 90, 110))
        d.line([x + w * wx + s * 0.08, y - h * 0.69, x + w * wx + s * 0.08, y - h * 0.33], fill=white, width=max(2, int(s * 0.012)))
    if door:
        d.rectangle([x + w * 0.44, y - h * 0.62, x + w * 0.56, y], fill=white)
        d.rectangle([x + w * 0.455, y - h * 0.59, x + w * 0.545, y], fill=(30, 70, 50))
    d.rectangle([x + w * 0.7, y - h - s * 0.26, x + w * 0.78, y - h - s * 0.08], fill=(120, 40, 30))


def maypole(d, cx, base, s, col=(40, 90, 40)):
    """Own midsommarstång: pole, cross bar, two rings, greenery dots."""
    lw = max(4, int(s * 0.05))
    d.line([cx, base, cx, base - s], fill=col, width=lw)
    d.line([cx - s * 0.32, base - s * 0.74, cx + s * 0.32, base - s * 0.74], fill=col, width=lw)
    for sx in (-1, 1):
        r = s * 0.12
        d.ellipse([cx + sx * s * 0.32 - r, base - s * 0.74, cx + sx * s * 0.32 + r, base - s * 0.74 + 2 * r], outline=col, width=lw)
    for i in range(40):
        yy = base - rnd.uniform(0.05, 1.0) * s
        d.ellipse([cx - lw, yy - lw, cx + lw, yy + lw], fill=(70, 140, 60))
    d.ellipse([cx - lw * 1.4, base - s - lw * 1.4, cx + lw * 1.4, base - s + lw * 1.4], fill=(220, 180, 40))


# ------------------------------------------------------------------------------------------- A1
def poster_midsommar(W=1400, H=1980):
    im = Image.new('RGB', (W, H), (247, 238, 205)); d = ImageDraw.Draw(im)
    d.rectangle([0, int(H * 0.62), W, H], fill=(110, 160, 70))
    for i in range(300):                                    # meadow flowers
        x, y = rnd.uniform(0, W), rnd.uniform(H * 0.64, H * 0.98)
        c = rnd.choice([(250, 250, 250), (240, 200, 40), (180, 60, 160), (60, 90, 190)])
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=c)
    d.ellipse([W * 0.62, H * 0.08, W * 0.9, H * 0.08 + W * 0.28], fill=(244, 196, 60))
    maypole(d, W / 2, H * 0.74, H * 0.5, (36, 80, 36))
    for i in range(10):                                     # dancers: simple figures round the pole
        a = i / 10 * 2 * math.pi
        x = W / 2 + math.cos(a) * W * 0.34; y = H * 0.76 + math.sin(a) * H * 0.05
        c = [(200, 40, 40), (40, 70, 160), (250, 250, 250), (230, 180, 30)][i % 4]
        d.polygon([(x - 26, y + 70), (x + 26, y + 70), (x + 12, y), (x - 12, y)], fill=c)
        d.ellipse([x - 13, y - 30, x + 13, y - 4], fill=(240, 200, 170))
    y = ctext(d, 90, 'MIDSOMMAR', font('bahnschrift.ttf', 210), (30, 60, 130), W)
    ctext(d, y + 40, 'Fest i bygdegården', font('georgiai.ttf', 90), (30, 60, 130), W)
    d.rectangle([0, H - 300, W, H], fill=(30, 60, 130))
    yy = ctext(d, H - 270, 'Dans kring stången · Lotteri · Kaffe', font('bahnschrift.ttf', 70), (250, 220, 60), W)
    ctext(d, yy + 40, 'LÖRDAG KL. 14  ·  ALLA ÄR VÄLKOMNA', font('bahnschrift.ttf', 64), (255, 255, 255), W)
    return paper(im)


def poster_norrland(W=1400, H=1980):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):                                      # midnight-sun sky
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(250 - 60 * t), int(170 - 40 * t), int(120 + 40 * t)))
    d.ellipse([W * 0.36, H * 0.30, W * 0.64, H * 0.30 + W * 0.28], fill=(255, 226, 120))
    layers = [((90, 80, 130), 0.52, 0.12), ((60, 60, 100), 0.6, 0.09), ((40, 48, 70), 0.68, 0.06)]
    for col, base, amp in layers:
        pts = [(0, H)]
        for x in range(0, W + 50, 50):
            pts.append((x, H * base - abs(math.sin(x / W * 5.1 + base * 7)) * H * amp - rnd.uniform(0, 12)))
        pts.append((W, H)); d.polygon(pts, fill=col)
    d.rectangle([0, H * 0.74, W, H], fill=(36, 58, 78))      # lake
    for i in range(60):
        y = rnd.uniform(H * 0.75, H * 0.9)
        d.line([W * 0.42 + rnd.uniform(-60, 60), y, W * 0.58 + rnd.uniform(-60, 60), y], fill=(240, 200, 110), width=4)
    for x in range(0, W, 70):                                # spruce silhouettes
        h = rnd.uniform(140, 260)
        d.polygon([(x, H * 0.75), (x + 30, H * 0.75 - h), (x + 60, H * 0.75)], fill=(20, 30, 30))
    ctext(d, 80, 'NORRLAND', font('bahnschrift.ttf', 230), (40, 40, 80), W)
    ctext(d, 340, 'Midnattssolens land', font('georgiai.ttf', 92), (40, 40, 80), W)
    ctext(d, H - 150, 'RES MED TÅG NORRUT', font('bahnschrift.ttf', 76), (250, 230, 170), W)
    return paper(im)


def poster_dansband(W=1400, H=1980):
    im = Image.new('RGB', (W, H), (24, 22, 60)); d = ImageDraw.Draw(im)
    for i in range(14):                                     # stage light beams
        a = -0.9 + i * 0.13
        d.polygon([(W / 2, -50), (W / 2 + math.sin(a) * 2600, 2600), (W / 2 + math.sin(a + 0.05) * 2600, 2600)],
                  fill=[(70, 40, 110), (50, 30, 90)][i % 2])
    for i in range(160):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H * 0.55)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 240, 200))
    # dancing couple silhouette (own simple shapes)
    cx, cy = W / 2, H * 0.62
    d.ellipse([cx - 120, cy - 330, cx - 40, cy - 250], fill=(250, 200, 60))
    d.ellipse([cx + 30, cy - 310, cx + 100, cy - 240], fill=(250, 200, 60))
    d.polygon([(cx - 160, cy + 180), (cx - 10, cy + 180), (cx - 40, cy - 240), (cx - 120, cy - 240)], fill=(250, 200, 60))
    d.polygon([(cx - 20, cy + 200), (cx + 230, cy + 200), (cx + 90, cy - 230), (cx + 40, cy - 230)], fill=(230, 70, 120))
    d.line([cx - 60, cy - 160, cx + 60, cy - 170], fill=(250, 200, 60), width=26)
    y = ctext(d, 90, 'DANSBANDS', font('bahnschrift.ttf', 190), (250, 200, 60), W)
    ctext(d, y + 20, 'KVÄLL', font('bahnschrift.ttf', 260), (230, 70, 120), W)
    yy = ctext(d, H - 360, 'i Folkets park', font('georgiai.ttf', 100), (255, 255, 255), W)
    ctext(d, yy + 50, 'LÖRDAG 20–01 · ENTRÉ 80 KR', font('bahnschrift.ttf', 74), (250, 200, 60), W)
    return paper(im)


def poster_flagga(W=1400, H=1980):
    im = Image.new('RGB', (W, H), (240, 236, 224)); d = ImageDraw.Draw(im)
    blue, yel = (0, 82, 147), (254, 204, 0)
    fx0, fy0, fw = W * 0.08, H * 0.22, W * 0.84
    fh = fw * 10 / 16
    d.rectangle([fx0, fy0, fx0 + fw, fy0 + fh], fill=blue)    # flag 5-2-9 x 4-2-4
    u = fw / 16
    d.rectangle([fx0 + 5 * u, fy0, fx0 + 7 * u, fy0 + fh], fill=yel)
    d.rectangle([fx0, fy0 + 4 * u, fx0 + fw, fy0 + 6 * u], fill=yel)
    ctext(d, 90, 'SVERIGES', font('bahnschrift.ttf', 170), blue, W)
    ctext(d, fy0 + fh + 70, 'NATIONALDAG', font('bahnschrift.ttf', 170), blue, W)
    ctext(d, fy0 + fh + 300, '6 JUNI', font('bahnschrift.ttf', 260), (200, 150, 0), W)
    ctext(d, H - 190, 'Flaggan hissas kl. 8 · Kaffe i hembygdsgården', font('georgiai.ttf', 62), blue, W)
    return paper(im)


def poster_socialmoderaterna(W=1400, H=1980):
    """Election poster for a FICTIONAL party. Own logo (a sprouting heart in a ring), own colours
    (teal + coral) chosen to look like neither of the real parties the name plays on."""
    teal, coral, cream = (0, 104, 120), (240, 110, 90), (250, 244, 232)
    im = Image.new('RGB', (W, H), teal); d = ImageDraw.Draw(im)
    d.polygon([(0, H * 0.58), (W, H * 0.46), (W, H), (0, H)], fill=cream)
    cx, cy, R = W / 2, H * 0.36, W * 0.24                    # logo: ring + heart with a sprout
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=cream)
    d.ellipse([cx - R * 0.86, cy - R * 0.86, cx + R * 0.86, cy + R * 0.86], fill=teal)
    r = R * 0.3
    d.ellipse([cx - 2 * r, cy - r * 0.9, cx, cy + r * 1.1], fill=coral)
    d.ellipse([cx, cy - r * 0.9, cx + 2 * r, cy + r * 1.1], fill=coral)
    d.polygon([(cx - 1.95 * r, cy + 0.35 * r), (cx + 1.95 * r, cy + 0.35 * r), (cx, cy + 2.3 * r)], fill=coral)
    d.line([cx, cy - 0.4 * r, cx, cy - 1.9 * r], fill=cream, width=14)
    d.ellipse([cx - 1.0 * r, cy - 2.2 * r, cx, cy - 1.5 * r], fill=cream)
    d.ellipse([cx, cy - 2.5 * r, cx + 1.0 * r, cy - 1.8 * r], fill=cream)
    ctext(d, 90, 'RÖSTA PÅ', font('bahnschrift.ttf', 120), cream, W)
    t = 'SOCIALMODERATERNA'
    ctext(d, H * 0.62, t, fit_font(d, t, 'bahnschrift.ttf', W - 100, 220), teal, W)
    y = ctext(d, H * 0.72, 'Trygghet för alla –', font('georgiai.ttf', 100), (60, 60, 60), W)
    ctext(d, y + 30, 'frihet för var och en', font('georgiai.ttf', 100), (60, 60, 60), W)
    d.rectangle([0, H - 260, W, H], fill=coral)
    ctext(d, H - 205, 'FRAMTIDEN BÖRJAR NU', font('bahnschrift.ttf', 110), cream, W)
    return paper(im)


# ------------------------------------------------------------------------------------------- A3
def poster_krafta(W=1400, H=1980):
    im = Image.new('RGB', (W, H), (14, 26, 52)); d = ImageDraw.Draw(im)
    # moon + paper lanterns
    d.ellipse([W * 0.72, H * 0.15, W * 0.9, H * 0.15 + W * 0.18], fill=(255, 238, 180))
    for i, x in enumerate(range(80, W, 170)):
        y = 520 + 40 * math.sin(i)
        d.line([x, 480, x, y], fill=(200, 200, 200), width=3)
        d.ellipse([x - 55, y, x + 55, y + 120], fill=[(250, 200, 40), (240, 120, 40), (250, 230, 120)][i % 3])
    # crayfish (own drawing): body segments, tail, claws, feelers
    cx, cy, red = W / 2, H * 0.58, (205, 45, 30)
    for k in range(6):
        r = 120 - k * 12
        d.ellipse([cx - r, cy - 240 + k * 90 - r * 0.6, cx + r, cy - 240 + k * 90 + r * 0.6], fill=red, outline=(120, 20, 10), width=6)
    d.polygon([(cx - 140, cy + 330), (cx + 140, cy + 330), (cx, cy + 230)], fill=red)
    for sx in (-1, 1):
        d.line([cx + sx * 60, cy - 300, cx + sx * 200, cy - 470], fill=red, width=34)
        d.ellipse([cx + sx * 200 - 70, cy - 620, cx + sx * 200 + 70, cy - 420], fill=red, outline=(120, 20, 10), width=6)
        d.polygon([(cx + sx * 200, cy - 640), (cx + sx * 240, cy - 700), (cx + sx * 180, cy - 600)], fill=red)
        d.line([cx + sx * 30, cy - 330, cx + sx * 380, cy - 800], fill=red, width=8)
        for j in range(4):
            d.line([cx + sx * 100, cy - 150 + j * 70, cx + sx * 260, cy - 100 + j * 80], fill=red, width=14)
    ctext(d, 70, 'KRÄFTSKIVA', font('bahnschrift.ttf', 210), (250, 200, 50), W)
    ctext(d, H - 330, 'Fredag kl. 19 på gården', font('georgiai.ttf', 92), (255, 255, 255), W)
    ctext(d, H - 190, 'TA MED HATT OCH SNAPSVISA', font('bahnschrift.ttf', 70), (250, 200, 50), W)
    return paper(im)


def poster_allemansratt(W=1400, H=1980):
    im = Image.new('RGB', (W, H), (226, 236, 214)); d = ImageDraw.Draw(im)
    d.rectangle([0, H * 0.55, W, H], fill=(70, 120, 70))
    for x in range(-40, W + 60, 110):
        h = rnd.uniform(400, 700)
        d.polygon([(x, H * 0.62), (x + 60, H * 0.62 - h), (x + 120, H * 0.62)], fill=(30, 70, 45))
    d.polygon([(W * 0.2, H * 0.83), (W * 0.5, H * 0.66), (W * 0.8, H * 0.83)], fill=(220, 120, 40))   # tent
    d.polygon([(W * 0.45, H * 0.83), (W * 0.5, H * 0.72), (W * 0.55, H * 0.83)], fill=(80, 50, 30))
    ctext(d, 100, 'ALLEMANSRÄTTEN', fit_font(d, 'ALLEMANSRÄTTEN', 'bahnschrift.ttf', W - 120, 200), (30, 70, 45), W)
    y = ctext(d, 340, 'Njut av skog och mark –', font('georgiai.ttf', 88), (30, 70, 45), W)
    ctext(d, y + 30, 'lämna platsen som du fann den', font('georgiai.ttf', 80), (30, 70, 45), W)
    d.rectangle([0, H - 230, W, H], fill=(30, 70, 45))
    ctext(d, H - 180, 'TÄLTA EN NATT · ELDA VARSAMT · STÄNG GRINDEN', fit_font(d, 'TÄLTA EN NATT · ELDA VARSAMT · STÄNG GRINDEN', 'bahnschrift.ttf', W - 100, 70), (240, 240, 220), W)
    return paper(im)


def poster_loppis(W=1400, H=1980):
    """All text inside the middle 72 %: the framed version crops 5 % of the width on each side."""
    im = Image.new('RGB', (W, H), (250, 214, 60)); d = ImageDraw.Draw(im); m = W * 0.72
    ctext(d, 200, 'LOPPIS', fit_font(d, 'LOPPIS', 'bahnschrift.ttf', m, 380), (200, 40, 40), W)
    ctext(d, 530, 'i ladan', font('georgiai.ttf', 150), (40, 40, 40), W)
    red_house(d, W * 0.25, H * 0.70, W * 0.50)
    yy = ctext(d, H * 0.75, 'Söndag 10–15', font('bahnschrift.ttf', 130), (40, 40, 40), W)
    ctext(d, yy + 55, 'Porslin · Böcker · Verktyg · Våfflor', fit_font(d, 'Porslin · Böcker · Verktyg · Våfflor', 'georgiai.ttf', m, 70), (40, 40, 40), W)
    for k in range(3):                                      # arrow
        d.polygon([(W * 0.72 + k * 56, H * 0.895), (W * 0.757 + k * 56, H * 0.913), (W * 0.72 + k * 56, H * 0.931)], fill=(200, 40, 40))
    return paper(im)


def poster_fika(W=1400, H=1980):
    im = Image.new('RGB', (W, H), (232, 212, 182)); d = ImageDraw.Draw(im)
    cx, cy = W / 2, H * 0.55
    d.ellipse([cx - 420, cy + 180, cx + 420, cy + 330], fill=(250, 250, 245), outline=(90, 60, 40), width=8)   # saucer
    d.rounded_rectangle([cx - 260, cy - 200, cx + 200, cy + 250], 60, fill=(250, 250, 245), outline=(90, 60, 40), width=10)
    d.ellipse([cx + 150, cy - 100, cx + 330, cy + 120], outline=(90, 60, 40), width=34)
    d.ellipse([cx - 245, cy - 230, cx + 185, cy - 160], fill=(110, 60, 30))
    for k in range(3):                                      # steam
        x = cx - 120 + k * 110
        d.arc([x - 40, cy - 520, x + 40, cy - 300], 100, 260, fill=(150, 120, 100), width=10)
    bx, by = W * 0.18, H * 0.80                             # kanelbulle
    d.ellipse([bx - 130, by - 90, bx + 130, by + 90], fill=(200, 130, 60), outline=(120, 70, 30), width=6)
    for r in (90, 55, 22):
        d.arc([bx - r, by - r * 0.65, bx + r, by + r * 0.65], 0, 330, fill=(130, 70, 30), width=10)
    for i in range(25):                                     # pearl sugar
        px, py = bx - 100 + rnd.uniform(0, 200), by - 55 + rnd.uniform(0, 110)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(250, 250, 245))
    ctext(d, 110, 'DAGS FÖR', font('bahnschrift.ttf', 170), (110, 60, 30), W)
    ctext(d, 300, 'FIKA', font('georgiab.ttf', 300), (180, 50, 40), W)
    ctext(d, H - 170, 'Kaffe 10 kr · Bulle 15 kr', font('georgiai.ttf', 80), (110, 60, 30), W)
    return paper(im)


# ------------------------------------------------------------------------------------------- postcards
def card_frame(im, caption):
    """White photo border with handwritten-style caption."""
    w, h = im.size
    out = Image.new('RGB', (w, h), (240, 236, 222))
    m = int(w * 0.06)
    inner = im.resize((w - 2 * m, h - 2 * m - int(h * 0.1)))
    out.paste(inner, (m, m))
    d = ImageDraw.Draw(out)
    ctext(d, h - int(h * 0.1) - m * 0.4, caption, fit_font(d, caption, 'Gabriola.ttf', w - 2 * m, int(h * 0.075)), (60, 50, 90), w)
    return paper(out, 10)


def scene_stuga(W=748, H=1024):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(130 + 90 * t), int(180 + 50 * t), int(230 - 10 * t)))
    d.rectangle([0, H * 0.58, W, H], fill=(90, 150, 70))
    d.rectangle([0, H * 0.78, W, H], fill=(60, 110, 150))
    for x in range(-20, W, 80):
        d.ellipse([x, H * 0.42, x + 140, H * 0.62], fill=(40, 90, 50))
    red_house(d, W * 0.18, H * 0.66, W * 0.62)
    d.line([W * 0.88, H * 0.66, W * 0.88, H * 0.25], fill=(245, 245, 245), width=8)       # flag pole + flag
    d.rectangle([W * 0.88, H * 0.25, W * 0.98, H * 0.31], fill=(0, 82, 147))
    d.rectangle([W * 0.905, H * 0.25, W * 0.92, H * 0.31], fill=(254, 204, 0))
    d.rectangle([W * 0.88, H * 0.272, W * 0.98, H * 0.288], fill=(254, 204, 0))
    return im


def scene_dalarna(W=748, H=1024):
    im = Image.new('RGB', (W, H), (40, 70, 120)); d = ImageDraw.Draw(im)
    d.rectangle([0, H * 0.7, W, H], fill=(230, 220, 190))
    # small dalahäst (same own outline family as the painting, simpler)
    s = W / 1000
    pts = [(230, 640), (300, 560), (660, 520), (680, 330), (760, 190), (900, 260), (930, 340), (820, 430),
           (835, 640), (800, 1060), (640, 1060), (620, 880), (380, 880), (360, 1060), (215, 1060)]
    d.polygon([(x * s * 0.8 + W * 0.05, y * s * 0.8 + H * 0.05) for x, y in pts], fill=(180, 30, 28))
    d.ellipse([W * 0.33, H * 0.42, W * 0.52, H * 0.52], fill=(50, 120, 70))
    d.ellipse([W * 0.38, H * 0.44, W * 0.47, H * 0.5], fill=(250, 240, 220))
    return im


def scene_midsommarstang(W=748, H=1024):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(170 + 70 * t), int(200 + 30 * t), int(235 - 20 * t)))
    d.rectangle([0, H * 0.7, W, H], fill=(100, 160, 70))
    for x in range(0, W, 60):
        d.ellipse([x - 40, H * 0.55, x + 60, H * 0.72], fill=(50, 100, 55))
    maypole(d, W / 2, H * 0.86, H * 0.62)
    return im


# ------------------------------------------------------------------------------------------- rag rugs
def trasmatta(palette, W=1517, H=980, seed=0):
    r = random.Random(seed)
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    x = 0
    while x < W:                                            # weft bands across the width
        col = r.choice(palette)
        bw = r.choice([14, 20, 28, 40, 70])
        for xx in range(int(x), int(min(W, x + bw)), 4):     # rag strips: slightly varying tone
            j = r.uniform(-14, 14)
            c = tuple(int(max(0, min(255, v + j))) for v in col)
            d.line([(xx, 0), (xx, H)], fill=c, width=4)
        x += bw
    for y in range(0, H, 6):                                # warp threads
        d.line([(0, y), (W, y)], fill=(235, 230, 215), width=1)
    n = Image.effect_noise((W, H), 30).convert('L').filter(ImageFilter.GaussianBlur(1.5))
    im = ImageChops.multiply(im, Image.merge('RGB', [n.point(lambda v: 200 + v // 5)] * 3))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=(220, 215, 200), width=10)     # hemmed edge
    return im.filter(ImageFilter.GaussianBlur(0.6))


JOBS = {
    'affisch_midsommar': poster_midsommar, 'affisch_norrland': poster_norrland,
    'affisch_dansband': poster_dansband, 'affisch_nationaldag': poster_flagga,
    'affisch_kraftskiva': poster_krafta, 'affisch_socialmoderaterna': poster_socialmoderaterna, 'affisch_allemansratten': poster_allemansratt,
    'affisch_loppis': poster_loppis, 'affisch_fika': poster_fika,
    'vykort_stuga': lambda: card_frame(scene_stuga(), 'Sommarstugan'),
    'vykort_dalarna': lambda: card_frame(scene_dalarna(), 'Hälsningar från Dalarna'),
    'vykort_midsommar': lambda: card_frame(scene_midsommarstang(), 'Midsommar'),
    'matta_blavit': lambda: trasmatta([(40, 70, 140), (240, 238, 228), (60, 100, 170), (235, 232, 220)], seed=1),
    'matta_rodgra': lambda: trasmatta([(170, 40, 40), (120, 120, 120), (230, 226, 214), (70, 90, 70), (200, 160, 60)], seed=2),
}

if __name__ == '__main__':
    for k, f in JOBS.items():
        f().save(f'{OUT}/{k}.png'); print(k)
