r"""Mått på vanilla-prefabs utan Workbench: följer prefabens arv till MeshObject-xob:en i paken och läser
dess gränser (float32 min/max efter HEAD, uppmätt i kyrktråden). Barn listas med coords och egna gränser.

    python tools\station\matt.py <regex på prefabsökväg> [...]      skriver också matt.json (cache)
"""
import json, os, re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "workbench-api-baseline" / "tools"))
import pak
G = Path(r"Q:\Program Files (x86)\Steam\steamapps\common\Arma Reforger\addons")
_idx = {}
_names = {}
def index():
    if _idx: return
    for one in sorted((G / "data").glob("*.pak")) + sorted((G / "core").glob("*.pak")):
        m, es = pak.entries(one)
        for full, o, cs, us in es:
            _idx[full.lower()] = (m, o, cs, us); _names[full.lower()] = full
def data(p):
    index(); e = _idx.get(p.lower()); return pak.read(*e) if e else None
def strip(r): return re.sub(r"^\{[0-9A-F]+\}", "", r)
def head(x):
    d = data(x)
    if not d: return None
    i = d.find(b"HEAD"); return [round(v, 3) for v in struct.unpack("<6f", d[i+12:i+36])]
def text(p):
    d = data(p); return d.decode("utf-8", "replace") if d else ""
def xob(p, n=0):
    t = text(p)
    m = re.search(r'\n\s*Object "(\{[0-9A-F]+\}[^"]+\.xob)"', t.split("\n {")[0])
    if m: return strip(m[1])
    m = re.match(r'\s*\S+(?: \S+)? : "([^"]+)"', t)
    return xob(strip(m[1]), n+1) if m and n < 9 else None
def kids(p, n=0):
    t = text(p); out = []
    m0 = re.match(r'\s*\S+(?: \S+)? : "([^"]+)"', t)
    if m0 and n < 9: out += kids(strip(m0[1]), n+1)
    for m in re.finditer(r'\n(\s+)\S+(?: \S+)? : "(\{[^"]+\.et)" \{((?:.|\n)*?)\n\1\}', t):
        c = re.search(r"coords ([^\n]+)", m[3]); a = re.search(r"angle[sXYZ]+ ([^\n]+)", m[3])
        out.append((strip(m[2]), c and c[1], a and a[0]))
    return out
def bounds(p):
    x = xob(p); return head(x) if x else None
if __name__ == "__main__":
    index()
    for pat in sys.argv[1:]:
        for k, full in sorted(_names.items()):
            if k.endswith(".et") and re.search(pat, full):
                print(full.split("Prefabs/")[-1], bounds(full), (xob(full) or "-").split("/")[-1])
                for c, co, a in kids(full): print("     >", c.split("/")[-1], co, a, bounds(c))
