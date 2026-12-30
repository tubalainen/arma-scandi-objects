r"""En gemensam egen textur för torgståndets varor, markisväv, våg och cykelkorgen (material TorgVara).   python tools\miljo\vara_tex.py <ut-mapp> [bild.png]
Allt är räknat här, inget kommer från foton eller spelet. REG ger rutorna som torg2.py lägger ut ytorna i."""
import math, sys
PX = 2048
REG = {"DukG1": (0, 0, 256, 1024), "DukG2": (256, 0, 256, 1024), "DukV1": (512, 0, 256, 1024), "DukV2": (768, 0, 256, 1024), "Blad": (1024, 0, 512, 512), "Flat": (1536, 0, 512, 512), "Tavla": (1024, 512, 512, 512), "Lack": (1536, 512, 256, 512),
       "Papp": (1792, 512, 256, 512), "Lok1": (0, 1024, 256, 512), "Lok2": (256, 1024, 256, 512), "Morot": (512, 1024, 256, 512), "Potatis": (768, 1024, 512, 512), "Apple": (1280, 1024, 512, 512), "Paron": (1792, 1024, 256, 512), "Tomat1": (0, 1536, 256, 512),
       "Tomat2": (256, 1536, 256, 512), "Gurka": (512, 1536, 256, 512), "ApplG": (768, 1536, 512, 512), "Gron": (1280, 1536, 256, 512), "Lins": (1536, 1536, 256, 256), "Stra": (1536, 1792, 256, 256), "Kal": (1792, 1536, 256, 512)}


def uv(r, u, v):
    """u åt höger, v uppåt i rutan, 0-1. En smal marginal så att grannrutan aldrig syns."""
    x, y, w, h = REG[r]
    k = 5
    return (x + k + (w - 2 * k) * u) / PX, 1 - (y + k + (h - 2 * k) * (1 - v)) / PX


