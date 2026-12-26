r"""Samlat speltest av alla hus i utställningsvärlden. Filformatet står i NOTES.md, "Samlat speltest".

    python tools\speltest\speltest.py kontroll      läser speltest\*.txt och säger vad som skulle köras (utan Workbench)
Själva körningen är steget "test" i tools\utstallning\run_utstallning.py (den håller låset).
Hus som blivit godkända körs inte om förrän testfilen eller husets filer ändrats (.tmp\speltest\godkant.json);
"testalla" i run_utstallning.py kör allt.
"""
from __future__ import annotations
import hashlib, json, re, shutil, subprocess, sys, time
from collections import Counter
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KIT = ROOT.parent / "workbench-api-baseline/tools"
MOD, IN, TMP = ROOT / "mod/SkandinaviskaObjekt", ROOT / "speltest", ROOT / ".tmp/speltest"
PLATSER, GODK = ROOT / ".tmp/utstallning/platser.json", TMP / "godkant.json"
ADDON = "5A07E57A11D1DA7B"
TALRAD = {"W": 6, "X": 6, "C": 6}


def las():
    """[{prefab, fil, rader, dorrar, riv, godkand}], [fel]"""
    hus, fel = [], []
    for f in sorted(IN.glob("*.txt")):
        h = None
        for i, ln in enumerate(f.read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1):
            v, ej = ln.split(), lambda t: fel.append(f"{f.name}:{i}: {t}: {ln.strip()[:80]}")  # noqa: E731,B023
            if not v or v[0].startswith("#"):
                continue
            if v[0] == "H":
                if len(v) != 2 or not v[1].endswith(".et"):
                    ej("H ska vara 'H <prefab.et>'")
                    h = None
                    continue
                h = dict(prefab=Path(v[1]).name, fil=f.name, rader=[], dorrar=None, riv=False, godkand="")
                hus.append(h)
            elif h is None:
                ej("rad utan giltig H-rad före")
            elif v[0] == "GODKAND":
                h["godkand"] = " ".join(v[1:]) or "ja"
            elif v[0] == "B" and len(v) == 1:
                h["riv"] = True
            elif v[0] == "D" and len(v) == 2 and v[1].isdigit():
                h["dorrar"] = int(v[1])
            elif v[0] in TALRAD:
                try:
                    assert len(v) == 2 + TALRAD[v[0]]
                    t = [float(x) for x in v[2:]]
                except (AssertionError, ValueError):
                    ej("fel antal fält eller inte tal")
                    continue
                if v[0] in "WX" and t[:3] == t[3:]:
                    ej("start och slut är samma punkt")
                    continue
                if v[0] == "C" and sum(x * x for x in t[3:]) < 1e-4:
                    ej("riktningen är noll")
                    continue
                h["rader"].append(f"{v[0]} {re.sub(r'[^A-Za-z0-9_:.-]', '_', v[1])} " + " ".join(f"{x:.3f}" for x in t))
            else:
                ej("okänd rad")
    for n, c in Counter(h["prefab"] for h in hus).items():
        if c > 1:
            fel.append(f"{n}: finns i flera testfiler, bara den första körs")
    sedda = set()
    hus = [h for h in hus if not (h["prefab"] in sedda or sedda.add(h["prefab"]))]
    for h in hus:
        c = [r for r in h["rader"] if r[0] == "C"]
        if len(c) > 6:
            fel.append(f"{h['prefab']}: {len(c)} bilder, bara de 6 första tas")
            h["rader"] = [r for r in h["rader"] if r[0] != "C"] + c[:6]
    return hus, fel


@lru_cache(None)
def _prefabs():
    return {p.name: p for p in (MOD / "Prefabs").rglob("*.et")}


def signatur(h, prefab):
    """Testraderna + prefaben och alla moddens egna filer den använder."""
    s, sett, ko = hashlib.sha1(json.dumps([h["rader"], h["dorrar"], h["riv"]]).encode()), set(), [_prefabs()[prefab]]
    while ko:
        p = ko.pop()
        if p in sett or not p.is_file():
            continue
        sett.add(p)
        b = p.read_bytes()
        s.update(p.name.encode() + b)
        if p.suffix in (".et", ".emat"):
            ko += [MOD / r for r in re.findall(r'"\{[0-9A-F]{16}\}([^"]+)"', b.decode("utf-8", "replace"))]
    return s.hexdigest()


