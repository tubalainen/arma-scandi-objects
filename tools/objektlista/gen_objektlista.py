r"""Lista över moddens hus och objekt för kartgeneratorn och importören. Läser bara modden, ändrar inget i den.

    python tools\objektlista\gen_objektlista.py          -> objektlista\objekt.json + objektlista\objektlista.md
    python tools\objektlista\gen_objektlista.py --kontroll    jämför statiska mått med mätningar i Workbench

Mått, GUID, klass och höjdläge läses ur prefaberna (arv till .xob, gränserna efter HEAD). Handskrivet: katalog.py.
matning.json (run_objektlista.py) går före statiska värden. Kör om när som helst, nya prefabs kommer med av sig själva.
"""
import fnmatch, json, math, re, struct, sys
from datetime import date
from functools import lru_cache
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MOD = ROOT / "mod/SkandinaviskaObjekt"
DATA = Path(r"Q:\Program Files (x86)\Steam\steamapps\common\Arma Reforger\addons\data")
UT = ROOT / "objektlista"
sys.path[:0] = [str(HERE), str(ROOT.parent / "workbench-api-baseline/tools")]
import pak  # noqa: E402
from katalog import DELAR, KATALOG  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8")
RELATIVE_Y = 0x80000
STATUS = {"speltestad": "Provad i spelet", "skript": "Provkörd av skript i spelet", "delvis": "Delvis provad i spelet", "fel": "Provad i spelet, fel att rätta", "bilder": "Bara bilder i Workbench", "otestad": "Inte testad", "planerad": "Planerad, finns inte i modden än"}


@lru_cache(None)
def index():
    ix = {}
    for p in sorted(DATA.glob("*.pak")):
        m, out = (lambda r: r if isinstance(r[0], (bytes, memoryview)) or hasattr(r[0], "find") else (r[1], r[0]))(pak.entries(str(p)))
        for full, o, cs, us in out:
            ix[full.lower()] = (m, o, cs, us)
    return ix


@lru_cache(None)
def data(rel):
    f = MOD / rel
    if f.exists():
        return f.read_bytes()
    e = index().get(rel.lower())
    return pak.read(*e) if e else None


@lru_cache(None)
def prefab(rel, depth=0):
    """(klass, xob, relative_y, arvskedja) genom arvet: närmast prefaben vinner."""
    b = data(rel)
    if b is None or depth > 12:
        return None, None, None, (rel + " SAKNAS",)
    t = b.decode("utf-8", "replace")
    m = re.match(r'\s*(\w+)(?:\s+\w+)?(?: : "\{[0-9A-F]{16}\}([^"]+)")?', t)
    up = prefab(m.group(2), depth + 1) if m.group(2) else (None, None, None, ())
    x = re.search(r'^  MeshObject "[^"]*"[^\n]*\{(.*?)^  \}', t, re.S | re.M)
    x = x and re.search(r'^   Object "\{[0-9A-F]+\}([^"]+\.xob)"', x.group(1), re.M)
    fl = re.search(r"^ Flags (0x[0-9A-Fa-f]+|\d+) (0x[0-9A-Fa-f]+|\d+)", t, re.M)
    rel_y = up[2]
    if fl:
        s, c = (int(v, 0) for v in fl.groups())
        rel_y = True if s & RELATIVE_Y else False if c & RELATIVE_Y else rel_y
    return m.group(1), x.group(1) if x else up[1], rel_y, (rel,) + up[3]


def bounds(xob):
    b = data(xob) if xob else None
    i = b.find(b"HEAD") if b else -1
    return [round(v, 3) for v in struct.unpack_from("<6f", b, i + 12)] if i >= 0 else None


