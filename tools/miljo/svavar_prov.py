r"""Ärende 70: provar de rättade delarna ur grenen i Workbench. Eget litet addon, skriver inte i mod\.

    python tools\miljo\svavar_prov.py <arbetsträd> bygg            torrt: addonet och planen
    python tools\miljo\svavar_prov.py <arbetsträd> slot import,bilder   genom kön, egen rad (nordic-svavar)
    python tools\miljo\svavar_prov.py <arbetsträd> hem             de byggda .xob-filerna och listbilderna till arbetsträdet"""
import os, re, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e3_prov as T  # noqa: E402
K = T.K
ROT = Path(sys.argv[1]).resolve()
MOD = ROT / "mod/SkandinaviskaObjekt"
K.SESSION = K.M.SESSION = "nordic-svavar"
K.IN, K.SRC = K.TMP / "in70", K.TMP / "addons70/SO_MiljoProv"
NYA = ("Vardkas", "Gravlykta_Rund", "Glasskiosk_Oppen", "Glasskiosk_Varor", "Sjomansminne", "Skogstroll", "Kraftkapp")
T.svep = lambda: None
MATT = {q[1].split("}")[1].split("/")[-1][3:-3]: tuple([float(x) for x in p.split()] for p in q[4:6]) for q in (r.split("|") for r in (ROT / "tools/gm/matt.txt").read_text(encoding="utf-8").splitlines()) if len(q) > 5}
T.matt = lambda n: MATT[n]
T.KORT = {k: v for k, v in T.KORT.items() if k not in ("sjo", "kummel")}
LYKTA = "1.35 1.25 2.55 .17 .80 0"                                          # krok, lykta och marken i samma bild


def hamta():
    """Allt som objekten behöver ur grenen. Oförändrade modeller tas färdigbyggda, de sju rättade som .fbx."""
    shutil.rmtree(K.IN, ignore_errors=True)
    sett, ko = set(), [T.rel(n) for n in T.KORT.values()]
    while ko:
        r = ko.pop()
        if r in sett or not any((MOD / (r + e)).exists() for e in ("", ".meta")):
            continue
        sett.add(r)
        ny = Path(r).suffix == ".xob" and Path(r).stem[3:] in NYA
        for q in (r + ".meta", str(Path(r).with_suffix(".fbx")) if ny else r):
            if (MOD / q).exists():
                (K.IN / q).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(MOD / q, K.IN / q)
                if Path(q).suffix in (".et", ".emat", ".meta"):
                    ko += re.findall(r'"\{\w{16}\}([^"]+)"', K.ren(MOD / q))
    fx = sorted(f.stem[3:] for f in K.IN.rglob("*.fbx"))
    assert fx == sorted(NYA), fx


