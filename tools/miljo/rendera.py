r"""En rendering eller bakning på grafikkortet åt gången på hela datorn:  python tools\miljo\rendera.py <kommando ...>
Låsfil: .tmp\render.lock i projektmappen, "namn|process-id|tid", delas med de andra trådarna. Skilt från Workbench-kön (Q:\Claude\wb), som inte rörs.
Skapas odelbart (O_CREAT|O_EXCL), tas bort i finally och bara om den är vår. Någon annans lås räknas som övergivet bara om dess process inte lever.
Väntar också på Blender som kör utan lås, och stoppar aldrig någon annans process. NAMN och VANTA (sekunder) i miljön."""
import os, re, shutil, subprocess, sys, time
LAS = r"Q:\Claude\skandinaviska objekt\.tmp\render.lock"
NAMN, MAX = os.environ.get("NAMN", "nordic-miljo"), int(os.environ.get("VANTA", 3000))


def lista(filt):
    return subprocess.run(["tasklist", "/NH", "/FO", "CSV", "/FI", filt], capture_output=True, text=True, errors="replace").stdout


def ta():
    try:
        fd = os.open(LAS, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except (FileExistsError, PermissionError):
        return False
    with os.fdopen(fd, "w") as f:
        f.write(f"{NAMN}|{os.getpid()}|{time.strftime('%Y-%m-%dT%H:%M:%S')}\n")
    return True


def text():
    try:
        return open(LAS, encoding="utf-8", errors="replace").read()
    except OSError:
        return ""


def slapp():
    if text().startswith(f"{NAMN}|{os.getpid()}|"):
        os.remove(LAS)


def stada_dott():
    t = text()
    m = re.match(r"[^|]*\|\s*(\d+)\s*\|", t)                                # okänt format eller halvskrivet: räknas som levande
    if m and f'"{m[1]}"' not in lista(f"PID eq {m[1]}") and text() == t:
        print("RENDERLÅS: övergivet, processen lever inte:", t.strip(), flush=True)
        os.remove(LAS)


def main():
    t0 = time.time()
    while True:
        if ta():
            try:
                if "blender.exe" not in lista("IMAGENAME eq blender.exe").lower():
                    return subprocess.run([shutil.which(sys.argv[1]) or sys.argv[1], *sys.argv[2:]]).returncode    # which: annars tar Windows WSL:s bash
            finally:
                slapp()
        else:
            stada_dott()
        if time.time() - t0 > MAX:
            print("RENDERLÅS: väntat för länge.", text().strip() or "en annan Blender kör", flush=True)
            return 9
        time.sleep(4)


sys.exit(main())
