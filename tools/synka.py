r"""Kopierar det som får vara publikt från arbetsmappen till den här klonen. Arbetsmappen läses bara.

    python tools\synka.py <arbetsmappen>

Bara färdiga delar står i MED. Lägg till en rad när ett nytt objekt är klart och kontrollerat i Workbench,
och gå igenom det nya mot UTAN innan du committar.
"""
import fnmatch, shutil, sys
from pathlib import Path

HIT = Path(__file__).resolve().parents[1]
FRAN = Path(sys.argv[1]).resolve()
M = "mod/SkandinaviskaObjekt/"
S = "Structures/"
MED = [
    "NOTES.md", "CLAUDE.md", "prototyp-rapport.md",
    "tavlor_oversikt.png", "rekvisita2_oversikt.png", "socialmoderaterna.png",
    "skarmbilder/*.png", "skarmbilder/villa/*", "skarmbilder/visning/*",
    M + "addon.gproj", M + "Worlds/SO_Test*.ent*", M + "Worlds/SO_Test*_Layers/default.layer",
    M + "Worlds/SO_Test_GM_Layers/smahus.layer",
    M + "Assets/Props/Decorations/**/*", M + "Prefabs/Props/Decorations/**/*",
    M + "Assets/" + S + "Cultural/Nordic/Kyrka/**/*", M + "Prefabs/" + S + "Cultural/Nordic/**/*",
    *[M + "Assets/" + S + f"Houses/Nordic/{d}/**/*" for d in ("Falu", "Lamellhus", "Smahus", "Villa60")],
    M + "Prefabs/" + S + "Houses/Nordic/**/*",
    "tools/*.py", "tools/*.ps1", "tools/*.json", "tools/*.txt",
    *[f"tools/{d}/*" for d in ("blender", "kyrka", "plugins", "smahus", "tavlor")],
]
UTAN = [
    # byggt av eller kopierat ur spelets egna filer (skripten återskapar dem ur din egen installation)
    "*/Decorations/*_BCR.tif", "*/Decorations/*_BCR.edds", "*/SO_Kyrka_EXT_MLOD_BCR.tif", "*/SO_Kyrka_EXT_MLOD_BCR.edds",
    "*_furniture_sv.et", "*/Houses/Nordic/Base/*_Sv.et", "*/Villa60/Base/*_Sv.et",
    "*/SO_Kyrka_Landsort.et", "*/SO_Kyrka_Landsort_furniture.et", "*/SO_Garage_*_furniture.et",
    # väntar på ägarens beslut
    "*Arvika*", "*arvika*", "*Skola*",
    # cache
    "*.rdb", "*.pyc", "*__pycache__*",
]
# motiven: egna och fria bilder, utan spelets textur runt om
MOTIV = [".tmp/tavlor/src/*", ".tmp/tavlor/src2/*"]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ut = {}
    for g in MED:
        for p in FRAN.glob(g):
            r = p.relative_to(FRAN).as_posix()
            if p.is_file() and not any(fnmatch.fnmatchcase("/" + r, "*" + u.lstrip("*")) for u in UTAN):
                ut[r] = p
    for g in MOTIV:
        for p in FRAN.glob(g):
            if p.is_file() and "arvika" not in p.name.lower():
                ut["motiv/" + p.name] = p
    for d in ("mod", "motiv", "skarmbilder"):       # borttaget i arbetsmappen ska försvinna här också
        shutil.rmtree(HIT / d, ignore_errors=True)
    for r, p in ut.items():
        (HIT / r).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, HIT / r)
    print(len(ut), "filer,", round(sum(p.stat().st_size for p in ut.values()) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
