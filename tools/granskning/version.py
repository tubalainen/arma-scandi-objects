"""Belägg för att kartan bygger på den släppta versionen: jämför världens prefabs och GM-fliken med det hämtade Workshop-paketet.
    python tools\\granskning\\version.py [mapp med addons]   läser bara. Skriver också vilket paket varje körsteg laddade enligt loggen."""
import hashlib, json, re, sys
from pathlib import Path
import granskning as K
import pak, rdb
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
T = Path("Q:/Claude/skandinaviska objekt/.tmp/granskning")
A = next((Path(sys.argv[1]) if len(sys.argv) > 1 else T / "ws/addons").glob("*4011137F1A614505"))
print("paket", A, "manifest", [p.name for p in A.glob("*manifest.json")])
S = (A / "ServerData.json").read_text(encoding="utf-8")
print("versioner i ServerData.json:", sorted(set(re.findall(r'"version"\s*:\s*"([^"]+)"', S))))
h = hashlib.sha256()
with open(A / "data.pak", "rb") as f:
    while b := f.read(1 << 22):
        h.update(b)
print("data.pak", (A / "data.pak").stat().st_size, "sha256", h.hexdigest())
R = {v.upper(): k for k, v in rdb.parse_rdb(A / "resourceDatabase.rdb").items()}
m, ents = pak.entries(str(A / "data.pak"))
ix = {f: (m, *e) for f, *e in ents}
text = "".join(p.read_text(encoding="utf-8") for p in (K.ADDON / "Worlds").rglob("*.layer"))
refs = set(re.findall(r'"\{([0-9A-F]{16})\}([^"]+\.et)"', text))
egna = [r for r in refs if R.get(r[0]) == r[1] and r[1] in ix]
ovriga = sorted(r[1] for r in refs if r not in egna)
print(f"prefabs i världen {len(refs)}: {len(egna)} finns i paketet med samma GUID, sökväg och fil. Övriga ({len(ovriga)}):", *ovriga, sep="\n  ")
conf = pak.read(*ix["Configs/Editor/PlaceableEntities/SkandinaviskaObjekt.conf"])
lokal = (K.MOD / "Configs/Editor/PlaceableEntities/SkandinaviskaObjekt.conf").read_bytes()
E = re.findall(r'"\{[0-9A-F]{16}\}([^"]+\.et)"', conf.decode("utf-8-sig"))
print("GM-fliken i paketet:", len(E), "poster, samma som generatorn läste:", conf.replace(b"\r", b"") == lokal.replace(b"\r", b""))
senaste = (T / "senaste.txt").read_text(encoding="utf-8") if (T / "senaste.txt").exists() else ""
for namn, mapp in [(n, T / n) for n in ("inspect", "cap", "packwork", "packwork2")] + [(p.name, p) for p in sorted(Path(senaste).glob("*")) if senaste and p.is_dir()]:
    rader = {re.sub(r"^\S+\s+", "", l).strip()[:230] for f in mapp.rglob("console.log") for l in f.read_text(encoding="utf-8", errors="replace").splitlines() if "4011137F1A614505" in l or re.search(r"gproj.*SwedishObjects|SkandinaviskaObjekt['\"/ ].*(gproj|pak)", l)}
    print(namn, *sorted(rader)[:6], sep="\n   ")
