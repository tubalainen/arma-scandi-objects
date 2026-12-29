r"""Kronblad, blad och stjälkar till de egna 3D-blommorna (tulpan, påsklilja, prästkrage, blåklint, aster, pärlhyacint).

    python tools\miljo\blom3_tex.py <mapp> [<ark.png>]
Allt är uträknat här: ådror, fläckar och mörkare fot. Inget foto används. 4 x 4 rutor à 256; bladet växer uppåt i rutan."""
import sys
from pathlib import Path
import numpy as np
try:
    from PIL import Image
except ImportError:                                                         # Blender behöver bara uv()
    Image = None
N = 256
NAMN = ("tulp_rod", "tulp_gul", "tulp_lila", "narc", "krage", "klint", "aster", "rudb", "tulpblad", "stjalk", "tratt", "disk", "diskmork", "musc", "gult", "blatt")
rng = np.random.default_rng(12)


INRE = {"stjalk": .32, "gult": .10, "blatt": .10, "musc": .03}              # helt täckta rutor: smala remsor hämtar färgen från mitten, annars blöder grannrutan in på håll


def uv(n, e=None):
    e = INRE.get(n, .012) if e is None else e
    i = NAMN.index(n)
    c, r = i % 4, i // 4
    return (c + e) / 4, 1 - (r + 1 - e) / 4, (c + 1 - e) / 4, 1 - (r + e) / 4


def brus(sx, sy, okt=4):
    """Mjukt brus med olika skala i sidled och på höjden."""
    ut, a = np.zeros((N, N)), 1.
    for _ in range(okt):
        g = rng.normal(size=(int(sy) + 2, int(sx) + 2)).astype("f4")
        ut += a * np.asarray(Image.fromarray(g).resize((N, N), Image.BICUBIC))
        a, sx, sy = a * .55, sx * 2, sy * 2
    return ut / 1.6


X, Y = np.meshgrid((np.arange(N) + .5) / N * 2 - 1, 1 - (np.arange(N) + .5) / N)      # x -1..1, y 0 nere .. 1 uppe


def lin(*k):
    """Färg längs höjden: (y, (r, g, b)) ..."""
    y = [q[0] for q in k]
    return np.stack([np.interp(Y, y, [q[1][i] for q in k]) for i in range(3)], -1)


def adrat(C, sx=26, sy=2, styrka=.10, flack=.06):
    v = brus(sx, sy) * styrka + brus(5, 5) * flack
    return C * (1 + v[..., None])


def form(bredd, hack=0.):
    """bredd(y) = halva bredden; hack = ojämn kant."""
    k = np.interp(Y, np.linspace(0, 1, len(bredd)), bredd) * (1 + hack * brus(1, 14, 3))
    return np.clip((k - abs(X)) * N / 2 + .5, 0, 1)


