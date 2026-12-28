# Kopia av tools/kioskinrede/kit.py (byggsats), oförändrad utom namnen på grafikmaterialen
r"""Byggsats för verklighetstrogen inredning: fasade kroppar, svarvade kroppar, böjda rör, tyg, grafikrutor och procedurmaterial som bakas.
Blender-koordinater = Enfusions (x, z, y): X = x, Y = z, Z = höjd. Ingen spegling."""
import math, random, bpy, bmesh, numpy as np
from contextlib import contextmanager
from mathutils import Matrix, Vector, noise
pi, sin, cos = math.pi, math.sin, math.cos
T = [Matrix()]
DEL = []                      # alla delar: objekt med egenskaper mat, atlas, niva, dens
LAGE = {"atlas": "B", "niva": 1, "dens": 1.0}     # niva: 0 = bara LOD0, 1 = LOD0-1, 2 = alla


@contextmanager
def at(x=0, y=0, z=0, rz=0, rx=0, ry=0, s=1):
    T.append(T[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(ry), 4, "Y")
             @ Matrix.Rotation(math.radians(rx), 4, "X") @ Matrix.Scale(s, 4))
    yield
    T.pop()


@contextmanager
def med(**k):
    f = dict(LAGE)
    LAGE.update(k)
    yield
    LAGE.update(f)


