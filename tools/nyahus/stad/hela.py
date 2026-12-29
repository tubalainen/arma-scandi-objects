r"""blender -b --factory-startup --python tools\nyahus\stad\hela.py -- <vy,vy,...> [prov]   Stadskärnehusen: b_* = bostadshuset, k_* = konditorihuset, gata = båda sida vid sida."""
import sys
from pathlib import Path
from mathutils import Matrix
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent), str(H)]
from scenrit import *  # noqa: F401,F403
arg = sys.argv[sys.argv.index("--") + 1:]; VY = arg[0].split(","); PROV = len(arg) > 1 and arg[1] == "prov"; FBX = W / "fbx"
s = borja((1100, 680) if PROV else (1920, 1200), 24 if PROV else 96, .85, .55); mark()
st, bs = (lambda n: egetmat("SO_Stad_" + n + "_x")), (lambda n: egetmat("SO_Bst_" + n + "_x"))
try: import plan
except ModuleNotFoundError: plan = None
HUS = {"b": ("House_Town_E_2I01", "Fasad_B", "pgul", "port_gron"), "k": ("ShopHouse_E_2I01t_foodstore", "Fasad_K", "pgron", "port_brun")}


def ute(slot, c, n, F_):
    """Utsidans material per yta, samma indelning som lagren i spelets material."""
    if "Ext_Front" in slot or "Ext_Back" in slot or "Ext_Sides" in slot: return st(F_)
    if "Ext_Foundation" in slot: return st("psock")
    return None


def skal(o, puts):
    d = np.load(o["npz"]); P, F, M, UV = d["P"], d["F"], d["M"], d["UV"].copy(); mm = [m for m in json.loads(str(d["mats"]))]; T = P[F]; c = T.mean(1); mats, N = [], np.full(len(F), -1)
    def m_(x):
        if x not in mats: mats.append(x)
        return mats.index(x)
    for i, (slot, e) in enumerate(mm):
        q = M == i
        if not q.any() or any(k in e for k in ("ecal", "PRT_", "MLOD")): continue
        if slot.endswith("Ext_Details"):
            r = (c[:, 1] > 8.22) & q; ror_ = q & ((c[:, 1] < 8.22) & (c[:, 0] > 5.35) & (c[:, 0] < 5.75) & (abs(c[:, 2]) > 7.55) | (c[:, 2] < -8.2) & (c[:, 1] < 9.5) & ((c[:, 0] > -2.25) & (c[:, 0] < -1.9) | (c[:, 0] > 2.95) & (c[:, 0] < 3.17))); N[r] = m_(st("tak")); N[q & ~r] = m_(st("pljus")); N[ror_] = m_(bs("platsvart")); UV[q & ~r] = np.nan
        elif "_Ext_" in slot: N[q] = m_(st("psock" if "Foundation" in slot else puts)); UV[q] = np.nan
        else: N[q] = m_(st("fonstervit") if "Int_Details" in slot else spelmat(e, bool(np.isfinite(UV[q][:, 0, 0]).mean() > .5)))
    k = N >= 0; return lagg(P, F[k], N[k], UV[k], mats, "skal")


def ton(m, f):
    """Samma material, tonat: i spelet lagrets färg i vårt eget barnmaterial."""
    n = m.name + "_ton"
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = m.copy(); m.name = n
    for x in m.node_tree.nodes:
        if x.type == "MIX": x.inputs[7].default_value = (*[a * b for a, b in zip(x.inputs[7].default_value, f)], 1)
    return m


def dorr(npz, byt, metall):
    """Dörr med handtag, lås och gångjärn i metall: små sammanhängande delar för sig."""
    d = np.load(npz); P, F, M, UV = d["P"], d["F"], d["M"].copy(), d["UV"]; mm = json.loads(str(d["mats"])); _, w = np.unique(P.round(4), axis=0, return_inverse=True); w = w.ravel(); far = np.arange(w.max() + 1)
    def rot(a):
        while far[a] != a: far[a] = far[far[a]]; a = far[a]
        return a
    for a, b, c in w[F]: far[rot(b)] = rot(a); far[rot(c)] = rot(a)
    g = np.array([rot(a) for a in w[F[:, 0]]])
    for k in np.unique(g):
        q = g == k; m = P[F[q]].reshape(-1, 3); e = m.max(0) - m.min(0)
        if e.max() < .34 and sorted(e)[0] > .006 and q.sum() >= 24: M[q] = len(mm)
    mats = [byt[s_] if s_ in byt else None if any(x in e for x in ("ecal", "Palet", "palette", "MLOD")) else spelmat(e, bool(np.isfinite(UV[d["M"] == i][:, 0, 0]).mean() > .5) if (d["M"] == i).any() else False) for i, (s_, e) in enumerate(mm)] + [metall]
    # Vanillakarmarna har en bakvänd yta i samma plan som framsidan. Spelet ritar inte baksidor; här lyfts varje yta 1,5 mm åt det håll den vetter och är enkelsidig.
    T = P[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; P = (T + n[:, None] * .0015).reshape(-1, 3); F = np.arange(len(P)).reshape(-1, 3)
    return lagg(P, F, M, UV, [m and enkelsidig(m) for m in mats], "dorr")


def klocka(rel, x, y, z, yaw):
    """Moraklockan är modens egen modell: läses ur sin FBX."""
    f = next((W.parents[1] / "mod").rglob("SO_Moraklocka.fbx"), None) or next((W.parent / "gmmeny").rglob("SO_Moraklocka.fbx")); fore = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=str(f)); nya = [o for o in bpy.data.objects if o not in fore]; farg = rel.split("_")[-1][:-3]; t = next(f.parent.rglob(f"SO_Moraklocka_{farg}_BCR.tif"))
    for o in nya:
        if o.type != "MESH" or any(q in o.name for q in ("LOD1", "LOD2", "LOD3", "UCX", "UBX", "UTM", "UCL")): bpy.data.objects.remove(o); continue
        mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = Matrix.Identity(4); o.data.materials.clear(); o.data.materials.append(bildmat("mora_" + farg, t, (1, 1, 1), .5))
        zz = [v.co for v in o.data.vertices]; print("KLOCKA", o.name, [round(min(p[i] for p in zz), 2) for i in range(3)], [round(max(p[i] for p in zz), 2) for i in range(3)]); o.location = (x, z, y); o.rotation_euler = (0, 0, -math.radians(yaw))


