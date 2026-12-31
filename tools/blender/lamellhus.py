r"""Prototyp B: ett svenskt lamellhus (miljonprogram, renoverat 2000-tal), byggt parametriskt.

Körs headless:
    blender.exe -b --factory-startup --python tools\blender\lamellhus.py -- <ut.fbx> <ut.json>

Allt mäts i Enfusion-koordinater (x öster, y upp, z norr, meter) och konverteras till Blender
(x, -z, y) så att Blenders FBX-export (framåt -Z, upp Y, som Enfusion Blender Tools) ger rätt axlar.

Objekt i FBX:en (namnregler från Enfusion Blender Tools, core/enfusion_types.py):
  Lamell_LOD0 / _LOD1 / _LOD2   visuella LOD:er (LOD0 med interiör, LOD1 bara exteriör, LOD2 skal)
  UTM_Lamell                    kollider (trimesh), custom property usage = "Building"
  UTM_Lamell_FireGeo            skott-geometri, usage = "FireGeo"
  BOXVOL_NN                     probvolymer (en per lägenhet + trapphus)
  PRT_NN                        portaler i varje dörr- och fönsteröppning
  socket_*                      tomma objekt där fönster/dörrar sitter (+Z pekar in i huset)
Material med _<GUID> på slutet kopplas av Workbench direkt till befintlig resurs (gamemat/portal).

JSON-filen beskriver öppningarna, så att prefab-generatorn kan sätta fönster och dörrar.
"""
from __future__ import annotations

import json
import math
import sys

import bmesh
from mathutils import Vector
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT_FBX = argv[0] if argv else "lamellhus.fbx"
OUT_JSON = argv[1] if len(argv) > 1 else "lamellhus.json"

# ---------------------------------------------------------------- mått (meter)
L = 24.0            # längd (x)
D = 10.0            # djup (z)
T_EXT = 0.30        # yttervägg
T_STAIR = 0.20      # trapphusvägg
T_PART = 0.12       # innervägg
FLOORS = 3
F0 = 0.45           # golv bottenvåning över mark
FH = 3.0            # våningshöjd
SLAB = 0.30
BURY = 0.5          # sockeln går ned under mark
PITCH = math.radians(22)
OVERHANG = 0.5
WIN_W, WIN_H, SILL = 1.30, 1.42, 0.85       # vanilla Win_*_130x142 (ram ±0.69 x ±0.75, origo i mitten)
DOOR_W, DOOR_H = 1.42, 2.45                  # vanilla DoorSet_Village_E_01 (ram ±0.805, höjd 2.55, origo nere i mitten)
X0, X1, Z0, Z1 = -L / 2, L / 2, -D / 2, D / 2
ZF = Z0 + T_EXT / 2          # framväggens mittplan (söder)
ZB = Z1 - T_EXT / 2          # baksidans mittplan (norr)
XS = 1.6                     # trapphusväggarnas mittplan (±)
XP = 7.3                     # mellanvägg i lägenheterna (±)
LEVELS = [F0 + i * FH for i in range(FLOORS)]
TOP = F0 + FLOORS * FH       # ovansida vindsbjälklag
RIDGE = TOP + (D / 2 + OVERHANG) * math.tan(PITCH)

# Takåtkomst från trapphuset (speltest 2026-12-21): stege mot framväggen på översta vilplanet,
# hål i vindsbjälklaget och i takfallet ovanför. Stegen och takluckan är vanilla-barn (gen_prototyp_b.py).
VANILLA_HATCH = True             # fyrens lucka (1.48 x 1.48) i stället för egen
SLAB_HOLE_X = (-1.40, -0.40)     # hålet i vindsbjälklaget (inne i trapphuset)
ROOF_HOLE_X = (-1.66, -0.14) if VANILLA_HATCH else SLAB_HOLE_X
SLAB_HOLE_Z = (Z0 + T_EXT, -3.60)        # bara inne i trapphuset
ROOF_HOLE_Z = (Z0 - 0.05, -3.60)          # takfallet: från ytterväggens utsida (stigen ut över väggkrönet)
LADDER_X = -0.90

GM = {  # gamemat-namn med GUID-suffix: Workbench kopplar dem till befintlig resurs
    "concrete": "concrete_1A05231C3FD1627A",
    "roof": "tiles_roof_075A6208C03D9D6E",
    "floor": "wood_floor_C727F17C8DD315A7",
    "metal": "metal_CE9253778DD8FBDE",
}
PRT_MAT = {
    "window": "PRT_130x142_A_EM_32EEDB65CD635FAA",
    "door_ext": "PRT_DOOR_EXT_A_EM_85F26F5A188BEBB9",
    "door_int": "PRT_DOOR_INT_A_8E55D99EDC035CEA",
}
VIS = ["SO_Lamell_Facade", "SO_Lamell_Plinth", "SO_Lamell_Trim", "SO_Lamell_Roof", "SO_Lamell_IntWall",
       "SO_Lamell_Floor", "SO_Lamell_Stair", "SO_Lamell_Rail",
       "SO_Lamell_Pane", "SO_Lamell_DoorLod"]   # fönsterrutor och dörrblad i avstånds-LOD:erna


def B(x, y, z):
    """Enfusion -> Blender. Workbench speglar z vid FBX-import (Enfusion är vänsterhänt): Blenders
    +Y blir Enfusions +Z. Uppmätt 2026-12-21: med (x, -z, y) hamnade baksidan (balkongerna) i söder."""
    return (x, z, y)


# ---------------------------------------------------------------- öppningar
openings: list[dict] = []   # kind, wall ("front","back","left","right","sx-","sx+","px-","px+"), center (x,y,z), w, h, yaw


def add_open(kind, wall, x, y_bottom, z, w, h, yaw, level):
    openings.append({"kind": kind, "wall": wall, "x": x, "y": y_bottom, "z": z, "w": w, "h": h,
                     "yaw": yaw, "level": level})


for i, F in enumerate(LEVELS):
    for s in (-1, 1):
        for x in (3.0, 5.2, 9.4):                         # framsida: tre fönster per lägenhet
            add_open("window", "front", s * x, F + SILL, ZF, WIN_W, WIN_H, 0, i)
        add_open("window", "back", s * 2.4, F + SILL, ZB, WIN_W, WIN_H, 180, i)
        add_open("window", "back", s * 9.4, F + SILL, ZB, WIN_W, WIN_H, 180, i)
        add_open("door_ext", "back", s * 4.2, F, ZB, DOOR_W, DOOR_H, 180, i)      # balkong / uteplats
        add_open("window", "left" if s < 0 else "right", s * (L / 2 - T_EXT / 2), F + SILL, 1.5,
                 WIN_W, WIN_H, 90 if s < 0 else 270, i)
        add_open("door_int", "sx", s * XS, F, -3.4, DOOR_W, DOOR_H, 90, i)          # lägenhetsdörr
        add_open("door_int", "px", s * XP, F, 1.0, DOOR_W, DOOR_H, 90, i)           # mellan rum
    if i < FLOORS - 1 or True:
        if F + FH / 2 + SILL + WIN_H < TOP - SLAB:   # trapphus, vilplan (inte uppe i taket)
            add_open("window", "back", 0.0, F + FH / 2 + SILL, ZB, WIN_W, WIN_H, 180, i)
add_open("door_ext", "front", 0.0, F0, ZF, DOOR_W, DOOR_H, 0, 0)                      # entré

# ---------------------------------------------------------------- lådor
# Varje låda: (min, max, material per sida). Sidor: -x,+x,-y,+y,-z,+z
boxes_lod0: list[tuple] = []
boxes_lod1: list[tuple] = []
boxes_col: list[tuple] = []


