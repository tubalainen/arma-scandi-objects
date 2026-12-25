r"""Kopierar arbetsmappen till den här klonen. Arbetsmappen läses bara.

    python tools\synka.py <arbetsmappen>

Allt innehåll följer med utom det som står i UTAN. Filer som skrevs de senaste två minuterna väntar till nästa gång.
Avslutar med fel, utan att röra klonen, om en textfil ser ut att innehålla en nyckel, en e-postadress eller en användarmapp.
"""
import fnmatch, re, shutil, sys, time
from pathlib import Path

HIT = Path(__file__).resolve().parents[1]
FRAN = Path(sys.argv[1]).resolve()
MAPPAR = ("mod", "skarmbilder", "tools", "objektlista", "speltest", "utstallning")
UTAN = [
    # testvärldar och felsökningshus
    "*/Worlds/*", "*/mod/*[Dd]ebug*", "*/mod/*_dbg_*",
    # hör till ett annat repo
    "*/tools/wb_fix/*",
    # cache
    "*.rdb", "*.pyc", "*__pycache__*", "*.log",
]
# bildkällor som ligger i arbetsmappens .tmp
MOTIV = [".tmp/tavlor/src/*", ".tmp/tavlor/src2/*", ".tmp/sexhus/ai/*.png", ".tmp/station/affisch.png", ".tmp/vattentorn/tex/koppar_raw.png"]
TEXT = {".py", ".ps1", ".json", ".txt", ".md", ".c", ".et", ".emat", ".meta", ".layer", ".conf", ".gproj", ".csv", ".html", ".xml", ".yml", ".ini"}
HEMLIGT = re.compile(
    r"gh[opsu]_\w{30}|github_pat_|\bsk-[\w-]{20}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|Bearer [\w.-]{16}"
    r"|(?:password|passwd|api[_-]?key|token|secret)[\"']?\s*[:=]\s*[\"'][^\"'\s]{8,}"
    r"|[\w.+-]+@[\w-]+\.(?:com|se|net|org)\b|[Uu]sers[\\/]+\w+|\b(?:192\.168|10\.\d+)\.\d+\.\d+\b", re.I)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ut = {}
    for p in [*FRAN.glob("*"), *(q for d in MAPPAR for q in (FRAN / d).rglob("*"))]:
        r = p.relative_to(FRAN).as_posix()
        if p.is_file() and not any(fnmatch.fnmatchcase("/" + r, u) for u in UTAN):
            ut[r] = p
    for g in MOTIV:
        for p in FRAN.glob(g):
            if p.is_file():
                ut["motiv/" + p.name] = p
    fel, vantar = [], []
    nu = time.time()
    for r, p in list(ut.items()):
        s = p.stat()
        if nu - s.st_mtime < 120:
            vantar.append(r)
            ut[r] = p = HIT / r            # behåll den version som redan ligger i repot
            if not p.exists():
                del ut[r]
                continue
        if s.st_size > 95e6:
            fel.append(f"för stor för GitHub: {r}")
        if p.suffix.lower() in TEXT:
            t = p.read_text(encoding="utf-8", errors="replace")
            fel += [f"granska: {r}:{t.count(chr(10), 0, m.start()) + 1}: {m[0][:60]}" for m in HEMLIGT.finditer(t)]
    if fel:
        print(*fel, sep="\n")
        sys.exit("Inget kopierat.")
    egna = Path(__file__).read_bytes()
    data = {r: p.read_bytes() for r, p in ut.items() if HIT in p.parents}
    for d in (*MAPPAR, "motiv"):       # borttaget i arbetsmappen ska försvinna här också
        shutil.rmtree(HIT / d, ignore_errors=True)
    for r, p in ut.items():
        (HIT / r).parent.mkdir(parents=True, exist_ok=True)
        if r in data:
            (HIT / r).write_bytes(data[r])
        else:
            shutil.copyfile(p, HIT / r)
    (HIT / "tools/synka.py").write_bytes(egna)
    print(len(ut), "filer,", round(sum((HIT / r).stat().st_size for r in ut) / 1e6, 1), "MB")
    print("väntar till nästa gång:", vantar or "inget")


if __name__ == "__main__":
    main()
