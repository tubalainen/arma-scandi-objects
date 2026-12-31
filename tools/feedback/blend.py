r"""Kör Blender ett i taget på datorns enda grafikkort. Låset .tmp\render.lock delas med de andra trådarna i projektet.
    python tools\feedback\blend.py <skript.py> [argument ...]        blender -b --factory-startup --python <skript> -- <argument>
Låset tas per omgång och gäller den här processen (namn|pid|tid); det räknas som övergivet bara om processen inte finns. Väntar också på andras blender.exe, avslutar aldrig någon."""
import datetime, os, re, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
BAS = next(p for p in ROOT.parents if (p / ".tmp/blender").exists()); LAS = BAS / ".tmp/render.lock"; EXE = BAS / ".tmp/blender/blender-4.5.18-windows-x64/blender.exe"
lista = lambda f: subprocess.run(["tasklist", "/FI", f, "/NH", "/FO", "CSV"], capture_output=True, text=True, errors="replace").stdout       # noqa: E731
min_rad = f"nordic-feedback|{os.getpid()}|{datetime.datetime.now():%Y-%m-%dT%H:%M:%S}"


def ta(vanta):
    t = time.time()
    while time.time() - t < vanta:
        try:
            with open(LAS, "x", encoding="utf-8") as f:
                f.write(min_rad)
            return True
        except FileExistsError:
            try:
                rad = LAS.read_text(encoding="utf-8"); pid = rad.split("|")[1]
                if pid.isdigit() and f'"{pid}"' not in lista(f"PID eq {pid}") and LAS.read_text(encoding="utf-8") == rad:
                    print("övergivet lås tas bort:", rad, flush=True); LAS.unlink(); continue
            except (OSError, IndexError):
                pass
        time.sleep(1)


def main():
    vanta = int(os.environ.get("VANTA", "90"))
    if not ta(vanta):
        print("RENDERLÅSET ÄR UPPTAGET:", LAS.read_text(encoding="utf-8") if LAS.exists() else "?"); return 75
    try:
        t = time.time()
        while "blender.exe" in lista("IMAGENAME eq blender.exe"):
            if time.time() - t > vanta:
                print("en annan blender.exe kör fortfarande, avstår"); return 75
            time.sleep(1)
        r = subprocess.run([str(EXE), "-b", "--factory-startup", "--python", sys.argv[1], "--", *sys.argv[2:]], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=int(os.environ.get("TID", "100")))
        ut = r.stdout + r.stderr
        print("\n".join(x for x in ut.splitlines() if not re.match(r"Fra:|Blender |\s*$|Saved|Time:", x))[-4000:]); return 1 if "Traceback" in ut else r.returncode
    finally:
        if LAS.exists() and LAS.read_text(encoding="utf-8") == min_rad:
            LAS.unlink()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); raise SystemExit(main())
