r"""blender -b --factory-startup --python tools\forskola\dubbel.py -- .tmp\forskola\fbx .tmp\forskola\fbx\mats.json .tmp\forskola\dubbel.json   Hänger samma teckning eller målning två gånger i ett rum?"""
import random
import sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import form, inne, plan  # noqa: E402
MED = {}


def spion(f):
    return lambda n, *a, **k: (MED[nu].append(n), f(n, *a, **k))[1]


inne.bild, inne.tavla = spion(inne.bild), spion(inne.tavla)
form.LOD = 0
RUM = {"kapprum": (-1.5, 7.2, 5.8, 13.8), "skötrum": (-7.2, -1.5, 9.4, 13.8), "personal": (-7.2, -1.5, 6.2, 9.3), "Blåbäret": (1.5, 7.2, -1.4, 5.6), "ateljé": (1.5, 7.2, -8.7, -1.5), "Lingonet": (1.5, 7.2, -15.9, -8.8),
       "kök": (-7.2, -1.5, -1.4, 5.8), "matrum": (-7.2, -1.5, -8.7, -1.5), "vilrum": (-7.2, -1.5, -15.9, -8.8), "korridor": (-1.5, 1.5, -16, 5.8)}
SAK, fel = {k: Counter() for k in RUM}, 0
for n, x, y, z, yaw in plan.INNE:
    if n not in inne.INNE:
        continue
    nu = n
    if n not in MED:
        MED[n] = []
        fn, *a = inne.INNE[n]
        form.MOD = form.M("x_" + n)
        form.MOD.slit, form.MOD.nr, form.MOD.rnd = True, 0, random.Random("Fsk_" + n)
        try:
            fn(*a)
        except Exception as e:
            print("RUM kunde inte läsa", n, repr(e)[:90])
    rum = next(k for k, (a, b, c, d) in RUM.items() if a <= x <= b and c <= z <= d)
    SAK[rum].update(m for m in MED[n] if m.startswith(("teckning", "vagg")))
for k, c in SAK.items():
    d = {m: i for m, i in c.items() if i > 1}
    fel += bool(d)
    print("RUM", k, sum(c.values()), "bilder", "DUBBLETT " + str(d) if d else "ok")
