r"""Ändringar i AJ 37 jämfört med originalmodellen (ärende 73): dämpad färg, samma nummer på båda sidor, ingen spegelvänd text.

    python tools\viggen\aj37.py                                       texturen SO_Viggen_AJ37_BCR.tif ur källprojektets
    blender -b --factory-startup --python tools\viggen\aj37.py        modellen SO_Viggen_AJ37.fbx ur källprojektets

Båda läser alltid källprojektets orörda filer och går att köra om. viggen.py hamta kör dem sist.
Modellen: bara UV ändras, för de ytor på landställsluckor och vapenbalkar där texten blev spegelvänd.
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
SRC = Path("Q:/Claude/Arma-Viggen-Real-Prop/mod/ViggenAJ37/Assets")
UT = ROOT / "mod/SkandinaviskaObjekt/Assets/Props/Nordic/Military"
K = 1 / 1932                                                # läget i texturen mättes i en bild med sidan 1932
# x, y, vilken UV-axel som vänds, kring texten (True) eller ytans mitt, och vilka ytor: 1 = de som visar bilden rättvänd, -1 = de som visar den spegelvänd
TEXT = {"lucka": (93, 1155, 1, True, 1), "varning": (115, 960, 0, False, -1)}


def textur():
    import cv2
    import numpy as np
    from PIL import Image
    f = next(SRC.rglob("ViggenAJ37_01_BCR.tif"))
    a = np.array(Image.open(f)); assert a.shape == (2048, 2048, 4)
    rgb, s = a[..., :3].copy(), 2048 * K

    def ruta(x0, y0, x1, y1):
        return slice(round(y0 * s), round(y1 * s)), slice(round(x0 * s), round(x1 * s))

    def siffror(r, tak):
        v = rgb[r].max(2)
        m = (v < tak).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        return np.isin(lab, [i for i in range(1, n) if st[i, 4] > 60]).astype(np.uint8)

    # vänster sida (övre raden) får högersidans nummer: 59 på fenan, 16 på nosen. Radernas text är varandras spegelbilder
    for till, fran in (((1590, 395, 1672, 456), (1588, 940, 1674, 1002)), ((292, 130, 350, 176), (289, 678, 347, 724))):
        rt, rf = ruta(*till), ruta(*fran)
        bort = cv2.dilate(siffror(rt, 48), np.ones((7, 7), np.uint8))
        dy, dx = bort.shape
        rgb[rt] = cv2.inpaint(rgb[rt], bort, 4, cv2.INPAINT_TELEA)
        ny = siffror(rf, 48)[:, ::-1].astype(np.float32)
        ny = cv2.GaussianBlur(ny, (0, 0), 0.7)
        y0, x0 = rt[0].start + (dy - ny.shape[0]) // 2, rt[1].start + (dx - ny.shape[1]) // 2
        d = rgb[y0:y0 + ny.shape[0], x0:x0 + ny.shape[1]]
        d[:] = (d * (1 - ny[..., None]) + np.array([22, 20, 18]) * ny[..., None]).astype(np.uint8)
    # "warning" står upp och ned i bilden: vänds (modell() rättar ytorna som då blir spegelvända)
    w = ruta(88, 950, 142, 970)
    rgb[w] = rgb[w][::-1].copy()
    # luckans gråa ruta förlängs nedåt, för de vända ytorna når 26 rader längre
    rgb[ruta(71, 1185, 165, 1216)] = rgb[ruta(71, 1090, 165, 1121)]
    # färgen: mindre mättad, ljusa ytor nedpressade som i tools/ljus/dampa.py, ojämn smuts
    x = rgb / 255.0
    lin = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
    L = lin @ np.array([0.2126, 0.7152, 0.0722])
    matt = np.full(L.shape, 0.62)
    for cx, cy in ((417, 147), (417, 696), (413, 1160), (413, 1668), (1160, 1111), (1160, 1730)):   # kronmärkena behåller mer färg
        cv2.circle(matt, (round(cx * s), round(cy * s)), round(38 * s), 0.85, -1)
    lin = L[..., None] + (lin - L[..., None]) * matt[..., None]
    rng = np.random.default_rng(37)
    smuts = sum(v * cv2.GaussianBlur(rng.standard_normal(L.shape), (0, 0), sx, sigmaY=sy) * (sx * sy) ** 0.5 * 3.54
                for v, sx, sy in ((0.05, 60, 60), (0.045, 22, 9), (0.04, 3, 14)))
    smuts = np.clip(smuts, -0.2, 0.2)
    T = 0.42
    ny = T * (1 - np.exp(-L / T)) * 0.85 * (1 + smuts)
    lin = lin * (ny / np.maximum(L, 1e-5))[..., None] * np.array([1.02, 1.0, 0.95])
    lin = np.clip(lin, 0, 1)
    ut = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    r = ruta(70, 205, 245, 380); ut[r] = np.where(L[r][..., None] < 0.45, x[r], ut[r])               # instrumentbrädan
    a[..., :3] = np.round(ut * 255)
    a[..., 3] = np.clip(0.76 - 0.5 * smuts, 0.6, 0.9) * 255                                         # strävhet, var 0.6 överallt
    Image.fromarray(a).save(UT / "Data/SO_Viggen_AJ37_BCR.tif", compression="tiff_lzw")
    print("textur klar")


def modell():
    import array
    import addon_utils
    addon_utils.enable("io_scene_fbx")
    from io_scene_fbx import encode_bin, parse_fbx
    from mathutils import Vector
    from mathutils.geometry import intersect_point_tri_2d
    rot, ver = parse_fbx.parse(str(next(SRC.rglob("ViggenAJ37_01.fbx"))))

    def barn(e, n):
        return next(c for c in e.elems if c and c.id == n)

    def alla(e):
        for c in e.elems:
            if c:
                yield c
                yield from alla(c)

    nytt, n = {}, 0
    for g in alla(rot):
        if g.id != b"Geometry" or not any(c and c.id == b"LayerElementUV" for c in g.elems):
            continue
        vl, pl = barn(g, b"Vertices").props[0], barn(g, b"PolygonVertexIndex").props[0]
        el = barn(g, b"LayerElementUV"); ue, ie = barn(el, b"UV"), barn(el, b"UVIndex")
        uv, ix = list(ue.props[0]), list(ie.props[0])
        P = [Vector(vl[i:i + 3]) for i in range(0, len(vl), 3)]
        ytor, nu = [], []
        for i, v in enumerate(pl):
            nu.append((i, v if v >= 0 else ~v))
            if v < 0:
                ytor.append(nu); nu = []
        if len(ytor) < 20000:                               # kollisionsmodellen
            continue

        def U(i):
            return Vector(uv[2 * ix[i]:2 * ix[i] + 2])

        def normal(f):
            a, b, c = (P[v] for _, v in f[:3]); return (b - a).cross(c - a).normalized()

        def riktning(f):
            a, b, c = (U(i) for i, _ in f[:3]); d = (b - a).cross(c - a); return 0 if abs(d) < 1e-7 else 1 if d > 0 else -1
        ho = {}
        for j, f in enumerate(ytor):
            for _, v in f:
                ho.setdefault(tuple(round(c, 3) for c in P[v]), []).append(j)
        for namn, (x, y, axel, kring, vilka) in TEXT.items():
            m, klara = Vector((x * K, 1 - y * K)), set()
            for j, f in enumerate(ytor):
                L = [U(i) for i, _ in f]
                if j in klara or not any(intersect_point_tri_2d(m, L[0], L[k], L[k + 1]) for k in range(1, len(L) - 1)) or riktning(f) != vilka:
                    continue
                N, grupp, ko = normal(f), {j}, [j]
                while ko:
                    for _, v in ytor[ko.pop()]:
                        for b in ho[tuple(round(c, 3) for c in P[v])]:
                            if b not in grupp and normal(ytor[b]).dot(N) > 0.99 and riktning(ytor[b]) == vilka:
                                grupp.add(b); ko.append(b)
                klara |= grupp
                v = [U(i)[axel] for b in grupp for i, _ in ytor[b]]
                s = 2 * m[axel] if kring else min(v) + max(v)
                print("vänd", namn, len(grupp), "ytor, UV", round(min(v), 3), round(max(v), 3))
                for b in grupp:
                    for i, _ in ytor[b]:
                        u = U(i); u[axel] = s - u[axel]
                        uv += list(u); ix[i] = len(uv) // 2 - 1
                n += 1
        nytt[id(ue)], nytt[id(ie)] = array.array("d", uv), array.array("i", ix)
    assert n == 4, n

    LAGG = {ord("C"): "char", ord("Y"): "int16", ord("I"): "int32", ord("F"): "float32", ord("D"): "float64", ord("L"): "int64", ord("R"): "bytes", ord("S"): "string",
            ord("f"): "float32_array", ord("i"): "int32_array", ord("d"): "float64_array", ord("l"): "int64_array", ord("b"): "bool_array", ord("c"): "byte_array", ord("B"): "bool", ord("Z"): "int8"}

    def om(e):
        from io_scene_fbx import data_types as D
        kod = {ord("f"): D.ARRAY_FLOAT32, ord("i"): D.ARRAY_INT32, ord("d"): D.ARRAY_FLOAT64, ord("l"): D.ARRAY_INT64, ord("b"): D.ARRAY_BOOL, ord("c"): D.ARRAY_BYTE}
        r = encode_bin.FBXElem(e.id)
        for p, t in zip(e.props, e.props_type):
            getattr(r, "add_" + LAGG[t])(array.array(kod[t], nytt.get(id(e), p)) if t in kod else p)
        r.elems = [om(c) for c in e.elems if c]
        return r
    encode_bin.write(str(UT / "SO_Viggen_AJ37.fbx"), om(rot), ver)
    print("modell klar")


if __name__ == "__main__":
    modell() if "bpy" in sys.modules else textur()
