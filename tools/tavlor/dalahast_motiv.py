"""Tavlan med dalahästen: profilen och målningen är den tre meter höga hästens (tools/miljo/dala.py, dala_tex.py), kurbitsen växer ur sadeln.
    python tools\\tavlor\\dalahast_motiv.py <utmapp> [atlas]     -> egen_dalahast.png; atlas = lägg motivet i SO_Tavla_Small_Dalahast_BCR.tif"""
import ast, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools/smaobjekt"), str(ROOT / "tools/miljo")]
import form  # noqa: E402
W, H = 1310, 2048
MOD = ROOT / "mod/SkandinaviskaObjekt/Assets"


def hast():
    """Hästen sedd från sidan, 3,2 x 3,2 m: RGBA"""
    src = (ROOT / "tools/miljo/dala.py").read_text(encoding="utf8"); fn = next(n for n in ast.parse(src).body if getattr(n, "name", "") == "hast")
    fn.body[-1] = ast.parse("return f").body[0]
    ns = dict(Falt=form.Falt, brus3=form.brus3, np=np); exec(compile(ast.Module([fn], []), "dala", "exec"), ns); f = ns["hast"](.014)
    d, hh = np.asarray(f.d, np.float32), f.h; n = 2048; inne = d < 0; k = d.shape[2] - 1 - np.argmax(inne[:, :, ::-1], 2); K1 = np.minimum(k + 1, d.shape[2] - 1)
    d0, d1 = (np.take_along_axis(d, q[..., None], 2)[..., 0] for q in (k, K1)); z = f.lo[2] + hh * (k + np.clip(d0 / (d0 - d1 - 1e-9), 0, 1)); m = d.min(2); z = np.where(m < 0, z, np.nan)
    from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
    i = distance_transform_edt(np.isnan(z), return_indices=True)[1]; z = gaussian_filter(z[tuple(i)], 1.6)                      # fyll ut utanför profilen
    u, v = np.meshgrid((np.arange(n) + .5) / n * 3.2 - 1.6, 3.2 - (np.arange(n) + .5) / n * 3.2 - .16); G = [(u - f.lo[0]) / hh, (v - f.lo[1]) / hh]
    Z, S = map_coordinates(z, G, order=3, mode="nearest"), map_coordinates(m, G, order=1, mode="constant", cval=1.); gx, gy = np.gradient(Z, 3.2 / n, axis=1), -np.gradient(Z, 3.2 / n, axis=0)
    N = np.dstack([-gx, -gy, np.ones_like(Z)]); N /= np.linalg.norm(N, axis=2)[..., None]; L = np.clip(.48 + .52 * (N @ np.array((.25, .62, .74))), .22, 1.0)
    farg = np.asarray(Image.open(MOD / "Structures/Cultural/Nordic/Miljo/Data/SO_Miljo_Dala_BCR.tif").convert("RGB").resize((n, n), 3), np.float32)
    return Image.fromarray(np.dstack([np.clip(farg * (.35 + .95 * L[..., None]), 0, 255), np.clip(.5 - S / .006, 0, 1) * 255]).astype("uint8"), "RGBA")


