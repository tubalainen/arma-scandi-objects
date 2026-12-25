"""Väljer tomter vid stranden för båthusen och sjöbodarna ur strand_out.txt -> .tmp/sjobod/site.json.

Båthuset står med y = 0 (vattenytan): land i nivå med trappan bakom huset, djupt vatten i bassängen. Sjöboden står på land
med bryggan ut över vattnet. Husen söks i alla riktningar (lokal -z = mot vattnet) och läggs nära varandra.
"""
import json
import math
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parents[2]
TMP = ROOT / ".tmp" / "sjobod"
SL = 0
KINDS = ["Bathus", "Sjobod", "Sjobod_Gul", "Sjobod_Gra", "Bathus_Gra", "Sjobod_Vit"]
Y, OBJ = {}, []
for ln in (TMP / "strand_out.txt").read_text(encoding="utf-8", errors="replace").splitlines():
    p = ln.split()
    if p and p[0] == "Y":
        Y.setdefault(float(p[1]), []).extend(float(v) for v in p[2:])
    elif p and p[0] == "O":
        OBJ.append((float(p[1]), float(p[2]), float(p[3])))
xs = sorted(Y)
ST, N, NZ = xs[1] - xs[0], len(xs), len(Y[xs[0]])
H = [Y[x] for x in xs]
grid = {}
for x, z, _ in OBJ:
    grid.setdefault((int(x // 20), int(z // 20)), []).append((x, z))


def h(x, z):
    i, k = x / ST, z / ST
    a, b = int(i), int(k)
    if not (0 <= a < N - 1 and 0 <= b < NZ - 1):
        return 99
    u, v = i - a, k - b
    return (H[a][b] * (1 - u) + H[a + 1][b] * u) * (1 - v) + (H[a][b + 1] * (1 - u) + H[a + 1][b + 1] * u) * v


def loc(x, z, yaw, a, b):
    t = math.radians(yaw)
    return x + a * math.cos(t) + b * math.sin(t), z - a * math.sin(t) + b * math.cos(t)


def objects(x, z, yaw, hw, z0, z1):
    n, t = 0, math.radians(yaw)
    for i in range(int(x // 20) - 1, int(x // 20) + 2):
        for k in range(int(z // 20) - 1, int(z // 20) + 2):
            for a, b in grid.get((i, k), ()):
                dx, dz = a - x, b - z
                n += abs(dx * math.cos(t) - dz * math.sin(t)) < hw and z0 < dx * math.sin(t) + dz * math.cos(t) < z1
    return n


def bathus(x, z, yaw):
    q = lambda a, b: h(*loc(x, z, yaw, a, b))                              # noqa: E731
    back = [q(a, 6.2) for a in (-3.5, -2.4, 0, 3)]
    if not all(-.15 - SL < v < .42 + SL / 5 for v in back) or max(q(a, b) for a in (-3.5, 0, 3.5) for b in (2.5, 4.5)) > .3 + SL / 5:
        return None
    if max(q(a, b) for a in (-3, 0, 3) for b in (-9, -5, -2)) > -.55 + SL / 2 or min(q(a, -4.7) for a in (-3.9, 0, 3.9)) < -3.0 or max(q(a, 12) for a in (-3, 3)) > 3:
        return None
    if objects(x, z, yaw, 7.5, -12, 11):
        return None
    return abs(sum(back) / 4 - .2) * 3 + max(0, 1.2 + q(0, -5)) + max(back) - min(back), 0.0


def sjobod(x, z, yaw):
    q = lambda a, b: h(*loc(x, z, yaw, a, b))                              # noqa: E731
    back = [q(a, 4.4) for a in (-2.4, .6, 2.4)]
    y = sum(back) / 3
    if not .45 < y < 1.5 + SL or max(back) - min(back) > .35 + SL or abs(q(.6, 5.2) - y) > .25:
        return None
    if max(q(a, b) for a in (-2.6, 0, 2.6) for b in (-3.4, 0, 3.4)) > y + .12 + SL / 5 or min(q(a, -3.5) for a in (-2.6, 2.6)) < y - 1.2:
        return None
    if max(q(a, -5.8) for a in (-2.6, 0, 2.6)) > -.1 + SL / 2 or max(q(a, -9) for a in (-2, 2)) > -.3 + SL / 2 or q(0, -5.8) < -2.2 or max(q(a, 12) for a in (-3, 3)) > y + 2:
        return None
    if objects(x, z, yaw, 5.5, -10, 9):
        return None
    return max(back) - min(back) + max(0, y - 1), y


for SL in (0, .3, .7):                                                    # lättar på kraven om stranden är svår
    cand = {"Bathus": [], "Sjobod": []}
    for i in range(5, N - 5):
        for k in range(5, NZ - 5):
            v = H[i][k]
            if -1.5 < v < 1.2 and (max(H[i - 3][k], H[i + 3][k], H[i][k - 3], H[i][k + 3]) > .1 > -.3 > min(H[i - 3][k], H[i + 3][k], H[i][k - 3], H[i][k + 3])):
                gx, gz = H[i + 2][k] - H[i - 2][k], H[i][k + 2] - H[i][k - 2]
                base = round(math.degrees(math.atan2(gx, gz)) / 5) * 5         # lokal +z uppför sluttningen
                for d in (-10, 0, 10):
                    for n, f in (("Bathus", bathus), ("Sjobod", sjobod)):
                        if (n == "Bathus") == (v < -.2):
                            r = f(xs[i], k * ST, (base + d) % 360)
                            if r:
                                cand[n].append((r[0], xs[i], k * ST, (base + d) % 360, r[1]))
    print("lättnad", SL, "rutnät", N, NZ, "steg", ST, "föremål", len(OBJ), "kandidater", {k: len(v) for k, v in cand.items()})
    if len(cand["Bathus"]) > 5 and len(cand["Sjobod"]) > 20:
        break
best = None
for s, x, z, yaw, y in sorted(cand["Bathus"])[:400]:
    got, cost = [("Bathus", x, z, yaw, y)], s
    for kd in KINDS[1:]:
        c = [(q[0] + math.hypot(q[1] - x, q[2] - z) / 60, *q[1:]) for q in cand[kd.split("_")[0]] if math.hypot(q[1] - x, q[2] - z) < 150
             and all(math.hypot(q[1] - g[1], q[2] - g[2]) > 17 for g in got)]
        if c:
            b = min(c)
            got.append((kd, *b[1:]))
            cost += b[0]
        else:
            cost += 5
    if best is None or cost < best[0]:
        best = (cost, got)
if not best:
    raise SystemExit("INGA TOMTER")
site = [dict(kind=k, x=x, z=z, yaw=yaw, y=round(y, 3), ground=round(h(x, z), 3)) for k, x, z, yaw, y in best[1]]
print("kostnad", round(best[0], 2), *site, sep="\n  ")
(TMP / "site.json").write_text(json.dumps(site), encoding="utf-8")
