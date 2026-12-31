r"""Fontänen och Lommannen: prov i ett eget litet addon (könamn nordic-miljo). mod\ rörs först av "lagg".

    python tools\miljo\run_miljo.py torr                 bygger provaddonet i .tmp\miljo\addons (ingen Workbench)
    python tools\miljo\run_miljo.py slot import,spel,nat  väntar på turen och kör stegen under ett lås
Steg: import = .xob och .edds byggs, spel = Workbenchs spelläge (lutande mark som i Game Master, bilder, rivning), nat = server utan fönster och en klient i taget"""
import hashlib, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "tools" / m) for m in ("mpprov", "gm", "ljus")]
_a, sys.argv = sys.argv, sys.argv[:1]
import run_mpprov as M, gor_e, dampa  # noqa: E401,E402
sys.argv = _a
wb, KIT, PY, WBQ, MOD, skriv = M.wb, M.KIT, M.PY, M.WBQ, M.MOD, M.skriv
SESSION = M.SESSION = "nordic-miljo"
TMP, PACKAD = ROOT / ".tmp/miljo", ROOT / ".tmp/publik_packad"
IN, SRC = TMP / "in", TMP / "addons/SO_MiljoProv"
sys.path.append(str(HERE))
import slitage  # noqa: E402
slitgrupper = tuple(slitage.GRUPP)
GUID, VARLD = "5A07E57A11D1DE00", "5A07E57A11D1DE01"
A, P = "Assets/Structures/Cultural/Nordic/Miljo", "Prefabs/Structures/Cultural/Nordic/Miljo"
MODELLER = ("Fontan_Granit", "Fontan_Granit_Vatten", "Gatlykta_01", "Gatlykta_02", "Gatlykta_Glas", "Parksoffa", "Blomurna", "Blomurna_Pense", "Blomurna_Pelargon", "Blomurna_Ljung", "Pollare", "Pollare_Kedja")
MODELLER += ("Alg_Brons", "Dalahast", "Runsten_01", "Runsten_02", "Runsten_03", "Midsommarstang", "Midsommarstang_Kal", "Gardesgard_Rak", "Gardesgard_Horn", "Gardesgard_Grind", "Gardesgard_Grindblad", "Gardesgard_Ande_V", "Gardesgard_Ande_H", "Gardesgard_Kort")
FORMER, TIDER = {"rund": "Rund", "rak": "Rak", "horn": "Horn", "ande": "Ande"}, {"": "Sommar", "var": "Var", "host": "Host"}
MODELLER += tuple(f"Rabatt_{f}{k}" for f in FORMER.values() for k in ("", "_Var", "_Sommar", "_Host"))
TEX = ("Blom_BCR", "Blom_A", "FontRing_BCR", "Blom3_BCR", "Blom3_A", *(f"{n}_{k}" for n in ("AlgBrons", "AlgBerg", "Dala", "Runsten", "GardSnitt") for k in ("BCR", "NMO")))                                 # det som ska byggas i nästa import
OBJ = {"font": "Fontan_01", "lov": "Fontan_01_Lov", "lom": "Lommannen", "lag": "Lommannen_Lag", "lomsno": "Lommannen_Sno", "lagsno": "Lommannen_Lag_Sno",
       "granit": "Fontan_02", "grantorr": "Fontan_02_Torr", "lykt1": "Gatlykta_01", "lykt2": "Gatlykta_02", "soffa": "Parksoffa_01", "soffslit": "Parksoffa_01_Sliten",
       "urnpense": "Blomurna_Pense", "urnpelar": "Blomurna_Pelargon", "urnljung": "Blomurna_Ljung", "poll": "Pollare_01", "kedja": "Pollare_01_Kedja"}
PARK = {"alg": "Alg_Brons", "dala": "Dalahast", "run1": "Runsten_01", "run2": "Runsten_02", "run3": "Runsten_03", "stang": "Midsommarstang", "stangkal": "Midsommarstang_Kal", "gard": "Gardesgard_Rak", "gardhorn": "Gardesgard_Horn", "grind": "Gardesgard_Grind", "gardv": "Gardesgard_Ande_V", "gardh": "Gardesgard_Ande_H", "gardkort": "Gardesgard_Kort",
        **{f"rab{f}{t}": f"Rabatt_{n}_{m}" for f, n in FORMER.items() for t, m in TIDER.items()}}
OBJ.update(PARK)
STAD = {"pav": "Musikpaviljong", "bro": "Trabro", "nack": "Nacken", "dammros": "Damm_Nackros", "dammnack": "Damm_Nacken", "hack": "Hack_Rak", "hackhorn": "Hack_Horn", "hackport": "Hack_Port", **{f"grav{i}": f"Gravsten_0{i}" for i in range(1, 7)},
        "mur": "Kyrkogardsmur_Rak", "murhorn": "Kyrkogardsmur_Horn", "kgrind": "Kyrkogrind", "minne": "Minneslund", "jarn": "Jarnkors", "gravstak": "Gravstaket", "vpost": "Vattenpost", "kannor": "Kannstall",
        "grund": "Grundlaggaren", "tant": "Torgtanten", "torgkl": "Torgklocka", "stand": "Torgstand", "standtom": "Torgstand_Tomt", "standrod": "Torgstand_Rod", "standbla": "Torgstand_Bla", "cykel": "Cykelstall", "cykeltom": "Cykelstall_Tomt"}      # etapp 2, omgång 1 (stad_prov.py)
BY = {"baut1": "Bautasten_01", "baut2": "Bautasten_02", **{f"dom{i}": f"Domarsten_0{i}" for i in (1, 2, 3)}, "milst": "Milsten", "bord": "Langbord", "brunn": "Brunn",
      "skydd": "Vindskydd", "eld": "Eldstad", "brygga": "Badbrygga", "ankare": "Ankare", "natst": "Natstall", "bersa": "Syrenbersa"}      # omgång 3 (stad_prov.py by)
STAD.update(BY)
RESID = {**{f"lind{i}": f"Lind_Klippt_0{i}" for i in (1, 2, 3)}, "stenb": "Stenbank", "vagb": "Vagbank", "kiosk": "Torgkiosk", "pkorg": "Papperskorg", "blomt": "Blomtrad", "tlykt": "Torglykta", "tfont": "Torgfontan"}      # Residensstadens torg (stad_prov.py residens)
if (TMP / "fbx/ut_staty_svh.json").exists():
    RESID.update(svard="Svardsbryterskan", svardhog="Svardsbryterskan_Hog", svardtorg="Svardsbryterskan_Torg", golv="Residens_Golv")
