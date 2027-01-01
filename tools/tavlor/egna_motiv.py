"""Own motifs for the SkandinaviskaObjekt paintings, drawn from scratch (no source image):
a dalahäst with an own kurbits pattern, and a stylised Stockholm City Hall at dusk.
Writes PNGs into the folder given as argv[1]."""
import sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
rnd = random.Random(1923)


def canvas_texture(im, strength=10):
    """Light canvas weave + paint noise so flat shapes read as a painting."""
    w, h = im.size
    noise = Image.effect_noise((w, h), 40).convert('L').filter(ImageFilter.GaussianBlur(1.2))
    weave = Image.new('L', (w, h), 128)
    d = ImageDraw.Draw(weave)
    for x in range(0, w, 6):
        d.line([(x, 0), (x, h)], fill=120)
    for y in range(0, h, 6):
        d.line([(0, y), (w, y)], fill=136)
    tex = ImageChops.add(noise, weave, scale=2.0, offset=0)
    tex = tex.point(lambda v: 128 + (v - 128) * strength / 40)
    rgb = im.convert('RGB')
    return ImageChops.overlay(rgb, Image.merge('RGB', [tex] * 3))


def brush_strokes(im, n, box, colors, length=(20, 60), width=(4, 10), angle=None, alpha=80):
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        a = angle if angle is not None else rnd.uniform(0, math.pi)
        a += rnd.uniform(-0.25, 0.25)
        L = rnd.uniform(*length)
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))],
               fill=rnd.choice(colors) + (alpha,), width=int(rnd.uniform(*width)))
    layer = layer.filter(ImageFilter.GaussianBlur(1.5))
    im.paste(layer, (0, 0), layer)


