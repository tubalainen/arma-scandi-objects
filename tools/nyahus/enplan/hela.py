r"""blender -b --factory-startup --python tools\nyahus\enplan\hela.py -- <vy,vy,...> [prov]   Enplansvillan. Vyns första bokstav: r = rött tegel, g = gult, w = vitt, t = grön panel, u = gul panel. _i_ = inomhus, _p0/_p1 = plan utan tak."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent), str(H)]
from scenrit import *  # noqa: F401,F403
import plan as P
from mathutils import Matrix
import re
arg = sys.argv[sys.argv.index("--") + 1:]; VY = arg[0].split(","); PROV = len(arg) > 1 and arg[1] == "prov"; FBX = W / "fbx"; FSK = Path("Q:/Claude/skandinaviska objekt/.tmp/forskola/fbx")
s = borja((1100, 680) if PROV else (1920, 1200), 24 if PROV else 96, .85, .55); mark(z=-.10)
em = egetmat; BP = "Prefabs/Structures/BuildingParts/"; VIT = em("SO_Bst_fonster_x")
FARG = {"r": ({"enpan": "SO_Man_mhpan_x"}, "endorrt"), "g": ({"entegr": "SO_Enp_entegg_x", "enmur": "SO_Enp_entegg_x", "enspis": "SO_Enp_entegg_x", "mhfod": "SO_Enp_enfodb_x"}, "endorrt"), "w": ({"entegr": "SO_Enp_entegv_x", "enmur": "SO_Enp_entegv_x", "enspis": "SO_Enp_entegv_x", "enpan": "SO_Enp_enpans_x"}, "endorrb"),
        "t": ({"entegr": "SO_Enp_enbrad_x", "enpan": "SO_Man_mhpan_x", "entak": "SO_Enp_entakr_x"}, "endorrv"), "u": ({"entegr": "SO_Enp_enbradg_x", "enpan": "SO_Man_mhpan_x", "entak": "SO_Enp_entakr_x"}, "endorrt")}


def del_(rel, x, y, z, yaw, mat):
    """En av spelets delar (fönster, dörr) i vår färg."""
    a = math.radians(yaw); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    for o in PYNT[rel]:
        if not o.get("npz") or ("Door_Village" in o["npz"] or "Door_Services" in o["npz"]) and abs(o["p"][0]) < .01: continue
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
        k = m.name.split(".")[0]; n = next((b for a, b in FARG[f][0].items() if re.match(rf"SO_\w+?_{a}(_|$)", k)), None)
        if n: me.materials[i] = em(n)
    return stall(me, 0, 0, 0)


def hus(f, inne=False, tak_=True):
    if inne == "ruin": klad(modell(FBX / "SO_Enp_Ruin_A.blend").copy(), f); return
    dorr = FARG[f][1]; me = modell(FBX / "SO_Enp_Fasad_A.blend").copy(); klad(me, f)
    if not tak_ is True:
        import bmesh
        b = bmesh.new(); b.from_mesh(me); [bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, h), plane_no=(0, 0, 1), clear_outer=True) for h in (tak_,)]; b.to_mesh(me); b.free()
    for r, c, y, sort in P.UT:
        w, h = P.MATT[sort]; pl, yaw = {"n": ((P.RZ if sort == "d" else P.NZ) - P.T / 2, 0), "s": (-P.NZ + P.T / 2, 180), "o": (P.BX - P.T / 2, 90), "v": (-P.BX + P.T / 2, 270)}[r]; x, z = (c, pl) if r in "ns" else (pl, c)
        if not tak_ is True and y + .4 > tak_: continue
        if sort in P.FONSTER: del_(BP + "Windows/" + P.FONSTER[sort], x, y + h / 2, z, yaw + 180, VIT)
        elif sort == "p": del_(BP + P.ALTDORR, x, y, z, yaw + 180, VIT)
        else: del_(BP + "Doors/DoorSet_Village_E_01_R_EXT_ST_B_brown.et", x, y, z, yaw + 180, em("SO_Enp_" + dorr + "_x"))
    for x, y, z, yaw, h in P.innerdorrar():
        if tak_ is True or y + .4 < tak_: del_("Prefabs/Structures/Houses/Nordic/Radhus/SO_Radhus_Innerdorr.et", x, y, z, yaw, VIT)
    if (FBX / "SO_Enp_Slit_A.blend").exists() and tak_ is True: stall(modell(FBX / "SO_Enp_Slit_A.blend"), 0, 0, 0)
    if (FBX / "SO_Enp_Slit_I.blend").exists() and inne: stall(modell(FBX / "SO_Enp_Slit_I.blend"), 0, 0, 0)
    for n, x, y, z, yaw in getattr(P, "INNE", ()):
        if not tak_ is True and not tak_ - 2.4 < y < tak_: continue
        g = (FSK if n.startswith("Fsk_") else FBX) / f"SO_{n if n.split('_')[0] in ('Bst', 'Fsk', 'Sta', 'Nat', 'Fyr', 'Verk', 'Man') else 'Enp_' + n}.blend"
        if g.exists(): stall(modell(g), x, y, z, yaw)
        else: print("SAKNAS", n)
    for n, x, y, z, yaw in getattr(P, "PYNT", ()):
        if tak_ is True or tak_ - 2.4 < y < tak_: (klocka if "Moraklocka" in n else prefab)(n, x, y, z, yaw)
    if inne:
        for x, y, z, w, l, d in P.LJUS: lampa(x, y, z, w, l, d)


U_ = {"fram": ((-11.5, 17.0, 1.75), (-.2, .6, 2.1), 27, (50, 0, 150), .5), "fram2": ((10.5, 15.5, 1.75), (.6, .6, 2.1), 27, (50, 0, 150), .5), "bak": ((-12.5, -17.0, 1.9), (-.6, -.6, 2.1), 27, (50, 0, 20), .5), "gavel": ((18.0, 7.0, 1.75), (1.5, .2, 2.4), 27, (50, 0, 120), .5), "topp": ((-12, 15, 12), (0, 0, 1.5), 27, (50, 0, 150), .5),
      "n_entre": ((-2.0, 9.2, 1.7), (.1, 3.9, 1.5), 27, (50, 0, 160), .5), "n_dorr": ((.1, 6.6, 1.7), (.05, 3.3, 1.5), 27, (50, 0, 170), .5), "n_altan": ((-.2, -10.8, 1.9), (-4.9, -5.6, 1.1), 27, (50, 0, 20), .5), "n_fonster": ((-3.9, 8.6, 1.65), (-4.3, 4.7, 1.75), 30, (50, 0, 150), .5), "n_horn": ((10.6, 8.4, 1.7), (7.4, 4.0, 2.6), 27, (50, 0, 130), .5), "n_skorsten": ((-5.5, -9.5, 6.0), (-1.9, -2.4, 4.9), 35, (50, 0, 30), .5), "ruin": ((-11.5, 13.5, 3.6), (0, .4, .9), 27, (50, 0, 150), .5), "ruin2": ((11.5, -12.5, 4.8), (0, 0, .8), 27, (50, 0, 30), .5)}
KAM = {f"{f}_{k}": v for f in FARG for k, v in U_.items()}
KAM |= {"r_p0": ((.01, -.6, 17.5), (0, -.5, 1), 27, (12, 0, 150), .5)}
KAM |= {"r_" + k: v for k, v in getattr(P, "KAM", {}).items()}
sett = None
for v in VY:
    nu = (v[0], {"p0": 2.7}.get(v[2:], True), "ruin" if "ruin" in v else "_i_" in v)
    if nu != sett:
        for o in [o for o in bpy.context.scene.objects if o.get("hus")]: bpy.data.objects.remove(o)
        fore = set(bpy.context.scene.objects); hus(nu[0], nu[2], nu[1]); sett = nu
        for o in set(bpy.context.scene.objects) - fore: o["hus"] = 1
    a, b, l, sol, e = KAM[v]; s.view_settings.exposure = e; ta(W / f"h_enp_{v}.png", a, b, l, sol)
if "svav" in arg: svav("enplan")