def box(mn, mx, mats, lod1=True, col=True, colmat="concrete"):
    if any(mx[k] - mn[k] < 1e-4 for k in range(3)):
        return
    entry = (tuple(mn), tuple(mx), mats)
    boxes_lod0.append(entry)
    if lod1:
        boxes_lod1.append(entry)
    if col:
        boxes_col.append((tuple(mn), tuple(mx), colmat))


def wall(axis, center, thick, u0, u1, v0, v1, wall_ops, mats_fn, lod1=True):
    """Vägg längs 'axis' ('x' eller 'z') med mittplan 'center'. u = längs väggen, v = höjd.
    Öppningar blir hål; varje fast bit blir en egen låda."""
    holes = []
    for o in wall_ops:
        u = o["x"] if axis == "x" else o["z"]
        y0 = o["y"] - (0.01 if o["kind"] != "window" else 0)   # väggbiten under dörren slutar 1 cm under golvytan
        holes.append((u - o["w"] / 2, u + o["w"] / 2, y0, o["y"] + o["h"]))
    cuts = sorted({u0, u1, *[c for h in holes for c in (h[0], h[1]) if u0 < c < u1]})
    for a, b in zip(cuts, cuts[1:]):
        mid = (a + b) / 2
        vs = sorted([(h[2], h[3]) for h in holes if h[0] <= mid <= h[1]])
        vcur = v0
        for hv0, hv1 in vs + [(v1, v1)]:
            # hålen klipps till detta bands höjd v0..v1 (annars lade sockelbandet ut bitar ända upp
            # till taket, dubbla ytor som flimrade: speltest 2026-12-21)
            hv0, hv1 = min(max(hv0, v0), v1), min(max(hv1, v0), v1)
            if vcur >= v1:
                break
            if hv0 > vcur:
                if axis == "x":
                    mn = (a, vcur, center - thick / 2)
                    mx = (b, hv0, center + thick / 2)
                else:
                    mn = (center - thick / 2, vcur, a)
                    mx = (center + thick / 2, hv0, b)
                box(mn, mx, mats_fn(mn, mx), lod1=lod1)
            vcur = max(vcur, hv1)


def ext_mats(normal_out):
    """Material för en yttervägg: utsida fasad (sockel under F0), insida innervägg, öppningskanter vitt."""
    def fn(mn, mx):
        plinth = mx[1] <= F0 + 1e-6
        out = "SO_Lamell_Plinth" if plinth else "SO_Lamell_Facade"
        m = ["SO_Lamell_Trim"] * 6
        idx = {"-x": 0, "+x": 1, "-z": 4, "+z": 5}
        inv = {"-x": "+x", "+x": "-x", "-z": "+z", "+z": "-z"}
        m[idx[normal_out]] = out
        m[idx[inv[normal_out]]] = "SO_Lamell_IntWall"
        m[2] = "SO_Lamell_Trim"           # undersida (fönsterbänk/överstycke)
        m[3] = "SO_Lamell_Trim" if not plinth else "SO_Lamell_Plinth"
        return m
    return fn


def int_mats(mn, mx):
    return ["SO_Lamell_IntWall"] * 6


ops = lambda w: [o for o in openings if o["wall"] == w]
H_WALL0, H_WALL1 = -BURY, TOP
# sockel + väggar delas vid F0 så att sockeln får betongmaterial
for v0, v1 in ((H_WALL0, F0), (F0, H_WALL1)):
    wall("x", ZF, T_EXT, X0, X1, v0, v1, ops("front"), ext_mats("-z"))
    wall("x", ZB, T_EXT, X0, X1, v0, v1, ops("back"), ext_mats("+z"))
    wall("z", X0 + T_EXT / 2, T_EXT, Z0 + T_EXT, Z1 - T_EXT, v0, v1, ops("left"), ext_mats("-x"))
    wall("z", X1 - T_EXT / 2, T_EXT, Z0 + T_EXT, Z1 - T_EXT, v0, v1, ops("right"), ext_mats("+x"))

zi0, zi1 = Z0 + T_EXT, Z1 - T_EXT
for s in (-1, 1):
    sx = [o for o in ops("sx") if o["x"] * s > 0]
    px = [o for o in ops("px") if o["x"] * s > 0]
    wall("z", s * XS, T_STAIR, zi0, zi1, F0, TOP - SLAB, sx, int_mats, lod1=False)
    wall("z", s * XP, T_PART, zi0, zi1, F0, TOP - SLAB, px, int_mats, lod1=False)

# bjälklag: bottenplatta, mellanbjälklag (med trapphål), vindsbjälklag
FLOORM = ["SO_Lamell_Floor"] * 6
for i, F in enumerate(LEVELS):
    m = ["SO_Lamell_IntWall"] * 6
    m[3] = "SO_Lamell_Floor"
    if i == 0:
        box((X0 + T_EXT, F - SLAB, zi0), (X1 - T_EXT, F, zi1), m, lod1=False)
    else:
        # lägenheter, hela djupet
        for s in (-1, 1):
            a, b = sorted((s * (XS + T_STAIR / 2), s * (L / 2 - T_EXT)))
            box((a, F - SLAB, zi0), (b, F, zi1), m, lod1=False)
        # trapphus: bara våningsplanet vid fronten (z0..-2.3)
        box((-XS + T_STAIR / 2, F - SLAB, zi0), (XS - T_STAIR / 2, F, -2.3), m, lod1=False)
top = ["SO_Lamell_IntWall"] * 6
top[3] = "SO_Lamell_Trim"
hx0, hx1 = SLAB_HOLE_X
hz0, hz1 = SLAB_HOLE_Z
# vindsbjälklaget innanför ytterväggarna (som gick till TOP: sidorna låg i fasadens plan och flimrade)
VX0, VX1, VZ0, VZ1 = X0 + T_EXT, X1 - T_EXT, Z0 + T_EXT, Z1 - T_EXT
box((VX0, TOP - SLAB, VZ0), (hx0, TOP, VZ1), top)
box((hx1, TOP - SLAB, VZ0), (VX1, TOP, VZ1), top)
box((hx0, TOP - SLAB, VZ0), (hx1, TOP, hz0), top)
box((hx0, TOP - SLAB, hz1), (hx1, TOP, VZ1), top)

# trappor: vilplan bak, två lopp per våning
SW0, SW1 = -XS + T_STAIR / 2, XS - T_STAIR / 2
ramps = []
STEP_N = 9
for i, F in enumerate(LEVELS[:-1]):
    mid = F + FH / 2
    box((SW0, mid - SLAB, 2.3), (SW1, mid, zi1), ["SO_Lamell_IntWall"] * 2 + ["SO_Lamell_IntWall", "SO_Lamell_Stair"] + ["SO_Lamell_IntWall"] * 2, lod1=False)
    for flight, (xa, xb, za, zb, ya) in enumerate(((SW0, -0.05, -2.3, 2.3, F), (0.05, SW1, 2.3, -2.3, mid))):
        run = (zb - za) / STEP_N
        rise = (FH / 2) / STEP_N
        for k in range(STEP_N):
            z_a, z_b = sorted((za + k * run, za + (k + 1) * run))
            box((xa, ya + k * rise - 0.03, z_a), (xb, ya + (k + 1) * rise, z_b),
                ["SO_Lamell_Stair"] * 6, lod1=False, col=False)
        ramps.append((xa, xb, za, zb, ya, ya + FH / 2))

