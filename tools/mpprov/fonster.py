r"""Ett spelfönster åt gången på hela datorn (ägarens regel 2026-12-31). Alla prov som startar spelet går genom den här filen.

    p = fonster.starta([exe, ...], cwd=...)     som subprocess.Popen, men en klient väntar tills inget spelfönster är öppet
    with fonster.ensam(): ...                   håller spärren medan något annat program (wb.py) öppnar Workbench
    python tools\mpprov\fonster.py              visar vad som är öppet nu

Som spelfönster räknas allt som heter ArmaReforger*, även Workbench, vem som än har startat det. Undantaget är den dedikerade servern, som körs utan fönster.
Kontrollen och starten sker under ett Windows-mutex: två skript kan inte se "ledigt" samtidigt. Windows släpper det själv om ett skript dör.
Går det inte att läsa vilka processer som är igång räknas det som upptaget. Stänger aldrig någon process."""
import contextlib, csv, ctypes, os, re, subprocess, sys, time
from ctypes import wintypes
FONSTER = r"ArmaReforger(?!\w*Server)\w*\.exe"      # klienten, spelets Diag och Workbench
SPARR = r"Global\SO_ett_spelfonster"
VANTA = 600                                           # sekunder
SVARSTID = 20                                         # sekunder som tasklist får på sig
_k = ctypes.WinDLL("kernel32", use_last_error=True)
_k.CreateMutexW.restype, _k.CreateMutexW.argtypes = wintypes.HANDLE, (wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR)
_k.WaitForSingleObject.restype, _k.WaitForSingleObject.argtypes = wintypes.DWORD, (wintypes.HANDLE, wintypes.DWORD)
_k.ReleaseMutex.argtypes = _k.CloseHandle.argtypes = (wintypes.HANDLE,)


class Upptaget(RuntimeError):
    pass


def oppna():
    """[(namn, process-id)] för varje öppet spelfönster."""
    try:
        r = subprocess.run(["tasklist", "/NH", "/FO", "CSV"], capture_output=True, text=True, errors="replace", timeout=SVARSTID, creationflags=subprocess.CREATE_NO_WINDOW)
    except subprocess.TimeoutExpired:
        raise OSError(f"tasklist svarade inte på {SVARSTID} s") from None
    rader = [x for x in csv.reader(r.stdout.splitlines()) if len(x) > 1 and x[1].isdigit()]
    if r.returncode or len(rader) < 5:
        raise OSError("tasklist gav inget svar")
    return [(x[0], int(x[1])) for x in rader if re.fullmatch(FONSTER, x[0], re.I)]


@contextlib.contextmanager
def ensam(tid=None):
    """Väntar tills inget spelfönster är öppet och håller spärren tills blocket är slut. Upptaget efter tid sekunder."""
    slut, sagt, vem = time.monotonic() + (VANTA if tid is None else tid), False, "ett annat skript håller spärren och startar just nu"
    h = _k.CreateMutexW(None, False, SPARR)
    if not h:
        raise ctypes.WinError(ctypes.get_last_error())
    haller = False                                                           # håller vi spärren? Då släpps den i finally, vilket fel det än blir
    try:
        while True:
            haller = _k.WaitForSingleObject(h, 0) in (0, 0x80)               # 0x80: den förra ägaren dog
            if haller:
                try:
                    f = oppna()
                    vem = ", ".join(f"{n} (process-id {p})" for n, p in f)
                except OSError as e:
                    f = vem = str(e)
                if not f:
                    break
                _k.ReleaseMutex(h)
                haller = False
            if time.monotonic() > slut:
                raise Upptaget(f"startar inget nytt spelfönster: {vem}")
            if not sagt:
                sagt = True
                print("väntar med att öppna spelfönstret:", vem, flush=True)
            time.sleep(1)
        yield
    finally:
        if haller:
            _k.ReleaseMutex(h)
        _k.CloseHandle(h)


def starta(cmd, tid=None, **kw):
    """subprocess.Popen med spärr. Den dedikerade servern startas direkt och utan fönster."""
    cmd = [str(x) for x in cmd]
    if not re.fullmatch(FONSTER, os.path.basename(cmd[0]), re.I):
        kw["creationflags"] = kw.get("creationflags", 0) | subprocess.CREATE_NO_WINDOW
        return subprocess.Popen(cmd, **kw)
    if "-server" in cmd:
        raise ValueError("servern ska köras med ArmaReforgerServerDiag.exe: spelets eget program öppnar ett fönster")
    with ensam(tid):
        return subprocess.Popen(cmd, **kw)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("\n".join(f"{n} {p}" for n, p in oppna()) or "inget spelfönster är öppet")
