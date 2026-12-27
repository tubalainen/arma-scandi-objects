r"""Kontrolltabellen över framsidorna och listan till kartgeneratorn.

    python tools\riktning\tabell.py            objektlista\riktning.md + objektlista\riktning.json
Läser fliken (gm_objekt), objektlista\objekt.json (nya mått) och tools\riktning\fore.json (måtten före vridningen 2026-12-26)."""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools/gm"), str(ROOT / "tools/objektlista")]
import gm_objekt, riktning as R  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
VRIDEN = {"SO_Lamellhus_3van": "trapphusdörrarna", "SO_Radhus_4": "entréerna", "SO_Carport_01": "infarten", "SO_Ladugard_01": "stora porten och stalldörrarna",
          "SO_Lanthandel_01": "entrén och skylten", "SO_Systembolaget_01": "entrén och skylten", "SO_Alko_01": "entrén och skylten",
          "SO_Bensinstation_Butik": "entrén och skylten", "SO_Bensinstation_Skarmtak": "sidan med skylten, mot vägen", "SO_Bensinstation_Mackapar": "pumparna och infarten, mot vägen",
          "SO_Station_01": "gatuentrén; spårsidan ligger nu mot -Z", "SO_Vattentorn_Svamp": "dörren", "SO_Vattentorn_Tegel": "dörren", "SO_Korvkiosk_01": "serveringsluckan",
          "SO_Telefonkiosk_01": "dörren", "SO_Dass_01": "dörren", "SO_Bolag_Flak": "sidan mot kunden", "SO_Alko_Flak": "sidan mot kunden", "SO_Stoppbock": "bommen",
          "SO_Vedbod_Falu": "öppet skjul: bara inredningen vrids, modellen är spelets egen",
          **{f"SO_Polishus_{l}": "entrén och skylten" for l in ("SE", "NO", "DK", "FI")}, **{f"SO_{k}_Kassa_{s}": "kundsidan" for k in ("Butik", "Bolag", "Alko") for s in "HV"},
          "SO_Sjobod_01": "vattensidan (dörren, bryggdäcket)", "SO_Bathus_01": "vattensidan (stora båtporten)"}
INGEN = [(r"SO_Spar_20m", "spår, lika åt båda hållen"), (r"SO_Bensinpump_01", "tvåsidig, grafik på båda sidor"), (r"SO_Bensinstation_Prisskylt", "tvåsidig, bred längs x"),
         (r"SO_Matta_.*", "matta"), (r"SO_(.*_)?(Trafikkon|Sandlada|Skrap|Plank|Ronddisk|Kon)(_.*)?", "rund eller likadan runt om"), (r"SO_(Grep|Hotjuga|Skyffel|Spade)_01", "redskap"),
         (r"SO_Eka_01", "båt, fören pekar mot pilen")]
KVAR = {"SO_Forrad_Falu": (270, "Spelets eget skjul (Shed_02_small) med dörren på gaveln. Modellen kan inte vridas utan att rivningen går sönder.")}
REDAN = {"SO_Villa60_PanelGul": "ingång och garageportar på båda långsidorna", "SO_Villa60_PanelBrun": "ingång och garageportar på båda långsidorna",
         "SO_Villa60_TegelRod": "ingång och garageportar på båda långsidorna", "SO_House_Wooden_E_1I01_Falu": "trappan går ned mot +Z från verandan på gaveln", "SO_Fabrik": "porten och skylten (bara kontrollerad, inte ändrad)"}


def huvud(n):
    return n if n in R.GRAD or n in R.BARA_BARN else re.sub(R.FARG + "$", "", n)


