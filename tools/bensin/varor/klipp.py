r"""Klipper ut varorna ur bildarken (.tmp\bensin\varor\ark, Nano Banana Pro på magenta botten, påhittade märken).

    python tools\bensin\varor\klipp.py   -> .tmp\bensin\varor\klipp\<id>.png (RGBA, alfa = mask) + kontakt.jpg
"""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
ROOT = Path(__file__).resolve().parents[3]
ARK, UT = ROOT / ".tmp/bensin/varor/ark", ROOT / ".tmp/bensin/varor/klipp"
UT.mkdir(parents=True, exist_ok=True)
# ark: (fil, genomskinliga varor där bakgrunden lyser igenom, namn rad för rad; "-" = används inte)
A = [
    ("lask2", True, "cola solfall paron hallon troll citron|vatten vattenc lattcola iste spurt must"),
    ("burk", True, "varg blixt alg norrsken tallar -|mellan latt kalle juice yoghurt fil"),
    ("chips", False, "ch_grill ch_dill ch_salt ch_onion|ch_ost ch_popcorn ch_pinnar ch_not|ch_jord ch_tortilla ch_lins ch_sval"),
    ("pase", True, "g_grodor g_fiskar g_hjartan g_kola g_banan|g_batar g_vin g_mint g_hallon g_persika|g_knapp g_klubb g_tomte g_cola g_ratt"),
    ("kaka", False, "k_tuff k_knaster k_smaland|k_nott k_krokant k_vidder|k_dubbel k_ris k_mint|k_kokos k_pipa k_bond|k_fjall k_jord k_mork|- - -|t_tutti x_havre x_choklad|x_citron x_marie x_peppar"),
    ("bil2", True, "o_10w40 o_5w30 o_2takt o_15w40 glykol|spolar schampo avfett insekt vax|sp_rost sp_las sp_silikon sp_start sp_dack -"),
    ("glass", True, "s_jord s_chok s_paron - - - -|- - - -|- - - -"),
    ("glass2", True, "- - - i_vanilj i_mandel i_hallon i_puck|grillkol brikett ved tandv|lampa batteri doft skrapa"),
    ("tobak", False, "n_grans n_knalle n_skuta n_bruket n_tjarn n_ladan|n_kapten n_norrland n_fjall n_sotare n_vinter n_stan|- - - - - -|c_prarie c_nord c_kobolt c_silver c_mentola c_jan|c_hamn c_ebba c_riddar c_torg c_svarta c_latta"),
    ("mat", True, "m_bulle m_kard m_wiener m_socker|m_muffin m_boll m_dammsug m_munk|m_korv m_brat m_brod m_macka|m_bag_ost m_bag_rak m_sallad m_tunn"),
    ("utrust", False, None),
]
BOXAR = {"utrust": {"u_kaffe1": (0, 0, 1000, 2030), "u_kaffe2": (1010, 0, 2030, 2030), "u_skarm": (2050, 0, 3060, 990), "u_kort": (3080, 0, 4096, 990),
                    "u_tangent": (0, 2060, 1000, 3050), "u_mugg": (1010, 2060, 2030, 3050), "u_ketchup": (2050, 2060, 3060, 3050), "u_senap": (3080, 2060, 4096, 3050),
                    "u_mikro": (0, 3080, 1000, 4096), "u_lott": (1010, 3080, 2030, 4096), "u_servett": (2050, 3080, 3060, 4096), "u_grill": (3080, 3080, 4096, 4096)}}


def ark_bild(n):
    """Originalet om det finns kvar, annars kopian i kalla\\."""
    f = ARK / f"{n}.png"
    return Image.open(f if f.exists() else Path(__file__).with_name("kalla") / f"{n}.jpg").convert("RGB")


def mask(a, grans=.72):
    a = a.astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = np.maximum(np.maximum(r, b), 1)
    m = (np.minimum(r, b) - g) / mx                       # 1 = magenta, 0 = färglöst
    bg = (m > grans) & (np.abs(r - b) < .30 * mx) & (mx > 90)
    linje = ((np.minimum(np.minimum(r, g), b) > 200) | (mx < 40))       # rutnätslinjer: tunna, bara mellan magenta
    f = ~bg
    tunn = f & ~nd.binary_opening(f, np.ones((13, 13)))
    return f & ~(tunn & linje)


def avfarga(a, m):
    """Tar bort magenta som lyser genom klar plast och i kanterna."""
    f = a.astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    over = np.minimum(r, b) - g
    traff = (over > 12) & (np.abs(r - b) < .28 * np.maximum(r, b))
    k = np.clip(over / 60, 0, 1) * traff
    gra = g * .55 + np.minimum(r, b) * .45
    for i in range(3):
        f[..., i] = f[..., i] * (1 - k) + gra * k
    return np.clip(f, 0, 255).astype(np.uint8)


