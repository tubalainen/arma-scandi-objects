r"""Klipper ut Systembolagets varor ur bildarken (.tmp\bolag\ark, Nano Banana Pro på magenta botten, påhittade märken).

    python tools\bolag\klipp.py   -> .tmp\bolag\klipp\<id>.png (RGBA, alfa = mask) + kontakt.jpg
Mask och avfärgning är kopierade ur tools\bensin\varor\klipp.py."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
ROOT = Path(__file__).resolve().parents[2]
ARK, UT = ROOT / ".tmp/bolag/ark", ROOT / ".tmp/bolag/klipp"
A = {  # ark: namn rad för rad, "-" = används inte (dubbletter, och en flaska som liknade ett verkligt märke)
    "vin": "r_bell r_vern r_cerro r_wattle r_alma r_roch r_kaap r_masse|v_rhein v_cerro v_tui v_roch v_blau v_kaap v_als v_luna",
    "sprit": "b_duval b_arany b_serena b_adler b_belle ro_mas ro_kaap s_glogg|s_norr s_rim s_torran s_ard s_marsac s_oster s_port s_gin",
    "ol": "o_nord o_berg o_kopp - o_varg o_klost o_hoorn o_abb - o_fett|c_nord c_stark c_varg c_smed c_berg c_hoorn c_kron c_svart|k_nord k_kron k_smed ci_paron ci_hallon c_appel c_paron o_brau",
    "fritt": "f_must f_vinbar f_vitt f_rott f_ol k_fri f_flader f_vatten|l_cream l_orange - p_vodka p_whisky l_port l_punsch l_svart",
    "box": "x_cerro x_wattle x_masse x_chard x_rhein x_mas|w_nord w_kron w_varg|w_bell w_vern w_tom",
    "bros": "t_fisk t_rott t_ol t_sommar|t_ost t_jul t_guide t_fest"}


def mask(a):
    a = a.astype(np.int16); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = np.maximum(np.maximum(r, b), 1); m = (np.minimum(r, b) - g) / mx
    return ~((m > .66) & (np.abs(r - b) < .30 * mx) & (mx > 90))


def avfarga(a):
    """Tar bort magenta som lyser genom glaset och i kanterna. Rosa och röda drycker (r mycket större än b) rörs inte."""
    f = a.astype(np.float32); r, g, b = f[..., 0], f[..., 1], f[..., 2]
    over = np.minimum(r, b) - g
    k = np.clip(over / 50, 0, 1) * ((over > 8) & (np.abs(r - b) < .28 * np.maximum(r, b)))
    gra = g * .6 + np.minimum(r, b) * .4
    for i in range(3):
        f[..., i] = f[..., i] * (1 - k) + gra * k
    return np.clip(f, 0, 255).astype(np.uint8)


def ett(ark):
    a = np.asarray(Image.open(ARK / f"{ark}.png").convert("RGB")); m = mask(a)
    l, c = nd.label(nd.binary_opening(m, np.ones((7, 7)))); ob = nd.find_objects(l); st = nd.sum(m, l, range(1, c + 1))
    K = [(ob[i], i + 1) for i in range(c) if st[i] > 60000]; rader = [r.split() for r in A[ark].split("|")]
    K.sort(key=lambda t: t[0][0].stop)
    if len(K) != sum(map(len, rader)):
        return f"ANTAL {ark} {len(K)} {sum(map(len, rader))}"
    i, ut = 0, []
    for r in rader:
        for (s, nr), n in zip(sorted(K[i:i + len(r)], key=lambda t: t[0][1].start), r):
            if n == "-":
                continue
            p = tuple(slice(max(0, q.start - 6), q.stop + 6) for q in s); q, b = nd.binary_fill_holes(l[p] == nr), a[p]
            if ark != "bros":
                b = avfarga(b)
            rak = n[:2] in ("x_", "w_", "t_")
            if rak:                                                  # raka rutor: största rätvinkliga ytan, utan rundade eller skuggade kanter
                g = .97 if n[0] != "t" else .9
                y, x = np.where(q.mean(1) > .8)[0], np.where(q.mean(0) > .8)[0]; k = 8 if n[0] == "t" else 14
                b = b[y[0] + k:y[-1] - k, x[0] + k:x[-1] - k]; q = np.ones(b.shape[:2], bool)
            else:
                q = nd.binary_erosion(q, iterations=4); ys, xs = np.where(q)
                y, x = slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1); b, q = b[y, x], q[y, x]
                ix = nd.distance_transform_edt(~q, return_distances=False, return_indices=True); b = b[ix[0], ix[1]]
            Image.fromarray(np.dstack([b, (q * 255).astype(np.uint8)])).save(UT / f"{n}.png"); ut.append(f"{n} {q.shape[1]}x{q.shape[0]}")
        i += len(r)
    return f"{ark}: " + ", ".join(ut)


if __name__ == "__main__":
    UT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        print(*ex.map(ett, [k for k in A if (ARK / f"{k}.png").exists()]), sep="\n")
    F, K = sorted(UT.glob("*.png")), 16
    o = Image.new("RGB", (K * 120, (len(F) // K + 1) * 270), (120, 150, 120)); d = ImageDraw.Draw(o)
    for i, f in enumerate(F):
        im = Image.open(f); im.thumbnail((112, 245)); o.paste(im, (i % K * 120 + 4, i // K * 270 + 4), im); d.text((i % K * 120 + 4, i // K * 270 + 252), f.stem, fill="white")
    o.save(UT.parent / "kontakt.jpg", quality=92)
