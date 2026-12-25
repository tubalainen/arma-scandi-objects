"""Own cross-stitch 'bonader' with traditional Swedish sayings (proverbs, no author). Every motif
(hearts, tulips, borders) is drawn here from scratch on a stitch grid, then rendered stitch by stitch
on linen. Writes PNGs into argv[1].
  python tools/tavlor/bonader.py .tmp/tavlor/src
"""
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
FONT = 'C:/Windows/Fonts/georgiab.ttf'

# palette: 0 = linen (no stitch)
PAL = {1: (172, 30, 36),    # red
       2: (34, 70, 128),    # blue
       3: (46, 112, 62),    # green
       4: (214, 160, 40),   # ochre
       5: (40, 30, 30),     # near black
       6: (226, 118, 28),   # tiger orange
       7: (244, 240, 228),  # white
       8: (150, 170, 40),   # eye green
       9: (150, 156, 166),  # gull grey
       10: (232, 186, 150), # skin
       11: (176, 120, 92)}  # skin shadow

BONADER = [
    # name, stitches w x h, lines of text, text colour, accent colour
    ('Bonad_BortaBra',   (168, 100), ['Borta bra', 'men hemma bäst'], 1, 2),
    ('Bonad_Hjarterum',  (168, 100), ['Där det finns hjärterum', 'finns det stjärterum'], 2, 1),
    ('Bonad_EgenHard',   (140, 100), ['Egen härd', 'är guld värd'], 1, 3),
    ('Bonad_Morgonstund', (140, 100), ['Morgonstund', 'har guld i mund'], 3, 4),
    ('Bonad_Vantar',     (100, 146), ['Den som', 'väntar på', 'något gott', 'väntar aldrig', 'för länge'], 2, 1),
]


