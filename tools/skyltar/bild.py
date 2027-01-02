r"""Granskningsbilder i Blender (Cycles), inte spelet.   blender.exe -b --factory-startup --python tools\skyltar\bild.py -- <arbetsmapp> <ut-mapp> <bild...>
Bilder: fram, bak, rad1, rad2, kryss, nara"""
import math, random, sys
from pathlib import Path
import bpy
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "miljo"))
import bild as BI  # noqa: E402
T, UT, *VAD = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
s = BI.scen((1600, 900), 48)
s.view_settings.look = "AgX - Medium High Contrast"
bpy.data.objects["sol"].rotation_euler = (math.radians(-50), 0, math.radians(-28))           # framifrån


def material(T_=""):
    m = bpy.data.materials.new("skylt" + T_)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    a, c, d = n.new("ShaderNodeTexImage"), n.new("ShaderNodeTexImage"), n.new("ShaderNodeSeparateColor")
    a.image, c.image = (bpy.data.images.load(f"{T}/tex/SO_Vagskylt{T_}_{k}.tif") for k in ("BCR", "NMO"))
    a.image.alpha_mode = c.image.alpha_mode = "CHANNEL_PACKED"
    c.image.colorspace_settings.name = "Non-Color"
    l.new(a.outputs[0], b.inputs["Base Color"]), l.new(a.outputs[1], b.inputs["Roughness"])
    l.new(c.outputs[0], d.inputs[0]), l.new(d.outputs[2], b.inputs["Metallic"])
    return m


def mark():
    """Gräskant, grusad vägkant och asfalt, så att storlek och markkontakt syns."""
    def yta(namn, x0, x1, y0, y1, z, f, strav, fl):
        me = bpy.data.meshes.new(namn)
        me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
        o = bpy.data.objects.new(namn, me)
        s.collection.objects.link(o)
        m = BI.material(namn, f, 0, strav)
        n, l = m.node_tree.nodes, m.node_tree.links
        b, r, co = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB"), n.new("ShaderNodeTexCoord")
        b.inputs["Scale"].default_value, b.inputs["Detail"].default_value = fl, 12
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .3, .7
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*(c * .55 for c in f), 1), (*(c * 1.35 for c in f), 1)
        l.new(co.outputs["Object"], b.inputs["Vector"]), l.new(b.outputs[0], r.inputs[0]), l.new(r.outputs[0], n["Principled BSDF"].inputs["Base Color"])
        me.materials.append(m)
    yta("gras", -60, 60, -60, 1.1, 0, (.075, .105, .030), 1, 9)
    yta("grus", -60, 60, 1.1, 1.8, .001, (.20, .185, .16), 1, 30)
    yta("asfalt", -60, 60, 1.8, 60, .002, (.085, .085, .088), .9, 40)
    r, P, F = random.Random(4), [], []
    for _ in range(26000):                                                   # strån nära skyltarna
        x, y, h, a = r.uniform(-4.5, 4.5), r.uniform(-4, 1.05), r.uniform(.03, .11), r.uniform(0, 6.3)
        if any((x - o) ** 2 + (y - u) ** 2 < .0125 for o, u in PLATS):
            continue
        b, lu = .0035, r.uniform(.01, .05)
        i = len(P)
        P += [(x - b * math.cos(a), y - b * math.sin(a), 0), (x + b * math.cos(a), y + b * math.sin(a), 0), (x + lu * math.sin(a), y + lu * math.cos(a), h)]
        F.append((i, i + 1, i + 2))
    me = bpy.data.meshes.new("stran")
    me.from_pydata(P, [], F)
    me.materials.append(BI.material("stran", (.10, .15, .035), 0, .8))
    s.collection.objects.link(bpy.data.objects.new("stran", me))


def stall(namn, x, y=0., vrid=0.):
    fore = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f"{T}/fbx/SO_Vagskylt_{namn}.fbx")
    for o in set(bpy.data.objects) - fore:
        if o.name.split(".")[0].endswith("LOD0"):
            for i, q in enumerate(o.data.materials):
                o.data.materials[i] = MAT[q.name.split(".")[0][-2:] if q.name.split(".")[0][-2:] in MAT else ""]
            o.matrix_world = __import__("mathutils").Matrix.Translation((x, y, 0)) @ __import__("mathutils").Matrix.Rotation(math.radians(vrid), 4, "Z") @ o.matrix_world
        else:
            o.hide_render = True


