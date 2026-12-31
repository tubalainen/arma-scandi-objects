r"""Ytterkanter och GUID för spelets och modens föremål som skolans inredning använder -> matt_spel.json.  python tools\skola\matt_spel.py"""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / "tools/feedback"), "Q:/Claude/workbench-api-baseline/tools"]
import spelfil as S, rdb, wb  # noqa: E401,E402
g = rdb.parse_rdb(wb.Install().game_addons / "data" / "resourceDatabase.rdb"); namn = set(re.findall(r'"((?:SO_|[A-Z])\w+)"', (HERE / "inredning.py").read_text(encoding="utf-8")))
f = (HERE.parents[1] / "mod/SkandinaviskaObjekt/Prefabs/Structures/Houses/Nordic/Furniture/SO_Skola_Tegel_furniture.et").read_text(encoding="utf-8")
van = {p.rsplit("/", 1)[-1][:-3]: "{%s}%s" % (g[p], p) for p in g if p.endswith(".et") and p.startswith("Prefabs/")}
egna = {q.stem: "{%s}%s" % (re.search(r'Name "\{(\w{16})', Path(str(q) + ".meta").read_text(encoding="utf-8"))[1], q.relative_to(S.MOD).as_posix()) for q in (S.MOD / "Prefabs").rglob("*.et")}
ut = {}
for r in {**{n: egna.get(n) or van.get(n) for n in namn}, **{r.rsplit("/", 1)[-1][:-3]: r for r in re.findall(r'"(\{\w{16}\}Prefabs/[^"]+\.et)"', f)}}.values():
    if r and not (r.rsplit("/", 1)[-1].startswith("SO_Skola_") and "Text" not in r and "Anslag" not in r):
        x = S.modell(r.split("}")[1]); b = x and S.granser(x)
        if b:
            ut[r.rsplit("/", 1)[-1][:-3]] = [r, b]
(HERE / "matt_spel.json").write_text(json.dumps(dict(sorted(ut.items())), separators=(",", ":")).replace("],\"", "],\n\""), encoding="utf-8"); print(len(ut), "föremål")
