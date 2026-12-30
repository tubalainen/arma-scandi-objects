r"""blender -b --factory-startup --python tools\nyahus\nat\hela.py -- <vy,vy,...> [prov]   Transformatorstationerna: t_* = putsat torn, r_* = tegeltorn, s_* = stort ställverk, n_* = ställverk med torn."""
import sys
from pathlib import Path
from mathutils import Matrix
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent), str(H)]
from scenrit import *  # noqa: F401,F403
arg = sys.argv[sys.argv.index("--") + 1:]; VY = arg[0].split(","); PROV = len(arg) > 1 and arg[1] == "prov"; FBX = W / "fbx"
s = borja((1100, 680) if PROV else (1920, 1200), 24 if PROV else 96, .85, .55); mark()
st, bs = (lambda n: egetmat("SO_Nat_" + n + "_x")), (lambda n: egetmat("SO_Bst_" + n + "_x"))
fk = lambda n: egetmat("SO_Fsk_" + n + "_x")
try: import plan
except ModuleNotFoundError: plan = None
HUS = {"t": ("TransformerSubstation_01", "Fasad_T", "ntorn"), "r": ("TransformerSubstation_01", "Fasad_R", "ntegel"), "s": ("TransformerStation_E_01", "Fasad_S", "ntegel"), "n": ("TransformerStation_E_02", "Fasad_N", "ntegel_gul")}
PORT = {"t": "ngron", "r": "ngron", "s": "ngron", "n": "ngron"}


def skal(o, puts, k):
    """Spelets hus med våra färger per yta; i spelet är det lagrens färger i ett eget barnmaterial."""
    d = np.load(o["npz"]); P, F, M, UV = d["P"], d["F"], d["M"], d["UV"].copy(); mm = json.loads(str(d["mats"])); T = P[F]; c = T.mean(1); nv = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nv /= np.maximum(np.linalg.norm(nv, axis=1), 1e-9)[:, None]; mats, N = [], np.full(len(F), -1)
    def m_(x):
        if x not in mats: mats.append(x)
        return mats.index(x)
    def lagt(q, x):
        if q.any(): N[q] = m_(x); UV[q] = np.nan
    for i, (slot, e) in enumerate(mm):
        q = M == i
        if not q.any() or any(z in e for z in ("ecal", "PRT_", "MLOD", "wire_mesh", "E_02_Mesh")): continue
        x, y, z = c.T; vagg = abs(nv[:, 1]) < .5
        if slot in ("Walls",) or slot.endswith("EXT_Walls"):
            lagt(q, st(puts))
            if k == "s": lagt(q & (z > 3.78) & (y < 1.3), st("nbetong")); lagt(q & ((z > 3.78) | (x > 11.28) | (z < -3.78)) & (y > 2.6), st("nljus")); lagt(q & (y > 3.75) & (y < 4.2) & (nv[:, 1] < -.5), st("nljus"))
            if k == "n": lagt(q & (z < -5.03), st("nljus"))
            if k in "tr": lagt(q & ((abs(y - 3.75) < .1) | (y > 7.6)), st("nljus"))
        elif slot == "Concrete": lagt(q, bs("platsvart")); lagt(q & (y < .39), st("nsock")); lagt(q & (((y > 3.70) & (y < 3.9)) | (y > 7.7)) & (abs(x) < 1.95) & (abs(z) < 1.96) & ((y > 7.7) | (abs(nv[:, 1]) > .3)), st("ntakrod" if k == "t" else "ntaksvart"))
        elif slot.endswith("EXT_Details") or slot == "Details_exterior":
            lagt(q, bs("platsvart")); lagt(q & (((c[:, 0] > 1.5) & (y < 2.6)) if k in "tr" else (y < 1.2)), st("ngron")) if k != "n" else lagt(q & (y < 1.1) & (z > 4.99) & (x < 2.5), st("nbetong"))
            if k == "s": lagt(q & (z > 3.8) & (y < 1.2), st("ngra"))
        elif slot.endswith("EXT_Roof"): N[q] = m_(spelmat(e, False)); lagt(q & (y < .95) & vagg, st("nsock")); lagt(q & (y < 1.35) & (z > 5.02) & (k == "n"), st("nbetong"))
        elif slot.endswith("INT_Walls") or slot == "Interior": N[q] = m_(spelmat(e, False)); lagt(q & ~((nv[:, 1] > .7) & (y < 5.3)), st("ninne"))
        elif slot == "TransformerStation_E_02_INT_Details": lagt(q, st("ngra"))
        elif slot == "Details_interior":
            lagt(q, st("nskap")); g = delar(P, F[q]); i_ = np.flatnonzero(q)
            for v_ in np.unique(g):                                                        # vred och spakar i bakelit
                w_ = P[F[i_[g == v_]]].reshape(-1, 3); lo, hi = w_.min(0), w_.max(0)
                if lo[0] > .9 and hi[1] < 2.3 and (hi - lo).max() < .42 and (g == v_).sum() >= 50: N[i_[g == v_]] = m_(bs("platsvart"))
        else: N[q] = m_(spelmat(e, bool(np.isfinite(UV[q][:, 0, 0]).mean() > .5)))
    v = N >= 0; return lagg(P, F[v], N[v], UV[v], mats, "skal")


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