def obj(bm, mat, vinkel=40, mjuk=True):
    bm.transform(T[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(bm, mat, vinkel, mjuk)


def _obj(bm, mat, vinkel=40, mjuk=True):
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method="EAR_CLIP")   # månghörningar blir annars hål i render och import
    if bm.faces and all(len(e.link_faces) == 2 for e in bm.edges) and bm.calc_volume(signed=True) < 0:       # sluten kropp vänd ut och in
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(mat)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(f"{mat}_{len(DEL)}", me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(material(mat))
    if mjuk:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(vinkel))
    o["mat"], o["rnd"] = mat, random.random()
    for k, v in LAGE.items():
        o[k] = v
    DEL.append(o)
    return o


def lada(x0, x1, y0, y1, z0, z1, mat, f=.003, seg=2, bara=None):
    """Fasad låda. bara = 'z' fasar bara de stående kanterna (rundade hörn)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    f = min(f, min(x1 - x0, y1 - y0, z1 - z0) * .45)
    if f > 1e-5:
        e = [e for e in bm.edges if bara is None or abs((e.verts[0].co - e.verts[1].co).normalized()["xyz".index(bara)]) > .9]
        bmesh.ops.bevel(bm, geom=e, offset=f, segments=seg, profile=.5, affect="EDGES")
    return obj(bm, mat)


def rlada(x0, x1, y0, y1, z0, z1, r, mat, f=.004, seg=4, fseg=2):
    """Låda med stor radie i stående hörn och liten fas upptill och nertill."""
    return platta(runda(x1 - x0, y1 - y0, r, (x0 + x1) / 2, (y0 + y1) / 2, seg), z0, z1, mat, f, fseg)


def runda(w, h, r, cx=0, cy=0, k=4):
    P = []
    for q, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(k + 1):
            v = pi / 2 * (q + i / k)
            P.append((cx + a * (w / 2 - r) + r * cos(v), cy + b * (h / 2 - r) + r * sin(v)))
    return P


def platta(P, z0, z1, mat, f=.003, seg=2, hal=()):
    """Extruderad kontur i XY, fasade kanter; hal = lista av konturer."""
    bm = bmesh.new()
    kant = []
    for K in [P, *hal]:
        vs = [bm.verts.new((x, y, z0)) for x, y in K]
        kant += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    if hal:
        bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=True, edges=kant)
    else:
        bm.faces.new([e.verts[0] for e in kant])
    r = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in r["geom"]:
        if isinstance(v, bmesh.types.BMVert):
            v.co.z = z1
    if f:
        e = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-7 and any(abs(g.normal.z) < .5 for g in e.link_faces)]
        bm.normal_update()
        e = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-7 and len(e.link_faces) == 2 and abs(e.link_faces[0].normal.z) + abs(e.link_faces[1].normal.z) < 1.2
             and max(abs(g.normal.z) for g in e.link_faces) > .8]
        bmesh.ops.bevel(bm, geom=e, offset=f, segments=seg, profile=.5, affect="EDGES")
    return obj(bm, mat)


def profil(P, x0, x1, mat, f=.003, seg=2):
    """Kontur i (Y, Z) utdragen längs X."""
    with at(ry=90):                                   # lokalt (a, b, h) -> (h, b, -a)
        return platta([(-z, y) for y, z in P], x0, x1, mat, f, seg)


def svarv(prof, mat, n=20, slut=True, bage=1.0):
    """prof = [(r, z)...]; svarvas runt Z. Punkterna kan gå fritt (även inuti)."""
    bm = bmesh.new()
    m = n if bage >= 1 else n + 1
    R = []
    for r, z in prof:
        if r < 1e-6:
            R.append([bm.verts.new((0, 0, z))])
        else:
            R.append([bm.verts.new((r * cos(2 * pi * bage * i / n), r * sin(2 * pi * bage * i / n), z)) for i in range(m)])
    for a, b in zip(R, R[1:]):
        for i in range(n):
            j = (i + 1) % m
            if len(a) == 1 and len(b) == 1:
                continue
            bm.faces.new([a[0], b[i], b[j]] if len(a) == 1 else [a[i], a[j], b[0]] if len(b) == 1 else [a[i], a[j], b[j], b[i]])
    if prof[0] == prof[-1]:                                 # sluten ring
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        slut = False
    if slut and bage >= 1:
        for v in (R[0], R[-1]):
            if len(v) > 1:
                bm.faces.new(v)
    return obj(bm, mat, 35)


def ror(P, r, mat, n=10, mjukt=.0, k=5, slut=True, platt=1.0):
    """Rör genom punkterna; mjukt = böjradie i hörnen."""
    P = [Vector(p) for p in P]
    if mjukt and len(P) > 2:
        Q = [P[0]]
        for a, b, c in zip(P, P[1:], P[2:]):
            u, v = (a - b), (c - b)
            d = min(mjukt, u.length * .49, v.length * .49)
            p, q = b + u.normalized() * d, b + v.normalized() * d
            Q += [(1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q for t in (i / k for i in range(k + 1))]
        P = Q + [P[-1]]
    bm = bmesh.new()
    d0 = (P[1] - P[0]).normalized()
    up = Vector((0, 0, 1)) if abs(d0.z) < .9 else Vector((1, 0, 0))
    s = d0.cross(up).normalized()
    R = []
    for i, p in enumerate(P):
        d = ((P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])).normalized()
        s = (s - d * s.dot(d)).normalized()
        t = d.cross(s)
        R.append([bm.verts.new(p + s * (r * cos(2 * pi * j / n)) + t * (r * platt * sin(2 * pi * j / n))) for j in range(n)])
    for a, b in zip(R, R[1:]):
        for j in range(n):
            bm.faces.new([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]])
    if slut:
        bm.faces.new(R[0]); bm.faces.new(R[-1])
    return obj(bm, mat, 50)


def korvform(L, r, mat, n=12, boj=.0, k=4, oval=1.0, brus=0):
    """Avlång mjuk kropp längs X, mitten i origo, böjd uppåt i änden med boj (m)."""
    bm = bmesh.new()
    pr = [(0, -L / 2)] + [(r * sin(pi / 2 * i / k), -L / 2 + r * (1 - cos(pi / 2 * i / k))) for i in range(1, k + 1)]
    m = 4
    pr += [(r, -L / 2 + r + (L - 2 * r) * i / m) for i in range(1, m)]
    pr += [(q, -h) for q, h in reversed(pr[:k + 1])]
    R = []
    for q, h in pr:
        z = boj * (2 * h / L) ** 2
        ring = [Vector((h, q * cos(2 * pi * j / n), z + q * oval * sin(2 * pi * j / n))) for j in range(n)] if q > 1e-6 else [Vector((h, 0, z))]
        if brus:
            ring = [v + v.normalized() * brus * noise.noise(v * 40) for v in ring]
        R.append([bm.verts.new(v) for v in ring])
    for a, b in zip(R, R[1:]):
        for j in range(n):
            i = (j + 1) % n
            bm.faces.new([a[0], b[j], b[i]] if len(a) == 1 else [a[j], a[i], b[0]] if len(b) == 1 else [a[j], a[i], b[i], b[j]])
    return obj(bm, mat, 80)


def klump(r, mat, sx=1, sy=1, sz=1, brus=.15, n=2):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1)
    f = random.random() * 50
    for v in bm.verts:
        k = 1 + brus * noise.noise(v.co * 1.7 + Vector((f, 0, 0)))
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz)) * r * k
    return obj(bm, mat, 80)


def duk(w, h, mat, veck, n=14, m=10, tjock=0):
    """Tygstycke: veck(u, v) -> (x, y, z) för u, v i 0..1. Dubbelsidigt."""
    bm = bmesh.new()
    V = [[bm.verts.new(veck(i / n, j / m)) for j in range(m + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(m):
            bm.faces.new([V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]])
    if tjock:
        bm.normal_update()
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=tjock)
    return obj(bm, mat, 80)


# ------------------------------------------------------------------ grafik: egen UV direkt i grafikatlasen
RUTOR = {}


def bild(namn, w, h, mat="Varor", boj=0, n=1, cx=0, cz=0, y=0, hela=(0, 1, 0, 1), kon=0):
    """Ruta i lokala XZ-planet, framsidan mot -Y. boj = radie för rundning runt Z (etikett på flaska, axeln i origo), kon = hur mycket radien växer uppåt från mitten."""
    bm = bmesh.new()
    u = bm.loops.layers.uv.new("UVMap")
    a, b, c, d = RUTOR[namn]
    a, c = a + (c - a) * hela[0], a + (c - a) * hela[1]
    b, d = b + (d - b) * hela[2], b + (d - b) * hela[3]
    P = []
    for i in range(n + 1):
        t = i / n
        if boj:
            v = (t - .5) * w / boj
            x, yy = sin(v), -cos(v)
            P.append((bm.verts.new((x * (boj - kon), yy * (boj - kon), cz - h / 2)), bm.verts.new((x * (boj + kon), yy * (boj + kon), cz + h / 2)), a + (c - a) * t))
            continue
        x, yy = cx + (t - .5) * w, y
        P.append((bm.verts.new((x, yy, cz - h / 2)), bm.verts.new((x, yy, cz + h / 2)), a + (c - a) * t))
    for (p, q, s), (r, k, t) in zip(P, P[1:]):
        f = bm.faces.new([p, r, k, q])
        for l, uv in zip(f.loops, ((s, b), (t, b), (t, d), (s, d))):
            l[u].uv = uv
    bm.transform(T[-1])
    o = _obj(bm, mat, 60)
    o["atlas"] = "G"
    return o


def glas(x0, x1, y, z0, z1):
    """Glasruta mot -Y (spelets telefonkioskglas, övre delen av dess atlas)."""
    bm = bmesh.new()
    u = bm.loops.layers.uv.new("UVMap")
    f = bm.faces.new([bm.verts.new(p) for p in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))])
    for l, uv in zip(f.loops, ((.04, .5), (.46, .5), (.46, .97), (.04, .97))):
        l[u].uv = uv
    bm.transform(T[-1])
    o = _obj(bm, "Glas", 60)
    o["atlas"] = "G"
    return o


def kopior(delar, lagen):
    """Delarna är byggda i lokalt origo (T = identitet). Första läget flyttar originalet (bakas), resten delar nät och textur."""
    M0 = T[-1].copy()
    for i, (x, y, z, rz, *r) in enumerate(lagen):
        rx, ry, s = (r + [0, 0, 1][len(r):])[:3]
        M = M0 @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(rx), 4, "X") @ Matrix.Scale(s, 4)
        for o in delar:
            if i == 0:
                o.matrix_world = M
            else:
                k = o.copy()
                k.matrix_world = M
                k["kopia"] = 1
                bpy.context.scene.collection.objects.link(k)
                DEL.append(k)


@contextmanager
def grupp():
    """Samlar delar byggda i lokalt origo: with grupp() as g: ...; kopior(g, [...])"""
    n, g = len(DEL), []
    T.append(Matrix())
    yield g
    T.pop()
    g += DEL[n:]


# ------------------------------------------------------------------ procedurmaterial
MATDEF = {}


def d(namn, col, rough=.5, metal=0, kant=None, smuts=.5, var=.12, bump=None, borst=None, special=None, fett=0, repor=0, smutsfarg=(.055, .036, .018)):
    MATDEF[namn] = dict(col=col, rough=rough, metal=metal, kant=kant, smuts=smuts, var=var, bump=bump, borst=borst, special=special, fett=fett, repor=repor, smutsfarg=smutsfarg)


class N:
    """Liten nodhjälp."""
    def __init__(s, nt):
        s.nt = nt

    def n(s, typ, ut=0, prop=None, **inn):
        k = s.nt.nodes.new(typ)
        for a, b in (prop or {}).items():
            setattr(k, a, b)
        for a, b in inn.items():
            i = int(a[1:]) if a[0] == "i" and a[1:].isdigit() else a.replace("_", " ")
            if isinstance(b, bpy.types.NodeSocket):
                s.nt.links.new(b, k.inputs[i])
            else:
                k.inputs[i].default_value = b
        return k.outputs[ut]

    def m(s, op, a, b=0.0, c=None, clamp=False):
        kw = dict(i0=a, i1=b)
        if c is not None:
            kw["i2"] = c
        return s.n("ShaderNodeMath", prop={"operation": op, "use_clamp": clamp}, **kw)

    def mix(s, f, a, b, typ="MIX"):
        k = s.nt.nodes.new("ShaderNodeMix")
        k.data_type, k.blend_type = "RGBA", typ
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket):
                s.nt.links.new(v, k.inputs[i])
            else:
                k.inputs[i].default_value = (*v, 1) if i > 0 and len(v) == 3 else v
        return k.outputs[2]

    def brus(s, pos, skala, detalj=4, ro=.6, strack=None):
        if strack:
            pos = s.n("ShaderNodeVectorMath", prop={"operation": "MULTIPLY"}, i0=pos, i1=strack)
        return s.n("ShaderNodeTexNoise", Vector=pos, Scale=skala, Detail=detalj, Roughness=ro)

    def ramp(s, x, a, b):
        return s.n("ShaderNodeMapRange", prop={"interpolation_type": "SMOOTHSTEP"}, Value=x, From_Min=a, From_Max=b)


def material(namn):
    m = bpy.data.materials.get(namn)
    if m:
        return m
    m = bpy.data.materials.new(namn)
    if namn not in MATDEF:
        assert namn in ("Varor", "Ljus"), namn
        return m
    D = MATDEF[namn]
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    q = N(nt)
    pos = q.n("ShaderNodeNewGeometry")
    rnd = q.n("ShaderNodeAttribute", 2, prop={"attribute_name": "rnd"})
    dp = q.n("ShaderNodeVectorMath", prop={"operation": "ADD"}, i0=pos, i1=q.n("ShaderNodeCombineXYZ", X=q.m("MULTIPLY", rnd, 37.0), Y=q.m("MULTIPLY", rnd, 11.0), Z=0.0))
    C, R, M = q.n("ShaderNodeRGB"), D["rough"], D["metal"]
    C.default_value = (*D["col"], 1)
    H = None
    if D["special"]:
        C, R, H = D["special"](q, dp if D["special"].__name__ not in ("kakel", "klinker", "kakel_y", "fasad", "fasad_y", "platskarm", "slitsar") else pos, C, R)
    # tonvariation
    big = q.brus(dp, 3.5, 3)
    C = q.mix(q.m("MULTIPLY", q.ramp(big, .35, .72), D["var"] * 2.2, clamp=True), C, q.mix(1.0, C, (.62, .60, .56), "MULTIPLY"))
    R = q.m("ADD", R, q.m("MULTIPLY", q.m("SUBTRACT", q.brus(dp, 9, 5), .5), .28))
    if D["borst"]:
        st = {"x": (3, 260, 260), "y": (260, 3, 260), "z": (260, 260, 3)}[D["borst"]]
        b = q.brus(dp, 1.0, 3, .7, st)
        R = q.m("ADD", R, q.m("MULTIPLY", q.m("SUBTRACT", b, .5), .35))
        C = q.mix(q.m("MULTIPLY", b, .30), C, q.mix(1.0, C, (.55, .55, .56), "MULTIPLY"))
        H = q.m("MULTIPLY", b, .00012) if H is None else q.m("ADD", H, q.m("MULTIPLY", b, .00012))
    if D["repor"]:
        r1 = q.brus(dp, 1.0, 2, .5, (9, 320, 90))
        r2 = q.brus(dp, 1.0, 2, .5, (280, 12, 60))
        rr = q.m("MULTIPLY", q.m("MAXIMUM", q.ramp(r1, .70, .76), q.ramp(r2, .71, .77)), D["repor"], clamp=True)
        C = q.mix(rr, C, q.mix(1.0, C, (1.5, 1.5, 1.5), "MULTIPLY"))
        R = q.m("ADD", R, q.m("MULTIPLY", rr, .18))
    if D["bump"]:
        sk, st = D["bump"]
        b = q.m("MULTIPLY", q.brus(dp, sk, 5, .62), st)
        H = b if H is None else q.m("ADD", H, b)
    if D["kant"]:                                                  # nött kant: skillnad mellan fasad och verklig normal
        kc, kr, km, amt, br = D["kant"]
        bev = q.n("ShaderNodeBevel", Radius=br)
        geo = nt.nodes.new("ShaderNodeNewGeometry").outputs["Normal"]
        e = q.m("SUBTRACT", 1.0, q.n("ShaderNodeVectorMath", 1, prop={"operation": "DOT_PRODUCT"}, i0=bev, i1=geo))
        cav = q.n("ShaderNodeAmbientOcclusion", 1, prop={"samples": 4, "inside": True}, Distance=br * 2.5)
        e = q.m("MULTIPLY", q.ramp(e, .015, .12), q.ramp(q.m("SUBTRACT", 1.0, cav), .15, .5))
        e = q.m("MULTIPLY", e, q.ramp(q.brus(dp, 26, 6, .7), .62 - .3 * amt, .80 - .3 * amt), clamp=True)
        C, R, M = q.mix(e, C, kc), q.m("ADD", q.m("MULTIPLY", R, q.m("SUBTRACT", 1.0, e)), q.m("MULTIPLY", e, kr)), q.m("ADD", q.m("MULTIPLY", M, q.m("SUBTRACT", 1.0, e)), q.m("MULTIPLY", e, km))
    if D["smuts"]:                                                 # smuts i vrår och mot andra föremål
        ao = q.n("ShaderNodeAmbientOcclusion", 1, prop={"samples": 6}, Distance=.045)
        g = q.m("MULTIPLY", q.ramp(q.m("SUBTRACT", 1.0, ao), .30, .95), q.ramp(q.brus(dp, 17, 6, .7), .22, .62))
        g = q.m("MULTIPLY", g, D["smuts"], clamp=True)
        C, R, M = q.mix(g, C, D["smutsfarg"]), q.m("ADD", R, q.m("MULTIPLY", g, .22)), q.m("MULTIPLY", M, q.m("SUBTRACT", 1.0, g))
    if D["fett"]:                                                  # rinningar och stänk av fett, blanka
        f1 = q.ramp(q.brus(dp, 1.0, 5, .65, (24, 24, 3.2)), .56, .72)
        f2 = q.ramp(q.brus(dp, 70, 3, .5), .67, .72)
        f = q.m("MULTIPLY", q.m("MAXIMUM", q.m("MULTIPLY", f1, .75), f2), D["fett"], clamp=True)
        C, R, M = q.mix(f, C, q.mix(1.0, C, (.60, .40, .17), "MULTIPLY")), q.m("SUBTRACT", R, q.m("MULTIPLY", f, .12)), q.m("MULTIPLY", M, q.m("SUBTRACT", 1.0, q.m("MULTIPLY", f, .7)))
    R = q.m("MINIMUM", q.m("MAXIMUM", R, .10), .97)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    if H is not None:
        nt.links.new(q.n("ShaderNodeBump", Height=H, Distance=1.0, Strength=1.0), bs.inputs["Normal"])
    for k, v in (("Base Color", C), ("Roughness", R), ("Metallic", M)):
        if isinstance(v, bpy.types.NodeSocket):
            nt.links.new(v, bs.inputs[k])
        else:
            bs.inputs[k].default_value = v
    em, ut = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    em.name, ut.name, bs.name = "EM", "UT", "BS"
    nt.links.new(bs.outputs[0], ut.inputs[0])
    return m


def baklage(m, vad):
    """vad: 'BSDF' eller vilken Principled-ingång som ska lysa."""
    nt = m.node_tree
    em, ut, bs = nt.nodes["EM"], nt.nodes["UT"], nt.nodes["BS"]
    if vad == "BSDF":
        nt.links.new(bs.outputs[0], ut.inputs[0])
        return
    i = bs.inputs[vad]
    for l in list(em.inputs[0].links):
        nt.links.remove(l)
    if i.links:
        nt.links.new(i.links[0].from_socket, em.inputs[0])
    else:
        v = i.default_value
        em.inputs[0].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1)
    nt.links.new(em.outputs[0], ut.inputs[0])
