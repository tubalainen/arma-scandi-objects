r"""Kontaktark över alla objekt i fliken med lokal +Z (GM-pilens riktning) inritad som röd pil.
Läser bilderna i .tmp\gmmeny\ra och räknar om kameran som run_gm.py använde. Startar inte Workbench."""
import math, sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/gm"))
import run_gm as R, gm_objekt  # noqa: E402

def proj(p, pos, d):
    h = [d[2], 0, -d[0]]; k = math.hypot(h[0], h[2]); h = [x / k for x in h]
    u = [d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0]]
    if u[1] < 0: u = [-x for x in u]
    r = [a - b for a, b in zip(p, pos)]; dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    z = dot(r, d)
    if z < .05: return None
    return R.VP[0] + dot(r, h) * R.F / z, R.VP[1] - dot(r, u) * R.F / z

def lage(o, b):
    """samma läge som varldar(), men objektet står i origo"""
    yaw = R.YAW.get(o["namn"], o["yaw"]) % 360
    t = o["typ"]
    y0 = 0.0 if t in ("hus", "sak") else 0.05 if t == "matta" else 1.5
    d = {"hus": (-.5, -.22, .86), "sak": (-.5, -.25, .86), "matta": (-.35, -.75, .86)}.get(t, (-.25, -.05, 1.0))
    a = math.radians(yaw); lo, hi = list(b["mins"]), b["maxs"]
    if t in ("hus", "sak"): lo[1] = max(lo[1], 0)
    v = lambda x, y, z: (x * math.cos(a) + z * math.sin(a), y0 + y, -x * math.sin(a) + z * math.cos(a))
    horn = [v(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    mitt = [(min(c[i] for c in horn) + max(c[i] for c in horn)) / 2 for i in range(3)]
    pos, d = R.kamera(mitt, horn, d); pos[1] = max(pos[1], .4)
    return yaw, pos, d, v

def main(ra, ut, objekt, w=320, h=240, kol=5, rad=6):
    m, _ = R.matt(); arks = []
    for i, o in enumerate(objekt):
        if i % (kol * rad) == 0:
            arks.append(Image.new("RGB", (kol * w, rad * (h + 14)), "white"))
        x, y = i % kol * w, i // kol % rad * (h + 14); dr = ImageDraw.Draw(arks[-1])
        p, b = ra / f"{o['namn']}.png", m.get(o["res"])
        t = f"{i} {o['namn'][3:]}"
        if p.exists() and b:
            im = Image.open(p).convert("RGB"); ruta = R.RUTOR.get(im.size, R.RUTA); im = im.crop(ruta).resize((w, h))
            yaw, pos, d, v = lage(o, b); t += f" y{yaw}"
            L = max(b["maxs"][0] - b["mins"][0], b["maxs"][2] - b["mins"][2]) * .5
            my = (b["mins"][1] + b["maxs"][1]) / 2 if o["typ"] in ("vagg", "foto") else .05
            zf = b["maxs"][2]
            pts = [proj(v(*q), pos, d) for q in ((0, my, 0), (0, my, zf + L * .5), (-L * .12, my, zf + L * .3), (L * .12, my, zf + L * .3))]
            if all(pts):
                pts = [((a - R.RUTA[0]) / (R.RUTA[2] - R.RUTA[0]) * w, (c - R.RUTA[1]) / (R.RUTA[3] - R.RUTA[1]) * h) for a, c in pts]
                q = ImageDraw.Draw(im); q.line([pts[0], pts[1]], fill="red", width=3); q.line([pts[2], pts[1], pts[3]], fill="red", width=3)
            arks[-1].paste(im, (x, y))
        dr.text((x + 2, y + h), t[:52], fill="black" if p.exists() and b else "red")
    ut.mkdir(parents=True, exist_ok=True)
    for i, a in enumerate(arks): a.save(ut / f"ark_{i}.jpg", quality=85)
    print(len(objekt), len(arks))

if __name__ == "__main__":
    a, b = gm_objekt.lista()
    print(b)
    main(ROOT / ".tmp/gmmeny/ra", ROOT / ".tmp/riktning/ark", a)
