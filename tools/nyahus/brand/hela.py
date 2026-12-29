r"""blender -b --factory-startup --python tools\nyahus\brand\hela.py -- <vy,vy,...> [prov]   Hela brandstationen: spelets stomme med våra material och delar."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent), str(H)]
from scenrit import *  # noqa: F401,F403
import scenrit as Q
arg = sys.argv[sys.argv.index("--") + 1:]; FT = 9.95; VY = arg[0].split(","); PROV = len(arg) > 1 and arg[1] == "prov"; INNE = any(v.startswith("i") for v in VY); FBX = W / "fbx"
s = borja((1100, 680) if PROV else (1920, 1200), 24 if PROV else 96, .85, .55); mark()
eg = lambda n: egetmat("SO_" + n + "_x")
try: import plan
except ModuleNotFoundError: plan = None
BORT = getattr(plan, "BORT", ())
D = json.loads((W / "s_FireStation_E_01.json").read_text())


def skal(npz):
    """Stommen med våra material: tegel ute, svart tak, röd gavelpanel, ljus puts och klinker inne."""
    d = np.load(npz); P, F, M, UV = d["P"], d["F"], d["M"], d["UV"]; mm = [m[0] for m in json.loads(str(d["mats"]))]; T = P[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; c = T.mean(1)
    mats = [eg("Bst_tegel"), eg("Bst_platsvart"), eg("Bst_platrod"), eg("Bst_puts"), eg("Fsk_kakel"), eg("Fsk_betong"), eg("Fsk_malat_gra")]; N = np.full(len(F), -1)
    for i, m in enumerate(mm):
        q = M == i; l = m.lower()
        if "external_walls" in l: N[q] = 0
        elif "external_details" in l: N[q] = 1; N[q & (abs(n[:, 0]) > .98) & (c[:, 1] > 4.1) & (c[:, 1] < 6.8)] = 2
        elif "internal_walls" in l: N[q] = 3; N[q & (n[:, 1] > .9)] = 5
        elif "internal_floor" in l: N[q] = 4; N[q & (c[:, 1] > 3.1)] = 6
        elif "decal" not in l and "mlod" not in l: print("SKAL", m, int(q.sum()))
    k = N >= 0; return lagg(P, F[k], N[k], np.full((int(k.sum()), 3, 2), np.nan, "f4"), mats, "skal")


for o in D:
    n = (o.get("ref") or "").split("/")[-1][:-3]
    if not o.get("npz") or n in BORT or any(n.startswith(b[:-1]) for b in BORT if b.endswith("*")): continue
    if n.endswith(("_COV_B_red",)) or (n.startswith("Door_") and any(abs(o["p"][0] - a) + abs(o["p"][2] - b) < .02 for a, b in ((2.0, -.55), (-.2, -7.36)))): continue           # luckornas förval, ritas annars dubbelt
    if Path(o["npz"]).stem.startswith("FireStation_E_01_") and "urn" not in o["npz"] and len(o["vag"]) < 3 or n == "FireStation_E_01": stall(skal(o["npz"]), *o["p"], R=o["R"]); continue
    q = ("Inne_" if n.startswith("Door_Industrial") and o["p"][0] < -2 and o["p"][2] < 0 else "") + n
    if (FBX / f"SO_Bst_Slit_{q}.blend").exists(): stall(modell(FBX / f"SO_Bst_Slit_{q}.blend"), *o["p"], R=o["R"])
    if n.startswith("Door_Industrial"): stall(spelmodell(o["npz"], {m[0]: eg("Bst_platrod") for m in json.loads(str(np.load(o["npz"])["mats"])) if "ecal" not in m[1]}), *o["p"], R=o["R"]); continue
    if n.startswith("Door_Garage"): v = "LEFT" in n; [stall(modell(FBX / f"SO_Bst_{q}Port_{'V' if v else 'H'}.blend"), *o["p"], R=o["R"]) for q in ("", "Slit_")]; continue
    b = {}
    for m in json.loads(str(np.load(o["npz"])["mats"])):
        if n.startswith("Win") and "white" in m[1] and "MLOD" not in m[1]: b[m[0]] = eg("Bst_fonster")
        if n.startswith("LampFluorescent") and "cover" in m[1]: b[m[0]] = eg("Bst_lyse")
        if n.startswith("Radiator") and "Palet" not in m[1]: b[m[0]] = eg("Bst_element")
    stall(spelmodell(o["npz"], b or None), *o["p"], R=o["R"])
for n in ("Fasad", "Tillbygge", "Rum", "Fonster", "Smygar", "Hallsaker", "Slit"):
    if (FBX / f"SO_Bst_{n}.blend").exists(): stall(modell(FBX / f"SO_Bst_{n}.blend"), 0, 0, 0)
karm = next(o for o in D if (o.get("ref") or "").endswith("DoorSet_Garage_E_03_EXT_red.et")); xm = -10.95; stall(spelmodell(karm["npz"]), xm, .05, 4.12)
[(stall(modell(FBX / f"SO_Bst_{q}Port_H.blend"), xm - 2.15, .07, 4.15), stall(modell(FBX / f"SO_Bst_{q}Port_V.blend"), xm + 2.15, .07, 4.15, 180)) for q in ("", "Slit_")]
if plan:
    for n, x, y, z, yaw in plan.INNE:
        f = FBX / f"SO_Bst_{n}.blend"
        if f.exists(): stall(modell(f), x, y, z, yaw)
        else: print("SAKNAS", n)
    for f, x, y, z, yaw in getattr(plan, "ANDRA", ()): stall(modell(Q.RT / f), x, y, z, yaw)
    for f, x, y, z, yaw in (*plan.PYNT, *(plan.UTE if not INNE else ())): prefab(f, x, y, z, yaw)
if plan and not INNE: flagga(6.62, FT, 9.2, -28)
if INNE:
    for x, y, z, w, l, d in getattr(plan, "LJUS", ((-5, 4.2, 0, 160, 3, .4), (-.2, 2.95, -3.6, 60, 1.2, .3), (-.2, 2.95, .3, 60, 1.2, .3), (4.6, 2.95, -1.8, 70, 1.2, .3), (4.5, 2.95, 2.2, 70, 1.2, .3))): lampa(x, y, z, w, l, d)
KAM = {"fram": ((-13.5, 26, 2.6), (-3.2, 3, 3.9), 30, (50, 0, 150), .55), "hoger": ((17, 20, 3), (-1, 1.5, 3), 32, (50, 0, 150), .55), "bak": ((13, -20, 3.2), (-2.5, -2, 2.4), 30, (48, 0, -28), .55), "port": ((-7, 13.5, 1.7), (-5.5, 4.5, 2.3), 26, (50, 0, 150), .55)}
KAM.update(getattr(plan, "KAM", {}))
if "svav" in arg: svav("brand"); VY = []
for v in VY:
    a, b, l, sol, e = KAM[v]; s.view_settings.exposure = e; ta(W / f"h_{v}.png", a, b, l, sol)
