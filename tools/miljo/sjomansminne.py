r"""Sjömansminne (ärende 17): rest granithäll med huggen text och ett gammalt stockankare lutat mot den, på en bädd av strandsten. Fram -y, z upp, ca 2,1 m högt."""
import bpy, math, os, random, sys, time
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import saga as s  # noqa: E402
import saga_delar as d  # noqa: E402
from form import Falt, brus3  # noqa: E402
t0 = time.time()
S = s.scen()
rng = random.Random(17)
# ---------------------------------------------------------------- hällen: rå granit runt om, slipad skriftyta fram
B = Falt((-.95, -.45, -.45), (.95, .55, 2.35), .0165)
B.boll((0, .02, .9), (1.10, .62, 1.75), .01)
X = np.stack(np.meshgrid(*[B.lo[k] + B.h * np.arange(B.n[k]) for k in range(3)], indexing="ij"), -1)


def plan(n, p, k=.03):
    n = np.array(n, float) / np.linalg.norm(n)
    e = ((X - np.array(p)) @ n).astype(np.float32)
    h_ = np.clip(.5 + .5 * (B.d - e) / k, 0, 1)
    B.d = B.d * h_ + e * (1 - h_) + k * h_ * (1 - h_)


for n, p in (((-1, .05, .07), (-.66, 0, .8)), ((1, .0, .11), (.68, 0, .8)), ((.16, 0, 1), (.1, 0, 2.03)), ((-.62, .1, 1), (-.46, 0, 1.92)), ((.9, .1, .8), (.56, 0, 1.86)), ((0, 1, .10), (0, .24, .8)), ((.3, 1, .1), (.4, .20, .8)), ((-.35, 1, .05), (-.4, .21, .8))):
    plan(n, p)
