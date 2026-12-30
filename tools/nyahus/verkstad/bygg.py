r"""blender -b --factory-startup --python tools\nyahus\verkstad\bygg.py -- <fbx> <mats.json> <ut.json> [namn-regex]"""
import json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
from form import bygg, modell  # noqa: E402
import form  # noqa: E402
form.R.update({k: v for d in ("stad", "verkstad") for f in ("rutor.json", "rutor_hem.json") if (H.parent / d / f).exists() for k, v in json.loads((H.parent / d / f).read_text()).items() if d == "verkstad" or k.startswith(("s_band", "s_regn", "p_tidning", "p_korsord"))})
from ute import UTE  # noqa: E402
A = dict(UTE)
try: from slit import SLIT; A.update(SLIT)  # noqa: E701,E702
except ModuleNotFoundError: pass
try: from inne import INNE; A.update(INNE)  # noqa: E701,E702
except ModuleNotFoundError: pass
arg = sys.argv[sys.argv.index("--") + 1:]
for n, (fn, *x) in A.items():
    if len(arg) < 4 or re.search(arg[3], n): bygg("Verk_" + n, fn, *x)
modell.spara()
