r"""Tar om bilder till Game Master-listan i spelläget: ett föremål i taget på betongen vid flygfältet, utan editorns
symboler och utan gräs i vägen. Samma ljus, brännvidd och beskärning som run_gm.py. Allt sker i två egna provaddon i .tmp\spelbild.

    python tools\gm\spelbild.py forbered [SO_X,SO_Y]   kameralägen och provaddon (utan Workbench). Utan namn: GRAS nedan
    python tools\gm\spelbild.py slot                   väntar på sin tur (könamn nordic-gmbild), fotar och bygger
    python tools\gm\spelbild.py nu <könamn>             samma steg inifrån en annan körning som håller låset (feedback\run_wb.py, steget listbild)
    python tools\gm\spelbild.py beskar                 bara beskärningen och kontaktark.png, om slotten redan fotat
    python tools\gm\spelbild.py installera             granska kontaktark.png först; lägger .tif och .edds i mod\ (i den delade mappen: under wb.lock)
"""
import math, re, shutil, subprocess, sys, time
import ctypes.wintypes as wt
from pathlib import Path
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[2] / "workbench-api-baseline/tools"
KIT = KIT if KIT.exists() else Path("Q:/Claude/workbench-api-baseline/tools")      # egen worktree
sys.path[:0] = [str(HERE), str(KIT)]
import run_gm as R  # noqa: E402
import bildmeta, wb  # noqa: E401,E402
R.KIT = KIT
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
GRAS = [*(f"SO_Rabatt_{f}_{t}" for f in ("Ande", "Horn", "Rak", "Rund") for t in ("Var", "Sommar", "Host")),
        *(f"SO_Gardesgard_{x}" for x in ("Rak", "Horn", "Grind", "Kort", "Ande_H", "Ande_V")),
        "SO_Pollare_01", "SO_Pollare_01_Kedja", "SO_Runsten_01", "SO_Runsten_02", "SO_Runsten_03", "SO_Matta_BlaVit", "SO_Matta_RodGra",
        "SO_Parksoffa_01", "SO_Parksoffa_01_Sliten", "SO_Eka_01"]            # inte SO_Spar_20m: sliprar och grus hamnar under betongen
R.SESSION, TMP = "nordic-gmbild", R.ROOT / ".tmp/spelbild"
FOTO, IMP = TMP / "SO_SpelbildFoto", TMP / "SO_SpelbildImport"
X, FOV = 1705.0, 36.0                                       # mitt på betongen; lodrät synvinkel så att utsnittet ryms i skärmbilden
HOJD = {"SO_Fsk_Hyllplan": 0.35, "SO_Tavla_Small_Dalahast": 0.55}                             # vägghyllor: upplyfta, annars ligger brädan i betongen
MODGUID, VARLD = "4011137F1A614505", "5A0C8E11D7B34FA2"
LAGER = "".join(f'{k} SO_Spelbild{i} : "{r}" {{\n coords 1500 38 2700\n}}\n' for i, (k, r) in enumerate((
    ("SCR_GameModeEditor", "{DA3986AF1B5032B7}Prefabs/MP/Modes/Editor/GameMode_Editor_Full.et"),
    ("PerceptionManager", "{028DAEAD63E056BE}Prefabs/World/Game/PerceptionManager.et"),
    ("SCR_AIWorld", "{E0A05C76552E7F58}Prefabs/AI/SCR_AIWorld.et"))))
namnen = lambda: [r.split("|")[0] for r in (TMP / "spelbild.txt").read_text(encoding="utf-8").splitlines()]


def addon(p, guid, dep):
    rad = "".join(f'  "{d}"\n' for d in ("58D0FB3206B6F859", *dep))
    R.write(p / "addon.gproj", f'GameProject {{\n ID "{p.name}"\n GUID "{guid}"\n TITLE "{p.name}"\n Dependencies {{\n{rad} }}\n}}\n')


