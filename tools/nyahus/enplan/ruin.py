"""Enplansvillans ruin: sockel och golv ligger kvar, tegelväggarna som taggiga stumpar, skorstenen med öppna spisen står, och raset ligger i högar av tegel, panel, reglar och takpannor."""
import math, random
from form import *  # noqa: F401,F403
import form
import ute
from plan import *  # noqa: F401,F403
import inne as I
from ute import kolp, hojd, vid, VAGG

R_ = random.Random(1974); N = .45


def _stumpar():
    """Höjden per väggbit: högst mot hörnen, lägst mitt på; öppningarna går ner till golvet eller bröstningen."""
    V = []
    for r in "nsov":
        L = BX if r in "ns" else NZ - T; n = round(2 * L / N); L0 = -L
        for i in range(n):
            a, b = L0 + 2 * L * i / n, L0 + 2 * L * (i + 1) / n; t = abs(2 * (i + .5) / n - 1); h = F0 + .30 + 2.0 * t ** 3.0 + R_.uniform(-.25, .40); m = (a + b) / 2
            for q, c, y, s in UT:
                w = MATT[s][0] / 2
                if q == r and abs(m - c) < w + .05: h = min(h, y + (.02 if s in "dp" else R_.uniform(-.12, .0)))
            if r == 'n': a, b = (max(a, RX), b) if m > 0 else (a, min(b, -RX))      # entrén är indragen: bitarna slutar i hörnet
            if b - a < .02: continue
            V.append((r, a, b, h, R_.uniform(-.16, .16)))
    return V


def _hogar():
    """Bråtehögarna: mitt, mått och höjd, och det som ligger i dem."""
    H = [(-5.6, 2.7, 1.6, 1.3, .80), (-3.0, 2.8, 1.4, 1.3, .65), (-5.8, -2.3, 1.5, 1.8, .85), (-3.6, -1.2, 1.3, 1.5, .70), (-.1, 1.0, 1.0, 1.5, .55), (-.2, -2.6, .9, 1.4, .75), (2.7, -2.5, 1.5, 1.5, .85), (2.5, 2.5, .9, 1.5, .70), (5.5, 2.4, 1.7, 1.6, .80), (6.0, -2.5, 1.3, 1.6, .90), (4.2, 0, 1.6, .5, .40), (4.9, 5.6, 1.5, .7, .40), (3.5, -5.5, 1.6, .7, .35)]; S = []
    for hx, hy, rx, ry, h in H:
        for _ in range(50 if abs(hy) < 4 else 22):
            r, w = R_.random() ** .6, R_.uniform(0, 6.283); z = F0 * (abs(hy) < 4) + h * max(.10, 1 - r * .95) + R_.uniform(-.03, .13)
            k = R_.choice(("panel", "regel", "regel", "foder", "golv", "tegel", "tegel", "puts", "mur", "mur", "mur", "tapet")); L = {"panel": R_.uniform(.9, 2.3), "regel": R_.uniform(1.0, 2.8), "foder": R_.uniform(.6, 1.5), "golv": R_.uniform(.7, 1.9), "tegel": .40, "puts": R_.uniform(.4, .9), "mur": R_.choice((.25, .25, .25, .52)), "tapet": R_.uniform(.5, 1.0)}[k]
            S.append((k, hx + rx * r * math.cos(w), hy + ry * r * math.sin(w), z, L, R_.uniform(0, 360), R_.uniform(-17, 17), R_.uniform(-24, 24)))
    return H, S


VAG, (HOG, SAK) = _stumpar(), _hogar()
DIM = {"panel": (.15, .024, "enpan"), "regel": (.10, .10, "mhtra"), "foder": (.11, .024, "mhfod"), "golv": (.12, .03, "golv_furu"), "tegel": (.24, .025, "entak"), "puts": (.45, .035, "mhtakv"), "tapet": (.55, .014, "tapet_e"), "mur": (.12, .07, "entegr")}


