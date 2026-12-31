r"""Prov av spärren i fonster.py utan att öppna spelet: en kopia av Windows ping (inget fönster) under ett låtsasnamn.

    python tools\mpprov\prov_fonster.py
Namnet är ett annat än spelets och spärren är en egen, så att andra trådars prov inte tror att spelet är igång."""
import os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fonster as F  # noqa: E402
RIKTIGT = F.FONSTER
F.FONSTER, F.SPARR = r"SoLatsasSpel(?!\w*Server)\w*\.exe", r"Global\SO_ett_spelfonster_prov"
TYST = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
DOLD = dict(TYST, creationflags=subprocess.CREATE_NO_WINDOW)


def barn(exe, logg):
    """Ett av flera skript som vill starta samtidigt: startar, håller öppet en stund, stänger."""
    p = F.starta([exe, "-n", "3", "127.0.0.1"], tid=60, **DOLD)
    n = len(F.oppna())
    p.wait()
    with open(logg, "a") as f:
        f.write(f"{n}\n")


def nekas(tid, gor):
    try:
        gor(tid)
    except F.Upptaget as e:
        return str(e)
    return ""


def halla(tid):
    with F.ensam(tid):
        pass


def main():
    fel, egna = [], []

    def ok(namn, villkor):
        print("OK " if villkor else "FEL", namn, flush=True)
        if not villkor:
            fel.append(namn)
    traff = lambda n: bool(re.fullmatch(RIKTIGT, n, re.I))
    ok("klient, Diag och Workbench räknas som fönster", all(map(traff, ("ArmaReforgerSteam.exe", "ArmaReforgerSteamDiag.exe", "ArmaReforgerWorkbenchSteamDiag.exe", "ArmaReforger_BE.exe"))))
    ok("servern räknas inte", not any(map(traff, ("ArmaReforgerServer.exe", "ArmaReforgerServerDiag.exe", "python.exe"))))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        exe, srv, logg = Path(d) / "SoLatsasSpelDiag.exe", Path(d) / "SoLatsasSpelServerDiag.exe", Path(d) / "logg.txt"
        for e in (exe, srv):
            shutil.copyfile(Path(os.environ["SystemRoot"]) / "System32/PING.EXE", e)
        try:
            s = F.starta([srv, "-n", "90", "127.0.0.1"], **TYST)
            egna.append(s)
            a = F.starta([exe, "-n", "90", "127.0.0.1"], tid=5, **DOLD)
            egna.append(a)
            ok("klienten startar fast servern är igång", s.poll() is None and [p for _, p in F.oppna()] == [a.pid])
            t = time.time()
            e = nekas(3, lambda tid: egna.append(F.starta([exe, "-n", "2", "127.0.0.1"], tid=tid, **DOLD)))
            ok(f"en andra klient nekas efter {time.time() - t:.0f} s, och felet säger vilken process: {e}", str(a.pid) in e)
            ok("den öppna klienten rörs inte", a.poll() is None)
            try:
                egna.append(F.starta([exe, "-server"], tid=1, **DOLD))
                ok("servern med spelets eget program nekas", False)
            except ValueError:
                ok("servern med spelets eget program nekas", True)
            a.kill(), a.wait()
            aktat, F.oppna = F.oppna, lambda: (_ for _ in ()).throw(OSError("tasklist gav inget svar"))
            ok("okänt läge räknas som upptaget", "inget svar" in nekas(1, halla))
            F.oppna = aktat
            P, mest = [subprocess.Popen([sys.executable, __file__, "barn", str(exe), str(logg)]) for _ in range(6)], 0
            while any(p.poll() is None for p in P):
                mest = max(mest, len(F.oppna()))
            rader = logg.read_text().split() if logg.exists() else []
            ok(f"sex skript startar samtidigt: som mest {mest} öppet, alla {len(rader)} blev klara", mest == 1 and rader == ["1"] * 6)
            kod = f"import sys,time\nsys.path.insert(0,{str(HERE)!r})\nimport fonster as F\nF.FONSTER,F.SPARR='x',{F.SPARR!r}\nwith F.ensam(5):\n print('har',flush=True)\n time.sleep(60)"
            h = subprocess.Popen([sys.executable, "-c", kod], stdout=subprocess.PIPE, text=True)
            egna.append(h)
            h.stdout.readline()
            ok("spärren hålls medan ett annat skript startar", bool(nekas(1, halla)))
            h.kill(), h.wait()
            ok("spärren släpps när ett skript dör", not nekas(5, halla))
            oppet = F._k.CreateMutexW(None, False, F.SPARR)                 # som ett skript som redan väntar: annars försvinner låset med handtaget och felet syns inte
            for vad, trasig in (("ett oväntat fel i kontrollen", "F.oppna = lambda: int('x')"), ("Ctrl+C i kontrollen", "F.oppna = lambda: (_ for _ in ()).throw(KeyboardInterrupt())"), ("ett fel i blocket", "F.oppna = lambda: []")):
                kod = f"import sys,time\nsys.path.insert(0,{str(HERE)!r})\nimport fonster as F\nF.SPARR={F.SPARR!r}\n{trasig}\ntry:\n with F.ensam(5):\n  raise ValueError\nexcept (ValueError, KeyboardInterrupt):\n print('fel',flush=True)\ntime.sleep(60)"
                h = subprocess.Popen([sys.executable, "-c", kod], stdout=subprocess.PIPE, text=True)
                egna.append(h)
                ok(f"spärren släpps efter {vad}, fast skriptet lever", h.stdout.readline().strip() == "fel" and not nekas(3, halla) and h.poll() is None)
                h.kill(), h.wait()
            F._k.CloseHandle(oppet)
            kor, tider = subprocess.run, []

            def hanger(cmd, **kw):                                          # tasklist som inte svarar: en riktig process som kör för länge
                tider.append(kw.get("timeout"))
                return kor([str(srv), "-n", "8", "127.0.0.1"], **{**kw, "timeout": kw.get("timeout") and 1})
            subprocess.run = hanger
            try:
                e = nekas(2, halla)
            finally:
                subprocess.run = kor
            ok(f"tasklist som hänger sig avbryts och räknas som upptaget: {e}", all(tider) and "svarade inte" in e)
            ok("spärren är ledig igen efteråt", not nekas(3, halla))
        finally:
            for p in egna:
                if p.poll() is None:
                    p.kill(), p.wait()
    print("PROV", "FEL: " + "; ".join(fel) if fel else "OK")
    return bool(fel)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(barn(*sys.argv[2:]) if sys.argv[1:2] == ["barn"] else main())
