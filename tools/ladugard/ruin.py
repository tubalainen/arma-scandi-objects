"""Ladugårdens ruin. Körs av ladugard.py (exec i samma namnrymd, efter husets export) -> SO_Ladugard_01_Ruin.fbx.

Grund, golv och ramper står kvar, den murade fähusdelen som trappade murrester, panelväggarna som taggiga stumpar.
Sex takfall har rasat inåt och lutar mot långväggarna; emellan ligger bindbjälkar, brädor, puts och tegel i högar.
Samma material som huset; smutsatlasen återanvänds genom att varje ruinyta lånar en husytas ruta (src).
"""
import random

from mathutils import Euler

rnd = random.Random(1911)
RP, RC = [], []                                            # (P, M[6], lod, src), (P, gamemat)
big = {}                                                   # material -> största husyta att låna smuts från
for key, m, t, _, pts in face_list():
    f = frame(pts)
    ar = (f[4] - f[3]) * (f[6] - f[5])
    if ar > big.get(m, (0,))[0]:
        big[m] = (ar, key)


def rx8(P, M, lod=2, col=None, src=None):
    RP.append((P, [M] * 6 if isinstance(M, str) else M, lod, src))
    if col:
        RC.append((P, GM[col]))


def cuboid(mid, d, e, M, lod, col=None):
    e = Euler(e, "XYZ").to_matrix()
    rx8([tuple(Vector(mid) + e @ Vector((sx * d[0] / 2, sy * d[1] / 2, sz * d[2] / 2))) for sy in (-1, 1)
         for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], M, lod, col)


SLABS = [(-10.6, -1, 4.2), (-4.9, 1, 5.0), (-1.2, -1, 4.4), (4.6, 1, 3.2), (6.4, -1, 3.0), (11.2, 1, 2.8)]   # mitt x, sida, bredd
TILT, SLEN = math.radians(27), 3.5


def cap(x, z):
    """Högsta tillåtna murkrön under ett nedrasat takfall."""
    return min([1.25 for cx, s, w in SLABS if abs(x - cx) < w / 2 + 0.3 and z * s > 4.6] + [99])


for i, (P, M, l, t) in enumerate(parts):
    lo, hi = aabb(P)
    if t == "ramp" or (t in ("golv", "vagg") and hi[1] <= F0 + 1e-6) or (t == "bas" and hi[1] < F0 + 0.1):
        rx8(P, M, 2, "concrete", i)
        continue
    if t != "vagg" or lo[1] > F0 + 2.0:
        continue
    a = 0 if hi[0] - lo[0] > hi[2] - lo[2] else 2
    brick = M[0] == PLASTER or (M[4] == PLASTER and M[5] == PLASTER)
    if not brick:
        M = [RAW if m == TRIM else m for m in M]           # avbrutna plankor: rått trä i brottet
    n = max(1, round((hi[a] - lo[a]) / (0.5 if brick else 0.28)))
    for k in range(n):
        u0, u1 = lo[a] + (hi[a] - lo[a]) * k / n, lo[a] + (hi[a] - lo[a]) * (k + 1) / n
        um = (u0 + u1) / 2
        b0, b1 = list(lo), list(hi)
        b0[a], b1[a] = u0, u1
        x, z = (um, (lo[2] + hi[2]) / 2) if a == 0 else ((lo[0] + hi[0]) / 2, um)
        corner = min(abs(x - X0), abs(x - X1)) if a == 0 else min(abs(z - Z0), abs(z - Z1))
        if brick:
            y = 1.15 + 1.5 * math.exp(-corner / 1.6) + 0.45 * math.sin(um * 1.3 + a) + rnd.uniform(-0.15, 0.15)
        else:
            y = 0.35 + 1.0 * math.exp(-corner / 1.2) + 0.3 * math.sin(um * 2.1 + z) + rnd.uniform(-0.25, 0.35)
        top = min(F0 + max(0.1, y), hi[1], cap(x, z))
        if top > lo[1] + 0.05:
            b1[1] = top
            rx8([(b0[0], b0[1], b0[2]), (b1[0], b0[1], b0[2]), (b1[0], b0[1], b1[2]), (b0[0], b0[1], b1[2]),
                 (b0[0], b1[1], b0[2]), (b1[0], b1[1], b0[2]), (b1[0], b1[1], b1[2]), (b0[0], b1[1], b1[2])], M, 2,
                "concrete" if brick else "wood", i)
