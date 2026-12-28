r"""Vyerna för butikerna och omslaget i utställningsvärlden -> .tmp\foto\vyer.txt (namn|läge|riktning|timme|lodrät synvinkel).
Bilderna beskärs mitt i med valj.py. Synvinkeln hålls liten: med spelets vanliga vidvinkel blev saker i kanten nästan dubbelt så breda (telefonkiosken i 1.0.8).
Kamerorna för insidan är tagna i andra testvärldar och räknas om via husets läge och vridning."""
import math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; MARK = 38.0
# namn: (x, z, vridning) i källvärlden, i utställningen, markhöjd i källvärlden
HUS = {"mack": ((1704, 2888, 180), (1240.349, 2847.479, 164.5), 39.1), "butik": ((1412, 2939, 180), (1196.932, 2835.646, 164.5), 38.0),
       "bolag": ((1169.318, 2725.666, 164.5), (1078.554, 2661.165, 344.5), 39.16)}
UTE, INNE = 38, 50


def vrid(x, z, g):
    t = math.radians(g); return x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)


def om(hus, p, d):
    (a, b, g), (c, e, h), m = HUS[hus]; dx, dz = vrid(p[0] - a, p[2] - b, h - g); rx, rz = vrid(d[0], d[2], h - g)
    return (c + dx, MARK + p[1] - m, e + dz), (rx, d[1], rz)


def ute(hus, framat, sida, hojd, mot_sida=0, mot_hojd=2.2):
    """Kamera framför huset: framat meter ut från origo, sida meter åt husets +X, riktad mot (mot_sida, mot_hojd) vid fasaden (6 m ut)."""
    x, z, g = HUS[hus][1]; a, b = vrid(sida, framat, g); c, e = vrid(mot_sida, 6, g)
    return (x + a, MARK + hojd, z + b), (c - a, mot_hojd - hojd, e - b)


V = {}
for n, (h, f, s, y, ms) in {"mack_a": ("mack", 34, -16, 1.9, 0), "mack_b": ("mack", 34, 16, 1.9, 0), "mack_c": ("mack", 38, 4, 2.4, 0), "butik_a": ("butik", 27, -13, 1.9, 0),
                            "butik_b": ("butik", 27, 13, 1.9, 0), "butik_c": ("butik", 22, 3, 1.8, 0), "bolag_a": ("bolag", 26, -12, 1.9, 0), "bolag_b": ("bolag", 26, 12, 1.9, 0),
                            "bolag_c": ("bolag", 21, 5, 1.8, 2)}.items():
    V[n] = (*ute(h, f, s, y, ms), UTE)
for n, h, p, d in (("mack_i_v", "mack", (1705.2, 40.9, 2883.2), (-.756, -.11, .646)), ("mack_i_o", "mack", (1704.35, 40.85, 2887.1), (.919, -.122, -.374)),
                   ("mack_i_kassa", "mack", (1704.6, 40.85, 2882.9), (.2, -.09, .98)), ("mack_i_los", "mack", (1704.2, 40.85, 2883.9), (-.696, -.2, .657)),
                   ("butik_i_oversikt", "butik", (1421.8, 40.4, 2940.2), (-1, -.2, -.45)), ("butik_i_gang", "butik", (1412.5, 39.75, 2935.6), (-1, -.08, -.03)),
                   ("butik_i_mejeri", "butik", (1413.6, 39.75, 2939.2), (-.8, -.12, .6)), ("butik_i_frukt", "butik", (1417.4, 39.85, 2937.6), (1, -.18, -.25)),
                   ("butik_i_kassa", "butik", (1413.4, 39.8, 2939.9), (.12, -.12, -1)), ("butik_i_entre", "butik", (1417.6, 39.8, 2932.8), (-.35, -.08, 1)),
                   ("bolag_i_oversikt", "bolag", (1178.185, 41.4, 2722.648), (-.999, -.18, .25)), ("bolag_i_hyllor", "bolag", (1167.68, 40.9, 2727.08), (-.801, -.12, -.681)),
                   ("bolag_i_golgatan", "bolag", (1162.525, 40.8, 2722.748), (.94, -.14, .355)), ("bolag_i_rond", "bolag", (1172.4, 40.9, 2728.0), (-.9, -.22, -.55))):
    V[n] = (*om(h, p, d), INNE)
V["omslag_a"] = ((1170.0, 39.9, 2795.5), (-29.0, 1.4, 13.0), 38)
V["omslag_b"] = ((1165.0, 39.9, 2790.0), (-26.0, 1.4, 18.0), 42)
V["omslag_c"] = ((1140.0, 40.0, 2776.0), (-7.0, 1.6, 27.0), 42)
if __name__ == "__main__":
    t = "".join(f"{n}|{p[0]:.3f} {p[1]:.3f} {p[2]:.3f}|{d[0]:.4f} {d[1]:.4f} {d[2]:.4f}|11|{f}\n" for n, (p, d, f) in V.items())
    (ROOT / ".tmp/foto/vyer.txt").write_text(t, encoding="utf-8", newline="\n"); print(t)
