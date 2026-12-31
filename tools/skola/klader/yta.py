r"""Ytorna till skolans ytterkläder, målade i mönstrets plan: färg, höjd (sömmar, stygn, dragkedja, fickor, mudd, kanaler, väv) och matthet.
    python tools\skola\klader\yta.py <mapp> [plagg]      -> <plagg>_{farg,hojd,matt}.png, 2048 x 2048
Rutan rymmer framstycke (vänster), bakstycke (höger) och luva/krage (nederst)."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt, gaussian_filter
sys.path.insert(0, str(Path(__file__).parent)); import monster as MO  # noqa: E402
S, SKALA = 2048, 1100.                                                                        # pixlar, pixlar per meter


def uv(x, z, del_):
    """Mönsterkoordinat i meter -> textur 0..1 (v uppåt)."""
    x, z, del_ = np.broadcast_arrays(x, z, del_); px = np.where(del_ == 0, 512 + x * SKALA, np.where(del_ == 1, 1536 + x * SKALA, 60 + x * SKALA * 1.35)); py = np.where(del_ < 2, 70 - z * SKALA, 2030 - z * SKALA * 1.35); return np.stack([px / S, 1 - py / S], -1)


# dova färger ur verkliga skoljackor, något urblekta (sRGB): tyg, foder, detaljer
FARG = {"Parkas": ((58, 64, 52), (92, 72, 52), (38, 42, 36)), "Tackjacka": (((34, 41, 56)), (28, 30, 34), (24, 27, 34)), "Skaljacka": ((98, 44, 45), (58, 60, 62), (44, 44, 47)), "Huvtroja": ((118, 119, 120), (128, 129, 130), (96, 97, 99)), "Ullrock": ((112, 92, 68), (62, 50, 44), (70, 56, 42))}


class Duk:
    def __init__(s, namn):
        s.n, s.p, s.r = namn, MO.PLAGG[namn], np.random.default_rng(sum(map(ord, namn))); s.H = np.zeros((S, S), np.float32); f = FARG[namn]; s.C = np.zeros((S, S, 3), np.float32) + np.array(f[0], np.float32); s.M = np.zeros((S, S), np.float32) + .82; s.f = f

    def brus(s, g, fro=0):
        q = gaussian_filter(np.random.default_rng(fro + 7).normal(size=(S, S)).astype(np.float32), g, mode="wrap"); return q / q.std()

    def mask(s, form, mjuk=0.):
        i = Image.new("L", (S, S)); form(ImageDraw.Draw(i)); a = np.asarray(i, np.float32) / 255; return gaussian_filter(a, mjuk) if mjuk else a

    def P(s, x, z, d=0): q = uv(x, z, d); return (float(q[..., 0]) * S, float(1 - q[..., 1]) * S)

    def linje(s, pts, d, br): return s.mask(lambda t: t.line([s.P(x, z, d) for x, z in pts], fill=255, width=br, joint="curve"))

    def som(s, pts, d=0, dubbel=True):
        """Söm: intryckt linje, lite puckligt tyg bredvid och två rader stygn."""
        l = s.linje(pts, d, 3); s.H -= gaussian_filter(l, 2.2) * 1.5; nara = gaussian_filter(l, 9); s.H += nara * s.brus(4, d) * .9; s.C *= 1 - gaussian_filter(l, 2)[..., None] * .35
        for av in ((7, -7) if dubbel else (7,)):
            q = [np.array(s.P(x, z, d)) for x, z in pts]; langd = 0.
            def rita(t):
                rest = 0.
                for a, b in zip(q[:-1], q[1:]):
                    L = np.hypot(*(b - a)); 
                    if L < 1e-6: continue
                    r = (b - a) / L; n = np.array([-r[1], r[0]]) * av; k = rest
                    while k < L: e = min(L, k + 3.4); t.line([tuple(a + r * k + n), tuple(a + r * e + n)], fill=255, width=2); k += 5.6
                    rest = k - L
            m = s.mask(rita, .5); s.H += m * .7 - gaussian_filter(m, 3) * .55; s.C = s.C * (1 - m[..., None] * .5) + np.array(s.f[0], np.float32) * 1.25 * m[..., None] * .5

    def dragkedja(s, x, z0, z1, d=0, br=.0040):
        a, b = s.P(x, z0, d), s.P(x, z1, d); w = br * SKALA; band = s.mask(lambda t: t.rectangle([a[0] - w * 1.5, a[1], a[0] + w * 1.5, b[1]], fill=255), .8); s.C = s.C * (1 - band[..., None]) + np.array((30, 30, 32)) * band[..., None]; s.H = s.H * (1 - band) - .8 * band
        def tand(t):
            for k, y in enumerate(np.arange(a[1], b[1], 2.0)): t.rectangle([a[0] - w * .42 + (.8 if k % 2 else -.8), y, a[0] + w * .42 + (.8 if k % 2 else -.8), y + 1.], fill=255)
        m = s.mask(tand, .4); s.H += m * 1.1; s.C = s.C * (1 - m[..., None]) + np.array((88, 88, 90)) * m[..., None]; s.M = s.M * (1 - m) + .42 * m; s.M = s.M * (1 - band) + .7 * band

    def lopare(s, x, z, d=0, l=.024):
        """Dragkedjans löpare med hängande tagg, sitter där öppningen slutar."""
        for w, h, z0, f, up in ((.0058, .010, z + .004, 104, 3.2), (.0030, l, z - .004, 92, 2.2)):
            a, b = s.P(x - w, z0, d), s.P(x + w, z0 - h, d); m = s.mask(lambda t: t.rounded_rectangle([*a, *b], 3, fill=255), .6); sk = np.clip(gaussian_filter(m, 3) - m, 0, 1); s.C *= 1 - (sk * .6)[..., None]; s.C = s.C * (1 - m[..., None]) + f * m[..., None]; s.H = s.H * (1 - m) + up * m; s.M = s.M * (1 - m) + .36 * m

    def ficka(s, x, z, w, h, lock=True, d=0, sned=0.):
        pts = [(x - w / 2, z), (x + w / 2, z - sned), (x + w / 2, z - h - sned), (x - w / 2, z - h), (x - w / 2, z)]; m = s.mask(lambda t: t.polygon([s.P(*q, d) for q in pts], fill=255), 2.); s.H += m * 2.6; s.som(pts, d, False)
        if lock:
            q = [(x - w / 2 - .004, z + .008), (x + w / 2 + .004, z + .008 - sned), (x + w / 2 + .004, z - h * .34 - sned), (x, z - h * .42 - sned / 2), (x - w / 2 - .004, z - h * .34)]; m = s.mask(lambda t: t.polygon([s.P(*k, d) for k in q], fill=255), 1.4); sk = gaussian_filter(m, 5); s.C *= 1 - (np.clip(sk - m, 0, 1) * .55)[..., None]; s.H += m * 3.2; s.som(q + [q[0]], d, False); s.knapp(x, z - h * .30 - sned / 2, d)

    def knapp(s, x, z, d=0, r=.0062, farg=(58, 56, 52)):
        c = s.P(x, z, d); R = r * SKALA; yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); q = np.hypot(xx - c[0], yy - c[1]) / R; m = np.clip((1 - q) * R * .8, 0, 1); s.H += m * (3.4 - 2.0 * np.clip(1 - q * 1.5, 0, 1)); s.C *= 1 - (np.clip(1.5 - q, 0, .5) * (1 - m))[..., None]; s.C = s.C * (1 - m[..., None]) + np.array(farg) * m[..., None]; s.M = s.M * (1 - m) + .38 * m

    def mudd(s, villkor, tat=3.0, farg=None):
        """Stickad resår: täta ribbor längs trådriktningen."""
        m, rikt = villkor; rib = .5 + .5 * np.cos(rikt / tat * 2 * np.pi); s.H = s.H * (1 - m) + m * (rib * 2.2 - .6 + s.brus(1.2, 5) * .25); s.C = s.C * (1 - m[..., None]) + (np.array(farg or s.f[2]) * (.72 + .36 * rib)[..., None]) * m[..., None]; s.M = s.M * (1 - m) + .93 * m

    def faltet(s):
        """Meterkoordinater för varje pixel, del för del."""
        yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); D = np.where(yy > 1640, 2, np.where(xx < 1024, 0, 1)); X = np.where(D == 0, (xx - 512) / SKALA, np.where(D == 1, (xx - 1536) / SKALA, (xx - 60) / SKALA / 1.35)); Z = np.where(D < 2, (70 - yy) / SKALA, (2030 - yy) / SKALA / 1.35); return X, Z, D


def gor(n):
    s = Duk(n); p = s.p; X, Z, D = s.faltet(); K = MO.kontur(p); yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); v = np.radians(p["vinkel"]); dr = np.array([np.cos(v), -np.sin(v)]); axel = np.array([p["bredd"] * .86, -.055]); langs = (np.abs(X) - axel[0]) * dr[0] + (Z - axel[1]) * dr[1]; tvars = (np.abs(X) - axel[0]) * dr[1] - (Z - axel[1]) * dr[0]
    arm = (D < 2) & (np.abs(X) > np.interp(-Z, [.05, .055 + 2 * p["avidd"] + .035, p["langd"]], [p["bredd"] * .84, p["bredd"], p["fall"] + .006])); hojdband = D < 2
    # tyget: väv eller stickning, svag färgskiftning, noppor
    if n == "Huvtroja": s.H += (np.cos(xx * np.pi / 1.6) * .30 + np.cos((yy + np.abs(((xx / 3.2) % 1) - .5) * 3) * np.pi / 1.7) * .22) * .45; s.C *= (1 + .085 * s.brus(.8, 1) + .05 * s.brus(2.2, 2))[..., None]
    elif n == "Ullrock": s.H += s.brus(1.1, 1) * .55 + np.cos((xx + yy) * np.pi / 3.2) * .35; s.C *= (1 + .09 * s.brus(1.0, 1) + .055 * np.cos((xx + yy) * np.pi / 3.2) + .04 * s.brus(5, 2))[..., None]
    elif n == "Tackjacka": s.H += s.brus(1.5, 1) * .10; s.C *= (1 + .012 * s.brus(1.2, 1))[..., None]; s.M += -.24 + .03 * s.brus(20, 3)
    else: s.H += s.brus(.9, 1) * .05 + s.brus(4, 5) * .10; s.C *= (1 + .03 * s.brus(.9, 1) + .02 * s.brus(3, 2))[..., None]
    # skrynklor av användning: små veck som går åt slumpvisa håll, tätast vid armveck
    skr = s.brus(9, 11) * s.brus(26, 12); arv = np.exp(-((langs - p["arm"] * .45) / .07) ** 2) * arm; s.H += np.clip(skr, -2, 2) * 1.1 + arv * np.clip(s.brus(7, 13), -2, 2) * 1.6
    fallz_ = p["langd"]
    if n == "Tackjacka":                                                                       # kanaler med dun: buktar mellan sömmarna och rynkar mot dem
        t = np.where(arm, langs, -Z + (D == 2) * .4) / .052; q = np.abs(np.sin(np.pi * t)); dun = np.where(D == 2, .28, 1.) * np.clip((fallz_ + Z) / .03, 0, 1) ** .5; s.H += (np.sqrt(q) * 12 - 6) * dun; nara = np.exp(-(q / .28) ** 2); rynk = gaussian_filter(np.random.default_rng(3).normal(size=(S, S)).astype(np.float32), (9, 2.2)); rynk /= rynk.std(); s.H += nara * rynk * 2.4; lin = np.exp(-(q / .035) ** 2); s.C *= (1 - lin * .45)[..., None]
    halsb = p["hals"]; u0 = -.075
    for d in (0, 1):
        for g in (1, -1):
            s.som([(g * p["bredd"] * .86, -.058), (g * (p["bredd"] * .84), -.13), (g * p["bredd"] * .90, -.055 - 2 * p["avidd"] - .02)], d); s.som([(g * a[0] * .995, a[1] - .006) for a in K["axel"][:18]], d, False)
    fallz = -p["langd"]
    if n in ("Parkas", "Skaljacka", "Ullrock"):
        for d in (0, 1): s.som([(-p["fall"], fallz + .026), (0, fallz + .020), (p["fall"], fallz + .026)], d, False)
        for d in (0, 1):
            for g in (1, -1): a, b = axel + dr * (p["arm"] - .028), None; nn = np.array([np.sin(v), np.cos(v)]); s.som([(g * a[0], a[1]), (g * (a - nn * 2 * p["mudd"])[0], (a - nn * 2 * p["mudd"])[1])], d, False)
    if n in ("Huvtroja", "Tackjacka"):
        bm = .055 if n == "Huvtroja" else .030; s.mudd((((langs > p["arm"] - bm) & arm).astype(np.float32), tvars * SKALA), 3.4); s.mudd(((hojdband & ~arm & (Z < fallz + bm)).astype(np.float32), X * SKALA), 3.4)
    if n == "Parkas":
        m = s.mask(lambda t: t.rectangle([*s.P(-.006, u0 - .0), *s.P(.040, fallz + .012)], fill=255), 1.2); s.C *= 1 - (np.clip(gaussian_filter(m, 5) - m, 0, 1) * .6)[..., None]; s.H += m * 2.6; s.som([(.040, u0), (.040, fallz + .012)], 0); [s.knapp(.030, z) for z in np.arange(-.12, fallz + .05, -.088)]
        [s.ficka(g * .135, -.37, .135, .155) for g in (1, -1)]; s.ficka(-.115, -.155, .095, .10); s.som([(-.23, -.30), (.23, -.30)], 1); s.som([(-.23, -.30), (-.02, -.302)], 0, False)
    if n == "Skaljacka":
        s.som([(-.21, -.175), (.21, -.175)], 0); s.som([(-.21, -.165), (.21, -.165)], 1)
        ok = (D < 2) & (Z > -.170) & ~arm; s.C = np.where((ok)[..., None], s.C * (np.array(s.f[2]) / np.array(s.f[0])), s.C)                              # mörkare ok
        s.dragkedja(0, u0, fallz + .02)
        for g in (1, -1): s.dragkedja(g * .125, -.36, -.52, br=.0032)
        band = np.clip(1 - np.abs((langs - p["arm"] * .62) / .0125) ** 12, 0, 1) * arm + np.clip(1 - np.abs((Z + .43) / .0125) ** 12, 0, 1) * ((D == 1) & ~arm)                       # reflexband
        band = gaussian_filter(band.astype(np.float32), .7); s.H += band * 1.5; s.C = s.C * (1 - band[..., None]) + (np.array((150, 152, 150)) * (1 + .05 * np.cos(xx * np.pi / 3) * np.cos(yy * np.pi / 3) - .10 * np.clip(s.brus(6, 21), 0, 2))[..., None]) * band[..., None]; s.M = s.M * (1 - band) + .40 * band
    if n == "Tackjacka": s.dragkedja(0, u0, fallz + .03); [s.dragkedja(g * .15, -.34, -.45, br=.0032) for g in (1, -1)]
    if n in ("Skaljacka", "Tackjacka"): s.lopare(0, u0 - p["oppen"] - .002)
    if n == "Huvtroja":
        s.dragkedja(0, u0, fallz + .055)
        for g in (1, -1): pts = [(g * .03, -.33), (g * .115, -.33), (g * .185, -.42), (g * .185, -.50), (g * .03, -.50), (g * .03, -.33)]; m = s.mask(lambda t: t.polygon([s.P(*q) for q in pts], fill=255), 1.5); s.H += m * 2.6; s.som(pts, 0, False)
    if n == "Ullrock":
        m = s.mask(lambda t: t.rectangle([*s.P(0, u0), *s.P(.055, fallz + .01)], fill=255), 1.2); s.C *= 1 - (np.clip(gaussian_filter(m, 6) - m, 0, 1) * .6)[..., None]; s.H += m * 3.; s.som([(.055, u0), (.055, fallz + .01)], 0, False); [s.knapp(.030, z, r=.0115, farg=(52, 38, 28)) for z in np.arange(-.14, -.62, -.115)]
        [s.ficka(g * .135, -.42, .14, .155) for g in (1, -1)]; s.som([(0, -.05), (0, fallz)], 1)
    # luva eller krage: sömmar mitt på och runt kanten
    L = 60 + .30 * SKALA * 1.35
    if p["luva"]:
        h = p["luva"]; mitt = .17; s.som([(mitt, .01), (mitt, h)], 2); s.som([(.022, .0), (.022, h)], 2, False); s.som([(.318, 0), (.318, h)], 2, False)
        for a in (.012, .328): s.knapp(a + (.004 if a < .1 else -.004), .02, 2, r=.0035, farg=(120, 118, 112))
    # bruk: urblekt på axlar och framkanter, mörkare vid mudd, ficka och fåll, svaga fläckar
    blek = np.clip(1 - np.abs(Z) / .22, 0, 1) * (D < 2) * .09; smuts = np.clip((langs - p["arm"] + .07) / .07, 0, 1) * arm * .16 + np.clip((fallz + .05 - Z) / .05, 0, 1) * (D < 2) * ~arm * .13; s.C = s.C * (1 + blek - smuts + .035 * s.brus(60, 31) + .02 * s.brus(22, 32))[..., None]; fl = np.clip(s.brus(34, 33) - 1.7, 0, 1) * .16; s.C *= (1 - fl)[..., None]; s.M += .04 * s.brus(40, 34)
    s.C *= (1 + np.clip((s.H - gaussian_filter(s.H, 3)) * .05, -.18, .12))[..., None]                    # ljus på upphöjda trådar, mörkt i sömmarna
    return s


if __name__ == "__main__":
    M = Path(sys.argv[1])
    for n in sys.argv[2:] or MO.PLAGG:
        s = gor(n); Image.fromarray(s.C.clip(6, 235).astype("uint8")).save(M / f"{n}_farg.png"); h = (s.H * 900 + 32768).clip(0, 65535).astype("uint16"); Image.fromarray(h).save(M / f"{n}_hojd.png"); Image.fromarray((s.M.clip(.2, .98) * 255).astype("uint8")).save(M / f"{n}_matt.png"); print(n, "höjd", float(s.H.min()), float(s.H.max()), flush=True)