grov = brus3(X.reshape(-1, 3), 2.6, 3, 4).reshape(X.shape[:3]) * .034 + brus3(X.reshape(-1, 3), 8., 5, 4).reshape(X.shape[:3]) * .0055
B.d = B.d + grov.astype(np.float32)
YF = -.170
plan((0, -1, 0), (0, YF, 0), .012)                                          # skriftytan: plan, med rå kant utanför
P, F = B.nat()
P = np.asarray(P, float)
F = s.vanda(P, F)
fg = d.fg if hasattr(d, "fg") else None
slip = np.clip(1 - np.abs(P[:, 1] - YF) / .006, 0, 1)
m = s.Nod("hall")
Pn = m.pos()
g = m.mix(m.ramp(m.brus(Pn, 240, 4, .7), .36, .64), (.135, .128, .122), (.225, .213, .200))
g = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(Pn, 420, 2), .60, .68), .7), g, (.045, .043, .042))
g = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(Pn, 300, 2), .62, .70), .5), g, (.33, .24, .20))
sl = m.attr("slip")
g = m.mix(m.ma("MULTIPLY", sl, .55), g, m.mix(1, g, (.62, .60, .60), "MULTIPLY"))
ti = m.n("TexImage")
ti.image = bpy.data.images.load(s.UTB + "/minnestext.png")
ti.image.colorspace_settings.name, ti.extension = "Non-Color", "CLIP"
sp = m.n("SeparateXYZ")
m.l(Pn, sp.inputs[0])
cb = m.n("CombineXYZ")
TB, TH, TZ = 1.10, 1.29, .58                                               # skriftens bredd, höjd och underkant
m.l(m.ma("DIVIDE", m.ma("ADD", sp.outputs[0], TB / 2, k=False), TB, k=False), cb.inputs[0]), m.l(m.ma("DIVIDE", m.ma("SUBTRACT", sp.outputs[2], TZ, k=False), TH, k=False), cb.inputs[1])
m.l(cb.outputs[0], ti.inputs[0])
_w, _h = ti.image.size                                                      # fritt runt bokstäverna: skriften breddad 2 cm med mjuk kant. Lav och spillning får inte täcka namnen
_t = np.array(ti.image.pixels[:], np.float32).reshape(_h, _w, -1)[::4, ::4, 0]
_ky, _kx = np.meshgrid(np.fft.fftfreq(_t.shape[0]), np.fft.fftfreq(_t.shape[1]), indexing='ij')
_t = np.clip(np.fft.ifft2(np.fft.fft2(_t) * np.exp(-2 * (np.pi * 6.5) ** 2 * (_kx ** 2 + _ky ** 2))).real * 10, 0, 1)
fi = bpy.data.images.new("textfri", _t.shape[1], _t.shape[0], float_buffer=True)
fi.colorspace_settings.name = "Non-Color"
fi.pixels = np.repeat(_t[..., None], 4, 2).ravel()
fi.pack()
tf = m.n("TexImage")
tf.image, tf.extension = fi, "CLIP"
m.l(cb.outputs[0], tf.inputs[0])
fram = m.ramp(sp.outputs[1], YF + .03, YF + .02)
FRI = m.ramp(m.ma("ADD", m.ma("MULTIPLY", tf.outputs[0], fram), m.ma("MULTIPLY", m.ma("SUBTRACT", m.brus(Pn, 60, 4), .5, k=False), .22, k=False), k=False), .40, .15)
tx = m.ma("MULTIPLY", ti.outputs[0], fram)
g = m.mix(m.ma("MULTIPLY", tx, m.ma("SUBTRACT", .95, m.ma("MULTIPLY", m.ramp(m.brus(Pn, 9, 5), .5, .75), .35))), g, (.022, .020, .019))      # målad svart, lite bleknad
mp = m.n("Mapping")
mp.inputs["Scale"].default_value = (18, 18, 1.1)
m.l(Pn, mp.inputs[0])
g = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(mp.outputs[0], 1, 5), .46, .66), .70), g, m.mix(1, g, (.40, .40, .34), "MULTIPLY"))      # vattenränder
upp_ = m.ma("MULTIPLY", m.ramp(m.ma("ADD", sp.outputs[2], m.ma("MULTIPLY", m.brus(mp.outputs[0], .8, 4), .9, k=False), k=False), 1.85, 2.35), .55)      # mörkt av alger uppifrån kanten
g = m.mix(upp_, g, m.mix(m.brus(Pn, 40), (.045, .046, .036), (.105, .105, .082)))
g = m.mix(m.ma("MULTIPLY", m.ma("MULTIPLY", d.spillning(m, Pn, 7, .16, .15), FRI), .85), g, (.34, .335, .30))
lav = m.ma("MULTIPLY", m.ramp(m.brus(Pn, 15, 7, .66), .578, .604), m.ma("MULTIPLY", m.ramp(m.brus(Pn, 2.6, 3), .43, .55), m.ma("SUBTRACT", 1., m.ma("MULTIPLY", sl, .45))))
lav = m.ma("MULTIPLY", lav, FRI)
g = m.mix(lav, g, m.mix(m.ramp(m.brus(Pn, 1.7, 2), .47, .53), (.30, .32, .26), (.36, .23, .045)))
z = sp.outputs[2]
g = m.mix(m.ma("MULTIPLY", m.ramp(m.ma("ADD", z, m.ma("MULTIPLY", m.brus(Pn, 6, 5), -.7, k=False), k=False), .30, -.22), .85), g, m.mix(m.brus(Pn, 40), (.030, .036, .014), (.080, .088, .036)))
ra = m.ma("ADD", m.ma("MULTIPLY", m.brus(Pn, 26, 7, .62), .9, k=False), m.ma("MULTIPLY", m.brus(Pn, 170, 3), .3, k=False), k=False)
h = m.ma("SUBTRACT", m.ma("MULTIPLY", ra, m.ma("SUBTRACT", 1., m.ma("MULTIPLY", sl, .93)), k=False), m.ma("MULTIPLY", tx, .55, k=False), k=False)
s.objekt("hall", P, F, m.ut(g, m.ma("SUBTRACT", .88, m.ma("MULTIPLY", sl, .34)), h, .012), {"slip": slip}, blender=True)
HALL = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(f) for f in F])

# ---------------------------------------------------------------- ankaret: smitt järn, svartmålat, rostigt i skrymslen och på kanter
m = s.Nod("jarn")
Pn = m.pos()
kt, ao = d.kanter(m, .006, .01, .12), d.tatt(m, .07)
rost = m.mix(m.brus(Pn, 34, 6), (.040, .020, .012), (.115, .054, .026))
f_ = m.ma("ADD", m.ma("ADD", m.brus(Pn, 8, 7, .66), m.ma("MULTIPLY", kt, .19), k=False), m.ma("MULTIPLY", m.ma("SUBTRACT", 1., ao), .16), k=False)
rk = m.ramp(f_, .545, .60)
g = m.mix(rk, m.mix(m.brus(Pn, 12, 5), (.014, .015, .016), (.040, .041, .042)), rost)
JARN = m.ut(g, m.ma("ADD", .50, m.ma("MULTIPLY", rk, .36)), m.ma("ADD", m.ma("MULTIPLY", m.brus(Pn, 30, 6), .7, k=False), m.ma("MULTIPLY", m.brus(Pn, 190, 3), m.ma("MULTIPLY", rk, .6), k=False), k=False), .005, .25)
A = Falt((-.62, -.16, -.10), (.62, .16, 1.62), .0058)                       # eget läge: läggen längs z, armarna i x


