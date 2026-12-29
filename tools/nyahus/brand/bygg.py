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
    T1, T2, BR, TB, TK = "TransformerStation_E_01", "TransformerStation_E_02", "FireStation_E_01", "House_Town_E_2I01", "ShopHouse_E_2I01t_foodstore"
    A.update({"Slit_" + n: ((lambda h=h, n=n, i=i, u=u: patina.dorr(h, n, i, ute=u)),) for i, (h, n, u) in enumerate((                                # u: åt vilket håll dörrens utsida vetter, 0 = innerdörr
        (T1, "Door_Garage_E_02_A_SMALL_Right_EXT_COV_B", 1), (T1, "Door_Garage_E_02_A_SMALL_Left_EXT_COV_B", -1), (T2, "Door_Garage_E_02_A_SMALL_EXT_COV_B_02", 1), (T1, "Door_Industrial_A_LEFT_EXT_COV_B", -1), (T2, "Door_Industrial_A_RIGHT_EXT_COV_B", 1), ("TransformerSubstation_01", "Door_Metal_A_LEFT_EXT_COV_B", 1),
        (T1, "Door_Village_E_A_LEFT_INT_COV_B", 0), (BR, "Door_Village_E_A_RIGHT_INT_COV_B", 0), (BR, "Door_Village_E_A_RIGHT_INT_ST_B", 0), (BR, "Door_Village_E_A_RIGHT_EXT_COV_B", -1), (TK, "Door_Village_E_A_LEFT_EXT_COV_B", 1)))})
    A.update({"Slit_Inne_" + n: ((lambda h=h, n=n, i=i: patina.dorr(h, n, i)),) for i, (h, n) in enumerate(((T1, "Door_Industrial_A_LEFT_EXT_COV_B"), (T2, "Door_Industrial_A_RIGHT_EXT_COV_B")))})      # samma blad i vagnhallens inre dörr
    A.update({"Slit_" + n: (patina.runt, h, n, 2.6, .03) for h, n in (("TransformerStation_E_01", "Transformer110kV_E_01_scaled50"), ("TransformerStation_E_02", "TransformerStation_E_02_transformer"), ("TransformerStation_E_01", "ElectricCabinetInterior_01"))})
except ModuleNotFoundError: pass
arg = sys.argv[sys.argv.index("--") + 1:]
for n, (fn, *x) in A.items():
    if len(arg) < 4 or re.search(arg[3], n): bygg("Bst_" + n, fn, *x)
modell.spara()