# takfall: brädor under, tegel ovanpå, med ett par takstolsben kvar
for cx, s, w in SLABS:
    yaw, ti = rnd.uniform(-0.05, 0.05), TILT + rnd.uniform(-0.03, 0.04)
    mid = Vector((cx, F0 + 0.10 + math.sin(ti) * SLEN / 2, s * 3.62))
    e = (-s * ti, yaw, 0)
    cuboid(mid, (w, 0.16, SLEN), e, [TRIM, TRIM, RAW, ROOF, RAW, RAW], 2, "roof")
    R = Euler(e, "XYZ").to_matrix()
    for q in (-0.36, 0.02, 0.38):
        cuboid(mid + R @ Vector((q * w, -0.13, rnd.uniform(-0.25, 0.25))), (0.10, 0.12, SLEN - 0.6), e, BEAM, 1)
# avbrutna stolpar
for x, s in ((-10.0, 1), (-5.5, -1), (-3.0, 1), (4.9, -1), (11.4, -1), (0.2, 1)):
    h = rnd.uniform(0.9, 2.3)
    cuboid((x, F0 + h / 2 - 0.05, s * 2.6), (0.18, h, 0.18), (rnd.uniform(-.12, .12), 0, rnd.uniform(-.12, .12)), BEAM, 1, "wood")
