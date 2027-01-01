"""Hittar tavlor, affischer och skyltar som skyms av en möbel i samma rum: inget av det syns i kontrollen av avstånd till väggen.
    python tools/feedback/skymda.py SO_Hus [SO_Hus ...]"""
import pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1] / d) for d in ("feedback", "skola", "vaggsaker")]
import krock as K  # noqa: E402

VAGG = ("Tavla", "Affisch", "Bonad", "Poster", "Skylt", "Karta", "Klocka")
SKAL = ("huset", "_Fasad_", "_Slit", "_Rummen", "_Smygar", "_Fonster", "Win_", "DoorSet", "Door_", "_B_Golv")


def traff(T, p, q):
    """Går sträckan p till q genom någon triangel?"""
    if not len(T): return False
    d = q - p; a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    h = np.cross(d, e2); det = (e1 * h).sum(1); ok = abs(det) > 1e-12; f = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = p - a; u = f * (s * h).sum(1); r = np.cross(s, e1); v = f * (r @ d); t = f * (e2 * r).sum(1)
    return bool((ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > .02) & (t < .98)).any())


def hus(namn):
    S = K.saker(namn); skal = [x for x in S if any(k in x["namn"] for k in SKAL)]; fynd = []
    for t in S:
        d = t["hi"] - t["lo"]; a = 0 if d[0] < d[2] else 2; b = 2 - a
        if any(t is x for x in skal) or not any(k in t["namn"] for k in VAGG) or d[a] > .15 or d[1] < .1: continue
        T = t["T"]; fram = float(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).sum(0)[a])      # åt vilket håll motivet vetter (baksidan är öppen)
        for s in S:
            if s is t or any(s is x for x in skal): continue
            lo, hi = [np.maximum(s["lo"], t["lo"]), np.minimum(s["hi"], t["hi"])]
            if hi[b] - lo[b] < .03 or hi[1] - lo[1] < .03: continue
            andel = (hi[b] - lo[b]) * (hi[1] - lo[1]) / (d[b] * d[1]); av = max(s["lo"][a] - t["hi"][a], t["lo"][a] - s["hi"][a])
            if not -.02 < av < .6 or andel < .08: continue
            p = (lo + hi) / 2; q = p.copy(); over = s["lo"][a] > t["hi"][a] - .03
            if abs(fram) > .02 and (fram > 0) != over: continue                  # saken står bakom väggen
            p[a] = t["hi"][a] + .004 if over else t["lo"][a] - .004; q[a] = s["lo"][a] - .002 if over else s["hi"][a] + .002
            if abs(q[a] - p[a]) > .03 and any(traff(x["T"], p, q) for x in skal if x["namn"][:4] not in ("Door", "Win_")): continue       # väggen är emellan
            fynd.append((namn, t["namn"], t["lo"].round(2).tolist(), t["hi"].round(2).tolist(), s["namn"], s["lo"].round(2).tolist(), s["hi"].round(2).tolist(), round(andel * 100), round(float(av), 2)))
    return fynd


if __name__ == "__main__":
    for h in sys.argv[1:]:
        try:
            for f in hus(h): print(*f[:4], "<-", *f[4:7], f"{f[7]} %", f"{f[8]} m", flush=True)
        except Exception as e: print("FEL", h, repr(e)[:120], flush=True)
