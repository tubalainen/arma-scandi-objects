"""GUID:er och materialens slotnamn till Blender."""
import json, secrets, sys
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
from fsk_mat import MAT
F, GF = H.parents[1] / ".tmp/forskola/fbx", H / "guids.json"
F.mkdir(parents=True, exist_ok=True)
G = json.loads(GF.read_text()) if GF.exists() else {}
A = "Assets/Props/Nordic/Forskola"
for n in MAT:
    G.setdefault(f"{A}/Data/SO_Fsk_{n}.emat", secrets.token_hex(8).upper())
GF.write_text(json.dumps(G, indent=1, sort_keys=True))
(F / "mats.json").write_text(json.dumps({n: f"SO_Fsk_{n}_{G[f'{A}/Data/SO_Fsk_{n}.emat']}" for n in MAT}))
