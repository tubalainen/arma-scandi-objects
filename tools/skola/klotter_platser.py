"""Hittar fria väggytor för klotter i skolans korridorer ur skanningen (.tmp/skola/run/skola_out.txt)
och möbleringen (SO_Skola_Tegel_furniture.et). Används av gen_skola.py (personal.json)."""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
HX, HZ = {}, {}
for l in open(ROOT / ".tmp/skola/run/skola_out.txt", encoding="utf-8"):
    m = re.match(r"(HX|HZ) (\S+) (\S+) \|(.*)", l)
    if m:
        (HX if m.group(1) == "HX" else HZ)[(float(m.group(2)), float(m.group(3)))] = sorted(
            set(float(v) for v in m.group(4).split()))
FLOORS = {0: (0.9, 2.0), 1: (4.3, 5.5), 2: (7.8, 9.0)}   # golv, skanningsrad ~1.1 m över golv


def furniture():
    t = (ROOT / "mod/SkandinaviskaObjekt/Prefabs/Structures/Houses/Nordic/Furniture/SO_Skola_Tegel_furniture.et").read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r'"\{[0-9A-F]+\}[^"]*/([^/"]+)\.et" \{\n(.*?)\n  \}', t, re.S):
        if m.group(1).startswith("SO_Skola_Text_"):
            continue
        c = re.search(r"coords (\S+) (\S+) (\S+)", m.group(2))
        if c:
            out.append((m.group(1), *map(float, c.groups())))
    return out


def corridor_face(row, x, side):
    """Korridorväggens yta vid x: side +1 = norra väggen (första träff > -0.1), -1 = södra."""
    hits = HZ.get((row, x), [])
    if side > 0:
        c = [h for h in hits if -0.1 < h < 1.5]
        return min(c) if c else None
    c = [h for h in hits if -1.6 < h < -0.1]
    return max(c) if c else None


def corridor_spots(floor, side, half=0.35, door=1.3, step=0.25):
    y0, row = FLOORS[floor]
    xs = [round(-26 + i * step, 2) for i in range(int(52 / step) + 1)]
    face = {x: corridor_face(row, x, side) for x in xs}
    spots = []
    for x in xs:
        f = face[x]
        if f is None:
            continue
        ok = True
        for dx in [i * step for i in range(-int((half + door) / step), int((half + door) / step) + 1)]:
            xx = round(x + dx, 2)
            g = face.get(xx)
            if g is None or abs(g - f) > 0.05:
                ok = False
                break
        if ok:
            spots.append((x, f))
    return spots
