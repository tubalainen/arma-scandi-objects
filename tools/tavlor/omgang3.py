"""Round 3: ten small table pictures (TablePhotoFrame_01), own Swedish motifs drawn here.
python tools/tavlor/omgang3.py .tmp/tavlor/src2
"""
import sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, __import__('os').path.dirname(__file__))
from omgang2 import card_frame, paper, red_house

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
W, H = 748, 1024


def sky(d, top, bottom, h=H):
    for y in range(int(h)):
        t = y / h
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))


def photo(im, warm=(255, 236, 205)):
    """Old colour photo: warm tint, soft, grain, white border without caption."""
    im = Image.blend(im, Image.new('RGB', im.size, warm), 0.12).filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new('RGB', (W, H), (238, 234, 224))
    m = 34
    out.paste(im.resize((W - 2 * m, H - 2 * m)), (m, m))
    return paper(out, 12)


def spruce(d, x, base, h, col):
    w = h * 0.36
    for k in range(5):
        y0 = base - h + k * h * 0.17
        d.polygon([(x, y0), (x - w * (0.35 + k * 0.16), y0 + h * 0.3), (x + w * (0.35 + k * 0.16), y0 + h * 0.3)], fill=col)
    d.rectangle([x - h * 0.02, base - h * 0.06, x + h * 0.02, base], fill=(60, 40, 30))


def m_norrsken(r):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    sky(d, (8, 14, 40), (20, 40, 70))
    for i in range(220):
        x, y = r.uniform(0, W), r.uniform(0, H * 0.6); d.point((x, y), fill=(240, 240, 255))
    glow = Image.new('L', (W, H), 0); g = ImageDraw.Draw(glow)
    for k in range(3):                                       # aurora curtains
        pts = [(x, H * (0.22 + 0.08 * k) + math.sin(x / 90 + k) * 60) for x in range(0, W + 20, 20)]
        for (x, y) in pts:
            g.line([x, y, x, y + 260], fill=160 - k * 30, width=18)
    glow = glow.filter(ImageFilter.GaussianBlur(22))
    im = Image.composite(Image.new('RGB', (W, H), (90, 255, 170)), im, glow); d = ImageDraw.Draw(im)
    d.rectangle([0, H * 0.78, W, H], fill=(225, 235, 245))
    for x in range(-20, W + 40, 55):
        spruce(d, x, H * 0.8 + r.uniform(-10, 10), r.uniform(160, 260), (10, 18, 22))
    return photo(im, (200, 220, 255))


def m_fyren(r):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    sky(d, (120, 170, 220), (235, 220, 200))
    d.rectangle([0, H * 0.62, W, H], fill=(40, 90, 130))
    for i in range(40):
        y = r.uniform(H * 0.64, H); d.line([r.uniform(0, W), y, r.uniform(0, W), y], fill=(150, 190, 215), width=2)
    d.polygon([(W * 0.3, H * 0.66), (W * 0.55, H * 0.58), (W * 0.95, H * 0.6), (W, H * 0.7), (W * 0.25, H * 0.72)], fill=(150, 130, 120))
    x0, x1, top, base = W * 0.56, W * 0.72, H * 0.2, H * 0.6     # lighthouse with red bands
    for k in range(6):
        ya, yb = top + (base - top) * k / 6, top + (base - top) * (k + 1) / 6
        sh = (k + 1) * 3
        d.polygon([(x0 + (k) * 3, ya), (x1 - k * 3, ya), (x1 - sh, yb), (x0 + sh, yb)], fill=[(240, 240, 235), (190, 30, 30)][k % 2])
    d.rectangle([x0 - 4, top - 60, x1 + 4, top], fill=(50, 50, 55))
    d.rectangle([x0 + 10, top - 50, x1 - 10, top - 10], fill=(255, 230, 140))
    d.polygon([(x0 - 10, top - 60), ((x0 + x1) / 2, top - 120), (x1 + 10, top - 60)], fill=(40, 40, 45))
    return card_frame(im, 'Fyren vid havet')


