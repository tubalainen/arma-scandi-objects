r"""Slät innerdörr i trä (ärende 53, A5): radhusens och stationens innerdörrar var spelets ståldörr målad vit och stoppade kulor.
Bladet har samma mått, gångjärn och handtagshöjd som spelets Door_Metal_02 (0,93 x 1,95 m), men ytan trä. Karmen är spelets.
    blender -b --factory-startup --python tools\dorrar\tradorr.py -- <mapp>       SO_Innerdorr_Tra.fbx
    python tools\dorrar\tradorr.py                                               .xob.meta (gen_radhus.py och gen_station.py använder XOB)"""
import hashlib, sys
from pathlib import Path
REL = "Assets/Structures/BuildingParts/Nordic/Dorrar/SO_Innerdorr_Tra.xob"
gid = lambda s: hashlib.sha256(("SO_Innerdorr_Tra:" + s).encode()).hexdigest()[:16].upper()                 # noqa: E731
XOB = f"{{{gid(REL)}}}{REL}"
VIT = "{350DCD070B2A553B}Assets/Structures/Houses/Nordic/Radhus/Data/SO_Radhus_Innerdorr.emat"
STAL = "{95090CED67C4AD35}Assets/Props/Nordic/Smaobjekt/Data/SO_Smaobjekt_Rostfri.emat"
X0, X1, Y0, Y1, D = -.008, .928, .040, 1.990, .020                      # bladet i spelets axlar, halva tjockleken
HX, HY = .868, 1.045                                                     # handtagets axel


def blender(ut):
    import bmesh, bpy
    from mathutils import Matrix, Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M = [bpy.data.materials.new(n) for n in ("SO_Innerdorr_Vit", "SO_Innerdorr_Handtag")]
    tra = bpy.data.materials.new("wood_EA270CE454C419FD")

    def lada(bm, a, b, mat, fas=0., seg=1):
        r = bmesh.ops.create_cube(bm, size=1); v = r["verts"]
        for q in v:
            q.co = Vector([(a[k] + b[k]) / 2 + q.co[k] * (b[k] - a[k]) for k in range(3)])
        f = {f for q in v for f in q.link_faces}
        if fas:
            r = bmesh.ops.bevel(bm, geom=list({e for q in v for e in q.link_edges}), offset=fas, segments=seg, affect="EDGES", profile=.5); f = {g for g in f if g.is_valid} | set(r["faces"])
        for g in f:
            g.material_index = mat; g.smooth = bool(fas)

    def ror(bm, a, b, r, n):
        a, b = Vector(a), Vector(b); k = bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=(b - a).length)
        m = Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4(); bmesh.ops.transform(bm, matrix=m, verts=k["verts"])
        for g in {g for q in k["verts"] for g in q.link_faces}:
            g.material_index = 1; g.smooth = len(g.verts) == 4

    def nat(namn, gor, mats):
        me = bpy.data.meshes.new(namn); ob = bpy.data.objects.new(namn, me); bpy.context.scene.collection.objects.link(ob); [me.materials.append(m) for m in mats]
        bm = bmesh.new(); gor(bm); uv = bm.loops.layers.uv.new("UVMap"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for g in bm.faces:
            i = max(range(3), key=lambda k: abs(g.normal[k]))
            for l in g.loops:
                l[uv].uv = [c for k, c in enumerate(l.vert.co) if k != i]                 # 1 m per textur
        bm.to_mesh(me); bm.free(); return ob

    def blad(lod):
        def g(bm):
            lada(bm, (X0, -D, Y0), (X1, D, Y1), 0, (.004, .003, 0, 0)[lod], (3, 1, 1, 1)[lod])
            if lod > 2:
                return
            for s in (-1, 1):
                n = (14, 8, 5)[lod]
                lada(bm, *[tuple(sorted(p)[i] if k == 1 else p[i] for k, p in enumerate(((HX - .019, HX + .019), (s * (D - .001), s * (D + .004)), (HY - .125, HY + .045)))) for i in (0, 1)], 1, (.0018, 0, 0)[lod], 2)
                ror(bm, (HX, s * D, HY), (HX, s * (D + .040), HY), .0085, n)                       # axel
                ror(bm, (HX + .008, s * (D + .036), HY), (HX - .118, s * (D + .036), HY), .0085, n)  # trycke, mot gångjärnen
                if lod < 1:
                    ror(bm, (HX, s * (D + .003), HY - .080), (HX, s * (D + .0062), HY - .080), .0085, 12)   # nyckelskylt
        return g
    for lod in range(4):
        ob = nat(f"Innerdorr_Tra_LOD{lod}", blad(lod), M)
        if lod < 2:
            ob.modifiers.new("vn", "WEIGHTED_NORMAL").keep_sharp = True
        print("LOD", lod, sum(len(p.vertices) - 2 for p in ob.data.polygons), [round(c, 3) for c in ob.bound_box[0]], [round(c, 3) for c in ob.bound_box[6]])
    ob = nat("UBX_Innerdorr_Tra", lambda bm: lada(bm, (X0, -D, Y0), (X1, D, Y1), 0), [tra]); ob["usage"] = "DoorFireView"
    for o in bpy.context.scene.objects:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=f"{ut}/SO_Innerdorr_Tra.fbx", use_selection=True, object_types={"MESH"}, use_custom_props=True, use_mesh_modifiers=True, add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")
    print("DORR OK")


def meta():
    mod = Path(__file__).resolve().parents[2] / "mod/SkandinaviskaObjekt"; PL = ("XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")
    ma = "".join(f'    MaterialAssignClass "{{{gid("mat" + s)}}}" {{\n     SourceMaterial "{s}"\n     AssignedMaterial "{e}"\n    }}\n' for s, e in (("SO_Innerdorr_Vit", VIT), ("SO_Innerdorr_Handtag", STAL)))
    t = (f'MetaFileClass {{\n Name "{XOB}"\n Configurations {{\n  FBXResourceClass PC {{\n   MaterialAssigns {{\n{ma}   }}\n   MeshParams {{\n    MeshParam Innerdorr_Tra {{\n    }}\n   }}\n'
         '   GeometryParams {\n    GeometryParam UBX_Innerdorr_Tra {\n     LayerPreset "DoorFireView"\n     SurfaceProperties {\n      "{EA270CE454C419FD}Common/Materials/Game/wood.gamemat"\n     }\n     Mass 0\n     Margin 0\n    }\n   }\n  }\n'
         + "".join(f"  FBXResourceClass {p} : PC {{\n  }}\n" for p in PL) + " }\n}\n")
    p = mod / (REL + ".meta"); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t, encoding="utf-8", newline="\n"); print(XOB)


if __name__ == "__main__":
    blender(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else meta()
