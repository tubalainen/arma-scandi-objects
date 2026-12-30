r"""Öppnar granskningskartan i Workbench med ägarens egen profil, för Publish Project (könamn nordic-granskning). Låset följer fönstret.
Ingen inloggning och inga ändringar görs här. Uppladdningen görs i fönstret, och synligheten ska vara Unlisted."""
import sys, time
import run_granskning as R
import wb
while not R.min_tur():
    time.sleep(3)
i = wb.Install()
with wb.WorkbenchLock(R.WBQ / "wb.lock", R.SESSION) as lock:
    for s in (sys.argv[1].split(",") if sys.argv[1:] else []):                      # t.ex. provciv,strand: fönstret öppnas bara om stegen går igenom
        ok = R.STEG[s]()
        print("==", s, "OK" if ok else "INTE GODKÄNT", flush=True)
        if not ok:
            sys.exit(1)
    p = wb.launch(i, ["-gproj", str(R.K.ADDON / "addon.gproj"), "-addonsDir", f"{i.game_addons},{R.MODS}", "-wbModule=ResourceManager"])
    lock.hand_over(p.pid)
t = []
for _ in range(60):
    time.sleep(2)
    t = [x for _, x in wb.windows(p.pid)]
    if any("Resource" in x for x in t) or p.poll() is not None:
        break
print("OPPET pid", p.pid, "avslutat" if p.poll() is not None else t, flush=True)
