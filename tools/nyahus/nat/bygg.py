r"""blender -b --factory-startup --python tools\nyahus\nat\bygg.py -- <fbx> <mats.json> <ut.json> [namn-regex]"""
import json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
from form import bygg, modell  # noqa: E402
import form  # noqa: E402
form.R.update({k: v for d in ("stad", "nat") for f in ("rutor.json", "rutor_hem.json") if (H.parent / d / f).exists() for k, v in json.loads((H.parent / d / f).read_text()).items() if d == "nat" or k.startswith(("s_band", "s_regn", "p_tidning", "p_korsord"))})
from ute import UTE  # noqa: E402
A = dict(UTE)
try:
    from inne import INNE; A.update(INNE)  # noqa: E702
    from slit import SLIT; A.update(SLIT)  # noqa: E702
except ModuleNotFoundError: pass
arg = sys.argv[sys.argv.index("--") + 1:]
for n, (fn, *x) in A.items():
    if len(arg) < 4 or re.search(arg[3], n): bygg("Nat_" + n, fn, *x)
modell.spara()
