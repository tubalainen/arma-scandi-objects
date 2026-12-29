r"""blender -b --factory-startup --python tools\nyahus\jakt\hela.py -- <vy,vy,...> [prov]   Jakttornen: a_* = obehandlat virke med plåttak, d_* = faluröd panel med papptak."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent), str(H)]
from scenrit import *  # noqa: F401,F403
arg = sys.argv[sys.argv.index("--") + 1:]; VY = arg[0].split(","); PROV = len(arg) > 1 and arg[1] == "prov"; FBX = W / "fbx"
s = borja((1100, 680) if PROV else (1920, 1200), 24 if PROV else 96, .85, .55); mark()
fy, bs = (lambda n: egetmat("SO_Jakt_" + n + "_x")), (lambda n: egetmat("SO_Bst_" + n + "_x"))
try: import plan
except ModuleNotFoundError: plan = None
HUS = {"a": ("DeerStand_01", "A"), "d": ("DeerStand_01", "B")}


def hus(k, inne=False):
    namn, B = HUS[k]
    for o in json.loads((W / f"s_{namn}.json").read_text()):
        if o.get("npz"): stall(spelmodell(o["npz"], None), *o["p"], R=o["R"])
    for n in ("Fasad_", "Slit_"): stall(modell(FBX / f"SO_Jakt_{n}{B}.blend"), 0, 0, 0)


KAM = {}
for _k in "ad": KAM.update({_k + "_fram": ((-7.5, 11.5, 1.75), (0, 0, 4.0), 26, (50, 0, 150), .4), _k + "_bak": ((8.5, -11, 1.75), (0, 0, 4.0), 26, (48, 0, 28), .4), _k + "_hytt": ((3.6, -4.6, 6.6), (0, -.2, 6.1), 26, (48, 0, 40), .4), _k + "_i_hytt": ((-.75, .95, 6.45), (.45, -.65, 5.45), 16, (50, 0, 60), .7), _k + "_tak": ((-4.0, 4.6, 9.6), (0, 0, 6.7), 28, (50, 0, 150), .4)})
if plan: KAM.update(plan.KAM)
sett = None
for v in VY:
    k = v[0]
    if k != sett:
        for o in list(bpy.context.scene.objects):
            if o.type in ("MESH", "LIGHT") and o.get("nat"): bpy.data.objects.remove(o)
        fore = set(bpy.context.scene.objects); hus(k, inne="_i_" in v); sett = k
        for o in set(bpy.context.scene.objects) - fore: o["nat"] = 1
    if "svav" in arg: svav(k); continue
    a, b, l, sol, e = KAM[v]; s.view_settings.exposure = e; ta(W / f"h_j_{v}.png", a, b, l, sol)
