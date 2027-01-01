"""Mansardhusets ruin: sockel och golv ligger kvar, ytterväggarna som taggiga stumpar, skorstenen står, och raset ligger i högar av panel, reglar, tegelpannor och puts."""
import math, random
from form import *  # noqa: F401,F403
import form
import ute
from plan import *  # noqa: F401,F403
from ute import kolp, hojd, vid, VAGG

R_ = random.Random(1926); N = .42


def _stumpar():
    """Höjden per väggbit: högst mot hörnen, lägst mitt på; öppningarna går ner till golvet eller bröstningen."""
    V = []
    for r in "nsov":
        L = BX if r in "ns" else NZ - T; n = round(2 * L / N); L0 = -L
        for i in range(n):
            a, b = L0 + 2 * L * i / n, L0 + 2 * L * (i + 1) / n; t = abs(2 * (i + .5) / n - 1); h = F0 + .35 + 2.3 * t ** 2.4 + R_.uniform(-.25, .40); m = (a + b) / 2
            for q, c, y, s in UT:
                w = MATT[s][0] / 2
                if q == r and y < 3 and abs(m - c) < w + .05: h = min(h, y + (.02 if s in "db" else R_.uniform(-.12, .0)))
            V.append((r, a, b, h, R_.uniform(-.16, .16)))
    return V


def _hogar():
    """Bråtehögarna: mitt, mått och höjd, och det som ligger i dem."""
    H = [(-3.3, 1.9, 1.7, 1.5, .75), (-3.2, -1.7, 1.6, 1.7, .85), (.1, 2.0, 1.1, 1.4, .60), (.1, -1.9, 1.1, 1.5, .70), (3.4, 2.1, 1.5, 1.4, .65), (3.3, -1.9, 1.7, 1.6, .90), (-.2, 5.3, 1.2, .8, .40), (4.0, -4.9, 1.2, .6, .30)]; S = []
    for hx, hy, rx, ry, h in H:
        for _ in range(62 if abs(hy) < 4 else 22):
            r, w = R_.random() ** .6, R_.uniform(0, 6.283); z = F0 * (abs(hy) < 4) + h * max(.10, 1 - r * .95) + R_.uniform(-.03, .13)
            k = R_.choice(("panel", "panel", "regel", "foder", "golv", "tegel", "tegel", "puts", "tapet")); L = {"panel": R_.uniform(.9, 2.3), "regel": R_.uniform(1.0, 2.8), "foder": R_.uniform(.6, 1.5), "golv": R_.uniform(.7, 1.9), "tegel": .40, "puts": R_.uniform(.4, .9), "tapet": R_.uniform(.5, 1.0)}[k]
            S.append((k, hx + rx * r * math.cos(w), hy + ry * r * math.sin(w), z, L, R_.uniform(0, 360), R_.uniform(-17, 17), R_.uniform(-24, 24)))
    return H, S


VAG, (HOG, SAK) = _stumpar(), _hogar()
DIM = {"panel": (.15, .024, "mhpan"), "regel": (.10, .10, "mhtra"), "foder": (.11, .024, "mhfod"), "golv": (.12, .03, "golv_furu"), "tegel": (.24, .025, "mhtak"), "puts": (.45, .035, "mhtakv"), "tapet": (.55, .014, "tapet_a")}


def _topp(a, b, h, lut, y0, y1, mat, uv=None):
    """Väggbit med sned, avbruten överkant."""
    za, zb = h - lut, h + lut; P = [(a, .42), (b, .42), (b, max(.5, zb)), (a, max(.5, za))]; U = uv or (lambda p: (p[0] / .6, p[2] / .6))
    for y, k, m in ((y1, 1, mat[0]), (y0, -1, mat[1])): Q = [(x, y, z) for x, z in P]; ruta(Q, [U(p) if k > 0 else (p[0] / .6, p[2] / .6) for p in Q], m, (0, k, 0))
    Q = [(a, y0, P[3][1]), (b, y0, P[2][1]), (b, y1, P[2][1]), (a, y1, P[3][1])]; ruta(Q, [(p[0], p[1]) for p in Q], "mhtra", (0, 0, 1))
    for x, z, k in ((a, P[3][1], -1), (b, P[2][1], 1)): Q = [(x, y0, .42), (x, y1, .42), (x, y1, z), (x, y0, z)]; ruta(Q, [(p[1], p[2]) for p in Q], "mhtra", (k, 0, 0))
    if b - a > .05: kolp([(a, y0, .42), (b, y0, .42), (b, y0, P[2][1]), (a, y0, P[3][1])], (0, y1 - y0, 0), "wood")


