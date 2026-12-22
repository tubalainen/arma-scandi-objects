r"""Game Master-fliken "Svenska objekt": hela kedjan i en Workbench-slot (köns namn nordic-gmmeny).

Allt görs på en privat kopia (.tmp\gmmeny\mod\SkandinaviskaObjekt, byggd ur den publika versionen).
Ordinarie mod\ rörs först av "installera", som kräver att speltestet är godkänt.

    python tools\gm\run_gm.py slot kopia,gen,bilder,import,efter,spel    väntar på sin tur
    python tools\gm\run_gm.py nu efter            steg utan Workbench (kopia, varldar, beskar, efter, installera)
    python tools\gm\run_gm.py nu spel             speltestet, bara inifrån den samlade körningen (nordic-utstallning håller låset)
Alla steg körs i ett svep och låset släpps direkt efter det sista (ägaren 2026-12-22: minsta ställtid). Granska efteråt.
gen och spel kompilerar moddens skript, så check behövs bara när man felsöker.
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


def objekt():
    a, _ = gm_objekt.lista(KOPIA)
    return a


def conf(res):
    rows = "".join(f'  "{r}"\n' for r in res)
    write(KOPIA / CONF, f'SCR_PlaceableEntitiesRegistry {{\n m_sAddon "SkandinaviskaObjekt"\n m_bExposed 1\n m_Prefabs {{\n{rows} }}\n}}')
    write(KOPIA / (CONF + ".meta"), meta(CONF_GUID, CONF, "CONFResourceClass"))


def varld(namn, guid, parent, lager):
    write(KOPIA / f"Worlds/{namn}.ent", f'SubScene {{\n Parent "{parent}"\n}}')
    write(KOPIA / f"Worlds/{namn}.ent.meta", meta(guid, f"Worlds/{namn}.ent", "ENTResourceClass"))
    write(KOPIA / f"Worlds/{namn}_Layers/default.layer", lager)


def kopia():
    r = subprocess.run([PY, str(ROOT / "tools/publicering/bygg_publik.py")], cwd=ROOT, text=True, encoding="utf-8",
                       errors="replace", capture_output=True)
    print(r.stdout[-900:], "granskning exit", r.returncode, flush=True)
    if KOPIA.exists():
        shutil.rmtree(KOPIA)
    shutil.copytree(ROOT / ".tmp/publik/SkandinaviskaObjekt", KOPIA)
    write(KOPIA / SKRIPT, (HERE / "SO_GameMaster.c").read_text(encoding="utf-8"))
    gm = re.search(r'Parent "([^"]+)"', (MOD / "Worlds/SO_Test_GM.ent").read_text(encoding="utf-8")).group(1)
    varld("SO_GMT", VARLD["SO_GMT"], gm, "")
    if not (KOPIA / CONF).exists():
        conf([])


def check():
    run([PY, KIT / "wb.py", "check", "--project", KOPIA, "--work", TMP / "check", "--session", SESSION])


def gen():
    objs = objekt()
    write(TMP / "gm_prefabs.txt", "\n".join(o["res"] for o in objs) + "\n")
    run([PY, KIT / "wb.py", "run", "--plugin", "SO_GenEditablePlugin", "--source", HERE / "SO_GenEditablePlugin.c",
         "--project", KOPIA, "--world", "{%s}Worlds/SO_GMT.ent" % VARLD["SO_GMT"], "--input", TMP / "gm_prefabs.txt",
         "--work", TMP / "gen", "--tag", "[SO]", "--session", SESSION, "--timeout", "600"])
    shutil.copyfile(TMP / "gen/profile/profile/gm_out.txt", TMP / "gm_out.txt")
    m, e, _ = matt()
    print(f"gen: {len(objs)} objekt, {len(m)} mätta, {len(e)} E_-prefabs", flush=True)
    for ln in (TMP / "gm_out.txt").read_text(encoding="utf-8").splitlines():
        if ln.startswith(("FAIL", "NOE")):
            print("  ", ln)


def matt():
    m, e, g = {}, {}, {}
    for ln in (TMP / "gm_out.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        v = ln.split("|")
        if v[0] == "M":
            m[v[1]] = {"klass": v[2], "rel": v[3] == "1", "mins": [float(x) for x in v[4].split()], "maxs": [float(x) for x in v[5].split()]}
        elif v[0] == "E":
            e[v[1]] = (v[2], v[3] == "1")
        elif v[0] == "G":
            g[int(v[1])] = float(v[3])
    return m, e, g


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
    m, _, g = matt()
    mark = lambda x: g[min(g, key=lambda k: abs(k - x))]
    lager, shots = {}, []
    ihus = iprop = isak = 0
    for o in objekt():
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
    bara = set(os.environ.get("GM_BARA", "").split(",")) - {""}
    write(TMP / "shots.txt", "".join("%s|%s|%s|{%s}Worlds/%s.ent\n" % (
        n, " ".join(f"{x:.3f}" for x in p), " ".join(f"{x:.3f}" for x in d), guid[v], v)
        for n, p, d, v in shots if not bara or n in bara))
    print(f"{len(shots)} bilder i {len(lager)} världar")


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
        im = Image.open(TMP / f"ra/{n}.png").convert("RGB").crop(RUTA).resize((400, 300), Image.LANCZOS)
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
    args = [PY, KIT / "import_asset.py", "--project", KOPIA]
    for f in sorted((KOPIA / BILD).glob("*.tif")):
        args += ["--texture", f]
    run(args + ["--work", TMP / "imp", "--session", SESSION, "--timeout", "600"])


def efter():
    """Namn, bild, etiketter och (vid behov) RplComponent i E_-filerna, och registret."""
    _, e, _ = matt()
    res, fel = [], []
    for o in objekt():
        if o["res"] not in e:
            fel.append(f"{o['namn']}: ingen E_-prefab")
            continue
        ed, rpl = e[o["res"]]
        p = KOPIA / ed.split("}", 1)[1]
        t = p.read_text(encoding="utf-8")
        em = KOPIA / BILD / f"{o['namn']}.edds.meta"
        bild = re.search(r'Name "([^"]+)"', em.read_text(encoding="utf-8")).group(1) if em.exists() else ""
        m = re.search(r'\n(\s*)m_UIInfo SCR_\w+ "\{[0-9A-F]{16}\}" \{\n', t)
        if not m:
            fel.append(f"{o['namn']}: m_UIInfo saknas i E_-filen")
            continue
        ind = m.group(1)
        slut = t.index(f"\n{ind}}}", m.end() - 1)
        inre = t[m.end():slut + 1]
        inre = re.sub(rf'^{ind} (Name|m_Image) ".*"\n', "", inre, flags=re.M)
        inre = re.sub(rf"^{ind} m_aAuthoredLabels \{{\n(?:{ind}  .*\n)*{ind} \}}\n", "", inre, flags=re.M)
        nytt = f'{ind} Name "{o["titel"]}"\n' + (f'{ind} m_Image "{bild}"\n' if bild else "")
        nytt += f"{ind} m_aAuthoredLabels {{\n{ind}  {gm_objekt.LABEL} {o['tema']}\n{ind} }}\n"
        t = t[:m.end()] + nytt + inre + t[slut + 1:]
        if not rpl and "RplComponent" not in t:
            t = re.sub(r"\n components \{\n", '\n components {\n  RplComponent "{5A0C8E11D7B34F20}" {\n   Enabled 1\n  }\n', t, count=1)
        write(p, t)
        res.append(ed)
        if not bild:
            fel.append(f"{o['namn']}: ingen bild")
    conf(res)
    write(TMP / "gm_test.txt", "\n".join(res) + "\n")
    print(f"{len(res)} i registret;", "; ".join(fel) or "inga fel", flush=True)


def spel():
    import capture as cap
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
    if not m or m[1] != m[2] or "GMT tab count OK" not in t:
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


STEG = {"kopia": kopia, "check": check, "gen": gen, "varldar": varldar, "bilder": bilder, "beskar": beskar, "import": imp,
        "efter": efter, "spel": spel, "installera": installera}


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
        if {"check", "gen", "bilder", "import", "spel"} & set(sys.argv[2].split(",")) and \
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
