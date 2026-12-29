r"""blender -b --factory-startup --python tools\nyahus\fyr\hela.py -- <vy,vy,...> [prov]   Fyrarna: m_* = Tärnholmen, s_* = Kråkskär, o_* = Måsklippan, b_* = Lillhällan. Vyer på olika fyrar kan blandas; ute och inne ska köras var för sig."""
import math, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent), str(H)]
from scenrit import *  # noqa: F401,F403
arg = sys.argv[sys.argv.index("--") + 1:]; VY = arg[0].split(","); PROV = len(arg) > 1 and arg[1] == "prov"; FBX = W / "fbx"
s = borja((1100, 680) if PROV else (1920, 1200), 24 if PROV else 96, .85, .55); mark()
fy, bs = (lambda n: egetmat("SO_Fyr_" + n + "_x")), (lambda n: egetmat("SO_Bst_" + n + "_x"))
try: import plan
except ModuleNotFoundError: plan = None
HUS = {"m": ("LighthouseMedium_01", "M"), "s": ("LighthouseSmall_01", "S"), "o": ("Lighthouse_04", "O"), "b": ("LightBeacon_01", "B")}
# ytans namn -> vårt material; i spelet lagrets färg i ett eget barnmaterial. None = ritas inte (lösa skador och dekaler).
BYT = {"m": {"LighthouseMedium_01_mat0": "fvit", "LighthouseMedium_01_mat1": "fsvartm"}, "s": {"Lighthouse_Small_01_mat0": "fvit", "Lighthouse_Small_01_mat2": "frodm"}, "o": {"Lighthouse_04": "fvit", "Lighthouse_04_Metal_EXT": "frodm"}, "b": {"lightbeacon_01": "fvit", "lightbeacon_interior": "finne"}}
DORR = {"m": "fgronm", "s": "frodm", "o": "fgronm", "b": "frodm"}


def runda(me, vinkel=32):
    """Nätet är avläst utan spelets normaler: slätas som i spelet, så att de runda tornen inte ser kantiga ut."""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(vinkel)); me.update(); return me


def ruta_(n):
    """Hel ruta med måtten i namnet (Glass_88x154): spelets glas går inte att läsa av rätt."""
    b, h = (int(v) / 200 for v in n.split("_")[-1].split("x")); me = bpy.data.meshes.new(n); me.from_pydata([(-b, 0, -h), (b, 0, -h), (b, 0, h), (-b, 0, h)], [], [(0, 1, 2, 3)]); me.materials.append(glas("ruta")); return me


def stomme(o, k):
    d = np.load(o["npz"]); P, F, M, UV = d["P"], d["F"], d["M"], d["UV"].copy(); mm = json.loads(str(d["mats"])); T = P[F]; c = T.mean(1); mats, N = [], np.full(len(F), -1)
    def m_(x):
        if x not in mats: mats.append(x)
        return mats.index(x)
    for i, (slot, e) in enumerate(mm):
        q = M == i
        if not q.any() or "ecal" in slot or "MLOD" in e or "PRT_" in e: continue
        if slot in BYT[k]:
            N[q] = m_(fy(BYT[k][slot])); UV[q] = np.nan
            if k == "o" and slot.endswith("Metal_EXT"): N[q] = -1                                      # hela metalldelen ersätts av vår: räcket och huven är trasiga i spelets modell. I spelet ett genomskinligt material på den ytan.
        else: N[q] = m_(spelmat(e, bool(np.isfinite(UV[q][:, 0, 0]).mean() > .5)))
    v = N >= 0; return runda(lagg(P, F[v], N[v], UV[v], mats, "stomme"))


def hus(k, inne=False):
    namn, B = HUS[k]
    for o in json.loads((W / f"s_{namn}.json").read_text()):
        n = (o.get("ref") or "").split("/")[-1][:-3]
        if k == "s" and n.startswith("Glass_") and o["p"][1] > 1: stall(ruta_(n), *o["p"], R=o["R"]); continue
        if not o.get("npz") or plan and any(n.startswith(b) for b in plan.BORT[k]): continue
        if n.startswith("Door_") and any(abs(o["p"][0] - a) < .01 for a in (0,)): continue                            # luckornas förval ritas annars dubbelt
        if n == namn: stall(stomme(o, k), *o["p"], R=o["R"]); continue
        b = {}
        for m in json.loads(str(np.load(o["npz"])["mats"])):
            if n.startswith(("Door", "Hatch")) and "ecal" not in m[1]: b[m[0]] = fy(DORR[k])
        stall(spelmodell(o["npz"], b or None), *o["p"], R=o["R"]); f = FBX / f"SO_Fyr_Slit_{n}.blend"
        if f.exists(): stall(modell(f), *o["p"], R=o["R"])
    for n in ("Fasad_", "Slit_"): stall(modell(FBX / f"SO_Fyr_{n}{B}.blend"), 0, 0, 0)
    if plan:
        for n, x, y, z, yaw in (*plan.INNE[k], *(() if inne else plan.UTE[k])):
            f = FBX / f"SO_{n if n[:4] in ('Bst_', 'Fsk_', 'Sta_', 'Nat_') else 'Fyr_' + n}.blend"
            if f.exists(): stall(modell(f), x, y, z, yaw)
            else: print("SAKNAS", n)
        for f, x, y, z, yaw in plan.PYNT[k]: prefab(f, x, y, z, yaw)
        if inne:
            for x, y, z, w, l, d in plan.LJUS[k]: lampa(x, y, z, w, l, d)


KAM = {"m_fram": ((-16, 52, 1.8), (0, 0, 16.5), 26, (50, 0, 150), .5), "m_bak": ((22, -48, 2.4), (0, 0, 16.5), 26, (48, 0, -28), .5), "m_dorr": ((-3.6, 11.5, 1.7), (.1, 3.6, 2.0), 24, (50, 0, 150), .5), "m_topp": ((-9, 15, 30), (0, 0, 27.4), 26, (50, 0, 150), .5),
       "s_fram": ((13, 40, 1.8), (0, 0, 12.4), 26, (50, 0, 205), .5), "s_bak": ((-18, -36, 2.2), (0, 0, 12.4), 26, (48, 0, 28), .5), "s_dorr": ((3.4, 11.5, 1.7), (0, 3, 1.9), 24, (50, 0, 205), .5), "s_topp": ((8, 12, 25), (0, 0, 22.0), 26, (50, 0, 205), .5),
       "o_fram": ((-15, 40, 1.8), (0, 0, 14.4), 26, (50, 0, 150), .5), "o_dorr": ((-2.3, 6.2, 1.7), (0, .8, 1.75), 26, (50, 0, 150), .5), "o_topp": ((-5, 8, 30), (0, 0, 27.4), 28, (50, 0, 150), .5),
       "b_fram": ((-6.5, 15.5, 1.7), (0, -.6, 4.8), 26, (50, 0, 150), .5), "b_bak": ((8, -13, 1.9), (0, -.6, 4.8), 26, (48, 0, -28), .5), "b_dorr": ((2.2, 6.0, 1.7), (.1, 0, 1.75), 28, (50, 0, 205), .5)}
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
    a, b, l, sol, e = KAM[v]; s.view_settings.exposure = e; ta(W / f"h_f_{v}.png", a, b, l, sol)