def urval(alla=False):
    """(att köra, [(prefab, varför inte)], fel). Kräver platser.json från utställningen."""
    hus, fel = las()
    plats = {p["namn"]: p for p in json.loads(PLATSER.read_text(encoding="utf-8")) if p["kv"] != "fastighet"}
    ok = json.loads(GODK.read_text()) if GODK.exists() else {}
    kor, hoppa = [], []
    for h in hus:
        n = h["prefab"][:-3]
        if h["godkand"]:
            hoppa.append((n, f"redan godkänt ({h['godkand']})"))
            continue
        if h["prefab"] not in _prefabs():
            hoppa.append((n, "finns inte i modden än"))
            continue
        if n not in plats:                                  # annan färgvariant utställd: samma modell
            bas = n.rsplit("_", 1)[0]
            syskon = [k for k in plats if k.rsplit("_", 1)[0] == bas and bas.count("_") >= 1 and not n.rsplit("_", 1)[1].isdigit()]
            if not syskon:
                hoppa.append((n, "står inte i utställningen"))
                continue
            n = syskon[0]
        h["provad"], h["sig"] = n, signatur(h, n + ".et")
        if not alla and ok.get(h["prefab"]) == h["sig"]:
            hoppa.append((h["prefab"][:-3], "godkänt i en tidigare samlad körning, oförändrat"))
            continue
        h["x"], h["z"] = plats[n]["x"], plats[n]["z"]
        kor.append(h)
    return kor, hoppa, fel


def dubbla():
    """{prefabnamn: text} för prefabs med dubbel Hierarchy (hierarchy.py)."""
    sys.path.insert(0, str(HERE))
    import hierarchy
    return {Path(f).name: "dubbel Hierarchy på " + ", ".join(f"{n} st {Path(k).stem}" for k, n in c.items()) for f, c in hierarchy.prefabs().items()}


def tid(kor):
    return 100 + sum(8 + 5 * sum(r[0] == "C" for r in h["rader"]) + 8 * h["riv"] for h in kor) + 50 * any(h["riv"] for h in kor)


@lru_cache(None)
def ruinens(prefab):
    """{(prefab, x, y, z)} för delarna som ruinprefaben själv placerar ut (spelets egna ruiner har trappsteg kvar): de är inga rester."""
    sys.path.insert(0, str(ROOT / "tools/butik"))
    import hier
    f = next(iter((MOD / "Prefabs").rglob(prefab)), None)
    m = re.search(r'm_sRuinsPrefab "\{\w+\}([^"]+)"', f.read_text(encoding="utf-8-sig")) if f else None
    ut = set()
    for g in re.finditer(r'^  (?:\$grp )?\w+ : "\{\w+\}([^"]+)" \{\n(.*?)^  \}', hier.chain(m[1]).replace("\r", "") if m else "", re.S | re.M):
        ut |= {(g[1], *(round(float(x), 1) for x in c)) for c in re.findall(r"coords (\S+) (\S+) (\S+)", g[2])}
    return ut


