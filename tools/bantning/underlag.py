r"""Underlag för bantningen: vilka ytor använder varje egen texturbild, och hur? Utan Workbench.

    python tools\bantning\underlag.py           läser alla .fbx (7 Blender sida vid sida, 30 s) -> .tmp\bantning\uv\*.npz
"""
from __future__ import annotations
import collections, functools, glob, math, os, re, subprocess, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; MOD = ROOT / "mod/SkandinaviskaObjekt"; TMP = ROOT / ".tmp/bantning"; UV = TMP / "uv"


def las(f): return Path(f).read_text(encoding="utf-8-sig", errors="replace")


EMAT = {p.relative_to(MOD).as_posix(): las(p) for p in MOD.rglob("*.emat")}


def foralder(t):
    m = re.match(r'\s*\w+ : "\{\w+\}([^"]+\.emat)"', t); return m[1] if m else None


@functools.lru_cache(None)
def bilder(e):
    """{fält: (bild, uv-kanal, tiling)} med arv från materialets förälder"""
    t = EMAT.get(e)
    if t is None: return {}
    up = {k: v for k, v in bilder(foralder(t)).items()} if foralder(t) else {}
    til = {}
    for m in re.finditer(r'(\w*)UVTransform(_\d)?[^{]*"\{[0-9A-F]+\}" \{([^}]*)\}', t):
        u, v = re.search(r"TilingU ([\d.]+)", m[3]), re.search(r"TilingV ([\d.]+)", m[3])
        til[m[1] + (m[2] or "")] = (float(u[1]) if u else 1., float(v[1]) if v else 1.)
        if re.search(r"Offset|Rotat", m[3]): til[m[1] + (m[2] or "")] = None
    g = 1 if 'UVSrcGlobalMaps "UV set 2"' in t else 0
    for m in re.finditer(r'^\s*(\w+) "\{[0-9A-F]+\}([^"]+\.edds)"', t, re.M):
        k = m[1]; s = re.search(r"_\d$", k)
        up[k] = (m[2], 0, til.get(s[0], (1., 1.))) if s else (m[2], g, til.get("GlobalMaps", (1., 1.))) if k in ("GlobalMCRMap", "MaskMap", "VFXMap") else (m[2], 0, til.get("", (1., 1.)))
    return up


def anvandning():
    """{bild: [(uv-trianglar (n,3,2), tiling, modell, material)]} och bilder som också används på sätt vi inte kan följa (material utbytt i prefab eller skript)"""
    Z = collections.defaultdict(list); metas = {}; fri = set()
    for f in sorted(glob.glob(str(UV / "*.npz"))):
        z = np.load(f)
        for k in z.files:
            fb, mat, uv = k.replace("\\", "/").split("|")
            if fb not in metas: metas[fb] = dict(re.findall(r'SourceMaterial "([^"]+)"\s+AssignedMaterial "\{\w+\}([^"]+)"', las(MOD / (fb[:-4] + ".xob.meta"))))
            for b, c, til in set(bilder(metas[fb].get(mat, "")).values()):
                if c == int(uv): Z[b].append((z[k], til, fb, metas[fb][mat]))
    for p in [*MOD.rglob("*.et"), *MOD.rglob("*.c"), *MOD.rglob("*.conf"), *MOD.rglob("*.ptc")]:
        for r in re.findall(r"\}([^\"}{]+\.(?:emat|edds))", las(p)):
            if r.endswith(".edds"): fri.add(r)
            else: fri |= {b for b, _, _ in bilder(r).values()}
    return Z, fri


def main():
    UV.mkdir(parents=True, exist_ok=True); B = next(ROOT.parents[2].glob(".tmp/blender/*/blender.exe"), None) or next((ROOT / ".tmp/blender").glob("*/blender.exe")); n = 7
    P = [subprocess.Popen([str(B), "-b", "--factory-startup", "--python", str(Path(__file__).with_name("uvut.py")), "--", str(MOD), str(i), str(n), str(UV / f"{i}.npz")], stdout=subprocess.DEVNULL, creationflags=0x4000) for i in range(n)]
    print([p.wait() for p in P], len(list(UV.glob("*.npz"))))


if __name__ == "__main__": main()
