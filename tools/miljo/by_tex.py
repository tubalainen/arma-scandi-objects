r"""Egen textur för byn och skogen (material ByVara): årsringar i sågade ändar, slätt porslin, emalj och maten på långbordet.   python tools\miljo\by_tex.py <ut-mapp> [bild.png]
Allt är räknat här, inget kommer från foton eller spelet. REG ger rutorna, vatten.py och byn.py lägger ut ytorna i dem."""
import math, sys
PX = 1024
REG = {"Ring1": (0, 0, 256, 256), "Ring2": (256, 0, 256, 256), "RingGra": (512, 0, 256, 256), "Tallrik": (768, 0, 256, 128), "MuggVit": (768, 128, 128, 128), "MuggBla": (896, 128, 128, 128),
       "Farsk": (0, 256, 256, 256), "Sill": (256, 256, 256, 128), "SillKott": (256, 384, 256, 128), "Knacke": (512, 256, 256, 256), "Jordg": (768, 256, 256, 256), "Dill": (0, 512, 128, 128), "Lokring": (128, 512, 128, 128), "Saft": (256, 512, 128, 128), "KnackeKant": (384, 512, 128, 128), "Porslin": (512, 512, 128, 128)}


def uv(r, u, v):
    x, y, w, h = REG[r]
    return (x + 3 + (w - 6) * u) / PX, 1 - (y + 3 + (h - 6) * (1 - v)) / PX


