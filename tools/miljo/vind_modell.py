r"""Vindprovets modeller: samma lilla klöverruta med vikten i olika färgkanaler. blender -b --python ... -- <fbx-mapp> <mats.json> <ut.json>"""
import random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "smaobjekt")]
import modell as mo
from modell import sin, cos, pi
from vaxtbas import V
# korten börjar 0,9 m över origo (som i en urna) så att de syns över gräset och visar om rörelsen följer höjden eller färgen
# löv längs en 9 m hög stång, med och utan vikt i röd kanal
for namn, farg in (("T1", 1), ("T2", 1), ("T3", 1), ("T4", 1), ("T5", 0), ("T6", 1)):
    m, r = V("Vind_" + namn), random.Random(1)
    for i in range(170):
        y, a = .4 + 8.4 * i / 170, r.uniform(0, 6.28)
        d = (sin(a), .5, cos(a))
        b, h = .10, .30
        P = [(d[0] * (.07 + h * t) + s * b * cos(a), y + d[1] * h * t, d[2] * (.07 + h * t) - s * b * sin(a)) for s, t in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
        U = [(.36 + .40 * (s + 1) / 2, .02 + .94 * t) for s, t in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
        N = [(sin(a) * .5, .8, cos(a) * .5)] * 4
        m.yta(P, U, N, "VindA", (0, 0, 1, 1), (0, 1, 2), 0.) if farg else m.face(P, U, N[0], "VindA", (0, 1, 2), N)
    m.build()
mo.spara()
