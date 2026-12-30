r"""Slutprov efter publiceringen (könamn nordic-granskning): en server på 127.0.0.1 hämtar modden från Workshop med samma
scenarioId och mods som ägaren ska ha i config.json, laddar kartan och jämför filerna med det provade paketet."""
import hashlib, json, re, secrets, subprocess, sys, time
from pathlib import Path
import run_granskning as R
import wb
UT = R.TMP / "slutprov"
GRUND = UT.parent
SCEN = "{5D83A6F01C9E472B}Missions/SO_Granskning.conf"
MODS = [{"modId": "7E51D0C49A3B6F28", "name": "Swedish Objects - Test Map", "version": "1.0.0"},
        {"modId": "4011137F1A614505", "name": "Swedish Objects", "version": "1.0.11"}]
def main():
    if UT.exists():
        sys.exit(f"{UT} finns redan, provet behöver en tom mapp")
    while not R.min_tur():
        time.sleep(3)
    i = wb.Install()
    with wb.WorkbenchLock(R.WBQ / "wb.lock", R.SESSION):
        prof = UT / "profil"; prof.mkdir(parents=True)
        pw = secrets.token_urlsafe(12)
        c = {"bindAddress": "127.0.0.1", "bindPort": 2311, "publicAddress": "127.0.0.1", "publicPort": 2311,
             "a2s": {"address": "127.0.0.1", "port": 17788},
             "game": {"name": "lokalt slutprov", "password": pw, "passwordAdmin": pw + "a", "scenarioId": SCEN, "maxPlayers": 4,
                      "visible": False, "crossPlatform": False, "gameProperties": {"battlEye": False}, "mods": MODS}}
        (UT / "config.json").write_text(json.dumps(c, indent=2), encoding="utf-8")
        p = subprocess.Popen([str(i.server), "-config", str(UT / "config.json"), "-profile", str(prof), "-addonDownloadDir", str(UT / "hamtat"), "-maxFPS", "30"],
                             cwd=i.server.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
        print("server pid", p.pid, flush=True)
        t0, uppe, text = time.time(), None, ""
        try:
            while time.time() - t0 < 900 and p.poll() is None:
                time.sleep(2)
                l = sorted(prof.glob("logs/*/console.log"))
                text = l[-1].read_text(encoding="utf-8", errors="replace") if l else ""
                if uppe is None and "[SO Granskning] US och CIV valbara: true" in text:
                    uppe = time.time(); print(f"kartan uppe efter {uppe - t0:.0f} s", flush=True)
                if uppe and time.time() - uppe > 20:
                    break
        finally:
            dog = p.poll()
            if dog is None:
                p.kill(); p.wait()
    ok = uppe is not None and dog is None
    print("avslutad av sig själv:", dog)
    for r in text.splitlines():
        if re.search(r"Addon Download started|ready to use|SO Granskning|\(F\):|BACKEND\s+\(E\)|SO_Granskning.conf|version", r, re.I):
            print("  ", r[:210])
    fel = [r for r in text.splitlines() if re.search(r"\((E|F)\)", r)]
    print("fel i loggen:", len(fel)); [print("  E", r[:210]) for r in fel[:15]]
    facit = {Path(b.lstrip("*")).name: a for a, b in (r.split(None, 1) for r in (GRUND / "packad.sha").read_text().splitlines())}
    for g in ("7E51D0C49A3B6F28", "4011137F1A614505"):
        for d in (UT / "hamtat" / "addons").glob(f"*{g}*"):
            for f in sorted(x for x in d.iterdir() if x.is_file()):
                h = hashlib.sha256(f.read_bytes()).hexdigest()
                print(d.name, f.name, f.stat().st_size, ("LIKA" if facit.get(f.name) == h else "OLIKA") if g[0] == "7" else h[:12])
                if g[0] == "7" and f.name == "data.pak": ok &= facit["data.pak"] == h
    r0 = GRUND / "ws" / "addons"
    for d in r0.glob("*4011137F1A614505*"):
        n = next((UT / "hamtat" / "addons").glob("*4011137F1A614505*"), None)
        if n: print("Swedish Objects samma data.pak som provad 1.0.11:", (d / "data.pak").stat().st_size == (n / "data.pak").stat().st_size and hashlib.sha256((d / "data.pak").read_bytes()).digest() == hashlib.sha256((n / "data.pak").read_bytes()).digest())
    print("SLUTPROV", "GODKÄNT" if ok else "INTE GODKÄNT")
main()
