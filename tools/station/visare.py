r"""Visarna till perrongklockan: ett par per urtavla, vrids efter spelets tid av anims/proc/Clock_hands.pap (samma sätt som torgklockan, tools/miljo/torg2.py).

    blender.exe -b --factory-startup --python tools\station\visare.py -- <fbx-mapp> <mats.json med KlockVisare> <ut.json>
Origo mitt i klockhuset, visarna framför tavlan mot +Z och pekar mot tolv."""
import math, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "smaobjekt"))
import bpy  # noqa: E402
from modell import ALL, L01, M, spara  # noqa: E402
N, TK, MAT = "Station_Visare", .070, "KlockVisare"                    # TK = halva klockhusets djup (station.py CLK)
PLAN = (("HourHand", TK + .008), ("MinuteHand", TK + .014))


class Visare(M):
    types = {"MESH", "EMPTY", "ARMATURE"}

    def mesh(s, name, faces, mats):
        if N not in bpy.data.objects:
            a = bpy.data.objects.new(N, bpy.data.armatures.new(N))
            bpy.context.scene.collection.objects.link(a)
            bpy.context.view_layer.objects.active = a
            bpy.ops.object.mode_set(mode="EDIT")
            for n, z in (("Stomme", 0), *PLAN):
                b = a.data.edit_bones.new(n)
                b.head, b.tail = (0, z, 0), (0, z, .1)
                b.align_roll((0, 1, 0))
            bpy.ops.object.mode_set(mode="OBJECT")
        o = super().mesh(name, faces, mats)
        if "_LOD" in name:
            o.parent = bpy.data.objects[N]
            o.modifiers.new("Armature", "ARMATURE").object = o.parent
            kvar = set(range(len(o.data.vertices)))
            stomme = o.vertex_groups.new(name="Stomme")               # samma ordning som benen
            for n, z in PLAN:
                v = [q.index for q in o.data.vertices if abs(q.co.y - z) < .0026]
                assert v, (name, n)
                o.vertex_groups.new(name=n).add(v, 1, "REPLACE")
                kvar -= set(v)
            stomme.add(list(kvar), 1, "REPLACE")
        return o


m = Visare(N)
for r0, r1, b0, b1, z in ((-.055, .190, .017, .013, PLAN[0][1] - .002), (-.065, .285, .012, .008, PLAN[1][1] - .002)):
    Q = [(-b0, r0), (b0, r0), (b1, r1), (-b1, r1)]
    A = [[(x, y, z + d) for x, y in Q] for d in (0, .004)]
    m.solid([A[0], A[1]] + [[A[0][i], A[0][(i + 1) % 4], A[1][(i + 1) % 4], A[1][i]] for i in range(4)], MAT, ALL, None)
q = [(.022 * math.sin(math.pi * i / 6), .022 * math.cos(math.pi * i / 6), PLAN[1][1] + .004) for i in range(12)]
m.face(q[::-1], [(p[0], p[1]) for p in q][::-1], (0, 0, 1), MAT, L01)
m.box(-.02, .02, -.02, .02, TK - .045, TK - .005, {"*": None}, col="metal")         # utan kropp får visarna ingen animation
m.build()
spara()
