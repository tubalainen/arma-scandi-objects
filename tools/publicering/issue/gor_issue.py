r"""Ärendet till kartgeneratorn om att använda Arma Scandinavian Objects.

    python tools\publicering\issue\gor_issue.py                    skriver .tmp\issue\issue.md och listar vad som saknas
    python tools\publicering\issue\gor_issue.py --uppdatera 1.0.0 766   byter bara tabellen och testfilen i ärendet, resten av texten rörs inte
    python tools\publicering\issue\gor_issue.py --skapa 1.0.0      skapar ärendet på GitHub (först när modden finns på Workshop)

Kör först tools\objektlista\gen_objektlista.py så att objekt.json är aktuell. Texten står i mall.md.
"""
from __future__ import annotations

import json, re, subprocess, sys, urllib.error, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REPO = "tubalainen/arma_reforger_base_map_generator_ng"
TITEL = "feat: Arma Scandinavian Objects as a second object pack on Scandinavian maps"
SENARE = {"SO_Sjobod": "boathouse", "SO_Bathus": "boathouse", "SO_Bensinstation": "petrol station"}   # egna ärenden
EN = {"vid fritidshus och sjöbodar": "by cabins and boathouses", "(på landet)": "(rural)", "(stor)": "(large)", "(byggnaden)": "(the building)", "(fristående punkt)": "(free-standing node)", "nära vatten": "near water"}
STATUS = {"speltestad": "played", "skript": "played by script", "fel": "played, fix in progress", "delvis": "partly played", "bilder": "seen in Workbench", "otestad": "placed in Game Master only"}
TYP = {"Building_Apartments": "apartment blocks", "Building_Church": "a church", "Building_School": "a school", "Building_Garage": "garages and a carport",
       "Building_Shed": "sheds", "Building_Industrial": "industrial buildings", "Building_Commercial": "a grocery shop",
       "Building_Civic": "a railway station", "Building_Kiosk": "a hot-dog kiosk"}


def en(t):
    for a, b in EN.items():
        t = t.replace(a, b)
    if re.search(r"[åäöÅÄÖ]", t):
        raise SystemExit(f"oöversatt kartdata: {t!r}, lägg till i EN")
    return t


def v(x):
    return "?" if x is None else f"{x:g}"


def bygg(version):
    data = json.loads((ROOT / "objektlista/objekt.json").read_text(encoding="utf-8"))
    hus = [o for o in data["objekt"] if o["kategori"].startswith("Building_") and o["publik"]]
    nu = [o for o in hus if o["guid"] and not o["namn"].startswith(tuple(SENARE))]
    brist = [f"{o['namn']}: inte byggd än" for o in hus if not o["guid"]]
    brist += [f"{o['namn']}: saknar {', '.join(o['saknas'])}" for o in nu if o.get("saknas")]
    brist += [f"{o['namn']}: {STATUS[o['status']]}" for o in nu if o["status"] == "otestad"]
    rad = ["| Prefab | Category, OSM | Size | Centre | Foundation | Floor | Front | Steps | Variant group | Checked |", "|---|---|---|---|---|---|---|---|---|---|"]
    fixtur = {}
    for o in nu:
        rad.append("| `{}`<br>{}{} | {}<br>{} | {:g} × {:g}, {:g} | {:g}, {:g} | {} | {} | {} | {} | {} | {} |".format(
            o["resurs"], "" if o["klass"] == "SCR_DestructibleBuildingEntity" else o["klass"] + ", ",
            "RELATIVE_Y" if o["relative_y"] else "**absolute Y**", o["kategori"], ", ".join(f"`{en(t)}`" for t in o["osm"]),
            o["bredd_x"], o["djup_z"], o["hojd"], *o["centrum_xz"], v(o["grund_m"]), v(o["golv_m"]), v(o["framsida_grader"]),
            {True: "yes", False: "no"}.get(o.get("trappa_ute"), "?"), o.get("variantgrupp") or "", STATUS[o["status"]]))
        fixtur[o["prefab"]] = {"guid": o["guid"], "class": o["klass"], "relative_y": o["relative_y"], "mins": o["mins"], "maxs": o["maxs"]}
    klasser = "All are `SCR_DestructibleBuildingEntity` unless another class is named.\n\n"
    senare = [o["namn"] for o in hus if o["guid"] and o["namn"].startswith(tuple(SENARE))]
    fix = {"addon": {"name": data["addon"]["titel"], "id": data["addon"]["id"], "guid": data["addon"]["guid"], "version": version}, "prefabs": fixtur}
    fix_t = "{\n" + f' "addon": {json.dumps(fix["addon"])},\n "prefabs": {{\n' + ",\n".join(f"  {json.dumps(k)}: {json.dumps(x)}" for k, x in fixtur.items()) + "\n }\n}"
    json.loads(fix_t)
    typer = [t for k, t in TYP.items() if any(o["kategori"] == k for o in nu)]
    s = (HERE / "mall.md").read_text(encoding="utf-8")
    for k, x in {"GUID": data["addon"]["guid"], "ID": data["addon"]["id"], "VERSION": version, "TILLSKOTT": ", ".join(typer[:-1]) + " and " + typer[-1],
                 "TABELL": klasser + "\n".join(rad), "FIXTUR": fix_t,
                 "SENARE": "Also in the addon, for the follow-ups: " + ", ".join(f"`{n}`" for n in senare) + "." if senare else ""}.items():
        s = s.replace(f"@{k}@", x)
    if re.search(r"@[A-ZÅÄÖ]+@", s) or len(s) > 65000:
        raise SystemExit(f"mallen är inte ifylld eller för lång ({len(s)} tecken, GitHub tar 65536)")
    ut = ROOT / ".tmp/issue/issue.md"
    ut.parent.mkdir(parents=True, exist_ok=True)
    ut.write_text(s, encoding="utf-8", newline="\n")
    print(f"{ut}: {len(nu)} hus, {len(s)} tecken\nSaknas:\n  " + ("\n  ".join(brist) or "inget"))
    return ut, data["addon"]["guid"]


