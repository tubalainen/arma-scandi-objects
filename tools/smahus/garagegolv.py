r"""Eget betonggolv i garagen (ärende 53): spelets garagegolv ligger i samma plan som marken, så gräs och jord lyser igenom.
Plattan är 3,5 cm hög och slutar innanför portbladen (de går utåt och når aldrig plattan), med fasad kant att köra över.
    blender -b --factory-startup --python tools\smahus\garagegolv.py -- <mapp>       SO_Garagegolv_Liten.fbx, SO_Garagegolv_Villa.fbx
    python tools\smahus\garagegolv.py                                                .xob.meta och prefabs
gen_smahus.py (garagen) och gen_villa.py (Villa60) lägger in golvet och höjer möblerna lika mycket (HOJD)."""
import sys
from pathlib import Path
HOJD, FAS, NED = .035, .10, .12                        # ovansida, fasens längd, hur långt plattan går ner under marken
# rum (x0, x1, z0, z1) och portöppningar (x0, x1, z vid bladets insida, riktning ut); mätt i spelets modeller 2026-12-30
GOLV = {"Liten": ((-2.166, 2.166, -3.955, 2.785), [(-1.75, 1.75, 2.90, 1)]),
        "Villa": ((4.171, 9.069, -4.773, 4.425), [(4.475, 8.465, 4.56, 1), (4.475, 8.465, -4.90, -1)])}
A, P = "Assets/Structures/Houses/Nordic/Smahus/Garagegolv", "Prefabs/Structures/Houses/Nordic/Smahus/Delar"


def polygoner(namn):
    """[(punkter medurs/moturs, normal)] och kollisionens konvexa kroppar [(punkter)]"""
    (x0, x1, z0, z1), portar = GOLV[namn]; Y, L = HOJD, -NED; f, kropp = [], []
    upp = (0, 1, 0)
    lada = lambda a, b, c, d: [(x, y, z) for x in (a, b) for y in (L, Y) for z in (c, d)]              # noqa: E731
    f.append(([(x0, Y, z0), (x1, Y, z0), (x1, Y, z1), (x0, Y, z1)], upp)); kropp.append(lada(x0, x1, z0, z1))
    for a, b, zp, r in portar:
        zv = z1 if r > 0 else z0; zf = zp - r * FAS                                                       # väggens insida, fasens början
        if (zf - zv) * r > .001:                                                                          # tunga ut i öppningen
            f.append(([(a, Y, zv), (b, Y, zv), (b, Y, zf), (a, Y, zf)], upp)); kropp.append(lada(a, b, min(zv, zf), max(zv, zf)))
        else:
            zf = zv
        n = (0, abs(zp - zf), r * Y); f.append(([(a, Y, zf), (b, Y, zf), (b, 0, zp), (a, 0, zp)], n))
        f.append(([(a, 0, zp), (b, 0, zp), (b, L, zp), (a, L, zp)], (0, 0, r)))
        kropp.append([(x, y, z) for x in (a, b) for y, z in ((L, zf), (Y, zf), (0, zp), (L, zp))])
    return f, kropp


def blender(ut):
    import bmesh, bpy
    from mathutils import Vector
    B = lambda p: Vector((p[0], p[2], p[1]))                                                            # noqa: E731
    for namn in GOLV:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        yta, bet = bpy.data.materials.new("SO_Carport_Slab"), bpy.data.materials.new("concrete_1A05231C3FD1627A")
        f, kropp = polygoner(namn)

        def nat(n, mat):
            me = bpy.data.meshes.new(n); ob = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(mat); return ob, me
        ob, me = nat(f"Garagegolv_{namn}_LOD0", yta); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
        for q, n in f:
            n = B(n).normalized(); v = [B(p) for p in q]
            if (v[1] - v[0]).cross(v[2] - v[0]).dot(n) < 0:
                q, v = q[::-1], v[::-1]
            g = bm.faces.new([bm.verts.new(p) for p in v])
            for l, p in zip(g.loops, q):
                l[uv].uv = (p[0], p[2] if abs(n.z) > .5 else p[1])                                         # 1 m per textur, som carportens platta
        bm.to_mesh(me); bm.free()
        for efter, us in (("", "Building"), ("_FireGeo", "FireGeo")):
            ob, me = nat(f"UTM_Garagegolv_{namn}{efter}", bet); bm = bmesh.new(); bm.loops.layers.uv.new("UVMap")
            for k in kropp:
                r = bmesh.ops.convex_hull(bm, input=[bm.verts.new(B(p)) for p in k])
                bmesh.ops.delete(bm, geom=[e for e in r["geom_interior"] if isinstance(e, bmesh.types.BMVert)], context="VERTS")
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); ob["usage"] = us
        for o in bpy.context.scene.objects:
            o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=f"{ut}/SO_Garagegolv_{namn}.fbx", use_selection=True, object_types={"MESH"}, use_custom_props=True,
                                 add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")
        print("GARAGEGOLV OK", namn, len(f), "ytor", len(kropp), "kroppar")


