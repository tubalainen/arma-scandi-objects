r"""Material i .xob.meta mot FBX:en. En rad för ett material som modellen inte längre har ger rutan "Deleted materials", och importen står still.
    python tools\feedback\metakoll.py [ratta]      läser .tmp/fb/imp.json; ratta tar bort överblivna rader"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KIT = next(p for p in ROOT.parents if (p / "workbench-api-baseline/tools/import_asset.py").exists()) / "workbench-api-baseline/tools"
sys.path.insert(0, str(KIT)); import import_asset as I  # noqa: E401,E402
BLOCK = re.compile(r' *MaterialAssignClass "\{\w+\}" \{\r?\n\s*SourceMaterial "([^"]+)"\r?\n(?:\s*AssignedMaterial "[^"]*"\r?\n)?\s*\}\r?\n')
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); r = "ratta" in sys.argv; n = 0
    for f in json.loads((ROOT / ".tmp/fb/imp.json").read_text())[0]:
        p = ROOT / f; m = p.with_suffix(".xob.meta"); har = set(I.fbx_materials(p)); s = m.read_bytes().decode("utf-8"); rad = set(BLOCK.findall(s))
        assert len(BLOCK.findall(s)) == s.count("MaterialAssignClass"), p.name
        bort = rad - har; nya = {x for x in har - rad if re.match(r"SO_", x)}
        if bort or nya: n += 1; print(p.stem, "ÖVER:", sorted(bort), "SAKNAR RAD:", sorted(nya))
        if r and bort: m.write_bytes(BLOCK.sub(lambda q: "" if q[1] in bort else q[0], s).encode("utf-8"))
    print(n, "modeller med skillnad")
