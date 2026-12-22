r"""Provpackar den publika kopian i kö-slotten nordic-publik. Publicerar INGENTING.
Väntar tills kön och go.txt säger vår tur, bygger kopian, packar, tar bort köraden."""
import collections, os, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT.parent / "workbench-api-baseline/tools"
Q, GO, ME = Path("Q:/Claude/wb/queue.txt"), Path("Q:/Claude/wb/go.txt"), "nordic-publik"
UT, PACK = ROOT / ".tmp/publik/SkandinaviskaObjekt", ROOT / ".tmp/publik_packad/SkandinaviskaObjekt"
sys.path.insert(0, str(KIT))


def rows():
    return [r for r in Q.read_bytes().decode("utf-8", "surrogateescape").splitlines() if r.strip() and not r.startswith("#")]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    end = time.time() + 9 * 3600
    while time.time() < end:
        r = rows()
        if not any(x.split("|")[0].strip() == ME for x in r):
            print("köraden är borta, avbryter")
            return 3
        if r[0].split("|")[0].strip() == ME and GO.read_text(errors="replace").lstrip("\ufeff").split("|")[0].strip() == ME:
            break
        time.sleep(20)
    else:
        print("ingen tur inom 9 h")
        return 4
    try:
        print("GRANSKNING", subprocess.call([sys.executable, str(ROOT / "tools/publicering/bygg_publik.py")]), flush=True)
        c = subprocess.call([sys.executable, str(KIT / "wb.py"), "pack", str(UT), str(PACK), "--session", ME], cwd=ROOT)
        print("PACK exit", c)
    finally:
        b = Q.read_bytes().splitlines(keepends=True)
        Q.write_bytes(b"".join(x for x in b if not x.startswith(ME.encode())))
    import pak
    m, o = pak.entries(str(PACK / "data.pak"))
    print("PAK", round((PACK / "data.pak").stat().st_size / 1e6, 1), "MB", dict(collections.Counter(os.path.splitext(f)[1] for f, *_ in o)))
    return c


if __name__ == "__main__":
    raise SystemExit(main())