# räcken (speltest 2026-12-21: "ledstång och inte-ramla-ned-räcke saknas")
rail_polys = []      # synliga + kollider


def prism(x0, x1, z0, z1, lo0, lo1, hi0, hi1):
    """Lutande skiva mellan x0..x1, z0..z1; underkant lo0->lo1 och överkant hi0->hi1 längs z."""
    P = [(x0, lo0, z0), (x1, lo0, z0), (x1, lo1, z1), (x0, lo1, z1),
         (x0, hi0, z0), (x1, hi0, z0), (x1, hi1, z1), (x0, hi1, z1)]
    q = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5), (0, 1, 5, 4), (3, 2, 6, 7)]
    return [[P[i] for i in f] for f in q]


rail_vis = []
# trapploppens undersida: slät putsad platta under stegen, 1 cm innanför stegens kant mot trappögat (ärende 53)
# Går 2 cm in i väggen och bjälklagen, så att inga ytor hamnar i samma plan.
STAIRP = []
for xa, xb, za, zb, ya, yb in ramps:
    e = 0.02 if zb > za else -0.02
    k = (yb - ya) / (zb - za) * e
    STAIRP += [(f, "SO_Lamell_IntWall") for f in prism(xa + (0.01 if xa > 0 else -0.02), xb - (0.01 if xb < 0 else -0.02), za - e, zb + e,
                                                       ya - k - 0.21, yb + k - 0.21, ya - k - 0.02, yb + k - 0.02)]
# Räcket står i trappögat (x -0.05..0.05), helt fritt från stegen (de slutar vid ±0.05): inga
# sammanfallande ytor (speltest 2026-12-21: den massiva skivan flimrade mot stegen).
# Synligt: lodräta balusterpinnar var 12 cm, en lutande underliggare och en handledare på 0.9 m.
# Kollider: en enkel lutande skiva i ögat (bara i UTM).
BAL = 0.02
for xa, xb, za, zb, ya, yb in ramps:
    dz = 0.01 if zb > za else -0.01          # 1 cm från vilplanens kanter (samma plan = flimmer)
    t = 0.01 / abs(zb - za)
    za, zb, ya, yb = za + dz, zb - dz, ya + (yb - ya) * t, yb - (yb - ya) * t
    bx = (-0.040, -0.020) if xb < 0 else (0.020, 0.040)
    wallx = (SW0 + 0.04, SW0 + 0.09) if xb < 0 else (SW1 - 0.09, SW1 - 0.04)     # 4 cm från väggen
    rail_polys.extend(prism(bx[0], bx[1], za, zb, ya - 0.1, yb - 0.1, ya + 0.95, yb + 0.95))
    rail_vis.extend(prism(bx[0] - 0.005, bx[1] + 0.005, za, zb, ya - 0.12, yb - 0.12, ya - 0.02, yb - 0.02))   # underliggare
    rail_vis.extend(prism(bx[0] - 0.015, bx[1] + 0.015, za, zb, ya + 0.90, yb + 0.90, ya + 0.95, yb + 0.95))   # handledare
    rail_vis.extend(prism(wallx[0], wallx[1], za, zb, ya + 0.86, yb + 0.86, ya + 0.91, yb + 0.91))           # ledstång vägg
    n = int(abs(zb - za) / 0.12)
    for k in range(1, n):
        z = za + (zb - za) * k / n
        yl = ya + (yb - ya) * k / n
        box((bx[0] + 0.0, yl - 0.02, z - BAL / 2), (bx[0] + BAL, yl + 0.90, z + BAL / 2),
            ["SO_Lamell_Rail"] * 6, lod1=False, col=False)
# översta planet: räcke mot trapphålet
Ft = LEVELS[-1]
rail_polys.extend(prism(SW0 + 0.02, -0.06, -2.28, -2.26, Ft, Ft, Ft + 1.0, Ft + 1.0))
for xx in [SW0 + 0.06 + i * 0.12 for i in range(int((-0.06 - SW0 - 0.06) / 0.12) + 1)]:
    box((xx, Ft + 0.005, -2.278), (xx + BAL, Ft + 0.945, -2.262), ["SO_Lamell_Rail"] * 6, lod1=False, col=False)
rail_vis.extend(prism(SW0 + 0.02, -0.06, -2.30, -2.24, Ft + 0.95, Ft + 0.95, Ft + 1.0, Ft + 1.0))

# entrétrappa (utvändigt plan framför entrén) och balkonger
# bottenvåningens balkongdörrar: uteplats i betong i golvhöjd + tre steg ned mot gården (speltest 2026-12-21)
for s_ in (-1, 1):
    a, b = sorted((s_ * 3.0, s_ * 5.4))
    box((a, -BURY, Z1), (b, F0, Z1 + 1.5), ["SO_Lamell_Plinth"] * 6)
    sa, sb = sorted((s_ * 3.5, s_ * 4.9))
    for k, h in enumerate((F0 - 0.15, F0 - 0.30)):
        box((sa, -BURY, Z1 + 1.5 + 0.3 * k), (sb, h, Z1 + 1.8 + 0.3 * k), ["SO_Lamell_Plinth"] * 6)
box((-1.4, -BURY, Z0 - 1.4), (1.4, F0, Z0), ["SO_Lamell_Plinth"] * 6)
for k, h in enumerate((F0 - 0.15, F0 - 0.30)):                                  # två steg ned till marken (ärende 53)
    box((-1.4, -BURY, Z0 - 1.72 - 0.32 * k), (1.4, h, Z0 - 1.4 - 0.32 * k), ["SO_Lamell_Plinth"] * 6)
for F in LEVELS[1:]:
    for s in (-1, 1):
        a, b = sorted((s * 3.0, s * 5.4))
        slabm = ["SO_Lamell_Trim"] * 6
        slabm[3] = "SO_Lamell_Floor"
        box((a, F - 0.2, Z1), (b, F, Z1 + 1.5), slabm)
        rail = ["SO_Lamell_Rail"] * 6
        box((a, F, Z1 + 1.44), (b, F + 1.0, Z1 + 1.5), rail)
        box((a, F, Z1), (a + 0.06, F + 1.0, Z1 + 1.44), rail)
        box((b - 0.06, F, Z1), (b, F + 1.0, Z1 + 1.44), rail)

# ---------------------------------------------------------------- mesh-byggare
SIDES = [  # (axel, tecken, hörn i ordning (utåtriktad normal))
    ("x", -1), ("x", 1), ("y", -1), ("y", 1), ("z", -1), ("z", 1)]
TILE = 2.0


def face_verts(mn, mx, side):
    ax, sg = SIDES[side]
    x0, y0, z0 = mn
    x1, y1, z1 = mx
    if ax == "x":
        x = x1 if sg > 0 else x0
        q = [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)]
    elif ax == "y":
        y = y1 if sg > 0 else y0
        q = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    else:
        z = z1 if sg > 0 else z0
        q = [(x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z)]
    return q


def uv_of(p, side):
    ax, _ = SIDES[side]
    x, y, z = p
    if ax == "x":
        return (z / TILE, y / TILE)
    if ax == "y":
        return (x / TILE, z / TILE)
    return (x / TILE, y / TILE)


