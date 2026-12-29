r"""blender -b --factory-startup --python tools\nyahus\stad\bygg.py -- <fbx> <mats.json> <ut.json> [namn-regex]"""
import json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
from form import bygg, modell  # noqa: E402
import form  # noqa: E402
form.R.update(json.loads((H / "rutor.json").read_text())); form.R.update(json.loads((H / "rutor_hem.json").read_text()))
from ute import UTE  # noqa: E402
A = dict(UTE)
from slit import SLIT; A.update(SLIT)  # noqa: E402,E702
try:
    from hem import INNE; A.update(INNE)  # noqa: E702
except ModuleNotFoundError: pass
arg = sys.argv[sys.argv.index("--") + 1:]
for n, (fn, *x) in A.items():
    if len(arg) < 4 or re.search(arg[3], n): bygg("Sta_" + n, fn, *x)
modell.spara()
