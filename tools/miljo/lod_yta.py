r"""Hur stor del av modellens yta som syns i varje avståndsnivå, från fyra håll och snett uppifrån: en nivå som tappat papper eller plåt blir annars osynlig på håll.

    blender -b --python tools/miljo/lod_yta.py -- <SO_*.blend ...>
Skriver YTA per modell och FEL när en nivå visar under 70 procent av den bästa, eller när mer än 10 procent av det man ser i nivå 0 är baksidor (spegelvända delar)."""
import bpy,sys,glob,os,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.open_mainfile(filepath=f)
    r={}
    for o in bpy.data.objects:
        if o.type!="MESH" or "LOD" not in o.name.upper(): continue
        me=o.data; mw=o.matrix_world
        V=[mw@v.co for v in me.vertices]; F=[tuple(p.vertices) for p in me.polygons]
        T=BVHTree.FromPolygons(V,F)
        lo=Vector([min(v[i] for v in V) for i in range(3)]); hi=Vector([max(v[i] for v in V) for i in range(3)])
        c=(lo+hi)/2; R=(hi-lo).length
        fram=traff=bak=0  # bak: strålar vars första yta är en baksida
        for ax in ((0,-1,0),(1,0,0),(0,1,0),(-1,0,0),(0,-.6,.8),(0,.6,.8)):
            d=Vector(ax); s=d.cross(Vector((0,0,1))).normalized(); u=s.cross(d)
            for i in range(41):
                for j in range(41):
                    p=c+s*((i/40-.5)*(hi-lo).dot(Vector((abs(s.x),abs(s.y),0))))-u*((j/40-.5)*(hi-lo).dot(Vector(abs(x) for x in u)))+d*R
                    # endast framsidor syns: gÃ¥ vidare genom baksidor
                    q=p; sett=None; hit=False; forst=True
                    for _ in range(12):
                        h=T.ray_cast(q,-d)
                        if h[0] is None: break
                        hit=True
                        bak+=forst and h[1].dot(d)<-.02; forst=False
                        if h[1].dot(d)>0:
                            sett=(h[0]-p).length; break
                        q=h[0]-d*1e-5
                    traff+=hit; fram+=sett is not None
        r[o.name]=(sum(len(p.vertices)-2 for p in me.polygons),round(sum(p.area for p in me.polygons),4),traff,fram,bak)
    b = max(v[3] for v in r.values()) or 1
    d = [100 * v[3] // b for v in r.values()]
    e = [round(100 * v[4] / max(v[2], 1), 1) for v in r.values()]
    print("FEL" if min(d) < 70 or e[0] > 10 else "YTA", os.path.basename(f), [v[0] for v in r.values()], "syns %", d, "baksida först %", e, flush=True)
