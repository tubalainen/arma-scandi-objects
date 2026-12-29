r"""Förskolan: prov i ett eget litet addon (könamn nordic-forskola). mod\ rörs först av in_i_mod.py.

    python tools\forskola\run_forskola.py torr                    bygger provaddonet i .tmp\forskola\addons (ingen Workbench)
    python tools\forskola\run_forskola.py slot import,spel1,...   väntar på turen och kör stegen under ett lås
Steg: ljus = lampornas styrka; import = ändrade modeller och texturer byggs; spel1 = huset och gården på plan mark; spel2 = lutande mark, staket, rivning; spel3 = bild av varje föremål; nat = server och två klienter
Allt sätts ut som Game Master gör det. Bygger på fontänens provkit i tools\miljo."""
import hashlib, json, re, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "tools/miljo"), str(HERE)]
import run_miljo as K, gen  # noqa: E401,E402
MOD, skriv, gor_e = K.MOD, K.skriv, K.gor_e
TMP = K.TMP = ROOT / ".tmp/forskola"
IN = K.IN = TMP / "in"
SRC = K.SRC = TMP / "addons/SO_MiljoProv"
K.SESSION = K.M.SESSION = "nordic-forskola"
K.GUID, K.VARLD, K.A, K.PACKAD = "5A07E57A11D1DF00", "5A07E57A11D1DF01", gen.A, MOD.parent
K.VISA = r"\[SO\] MI (?!shot|KOMP|UTE)|SCRIPT +\(E\)|Hierarchy cannot|SO_Fsk|SO_Forsk|RplCreationError"
EREF, TIT = {}, {}
for r in (TMP / "matt_rader.txt").read_text(encoding="utf-8").splitlines():
    v = r.split("|")
    TIT[Path(v[1].split("}")[1]).stem] = v
SAKER = [n for n in TIT if not re.search(r"_(Fasad|Entre|Altan|Trappa_Fram|Trappa_Bak|Rum|Fonster|Lysror|Vimplar|Mobil)$", n)]                 # det som ska gå att placera
kort = lambda n: "hus" if n == "SO_Forskola_01" else n.replace("SO_Fsk_", "")
erel = lambda rel: "PrefabsEditable/Auto/" + rel[8:].rsplit("/", 1)[0] + f"/E_{Path(rel).stem}.et"


def eref(n):
    if n in EREF:
        return EREF[n]
    f = next((MOD / "PrefabsEditable/Auto").rglob(f"E_{n}.et"))
    return K.gref(f.relative_to(MOD).as_posix(), MOD)