# --------------------------------------------------------------------------- dalahäst
def dalahast(W=1300, H=2048):
    im = Image.new('RGB', (W, H), (34, 58, 92))
    # soft vertical gradient background, folk-art blue
    g = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        g.line([(0, y), (W, y)], fill=(int(30 + 20 * t), int(52 + 22 * t), int(88 + 18 * t)))
    brush_strokes(im, 900, (0, 0, W, H), [(40, 66, 104), (28, 50, 84), (46, 74, 110)], (30, 90), (6, 14), angle=0.0)

    s = W / 1000.0  # design units: 1000 wide
    oy = 260 * s
    ox = -70 * s
    def P(pts):
        return [(x * s + ox, y * s + oy) for x, y in pts]

    red = (178, 34, 30)
    dark = (120, 20, 18)
    hl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(hl)
    # silhouette: body + chest + neck + head + legs-block (own outline)
    body = [(230, 640), (300, 560), (520, 545), (640, 520), (660, 430),   # back to withers
            (670, 320), (700, 240), (760, 190), (850, 215), (905, 265),    # neck front/head top
            (930, 330), (915, 360), (850, 350), (800, 330), (820, 430),    # muzzle, jaw
            (830, 560), (835, 640), (800, 700),                            # chest
            (790, 1060), (640, 1060), (630, 900), (560, 860), (440, 860),  # front leg block, belly notch
            (370, 900), (360, 1060), (215, 1060), (205, 760)]              # hind leg block
    d.polygon(P(body), fill=red + (255,))
    # ears
    d.polygon(P([(770, 205), (760, 140), (800, 195)]), fill=red + (255,))
    d.polygon(P([(805, 205), (815, 145), (835, 210)]), fill=red + (255,))
    # tail (painted stub, typical carved form)
    d.polygon(P([(232, 640), (175, 700), (160, 800), (205, 760)]), fill=red + (255,))
    # shading on the underside
    d.polygon(P([(560, 860), (440, 860), (370, 900), (380, 930), (620, 930), (630, 900)]), fill=dark + (255,))
    im.paste(hl, (0, 0), hl)
    d = ImageDraw.Draw(im)

    white = (246, 238, 214)
    yel = (240, 190, 50)
    grn = (52, 120, 70)
    blu = (40, 82, 150)
    blk = (25, 20, 20)
    # bridle and harness
    d.line(P([(800, 330), (790, 230)]), fill=white, width=int(10 * s))
    d.line(P([(790, 420), (920, 330)]), fill=white, width=int(10 * s))
    d.line(P([(700, 430), (790, 420)]), fill=blu, width=int(14 * s))
    # eye
    d.ellipse(P([(828, 250), (856, 274)]), fill=white)
    d.ellipse(P([(836, 256), (852, 270)]), fill=blk)
    # mane: scalloped white line along the neck
    for i in range(6):
        cx, cy = 705 + i * 14, 430 - i * 42
        d.arc(P([(cx - 30, cy - 22), (cx + 10, cy + 22)]), 90, 270, fill=white, width=int(9 * s))
    # saddle blanket (own kurbits): rounded cloth on the back
    sad = P([(380, 560), (640, 535), (680, 640), (660, 760), (400, 780), (360, 680)])
    d.polygon(sad, fill=grn)
    d.line(sad + [sad[0]], fill=white, width=int(9 * s))
    # kurbits flower in the middle: own composition of petals and leaves
    def flower(cx, cy, r, petal, centre):
        for k in range(7):
            a = -math.pi / 2 + (k - 3) * 0.42
            px, py = cx + math.cos(a) * r, cy + math.sin(a) * r
            d.ellipse(P([(px - r * 0.42, py - r * 0.42), (px + r * 0.42, py + r * 0.42)]), fill=petal)
        d.ellipse(P([(cx - r * 0.6, cy - r * 0.6), (cx + r * 0.6, cy + r * 0.6)]), fill=centre)
        d.ellipse(P([(cx - r * 0.25, cy - r * 0.25), (cx + r * 0.25, cy + r * 0.25)]), fill=yel)
    for (cx, cy, a) in [(450, 700, 2.6), (600, 690, 0.5)]:
        d.ellipse(P([(cx - 55, cy - 18), (cx + 55, cy + 18)]), fill=(90, 160, 90))
    flower(520, 655, 62, white, red)
    flower(430, 620, 30, yel, blu)
    flower(615, 610, 30, yel, blu)
    # scroll lines on chest and haunch
    for (cx, cy, r, a0, a1) in [(740, 600, 50, 200, 340), (300, 720, 55, 220, 20), (720, 760, 40, 180, 330)]:
        d.arc(P([(cx - r, cy - r), (cx + r, cy + r)]), a0, a1, fill=white, width=int(10 * s))
        d.arc(P([(cx - r * 0.6, cy - r * 0.6), (cx + r * 0.6, cy + r * 0.6)]), a0, a1, fill=yel, width=int(7 * s))
    # dot borders on the legs
    for x in range(240, 350, 22):
        d.ellipse(P([(x - 6, 1020), (x + 6, 1032)]), fill=white)
    for x in range(660, 780, 22):
        d.ellipse(P([(x - 6, 1020), (x + 6, 1032)]), fill=white)

    # floor shadow and a painted ground line
    sh = Image.new('L', (W, H), 0)
    ImageDraw.Draw(sh).ellipse(P([(170, 1045), (840, 1100)]), fill=110)
    sh = sh.filter(ImageFilter.GaussianBlur(18 * s))
    im = Image.composite(Image.new('RGB', (W, H), (14, 22, 36)), im, sh)
    # decorative border painted on the canvas
    d = ImageDraw.Draw(im)
    m = int(48 * s)
    d.rectangle([m, m, W - m, H - m], outline=(200, 160, 70), width=int(10 * s))
    for i in range(0, W, int(60 * s)):
        d.ellipse([i + 20 * s, m + 22 * s, i + 34 * s, m + 36 * s], fill=(220, 80, 60))
        d.ellipse([i + 20 * s, H - m - 36 * s, i + 34 * s, H - m - 22 * s], fill=(220, 80, 60))
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    return canvas_texture(im, 9)