STAD.update(RESID)
OBJ.update(STAD)
SKRIPT = "Scripts/Game/SkandinaviskaObjekt/SO_SoundFollowComponent.c"      # moddens eget skript till etapp 2
SKRIPTEN = (SKRIPT, *(f"Scripts/Game/SkandinaviskaObjekt/SO_{n}Component.c" for n in ("LightRange", "LanternSway")))      # etapp 3: släcker gravljusen på avstånd, och kräftskivelyktorna gungar
FARDIGA = ("font", "lov", "lom", "lag", "lomsno", "lagsno")                  # redan provade i alla lutningar
VARIANT = ()                                                         # stänkets storlekar, bara i provet
import torgplats as _tp  # noqa: E402
prel = lambda n: _tp.ANNAN[n] if n in _tp.ANNAN else f"{'Prefabs/Props/Nordic/Miljo' if n.startswith(('Parksoffa', 'Pollare', 'Gardesgard', 'Rabatt', 'Hack_Rak', 'Hack_Horn', 'Langbord', 'Eldstad', 'Natstall', 'Syrenbersa')) else P}/SO_{n}.et"
erel = lambda n: "PrefabsEditable/Auto/" + prel(n)[8:].rsplit("/", 1)[0] + f"/E_SO_{n}.et"
PLATS = ["f0 font 0.5 205", "v0 lov 0.5 20", "l0 lom 0.5 205", "g0 lag 0.5 205", "k0 flagg 0.5 60", "k8 flagg 8 60", "k15 flagg 15 60"]
PLATS += [f"{k}{g} {o} {max(g, .5)} {(205 + 50 * g) % 360}" for k, o in (("n", "granit"), ("y", "lykt1"), ("z", "lykt2"), ("p", "soffa"), ("u", "urnpense"), ("q", "poll"), ("j", "kedja")) for g in (0, 8, 15)]
PLATS += [f"m{i} {o} 0.5 205" for i, o in enumerate(OBJ) if o not in FARDIGA and o not in PARK]
PLATS_TORG = PLATS
LUTA = {"a": "alg", "d": "dala", "r": "run2", "s": "stang", "e": "gard", "h": "gardhorn", "i": "grind", "o": "rabrund", "b": "rabrak", "c": "rabhorn"}
PLATS_PARK = [f"{k}{g} {o} {max(g, .5)} {(205 + 50 * g) % 360}" for k, o in LUTA.items() for g in (0, 8, 15)] + [f"m{i} {o} 0.5 205" for i, o in enumerate(PARK) if o not in LUTA.values()]
GM = {"font": ("2.2 2.5 3.3", "0 1.0 0"), "lom": ("1.0 1.9 3.9", "0 1.7 0"), "lag": ("1.0 1.6 3.2", "0 1.05 0")}
ren = lambda p: p.read_text(encoding="utf-8-sig").replace("\r", "")
gref = lambda rel, bas: re.search(r'Name "([^"]+)"', ren(bas / (rel + ".meta")))[1]
GM.update(granit=("1.9 1.7 2.9", "0 .3 0"), lykt=("1.6 2.6 5.6", "0 1.8 0"), soffa=("1.3 1.25 2.3", "0 .42 0"), urn=("0.7 1.35 1.9", "0 .55 0"), poll=("1.0 1.0 2.1", "0 .42 0"), kedja=("1.9 1.25 2.9", "0.9 .4 0"))
GM.update(alg=("1.5 2.3 5.6", "-.1 1.25 0"), dala=("1.8 2.2 6.4", "0 1.5 0"), run=("0.9 1.6 3.3", "0 1.0 0"), stang=("3.5 2.2 14", "0 4.6 0"), gard=("1.0 1.6 4.2", "0 .6 0"), gardhorn=("-3.4 1.9 -2.6", "-.4 .5 .4"), grind=("1.0 1.6 4.8", "0 .6 0"), rabrund=("0.9 1.6 2.9", "0 .15 0"), rabrak=("0.8 1.3 2.4", "0 .15 0"), rabhorn=("1.3 1.6 -1.9", "-.2 .1 .2"), rabande=("0.9 1.2 1.7", ".2 .15 0"))
gmpark = lambda o: GM[next(k for k in ("stang", "gardhorn", "gard", "grind", "rabrund", "rabrak", "rabhorn", "rabande", "run", "alg", "dala") if o.startswith(k))]
gmvy = lambda o: gmpark(o) if o in PARK else GM["granit" if o.startswith("gran") else "soffa" if o.startswith("soff") else o if o in ("poll", "kedja") else o[:4] if o[:4] in ("lykt", "font") else "urn" if o[:3] == "urn" else "font" if o == "lov" else o[:3]]
gid = lambda s: hashlib.sha256(("SO_MILJOPROV|" + s).encode()).hexdigest()[:16].upper()


def gproj(med_mod):
    dep = '  "58D0FB3206B6F859"\n' + ('  "4011137F1A614505"\n' if med_mod else "")
    skriv(SRC / "addon.gproj", f'GameProject {{\n ID "SO_MiljoProv"\n GUID "{GUID}"\n TITLE "Miljoprov"\n Dependencies {{\n{dep} }}\n}}\n')


HUS, BJORK, BUSKE = ("{EDBC0E94793BA9F1}Prefabs/Structures/Houses/Village/House_Village_E_1I01/House_Village_E_1I01.et", "{1824106AE1763F90}Assets/Vegetation/Tree/Betula_Pendula/t_betula_pendula_2s.xob", "{CCFDD1DC40D55B77}Assets/Vegetation/Bush/Rosa_Canina/B_Rosa_canina_1s.xob")


def grannar(n):                                                              # spelets eget hus, björk och buske snett bakom, så att utseendet kan jämföras
    return [f"300 modell {n} 14 11 {HUS}", f"300 modell {n} -3 13 {BJORK}", f"300 modell {n} 3.4 3 {BUSKE}"]


def avstand(n, namn, h):                                                     # samma sak på 2, 8 och 30 meter
    return [x for d in (2, 8, 30) for x in (f"3000 kam {n} {d * .3:g} 1.7 {d * .954:g} 0 {h if d < 9 else 1.6:g} 0", f"600 bild av_{namn}_{d}")]


