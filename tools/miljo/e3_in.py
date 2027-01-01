r"""Etapp 3 (ärende 17): lägger de provade objekten i modden i ett arbetsträd, aldrig i den delade mod\.

    python tools\miljo\e3_in.py <arbetsträd> [torr]     torr = kontrollerar och räknar, skriver inget
Körs efter proven och listbilderna: provaddonet måste ha .xob, .edds och bilder. Kan köras om; raderna läggs bara till en gång."""
import io
import json, re, shutil, sys
from PIL import Image
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e3_prov as T  # noqa: E402
K, X, g, dampa = T.K, T.X, T.K.gor_e, T.K.dampa
BILD = "UI/Textures/EditorPreviews/SkandinaviskaObjekt"
S = "tools/miljo/e3_texter.py"
OSM = {"Glasskiosk": "amenity=ice_cream + building=kiosk", "Kraftlykt": "vid sommarstugor och uteplatser, augusti", "Skogstroll": "tourism=artwork (i skogen)", "Vardkas": "historic=beacon (på höjder vid kusten)", "Sjojungfru": "tourism=artwork + artwork_type=statue (vid strand)",
       "Sjomansminne": "historic=memorial (vid hamn)", "Kummel": "man_made=cairn (vid kust)", "Grav": "landuse=cemetery"}


def textfil(p, ny):
    """Läser, ändrar och skriver tillbaka med filens egna radslut."""
    b = p.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in b else "\n"
    t = ny(b.replace("\r\n", "\n"))
    return t.replace("\n", nl).encode("utf-8")


def en(t, a, b):
    assert t.count(a) == 1, (t.count(a), a)
    return t.replace(a, b)


def lzw(f):
    """Samma bildpunkter, mindre fil. LZW ligger redan i över hundra av moddens texturer, så Workbench läser den."""
    im, u = Image.open(f), io.BytesIO()
    im.save(u, "TIFF", compression="tiff_lzw")
    ny = Image.open(io.BytesIO(u.getvalue()))
    assert ny.mode == im.mode and ny.tobytes() == im.tobytes(), f.name
    return min(u.getvalue(), f.read_bytes(), key=len)


