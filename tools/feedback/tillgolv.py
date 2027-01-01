r"""Sänker saker som svävar över golv, bord eller hyllor (sitter.py: NER) till ytan under och skriver flytten i vaggsaker/rattat.json. Kör om tills inget är kvar: staplar tas nedifrån.
    python tools\feedback\tillgolv.py <hus>[,hus] [--skriv]      väggfasta saker (element, handfat, brandsläckare, dörrar ...) och saker ur spelets egna filer lämnas"""
import json, re, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import sitter as S  # noqa: E402,E401
FAST = re.compile(r"Radiator|Sink|Faucet|dorr$|Fonster|Brandslack|tavla$|CoatRack|Stove|ControlPanel|NetHanger|_Base$|AnimalHide|Pratare|Vice|Stepladder|_Kon$|SackUniversal")
MOD = S.ROOT / "mod/SkandinaviskaObjekt"; sys.stdout.reconfigure(encoding="utf-8"); FIL = S.ROOT / "tools/vaggsaker/rattat.json"; J = json.loads(FIL.read_text(encoding="utf-8"))
PRE = {f: f.read_text(encoding="utf-8").replace("\r", "") for f in (MOD / "Prefabs").rglob("SO_*.et")}; n = 0
for hus in sys.argv[1].split(","):
    S.NER.clear(); S.prova(hus); D = {tuple(x["vag"]): x for x in S.P.delar(S.P.rel(hus), True)}; klara = set(); R = sorted(S.NER, key=lambda r: r[0]["lo"][1]); flyttas = {id(r[0]) for r in R}
    for x, g, under, _ in R:
        gid = x["vag"][-1]
        if FAST.search(x["namn"]) or gid in klara: continue
        F = [(f, t) for f, t in PRE.items() if f'ID "{gid}"' in t and x["vag"][1] and hus[3:].split("_")[0] in f.name]; far = D[tuple(x["vag"][:-1])]
        if len(F) > 1: F = [q for q in F if hus[3:] in q[0].name]                                                       # Garage_Gul och Garage_Vit har samma ID:n
        if "Box" in x["namn"] and hus == "SO_Lanthandel_01": continue                                                   # står på lagerhyllans reglar, strålarna går mellan dem
        if len(F) != 1: print("  ?", hus, x["namn"], f"{g * 100:.1f} cm över {under}", x["t"].round(2).tolist(), "finns i", len(F), "filer"); continue
        f, t = F[0]; i = t.index(f'ID "{gid}"'); ind = re.search(r"[ \t]*$", t[:i])[0]; m = re.compile(r"^" + ind + r"coords (.+)$", re.M).search(t, i); slut = t.find("\n" + ind[:-1] + "}", i)
        if not m or m.start() > slut: print("  ?", hus, x["namn"], gid, "har inget eget läge"); continue
        ny = np.array([float(q) for q in m[1].split()]) + far["R"].T @ np.array((0, -g + .001, 0)) / far["s"]; rel = f.relative_to(MOD).as_posix(); klara.add(gid); n += 1
        p = J.setdefault(rel, {}); gammal = p.get(gid, {}); p[gid] = {**gammal, "namn": x["namn"], "hus": hus, "varfor": gammal.get("varfor", "svävade"), "till": " ".join(f"{q:.4f}".rstrip("0").rstrip(".") for q in ny), "fran": gammal.get("fran", m[1])}
        print("  ", hus, x["namn"], f"{g * 100:.1f} cm över {under}", m[1], "->", p[gid]["till"], f.name)
        if "--skriv" in sys.argv: b = f.read_bytes(); a = (m[0]).encode(); j = b.index(a, b.index(f'ID "{gid}"'.encode())); f.write_bytes(b[:j] + f"{ind}coords {p[gid]['till']}".encode() + b[j + len(a):])
print(n, "saker"); b = FIL.read_bytes()
if "--skriv" in sys.argv: FIL.write_text(json.dumps(J, ensure_ascii=False, indent=1) + ("\n" if b.endswith(b"\n") else ""), encoding="utf-8", newline="\r\n" if b"\r\n" in b else "\n")
