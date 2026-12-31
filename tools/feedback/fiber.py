r"""Går träets fibrer längs virket? (ärende 53, B9 och B12). Spelets trätexturer har fibrerna längs U.
    python tools\feedback\fiber.py [namn ...]      alla FBX i modden med trämaterial, eller de som innehåller något av namnen; eller sökvägar till .fbx
Skriver yta (m²) på avlånga kroppar (minst 2,5 gånger så långa som breda) där fibrerna går tvärs, per material. Bara LOD0."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; MOD = ROOT / "mod/SkandinaviskaObjekt"


def i_blender():
    import bpy, numpy as np
    a = sys.argv[sys.argv.index("--") + 1:]; tra = set(json.loads(Path(a[0]).read_text()))
    for f in a[1:]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        try: bpy.ops.import_scene.fbx(filepath=f)
        except Exception as e: print("FIBER", Path(f).stem, "FEL", e); continue
        fel = {}
        for o in bpy.data.objects:
            if o.type != "MESH" or o.name.startswith(("UTM", "UCX", "UBX", "USP", "UCS", "UCL", "PRT")) or re.search(r"_LOD[1-9]", o.name) or not o.data.uv_layers: continue
            m = o.data; n = [re.sub(r"\.\d+$", "", s.name) if s else "" for s in m.materials]; m.calc_loop_triangles()
            T = [t for t in m.loop_triangles if n and re.sub(r"_[0-9A-F]{16}$", "", n[t.material_index]) in tra]
            if not T: continue
            v = np.array([o.matrix_world @ p.co for p in m.vertices]); uv = m.uv_layers[0].data
            far = {}
            def rot(x):
                while far.setdefault(x, x) != x: far[x] = far[far[x]]; x = far[x]
                return x
            K = [tuple(np.round(p, 3)) for p in v]
            for t in T:
                a0, b0, c0 = (rot((t.material_index, K[i])) for i in t.vertices); far[b0] = a0; far[rot(c0)] = rot(a0)
            G = {}
            for t in T: G.setdefault(rot((t.material_index, K[t.vertices[0]])), []).append(t)
            for g in G.values():
                P = np.unique(v[[i for t in g for i in t.vertices]].round(3), axis=0); Q = P - P.mean(0)
                w, e = np.linalg.eigh(Q.T @ Q); d = np.sort(np.ptp(Q @ e, axis=0))[::-1]; L = e[:, 2]
                if d[0] < 2.5 * d[1] or d[0] < .15: continue
                for t in g:
                    p = v[list(t.vertices)]; q = np.array([uv[i].uv for i in t.loops]); E = np.array([p[1] - p[0], p[2] - p[0]]); D = np.array([q[1] - q[0], q[2] - q[0]])
                    if abs(np.linalg.det(D)) < 1e-12: continue
                    U = np.linalg.solve(D, E)[0]; N = np.cross(E[0], E[1]); y = np.linalg.norm(N) / 2; N = N / (2 * y + 1e-15)
                    if abs(N @ L) < .7 and abs(U @ L) < .5 * np.linalg.norm(U): k = n[t.material_index]; fel[k] = fel.get(k, 0) + y
        r = {k: round(float(x), 2) for k, x in fel.items() if x > .02}
        if r: print("FIBER", Path(f).stem, r)


def huvud():
    a = sys.argv[1:]; tra = [e.stem for e in MOD.rglob("*.emat") if re.search(r'BCR(_1|Map)? "\{\w+\}[^"]*(/Wood/|LekTra)', e.read_text("utf-8", "replace"))]
    lista = ROOT / ".tmp/fb/tra.json"; lista.write_text(json.dumps(tra + [re.sub(r"^SO_[A-Za-z0-9]+_", "", t) for t in tra]))
    F = [Path(x) for x in a if x.endswith(".fbx")] or [f for f in sorted(MOD.rglob("*.fbx")) if not a or any(x in f.stem for x in a)]
    F = [f for f in F if any(t.encode() in (b := f.read_bytes()) for t in tra)]
    bl = next(q for p in ROOT.parents for q in (p / "blender").glob("*/blender.exe"))
    def kor(d): return subprocess.run([str(bl), "-b", "--factory-startup", "--python", __file__, "--", str(lista), *map(str, d)], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    with ThreadPoolExecutor(6) as p:
        for u in p.map(kor, [F[i::6] for i in range(6)]): print("\n".join(r for r in u.splitlines() if r.startswith(("FIBER", "Traceback", "  File", "Error")) or "Error:" in r))
    print(len(F), "filer med trä")


if __name__ == "__main__": i_blender() if "--" in sys.argv else huvud()