if __name__ == "__main__":
    import numpy as np
    from PIL import Image
    rn = np.random.default_rng(29)
    F, RU, H = np.full((PX, PX, 3), .2), np.full((PX, PX), .7), np.zeros((PX, PX))
    lin = lambda *c: np.array([(x / 255 / 12.92) if x < 10.3 else ((x / 255 + .055) / 1.055) ** 2.4 for x in c])
    sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    mix = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]

    def n(h, w, sy, sx):
        f = np.fft.rfft2(rn.standard_normal((h, w)))
        fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]
        g = np.fft.irfft2(f * np.exp(-2 * (math.pi ** 2) * ((fy * sy) ** 2 + (fx * sx) ** 2)), (h, w))
        return np.clip(.5 + .19 * (g - g.mean()) / g.std(), 0, 1)

    def ruta(r):
        x, y, w, h = REG[r]
        v, u = np.mgrid[0:h, 0:w]
        return h, w, (u + .5) / w, 1 - (v + .5) / h

    def satt(r, f, ru, hojd=0.):
        x, y, w, h = REG[r]
        F[y:y + h, x:x + w], RU[y:y + h, x:x + w], H[y:y + h, x:x + w] = f, ru, hojd
    platt = lambda h, w, *c: np.broadcast_to(lin(*c), (h, w, 3)).copy()
    # sågade ändar: årsringar kring en märg som sitter lite snett, torksprickor och mörkare ytterkant
    for r, c, d, antal, mx, my in (("Ring1", (176, 146, 104), (118, 86, 54), 17, .04, -.03), ("Ring2", (160, 134, 98), (104, 78, 52), 22, -.05, .04), ("RingGra", (138, 128, 112), (88, 78, 66), 19, .03, .05)):
        h, w, u, v = ruta(r)
        x, y = (u - .5) * 2 - mx, (v - .5) * 2 - my
        a, q = np.arctan2(y, x), np.hypot(x, y)
        q2 = q * (1 + .035 * np.sin(2 * a + 1) + .02 * np.sin(5 * a)) + .018 * (n(h, w, 14, 14) - .5)
        fas = q2 ** .85 * antal
        host = sm(.45, .92, fas % 1) * (1 - sm(.93, 1., fas % 1))          # smal mörk höstved i varje ring
        f = mix(platt(h, w, *c), lin(*d), .72 * host)
        f = mix(f, lin(*d) * .85, .30 * (1 - sm(.35, .62, q)))              # mörkare kärna
        f = mix(f, lin(74, 66, 56), .55 * sm(.86, .99, q))                  # smuts och bark ytterst
        f = f * (.80 + .40 * n(h, w, 20, 20))[..., None]
        sp = np.zeros((h, w))
        for k in range(5):                                                  # sprickor inifrån och ut
            a0, L = k * 2 * math.pi / 5 + rn.uniform(-.4, .4), rn.uniform(.45, .95)
            da = (a - a0 - .10 * np.sin(6 * q + k) + math.pi) % (2 * math.pi) - math.pi
            sp = np.maximum(sp, np.exp(-(da * q / (.010 + .012 * q)) ** 2) * (q < L) * sm(.02, .12, q))
        sp = np.maximum(sp, np.exp(-(q / .025) ** 2))
        satt(r, mix(f, lin(46, 38, 30), .85 * sp), .92, -1.2 * host - 5 * sp + 1.5 * n(h, w, 1.5, 6))
    # porslin: tallriken har v = 0 mitt i och 1 i kanten, med två blå ränder
    h, w, u, v = ruta("Tallrik")
    f = platt(h, w, 214, 210, 198)
    rand = np.exp(-((v - .93) / .022) ** 2) + .8 * np.exp(-((v - .85) / .010) ** 2)
    satt("Tallrik", mix(f, lin(52, 76, 122), np.clip(rand, 0, 1) * (.75 + .25 * n(h, w, 4, 4))) * (.94 + .10 * n(h, w, 20, 20))[..., None], .30 + .10 * n(h, w, 9, 9))
    h, w, u, v = ruta("Porslin")
    satt("Porslin", platt(h, w, 212, 207, 194) * (.93 + .12 * n(h, w, 20, 20))[..., None], .32)
    for r, c, k in (("MuggVit", (208, 203, 188), (48, 66, 104)), ("MuggBla", (50, 78, 124), (26, 30, 40))):      # emalj: slät, mörk kant, någon nötning
        h, w, u, v = ruta(r)
        f = platt(h, w, *c) * (.90 + .20 * n(h, w, 16, 16))[..., None]
        f = mix(f, lin(*k), sm(.955, .97, v))
        satt(r, mix(f, lin(58, 50, 44), sm(.93, .95, n(h, w, 2.5, 2.5))), .34 + .08 * n(h, w, 8, 8))
    # färskpotatis: ljusgul och slät, med tunt skal som flagnat
    h, w, u, v = ruta("Farsk")
    fl = sm(.56, .62, n(h, w, 10, 7))
    f = mix(platt(h, w, 214, 188, 122), lin(224, 204, 150), n(h, w, 24, 24))
    f = mix(f, lin(178, 140, 80), .55 * fl)
    og = np.zeros((h, w))
    for _ in range(9):
        cx, cy = rn.random(2)
        og = np.maximum(og, np.exp(-((u - cx) / .018) ** 2 - ((v - cy) / .012) ** 2))
    satt("Farsk", mix(f, lin(136, 100, 60), .6 * og), .50 + .20 * fl, 1.2 * fl - 2 * og)
    # sillbitar: silverblått skinn som mörknar mot ryggen, och det rosagrå köttet i snittet
    h, w, u, v = ruta("Sill")
    f = mix(platt(h, w, 176, 184, 190), lin(58, 74, 92), sm(.45, .85, v + .12 * (n(h, w, 8, 12) - .5)))
    f = mix(f, lin(206, 206, 198), .5 * sm(.60, .80, n(h, w, 1.5, 4)) * (1 - v))
    satt("Sill", f, .24, 1.0 * n(h, w, 2, 2))
    h, w, u, v = ruta("SillKott")
    satt("SillKott", mix(platt(h, w, 172, 138, 124), lin(142, 98, 88), sm(.45, .75, n(h, w, 16, 2))), .34, 1.5 * n(h, w, 12, 2))
    # knäckebröd: gropar i förskjutna rader, mörkare toppar, mjöl
    h, w, u, v = ruta("Knacke")
    gu, gv = u * 9, v * 9
    gu = gu + .5 * (np.floor(gv) % 2)
    d = np.hypot(gu % 1 - .5, gv % 1 - .5)
    gr = 1 - sm(.14, .30, d)
    f = mix(platt(h, w, 168, 120, 70), lin(118, 74, 38), sm(.45, .80, n(h, w, 9, 9)))
    f = mix(f, lin(196, 160, 112), .75 * gr)
    f = mix(f, lin(208, 188, 156), .45 * sm(.62, .85, n(h, w, 1.2, 1.2)))
    satt("Knacke", f, .93, -7 * gr + 2.5 * n(h, w, 2, 2))
    h, w, u, v = ruta("KnackeKant")
    satt("KnackeKant", mix(platt(h, w, 150, 104, 60), lin(104, 66, 36), n(h, w, 3, 6)), .93, 3 * n(h, w, 2, 2))
    # jordgubbar: v = 0 i spetsen, 1 vid blomfästet. Kärnor i glesa rader
    h, w, u, v = ruta("Jordg")
    gu, gv = u * 12, v * 9
    gu = gu + .5 * (np.floor(gv) % 2)
    d = np.hypot((gu % 1 - .5) * .8, gv % 1 - .5)
    k = 1 - sm(.09, .15, d)
    grop = 1 - sm(.12, .34, d)
    f = mix(platt(h, w, 168, 22, 20), lin(196, 44, 30), n(h, w, 24, 24))
    f = mix(f, lin(206, 120, 84), .75 * sm(.88, 1., v))
    satt("Jordg", mix(f * (1 - .30 * grop)[..., None], lin(198, 158, 74), .85 * k), .36 + .2 * k, -4 * grop + 3 * k)
    h, w, u, v = ruta("Dill")
    satt("Dill", mix(platt(h, w, 62, 96, 38), lin(98, 128, 56), n(h, w, 12, 2)), .72)
    h, w, u, v = ruta("Lokring")
    satt("Lokring", mix(platt(h, w, 206, 196, 196), lin(142, 74, 104), sm(.70, .92, v)), .34)
    h, w, u, v = ruta("Saft")
    satt("Saft", platt(h, w, 104, 16, 24), .12)
    dx, dy = np.gradient(H, axis=1), np.gradient(H, axis=0)
    g = np.sqrt(dx * dx + dy * dy)
    k = np.where(g > 1.3, 1.3 / np.maximum(g, 1e-6), 1)
    dx, dy = dx * k, dy * k
    l = np.sqrt(dx * dx + dy * dy + 1)
    sr = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055)
    b8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype("uint8")
    Image.fromarray(b8(np.dstack([sr(np.clip(F * .62, 0, 1)), RU])), "RGBA").save(sys.argv[1] + "/SO_Miljo_ByVara_BCR.tif", compression=None)      # lika mörkt som torgets varor: spelets dagsljus är starkt
    Image.fromarray(b8(np.dstack([.5 - dx / l * .5, .5 + dy / l * .5, np.zeros_like(H), np.ones_like(H)])), "RGBA").save(sys.argv[1] + "/SO_Miljo_ByVara_NMO.tif", compression=None)
    if len(sys.argv) > 2:
        Image.fromarray(b8(sr(np.clip(F, 0, 1)))).save(sys.argv[2])
    print("BYVARA OK")
