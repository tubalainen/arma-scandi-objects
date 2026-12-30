r"""Kontroll av en byggd FBX före importen, utan Workbench (ärende 53).
    python tools\feedback\fbx.py plan <fil.fbx> [...]                                       ytor av olika material i samma plan (< 3 mm), per LOD, med normal
    python tools\feedback\fbx.py bild <ut.png> <fil.fbx> kamera=x,y,z mot=x,y,z [lod=0] [fov=50] [bild=1000x667] [dolj=del,av,materialnamn] [tra=<träbild.png>] [tex=<material>:<bild>;...] [inne=1]
Koordinaterna är ritningens för hus som vrids 180 grader (tools/riktning); för övriga modeller är x och z omkastade mot spelets. Bilden är inte spegelvänd."""
import math, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]


def i_blender():
    import bpy, numpy as np
    from mathutils import Matrix, Vector
    a = sys.argv[sys.argv.index("--") + 1:]; o = dict(x.split("=", 1) for x in a[2:] if "=" in x)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=a[1], use_custom_normals=True)
    ut = {}; vill = int(o.get("lod", 0)); alla = [x for x in bpy.data.objects if x.type == "MESH" and not x.name.startswith(("UTM_", "UCX_", "UBX_", "USP_", "UCS_", "UCL_"))]
    lodnr = lambda n: int(n.upper().split("_LOD")[1][0]) if "_LOD" in n.upper() else 0
    if a[0] == "plan":
        for x in alla:
            m = x.data; m.calc_loop_triangles(); v = np.array([x.matrix_world @ p.co for p in m.vertices])[:, [0, 2, 1]] * (-1, 1, -1)
            t = np.array([q.vertices[:] for q in m.loop_triangles]); g = np.array([q.material_index for q in m.loop_triangles]); n = [s.name if s else "?" for s in m.materials]
            ut[f"T{lodnr(x.name)}"], ut[f"G{lodnr(x.name)}"] = v[t][:, ::-1], np.array([n[i] for i in g])
        np.savez(o["ut"], **ut); return
    for x in alla:
        x.hide_render = lodnr(x.name) != vill
    for x in bpy.data.objects:
        if x not in alla: x.hide_render = True
    FARG = dict(Tegel=(.42, .2, .14), Betong=(.5, .5, .48), Teal=(.02, .3, .32), Gul=(.8, .55, .05), Metall=(.45, .47, .5), Alu=(.6, .62, .65), Mork=(.05, .05, .06), Gummi=(.03, .03, .03), Tra=(.4, .25, .13), Bok=(.6, .42, .25), Vagg=(.7, .68, .62), Rod=(.5, .06, .04), Grafik=(.8, .8, .2), glass=(.3, .5, .6))
    dolj = [d for d in o.get("dolj", "").split(",") if d]
    for m in bpy.data.materials:
        c = next((v for k, v in FARG.items() if k in m.name), (.55, .53, .5)); m.use_nodes = True; b = next((q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"), None)
        if b:
            b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .7; b.inputs["Metallic"].default_value = 0
            for l in list(b.inputs["Base Color"].links): m.node_tree.links.remove(l)
            if "tra" in o and any(q in m.name for q in ("Tra", "Wood", "Deck", "Raw", "Panel", "Beam")):      # tra=<bild>: visa fibrernas riktning
                i = m.node_tree.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(o["tra"]); m.node_tree.links.new(i.outputs[0], b.inputs["Base Color"])
            for q in o.get("tex", "").split(";"):                                                         # tex=<materialnamn>:<bild>;...: visa den riktiga bilden
                if q and re.search(q.split(":", 1)[0], m.name):
                    i = m.node_tree.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(q.split(":", 1)[1]); i.image.alpha_mode = "NONE"; m.node_tree.links.new(i.outputs[0], b.inputs["Base Color"])
            if any(d in m.name for d in dolj): b.inputs["Alpha"].default_value = 0
    p = [float(q) for q in o["kamera"].split(",")]; t = [float(q) for q in o["mot"].split(",")]; P, T = Vector((-p[0], -p[2], p[1])), Vector((-t[0], -t[2], t[1]))      # FBX:en ligger ett halvt varv vriden
    c = bpy.data.objects.new("K", bpy.data.cameras.new("K")); bpy.context.collection.objects.link(c); c.location = P; c.rotation_euler = (T - P).to_track_quat("-Z", "Y").to_euler(); c.data.angle = math.radians(float(o.get("fov", 50))); c.data.clip_start = .01
    s = bpy.data.objects.new("S", bpy.data.lights.new("S", "SUN")); bpy.context.collection.objects.link(s); s.data.energy = 3; s.rotation_euler = (math.radians(50), math.radians(12), c.rotation_euler.z + math.radians(35))
    S = bpy.context.scene; S.camera = c; w = bpy.data.worlds.new("W"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.6, .7, .8, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7
    if "inne" in o:                                                                                      # inne=1: lampa vid kameran, för bilder inomhus
        l = bpy.data.objects.new("L", bpy.data.lights.new("L", "POINT")); bpy.context.collection.objects.link(l); l.location = P + Vector((.3, .2, .5)); l.data.energy = 60; l.data.shadow_soft_size = .1; w.node_tree.nodes["Background"].inputs[1].default_value = .15
    S.render.engine = "BLENDER_EEVEE_NEXT"; S.view_settings.view_transform = "Standard"; S.render.resolution_x, S.render.resolution_y = map(int, o.get("bild", "1000x667").split("x")); S.render.filepath = o["ut"]; bpy.ops.render.render(write_still=True)


def blender(*a):
    exe = next(p for p in ROOT.parents if (p / ".tmp/blender").exists()) / ".tmp/blender/blender-4.5.18-windows-x64/blender.exe"
    r = subprocess.run([str(exe), "-b", "--factory-startup", "--python", str(Path(__file__).resolve()), "--", *map(str, a)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if "Traceback" in r.stdout + r.stderr:
        sys.exit((r.stdout + r.stderr)[-2500:])


if "--" in sys.argv:
    i_blender()
elif __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); TMP = ROOT / ".tmp/fb"; TMP.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "plan":
        import numpy as np
        from concurrent.futures import ThreadPoolExecutor
        sys.path.insert(0, str(HERE)); import plan
        def en(f):
            u = TMP / f"plan_{Path(f).stem}.npz"; blender("plan", Path(f).resolve(), f"ut={u}"); return f, np.load(u)
        with ThreadPoolExecutor(4) as ex:
            for f, d in ex.map(en, sys.argv[2:]):
                for l in sorted(k[1:] for k in d if k[0] == "T"):
                    for a, b, y, av, m in plan.par(d["T" + l], d["G" + l]):
                        print(Path(f).stem, "LOD" + l, a, b, f"{y * 1e4:.0f} cm2", f"{av * 1e3:.1f} mm", m, sep=" | ")
                print("#", Path(f).stem, "klar")
    else:
        blender("bild", Path(sys.argv[3]).resolve(), f"ut={Path(sys.argv[2]).resolve()}", *sys.argv[4:])
