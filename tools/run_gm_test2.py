r"""Ommöblering + nytt GM-speltest under ETT lås (hela Workbench-slotten).

1. Mät nya möbler (SO_SocketProbePlugin) -> tools\furniture_bounds.json
2. Generera prefaberna (gen_prototyp_b.py)
3. Interiörbilder (capture.py)
4. Vänta på kommandofil .tmp\gm\cmd.txt: "capture" (nya bilder), "gen" (generera om), "play" (starta
   GM Play och lämna låset till Workbench), "stop" (släpp låset).

    python tools\run_gm_test2.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path.insert(0, str(HARNESS))
import wb  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import os

PROJECT = str(ROOT / "mod" / "SkandinaviskaObjekt")
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / os.environ.get("SO_TMP", "gm2")   # egen mapp per körning: .tmp\gm2 delas med andra trådar
TMP.mkdir(parents=True, exist_ok=True)
CMD = ROOT / ".tmp" / "gm" / "cmd.txt"
PY = sys.executable

PROBE = [
    "{261F10BDC068BB35}Prefabs/Props/Furniture/ChairOld_01.et",
    "{313CC1F195E06A6E}Prefabs/Props/Furniture/TVSet_01.et",
    "{A319C11D446D88B3}Prefabs/Props/Furniture/Dresser_01.et",
    "{EFCD232A50C15173}Prefabs/Props/Furniture/Nightstand_01.et",
    "{473922A1279485A9}Prefabs/Props/Furniture/Carpet_01.et",
    "{E0A5A913B93AC7AA}Prefabs/Props/Decorations/Paintings/PaintingBig_01_V3.et",
    "{32A8909F76A32A71}Prefabs/Props/Decorations/Paintings/PaintingBig_02_V5.et",
    "{451120716704276F}Prefabs/Props/Decorations/Paintings/PaintingSmall_01_V2.et",
    "{FB482D1D1459459A}Prefabs/Props/Decorations/Paintings/PaintingSmall_02_V7.et",
    "{FA81E4DDBA1189AF}Prefabs/Props/Furniture/LampInterior_01.et",
    "{0BE3BDE3910436F2}Prefabs/Props/Decorations/Flowerpots/FlowerpotPelargonia_01_red.et",
    "{397B34254E55F7B6}Prefabs/Props/Decorations/Flowerpots/FlowerpotPelargonia_01_white.et",
    "{C2C1CEA73A4D8779}Prefabs/Props/Civilian/Notebook_01_Stack.et",
    "{2CD0BA0D32115DD2}Prefabs/Props/Furniture/TableKitchen_01.et",
    "{E3382F292BA2A27D}Prefabs/Props/Furniture/TableCoffee_01.et",
    "{F38930DC06BC7778}Prefabs/Structures/BuildingParts/Doors/DoorSet_Office_E_Balcony_R_SPE.et",
    "{04572DA0DF43AC12}Prefabs/Structures/BuildingParts/Doors/HatchDoor_Roof_01/HatchSet_Roof_01_EXT_COV_B.et",
    "{2E247F7D33F93A1E}Prefabs/Structures/BuildingParts/Ladders/Ladder_ApartmentBuilding_5I01/Ladder_ApartmentPrefab_5I01_400_B.et",
]
# lägenheten på +x-sidan, bottenvåningen (golv 0.45), huset vid 1575 / 2866
SHOTS = os.environ.get("SO_SHOTS", """I_kok|1577.2 40.8 2864.5|0.55 -0.35 -0.75
I_vardagsrum|1581.8 40.9 2864.6|-0.8 -0.3 0.5
I_sovrum|1583.0 41.0 2866.5|0.8 -0.3 -0.45
I_balkong|1580 41.6 2875|-0.3 -0.25 -0.9
I_stege|1576.0 46.9 2863.4|-0.65 0.25 -0.7
I_tak|1574.1 54 2856|0 -0.6 0.8
""").replace(";", "\n")


def run(args: list[str], **kw) -> subprocess.CompletedProcess:
    print(">>", " ".join(a if " " not in a else f'"{a}"' for a in args[:4]), "...", flush=True)
    r = subprocess.run(args, cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True, **kw)
    print(r.stdout[-3000:], r.stderr[-1500:], flush=True)
    return r


def probe() -> None:
    global PROBE
    if os.environ.get("SO_PROBE"):
        PROBE = os.environ["SO_PROBE"].split(";")
    (TMP / "probe.txt").write_text("\n".join(PROBE) + "\n", encoding="utf-8")
    run([PY, str(HARNESS / "wb.py"), "run", "--plugin", "SO_SocketProbePlugin",
         "--source", str(ROOT / "tools" / "plugins" / "SO_SocketProbePlugin.c"), "--project", PROJECT,
         "--world", WORLD, "--input", str(TMP / "probe.txt"), "--work", str(TMP / "probe"),
         "--tag", "[SO]", "--session", "nordic-proto", "--timeout", "300"])
    out = TMP / "probe" / "profile" / "profile" / "probe_out.txt"
    bounds = json.loads((ROOT / "tools" / "furniture_bounds.json").read_text()) \
        if (ROOT / "tools" / "furniture_bounds.json").exists() else {}
    for line in out.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"ROOT \{[0-9A-F]+\}\S*/([^/]+)\.et \| (\S+) (\S+) (\S+) \| (\S+) (\S+) (\S+)", line)
        if m:
            bounds[m.group(1)] = [round(float(v), 3) for v in m.groups()[1:]]
    (ROOT / "tools" / "furniture_bounds.json").write_text(json.dumps(bounds, indent=1, sort_keys=True), encoding="utf-8")
    print("bounds:", json.dumps(bounds), flush=True)


BLENDER = ROOT / ".tmp" / "blender" / "blender-4.5.18-windows-x64" / "blender.exe"
FBX = ROOT / "mod" / "SkandinaviskaObjekt" / "Assets" / "Structures" / "Houses" / "Nordic" / "Lamellhus" / "SO_Lamellhus_3van.fbx"


RUIN_FBX = FBX.with_name("SO_Lamellhus_3van_Ruin.fbx")


def loadcheck() -> None:
    """Läser in ruinen, huset och de tre möbelgrupperna i Workbench: finns en ROOT-rad per prefab, och fel i loggen?"""
    global PROBE
    N = ROOT / "mod" / "SkandinaviskaObjekt" / "Prefabs" / "Structures" / "Houses" / "Nordic"
    rels = [N / "Dst" / "SO_Lamellhus_3van_Ruin.et", N / "SO_Lamellhus_3van.et", N / "SO_House_Wooden_E_1I01_Falu.et",
            N / "SO_FarmHouse_E_1L01_Falu.et", N / "Furniture" / "SO_Lamellhus_3van_furniture_01.et",
            N / "Furniture" / "SO_House_Wooden_E_1I01_furniture_sv.et", N / "Furniture" / "SO_FarmHouse_E_1L01_furniture_sv.et",
            ROOT / "mod" / "SkandinaviskaObjekt" / "Prefabs" / "Props" / "Nordic" / "Moraklocka" / "SO_Moraklocka_Bla.et",
            ROOT / "mod" / "SkandinaviskaObjekt" / "Prefabs" / "Props" / "Nordic" / "Moraklocka" / "SO_Moraklocka_Gra.et"]
    PROBE = []
    for f in rels:
        if not f.exists():
            print("LOADCHECK saknas", f.name, flush=True)
            continue
        g = re.search(r'Name "(\{[0-9A-F]{16}\})', (f.parent / (f.name + ".meta")).read_text(encoding="utf-8")).group(1)
        PROBE.append(g + f.relative_to(ROOT / "mod" / "SkandinaviskaObjekt").as_posix())
    bf = ROOT / "tools" / "furniture_bounds.json"
    keep = bf.read_text(encoding="utf-8")
    os.environ.pop("SO_PROBE", None)
    probe()
    bf.write_text(keep, encoding="utf-8")          # husens mått hör inte hemma i möbelmåtten
    out = (TMP / "probe" / "profile" / "profile" / "probe_out.txt").read_text(encoding="utf-8", errors="replace")
    for p in PROBE:
        print("LOADCHECK", "OK " if ("ROOT " + p) in out else "INTE INLÄST", p, flush=True)
    for log in sorted((TMP / "probe").rglob("console.log"))[-1:]:
        for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
            if "(E)" in line or "Unknown class" in line:
                print("LOADCHECK LOGG", line[:300], flush=True)


def protoprobe() -> None:
    """Moraklockan: rutnät av strålar i trähuset och bondgården (väggar, golv, takhöjd), vanilla-bas och vår variant."""
    run([PY, str(HARNESS / "wb.py"), "run", "--plugin", "SO_ProtoProbePlugin",
         "--source", str(ROOT / "tools" / "plugins" / "SO_ProtoProbePlugin.c"), "--project", PROJECT,
         "--world", WORLD, "--input", str(ROOT / ".tmp" / "mora" / "proto_probe.txt"), "--work", str(ROOT / ".tmp" / "mora" / "probe"),
         "--tag", "[SO]", "--session", "nordic-proto", "--timeout", "400"])
    out = ROOT / ".tmp" / "mora" / "probe" / "profile" / "profile" / "proto_probe_out.txt"
    print("PROTOPROBE", out.exists() and len(out.read_text(encoding="utf-8", errors="replace").splitlines()), flush=True)


def blend() -> None:
    run([str(BLENDER), "-b", "--factory-startup", "--python", str(ROOT / "tools" / "blender" / "lamellhus.py"), "--",
         str(FBX), str(ROOT / "tools" / "blender" / "lamellhus.json"),
         "--ruin", str(RUIN_FBX), str(ROOT / "tools" / "blender" / "lamellhus_ruin.json")])


def build() -> None:
    """Blender -> FBX -> xob (vindsbjälklag/tak med hål, trappräcken)."""
    if not os.environ.get("SO_NO_BLENDER"):      # Blender behöver inte Workbench: kör den före sloten
        blend()
    # båda modellerna i samma Workbench-start
    run([PY, str(HARNESS / "import_asset.py"), "--project", PROJECT, "--model", str(FBX), "--model", str(RUIN_FBX),
         "--work", str(TMP / "imp"), "--session", "nordic-proto", "--timeout", "500"])
    print("BUILD DONE", flush=True)


def probe2() -> None:
    """Barnens axlar i det färdiga huset (luckans lutning)."""
    (TMP / "probe2.txt").write_text("{F812A0AD63E4A48A}Prefabs/Structures/Houses/Nordic/SO_Lamellhus_3van.et\n", encoding="utf-8")
    run([PY, str(HARNESS / "wb.py"), "run", "--plugin", "SO_SocketProbePlugin",
         "--source", str(ROOT / "tools" / "plugins" / "SO_SocketProbePlugin.c"), "--project", PROJECT,
         "--world", WORLD, "--input", str(TMP / "probe2.txt"), "--work", str(TMP / "probe2"),
         "--tag", "[SO]", "--session", "nordic-proto", "--timeout", "300"])
    out = TMP / "probe2" / "profile" / "profile" / "probe_out.txt"
    for line in out.read_text(encoding="utf-8", errors="replace").splitlines():
        if "Hatch" in line or "Ladder" in line:
            print("P2", line, flush=True)


def gen() -> None:
    run([PY, str(ROOT / "tools" / "gen_prototyp_b.py")])
    run([PY, str(ROOT / "tools" / "gen_prototyp_a.py")])


def capture() -> None:
    global SHOTS
    (TMP / "shots.txt").write_text(SHOTS, encoding="utf-8")
    run([PY, str(HARNESS / "capture.py"), "--project", PROJECT, "--world", WORLD,
         "--shots", str(TMP / "shots.txt"), "--out-dir", str(TMP / "shots"), "--work", str(TMP / "cap"),
         "--session", "nordic-proto", "--timeout", "400"])
    print("CAPTURE DONE", flush=True)


def play(lock: wb.WorkbenchLock) -> bool:
    (TMP / "cam.txt").write_text("1575 48 2835|0 -0.3 1\n", encoding="utf-8")
    r = run([PY, str(HARNESS / "wb.py"), "run", "--plugin", "SO_PlayGMPlugin",
             "--source", str(ROOT / "tools" / "plugins" / "SO_PlayGMPlugin.c"), "--project", PROJECT,
             "--world", WORLD, "--input", str(TMP / "cam.txt"), "--work", str(TMP / "play"), "--stay-open",
             "--timeout", "700", "--tag", "[SO]", "--session", "nordic-proto"])
    m = re.search(r"^pid (\d+)", r.stdout, re.M)
    if r.returncode == 0 and m and wb.pid_alive(int(m.group(1))):
        lock.hand_over(int(m.group(1)))
        print("PLAY STARTED, lock handed to Workbench pid", m.group(1), flush=True)
        return True
    print("PLAY FAILED", flush=True)
    return False


def ruintest() -> None:
    """Spräng lamellhuset i Play (riktig skadeväg) och ta bilder från fönstret vid varje markör."""
    sys.path.insert(0, str(HARNESS))
    import capture as cap
    (TMP / "ruintest.txt").write_text("go\n", encoding="utf-8")
    work = TMP / "ruintest"
    r = run([PY, str(HARNESS / "wb.py"), "run", "--plugin", "SO_RuinTestPlugin",
             "--source", str(ROOT / "tools" / "plugins" / "SO_RuinTestPlugin.c"), "--project", PROJECT,
             "--world", WORLD, "--input", str(TMP / "ruintest.txt"), "--work", str(work), "--stay-open",
             "--timeout", "400", "--tag", "[SO]", "--session", "nordic-proto"])
    m = re.search(r"^pid (\d+)", r.stdout, re.M)
    if r.returncode != 0 or not m:
        print("RUINTEST FAILED to start", flush=True)
        return
    pid = int(m.group(1))
    logs = sorted((work / "profile" / "logs").glob("logs_*"))
    log = logs[-1] / "console.log"
    shots = TMP / "shots_ruin"
    shots.mkdir(parents=True, exist_ok=True)
    seen, t0 = set(), time.time()
    try:
        while time.time() - t0 < 600 and wb.pid_alive(pid):
            text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
            for line in text.splitlines():
                mm = re.search(r"\[SO\] RT (\S+.*)$", line)
                if not mm or line in seen:
                    continue
                seen.add(line)
                print("LOG", mm.group(0), flush=True)
                parts = mm.group(1).split()
                tag = parts[0] + ("_" + parts[1] if len(parts) > 1 else "")
                if parts[0] in ("before", "t=10", "t=25", "t=45"):
                    allw = wb.windows(pid)
                    hw = [h for h, title in allw if title.startswith("World Editor")] or [h for h, _ in allw]
                    print("windows", [t for _, t in allw], flush=True)
                    if hw:
                        ok, w, h = cap.grab(hw[0], shots / f"ruin_{tag.replace('=', '')}.png")
                        print("grabbed", tag, ok, w, h, flush=True)
            if any("RT done" in l for l in seen):
                break
            for l in text.splitlines():
                if "SCRIPT    (E)" in l and l not in seen:
                    seen.add(l)
                    print("ERR", l, flush=True)
            time.sleep(1)
    finally:
        if wb.pid_alive(pid):
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            for _ in range(60):
                if not wb.pid_alive(pid):
                    break
                time.sleep(1)
    print("RUINTEST DONE", flush=True)


lock = wb.WorkbenchLock(Path(r"Q:\Claude\wb\wb.lock"), "nordic-proto")
CMD.unlink(missing_ok=True)
with lock:
    for step in os.environ.get("SO_STEPS", "probe,build,gen,probe2,capture").split(","):
        {"probe": probe, "build": build, "gen": gen, "probe2": probe2, "capture": capture, "ruintest": ruintest, "loadcheck": loadcheck, "protoprobe": protoprobe}[step]()
    deadline = time.time() + (0 if os.environ.get("SO_NO_WAIT") else 20 * 60)   # samlade tester: släpp låset direkt
    while time.time() < deadline:
        if CMD.exists():
            cmd = CMD.read_text(encoding="utf-8").strip()
            CMD.unlink()
            print("CMD", cmd, flush=True)
            if cmd == "probe2":
                probe2()
            elif cmd == "build":
                build()
            elif cmd.startswith("gen"):
                import os
                if cmd[3:].strip():
                    os.environ["SO_LB_PITCH"] = cmd[3:].strip()
                gen()
            elif cmd.startswith("capture"):
                if cmd[7:].strip():
                    SHOTS = cmd[7:].strip().replace(";", "\n")
                capture()
            elif cmd == "play":
                play(lock)
                break
            elif cmd == "stop":
                break
        time.sleep(2)
    print("DONE", flush=True)
