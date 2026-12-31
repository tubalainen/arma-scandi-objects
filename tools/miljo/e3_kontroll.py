r"""Sista kontrollen av etapp 3: modden precis som den ligger på grenen (utan källfiler), i Game Master-menyn.

    python tools\miljo\e3_kontroll.py bygg <arbetsträd>     hela modden ur grenens senaste commit till .tmp\miljo\kontroll
    python tools\miljo\e3_kontroll.py slot [steg,kontroll]  väntar på sin tur (könamn nordic-miljo)
Antalet rader i fliken ska stämma, och etappens objekt samt Näcken och torgstatyn placeras ut ett i taget."""
import os, re, shutil, subprocess, sys, tarfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/gm")]
import run_gm as R  # noqa: E402

T = ROOT / ".tmp/miljo/kontroll"
R.TMP, R.KOPIA, R.SESSION = T, T / "mod/SkandinaviskaObjekt", "nordic-miljo"
ETAPP3 = "Skogstroll|Sjojungfru|Glasskiosk|Grav(ljus|lykta)|Kraftly|Vardkas|Sjomansminne|Kummel|Damm_Nacken|Svardsbryterskan_Torg"


def bygg(tra):
    shutil.rmtree(T, ignore_errors=True)
    T.mkdir(parents=True)
    p = subprocess.Popen(["git", "-C", tra, "archive", "HEAD", "--", "mod/SkandinaviskaObjekt", *(f":(exclude,glob)mod/**/*.{x}" for x in ("tif", "fbx", "txo"))], stdout=subprocess.PIPE)
    with tarfile.open(fileobj=p.stdout, mode="r|") as t:
        t.extractall(T, filter="data")
    assert p.wait() == 0
    gm = re.search(r'Parent "([^"]+)"', (R.MOD / "Worlds/SO_Test_GM.ent").read_text(encoding="utf-8"))[1]
    R.varld("SO_GMT", R.VARLD["SO_GMT"], gm, "")
    rader = re.findall(r'"(\{\w+\}[^"]+)"', (R.KOPIA / R.CONF).read_text(encoding="utf-8").partition("m_Prefabs")[2])
    saknas = [r for r in rader if not (R.KOPIA / r.partition("}")[2]).exists()]
    assert not saknas and len(set(rader)) == len(rader), saknas[:5]
    R.write(T / "gm_test.txt", "\n".join(rader) + "\n")
    print("rader", len(rader), "| provas", sum(bool(re.search(ETAPP3, r)) for r in rader))


if __name__ == "__main__":
    if sys.argv[1] == "bygg":
        bygg(sys.argv[2])
    else:
        sys.path.insert(0, str(ROOT / "tools/miljo"))
        import e3_prov as E
        os.environ["GM_SPEL"] = ETAPP3

        def kontroll():
            R.TMP, R.KOPIA = T, T / "mod/SkandinaviskaObjekt"               # steget "lista" byter dem
            with E.K.fonster.ensam():
                R.spel()
            t = (T / "spel_console.log").read_text(encoding="utf-8", errors="replace")
            m = re.search(r"GMT resultat (\d+) av (\d+)", t)
            fel = [x[-200:] for x in t.splitlines() if "SCRIPT    (E)" in x or " (E)" in x and re.search(ETAPP3 + "|SgKr|SgGl", x)]
            print("RESULTAT", m and m[0], "| fliken", "GMT tab count OK" in t, "| fel", len(fel), *fel[:10], sep="\n  ", flush=True)
            return bool(m and m[1] == m[2] and "GMT tab count OK" in t and not fel)
        E.STEG["kontroll"] = kontroll
        raise SystemExit(E.slot(sys.argv[2].split(",") if len(sys.argv) > 2 else ["kontroll"], int(os.environ.get("MIN", 10))))