def samling(rel):
    """Gränser för en prefab utan egen modell: barnens lådor med deras läge och vridning (bara barn i första ledet)."""
    t, a = data(rel).decode("utf-8"), []
    for m in re.finditer(r'^  \w+(?: \w+)? : "\{[0-9A-F]+\}([^"]+)" \{\n(.*?)^  \}', t, re.S | re.M):
        b, c = bounds(prefab(m.group(1))[1]), re.search(r"^   coords (\S+) (\S+) (\S+)", m.group(2), re.M)
        if not b:
            return None
        x, y, z = map(float, c.groups()) if c else (0, 0, 0)
        v = re.search(r"^   angles \S+ (\S+)", m.group(2), re.M)
        v = math.radians(float(v.group(1)) if v else 0)
        for i in range(8):
            h = [b[j + 3 * (i >> j & 1)] for j in range(3)]
            a.append((x + h[0] * math.cos(v) + h[2] * math.sin(v), y + h[1], z - h[0] * math.sin(v) + h[2] * math.cos(v)))
    return [round(f(p[j] for p in a), 3) for f in (min, max) for j in range(3)] if a else None


def poster():
    matt = json.loads((HERE / "matning.json").read_text(encoding="utf-8")) if (HERE / "matning.json").exists() else {}
    und = json.loads((ROOT / "tools/publicering/undantag.json").read_text(encoding="utf-8"))["grupper"]
    bort = [f for g in und.values() if not g["med"] for f in g["filer"]]
    hus, delar, saknar, sedda = [], [], [], set()
    for f in sorted((MOD / "Prefabs").rglob("*.et")):
        rel, stem = f.relative_to(MOD).as_posix(), f.stem
        meta = f.with_name(f.name + ".meta")
        g = re.search(r'Name "\{([0-9A-F]{16})\}', meta.read_text(encoding="utf-8")) if meta.exists() else None
        post = {"namn": stem, "prefab": rel, "guid": g and g.group(1), "resurs": g and f"{{{g.group(1)}}}{rel}",
                "publik": not any(fnmatch.fnmatchcase(rel, "*" + p.lstrip("*")) for p in bort)}
        typ = next((t for p, t in DELAR if re.search(p, rel)), None)
        if typ and stem not in KATALOG:
            delar.append(dict(post, typ=typ))
            continue
        kl, xob, rel_y, kedja = prefab(rel)
        b = bounds(xob) if xob else samling(rel)
        k = KATALOG.get(stem)
        sedda.add(stem)
        m = matt.get(stem, {})
        post.update(klass=kl, relative_y=bool(m.get("relative_y", rel_y)), modell=xob, matt_kalla=("läst ur modellfilen" if xob else "beräknad av delarnas mått") if b else None)
        if xob and m.get("mins") and m.get("maxs"):
            b, post["matt_kalla"] = [*m["mins"], *m["maxs"]], "mätt i Workbench"
        if b:
            x0, y0, z0, x1, y1, z1 = b
            post.update(mins=[x0, y0, z0], maxs=[x1, y1, z1], bredd_x=round(x1 - x0, 1), djup_z=round(z1 - z0, 1), hojd=round(y1, 1), grund_m=round(max(0, -y0), 2),
                        centrum_xz=[round((x0 + x1) / 2, 2), round((z0 + z1) / 2, 2)], yta_m2=round((x1 - x0) * (z1 - z0)))
        if m.get("tree_mins"):
            post.update(trad_mins=m["tree_mins"], trad_maxs=m["tree_maxs"])
        if not k:
            saknar.append(post)
            continue
        post.update(falt(k))
        if "inte importerad än" in k["bevis"]:
            post["bevis"] = "Finns i modden. Inte provad i spelet än."
        if "golv" in m and k["kat"] != "objekt" and not k.get("golv_fast"):
            lag = k.get("lag_del")
            post.update(golv_m=m["golv_p5"] + 0.0 if lag else m["golv"], golv_kalla="mätt i Workbench" + (f", lägsta större golvyta; resten {m['golv']}" if lag else ""))
        hus.append(post)
    for stem, k in KATALOG.items():
        if stem not in sedda:
            hus.append(dict({"namn": stem, "prefab": None, "guid": None, "resurs": None, "publik": True}, **{**falt(k), "status": "planerad"}))
    ordn = list(KATALOG)
    hus.sort(key=lambda p: ordn.index(p["namn"]))
    return hus, delar, saknar