def rutor():
    R = {}
    tb = (.30, .55, .80, .93, .97, .93, .80, .58, .22)
    kant = np.clip(abs(X) / np.maximum(.05, np.interp(Y, np.linspace(0, 1, 9), tb)), 0, 1)[..., None]
    R["tulp_rod"] = adrat(lin((0, (.80, .68, .22)), (.10, (.62, .20, .05)), (.35, (.60, .045, .035)), (1, (.70, .085, .05))) * (1 - .16 * kant ** 3) , 30, 2, .11), form(tb, .03)
    f = np.clip(1.25 - 2.4 * abs(X) - .75 * Y + .45 * brus(22, 2), 0, 1)[..., None]
    R["tulp_gul"] = adrat(lin((0, (.55, .55, .14)), (.25, (.83, .60, .07)), (1, (.87, .66, .13))) * (1 - .65 * f) + np.array((.66, .13, .04)) * .65 * f, 30, 2, .08), form(tb, .03)
    R["tulp_lila"] = adrat(lin((0, (.62, .58, .50)), (.15, (.42, .16, .26)), (1, (.40, .085, .22))) * (1 + .30 * kant ** 4), 30, 2, .12), form(tb, .03)
    R["narc"] = adrat(lin((0, (.68, .60, .10)), (.3, (.86, .72, .16)), (1, (.88, .76, .24))), 22, 2, .07), form((.25, .62, .86, .93, .88, .72, .45, .08), .03)
    R["krage"] = adrat(lin((0, (.62, .62, .42)), (.2, (.80, .80, .76)), (1, (.83, .82, .79))), 9, 1, .06, .03), form((.42, .62, .76, .84, .88, .88, .84, .70, .30), .03)
    t = .12 * np.maximum(0, np.cos(X * 9.5)) * np.clip((Y - .6) / .3, 0, 1)
    a = np.clip((np.interp(Y, (0, .3, .75, 1), (.10, .30, .92, 1.0)) - abs(X)) * 128, 0, 1) * np.clip((.86 + t - Y) * 128, 0, 1)
    R["klint"] = adrat(lin((0, (.30, .20, .55)), (.3, (.17, .22, .66)), (1, (.20, .31, .76))), 18, 1, .16), a
    R["aster"] = adrat(lin((0, (.62, .54, .56)), (.25, (.45, .28, .55)), (1, (.50, .32, .60))), 8, 1, .09), form((.38, .55, .70, .80, .84, .82, .72, .50, .15), .04)
    R["rudb"] = adrat(lin((0, (.48, .20, .03)), (.25, (.80, .50, .04)), (1, (.86, .60, .06))), 10, 1, .10), form((.40, .60, .78, .86, .88, .84, .72, .50, .18), .04)
    rand = .5 + .5 * np.cos(X * 60 + 1.5 * brus(3, 2))
    R["tulpblad"] = adrat(lin((0, (.40, .47, .30)), (.12, (.23, .36, .19)), (.8, (.21, .35, .20)), (1, (.38, .38, .17))) * (.93 + .11 * rand[..., None]) * (1 + .25 * np.exp(-(X / .05) ** 2))[..., None], 20, 2, .07), form((.55, .72, .88, .95, .94, .86, .70, .44, .05), .02)
    R["stjalk"] = adrat(lin((0, (.33, .42, .20)), (1, (.27, .40, .17))) * (1.05 - .35 * abs(X))[..., None], 12, 2, .08), np.ones((N, N))
    R["tratt"] = adrat(lin((0, (.74, .46, .04)), (.8, (.84, .42, .03)), (1, (.80, .28, .02))), 26, 2, .14), np.clip((.93 + .05 * np.cos(X * 40) - Y) * 128, 0, 1)
    r = np.hypot(X, 2 * Y - 1)

    def disk(inre, yttre):
        yy, xx = np.mgrid[0:N, 0:N]
        h = np.zeros((N, N))
        for i in range(260):                                                # små rörblommor i solrosmönster
            q, w = .92 * np.sqrt((i + .5) / 260), i * 2.39996
            h = np.maximum(h, np.exp(-((xx / N * 2 - 1 - q * np.cos(w)) ** 2 + (yy / N * 2 - 1 - q * np.sin(w)) ** 2) / .0011))
        k = np.clip(r / .95, 0, 1)[..., None] ** 1.5
        return (np.array(inre) * (1 - k) + np.array(yttre) * k) * (.45 + .75 * h)[..., None], np.clip((.96 - r) * 128, 0, 1)
    R["disk"], R["diskmork"] = disk((.62, .52, .10), (.84, .60, .06)), disk((.10, .055, .03), (.26, .13, .05))
    h = np.zeros((N, N))
    for j in range(12):
        for i in range(-1, 9):
            cx, cy = (i + .5 * (j % 2)) / 8 * 2 - 1 + .125, (j + .5) / 12
            h = np.maximum(h, 1 - (((X - cx) / .135) ** 2 + ((Y - cy) / .05) ** 2))
    h = np.clip(h, 0, 1)
    C = lin((0, (.17, .20, .50)), (.75, (.24, .29, .66)), (1, (.36, .46, .60))) * (.35 + .75 * h ** .6)[..., None]
    C = np.where(((abs(h - .30) < .10) & (Y < .8))[..., None], C * .6 + .30, C)       # ljus mynning
    R["musc"] = C, np.ones((N, N))
    vav = 1 + .05 * np.sin(np.arange(N) * 1.9)[None, :, None] + .05 * np.sin(np.arange(N) * 1.7)[:, None, None]
    veck = (1 + .10 * brus(4, 2))[..., None]
    R["gult"], R["blatt"] = (np.array((.80, .60, .10)) * vav * veck, np.ones((N, N))), (np.array((.075, .20, .47)) * vav * veck, np.ones((N, N)))
    return R


if __name__ == "__main__":
    ut, R = Path(sys.argv[1]), rutor()
    C, A = np.zeros((4 * N, 4 * N, 3)), np.zeros((4 * N, 4 * N))
    for i, n in enumerate(NAMN):
        c, a = R[n]
        full = c.copy()                                                     # färgen fortsätter utanför kanten så att den inte mörknar på håll
        s = np.s_[i // 4 * N:(i // 4 + 1) * N, i % 4 * N:(i % 4 + 1) * N]
        C[s], A[s] = full, a
    b, al = (C.clip(0, 1) * 255).astype("u1"), (A * 255).astype("u1")
    Image.fromarray(np.dstack([b, np.full(b.shape[:2], 170, "u1")]), "RGBA").save(ut / "SO_Miljo_Blom3_BCR.tif")
    Image.fromarray(np.repeat(al[..., None], 3, 2)).save(ut / "SO_Miljo_Blom3_A.tif")
    if len(sys.argv) > 2:
        ark = Image.new("RGB", (4 * N, 4 * N), (110, 115, 110))
        ark.paste(Image.fromarray(b), (0, 0), Image.fromarray(al))
        ark.save(sys.argv[2])
    print("BLOM3 OK")
