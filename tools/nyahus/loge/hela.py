r"""blender -b --factory-startup --python tools\nyahus\loge\hela.py -- <vy,vy,...> [prov]   Logen. Lagren per yta (lager_loge.npy) är utlästa ur spelets mask, så färgerna sitter där de sitter i spelet."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent), str(H)]
from scenrit import *  # noqa: F401,F403
arg = sys.argv[sys.argv.index("--") + 1:]; VY = arg[0].split(","); PROV = len(arg) > 1 and arg[1] == "prov"; FBX = W / "fbx"
s = borja((1100, 680) if PROV else (1920, 1200), 24 if PROV else 96, .85, .55); mark(z=-.06 if any(v.startswith("i_") for v in VY) else -.004)
fy, vk, bs = (lambda n: egetmat("SO_Loge_" + n + "_x")), (lambda n: egetmat("SO_Verk_" + n + "_x")), (lambda n: egetmat("SO_Bst_" + n + "_x"))
try: import plan
except ModuleNotFoundError: plan = None
LAG = {"EXT_Roof": ("lsock", "lplat", "lplat", "lplat"), "EXT_WoodWalls": ("lrod", "lrod", "lstolpe", "lstolpe"), "EXT_Walls": ("lputs",) * 4, "INT_Walls": ("linne",) * 4, "INT_Floor": ("lstolpe", "lgolv", "lgolv", "lgolv"), "INT_WoodWalls": ("lstolpe", "lstolpe", "lbrada", "lbrada")}


def stomme(o):
    d = np.load(o["npz"]); P, F, M, UV = d["P"], d["F"], d["M"], d["UV"].copy(); mm = json.loads(str(d["mats"])); L = np.load(W / "lager_loge.npy"); mats, N = [], np.full(len(F), -1)
    def m_(n):
        m = spelbrada if n == "lbrada" else fy(n)
        if m not in mats: mats.append(m)
        return mats.index(m)
    spelbrada = bildmat("brada", spel_bild("ST_WoodPlanks_01"), (.62, .57, .52), .85)
    for i, (slot, e) in enumerate(mm):
        k = next((k for k in LAG if slot.endswith(k)), None)
        if not k or "MLOD" in e: continue
        for l in (0, 1, 2, 3, 4):
            q = (M == i) & (L == l)
            if q.any(): N[q] = m_(LAG[k][max(0, l - 1)])
    UV[:] = np.nan; v = N >= 0; return lagg(P, F[v], N[v], UV[v], mats, "stomme")


def spel_bild(n): return next(r[q]["tex"] for r in SPEL.values() for q in r if isinstance(r[q], dict) and r[q].get("tex") and n in r[q]["tex"])


def hus(inne=False):
    for o in json.loads((W / "s_Hayloft_E_01_wood.json").read_text()):
        n = (o.get("ref") or "").split("/")[-1][:-3]
        if not o.get("npz"): continue
        if n == "Hayloft_E_01_wood": stall(stomme(o), *o["p"], R=o["R"]); continue
        if plan and plan.bort(n, o["p"]): continue
        b = {}
        for m in json.loads(str(np.load(o["npz"])["mats"])):
            if "ecal" in m[1] or "lass" in m[1].lower(): continue
            if n.startswith("Door") and "_INT_" not in n: b[m[0]] = fy("lrod")
            if n.lower().startswith("win_"): b[m[0]] = bs("fonster")
            if n.startswith("Entry_"): b[m[0]] = bs("btrapp")
        stall(spelmodell(o["npz"], b or None), *o["p"], R=o["R"])
    for n in ("Fasad_A", "Golv_A", "Slit_A"):
        if (FBX / f"SO_Loge_{n}.blend").exists(): stall(modell(FBX / f"SO_Loge_{n}.blend"), 0, 0, 0)
    if not plan: return
    for n, x, y, z, yaw in (*plan.INNE, *plan.UTE):
        f = FBX / f"SO_{n if n[:4] in ('Bst_', 'Fsk_', 'Sta_', 'Nat_', 'Fyr_') or n[:5] == 'Verk_' else 'Loge_' + n}.blend"
        if f.exists(): stall(modell(f), x, y, z, yaw)
        else: print("SAKNAS", n)
    for f, x, y, z, yaw in plan.PYNT: prefab(f, x, y, z, yaw)
    if inne:
        for x, y, z, w, l, d in plan.LJUS: lampa(x, y, z, w, l, d)


KAM = {"fram": ((-15, 27, 1.8), (-.5, 0, 4.6), 24, (50, 0, 150), .5), "bak": ((19, -23, 1.8), (.5, 0, 4.6), 24, (50, 0, 40), .5), "gavel": ((-27, -15, 1.8), (0, 0, 4.9), 24, (50, 0, -50), .5), "gavel2": ((27, 14, 1.8), (0, 0, 4.9), 24, (50, 0, 120), .5),
       "n_port": ((-12.5, -15.5, 1.75), (-8.8, -8.5, 3.0), 24, (50, 0, 10), .5), "n_grind": ((2.8, 15.5, 1.75), (-1.2, 8.5, 2.9), 24, (50, 0, 165), .5), "n_horn": ((-15.5, -11.5, 1.8), (-12.3, -7.5, 6.3), 28, (50, 0, -40), .5), "n_lucka": ((-21, 2.5, 7.0), (-12.3, 0, 8.9), 35, (50, 0, -60), .5), "n_dorr": ((9.9, -12.6, 1.7), (8.3, -8.5, 1.9), 24, (50, 0, 25), .5)}
if plan: KAM.update(plan.KAM)
hus(any(v.startswith("i_") for v in VY))
if "svav" in arg: svav("loge")
for v in VY:
    a, b, l, sol, e = KAM[v]; s.view_settings.exposure = e; ta(W / f"h_loge_{v}.png", a, b, l, sol)