def spelprov(hus):
    """Läget ur det samlade speltestet (speltest/resultat.md). Sparas i spelprov.json, eftersom godkända hus inte körs om."""
    f, r = HERE / "spelprov.json", ROOT / "speltest/resultat.md"
    sp = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    t = r.read_text(encoding="utf-8") if r.exists() else ""
    dag = (re.search(r"\d{4}-\d\d-\d\d \d\d:\d\d", t) or [""])[0]
    for n, dom, txt in re.findall(r"^## (SO_\w+): (godkänt|FEL)\n(.*?)(?=^## |\Z)", t, re.M | re.S):
        if dag >= sp.get(n, {}).get("dag", ""):
            sp[n] = {"dag": dag, "ok": dom == "godkänt", "fel": re.findall(r"^- (.+)", txt, re.M), "text": re.sub(r"Testfil: \S+\s*", "", txt.split("\n")[0]).strip()}
    for n, txt in re.findall(r"^- (SO_\w+): ((?:godkänt i en tidigare|redan godkänt).*)$", t, re.M):
        if n not in sp or not sp[n]["ok"]:
            sp[n] = {"dag": dag, "ok": True, "fel": [], "text": txt[0].upper() + txt[1:] + "."}
    f.write_text(json.dumps(sp, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    grupp = {p["variantgrupp"]: p["namn"] for p in hus if p["namn"] in sp and p["variantgrupp"]}
    for p in hus:
        n = p["namn"] if p["namn"] in sp else grupp.get(p["variantgrupp"])
        if n and p["prefab"]:
            s = sp[n]
            v = "" if n == p["namn"] else f"Färgvarianten {n} provades: "
            p["bevis"] = f"{v}Skriptat speltest {s['dag']}: {s['text']}" + (f" Fel: {'; '.join(s['fel'])}." if s["fel"] else "") + (f" Dessförinnan: {p['bevis']}" if "ägaren" in p["bevis"] else "")
            p["status"] = "fel" if not s["ok"] else p["status"] if p["status"] == "speltestad" else "skript"


def falt(k):
    r = {"svenskt_namn": k["namn"] + (f", {k['farg']}" if k.get("farg") else ""), "kategori": k["kat"], "osm": k["osm"], "lantmateriet": k.get("lm", []),
         "framsida_grader": k.get("front"), "golv_m": k.get("golv"), "golv_kalla": k.get("golv_kalla"), "trappa_ute": k.get("trappa"),
         "variantgrupp": k.get("grupp"), "status": k["status"], "bevis": k["bevis"]}
    for a in ("rad", "torn", "vatten", "hojd_origo", "krav", "anm"):
        if a in k:
            r[a] = k[a]
    return r


def luckor(p):
    """Det som kartgeneratorn kräver men som inte är känt än."""
    ut = [] if p["guid"] else ["GUID"]
    ut += [] if p.get("mins") else ["mått"]
    ut += ["golvhöjd"] if p["golv_m"] is None else []
    ut += ["framsida"] if p["framsida_grader"] is None and not KATALOG.get(p["namn"], {}).get("ingen_front") else []
    return ut


SID = {0: "+Z", 90: "+X", 180: "-Z", 270: "-X"}


def md(hus, delar, saknar, addon):
    L = ["# Moddens hus och objekt för kartgeneratorn och importören", "",
         f"Genererad {date.today()} av `tools/objektlista/gen_objektlista.py`. Ändra inte här: ändra `tools/objektlista/katalog.py` och kör om. "
         "Samma uppgifter, fler fält: `objekt.json`.", "",
         f"Mod: **{addon['titel']}**, ID `{addon['id']}`, GUID `{addon['guid']}`.", ""]
    n = {}
    for p in hus:
        n[p["status"]] = n.get(p["status"], 0) + 1
    L += ["| Läge | Antal |", "|---|---|", *[f"| {STATUS[s]} | {n.get(s, 0)} |" for s in STATUS], ""]
    L += ["Så läses tabellerna: x och z är prefabens egna axlar. Framsidan är den sida som ska vändas mot vägen: +Z är husets norrsida när det står ovridet, -Z söder, +X öster, -X väster. "
          "Golv är höjden över prefabens origo. Ett frågetecken betyder att uppgiften inte är känd än.", ""]
    grupper = [("Hus", lambda p: p["kategori"].startswith("Building_")), ("Landmärken och hela anläggningar", lambda p: p["kategori"] == "landmark"),
               ("Fristående objekt", lambda p: p["kategori"] == "objekt")]
    tag = lambda v: "<br>".join(f"`{x}`" for x in v) or "–"
    for rub, test in grupper:
        L += [f"## {rub}", ""]
        rad = [p for p in hus if test(p)]
        fin = [p for p in rad if p["prefab"]]
        if fin:
            L += ["| Namn | Prefab | Mått x × z, höjd (m) | Grund under origo | Golv | Framsida | Kategori | Kartdata (OSM) | Läge |", "|---|---|---|---|---|---|---|---|---|"]
            for p in fin:
                mt = f"{p['bredd_x']} × {p['djup_z']}, {p['hojd']}" if p.get("mins") else "?"
                L.append(f"| {p['svenskt_namn']} | `{p['namn']}` | {mt} | {p.get('grund_m', '?')} | {'?' if p['golv_m'] is None else p['golv_m']} | "
                         f"{SID.get(p['framsida_grader'], '?')} | {p['kategori'].replace('Building_', '')} | {tag(p['osm'])} | {STATUS[p['status']]} |")
            L.append("")
        plan = [p for p in rad if not p["prefab"]]
        if plan:
            L += ["Planerade, byggs i andra trådar. De får GUID och mått i listan när prefaben finns.", "", "| Namn | Prefab | Framsida | Kategori | Kartdata (OSM) |", "|---|---|---|---|---|",
                  *[f"| {p['svenskt_namn']} | `{p['namn']}` | {SID.get(p['framsida_grader'], '?')} | {p['kategori'].replace('Building_', '')} | {tag(p['osm'])} |" for p in plan], ""]
    L += ["## Prefab-sökväg och GUID", "", "| Prefab | Resurs | Klass | Höjdläge |", "|---|---|---|---|",
          *[f"| {p['namn']} | `{p['resurs']}` | {p['klass']} | {'höjd över marken' if p['relative_y'] else 'absolut höjd'} |" for p in hus if p["prefab"]], ""]
    L += ["## Vad som är testat", "", *[f"- **{p['svenskt_namn']}** (`{p['namn']}`): {p['bevis']}" for p in hus if p["prefab"]], ""]
    L += ["## Uppgifter som saknas", ""] + ([f"- `{p['namn']}`: {', '.join(luckor(p))}" for p in hus if p["prefab"] and luckor(p)] or ["Inget."]) + [""]
    L += ["## Nya prefabs utan uppgifter i katalogen", ""] + ([f"- `{p['prefab']}`" for p in saknar] or ["Inga."]) + [""]
    t = {}
    for d in delar:
        t[d["typ"]] = t.get(d["typ"], 0) + 1
    L += ["## Placeras aldrig av kartan", "", "Delar som följer med husen. Varje fil finns i `objekt.json` under `delar`.", "", *[f"- {k}: {v} st" for k, v in sorted(t.items())], ""]
    L += [(HERE / "andringar.md").read_text(encoding="utf-8").strip(), ""]
    return "\n".join(L)


def kontroll():
    """Statiskt mot Workbench-mätta värden (.tmp/smahus/probe_raw.txt och matning.json)."""
    kanda = {}
    raw = ROOT / ".tmp/smahus/probe_raw.txt"
    if raw.exists():
        for l in raw.read_text(encoding="utf-8", errors="replace").splitlines():
            if l.startswith("ROOT {"):
                a = [x.strip() for x in l[5:].split("|")]
                kanda[a[0].split("}")[1]] = (a[1] == "rel 1", [*map(float, a[2].split()), *map(float, a[3].split())])
    fel = n = 0
    for rel, (ry, b) in kanda.items():
        if data(rel) is None:
            continue
        _, xob, r, _ = prefab(rel)
        s = bounds(xob)
        d = max(abs(p - q) for p, q in zip(s, b)) if s else 99
        ok = d < 0.02 and bool(r) == ry
        n, fel = n + 1, fel + (not ok)
        print("OK " if ok else "FEL", rel.rsplit("/", 1)[1], f"största skillnad {d:.3f} m, relative_y {bool(r)}/{ry}")
    print(f"{n - fel} av {n} stämmer")
    return fel


if __name__ == "__main__":
    if "--kontroll" in sys.argv:
        sys.exit(1 if kontroll() else 0)
    hus, delar, saknar = poster()
    gp = (MOD / "addon.gproj").read_text(encoding="utf-8")
    addon = {"id": re.search(r'ID "(\w+)"', gp).group(1), "guid": re.search(r'GUID "(\w+)"', gp).group(1),
             "titel": json.loads((ROOT / "tools/publicering/undantag.json").read_text(encoding="utf-8"))["titel"], "publicerad_version": "1.0.0"}   # sedd på Workshop-sidan 2026-12-22
    spelprov(hus)
    for p in hus:
        p["saknas"] = luckor(p)
    for g in {p["variantgrupp"] for p in hus} - {None}:         # varianter måste ha samma box (generatorns regel)
        s = [p for p in hus if p["variantgrupp"] == g and p.get("mins")]
        if any(abs(a - b) > .02 for p in s for a, b in zip(p["mins"] + p["maxs"], s[0]["mins"] + s[0]["maxs"])):
            sys.exit(f"varianterna i {g} har olika mått: dela upp gruppen i katalog.py")
    UT.mkdir(exist_ok=True)
    (UT / "objekt.json").write_text(json.dumps({"format": 1, "genererad": str(date.today()), "addon": addon,
        "enheter": "meter; x öst, y upp, z norr i prefabens egna axlar; framsida_grader medurs från +Z", "objekt": hus, "saknar_uppgifter": saknar, "delar": delar},
        ensure_ascii=False, indent=1), encoding="utf-8")
    pack = {p["prefab"]: {"guid": p["guid"], "class": p["klass"], "relative_y": p["relative_y"], "mins": p["mins"], "maxs": p["maxs"],
                          "tree_mins": p.get("trad_mins"), "tree_maxs": p.get("trad_maxs")} for p in hus if p["prefab"] and p.get("mins")}
    (UT / "object_pack_arma_scandi_objects.json").write_text(json.dumps({"addon": {"name": addon["titel"], "id": addon["id"], "guid": addon["guid"], "version": None,
        "measured_with": None}, "note": "Same format as the map generator's tests/fixtures/object_pack_sfp_objects.json. Boxes read from the model files; tree boxes are null until "
        "measured in Workbench. Fill in the version when the addon is published.", "prefabs": pack}, ensure_ascii=False, indent=1), encoding="utf-8")
    (UT / "objektlista.md").write_text(md(hus, delar, saknar, addon), encoding="utf-8")
    print(f"{sum(bool(p['prefab']) for p in hus)} i modden, {sum(not p['prefab'] for p in hus)} planerade, {len(saknar)} utan uppgifter, {len(delar)} delar")
    for p in hus:
        if p["prefab"]:
            print(f"{p['namn']:30} {p.get('bredd_x')} x {p.get('djup_z')} h {p.get('hojd')} grund {p.get('grund_m')} c {p.get('centrum_xz')} rel {p['relative_y']} saknas {p['saknas']}")
