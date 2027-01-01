"""Hittar tunna väggsaker (ventilgaller, strömbrytare, skyltar) som sitter inne i en väggyta: ytan ligger framför sakens bakplatta.
    python tools/feedback/inbyggt.py SO_Hus [SO_Hus ...]"""
import pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1] / d) for d in ("feedback", "skola", "vaggsaker")]
import krock as K  # noqa: E402
NAMN = ("VentCover", "LightSwitch", "Socket", "Thermostat", "FuseBox", "Affisch", "Tavla", "Skylt", "Sign", "Klocka", "Clock", "Mirror", "Karta", "Calendar", "Spegel")


def andel(t, S):
    """Hur stor del av sakens framsida som ligger bakom en annan yta inom 6 cm, och hur djupt (medianen)."""
    d = t["hi"] - t["lo"]; a = 0 if d[0] < d[2] else 2; b = 2 - a; T = t["T"]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); s = 1 if n[:, a].sum() > 0 else -1
    if d[a] > .14 or d[b] < .05 or d[1] < .05: return None
    yta = [x["T"] for x in S if x is not t and not x["namn"].startswith("Door_") and "Slit" not in x["namn"]]          # slitlagret är genomskinligt
    lo, hi = t["lo"] - .08, t["hi"] + .08; Q = [K._ta(y, lo, hi) for y in yta]; Q = [q for q in Q if len(q)]
    if not Q: return None
    Q = np.concatenate(Q); e1, e2 = Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]; nq = np.cross(e1, e2)
    nq = nq / np.maximum(np.linalg.norm(nq, axis=1), 1e-12)[:, None]; Q, e1, e2 = (v[nq[:, a] * s > .9] for v in (Q, e1, e2))           # bara ytor som vetter åt samma håll som saken
    if not len(Q): return None
    bak = t["lo"][a] if s > 0 else t["hi"][a]; tr = []
    for u in np.linspace(.1, .9, 7):
        for v in np.linspace(.1, .9, 7):
            p = np.zeros(3); p[b] = t["lo"][b] + u * d[b]; p[1] = t["lo"][1] + v * d[1]
            det = e1[:, b] * e2[:, 1] - e1[:, 1] * e2[:, b]; ok = abs(det) > 1e-9; dt = np.where(ok, det, 1)
            r = p - Q[:, 0]; U = (r[:, b] * e2[:, 1] - r[:, 1] * e2[:, b]) / dt; W = (e1[:, b] * r[:, 1] - e1[:, 1] * r[:, b]) / dt
            m = ok & (U >= 0) & (W >= 0) & (U + W <= 1); djup = ((Q[:, 0, a] + U * e1[:, a] + W * e2[:, a]) - bak) * s; djup = djup[m & (djup > .004) & (djup < .07)]
            tr.append(djup.max() if len(djup) else 0)
    tr = np.array(tr); return (float((tr > 0).mean()), float(np.median(tr[tr > 0]))) if (tr > 0).any() else None


if __name__ == "__main__":
    for h in sys.argv[1:]:
        try:
            S = K.saker(h)
            for t in S:
                if not any(k in t["namn"] for k in NAMN): continue
                r = andel(t, S)
                if r and r[0] > .3: print(h, t["namn"], t["lo"].round(2).tolist(), t["hi"].round(2).tolist(), f"{r[0] * 100:.0f} % bakom en yta, {r[1] * 1000:.0f} mm av {min(t['hi'][0] - t['lo'][0], t['hi'][2] - t['lo'][2]) * 1000:.0f}", flush=True)
        except Exception as e: print("FEL", h, repr(e)[:160], flush=True)