def forbered(namn):
    shutil.rmtree(TMP, ignore_errors=True)
    m, g = R.matt()
    obj, plan, rader = {o["namn"]: o for o in R.objekt(R.MOD)}, g[min(g, key=lambda k: abs(k - X))], []
    for n in namn:
        o, mark = obj[n], plan + HOJD.get(n, 0)
        b, yaw = m[o["res"]], R.YAW.get(n, o["yaw"]) % 360
        lo, hi = list(b["mins"]), list(b["maxs"])
        lo[1], d = lo[1] if n in HOJD else max(lo[1], 0.0), (-0.5, -0.25, 0.86)          # upplyft föremål: hela syns
        if o["typ"] == "matta":
            d = (-0.35, -0.75, 0.86)
        if "_Rabatt_" in n:                                 # måttet är bara stenkanten: räkna med blommorna, och se dem lite uppifrån
            hi[1], d = 0.5, (-0.45, -0.45, 0.86)
        a = math.radians(yaw)
        horn = [(X + x * math.cos(a) + z * math.sin(a), mark + y, R.Z - x * math.sin(a) + z * math.cos(a))
                for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
        mitt = [(min(c[i] for c in horn) + max(c[i] for c in horn)) / 2 for i in range(3)]
        pos, d = R.kamera(mitt, horn, d)
        f = lambda v: " ".join(f"{x:.4f}" for x in v)
        rader.append(f"{n}|{f(pos)}|{f(d)}|{FOV}|{o['res']}|{f((X, mark, R.Z))}|{yaw}")
        for s in (".tif", ".edds.meta"):
            ut = IMP / R.BILD / (n + s)
            ut.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(R.MOD / R.BILD / (n + s), ut)
    R.write(TMP / "spelbild.txt", "\n".join(rader) + "\n")
    addon(FOTO, "5A0C8E11D7B34FA3", (MODGUID,))
    addon(IMP, "5A0C8E11D7B34FA4", ())
    R.KOPIA = FOTO
    R.varld("SO_Spelbild", VARLD, "{C7DC72AF0AE17724}worlds/Arland/EmptyArland.ent", LAGER)
    R.write(FOTO / "Scripts/Game/SO_Spelbild.c", (HERE / "SO_Spelbild.c").read_text(encoding="utf-8"))
    print(len(rader), "föremål förberedda")


def foto():
    import capture as cap
    work, vill = TMP / "wb", [n for n in namnen() if not (TMP / f"ra/spelbild_{n}.png").exists()]      # det som redan är fotat tas inte om
    if not vill:
        return
    R.write(TMP / "nu/spelbild.txt", "".join(r + "\n" for r in (TMP / "spelbild.txt").read_text(encoding="utf-8").splitlines() if r.split("|")[0] in vill))
    r = R.run([R.PY, R.KIT / "wb.py", "run", "--plugin", "SO_FotoPlugin", "--source", HERE.parent / "publicering/foto/SO_FotoPlugin.c",
               "--project", FOTO, "--addons-dir", R.MOD.parent, "--world", "{%s}Worlds/SO_Spelbild.ent" % VARLD, "--input", TMP / "nu/spelbild.txt",
               "--work", work, "--tag", "[SO]", "--session", R.SESSION, "--timeout", "300", "--stay-open"])
    pid, sett, t0, klar = int(re.search(r"^pid (\d+)", r.stdout, re.M)[1]), 0, time.time(), False
    log = sorted((work / "profile/logs").glob("logs_*"))[-1] / "console.log"
    try:
        for h, t in wb.windows(pid):
            if t.startswith("World Editor"):
                cap.user32.MoveWindow(wt.HWND(h), 0, 0, 2600, 1400, True)
        while not klar and time.time() - t0 < 90 + 9 * len(vill) and wb.pid_alive(pid):
            alla = log.read_text(encoding="utf-8", errors="replace").splitlines()
            for ln in alla[sett:]:
                if "[SO] SPELBILD" in ln or "SCRIPT    (E)" in ln:
                    print(ln[-200:], flush=True)
                klar = klar or "[SO] SPELBILD klar" in ln or "[SO] SPELBILD FEL" in ln
            sett = len(alla)
            time.sleep(0.3)
        time.sleep(1)
    finally:
        if wb.pid_alive(pid):                               # bara den Workbench som startades här
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            while wb.pid_alive(pid):
                time.sleep(1)
    (TMP / "ra").mkdir(exist_ok=True)
    for f in work.rglob("spelbild_SO_*"):
        shutil.copyfile(f, TMP / "ra" / f.name)
    if saknas := [n for n in vill if not (TMP / f"ra/spelbild_{n}.png").exists()]:
        raise RuntimeError(f"bilder saknas: {saknas}")


def beskar():
    from PIL import Image, ImageDraw
    vill = namnen()
    ark = Image.new("RGB", (3 * 820, (len(vill) + 2) // 3 * 316), "white")      # före och efter bredvid varandra
    for i, n in enumerate(vill):
        im = Image.open(TMP / f"ra/spelbild_{n}.png").convert("RGB")
        w, h = im.size
        s = h / 2 / math.tan(math.radians(FOV / 2)) / R.F
        ruta = [w / 2 + (R.RUTA[0] - R.VP[0]) * s, h / 2 + (R.RUTA[1] - R.VP[1]) * s, w / 2 + (R.RUTA[2] - R.VP[0]) * s, h / 2 + (R.RUTA[3] - R.VP[1]) * s]
        if min(ruta) < 0 or ruta[2] > w or ruta[3] > h:
            raise RuntimeError(f"utsnittet ryms inte: {im.size} {ruta}")
        im = im.resize((400, 300), Image.LANCZOS, box=ruta)
        im.save(IMP / R.BILD / f"{n}.tif")
        x, y = i % 3 * 820, i // 3 * 316
        gam = R.MOD / R.BILD / f"{n}.tif"; ark.paste(Image.open(gam).convert("RGB") if gam.exists() else Image.new("RGB", (400, 300)), (x, y))      # ny post: ingen gammal bild
        ark.paste(im, (x + 402, y))
        ImageDraw.Draw(ark).text((x + 2, y + 301), n, fill="black")
    ark.save(TMP / "kontaktark.png")
    print(len(vill), "beskurna, kontaktark.png")


def steg():
    foto()
    beskar()
    for f in (IMP / R.BILD).glob("*.edds"):
        f.unlink()
    R.KOPIA, R.TMP = IMP, TMP
    R.imp()


def installera():
    if fel := bildmeta.fel(IMP / R.BILD):
        raise SystemExit("; ".join(fel))
    for n in namnen():
        a, b = IMP / R.BILD, R.MOD / R.BILD
        guid = [re.search(r'Name "([^"]+)"', (p / f"{n}.edds.meta").read_text(encoding="utf-8-sig"))[1] for p in (a, b)]
        if guid[0] != guid[1]:
            raise SystemExit(f"{n}: GUID skiljer")
        for s in (".tif", ".edds"):                         # .edds sist: ska vara nyare än bilden
            shutil.copyfile(a / (n + s), b / (n + s))
    print(len(namnen()), "bilder lagda i", R.MOD)


if __name__ == "__main__":
    if sys.argv[1] == "forbered":
        forbered(sys.argv[2].split(",") if len(sys.argv) > 2 else GRAS)
    elif sys.argv[1] == "slot":
        R.STEG["spelbild"] = steg
        sys.argv[1:] = ["slot", "spelbild"]
        raise SystemExit(R.main())
    elif sys.argv[1] == "nu":                               # inifrån en körning som redan har turen: samma start i kön som importen
        R.SESSION = sys.argv[2]
        if wb.WorkbenchLock(R.WBQ / "wb.lock", R.SESSION).holder()[1] not in wb.ancestor_pids():
            raise SystemExit("startar Workbench och körs bara i slotten")
        steg()
    else:
        {"beskar": beskar, "installera": installera}[sys.argv[1]]()