def _topp(a, b, h, lut, y0, y1, mat, uv=None):
    """Väggbit med sned, avbruten överkant."""
    za, zb = h - lut, h + lut; P = [(a, .26), (b, .26), (b, max(.34, zb)), (a, max(.34, za))]; U = uv or (lambda p: (p[0] / .6, p[2] / .6))
    for y, k, m in ((y1, 1, mat[0]), (y0, -1, mat[1])): Q = [(x, y, z) for x, z in P]; ruta(Q, [U(p) if k > 0 else (p[0] / .6, p[2] / .6) for p in Q], m, (0, k, 0))
    Q = [(a, y0, P[3][1]), (b, y0, P[2][1]), (b, y1, P[2][1]), (a, y1, P[3][1])]; ruta(Q, [(p[0], p[1]) for p in Q], "mhtra", (0, 0, 1))
    for x, z, k in ((a, P[3][1], -1), (b, P[2][1], 1)): Q = [(x, y0, .26), (x, y1, .26), (x, y1, z), (x, y0, z)]; ruta(Q, [(p[1], p[2]) for p in Q], "mhtra", (k, 0, 0))
    if b - a > .05: kolp([(a, y0, .26), (b, y0, .26), (b, y0, P[2][1]), (a, y0, P[3][1])], (0, y1 - y0, 0), "wood")