def text_mask(lines, width, max_h):
    """Render the lines 1 px = 1 stitch, no antialiasing; biggest font whose real ink fits."""
    for size in range(30, 6, -1):
        font = ImageFont.truetype(FONT, size)
        gap = max(2, size // 4)
        rows = []
        for t in lines:
            im = Image.new('1', (size * len(t) + 20, size * 2), 0)
            d = ImageDraw.Draw(im)
            d.fontmode = '1'
            d.text((10, size // 2), t, font=font, fill=1)
            a = np.array(im, dtype=bool)
            ys, xs = np.where(a)
            rows.append(a[:, xs.min():xs.max() + 1])
        top = min(np.where(r.any(1))[0].min() for r in rows)
        bot = max(np.where(r.any(1))[0].max() for r in rows)
        lw = max(r.shape[1] for r in rows)
        lh = bot - top + 1
        total = len(lines) * lh + (len(lines) - 1) * gap
        if lw <= width and total <= max_h:
            out = np.zeros((total, width), dtype=bool)
            y = 0
            for r in rows:
                r = r[top:bot + 1]
                x = (width - r.shape[1]) // 2
                out[y:y + lh, x:x + r.shape[1]] = r
                y += lh + gap
            return out
    raise ValueError('text does not fit')


def heart(g, cx, cy, col, s=1):
    pts = ['..XX...XX..', '.XXXX.XXXX.', 'XXXXXXXXXXX', 'XXXXXXXXXXX', '.XXXXXXXXX.',
           '..XXXXXXX..', '...XXXXX...', '....XXX....', '.....X.....']
    for y, row in enumerate(pts):
        for x, ch in enumerate(row):
            if ch == 'X':
                g[cy - 4 + y, cx - 5 + x] = col


def tulip(g, cx, by, flower, leaf):
    # stem
    for y in range(by - 12, by + 1):
        g[y, cx] = leaf
    for i in range(4):                      # leaves
        g[by - 4 - i, cx - 1 - i] = leaf; g[by - 3 - i, cx - 1 - i] = leaf
        g[by - 6 - i, cx + 1 + i] = leaf; g[by - 5 - i, cx + 1 + i] = leaf
    cup = ['X.X.X', 'XXXXX', 'XXXXX', '.XXX.']
    for y, row in enumerate(cup):
        for x, ch in enumerate(row):
            if ch == 'X':
                g[by - 16 + y, cx - 2 + x] = flower


def border(g, col, acc):
    h, w = g.shape
    g[1, 1:w - 1] = col; g[h - 2, 1:w - 1] = col
    g[1:h - 1, 1] = col; g[1:h - 1, w - 2] = col
    # running zig-zag inside the frame
    for x in range(3, w - 3):
        y = 3 + (x % 4 if x % 8 < 4 else 4 - x % 4) // 2
        g[y, x] = acc; g[h - 1 - y, x] = acc
    for y in range(3, h - 3):
        x = 3 + (y % 4 if y % 8 < 4 else 4 - y % 4) // 2
        g[y, x] = acc; g[y, w - 1 - x] = acc


def compose(spec):
    name, (w, h), lines, tcol, acol = spec
    g = np.zeros((h, w), dtype=np.uint8)
    border(g, tcol, acol)
    portrait = h > w
    top = 16 if not portrait else 20
    bottom_band = 22
    m = text_mask(lines, w - 18, h - top - bottom_band - 8)
    ty = top + (h - top - bottom_band - m.shape[0]) // 2
    g[ty:ty + m.shape[0], 9:9 + m.shape[1]][m] = tcol
    # hearts in the top corners / centre, tulips along the bottom
    heart(g, 13, 13, 1 if tcol != 1 else 2)
    heart(g, w - 14, 13, 1 if tcol != 1 else 2)
    if portrait:
        heart(g, w // 2, 12, acol)
    n = 5 if w > 120 else 3
    for i in range(n):
        cx = int(w * (i + 1) / (n + 1))
        tulip(g, cx, h - 7, [1, 4, 2][i % 3] if acol != 4 else [1, 2, 1][i % 3], 3)
    return name, g

# Own tiger head, drawn here stitch by stitch (left half incl. centre column, mirrored).
TIGER_HALF = [
    '..KKK...........',
    '.KOWOK......KKKK',
    '.KOWWOKKKKKKOOOO',
    '.KOOOOOOOOOOKOOO',
    '..KOOOOOOOOOOKOO',
    '..KOOKKOOOOOKOKO',
    '.KOOOOOKKOOOOOKO',
    '.KOOOOOOOOOOOOOO',
    'KOOOKKKKOOOOOOOO',
    'KOOKWWEKKOOOOOOO',
    'KOOOKKKKOOOOOOOO',
    'KKOOOOOOOOOOOOOW',
    'KOOKKOOOOOOOOWWW',
    'KOOOOOOOOOOWWWWW',
    '.KKKOOOOOOWWWNNN',
    '.KOOOOOOOWWWWWNN',
    '..KKOOOOWWWWWWWK',
    '...KOOOWWWWWWKWK',
    '....KOOWWWWWWWKK',
    '.....KKOWWWWWWWW',
    '.......KKOWWWWWW',
    '.........KKKKKKK',
]
TMAP = {'K': 5, 'O': 6, 'W': 7, 'E': 8, 'N': 1}


def tiger(g, cx, top):
    for y, row in enumerate(TIGER_HALF):
        full = row + row[-2::-1]
        for x, ch in enumerate(full):
            if ch in TMAP:
                g[top + y, cx - 15 + x] = TMAP[ch]


def compose_tiger():
    w, h = 100, 156
    g = np.zeros((h, w), dtype=np.uint8)
    border(g, 2, 4)
    for yy in range(3):                      # tiger is drawn at 2x2 stitches per cell
        pass
    small = np.zeros((len(TIGER_HALF), 31), dtype=np.uint8)
    tiger(small, 15, 0)
    big = small.repeat(2, 0).repeat(2, 1)
    y0, x0 = 18, (w - big.shape[1]) // 2
    reg = g[y0:y0 + big.shape[0], x0:x0 + big.shape[1]]
    reg[big > 0] = big[big > 0]
    m = text_mask(['En svensk', 'tiger'], w - 18, 40)
    ty = y0 + big.shape[0] + 10
    g[ty:ty + m.shape[0], 9:9 + m.shape[1]][m] = 2
    # yellow underline of stitches
    g[ty + m.shape[0] + 4, 20:w - 20] = 4
    for i in range(3):
        cx = int(w * (i + 1) / 4)
        tulip(g, cx, h - 7, [4, 2, 4][i], 3)
    return 'Bonad_SvenskTiger', g


# Own gull with a fist holding its beak shut ("Håll truten!"), drawn stitch by stitch.
GULL_BEAK = [
    '..............KKKKKK..........................',
    '............KKWWWWWWKK........................',
    '...........KWWWWWWWWWWK.......................',
    '..........KWWWWWWWWWWWWK......................',
    '.........KWWWWWWWWWKKWWWK.....................',
    '.........KWWWWWWWWKEKWWWWK.........DDDDDD.....',
    '........KWWWWWWWWWWKWWWWWWKK......DSSSSSSD....',
    '........KWWWWWWWWWWWWWWWWWWWKKKKKDSSDSSSSSD...',
    '.......KWWWWWWWWWWWWWWWWWWWYYYYYYDSSDSSSSSSD..',
    '.......KWWWWWWWWWWWWWWWWWWYYYYYYYDSSDSSSSSSD..',
    '.......KWWWWWWWWWWWWWWWWWWKKKKKKKDSSDSSSSSSD..',
    '......KWWWWWWWWWWWWWWWWWWWYYYRRYYDSSDSSSSSSD..',
    '......KWWWWWWWWWWWWWWWWWWKKYYYYYYDSSSSSSSSD...',
    '.....KWWWWWWWWWWWWWWWWWWK.KKKKKK.DSSSSSSSSD...',
    '....KWWWWWWWWWWWWWWWWWWK.........DSSSSSSD.....',
    '...KGGWWWWWWWWWWWWWWWWK..........DSSSSSSD.....',
    '..KGGGGGWWWWWWWWWWWWWK...........DSSSSSSD.....',
    '.KGGGGGGGGGWWWWWWWWWK............DSSSSSSD.....',
    'KGGGGGGGGGGGGWWWWWWK.............DBBBBBBD.....',
    'KGGGGKKGGGGGGGGWWWK..............DBBBBBBD.....',
    'KGGGGGGKKGGGGGGGWK...............DBBBBBBD.....',
    '.KKGGGGGGKKGGGGGK.................DDDDDD......',
    '...KKKKGGGGGGGGK..............................',
    '.......KKKKKKKK...............................',
]
GULL = [
    '...............KKKKKKK........................',
    '.............KKWWWWWWWKK......................',
    '............KWWWWWWWWWWWK.....K...............',
    '...........KWWWWWKKKKKKWWK.....K..............',
    '..........KWWWWWKWWWWWWKWWK...................',
    '..........KWWWWWKWWEEWWKWWWKKKK........K......',
    '.........KWWWWWWKWWEEWWKWWWYYYYYYYK.....K.....',
    '.........KWWWWWWWKWWWWKWWWYYYYYYYYYYK.........',
    '.........KWWWWWWWWKKKKWWWWKKKKKKKRRRK.........',
    '.........KWWWWWWWWWWWWWWWWYYYYYYYYK...........',
    '..........KWWWWWWWWWWWWWWWKYYYYYK.............',
    '...........KWWWWWWWWWWWWWK.KKKKK..............',
    '............KWWWWWWWWWWWK.....................',
    '...........DDDDDDDDDDDDDDDD...................',
    '..........DSSSSSSSSSSSSSSSSD..................',
    '..........DSSSSSSSSSSSSSSSSSD.................',
    '..........DDDDDDDDDDDDDDDDSSD.................',
    '..........DSSSSSSSSSSSSSSDSSSD................',
    '..........DDDDDDDDDDDDDDDDSSSSD...............',
    '..........DSSSSSSSSSSSSSSSSSSSSD..............',
    '...........DDDDDDDDDDDDDDSSSSSSBBB............',
    '.............KWWWWWWWWWK..DSSSSBBBBB..........',
    '.............KGWWWWWWWWK...DDDBBBBBBB.........',
    '............KGGGWWWWWWWK.....BBBBBBBBB........',
    '...........KGGGGGWWWWWWWK......BBBBBBBBB......',
    '..........KGGGGGGGGWWWWWWK......BBBBBBBB......',
]
GMAP = {'K': 5, 'W': 7, 'G': 9, 'Y': 4, 'R': 1, 'E': 5, 'S': 10, 'D': 11, 'B': 2}


def compose_trut(variant):
    w, h = 168, 100
    g = np.zeros((h, w), dtype=np.uint8)
    border(g, 1, 2)
    art = GULL if variant == 'hals' else GULL_BEAK
    eye = 5 if variant == 'hals' else 8
    small = np.zeros((len(art), len(art[0])), dtype=np.uint8)
    for y, row in enumerate(art):
        for x, ch in enumerate(row):
            if ch in GMAP:
                small[y, x] = eye if ch == 'E' else GMAP[ch]
    big = small.repeat(2, 0).repeat(2, 1)
    y0 = 8 if variant == 'hals' else 12
    x0 = (w - big.shape[1]) // 2
    reg = g[y0:y0 + big.shape[0], x0:x0 + big.shape[1]]
    reg[big > 0] = big[big > 0]
    m = text_mask(['Håll truten!'], w - 30, 24)
    ty = y0 + big.shape[0] + (5 if variant == 'hals' else 8)
    x = (w - m.shape[1]) // 2
    g[ty:ty + m.shape[0], x:x + m.shape[1]][m] = 1
    heart(g, 14, 14, 2); heart(g, w - 15, 14, 2)
    return ('Bonad_HallTruten' if variant == 'hals' else 'Bonad_HallTrutenNabb'), g


def render(g, cell=16, seed=0):
    rnd = random.Random(seed)
    h, w = g.shape
    W, H = w * cell, h * cell
    # linen: warm off-white with a woven grid
    lin = np.full((H, W, 3), (226, 214, 188), dtype=np.float32)
    noise = np.random.default_rng(seed).normal(0, 5, (H, W, 1))
    lin += noise
    lin[::4, :, :] -= 10
    lin[:, ::4, :] -= 8
    im = Image.fromarray(np.clip(lin, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for y in range(h):
        for x in range(w):
            c = g[y, x]
            if not c:
                continue
            base = PAL[int(c)]
            j = rnd.uniform(-12, 12)
            col = tuple(int(max(0, min(255, v + j))) for v in base)
            dark = tuple(int(v * 0.6) for v in col)
            light = tuple(int(min(255, v * 1.25 + 20)) for v in col)
            x0, y0 = x * cell + 2, y * cell + 2
            x1, y1 = x0 + cell - 4, y0 + cell - 4
            wd = max(3, cell // 4)
            d.line([(x0, y1), (x1, y0)], fill=dark, width=wd + 2)      # under-stitch shadow
            d.line([(x0, y1), (x1, y0)], fill=col, width=wd)
            d.line([(x0, y0), (x1, y1)], fill=dark, width=wd + 2)      # top stitch
            d.line([(x0, y0), (x1, y1)], fill=col, width=wd)
            d.line([(x0 + 2, y0 + 1), (x1 - 2, y1 - 3)], fill=light, width=1)
    return im.filter(ImageFilter.GaussianBlur(0.6))


if __name__ == '__main__':
    for i, spec in enumerate(BONADER + ['tiger', 'hals', 'nabb']):
        name, g = compose_tiger() if spec == 'tiger' else compose_trut(spec) if spec in ('hals', 'nabb') else compose(spec)
        cell = 2048 // max(g.shape)
        render(g, cell, i).save(f'{OUT}/egen_{name.lower()}.png')
        print(name, g.shape)