# högar med bråte längs mitten
for k in range(13):
    cx, cz = -11.6 + k * 1.93 + rnd.uniform(-.3, .3), rnd.uniform(-1.3, 1.3)
    a, b, h = rnd.uniform(1.2, 1.8), rnd.uniform(1.2, 1.7), rnd.uniform(0.4, 0.85)
    if cx - a < XI0 + 0.05:
        cx = XI0 + 0.05 + a
    if cx + a > XI1 - 0.05:
        cx = XI1 - 0.05 - a
    barn = cx < XP
    rx8([(cx + sx * a * q, F0 - 0.02 + (h if q < 1 else 0), cz + sz * b * q) for q in (1, 0.4) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
        [q if j != 2 else None for j, q in enumerate([PLASTER if barn else FLOOR] * 6)], 2, "concrete")
    for _ in range(30):
        r, v = rnd.uniform(0, 1.7), rnd.uniform(0, 6.28)
        m, cm, d = rnd.choice([(PANEL, "wood", (rnd.uniform(.9, 2.4), .03, .16)), (RAW, "wood", (rnd.uniform(.9, 2.6), .03, .16)),
                               (BEAM, "wood", (rnd.uniform(1.4, 3.4), .14, .11)), (LOFTM, "wood", (rnd.uniform(1.0, 2.2), .04, .18)),
                               (ROOF, "roof", (rnd.uniform(.5, 1.3), .06, rnd.uniform(.4, 1.0))),
                               (PLASTER, "concrete", (rnd.uniform(.3, .8), rnd.uniform(.2, .3), rnd.uniform(.3, .6))) if barn else
                               (TRIM, "wood", (rnd.uniform(.7, 1.9), .03, .12))])
        cuboid((min(max(cx + r * math.cos(v), X0 + 1.4), X1 - 1.4), F0 + h * max(0.12, 1 - r / 1.9) + rnd.uniform(0.02, 0.2), cz + r * math.sin(v)), d,
               (rnd.uniform(-.3, .3), rnd.uniform(0, 6.28), rnd.uniform(-.38, .38)), m, 1 if d[0] > 1.3 else 0, cm if d[0] > 1.7 else None)
# bindbjälkar tvärs över högarna
for x in (-9.0, -5.2, -1.6, 2.4, 6.6, 9.4):
    cuboid((x, F0 + rnd.uniform(.75, 1.0), rnd.uniform(-.4, .4)), (rnd.uniform(4.6, 6.2), .19, .16), (0, rnd.uniform(.5, 2.4), rnd.uniform(-.1, .1)), BEAM, 2, "wood")


def uv2(key, pts):
    """Smuts-UV: murrester tar sin egen bit av husväggens ruta, löst bråte läggs mitt i en stor ruta av samma material."""
    n_, j = key
    M, src = RP[n_][1], RP[n_][3]
    own = src is not None and (src, j) in ATLAS
    k2 = (src, j) if own else big[M[j]][1]
    f = frame([parts[k2[0]][0][c] for c in QUADS[k2[1]]])
    g = f if own else frame(pts)
    us, vs = [Vector(p).dot(g[1]) for p in pts], [Vector(p).dot(g[2]) for p in pts]
    if not own:
        du, dv = (f[3] + f[4]) / 2 - (min(us) + max(us)) / 2, (f[5] + f[6]) / 2 - (min(vs) + max(vs)) / 2
        us, vs = [c + du for c in us], [c + dv for c in vs]
    x, y, w, h, rotd = ATLAS[k2]
    out = []
    for u_, v_ in zip(us, vs):
        s_, t_ = min(max((u_ - f[3]) / max(f[4] - f[3], 1e-6), 0), 1), min(max((v_ - f[5]) / max(f[6] - f[5], 1e-6), 0), 1)
        if rotd:
            s_, t_ = t_, s_
        out.append(((x + 0.5 + s_ * (w - 1)) / TEXN, (y + 0.5 + t_ * (h - 1)) / TEXN))
    return out


for ob in bpy.context.scene.objects:
    ob.select_set(False)
obs = []
for lod in (0, 1, 2):
    ob = mesh(f"LadugardRuin_LOD{lod}", [(P, M) for P, M, l, _ in RP if l >= lod], VIS, keys=[n for n, p in enumerate(RP) if p[2] >= lod])
    cp = coplanar(ob)
    print(f"RUIN LOD{lod} COPLANAR {len(cp)} trianglar {sum(len(p.vertices) - 2 for p in ob.data.polygons)}", flush=True)
    for h in cp[:8]:
        print("  CP", h)
    obs.append(ob)
used = [m for m in GM.values() if any(c[1] == m for c in RC)]
for n_, us_ in (("UTM_LadugardRuin", "Building"), ("UTM_LadugardRuin_FireGeo", "FireGeo")):
    ob = mesh(n_, RC, used)
    ob["usage"] = us_
    obs.append(ob)
for ob in obs:
    ob.select_set(True)
import os as _os, sys as _sys; _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "riktning")); import riktning  # noqa: E401,E702
riktning.vrid_scen(OUT_FBX.replace("_01.fbx", "_01_Ruin.fbx"))                          # framsidan mot +Z (pilen), se tools/riktning/riktning.py
bpy.ops.export_scene.fbx(filepath=OUT_FBX.replace("_01.fbx", "_01_Ruin.fbx"), use_selection=True, object_types={"MESH"}, use_custom_props=True,
                         add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")
if PREV:
    for ob in bpy.context.scene.objects:
        ob.hide_render = ob.name != "LadugardRuin_LOD0"
    for name, loc, tgt in (("ruin_sv", (-20, 8, -17), (0, 0, 0)), ("ruin_no", (19, 6, 16), (1, 0, 0))):
        cam.location = B(loc)
        cam.data.lens = 35
        cam.rotation_euler = (Vector(B(tgt)) - Vector(B(loc))).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{PREV}{name}.png"
        bpy.ops.render.render(write_still=True)