if __name__ == "__main__":
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    rn = np.random.default_rng(16)
    F, RU, H = np.zeros((PX, PX, 3)), np.full((PX, PX), .7), np.zeros((PX, PX))
    lin = lambda *c: np.array([(x / 255 / 12.92) if x < 10.3 else ((x / 255 + .055) / 1.055) ** 2.4 for x in c])
    sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

    def n(h, w, sy, sx):
        """Mjukt brus som går ihop runt om, medel .5."""
        f = np.fft.rfft2(rn.standard_normal((h, w)))
        fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]
        g = np.fft.irfft2(f * np.exp(-2 * (math.pi ** 2) * ((fy * sy) ** 2 + (fx * sx) ** 2)), (h, w))
        return np.clip(.5 + .19 * (g - g.mean()) / g.std(), 0, 1)

    def ruta(r):
        x, y, w, h = REG[r]
        v, u = np.mgrid[0:h, 0:w]
        return h, w, (u + .5) / w, 1 - (v + .5) / h

    def satt(r, f, ru, hojd):
        x, y, w, h = REG[r]
        F[y:y + h, x:x + w], RU[y:y + h, x:x + w], H[y:y + h, x:x + w] = f, ru, hojd
    mix = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]
    # markisväv: tuskaft, veck som löper nedåt, solblekt, smuts och vattenränder mot kanten (v = 0)
    for r, c, blek in (("DukG1", (46, 98, 68), (92, 128, 98)), ("DukG2", (42, 92, 66), (88, 124, 96)), ("DukV1", (206, 200, 180), (216, 212, 198)), ("DukV2", (200, 194, 173), (212, 208, 192))):
        h, w, u, v = ruta(r)
        j, i = np.mgrid[0:h, 0:w]
        vav = .5 + .25 * np.cos(i * math.pi / 1.5) * np.where((j // 3) % 2, 1, -1) + .25 * np.cos(j * math.pi / 1.5)
        trad = n(h, w, .6, 60) * .5 + n(h, w, 60, .6) * .5
        veck = n(h, w, 180, 14)
        f = mix(np.broadcast_to(lin(*c), (h, w, 3)), lin(*blek), .55 * sm(.35, .75, n(h, w, 70, 40)) + .12)
        f = f * (.80 + .16 * vav + .30 * (trad - .5) + .22 * (veck - .5) + .14)[..., None]
        kant = np.clip(1 - v / .20, 0, 1) ** 1.5 * (.35 + .9 * n(h, w, 20, 16))
        rand = sm(.60, .80, n(h, w, 140, 4)) * np.clip(1 - v / .75, 0, 1) * .5
        flack = sm(.50, .95, n(h, w, 40, 30)) * sm(.3, .8, n(h, w, 9, 9)) * .5
        fag = sm(.68, .80, n(h, w, 26, 20)) * np.clip((v - .75) / .25, 0, 1) * .4
        f = f * (1 - np.clip(.62 * kant + .45 * rand + flack + fag, 0, .75)[..., None] * (1 - lin(150, 138, 105)))
        som = np.exp(-((u - .035) / .012) ** 2) + np.exp(-((v - .172) / .003) ** 2) + np.exp(-((v - .012) / .004) ** 2)      # sömmar: mot nästa våd, vid takfoten och i fållen
        satt(r, f * (1 - .28 * np.clip(som, 0, 1))[..., None], .92, vav * .9 + veck * 16 - 2.5 * np.clip(som, 0, 1))
    # kålblad: grov mittnerv och grenade ljusa nerver. v = 0 vid roten
    h, w, u, v = ruta("Blad")
    im = Image.new("L", (w * 2, h * 2), 0)
    D = ImageDraw.Draw(im)
    P = lambda a, b: (a * w * 2, (1 - b) * h * 2)

    def nerv(p0, p1, buk, bredd, djup, s):
        """En nerv som böjer sig utåt och uppåt, med mindre grenar på båda sidor."""
        N = 24
        d = (p1[0] - p0[0], p1[1] - p0[1])
        L = [(p0[0] + d[0] * t - s * d[1] * buk * math.sin(math.pi * t) * -1, p0[1] + d[1] * t - abs(d[0]) * buk * math.sin(math.pi * t)) for t in (k / N for k in range(N + 1))]
        L = [(x + rn.normal(0, .0012), y + rn.normal(0, .0012)) for x, y in L]
        for k in range(N):
            D.line([P(*L[k]), P(*L[k + 1])], fill=(255, 215, 150, 105)[djup], width=max(2, round(bredd * (1 - .85 * k / N))))
        if djup < 3:
            m = (0, 6, 4)[djup]
            l = math.hypot(*d)
            v0 = math.atan2(d[0], d[1])
            for k in range(m):
                a = L[4 + int((N - 6) * k / max(1, m))]
                for q in (-1, 1):
                    vv, ll = v0 + q * rn.uniform(.6, .85), l * rn.uniform(.30, .42) * (1 - .45 * k / m)
                    nerv(a, (a[0] + math.sin(vv) * ll, a[1] + math.cos(vv) * ll), .15, bredd * .40, djup + 1, q)
    nerv((.5, -.02), (.5, .97), 0, 36, 0, 1)
    for k in range(7):
        for s in (-1, 1):
            y0, vv = .02 + k * .125 + rn.uniform(-.02, .02), 1.12 - k * .07
            ll = (.62, .62, .58, .50, .40, .30, .20)[k]
            nerv((.5, y0), (.5 + s * math.sin(vv) * ll, y0 + math.cos(vv) * ll), .16, 15 - k * 1.2, 1, s)
    ne = np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255
    bul = n(h, w, 9, 9)
    f = mix(np.broadcast_to(lin(150, 180, 98), (h, w, 3)), lin(182, 203, 134), sm(.3, .75, n(h, w, 45, 45)))
    f = mix(f, lin(206, 218, 164), .75 * np.clip(1 - v / .45, 0, 1) ** 1.3)
    f = mix(f, lin(222, 229, 188), .85 * ne)
    f = mix(f, lin(120, 156, 74), .45 * sm(.80, 1., v) + .30 * sm(.80, 1., abs(u * 2 - 1)))
    f = mix(f, lin(150, 128, 70), .55 * sm(.76, .84, n(h, w, 5, 5)) * sm(.80, .98, np.maximum(v, abs(u * 2 - 1))))
    satt("Blad", f * (.90 + .22 * bul)[..., None], .52 + .1 * bul, 5 * ne + 5 * bul)
    h, w, u, v = ruta("Kal")                                                # huvudets fyllning och snittet
    satt("Kal", mix(np.broadcast_to(lin(168, 192, 120), (h, w, 3)), lin(205, 217, 160), n(h, w, 40, 12)), .55, 3 * n(h, w, 8, 8))
    # flätad korg: stående spröt, liggande vidjor varannan över och under
    h, w, u, v = ruta("Flat")
    ns, nr = 14, 40
    a, b = u * ns, v * nr
    rad = np.floor(b).astype(int)
    over = np.cos(math.pi * (a + rad))
    tj = .66 + .34 * np.clip(over + .55, 0, 1)                             # vidjan smalnar där den går bakom sprötet: ögonform, inte tegel
    vi = np.sqrt(np.clip(1 - ((b % 1 - .5) * 2 / tj) ** 2, 0, 1))
    hv = vi * .55 + .45 * over * vi
    band = np.isin(rad % 10, (4, 5))                                        # två rader tvinnade vidjor, som i en riktig korg
    tv = (a * 1.5 + (b % 1 - .5) * np.where(rad % 10 == 4, 1.1, -1.1)) % 1
    hv = np.where(band, .95 * np.sqrt(np.clip(1 - ((tv - .5) * 2.15) ** 2, 0, 1)) * vi ** .5, hv)
    sp = np.sqrt(np.clip(1 - (((a + .5) % 1 - .5) / .20) ** 2, 0, 1)) * .55
    fram = hv > sp
    ton = rn.random((nr + 1,))[np.clip(rad, 0, nr)] * .45 + .35 * n(h, w, 26, 40) + .20 * n(h, w, 3, 160)      # fibrerna löper längs vidjan
    f = mix(np.broadcast_to(lin(104, 92, 74), (h, w, 3)), lin(150, 136, 112), ton)
    f = np.where(fram[..., None], f, lin(112, 99, 80) * (.8 + .4 * n(h, w, 30, 1))[..., None])
    hh = np.maximum(hv, sp)
    f = f * (.34 + .66 * sm(-.10, .70, hh))[..., None] * (.86 + .28 * n(h, w, 40, 40))[..., None]
    satt("Flat", f, .92, hh * 9)
    # vågens tavla: gräddvit emalj, siffror i en båge, röd visare. x -.20-.20 m, y .08-.56 m, vridpunkt y .20
    ss, (h, w, u, v) = 2, ruta("Tavla")
    im = Image.new("RGB", (w * ss, h * ss), (58, 80, 68))
    D = ImageDraw.Draw(im)
    Q = lambda r, g: ((.5 + r * math.sin(g) / .40) * w * ss, (1 - (.12 + r * math.cos(g)) / .48) * h * ss)
    bage = lambda r0, r1: [Q(r0, -.50 + k / 20) for k in range(21)] + [Q(r1, .50 - k / 20) for k in range(21)]
    D.polygon(bage(.205, .318), fill=(214, 206, 180))
    D.line(bage(.205, .318) + [bage(.205, .318)[0]], fill=(46, 42, 38), width=3)
    ty = ImageFont.truetype("arialbd.ttf", 34)
    for k in range(101):
        g = -.45 + .9 * k / 100
        D.line([Q(.312, g), Q(.312 - (.028 if k % 10 == 0 else .019 if k % 5 == 0 else .011), g)], fill=(30, 28, 27), width=4 if k % 10 == 0 else 2)
        if k % 10 == 0:
            D.text(Q(.262, g), str(k // 10), fill=(30, 28, 27), font=ty, anchor="mm")
    D.line([Q(.03, -.44), Q(.300, -.445)], fill=(168, 32, 24), width=6)
    D.text(Q(.165, 0), "10 kg", fill=(196, 186, 156), font=ImageFont.truetype("arialbd.ttf", 40), anchor="mm")
    D.ellipse((*[x - 16 for x in Q(.02, 0)], *[x + 16 for x in Q(.02, 0)]), fill=(110, 108, 104))
    T = np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255
    T = np.where(T <= .04045, T / 12.92, ((T + .055) / 1.055) ** 2.4)
    sl = .30 * sm(.45, .95, n(h, w, 50, 30)) * (.5 + n(h, w, 8, 8)) + .30 * np.clip(1 - v / .25, 0, 1)
    satt("Tavla", T * (1 - sl[..., None] * (1 - lin(190, 172, 130))), .34 + .2 * sl, 1.5 * n(h, w, 20, 20))
    h, w, u, v = ruta("Lack")
    sl = sm(.40, .95, n(h, w, 40, 24))
    f = mix(np.broadcast_to(lin(58, 80, 68), (h, w, 3)), lin(44, 56, 46), .55 * sl + .35 * np.clip(1 - v / .3, 0, 1) * n(h, w, 12, 12) * 1.6)
    flag = sm(.935, .95, n(h, w, 4, 4))
    satt("Lack", mix(f, lin(122, 116, 104), flag), .38 + .3 * sl + .2 * flag, 2 * n(h, w, 12, 12) - 2 * flag)
    # runda varor: u runt om, v = 0 vid roten eller blomfästet, 1 vid skaftet
    for r, c, d in (("Lok1", (208, 146, 76), (176, 104, 46)), ("Lok2", (196, 126, 62), (158, 88, 40))):      # torra skal: streck från hals till rot, blanka fläckar, flagor
        h, w, u, v = ruta(r)
        st = n(h, w, 90, 1.1) * .6 + n(h, w, 160, 3) * .4
        lj = n(h, w, 60, 30)
        f = mix(np.broadcast_to(lin(*c), (h, w, 3)), lin(*d), sm(.38, .66, st) * .75)
        f = mix(f, lin(228, 184, 118), .55 * sm(.5, .8, lj))
        fl = sm(.60, .62, n(h, w, 55, 16)) * sm(.35, .6, v)                 # ett yttre skal som lossnat
        kf = np.abs(np.gradient(fl, axis=1)) * 6 + np.abs(np.gradient(fl, axis=0)) * 6
        f = mix(f, lin(150, 82, 40), .30 * fl)
        f = mix(f, lin(196, 160, 108), sm(.84, .97, v) * .9)                # torr hals
        f = mix(f, lin(120, 92, 60), sm(.07, .015, v) * .9)
        satt(r, f * (1 - .45 * np.clip(kf, 0, 1))[..., None], .40 + .22 * st, 2.2 * st + 2.5 * fl)
    for r, c, d in (("Tomat1", (206, 42, 24), (222, 84, 34)), ("Tomat2", (214, 62, 30), (226, 116, 48))):
        h, w, u, v = ruta(r)
        f = mix(np.broadcast_to(lin(*c), (h, w, 3)), lin(*d), .75 * sm(.70, .98, v) + .35 * sm(.45, .8, n(h, w, 60, 40)))
        f = mix(f, lin(238, 150, 84), .10 * sm(.4, .9, n(h, w, 1.6, 1.6)))
        satt(r, f, .24 + .08 * n(h, w, 30, 30), 1.2 * n(h, w, 30, 30))
    h, w, u, v = ruta("Morot")                                               # tvärgående ringar, jord i fårorna. v = 1 vid blasten
    ri = n(h, w, .9, 26)
    f = mix(np.broadcast_to(lin(203, 84, 20), (h, w, 3)), lin(214, 106, 36), n(h, w, 60, 20))
    fa = sm(.60, .74, ri)
    f = mix(f, lin(158, 78, 34), .65 * fa)
    f = mix(f, lin(140, 104, 64), .40 * sm(.45, .95, n(h, w, 12, 20)))
    f = mix(f, lin(118, 116, 52), sm(.955, .99, v) * .8)
    satt("Morot", f, .58, -4 * fa + 2 * n(h, w, 20, 14))
    h, w, u, v = ruta("Potatis")
    f = mix(np.broadcast_to(lin(196, 160, 104), (h, w, 3)), lin(166, 126, 76), sm(.2, .9, n(h, w, 24, 24)))
    og = np.zeros((h, w))
    for _ in range(26):
        cx, cy = rn.random(2)
        dx = np.minimum(abs(u - cx), 1 - abs(u - cx))
        og = np.maximum(og, np.exp(-(dx / .020) ** 2 - ((v - cy) / .012) ** 2))
    f = mix(mix(f, lin(98, 74, 48), .8 * og), lin(112, 88, 60), .5 * sm(.40, .95, n(h, w, 12, 12)))
    satt("Potatis", f * (.9 + .2 * n(h, w, 1, 1))[..., None], .82, -6 * og + 3 * n(h, w, 5, 5))
    for r, c, d, s in (("Apple", (206, 176, 84), (166, 34, 30), 1.), ("ApplG", (170, 188, 84), (196, 100, 56), .35)):
        h, w, u, v = ruta(r)
        st = n(h, w, 90, 2.2) * .55 + n(h, w, 70, 60) * .45
        kind = np.clip(.5 + .9 * (n(h, w, 80, 110) - .5) + .35 * np.cos(2 * math.pi * u), 0, 1)
        f = mix(np.broadcast_to(lin(*c), (h, w, 3)), lin(*d), s * np.clip(sm(.36, .60, st * .5 + kind * .5) * (1 - .8 * sm(.88, 1, v)), 0, 1))
        f = mix(f, lin(222, 200, 150), .6 * sm(.84, .90, n(h, w, 1.4, 1.4)))
        f = mix(f, lin(132, 104, 56), .8 * sm(.955, .99, v))
        satt(r, f, .36, 1.2 * n(h, w, 20, 20))
    h, w, u, v = ruta("Paron")
    f = mix(np.broadcast_to(lin(192, 188, 88), (h, w, 3)), lin(166, 128, 66), .5 * sm(.40, .95, n(h, w, 16, 16)) + .4 * sm(.12, .0, v))
    satt("Paron", mix(f, lin(120, 96, 52), .6 * sm(.80, .86, n(h, w, 1.5, 1.5))), .55, 1.5 * n(h, w, 8, 8))
    h, w, u, v = ruta("Gurka")
    f = mix(np.broadcast_to(lin(44, 82, 38), (h, w, 3)), lin(98, 130, 62), .8 * sm(.55, .75, n(h, w, 90, 2.4)) * sm(.95, .2, v) + .5 * sm(.12, .0, v))
    kn = sm(.80, .92, n(h, w, 3, 3))
    satt("Gurka", f * (1 - .25 * kn)[..., None], .42, 5 * kn)
    h, w, u, v = ruta("Gron")
    f = mix(np.broadcast_to(lin(74, 116, 44), (h, w, 3)), lin(118, 152, 66), n(h, w, 40, 3))
    satt("Gron", f, .7, 2 * n(h, w, 30, 3))
    h, w, u, v = ruta("Papp")
    satt("Papp", mix(np.broadcast_to(lin(176, 142, 98), (h, w, 3)), lin(160, 126, 84), n(h, w, 30, 1)), .9, 1.5 * n(h, w, 20, 1))
    h, w, u, v = ruta("Stra")
    satt("Stra", mix(np.broadcast_to(lin(74, 60, 42), (h, w, 3)), lin(140, 116, 78), sm(.45, .75, n(h, w, 1, 12) * .5 + n(h, w, 12, 1) * .5)), .9, 5 * n(h, w, 2, 4))
    h, w, u, v = ruta("Lins")                                                # lyktglas: räfflat, ljus reflektor bakom
    rr = np.hypot(u - .5, v - .5) * 2
    raff = .5 + .5 * np.cos(u * 2 * math.pi * 11)
    f = mix(np.broadcast_to(lin(150, 156, 152), (h, w, 3)), lin(206, 206, 192), raff * .6 + .4 * np.exp(-(rr / .35) ** 2))
    satt("Lins", f * (1 - .55 * sm(.80, 1., rr))[..., None], .10, 7 * raff)
    for r in ("Blad", "Kal", "Lok1", "Lok2", "Morot", "Potatis", "Apple", "Paron", "Tomat1", "Tomat2", "Gurka", "ApplG", "Gron"):      # i spelets dagsljus blev varorna ljusa och lysande
        x, y, w, h = REG[r]
        F[y:y + h, x:x + w] *= .74
        RU[y:y + h, x:x + w] = np.clip(RU[y:y + h, x:x + w] + .12, 0, .95)
    dx, dy = np.gradient(H, axis=1), np.gradient(H, axis=0)
    g = np.clip(np.sqrt(dx * dx + dy * dy), 0, None)
    k = np.where(g > 1.5, 1.5 / np.maximum(g, 1e-6), 1)                      # rutornas gränser ger annars en brant kant
    dx, dy = dx * k, dy * k
    l = np.sqrt(dx * dx + dy * dy + 1)
    sr = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055)
    b8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype("uint8")
    Image.fromarray(b8(np.dstack([sr(np.clip(F * .78, 0, 1)), RU])), "RGBA").save(sys.argv[1] + "/SO_Miljo_TorgVara_BCR.tif", compression=None)
    Image.fromarray(b8(np.dstack([.5 - dx / l * .5, .5 + dy / l * .5, np.zeros_like(H), np.ones_like(H)])), "RGBA").save(sys.argv[1] + "/SO_Miljo_TorgVara_NMO.tif", compression=None)
    if len(sys.argv) > 2:
        Image.fromarray(b8(sr(np.clip(F, 0, 1)))).resize((1400, 1400)).save(sys.argv[2])
    print("VARA OK")
