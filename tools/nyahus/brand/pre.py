"""GUID:er och materialens slotnamn till Blender. Förskolans material används med förskolans GUID."""
import json, secrets, sys
from pathlib import Path
H = Path(__file__).resolve().parent; ROOT = H.parents[2]; sys.path.insert(0, str(H))
from mat import FSK, MAT
F, GF = ROOT / ".tmp/nyahus/fbx", H / "guids.json"; F.mkdir(parents=True, exist_ok=True); G = json.loads(GF.read_text()) if GF.exists() else {}; FG = json.loads((ROOT / "tools/forskola/guids.json").read_text())
A = "Assets/Structures/Services/Nordic/Brandstation"
for n in MAT: G.setdefault(f"{A}/Data/SO_Bst_{n}.emat", secrets.token_hex(8).upper())
GF.write_text(json.dumps(G, indent=1, sort_keys=True))
(F / "mats.json").write_text(json.dumps({**{n: f"SO_Fsk_{n}_{FG[f'Assets/Props/Nordic/Forskola/Data/SO_Fsk_{n}.emat']}" for n in FSK}, **{n: f"SO_Bst_{n}_{G[f'{A}/Data/SO_Bst_{n}.emat']}" for n in MAT}}))