def rader():
    for x in gm_objekt.lista()[0]:
        n = x["res"].rsplit("/", 1)[-1][:-3]
        g = R.grad(n) or R.BARA_BARN.get(n, 0); ingen = next((t for m, t in INGEN if re.fullmatch(m, n)), None)
        if n in KVAR:
            yield n, x["titel"], KVAR[n][0], KVAR[n][0], "kvar", KVAR[n][1]
        elif g:
            yield n, x["titel"], -g % 360, 0, "vriden", VRIDEN[huvud(n)]
        elif ingen:
            yield n, x["titel"], None, None, "utan", ingen
        else:
            yield n, x["titel"], 0, 0, "ratt", REDAN.get(n, "")


if __name__ == "__main__":
    T = list(rader()); ant = {k: sum(r[4] == k for r in T) for k in ("ratt", "vriden", "utan", "kvar")}
    print(len(T), ant); O = {p["namn"]: p for p in json.loads((ROOT / "objektlista/objekt.json").read_text(encoding="utf-8"))["objekt"]}
    if "torr" in sys.argv:
        for r in T:
            if r[4] != "ratt":
                print(*r, sep=" | ")
        print(*[r[0] for r in T if r[4] == "ratt"]); sys.exit()
    ORD = {"ratt": "ingen, redan rätt", "vriden": "vriden", "utan": "ingen, saknar framsida", "kvar": "inte åtgärdad"}
    grad = lambda v: "ingen" if v is None else f"{v}°"  # noqa: E731
    md = ["# Framsidan mot pilen", "", "Pilen i Game Master och Workbench är objektets +Z. 0° = framsidan pekar dit pilen pekar, grader räknas medurs sett uppifrån.",
          f"Alla {len(T)} objekt i fliken: {ant['ratt']} redan rätt, {ant['vriden']} vridna, {ant['utan']} utan framsida, {ant['kvar']} inte åtgärdade. Bevis: bild av varje objekt med pilen inritad, för husen även dörrarnas lägen.", "",
          "| Objekt | Namn | Framsida förut | Framsida nu | Åtgärd | Bevis |", "|---|---|---|---|---|---|"]
    for n, t, a, b, k, bev in T:
        md.append(f"| {n} | {t} | {grad(a)} | {grad(b)} | {ORD[k]}{f' {R.grad(n) or R.BARA_BARN[n]}°' if k == 'vriden' else ''} | {bev or 'bild'} |")
    (ROOT / "objektlista/riktning.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    guid = {}; gm = {}          # kassor och flak finns bara i Game Master-listan
    for r in (ROOT / "tools/gm/matt.txt").read_text(encoding="utf-8").splitlines():
        d = r.split("|")
        if d[0] == "M":
            guid[d[1].split("/")[-1][:-3]] = d[1]; gm[d[1].split("/")[-1][:-3]] = tuple([round(float(v), 3) for v in x.split()] for x in d[4:6])
    fore = json.loads((HERE / "fore.json").read_text(encoding="utf-8")); matt = json.loads((ROOT / "tools/objektlista/matning.json").read_text(encoding="utf-8")); ut = []
    for n, t, a, b, k, bev in T:
        if k == "vriden":
            p = O.get(n, {}); m = matt.get(n, {})
            ut.append({"namn": n, "prefab": guid[n], "vriden_grader": R.grad(n) or R.BARA_BARN[n], "bara_inredningen": n in R.BARA_BARN, "framsida_fore": a, "framsida_nu": b, "framsida": bev,
                       "fore": fore.get(n), "mins": p.get("mins") or m.get("mins") or gm.get(n, (None, None))[0], "maxs": p.get("maxs") or m.get("maxs") or gm.get(n, (None, None))[1], "golv_m": p.get("golv_m"), "dorrar": m.get("dorrar", [])})
    (ROOT / "objektlista/riktning.json").write_text(json.dumps({"om": "Objekt vars innehåll vridits medurs kring samma origo. Redan byggda kartor: lägg till -vriden_grader på yaw för att huset ska stå som förut.", "objekt": ut}, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    print("vridna i listan", len(ut), "utan mått", [u["namn"] for u in ut if not u["mins"]])
