r"""GM-speltest: en Workbench-slot med ett och samma lås.

1. Två bilder av GM-världen (krockar husen med Arlands egna objekt?).
2. Workbench öppnas med SO_Test_GM i Game Master Play och lämnas öppen för den som testar;
   låset skrivs över på Workbench-processens pid och följer den tills fönstret stängs.

    python tools\run_gm_test.py
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path.insert(0, str(HARNESS))
import wb  # noqa: E402

WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / "gm"
TMP.mkdir(parents=True, exist_ok=True)
(TMP / "shots.txt").write_text(
    f"GM_oversikt|1575 70 2790|0 -0.45 1\n"
    f"GM_uppifran|1575 260 2850|0 -1 0.01\n", encoding="utf-8")
(TMP / "cam.txt").write_text("1575 48 2835|0 -0.3 1\n", encoding="utf-8")

lock = wb.WorkbenchLock(Path(r"Q:\Claude\wb\wb.lock"), "nordic-proto")
with lock:
    py = sys.executable
    r = subprocess.run([py, str(HARNESS / "capture.py"), "--project", str(ROOT / "mod" / "SkandinaviskaObjekt"),
                        "--world", WORLD, "--shots", str(TMP / "shots.txt"), "--out-dir", str(TMP / "shots"),
                        "--work", str(TMP / "cap"), "--session", "nordic-proto", "--timeout", "400"], cwd=ROOT)
    print("capture exit", r.returncode, flush=True)
    p = subprocess.run([py, str(HARNESS / "wb.py"), "run", "--plugin", "SO_PlayGMPlugin",
                        "--source", str(ROOT / "tools" / "plugins" / "SO_PlayGMPlugin.c"),
                        "--project", str(ROOT / "mod" / "SkandinaviskaObjekt"), "--world", WORLD,
                        "--input", str(TMP / "cam.txt"), "--work", str(TMP / "play"), "--stay-open",
                        "--timeout", "400", "--tag", "[SO]", "--session", "nordic-proto"],
                       cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(p.stdout[-4000:], p.stderr[-2000:], flush=True)
    m = re.search(r"^pid (\d+)", p.stdout, re.M)
    if p.returncode == 0 and m and wb.pid_alive(int(m.group(1))):
        lock.hand_over(int(m.group(1)))       # Workbench lever vidare åt testaren: låset följer den
        print("lock handed to Workbench pid", m.group(1), flush=True)
    else:
        print("Workbench not left running; lock released", flush=True)