def build_mesh(name, items, material_names, extra_polys=(), double=True):
    """items: (mn, mx, mats per sida). extra_polys: (lista av Enfusion-punkter, material)."""
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in material_names:
        me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    for mn, mx, mats in items:
        for side in range(6):
            q = face_verts(mn, mx, side)
            vs = [bm.verts.new(B(*p)) for p in q]
            f = bm.faces.new(vs)
            mname = mats if isinstance(mats, str) else mats[side]
            f.material_index = material_names.index(mname)
            for loop, p in zip(f.loops, q):
                loop[uvl].uv = uv_of(p, side)
            # Varje sida har egna hörn (ingen sluten ö), så recalc_face_normals kan inte veta
            # var utsidan är: vänd normalen bort från lådans mitt.
            f.normal_update()
            bc = Vector(B(*[(a + b) / 2 for a, b in zip(mn, mx)]))
            if f.normal.dot(f.calc_center_median() - bc) < 0:
                f.normal_flip()
    for pts, mname in extra_polys:
        for seq in ((pts, pts[::-1]) if double else (pts,)):
            vs = [bm.verts.new(B(*p)) for p in seq]
            f = bm.faces.new(vs)
            f.material_index = material_names.index(mname)
            s = -1 if mname == "SO_Lamell_Roof" and max(p[2] for p in pts) > 0.01 else 1      # norra takfallet: v pekar uppför taket även där (ärende 53)
            for loop, p in zip(f.loops, seq):
                loop[uvl].uv = (s * p[0] / TILE, (p[1] + s * p[2]) / TILE)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.validate()
    return ob


def roof_polys():
    """Sadeltak längs x, takfot med utsprång. Returnerar polygoner (Enfusion-punkter)."""
    xa, xb = X0 - OVERHANG, X1 + OVERHANG
    za, zb = Z0 - OVERHANG, Z1 + OVERHANG
    th = 0.25
    ye = TOP - (OVERHANG) * math.tan(PITCH)
    polys = []
    # två takfall (ovansida + undersida), gavelspetsar (fasad), takfotskanter
    def ys(z):       # södra takfallets höjd (ovansida) vid z
        return ye + (z - za) / (0 - za) * (RIDGE - ye)
    hx0, hx1 = ROOF_HOLE_X
    hz0, hz1 = ROOF_HOLE_Z
    for d, mat in ((0, "SO_Lamell_Roof"), (th, "SO_Lamell_Trim")):
        for (x0, x1, z0, z1) in ((xa, hx0, za, 0), (hx1, xb, za, 0), (hx0, hx1, za, hz0), (hx0, hx1, hz1, 0)):
            polys.append(([(x0, ys(z0) - d, z0), (x0, ys(z1) - d, z1), (x1, ys(z1) - d, z1), (x1, ys(z0) - d, z0)], mat))
    # luckans kanter
    for (x0, z0, x1, z1) in ((hx0, hz0, hx1, hz0), (hx0, hz1, hx1, hz1), (hx0, hz0, hx0, hz1), (hx1, hz0, hx1, hz1)):
        polys.append(([(x0, ys(z0), z0), (x1, ys(z1), z1), (x1, ys(z1) - th, z1), (x0, ys(z0) - th, z0)], "SO_Lamell_Trim"))
    polys.append(([(xb, ye, zb), (xb, RIDGE, 0), (xa, RIDGE, 0), (xa, ye, zb)], "SO_Lamell_Roof"))
    polys.append(([(xa, ye - th, zb), (xa, RIDGE - th, 0), (xb, RIDGE - th, 0), (xb, ye - th, zb)], "SO_Lamell_Trim"))
    polys.append(([(xa, ye - th, za), (xa, ye, za), (xb, ye, za), (xb, ye - th, za)], "SO_Lamell_Trim"))
    polys.append(([(xb, ye - th, zb), (xb, ye, zb), (xa, ye, zb), (xa, ye - th, zb)], "SO_Lamell_Trim"))
    for x, sgn in ((X0, -1), (X1, 1)):
        g = [(x, TOP, Z0), (x, TOP, Z1), (x, RIDGE - 0.05, 0)]
        polys.append((g if sgn > 0 else g[::-1], "SO_Lamell_Facade"))
        # vindskivor (gavelns takkant)
        xe = xa if sgn < 0 else xb
        for zz in (za, zb):
            p = [(xe, ye - th, zz), (xe, RIDGE - th, 0), (xe, RIDGE, 0), (xe, ye, zz)]
            if (zz > 0) == (sgn > 0):
                p = p[::-1]
            polys.append((p, "SO_Lamell_Trim"))
    return polys