def m_algen(r):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    sky(d, (230, 200, 160), (250, 235, 200))
    for x in range(-30, W + 40, 60):
        spruce(d, x, H * 0.62, r.uniform(250, 380), (40, 70, 50))
    d.rectangle([0, H * 0.6, W, H], fill=(150, 140, 80))
    for i in range(300):
        x, y = r.uniform(0, W), r.uniform(H * 0.6, H); d.line([x, y, x + r.uniform(-4, 4), y - 14], fill=(110, 110, 60), width=2)
    c = (70, 45, 30); cx, cy = W * 0.5, H * 0.66            # moose silhouette, own drawing
    d.ellipse([cx - 170, cy - 110, cx + 130, cy + 40], fill=c)
    d.polygon([(cx + 100, cy - 90), (cx + 190, cy - 170), (cx + 240, cy - 150), (cx + 200, cy - 60), (cx + 120, cy - 20)], fill=c)
    d.polygon([(cx + 230, cy - 160), (cx + 300, cy - 130), (cx + 290, cy - 100), (cx + 225, cy - 115)], fill=c)
    for lx in (-140, -100, 60, 100):
        d.rectangle([cx + lx, cy, cx + lx + 22, cy + 190], fill=c)
    for s in (-1, 1):                                       # palmate antlers
        bx, by = cx + 205, cy - 175
        d.ellipse([bx - 20 + s * 70 - 50, by - 60, bx - 20 + s * 70 + 50, by - 10], fill=c)
        for k in range(4):
            d.line([bx - 20 + s * (40 + k * 22), by - 50, bx - 20 + s * (50 + k * 26), by - 100], fill=c, width=8)
        d.line([bx, by, bx - 20 + s * 50, by - 35], fill=c, width=14)
    return photo(im)


def m_segelbat(r):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    sky(d, (110, 165, 220), (220, 235, 245))
    for cx, cy in ((W * 0.25, H * 0.15), (W * 0.7, H * 0.25)):
        for k in range(5):
            d.ellipse([cx - 90 + k * 35, cy - 30 - (k % 2) * 25, cx + k * 35, cy + 30], fill=(250, 250, 250))
    d.rectangle([0, H * 0.55, W, H], fill=(35, 95, 150))
    d.polygon([(0, H * 0.55), (W * 0.35, H * 0.5), (W * 0.5, H * 0.55)], fill=(60, 90, 60))       # skerry with pines
    d.polygon([(W * 0.62, H * 0.56), (W * 0.8, H * 0.52), (W, H * 0.53), (W, H * 0.57)], fill=(130, 120, 110))
    for x in (40, 90, 140, 200):
        spruce(d, x, H * 0.53, 90, (30, 60, 40))
    bx, by = W * 0.45, H * 0.78                              # sailing boat
    d.polygon([(bx - 150, by), (bx + 160, by), (bx + 120, by + 50), (bx - 120, by + 50)], fill=(240, 240, 235))
    d.line([bx, by, bx, by - 420], fill=(90, 70, 50), width=8)
    d.polygon([(bx + 6, by - 410), (bx + 6, by - 20), (bx + 200, by - 20)], fill=(250, 250, 245))
    d.polygon([(bx - 6, by - 330), (bx - 6, by - 30), (bx - 150, by - 30)], fill=(235, 235, 230))
    d.rectangle([bx + 6, by - 410, bx + 46, by - 390], fill=(0, 82, 147))
    for i in range(60):
        y = r.uniform(H * 0.58, H); d.line([r.uniform(0, W), y, r.uniform(0, W) * 0.2 + r.uniform(0, W) * 0.8, y], fill=(110, 160, 200), width=2)
    return card_frame(im, 'Skärgården')