def filer(delar=None):
    """Skriver .xob.meta och prefabs; GUID härleds ur namnet så att de alltid blir desamma.
    delar: namn -> (mapp för modellen, mapp för prefaben, modellnamn, [(material i modellen, emat)], kollisionens gamemat eller None)"""
    import hashlib
    mod = Path(__file__).resolve().parents[2] / "mod/SkandinaviskaObjekt"
    delar = delar or {n: (A, P, f"Garagegolv_{n}", [("SO_Carport_Slab", "{59A06200914B79AD}Assets/Structures/Houses/Nordic/Smahus/Carport/Data/SO_Carport_Slab.emat")],
                          "{1A05231C3FD1627A}Common/Materials/Game/concrete.gamemat") for n in GOLV}
    gid = lambda s: hashlib.sha256(("SO_Garagegolv:" + s).encode()).hexdigest()[:16].upper()               # noqa: E731
    PL = ("XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"); ut = {}

    def meta(rel, cls, inre=""):
        return f'MetaFileClass {{\n Name "{{{gid(rel)}}}{rel}"\n Configurations {{\n  {cls} PC {{\n{inre}  }}\n' + "".join(f"  {cls} {p} : PC {{\n  }}\n" for p in PL) + " }\n}\n"

    def skriv(rel, text):
        p = mod / rel; p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists() or p.read_bytes() != text.encode():
            p.write_bytes(text.encode())
    for n, (a, p, m, mats, yta) in delar.items():
        xob, et = f"{a}/SO_{m}.xob", f"{p}/SO_{m}.et"
        geo = "".join(f'    GeometryParam UTM_{m}{e} {{\n     LayerPreset "{l}"\n     SurfaceProperties {{\n      "{yta}"\n     }}\n     Mass 0\n     Margin 0\n    }}\n'
                      for e, l in (("", "Building"), ("_FireGeo", "FireGeo")))
        skriv(xob + ".meta", meta(xob, "FBXResourceClass", "   MaterialAssigns {\n" + "".join(f'    MaterialAssignClass "{{{gid("mat" + n + (s if i else ""))}}}" {{\n     SourceMaterial "{s}"\n     AssignedMaterial "{e}"\n    }}\n'
              for i, (s, e) in enumerate(mats)) + f'   }}\n   MeshParams {{\n    MeshParam {m} {{\n    }}\n   }}\n' + (f"   GeometryParams {{\n{geo}   }}\n" if yta else "")))
        occ = "   ClutterOccluder 1\n   ClutterOccluderClipPlane 1\n" if m.startswith(("Garagegolv", "Grasskydd")) else ""                                # inget gräs genom golvet
        skriv(et, f'GenericEntity {{\n ID "{gid("id" + n)}"\n components {{\n  MeshObject "{{{gid("mesh" + n)}}}" {{\n   Object "{{{gid(xob)}}}{xob}"\n{occ}  }}\n  Hierarchy "{{{gid("hier" + n)}}}" {{\n  }}\n'
              + (f'  RigidBody "{{{gid("kropp" + n)}}}" {{\n   ModelGeometry 1\n   Static 1\n  }}\n' if yta else "") + " }\n}\n")
        skriv(et + ".meta", meta(et, "EntityPrefabResourceClass")); ut[n] = f"{{{gid(et)}}}{et}"
    return ut


if __name__ == "__main__":
    if "--" in sys.argv:
        blender(sys.argv[sys.argv.index("--") + 1])
    else:
        print(filer())
