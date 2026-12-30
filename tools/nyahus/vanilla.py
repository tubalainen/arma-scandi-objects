r"""blender -b --factory-startup --python tools\nyahus\vanilla.py -- <Namn> <ut.png> <fx,fy,fz> <mx,my,mz> [lins]   Spelets hus som det är, med riktiga texturer där de går att läsa (Blenders koordinater: x, husets z, höjd)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenrit import *  # noqa: F401,F403
a = sys.argv[sys.argv.index("--") + 1:]; s = borja((1100, 680), 24, .85, .55); mark()
for o in json.loads((W / f"s_{a[0]}.json").read_text()):
    if o.get("npz"): stall(spelmodell(o["npz"]), *o["p"], R=o["R"])
p, m = ([float(v) for v in q.split(",")] for q in a[2:4]); ta(Path(a[1]).resolve(), p, m, float(a[4]) if len(a) > 4 else 28, (50, 0, 150))
