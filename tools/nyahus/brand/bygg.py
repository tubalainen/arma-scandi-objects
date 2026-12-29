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
    import patina
    from slit import SLIT; A.update(SLIT)
    LV = lambda s, *p: {f"Slit_{n}": (patina.dorr, h, n, i) for i, (h, n) in enumerate(p)}
    A.update(LV("", ("TransformerStation_E_01", "Door_Garage_E_02_A_SMALL_Right_EXT_COV_B"), ("TransformerStation_E_01", "Door_Garage_E_02_A_SMALL_Left_EXT_COV_B"), ("TransformerStation_E_02", "Door_Garage_E_02_A_SMALL_EXT_COV_B_02"), ("TransformerStation_E_01", "Door_Industrial_A_LEFT_EXT_COV_B"), ("TransformerStation_E_02", "Door_Industrial_A_RIGHT_EXT_COV_B"), ("TransformerSubstation_01", "Door_Metal_A_LEFT_EXT_COV_B"), ("TransformerStation_E_01", "Door_Village_E_A_LEFT_INT_COV_B")))
    A.update({"Slit_" + n: (patina.runt, h, n, 2.6, .03) for h, n in (("TransformerStation_E_01", "Transformer110kV_E_01_scaled50"), ("TransformerStation_E_02", "TransformerStation_E_02_transformer"), ("TransformerStation_E_01", "ElectricCabinetInterior_01"))})
except ModuleNotFoundError: pass
arg = sys.argv[sys.argv.index("--") + 1:]
for n, (fn, *x) in A.items():
    if len(arg) < 4 or re.search(arg[3], n): bygg("Bst_" + n, fn, *x)
modell.spara()