def bedom(h, rader):
    """(fel, uppgifter) ur husets loggrader."""
    fel, info, kvar = [], [], Counter()
    if any(r == "saknas" for r in rader):
        return ["huset hittades inte i världen"], info
    if not any(r.startswith("hus ") for r in rader):
        return ["testet nådde aldrig huset"], info
    antal = next((int(r.split()[1]) for r in rader if r.startswith("dorrar ")), None)
    if antal is None:
        fel.append("dörrtestet gav inget svar")
    else:
        d = [r.split() for r in rader if r.startswith("dorr ")]
        dalig = [v for v in d if float(v[6]) < .99 or v[8] not in ("true", "1")]
        info.append(f"{antal - len(dalig)} av {antal} dörrar går upp")
        fel += [f"dörr vid {v[2]} {v[3]} {v[4]} öppnar till {float(v[6]):.0%}, fri passage {v[8]} ({Path(v[-1]).stem})" for v in dalig]
        riktiga = sum("/Windows/" not in " ".join(v[9:]) for v in d)       # fönsterluckor är också DoorComponent
        if h["dorrar"] is not None and h["dorrar"] not in (riktiga, antal):
            fel.append(f"{riktiga} dörrar, väntat {h['dorrar']}")
    vill = [r.split()[:2] for r in h["rader"] if r[0] in "WX"]
    svar = {(v[1], v[2]): v for v in (r.split() for r in rader if r.startswith("gang "))}
    bra = 0
    for typ, namn in vill:
        v = svar.get((typ, namn))
        if not v:
            fel.append(f"gång {namn}: inget svar")
        elif typ == "W" and float(v[3]) < .999:
            fel.append(f"gång {namn}: stopp efter {float(v[3]):.0%} mot {Path(v[4]).name}")
        elif typ == "X" and float(v[3]) >= .999:
            fel.append(f"spärr {namn}: gick att passera")
        else:
            bra += 1
    if vill:
        info.append(f"{bra} av {len(vill)} gångvägar fria")
    if h["riv"]:
        nej = [r for r in rader if r.startswith("rivs_ej")]
        ef = next((int(r.split()[1]) for r in rader if r.startswith("efter ")), None)
        if nej:
            fel.append("kan inte rivas: " + nej[0].split()[1].replace("_", " "))
        elif "foremal_borta" in rader:
            info.append("går sönder och försvinner som spelets egna föremål")
        elif any(r.startswith("foremal_kvar ") for r in rader):
            fas = int(next(r for r in rader if r.startswith("foremal_kvar ")).split()[1])
            info.append(f"trasig modell (fas {fas})") if fas > 0 else fel.append("skadas inte: föremålet står kvar helt")
        elif ef is None:
            fel.append("rivningen gav inget svar")
        else:
            ruin = 0
            for v in (r.split(None, 4) for r in rader if r.startswith("kvar ")):
                if "Prefabs/Animals/" in v[4]:              # ett bi som flög förbi, inte en rest
                    continue
                if "_Ruin" in v[4] or "/Dst/" in v[4] or "ebris" in v[4] or (v[4].split("}")[-1], *(round(float(x), 1) for x in v[1:4])) in ruinens(h["prefab"]):
                    ruin += 1
                else:
                    kvar[(Path(v[4]).stem, "under marken" if float(v[2]) < -.5 else "synligt")] += 1
            info.append(f"efter rivning: {ruin} ruindelar, {sum(kvar.values())} annat")
            if not ruin:
                fel.append("ingen ruin efter rivning")
            for (n, var), c in kvar.most_common(12):
                (fel if var == "synligt" else info).append(f"kvar efter rivning: {c} st {n} ({var})")
            if ef > 60:
                fel.append(f"totalt {ef} saker kvar i husets låda")
    return fel, info


