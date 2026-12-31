"""Lägger till en borttagning, flytt eller vridning i tools/vaggsaker/rattat.json (listan som generatorerna läser sist).
    python tools/feedback/bort.py "<skäl>" <prefabfil> <namn>[@x,z] ... [namn[@x,z]=x,y,z[,yaw]]     utan = tas saken bort"""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; MOD = R / "mod/SkandinaviskaObjekt"; F = R / "tools/vaggsaker/rattat.json"
sys.path.insert(0, str(R / "tools/vaggsaker")); import ratta
raw = F.read_bytes().decode("utf-8"); d = json.loads(raw); skal, fil, *saker = sys.argv[1:]
f = next(p for p in (MOD / "Prefabs").rglob(fil + ".et")); rel = f.relative_to(MOD).as_posix(); b = f.read_bytes().decode("utf-8"); t = b.replace("\r\n", "\n"); lista = d.setdefault(rel, {})
for s in saker:
    s, _, till = s.partition("="); namn, _, var = s.partition("@"); traff = []
    for m in re.finditer(r'\n( +)(?:\w+ )?\w+ : "\{\w+\}[^"]*/' + re.escape(namn) + r'\.et" \{\n(.*?)\n\1\}', t, re.S):
        g, c = re.search(r'ID "(\w+)"', m[2])[1], re.search(r"coords ([^\n]+)", m[2])[1]; p = ratta.tal(c)
        if not var or max(abs(p[0] - float(var.split(",")[0])), abs(p[2] - float(var.split(",")[1]))) < .06:
            traff.append((g, c))
    assert len(traff) == 1, (s, traff)
    g, c = traff[0]; r = {"namn": namn, "hus": fil.split("_furniture")[0], "varfor": skal, "fran": lista.get(g, {}).get("fran", c)}
    if till:
        v = till.split(","); r["till"] = " ".join(v[:3]); r |= {"angles": f"0 {v[3]} 0"} if len(v) > 3 else {k: lista[g][k] for k in ("angles",) if k in lista.get(g, {})}
    else:
        r["bort"] = True
        # det är läget i filen nu som ska kännas igen när rättningen körs direkt på modden
    lista[g] = r
F.write_bytes(json.dumps(d, indent=1, ensure_ascii=False).replace("\n", "\r\n" if "\r\n" in raw else "\n").encode("utf-8") + (b"\r\n" if raw.endswith("\r\n") else b"\n" if raw.endswith("\n") else b""))
print(fil, len(saker), "saker")