def ruinen():
    for r in "nsov": L = NZ if r in "ov" else BX; ute.sockel(r, -L - .028 * (r in "ns"), L + .028 * (r in "ns"), [])
    lada(-IX, IX, -IZ, IZ, F0 - .06, F0, "golv_furu", 0, uv=lambda V: (V[0] / .55, V[1] / .55)); kol(-BX, BX, -NZ, NZ, -.6, F0, "concrete")
    TAP = {"n": "tapet_e", "s": "tapet_e", "o": "tapet_a", "v": "tapet_e"}
    for r, a, b, h, lut in VAG:
        s = VAGG[r][1]; pl = ute.PLAN[r]
        with vid(r, pl):
            p, q = sorted((s * a, s * b)); _topp(p, q, h, lut, -T, 0, ("mhpan", TAP[r]), lambda c: (c[0] / 1.2, hojd(c[2])))
            if form.LOD < 2 and h > 1.0:                                       # avbrutna reglar som sticker upp ur väggen
                m = (p + q) / 2; lada(m - .05, m + .05, -.19, -.06, h - .5, h + .16 + abs(lut) * 1.6, "mhtra", 0, adr=2)
                lada(m - .024, m + .024, -.004, .0185, .44, h - abs(lut) - .02, "mhpan", 0, adr=2, uv=lambda V: (V[0] / 1.2, hojd(V[2])))
    x0, x1, y0, y1 = MUR; z = 6.1; lada(x0, x1, y0, y1, F0, z, "ntegel", .01, uv=lambda V: (V[0] + V[1], V[2])); kol(x0, x1, y0, y1, F0, z, "concrete")
    for i, (dx, dy, h) in enumerate(((0, 0, .22), (.36, .1, .42), (.1, .40, .14), (.42, .44, .30))): lada(x0 + dx, x0 + dx + .26, y0 + dy, y0 + dy + .26, z - .05, z + h, "ntegel", .01, uv=lambda V: (V[0] + V[1], V[2]))
    lada(-1.30, 1.30, NZ + .055, 5.95, -.6, .42, "mhsock", .012); kol(-1.3, 1.3, NZ, 5.95, -.6, .42, "concrete"); c = 2.36; lada(c - .8, c + .8, -NZ - 1.19, -NZ - .02, -.5, .42, "nbetong", .014); kol(c - .8, c + .8, -NZ - 1.19, -NZ, -.5, .42, "concrete")
    for hx, hy, rx, ry, h in HOG:                                               # låga rundade högar av puts och grus
        g = F0 - .03 if abs(hy) < 4 else -.05; n = 12 if form.LOD == 0 else 8; ring = lambda q, z: [(hx + rx * q * (1 + .11 * sin(3 * t + hx) + .07 * sin(7 * t + hy * 3)) * cos(t), hy + ry * q * (1 + .11 * sin(3 * t + hx) + .07 * sin(7 * t + hy * 3)) * sin(t), z) for t in (2 * pi * i / n for i in range(n))]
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
            uv = (lambda V: (V[1] / 1.2, .1 + V[0] / 4)) if k == "panel" else (lambda V: (V[0] / .6, V[1] / .6)); lada(-L / 2, L / 2, -b / 2, b / 2, -t / 2, t / 2, m, .003 if k in ("regel", "golv", "foder") else 0, adr=0, uv=uv if k != "regel" else None)
            if k == "regel" and L > 1.8: kol(-L / 2, L / 2, -b / 2, b / 2, -t / 2, t / 2, "wood")


RUIN = {"Ruin_A": (ruinen,)}
