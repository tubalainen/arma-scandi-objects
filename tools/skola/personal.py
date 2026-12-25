"""Fördelar personal-klottret (personal_texter.json) på atlaser/rutor och väggplatser -> personal_klotter.json.
Toaletter (5 per plan), trapphallen (2 per plan), korridorerna (fria ytor ur skanningen), resten ute (vit spray)."""
import json, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import klotter_platser as K

rng = random.Random(1912)
TEXTS = {k: v for k, v in json.load(open(HERE / "personal_texter.json", encoding="utf-8")).items() if not k.startswith("_")}
SLOTS = ["PAM", "FIA", "PEACE", "EVERON", "ANAR"]
TEXT_W = {"PAM": 0.96, "FIA": 0.80, "PEACE": 0.75, "EVERON": 1.12, "ANAR": 0.88}   # textrutans bredd i m vid scale 1
atlas_slots = [("D", s) for s in SLOTS[1:]] + [(chr(ord("E") + i), s) for i in range(11) for s in SLOTS]

# --- platser: (zon, x, y, z, yaw) ----------------------------------------------------------------
spots = []
for fl, (y0, _) in K.FLOORS.items():
    # toaletten x -17.0..-13.2, z -6.85..-1.47 (bås mot korridorväggen, pissoar vid -16.35)
    spots += [("toalett", -13.80, y0 + 1.45, -1.48, 180), ("toalett", -15.02, y0 + 1.5, -1.48, 180),
              ("toalett", -13.18, y0 + 1.6, -2.35, 270), ("toalett", -16.35, y0 + 1.6, -1.48, 180),
              ("toalett", -17.01, y0 + 1.45, -2.6, 90)]
    # trapphallen vid entrén, östra väggen x 13.02
    spots += [("trapphus", 13.00, y0 + 1.55, 2.3, 270), ("trapphus", 13.00, y0 + 1.4, 4.1, 270)]
used = {  # klotter som redan finns i korridorerna (x, golv, sida)
    (-15.0, 1, 1), (-19.75, 0, 1), (-25.0, 0, 1), (-23.0, 1, 1), (-24.5, 2, 1)}
F = K.furniture()
corr = []
for fl in (0, 1, 2):
    y0 = K.FLOORS[fl][0]
    for side in (1, -1):
        y = y0 + 1.5
        cand = [(x, f) for x, f in K.corridor_spots(fl, side)
                if not any(abs(e[1] - x) < 0.9 and abs(e[3] - f) < 0.7 and -0.9 < e[2] - y < 0.7 for e in F)
                and not any(abs(x - ux) < 1.6 and fl == uf and side == us for ux, uf, us in used)]
        last = -99
        for x, f in cand:
            if x - last >= 1.9:
                corr.append(("korridor", x, y0 + rng.uniform(1.3, 1.7), f - 0.01 if side > 0 else f + 0.01, 180 if side > 0 else 0))
                last = x
rng.shuffle(corr)
need = len(TEXTS) - len(spots)
spots += corr[:max(0, need - 8)]
ute = [("ute", -9.0, 1.3, -7.28, 180), ("ute", 1.0, 1.3, -7.28, 180), ("ute", 26.56, 1.25, 0.0, 90),
       ("ute", -26.51, 1.25, 0.0, 270), ("ute", -6.0, 1.2, 5.36, 0), ("ute", 3.0, 1.2, 5.36, 0),
       ("ute", -22.0, 1.2, 5.36, 0), ("ute", 20.0, 1.2, 5.36, 0), ("ute", 14.5, 1.3, -7.28, 180),
       ("ute", -13.5, 1.3, -7.28, 180), ("ute", 6.0, 1.2, 5.36, 0), ("ute", -11.0, 1.2, 5.36, 0), ("ute", 24.0, 1.2, 5.36, 0)]
spots += ute[:len(TEXTS) - len(spots)]
assert len(spots) >= len(TEXTS), (len(spots), len(TEXTS))

INNE = ["Tusch", "Penna", "Rod", "Tusch", "Penna"]
FONTS = ["Inkfree.ttf", "segoeprb.ttf", "segoepr.ttf"]
out = []
names = list(TEXTS)
rng.shuffle(names)
for i, (name, (zon, x, y, z, yaw)) in enumerate(zip(names, spots)):
    atlas, slot = atlas_slots[i]
    width = 1.1 if zon == "ute" else (0.38 if zon == "toalett" else 0.5)
    out.append({"namn": name, "text": TEXTS[name], "zon": zon, "atlas": atlas, "ruta": slot,
                "farg": "Vit" if zon == "ute" else INNE[i % len(INNE)], "font": FONTS[i % 3],
                "stil": "spray" if zon == "ute" else "pen",
                "pos": [round(x, 3), round(y, 3), round(z, 3)], "yaw": yaw,
                "skala": round(width / TEXT_W[slot], 3), "lut": round(rng.choice((-1, 1)) * rng.uniform(3, 12), 1)})
json.dump(out, open(HERE / "personal_klotter.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(Counter(o["zon"] for o in out), "atlaser", sorted({o["atlas"] for o in out}))
