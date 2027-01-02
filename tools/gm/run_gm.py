r"""Game Master-fliken "Swedish Objects": hela kedjan i en Workbench-slot (köns namn nordic-gmmeny).

Allt görs på en privat kopia (.tmp\gmmeny\mod\SkandinaviskaObjekt, byggd ur den publika versionen).
Ordinarie mod\ rörs först av "installera", som kräver att speltestet är godkänt.

    python tools\gm\run_gm.py nu kopia,gen          allt som går utan Workbench (kopia, gen, varldar, beskar, installera, uppdatera)
    python tools\gm\run_gm.py slot bilder,import,gen,spel    väntar på sin tur; bilder bara när nya objekt saknar bild
    python tools\gm\run_gm.py nu spel             speltestet, bara inifrån den samlade körningen (nordic-utstallning håller låset)
Alla steg körs i ett svep och låset släpps direkt efter det sista (ägaren 2026-12-22: minsta ställtid). Granska efteråt.
gen skriver E_-filerna i Python (gor_e.py), kontrollerat mot 23 filer gjorda av spelets egen metod.
En E_-fil pekar ut husets barn med ID: byggs ett hus om måste E_-filen skrivas om. "nu uppdatera" gör det i mod\\.
spel kompilerar moddens skript, så check behövs bara när man felsöker.
När fler hus blivit klara: samma kommando igen. E_-filer och bilder behåller sina GUID.
"""
from __future__ import annotations

import json, math, os, re, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KIT = ROOT.parent / "workbench-api-baseline/tools"
sys.path[:0] = [str(HERE), str(KIT)]
import importlib  # noqa: E402
import gm_objekt  # noqa: E402
import gor_e  # noqa: E402
import bildmeta  # noqa: E402
import wb  # noqa: E402

SESSION = "nordic-gmmeny"
WBQ = Path("Q:/Claude/wb")
TMP = ROOT / ".tmp/gmmeny"
MOD = ROOT / "mod/SkandinaviskaObjekt"
KOPIA = TMP / "mod/SkandinaviskaObjekt"
PY = sys.executable
CONF = "Configs/Editor/PlaceableEntities/SkandinaviskaObjekt.conf"
CONF_GUID = "5A0C8E11D7B34F01"
SKRIPT = "Scripts/Game/SkandinaviskaObjekt/SO_GameMaster.c"
BILD = "UI/Textures/EditorPreviews/SkandinaviskaObjekt"
VARLD = {"SO_GMT": "5A0C8E11D7B34F10"}                     # egna testvärldar, bara i kopian
Z, SPOTS = 2852.0, (1450.0, 1535.0, 1620.0, 1705.0)       # flygfältet på Arland
F = 787.0                                                  # brännvidd i pixlar, mätt i en bild av kända hus
VP = (806.5, 439.5)                                        # mitten av 3D-vyn i fönstret
RUTA = (445, 200, 1085, 680)                               # det som skärs ut: 4:3 utan hörnsymbolerna
RUTOR = {(2558, 1390): (719, 249, 1615, 921)}              # samma ruta när fönstret är stort (mätt i en bild)
JAMFOR = [f"+{x}" for x in (HERE / "jamfor.txt").read_text(encoding="utf-8").split()]     # spelets egna, för att se vilka fel som inte är våra
YAW = json.loads((HERE / "yaw.json").read_text(encoding="utf-8")) if (HERE / "yaw.json").exists() else {}


