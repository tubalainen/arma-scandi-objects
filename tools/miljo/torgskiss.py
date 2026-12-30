r"""Skiss av de tre torgen i Blender, alla i samma skala: snett uppifrån och i ögonhöjd.

    blender.exe -b --factory-startup --python tools\miljo\torgskiss.py -- <fbx-mapp> <ut-början> [torg ...]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = sys.argv.index("--")
IN, UT, *VAL = sys.argv[A + 1:]
sys.argv[A + 1:] = [IN, UT, "ingen"]
import bpy  # noqa: E402
import torget_bild as T, torgplats, bild  # noqa: E402,E401
DEL = {"Fontan_01": [("Fontan", 0), ("Fontan_Vatten", 0)], "Fontan_02": [("Fontan_Granit", 0), ("Fontan_Granit_Vatten", 0)], "Gatlykta_01": [("Gatlykta_01", 0), ("Gatlykta_01_Glas", 0)], "Gatlykta_02": [("Gatlykta_02", 0), ("Gatlykta_02_Glas", 0)],
       "Parksoffa_01": [("Parksoffa", 0)], "Pollare_01": [("Pollare", 0)], "Pollare_01_Kedja": [("Pollare_Kedja", 0)], "Torgklocka": [("Torgklocka", 0), ("Torgklocka_Visare", 0)],
       **{f"Blomurna_{b}": [("Blomurna", 0), (f"Blomurna_{b}", .8)] for b in ("Pense", "Pelargon", "Ljung")}, **{f"Rabatt_{f}_Sommar": [(f"Rabatt_{f}", 0), (f"Rabatt_{f}_Sommar", 0)] for f in ("Rund", "Rak", "Ande", "Horn")}}
S = bpy.context.scene
S.render.resolution_x, S.render.resolution_y = 1500, 1000
mark = bpy.data.objects["mark"]
mark.data.materials.clear()
mark.data.materials.append(bild.material("grus", (.085, .080, .072), 0, .95))      # neutral grå mark: torgen har ingen egen stenläggning
VY = {"SO_Torg_Stortorget": ((4.4, 10.6, 1.7), (-.4, 0, 1.5), 22), "SO_Torg_Torgdagen": ((-4.6, 10.4, 1.7), (1.6, 0, 1.3), 22), "SO_Torg_Lilla": ((-.6, 8.4, 1.7), (.8, 0, 1.2), 28)}
for namn, (fran, till, lins) in VY.items():
    if VAL and namn not in VAL:
        continue
    for n, x, z, v in torgplats.PLATSER[namn][1]:
        for m, h in DEL.get(n, [(n, 0)]):
            o = T.hamta(m, 0).copy()
            o.location, o.rotation_euler = (x, z, h), (0, 0, -math.radians(v))
            S.collection.objects.link(o)
            o["torg"] = 1
    k = S.camera.data
    k.type, k.ortho_scale = "ORTHO", 34                                      # samma skala för alla tre
    bild.ta(f"{UT}{namn}_uppe.png", (6, 30, 26), (0, 0, 0), 50)
    k.type = "PERSP"
    bild.ta(f"{UT}{namn}_oga.png", fran, till, lins)
    for o in [o for o in S.collection.objects if o.get("torg")]:
        bpy.data.objects.remove(o)
print("SKISS KLAR")
