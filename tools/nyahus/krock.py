r"""blender -b --factory-startup --python tools\nyahus\krock.py -- <hus> <ut.json>   Möblernas konturer på golvet per hus, för planritning och krockkontroll (krockrita.py)."""
import json, sys
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; arg = sys.argv[sys.argv.index("--") + 1:]; sys.path[:0] = [str(H), str(H / arg[0])]
from scenrit import W, modell  # noqa: E402
import plan  # noqa: E402
PRE = {"stad": "Sta_", "nat": "Nat_", "fyr": "Fyr_", "verkstad": "Verk_", "jakt": "Jakt_"}
ut = {}
for k in plan.INNE:
    ut[k] = []
    for n, x, y, z, yaw in plan.INNE[k]:
        if n.startswith(("Malning", "Skyltar", "Nat_")): continue
        f = W / "fbx" / (n if n.endswith(".blend") else f"SO_{n if n[:4] in ('Bst_', 'Fsk_', 'Sta_') and arg[0] != 'stad' or n[:4] in ('Bst_', 'Fsk_') else PRE[arg[0]] + n}.blend"); f = f if f.exists() else W.parents[1] / n
        if not f.exists(): print("SAKNAS", n); continue
        m = modell(f); me = getattr(m, "data", m); V = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); a = np.radians(yaw)
        X = x + V[:, 0] * np.cos(a) + V[:, 1] * np.sin(a); Z = z - V[:, 0] * np.sin(a) + V[:, 1] * np.cos(a); Y = y + V[:, 2]
        ut[k].append((n.split("/")[-1], [round(float(q), 3) for q in (X.min(), Y.min(), Z.min(), X.max(), Y.max(), Z.max())], (x, z, yaw), [round(float(q), 3) for q in (*V.min(0), *V.max(0))]))
Path(arg[1]).write_text(json.dumps(ut)); print("KLART", {k: len(v) for k, v in ut.items()})