def plan():
    L = ["12000 ut", "1500 tid 14.5", "3000 vader Clear", "300 plats T1 %d %d" % T.HART]
    stall = lambda o: f"300 stall T1 205 {K.gref(T.rel(T.KORT[o]), K.IN)}"
    for o in ("lykta1", "lykta2", "lykta3", "lykta4", "lykta5"):
        L += [stall(o), f"4500 kam T1 {LYKTA}", f"1500 bild gm_{o}"]
        if o in ("lykta2", "lykta4"):
            L += ["2500 kam T1 .55 1.62 .75 .28 1.42 0", f"900 bild v_{o}_krok", "2500 kam T1 .25 .45 .9 -.03 .03 0", f"900 bild v_{o}_fot"]
    for o, V in {"vard": ("3.0 2.2 9.2 0 2.2 0", ".4 1.2 3.4 0 .9 1.4", "1.7 .7 2.6 1.2 .1 1.5", "-2.6 1.0 2.4 -.8 .6 .6", "-1.2 1.6 -3.2 0 1.0 0", "3.2 1.4 -.6 .9 .9 0", "-3.2 1.4 -.4 -.9 .9 0"),
                 "kiosk": ("2.6 1.9 5.6 0 1.45 0", ".25 1.7 1.0 .3 1.78 -.72", "-.7 1.6 .9 -1.02 1.45 -.2", "1.35 .75 1.55 .75 1.0 1.0", "-1.35 .75 1.55 -.75 1.0 1.0", ".0 1.3 2.2 0 1.05 1.0", "2.3 1.2 2.2 1.1 1.0 .9"),
                 "rund": (".12 .28 .5 0 .12 0", ".1 .10 .24 0 .05 0", ".05 .45 .28 0 .1 0"), "rundt": (".1 .10 .24 0 .05 0",),
                 "minne": ("1.7 1.7 4.4 0 .9 0", ".9 .8 1.5 .2 .1 .5", "-.9 .5 1.6 -.3 .06 .7", ".6 .4 -1.6 .1 .06 -.5", "0 .35 1.9 0 .06 .9"),
                 "troll": ("1.5 1.9 4.6 0 1.05 0", ".3 1.9 2.3 0 1.7 .4", ".9 .8 2.1 .2 .5 .6", "-1.6 1.9 -4.2 0 1.05 0"), "kraft": ("1.8 1.7 6.4 0 1.75 0", "1.0 1.9 1.0 .95 1.85 0"), "kraftl": ("1.8 1.7 6.0 0 2.1 0",)}.items():
        L.append(stall(o))
        for i, v in enumerate(V):
            L += [("2500" if i else "4500") + f" kam T1 {v}", f"1000 bild v_{o}_{i}"]
    vitt = f"900 stall T1 205 {K.gref(T.rel('Gravljus_Vitt'), K.IN)}"
    L += [vitt, "2500 kvar T1 tomt"]
    for o in ("lykta2", "kraft"):                                           # inget får bli kvar i luften
        L += [stall(o), f"3000 kvar T1 med_{o}", vitt, f"3000 kvar T1 efter_{o}"]
    L += [stall("lykta2"), "2500 kam T1 1.35 1.25 2.55 .17 .80 0", "900 riv T1", "5000 bild riv_lykta2", "300 kvar T1 rivet"]
    return L, ["T1 kiosk 0.6 205"]


def plan_om():
    """OM=1: bara det som behövde tas om, gravlyktans fot, förklädet i kiosken och trollets tunna rötter."""
    L = ["12000 ut", "1500 tid 14.5", "3000 vader Clear", "300 plats T1 %d %d" % T.HART]
    for o, V in {"rund": (".12 .28 .5 0 .12 0", ".05 .30 .20 0 .04 0", "-.12 .22 -.22 0 .03 0"), "rundt": (".05 .30 .20 0 .04 0",),
                 "kiosk": (".35 1.60 .25 -1.05 1.45 -.20", ".0 1.55 -.55 -1.05 1.50 -.20"), "troll": (".9 2.1 -1.2 .35 1.95 -.1", "-.8 2.1 1.2 -.35 1.95 0")}.items():
        L.append(f"300 stall T1 205 {K.gref(T.rel(T.KORT[o]), K.IN)}")
        for i, v in enumerate(V):
            L += [("2500" if i else "4500") + f" kam T1 {v}", f"1000 bild o_{o}_{i}"]
    for i in range(1, 6):                                                  # listbilderna: nära, så att mönstret syns
        L += [f"300 stall T1 205 {K.gref(T.rel(T.KORT[f'lykta{i}']), K.IN)}", "4500 kam T1 .55 1.62 .75 .28 1.42 0", f"1500 bild gm_lykta{i}"]
    return L, ["T1 kiosk 0.6 205"]


if os.environ.get("OM"):
    plan = plan_om


def bygg():
    hamta()
    return T.bygg(*plan())


def imp():
    bygg()
    return K.imp(list(NYA), [])


def bilder():
    T.bygg(*plan())
    return K.spel(rensa=False)


def lista():
    T.KORT = {k: v for k, v in T.KORT.items() if k.startswith("lykta")}
    T.ruta = lambda w, h, f=T.ruta: f(w, h, .245, .64)                      # närmare, så att kroken och lyktan fyller bilden
    return T.lista()


T.STEG = {"import": imp, "bilder": bilder, "lista": lista}
T.TEXT = "etapp 3, svavande delar rattade (#70): eget litet addon, skriver inte i mod: "
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[2] == "slot":
        raise SystemExit(T.slot(sys.argv[3].split(","), int(os.environ.get("MIN", 15))))
    if sys.argv[2] == "hem":
        for n in NYA:
            shutil.copyfile(K.SRC / f"{K.A}/SO_{n}.xob", MOD / f"{K.A}/SO_{n}.xob")
            shutil.copyfile(K.SRC / f"{K.A}/SO_{n}.xob.meta", MOD / f"{K.A}/SO_{n}.xob.meta")
        raise SystemExit
    raise SystemExit(not bygg())
