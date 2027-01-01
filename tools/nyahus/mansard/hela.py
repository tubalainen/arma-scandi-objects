r"""blender -b --factory-startup --python tools\nyahus\mansard\hela.py -- <vy,vy,...> [prov]   Huset med brutet tak. Vyns första bokstav: r = rött, g = gult, w = vitt. _i_ = inomhus, _p0/_p1 = plan utan tak."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent), str(H)]
from scenrit import *  # noqa: F401,F403
import plan as P
from mathutils import Matrix
arg = sys.argv[sys.argv.index("--") + 1:]; VY = arg[0].split(","); PROV = len(arg) > 1 and arg[1] == "prov"; FBX = W / "fbx"; FSK = Path("Q:/Claude/skandinaviska objekt/.tmp/forskola/fbx")
s = borja((1100, 680) if PROV else (1920, 1200), 24 if PROV else 96, .85, .55); mark(z=-.10)
em = egetmat; BP = "Prefabs/Structures/BuildingParts/"; VIT = em("SO_Bst_fonster_x")
FARG = {"r": ({"mhpan": "SO_Verk_vpan_x"}, "mhdorr"), "g": ({"mhpan": "SO_Man_mhpang_x"}, "mhdorrb"), "w": ({"mhfod": "SO_Man_mhfodg_x"}, "mhdorrg")}


def del_(rel, x, y, z, yaw, mat):
    """En av spelets delar (fönster, dörr) i vår färg."""
    a = math.radians(yaw); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    for o in PYNT[rel]:
        if not o.get("npz") or "Door_Village" in o["npz"] and abs(o["p"][0]) < .01: continue
        mm = json.loads(str(np.load(o["npz"])["mats"])); byt = {} if "lass" in o["npz"].split("mesh")[-1] else {m[0]: mat for m in mm}; stall(spelmodell(o["npz"], byt), *(R @ np.array(o["p"]) + [x, y, z]), R=(R @ np.array(o["R"])).tolist())


def klocka(rel, x, y, z, yaw):
    """Moraklockan är modens egen modell: läses ur sin FBX."""
    f = next((W.parents[1] / "mod").rglob("SO_Moraklocka.fbx"), None) or next((W.parent / "gmmeny").rglob("SO_Moraklocka.fbx")); fore = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=str(f)); nya = [o for o in bpy.data.objects if o not in fore]; farg = rel.split("_")[-1][:-3]; t = next(f.parent.rglob(f"SO_Moraklocka_{farg}_BCR.tif"))
    for o in nya:
        if o.type != "MESH" or any(q in o.name for q in ("LOD1", "LOD2", "LOD3", "UCX", "UBX", "UTM", "UCL")): bpy.data.objects.remove(o); continue
        mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = Matrix.Identity(4); o.data.materials.clear(); o.data.materials.append(bildmat("mora_" + farg, t, (1, 1, 1), .5))
        zz = [v.co for v in o.data.vertices]; print("KLOCKA", o.name, [round(min(p[i] for p in zz), 2) for i in range(3)], [round(max(p[i] for p in zz), 2) for i in range(3)]); o.location = (x, z, y); o.rotation_euler = (0, 0, -math.radians(yaw))


def klad(me, f):
    """Husets modell med färgställningens material."""
    for i, m in enumerate(me.materials):
        k = m.name.split(".")[0]; n = next((b for a, b in FARG[f][0].items() if k.startswith(f"SO_Man_{a}_") or k == f"SO_Man_{a}"), None)
        if n: me.materials[i] = em(n)
    return stall(me, 0, 0, 0)


def hus(f, inne=False, tak_=True):
    if inne == "ruin": klad(modell(FBX / "SO_Man_Ruin_A.blend").copy(), f); return
    dorr = FARG[f][1]; me = modell(FBX / "SO_Man_Fasad_A.blend").copy(); klad(me, f)
    if not tak_ is True:
        import bmesh
        b = bmesh.new(); b.from_mesh(me); [bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, h), plane_no=(0, 0, 1), clear_outer=True) for h in (tak_,)]; b.to_mesh(me); b.free()
    for r, c, y, sort in P.UT:
        w, h = P.MATT[sort]; pl, yaw = {"n": (P.NZ - P.T / 2, 0), "s": (-P.NZ + P.T / 2, 180), "o": (P.BX - P.T / 2, 90), "v": (-P.BX + P.T / 2, 270)}[r]; x, z = (c, pl) if r in "ns" else (pl, c)
        if not tak_ is True and y + .4 > tak_: continue
        if sort in "fg": del_(BP + ("Windows/Win_Mountain/Win_Mountain_A_90x142_22_B.et" if sort == "f" else "Windows/Win_village_E_A/Win_village_e_a_70x72_1_B.et"), x, y + h / 2, z, yaw, VIT)
        else: del_(BP + "Doors/DoorSet_Village_E_01_R_EXT_COV_B_brown.et", x, y, z, yaw, em("SO_Man_" + dorr + "_x"))
    for ax, c, m, y in P.IN:
        if tak_ is True or y + .4 < tak_: del_("Prefabs/Structures/Houses/Nordic/Radhus/SO_Radhus_Innerdorr.et", *((c, y, m, 90) if ax == "x" else (m, y, c, 0)), VIT)
    if (FBX / "SO_Man_Slit_A.blend").exists() and tak_ is True: stall(modell(FBX / "SO_Man_Slit_A.blend"), 0, 0, 0)
    if (FBX / "SO_Man_Slit_I.blend").exists() and inne: stall(modell(FBX / "SO_Man_Slit_I.blend"), 0, 0, 0)
    for n, x, y, z, yaw in getattr(P, "INNE", ()):
        if not tak_ is True and not tak_ - 2.4 < y < tak_: continue
        g = (FSK if n.startswith("Fsk_") else FBX) / f"SO_{n if n.split('_')[0] in ('Bst', 'Fsk', 'Sta', 'Nat', 'Fyr', 'Verk') else 'Man_' + n}.blend"
        if g.exists(): stall(modell(g), x, y, z, yaw)
        else: print("SAKNAS", n)
    for n, x, y, z, yaw in getattr(P, "PYNT", ()):
        if tak_ is True or tak_ - 2.4 < y < tak_: (klocka if "Moraklocka" in n else prefab)(n, x, y, z, yaw)
    if inne:
        for x, y, z, w, l, d in P.LJUS: lampa(x, y, z, w, l, d)


U_ = {"ruin": ((-9.5, 12.5, 3.2), (0, .4, 1.2), 27, (50, 0, 150), .5), "ruin2": ((9.5, -10.5, 4.5), (0, 0, 1.0), 27, (50, 0, 30), .5), "fram": ((-10.5, 17.5, 1.75), (0, .6, 3.75), 27, (50, 0, 150), .5), "bak": ((11, -17, 1.75), (0, -.4, 3.75), 27, (50, 0, 30), .5), "gavel": ((16.5, 8.5, 1.75), (0, .3, 3.85), 27, (50, 0, 120), .5), "topp": ((-11, 14, 13), (0, 0, 3.5), 27, (50, 0, 150), .5),
      "n_kvist": ((-4.2, 10.0, 1.75), (0, 4.9, 1.95), 27, (50, 0, 150), .5), "n_kok": ((5.6, -9.3, 1.75), (2.0, -4.2, 1.75), 27, (50, 0, 30), .5), "n_tak": ((-6.5, 10.5, 6.0), (-.8, 3.0, 5.4), 30, (50, 0, 150), .5), "n_horn": ((-8.4, 7.2, 1.7), (-5.2, 4.0, 3.6), 30, (50, 0, 150), .5), "n_dorr": ((.5, 7.6, 1.75), (.1, 4.1, 1.6), 30, (50, 0, 150), .5), "n_kant": ((.75, 5.0, 1.9), (.68, 4.0, 1.9), 50, (50, 0, 150), .5), "n_sten": ((7.5, 7.5, 9.5), (1.8, .5, 7.4), 35, (50, 0, 130), .5)}
KAM = {f"{f}_{k}": v for f in FARG for k, v in U_.items()}
KAM |= {"r_p0": ((.01, -1.2, 15.5), (0, 0, 1), 32, (12, 0, 150), .5), "r_p1": ((.01, -1.2, 18.0), (0, 0, 3.4), 32, (12, 0, 150), .5)}
KAM |= {"r_" + k: v for k, v in getattr(P, "KAM", {}).items()}
sett = None
for v in VY:
    nu = (v[0], {"p0": 2.75, "p1": 5.45}.get(v[2:], True), "ruin" if "ruin" in v else "_i_" in v)
    if nu != sett:
        for o in [o for o in bpy.context.scene.objects if o.get("hus")]: bpy.data.objects.remove(o)
        fore = set(bpy.context.scene.objects); hus(nu[0], nu[2], nu[1]); sett = nu
        for o in set(bpy.context.scene.objects) - fore: o["hus"] = 1
    a, b, l, sol, e = KAM[v]; s.view_settings.exposure = e; ta(W / f"h_man_{v}.png", a, b, l, sol)
if "svav" in arg: svav("mansard")