def m_lucia(r):
    im = Image.new('RGB', (W, H), (20, 18, 30)); d = ImageDraw.Draw(im)
    glow = Image.new('L', (W, H), 0); g = ImageDraw.Draw(glow)
    xs = [W * 0.2, W * 0.5, W * 0.8]
    for i, x in enumerate(xs):                               # three girls in white with candles
        top = H * (0.32 if i == 1 else 0.4)
        d.polygon([(x - 120, H), (x + 120, H), (x + 70, top + 90), (x - 70, top + 90)], fill=(245, 242, 235))
        d.rectangle([x - 70, top + 220, x + 70, top + 250], fill=(200, 30, 30))
        d.ellipse([x - 48, top, x + 48, top + 110], fill=(240, 205, 175))
        d.rectangle([x - 52, top + 10, x + 52, top + 40], fill=(230, 200, 120) if i else (240, 220, 140))
        if i == 1:                                           # Lucia: candle crown
            d.rectangle([x - 60, top - 10, x + 60, top + 14], fill=(40, 100, 40))
            for k in range(-2, 3):
                cx = x + k * 26
                d.rectangle([cx - 5, top - 55, cx + 5, top - 10], fill=(250, 250, 240))
                g.ellipse([cx - 40, top - 100, cx + 40, top - 20], fill=255)
                d.ellipse([cx - 6, top - 75, cx + 6, top - 55], fill=(255, 220, 90))
        else:                                                # candle in hands
            d.rectangle([x - 6, top + 160, x + 6, top + 230], fill=(250, 250, 240))
            g.ellipse([x - 50, top + 100, x + 50, top + 190], fill=255)
            d.ellipse([x - 7, top + 140, x + 7, top + 162], fill=(255, 220, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(30))
    im = ImageChops.add(im, Image.merge('RGB', [glow, glow.point(lambda v: v * 0.75), glow.point(lambda v: v * 0.3)]))
    return photo(im, (255, 210, 150))


def m_vinterstuga(r):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    sky(d, (40, 60, 110), (150, 120, 160))
    for i in range(150):
        x, y = r.uniform(0, W), r.uniform(0, H * 0.5); d.point((x, y), fill=(255, 255, 255))
    d.rectangle([0, H * 0.62, W, H], fill=(235, 240, 248))
    for x in range(-20, W + 40, 70):
        spruce(d, x, H * 0.63, r.uniform(200, 320), (25, 45, 40))
    red_house(d, W * 0.2, H * 0.74, W * 0.6)
    d.polygon([(W * 0.2 - W * 0.03, H * 0.74 - W * 0.33), (W * 0.5, H * 0.74 - W * 0.33 - W * 0.19), (W * 0.8 + W * 0.03, H * 0.74 - W * 0.33)], fill=(245, 248, 252))
    for wx in (0.16, 0.66):                                  # lit windows
        d.rectangle([W * 0.2 + W * 0.6 * wx + 6, H * 0.74 - W * 0.6 * 0.55 * 0.69 + 4, W * 0.2 + W * 0.6 * wx + W * 0.6 * 0.16 - 6, H * 0.74 - W * 0.6 * 0.55 * 0.33 - 4], fill=(255, 210, 110))
    for i in range(400):
        x, y = r.uniform(0, W), r.uniform(0, H); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(250, 250, 255))
    return card_frame(im, 'God Jul')


def m_blabar(r):
    im = Image.new('RGB', (W, H), (60, 90, 50)); d = ImageDraw.Draw(im)
    for i in range(900):                                      # leaves
        x, y = r.uniform(0, W), r.uniform(0, H)
        a = r.uniform(0, math.pi)
        d.ellipse([x - 24, y - 12, x + 24, y + 12], fill=(r.randint(50, 90), r.randint(110, 150), r.randint(50, 70)))
    for i in range(140):                                      # blueberries and lingonberries
        x, y = r.uniform(30, W - 30), r.uniform(30, H - 30)
        if r.random() < 0.6:
            d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(40, 50, 110)); d.ellipse([x - 7, y - 9, x - 1, y - 3], fill=(120, 130, 190))
        else:
            d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=(200, 30, 35)); d.ellipse([x - 5, y - 6, x - 1, y - 2], fill=(255, 150, 150))
    return photo(im)


