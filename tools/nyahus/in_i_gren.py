r"""Lägger en provad hustyp i mod\ i dess egen git-gren. Den delade mappen mod\ rörs inte.

    python tools\nyahus\in_i_gren.py <hus> <worktree>          t.ex. fyr .tmp\github\nyahus-fyr
Bara husets egna filer: det Workbench har byggt i provaddonet, Game Master-filerna och menybilderna (steget meny i run_nyahus.py).
Raderna i Game Masters register och objektlistan är gemensamma och läggs in sist, för alla husen på en gång."""
import re, shutil, subprocess, sys
from pathlib import Path
hus, W = sys.argv[1], Path(sys.argv[2]).resolve(); sys.argv = ["x", hus]
import run_nyahus as R
SLUT = {".fbx": (".fbx", ".txo", ".xob", ".xob.meta"), ".tif": (".tif", ".edds", ".edds.meta")}
TITEL = {"SO_Brandstation_01": "Brandstation (fire station)", "SO_Stadshus_01": "Stadskärnehus, bostäder (town house)", "SO_Stadshus_02": "Stadskärnehus, konditori (town house, cafe)", "SO_Natstation_01": "Transformatorstation, tegeltorn (transformer tower, brick)",
         "SO_Natstation_02": "Transformatorstation, putsat torn (transformer tower, plaster)", "SO_Stallverk_01": "Ställverk, långt (switchgear building, long)", "SO_Stallverk_02": "Ställverk med torn (switchgear building, tower)", "SO_Fyr_01": "Fyr, Tärnholmen (lighthouse, tall)",
         "SO_Fyr_02": "Fyr, Kråkskär (lighthouse, medium)", "SO_Fyr_03": "Fyr, Måsklippan (lighthouse, slim)", "SO_Fyr_04": "Fyr, Lillhällan (light beacon)", "SO_Verkstad_01": "Bilverkstad (car workshop)", "SO_Verkstad_02": "Däckhotell, garage (tyre storage)",
         "SO_Verkstad_03": "Mekanisk verkstad (metal workshop)", "SO_Jakttorn_01": "Jakttorn, pass 7 (hunting tower)", "SO_Jakttorn_02": "Jakttorn med tak, pass 12 (hunting tower, roofed)"}
sys.path += [str(Path(__file__).resolve().parents[1] / d) for d in ("gm", "skyltar")]
import gm_objekt, skyltnamn  # noqa: E402,E401
TITEL |= {n: t for n, t in gm_objekt.NAMN.items() if n.startswith(("SO_Loge_", "SO_Mansard_", "SO_Enplansvilla_"))} | skyltnamn.TITEL


MAPPAR = {"Brandstation": "brand", "Stad": "stad", "Nat": "nat", "Fyr": "fyr", "Verk": "verkstad", "Jakttorn": "jakt", "Loge": "loge", "Mansard": "mansard", "Enplansvilla": "enplan"}
agare = lambda r: "skyltar" if "/Signs/Nordic/" in "/" + Path(r).as_posix() else next((h for m, h in MAPPAR.items() if f"/Nordic/{m}/" in "/" + Path(r).as_posix() + "/"), None)


def filer():
    """{sökväg i modden: byggd fil}. Det hus vars mapp filen ligger i äger den, även om bara ett annat hus använder den: annars lägger två grenar in samma fil."""
    ut = {}
    for h in [hus, *(x for x in MAPPAR.values() if x != hus)]:
        IN, SRC = (R.ROOT / f".tmp/nyahus/spel/{h}" / d for d in ("in", "addons/SO_MiljoProv"))
        for f in IN.rglob("*"):
            r = f.relative_to(IN)
            if not f.is_file(): continue
            if agare(r) is None: assert h != hus, f"ingen ägare: {r}"
            if agare(r) != hus and (h != hus or (R.MOD / r).exists()): continue          # nytt material i en äldre hustyps mapp följer med huset som behöver det
            for q in ([r.with_name(r.stem + s) for s in SLUT[r.suffix]] if r.suffix in SLUT else [r]): ut.setdefault(q, SRC / q)
    ut.update({f.relative_to(R.SRC): f for f in (R.SRC / "UI").rglob("*") if f.is_file()}); return ut


def main():
    MOD = W / "mod/SkandinaviskaObjekt"; assert (W / ".git").exists(), W; MOD.mkdir(parents=True, exist_ok=True); INNE = {q[len("mod/SkandinaviskaObjekt/"):] for q in subprocess.run(["git", "-C", str(W), "ls-tree", "-rz", "--name-only", "origin/main", "mod/SkandinaviskaObjekt"], capture_output=True, check=True).stdout.decode("utf-8").split("\0")}; L = filer(); assert not (d_ := [str(r) for r in L if r.as_posix() in INNE]), ("finns redan i main", d_[:5]); saknas = sorted(str(r) for r in L if not L[r].exists() and r.suffix != ".txo"); n = byte = 0; assert not saknas, saknas[:10]
    for r in sorted(L):
        k, m = L[r], MOD / r
        if not k.exists(): continue
        if not m.exists() or m.read_bytes() != k.read_bytes(): m.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(k, m); n += 1; byte += k.stat().st_size
    gor = R.gor_e.gor; bild = lambda x: next((re.search(r'Name "([^"]+)"', f.read_text(encoding="utf-8"))[1] for f in (R.SRC / "UI").rglob(f"{x}.edds.meta")), "")
    R.gor_e.gor = lambda res, t, tema, b, *a: gor(res, TITEL[t], "112" if hus == "skyltar" else tema, bild(t), *a); E = R.e_filer(MOD); R.gor_e.gor = gor
    egna = {r.as_posix() for r in L}; andra = set()
    for r in L:                                                     # allt som pekas ut ska finnas i spelet, i modden eller bland husets egna filer
        if r.suffix in (".et", ".emat") or r.name.endswith(".xob.meta"):
            for m in re.findall(r'"\{\w+\}([^"]+)"', L[r].read_text(encoding="utf-8", errors="replace")):
                if m not in egna and m not in R.gen.R and m not in INNE and m + ".meta" not in INNE: andra.add((agare(m) or "SAKNAS", m))
    print(hus, "filer", len(L), "nya eller ändrade", n, f"{byte / 1e6:.0f} MB", "Game Master", len(E), "utan bild", [x for x in E if not bild(x)]); [print("  behöver", h, len(q), q[:4]) for h in sorted({a for a, _ in andra}) for q in [sorted(m for a, m in andra if a == h)]]


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8", errors="replace"); main()
