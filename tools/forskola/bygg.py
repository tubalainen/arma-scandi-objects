r"""blender -b --factory-startup --python tools\forskola\bygg.py -- <fbx> <mats.json> <ut.json> [namn-regex]"""
import re, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from form import bygg, modell  # noqa: E402

from inne import INNE  # noqa: E402
A = dict(INNE)
try:
    from ute import UTE
    A.update(UTE)
except ModuleNotFoundError:
    pass
from vaxter import VAXT  # noqa: E402
A.update(VAXT)
from rum import RUMSDEL  # noqa: E402
A.update(RUMSDEL)
arg = sys.argv[sys.argv.index("--") + 1:]
for n, (fn, *a) in A.items():
    if len(arg) < 4 or re.search(arg[3], n):
        bygg("Fsk_" + n, fn, *a)
modell.spara()
