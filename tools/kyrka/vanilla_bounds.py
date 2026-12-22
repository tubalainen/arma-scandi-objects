"""Gränser (min/max i lokala koordinater) för vanilla-prefabs utan Workbench.

Följer prefabens arvskedja i spelets .pak-filer till MeshObject-modellen (.xob) och läser
xob-filens HEAD-block: float32 min(x,y,z) max(x,y,z) direkt efter "HEAD" + 4 byte storlek
+ 4 nollbyte (stämde exakt med Workbench-mätningen för Chandelier_01, 2026-12-21).
  python -I tools/kyrka/vanilla_bounds.py Prefabs/Props/Furniture/Piano_01_brown.et ...
Skriver JSON {prefab: [x0,y0,z0,x1,y1,z1]} till tools/kyrka/vanilla_bounds.json (slås ihop).
"""
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
DATA = Path(r"Q:\Program Files (x86)\Steam\steamapps\common\Arma Reforger\addons\data")
CACHE = ROOT / ".tmp" / "kyrka" / "vb"
OUT = HERE / "vanilla_bounds.json"


def pak_of(rel: str) -> str | None:
    r = subprocess.run([sys.executable, "-I", str(HARNESS / "pak.py"), "find", str(DATA), rel],
                       capture_output=True, text=True)
    for ln in r.stdout.splitlines():
        if ".pak" in ln and ln.rstrip().endswith(rel):
            return ln.split()[0]
    return None


def fetch(rel: str) -> Path | None:
    dst = CACHE / rel
    if dst.exists():
        return dst
    pk = pak_of(rel)
    if not pk:
        return None
    subprocess.run([sys.executable, "-I", str(HARNESS / "pak.py"), "extract", str(DATA / pk), rel, str(CACHE)],
                   capture_output=True, text=True)
    return dst if dst.exists() else None


def xob_of(rel: str, depth=0) -> str | None:
    p = fetch(rel)
    if not p or depth > 8:
        return None
    t = p.read_text(encoding="utf-8", errors="replace")
    m = re.search(r'\n\s+Object "\{[0-9A-F]{16}\}([^"]+\.xob)"', t)
    if m:
        return m.group(1)
    par = re.match(r'\s*\w+\s*:\s*"\{[0-9A-F]{16}\}([^"]+\.et)"', t)
    return xob_of(par.group(1), depth + 1) if par else None


def head_bounds(xob: str):
    p = fetch(xob)
    if not p:
        return None
    b = p.read_bytes()
    i = b.find(b"HEAD")
    if i < 0:
        return None
    return [round(v, 4) for v in struct.unpack_from("<6f", b, i + 12)]


def main(prefabs):
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for pf in prefabs:
        pf = re.sub(r"^\{[0-9A-F]{16}\}", "", pf)
        x = xob_of(pf)
        bb = head_bounds(x) if x else None
        print(pf, "|", x, "|", bb)
        if bb:
            res[pf] = bb
    OUT.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