def fix_normals(ob):
    """Vänd ytor vars normal pekar mot närmaste lådcentrum (robust för slutna lådor)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


# ---------------------------------------------------------------- scenen
bpy.ops.wm.read_factory_settings(use_empty=True)
for m in VIS + list(GM.values()) + list(PRT_MAT.values()):
    bpy.data.materials.new(m)

RAILP = [(f, "SO_Lamell_Rail") for f in rail_vis]


def coplanar_report(ob, tol=0.002):
    """Ytor med samma riktning i samma plan (±tol) som överlappar = flimmer (z-fighting)."""
    import collections
    me = ob.data
    groups = collections.defaultdict(list)
    for poly in me.polygons:
        n = poly.normal
        if poly.area < 1e-6:
            continue
        key = tuple(round(c, 3) for c in n)
        d = n.dot(poly.center)
        groups[key].append((d, poly))
    hits = []
    for key, items in groups.items():
        items.sort(key=lambda t: t[0])
        for i, (d, a) in enumerate(items):
            va = [me.vertices[v].co for v in a.vertices]
            amin = [min(v[k] for v in va) for k in range(3)]
            amax = [max(v[k] for v in va) for k in range(3)]
            for d2, b in items[i + 1:]:
                if d2 - d > tol:
                    break
                vb = [me.vertices[v].co for v in b.vertices]
                bmin = [min(v[k] for v in vb) for k in range(3)]
                bmax = [max(v[k] for v in vb) for k in range(3)]
                ov = [min(amax[k], bmax[k]) - max(amin[k], bmin[k]) for k in range(3)]
                ax = max(range(3), key=lambda k: abs(a.normal[k]))      # planets normalaxel räknas inte
                if all(ov[k] > 0.005 for k in range(3) if k != ax):
                    hits.append((me.materials[a.material_index].name, me.materials[b.material_index].name,
                                 tuple(round(x, 2) for x in a.center)))
    return hits

# ---------------------------------------------------------------- takdetaljer (speltest 2026-12-21)
# Taklucka: uppstående karm runt hålet och ett lock som står uppställt ca 100 grader, gångjärn i
# överkanten (lock ej öppningsbart i denna omgång). Skorstenar (putsade ventilationsstockar) på nocken
# och ventilationsrör på norra takfallet ovanför kök och badrum. Allt med kollider.
_za_r, _zb_r = Z0 - OVERHANG, Z1 + OVERHANG
_ye_r = TOP - OVERHANG * math.tan(PITCH)
def ys_s(z):
    return _ye_r + (z - _za_r) / (0 - _za_r) * (RIDGE - _ye_r)
def ys_n(z):
    return _ye_r + (_zb_r - z) / _zb_r * (RIDGE - _ye_r)
def hexa(P):
    q = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5), (0, 1, 5, 4), (3, 2, 6, 7)]
    return [[P[i] for i in f] for f in q]
def vbox(x0, x1, z0, z1, y0, y1):
    return hexa([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1),
                 (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)])
ROOFX = []          # (polygon, material) synliga i alla LOD:er
_hx0, _hx1 = ROOF_HOLE_X
_hz0, _hz1 = ROOF_HOLE_Z
CU, CW = 0.18, 0.05      # karmens höjd över taket, tjocklek
# karm: sidorna följer takfallet, ändarna lodräta (1 cm utanför hålets kanter: inga ytor i samma plan)
for xa_, xb_ in ((_hx0 - 0.01 - CW, _hx0 - 0.01), (_hx1 + 0.01, _hx1 + 0.01 + CW)):
    za_, zb_ = _hz0 - 0.01 - CW, _hz1 + 0.01 + CW
    ROOFX += [(f, "SO_Lamell_Rail") for f in prism(xa_, xb_, za_, zb_, ys_s(za_) - 0.12, ys_s(zb_) - 0.12,
                                                   ys_s(za_) + CU, ys_s(zb_) + CU)]
for za_, zb_ in ((_hz0 - 0.005 - CW, _hz0 - 0.01), (_hz1 + 0.01, _hz1 + 0.005 + CW)):
    ROOFX += [(f, "SO_Lamell_Rail") for f in prism(_hx0 - 0.055, _hx1 + 0.055, za_, zb_, ys_s(za_) - 0.13,
                                                   ys_s(zb_) - 0.13, ys_s(za_) + CU - 0.01, ys_s(zb_) + CU - 0.01)]
# lock: gångjärn vid övre karmen, 100 grader upp från stängt läge
_c = (-math.sin(PITCH), -math.cos(PITCH))          # (y, z) nedför takfallet
_n = (math.cos(PITCH), -math.sin(PITCH))           # takets normal
_a = math.radians(100)
_v = (_c[0] * math.cos(_a) + _n[0] * math.sin(_a), _c[1] * math.cos(_a) + _n[1] * math.sin(_a))
_w = (_n[0] * math.cos(_a) - _c[0] * math.sin(_a), _n[1] * math.cos(_a) - _c[1] * math.sin(_a))
_HL = (_hz1 - _hz0) + 2 * (0.01 + CW)               # lockets längd
_hy, _hzz = ys_s(_hz1 + 0.01 + CW) + CU + 0.01, _hz1 + 0.01 + CW + 0.01
_LP = []
for k, (dl, dt) in enumerate(((0, 0), (0, 0), (_HL, 0), (_HL, 0), (0, 0.04), (0, 0.04), (_HL, 0.04), (_HL, 0.04))):
    x = (_hx0 - 0.07) if k in (0, 3, 4, 7) else (_hx1 + 0.07)
    _LP.append((x, _hy + _v[0] * dl + _w[0] * dt, _hzz + _v[1] * dl + _w[1] * dt))
_LP = [_LP[0], _LP[1], _LP[2], _LP[3], _LP[4], _LP[5], _LP[6], _LP[7]]
_LP = [_LP[0], _LP[1], _LP[2], _LP[3], _LP[4], _LP[5], _LP[6], _LP[7]]
ROOFX += [(f, "SO_Lamell_Rail") for f in hexa([_LP[0], _LP[1], _LP[2], _LP[3], _LP[4], _LP[5], _LP[6], _LP[7]])]
# handtag på båda sidor av locket och en upphöjd kant (plåtprofil) runt locket på utsidan
def _lidpt(x, dl, dt):
    return (x, _hy + _v[0] * dl + _w[0] * dt, _hzz + _v[1] * dl + _w[1] * dt)
def _lidbox(xa, xb, la, lb, ta, tb):
    return hexa([_lidpt(xa, la, ta), _lidpt(xb, la, ta), _lidpt(xb, lb, ta), _lidpt(xa, lb, ta),
                 _lidpt(xa, la, tb), _lidpt(xb, la, tb), _lidpt(xb, lb, tb), _lidpt(xa, lb, tb)])
_lx0, _lx1 = _hx0 - 0.07, _hx1 + 0.07
for sgn, t0 in ((1, 0.04), (-1, 0.0)):                      # utsida (+w) och insida (-w)
    tt = lambda d: t0 + sgn * d
    m_ = _HL * 0.72
    for px in ((_lx0 + _lx1) / 2 - 0.16, (_lx0 + _lx1) / 2 + 0.13):   # två fästen
        ROOFX += [(f, "SO_Lamell_Rail") for f in _lidbox(px, px + 0.03, m_ - 0.015, m_ + 0.015,
                                                         *sorted((tt(-0.005), tt(0.06))))]
    ROOFX += [(f, "SO_Lamell_Rail") for f in _lidbox((_lx0 + _lx1) / 2 - 0.19, (_lx0 + _lx1) / 2 + 0.19,
                                                     m_ - 0.012, m_ + 0.012, *sorted((tt(0.055), tt(0.08))))]
# kantprofil på utsidan (2 cm hög, 3 cm bred), hörnen förskjutna så att inga ytor delar plan
for xa_, xb_, la_, lb_ in ((_lx0 + 0.005, _lx0 + 0.035, 0.005, _HL - 0.005), (_lx1 - 0.035, _lx1 - 0.005, 0.005, _HL - 0.005),
                           (_lx0 + 0.04, _lx1 - 0.04, _HL - 0.035, _HL - 0.008), (_lx0 + 0.04, _lx1 - 0.04, 0.008, 0.035)):
    ROOFX += [(f, "SO_Lamell_Rail") for f in _lidbox(xa_, xb_, la_, lb_, 0.035, 0.06)]
if VANILLA_HATCH:
    ROOFX = []          # fyrens lucka har egen karm och lock
# skorstenar: putsade stockar på nocken, plåthuv med distanser
CHIM = []
for cx in (-4.0, 4.0):
    x0_, x1_, z0_, z1_ = cx - 0.45, cx + 0.45, -0.32, 0.32
    top_ = RIDGE + 0.95
    CHIM += [(f, "SO_Lamell_Trim") for f in vbox(x0_, x1_, z0_, z1_, TOP + 0.02, top_)]
    for dx in (0.03, 0.75):
        for dz in (0.03, 0.53):
            CHIM += [(f, "SO_Lamell_Rail") for f in vbox(x0_ + dx, x0_ + dx + 0.12, z0_ + dz, z0_ + dz + 0.08, top_ - 0.01, top_ + 0.19)]
    CHIM += [(f, "SO_Lamell_Rail") for f in vbox(x0_ - 0.08, x1_ + 0.08, z0_ - 0.08, z1_ + 0.08, top_ + 0.18, top_ + 0.23)]
# ventilationsrör (kök och badrum) på norra takfallet
for vx, vz in ((-6.4, 2.2), (6.4, 2.2), (-2.6, 2.6), (2.6, 2.6), (-9.6, 1.6), (9.6, 1.6)):
    yb_ = ys_n(vz + 0.08) - 0.3
    ROOFX += [(f, "SO_Lamell_Rail") for f in vbox(vx - 0.08, vx + 0.08, vz - 0.08, vz + 0.08, yb_, ys_n(vz) + 0.7)]
    ROOFX += [(f, "SO_Lamell_Rail") for f in vbox(vx - 0.13, vx + 0.13, vz - 0.13, vz + 0.13, ys_n(vz) + 0.69, ys_n(vz) + 0.76)]
ROOFX += CHIM
roof_extra_col = [(pts, GM["metal"]) for pts, _ in ROOFX]
print("TAKDETALJER", len(ROOFX) // 6, "lådor; lock topp y", round(max(p[1] for p in _LP), 2))

lod0 = build_mesh("Lamell_LOD0", boxes_lod0, VIS, roof_polys() + STAIRP + RAILP + ROOFX)
_hits = coplanar_report(lod0)
import collections as _c
print("COPLANAR", len(_hits), dict(_c.Counter((a, b) for a, b, _ in _hits)))
for _h in _hits[:80]:
    print("  CP", _h)
# Fönster och dörrar i fjärr-LOD:erna (speltest 2026-12-21: fasaden blev en tom gul låda på avstånd när
# barnfönstren försvann). LOD1 har hål i väggarna: en mörk ruta mitt i väggen bakom barnfönstret, 2 cm
# in i väggen runt om. LOD2 är ett skal: vit karm 1-2 cm utanför fasaden och mörk ruta 2-3 cm utanför.
DARK = ["SO_Lamell_Rail"] * 6
WHITE = ["SO_Lamell_Trim"] * 6
PANE = ["SO_Lamell_Pane"] * 6
DOORL = ["SO_Lamell_DoorLod"] * 6
far1, far2 = [], []
for o in openings:
    if o["kind"] not in ("window", "door_ext") or o["wall"] not in ("front", "back", "left", "right"):
        continue
    ax = 2 if o["wall"] in ("front", "back") else 0            # väggens normalaxel
    c = o["z"] if ax == 2 else o["x"]
    out = -1 if (c < 0) else 1                                 # utåt från huset
    u = o["x"] if ax == 2 else o["z"]
    u0, u1, v0, v1 = u - o["w"] / 2, u + o["w"] / 2, o["y"], o["y"] + o["h"]
    def bx(ua, ub, va, vb, na, nb, m, lst):
        mn = [0, va, 0]; mx = [0, vb, 0]
        mn[2 - ax], mx[2 - ax] = ua, ub
        mn[ax], mx[ax] = min(na, nb), max(na, nb)
        lst.append((tuple(mn), tuple(mx), m))
    inner = c - out * (T_EXT / 2 - 0.08)                       # 8 cm innanför innerytan... mitt i väggen
    # (vanilla-glaset är genomskinligt och blev grått över den mörka ytan, speltest 2026-12-21: nu en
    # ogenomskinlig mörk ruta som vanilla-fönstrens fjärrmaterial, och dörrblad i brunt)
    leaf = PANE if o["kind"] == "window" else DOORL
    bx(u0 - 0.02, u1 + 0.02, v0 - 0.02, v1 + 0.02, inner, inner + out * 0.01, leaf, far1)
    face = c + out * T_EXT / 2                                 # fasadens yta
    bx(u0 - 0.08, u1 + 0.08, v0 - 0.08, v1 + 0.08, face + out * 0.01, face + out * 0.02, WHITE, far2)
    bx(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - (0.06 if o["kind"] == "window" else 0.0),
       face + out * 0.02, face + out * 0.03, leaf, far2)
# LOD1 = som LOD0 men utan trappräckets pinnar: riktiga hål och interiör, så att man ser in genom
# fönstren även på avstånd (ägaren 2026-12-21: "se igenom fönsterrutor ... precis som på de andra husen").
# De mörka rutorna (far1) används inte längre; LOD2 (mycket långt bort) behåller karm + mörk ruta.
lod1 = build_mesh("Lamell_LOD1", boxes_lod0, VIS, roof_polys() + STAIRP + ROOFX)
shell = [((X0, -BURY, Z0), (X1, F0, Z1), ["SO_Lamell_Plinth"] * 6),
         ((X0, F0, Z0), (X1, TOP, Z1), ["SO_Lamell_Facade"] * 6)]
# balkongplattor syns också på avstånd
shell += [b for b in boxes_lod1 if b[0][2] >= Z1 - 1e-6 or b[1][2] <= Z0 + 1e-6]
# ROTORSAK (ägaren 5:e gången 2026-12-21, "glasytorna går inte att se igenom"): LOD2 var ett massivt skal
# med mörka rutor UTANPÅ fasaden. Fönstren är barn-prefabs som sitter i väggens hål; i LOD2 fanns inga hål,
# så glaset låg inbäddat i skalet och täcktes av rutan. Nu har LOD2 samma väggar med hål som LOD0 och inga
# rutor: vanilla-fönstren (barnen, med eget glas och egna LOD:er) syns på alla avstånd, som på vanilla-husen.
lod2 = build_mesh("Lamell_LOD2", boxes_lod0, VIS, roof_polys() + STAIRP + CHIM)
# Kontroll: ingen yta i någon LOD får ligga i ett fönster- eller dörrhål (då döljs barnfönstrets glas).
def _blocked(lst):
    n = 0
    for o in openings:
        if o["kind"] not in ("window", "door_ext") or o["wall"] not in ("front", "back", "left", "right"):
            continue
        ax = 2 if o["wall"] in ("front", "back") else 0
        c = o["z"] if ax == 2 else o["x"]
        u = o["x"] if ax == 2 else o["z"]
        lo = [0, o["y"] + 0.05, 0]; hi = [0, o["y"] + o["h"] - 0.05, 0]
        lo[2 - ax], hi[2 - ax] = u - o["w"] / 2 + 0.05, u + o["w"] / 2 - 0.05
        lo[ax], hi[ax] = c - T_EXT / 2 - 0.05, c + T_EXT / 2 + 0.05
        for mn, mx, *_ in lst:
            if all(mn[k] < hi[k] and mx[k] > lo[k] for k in range(3)):
                n += 1
                break
    return n
print("HAL_BLOCKERADE LOD0", _blocked(boxes_lod0), "LOD2", _blocked(boxes_lod0), "GAMLA_LOD2", _blocked(shell + far2))
print("FARLOD", len(far1), len(far2), "COPLANAR LOD1", len(coplanar_report(lod1)), "LOD2", len(coplanar_report(lod2)))

# kollider: alla fasta lådor + trappramper + tak som prisma
col_items = [(mn, mx, GM[c]) for mn, mx, c in boxes_col]
ramp_polys = []
for xa, xb, za, zb, ya, yb in ramps:
    t = 0.21
    p = [(xa, ya, za), (xb, ya, za), (xb, yb, zb), (xa, yb, zb)]
    if zb < za:
        p = p[::-1]
    ramp_polys.append((p, GM["concrete"]))
    q = [(xa, ya - t, za), (xa, yb - t, zb), (xb, yb - t, zb), (xb, ya - t, za)]
    if zb < za:
        q = q[::-1]
    ramp_polys.append((q, GM["concrete"]))
roof_col = [(pts, GM["roof"]) for pts, _ in roof_polys()]
colmats = list(GM.values())
rail_col = [(f, GM["metal"]) for f in rail_polys]
utm = build_mesh("UTM_Lamell", col_items, colmats, ramp_polys + roof_col + rail_col + roof_extra_col)
utm["usage"] = "Building"
fire = build_mesh("UTM_Lamell_FireGeo", col_items, colmats, roof_col)
fire["usage"] = "FireGeo"

# BOXVOL: en per lägenhet och våning + trapphuset
vols = []
for i, F in enumerate(LEVELS):
    for s in (-1, 1):
        a, b = sorted((s * (XS + T_STAIR / 2), s * (L / 2 - T_EXT)))
        vols.append(((a, F, zi0), (b, F + FH - SLAB, zi1)))
vols.append(((SW0, F0, zi0), (SW1, TOP - SLAB, zi1)))
for n, (mn, mx) in enumerate(vols, 1):
    ob = build_mesh(f"BOXVOL_{n:02d}", [(mn, mx, "SO_Lamell_IntWall")], ["SO_Lamell_IntWall"])
    ob.data.materials.clear()

# portaler och sockets
for n, o in enumerate(openings, 1):
    x, y, z, w, h = o["x"], o["y"], o["z"], o["w"], o["h"]
    if o["wall"] in ("front", "back"):
        pts = [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y + h, z), (x - w / 2, y + h, z)]
    else:
        pts = [(x, y, z - w / 2), (x, y, z + w / 2), (x, y + h, z + w / 2), (x, y + h, z - w / 2)]
    mat = PRT_MAT[o["kind"]]
    build_mesh(f"PRT_{n:02d}", [], [mat], [(pts, mat)], double=False)
    kind = "win_130x142" if o["kind"] == "window" else o["kind"]
    sname = f"socket_{kind}_{n:02d}"
    o["socket"] = sname
    e = bpy.data.objects.new(sname, None)
    bpy.context.scene.collection.objects.link(e)
    cy = y + h / 2 if o["kind"] == "window" else y
    e.location = B(x, cy, z)
    # Enfusion-yaw (kompassriktning för lokal +Z) -> rotation kring Blenders Z
    e.rotation_euler = (math.radians(90), 0, math.radians(-o["yaw"]))

# BOXVOL_* gav "Build failed" i Workbench (mätt 2026-12-21, bisektion); sockets behövs inte eftersom
# prefaben placerar fönster/dörrar från JSON. Exportera bara LOD, kolliders och portaler.
for ob in bpy.context.scene.objects:
    ob.select_set(ob.name.startswith(("Lamell_", "UTM_", "PRT_")))
import os as _os, sys as _sys; _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "riktning")); import riktning  # noqa: E401,E702
riktning.vrid_scen(OUT_FBX)                          # framsidan mot +Z (pilen), se tools/riktning/riktning.py
bpy.ops.export_scene.fbx(filepath=OUT_FBX, use_selection=True, object_types={"MESH", "EMPTY"},
                         use_custom_props=True, add_leaf_bones=False, bake_anim=False,
                         apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")

_ye = TOP - OVERHANG * math.tan(PITCH)
_za = Z0 - OVERHANG
roof_access = {"ladder_x": LADDER_X, "wall_z": Z0 + T_EXT, "floor": LEVELS[-1], "pitch": math.degrees(PITCH),
               "hole_x": ROOF_HOLE_X, "hole_z": ROOF_HOLE_Z, "vanilla_hatch": VANILLA_HATCH, "slab_top": TOP,
               "roof_y_at": [_ye, _za, RIDGE]}
info = {"L": L, "D": D, "levels": LEVELS, "top": TOP, "ridge": RIDGE, "openings": openings, "roof_access": roof_access,
        "vols": vols, "counts": {"lod0_boxes": len(boxes_lod0), "lod1_boxes": len(boxes_lod1),
                                  "col_boxes": len(boxes_col), "portals": len(openings)}}
for ob in bpy.context.scene.objects:
    if ob.type == "MESH":
        info.setdefault("tris", {})[ob.name] = sum(len(p.vertices) - 2 for p in ob.data.polygons)
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(info, f, indent=1)
print("LAMELL OK", OUT_FBX, info["counts"], info.get("tris", {}).get("Lamell_LOD0"))

# ---------------------------------------------------------------- felsökning: delmängder
if len(argv) > 2 and argv[2] == "--variants":
    import os
    vdir = os.path.dirname(OUT_FBX)
    groups = {
        "vA_lod0": lambda o: o.name == "Lamell_LOD0",
        "vB_lods_utm": lambda o: o.name.startswith("Lamell_") or o.name.startswith("UTM_"),
        "vC_plus_prt": lambda o: o.name.startswith(("Lamell_", "UTM_", "PRT_")),
        "vD_plus_boxvol": lambda o: o.name.startswith(("Lamell_", "UTM_", "BOXVOL_")),
        "vE_plus_socket": lambda o: o.name.startswith(("Lamell_", "UTM_", "socket_")),
    }
    for gname, pred in groups.items():
        for o in bpy.context.scene.objects:
            o.select_set(pred(o))
        import os as _os, sys as _sys; _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "riktning")); import riktning  # noqa: E401,E702
        riktning.vrid_scen(os.path.join(vdir, f"SO_Dbg_{gname}.fbx"))                          # framsidan mot +Z (pilen), se tools/riktning/riktning.py
        bpy.ops.export_scene.fbx(filepath=os.path.join(vdir, f"SO_Dbg_{gname}.fbx"), use_selection=True,
                                 object_types={"MESH", "EMPTY"}, use_custom_props=True, add_leaf_bones=False,
                                 bake_anim=False, global_scale=1.0, mesh_smooth_type="FACE")
    print("VARIANTS OK")

# ================================================================ RUIN (2026-12-22)
# Körs bara med:  -- <hus.fbx> <hus.json> --ruin <ruin.fbx> <ruin.json>
# Ruinen byggs av SAMMA lådor som huset (samma hål, samma material), avklippta mot en rasprofil:
# trapphuskärnan står kvar längst upp (2:a våningen), västra flygeln står till 1:a våningen,
# östra flygeln är mest raserad, taket och de flesta bjälklagen är borta. Några bjälklagsbitar
# ligger lutade i rasmassorna. Vanilla-rasmassor (DebrisPile_*) läggs som barn i prefaben
# (gen_prototyp_b.py). Allt ligger inom husets kontur, eftersom ruinen syns medan huset sjunker.
if len(argv) > 4 and argv[2] == "--ruin":
    import random, re as _re, pathlib as _pl
    RUIN_FBX, RUIN_JSON = argv[3], argv[4]
    rnd = random.Random(20261222)
    # Befintliga emat-resurser: materialnamn med _<GUID> kopplas av Workbench, inga nya emat skapas.
    _xm = (_pl.Path(__file__).resolve().parents[2] / "mod" / "SkandinaviskaObjekt" / "Assets" / "Structures" /
           "Houses" / "Nordic" / "Lamellhus" / "SO_Lamellhus_3van.xob.meta").read_text(encoding="utf-8")
    EM = {m[1]: f"{m[1]}_{m[0]}" for m in
          _re.findall(r'AssignedMaterial "\{([0-9A-F]{16})\}[^"]*/(SO_Lamell_\w+)\.emat"', _xm)}
    assert all(k in EM for k in ("SO_Lamell_Facade", "SO_Lamell_Plinth", "SO_Lamell_IntWall",
                                  "SO_Lamell_Floor", "SO_Lamell_Stair", "SO_Lamell_Trim")), EM

    def H(x, z):
        """Hur högt (y) väggar står kvar vid (x, z)."""
        if abs(x) < 2.6:                                   # trapphuskärnan
            h = LEVELS[1] + FH * 0.75
        elif x < 0:                                        # västra flygeln
            h = LEVELS[1] + 0.4 + 1.6 * (1 - (abs(x) - 2.6) / (L / 2 - 2.6))
        else:                                              # östra flygeln, mest raserad
            h = F0 + 2.4 - 1.4 * (x - 2.6) / (L / 2 - 2.6)
        if z < Z0 + 1.0:                                   # framfasaden föll utåt först
            h -= 0.5
        return h

    SEG = 0.7
    cuts = {}

    def seg_h(key):
        if key not in cuts:
            cuts[key] = rnd.uniform(-0.55, 0.35)
        return cuts[key]

    def ruin_boxes(src):
        out = []
        for mn, mx, mats in src:
            dx, dy, dz = (mx[k] - mn[k] for k in range(3))
            if dy < 0.5 and max(dx, dz) > 0.4:            # bjälklag/plattor: rutor om ~1.6 m
                nx, nz = max(1, round(dx / 1.6)), max(1, round(dz / 1.6))
                for i in range(nx):
                    for j in range(nz):
                        a = (mn[0] + dx * i / nx, mn[1], mn[2] + dz * j / nz)
                        b = (mn[0] + dx * (i + 1) / nx, mx[1], mn[2] + dz * (j + 1) / nz)
                        cx, cz = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2
                        keep = b[1] <= F0 + 0.01 or b[1] + 0.3 <= H(cx, cz) + seg_h(("s", round(cx, 1), round(cz, 1))) * 0.6
                        if keep:
                            out.append((a, b, mats))
                continue
            # väggar och annat högt: delas längs längsta horisontella axeln, toppen klipps per bit
            ax = 0 if dx >= dz else 2
            n = max(1, round((dx if ax == 0 else dz) / SEG))
            for i in range(n):
                a, b = list(mn), list(mx)
                a[ax] = mn[ax] + (mx[ax] - mn[ax]) * i / n
                b[ax] = mn[ax] + (mx[ax] - mn[ax]) * (i + 1) / n
                cx, cz = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2
                top = min(b[1], H(cx, cz) + seg_h((math.floor(cx / SEG), math.floor(cz / SEG))))
                if top - a[1] < 0.12:
                    continue
                b[1] = top
                out.append((tuple(a), tuple(b), mats))
        # Inga svävande bitar: en väggbit ovanför bottenvåningen behålls bara om något bär den
        # (en annan bit eller ett bjälklag vars ovansida når dess underkant, med överlapp i x och z).
        while True:
            keep = []
            for bx_ in out:
                mn, mx, _ = bx_
                if mn[1] <= F0 + 0.05:
                    keep.append(bx_)
                    continue
                ok = any(o is not bx_ and abs(o[1][1] - mn[1]) < 0.03 and o[0][1] < mn[1] - 0.01 and
                         o[0][0] < mx[0] - 0.01 and o[1][0] > mn[0] + 0.01 and o[0][2] < mx[2] - 0.01 and o[1][2] > mn[2] + 0.01
                         for o in out)
                if ok:
                    keep.append(bx_)
            if len(keep) == len(out):
                return out
            out = keep

    def tilted(c, size, yaw, tilt, mat):
        """Lutad låda (bjälklagsbit): c = mittpunkt, size = (l, t, w), yaw/tilt i grader."""
        l, t, w = size
        cy_, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        ct, st = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        def P(u, v, s):          # u längs, v tjocklek, s bredd; lutning kring bredd-axeln
            u2, v2 = u * ct - v * st, u * st + v * ct
            return (c[0] + u2 * cy_ - s * sy_, c[1] + v2, c[2] + u2 * sy_ + s * cy_)
        cs = [[[P(u, v, s) for s in (-w / 2, w / 2)] for v in (-t / 2, t / 2)] for u in (-l / 2, l / 2)]
        q = lambda a, b, c_, d: [a, b, c_, d]
        f = [q(cs[0][0][0], cs[1][0][0], cs[1][1][0], cs[0][1][0]), q(cs[0][0][1], cs[0][1][1], cs[1][1][1], cs[1][0][1]),
             q(cs[0][0][0], cs[0][1][0], cs[0][1][1], cs[0][0][1]), q(cs[1][0][0], cs[1][0][1], cs[1][1][1], cs[1][1][0]),
             q(cs[0][0][0], cs[0][0][1], cs[1][0][1], cs[1][0][0]), q(cs[0][1][0], cs[1][1][0], cs[1][1][1], cs[0][1][1])]
        return [(p, mat) for p in f]

    # Lutade bjälklagsbitar: ena kanten på golvet, andra mot en kvarstående vägg (inom konturen).
    CHUNKS = [((7.5, 1.6, -1.0), (3.2, SLAB, 2.4), 0, 28), ((9.5, 1.3, 2.4), (2.6, SLAB, 2.0), 180, 24),
              ((4.6, 1.1, 2.8), (2.2, SLAB, 1.8), 90, 20), ((-8.8, 2.1, 2.2), (2.8, SLAB, 2.2), 180, 32),
              ((-5.2, 1.4, -2.0), (2.4, SLAB, 1.6), 0, 22), ((10.5, 1.0, -2.6), (1.8, SLAB, 1.5), 90, 18)]
    chunk_polys = []
    for c, sz, yw, tl in CHUNKS:
        chunk_polys += tilted(c, sz, yw, tl, EM["SO_Lamell_IntWall"])
    chunk_col = [(p, GM["concrete"]) for p, _ in chunk_polys]

    # Alla husobjekt bort ur valet; ruinens egna objekt byggs med GUID-materialnamnen.
    remap = lambda items: [(mn, mx, [EM.get(m, m) for m in mats] if not isinstance(mats, str) else EM.get(mats, mats))
                           for mn, mx, mats in items]
    r0 = remap(ruin_boxes(boxes_lod0))
    RVIS = sorted({m for *_, ms in r0 for m in (ms if not isinstance(ms, str) else [ms])} | {EM["SO_Lamell_IntWall"]})
    for m in RVIS:
        bpy.data.materials.get(m) or bpy.data.materials.new(m)
    rl0 = build_mesh("LamellRuin_LOD0", r0, RVIS, chunk_polys)
    rl1 = build_mesh("LamellRuin_LOD1", r0, RVIS)
    rc = [(mn, mx, GM[c]) for mn, mx, c in ruin_boxes([(a, b, c) for a, b, c in boxes_col])]
    rutm = build_mesh("UTM_LamellRuin", rc, colmats, chunk_col)
    rutm["usage"] = "Building"
    rfire = build_mesh("UTM_LamellRuin_FireGeo", rc, colmats, chunk_col)
    rfire["usage"] = "FireGeo"
    cp = coplanar_report(rl0)
    import collections as _c
    print("RUIN COPLANAR", len(cp), dict(_c.Counter((a, b) for a, b, _ in cp)))
    bb = [min(p[k] for mn, mx, _ in r0 for p in (mn, mx)) for k in range(3)], \
         [max(p[k] for mn, mx, _ in r0 for p in (mn, mx)) for k in range(3)]
    inside = bb[0][0] >= X0 - 0.01 and bb[1][0] <= X1 + 0.01 and bb[1][1] <= TOP + 0.01
    print("RUIN BOUNDS", [round(v, 2) for v in bb[0]], [round(v, 2) for v in bb[1]], "INOM HUSET" if inside else "UTANFÖR!")
    for ob in bpy.context.scene.objects:
        ob.select_set(ob.name.startswith(("LamellRuin_", "UTM_LamellRuin")))
    import os as _os, sys as _sys; _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "riktning")); import riktning  # noqa: E401,E702
    riktning.vrid_scen(RUIN_FBX)                          # framsidan mot +Z (pilen), se tools/riktning/riktning.py
    bpy.ops.export_scene.fbx(filepath=RUIN_FBX, use_selection=True, object_types={"MESH"},
                             use_custom_props=True, add_leaf_bones=False, bake_anim=False,
                             apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")
    # Där rasmassor ska ligga: de mest raserade delarna (låg H), på bottenvåningens golv.
    piles = []
    for x in (-10.5, -6.5, -3.5, 3.6, 6.2, 8.8, 10.6):
        for z in (-2.6, 2.2):
            piles.append({"x": x, "z": z, "h": round(H(x, z), 2)})
    with open(RUIN_JSON, "w", encoding="utf-8") as f:
        json.dump({"floor": F0, "L": L, "D": D, "piles": piles, "boxes": len(r0),
                   "tris": {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons)
                            for o in (rl0, rl1, rutm, rfire)}}, f, indent=1)
    print("RUIN OK", RUIN_FBX, len(r0), "lådor")