def emeta(res):
    k = "".join(f"  EntityTemplateResourceClass {p}{'' if p == 'PC' else ' : PC'} {{\n  }}\n" for p in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    return f'MetaFileClass {{\n Name "{res}"\n Configurations {{\n{k} }}\n}}'


SKRIPT = [f"Scripts/Game/SkandinaviskaObjekt/{n}.c" for n in ("SO_LampComponent", "SO_GroundDecalsComponent")]


def e_filer(mal, titel=lambda n: n, bild=lambda n: "", tema=lambda n: "105"):
    """Game Master-varianterna och de två kompositionerna."""
    ur = gor_e.G.data
    gor_e.G.data = lambda r: (IN / r).read_bytes() if (IN / r).exists() else ur(r)
    gor_e.G.data.cache_clear = lambda: None
    gor_e.las.cache_clear()
    ut = []
    for n in SAKER:
        v = TIT[n]
        rel = v[1].split("}")[1]
        e = erel(rel)
        EREF[n] = f"{{{gor_e.guid(rel, 'META')}}}{e}"
        t = gor_e.gor(v[1], titel(n), tema(n), bild(n), [float(x) for x in v[4].split()], [float(x) for x in v[5].split()], 401100)
        assert t.count("{") == t.count("}"), e
        skriv(mal / e, t)
        skriv(mal / (e + ".meta"), emeta(EREF[n]))
        ut.append(EREF[n])
    for rel, t in gen.kompositioner(eref, bild).items():
        assert t.count("{") == t.count("}"), rel
        res = f"{{{gor_e.guid(rel, 'META')}}}{rel}"
        EREF[Path(rel).stem] = res
        skriv(mal / rel, t)
        skriv(mal / (rel + ".meta"), emeta(res))
        ut.append(res)
    gor_e.G.data = ur
    return ut


RUM = {  # namn: kamera, mål (husets koordinater)
    "hus_fram": ("10 3.2 27", "0 1.6 12"), "hus_fram2": ("-9.5 1.8 24", "0 1.6 13"), "hus_entre": ("3.6 1.7 20", "-.2 1.7 13.8"), "hus_sida": ("20 2.5 6", "4 1.6 -2"), "hus_sida2": ("-17 2.2 9", "-6 1.4 0"),
    "hus_bak": ("9 3 -28", "0 1.6 -15"), "hus_bak2": ("-3.6 1.7 -21", "0 1.4 -16.2"), "hus_knut": ("9.6 1.6 16.6", "7.4 1.5 13.6"), "hus_fonster": ("10.0 1.7 2.6", "7.5 1.6 1.2"), "hus_takfot": ("10.2 1.4 9.0", "7.5 2.9 7.6"), "hus_45m": ("26 2.5 38", "0 1.6 0"), "hus_110m": ("60 6 92", "0 1.6 0"),
    "in_kapprum": ("1.0 1.7 6.3", "4.8 1.0 12.6"), "in_kapprum2": ("6.6 1.7 12.8", "2.6 1.0 6.2"), "in_kapprum3": ("-1.1 1.6 13.0", "6.0 1.1 8.4"), "in_skotrum": ("-2.2 1.7 12.9", "-6.4 .7 10.2"), "in_skotrum2": ("-2.4 1.7 9.9", "-6.2 .9 12.9"), "in_personal": ("-2.1 1.7 8.9", "-5.6 .7 7.0"),
    "in_blabaret": ("2.2 1.75 2.2", "6.0 .6 -.4"), "in_blabaret2": ("6.8 1.75 -.9", "3.2 .7 4.8"), "in_atelje": ("2.2 1.75 -7.6", "5.6 .7 -3.8"), "in_atelje2": ("6.7 1.7 -2.2", "3.6 .8 -8.2"), "in_lingonet": ("2.2 1.75 -12.2", "5.8 .5 -14.6"), "in_lingonet2": ("6.8 1.75 -15.3", "3.2 .7 -9.8"),
    "in_kok": ("-2.3 1.7 2.4", "-5.4 .9 -1.0"), "in_kok2": ("-6.7 1.7 -.4", "-3.4 .8 5.2"), "in_matrum": ("-2.3 1.7 -4.6", "-6.0 .5 -6.8"), "in_vilrum": ("-2.2 1.75 -11.6", "-5.8 .3 -14.2"), "in_vilrum2": ("-6.8 1.7 -15.2", "-2.6 .6 -9.6"), "in_korridor": ("0 1.65 5.2", "0 1.35 -8"), "in_korridor2": ("0 1.65 -15.3", "0 1.4 -4"),
    "nara_skylt": ("-.9 1.6 2.6", "-1.5 1.75 .95"), "nara_krokar": ("4.2 1.35 12.2", "4.4 .95 13.3"), "nara_vagg": ("4.2 1.6 -10.6", "4.5 1.5 -8.9"),
    # växterna: 50 cm ifrån och på normalt avstånd
    "vx_pelargon": ("6.55 1.52 -14.42", "7.09 1.36 -14.50"), "vx_ampel": ("6.52 1.50 -10.85", "7.09 1.27 -10.95"), "vx_violett": ("6.60 1.45 -14.05", "7.09 1.24 -14.11"), "vx_solros": ("6.55 1.45 4.05", "7.09 1.27 4.14"), "vx_krasse": ("6.62 1.45 3.60", "7.09 1.18 3.65"),
    "vx_rosa": ("6.55 1.50 -3.05", "7.09 1.33 -3.17"), "vx_fonster1": ("4.9 1.65 -13.7", "7.1 1.5 -14.17"), "vx_fonster2": ("4.9 1.65 3.5", "7.1 1.5 3.93"), "vx_fonster3": ("-4.8 1.65 -7.3", "-7.1 1.5 -6.87"), "vx_ute": ("9.2 1.6 -13.6", "7.2 1.5 -14.17")}
GARDEN = {"gard_oversikt": ("24 13 -46", "0 0 -22"), "gard_oversikt2": ("-26 12 -40", "0 0 -22"), "gard_fram": ("17 5 34", "0 1 10"), "gard_in": ("-6 1.7 -17.5", "3 .8 -29"), "gard_lek": ("9.5 1.8 -20.5", "2.5 .8 -28.6"), "gard_grind": ("-11.2 1.6 -11.4", "-9.0 .8 -15.5"), "gard_grind2": ("-8.0 1.5 -18.6", "-9.1 .9 -15.5"),
          "gard_forrad": ("-7.6 1.7 -30.0", "-12 .9 -34"), "gard_bord": ("-3.2 1.6 -19.2", "-7.4 .4 -23"), "gard_horn": ("8.6 1.6 -32.6", "11.3 .5 -35.5"), "gard_vagnar": ("8.6 1.7 19.4", "5.3 .8 15"), "gard_cykel": ("-7.8 1.5 18.0", "-5 .4 14.8"), "gard_hogt": ("0 46 -18", "0 0 -17")}
GANG = {"entre": "0 18 0 14.6 0 12.4 0 6.4 0 -15.2", "bak": "0 -15.2 0 -17.4 0 -20.5", "kapprum": "0 8 3.4 7.8 3.4 11.6 6.4 11.6", "skotrum": "0 11.7 -2.6 11.7 -5.8 11.7", "personal": "0 8 -2.6 8", "blabaret": "0 2.1 2.6 2.1 3.0 1.3 4.2 1.0",
        "atelje": "0 -5.1 2.6 -5.1 3.1 -7.4 6.5 -7.4", "lingonet": "0 -12.3 2.6 -12.3 3.2 -12.1", "kok": "0 2.1 -2.6 2.1 -6.2 1.2", "matrum": "0 -5.1 -2.6 -5.1 -6.6 -5.2", "vilrum": "0 -12.3 -2.6 -12.3 -6.3 -12.3"}
b_ = lambda n: [float(x) for i in (4, 5) for x in TIT[n][i].split()]


def gmvy(n):
    b = b_(n)
    c, d = [(b[i] + b[i + 3]) / 2 for i in range(3)], max(sum((b[i + 3] - b[i]) ** 2 for i in range(3)) ** .5, .55)
    if b[1] < -.4 and "Staket" in n or "Grind" in n:
        c[1], d = .6, d * .8
    s = 1.12 * d + .25
    return f"{c[0] + .42 * s:.2f} {max(c[1] + .38 * s, .4):.2f} {c[2] + .82 * s:.2f}", " ".join(f"{x:.2f}" for x in c)


PL = {"gard": ["h0 hus 0.5 205 24", "g0 gard 0.5 30 30"], "spel1": ["h0 hus 0.5 205 24", "g0 gard 0.5 30 30"], "ljus": ["h0 hus 0.5 205 24"],
      "spel2": ["h8 hus 8 120 18", "h15 hus 15 200 18", "g8 gard 8 60 24", "g15 gard 15 60 24"] + [f"{k}{g} {o} {max(g, .5)} {(205 + 50 * g) % 360} 3" for k, o in (("s", "Staket_2m"), ("i", "Grind"), ("p", "Picknickbord"), ("f", "Forrad"), ("v", "Vagntak")) for g in (0, 8, 15)] + ["h1 hus 0.5 20 20", "b0 Bord 0.5 0 3", "k0 Kapprad_01 0.5 0 3"],
      "meny": [],
      "gm": ["h0 hus 0.5 205 24", "g0 gard 0.5 30 30", "u0 yta 0.5 30 24", "bu8 backe 8 120 18", "gu8 gardbacke 8 60 24"], "mark": ["bu8 backe 8 120 18", "gu8 gardbacke 8 60 24", "gn8 gardbacke 8 240 24", "g0 gard 0.5 30 30"], "ljus6": ["h0 hus 0.5 205 24", "h1 hus 0.5 30 30", "bu8 backe 8 120 18", "gu8 gardbacke 8 60 24"], "ljus5": ["h0 hus 0.5 205 24", "bu8 backe 8 120 18", "gu8 gardbacke 8 60 24"], "ljus4": ["h0 hus 0.5 205 24", "gu8 gardbacke 8 60 24"], "ljus3": ["h0 hus 0.5 205 24", "h15 hus 15 200 18", "bu8 backe 8 120 18", "bn8 backe 8 300 18", "gu8 gardbacke 8 60 24", "gn8 gardbacke 8 240 24"],
      "ljus2": ["h0 hus 0.5 205 24", "b9 v_barack 0.5 205 24", "h8 hus 8 120 18", "h15 hus 15 200 18"],
      "spel3": [f"m{i} {kort(n)} 0.5 205 3" for i, n in enumerate(SAKER)] + ["h0 hus 0.5 205 24", "g0 gard 0.5 30 30", "u0 yta 0.5 30 24"]}


VAGG = [n for n in SAKER if b_(n)[1] < -.06 and not re.search(r"Staket|Grind|Forrad|Vagntak|Forskola_01", n)]                                              # väggsaker: nollpunkten mitt i, lyfts för bilden
PL["racke"] = ["g0 gard 0.5 30 30", "bu8 backe 8 120 18", "bn8 backe 8 300 18", "h8 hus 8 120 18"]
PL["meny"] = [f"m{i} {kort(n)} 0.5 205 3" + (f" {.02 - b_(n)[1]:.3f}" if n in VAGG else "") for i, n in enumerate(VAGG + [x for x in SAKER[88:] if kort(x) != "hus" and x not in VAGG])] + ["h0 hus 0.5 205 24"]      # samma två planer som de 60 första: på de andra två står nu högt gräs och hus
KVAR_ = [n for n in SAKER if kort(n) not in {p.split()[1] for p in PL["meny"]} and kort(n) != "hus"]                             # resten: slitna möbler före nallar, växter och staket
PL["meny2"] = [f"m{i} {kort(n)} 0.5 205 3" for i, n in enumerate(sorted(KVAR_, key=lambda n: bool(re.search("Vaxt|Pelargon|Ampel|Saint|Solros|Krasse|Nalle|Staket|Trehjul|Matta|Tagbana|Klossar|Sandlek", n)))[:60])] + ["h0 hus 0.5 205 24"]
PL["slit2"] = [f"m{i} {o} 0.5 205 3" for i, o in enumerate(["Barnstol_Rod", "Barnstol_Gul", "Barnstol_Bla", "Barnstol_Gron", "Tvattstall", "Toalett", "Barncykel_Rod", "Barncykel_Turkos"] + [o for o in map(kort, KVAR_) if o not in {p.split()[1] for p in PL["meny2"]}])] + ["h0 hus 0.5 205 24", "g0 gard 0.5 30 30"]
PL["slit3"] = PL["slit2"][:8] + PL["slit2"][-2:]                                    # bara de åtta slitna
PL["slit4"] = [f"m{i} {o} 0.5 205 3" for i, o in enumerate(["Tvattstall"])] + PL["slit2"][-2:]      # dämpad smuts, ljus i båsen


FPS = (("tomt", "g0 -60 4 40 -160 1 90"), ("200m", "g0 -140 14 -160 0 1 -10"), ("90m", "g0 -62 8 -72 0 1 -10"), ("gard", "g0 -9 2 -40 0 1 -16"), ("fram", "h0 5 1.8 32 0 1.5 13"), ("blabaret", "h0 " + " ".join(RUM["in_blabaret2"])),
       ("lingonet", "h0 " + " ".join(RUM["in_lingonet"])), ("korridor", "h0 " + " ".join(RUM["in_korridor"])), ("tomt2", "g0 -60 4 40 -160 1 90"))


def plan(steg):
    L = ["14000 ut", "1500 tid 14.5"]
    if steg == "gras":
        import grasprov
        return L + grasprov.plan()
    vy = lambda o, d, t=2300: [x for n, (a, b) in d.items() for x in (f"{t} kam {o} {a} {b}", f"500 bild {n}")]
    if steg == "gard":
        L += vy("h0", {n: RUM[n] for n in ("in_skotrum2", "in_blabaret2", "in_kok", "in_matrum", "vx_fonster1", "vx_fonster2", "vx_pelargon", "vx_solros", "hus_fram2", "hus_sida")}) + ["300 komp g0"] + vy("g0", {**GARDEN, "gard_kna": ("-2.5 .8 -21.5", "2 .3 -28"), "gard_altan": ("-3.6 1.7 -21", "0 .6 -16.2")}, 2600)
    elif steg == "ljus":                                                          # samma rum i flera styrkor, sedan utifrån på natten: läcker ljuset ut?
        for lv in (2, 4, 6, 8):
            L += [f"600 ljus h0 {lv} 4.2"] + vy("h0", {f"ljus{lv}_{n}": RUM["in_" + n] for n in ("blabaret2", "lingonet", "korridor", "matrum")})
        L += ["300 ljus h0 4 4.2", "2500 tid 23"] + vy("h0", {"natt_sida": RUM["hus_sida"], "natt_fram": RUM["hus_fram2"], "natt_in": RUM["in_lingonet"]})
    elif steg == "ljus2":                                                         # starkare lampor mot spelets egen barack, dag och natt; sedan trapporna i backe
        rum = ("lingonet", "blabaret2", "korridor", "matrum")
        L += vy("b9", {f"van_{n}": RUM["in_" + n] for n in rum}, 3500)
        L += vy("h0", {f"p3_{n}": RUM[n] for n in ("hus_entre", "hus_fram2", "hus_bak2", "vx_pelargon", "nara_krokar", "in_kapprum")}, 3000) + ["3000 dorrar h0 oppnar 1"] + vy("h0", {"p3_dorr": ("-3.6 1.7 -21", "0 1.4 -16.2")}, 3500)      # gräset vid rampen och altanen, gardinen, mössorna
        for tid in (14.5, 23):
            L += [f"2500 tid {tid}"]
            for lv, r in ((8, 7), (10, 7), (11, 7), (12, 7)):
                L += [f"600 ljus h0 {lv} {r}"] + vy("h0", {f"lj{'n' if tid > 20 else 'd'}{lv}_{n}": RUM["in_" + n] for n in (rum if tid < 20 else rum[::2])} | ({f"ljn{lv}_ute": RUM["hus_sida"]} if tid > 20 else {}), 3500)
        L += ["2500 tid 14.5"]
        for g in ("h8", "h15"):
            L += vy(g, {f"tr_{g}_a": ("9 1 30", "0 -1.5 18"), f"tr_{g}_b": ("-9 4 -28", "0 0 -19")}) + [f"300 yta {g} entre 0 31 0 13"]
    elif steg == "ljus3":                                                         # lampans egen styrka över dygnet, skuggornas kostnad, sedan entrén, altanen och huset för backe
        rum = ("lingonet", "blabaret2", "korridor", "matrum")
        for tid, n in ((14.5, "dag"), (23, "natt"), (6, "gry")):
            L += [f"13000 tid {tid}", "300 ljus h0 -1 0"] + vy("h0", {f"lk_{n}_{r}": RUM["in_" + r] for r in (rum if n == "dag" else rum[::2])} | ({"lk_natt_ute": RUM["hus_sida"], "lk_natt_fram": RUM["hus_fram2"]} if n == "natt" else {}), 3000)
        L += ["2500 tid 23"]
        for lv in (4, 5, 7):
            L += [f"600 ljus h0 {lv} 7 1"] + vy("h0", {f"lkn{lv}_{r}": RUM["in_" + r] for r in rum[:2]}, 3000)
        L += ["2500 tid 14.5"]
        for k, v in {"skugga": "9.5 7 1", "utan": "9.5 7 0", "tio": "10.2 7 1"}.items():
            L += [f"600 ljus h0 {v}"] + vy("h0", {f"lk{k}_{r}": RUM["in_" + r] for r in rum[:2]}, 3000)
            if k != "tio":
                for n, p in FPS:
                    if p.startswith("h0"):
                        L += [f"3500 kam {p}", f"3400 mat {k}_{n}"]
        L += vy("h0", {"p4_entre": RUM["hus_entre"], "p4_fram2": RUM["hus_fram2"], "p4_bak2": RUM["hus_bak2"]}, 3000)
        A, B, C = ("9 1 30", "0 -1.5 18"), ("-9 1.5 26", "0 -1 15"), ("-7 3 -27", "0 0 -18")
        L += vy("h15", {"tr4_h15_a": A, "tr4_h15_b": B}, 3000)
        for g in ("bn8", "bu8"):                                                    # baksidan nedför och uppför, höjt hus; kompositionens origo ligger på marken
            L += [f"300 komp {g}"] + vy(g, {f"tr4_{g}_fram": ("12 4 32", "0 1 14"), f"tr4_{g}_bak": ("-11 5 -33", "0 1 -16"), f"tr4_{g}_sida": ("38 7 -2", "0 1 -2"), f"tr4_{g}_dorr": ("3.5 4.6 -23", "0 3.6 -16.2")}, 3000) + [f"300 yta {g} fram 0 31 0 13 5", f"300 yta {g} bak 0 -15 0 -33 5"]
        for g in ("gn8", "gu8"):
            L += [f"300 komp {g}"] + vy(g, {f"tr4_{g}_ovan": ("24 17 -48", "-1 0 -20"), f"tr4_{g}_trapp": ("-8 5 -33", "1 1 -22"), f"tr4_{g}_grind": ("-13 4 -8", "-8 1 -17")}, 3500)
    elif steg == "ljus4":                                                         # övergången vid gryning och skymning, dagsstyrkan, och lekplatsen vid trappan i backe
        L += vy("h0", {"varm1": RUM["in_lingonet"], "varm2": RUM["in_blabaret2"], "varm3": RUM["in_korridor"]}, 6000)      # texturerna laddas
        for tid in (14.5, 6, 6.75, 7.5, 19, 23):
            t = str(tid).replace(".", "_")
            L += [f"13000 tid {tid}", "300 ljus h0 -1 0"] + vy("h0", {f"ld{t}_{r}": RUM["in_" + r] for r in ("lingonet", "korridor", *(("blabaret2", "matrum") if tid == 14.5 else ()))}, 3000)
        L += ["2500 tid 14.5"]
        for n, p in FPS:
            if p.startswith("h0"):
                L += [f"3500 kam {p}", f"3400 mat skugga4_{n}"]
        L += vy("gu8", {"tr5_ovan": ("24 17 -48", "-1 0 -20"), "tr5_trapp": ("-8 5 -33", "1 1 -22"), "tr5_fot": ("6 2 -35", "0 -2 -28")}, 3500)
    elif steg in ("slit2", "slit3", "slit4"):                                                         # nya menybilder, sedan slitaget på nära håll inne i rummen
        for i, p in enumerate(PL[steg][:-2]):
            n, o = p.split()[:2]
            k = "kam %s %s %s" % (n, *gmvy("SO_Fsk_" + o))
            L += ([f"8000 {k}", "500 bild varm1"] if not i else []) + [f"2200 {k}", f"900 bild gm_{o}"]
        L += vy("h0", {"varm2": RUM["in_skotrum"]}, 7000) + vy("h0", {"nr_tvatt": ("-6.1 1.25 11.35", "-7.0 .62 11.35"), "nr_toalett": ("-5.75 1.05 10.9", "-6.45 .35 9.7"), "nr_skotbord": ("-4.8 1.35 11.9", "-5.75 .7 13.2"),
                       "nr_torkskap": ("1.6 1.4 8.0", "2.35 .95 5.95"), "nr_kapp": RUM["nara_krokar"], "nr_matrum": ("-3.6 1.15 -5.6", "-5.0 .45 -6.8"), "nr_stol": ("3.6 1.0 -9.9", "4.3 .32 -10.5"), "nr_lingonet": ("3.2 1.25 -9.6", "5.0 .4 -10.6"), "nr_atelje": ("3.2 1.25 -3.4", "5.0 .4 -4.6"), "nr_vilrum": ("-3.6 1.2 -12.2", "-5.2 .1 -13.6")}, 3500)
        L += vy("h0", {k: RUM[k] for k in ("in_skotrum", "in_skotrum2", "in_kapprum", "in_kapprum2")} | {"nr_bas": ("-5.15 1.35 11.3", "-5.15 .4 9.6"), "nr_vaxt": ("4.7 1.4 8.6", "6.4 .5 6.3")}, 3500) if steg == "slit4" else []
        L += vy("g0", {"nr_cykel": ("3.4 1.0 -20.0", "4.6 .3 -18.6")}, 5000)
    elif steg in ("meny", "meny2"):
        for i, p in enumerate(PL[steg]):
            n, o = p.split()[:2]
            if o != "hus":
                k = "kam %s %s %s" % (n, *gmvy("SO_Fsk_" + o))
                L += ([f"6000 {k}", "500 bild varm1"] if i in (0, 30) else []) + [f"1700 {k}", f"900 bild gm_{o}"]
        L += vy("h0", {k: RUM[k] for k in ("in_atelje2", "in_matrum", "in_vilrum2", "in_korridor2")})
    elif steg == "gm":                                                            # nya menybilder av det som är stort, huset har ändrats sedan spel3
        L += vy("h0", {"varm1": ("11 3.4 27", "0 1.5 11.5")}, 6000) + vy("h0", {"gm_hus": ("11 3.4 27", "0 1.5 11.5")}, 3000) + vy("g0", {"gm_gard": ("22 15 -47", "-1 0 -20")}, 5000) + vy("u0", {"gm_yta": ("18 9 20", "0 0 -1")}, 5000)
        L += vy("bu8", {"gm_backe": ("15 3 34", "0 1.6 11")}, 5000) + vy("gu8", {"gm_gardbacke": ("20 12 -46", "-1 0 -18")}, 5000)
    elif steg == "racke":                                                         # trappräcket: osynligt på plan mark, på plats i backe
        L += vy("g0", {"varm": GARDEN["gard_lek"]}, 8000) + vy("g0", {"rk_bak": GARDEN["gard_lek"], "rk_bak2": ("3.4 1.6 -23.5", "0 .1 -20.2"), "rk_bak3": ("-2.6 .9 -24", "0 .1 -19.5"), "rk_fram": ("4.6 1.7 22", "0 .2 18.4"), "rk_fram2": ("-3.2 .9 22.5", "0 .1 18.2")}, 3000)
        L += vy("g0", {f"sl_{n}": RUM[n] for n in ("in_skotrum", "in_skotrum2", "in_kapprum", "in_blabaret", "in_lingonet", "in_matrum", "in_atelje", "nara_krokar", "hus_entre")}, 3500)
        for g in ("bu8", "bn8", "h8"):
            L += vy(g, {f"rk_{g}_bak": ("-8 4 -31", "0 0 -20"), f"rk_{g}_fram": ("9 4 30", "0 0 19")}, 5000)
    elif steg == "mark":                                                          # gräsmattan i backe: satt ut långt bort, sedan skapad på nytt med kameran nära. Lekredskapen var för sig
        trapp, lek = ("-8 5 -33", "1 1 -22"), ("11 2.4 -34", "5 .3 -28")
        nar = {"sand": ("9.8 1.7 -24.6", "6.7 .2 -27.9"), "torn": ("2.2 1.6 -26.6", "5.6 .6 -31.5"), "alg": ("-.6 1.5 -24.8", "2.3 .5 -28.5"), "ovan": ("24 17 -48", "-1 0 -20")}
        for g in ("gu8", "gn8", "g0"):
            L += [f"300 dekaler {g}"] + vy(g, {f"mk_{g}_a": trapp}, 8000) + [f"600 flytta {g} 0 0 0", f"300 dekaler {g}"]
            L += vy(g, {f"mk_{g}_b": trapp}, 5000) + vy(g, {f"mk_{g}_{k}": v for k, v in nar.items()}, 3500)
        L += vy("bu8", {"mk_bu8_ovan": ("38 24 -30", "0 0 -4")}, 5000) + ["2500 flytta bu8 9 -7 35", "300 dekaler bu8"] + vy("bu8", {"mk_bu8_efter": ("38 24 -30", "0 0 -4"), "mk_bu8_bak": ("-11 5 -33", "0 1 -16")}, 5000)
    elif steg == "ljus6":                                                         # lampans egen kurva över dygnet, sedan flytt som i Game Master: huset, gården och markfläckarna ska följa med
        L += vy("h0", {"varm1": RUM["in_lingonet"], "varm3": RUM["in_korridor"]}, 6000)
        for tid in (14.5, 6, 6.5, 7.25, 8.5, 18.5, 19.5, 20.25, 23):
            L += [f"13000 tid {tid}", "300 ljus h0 -1 0"] + vy("h0", {f"lf{str(tid).replace('.', '_')}_{r}": RUM["in_" + r] for r in ("lingonet", "korridor")}, 2500)
        L += ["2500 tid 14.5"]
        for g in ("h1", "bu8", "gu8"):
            ner, bak = ("38 24 -30", "0 0 -4"), ("-11 5 -33", "0 1 -16")
            L += vy(g, {f"tr7_{g}_fore": ner}, 4000) + [f"300 dekaler {g}", f"300 komp {g}", f"2500 flytta {g} 9 -7 35", f"300 dekaler {g}", f"300 komp {g}"]
            L += vy(g, {f"tr7_{g}_efter": ner, f"tr7_{g}_bak": bak}, 4000)
        L += vy("h1", {"tr7_h1_golv": RUM["in_lingonet"]}, 4000)                      # inget gräs genom golvet på nya platsen
    elif steg == "ljus5":                                                         # full dagsstyrka vid flera klockslag: när är ögat vant? sedan flytt och vridning av huset för backe
        L += vy("h0", {"varm1": RUM["in_lingonet"], "varm3": RUM["in_korridor"]}, 6000)
        for tid, lv in ((14.5, 10.4), (6.5, 10.4), (7.5, 10.4), (8.25, 10.4), (9, 10.4), (10, 10.4), (17.5, 10.4), (19, 10.4), (19.75, 10.4), (20.5, 10.4), (21, 6), (23, 5.5)):
            L += [f"7000 tid {tid}", f"3000 ljus h0 {lv} 7 1"] + vy("h0", {f"le{str(tid).replace('.', '_')}_{r}": RUM["in_" + r] for r in ("lingonet", "korridor")}, 2500)
        L += ["2500 tid 14.5"]
        for g in ("bu8", "gu8"):
            L += [f"300 komp {g}", f"1500 flytta {g} 6 -5 35", f"300 komp {g}"]
            L += vy(g, {f"tr6_{g}_sida": ("38 7 -2", "0 1 -2"), f"tr6_{g}_bak": ("-11 5 -33", "0 1 -16")}, 3500)
    elif steg == "spel1":
        L += ["300 dorrar h0 stangd -9", "300 yta h0 entre 0 19 0 13", "300 yta h0 altan 0 -15 0 -21", "300 yta h0 golv 0 12 0 -15"] + vy("h0", RUM)
        L += ["3000 dorrar h0 oppnar 1", "300 dorrar h0 oppen -9"] + [f"200 gang h0 {n} {p}" for n, p in GANG.items()]
        L += vy("h0", {"oppen_entre": ("3.0 1.7 19", "0 1.4 13.8"), "oppen_bak": ("-3.6 1.7 -21", "0 1.4 -16.2"), "oppen_korridor": ("0 1.65 5.2", "0 1.2 -8")}) + ["300 komp g0"] + vy("g0", GARDEN, 2600)
        for n, p in FPS:                                                            # bildfrekvens: tomt fält som jämförelse, sedan närmare och in
            L += [f"4000 kam {p}", f"3400 mat {n}"]
    elif steg == "spel2":
        for g in ("h8", "h15"):
            L += [f"2500 ned {g} 30 0 4 1.5", f"500 bild lut_{g}", f"2000 ned {g} 26 90 3 1.5", f"500 bild sida_{g}", f"2000 ned {g} 26 180 5 1.5", f"500 bild upp_{g}", f"300 yta {g} entre 0 19 0 13", f"300 yta {g} bak 0 -15 0 -22"]
        for g in ("g8", "g15"):
            L += [f"300 komp {g}", f"3000 ned {g} 44 10 12 0", f"500 bild lut_{g}", f"2500 ned {g} 44 100 12 0", f"500 bild sida_{g}"] + vy(g, {f"{g}_grind": GARDEN["gard_grind"], f"{g}_lek": GARDEN["gard_lek"]})
        for k, av in (("s", 5.5), ("i", 5.5), ("p", 4), ("f", 6), ("v", 7)):
            for g in (0, 8, 15):
                L += [f"2000 ned {k}{g} {av} 25 1.4 .5", f"400 bild lut_{k}{g}"]
        L += ["500 dorrar i0 stangd -9", "2500 dorrar i0 oppnar 1", "300 dorrar i0 oppen -9", "2000 kam i0 1.6 1.6 3.6 0 .7 0", "500 bild grind_oppen", "200 gangute i0 grind 0 3 0 -3"]
        alla = ("i0", "s0", "p0", "f0", "v0", "b0", "k0", "h1")
        L += ["2500 kam h1 14 7 24 0 1 0", "500 bild fore_rivning"] + [f"300 kvar {n} fore" for n in alla] + [f"300 riv {n}" for n in alla] + ["9000 bild riven_strax", "12000 bild riven"] + [f"300 kvar {n} rivet" for n in alla]
        L += [x for n, (a, b) in {"ruin_in": ("0 1.8 12", "0 1 0"), "ruin_bak": ("-9 4 -26", "0 1.2 -12"), "ruin_sida": ("19 5 4", "0 1 0")}.items() for x in (f"2000 kam h1 {a} {b}", f"500 bild {n}")]
    else:
        for p in PL["spel3"][:-3]:
            n, o = p.split()[:2]
            if o != "hus":
                L += ["1700 kam %s %s %s" % (n, *gmvy("SO_Fsk_" + o)), f"900 bild gm_{o}"]
        L += vy("h0", {"gm_hus": ("11 3.4 27", "0 1.5 11.5")}) + vy("g0", {"gm_gard": ("22 15 -47", "-1 0 -20")}) + vy("u0", {"gm_yta": ("18 9 20", "0 0 -1")})
    return L


def bygg(steg="spel1"):
    for d in ("Prefabs", "PrefabsEditable", "Scripts", "Worlds"):
        shutil.rmtree(SRC / d, ignore_errors=True)
    for f in IN.rglob("*"):
        if f.is_file() and f.relative_to(IN).parts[0] in ("Assets", "Prefabs"):
            m, b = SRC / f.relative_to(IN), f.read_bytes()
            if m.exists() and (m.read_bytes() == b or f.name.endswith(".edds.meta")):
                continue
            m.parent.mkdir(parents=True, exist_ok=True)
            m.write_bytes(b)
    e_filer(SRC)
    obj = [f"{kort(n)} {EREF[n]}" for n in SAKER] + [f"gard {EREF['E_SO_Forskola_01_Gard']}", f"yta {EREF['E_SO_Forskolegard_01']}"]
    if steg in ("ljus3", "ljus4", "ljus5", "ljus6", "gm", "mark", "racke"):                                                             # hela hus får inte plats i serverprovets rutnät
        obj += [f"backe {EREF['E_SO_Forskola_01_Backe']}", f"gardbacke {EREF['E_SO_Forskola_01_Gard_Backe']}"]
    if steg == "ljus2":
        obj.append("v_barack " + gen.ref("Prefabs/Structures/Military/Houses/Barracks_01/Barracks_USSR_01_military_base.et"))
    if steg == "gras":
        import grasprov
        obj += grasprov.filer(SRC, skriv)
        PL["gras"] = grasprov.PLATS
    li = lambda L: ", ".join(f'"{x}"' for x in L)
    lampskript()
    skriv(SRC / "Scripts/Game/SO_ForskProv.c", (HERE / "SO_ForskProv.c").read_text(encoding="utf-8").replace("@OBJ@", li(obj)).replace("@PLATS@", li(PL.get(steg, PL["spel1"]))))
    k = "".join(f"  ENTResourceClass {c}{'' if c == 'PC' else ' : PC'} {{\n  }}\n" for c in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    gm = re.search(r'Parent "([^"]+)"', K.ren(MOD / "Worlds/SO_Test_GM.ent"))[1]
    skriv(SRC / "Worlds/SO_Miljo.ent", f'SubScene {{\n Parent "{gm}"\n}}\n')
    skriv(SRC / "Worlds/SO_Miljo.ent.meta", f'MetaFileClass {{\n Name "{{{K.VARLD}}}Worlds/SO_Miljo.ent"\n Configurations {{\n{k} }}\n}}\n')
    skriv(SRC / "Worlds/SO_Miljo_Layers/default.layer", "")
    K.gproj(True)
    L = plan(steg)
    skriv(TMP / "plan.txt", "\n".join(L) + "\n")
    print("provaddon", steg, len(list(SRC.rglob("*"))), "filer,", len(L), "steg", round(sum(int(p.split()[0]) for p in L) / 1000), "s", flush=True)
    return True


def lampskript():
    """Skripten följer med modden sedan; tills dess ligger de i provaddonet."""
    for r in SKRIPT:
        if not (MOD / r).exists():
            skriv(SRC / r, (HERE / Path(r).name).read_text(encoding="utf-8"))


def importera():
    """Bara det som ändrats sedan förra lyckade importen."""
    bygg()
    shutil.rmtree(SRC / "Scripts", ignore_errors=True)                              # importen ska inte falla på provskriptet
    lampskript()
    minne = TMP / "importerat.json"
    old = json.loads(minne.read_text()) if minne.exists() else {}
    d = SRC / gen.A
    h = lambda *fs: hashlib.sha1(b"".join(f.read_bytes() for f in fs)).hexdigest()
    nu = {f.name: h(f, d / (f.stem + ".xob.meta")) for f in d.glob("*.fbx")}
    nu.update({f.name: h(f) for f in (d / "Data").glob("*.tif")})
    klar = lambda n: old.get(n) == nu[n] and ((d / n).with_suffix(".xob") if n.endswith("fbx") else d / "Data" / n.replace(".tif", ".edds")).exists()
    kvar = [n for n in nu if not klar(n)]
    mo, te = [n[3:-4] for n in kvar if n.endswith(".fbx")], [d / "Data" / n for n in kvar if n.endswith(".tif")]
    print("importerar", len(mo), "modeller", len(te), "texturer", flush=True)
    if not kvar:
        return True
    ok = K.imp(tuple(mo), te)
    saknas = [n for n in nu if not ((d / n).with_suffix(".xob") if n.endswith("fbx") else d / "Data" / n.replace(".tif", ".edds")).exists()]
    print("saknas", saknas, flush=True)
    if ok and not saknas:
        minne.write_text(json.dumps(nu))
    return ok and not saknas                                                       # gamla filer på plats räcker inte


def spel(steg):
    bygg(steg)
    ok = K.spel(rensa=False)
    shutil.copyfile(TMP / "wb_park.log", TMP / f"{steg}.log")
    fel = re.findall(r"\[SO\] MI (FEL .*)", (TMP / f"{steg}.log").read_text(encoding="utf-8", errors="replace"))
    print(steg, len(fel), "fel", fel[:5], flush=True)                                # en plan som körs klart räcker inte: allt ska också ha satts ut
    return ok and not fel


def nat(packa_om=True):
    """Dedikerad server med två klienter samtidigt: klient 2 ansluter sent och river allt medan klient 1 ser på och lamporna lyser."""
    if packa_om:
        bygg("spel1")
    ut = TMP / "packad/SO_MiljoProv"
    shutil.rmtree(ut, ignore_errors=True)
    ut.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([K.PY, str(K.KIT / "wb.py"), "pack", str(K.SRC), str(ut), "--session", K.SESSION, "--addons-dir", str(K.PACKAD)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print((r.stdout + r.stderr)[-900:], flush=True)
    if r.returncode:
        return False
    bas, procs, prof, sett = TMP / "kor" / time.strftime("%m%d_%H%M%S"), {}, {}, {}
    gem = ["-addonsDir", f"{TMP / 'packad'},{K.PACKAD}", "-addons", K.GUID, "-soMiljoMp"]
    logg = lambda n: K.wb.console_log(prof[n])

    def start(n, exe, extra):
        prof[n], sett[n] = bas / n, 0
        prof[n].mkdir(parents=True)
        procs[n] = subprocess.Popen([str(exe), *extra, "-profile", str(prof[n]), *gem], cwd=exe.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(time.strftime("%H:%M:%S"), n, "pid", procs[n].pid, flush=True)

    def vanta(n, ok, tid):
        t0 = time.time()
        while time.time() - t0 < tid and procs[n].poll() is None:
            for m in prof:
                rader = logg(m).splitlines()
                for l in rader[sett[m]:]:
                    if x := re.search(r"\[SO\] MI shot (\S+?)'?$", l):
                        K.grip(procs[m].pid, "Arma", TMP / f"shots/{x[1]}.png")
                sett[m] = len(rader)
            if re.search(ok, logg(n)):
                return True
            time.sleep(.3)
        return False
    fel = []
    try:
        start("server", K.M.SRV, ["-server", "Worlds/SO_Miljo.ent", "-maxFPS", "60"])
        if not vanta("server", "MI SERVER satt objekt", 150):
            print("servern startade inte\n" + "\n".join(logg("server").splitlines()[-25:])[:3000])
            return False
        for n in ("klient1", "klient2"):
            start(n, K.M.SPEL, ["-client", "-window", "-screenwidth", "960", "-screenheight", "540", "-maxFPS", "30", "-forceupdate", "-username", "SO_" + n, *(["-soRiv"] if n == "klient2" else [])])
            if not vanta(n, "MI KLIENT klar|Client event Disconnected|RplCreationError", 480) or "MI KLIENT klar" not in logg(n):
                fel.append(n + " blev inte klar")
                break
        time.sleep(30)                                                              # lampans tidtagare hinner gå ett varv efter rivningen
        fel += [f"{n} avslutades" for n, p in procs.items() if p.poll() is not None]
    finally:
        for p in list(procs.values())[::-1]:
            if p.poll() is None:
                p.kill()
                p.wait()
    for n in prof:
        t = logg(n)
        fel += [f"{n}: {x}" for x in ("RplCreationError", "Client event Disconnected", "Virtual Machine Exception", "NULL pointer") if x in t]
        L = [(int(a), float(b), float(c)) for a, b, c in re.findall(r"LAMPOR \S+ antal (\d+) lag (\S+) hog ([-\d.]+)", t)]
        med = [x for x in L if x[0]]
        foljd = [x for i, x in enumerate(L) if not i or x != L[i - 1]]
        print(n, "lampor", foljd)
        if n == "server":
            fel += ["servern kör lampskriptet"] if any(x[2] > -99 for x in med) else []
        else:
            fel += [f"{n}: inga lampor lästa"] if not med else [f"{n}: lampa utan styrka"] if med[-1][1] < 0 else []
            fel += [f"{n}: lampor kvar efter rivningen"] if L and L[-1][0] else []
        for l in t.splitlines():
            if re.search(K.VISA, l) and "LAMPOR" not in l:
                print(n, l[-420:])
    G = {n: re.findall(r"MI \S+ (?:ute|slut|rivet) gardens delar (\d+)", logg(n)) for n in prof}                                        # hus med gård är en komposition av fria delar: lika många hos alla
    print("gårdens delar", G)
    if len({x for v in G.values() for x in v}) != 1 or not all(G.values()) or int(G["server"][0]) < 60:
        fel.append("gårdens delar skiljer")
    print("NAT", "FEL " + "; ".join(fel) if fel else "OK", flush=True)
    return not fel


def slot(steg):
    while not K.M.min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with K.wb.WorkbenchLock(K.WBQ / "wb.lock", K.SESSION):
            for s in steg:
                ok = {"import": importera, "nat": nat}.get(s, lambda: spel(s))()
                print("STEG", s, "OK" if ok else "FEL", time.strftime("%H:%M:%S"), flush=True)
                if not ok:
                    return 1
        return 0
    finally:
        q = K.WBQ / "queue.txt"
        q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != K.SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1] == "slot":
        raise SystemExit(slot(sys.argv[2].split(",")))
    for s in ("spel1", "spel2", "spel3"):
        bygg(s)