MAT = {k: material(k) for k in ("", "_V", "_U")}
W_ = lambda *n: ["Varning_" + x for x in n]
ut_ = lambda N, d, x0=None: [(n, (len(N) - 1) * d / 2 - i * d) for i, n in enumerate(N)]
RADER = {
    "fram": ([("Hastighet_50", 1.8), ("Stopp", .6), ("Jarnvag_Utan_Bommar", -.65), ("Overgangsstalle", -1.8)], (0, 6.2, 1.55), (0, 0, 1.33), 42, 0),
    "bak": ([("Hastighet_50", -1.8), ("Stopp", -.6), ("Jarnvag_Utan_Bommar", .65), ("Overgangsstalle", 1.8)], (0, 6.2, 1.55), (0, 0, 1.33), 42, 180),
    "rad1": ([(f"Hastighet_{v}", 3.15 - .7 * i) for i, v in enumerate(range(30, 130, 10))], (0, 9., 1.6), (0, 0, 1.35), 42, 0),
    "rad2": ([("Kryssmarke", 3.5), ("Jarnvag_Bommar", 2.35), ("Varning_Overgangsstalle", 1.35), ("Vajningsplikt", .35), ("Cykelbana", -.6), ("Gangbana", -1.4), ("Gang_Cykelbana", -2.2)], (.55, 9., 1.6), (.55, 0, 1.35), 42, 0),
    "varn1": (ut_(W_("Kurva_Vanster", "Kurva_Hoger", "Kurvor", "Avsmalnande_Vag", "Ojamn_Vag", "Farthinder"), 1.06), (0, 8.2, 1.6), (0, 0, 1.33), 42, 0),
    "varn2": (ut_(W_("Slirig_Vag", "Gaende", "Barn", "Cyklande", "Alg", "Vagarbete"), 1.06), (0, 8.2, 1.6), (0, 0, 1.33), 42, 0),
    "varn3": (ut_(W_("Trafiksignal", "Motande_Trafik", "Vagkorsning", "Korsning_Huvudled", "Cirkulation", "Annan_Fara"), 1.06), (0, 8.2, 1.6), (0, 0, 1.33), 42, 0),
    "led": (ut_(["Huvudled", "Huvudled_Upphor", "Motesplats", "Parkering", "Atervandsvag", "Busshallplats", "Taxi", "Enkelriktat"], .72), (0, 7.6, 1.6), (0, 0, 1.25), 42, 0),
    "service1": (ut_(["Sjukhus", "Bensinstation", "Servering", "Restaurang", "Hotell", "Vandrarhem", "Stuga", "Campingplats"], .9), (0, 9.2, 1.6), (0, 0, 1.4), 42, 0),
    "service2": (ut_(["Rastplats", "Badplats", "Toalett", "Sevardhet", "Information", "Industriomrade", "Flygplats", "Gagata"], .9), (0, 9.2, 1.6), (0, 0, 1.4), 42, 0),
    "stora": ([("Motorvag", 3.3), ("Motorvag_Upphor", 2.5), ("Motortrafikled", 1.7), ("Motortrafikled_Upphor", .9), ("Tatort", -.25), ("Tatort_Upphor", -1.6), ("Fartkamera", -2.7)], (.3, 9., 1.6), (.3, 0, 1.4), 42, 0),
    "bak2": ([("Parkering", -1.7), ("Motorvag", -.45), ("Huvudled", .35), ("Busshallplats", .95), ("Enkelriktat", 1.75)], (0, 6.2, 1.7), (0, 0, 1.33), 42, 180),
    "kryss": ([("Kryssmarke", .8), ("Kryssmarke", -.8, 180)], (0, 4.6, 1.9), (0, 0, 1.75), 42, 0),
    "nara": ([("Hastighet_70", .42), ("Hastighet_70", -.42, 180)], (0, 2.5, 1.95), (0, 0, 1.85), 42, 0),
}
v = VAD[0]
rad, fran, mot, lins, vr = RADER[v]
PLATS = [(r[1], 0) for r in rad]
mark()
for r in rad:
    stall(r[0], r[1], 0, r[2] if len(r) > 2 else vr)
BI.ta(f"{UT}/{v}.png", fran, mot, lins)
