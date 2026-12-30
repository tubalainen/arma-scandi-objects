r"""Två skyltar till den omklädda polisstationen: POLIS över entrén och en utstickande skylt med polisvapnet (sitter där spelets skylt satt).

    blender.exe -b --factory-startup --python tools\polis_reskin\modell.py -- <ut-mapp>
Bilderna är rutor i den svenska polisatlasen (tools\sexhus\grafik.py), så inga nya texturer behövs."""
import json, os, sys
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); SEX = os.path.join(os.path.dirname(HERE), "sexhus"); sys.path.insert(0, SEX); sys.dont_write_bytecode = True
import bas  # noqa: E402
from bas import Geo, mesh, coplanar, export  # noqa: E402
bas.OUT = sys.argv[sys.argv.index("--") + 1]; os.makedirs(bas.OUT, exist_ok=True)
RG = json.load(open(os.path.join(SEX, "grafik.json"), encoding="utf-8"))["SE"]
G, BLA, STAL = "SO_Skylt_PolisSE", "SO_Hus6_PolisBla", "SO_Hus6_Stal"
bpy.ops.wm.read_factory_settings(use_empty=True)


def vagg():
    """Baksidan i z = 0, framsidan mot +z, mitten i origo."""
    g = Geo(); w, h = 2.6, 2.6 * RG["huvud"][5] / RG["huvud"][4]
    for x in (-1.0, 1.0):
        g.box((x - .04, -.12, 0), (x + .04, .12, .03), STAL)
    g.sign((0, 0, .024), w, h, (0, 0, 1), RG["huvud"], G, t=.08, edge=BLA)
    return g


def flagg():
    """Väggfäste i z = 0, skylten sticker ut mot +z och läses från båda hållen."""
    g = Geo(); s = .62
    g.box((-.05, .10, 0), (.05, .62, .02), STAL)
    for y in (.18, .50):
        g.box((-.015, y, .02), (.015, y + .03, .12), STAL)
    g.sign((0, .36, .12 + s / 2), s, s, (1, 0, 0), RG["vapen"], G, t=.06, both=True, edge=BLA)
    return g


matt, fel = {}, 0
for namn, fn in (("SO_Polis_Vaggskylt_SE", vagg), ("SO_Polis_Flaggskylt_SE", flagg)):
    g = fn(); lo = [min(p[k] for f in g.f for p in f[0]) for k in range(3)]; hi = [max(p[k] for f in g.f for p in f[0]) for k in range(3)]
    ob = [mesh(f"{namn}_LOD{i}", g) for i in (0, 1)]; c = Geo(); c.box(lo, hi, "metal_CE9253778DD8FBDE"); u = mesh("UTM_" + namn, c); u["usage"] = "BuildingFireView"
    h = coplanar(ob[0]); fel += len(h); print("COPLANAR", namn, h[:3], "tris", sum(len(p.vertices) - 2 for p in ob[0].data.polygons))
    export(namn + ".fbx", ob + [u]); matt[namn] = [round(v, 3) for v in lo + hi]
json.dump(matt, open(os.path.join(HERE, "modell.json"), "w"), indent=1); print("MATT", matt, "FEL", fel)
