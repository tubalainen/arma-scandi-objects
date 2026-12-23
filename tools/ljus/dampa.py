r"""Halverar ljusstyrkan på moddens egna material (ägaren 2026-12-23: "de är för ljusa").

Husens generatorer skriver ursprungsfärgerna, så skriptet körs efter dem. bygg_publik.py kör det före varje packning.
Det går att köra hur många gånger som helst: dampning.json minns färgen före och efter, och en fil som redan är dämpad rörs inte.

    python tools\ljus\dampa.py             -> dämpar det som inte är dämpat
    python tools\ljus\dampa.py kontroll    -> skriver inget, exit 1 om något återstår

Gäller Color och Color_1..4 (även fjärrmodeller och ruiner). Rörs inte: färger som redan är nästan svarta, dekaler (klotter,
skyltbokstäver), lysande material, smuts och lera, felsökningsmaterial, trähuset, bondgården och den bruna villan, samt tavlor, foton, affischer, mattor och flaggor.
Egna skyltar, reklam och varor saknar färgrad och får en (spelets egna skyltar har 0.4 till 0.6).
"""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1] / "mod/SkandinaviskaObjekt"
MINNE = HERE / "dampning.json"
FAKTOR, SVART = 0.5, 0.10
RAD = re.compile(r"^( Color(?:_[1-4])?) ([\d.]+) ([\d.]+) ([\d.]+)( [\d.]+)?[ \t]*$", re.M)
GRAFIK = re.compile(r"SO_(Skylt_|Reklam_|Butik_(Skylt|Reklam|Varor)$|Bensin_(Grafik|Reklam)$|Station_Grafik$|HA_Skylt$|Skola_Anslag)")


# Trähuset, bondgården och den bruna villan var redan lika mörka som spelets egna hus. Halverade blev de nästan svarta (bild 2026-12-23).
MORKA = re.compile(r"/Nordic/Falu/Data/|SO_Villa60_PanelBrun_")


def halva(m):
    v = [float(m[i]) for i in (2, 3, 4)]
    if max(v) < SVART:
        return m[0]
    return m[1] + "".join(f" {x * FAKTOR:.4f}".rstrip("0").rstrip(".") for x in v) + (m[5] or "")


def farger(t):
    return [m[0].strip() for m in RAD.finditer(t)]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    bara_kolla = sys.argv[1:] == ["kontroll"]
    minne = json.loads(MINNE.read_text(encoding="utf-8")) if MINNE.exists() else {}
    nya, klara, orort = [], 0, []
    for f in sorted((MOD / "Assets").rglob("*.emat")):
        rel, namn = f.relative_to(MOD).as_posix(), f.stem
        t = f.read_bytes().decode("utf-8")
        if re.search("debug|_dbg", rel, re.I):
            continue
        if "MatPBRDecal" in t.split("{")[0] or re.search(r"^ Emissive", t, re.M):
            orort.append(namn)
            continue
        if MORKA.search(rel):
            orort.append(namn)
            continue
        fore = farger(t)
        if rel in minne and fore == minne[rel]["efter"]:
            klara += 1
            continue
        if fore:
            ut = RAD.sub(halva, t)
        elif GRAFIK.match(namn):
            ut = re.sub(r"\{(\r?\n)", lambda m: "{" + m[1] + f" Color {FAKTOR} {FAKTOR} {FAKTOR} 1" + m[1], t, count=1)
        else:
            orort.append(namn)
            continue
        if ut == t:                                        # bara nästan svarta färger
            orort.append(namn)
            continue
        nya.append(namn)
        if not bara_kolla:
            f.write_bytes(ut.encode("utf-8"))
            minne[rel] = {"fore": fore, "efter": farger(ut)}
    if nya and not bara_kolla:
        MINNE.write_text(json.dumps(minne, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8", newline="\n")
    print(f"dämpning: {len(nya)} {'återstår' if bara_kolla else 'dämpade nu'}, {klara} redan dämpade, {len(orort)} lämnade")
    if "-v" in sys.argv:
        print(*orort)
    return 1 if nya and bara_kolla else 0


if __name__ == "__main__":
    raise SystemExit(main())
