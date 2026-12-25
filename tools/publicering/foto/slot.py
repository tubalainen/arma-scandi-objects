r"""En slot (könamn nordic-gmmeny) för utgåvan: hallarnas miniatyrer, hela speltestet på den publika kopian och Workshop-bilderna.
Före: GM_BARA=... run_gm.py nu kopia,gen och foto.py kopia. python slot.py bilder,import,gen,spel gamla,nya"""
import os, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path[:0] = [str(ROOT / "tools/gm"), str(ROOT.parent / "workbench-api-baseline/tools")]
import run_gm as G, wb  # noqa: E401,E402
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
while not G.min_tur():
    time.sleep(3)
print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
try:
    with wb.WorkbenchLock(G.WBQ / "wb.lock", G.SESSION):
        for f in sys.argv[2:] and [sys.argv[2]]:                 # fotona först: de ska granskas medan speltestet går
            subprocess.run([sys.executable, str(HERE / "foto.py"), f], cwd=ROOT)
        if sys.argv[1] != "-":
            G.kor(sys.argv[1])
finally:
    raw = (G.WBQ / "queue.txt").read_bytes().splitlines(keepends=True)
    (G.WBQ / "queue.txt").write_bytes(b"".join(r for r in raw if r.split(b"|")[0].strip() != G.SESSION.encode()))
    print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