def motiv():
    src = (ROOT / "tools/miljo/dala_tex.py").read_text(encoding="utf8").split("# sadeln")[0].replace("PX, SS, M = 2048, 2, 3.2", "PX, SS, M = 2048, 2, 4.6"); g = {}; exec(compile(src, "dala_tex", "exec"), g)
    N, im, D, r = g["N"], g["im"], g["D"], g["rnd"]; BL, GUL, VIT, GRON, LJ, BLA, LB, ROD = (g[k] for k in ("BL", "GUL", "VIT", "GRON", "LJGRON", "BLA", "LJBLA", "ROD")); P = g["P"]
    D.rectangle((0, 0, N, N), fill=(38, 58, 84))
    for _ in range(1500):                                                                                # penseldrag i bakgrunden
        x, y, l, c = r.uniform(0, N), r.uniform(0, N), r.uniform(80, 300), r.integers(-7, 8); D.line([(x, y), (x + l, y + r.normal(0, 14))], fill=(38 + int(c), 58 + int(c), 84 + int(c)), width=int(r.integers(10, 34)))
    D.polygon([P(-1.6, 0), P(3, 0), P(3, .62)] + [P(x, .62 + .03 * math.sin(x * 3.1)) for x in np.linspace(3, -1.6, 60)], fill=(58, 74, 52))
    ros, rank = g["blomma"], g["ranka"]; gron = [(GRON, LJ), (LJ, VIT), (BLA, LB)]
    for s in (1, -1):                                                                                     # kurbitsen
        rank([(-.03, 2.0), (.06 * s, 2.95), (.72 * s, 2.95), (.98 * s, 3.45)], .030, LJ, None, gron, 8, .25); rank([(-.03, 2.0), (.10 * s, 3.1), (.45 * s, 3.45), (.42 * s, 3.95)], .028, LJ, None, gron, 7, .21)
        ros(.98 * s, 3.52, .20, VIT, GUL, ROD, 8); ros(.42 * s, 3.98, .17, GUL, VIT, ROD, 7); ros(.62 * s, 3.06, .13, LB, VIT, GUL, 7)
    rank([(-.03, 2.0), (-.05, 2.7), (.03, 3.3), (0, 3.6)], .034, LJ, None, gron, 7, .22); ros(0, 3.52, .30, ROD, VIT, GUL, 9); ros(0, 2.98, .17, VIT, LB, GUL, 8)
    for y in (.13, 4.47):
        for x in np.arange(-1.30, 1.31, .13): g["prick"](x, y, .020, GUL)
    for x in (-1.34, 1.34):
        for y in np.arange(.26, 4.40, .1305): g["prick"](x, y, .020, GUL)
    h = hast(); k = .80; m = int(3.2 * k / 4.6 * N); h = h.resize((m, m), 1); ox, oy = P(-1.6 * k - .01, .40 + 3.2 * k); skugga = Image.new("L", (N, N)); ImageDraw.Draw(skugga).ellipse((*P(-1.12, .50), *P(1.10, .30)), fill=130)
    im.paste((26, 34, 26), (0, 0), skugga.filter(ImageFilter.GaussianBlur(28))); im.paste(h, (int(ox), int(oy)), h)
    b = 4.6 * W / H; im = im.crop((int(P(-b / 2, 0)[0]), 0, int(P(b / 2, 0)[0]), N)).resize((W, H), 1)
    a = np.asarray(im, np.float32); q = np.random.default_rng(3); brus = lambda y, x: np.asarray(Image.fromarray(q.random((y, x)).astype(np.float32)).resize((W, H), 3))[..., None]
    vav = 1 + .025 * (np.sin(np.arange(W) * 1.05)[None, :, None] + np.sin(np.arange(H) * 1.05)[:, None, None]) * .5
    a = a * (.90 + .10 * brus(9, 6) + .07 * (brus(500, 120) - .5)) * vav; gra = a.mean(-1, keepdims=True); a = a * .88 + gra * .12 + np.array((7, 5, 0), np.float32)          # gammal fernissa
    return Image.fromarray(a.clip(0, 255).astype("uint8"))


if __name__ == "__main__":
    m = motiv(); m.save(Path(sys.argv[1]) / "egen_dalahast.png")
    if "atlas" in sys.argv:
        f = MOD / "Props/Decorations/Tavlor/Data/SO_Tavla_Small_Dalahast_BCR.tif"; A = Image.open(f); a = A.getchannel("A") if A.mode == "RGBA" else None; B = A.convert("RGB"); B.paste(m, (0, 0))
        (Image.merge("RGBA", (*B.split(), a)) if a else B).save(f, compression="tiff_lzw"); print(f.name, A.mode, A.size)
