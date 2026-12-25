r"""Småhus: hela Workbench-slotten under ETT lås (köns namn nordic-smahus).

1. import  carport-FBX -> xob (import_asset.py)
2. gen1    material + byggnadsprefabs (gen_smahus.py)
3. probe   mät byggnaderna (rum, dörrar, fönster), rekvisitan och tomtens höjd (SO_SmahusProbePlugin)
           -> tools\smahus\probe.json
4. gen2    möbler/tavlor, smahus.layer, bildlista (gen_smahus.py --layer)
5. capture bilder -> .tmp\smahus\shots\
6. väntar på .tmp\smahus\cmd.txt: "gen", "capture", "probe", "stop" (högst 20 min)

    python tools\smahus\run_smahus.py            (SO_STEPS=import,gen1,probe,gen2,capture)
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path.insert(0, str(HARNESS))
import wb  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SESSION = "nordic-smahus"
PROJECT = str(ROOT / "mod" / "SkandinaviskaObjekt")
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / "smahus"
TMP.mkdir(parents=True, exist_ok=True)
CMD = TMP / "cmd.txt"
PY = sys.executable
FBX = ROOT / "mod/SkandinaviskaObjekt/Assets/Structures/Houses/Nordic/Smahus/Carport/SO_Carport_01.fbx"

PROPS = [
    "{0164749D6EAA4518}Prefabs/Props/Furniture/Bed_01.et",
    "{A84A73E9D9D4B20E}Prefabs/Props/Furniture/Shelf_01.et",
    "{081107D1147FDBE0}Prefabs/Props/Furniture/ShelfOld_01_small.et",
    "{94382B87F09261BE}Prefabs/Props/Civilian/LawnMower_01.et",
    "{6105032F794BA64B}Prefabs/Props/Civilian/LogChopping_01.et",
    "{13FD3EC5D111AD6D}Prefabs/Props/Forest/WoodPile/WoodPile_01_A.et",
    "{7FA90A256DD52243}Prefabs/Props/Forest/WoodPile/WoodPile_01_B.et",
    "{4D1517866E9C2362}Prefabs/Props/Forest/WoodPile/WoodPile_02_A.et",
    "{95D947E744336F78}Prefabs/Props/Industrial/Workbench_01.et",
    "{64A37FE9287F1A77}Prefabs/Props/Industrial/Workbench_02.et",
    "{BCE07A58672955B9}Prefabs/Props/Civilian/Bucket_01.et",
    "{9C231B6AC1BD0A26}Prefabs/Props/Civilian/Broom_01.et",
    "{62B2ADC4243454F9}Prefabs/Props/Civilian/Jerrycan_01.et",
    "{5152F05C17652ADB}Prefabs/Props/Civilian/PaintCan_01.et",
    "{5216BDD8E91B9EF5}Prefabs/Props/Civilian/BasketWicker_01_wood.et",
    "{862432FB57C1C1B3}Prefabs/Props/Civilian/LampKerosene_01/LampKerosene_01_green.et",
    "{F76340CCD79DCC5A}Prefabs/Props/Civilian/RadioSmall_01_red.et",
    "{01E3612B337477CC}Prefabs/Props/Civilian/CoatHook_01.et",
    "{7BB30759D09C70B5}Prefabs/Props/Civilian/StepladderWooden_01.et",
    "{6FC9E85153AE41B1}Prefabs/Props/Civilian/WoodKindling_Crate_01.et",
    "{CEA239D9E1899899}Prefabs/Props/Garbage/Tires/TirePile_01_small.et",
    "{2B26287DC5B7F9D0}Prefabs/Props/Industrial/ToolBox_01/ToolBox_01_red.et",
    "{CE763848F6F720AF}Prefabs/Props/Crates/CardboardBox/CardboardBox_03.et",
    "{B3283803059E2750}Prefabs/Props/Crates/CrateWooden_01_plain.et",
    "{B73423FE52121937}Prefabs/Props/Furniture/DeckChair_01/DeckChair_01_greenstripe.et",
    "{F7E3B5AB8E8D8B48}Prefabs/Props/Furniture/DeckChair_01/DeckChair_01_ochre.et",
    "{BC77A0CE72611DC3}Prefabs/Props/Furniture/Stool_01.et",
    "{D349CAB0A6544C59}Prefabs/Props/Furniture/TableWorkshop_01_short.et",
    "{C8A5C92E74ABB5EA}Prefabs/Props/Civilian/PicnicTable/PicnicTable_01.et",
    "{F4CA533A99B20DAE}Prefabs/Props/Civilian/SackUniversal_01.et",
    "{6DD0648BB7A52420}Prefabs/Props/Civilian/Wheelbarrow_01.et",
    "{E47DD94A7A3AACDE}Prefabs/Props/Decorations/Flowerpots/FlowerpotStreet_01/FlowerpotStreet_01_rect_short_begonia_red.et",
    "{4549BE7A1D414EDA}Prefabs/Props/Furniture/PlantRoom_01.et",
    "{C2C1CEA73A4D8779}Prefabs/Props/Civilian/Notebook_01_Stack.et",
    "{0BE3BDE3910436F2}Prefabs/Props/Decorations/Flowerpots/FlowerpotPelargonia_01_red.et",
    "{397B34254E55F7B6}Prefabs/Props/Decorations/Flowerpots/FlowerpotPelargonia_01_white.et",
    "{8FE6D62204173656}Prefabs/Props/Civilian/BeerBottle_01_group.et",
    "{D51E223FD6EDB039}Prefabs/Props/Furniture/ClockWall_01.et",
]
PT = {"vedbod_falu": "1.7 1.5 0"}   # mätpunkt i byggnadens lokala koordinater (ovanför golvet)
ROOMS = ["garage_vit", "forrad_falu", "friggebod_falu", "forrad2_falu", "vedbod_falu"]
SITE = os.environ.get("SO_SITE", "SITE|1430 2885 1510 2925 2")


def run(args: list[str]) -> subprocess.CompletedProcess:
    print(">>", " ".join(str(a) for a in args[:5]), "...", flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-3000:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    return r


def do_import():
    run([PY, HARNESS / "import_asset.py", "--project", PROJECT, "--model", FBX, "--work", TMP / "imp",
         "--session", SESSION, "--timeout", "400"])


def gen1():
    run([PY, HERE / "gen_smahus.py"])


def gen2():
    run([PY, HERE / "rooms_fix.py"])          # handmätta rum skriver över probens (måste köras efter varje probe)
    run([PY, HERE / "gen_smahus.py", "--layer"])


def probe():
    pf = json.loads((HERE / "prefabs.json").read_text(encoding="utf-8"))
    lines = [pf[k] + "|" + PT.get(k, "0 1.5 0") for k in ROOMS if k in pf]
    if "carport" in pf:
        lines.append(pf["carport"])
    lines += PROPS + [SITE]
    (TMP / "smahus_probe.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    run([PY, HARNESS / "wb.py", "run", "--plugin", "SO_SmahusProbePlugin", "--source", HERE / "SO_SmahusProbePlugin.c",
         "--project", PROJECT, "--world", WORLD, "--input", TMP / "smahus_probe.txt", "--work", TMP / "probe",
         "--tag", "[SO]", "--session", SESSION, "--timeout", "300"])
    out = TMP / "probe" / "profile" / "profile" / "smahus_probe_out.txt"
    if not out.exists():
        print("PROBE: ingen utfil", flush=True)
        return
    parse(out.read_text(encoding="utf-8", errors="replace"), {v: k for k, v in pf.items()})


def vec(s: str):
    return [float(x) for x in s.split()]


def parse(text: str, keys: dict[str, str]):
    """Rå mätning -> probe.json (rum i byggnadens lokala koordinater)."""
    res = {"props": {}, "rel": {}, "rooms": {}, "site": [], "raw_children": {}}
    cur = None
    for line in text.splitlines():
        if line.startswith("ROOT "):
            p = [s.strip() for s in line[5:].split("|")]
            ref = p[0]
            name = ref.rsplit("/", 1)[1][:-3]
            mn, mx, org = vec(p[2]), vec(p[3]), vec(p[4].replace("origin", ""))
            res["props"][name] = [round(v, 3) for v in mn + mx]
            res["rel"][name] = int(p[1].split()[1])
            cur = {"key": keys.get(ref), "name": name, "mn": mn, "mx": mx, "org": org, "rays": [], "kids": []}
            if cur["key"] in ROOMS:
                res["rooms"][cur["key"]] = cur
        elif line.startswith(" CHILD") and cur:
            p = [s.strip() for s in line[6:].split("|")]
            cur["kids"].append({"prefab": p[0], "pos": vec(p[1][4:]), "right": vec(p[2][6:]), "up": vec(p[3][3:]),
                                "fwd": vec(p[4][4:]), "mn": vec(p[5]), "mx": vec(p[6])})
        elif line.startswith(" RAY") and cur:
            m = re.match(r" RAY (\S+) (\S+) \| (\S+) \| from (.+)", line)
            cur["rays"].append((m.group(1), float(m.group(2)), float(m.group(3)), vec(m.group(4))))
        elif line.startswith(" H "):
            res["site"].append(vec(line[3:]))
        elif line.startswith("SITE"):
            print(line, flush=True)
    (TMP / "probe_raw.txt").write_text(text, encoding="utf-8")
    rooms = {}
    for r in res["rooms"].values():
        o = r["org"]
        room = {"name": r["name"]}
        floor = [fr[1] - d - o[1] for dn, h, d, fr in r["rays"] if dn == "down" and d >= 0]
        room["floor"] = round(floor[0], 3) if floor else round(r["mn"][1], 3)
        walls = {}
        for ax, i in (("x", 0), ("z", 2)):
            for sg in "+-":
                ds = [d for dn, h, d, fr in r["rays"] if dn == sg + ax and h > 0 and d >= 0]
                frs = [fr for dn, h, d, fr in r["rays"] if dn == sg + ax and h > 0]
                fr = frs[0] if frs else o
                if ds:
                    walls[sg + ax] = round(fr[i] - o[i] + (min(ds) if sg == "+" else -min(ds)), 3)
                else:
                    walls[sg + ax] = None
        room["open"] = [w for w, v in walls.items() if v is None]
        room["x0"] = walls["-x"] if walls["-x"] is not None else round(r["mn"][0] + 0.15, 3)
        room["x1"] = walls["+x"] if walls["+x"] is not None else round(r["mx"][0] - 0.15, 3)
        room["z0"] = walls["-z"] if walls["-z"] is not None else round(r["mn"][2] + 0.15, 3)
        room["z1"] = walls["+z"] if walls["+z"] is not None else round(r["mx"][2] - 0.15, 3)
        if room["open"]:
            room["back"] = {"+z": "-z", "-z": "+z", "+x": "-x", "-x": "+x"}[room["open"][0]]
        ops = []
        for k in r["kids"]:
            pf = k["prefab"].rsplit("/", 1)[-1]
            if not re.search(r"Door|Win|Hatch|Gate", pf, re.I):
                continue
            pts = []
            for a in (k["mn"][0], k["mx"][0]):
                for b in (k["mn"][1], k["mx"][1]):
                    for c in (k["mn"][2], k["mx"][2]):
                        pts.append([k["pos"][j] + a * k["right"][j] + b * k["up"][j] + c * k["fwd"][j] for j in range(3)])
            lo = [min(p[j] for p in pts) for j in range(3)]
            hi = [max(p[j] for p in pts) for j in range(3)]
            cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
            dist = {"-x": abs(cx - room["x0"]), "+x": abs(cx - room["x1"]), "-z": abs(cz - room["z0"]), "+z": abs(cz - room["z1"])}
            w = min(dist, key=dist.get)
            u0, u1 = (lo[2], hi[2]) if w in ("-x", "+x") else (lo[0], hi[0])
            ops.append([w, round(u0, 3), round(u1, 3), round(lo[1] - room["floor"], 3), round(hi[1] - room["floor"], 3), pf])
        room["openings"] = [o_[:5] for o_ in ops]
        room["opening_names"] = [o_[5] for o_ in ops]
        base = {"garage_vit": "garage", "forrad_falu": "forrad", "friggebod_falu": "friggebod",
                "forrad2_falu": "forrad2", "vedbod_falu": "vedbod"}[r["key"]]
        rooms[base] = room
        print("ROOM", base, json.dumps(room), flush=True)
    res["rooms"] = rooms
    del res["raw_children"]
    (HERE / "probe.json").write_text(json.dumps(res, indent=1), encoding="utf-8")


def capture():
    shots = TMP / "shots.txt"
    run([PY, Path(os.environ.get("SO_CAPTOOL", HARNESS)) / "capture.py", "--project", PROJECT, "--world", WORLD, "--shots", shots,
         "--out-dir", TMP / "shots", "--work", TMP / "cap", "--session", SESSION, "--timeout", "400"])
    print("CAPTURE DONE", flush=True)


STEPS = {"import": do_import, "gen1": gen1, "probe": probe, "gen2": gen2, "capture": capture}
lock = wb.WorkbenchLock(Path(r"Q:\Claude\wb\wb.lock"), SESSION)
CMD.unlink(missing_ok=True)
with lock:
    for step in os.environ.get("SO_STEPS", "import,gen1,probe,gen2,capture").split(","):
        STEPS[step]()
    print("STEPS DONE", flush=True)
    deadline = time.time() + 20 * 60
    while time.time() < deadline:
        if CMD.exists():
            cmd = CMD.read_text(encoding="utf-8").strip()
            CMD.unlink()
            print("CMD", cmd, flush=True)
            if cmd == "stop":
                break
            for step in cmd.split(","):
                if step in STEPS:
                    STEPS[step]()
            print("CMD DONE", cmd, flush=True)
            deadline = time.time() + 20 * 60
        time.sleep(2)
print("DONE", flush=True)
