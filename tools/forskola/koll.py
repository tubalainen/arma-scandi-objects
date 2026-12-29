r"""Kontroll av planen: krockar mellan saker, saker i vägg eller framför dörr, och att man kan gå 90 cm brett till varje rum. Ritar .tmp\forskola\plan.png"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
H = Path(__file__).resolve().parent; ROOT = H.parents[1]
sys.path.insert(0, str(H)); import plan  # noqa
info = json.loads((H / "info.json").read_text())
for f in sorted((ROOT / ".tmp/forskola/fbx").glob("d*.json")): info.update(json.loads(f.read_text()))
MJ = {v["ref"].split("}")[1]: v["b"] for v in json.loads((ROOT / "tools/sexhus/matt.json").read_text(encoding="utf-8")).values()}
b_ = lambda n: MJ[plan.V[n]] if n in plan.V else info["Fsk_" + n]["bounds"]


def lada(n, x, y, z, yaw):
    b = b_(n); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    q = [(u * c + w * s, -u * s + w * c) for u in (b[0], b[3]) for w in (b[2], b[5])]
    return [x + min(a[0] for a in q), y + b[1], z + min(a[1] for a in q), x + max(a[0] for a in q), y + b[4], z + max(a[1] for a in q)], [(x + u * c + w * s, z - u * s + w * c) for u, w in ((b[0], b[2]), (b[3], b[2]), (b[3], b[5]), (b[0], b[5]))]


d = np.load(ROOT / ".tmp/forskola/barracks_01.npz", allow_pickle=True); T = d["P"][d["F"]]
S, X0, Z0 = 50, -8.5, -17.; W, D = int(17 * S), int(31.8 * S)
px = lambda x, z: ((x - X0) * S, (z - Z0) * S)


def snitt(y):
    im = Image.new("L", (W, D), 0); dr = ImageDraw.Draw(im)
    for t in T[(T[:, :, 1].min(1) < y) & (T[:, :, 1].max(1) > y)]:
        q = []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            if (a[1] - y) * (b[1] - y) < 0:
                p = a + (b - a) * (y - a[1]) / (b[1] - a[1]); q.append(px(p[0], p[2]))
        if len(q) == 2:
            dr.line(q, fill=255, width=2)
    return np.array(im) > 0


vagg = snitt(.5) | snitt(1.0)
VX = ("Pelargon", "Ampel", "Saintp", "Solros", "Krasse")                        # står i fönstersmygen, ovanför allt annat
L = [(n, *lada(n, x, y, z, w), y) for n, x, y, z, w in plan.INNE if not n.startswith(VX)]
fel = []
MJUK = ("Matta", "Nalle", "Klossar", "Sittkuddar", "Madrass_", "Golvlek", "Pusselmatta", "Kalas")
for i, (n, a, _, y) in enumerate(L):
    for m, c, _, y2 in L[i + 1:]:
        if any(k.startswith(MJUK) for k in (n, m)) and not (n.startswith("Madrass_") and m.startswith("Madrass_")):
            continue
        if all(min(a[k + 3], c[k + 3]) - max(a[k], c[k]) > .015 for k in range(3)) and not ("Barnstol" in n + m and "Bord" in n + m) and not {n, m} == {"koksbord", "stol"} and not {n, m} == {"skrivbord", "kontorsstol"}:
            fel.append(f"krock {n} {[round(v, 2) for v in a]} / {m} {[round(v, 2) for v in c]}")
hinder = np.zeros((D, W), bool)
im = Image.fromarray((~vagg * 255).astype("uint8")).convert("RGB"); dr = ImageDraw.Draw(im)
for n, a, q, y in L:
    if a[1] < 1.9:
        dr.polygon([px(*p) for p in q], outline=(200, 60, 40) if a[4] - a[1] > .15 else (90, 150, 90))
    dr.text(px((a[0] + a[3]) / 2 - .4, (a[2] + a[5]) / 2), n[:14], fill=(0, 0, 160))
    k = Image.new("L", (W, D), 0); ImageDraw.Draw(k).polygon([px(*p) for p in q], fill=255)
    k = np.array(k) > 0
    inre = nd.binary_erosion(k, iterations=4)                              # 8 cm in: möbler får röra väggen men inte gå igenom
    if a[1] < 1.9 and (inre & vagg).sum() > 12 and a[4] - a[1] > .1:
        fel.append(f"i vägg {n} {[round(v, 2) for v in a]} {(inre & vagg).sum()}")
    if a[1] < 1.6 and a[4] > .12 + .15 and not n.startswith(("Klossar", "Pusselmatta", "Kalas")):                 # lösa leksaker utan kollision
        hinder |= k
fri = nd.distance_transform_edt(~(vagg | hinder)) / S
for br in (.45, .40, .35, .30):
    lab, k = nd.label(fri > br)
    at = lambda x, z: lab[int((z - Z0) * S), int((x - X0) * S)]
    R = {"kapprum": (0, 9), "korridor": (0, -7), "bakdörr": (0, -15.2), "skötrum": (-3.1, 11.7), "personal": (-3.1, 8.0), "Blåbäret": (3.3, 2.1), "ateljé": (3.0, -5.2), "Lingonet": (3.2, -12.3), "kök": (-3.0, 2.1), "matrum": (-3.0, -5.2), "vilrum": (-2.8, -12.3)}
    print(f"bredd {2 * br:.2f}:", {k: int(at(*p)) for k, p in R.items()})
im.transpose(Image.FLIP_TOP_BOTTOM).save(ROOT / ".tmp/forskola/plan.png")
print(len(L), "saker", len(fel), "fel", *fel, sep="\n  ")
