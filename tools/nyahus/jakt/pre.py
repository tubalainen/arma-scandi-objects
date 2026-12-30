"""Slotnamn till Blender: brandstationens och förskolans material plus jakttornens egna."""
import json, secrets, sys
from pathlib import Path
H = Path(__file__).resolve().parent; ROOT = H.parents[2]; sys.path.insert(0, str(H))
from mat import MAT
F, GF = ROOT / ".tmp/nyahus/fbx", H / "guids.json"; G = json.loads(GF.read_text()) if GF.exists() else {}; A = "Assets/Structures/Nordic/Jakttorn"
for n in MAT: G.setdefault(f"{A}/Data/SO_Jakt_{n}.emat", secrets.token_hex(8).upper())
GF.write_text(json.dumps(G, indent=1, sort_keys=True)); b = json.loads((F / "mats.json").read_text())
(F / "mats.json").write_text(json.dumps({**b, **{n: f"SO_Jakt_{n}_{G[f'{A}/Data/SO_Jakt_{n}.emat']}" for n in MAT}})); print("klart", len(b) + len(MAT))
