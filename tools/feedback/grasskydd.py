r"""Håller kartans gräs borta från golvet i kyrkan, stadshusen, maskinhallen och ladugården (ärende 53): golvet ligger 20 cm över marken och gräs vid ytterväggarna stack upp igenom.
En dold platta under golvet, ut till mitten av ytterväggen, med ClutterOccluder som garagegolvet och sandlådan. Ingen kollision, två trianglar per ruta.
Gräs som rotar sig precis utanför lutar in genom väggen: därför fortsätter plattan under marken 35 cm utanför (som fontänens kjol, ärende 18).
Maskinhallen har öppna portar och golvet bara 5 cm över marken (HALL): där följer plattan golvet i stället för väggarna.
Spelets stadshus har en springa på 13 cm mellan golvet och ytterväggen, som lyste vit i trapphuset: remsorna i nivå med golvet täcker den.
    python tools/feedback/grasskydd.py                                         mäter husen, skriver grasskydd.json, .xob.meta, prefabs
    python tools/feedback/blend.py tools/feedback/grasskydd.py <mapp>          SO_Grasskydd_<hus>.fbx
gen_kyrka.py, nyahus/gen.py, gen_hallar.py och gen_ladugard.py lägger plattan i husets inredning (barn)."""
import hashlib, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; JSON = HERE / "grasskydd.json"
HUS = {"Kyrka": "SO_Kyrka_Landsort", "Stad_B": "SO_Stadshus_01", "Stad_K": "SO_Stadshus_02", "Maskinhall": "SO_Maskinhall_Falu", "Ladugard": "SO_Ladugard_01"}; HALL = .05; Y, R, IN, UTE, MARK, LIST = .12, .05, .15, .35, -.2, .196          # plattans höjd, rutnät, så långt innanför husets utsida
A, P = "Assets/Structures/Houses/Nordic/Smahus/Grasskydd", "Prefabs/Structures/Houses/Nordic/Smahus/Delar"
gid = lambda s: hashlib.sha256(("SO_Garagegolv:" + s).encode()).hexdigest()[:16].upper()                                                  # noqa: E731  samma som garagegolv.filer


def rutor(hus):
    """[(x0, z0, x1, z1, y)] som täcker huset under golvet: ytterväggarnas linje strax under golvet, fylld, och bara där huset ligger ovanför"""
    import numpy as np
    sys.path[:0] = [str(HERE), str(HERE.parent / "skola"), str(HERE.parent / "vaggsaker")]; import krock as K
    T = K.saker(hus)[0]["T"]; U = T[(T[:, :, 1].min(1) < .1) & (T[:, :, 1].max(1) > .1)]; seg = []
    for t in U:
        p = [(a + (b - a) * (.1 - a[1]) / (b[1] - a[1]))[[0, 2]] for a, b in ((t[i], t[(i + 1) % 3]) for i in range(3)) if (a[1] - .1) * (b[1] - .1) < 0]
        if len(p) == 2: seg.append(p)
    seg = np.array(seg); o = seg.min((0, 1)) - .6; n = tuple(((seg.max((0, 1)) - o + .6) / R).astype(int) + 1); G = np.zeros(n, bool)
    for p, q in seg:
        c = ((p + (q - p) * np.linspace(0, 1, max(2, int(np.linalg.norm(q - p) / R * 3)))[:, None] - o) / R).astype(int); G[c[:, 0], c[:, 1]] = True
    ute = np.zeros(n, bool); ute[0, 0] = True; st = [(0, 0)]
    while st:
        i, j = st.pop()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < n[0] and 0 <= b < n[1] and not ute[a, b] and not G[a, b]: ute[a, b] = True; st.append((a, b))
    inne = ~ute
    for _ in range(round(IN / R)): inne[1:-1, 1:-1] &= inne[2:, 1:-1] & inne[:-2, 1:-1] & inne[1:-1, 2:] & inne[1:-1, :-2]
    golv = np.full(n, -9.)                                                                                 # högsta uppåtvända yta upp till 60 cm: golvet
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); tak = np.zeros(n, bool)
    for t, ny in zip(T, N[:, 1]):
        if abs(ny) < 1e-7 or t[:, 1].max() < .03: continue
        q = (t[:, [0, 2]] - o) / R; lo, hi = np.maximum(np.floor(q.min(0)).astype(int), 0), np.minimum(np.ceil(q.max(0)).astype(int) + 1, n)
        if (hi <= lo).any(): continue
        X, Z = np.mgrid[lo[0]:hi[0], lo[1]:hi[1]]; X, Z = X + .5, Z + .5; k = lambda a, b: (b[0] - a[0]) * (Z - a[1]) - (b[1] - a[1]) * (X - a[0])
        w = (k(q[1], q[2]), k(q[2], q[0]), k(q[0], q[1])); s = sum(w); m = np.all([v * np.sign(s) >= 0 for v in w], 0); y = sum(v * y for v, y in zip(w, t[:, 1])) / np.where(s == 0, 1, s)
        ruta = (slice(lo[0], hi[0]), slice(lo[1], hi[1])); tak[ruta] |= m & (y > Y + .02); golv[ruta] = np.where(m & (y < .6), np.maximum(golv[ruta], y), golv[ruta])
    spr = ~ute & (golv < 0) & tak if hus.startswith("SO_Stadshus") else np.zeros(n, bool)          # inget golv alls: springan, fram till väggens mitt
    hall = "Maskinhall" in hus; yta = Y
    if hall: inne = np.abs(golv - HALL) < .03; inne[1:-1, 1:-1] &= inne[2:, 1:-1] & inne[:-2, 1:-1] & inne[1:-1, 2:] & inne[1:-1, :-2]; yta = HALL - .03; ute = ~inne
    kjol = ute.copy()
    for _ in range(round(UTE / R)): kjol[1:-1, 1:-1] &= kjol[2:, 1:-1] & kjol[:-2, 1:-1] & kjol[1:-1, 2:] & kjol[1:-1, :-2]
    kjol = ute & ~kjol
    nara = np.abs(golv - .2) < .05
    for _ in range(3): nara[1:-1, 1:-1] |= nara[2:, 1:-1] | nara[:-2, 1:-1] | nara[1:-1, 2:] | nara[1:-1, :-2]
    spr &= nara                                                                                            # bara kanten närmast ett riktigt golv, inte under trappan eller i schakt
    print(hus, "yta", round(inne.sum() * R * R, 1), "utan hus ovanför", round((inne & ~tak).sum() * R * R, 2)); inne &= tak; spr &= inne; ut = []; print("  springa m2", round(spr.sum() * R * R, 2))
    for kvar, y in ((inne & ~spr, yta), (spr, LIST), (kjol, MARK)): ut += rekt(kvar.copy(), o, n, y)
    return ut


