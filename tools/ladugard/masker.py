"""Bakar smutsmaskerna för ladugården ur bake.npz (läge, normal, material, skymning per texel, UV 2).

  SO_Ladugard_01_MASK.tif  R = lager 2 (fläckig puts / rost / mossa), G = lager 3 (putsbortfall ned till grå bruk)
  SO_Ladugard_01_VFX.tif   R = smuts (Dirt), G = lera/gödsel (Mud)          (kanalerna avlästa ur CowShed_E_01:s masker)
  forhand.png              ungefärlig färgbild för Blender-kontrollen
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
TMP = ROOT / ".tmp" / "ladugard"
Z = np.load(TMP / "bake.npz")
P, N, M, AO = Z["pos"], Z["nor"].astype(np.float32) / 127, Z["mat"], Z["ao"]
ID = {n[8:]: i for i, n in enumerate(Z["names"])}
I = json.loads((HERE / "ladugard.json").read_text(encoding="utf-8"))
x, y, z = P[..., 0], P[..., 1], P[..., 2]
az = np.abs(z)
rng = np.random.default_rng(7)


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(scale, sx=1.0, sy=1.0, sz=1.0, seed=0, octaves=3):
    """Värdebrus 0..1 i rummet (samma på båda sidor om en UV-skarv)."""
    out, amp, tot = np.zeros(x.shape, np.float32), 1.0, 0.0
    for o in range(octaves):
        s = 2 ** o / scale
        q = [x * s * sx + 31.7 * seed + 5.1 * o, y * s * sy + 11.3 * seed, z * s * sz + 7.9 * seed]
        f = [np.floor(v).astype(np.int64) for v in q]
        t = [v - g for v, g in zip(q, f)]
        t = [v * v * (3 - 2 * v) for v in t]
        acc = 0
        for i in (0, 1):
            for j in (0, 1):
                for k in (0, 1):
                    h = ((f[0] + i) * 73856093 ^ (f[1] + j) * 19349663 ^ (f[2] + k) * 83492791) & 0x7fffffff
                    h = ((h ^ (h >> 13)) * 1274126177) & 0x7fffffff
                    acc = acc + (h % 10007) / 10007 * np.abs(1 - i - t[0]) * np.abs(1 - j - t[1]) * np.abs(1 - k - t[2])
        out += (amp * acc).astype(np.float32)
        tot += amp
        amp *= .5
    return np.clip((out / tot - .5) * 1.7 + .5, 0, 1)


mat = lambda *n: np.isin(M, [ID[k] for k in n])                       # noqa: E731
up, down = N[..., 1] > .7, N[..., 1] < -.7
wall = ~up & ~down
inside = (np.abs(x) < 12.72) & (az < 4.72) & (y > .10)
fahus = inside & (x < 3.0) & (y < 2.97)
rum = fahus & (x < -9.3)                                              # mjölkrum/foderkammare/mittgång väst
mjolk = rum & (z < -.9)
stall = fahus & ~rum
loge = inside & (x > 3.0)
skulle = inside & (x < 3.0) & (y > 3.1)
ute = ~inside
big, mid, fin = noise(3.2, seed=1), noise(.9, seed=2), noise(.28, seed=3, octaves=2)
rinn = noise(.22, sy=.10, seed=4, octaves=2)                          # lodräta rinnmärken
hor = smooth(.12, .5, AO)                                             # hörn, vinklar, bakom bjälkar
h = y - I["F0"]
D, G, L2, L3 = (np.zeros(x.shape, np.float32) for _ in range(4))


def add(A, mask, v):
    A[mask] = np.maximum(A, np.clip(v, 0, 1))[mask]


# ---- inomhus, väggar: stänk i ojämn höjd, gödselrand nederst, rinnmärken, sot i hörnen
topp = .55 + 1.0 * big + .5 * (mid - .5)                              # stänkets överkant, 0.3-1.8 m
splash = 1 - smooth(topp * .35, topp, h)
add(D, stall & wall, .95 * splash + .22 + .35 * (mid - .3))
add(D, stall & wall, .75 * hor + .2 * fin)
add(D, stall & wall, smooth(.62, .85, rinn) * (.35 + .4 * mid))
add(G, stall & wall, 1 - smooth(.04, .16 + .38 * mid, h))
add(D, rum & wall, .75 * (1 - smooth(.05, .25 + .6 * mid, h)) + .12 + .3 * mid)
add(D, rum & wall, .65 * hor)
add(D, rum & wall, smooth(.66, .88, rinn) * (.3 + .35 * mid))
add(G, rum & ~mjolk & wall, .8 * (1 - smooth(.02, .06 + .14 * mid, h)))
# undertaket: damm och spindelväv vid bjälkar och väggar, fuktfläckar över båsen
add(D, fahus & down, .8 * hor + .30 * mid + .45 * smooth(.55, .8, big))
# ---- golv
bas = np.exp(-((az - 2.6) / .95) ** 2)
ranna = np.exp(-((az - 3.65) / .45) ** 2)
gang = np.exp(-((az - 4.2) / .5) ** 2)
golv = up & (h < .35)
add(G, golv & stall, np.maximum.reduce([.85 * ranna, .72 * bas, .62 * gang, np.full_like(bas, .30)]) + .55 * (mid - .45) + .3 * (fin - .5))
add(D, golv & stall, .55 + .5 * (big - .3) + .3 * hor)
add(G, golv & rum & ~mjolk, .30 + .5 * (big - .5) + .5 * hor)
add(D, golv & rum, .45 + .5 * (mid - .4) + .5 * hor)
hjul = np.exp(-((np.abs(x - 8) - .85) / .32) ** 2)                    # hjulspår genom logen
add(G, golv & loge, .75 * hjul * (.5 + .7 * mid) + .45 * smooth(.45, .8, big) + .5 * hor)
add(D, golv & loge, .55 + .5 * (big - .3))
# ---- logens och skullens trä
add(D, (loge | skulle) & ~golv, .28 * mid + .65 * hor + .35 * smooth(.5, .8, big))
add(D, loge & wall & (y < 3), .85 * (1 - smooth(.1, .3 + .9 * mid, h)))
add(G, loge & wall & (y < 3), .7 * (1 - smooth(.02, .05 + .2 * mid, h)))
add(D, skulle & up & (y < 3.4), .35 + .6 * (big - .3))
# ---- utvändigt: regnstänk nederst, rinnmärken under takfot och fönster
ov = .25 + .55 * big
add(D, ute & wall & ~mat("Roof"), .85 * (1 - smooth(ov * .3, ov, y)) + .10 * mid)
add(G, ute & wall & ~mat("Roof"), .65 * (1 - smooth(.0, .10 + .12 * mid, y)))
add(D, ute & wall & mat("Plaster", "Panel", "Trim"), smooth(.66, .9, rinn) * .5 + .5 * hor)
for o in I["openings"]:
    if o["kind"] != "window":
        continue
    u, c = (x, z) if o["axis"] == "x" else (z, x)
    near = (np.abs(c - o["c"]) < .35) & (np.abs(u - o["u"]) < o["w"] / 2 + .3) & wall & (y < o["y"] + .03)
    add(D, near, (.55 + .5 * (rinn - .4)) * np.exp(-(o["y"] - y) / .55) * (1 - smooth(o["w"] / 2 - .25, o["w"] / 2 + .2 * mid, np.abs(u - o["u"]))))
add(D, mat("Roof"), .15 + .55 * smooth(.45, .85, big) + .2 * (mid - .5))
add(G, ute & up & (y < .4), .35 + .5 * (mid - .4))                    # ramper och sockelkrön
# ---- lager 2/3
pl = mat("Plaster")
add(L2, pl & inside, .55 + .9 * (big - .35))                          # gulgrå, fläckig kalkfärg
add(L2, pl & ute, .15 + .9 * (big - .45))
add(L3, pl & stall & wall, smooth(.35, .8, mid) * (1 - smooth(.3, 1.5, h)) + .25 * smooth(.7, .9, big))
add(L3, pl & rum & wall, .7 * smooth(.6, .9, mid) * (1 - smooth(.2, 1.0, h)))
add(L3, pl & ute & wall, .8 * smooth(.6, .9, mid) * (1 - smooth(.2, .9, y)) + .35 * smooth(.75, .95, big))
add(L2, mat("Floor"), .35 + 1.0 * (big - .3))
add(L2, mat("Metal") & inside, .30 + .9 * (mid - .4) + .7 * (1 - smooth(.05, .7, h)))
add(L2, mat("Metal") & ute, .6 * mid)
norr = smooth(-1, 3, z)                                               # mer mossa på norrsidan
add(L2, mat("Roof"), (.25 + .45 * norr) * smooth(.35, .8, mid) + .35 * (1 - smooth(4.6, 5.6, y)) * mid)
add(D, mat("Metal") & inside, .75 * (1 - smooth(.1, 1.0 * mid + .3, h)) + .3 * mid)
add(G, mat("Metal") & inside, .75 * (1 - smooth(.02, .12 + .2 * mid, h)))

b8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)          # noqa: E731
zero = np.zeros(x.shape, np.uint8)
off = M == 255
for A in (D, G, L2, L3):
    A[off] = 0
flip = lambda *c: Image.fromarray(np.dstack(c)[::-1].copy())           # noqa: E731  bildrad 0 = v 1
flip(b8(L2), b8(L3), zero).save(TMP / "SO_Ladugard_01_MASK.tif")
flip(b8(D), b8(G), zero).save(TMP / "SO_Ladugard_01_VFX.tif")
BAS = {"Panel": (.42, .09, .06), "Plaster": (.83, .81, .74), "Trim": (.82, .81, .77), "Plinth": (.5, .49, .46), "Roof": (.5, .24, .17),
       "Raw": (.5, .4, .29), "Beam": (.36, .27, .18), "Floor": (.42, .41, .38), "Loft": (.52, .42, .3), "Metal": (.45, .47, .48)}
LL2 = {"Plaster": (.63, .58, .45), "Floor": (.30, .28, .24), "Metal": (.36, .2, .12), "Roof": (.2, .2, .12)}
col = np.zeros((*x.shape, 3), np.float32)
grain = .92 + .16 * fin[..., None]
for n, i in ID.items():
    col[M == i] = BAS[n]
    if n in LL2:
        k = (M == i)
        t = smooth(.35, .75, L2)[k][:, None]
        col[k] = col[k] * (1 - t) + np.array(LL2[n]) * t
t = smooth(.4, .7, L3)[..., None]
col = col * (1 - t) + np.array((.42, .39, .33)) * t
t = .75 * D[..., None]
col = col * (1 - t) + np.array((.17, .14, .09)) * t
t = .92 * smooth(.3, .7, G)[..., None]
col = col * (1 - t) + np.array((.12, .09, .05)) * t
Image.fromarray(b8((col * grain) ** (1 / 1.6))[::-1].copy()).save(TMP / "forhand.png")
for n, i in ID.items():
    k = M == i
    print(f"{n:8} smuts {D[k].mean():.2f} gödsel {G[k].mean():.2f} lager2 {L2[k].mean():.2f} lager3 {L3[k].mean():.2f}")