def plan(fontan=True, torget=True):
    L = ["12000 ut", "1500 tid 14.5"]
    for p in PLATS:
        n, o, g, _ = p.split()
        if n[0] == "m" and torget:
            L += ["3000 kam %s %s %s" % (n, *gmvy(o)), f"700 bild gm_{o}"]
        elif o == "flagg" and fontan:
            L += [f"3500 ned {n} 12 25 2 4", f"700 bild lut_{n}", f"1800 ned {n} 1.6 20 .5 .1", f"700 bild fot_{n}"]
        elif n[0] in "nyzpuqj" and torget:
            avst, h, mal = {"n": (4.6, 1.2, .3), "y": (6.5, 1.5, 1.6), "z": (6.5, 1.5, 1.6), "j": (5.2, 1.3, .4)}.get(n[0], (3.0, 1.0, .45))
            L += [f"3000 ned {n} {avst} 25 {h} {mal}", f"700 bild lut_{n}"]
            if float(g) > 1:
                L += [f"1500 ned {n} {avst} 115 {h} {mal}", f"700 bild sida_{n}"]
    if fontan:
        for k in ("0", *VARIANT):
            L += [f"3000 kam f{k} .55 1.0 1.95 0 .52 1.2"] + [f"400 bild stank{k}_{i}" for i in range(3)] + [f"2500 kam f{k} 1.0 .95 2.6 0 .7 0", f"700 bild stank{k}_bred", f"2500 kam f{k} .5 1.75 1.3 0 1.32 .6", f"700 bild stank{k}_ovre"]
        L += ["2500 kam f0 1.5 1.9 2.3 0 1.3 0", "700 bild font_nara", "2500 kam l0 1.6 1.6 6.6 0 1.6 0", "700 bild lom_fram"]
    if torget:
        for namn, obj, a, b in (("granit_nara", "n0", ".5 1.15 1.5", "0 .55 0"), ("granit_kant", "n0", "1.9 .7 .9", "1.0 .5 .1"), ("lykta_nara", "y0", "1.0 3.0 1.7", "0 3.0 .4"), ("lykta_fot", "z0", ".7 .8 1.3", "0 .35 0"),
                                ("soffa_nara", "p0", "1.6 .9 .9", ".5 .5 0"), ("soffa_bak", "p0", "-1.2 1.1 -2.2", "0 .45 0"), ("urna_nara", "u0", ".35 1.35 .9", "0 .85 0"), ("urna_pelargon", "m13", ".35 1.4 .95", "0 .88 0"), ("urna_ljung", "m14", ".35 1.4 .95", "0 .88 0"),
                                ("kedja_nara", "j0", ".6 .95 1.0", ".35 .6 0"), ("kedja_rad", "j0", "2.5 1.3 4.4", "2.4 .4 0"), ("torg_25m", "z0", "4 1.8 22", "0 1.6 0")):
            L += [f"2800 kam {obj} {a} {b}", f"700 bild {namn}"]
        for n, namn, h in (("n0", "granit", .4), ("z0", "lykta", 1.7), ("p0", "soffa", .5), ("m13", "urna", .7)):
            L += grannar(n) + avstand(n, namn, h)
        for f in (2, 12):
            L += [f"2500 vind {f}", "2500 kam m13 .35 1.4 .95 0 .88 0"] + [f"900 bild vind_urna_{f}_{i}" for i in range(3)]
        L += ["2500 kam n0 .5 1.15 1.5 0 .55 0"] + [f"300 bild granitror_{i}" for i in range(4)] + ["9000 kam n0 1.2 1.2 1.6 0 .5 0", "300 bild ljud_granit"]
        L += ["6000 tid 22.5"] + [x for n, o in (("y0", "lykt1"), ("z0", "lykt2"), ("n0", "granit")) for x in ("3000 kam %s %s %s" % (n, *gmvy(o)), f"700 bild natt_{o}")] + ["2500 kam y0 1.0 3.0 1.7 0 3.0 .4", "700 bild natt_nara", "2500 kam z0 5 1.8 14 0 1.4 0", "700 bild natt_14m", "300 lampor natt", "4000 tid 12", "300 lampor dag", "1500 kam z0 1.6 2.6 5.6 0 1.8 0", "700 bild dag_lykt2"]
    L += [f"300 lista {n} ute" for n in ("f0", "n0", "z0", "p0", "u0", "j0")] + ["300 kollision"]
    L += ["2500 kam n0 2.6 1.75 5.2 0 .5 0"] + [f"300 riv {n}" for n in ("f0", "n0", "z0", "p0", "u0", "j0", "l0")] + ["6000 radera y0", "300 bild riven"] + [f"300 kvar {n} rivet" for n in ("f0", "n0", "z0", "p0", "u0", "j0", "l0")] + ["300 kvar y0 raderat"]
    return L