def ruinen():
    for r in "sov": L = NZ if r in "ov" else BX; ute.sockel(r, -L, L)
    for a, b in ((-BX, -RX), (RX, BX)): ute.sockel("n", a, b)
    ute.sockel("n", -RX, RX, RZ); [ute.sockel(r, RZ, NZ, x) for r, x in (("o", -RX), ("v", RX))]
    for a, b, c, d in ((-IX, IX, -IZ, RZ - T), (-IX, -1.45, RZ - T, IZ), (1.45, IX, RZ - T, IZ)): lada(a, b, c, d, F0 - .06, F0, "golv_furu", 0, uv=lambda V: (V[0] / .55, V[1] / .55))
    kol(-BX, BX, -NZ, RZ, -.6, F0, "concrete"); [kol(*sorted((s * RX, s * BX)), RZ, NZ, -.6, F0, "concrete") for s in (-1, 1)]; B_ = [(r, a, b, h, l, ute.PLAN[r]) for r, a, b, h, l in VAG]
    for i, (a, b) in enumerate(((-RX, -.70), (.70, RX))): B_.append(("n", a, b, F0 + (1.5, .9)[i], .12, RZ))
    for i in range(3): D_ = (NZ - .012 - RZ) / 3; a = RZ + i * D_; B_ += [("o", a, a + D_, F0 + 1.3 - .2 * i, .1, -RX), ("v", a, a + D_, F0 + .7 + .25 * i, -.1, RX)]
    for r, a, b, h, lut, pl in B_:
        m = (a + b) / 2; w = pl in (RZ, RX, -RX) or any(f[0] < m < f[1] for f in FALT.get(r, ()))
        with vid(r, pl):
            p, q = sorted((VAGG[r][1] * a, VAGG[r][1] * b)); _topp(p, q, h, lut, -T, 0, ("enpan" if w else "entegr", "tapet_e"), (lambda c: (c[0] / 1.2, hojd(c[2]))) if w else ute.tuv)
            if form.LOD == 0 and not w:                                        # lösa stenar i mursticket
                for i in range(2): u = p + (q - p) * (.25 + .5 * i); z = h + lut * (i - .5); lada(u - .10, u + .10, -.125, -.005, z - .05, z + .075 * (1 + i % 2), "entegr", .004, uv=lambda V: ((V[0] + V[1]) / 1.2, V[2] / 1.2))
            if form.LOD < 2 and h > 1.0: m = (p + q) / 2; lada(m - .045, m + .045, -.24, -.15, h - .5, h + .20 + abs(lut) * 1.6, "mhtra", 0, adr=2)
    uv = lambda V: ((V[0] + V[1]) / 1.2, V[2] / 1.2); x0, x1, y0, y1 = SPIS; I.TE, te = "enmur", I.TE; I.spisen(); I.TE = te; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; z = 4.55; lada(cx - .33, cx + .33, cy - .45, cy + .45, T0 - .2, z, "enmur", .01, uv=uv); kol(cx - .33, cx + .33, cy - .45, cy + .45, T0, z, "concrete")
    for dx, dy, h in ((-.33, -.45, .22), (.05, -.2, .38), (-.30, .12, .15), (.06, .18, .30)): lada(cx + dx, cx + dx + .26, cy + dy, cy + dy + .26, z - .05, z + h, "enmur", .008, uv=uv)
    lada(-RX + .01, RX - .01, RZ - .05, NZ + .42, -.5, .245, "nbetong", .014); kol(-RX, RX, RZ, NZ + .42, -.5, .245, "concrete"); lada(-RX - .15, RX + .15, NZ + .40, NZ + .80, -.4, .12, "nbetong", .014)
    a, b, c = ALT; n = 26; R2 = random.Random(3)                                # altanen ligger kvar med hål i trallen
    lada(a + .02, b - .02, c + .02, -NZ - .02, -.25, .20, "enaltan", .004, adr=0); kol(a, b, c, -NZ, -.4, .24, "wood")
    for i in range(n):
        if R2.random() < .25: continue
        y = c + i * (-NZ - c) / n; u, v = (a, b) if R2.random() < .7 else (a + R2.uniform(.3, 2.5), b - R2.uniform(0, 1.5)); lada(u, v, y + .004, y + (-NZ - c) / n - .004, .236, .264, "enaltan", 0 if form.LOD else .004, adr=0)
    for hx, hy, rx, ry, h in HOG:                                               # låga rundade högar av puts och grus
        g = F0 - .03 if abs(hy) < 4.3 else -.05; n = 12 if form.LOD == 0 else 8; ring = lambda q, z: [(hx + rx * q * (1 + .11 * sin(3 * t + hx) + .07 * sin(7 * t + hy * 3)) * cos(t), hy + ry * q * (1 + .11 * sin(3 * t + hx) + .07 * sin(7 * t + hy * 3)) * sin(t), z) for t in (2 * pi * i / n for i in range(n))]
        K = [ring(1.12, g), ring(.72, g + h * .52), ring(.34, g + h * .88)]; topp = (hx, hy, g + h)
        for A, B_ in zip(K, K[1:]):
            for i in range(n): j = (i + 1) % n; Q = [A[i], A[j], B_[j], B_[i]]; m = Vector((A[i][0] - hx, A[i][1] - hy, 1)); ruta(Q, [(p[0] / 1.1, p[1] / 1.1) for p in Q], "mhsock", tuple(m))
        for i in range(n): Q = [K[2][i], K[2][(i + 1) % n], topp]; ruta(Q, [(p[0] / 1.1, p[1] / 1.1) for p in Q], "mhsock", (0, 0, 1))
        if form.LOD == 0:
            V = [ring(1.12, g)[i] for i in range(0, n, 2)], [ring(.34, g + h * .9)[i] for i in range(0, n, 2)]; A, B_ = ([E(form.T[-1] @ Vector(p)) for p in q] for q in V); k = len(A)
            form.MOD.col.append(([A, B_, *[[A[i], A[(i + 1) % k], B_[(i + 1) % k], B_[i]] for i in range(k)]], [sum(p[i] for p in A + B_) / (2 * k) for i in range(3)], GM["concrete"]))
    for i, (k, x, y, z, L, rz, rx, ry) in enumerate(SAK):
        if form.LOD == 2 and (L < 1.3 or i % 2) or form.LOD == 1 and k in ("tegel", "foder") and i % 2: continue
        b, t, m = DIM[k]
        with at(x, y, z, rz=rz, rx=rx, ry=ry):
            uv = (lambda V: (V[1] / 1.2, .1 + V[0] / 4)) if k == "panel" else (lambda V: ((V[0] + V[2]) / 1.2, V[1] / 1.2)) if k == "mur" else (lambda V: (V[0] / .6, V[1] / .6)); lada(-L / 2, L / 2, -b / 2, b / 2, -t / 2, t / 2, m, .003 if k in ("regel", "golv", "foder") else 0, adr=0, uv=uv if k != "regel" else None)
            if k == "regel" and L > 1.8: kol(-L / 2, L / 2, -b / 2, b / 2, -t / 2, t / 2, "wood")


RUIN = {"Ruin_A": (ruinen,)}
