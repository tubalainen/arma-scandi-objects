r"""Svärdsbryterskans hår: vilken del av bronsens textur är huvudet?   blender -b SO_Svardsbryterskan.blend --python tools\miljo\har_mask.py -- <ut.npy>
Sparar huvudets trianglar i texturen (LOD0). lom_tex.py ritar masken och jämnar ut normalerna där de är finkorniga (håret glittrade i Workbench)."""
import bpy, sys
import numpy as np
L = [o for o in bpy.data.objects if o.type == "MESH"]
o = max([o for o in L if "LOD0" in o.name] or L, key=lambda o: len(o.data.polygons))
me = o.data
V = np.array([o.matrix_world @ v.co for v in me.vertices])
topp = V[:, 2].max()
uv = me.uv_layers[0].data
P = [[uv[i].uv[:] for i in p.loop_indices][:3] for p in me.polygons if "Brons" in me.materials[p.material_index].name and min(V[i][2] for i in p.vertices) > topp - .38]
np.save(sys.argv[sys.argv.index("--") + 1], np.array(P, np.float32))
print("HAR", o.name, len(me.polygons), "topp", round(topp, 3), "trianglar i huvudet", len(P), [u.name for u in me.uv_layers])
