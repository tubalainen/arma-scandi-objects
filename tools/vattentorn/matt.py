r"""Mått på vanilla-prefabs utan Workbench: följer prefabens arv till .xob och läser gränserna efter 'HEAD'.

    python -I tools\vattentorn\matt.py "{GUID}Prefabs/...et" ...      -> tools\vattentorn\matt.json
"""
import json, re, struct, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PAK = ROOT.parent / "workbench-api-baseline" / "tools" / "pak.py"
DATA = Path(r"Q:\Program Files (x86)\Steam\steamapps\common\Arma Reforger\addons\data")
OUT = ROOT / ".tmp" / "vattentorn" / "vanilla"
OUT.mkdir(parents=True, exist_ok=True)


def get(path):
    f = OUT / path
    if not f.exists():
        r = subprocess.run([sys.executable, str(PAK), "find", str(DATA), path], capture_output=True, text=True).stdout
        pak = next((l.split()[0] for l in r.splitlines() if path in l), None)
        if not pak:
            return None
        subprocess.run([sys.executable, str(PAK), "extract", str(DATA / pak), path, str(OUT)], capture_output=True)
    return f if f.exists() else None


def xob_of(path, depth=0):
    f = get(path)
    if not f or depth > 6:
        return None
    t = f.read_text(encoding="utf-8", errors="replace")
    m = re.search(r'MeshObject "[^"]*" \{[^}]*?Object "\{[0-9A-F]+\}([^"]+\.xob)"', t, re.S)
    if m:
        return m.group(1)
    p = re.match(r'\s*\w+ : "\{[0-9A-F]+\}([^"]+)"', t)
    return xob_of(p.group(1), depth + 1) if p else None


def bounds(xob):
    f = get(xob)
    b = f.read_bytes() if f else b""
    i = b.find(b"HEAD")
    return [round(v, 3) for v in struct.unpack_from("<6f", b, i + 12)] if i >= 0 else None


if __name__ == "__main__":
    J = HERE / "matt.json"
    res = json.loads(J.read_text(encoding="utf-8")) if J.exists() else {}
    for ref in sys.argv[1:]:
        p = ref.split("}", 1)[1]
        x = xob_of(p)
        n = p.rsplit("/", 1)[1][:-3]
        bb = bounds(x) if x else None
        print(f"{n:42} {bb}  {x.rsplit('/', 1)[1] if x else None}")
        if bb:
            res[n] = {"ref": ref, "b": bb}
    J.write_text(json.dumps(res, indent=1, sort_keys=True), encoding="utf-8")

