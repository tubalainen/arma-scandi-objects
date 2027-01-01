r"""Skjuter väggsaker som hänger fritt (sitter.py: SVÄVAR, tunna saker med vägg bakom) in till den synliga väggen och skriver flytten i vaggsaker/rattat.json.
    python tools\feedback\tillvagg.py <hus>[,hus] [--skriv] [till=<annat träd>]      bara saker som ligger i husens egna filer; spelets egna saker lämnas"""
import json, re, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import sitter as S  # noqa: E402,E401
MOD = S.ROOT / "mod/SkandinaviskaObjekt"; sys.stdout.reconfigure(encoding="utf-8"); mal = next((Path(a[5:]) for a in sys.argv if a.startswith("till=")), S.ROOT)
FIL = mal / "tools/vaggsaker/rattat.json"; J = json.loads(FIL.read_text(encoding="utf-8")); PRE = {f: f.read_text(encoding="utf-8").replace("\r", "") for f in (MOD / "Prefabs").rglob("SO_*.et")}; n = 0
for hus in sys.argv[1].split(","):
    S.LUFT.clear(); S.prova(hus); D = {tuple(x["vag"]): x for x in S.P.delar(S.P.rel(hus), True)}; klara = set()
    for x, v, hel, lod in S.LUFT:
        gid = x["vag"][-1]
        if not lod or hel < .9 or gid in klara: continue
        F = [(f, t) for f, t in PRE.items() if f'ID "{gid}"' in t and (hus[3:].split("_")[0] in f.name)]; far = D[tuple(x["vag"][:-1])]
        if len(F) != 1: print("  ?", hus, x["namn"], gid, "finns i", len(F), "filer"); continue
        f, t = F[0]; i = t.index(f'ID "{gid}"'); ind = re.search(r"[ \t]*$", t[:i])[0]; m = re.compile(r"^" + ind + r"coords (.+)$", re.M).search(t, i); slut = t.find("\n" + ind[:-1] + "}", i)
        if not m or m.start() > slut: print("  ?", hus, x["namn"], gid, "har inget eget läge"); continue
        c = np.array([float(q) for q in m[1].split()]); ny = c + far["R"].T @ (v * (1 - .003 / np.linalg.norm(v))) / far["s"]; rel = f.relative_to(MOD).as_posix(); klara.add(gid); n += 1          # 3 mm kvar till ytan
        p = J.setdefault(rel, {}); gammal = p.get(gid, {}); p[gid] = {**gammal, "namn": x["namn"], "hus": hus, "varfor": "hängde fritt i luften", "till": " ".join(f"{q:.4f}".rstrip("0").rstrip(".") for q in ny), "fran": gammal.get("fran", m[1])}
        print("  ", hus, x["namn"], f"{np.linalg.norm(v) * 100:.1f} cm", m[1], "->", p[gid]["till"], f.name)
print(n, "saker"); b = FIL.read_bytes()
if "--skriv" in sys.argv: FIL.write_text(json.dumps(J, ensure_ascii=False, indent=1) + ("\n" if b.endswith(b"\n") else ""), encoding="utf-8", newline="\r\n" if b"\r\n" in b else "\n")