SPARADE = {}


def hus(k, x0=0, inne=False):
    namn, fas, puts, port = HUS[k]; D = json.loads((W / f"s_{namn}.json").read_text()); BORT = plan.BORT[k] if plan else ()
    for o in D:
        n = (o.get("ref") or "").split("/")[-1][:-3]; p = (o["p"][0] + x0, *o["p"][1:])
        if o.get("npz") and n.startswith("Piano_01"): SPARADE[n] = o["npz"]
        if n.startswith("LampFluorescent") and k == "k" and p[2] > -1: continue
        if not o.get("npz") or n in BORT or any(n.startswith(b[:-1]) for b in BORT if b.endswith("*")) or n.startswith(("SignCommercial", "SignPub")) or n.startswith("Faucet") and 2.9 < p[2] < 3.3: continue
        if "_red" in n and n.startswith("Door") or n == "LightCeiling_01" and o["p"][0] > 0: continue      # köket har egen lampa
        if o["vag"] == "" and n == namn: stall(skal(o, puts), *p, R=o["R"]); continue
        sl = next((f for f in (FBX / f"SO_{q}_Slit_{n}.blend" for q in ("Sta", "Bst")) if f.exists()), None)
        if sl: stall(modell(sl), *p, R=o["R"])
        b = {}
        for m in json.loads(str(np.load(o["npz"])["mats"])):
            if n.startswith(("Door_House_Town", "DoorSet_House_Town")) and "ecal" not in m[1]: b[m[0]] = st(port)
            if n.startswith("Radiator") and "Palet" not in m[1]: b[m[0]] = bs("element")
            if n.startswith("Win") and ("window_white" in m[1] or "window_brown" in m[1]): b[m[0]] = st("port_gron" if "brown" in m[1] else "fonstervit")
        stall(dorr(o["npz"], b, st("guld") if "House_Town" in n else bs("rostfri")) if n.startswith("Door") and "Bars" not in n else spelmodell(o["npz"], b or None), *p, R=o["R"])
    stall(modell(FBX / f"SO_Sta_{fas}.blend"), x0, 0, 0); stall(modell(FBX / f"SO_Sta_Slit_{k.upper()}.blend"), x0, 0, 0)
    if plan:
        for n, x, y, z, yaw in plan.INNE[k]:
            if n.startswith("spel:"): stall(spelmodell(SPARADE[n[5:]]), x + x0, y, z, yaw); continue
            f = FBX / (n if n.endswith(".blend") else f"SO_{n if n[:4] in ('Bst_', 'Fsk_') else 'Sta_' + n}.blend"); f = f if f.exists() else W.parents[1] / n
            if f.exists(): stall(modell(f), x + x0, y, z, yaw)
            else: print("SAKNAS", n)
        for f, x, y, z, yaw in plan.PYNT[k]: (klocka if "Moraklocka" in f else prefab)(f, x + x0, y, z, yaw)
        if inne:
            for x, y, z, w, l, d in plan.LJUS[k]: lampa(x + x0, y, z, w, l, d)
    elif k == "k": stall(modell(FBX / "SO_Sta_Pratare.blend"), x0 - .9, 0.02, 8.75, 14)


KAM = {"b_fram": ((-8.5, 21, 2.2), (.2, 3, 5.0), 24, (50, 0, 150), .5), "k_fram": ((8.5, 20, 1.9), (0, 3, 4.7), 23, (50, 0, 205), .5), "k_skylt": ((4.6, 13.2, 1.75), (1.2, 7.4, 2.75), 24, (50, 0, 205), .5), "b_port": ((-5.6, 12.4, 1.7), (-2.6, 7.4, 2.5), 26, (50, 0, 150), .5), "b_bak": ((9, -21, 2.4), (0, -5, 4.6), 24, (48, 0, -28), .5), "gata": ((-4, 24, 1.8), (6.4, 3, 4.8), 21, (50, 0, 160), .5)}
if plan: KAM.update(plan.KAM)
sett = set()
for v in VY:
    k = "b" if v == "gata" else v[0]
    if k not in sett: hus(k, 0 if k == "b" or not {"b"} & {q[0] for q in VY} else 0, inne=any("_i_" in q for q in VY)); sett.add(k)
    if v == "gata" and "k" not in sett: hus("k", 12.13); sett.add("k")
    if "svav" in arg: svav(k); continue
    a, b, l, sol, e = KAM[v]; s.view_settings.exposure = e; ta(W / f"h_{v}.png", a, b, l, sol)
