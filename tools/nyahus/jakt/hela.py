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


def virke(npz):
    """Tornets virke: grånat grovt trä med fibrerna längs varje stock och bräda (spelets lager 2). UV går inte att läsa av, så den räknas fram ur delens längsta riktning."""
    d = np.load(npz); P, F, M = d["P"].astype(float), d["F"], d["M"]; mm = json.loads(str(d["mats"])); L = SPEL[next(e for s_, e in mm if s_.endswith("_wood"))]["L_2"]; T = P[F]; D = delar(P, F); UV = np.zeros((len(F), 3, 2)); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    B = []                                                                             # stockar för sig; hopbyggda delar delas upp per plan yta
    for k in np.unique(D):
        q = np.nonzero(D == k)[0]; V = T[q].reshape(-1, 3); s_ = np.linalg.svd(V - V.mean(0), compute_uv=False)
        if s_[1] < .22 * s_[0]: B.append(q); continue
        nr = np.round(n[q] * 4).astype(int); w = {}
        for i, a in zip(q, map(tuple, nr)): w.setdefault(a, []).append(i)
        for g_ in w.values(): g_ = np.array(g_); dd = delar(P, F[g_]); B += [g_[dd == j] for j in np.unique(dd)]
    for i, q in enumerate(B):
        V = T[q].reshape(-1, 3); m = V.mean(0); a = np.linalg.svd(V - m, full_matrices=False)[2]; r = np.random.default_rng(i).uniform(0, 1, 2); z = (T[q] - m) @ a.T; nl = n[q] @ a.T
        tv = np.where((np.abs(nl[:, 1]) > np.abs(nl[:, 2]))[:, None], z[:, :, 2], z[:, :, 1] + .37)
        ande = np.abs(nl[:, 0]) > .8; UV[q, :, 0] = np.where(ande[:, None], z[:, :, 1], z[:, :, 0]) / 1.3 + r[0]; UV[q, :, 1] = tv / 1.3 + r[1]
    tra = bildmat("jakt_virke", L["tex"], tuple(c * 1.25 for c in L["farg"])); mats = [tra if s_.endswith("_wood") else None for s_, _ in mm]; return lagg(P, F, M, UV, mats, "virke")


def hus(k, inne=False):
    namn, B = HUS[k]
    for o in json.loads((W / f"s_{namn}.json").read_text()):
        if o.get("npz"): stall(virke(o["npz"]), *o["p"], R=o["R"])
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
