r"""Gör en publik kopia av addonet: utan undantagen i undantag.json och utan källfiler som inte är importerade.
Ordinarie addonet läses bara. Samma GUID:er, så kopian ÄR modden när den packas och publiceras.

    python tools\publicering\bygg_publik.py            -> .tmp\publik\SkandinaviskaObjekt + granskning
Packa sedan i en egen kö-slot: python ..\workbench-api-baseline\tools\wb.py pack .tmp\publik\SkandinaviskaObjekt .tmp\publik_packad\SkandinaviskaObjekt
"""
import fnmatch, json, re, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MOD, UT = ROOT / "mod/SkandinaviskaObjekt", ROOT / ".tmp/publik/SkandinaviskaObjekt"
REF = re.compile(r'"\{([0-9A-F]{16})\}([^"]+)"')

SKYLT = "Assets/Structures/Houses/Nordic/Skola/Data/SO_Skola_Text_A.tif"
SKYLT_RUTA = (621, 555, 986, 712)               # rutan för SKOLA, ur tools\\skola\\make_klotter.py


def strip(text, gone):
    """Ta bort barnentiteter ('Klass [namn] : "{GUID}..." {' ... '}') vars prefab är borttagen."""
    out, skip, indent, n = [], False, "", 0
    for line in text.splitlines(keepends=True):
        if skip:
            skip = line.rstrip() != indent + "}"
            continue
        m = re.match(r'(\s*)[\w ]+ : "\{([0-9A-F]{16})\}[^"]*" \{(\s*\})?\s*$', line)
        if m and m.group(1) and m.group(2) in gone:
            n += 1
            indent, skip = m.group(1), not m.group(3)
            continue
        out.append(line)
    assert not skip, "block utan slut"
    return "".join(out), n


def skylt():
    """SKOLA-skylten delar textur med klottret (Tubalainen, snopp, snippa, hjärtat). Kopian får en textur med bara
    skylten: samma GUID, resten svart. Workbench bygger .edds, den sparas i ersatt\\."""
    from PIL import Image, ImageChops
    tif, sparad = UT / SKYLT, HERE / "ersatt" / Path(SKYLT).name
    im = Image.open(tif)
    ren = Image.new(im.mode, im.size)
    ren.paste(im.crop(SKYLT_RUTA), SKYLT_RUTA)
    ren.save(tif)
    edds = tif.with_suffix(".edds")
    edds.unlink()                               # den gamla innehåller namnen och får aldrig följa med
    if sparad.exists() and sparad.with_suffix(".edds").exists() and not ImageChops.difference(Image.open(sparad).convert("RGB"), ren.convert("RGB")).getbbox():
        shutil.copyfile(sparad.with_suffix(".edds"), edds)
        print("BYTT   skolskyltens textur: bara SKOLA")
        return True
    print("FEL    skolskyltens rena textur är inte importerad än: importera kopians tif i Workbench och lägg tif + edds i ersatt\\. Kopian får inte publiceras.")
    return False


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = json.loads((HERE / "undantag.json").read_text(encoding="utf-8"))
    val = cfg["grupper"]
    subprocess.run([sys.executable, str(HERE.parent / "ljus/dampa.py")], check=True)      # husens generatorer skriver ljusa färger
    # Game Master-fliken: E_-filerna pekar ut husens barn med ID och skrivs om när hus byggts om (gör inget om fliken inte är installerad)
    subprocess.run([sys.executable, str(HERE.parent / "gm/run_gm.py"), "nu", "uppdatera"], check=True)
    if UT.exists():
        shutil.rmtree(UT)
    shutil.copytree(MOD, UT, ignore=shutil.ignore_patterns("resourceDatabase.rdb"))
    gp = UT / "addon.gproj"                     # bara visningsnamnet byts, i kopian; ID och GUID rörs aldrig
    gp.write_bytes(re.sub(rb'TITLE "[^"]*"', b'TITLE "' + cfg["titel"].encode() + b'"', gp.read_bytes()))
    files = {p.relative_to(UT).as_posix(): p for p in UT.rglob("*") if p.is_file()}
    guid = {}
    for r, p in files.items():
        if r.endswith(".meta") and (m := REF.search(p.read_text(encoding="utf-8"))):
            guid[r[:-5]] = (m.group(1), m.group(2))
    by_name = {Path(r).name: g for r, g in guid.items()}
    drop, byt = set(), []
    for namn, g in val.items():
        if g["med"]:
            print(f"MED    {namn}: {g['text']} ({g['beslut']})")
            continue
        hit = {r for r in files if any(fnmatch.fnmatchcase(r, "*" + f.lstrip("*")) for f in g["filer"])
               and not any(fnmatch.fnmatchcase(r, f) for f in g.get("utom", []))}
        for a, b in g.get("byt", {}).items():
            byt.append((by_name[a], [by_name[x] for x in ([b] if isinstance(b, str) else b)]))
        print(f"UTAN   {namn}: {g['text']}, {len(hit)} filer ({g['beslut']})")
        drop |= hit
    for r in files:                             # pågående arbete i andra trådar: källor utan byggd fil
        for src, built in ((".tif", ".edds"), (".fbx", ".xob")):
            if r.endswith(src) and r[:-4] + built not in files:
                drop |= {r, r + ".meta"} & set(files)
                print("UTAN   ej importerad:", r)
    gone = {guid[r][0] for r in drop if r in guid} - {x[0] for _, b in byt for x in b}
    for r in drop:
        files[r].unlink()
    total = 0
    for r, p in files.items():
        if r in drop or p.suffix not in (".et", ".layer"):
            continue
        t0 = t = p.read_bytes().decode("utf-8")
        for a, b in byt:
            b = min((x for x in b if x[0] not in gone), key=lambda x: t.count(x[0]), default=None)   # den som huset har minst av
            if b and a[0] in t:
                print(f"BYTT   {Path(a[1]).stem} -> {Path(b[1]).stem} i {Path(r).stem}")
                t = t.replace("{%s}%s" % a, "{%s}%s" % b)
        t, n = strip(t, gone)
        if t != t0:
            p.write_bytes(t.encode("utf-8"))
            print(f"ÄNDRAD {r}: {n} barn borttagna")
            total += n
    for d in sorted((d for d in UT.rglob("*") if d.is_dir()), key=lambda d: -len(d.parts)):
        if not any(d.iterdir()):
            d.rmdir()
    print(f"\n{len(drop)} filer utanför, {total} barnentiteter borttagna\n")
    ok = val["personklotter"]["med"] or skylt()     # skylten behöver bara rensas när klottret är undantaget
    return subprocess.call([sys.executable, str(HERE / "kontroll.py"), str(UT)]) or int(not ok)


if __name__ == "__main__":
    raise SystemExit(main())
