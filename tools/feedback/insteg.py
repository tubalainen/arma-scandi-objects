r"""Insteg och golvhöjd för alla hus, plan mark på husets nollnivå, utan Workbench (ärende 53, B55 och B59).
    python tools\feedback\insteg.py [hus,hus]
DÖRR: ytterdörrens tröskel mot ytan 0,35 och 0,8 m utanför. GOLV: hus vars golv ligger mindre än 3 cm över nollnivån."""
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import matt_alla as M


def en(h):
    ut = []
    try:
        d = M.hus(h); T, I = M.varld(h)
        if not len(T): return h, ["inga ytor"]
        lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); mitt = (lo + hi) / 2
        ned = lambda x, z, y: (lambda q: y - float(q[0]) if q[0] else 0.)(M.straale(h, (x, y, z), (0, -1, 0)))
        sedd = []
        for x in d:
            n = M.namn(x); t = x["t"]
            if "Door" not in n and "door" not in n and "port" not in n.lower() or "Set" in n or "Frame" in n or "INT" in n or np.abs(t).sum() < .01: continue
            if t[1] > 2.2 or any(np.abs(t - s).max() < .3 for s in sedd): continue
            sedd.append(t); a = np.array(x["R"] @ [1, 0, 0]); b = np.array(x["R"] @ [0, 0, 1])
            c = t + a * .5; K = np.arange(.2, 3.01, .1)
            yt = {s: [t[1]] + [max(0., ned(*(c + s * b * k)[[0, 2]], t[1] + 1.0)) for k in K] for s in (1, -1)}
            s = min(yt, key=lambda s: sum(yt[s])); f = np.array(yt[s]); fall = f[:-1] - f[1:]; i = int(fall.argmax()); steg = float(fall[i])
            ut.append((steg > .22, f"DÖRR {n} vid {np.round(t, 2).tolist()}: tröskel {t[1]:.2f}, högsta steget {steg:.2f} m, {K[i]:.1f} m ut{'  <-- HÖGT' if steg > .22 else ''}"))
        g = [ned(mitt[0] + (hi[0] - lo[0]) * fx, mitt[2] + (hi[2] - lo[2]) * fz, 1.6) for fx in (-.3, -.15, 0, .15, .3) for fz in (-.25, 0, .25)]
        g = [round(v, 3) for v in g]; lag = [v for v in g if abs(v) < .03]
        ut.append((len(lag) > 4, f"GOLV median {np.median(g):.3f}, {len(lag)} av {len(g)} punkter under 3 cm"))
    except Exception as e:
        ut.append((True, repr(e)[:120]))
    return h, ut


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); L = sys.argv[1].split(",") if len(sys.argv) > 1 else sorted(set(M.P.HUS + M.EXTRA))
    with ProcessPoolExecutor(6) as ex:
        for q in as_completed([ex.submit(en, h) for h in L]):
            h, r = q.result(); print("#", h)
            for f, t in r: print("  !" if f else "   ", t, flush=True)
