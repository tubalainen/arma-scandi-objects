r"""blender -b --factory-startup --python tools\nyahus\verkstad\hela.py -- <vy,vy,...> [prov]   Verkstäderna: m_* = Lillberga Bil & Däck, g_* = dess garage, w_* = Storängens Mekaniska."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent), str(H)]
from scenrit import *  # noqa: F401,F403
arg = sys.argv[sys.argv.index("--") + 1:]; VY = arg[0].split(","); PROV = len(arg) > 1 and arg[1] == "prov"; FBX = W / "fbx"
s = borja((1100, 680) if PROV else (1920, 1200), 24 if PROV else 96, .85, .55); mark()
fy, bs = (lambda n: egetmat("SO_Verk_" + n + "_x")), (lambda n: egetmat("SO_Bst_" + n + "_x"))
try: import plan
except ModuleNotFoundError: plan = None
HUS = {"m": ("Workshop_01_Main", "M"), "g": ("Workshop_01_Garage", "G"), "w": ("Workshop_02", "W")}
DF = {"m": "vbla", "g": "vbla", "w": "vgron"}


def stomme(o, k):
    """Spelets hus med våra färger per yta; i spelet lagrens färger i egna barnmaterial."""
    d = np.load(o["npz"]); P, F, M, UV = d["P"], d["F"], d["M"], d["UV"].copy(); mm = json.loads(str(d["mats"])); T = P[F]; c = T.mean(1); mats, N = [], np.full(len(F), -1); nv = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nv /= np.maximum(np.linalg.norm(nv, axis=1), 1e-9)[:, None]
    def m_(x):
        if x not in mats: mats.append(x)
        return mats.index(x)
    def lagt(q, x):
        if q.any(): N[q] = m_(fy(x)); UV[q] = np.nan
    def bs_(q, x):
        if q.any(): N[q] = m_(bs(x)); UV[q] = np.nan
    for i, (slot, e) in enumerate(mm):
        q = M == i
        if not q.any() or "ecal" in slot or "MLOD" in e or "PRT_" in e: continue
        if slot.endswith("_base"): lagt(q, "vsock")
        elif slot.endswith("01_ext_walls"): lagt(q, "vputs")
        elif slot.endswith("01_int_walls"): lagt(q, "vinne"); lagt(q & (c[:, 1] < .25) & (nv[:, 1] > .5), "vgolv")
        elif slot.endswith("01_ext_roof"): lagt(q, "vtak")
        elif slot == "workshop02_interior": lagt(q, "vinne"); lagt(q & (c[:, 1] < .55) & (nv[:, 1] > .5), "vgolv")
        elif slot == "workshop_02_walls": bs_(q, "btrapp")
        elif slot == "workshop_02_exterior": bs_(q, "bgalv"); bs_(q & (c[:, 1] < .52), "btrapp")
        else: N[q] = m_(spelmat(e, bool(np.isfinite(UV[q][:, 0, 0]).mean() > .5)))
    if k == "m":                                                                                                      # rummens väggar är trasiga i vår kopia av nätet; Rum_M täcker dem
        ax = lambda j, L: (np.abs(nv[:, j]) > .99) & np.any([np.abs(c[:, j] - v) < .02 for v in L], axis=0); i = next(i for i, m in enumerate(mm) if m[0].endswith("int_walls")); N[(M == i) & (ax(0, (-.63, 5.53, -1.05, -5.5)) | ax(2, (3.2, -1.24, -3.24)) | ((np.abs(nv) < .99).all(1)))] = -1
    v = N >= 0; return lagg(P, F[v], N[v], UV[v], mats, "stomme")


def hus(k, inne=False):
    namn, B = HUS[k]
    for o in json.loads((W / f"s_{namn}.json").read_text()):
        n = (o.get("ref") or "").split("/")[-1][:-3]
        if not o.get("npz") or plan and any(n.startswith(b.split("@")[0]) and ("@" not in b or abs(o["p"][0] - float(b.split("@")[1])) < .1) for b in plan.BORT[k]): continue
        if n == namn: stall(stomme(o, k), *o["p"], R=o["R"]); continue
        b = {}
        for m in json.loads(str(np.load(o["npz"])["mats"])):
            if n.startswith("Door") and "INT" not in n and "ecal" not in m[1]: b[m[0]] = fy(DF[k])
            if n.lower().startswith("win_") and "ecal" not in m[1] and "lass" not in m[1]: b[m[0]] = fy("vvit")
            if n.startswith("Entry_"): b[m[0]] = bs("btrapp")
        stall(spelmodell(o["npz"], b or None), *o["p"], R=o["R"]); f = next((f for f in (FBX / f"SO_{x}_Slit_{n}.blend" for x in ("Verk", "Bst")) if f.exists()), FBX / "finns_inte")
        if f.exists(): stall(modell(f), *o["p"], R=o["R"])
    for n in ("Fasad_", "Slit_"): stall(modell(FBX / f"SO_Verk_{n}{B}.blend"), 0, 0, 0)
    if plan:
        for n, x, y, z, yaw in (*plan.INNE[k], *(() if inne else plan.UTE[k])):
            f = FBX / f"SO_{n if n[:4] in ('Bst_', 'Fsk_', 'Sta_', 'Nat_', 'Fyr_') else 'Verk_' + n}.blend"
            if f.exists(): stall(modell(f), x, y, z, yaw)
            else: print("SAKNAS", n)
        for f, x, y, z, yaw in plan.PYNT[k]: prefab(f, x, y, z, yaw)
        if inne:
            for x, y, z, w, l, d in plan.LJUS[k]: lampa(x, y, z, w, l, d)


KAM = {"m_fram": ((-8.5, 14, 1.75), (0, 0, 1.9), 24, (50, 0, 150), .5), "m_port": ((8.5, -12.5, 1.75), (.6, 0, 1.9), 24, (48, 0, 28), .5), "m_vast": ((-13, -9, 2.2), (0, 0, 1.8), 24, (50, 0, -40), .5), "m_nara": ((.6, -6.2, 1.7), (3.4, -1.6, 1.6), 24, (48, 0, 28), .5),
       "g_fram": ((11, 7.5, 1.75), (0, 0, 1.8), 26, (50, 0, 118), .5), "g_bak": ((-8, -10, 1.8), (0, 0, 1.8), 26, (48, 0, -28), .5), "w_fram": ((-10.5, 16, 1.8), (0, -.5, 2.4), 24, (50, 0, 150), .5), "w_bak": ((12, -17, 1.8), (0, -1, 2.3), 24, (48, 0, 28), .5), "w_vast": ((-15, -9, 2.0), (0, -1.5, 2.3), 24, (50, 0, -60), .5), "w_dorr": ((2.2, 11.5, 1.7), (0, 6, 2.2), 24, (50, 0, 205), .5)}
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
    a, b, l, sol, e = KAM[v]; s.view_settings.exposure = e; ta(W / f"h_v_{v}.png", a, b, l, sol)
