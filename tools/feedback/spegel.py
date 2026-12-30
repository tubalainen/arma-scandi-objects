r"""Spegelvänd bild på modellernas ytor (ärende 53, B29): UV-kartans varv mot ytans normal. Utan Workbench.
    python tools\feedback\spegel.py [regex för filnamn] [regex för material]
Skriver modell, material, spegelvänd yta i dm2 av hela ytan i LOD0. Räknar bara material med egen bild (varor, skyltar, grafik)."""
import re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
BILD = r"Varor|Grafik|Inred|Reklam|Skylt|Affisch|Butik|Bolag|Text|Tavla|Anslag|Etikett|Tidning|_FD|_FD2|Klotter|Atlas|Rekv|Bok"
if "--" in sys.argv:
    import bpy, collections
    a = sys.argv[sys.argv.index("--") + 1:]
    for f in a[1:]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        try:
            bpy.ops.import_scene.fbx(filepath=f)
        except Exception as e:
            print("SP", Path(f).stem, "kunde inte läsas", e); continue
        S, H, M = collections.Counter(), collections.Counter(), {}
        for o in bpy.data.objects:
            if o.type != "MESH" or o.name.startswith(("UTM_", "UCX", "UBX", "UCS", "UCL", "USP")) or re.search(r"LOD[1-9]", o.name) or not o.data.uv_layers:
                continue
            me = o.data; me.calc_loop_triangles(); uv = me.uv_layers[0].data
            for t in me.loop_triangles:
                m = me.materials[t.material_index].name if me.materials and me.materials[t.material_index] else "?"
                if not re.search(a[0], m) or t.area < 1e-5: continue
                p, q = [me.vertices[i].co for i in t.vertices], [uv[i].uv for i in t.loops]
                d = (q[1] - q[0]).cross(q[2] - q[0])
                if abs(d) < 1e-9: continue                                             # enfärgad punkt
                H[m] += t.area
                if d < 0:
                    S[m] += t.area
                    if t.area > M.get(m, (0,))[0]: M[m] = (t.area, tuple(round(c, 2) for c in t.center), tuple(round(c, 1) for c in t.normal))
        for m in S:
            if S[m] > .002: print("SP", Path(f).stem, m, f"{S[m] * 100:.1f} av {H[m] * 100:.1f} dm2, störst vid", M[m][1], "normal", M[m][2])
elif __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    F = [str(p) for p in sorted((ROOT / "mod").rglob("*.fbx")) if re.search(sys.argv[1] if len(sys.argv) > 1 else ".", p.stem)]
    exe = next(p for p in ROOT.parents if (p / ".tmp/blender").exists()) / ".tmp/blender/blender-4.5.18-windows-x64/blender.exe"
    k = lambda L: subprocess.run([str(exe), "-b", "--factory-startup", "--python", str(Path(__file__).resolve()), "--", sys.argv[2] if len(sys.argv) > 2 else BILD, *L], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(5) as ex:
        for ut in ex.map(k, [F[i::10] for i in range(10)]):
            print("\n".join(r[3:] for r in ut.splitlines() if r.startswith("SP ")))