def run(args, **kw):
    print(">>", " ".join(str(a) for a in args[1:6]), "...", flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True, **kw)
    print(r.stdout[-3000:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    if r.returncode:
        raise RuntimeError(f"{Path(str(args[1])).name} exit {r.returncode}")
    return r


def write(p, t):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(t, encoding="utf-8", newline="\n")


def meta(guid, rel, klass):
    rows = "".join(f"  {klass} {p} : PC {{\n  }}\n" for p in ("XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    return f'MetaFileClass {{\n Name "{{{guid}}}{rel}"\n Configurations {{\n  {klass} PC {{\n  }}\n{rows} }}\n}}'


def objekt(mod=None):
    a, _ = gm_objekt.lista(mod or KOPIA)
    return a


def conf(res, mod=None):
    mod = mod or KOPIA
    rows = "".join(f'  "{r}"\n' for r in res)
    write(mod / CONF, f'SCR_PlaceableEntitiesRegistry {{\n m_sAddon "SkandinaviskaObjekt"\n m_bExposed 1\n m_Prefabs {{\n{rows} }}\n}}')
    write(mod / (CONF + ".meta"), meta(CONF_GUID, CONF, "CONFResourceClass"))


def varld(namn, guid, parent, lager):
    write(KOPIA / f"Worlds/{namn}.ent", f'SubScene {{\n Parent "{parent}"\n}}')
    write(KOPIA / f"Worlds/{namn}.ent.meta", meta(guid, f"Worlds/{namn}.ent", "ENTResourceClass"))
    write(KOPIA / f"Worlds/{namn}_Layers/default.layer", lager)


def kopia():
    r = subprocess.run([PY, str(ROOT / "tools/publicering/bygg_publik.py")], cwd=ROOT, text=True, encoding="utf-8",
                       errors="replace", capture_output=True)
    print(r.stdout[-900:], "granskning exit", r.returncode, flush=True)
    spar = TMP / "spar"                                     # bilder och E_-filernas GUID följer med till den nya kopian
    shutil.rmtree(spar, ignore_errors=True)
    for d in ("PrefabsEditable", BILD):
        if (KOPIA / d).exists():
            shutil.copytree(KOPIA / d, spar / d)
    if KOPIA.exists():
        shutil.rmtree(KOPIA)
    shutil.copytree(ROOT / ".tmp/publik/SkandinaviskaObjekt", KOPIA)
    if spar.exists():
        shutil.copytree(spar, KOPIA, dirs_exist_ok=True)
    write(KOPIA / SKRIPT, (HERE / "SO_GameMaster.c").read_text(encoding="utf-8"))
    gm = re.search(r'Parent "([^"]+)"', (MOD / "Worlds/SO_Test_GM.ent").read_text(encoding="utf-8")).group(1)
    varld("SO_GMT", VARLD["SO_GMT"], gm, "")
    if not (KOPIA / CONF).exists():
        conf([])


def check():
    run([PY, KIT / "wb.py", "check", "--project", KOPIA, "--work", TMP / "check", "--session", SESSION])


def e_fil(res, mod=None):
    """{GUID}Prefabs/a/X.et -> PrefabsEditable/Auto/a/E_X.et."""
    p = Path(res.split("}", 1)[1])
    return (mod or KOPIA) / "PrefabsEditable/Auto" / p.parent.relative_to("Prefabs") / ("E_" + p.name)


def gen(mod=None):
    """E_-filerna och registret, utan Workbench. Befintliga .meta (GUID) behålls."""
    mod = mod or KOPIA
    gor_e.kalla(mod)
    m, _ = matt()
    res, fel, nya, kvar = [], [], 0, set()
    lista = objekt(mod)
    if mod != KOPIA:                                        # i mod\\ bara objekt som provats och lagts in med bild
        lista = [o for o in lista if (mod / BILD / f"{o['namn']}.edds").exists()]
        for p in (mod / "PrefabsEditable/Auto").rglob("E_SO_*.et"):
            if "Compositions" not in p.parts and p not in {e_fil(o["res"], mod) for o in lista}:
                p.unlink()
                p.with_name(p.name + ".meta").unlink(missing_ok=True)
    for o in lista:
        rel = o["res"].split("}", 1)[1]
        b = m.get(o["res"])
        if not b:                                           # inte mätt i Workbench: modellens egna mått räcker till storleksetiketten
            x = gor_e.G.bounds(gor_e.las(rel)["komp"].get("MeshObject", {}).get("Object", "").partition("}")[2]) or [0, 0, 0, 5, 5, 5]
            b = {"mins": x[:3], "maxs": x[3:]}
        em = mod / BILD / f"{o['namn']}.edds.meta"
        bild = re.search(r'Name "([^"]+)"', em.read_text(encoding="utf-8")).group(1) if em.exists() else ""
        if not bild:
            fel.append(f"{o['namn']}: ingen bild")
        p, t = e_fil(o["res"], mod), gor_e.gor(o["res"], o["titel"], o["tema"], bild, b["mins"], b["maxs"], gm_objekt.LABEL)
        kvar.add(p)
        if not p.exists() or p.read_text(encoding="utf-8") != t:
            write(p, t)
            nya += 1
        mp, erel = p.with_name(p.name + ".meta"), p.relative_to(mod).as_posix()
        if not mp.exists():
            write(mp, meta(gor_e.guid(rel, "META"), erel, "EntityTemplateResourceClass"))
        res.append(re.search(r'Name "([^"]+)"', mp.read_text(encoding="utf-8"))[1])
    for p in (mod / "PrefabsEditable/Auto").rglob("E_SO_*.et"):
        if p not in kvar and "Compositions" not in p.parts:
            fel.append(f"{p.name}: objektet finns inte längre")
    for p in sorted((mod / "PrefabsEditable/SkandinaviskaObjekt").glob("E_SO_*.et.meta")) + sorted((mod / "PrefabsEditable/Auto/Compositions").rglob("E_SO_*.et.meta")):       # kompositioner (tools\\forskola, tools\\miljo\\torgplats.py), skrivs av sina egna skript
        res.append(re.search(r'Name "([^"]+)"', p.read_text(encoding="utf-8"))[1])
    conf(res, mod)
    if mod == KOPIA:
        write(TMP / "gm_test.txt", "\n".join(res) + "\n")
    print(f"gen: {len(res)} i registret, {nya} ändrade;", "; ".join(fel) or "inga fel", flush=True)


def uppdatera():
    """Efter att hus byggts om: skriv om E_-filerna i mod\\ (bara om fliken är installerad)."""
    if (MOD / CONF).exists():
        gen(MOD)


def matt():
    """Mätt i Workbench 2026-12-22: objektens mått (M) och markhöjden på Arlands flygfält (G)."""
    m, g = {}, {}
    for ln in (HERE / "matt.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        v = ln.split("|")
        if v[0] == "M":
            m[v[1]] = {"klass": v[2], "rel": v[3] == "1", "mins": [float(x) for x in v[4].split()], "maxs": [float(x) for x in v[5].split()]}
        elif v[0] == "G":
            g[int(v[1])] = float(v[3])
    return m, g


def kamera(mitt, horn, d, fyll=0.9):
    """Läge där alla hörn ryms i rutan och objektet hamnar mitt i den. d = blickriktning."""
    n = math.sqrt(sum(x * x for x in d))
    d = [x / n for x in d]
    h = [d[2], 0.0, -d[0]]
    k = math.hypot(h[0], h[2])
    h = [x / k for x in h]                                            # höger
    u = [d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0]]
    if u[1] < 0:
        u = [-x for x in u]
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    bw, bh = (RUTA[2] - RUTA[0]) / 2 * fyll, (RUTA[3] - RUTA[1]) / 2 * fyll
    dist = 0.3
    for c in horn:
        r = [a - b for a, b in zip(c, mitt)]
        z = dot(r, d)
        dist = max(dist, abs(dot(r, h)) * F / bw - z, abs(dot(r, u)) * F / bh - z)
    sx = (VP[0] - (RUTA[0] + RUTA[2]) / 2) * dist / F                 # rutan ligger vid sidan av vyns mitt
    sy = ((RUTA[1] + RUTA[3]) / 2 - VP[1]) * dist / F
    return [mitt[i] - d[i] * dist + h[i] * sx + u[i] * sy for i in range(3)], d


def varldar():
    """Bildvärldar och kameralägen: hus fyra per värld på flygfältet, föremål tätt i en egen."""
    m, g = matt()
    mark = lambda x: g[min(g, key=lambda k: abs(k - x))]
    lager, shots = {}, []
    ihus = iprop = isak = 0
    bara = set(os.environ.get("GM_BARA", "").split(",")) - {""}                # annars bara de som saknar bild
    bara = bara or {o["namn"] for o in objekt() if not (KOPIA / BILD / f"{o['namn']}.edds").exists()}
    omtag = TMP / "ta_om.txt"                                                  # bilder som ska tas om: ett prefabnamn per rad
    bara |= set(omtag.read_text(encoding="utf-8").split()) if omtag.exists() else set()
    for o in objekt():
        if o["typ"] == "sak" and o["namn"] not in bara:     # raden får inte bli längre än flygfältet
            continue
        b = m.get(o["res"])
        if not b:
            print("utan mått, ingen bild:", o["namn"])
            continue
        yaw = YAW.get(o["namn"], o["yaw"]) % 360
        if o["typ"] == "hus":
            v, x = f"SO_Bild_{ihus // len(SPOTS):02}", SPOTS[ihus % len(SPOTS)]
            ihus += 1
            y0, y, d = mark(x), (0.0 if b["rel"] else mark(x)), (-0.5, -0.22, 0.86)
        elif o["typ"] == "sak":
            v, x = "SO_Bild_S", 1450.0 + 9 * isak
            isak += 1
            y0, y, d = mark(x), (0.0 if b["rel"] else mark(x)), (-0.5, -0.25, 0.86)
        else:
            v, x = "SO_Bild_P", 1450.0 + 3 * iprop
            iprop += 1
            y0 = mark(x) + (0.05 if o["typ"] == "matta" else 1.5)
            y, d = y0, ((-0.35, -0.75, 0.86) if o["typ"] == "matta" else (-0.25, -0.05, 1.0))
            if b["rel"]:
                y = y0 - mark(x)
        a = math.radians(yaw)
        lo, hi = b["mins"], b["maxs"]
        lo = [lo[0], max(lo[1], 0.0) if o["typ"] in ("hus", "sak") else lo[1], lo[2]]
        horn = [(x + cx * math.cos(a) + cz * math.sin(a), y0 + cy, Z - cx * math.sin(a) + cz * math.cos(a))
                for cx in (lo[0], hi[0]) for cy in (lo[1], hi[1]) for cz in (lo[2], hi[2])]
        mitt = [(min(c[i] for c in horn) + max(c[i] for c in horn)) / 2 for i in range(3)]
        pos, d = kamera(mitt, horn, d)
        pos[1] = max(pos[1], mark(pos[0]) + 0.4)
        lager.setdefault(v, []).append(f'{b["klass"]} {o["namn"]}_BILD : "{o["res"]}" {{\n coords {x} {y:.3f} {Z}\n angles 0 {yaw} 0\n}}\n')
        shots.append((o["namn"], pos, d, v))
    guid = {v: f"5A0C8E11D7B35{i:03X}" for i, v in enumerate(sorted(lager))}
    for v, rows in lager.items():
        varld(v, guid[v], "{C7DC72AF0AE17724}worlds/Arland/EmptyArland.ent", "".join(rows))
    write(TMP / "shots.txt", "".join("%s|%s|%s|{%s}Worlds/%s.ent\n" % (
        n, " ".join(f"{x:.3f}" for x in p), " ".join(f"{x:.3f}" for x in d), guid[v], v)
        for n, p, d, v in shots if n in bara))
    print(f"{len(bara)} av {len(shots)} bilder i {len(lager)} världar")


def bilder():
    varldar()
    run([PY, KIT / "capture.py", "--project", KOPIA, "--shots", TMP / "shots.txt", "--out-dir", TMP / "ra", "--work",
         TMP / "cap", "--session", SESSION, "--timeout", "600", "--settle", "12", "--settle-next", "3"])
    beskar()


def beskar():
    from PIL import Image, ImageDraw
    namn = [o["namn"] for o in objekt() if (TMP / f"ra/{o['namn']}.png").exists()]
    kol, w, h = 8, 200, 150
    ark = Image.new("RGB", (kol * w, (len(namn) + kol - 1) // kol * (h + 14)), "white")
    for i, n in enumerate(namn):
        im = Image.open(TMP / f"ra/{n}.png").convert("RGB")
        im = im.crop(RUTOR.get(im.size, RUTA)).resize((400, 300), Image.LANCZOS)
        p = KOPIA / BILD / f"{n}.tif"
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists() or list(Image.open(p).convert("RGB").getdata()) != list(im.getdata()):
            im.save(p)
        x, y = i % kol * w, i // kol * (h + 14)
        ark.paste(im.resize((w, h)), (x, y))
        ImageDraw.Draw(ark).text((x + 2, y + h), n[3:35], fill="black")
    ark.save(TMP / "kontaktark.png")
    print(len(namn), "bilder beskurna, kontaktark.png")


def imp():
    ny = []
    for f in sorted((KOPIA / BILD).glob("*.tif")):
        edds = f.with_suffix(".edds")
        if not bildmeta.meta(f, BILD) and edds.exists() and edds.stat().st_mtime > f.stat().st_mtime:
            continue
        edds.unlink(missing_ok=True)                        # byggs om; .meta (GUID) är kvar
        ny.append(f)
    for i in range(0, len(ny), 100):                        # fler ryms inte på Windows kommandorad
        del_ = ny[i:i + 100]
        for f in del_:
            os.utime(f)
        # "rebuild", inte import_asset.py --texture: det jobbet väljer importklass efter filnamnet och skriver över vår .meta (#48)
        write(TMP / "import.txt", "".join(f"rebuild|{f}\n" for f in del_))
        run([PY, KIT / "wb.py", "run", "--plugin", "WBB_ImportPlugin", "--module", "ResourceManager", "--project", KOPIA,
             "--input", TMP / "import.txt", "--work", TMP / "imp", "--session", SESSION, "--timeout", "600", "--close-when-built",
             *[a for f in del_ for a in ("--expect-file", f.with_suffix(".edds"))], "--", "-wbbStay", "1"])
        kolla({f.stem for f in del_})
    kolla({f.stem for f in (KOPIA / BILD).glob("*.tif")})


def kolla(namn):
    """Stoppar om bilderna inte blev sRGB: annars urtvättade eller gråa i listan."""
    if fel := [x for x in bildmeta.fel(KOPIA / BILD) if x.split(".edds")[0] in namn]:
        raise RuntimeError(f"{len(fel)} fel: " + "; ".join(fel[:6]))


def spel():
    prov = KOPIA / "Scripts/Game/SkandinaviskaObjekt/SO_GMTest.c"
    shutil.copyfile(HERE / "SO_GMTest.c", prov)
    try:
        spela()
    finally:
        prov.unlink()


def spela():
    import capture as cap
    egna = [x for x in (TMP / "gm_test.txt").read_text(encoding="utf-8").splitlines() if not x.startswith("+")]
    egna = [x for x in egna if not x.startswith("=")]
    bara = os.environ.get("GM_SPEL", "")                    # kort prov: bara objekt vars namn innehåller texten
    if bara:
        egna = [f"={len(egna)}"] + [x for x in egna if re.search(bara, x)]
    write(TMP / "gm_test.txt", "\n".join(egna + JAMFOR) + "\n")
    r = run([PY, KIT / "wb.py", "run", "--plugin", "SO_GMTestPlugin", "--source", HERE / "SO_GMTestPlugin.c", "--project", KOPIA,
             "--world", "{%s}Worlds/SO_GMT.ent" % VARLD["SO_GMT"], "--input", TMP / "gm_test.txt", "--work", TMP / "spel",
             "--tag", "[SO]", "--session", SESSION, "--timeout", "500", "--stay-open"])
    pid, sett, t0, klar = int(re.search(r"^pid (\d+)", r.stdout, re.M)[1]), 0, time.time(), False
    log = sorted((TMP / "spel/profile/logs").glob("logs_*"))[-1] / "console.log"
    (TMP / "shots").mkdir(exist_ok=True)
    try:
        while not klar and time.time() - t0 < 900 and wb.pid_alive(pid):
            rader = log.read_text(encoding="utf-8", errors="replace").splitlines()
            for ln in rader[sett:]:
                if "[SO] GMT" in ln or "SCRIPT    (E)" in ln or "[SkandinaviskaObjekt]" in ln:
                    print("LOG", ln[-280:], flush=True)
                s = re.search(r"\[SO\] GMT shot (\S+)", ln)
                if s:
                    time.sleep(1)
                    hw = [h for h, t in wb.windows(pid) if t.startswith("World Editor")] or [h for h, _ in wb.windows(pid)]
                    print("bild", s[1], cap.grab(hw[0], TMP / f"shots/{s[1]}.png") if hw else "inget fönster", flush=True)
                klar = klar or "[SO] GMT done" in ln
            sett = len(rader)
            time.sleep(0.5)
        shutil.copyfile(log, TMP / "spel_console.log")
        t, vill = log.read_text(encoding="utf-8", errors="replace"), len(list((KOPIA / "Prefabs").rglob("*.et")))
        b = re.search(r"BERO hittade (\d+) placerade (\d+)", t)
        print("BEROENDE", "OK" if b and int(b[1]) == int(b[2]) == vill else "FEL", b and b[0], "på disk", vill, flush=True)
    finally:
        if wb.pid_alive(pid):                             # bara den Workbench som det här steget startade
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            while wb.pid_alive(pid):
                time.sleep(1)
    print("SPEL", "KLART" if klar else "AVBRUTET", flush=True)


def installera():
    """Lägger de nya filerna i mod\\. Skriver bara i flikens egna mappar."""
    t = (TMP / "spel_console.log").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"GMT resultat (\d+) av (\d+)", t)
    if not m or m[1] != m[2] or "GMT tab count OK" not in t or "SCRIPT    (E)" in t:
        raise RuntimeError("speltestet är inte helt godkänt, installerar inte")
    n = 0
    for rel in ("PrefabsEditable", BILD, CONF, CONF + ".meta", SKRIPT):
        for p in ([KOPIA / rel] if (KOPIA / rel).is_file() else sorted((KOPIA / rel).rglob("*"))):
            if p.is_file():
                ut = MOD / p.relative_to(KOPIA)
                if not ut.exists() or ut.read_bytes() != p.read_bytes():
                    ut.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(p, ut)
                    n += 1
    print(n, "filer lagda i", MOD)
    uppdatera()


STEG = {"kopia": kopia, "check": check, "gen": gen, "varldar": varldar, "bilder": bilder, "beskar": beskar, "import": imp,
        "spel": spel, "installera": installera, "uppdatera": uppdatera}


def kor(namn):
    shutil.copyfile(HERE / "SO_GameMaster.c", KOPIA / SKRIPT) if KOPIA.exists() and "kopia" not in namn else None
    importlib.reload(gm_objekt)                            # namn som lagts till medan skriptet väntade
    for s in namn.split(","):
        print(f"== {s} {time.strftime('%H:%M:%S')}", flush=True)
        try:
            STEG[s]()
        except Exception as ex:                             # resten hoppas över
            print("STEG FEL", s, repr(ex), flush=True)
            return False
    return True


def rader():
    return [r for r in (WBQ / "queue.txt").read_bytes().decode("utf-8", "surrogateescape").splitlines() if r.strip() and not r.startswith("#")]


def min_tur():
    q = [r.lstrip("\ufeff").split("|")[0].strip() for r in rader()]
    go = (WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace") if (WBQ / "go.txt").exists() else ""
    if SESSION not in q:
        raise SystemExit("köraden är borta, avbryter")
    return q[0] == SESSION and go.split("|")[0].strip() == SESSION


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1] == "nu":
        if {"check", "bilder", "import", "spel"} & set(sys.argv[2].split(",")) and \
                wb.WorkbenchLock(WBQ / "wb.lock", SESSION).holder()[1] not in wb.ancestor_pids():
            raise SystemExit("de stegen startar Workbench och körs bara i slotten")
        return 0 if kor(sys.argv[2]) else 1
    while not min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            kor(sys.argv[2])
            print("STEGEN KLARA", time.strftime("%H:%M:%S"), flush=True)
    finally:
        raw = (WBQ / "queue.txt").read_bytes().splitlines(keepends=True)
        (WBQ / "queue.txt").write_bytes(b"".join(r for r in raw if r.split(b"|")[0].strip() != SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