def spara(namn, a, m, klar):
    m = nd.binary_fill_holes(m) if not namn.startswith("o_") and namn not in ("spolar", "doft") else m
    if klar:
        a = avfarga(a, m)
    m = nd.binary_erosion(m, iterations=3)
    ys, xs = np.where(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    a, m = a[y0:y1, x0:x1].copy(), m[y0:y1, x0:x1]
    ix = nd.distance_transform_edt(~m, return_distances=False, return_indices=True)
    a = a[ix[0], ix[1]]                                   # kantfärgen fortsätter utanför masken
    Image.fromarray(np.dstack([a, (m * 255).astype(np.uint8)])).save(UT / f"{namn}.png")
    return m.shape


def ett(rad):
    ark, klar, namn = rad
    tot = {}
    a = np.asarray(ark_bild(ark))
    if ark == "glass2":                                   # "Vanilj" var felstavat i det rättade arket: texten ur första arket
        a = a.copy()
        a[620:1230, 1860:2250] = np.asarray(ark_bild("glass"))[620:1230, 1860:2250]
    m = mask(a, .50 if ark in ("mat", "glass", "glass2") else .72)          # skuggor på botten räknas som botten
    if namn is None:
        for n, (x0, y0, x1, y1) in BOXAR[ark].items():
            q = m[y0:y1, x0:x1].copy()
            l, c = nd.label(q)
            s = nd.sum(q, l, range(1, c + 1))
            tot[n] = spara(n, a[y0:y1, x0:x1], l == 1 + int(np.argmax(s)), False)
        return tot
    l, c = nd.label(nd.binary_opening(m, np.ones((5, 5))))
    ob = nd.find_objects(l)
    st = nd.sum(m, l, range(1, c + 1))
    K = [(ob[i], i + 1) for i in range(c) if st[i] > 40000 and ob[i][0].stop - ob[i][0].start < 3000]
    rader = [r.split() for r in namn.split("|")]
    K.sort(key=lambda t: t[0][0].start + t[0][0].stop)
    if len(K) != sum(map(len, rader)):
        print("ANTAL", ark, len(K), sum(map(len, rader)), [(k[0][0].start, k[0][1].start, k[0][0].stop, k[0][1].stop) for k in K])
        return tot
    i = 0
    for r in rader:
        for (s, nr), n in zip(sorted(K[i:i + len(r)], key=lambda t: t[0][1].start), r):
            if n != "-":
                p = tuple(slice(max(0, q.start - 6), q.stop + 6) for q in s)
                tot[n] = spara(n, a[p], nd.binary_closing(l[p] == nr, iterations=3), klar)
        i += len(r)
    return tot


def main():
    from concurrent.futures import ProcessPoolExecutor
    tot = {}
    with ProcessPoolExecutor(5) as ex:
        for t in ex.map(ett, A):
            tot |= t
    # tidningar och lösgodis: raka rutor, den sammanhängande biten runt rutans mitt
    T = "algjakt korsord husvagn - stugliv snickra|fiske knep moped honsliv - sylt|skargard hemmafix hast - tradgard -".split("|")
    L = "hallon fisk banan groda|bil toffee svamp persika|cola knapp skalle mint".split("|")

    def bit(v):
        i = j = len(v) // 2
        while i > 0 and v[i - 1]:
            i -= 1
        while j < len(v) - 1 and v[j + 1]:
            j += 1
        return i + 6, j - 5
    for ark, rad, pre in (("tidning", T, "j_"), ("losgodis", L, "l_")):
        a = np.asarray(ark_bild(ark))
        m = mask(a)
        H, W = m.shape
        for j, r in enumerate(rad):
            r = r.split()
            for i, n in enumerate(r):
                if n == "-":
                    continue
                y0, y1, x0, x1 = H * j // len(rad), H * (j + 1) // len(rad), W * i // len(r), W * (i + 1) // len(r)
                q = m[y0:y1, x0:x1]
                (ya, yb), (xa, xb) = bit(q.mean(1) > .5), bit(q.mean(0) > .5)
                b = a[y0 + ya:y0 + yb, x0 + xa:x0 + xb]
                Image.fromarray(np.dstack([b, np.full(b.shape[:2], 255, np.uint8)])).save(UT / f"{pre}{n}.png")
                tot[pre + n] = b.shape[:2]
    n, K = sorted(tot), 18                                    # kontaktkarta
    o = Image.new("RGB", (K * 140, (len(n) // K + 1) * 170), (90, 120, 90))
    d = ImageDraw.Draw(o)
    for i, x in enumerate(n):
        im = Image.open(UT / f"{x}.png")
        im.thumbnail((130, 145))
        o.paste(im, (i % K * 140 + 5, i // K * 170 + 5), im)
        d.text((i % K * 140 + 5, i // K * 170 + 153), x, fill=(255, 255, 255))
    o.save(UT.parent / "kontakt.jpg", quality=90)
    print(len(tot), "varor")


if __name__ == "__main__":
    main()