def kor(plugin, lamna_pid, alla=False):
    """Kör testet. plugin = run_utstallning.plugin (startar Workbench), lamna_pid(pid) anropas inte: vi stänger själva."""
    sys.path.insert(0, str(KIT))
    import capture as cap
    import wb
    hus, hoppa, fel = urval(alla)
    print(f"SPELTEST: {len(hus)} hus, cirka {tid(hus) / 60:.0f} min; hoppas över: {hoppa}; filfel: {fel}", flush=True)
    if not hus:
        skriv([], hoppa, fel, [])
        return True
    TMP.mkdir(parents=True, exist_ok=True)
    ta = TMP / "addons/SO_Speltest"
    (ta / "Scripts/Game").mkdir(parents=True, exist_ok=True)
    (ta / "addon.gproj").write_text(f'GameProject {{\n ID "SO_Speltest"\n GUID "{ADDON}"\n TITLE "Speltest"\n Dependencies {{\n  "58D0FB3206B6F859"\n }}\n}}\n',
                                    encoding="utf-8", newline="\n")
    shutil.copyfile(HERE / "SO_SpeltestGame.c", ta / "Scripts/Game/SO_SpeltestGame.c")
    rad = []
    for i, h in enumerate(hus):
        rad += [f"H {i} {h['provad']}.et {h['x']:.3f} {h['z']:.3f}", *h["rader"]] + (["B"] if h["riv"] else [])
    (TMP / "speltest.txt").write_text("\n".join(rad) + "\n", encoding="ascii", newline="\n")
    r = plugin("SO_SpeltestPlugin", HERE / "SO_SpeltestPlugin.c", TMP / "speltest.txt", TMP / "play", "--dep", ADDON, "--addons-dir", ta.parent)
    m = re.search(r"^pid (\d+)", r.stdout, re.M)
    if r.returncode or not m:
        print("SPELTEST startade inte", flush=True)
        return False
    pid, last, t0, klar, svar = int(m[1]), 0, time.time(), False, {i: [] for i in range(len(hus))}
    shots, fellogg = TMP / "shots", []
    shutil.rmtree(shots, ignore_errors=True)
    shots.mkdir(parents=True)
    log = sorted((TMP / "play/profile/logs").glob("logs_*"))[-1] / "console.log"
    try:
        while not klar and time.time() - t0 < tid(hus) * 1.5 + 180 and wb.pid_alive(pid):
            text = log.read_text(encoding="utf-8", errors="replace")
            rader = text.splitlines()
            if not text.endswith("\n"):
                rader = rader[:-1]                          # halvskriven rad: nästa varv
            for ln in rader[last:]:
                if "[SO] ST done" in ln:
                    klar = True
                if s := re.search(r"\[SO\] ST (\d+) (.*?)'?$", ln):
                    i, t = int(s[1]), s[2].strip()
                    svar[i].append(t)
                    if t.startswith("shot "):
                        al = wb.windows(pid)
                        hw = [x for x, n in al if n.startswith("World Editor")] or [x for x, _ in al]
                        if hw:
                            cap.grab(hw[0], shots / f"{hus[i]['provad']}__{t[5:].replace(':', '_')}.png")
                elif "SCRIPT    (E)" in ln or "[SO]" in ln or "Virtual Machine Exception" in ln:
                    print("LOG", ln[-260:], flush=True)
                    if "(E)" in ln or "Exception" in ln:
                        fellogg.append(ln[-260:])
            last = len(rader)
            time.sleep(.25)
        shutil.copyfile(log, TMP / "play_console.log")
    finally:
        if wb.pid_alive(pid):                               # bara den Workbench som det här steget startade
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            for _ in range(60):
                if not wb.pid_alive(pid):
                    break
                time.sleep(1)
    if not klar:
        fellogg.insert(0, f"testet avbröts efter {time.time() - t0:.0f} s, alla steg hann inte köras")
    ut, dub = [(h, *bedom(h, svar[i])) for i, h in enumerate(hus)], dubbla()
    for h, f, _ in ut:
        if t := dub.get(h["provad"] + ".et"):
            f.append(t)
    fel = fel + [f"{n}: {t}" for n, t in dub.items()]
    if n := (TMP / "play_console.log").read_text(encoding="utf-8", errors="replace").count("Hierarchy cannot be combined"):
        fellogg.append(f"{n} rader om dubbel Hierarchy i spelloggen")
    ok = json.loads(GODK.read_text()) if GODK.exists() else {}
    for h, f, _ in ut:
        if f:
            ok.pop(h["prefab"], None)
        elif klar:
            ok[h["prefab"]] = h["sig"]
    GODK.write_text(json.dumps(ok, indent=1))
    skriv(ut, hoppa, fel, fellogg)
    print(f"SPELTEST KLART {time.time() - t0:.0f} s, hus med fel: {sum(bool(f) for _, f, _ in ut)} av {len(ut)}", flush=True)
    return klar and not any(f for _, f, _ in ut)


def skriv(ut, hoppa, filfel, fellogg):
    L = [f"# Samlat speltest {time.strftime('%Y-%m-%d %H:%M')}", ""]
    for h, f, info in ut:
        som = f" (provad på {h['provad']})" if h["provad"] + ".et" != h["prefab"] else ""
        L += [f"## {h['prefab'][:-3]}{som}: {'FEL' if f else 'godkänt'}", f"Testfil: speltest\\{h['fil']}. " + ". ".join(info) + "."] + [f"- {x}" for x in f] + [""]
    if hoppa:
        L += ["## Inte körda"] + [f"- {n}: {v}" for n, v in hoppa] + [""]
    if filfel:
        L += ["## Fel hittade utan Workbench"] + [f"- {x}" for x in filfel] + [""]
    if fellogg:
        L += ["## Skriptfel i loggen"] + [f"- {x}" for x in fellogg[:20]] + [""]
    IN.mkdir(exist_ok=True)
    (IN / "resultat.md").write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    k, hoppa, fel = urval()
    for h in k:
        print(f"KÖRS  {h['prefab']} ({h['fil']}): {sum(r[0] in 'WX' for r in h['rader'])} gångvägar, {sum(r[0] == 'C' for r in h['rader'])} bilder, rivning {'ja' if h['riv'] else 'nej'}")
    for n, v in hoppa:
        print(f"HOPPAS ÖVER  {n}: {v}")
    har = {h["prefab"][:-3] for h in las()[0]}
    print("UTAN TESTFIL:", ", ".join(p["namn"] for p in json.loads(PLATSER.read_text(encoding="utf-8")) if p["kv"] not in ("inredning", "nytt", "fastighet") and p["namn"] not in har))
    fel += [f"{n}: {t}" for n, t in dubbla().items()]
    print("\n".join("FEL  " + x for x in fel) or "inga fel i testfilerna, ingen dubbel Hierarchy")
    print(f"beräknad tid {tid(k) / 60:.0f} min")
    sys.exit(1 if fel else 0)