def uppdatera(ut, nr):
    """Byter det som ligger mellan Buildings-inledningen och slutet på testfilen. Andras ändringar utanför det blir kvar."""
    las = lambda: subprocess.run(["gh", "issue", "view", nr, "-R", REPO, "--json", "body", "--jq", ".body"], capture_output=True, text=True, encoding="utf-8", check=True).stdout.replace("\r\n", "\n").strip() + "\n"
    del_ = re.compile(r"^All are `SCR_Dest.*?^</details>", re.S | re.M)
    gammal, ny = las(), ut.read_text(encoding="utf-8")
    if len(del_.findall(gammal)) != 1 or len(del_.findall(ny)) != 1:
        raise SystemExit("hittar inte tabellen i ärendet, ändrar inget")
    text = del_.sub(lambda _: del_.search(ny)[0], gammal)
    ut.write_text(text, encoding="utf-8", newline="\n")
    subprocess.run(["gh", "issue", "edit", nr, "-R", REPO, "--body-file", str(ut)], capture_output=True, text=True, encoding="utf-8", check=True)
    print("uppdaterat och kontrollerat" if las() == text else "FEL: ärendet stämmer inte med filen")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    skapa = len(sys.argv) == 3 and sys.argv[1] == "--skapa"
    version = sys.argv[2] if len(sys.argv) > 2 else "X.Y.Z"
    ut, guid = bygg(version)
    if len(sys.argv) == 4 and sys.argv[1] == "--uppdatera":
        return uppdatera(ut, sys.argv[3])
    if not skapa:
        return
    try:
        sida = urllib.request.urlopen(urllib.request.Request(f"https://reforger.armaplatform.com/workshop/{guid}", headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8", "replace")
    except urllib.error.HTTPError as ex:
        raise SystemExit(f"modden finns inte på Workshop än ({ex.code}), skapar inget")
    if "Arma Scandinavian Objects" not in sida or version not in sida:
        raise SystemExit(f"Workshop-sidan visar inte Arma Scandinavian Objects {version}, skapar inget")
    finns = subprocess.run(["gh", "issue", "list", "-R", REPO, "--state", "all", "--search", "Arma Scandinavian Objects in:title", "--json", "url,title"], capture_output=True, text=True, encoding="utf-8", check=True).stdout
    if json.loads(finns):
        raise SystemExit("ärendet finns redan: " + finns)
    print(subprocess.run(["gh", "issue", "create", "-R", REPO, "--title", TITEL, "--label", "enhancement", "--body-file", str(ut)], capture_output=True, text=True, encoding="utf-8", check=True).stdout)


if __name__ == "__main__":
    main()