def rekt(kvar, o, n, y):
    import numpy as np; ut = []
    while kvar.any():                                                                                   # största rektangeln girigt från varje hörn
        j, i = np.argwhere(kvar.T)[0]; b = i
        while b < n[0] and kvar[b, j]: b += 1
        d = j
        while d < n[1] and kvar[i:b, d].all(): d += 1
        kvar[i:b, j:d] = False
        ut.append([round(float(v), 3) for v in (o[0] + i * R, o[1] + j * R, o[0] + b * R, o[1] + d * R, y)])
    return ut


def barn(hus, tab="  "):
    """Plattan som barn i husets inredning, eller tomt för hus som inte har någon"""
    n = next((k for k, v in HUS.items() if v == hus), None)
    if not n: return ""
    et = f"{P}/SO_Grasskydd_{n}.et"; return f'{tab}GenericEntity : "{{{gid(et)}}}{et}" {{\n{tab} ID "{gid("barn:" + hus)}"\n{tab} coords 0 0 0\n{tab}}}\n'


def blender(ut):
    import bpy
    for n, L in json.loads(JSON.read_text()).items():
        bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new("m"); ob = bpy.data.objects.new(f"Grasskydd_{n}_LOD0", me); bpy.context.scene.collection.objects.link(ob)
        V = [(x, z, y) for a, b, c, d, y in L for x, z in ((a, b), (c, b), (c, d), (a, d))]; me.from_pydata(V, [], [tuple(range(i, i + 4)) for i in range(0, len(V), 4)]); me.materials.append(bpy.data.materials.new("SO_Carport_Slab"))
        uv = me.uv_layers.new(name="UVMap")
        for l in me.loops: uv.data[l.index].uv = me.vertices[l.vertex_index].co[:2]
        assert all(p.normal.z > .99 for p in me.polygons); ob.select_set(True)
        bpy.ops.export_scene.fbx(filepath=f"{ut}/SO_Grasskydd_{n}.fbx", use_selection=True, object_types={"MESH"}, use_custom_props=True, add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE"); print("GRASSKYDD OK", n, len(L), "rutor")


if __name__ == "__main__":
    if "--" in sys.argv: blender(sys.argv[sys.argv.index("--") + 1])
    else:
        JSON.write_text(json.dumps({n: rutor(h) for n, h in HUS.items()}), encoding="utf-8"); print({n: len(v) for n, v in json.loads(JSON.read_text()).items()})
        sys.path.insert(0, str(HERE.parent / "smahus")); import garagegolv
        print(garagegolv.filer({n: (A, P, f"Grasskydd_{n}", [("SO_Carport_Slab", "{59A06200914B79AD}Assets/Structures/Houses/Nordic/Smahus/Carport/Data/SO_Carport_Slab.emat")], None) for n in HUS}))
