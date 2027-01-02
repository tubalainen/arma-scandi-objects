r"""Våra materialtabeller (brandstationens och förskolans) -> .tmp\nyahus\egnamat.json till förhandsbilderna: namn -> textur, färg, strävhet, metall, normal, alfa."""
import importlib.util, json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; RT = H.parents[1]; sys.path.insert(0, str(H))
import spelmat as S
import vanilj as V


STYRKA = {}


def tab(f): m = importlib.util.spec_from_file_location("m", f); x = importlib.util.module_from_spec(m); m.loader.exec_module(x); STYRKA.update(getattr(x, "STYRKA", {})); return x.MAT


ERS = {"tra": (.30, .22, .13), "betong": (.33, .325, .31), "stal": (.35, .36, .37), "plat": (.10, .105, .11), "sand": (.45, .36, .23)}; A = {}
for pre, f, mapp in (("Fsk", RT / "tools/forskola/fsk_mat.py", RT / ".tmp/forskola/tex"), *[(p, H / d / "mat.py", RT / ".tmp/nyahus/in") for p, d in (("Bst", "brand"), ("Stad", "stad"), ("Nat", "nat"), ("Fyr", "fyr"), ("Verk", "verkstad"), ("Jakt", "jakt"), ("Loge", "loge"), ("Man", "mansard"), ("Enp", "enplan")) if (H / d / "mat.py").exists()]):
    for n, (tx, farg, ti, ro, me, *_ ) in tab(f).items():
        r = dict(farg=list(farg or (.95, .95, .95)), ro=min(1, .55 * ro), me=me, ti=ti, tex=None, nmo=None, alfa=None, styrka=STYRKA.get(n, 1))
        if pre == "Fsk" and n in ERS: r["farg"] = ERS[n]
        if tx and tx.startswith("Assets/") and tx.count("/") > 2:
            for q in (tx + "_BCR.edds",):
                try: r["tex"] = S.edds(q)
                except Exception as e: print("ingen", q, e)
            if pre != "Fsk" and r["tex"]: r["nmo"] = S.edds(tx + "_NMO.edds")
        elif tx:
            stam = tx if tx.startswith(("Fsk_", "Bst_", "Stad_", "Nat_", "Fyr_", "Verk_", "Jakt_", "Loge_", "Man_", "Enp_")) else "Fsk_" + tx; m = mapp if not tx.startswith("Fsk_") or pre == "Fsk" else RT / ".tmp/forskola/tex"
            for k, e in (("tex", "BCR"), ("nmo", "NMO"), ("alfa", "A")):
                p = m / f"SO_{stam}_{e}.tif"
                if p.exists(): r[k] = str(p)
            if k == "alfa" and pre == "Fsk" and n not in ("slit", "vaxt", "gras"): r["alfa"] = None
        A[f"SO_{pre}_{n}"] = r
(RT / ".tmp/nyahus/egnamat.json").write_text(json.dumps(A)); print(len(A), "material, utan textur:", [k for k, v in A.items() if not v["tex"]])
