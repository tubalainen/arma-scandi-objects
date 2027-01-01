r"""Granskar addonet inför Workshop. Läser bara, startar inte Workbench.

    python tools\publicering\kontroll.py [addonmapp]     -> rapport på skärmen, exit 1 om något är FEL
"""
import collections, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT.parent / "workbench-api-baseline/tools"), str(ROOT / "tools/gm"), str(ROOT / "tools/bantning")]
import banta, bildmeta, rdb, wb
BASE = "58D0FB3206B6F859"
TEXT = {".et", ".emat", ".layer", ".ent", ".conf", ".ct", ".gproj"}
BUILT = {".tif": ".edds", ".fbx": ".xob"}
REF = re.compile(r'"\{([0-9A-F]{16})\}([^"]*)"')


def scan(mod):
    """(guid->sökväg, fil->[(guid, sökväg)], fel, varningar)"""
    own, refs, bad, warn = {}, {}, [], []
    files = [p for p in mod.rglob("*") if p.is_file()]
    names = {p.relative_to(mod).as_posix() for p in files}
    for p in files:
        rel = p.relative_to(mod).as_posix()
        if p.suffix == ".meta":
            m = REF.search(p.read_text(encoding="utf-8", errors="replace"))
            if not m:
                bad.append(f"meta utan namn: {rel}")
                continue
            guid, path = m.groups()
            if guid in own:
                bad.append(f"samma GUID två gånger: {guid} {own[guid]} / {path}")
            own[guid] = path
            if path.lower() != rel[:-5].lower() and Path(path).stem.lower() != Path(rel[:-5]).stem.lower():
                bad.append(f"meta pekar på annan fil: {rel} -> {path}")
            if rel[:-5] not in names:
                src = [rel[:-5].rsplit(".", 1)[0] + e for e in BUILT]
                (warn if any(s in names for s in src) else bad).append(f"meta utan fil: {rel}")
        elif p.suffix in TEXT:
            t = p.read_text(encoding="utf-8", errors="replace")
            refs[rel] = REF.findall(t)
            if p.suffix not in (".gproj", ".layer") and rel + ".meta" not in names:
                bad.append(f"saknar .meta: {rel}")
            if p.suffix == ".emat" and "{" not in t.replace("{\n}", "").replace("{\r\n}", ""):
                bad.append(f"tomt material: {rel}")
        elif p.suffix in BUILT and rel[:-4] + BUILT[p.suffix] not in names:
            bad.append(f"inte importerad i Workbench än: {rel}")
    return own, refs, bad, warn


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    mod = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "mod/SkandinaviskaObjekt"
    own, refs, bad, warn = scan(mod)
    bad += ["Game Master-bild " + f for f in bildmeta.fel(mod / bildmeta.REL)]
    bad += ["större bild än tools/bantning/plan.json säger: " + f for f in banta.stora(mod)]
    game = {}
    for f in wb.Install().game_addons.rglob("resourceDatabase.rdb"):
        game.update({g: p for p, g in rdb.parse_rdb(f).items()})
    used = collections.Counter()
    for f, rs in refs.items():
        for g, p in rs:
            if f == "addon.gproj" or not p:
                continue                       # komponent-id, inte en resurs
            used[g] += 1
            if g not in own and g not in game:
                bad.append(f"okänd referens i {f}: {{{g}}}{p}")
    dep = re.search(r"Dependencies\s*\{([^}]*)\}", (mod / "addon.gproj").read_text(encoding="utf-8"))
    deps = re.findall(r'"([0-9A-F]{16})"', dep.group(1)) if dep else []
    if deps != [BASE]:
        bad.append(f"beroenden är inte bara grundspelet: {deps}")
    size = collections.defaultdict(lambda: [0, 0])
    for p in mod.rglob("*"):
        if p.is_file():
            size[p.suffix][0] += 1
            size[p.suffix][1] += p.stat().st_size
    print(f"Addon: {mod}\nBeroenden: {deps}\nEgna resurser: {len(own)}, spelets: {len(game)}")
    for k, (n, b) in sorted(size.items(), key=lambda x: -x[1][1]):
        print(f"  {k:8} {n:4} st {b / 1e6:8.1f} MB")
    for title, rows in (("FEL", bad), ("VARNING", warn)):
        print(f"\n{title}: {len(rows)}")
        for r in sorted(set(rows)):
            print("  " + r)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