def ax(P, R, k=.010, platt=None):
    A.ror(P, R, k, platt)


ax([(0, 0, .02), (0, 0, .75), (0, 0, 1.40)], [.052, .040, .034])
BA = [(math.sin(v) * .60, 0, .60 - math.cos(v) * .60) for v in np.linspace(-1.12, 1.12, 21)]
ax(BA, [.017 + .035 * (1 - abs(i - 10) / 10) ** .7 for i in range(21)], .0015)
A.boll((0, 0, .0), (.075, .055, .065), .03)
for sx in (-1, 1):                                                          # flyn: skovelformade plåtar inåt mot läggen
    v = 1.02
    p, t_, n_ = np.array((math.sin(v) * .60 * sx, 0, .60 - math.cos(v) * .60)), np.array((math.cos(v) * sx, 0, math.sin(v))), np.array((-math.sin(v) * sx, 0, math.cos(v)))
    XA = np.stack(np.meshgrid(*[A.lo[k] + A.h * np.arange(A.n[k]) for k in range(3)], indexing="ij"), -1) - (p + n_ * .020)
    a_, b_, c_ = XA @ t_, XA[..., 1], XA @ n_
    bredd = np.where(a_ > -.02, .125 * np.clip(1 - (a_ + .02) / .135, 0, 1) ** .75, .125 * np.clip(1 + (a_ + .02) / .20, 0, 1) ** .6)
    e = np.maximum.reduce([np.abs(b_) - bredd, np.abs(c_ - .25 * b_ ** 2) - .011, np.abs(a_ + .04) - .165])
    A.lagg((slice(None),) * 3, e.astype(np.float32), .012)
PA, FA = A.nat()
PA = np.asarray(PA, float)
FA = s.vanda(PA, FA)
STOCK = [Vector((0, y, 1.22)) for y in np.linspace(-.62, .62, 15)]          # stocken av järn, vinkelrät mot armarna, med kulor i ändarna
MA = Matrix.Translation((-.90, -.76, .41)) @ Matrix.Rotation(math.radians(-5), 4, "Z") @ Matrix.Rotation(math.radians(90 + 13.5), 4, "Y")      # ligger som det blev draget i land: ena flyt nere i stenarna, stocken mot marken
s.objekt("ankare", d.vrid(PA, MA, MA.translation), FA, JARN, blender=True)


def j(P, r, **k):
    return d.trad([MA @ Vector(p) for p in P], r, JARN, 14, **k)


j(STOCK, [.019, .026, .031, .026, .019])
for y in (-.625, .625):
    o = d.svarvad([(.001, -.036)] + [(.036 * math.sin(v), -.036 * math.cos(v)) for v in np.linspace(.25, 2.9, 11)] + [(.001, .036)], 0, 0, 0, JARN, 20)
    o.matrix_world = MA @ Matrix.Translation((0, y, 1.22))