# --------------------------------------------------------------------------- stadshuset
def stadshus(W=2048, H=1240):
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    horizon = int(H * 0.66)
    # dusk sky
    for y in range(horizon):
        t = y / horizon
        c = (int(70 + 170 * t), int(90 + 100 * t), int(150 - 30 * t))
        d.line([(0, y), (W, y)], fill=c)
    brush_strokes(im, 700, (0, 0, W, horizon * 0.8), [(120, 130, 175), (200, 160, 150), (235, 190, 150)],
                  (60, 160), (6, 16), angle=0.0)
    # water
    for y in range(horizon, H):
        t = (y - horizon) / (H - horizon)
        d.line([(0, y), (W, y)], fill=(int(40 + 30 * (1 - t)), int(60 + 30 * (1 - t)), int(90 + 25 * (1 - t))))

    LH = 1300
    bldg = Image.new('RGBA', (W, LH), (0, 0, 0, 0))
    b = ImageDraw.Draw(bldg)
    brick = (150, 62, 42)
    brick_d = (112, 44, 32)
    roof = (60, 92, 78)          # oxidised copper
    gold = (226, 180, 70)
    base = LH - 20
    # long main body
    b.rectangle([260, base - 300, 1500, base], fill=brick)
    b.polygon([(250, base - 300), (1510, base - 300), (1470, base - 360), (290, base - 360)], fill=roof)
    # windows rows
    for row, (y0, hgt) in enumerate([(base - 270, 46), (base - 200, 46)]):
        for x in range(300, 1460, 46):
            b.rectangle([x, y0, x + 16, y0 + hgt], fill=(60, 30, 24) if rnd.random() > 0.25 else (235, 200, 120))
    # arcade along the water
    for x in range(300, 1480, 70):
        b.rectangle([x, base - 120, x + 44, base], fill=brick_d)
        b.ellipse([x, base - 142, x + 44, base - 98], fill=brick_d)
    # left corner turret with spire
    b.rectangle([200, base - 380, 300, base], fill=brick)
    b.polygon([(195, base - 380), (305, base - 380), (250, base - 560)], fill=roof)
    b.line([(250, base - 560), (250, base - 600)], fill=gold, width=5)
    # small lantern tower mid-roof
    b.rectangle([760, base - 430, 820, base - 360], fill=brick)
    b.polygon([(752, base - 430), (828, base - 430), (790, base - 520)], fill=roof)
    # the big tower, right side
    tx0, tx1 = 1400, 1600
    b.rectangle([tx0, base - 820, tx1, base], fill=brick)
    for y in range(base - 780, base - 200, 70):  # slit windows
        b.rectangle([tx0 + 92, y, tx0 + 108, y + 40], fill=(60, 30, 24))
    b.rectangle([tx0 + 30, base - 900, tx1 - 30, base - 820], fill=brick_d)   # belfry
    for x in range(tx0 + 44, tx1 - 40, 36):
        b.rectangle([x, base - 890, x + 18, base - 835], fill=(40, 24, 20))
    # copper lantern and gold spire
    b.polygon([(tx0 + 20, base - 900), (tx1 - 20, base - 900), (tx1 - 50, base - 960), (tx0 + 50, base - 960)], fill=roof)
    b.rectangle([tx0 + 70, base - 1010, tx1 - 70, base - 960], fill=roof)
    b.polygon([(tx0 + 60, base - 1010), (tx1 - 60, base - 1010), (tx0 + 100, base - 1070)], fill=roof)
    b.line([(tx0 + 100, base - 1070), (tx0 + 100, base - 1110)], fill=gold, width=6)
    # three crowns
    for i, cx in enumerate([tx0 + 82, tx0 + 100, tx0 + 118]):
        cy = base - 1118 - (8 if i == 1 else 0)
        b.polygon([(cx - 9, cy + 10), (cx + 9, cy + 10), (cx + 10, cy - 6), (cx + 4, cy + 2),
                   (cx, cy - 10), (cx - 4, cy + 2), (cx - 10, cy - 6)], fill=gold)
    # quay to the right
    b.rectangle([1600, base - 60, W, base], fill=(90, 80, 70))
    # trees on the left bank
    for cx in [80, 150, 120]:
        b.ellipse([cx - 90, base - 220, cx + 90, base], fill=(40, 62, 46))
    k = 0.68
    bldg = bldg.resize((int(W * k), int(LH * k)), Image.LANCZOS)
    px, py = int(W * 0.12), horizon - int((LH - 20) * k)
    full = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    full.paste(bldg, (px, py), bldg)
    bldg = full
    base = horizon
    im.paste(bldg, (0, 0), bldg)

    # reflection: flipped building, squashed, darkened, rippled
    refl = bldg.transpose(Image.FLIP_TOP_BOTTOM).crop((0, H - base, W, H - base + (H - base)))
    refl = refl.resize((W, H - base))
    rp = refl.load()
    out = Image.new('RGBA', refl.size, (0, 0, 0, 0))
    op = out.load()
    for y in range(refl.size[1]):
        shift = int(8 * math.sin(y * 0.25) * (0.3 + y / refl.size[1]))
        for x in range(0, W):
            sx = min(W - 1, max(0, x + shift))
            r, g, bb, a = rp[sx, y]
            if a:
                op[x, y] = (int(r * 0.55), int(g * 0.55), int(bb * 0.65), int(a * (0.75 - 0.5 * y / refl.size[1])))
    im.paste(out, (0, base), out)
    # water strokes
    brush_strokes(im, 1200, (0, base + 4, W, H), [(70, 95, 130), (35, 50, 75), (200, 160, 120), (90, 110, 140)],
                  (20, 70), (3, 6), angle=0.0)
    im = im.filter(ImageFilter.GaussianBlur(1.1))
    return canvas_texture(im, 10)


if __name__ == '__main__':
    import dalahast_motiv; dalahast_motiv.motiv().save(f'{OUT}/egen_dalahast.png')          # dalahast() ovan är den gamla, kantiga
    stadshus().save(f'{OUT}/egen_stadshuset.png')
    print('ok')