def m_bjorkar(r):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    sky(d, (150, 190, 230), (235, 225, 190))
    d.rectangle([0, H * 0.7, W, H], fill=(120, 140, 60))
    for i in range(1200):                                     # autumn foliage
        x, y = r.uniform(0, W), r.uniform(0, H * 0.7)
        d.ellipse([x - 10, y - 8, x + 10, y + 8], fill=r.choice([(230, 180, 40), (240, 200, 70), (210, 140, 30), (180, 160, 50)]))
    for x in (90, 230, 380, 520, 660):                        # birch trunks
        w = r.uniform(26, 40)
        d.rectangle([x - w / 2, 0, x + w / 2, H * 0.78], fill=(240, 238, 230))
        for k in range(16):
            y = r.uniform(0, H * 0.76); d.rectangle([x - w / 2, y, x + r.uniform(-4, w / 2), y + r.uniform(4, 12)], fill=(40, 40, 40))
    for i in range(300):
        x, y = r.uniform(0, W), r.uniform(H * 0.7, H); d.ellipse([x - 6, y - 4, x + 6, y + 4], fill=(220, 160, 40))
    return card_frame(im, 'Höst i björkskogen')


def m_fjall(r):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    sky(d, (250, 190, 130), (250, 225, 190))
    d.ellipse([W * 0.62, H * 0.28, W * 0.82, H * 0.28 + W * 0.2], fill=(255, 235, 160))
    for col, base, amp, ph in (((120, 110, 140), 0.55, 0.22, 0.3), ((80, 80, 110), 0.62, 0.14, 1.7)):
        pts = [(0, H)] + [(x, H * base - abs(math.sin(x / W * 3.4 + ph)) * H * amp) for x in range(0, W + 20, 20)] + [(W, H)]
        d.polygon(pts, fill=col)
        for x, y in pts[1:-1]:                               # snow caps
            if y < H * (base - amp * 0.75):
                d.polygon([(x - 30, y + 40), (x, y), (x + 30, y + 40)], fill=(245, 240, 240))
    d.rectangle([0, H * 0.72, W, H], fill=(60, 80, 60))
    d.rectangle([0, H * 0.8, W, H * 0.9], fill=(70, 100, 130))
    for i in range(40):
        y = r.uniform(H * 0.8, H * 0.9); d.line([W * 0.65 + r.uniform(-40, 40), y, W * 0.8 + r.uniform(-40, 40), y], fill=(250, 210, 140), width=3)
    return photo(im)


def m_eka(r):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    sky(d, (170, 205, 235), (240, 240, 230))
    for x in range(-30, W + 40, 50):
        d.ellipse([x - 50, H * 0.36, x + 70, H * 0.52], fill=(50, 100, 55))
    d.rectangle([0, H * 0.48, W, H], fill=(60, 110, 140))
    for i in range(80):
        y = r.uniform(H * 0.5, H); d.line([r.uniform(0, W), y, r.uniform(0, W), y], fill=(120, 170, 195), width=2)
    d.rectangle([0, H * 0.72, W * 0.45, H * 0.76], fill=(130, 100, 70))       # jetty
    for x in range(20, int(W * 0.45), 60):
        d.rectangle([x, H * 0.76, x + 10, H * 0.86], fill=(90, 70, 50))
    bx, by = W * 0.62, H * 0.82                                               # wooden rowing boat
    d.polygon([(bx - 180, by), (bx + 170, by - 20), (bx + 140, by + 40), (bx - 150, by + 50)], fill=(150, 90, 50))
    d.polygon([(bx - 165, by + 6), (bx + 155, by - 12), (bx + 140, by + 6), (bx - 150, by + 20)], fill=(95, 60, 35))
    d.line([bx - 60, by + 10, bx + 120, by + 90], fill=(170, 130, 80), width=8)
    return card_frame(im, 'Sommar vid sjön')


JOBS = {'foto_norrsken': m_norrsken, 'foto_fyren': m_fyren, 'foto_algen': m_algen, 'foto_skargarden': m_segelbat,
        'foto_lucia': m_lucia, 'foto_godjul': m_vinterstuga, 'foto_blabar': m_blabar, 'foto_bjorkar': m_bjorkar,
        'foto_fjall': m_fjall, 'foto_eka': m_eka}

if __name__ == '__main__':
    for i, (k, f) in enumerate(JOBS.items()):
        f(random.Random(100 + i)).save(f'{OUT}/{k}.png'); print(k)
