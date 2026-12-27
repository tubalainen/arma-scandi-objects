r"""Snabbsläpp av fabriksrättningen (1.0.6, 2026-12-27): 1.0.5 plus bara SO_Fabrik.et, ur en egen kopia i .tmp\snabb.
Körs av run_riktning.py: fabrikpack (packa, jämför med 1.0.5), fabrikmp (server och två klienter mot det packade), fabrikut (ladda upp)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; KIT = ROOT.parent / "workbench-api-baseline/tools"; S = ROOT / ".tmp/snabb"
sys.path[:0] = [str(KIT), str(ROOT / "tools/mpprov"), str(ROOT / "tools/publicering"), str(ROOT / "tools/utstallning")]
UT, PACK, FORRA, OK = S / "publik/SkandinaviskaObjekt", S / "packad/SkandinaviskaObjekt", S / "packad_105", S / "godkand.txt"
FAB = "Prefabs/Structures/Industrial/Nordic/Fabrik/SO_Fabrik.et"


def jamfor():
    import pak
    (ma, a), (mb, b) = (pak.entries(str(p / "data.pak")) for p in (FORRA, PACK)); a, b = ({e[0]: e for e in x} for x in (a, b))
    skiljer = sorted(set(a) ^ set(b)) + sorted(f for f in set(a) & set(b) if pak.read(ma, *a[f][1:]) != pak.read(mb, *b[f][1:]))
    print("filer 1.0.5", len(a), "1.0.6", len(b), "skiljer", skiljer, flush=True)
    if skiljer != [FAB]:
        raise RuntimeError("paketet skiljer sig i mer än fabriken")


def avtryck():
    import hashlib
    return hashlib.sha256((PACK / "data.pak").read_bytes()).hexdigest()


def pack(must, session):
    OK.unlink(missing_ok=True); must([sys.executable, KIT / "wb.py", "pack", UT, PACK, "--session", session]); jamfor()


def mp():
    import re, run_mpprov as M
    M.MODDIR[0] = PACK.parent; r = M.prov("paket106", M.fall()["a"]); bas = sorted((M.TMP / "kor").glob("*_paket106"))[-1]
    for k in ("server", "klient1", "klient2"):
        t = M.wb.console_log(bas / k); fel = [x for x in t.splitlines() if re.search(r"\(E\)|RplCreationError", x)]
        print(k, "felrader", len(fel), "varav om vår mod", [x[:200] for x in fel if re.search(r"SO_|Nordic|4011137F1A614505", x)][:8], flush=True)
    if not M.ok(r):
        raise RuntimeError("server- och klientprovet föll")
    OK.write_text(avtryck(), encoding="utf-8")


def ut():
    import run_provpack as P
    if not OK.exists() or OK.read_text(encoding="utf-8") != avtryck():
        raise RuntimeError("paketet är inte provat")
    jamfor(); P.UT, P.PACK = UT, PACK
    if P.publicera("1.0.6", str(ROOT / "publicering_1.0.6/andringar.txt")):
        raise RuntimeError("inte publicerad")


# 1.0.7, de vända husen: samma prov och uppladdning mot det publika paketet ur bygg_publik.py (steget publikpack)
VPACK, VOK = ROOT / ".tmp/publik_packad/SkandinaviskaObjekt", ROOT / ".tmp/riktning/godkand_107.txt"
VHUS = ("SO_Systembolaget_01", "SO_Lanthandel_01", "SO_Station_01", "SO_Lamellhus_3van", "SO_Polishus_SE", "SO_Fabrik")


def _sha(p):
    import hashlib
    return hashlib.sha256((p / "data.pak").read_bytes()).hexdigest()


def vandamp():
    import re, run_mpprov as M
    VOK.unlink(missing_ok=True); M.MODDIR[0] = VPACK.parent; fel = []
    for n in VHUS:
        e = next((M.MOD / "PrefabsEditable").rglob(f"E_{n}.et")).relative_to(M.MOD).as_posix(); r = M.prov(n, M.ref(e)); bas = sorted((M.TMP / "kor").glob(f"*_{n}"))[-1]
        vara = [x[:200] for k in ("server", "klient1", "klient2") for x in M.wb.console_log(bas / k).splitlines() if re.search(r"\(E\)", x) and re.search(r"SO_|Nordic|4011137F1A614505", x)]
        print("MP", n, "ok", M.ok(r), "loggfel om vår mod", vara[:5], flush=True); fel += [] if M.ok(r) and not vara else [n]
    if fel:
        raise RuntimeError(f"server- och klientprovet föll: {fel}")
    VOK.write_text(_sha(VPACK), encoding="utf-8")


def vandaut():
    """Ett kommando: raden vandaut i steg.txt. Körs först när kartgeneratorns PR 868 är mergad."""
    import run_provpack as P
    if not VOK.exists() or VOK.read_text(encoding="utf-8") != _sha(VPACK):
        raise RuntimeError("paketet är inte provat")
    P.UT, P.PACK = ROOT / ".tmp/publik/SkandinaviskaObjekt", VPACK
    if P.publicera("1.0.7", str(ROOT / "publicering_1.0.7/andringar.txt")):
        raise RuntimeError("inte publicerad")
