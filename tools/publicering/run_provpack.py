r"""Packar den publika kopian i kö-slotten nordic-publik. Publicerar bara med "publicera <version> <fil med ändringskommentar>",
och det körs bara när ägaren har sagt ja till just den versionen.
Väntar tills kön och go.txt säger vår tur, bygger kopian, packar, tar bort köraden. Med "oppna" öppnas kopian i Workbench direkt efteråt."""
import collections, ctypes.wintypes, os, re, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT.parent / "workbench-api-baseline/tools"
Q, GO, ME = Path("Q:/Claude/wb/queue.txt"), Path("Q:/Claude/wb/go.txt"), "nordic-publik"
UT, PACK = ROOT / ".tmp/publik/SkandinaviskaObjekt", ROOT / ".tmp/publik_packad/SkandinaviskaObjekt"
sys.path.insert(0, str(KIT))
_b = ctypes.create_unicode_buffer(260)
ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, _b)            # Dokument, som kan ligga i Dropbox
LOGGAR = Path(_b.value) / "My Games/ArmaReforgerWorkbench/logs"

KLART = ("Addon processing successful", "Publishing successful")           # "Project uploaded successfully" räcker inte: Workshop behandlar sedan filen i 7 till 30 min och kan underkänna den


def rows():
    return [r for r in Q.read_bytes().decode("utf-8", "surrogateescape").splitlines() if r.strip() and not r.startswith("#")]


def oppna():
    """Öppnar den publika kopian i Workbench för ägaren, med ägarens egen profil. Låset följer fönstret. Ägaren trycker själv på Publish."""
    import wb
    i = wb.Install()
    with wb.WorkbenchLock(Path("Q:/Claude/wb/wb.lock"), ME) as lock:
        p = wb.launch(i, ["-gproj", str(UT / "addon.gproj"), "-addonsDir", str(i.game_addons), "-wbModule=ResourceManager"])
        lock.hand_over(p.pid)
    for _ in range(40):
        time.sleep(3)
        t = [x for _, x in wb.windows(p.pid)]
        if any("Resource" in x for x in t) or p.poll() is not None:
            break
    print("ÖPPET pid", p.pid, "avslutat" if p.poll() is not None else t, flush=True)


def publicera(version, kommentar):
    """Laddar upp det packade som en ny version. Beskrivning, taggar, licens och synlighet anges inte: Workbench hämtar de förra.
    Workbench svarar 0 även när det misslyckas, så loggen avgör. Ägarens egen profil används, för där finns inloggningen."""
    import wb
    fil = Path(kommentar).resolve()
    bilder = []                                 # skarmbilder\ (1920x1080 jpg) och omslag.jpg bredvid ändringstexten byts också
    if (fil.parent / "skarmbilder").is_dir() and any((fil.parent / "skarmbilder").iterdir()):
        bilder += ["-publishAddonScreenshots", str(fil.parent / "skarmbilder")]
    if (fil.parent / "omslag.jpg").exists():
        bilder += ["-publishAddonPreviewImage", str(fil.parent / "omslag.jpg")]
    i = wb.Install()
    fore = set(LOGGAR.glob("logs_*"))
    with wb.WorkbenchLock(Path("Q:/Claude/wb/wb.lock"), ME):
        p = wb.launch(i, ["-wbModule=ResourceManager", "-gproj", str(UT / "addon.gproj"), "-addonsDir", str(i.game_addons), "-publishAddon",
                          "-publishAddonDir", str(PACK), "-publishAddonVersion", version, "-publishAddonChangeNoteFile", str(fil), *bilder])
        print("UPPLADDNING", version, "pid", p.pid, flush=True)
        slut, t = time.time() + 4500, ""
        while p.poll() is None and time.time() < slut:
            time.sleep(3)
            ny = sorted(set(LOGGAR.glob("logs_*")) - fore)
            t = (ny[0] / "console.log").read_text(encoding="utf-8", errors="replace") if ny and (ny[0] / "console.log").exists() else ""
            if any(k in t for k in KLART) or "Uploading failed" in t or "Failed to publish" in t or "Addon processing on Workshop side failed" in t:
                break
        try:
            p.wait(180)
        except subprocess.TimeoutExpired:
            p.kill()                                # den Workbench som startades här, inget annat
            p.wait()
        ny = sorted(set(LOGGAR.glob("logs_*")) - fore)
        t = (ny[0] / "console.log").read_text(encoding="utf-8", errors="replace") if ny else ""
    for ln in t.splitlines():
        if re.search(r"publish|upload|backend|bundle|identity", ln, re.I):
            print("  ", ln[:220])
    ok = any(k in t for k in KLART) and "Uploading failed" not in t and "Failed to publish" not in t
    print("PUBLICERAD" if ok else "INTE PUBLICERAD", version, "logg", ny and ny[0], flush=True)
    return 0 if ok else 5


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
        time.sleep(3)
    else:
        print("ingen tur inom 9 h")
        return 4
    try:
        g = subprocess.call([sys.executable, str(ROOT / "tools/publicering/bygg_publik.py")])
        print("GRANSKNING", g, flush=True)
        c = subprocess.call([sys.executable, str(KIT / "wb.py"), "pack", str(UT), str(PACK), "--session", ME], cwd=ROOT)
        print("PACK exit", c, flush=True)
        if c == 0 and "oppna" in sys.argv:
            oppna()
        if c == 0 and "publicera" in sys.argv:
            k = sys.argv.index("publicera")
            c = publicera(*sys.argv[k + 1:k + 3]) if g == 0 else 6
    finally:
        b = Q.read_bytes().splitlines(keepends=True)
        Q.write_bytes(b"".join(x for x in b if not x.startswith(ME.encode())))
    import pak
    m, o = pak.entries(str(PACK / "data.pak"))
    print("PAK", round((PACK / "data.pak").stat().st_size / 1e6, 1), "MB", dict(collections.Counter(os.path.splitext(f)[1] for f, *_ in o)))
    return c


if __name__ == "__main__":
    raise SystemExit(main())