def plan_park():
    L = ["12000 ut", "1500 tid 14.5"]
    for p in PLATS_PARK:
        n, o, g, _ = p.split()
        L += ["3000 kam %s %s %s" % (n, *gmvy(o)), f"700 bild gm_{o}"] if float(g) < 1 else []
        if n[0] != "m" and float(g) > 1:
            avst, h, mal = {"s": (15, 2, 4), "a": (6.5, 1.5, 1.1), "d": (7.5, 1.5, 1.4), "r": (4.2, 1.2, .8), "o": (3.8, 1.4, .1), "b": (5, 1.6, .1), "c": (4.6, 1.8, .1)}.get(n[0], (6.5, 1.6, .6))
            L += [f"3000 ned {n} {avst} 25 {h} {mal}", f"700 bild lut_{n}", f"1500 ned {n} {avst} 115 {h} {mal}", f"700 bild sida_{n}"]
    m = {p.split()[1]: p.split()[0] for p in PLATS_PARK if float(p.split()[2]) < 1}
    for namn, obj, a, b in (("alg_mule", "alg", "-1.9 2.2 1.9", "-1.35 1.95 .5"), ("alg_bak", "alg", "2.4 2.4 -4.6", "0 1.2 0"), ("alg_kropp", "alg", ".8 1.5 2.2", ".3 1.2 0"), ("dala_nara", "dala", "-.2 1.9 2.2", ".05 1.7 0"), ("dala_huvud", "dala", "-2.4 2.6 1.6", "-1.0 2.5 0"), ("run1_nara", "run1", ".15 1.3 1.5", "0 1.2 0"), ("run3_nara", "run3", ".15 1.2 1.4", "0 1.1 0"),
                            ("run_bak", "run2", "1.2 1.5 -2.4", "0 .8 0"), ("krans", "stang", "2.2 6.4 3.0", "1.0 6.6 0"), ("stang_fot", "stang", ".9 1.3 1.6", "0 .6 0"), ("stang_40m", "stang", "8 4.5 40", "0 4.5 0"), ("stang_8m", "stang", "1 2 8", "0 5 0"), ("stang_60m", "stang", "10 4.5 60", "0 4.5 0"), ("stang_100m", "stang", "16 4.5 100", "0 4.5 0"), ("gard_nara", "gard", ".3 1.1 1.6", "0 .7 0"), ("gard_rad", "gard", "0 1.7 7.6", "0 .5 0"), ("gardv_nara", "gardv", "1.9 1.3 2.1", ".6 .6 0"), ("gardh_nara", "gardh", "-1.9 1.3 2.1", "-.6 .6 0"), ("gard_snitt", "gardv", "1.8 .95 .35", ".95 .72 0"), ("gard_horn_in", "gardhorn", "-3.2 1.8 3.4", "-.4 .5 .5"),
                            ("tulpan_nara", "rabrundvar", ".4 .9 1.3", "0 .35 0"), ("sommar_nara", "rabrund", ".4 .9 1.3", "0 .25 0"), ("host_nara", "rabrundhost", ".4 .9 1.3", "0 .25 0"), ("rab_rad", "rabrak", "2.5 1.7 3.6", "2.0 .1 0"), ("rab_horn_ut", "rabhorn", "2.0 1.9 -2.2", "-.5 .1 .4")):
        L += [f"2800 kam {m[obj]} {a} {b}", f"700 bild {namn}"]
    for o, h in (("stang", 1.6), ("rabrund", .3), ("rabrundvar", .3), ("rabrundhost", .3), ("rabrak", .2), ("gard", .6), ("run2", .9), ("dala", 1.6), ("alg", 1.4)):
        L += grannar(m[o]) + avstand(m[o], o, h)
    for f in (2, 12):
        L += [f"2500 vind {f}"]
        for o, a, b in (("stang", "1.6 6.4 3.0", "0.6 6.3 0"), ("rabrund", ".9 1.3 2.1", "0 .3 0")):
            L += [f"2500 kam {m[o]} {a} {b}"] + [f"900 bild vind_{o}_{f}_{i}" for i in range(3)]
    i = m["grind"]
    L += [f"2500 kam {i} 1.0 1.6 4.8 0 .6 0", f"300 grind {i}", f"300 oppna {i}", f"3000 grind {i}", "300 bild grind_oppen"]
    alla = [m[k] for k in ("alg", "dala", "run2", "stang", "gard", "grind", "rabrund")]
    L += [f"300 lista {n} ute" for n in alla] + ["300 kollision", f"2500 kam {m['dala']} 1.8 2.2 6.4 0 1.5 0"] + [f"300 riv {n}" for n in alla] + ["6000 bild riven"] + [f"300 kvar {n} rivet" for n in alla]
    return L


def ratt_id(m, mall):
    namn = lambda t: re.search(r'Name "([^"]+)"', t)[1]
    t = m.read_bytes().decode("utf-8-sig")
    if namn(t) != namn(mall):
        m.write_bytes(t.replace(namn(t), namn(mall), 1).encode("utf-8"))
        print("rättat id:", m.name, flush=True)


def ratta_id():
    """Importen kan ge en textur ett nytt id: då skrivs vårt eget tillbaka."""
    for f in (IN / A / "Data").glob("*.edds.meta"):
        if (SRC / A / "Data" / f.name).exists():
            ratt_id(SRC / A / "Data" / f.name, f.read_text(encoding="utf-8-sig"))