RING = [(.0, .115 * math.cos(v), 1.455 + .115 * math.sin(v)) for v in np.linspace(0, 2 * math.pi, 33)]
rm = Matrix.Translation((0, 0, 1.37)) @ Matrix.Rotation(math.radians(-9), 4, "Y") @ Matrix.Translation((0, 0, -1.37))
d.trad([MA @ rm @ Vector(p) for p in RING], .0125, JARN, 12)
for v in np.linspace(0, 2 * math.pi, 1):
    o = d.svarvad([(.001, -.052), (.022, -.050), (.022, .050), (.001, .052)], 0, 0, 0, JARN, 16)
    o.matrix_world = MA @ Matrix.Translation((0, 0, 1.35)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
print("ankare", len(PA), round(time.time() - t0), "s", flush=True)
# ---------------------------------------------------------------- strandstenarna: rundslipade, i en låg oval bädd med större stenar ytterst
RX, RY, CY = 1.42, 1.02, -.28
D = []
for i in range(40):
    a = i / 40 * 2 * math.pi + rng.uniform(-.03, .03)
    w = rng.uniform(.19, .27)
    P, F = d.sten((w, w * rng.uniform(.8, .95), w * rng.uniform(.75, .95)), rng.randrange(10 ** 6), 60, .5, .16)
    D.append((d.vrid(P, Matrix.Rotation(rng.uniform(0, 6), 4, "Z"), (RX * math.cos(a), CY + RY * math.sin(a), .035)), F, {"fro": rng.random()}))
lagda = []
MALL = [d.sten((.115, .1 * rng.uniform(.75, 1.0), .1 * rng.uniform(.5, .75)), rng.randrange(10 ** 6), 40, .35, .18, .75) for _ in range(48)]      # 48 olika stenar räcker: vrids och skalas
for i in range(9000):
    a, r = rng.uniform(0, 6.3), math.sqrt(rng.random())
    x, y = (RX - .10) * r * math.cos(a), CY + (RY - .10) * r * math.sin(a)
    w = rng.choice((.05, .06, .07, .09, .12))
    if any((x - p) ** 2 + (y - q) ** 2 < ((w + u) * .40) ** 2 for p, q, u in lagda) or (abs(x) < .60 and -.10 < y < .16):
        continue
    lagda.append((x, y, w))
    P, F = rng.choice(MALL)
    P = P * (w / .1)
    D.append((d.vrid(P, Matrix.Rotation(rng.uniform(0, 6), 4, "Z") @ Matrix.Rotation(rng.uniform(-.3, .3), 4, "X"), (x, y, .035 + rng.uniform(-.012, .014))), F, {"fro": rng.random()}))
m = s.Nod("strandsten")
Pn, f = m.pos(), m.attr("fro")
g = m.mix(m.ramp(m.brus(Pn, 200, 3), .4, .6), (.10, .098, .094), (.21, .20, .19))
g = m.mix(m.ramp(f, .30, .32), g, m.mix(m.brus(Pn, 120, 4), (.145, .100, .082), (.215, .160, .138)))
g = m.mix(m.ramp(f, .52, .54), g, m.mix(m.brus(Pn, 60, 5), (.055, .056, .060), (.105, .106, .108)))
g = m.mix(m.ramp(f, .74, .76), g, m.mix(m.brus(Pn, 160, 3), (.19, .180, .160), (.275, .262, .235)))
g = m.mix(m.ma("MULTIPLY", m.ma("SUBTRACT", 1., d.tatt(m, .05)), .85), g, m.mix(m.brus(Pn, 14, 4), (.030, .028, .018), (.045, .056, .018)))
g = m.mix(m.ma("MULTIPLY", m.ma("MULTIPLY", m.ramp(m.brus(Pn, 34, 6, .65), .57, .60), m.ramp(m.brus(Pn, 1.9, 3), .44, .56)), m.ramp(m.upp(), .1, .5)), g, m.mix(m.brus(Pn, 60), (.22, .24, .18), (.33, .35, .27)))      # lav
s_ = m.ma("MULTIPLY", m.ramp(m.brus(Pn, 3.4, 6), .50, .60), .78)          # mossa som brer ut sig i sjok
g = m.mix(s_, g, m.mix(m.brus(Pn, 120, 3), (.030, .040, .012), (.080, .096, .026)))
d.samla("strandsten", D, m.ut(g, .80, m.brus(Pn, 60, 6), .003))
m = s.Nod("jord")
Pn = m.pos()
bpy.ops.mesh.primitive_circle_add(vertices=64, radius=1, fill_type="NGON", location=(0, CY, .018))
bpy.context.object.scale = (RX, RY, 1)
bpy.context.object.data.materials.append(m.ut(m.mix(m.brus(Pn, 30, 6), (.030, .024, .016), (.085, .070, .048)), .95, m.brus(Pn, 60, 5), .01))
print("stenar", len(D), round(time.time() - t0), "s", flush=True)
# gräs, mossa och löv i fogarna, tätast vid hällens fot och utanför kantstenen
G = []
for i in range(95):
    a = rng.uniform(0, 6.3)
    k = rng.choice(("in", "ut", "ut", "fot"))
    if k == "fot":
        x, y = rng.uniform(-.70, .70), rng.choice((-.215, -.24, .28))
    else:
        r = .90 if k == "in" else 1.085
        x, y = (RX * r) * math.cos(a), CY + (RY * r) * math.sin(a)
    G.append((x, y, .02 if k != "ut" else -.01))
d.gras("gras", G, 4, d.grasmat(), (.07, .19))
rl = random.Random(9)
d.skrap("skrap", d.landa([o for o in bpy.data.objects if o.name.startswith("strandsten")], [((RX * .93) * q * math.cos(a), CY + (RY * .93) * q * math.sin(a)) for q, a in ((math.sqrt(rl.random()), rl.uniform(0, 6.3)) for _ in range(120))], brant=.6), 6, d.lovmat(), .35)
d.kor("sjomansminne", "minne", {"snett": ((2.5, -5.0, 1.6), (-.02, -.2, .95), 54), "fram": ((0, -5.4, 1.5), (0, 0, .98), 54), "text": ((-.25, -2.6, 1.5), (-.02, 0, 1.22), 58), "ankare": ((1.5, -3.6, 1.35), (-.02, -.55, .42), 50)})
print("KLAR", round(time.time() - t0), "s")