def trafo(npz):
    """Transformatorns genomföringar i brunt porslin, som lagret i spelets material."""
    d = np.load(npz); M = d["M"].copy(); mm = json.loads(str(d["mats"])); i = next(i for i, m in enumerate(mm) if "body" in m[0]); q = np.flatnonzero(M == i); g = delar(d["P"], d["F"][q])
    for v in np.unique(g):
        if (g == v).sum() in (214, 310): M[q[g == v]] = len(mm)
    return lagg(d["P"], d["F"], M, d["UV"], [None if "alette" in e or "ecal" in e else spelmat(e, False) for _, e in mm] + [bild.material("porslin", (.050, .021, .013), 0, .16)], "trafo")


SPARADE = {}


def hus(k, x0=0, inne=False, z0=0, yaw0=0):
    namn, fas, puts = HUS[k]; BORT = plan.BORT[k] if plan else (); a0 = math.radians(yaw0); R0 = np.array([[math.cos(a0), 0, math.sin(a0)], [0, 1, 0], [-math.sin(a0), 0, math.cos(a0)]])
    def pl(x, y, z): v = R0 @ np.array([x, y, z]); return v[0] + x0, v[1], v[2] + z0
    for o in json.loads((W / f"s_{namn}.json").read_text()):
        n = (o.get("ref") or "").split("/")[-1][:-3]
        if not o.get("npz") or any(n.startswith(b) for b in BORT): continue
        R = (R0 @ np.array(o["R"])).tolist(); o["p"] = plan.FLYTT.get(n, o["p"]) if plan else o["p"]
        if n.startswith("Transformer110kV"): stall(trafo(o["npz"]), *pl(*o["p"]), R=R); stall(modell(FBX / f"SO_Bst_Slit_{n}.blend"), *pl(*o["p"]), R=R); continue
        if o["vag"] == "" and n == namn: stall(skal(o, puts, k), *pl(*o["p"]), R=R); continue
        b = {}
        if n.startswith("Door_WireMesh"): r = EGNA["SO_Nat_nnat"]; m_ = bildmat("nnat_dorr", r["tex"], r["farg"], r["ro"], .6, (2.5, 2.5), r["alfa"], r["nmo"]); b = {m[0]: m_ for m in json.loads(str(np.load(o["npz"])["mats"])) if any(z in m[1].lower() for z in ("mesh", "net")) and m[0] != "Door_WireMesh_01"}
        for m in json.loads(str(np.load(o["npz"])["mats"])):
            if n.startswith("Door") and "INT" not in n and "ecal" not in m[1]: b[m[0]] = st(PORT[k])
            if n.startswith("Win_Office") and "indow" in m[1] and "lass" not in m[1]: b[m[0]] = st("nljus")
            if n.startswith("ElectricCabinet") and "ecal" not in m[1]: b[m[0]] = st("nskap")
        stall(dorr(o["npz"], b, bs("rostfri")) if n.startswith("Door") and "WireMesh" not in n else spelmodell(o["npz"], b or None), *pl(*o["p"]), R=R)
        f = FBX / f"SO_Bst_Slit_{n}.blend"
        if f.exists(): stall(modell(f), *pl(*o["p"]), R=R)
    stall(modell(FBX / f"SO_Nat_{fas}.blend"), x0, 0, z0, yaw0); stall(modell(FBX / f"SO_Nat_Slit_{fas[-1]}.blend"), x0, 0, z0, yaw0)
    if plan:
        for n, x, y, z, yaw in plan.INNE[k]:
            f = FBX / (n if n.endswith(".blend") else f"SO_{n if n[:4] in ('Bst_', 'Fsk_', 'Sta_') else 'Nat_' + n}.blend"); f = f if f.exists() else W.parents[1] / n
            if f.exists(): stall(modell(f), *pl(x, y, z), yaw + yaw0)
            else: print("SAKNAS", n)
        for f, x, y, z, yaw in plan.PYNT[k]: prefab(f, *pl(x, y, z), yaw + yaw0)
        if inne:
            for x, y, z, w, l, d in plan.LJUS[k]: lampa(x + x0, y, z + z0, w, l, d)


KAM = {"t_fram": ((-6.5, 13.5, 1.7), (0, 0, 4.7), 26, (50, 0, 150), .5), "t_bak": ((8, -12, 1.8), (0, 0, 4.6), 26, (48, 0, -28), .5), "r_fram": ((6.5, 13.5, 1.7), (0, 0, 4.7), 26, (50, 0, 205), .5), "r_bak": ((-8, -12, 1.8), (0, 0, 4.6), 26, (48, 0, 28), .5), "r_dorr": ((2.6, 6.2, 1.7), (.2, 1.7, 1.75), 26, (50, 0, 205), .5),
       "s_fram": ((-9, 19, 1.8), (.5, 0, 2.6), 22, (50, 0, 150), .5), "s_kaj": ((15, 14, 1.8), (5, 2, 2.2), 24, (50, 0, 205), .5), "s_bak": ((15, -14, 1.9), (3, 0, 2.4), 22, (48, 0, -28), .5), "n_fram": ((10, 19, 1.8), (0, 0, 4.6), 22, (50, 0, 205), .5), "n_bak": ((-9, -17, 1.9), (0, 0, 4.8), 22, (48, 0, 28), .5), "n_kaj": ((6.5, 12, 1.7), (1.5, 4, 2.0), 24, (50, 0, 205), .5)}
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
    a, b, l, sol, e = KAM[v]; s.view_settings.exposure = e; ta(W / f"h_{v}.png", a, b, l, sol)