def bygg(del_="torget"):
    """Provaddonet: exakt de filer som ska in i mod\\, plus Game Master-varianterna och provskriptet."""
    for d in ("Prefabs", "PrefabsEditable", "Scripts", "Worlds", "Particles", "Sounds"):
        shutil.rmtree(SRC / d, ignore_errors=True)
    mat = lambda f: set(re.findall(r'AssignedMaterial "([^"]+)"', ren(f)))
    for f in (IN / A).glob("*.xob.meta"):                                    # modellen har fått andra material: den gamla kopplingen måste bort före importen
        g = SRC / A / f.name
        if g.exists() and mat(g) != mat(f):
            g.unlink()
            g.with_suffix("").unlink(missing_ok=True)
            print("nya material:", f.name)
    for f in IN.rglob("*"):
        if f.is_file():
            m = SRC / f.relative_to(IN)
            b = f.read_bytes()
            if f.suffix == ".emat":                                          # samma ljushet som dampa.py ger när filen ligger i mod\
                r = dampa.rakna(f.relative_to(IN).as_posix(), b.decode("utf-8"))
                b = (r or b.decode("utf-8")).encode("utf-8")
            if f.name.endswith(".edds.meta") and m.exists():                 # ett gammalt id från en tidigare import: materialen hittar då inte texturen på id ("Wrong GUID")
                ratt_id(m, b.decode("utf-8-sig"))
            if m.exists() and (m.read_bytes() == b or f.name.endswith((".xob.meta", ".edds.meta"))):
                continue
            m.parent.mkdir(parents=True, exist_ok=True)
            m.write_bytes(b)
    for f in (MOD / A).rglob("*"):                                           # det som redan ligger i mod\ (gjutjärnsfontänen, Lommannen): utan modellerna syns de inte i provet. mod\ läses bara
        m = SRC / f.relative_to(MOD)
        if f.is_file() and not m.exists() and not (f.suffix in (".xob", ".txo") and (IN / f.relative_to(MOD)).with_suffix(".fbx").exists()):   # gamla byggda modeller ur mod\ skulle hindra importen
            m.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, m)
    urdata = gor_e.G.data
    gor_e.G.data = lambda r: (IN / r).read_bytes() if (IN / r).exists() else urdata(r)
    gor_e.G.data.cache_clear = lambda: None
    gor_e.las.cache_clear()
    rader = {r.split("|")[1]: r.split("|") for r in (TMP / "matt_rader.txt").read_text(encoding="utf-8").splitlines()}
    res = {}
    for k, n in OBJ.items():
        rel = prel(n)
        r = gref(rel, IN)
        v = rader[r]
        t = gor_e.gor(r, n, "401102", "", [float(x) for x in v[4].split()], [float(x) for x in v[5].split()], 401100)
        e = erel(n)
        res[k] = f"{{{gid(e)}}}{e}"
        skriv(SRC / e, t)
        skriv(SRC / (e + ".meta"), ren(IN / (rel + ".meta")).replace(r, res[k]).replace("EntityPrefabResourceClass", "EntityTemplateResourceClass"))
        assert t.count("{") == t.count("}"), e
    for k in VARIANT:                                                        # samma fontän med större droppar, för att välja storlek på en gång
        e0, r0 = erel("Fontan_01"), prel("Fontan_01")
        r1, e1, p1 = r0.replace("Fontan_01", "FontanProv" + k), e0.replace("Fontan_01", "FontanProv" + k), f"Particles/Nordic/SO_FontanProv{k}.ptc"
        byt = {gref(r0, IN): f"{{{gid(r1)}}}{r1}", res["font"]: f"{{{gid(e1)}}}{e1}", gref("Particles/Nordic/SO_Fontan.ptc", IN): f"{{{gid(p1)}}}{p1}"}
        for fran, till in ((SRC / r0, SRC / r1), (SRC / e0, SRC / e1), (SRC / (r0 + ".meta"), SRC / (r1 + ".meta")), (SRC / (e0 + ".meta"), SRC / (e1 + ".meta")), (TMP / f"variant_{k}.ptc", SRC / p1), (IN / "Particles/Nordic/SO_Fontan.ptc.meta", SRC / (p1 + ".meta"))):
            x = ren(fran)
            for a, c in byt.items():
                x = x.replace(a, c)
            skriv(till, x)
        res["font" + k] = byt[res["font"]]
    # fontänerna precis som de är utgivna (den delade mod-mappen), under egna namn (ärende 50). Variant B: samma, men ett litet skript startar om spelets ljudkomponent efter en flytt
    for bas0, ny, nyckel in (("Fontan_02", "FontanUtgiven", "utgiven"), ("Fontan_01", "FontanUtgivenA", "utgiven1"), ("Fontan_02", "FontanVarB", "varb"), ("Fontan_02", "FontanNy", "ny2"), ("Fontan_01", "FontanNyA", "ny1")):
        if not nyckel.startswith("ny") and "SO_SoundFollowComponent" in ren(MOD / prel(bas0)):
            continue                                                         # den gamla versionen finns inte kvar i modden, jämförelsen är gjord 2026-12-30
        KALLA = IN if nyckel.startswith("ny") else MOD                       # ny1 och ny2: den nya versionen under eget namn. Med samma namn som i modden slås de två ihop och båda ljuden spelas
        r0, e0 = prel(bas0), erel(bas0)
        r1, e1 = r0.replace(bas0, ny), e0.replace(bas0, ny)
        byt = {gref(r0, KALLA): f"{{{gid(r1)}}}{r1}", gref(e0, MOD): f"{{{gid(e1)}}}{e1}"}
        for fran, till in ((r0, r1), (e0, e1), (r0 + ".meta", r1 + ".meta"), (e0 + ".meta", e1 + ".meta")):
            x = ren((KALLA if fran.startswith(r0) else MOD) / fran)
            for a, c in byt.items():
                x = x.replace(a, c)
            if nyckel == "varb" and till == r1:
                assert x.count("    StaticSoundComponent ") == 1
                x = x.replace("    StaticSoundComponent ", f'    SO_SoundMoveProvComponent "{{{gid("sf:varb")}}}" {{\n    }}\n    StaticSoundComponent ')
            skriv(SRC / till, x)
        assert ("SO_SoundFollowComponent" if nyckel.startswith("ny") else "StaticSoundComponent") in ren(SRC / r1)
        res[nyckel] = byt[gref(e0, MOD)]
    skriv(SRC / "Scripts/Game/SO_SoundMoveProv.c", (HERE / "SO_SoundMoveProv.c").read_text(encoding="utf-8"))
    res["mora"] = gref("PrefabsEditable/Auto/Props/Nordic/Moraklocka/E_SO_Moraklocka_Bla.et", MOD)      # bara ljudprovet: stannar tickandet kvar när klockan flyttas?
    fr = gref("Prefabs/Props/Nordic/Utemiljo/SO_Flaggstang_Flagga.et", MOD)        # en kopia av Game Master-filen med samma regler som gor_e.py ger den i modden
    fe = "PrefabsEditable/Auto/Props/Nordic/Utemiljo/E_SO_ProvStang.et"
    flagg = f"{{{gid(fe)}}}{fe}"
    skriv(SRC / fe, gor_e.gor(fr, "Provstång", "401102", "", [-.32, -.5, -.32], [.32, 10.155, .32], 401100))
    skriv(SRC / (fe + ".meta"), ren(MOD / "PrefabsEditable/Auto/Props/Nordic/Utemiljo/E_SO_Flaggstang_Flagga.et.meta").replace(gref("PrefabsEditable/Auto/Props/Nordic/Utemiljo/E_SO_Flaggstang_Flagga.et", MOD), flagg))
    import torgplats                                                         # torget som färdig plats, med samma delar
    torgbas = lambda n: gref(prel(n), MOD if n in torgplats.ANNAN else IN)
    epost = lambda n: gref(erel(n), MOD) if n in torgplats.ANNAN else f"{{{gid(erel(n))}}}{erel(n)}"
    rader.update({r.split("|")[1]: r.split("|") for r in (ROOT / "tools/gm/matt.txt").read_text(encoding="utf-8").splitlines() if any(x + "|" in r for x in torgplats.ANNAN.values())})
    for namn, (_, delar, kortn) in torgplats.PLATSER.items():
        delar = [d for d in delar if d[0] != "Residens_Golv"]                 # golvet ligger under alla
        te = torgplats.rel(namn)
        res[kortn] = f"{{{gid(te)}}}{te}"
        skriv(SRC / te, torgplats.text(namn, gor_e, torgbas, epost, lambda k: gid(kortn.upper() + k)))
        skriv(SRC / (te + ".meta"), re.sub(r'Name "[^"]+"', f'Name "{res[kortn]}"', ren(SRC / (erel("Fontan_02") + ".meta")), count=1))
        yta = {n: [float(x) for x in " ".join(rader[torgbas(n)][4:6]).split()] for n in {d[0] for d in delar}}
        assert not (kr := torgplats.krock(delar, lambda n: (yta[n][0], yta[n][2], yta[n][3], yta[n][5]))), kr
    lista = lambda L: ", ".join(f'"{x}"' for x in L)
    c = (HERE / "SO_MiljoProv.c").read_text(encoding="utf-8").replace("@OBJ@", lista([f"{k} {r}" for k, r in res.items()] + [f"flagg {flagg}"])).replace("@PLATS@", lista(PLATS_PARK if del_ == "park" else PLATS_TORG))
    skriv(SRC / "Scripts/Game/SO_MiljoProv.c", c)
    for q in SKRIPTEN:
        egen_ = HERE / "skript" / Path(q).name
        if not (MOD / q).exists() or (MOD / q).read_bytes() != egen_.read_bytes():      # finns det redan i mod\ skulle klassen bli dubbel
            assert not (MOD / q).exists(), "mod har en annan version av " + q
            skriv(SRC / q, egen_.read_text(encoding="utf-8"))
    k = "".join(f"  ENTResourceClass {c}{'' if c == 'PC' else ' : PC'} {{\n  }}\n" for c in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    gm = re.search(r'Parent "([^"]+)"', ren(MOD / "Worlds/SO_Test_GM.ent"))[1]
    skriv(SRC / "Worlds/SO_Miljo.ent", f'SubScene {{\n Parent "{gm}"\n}}\n')
    skriv(SRC / "Worlds/SO_Miljo.ent.meta", f'MetaFileClass {{\n Name "{{{VARLD}}}Worlds/SO_Miljo.ent"\n Configurations {{\n{k} }}\n}}\n')
    skriv(SRC / "Worlds/SO_Miljo_Layers/default.layer", "")
    gproj(True)
    L = plan_park() if del_ == "park" else plan()
    skriv(TMP / "plan.txt", "\n".join(L) + "\n")
    print("provaddon", SRC, len(list(SRC.rglob("*"))), "filer,", len(L), "steg", round(sum(int(p.split()[0]) for p in L) / 1000), "s")
    return True


def imp(modeller=MODELLER, texturer=None):
    gproj(False)                                                             # modden behövs inte för importen
    data = SRC / A
    tex = texturer if texturer is not None else [data / f"Data/SO_Miljo_{t}.tif" for t in TEX]
    a = [PY, str(KIT / "import_asset.py"), "--project", str(SRC)]
    for t in tex:
        a += ["--texture", str(t)]
    for m in modeller:
        a += ["--model", str(data / f"SO_{m}.fbx")]
    stopp, t0 = threading.Event(), time.time()

    def stampla():                                                           # se HOW.txt: Workbench ger .xob samma tid som .fbx
        while not stopp.wait(2):
            for log in (TMP / "imp").rglob("console.log"):
                m = log.stat().st_mtime
                if m < t0 or time.time() - m < 6 or log.read_text(encoding="utf-8", errors="replace").count("Build successful") < len(modeller):
                    continue
                for n in modeller:
                    x = data / f"SO_{n}.xob"
                    if x.exists() and x.stat().st_mtime < m:
                        os.utime(x)
                        print("omstämplad", x.name, flush=True)
    las = WBQ / "wb.lock"                                                    # importen startar Workbench: aldrig utan egen tur, inte ens i en torrkörning
    assert las.exists() and las.read_text(encoding="utf-8").split("|")[0].strip() == SESSION, "importen kräver kölåset, kör den genom slot"
    threading.Thread(target=stampla, daemon=True).start()
    try:
        for varv in (1, 2):
            ett_fonster()
            r = subprocess.run(a + ["--work", str(TMP / "imp"), "--session", SESSION, "--timeout", "1200"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
            fel = [x.strip() for x in r.stdout.partition("PROBLEMS:")[2].splitlines() if x.strip()]
            if not (varv == 1 and r.returncode == 3 and fel and all(x.startswith("log:") and "Wrong GUID" in x for x in fel)):
                break
            print("importen körs om: texturerna registrerades i samma körning,", len(fel), "varningar", flush=True)    # känt, se harness docs/project-files.md
    finally:
        stopp.set()
        ratta_id()
        gproj(True)
    print(r.stdout[-3500:], r.stderr[-1500:], "import exit", r.returncode, flush=True)
    return r.returncode == 0


EGNA = {}                                                                    # objektens Game Master-filer i mod\, fylls av in_i_mod.py
FONSTER, VY = (2356, 1119), (354, 122, 1895, 777)


def kort_plan(L):
    """Det som ska visas ur mod\\: menybildens vy för varje objekt, flaggstången i slänt, fontänen och Lommannen, delar, kollision och rivning."""
    ut, vy = L[:2], None
    for r in L[2:]:
        c = r.split()
        if c[1] in ("kam", "ned"):
            vy = r
        elif c[1] == "bild":
            if c[2].startswith(("gm_", "lut_k", "stang_8m", "stank0_bred", "font_nara", "lom_fram", "natt_lykt")):
                ut += [vy, r]
        elif c[1] in ("lista", "kollision", "riv", "kvar", "radera") or c[1] == "tid":
            ut.append(r)
    return ut


def prov_mod(del_="torget", kort=False, rensa=True):
    r"""Samma utsättning, men med filerna som ligger i mod\ och Game Master-listans egna objekt."""
    global SRC, PACKAD
    bygg(del_)
    import torgplats
    ny = TMP / "addons2/SO_MiljoProv"
    shutil.rmtree(ny, ignore_errors=True)
    for d in ("Scripts", "Worlds"):
        shutil.copytree(SRC / d, ny / d)
    for q in SKRIPTEN:
        (ny / q).unlink(missing_ok=True)
    for f in ("addon.gproj",):
        shutil.copyfile(SRC / f, ny / f)
    s = ny / "Scripts/Game/SO_MiljoProv.c"
    c = s.read_text(encoding="utf-8")
    for k, n in [*OBJ.items(), *((v[2], n[3:]) for n, v in torgplats.PLATSER.items())]:
        if "SO_" + n not in EGNA:
            continue
        c, x = re.subn(rf'"{k} [^"]+"', f'"{k} {EGNA["SO_" + n]}"', c, count=1)
        assert x == 1 or "SO_" + n not in EGNA, n
    c = re.sub(r'"flagg [^"]+"', lambda m: f'"flagg {gref("PrefabsEditable/Auto/Props/Nordic/Utemiljo/E_SO_Flaggstang_Flagga.et", MOD)}"', c)
    skriv(s, c)
    L = plan_park() if del_ == "park" else plan()
    skriv(TMP / "plan.txt", "\n".join(kort_plan(L) if kort else L) + "\n")
    spara, SRC, PACKAD = (SRC, PACKAD), ny, MOD.parent
    try:
        return spel(rensa=rensa)
    finally:
        SRC, PACKAD = spara


def grip(pid, start, ut):
    import capture
    al = wb.windows(pid)
    hw = [h for h, t in al if t.startswith(start)] or [h for h, _ in al]
    if hw:
        ut.parent.mkdir(parents=True, exist_ok=True)
        capture.grab(hw[0], ut)


def ett_fonster(minuter=10):
    """Ägaren 2026-12-31: aldrig mer än ett spelfönster (spel eller Workbench) på hela datorn. Väntar tills inget är öppet. Servern har inget fönster och räknas inte."""
    t0 = time.time()
    while True:
        r = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, errors="replace").stdout
        oppna = [x for x in r.splitlines() if "armareforger" in x.lower() and "server" not in x.lower().split(",")[0]]
        if r and not oppna:
            return
        if time.time() - t0 > 60 * minuter:
            raise RuntimeError(f"ett spelfönster är redan öppet, startar inget: {oppna}")
        time.sleep(3)


def dod(pid):
    if wb.pid_alive(pid):                                                    # bara den process som provet startade
        subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
        for _ in range(60):
            if not wb.pid_alive(pid):
                break
            time.sleep(1)


VISA = r"\[SO\] MI (?!shot)|SCRIPT +\(E\)|Hierarchy cannot|SO_Fontan|SO_Lommannen|SO_Miljo|RplCreationError|\(E\).*([Pp]article|[Ss]ound|acp|ptc)"


def spel_stang():
    r"""Bara midsommarstången: blommorna på nära håll i vind, och hela stången på 25-140 meter från flera håll (bytet mellan nivåerna)."""
    bygg("park")
    n = next(p.split()[0] for p in PLATS_PARK if p.split()[1] == "stang" and float(p.split()[2]) < 1)
    L = ["12000 ut", "1500 tid 14.5", "3000 kam %s %s %s" % (n, *gmvy("stang")), "700 bild gm_stang", f"2500 kam {n} 2.2 6.4 3.0 1.0 6.6 0", "700 bild krans", f"2500 kam {n} 1 2 8 0 5 0", "700 bild stang_8m", f"2500 kam {n} .9 1.3 1.6 0 .6 0", "700 bild stang_fot"]
    for f in (2, 12):
        L += [f"2500 vind {f}"] + [x for namn, a, b in (("ring", ".8 6.3 1.6", ".9 6.1 0"), ("mitt", ".5 1.9 1.1", "0 1.7 0")) for x in (f"2500 kam {n} {a} {b}", f"700 bild st_{namn}_{f}_0", f"700 bild st_{namn}_{f}_1")]
    for k, (x, z) in enumerate(((1, 0), (-1, 0), (0, -1), (.7, .7), (-.7, -.7), (-.7, .7))):
        L += [y for d in (25, 40, 60, 90, 140) for y in (f"2500 kam {n} {x * d:g} 9 {z * d:g} 0 4.5 0", f"500 bild sa_{k}_{d}")]
    skriv(TMP / "plan.txt", "\n".join(L) + "\n")
    return spel(rensa=False)


def spel_gard():
    """Bara gärdesgården: ändar, hörn, grind och en hel sträcka på 0, 8 och 15 grader."""
    bygg("park")
    ut, vy = ["12000 ut", "1500 tid 14.5"], None
    g = {p.split()[0] for p in PLATS_PARK if p.split()[1].startswith("gard") or p.split()[1] == "grind"}
    for r in plan_park()[2:]:
        c = r.split()
        if c[1] in ("kam", "ned"):
            vy = r
        elif vy and c[1] == "bild" and vy.split()[2] in g and not c[2].startswith("av_"):
            ut += [vy, r]
        elif c[1] in ("grind", "oppna") or c[1] == "kollision":
            ut.append(r)
    n = next(p.split()[0] for p in PLATS_PARK if p.split()[1] == "gard" and float(p.split()[2]) < 1)
    ut += [x for d in (2, 8, 30) for x in (f"2500 kam {n} {d * .3:g} 1.7 {d * .954:g} 0 .6 0", f"600 bild av_gard_{d}")]
    skriv(TMP / "plan.txt", "\n".join(ut) + "\n")
    return spel(rensa=False)


def spel_park():
    r"""Andra omgången: samma addon men med parkens platser och bilder."""
    bygg("park")
    return spel(rensa=False)


def spel(rensa=True):
    ett_fonster()
    r = subprocess.run([PY, str(KIT / "wb.py"), "run", "--plugin", "SO_SpeltestPlugin", "--source", str(ROOT / "tools/speltest/SO_SpeltestPlugin.c"), "--project", str(SRC), "--world", f"{{{VARLD}}}Worlds/SO_Miljo.ent", "--addons-dir", str(PACKAD),
                        "--input", str(TMP / "plan.txt"), "--work", str(TMP / "wb"), "--tag", "[SO]", "--session", SESSION, "--timeout", "400", "--stay-open"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
    m = re.search(r"^pid (\d+)", r.stdout, re.M)
    print(r.stdout[-1500:], r.stderr[-800:], flush=True)
    if r.returncode or not m:
        return False
    pid, sett, t0, klar = int(m[1]), 0, time.time(), False
    if rensa:
        shutil.rmtree(TMP / "shots", ignore_errors=True)
    subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "niva.ps1"), str(pid), str(TMP / f"niva_{time.strftime('%H%M')}.txt"), "1500"])      # slutar själv när Workbench stängs
    try:
        while not klar and time.time() - t0 < 1500 and wb.pid_alive(pid):
            rader = wb.console_log(TMP / "wb/profile").splitlines()
            for l in rader[sett:]:
                if s := re.search(r"\[SO\] MI shot (\S+?)'?$", l):
                    grip(pid, "World Editor", TMP / f"shots/{s[1]}.png")
                klar = klar or "[SO] MI klar" in l
            sett = len(rader)
            time.sleep(.1)
        skriv(TMP / ("wb.log" if rensa else "wb_park.log"), wb.console_log(TMP / "wb/profile"))
    finally:
        dod(pid)
    print("\n".join(l[-420:] for l in (TMP / ("wb.log" if rensa else "wb_park.log")).read_text(encoding="utf-8").splitlines() if re.search(VISA, l)), flush=True)
    return klar


def nat():
    ut = TMP / "packad/SO_MiljoProv"
    shutil.rmtree(ut, ignore_errors=True)
    ut.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([PY, str(KIT / "wb.py"), "pack", str(SRC), str(ut), "--session", SESSION, "--addons-dir", str(PACKAD)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print((r.stdout + r.stderr)[-900:], flush=True)
    if r.returncode:
        return False
    bas, procs, prof = TMP / "kor" / time.strftime("%m%d_%H%M%S"), [], {}
    gem = ["-addonsDir", f"{TMP / 'packad'},{PACKAD}", "-addons", GUID, "-soMiljoMp"]

    def start(n, exe, extra):
        prof[n] = bas / n
        prof[n].mkdir(parents=True)
        p = subprocess.Popen([str(exe), *extra, "-profile", str(prof[n]), *gem], cwd=exe.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        procs.append(p)
        print(time.strftime("%H:%M:%S"), n, "pid", p.pid, flush=True)
        return p

    sett = {}

    def vanta(villkor, tid):
        """Tar bilder åt alla klienter som är inne. villkor: {namn: mönster}; klart när alla har kommit, avbryter om någon stängs eller kastas ut."""
        t0 = time.time()
        while time.time() - t0 < tid:
            loggar = {n: wb.console_log(prof[n]) for n in prof}
            for n, t in loggar.items():
                rader = t.splitlines()
                for l in rader[sett.get(n, 0):]:
                    if (s := re.search(r"\[SO\] MI shot (\S+?)'?$", l)) and n != "server":
                        grip(pid[n], "Arma", TMP / f"shots/mp_{s[1]}.png")
                    if "MI LJUD" in l:
                        print(time.strftime("%H:%M:%S"), n, l[-60:], flush=True)
                sett[n] = len(rader)
            if all(re.search(m, loggar[n]) for n, m in villkor.items()):
                return True
            ute = [n for n in prof if n in inne and not wb.pid_alive(pid[n]) or n in inne and n != "server" and re.search(UTKAST, loggar[n])]
            if ute:
                print("AVBRUTET:", ute, flush=True)
                return False
            time.sleep(.3)
        print("TIDEN GICK UT", villkor, flush=True)
        return False
    UTKAST = r"RplCreationError|Client event Disconnected|Client L2 connection destroyed"
    pid, bra, inne = {}, False, {"server", "klient1", "klient2"}
    try:
        pid["server"] = start("server", M.SRV, ["-server", "Worlds/SO_Miljo.ent", "-maxFPS", "60"]).pid
        if not vanta({"server": r"MI start server true"}, 150):
            print("servern startade inte\n" + "\n".join(wb.console_log(prof["server"]).splitlines()[-25:])[:3000])
            return False
        time.sleep(5)
        # En klient i taget (ägaren 2026-12-31: aldrig två spelfönster). Besök 1: allt sätts ut och flyttas medan spelaren är inne. Besök 2: samma spelare ansluter sent, på natten, och river.
        for n, extra in (("klient1", []), ("klient2", ["-soRiv"])):
            ett_fonster()
            k = start(n, M.SPEL, ["-client", "-window", "-username", "SO_klient", *extra])
            pid[n] = k.pid
            subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "niva.ps1"), str(k.pid), str(TMP / f"niva_mp_{n}.txt"), "600"])      # ljudnivån, slutar själv
            bra = vanta({n: r"MI KLIENT klar"}, 420)
            k.kill()                                                       # fönstret stängs innan nästa öppnas
            k.wait()
            inne.discard(n)
            if not bra or n == "klient1" and not vanta({"server": r"SERVER tom efter besok 1"}, 120):
                bra = False
                break
    finally:
        for p in procs[::-1]:
            if p.poll() is None:
                p.kill()
                p.wait()
    return jamfor(prof) and bra


def jamfor(prof):
    """Servern och spelarna ska ha samma objekt med lika många delar efter varje steg, och ingen får ha kastats ut."""
    L, fel = {}, []
    for n in prof:
        t = wb.console_log(prof[n])
        for l in t.splitlines():
            if m := re.search(r"\[SO\] MI (SERVER|KLIENT\d) (ute|gmigen|stangt|flyttat|rivet) (\S+) (saknas|delar (\d+))(.*)", l):
                L.setdefault((m[2], m[3]), {})[m[1]] = int(m[5] or 0)
            elif re.search(r"MI (EXTRA|FPS|GRIND|PLATS|KLIENT|FEL|SERVER (?!ute|flyttat|rivet))|SCRIPT +\(E\)|RplCreationError|Disconnected|connection destroyed", l):
                print(n, l[-260:])
        fel += [f"{n}: {x}" for x in sorted(set(re.findall(r"RplCreationError.*|Client event Disconnected.*", t)))] if n != "server" else []
    for (nar, k), v in L.items():
        s = v.get("SERVER", L.get(("ute", k), {}).get("SERVER"))
        for sida, d in v.items():
            if nar == "rivet":
                if "SERVER" in v and d != v["SERVER"]:
                    fel.append(f"{nar} {k}: {v}")
                    break
            elif d == 0 or d != s:
                fel.append(f"{nar} {k}: {sida} {d}, servern {s}")
    print("OBJEKT", len({k for _, k in L}), "STEG", sorted({x for x, _ in L}), "SIDOR", sorted({x for v in L.values() for x in v}))
    print("JÄMFÖRELSE", "OK" if not fel else "FEL\n  " + "\n  ".join(fel), flush=True)
    return not fel


def vanta_tur(vad, minuter):
    """Skriver kö-raden själv och väntar tills go.txt nämner oss med en tid som är NYARE än raden. Ett gammalt klartecken gäller aldrig."""
    from datetime import datetime
    q = WBQ / "queue.txt"
    d = q.read_bytes()
    har = any(r.split(b"|")[0].strip() == SESSION.encode() for r in d.splitlines())
    assert not har or os.environ.get("MIN_RAD"), "det står redan en rad för nordic-miljo i kön"
    t0 = datetime.now().replace(microsecond=0)
    if not har:                                                              # MIN_RAD=1: jag startade om min egen väntan och behåller platsen
      with q.open("ab") as f:
        f.write((b"" if d.endswith(b"\n") else b"\n") + f"{SESSION} | {vad} | {minuter}\n".encode())
    print("KÖRAD", t0, flush=True)
    while True:
        go = (WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace").strip().split("|")
        try:
            ny = go[0].strip() == SESSION and datetime.fromisoformat(go[1].strip()) > t0
        except (IndexError, ValueError):
            ny = False
        if M.min_tur() and ny:
            return
        time.sleep(3)


def slot(steg):
    vanta_tur("etapp 1: prov i eget addon, skriver inte i mod", 7 if "stang" in steg else 30)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        if "armareforger" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower():
            print("spelet eller Workbench kör redan, avbryter")
            return 3
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            bra = True
            for s in steg:
                ok = {"import": imp, "spel": spel, "spelpark": spel_park, "stang": spel_stang, "nat": nat}[s]()
                print("STEG", s, "OK" if ok else "FEL", time.strftime("%H:%M:%S"), flush=True)
                bra = bra and ok
                if not ok and s == "import":                                 # utan modeller är resten meningslöst; annars körs allt i samma svep
                    break
        return 0 if bra else 1
    finally:
        q = WBQ / "queue.txt"
        q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(slot(sys.argv[2].split(",")) if sys.argv[1] == "slot" else not bygg())
