r"""blender -b --factory-startup --python tools\nyahus\stad\hela.py -- <vy,vy,...> [prov]   Stadskärnehusen: b_* = bostadshuset, k_* = konditorihuset, gata = båda sida vid sida."""
import sys
from pathlib import Path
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
            r = (c[:, 1] > 8.22) & q; sk = r & (c[:, 1] > 12.2) & (c[:, 0] > 2.3) & (c[:, 0] < 3.6) & (c[:, 2] > -.1); ror_ = q & ~r & (c[:, 0] > 5.35) & (c[:, 0] < 5.75) & (abs(c[:, 2]) > 7.55); N[r] = m_(st("tak")); N[q & ~r] = m_(st("pljus")); N[ror_] = m_(bs("platsvart")); N[sk] = m_(st("skorsten")); UV[q & ~r] = np.nan; UV[sk] = np.nan
        elif "_Ext_" in slot: N[q] = m_(st("psock" if "Foundation" in slot else puts)); UV[q] = np.nan
        else: N[q] = m_(spelmat(e, bool(np.isfinite(UV[q][:, 0, 0]).mean() > .5)))
    k = N >= 0; return lagg(P, F[k], N[k], UV[k], mats, "skal")


def hus(k, x0=0, inne=False):
    namn, fas, puts, port = HUS[k]; D = json.loads((W / f"s_{namn}.json").read_text()); BORT = plan.BORT[k] if plan else ()
    for o in D:
        n = (o.get("ref") or "").split("/")[-1][:-3]; p = (o["p"][0] + x0, *o["p"][1:])
        if not o.get("npz") or n in BORT or any(n.startswith(b[:-1]) for b in BORT if b.endswith("*")) or n.startswith(("SignCommercial", "SignPub")) or n.startswith("Faucet") and 2.9 < p[2] < 3.3: continue
        if "_red" in n and n.startswith("Door"): continue
        if o["vag"] == "" and n == namn: stall(skal(o, puts), *p, R=o["R"]); continue
        b = {}
        for m in json.loads(str(np.load(o["npz"])["mats"])):
            if n.startswith(("Door_House_Town", "DoorSet_House_Town")) and "ecal" not in m[1]: b[m[0]] = st(port)
            if n.startswith("Radiator") and "Palet" not in m[1]: b[m[0]] = bs("element")
        stall(spelmodell(o["npz"], b or None), *p, R=o["R"])
    stall(modell(FBX / f"SO_Sta_{fas}.blend"), x0, 0, 0)
    if plan:
        for n, x, y, z, yaw in plan.INNE[k]:
            f = FBX / (n if n.endswith(".blend") else f"SO_{n if '_' in n[:4] else 'Sta_' + n}.blend"); f = f if f.exists() else W.parents[1] / n
            if f.exists(): stall(modell(f), x + x0, y, z, yaw)
            else: print("SAKNAS", n)
        for f, x, y, z, yaw in plan.PYNT[k]: prefab(f, x + x0, y, z, yaw)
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
    a, b, l, sol, e = KAM[v]; s.view_settings.exposure = e; ta(W / f"h_{v}.png", a, b, l, sol)
