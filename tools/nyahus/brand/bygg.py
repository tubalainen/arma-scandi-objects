r"""blender -b --factory-startup --python tools\nyahus\brand\bygg.py -- <fbx> <mats.json> <ut.json> [namn-regex]"""
import re, sys
from pathlib import Path
sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
from form import bygg, modell  # noqa: E402
import form  # noqa: E402
a, b, c, d = form.R["marke"]; m = .0; form.R["marke_ruta"] = [a, b, c, d]
from ute import UTE  # noqa: E402
A = dict(UTE)
try:
    from inne import INNE; A.update(INNE)  # noqa: E702
except ModuleNotFoundError: pass
arg = sys.argv[sys.argv.index("--") + 1:]
for n, (fn, *x) in A.items():
    if len(arg) < 4 or re.search(arg[3], n): bygg("Bst_" + n, fn, *x)
modell.spara()