def main(rot, torr):
    rot = Path(rot).resolve()
    assert (rot / ".git").exists() and rot != K.ROOT, "ska vara ett arbetsträd, inte den delade mappen"
    mod, namn, fel, ut = rot / "mod/SkandinaviskaObjekt", {**X.STRUCTURES, **X.PROPS}, [], {}
    kalla = [f for d in ("Assets", "Prefabs", "UI") for f in (K.SRC / d).rglob("*") if f.is_file()]
    lan = {f"{T.A}/Data/SO_Miljo_{n}{s}" for n in T.LAN for s in (".emat", ".emat.meta")}
    for f in kalla:
        r = f.relative_to(K.SRC).as_posix()
        if r in lan or r.startswith("Prefabs/Prov/") or r.startswith("Assets/") and not (K.IN / r).exists() and f.suffix not in (".xob", ".edds"):       # lånat från etapp 2, finns redan i modden
            continue
        if f.suffix in (".xob", ".edds") and not r.startswith("UI/") and not (K.IN / (r + ".meta")).exists():
            if not (mod / r).exists():
                fel.append(f"okänd byggd fil {r}")
            continue
        b = lzw(f) if f.suffix == ".tif" else f.read_bytes()
        if (mod / r).exists() and (mod / r).read_bytes() != b and "SO_Miljo_" not in r and f.stem.split(".")[0] not in namn and not r.startswith("Assets/"):
            fel.append(f"skriver över {r}")
        ut[r] = b
    for f in K.IN.rglob("*"):                                               # varje modell och textur ska vara byggd
        if f.suffix in (".fbx", ".tif") and not (K.SRC / f.relative_to(K.IN)).with_suffix(".xob" if f.suffix == ".fbx" else ".edds").exists():
            fel.append(f"inte byggd: {f.name}")
    dampa.MOD = mod
    for f in sorted(K.IN.rglob("*.emat")):                                  # provat utseende = det som ligger i modden
        if dampa.rakna(f.relative_to(K.IN).as_posix(), f.read_bytes().decode("utf-8")) is not None:
            fel.append(f"dampa.py skulle ändra {f.name}: lägg den dämpade färgen i gen_e3.py")
    for q in K.SKRIPTEN[1:]:
        ut[q] = (K.HERE / "skript" / Path(q).name).read_bytes()
    g.kalla(mod)
    ur = g.G.data
    g.G.data = lambda r: (K.IN / r).read_bytes() if (K.IN / r).exists() else ur(r)
    g.las.cache_clear()
    k = "".join(f"  EntityTemplateResourceClass {p}{'' if p == 'PC' else ' : PC'} {{\n  }}\n" for p in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    poster, matt = [], []
    for so, titel in namn.items():
        rel, e = T.rel(so[3:]), T.erel(so[3:])
        res, (lo, hi) = K.gref(rel, K.IN), T.matt(so[3:])
        bild = f'{{{K.gid("BILD" + so)}}}{BILD}/{so}.edds'
        for s in (".edds", ".edds.meta"):
            if f"{BILD}/{so}{s}" not in ut:
                fel.append(f"listbild saknas: {so}{s}")
        eres = f'{{{g.guid(rel, "META")}}}{e}'
        ut[e] = g.gor(res, titel, 107, bild, lo, hi, 401100).encode("utf-8")
        ut[e + ".meta"] = f'MetaFileClass {{\n Name "{eres}"\n Configurations {{\n{k} }}\n}}'.encode()
        poster.append(eres)
        matt.append(f"M|{res}|StaticModelEntity|1|{' '.join(f'{x:.4f}' for x in lo)}|{' '.join(f'{x:.4f}' for x in hi)}")
    conf = "Configs/Editor/PlaceableEntities/SkandinaviskaObjekt.conf"

    def reg(t):
        i = t.rindex(" }\n}")
        return t[:i] + "".join(f'  "{p}"\n' for p in poster if p not in t) + t[i:]
    ut[conf] = textfil(mod / conf, reg)
    delat = {}
    delat["tools/gm/matt.txt"] = textfil(rot / "tools/gm/matt.txt", lambda t: "".join(r + "\n" for r in t.splitlines() if r.split("|")[1:2] == [] or r.split("|")[1] not in {m.split("|")[1] for m in matt}) + "\n".join(matt) + "\n")

    def gmo(t):
        if "SO_Skogstroll" in t:
            return t
        rad = lambda D: "".join(f"  {json.dumps(a)}: {json.dumps(b, ensure_ascii=False)},\n" for a, b in D.items())
        t = en(t, '(paving, 128 x 52 m)",\n', '(paving, 128 x 52 m)",\n' + rad(X.STRUCTURES))
        return en(t, '  "SO_Syrenbersa": "Syrenberså (lilac arbour)",\n', '  "SO_Syrenbersa": "Syrenberså (lilac arbour)",\n' + rad(X.PROPS))
    delat["tools/gm/gm_objekt.py"] = textfil(rot / "tools/gm/gm_objekt.py", gmo)

    def kat(t):
        if "SO_Skogstroll" in t:
            return t
        rader = "    # etapp 3 (ärende 17)\n"
        for so, titel in namn.items():
            anm = X.KATALOG.get(so) or next((v for q, v in X.KATALOG.items() if so.startswith(q)), X.KATALOG["SO_Gravlykta_Jarn"] if so in X.PROPS else X.KATALOG["SO_Kraftlyktor"])
            anm += " Följer markens lutning." if so in X.PROPS else " Står alltid lodrätt."
            osm = next(v for q, v in OSM.items() if so[3:].startswith(q))
            rund = so[3:].startswith(("Kummel", "Vardkas", "Grav"))
            rader += f'    "{so}": dict(OBJ, namn={json.dumps(titel.rsplit(" (", 1)[0], ensure_ascii=False)}, osm=[{json.dumps(osm, ensure_ascii=False)}], front=0, {"ingen_front=True, " if rund else ""}status="skript", bevis=MILJO3, anm={json.dumps(anm, ensure_ascii=False)}),\n'
        t = en(t, "    # sex hustyper (ärende 14, tools/nyahus)\n", rader + "    # sex hustyper (ärende 14, tools/nyahus)\n")
        i = t.index("NYH = dict(")
        return t[:i] + 'MILJO3 = "Provad av skript i Workbench och med server och en klient i taget 2026-12-31."\n' + t[i:]
    delat["tools/objektlista/katalog.py"] = textfil(rot / "tools/objektlista/katalog.py", kat)
    for p in ("tools/gm/gm_objekt.py", "tools/objektlista/katalog.py"):
        compile(delat[p], p, "exec")
    nya = {r: b for r, b in ut.items() if not (mod / r).exists() or (mod / r).read_bytes() != b}
    print("objekt", len(namn), "| filer till modden", len(nya), f"{sum(map(len, nya.values())) / 1e6:.0f} MB | fel", len(fel), *fel, sep="\n  ")
    if torr or fel:
        return bool(fel)
    for bas, D in ((mod, nya), (rot, delat)):
        for r, b in D.items():
            (bas / r).parent.mkdir(parents=True, exist_ok=True)
            (bas / r).write_bytes(b)
    print("skrivet i", rot)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main(sys.argv[1], "torr" in sys.argv[2:]))
