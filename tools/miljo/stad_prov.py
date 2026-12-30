r"""Etapp 2, omgång 1 (stadsparken och kyrkogården) och midsommarstången på håll: hela köplatsen (könamn nordic-miljo).

    python tools\miljo\stad_prov.py torr                       bygger provaddonet och planen, ingen Workbench
    python tools\miljo\stad_prov.py slot import,prov,in,mod    väntar på turen och kör stegen under ett lås"""
import json, math, re, shutil, subprocess, sys, time
STEG, sys.argv = sys.argv[1:], [sys.argv[0], "stad"]
sys.path.insert(0, __file__.replace("\\", "/").rsplit("/", 1)[0])
import in_i_mod as I  # noqa: E402
K = I.K
MODELL = ("Musikpaviljong", "Trabro", "Nacken", "Damm", "Damm_Vatten", "Damm_Vaxter", "Hack_Rak", "Hack_Horn", "Hack_Port", *(f"Gravsten_0{i}" for i in range(1, 7)), "Kyrkogardsmur_Rak", "Kyrkogardsmur_Horn", "Kyrkogrind", "Kyrkogrind_Blad",
          "Minneslund", "Jarnkors", "Gravstaket", "Vattenpost", "Kannstall", "Grundlaggaren", "Torgtanten", "Torgklocka", "Torgklocka_Visare", "Torgstand", "Torgstand_Tomt", "Torgstand_Rod", "Torgstand_Bla", "Cykelstall", "Cykelstall_Tomt", "Midsommarstang", "Parksoffa", "Pollare", "Pollare_Kedja", "Gatlykta_01", "Gatlykta_02", "Blomurna", *(f"Gardesgard_{n}" for n in ("Rak", "Horn", "Grind", "Grindblad", "Ande_V", "Ande_H", "Kort")))
ETAPP1 = ("soffa", "poll", "kedja", "lykt1", "lykt2", "urnpense", "gard", "gardv", "gardkort")                 # nya ytor även på dessa
TEX = ("TorgVara_BCR", "TorgVara_NMO") + tuple(f"{g}_{k}" for g in I.K.slitgrupper for k in ("MCR", "MASK")) + ("Blom4_BCR", "Blom4_A", "Grav_BCR", "Grav_NMO", "NackBrons_BCR", "NackBrons_NMO", "NackBerg_BCR", "NackBerg_NMO", *(f"{n}{m}_{k}" for n in ("Grund", "Tant") for m in ("Brons", "Berg") for k in ("BCR", "NMO")))
VY = {"pav": ("4.5 3.2 11.5", "0 2.7 0"), "bro": ("3.6 2.2 5.4", "0 .4 0"), "nack": ("1.3 1.5 3.4", "0 .75 0"), "damm": ("2.6 2.6 5.6", "0 .4 0"), "dammnack": ("1.8 2.0 4.6", "0 .85 0"), "hack": ("1.4 1.8 3.8", "0 .75 0"), "hackhorn": ("2.8 2.2 3.6", "-.2 .7 .2"),
      "hackport": ("1.6 1.8 5.6", "0 1.4 0"), "grav": (".8 1.4 2.5", "0 .5 .2"), "mur": ("1.4 1.8 4.4", "0 .5 0"), "murhorn": ("2.8 2.2 4.4", "-.4 .5 .4"), "kgrind": ("1.4 1.8 5.4", "0 .9 0"), "minne": ("1.7 2.2 4.6", "0 .3 0"),
      "jarn": (".8 1.5 2.9", "0 .8 0"), "gravstak": ("1.8 2.2 3.6", "0 .6 0"), "vpost": ("1.2 1.5 2.7", "0 .55 .2"), "kannor": ("1.0 1.6 3.4", "0 .85 0"),
      "grund": ("1.8 2.0 5.6", "0 1.8 0"), "tant": ("1.0 1.5 3.3", "0 .95 0"), "torgkl": ("1.6 2.2 6.0", "0 2.0 0"), "stand": ("1.9 1.75 4.6", "0 1.2 0"), "standtom": ("-1.9 1.7 4.6", "0 1.2 0"), "standrod": ("1.9 1.75 4.6", "0 1.2 0"), "standbla": ("1.9 1.75 4.6", "0 1.2 0"), "cykel": ("2.0 1.7 3.6", "0 .5 .35"), "cykeltom": ("1.4 1.5 3.2", "0 .2 0"),
      "baut1": ("1.4 1.7 4.2", "0 1.0 0"), "baut2": ("1.2 1.6 3.6", "0 .8 0"), "dom": (".9 1.3 2.2", "0 .3 0"), "milst": (".8 1.4 2.9", "0 .65 0"), "bord": ("2.0 2.0 4.2", "0 .5 0"), "brunn": ("1.5 1.7 3.6", "0 .7 0"), "skydd": ("2.8 1.9 6.4", "0 1.0 0"), "eld": ("1.4 1.7 3.2", "0 .15 0"),
      "lind": ("5 2.4 13", "0 3.2 0"), "stenb": ("1.2 1.5 3.2", "0 .3 0"), "vagb": ("3.4 2.4 7.0", "0 .3 0"), "kiosk": ("3.0 2.0 7.6", "0 1.8 0"), "pkorg": (".9 1.3 2.2", "0 .5 0"), "blomt": ("1.8 1.8 4.6", "0 1.4 0"), "tlykt": ("2.4 2.2 7.4", "0 2.3 0"), "tfont": ("5.0 3.4 10.0", "0 .3 0"),
      "svard": ("1.9 1.9 4.6", "0 1.05 0"), "svardhog": ("2.6 2.0 6.6", "0 2.0 0"), "svardtorg": ("3.4 2.2 8.6", "0 2.0 0"), "golv": ("20 60 -90", "0 0 0"),
      "brygga": ("4.6 2.4 8.0", "0 .2 0"), "ankare": ("1.3 1.6 3.8", "0 .9 0"), "natst": ("2.0 1.7 5.0", "0 .95 0"), "bersa": ("2.0 2.2 7.6", "0 1.0 0")}
vy = lambda o: VY.get(o) or VY[next(k for k in ("damm", "grav", "dom", "lind") if o.startswith(k))] if o in K.STAD else I_gm(o)
I_gm = K.gmvy
K.gmvy = vy
LUTA = {"v": "pav", "b": "bro", "w": "dammros", "h": "hack", "g": "grav1", "k": "mur", "i": "kgrind", "t": "gravstak", "n": "minne", "p": "vpost", "r": "grund", "q": "tant", "y": "torgkl", "z": "stand", "c": "cykel"}
RADER = {"h": ("hack 2 0 0", "hack -2 0 0"), "k": ("mur 3 0 0", "mur -3 0 0"), "i": ("mur 3.25 0 0", "mur -3.25 0 0")}


def plats(kort=False):
    P = [f"{k}{g} {o} {max(g, .5)} 205" for k, o in LUTA.items() for g in ((0,) if kort else (0, 3))]
    P += [f"m{i} {o} {'-1 0' if o == 'brygga' else '300 0' if o == 'golv' else '0.5 205'}" for i, o in enumerate(o for o in K.STAD if o not in LUTA.values())] + ["s0 stang 0.5 205"]
    P += [f"x{i} {o} 0.5 205" for i, o in enumerate(ETAPP1)]
    P += ["t0 torg 0.5 205", "t1 restorgsten 300 0", "f0 font 0.5 205"] if kort else ["f0 font 0.5 205", "f1 granit 0.5 205", "f2 lykt1 0.5 205", "f3 rabrund 0.5 205", "f4 dammros 0.5 205", "f5 grund 0.5 205", "f6 tant 0.5 205"]
    return P


def plan(P, kort):
    L = ["12000 ut", "1500 tid 14.5"]
    var = {p.split()[1]: p.split()[0] for p in reversed(P)}
    bild_ = "mod_" if kort else "gm_"
    flytt = [p.split() for p in P if re.match(r"f\d ", p)]
    for p in P:
        n, o, g, _ = p.split()
        if float(g) < 1 and n[0] not in "sft":
            L += ["2800 kam %s %s %s" % (n, *vy(o)), f"700 bild {bild_}{o}"]
    if kort:
        return L + [f"2800 kam s0 {K.GM['stang'][0]} {K.GM['stang'][1]}", "700 bild mod_stang", "300 delar t0", "4000 kam t0 1.5 4.5 17 0 1 0", "700 bild mod_torg", "300 delar t1", "4500 kam t1 22 17 -74 0 0 -14", "700 bild mod_restorgsten"] + [f"300 lista {n} ute" for n in (var["dammnack"], var["kgrind"], var["svardtorg"])] + ["300 kollision", "6000 kam f0 1.2 1.2 1.6 0 .5 0", "300 bild modljud_fore", "200 flytta f0 40 0 0", "6000 mark f0 -40 1.3 1.6 -40 .3 0", "300 bild modljud_gamla", "5000 mark f0 1.2 1.3 1.6 1.2 .3 0", "300 bild modljud_nya", "300 riv f0",
                                     "4500 tid 22.5", "3500 kam t1 3 1.7 -46 0 3 -20", "700 bild mod_restorgsten_natt", "1000 tid 14.5"]
    m = var
    for namn, o, a, b in (("pav_inne", "pav", "0 2.4 2.6", "0 1.9 -2"), ("pav_tak", "pav", "3.4 4.4 5.2", "0 4.4 0"), ("bro_ga", "bro", "4.6 1.7 .3", "0 .7 0"), ("nack_liggande", "dammnack", "-.2 .65 3.1", "0 .95 -.3"), ("nack_liggv", "dammnack", "1.3 .65 2.6", "0 .95 -.3"), ("nack_liggh", "dammnack", "-1.4 .65 2.5", "0 .95 -.3"), ("nack_sida", "dammnack", "-2.4 1.0 .6", "0 .85 -.35"), ("nack_ansikte", "dammnack", "-.5 1.75 1.15", "0 1.40 -.2"), ("nack_fiol", "dammnack", ".9 1.3 1.3", "0 1.1 -.2"),
                          ("nack_bak", "dammnack", "-1.4 1.9 -3.4", "0 .9 -.3"), ("nack_sten", "dammnack", ".8 .9 1.5", "0 .4 -.1"), ("damm_ros", "dammros", ".9 1.1 1.9", ".3 .33 .4"), ("damm_kant", "dammros", "2.4 1.1 3.4", "1.3 .3 1.5"),
                          ("hack_nara", "hack", ".5 1.3 1.5", "0 .8 0"), ("port_ga", "hackport", "0 1.7 3", "0 1.6 -3"), ("grav1_text", "grav1", ".1 1.1 1.3", "0 .8 0"), ("grav2_text", "grav2", ".1 .9 1.3", "0 .5 0"), ("grav3_text", "grav3", ".1 .9 1.3", "0 .45 0"),
                          ("grav4_text", "grav4", ".1 .95 1.2", "0 .7 0"), ("grav5_text", "grav5", ".1 .85 1.3", "0 .45 0"), ("grav6_text", "grav6", ".1 1.0 .9", "0 .1 0"), ("mur_nara", "mur", ".6 1.4 1.7", "0 .7 0"), ("grind_nara", "kgrind", ".5 1.4 2.0", "0 .9 0"),
                          ("grund_nara", "grund", ".7 2.6 2.0", "0 2.6 0"), ("grund_skylt", "grund", ".2 1.0 1.9", "0 .9 .5"), ("grund_bak", "grund", "-1.6 2.4 -3.2", "0 1.9 0"), ("tant_nara", "tant", ".4 1.6 1.4", "0 1.5 0"), ("tant_skylt", "tant", ".1 .8 1.5", "0 .15 .4"), ("tant_kasse", "tant", "1.3 1.1 1.3", ".2 .8 0"),
                          ("torgkl_nara", "torgkl", ".9 3.0 2.2", "0 3.0 0"), ("torgkl_bak", "torgkl", "-.9 3.0 -2.2", "0 3.3 0"), ("stand_nara", "stand", ".5 1.65 2.0", ".1 1.0 0"), ("stand_varor", "stand", "-.5 1.4 1.3", "-.4 .95 .2"), ("stand_bak", "stand", "-1.6 1.7 -2.6", "0 1.0 0"), ("cykel_nara", "cykel", "1.8 1.2 1.6", ".9 .6 .5"), ("cykel_korg", "cykel", ".4 1.3 -1.2", ".9 .9 -.1"), ("torgkl_fot", "torgkl", ".8 .9 1.4", "0 .4 0"), ("minne_nara", "minne", ".5 1.3 2.0", "0 .4 0"), ("staket_nara", "gravstak", ".9 1.3 2.0", "0 .6 0"), ("post_nara", "vpost", ".4 1.3 1.5", "0 .7 .1"), ("kannor_nara", "kannor", ".4 1.3 1.6", "0 .9 0")):
        L += [f"2500 kam {m[o]} {a} {b}", f"600 bild st_{namn}"]
    for n, rad in RADER.items():                                                # delar intill varandra, plant och på lite ojämn mark
        for g in (0, 3):
            L += [f"300 granne {n}{g} {r}" for r in rad]
    L += [f"300 granne {m['hackhorn']} hack -2 0 0", f"300 granne {m['hackhorn']} hack 0 2 90", f"300 granne {m['murhorn']} mur -3 0 0", f"300 granne {m['murhorn']} mur 0 3 90"]
    for n in "hki":
        L += [f"2800 ned {n}0 9 20 2.2 .6", f"600 bild st_rad_{n}0"]
    L += [f"2500 kam {m['hackhorn']} 5 3 6 -.5 .5 .5", "600 bild st_rad_hackhorn", f"2500 kam {m['murhorn']} 6 3.4 7 -.5 .5 .5", "600 bild st_rad_murhorn"]
    for k, o in LUTA.items():
        a, h, y = {"v": (12, 2.4, 2.2), "b": (7, 1.6, .4), "w": (7, 1.8, .3), "k": (8, 1.8, .6), "i": (8, 1.8, .8), "h": (7, 1.8, .7), "n": (5.5, 1.7, .4), "r": (6.5, 1.7, 1.6), "q": (4, 1.5, .9), "y": (7, 1.8, 1.9), "z": (6, 1.8, 1.1), "c": (5.5, 1.7, .5)}.get(k, (3.6, 1.4, .6))
        for g in (3,):
            L += [f"2800 ned {k}{g} {a} 25 {h} {y}", f"600 bild st_lut_{k}{g}", f"1500 ned {k}{g} {a} 115 {h} {y}", f"600 bild st_sida_{k}{g}"]
    for o, h in (("dammnack", 1.0), ("hack", .8), ("grav1", .7), ("pav", 2.5), ("mur", .6), ("grund", 1.8), ("tant", 1.0), ("torgkl", 2.0), ("stand", 1.2), ("cykel", .5)):
        L += [x for d in (15, 30, 60) for x in (f"2500 kam {m[o]} {d * .3:g} 1.9 {d * .954:g} 0 {h:g} 0", f"600 bild st_av_{o}_{d}")]
    for d, n in ((15, 3), (30, 5), (60, 9)):                                    # ärende 30: stången från flera håll, på något är sikten fri
        L += [x for i in range(n) for x in (f"2200 kam s0 {d * math.sin(2 * math.pi * i / n + .3):.1f} {2 if d < 40 else 4} {d * math.cos(2 * math.pi * i / n + .3):.1f} 0 4.5 0", f"500 bild st_stang_{d}_{i}")]
    L += [f"2800 kam s0 {K.GM['stang'][0]} {K.GM['stang'][1]}", "600 bild gm_stang", "2500 kam s0 2.2 6.4 3.0 1.0 6.6 0", "600 bild st_stang_krans"]
    for f in (2, 12):
        L += [f"2500 vind {f}"] + [x for o, a, b in (("hack", ".5 1.3 1.5", "0 .8 0"), ("dammros", "-2.2 1.3 1.6", "-1.0 .8 -.6")) for x in (f"2500 kam {m[o]} {a} {b}", f"700 bild st_vind_{o}_{f}_0", f"700 bild st_vind_{o}_{f}_1")]
    # går det att gå: genom porten, grinden, över bron och upp i paviljongen
    L += [f"300 grind {m['kgrind']}", f"300 gang {m['kgrind']} stangd 0 1 2 0 1 -2", f"300 oppna {m['kgrind']}", f"3000 grind {m['kgrind']}", f"300 gang {m['kgrind']} oppen 0 1 2 0 1 -2", f"2500 kam {m['kgrind']} 1.4 1.8 5.4 0 .9 0", "600 bild st_grind_oppen",
          f"300 gang {m['hackport']} port 0 1 2.5 0 1 -2.5", f"300 gang {m['pav']} trappa 0 1.9 5.5 0 1.9 0", f"300 gang {m['bro']} over -4 1.9 0 4 1.9 0"]
    # flytt och vridning i Game Master: bild och ljud före, flytta 6 m och vrid 70 grader, bild på nya och gamla platsen
    L += [x for f in flytt for x in ("2500 kam %s %s %s" % (f[0], *vy(f[1])), f"600 bild st_fl_{f[1]}_fore")]
    L += [f"200 flytta {f[0]} 6 3 70" for f in flytt] + ["300 bild st_flyttat"]
    for o, h in (("grav2", .4), ("grav4", .4), ("mur", .5), ("minne", .4), ("gravstak", .6), ("vpost", .5), ("pav", 2.2), ("bro", .6), ("hack", .7), ("dammros", .4), ("soffa", .4), ("gardkort", .6)):      # de nya ytorna på 5 och 15 m
        L += [x for d in (5, 15) for x in (f"2500 kam {m[o]} {d * .3:g} 1.7 {d * .954:g} 0 {h:g} 0", f"600 bild st_yta_{o}_{d}")]
    for f in flytt:
        a, b = ([float(x) for x in q.split()] for q in vy(f[1]))
        L += ["3000 kam %s %s %s" % (f[0], *vy(f[1])), f"600 bild st_fl_{f[1]}_efter", f"2500 mark {f[0]} -9 2.2 1 -6 .1 -3", f"600 bild st_fl_{f[1]}_gamla"]
    L += ["6000 kam f1 1.2 1.2 1.6 0 .5 0", "300 bild st_ljud_nya", "6000 mark f1 -6 1.3 -3 -9 .3 -5", "300 bild st_ljud_gamla", "200 flytta f1 40 0 0", "8000 mark f1 -40 1.3 0 -43 .3 0", "300 bild st_ljud_langt_gamla", "8000 kam f1 1.2 1.2 1.6 0 .5 0", "300 bild st_ljud_langt_nya"]
    L += ["5000 tid 22.5", "3000 kam f2 %s %s" % vy("lykt1"), "700 bild st_fl_lykt1_natt", "1000 tid 14.5"]
    for h, d in ((10.25, "1015"), (17.75, "1745")):                              # visarna går: samma klocka vid två tider, från båda håll
        L += [f"3000 tid {h}", f"2500 kam {m['torgkl']} .5 3.3 2.2 0 3.45 0", f"600 bild st_visare_{d}_fram", f"2500 kam {m['torgkl']} -.5 3.3 -2.2 0 3.45 0", f"600 bild st_visare_{d}_bak"]
    L += ["1000 tid 14.5"]
    alla = [m[o] for o in ("pav", "bro", "dammnack", "hack", "grav1", "mur", "kgrind", "gravstak", "minne", "vpost", "grund", "tant", "torgkl", "stand", "cykel")]
    L += [f"300 lista {n} ute" for n in alla] + ["300 kollision", f"2500 kam {m['dammnack']} 1.8 2.0 4.6 0 .85 0"] + [f"300 riv {n}" for n in alla] + ["6000 bild st_riven"] + [f"300 kvar {n} rivet" for n in alla]
    return L


KYRK = ("grav1", "grav2", "grav3", "grav4", "grav5", "grav6", "mur", "murhorn", "kgrind", "minne", "jarn", "gravstak", "vpost", "kannor", "dammros", "pav", "bro", "hack", "hackhorn", "hackport", "stang", *ETAPP1)


def kyrkplan(P):
    """Bara ytorna: kyrkogården på nära håll, 5, 10 och 15 meter, i rad och i slänt. Samma kameror som i det stora provet."""
    L = plan(plats(), False)
    ut, i = L[:2], 2
    vill = re.compile(r"bild (gm_(%s)|st_(stang_\d+_\d|stang_krans|grav\d_text|mur_nara|grind_nara|minne_nara|staket_nara|post_nara|kannor_nara|damm_kant|damm_ros|pav_inne|bro_ga|hack_nara|rad_[kih]0|rad_murhorn|lut_[gkitnpvbwh]\d+))$" % "|".join(KYRK))
    ut += [x for x in L[2:] if " granne " in x and True]
    for a, b in zip(L[2:], L[3:]):
        if vill.search(b) and (" kam " in a or " ned " in a):
            ut += [a, b]
    m = {p.split()[1]: p.split()[0] for p in reversed(P)}
    for o, h in (("grav2", .4), ("grav4", .4), ("mur", .5), ("minne", .4), ("gravstak", .6), ("vpost", .5), ("pav", 2.2), ("bro", .6), ("hack", .7), ("dammros", .4), ("soffa", .4), ("gardkort", .6)):
        ut += [x for d in (5, 10, 15) for x in (f"2500 kam {m[o]} {d * .3:g} 1.7 {d * .954:g} 0 {h:g} 0", f"600 bild st_av_{o}_{d}")]
    return ut


def satt(kort=False):
    if kort == "kyrk":
        P = [p for p in plats() if p.split()[1] in KYRK and p[0] != "f"]
        i, j = (next(k for k, p in enumerate(P) if p.split()[1] == o) for o in ("grav4", "jarn"))
        P[i], P[j] = P[j], P[i]                                              # kalkstenen stod i högt gräs och syntes inte
        K.PLATS_PARK, K.plan_park = P, lambda: kyrkplan(P)
        return
    P = plats(kort)
    K.PLATS_PARK, K.plan_park = P, lambda: plan(P, kort)


def torr():
    satt()
    return K.bygg("park")


def imp():
    torr()
    return K.imp(MODELL, [K.SRC / K.A / f"Data/SO_Miljo_{t}.tif" for t in TEX])


def prov():
    torr()
    return K.spel(rensa=False)


TORGMOD = ("Torgklocka", "Torgklocka_Visare", "Torgstand", "Torgstand_Tomt", "Torgstand_Rod", "Torgstand_Bla", "Cykelstall", "Cykelstall_Tomt", "Torgtanten")      # allt som ritats om sedan förra provet
TORGTEX = ("TorgVara_BCR", "TorgVara_NMO", "Torg2_MCR", "Torg2_MASK", "Torg3_MCR", "Torg3_MASK", "TantBrons_BCR", "TantBrons_NMO", "TantBerg_BCR", "TantBerg_NMO")


def klocka():
    """Går visarna? Spelets klocka och moraklockan bredvid varianter av våra visare, vid tre tider."""
    torr()
    if not K.imp(TORGMOD, [K.SRC / K.A / f"Data/SO_Miljo_{t}.tif" for t in TORGTEX]):
        return False
    rad = next(p for p in plats() if p.split()[1] == "torgkl" and float(p.split()[2]) < 1)
    n = rad.split()[0]
    K.PLATS_PARK, K.plan_park = [rad, "f1 granit 0.5 205", "f2 utgiven 0.5 205", "f3 mora 0.5 205", "f4 varb 0.5 205", "f5 utgiven1 0.5 205", "f6 font 0.5 205"], lambda: ["12000 ut"]
    K.bygg("park")
    ljudlogg()
    xob = K.gref(f"{K.A}/SO_Torgklocka_Visare.xob", K.IN)
    meta = K.ren(K.IN / (K.prel("Torgklocka") + ".meta"))
    comp = """ components {
  SignalsManagerComponent "{5A07E57A11D1DEA1}" {
  }
  MeshObject "{%s}" {
   Object "%s"
  }
  ProcAnimComponent "{5A07E57A11D1DEA3}" {
   Parameters {
    ProcAnimParams "{5A07E57A11D1DEA4}" {
     ResourceName "{8874E8B89A7D57F1}anims/proc/Clock_hands.pap"
     BoneNames {
      "HourHand" "MinuteHand" ""
     }
     SimulateOnDedicatedServer 0
    }
   }
  }
 }
"""
    egen = comp % ("5A07E57A11D1DEA2", xob)
    bas = 'GenericEntity : "{4CC2C69DE1AEF103}Prefabs/Props/Core/DestructibleMultiPhase_Props_Base.et" {\n'
    t = K.ren(K.IN / K.prel("Torgklocka"))
    assert t.count("  GenericEntity {\n") == 2
    V = {"A": "GenericEntity {\n" + egen + "}\n", "B": "GenericEntity {\n" + egen.replace("  ProcAnimC", "  RigidBody \"{5A07E57A11D1DEA5}\" {\n   ModelGeometry 1\n   Static 1\n  }\n  ProcAnimC", 1) + "}\n", "C": bas + comp % ("5872F0EB7FA40561", xob) + "}\n",
         "D": t.replace("   coords 0 3.47 0\n", "   coords 0 3.47 0\n   Flags 0x403 0\n")}
    L, x = ["12000 ut", "1500 tid 14.5"], -9
    namn = []
    for k, v in V.items():
        rel = f"Prefabs/MiljoProv/Visare_{k}.et"
        res = f"{{{K.gid(rel)}}}{rel}"
        K.skriv(K.SRC / rel, v)
        K.skriv(K.SRC / (rel + ".meta"), re.sub(r'Name "[^"]+"', f'Name "{res}"', meta, count=1))
        namn.append((k, res, 0 if k == "D" else 1.5))
    namn += [("universal", "{25B473F35DCBDA7A}Prefabs/Props/Civilian/ClockUniversal_01.et", 1.5), ("golv", "{108B2B2A04700231}Prefabs/Props/Furniture/ClockFloor_01.et", 0), ("mora", K.gref("Prefabs/Props/Nordic/Moraklocka/SO_Moraklocka_Bla.et", K.MOD), 0)]
    for i, (k, res, h) in enumerate(namn):
        L.append(f"300 modell {n} {-9 + 3 * i} 6 {res} {h} 0")
    for tid in (10.25, 17.75):
        L += [f"4000 tid {tid}", "300 klocka"]
        for i, (k, res, h) in enumerate(namn):
            y = 3.4 if k == "D" else 1.6
            L += [f"1500 mark {n} {-9 + 3 * i} {y} 7.6 {-9 + 3 * i} {y} 6", f"500 bild kl_{k}_{int(tid)}"]
    # ljudet ska följa fontänen: nära, sedan flytta den 40 m och lyssna på gamla och nya platsen
    L += ["6000 kam f1 1.2 1.2 1.6 0 .5 0", "300 bild ljud_fore", "6000 mark f1 40 1.3 1.6 40 .3 0", "300 bild ljud_fore40", "6000 kam f1 1.2 1.2 1.6 0 .5 0", "300 bild ljud_fore2", "200 flytta f1 40 0 0"] + [x for k, u in (("gamla", -40), ("mitt", -20), ("nya", 1.2), ("bortom", 40)) for x in (f"5000 mark f1 {u} 1.3 1.6 {u} .3 0", f"300 bild ljud_{k}")] + ["200 riv f1"] + [x for k, u in (("riven", 1.2), ("riven_gamla", -40)) for x in (f"5000 mark f1 {u} 1.3 1.6 {u} .3 0", f"300 bild ljud_{k}")]
    i = next(i for i, x in enumerate(L) if "ljud_fore" in x) - 1
    ljud = L[i:]
    for n, pre in (("f4", "varbljud"), ("f6", "fontljud"), ("f2", "utgljud"), ("f5", "utg1ljud"), ("f3", "moraljud")):                    # samma prov med fontänen som är utgiven i 1.0.11 och med en moraklocka
        L += [(x + " ").replace(" f1 ", f" {n} ").replace(" ljud_", f" {pre}_").replace(" 1.2 1.2 1.6 " if n == "f3" else "\0", " .3 1.5 .5 ").replace(" 1.2 1.3 1.6 " if n == "f3" else "\0", " .3 1.5 .5 ").strip() for x in ljud]      # tickandet är svagt: lyssna närmare
    K.skriv(K.TMP / "plan.txt", "\n".join(L) + "\n")
    return K.spel(rensa=False)


def torg():
    """Torget som färdig plats: på plan mark, på vanlig lite ojämn mark och i en by, flyttat, och en del i taget rivet."""
    torr()
    P = ["f0 torgstor 0.6 205", "fk torg 100 205", "fb torglilla 200 205", "fs torgstor 100 205", "fl torglilla 0.6 205", "fd torg 0.6 205"]      # 0.6 = plant, 100 = lite ojämnt, 200 = i byn
    MATT = {"torgstor": 1.35, "torg": 1., "torglilla": .62}                    # kamerans avstånd efter torgets storlek
    L = ["12000 ut", "1500 tid 14.5"]
    for p in P:
        n, o, g = p.split()[:3]
        s = MATT[o]
        ut = lambda x: f"{float(x.split()[0]) * s:.2f} {max(1.7, float(x.split()[1]) * s):.2f} {float(x.split()[2]) * s:.2f}"
        L += [f"300 delar {n}"]
        for i, (a, b) in enumerate((("1.5 4.5 17", "0 1 0"), ("-15 5 9", "0 .8 0"), ("0 1.7 9.5", "0 1.2 0"), ("0 20 13", "0 0 0"))):
            L += [f"{4000 if i == 0 else 2500} kam {n} {ut(a)} {b}", f"600 bild {o}_{g}_{i}"]
    L += ["1500 flytta f0 30 20 90", "1500 delar f0", "3000 kam f0 2 6 23 0 1 0", "600 bild torg_flyttat", "300 rivdel f0 9", "4000 delar f0", "600 bild torg_enriven", "1500 tid 22.5", "3000 kam fs 2 6 23 0 1 0", "600 bild torg_natt", "3000 kam fd 1.5 4.5 17 0 1 0", "600 bild torg_natt_dag"]
    for i in range(6):                                                         # torget i byn: varvet runt och uppifrån
        L += [f"2500 kam fb {11 * math.sin(i * math.pi / 3):.1f} 2.4 {11 * math.cos(i * math.pi / 3):.1f} 0 1 0", f"600 bild torg_by_{i}"]
    L += ["3000 kam fb 0 30 24 0 0 0", "600 bild torg_by_upp"]
    K.PLATS_PARK, K.plan_park = P, lambda: L
    K.bygg("park")
    return K.spel(rensa=False)


BYMOD = ("Bautasten_01", "Bautasten_02", "Domarsten_01", "Domarsten_02", "Domarsten_03", "Milsten", "Langbord", "Brunn", "Vindskydd", "Eldstad", "Badbrygga", "Ankare", "Natstall", "Syrenbersa")
BYTEX = tuple(f"{g}_{k}" for g in ("Byn", "Vatten") for k in ("MCR", "MASK")) + ("Syren_BCR", "Syren_A", "ByVara_BCR", "ByVara_NMO")


def by():
    """Omgång 3: byn, forntiden och vattnet. Plan mark och vanlig lite ojämn mark; bryggan vid stranden; domarringen som färdig plats."""
    NARA = {"baut1": (".5 1.5 1.7", "0 1.1 0"), "milst": (".3 1.0 1.3", "0 .75 0"), "bord": (".9 1.45 1.5", "0 .75 0"), "brunn": (".9 1.5 1.5", "0 .8 0"), "skydd": ("1.0 1.5 2.6", "0 .7 -.6"), "eld": (".4 1.0 1.2", "0 .2 0"),
            "ankare": (".5 1.3 1.6", "0 .9 0"), "natst": ("-.6 1.4 1.8", "-1 1.1 0"), "bersa": (".2 1.65 3.4", "0 .75 0"), "brygga": ("1.5 1.7 6.4", "0 .6 3.6")}
    lut = ("baut1", "dom1", "milst", "bord", "brunn", "skydd", "eld", "ankare", "natst", "bersa")
    P = [f"{'abcdegijkl'[i]}{g} {o} {max(g, .5)} 205" for i, o in enumerate(lut) for g in (0, 3)] + [f"m{i} {o} 0.5 205" for i, o in enumerate(("baut2", "dom2", "dom3"))] + ["v0 brygga -1 0"] + [f"w{g} domring {max(g, .5)} 205" for g in (0, 3)] + ["f1 bersa 0.5 205", "f2 skydd 0.5 205"]
    m = {p.split()[1]: p.split()[0] for p in reversed(P)}
    m.update({p.split()[1]: p.split()[0] for p in P if p.endswith("0.5 205") and p[0] not in "fw"})
    L = ["12000 ut", "1500 tid 14.5"]
    for o in K.BY:
        L += ["3000 kam %s %s %s" % (m[o], *vy(o)), f"700 bild gm_{o}"]
    for o, (a, b) in NARA.items():
        L += [f"2500 kam {m[o]} {a} {b}", f"600 bild by_{o}_nara"]
    for namn, o, a, b in (("skydd_tak", "skydd", "3.4 3.8 3.2", "0 2.0 0"), ("skydd_bak", "skydd", "-3.0 1.8 -4.2", "0 1.1 0"), ("bersa_ut", "bersa", "-4.5 1.8 -4.5", "0 1.2 0"), ("natst_bak", "natst", "2.0 1.6 -3.4", "0 1 0"), ("brygga_sida", "brygga", "7 1.8 2", "0 .2 0"), ("brygga_land", "brygga", "0 2.2 -7", "0 .5 0")):
        L += [f"2500 kam {m[o]} {a} {b}", f"600 bild by_{namn}"]
    for i, o in enumerate(lut):
        k = "abcdegijkl"[i]
        a, h, y = {"skydd": (8, 1.8, 1.1), "bersa": (9, 1.8, 1.1), "natst": (7, 1.7, .9), "bord": (5.5, 1.6, .5)}.get(o, (4.5, 1.5, .6))
        for g in (3,):
            L += [f"2800 ned {k}{g} {a} 25 {h} {y}", f"600 bild by_lut_{o}{g}", f"1500 ned {k}{g} {a} 115 {h} {y}", f"600 bild by_sida_{o}{g}"]
        L += [x for d in (15, 40) for x in (f"2500 kam {k}0 {d * .3:g} 1.9 {d * .954:g} 0 {y} 0", f"600 bild by_av_{o}_{d}")]
    for g in (0, 3):
        L += [f"300 delar w{g}", f"3500 kam w{g} 2.5 3.2 10.5 0 .3 0", f"600 bild domring_{'0.5' if not g else g}_0", f"2500 kam w{g} -6.5 1.7 3 0 .5 0", f"600 bild domring_{'0.5' if not g else g}_1"]
    L += [f"300 gang {m['bersa']} in 0 1 5 0 1 1.2", f"300 gang {m['skydd']} in 0 1.2 4 0 1.2 0", f"300 gang {m['brygga']} ut 0 1.6 -3.6 0 1.6 3.6"]
    for f in (2, 12):
        L += [f"2500 vind {f}"] + [x for o in ("bersa", "natst") for x in ("2500 kam %s %s %s" % (m[o], *NARA[o]), f"700 bild by_vind_{o}_{f}_0", f"700 bild by_vind_{o}_{f}_1")]
    L += ["200 flytta f1 8 3 70", "200 flytta f2 8 3 70", "3000 kam f1 %s %s" % vy("bersa"), "600 bild by_fl_bersa", "3000 kam f2 %s %s" % vy("skydd"), "600 bild by_fl_skydd"]
    alla = [m[o] for o in K.BY]
    L += [f"300 lista {n} ute" for n in alla] + ["300 kollision"] + [f"300 riv {n}" for n in alla] + ["6000 bild by_riven"] + [f"300 kvar {n} rivet" for n in alla]
    K.PLATS_PARK, K.plan_park = P, lambda: L
    K.bygg("park")
    return True


def byimp():
    return by() and K.imp(BYMOD, [K.SRC / K.A / f"Data/SO_Miljo_{t}.tif" for t in BYTEX])


def byprov():
    return by() and K.spel(rensa=False)


LIND = "{C46F2709EDF643D4}Prefabs/Vegetation/Tree/t_tilia_cordata/t_tilia_cordata_3s.et"                          # spelets egen lind, bara att jämföra med
RESMOD = (*(f"Lind_Klippt_0{i}" for i in (1, 2, 3)), "Residens_Steg", "Stenbank", "Vagbank", "Torgkiosk", "Torgfontan", "Torgfontan_Vatten", "Torglykta", "Torglykta_Glas", "Blomtrad", "Blomtrad_Blom", "Papperskorg", "Residens_Golv", "Svardsbryterskan", "Svardsbryterskan_Hog", "Vindskydd", "Eldstad", "Badbrygga", "Ankare", "Natstall", "Syrenbersa", "Stralkastare", "Stralkastare_Glas")
RESTEX = (*(f"Res{n}_{k}" for n in ("Bage", "Rod", "Mork") for k in ("BCR", "NMO")), "ResTorg_MCR", "LindLov_BCR", "LindLov_A", "Residens_MCR", "Residens_MASK", "Vatten_MCR", "Vatten_MASK", *(f"Svard{n}_{k}" for n in ("Brons", "Berg", "HBerg") for k in ("BCR", "NMO")))


def res():
    """Residensstadens torg: varje del för sig, torget utan sten på plan och lite ojämn mark, torget med sten på plan mark, flytt, natt och bildhastighet."""
    torr()
    NARA = {"lind1": ("1.5 1.7 4", "0 3.6 0"), "stenb": (".8 1.2 1.6", "0 .3 0"), "vagb": ("1.4 1.5 2.4", "0 .35 0"), "kiosk": ("1.6 1.7 3.4", "0 1.6 0"), "pkorg": (".5 1.4 1.1", "0 .7 0"), "blomt": ("1.0 1.7 2.2", "0 1.7 0"), "tlykt": (".8 3.6 1.6", "0 4.2 0"),
            "tfont": ("1.6 1.6 3.2", ".2 .5 0"), "svard": (".9 1.9 2.2", "0 1.3 0"), "svardhog": ("1.0 2.4 2.6", "0 2.7 0"), "svardtorg": ("2.4 1.8 5.4", "0 2.0 0")}
    P = [f"{'abcdegijklm'[i]}0 {o} 0.5 205" for i, o in enumerate(NARA)] + ["h0 lind2 0.5 205", "h1 lind3 0.5 205"] + ["r1 restorgsten 300 0", "r0 restorg 300 0", "r2 restorg 400 0", "b1 pkorg 200 205", "f1 tfont 0.5 205", "f2 bersa 0.5 205"]
    m = {p.split()[1]: p.split()[0] for p in reversed(P)}
    L = ["12000 ut", "1500 tid 14.5"]
    for o in NARA:
        L += ["3000 kam %s %s %s" % (m[o], *vy(o)), f"700 bild gm_{o}"]
    for o, (a, b) in NARA.items():
        L += [f"2500 kam {m[o]} {a} {b}", f"600 bild res_{o}_nara"]
    for o, h in (("lind1", 3), ("kiosk", 1.6), ("svardhog", 2), ("tfont", .5)):
        L += [x for d in (15, 40, 80) for x in (f"2500 kam {m[o]} {d * .3:g} 1.9 {d * .954:g} 0 {h:g} 0", f"600 bild res_av_{o}_{d}")]
    VYER = {"oga": ("3 1.7 -46", "0 3 -20"), "staty": ("-7 1.7 -20", "0 3 -32"), "skola": ("5 1.7 6", "0 1.5 50"), "rad": ("20 1.7 -14", "23 3 -50"), "vatten": ("6 1.7 27", "0 .5 33"), "golv": ("2 1.7 4", "0 0 8"), "kiosk": ("3 1.7 45", "10 1.8 55"), "uppe": ("0 70 -80", "0 0 0"), "plan": ("0 95 -4", "0 0 0")}
    for t in ("r1", "r0", "r2"):
        L += [f"300 delar {t}"]
        for v, (a, b) in VYER.items():
            L += [f"{4500 if v == 'oga' else 2800} kam {t} {a} {b}", f"600 bild restorg_{t}_{v}"] + [f"400 fps {t}_{v}"] * 3
    for f in (2, 12):
        L += [f"2500 vind {f}"] + [x for i in (0, 1) for x in ("1500 kam %s %s %s" % (m["lind1"], *NARA["lind1"]), f"700 bild res_vind_{f}_{i}")]
    L += ["1500 flytta r0 6 4 25", "1500 delar r0", "3000 kam r0 3 1.7 -46 0 3 -20", "600 bild restorg_flyttat", "5000 tid 22.5", "3000 kam r1 3 1.7 -46 0 3 -20", "600 bild restorg_natt", "3000 kam r1 5 1.7 6 0 1.5 50", "600 bild restorg_natt_skola", "1500 tid 14.5"]
    MATVY = (("langs", "0 6 -62 0 1 0"), ("tvars", "24 3 0 -10 1 0"), ("hogt", "0 45 -70 0 0 0"))      # samma platser i världen med och utan torget
    def mat(nar, T=("r1", "r0")):
        ut = []
        for tid in ("14.5", "22.5"):
            ut += [f"4000 tid {tid}"] + [x for t in T for k, w in MATVY for x in [f"3500 mark {t} {w}"] + [f"400 fps {nar}_{t}_{k}_{'dag' if tid == '14.5' else 'natt'}"] * 4]
        return ut + ["2500 tid 14.5"]
    L += mat("med") + mat("by", ("b1",))
    # gatstenen: kanten, gå och köra, mönstret på avstånd (tre bilder tätt intill varandra visar flimmer)
    L += ["300 kant r1", "300 gang r1 kant 3 0.55 -70 3 0.55 -58", "300 gang r1 sten 3 0.5 -10 3 0.5 18", "500 bil r1", "3000 kam r1 16 2.2 -66 9 .5 -64", "600 bild res_bil_kant", "9000 kam r1 14 2 -46 9 .5 -50", "600 bild res_bil_sten"]
    for k, (x, y, z), mal in (("lag", (6, 1.7, -40), "6 0 60"), ("mitt", (0, 12, -62), "0 0 30"), ("hog", (4, 40, -80), "0 0 10"), ("kantnara", (25, 1.2, -60), "26.3 0 -50")):
        for i in range(3):
            L += [f"{2500 if not i else 900} kam r1 {x + .04 * i:g} {y} {z} {mal}", f"600 bild res_flimmer_{k}_{i}"]
    alla = [m[o] for o in NARA] + [m["lind2"], m["lind3"]]
    L += [f"300 lista {n} ute" for n in alla] + ["300 kollision"] + [f"300 riv {n}" for n in alla] + ["6000 bild res_riven"] + [f"300 kvar {n} rivet" for n in alla]
    L += ["300 antal r0 fore", "300 rivalla r0", "9000 antal r0 rivet", "3000 kam r0 3 1.7 -46 0 3 -20", "600 bild res_torg_rivet", "300 delar r0"]
    L += ["300 antal r1 fore", "300 flytta r1 5 5 15", "4000 antal r1 flyttat", "300 delar r1", "3000 kam r1 0 70 -80 0 0 0", "600 bild res_sten_flyttat", "300 tabort r1", "3000 antal r1 borttaget", "300 antal r2 fore", "300 tabort r2", "3000 antal r2 borttaget", "300 tabort r0", "3000 antal r0 borttaget"] + mat("utan")
    K.PLATS_PARK, K.plan_park = P, lambda: L
    K.bygg("park")
    return True


def ljus():
    """Kort: våra klippta lindar (och en ljusare variant B) bredvid spelets egen lind dag och natt, syrenbersån, lyktglaset, statyns hår och strålkastare, torget dag och natt, bildserie i rörelse över gatstenen."""
    torr()
    if not K.imp(("Lind_Klippt_01", "Stralkastare", "Stralkastare_Glas"), [K.SRC / K.A / f"Data/SO_Miljo_{t}.tif" for t in ("LindLov_BCR", "LindLov_A", "SvardBrons_BCR", "SvardBrons_NMO")]):
        return False
    # variant B av linden: samma träd, 1,8 gånger ljusare blad. Bara i provet
    eg = lambda rel: f"{{{K.gid(rel)}}}{rel}"
    em, pr = f"{K.A}/Data/SO_Miljo_LindLovB.emat", "Prefabs/MiljoProv/LindB.et"
    LYKTA = K.gref("Prefabs/Structures/Cultural/Nordic/Miljo/SO_Torglykta.et", K.IN)
    K.PLATS_PARK = ["a0 lind1 0.5 205", "f2 bersa 0.5 205", "f1 tfont 0.5 205", "b1 svardhog 0.5 205", "r1 restorgsten 300 0"]
    TRAD = [x for v, a in (("alla", "0 1.7 21 0 3.6 0"), ("motsol", "0 1.7 -21 0 3.6 0"), ("var", "2 1.7 5.5 0 3.6 0"), ("spelets", "11 1.7 5.5 9 3.8 0"), ("varb", "-7 1.7 5.5 -9 3.6 0")) for x in (f"3000 mark a0 {a}", f"700 bild lj_lind_{v}_@")]
    L = ["12000 ut", "1500 tid 14.5", f"300 modell a0 9 0 {LIND}", f"300 modell a0 -9 0 {eg(pr)}", f"300 modell a0 4.5 2.5 {LYKTA}", f"3000 modell a0 -4.5 2.5 {LYKTA}"] + [x.replace("@", "dag") for x in TRAD] + ["3000 mark a0 5.3 3.6 4.1 4.5 4.2 2.5", "700 bild lj_lykta_dag"]
    L += ["4000 kam f2 .4 1.7 6 0 1.2 0", "700 bild lj_bersa_ut", "3000 kam f2 0 1.6 .8 0 1.2 -2", "700 bild lj_bersa_in", "3000 kam f2 9 2 12 0 1 0", "700 bild lj_bersa_15"]
    for v, a in (("nara", "1.0 2.4 2.6 0 2.7 0"), ("har", ".5 3.75 1.4 .03 3.6 .3"), ("6m", "2 1.7 6 0 2.6 0"), ("15m", "5 1.7 14 0 2.4 0")):
        L += [f"3000 kam b1 {a}", f"700 bild lj_svard_{v}"]
    for v, a in (("oga", "3 1.7 -46 0 3 -20"), ("staty", "-7 1.7 -20 0 3 -32"), ("rad", "20 1.7 -14 23 3 -50"), ("vatten", "6 1.7 27 0 .5 33"), ("hog", "0 14 -72 0 0 10")):
        L += [f"3500 kam r1 {a}", f"700 bild lj_torg_{v}"]
    # film: kameran går 12 cm i taget, 1,7 m över stenen, och glider sedan på 12 m höjd
    for i in range(24):
        L += [f"{250 if i else 3000} kam r1 {8 + .02 * i:g} 1.7 {-8 + .12 * i:.2f} 7 0 40", f"500 bild film_lag_{i:02d}"]
    for i in range(16):
        L += [f"{250 if i else 3000} kam r1 {-3 + .25 * i:g} 12 -40 {-3 + .25 * i:g} 0 5", f"500 bild film_hog_{i:02d}"]
    L += ["5000 tid 22.5"] + [x.replace("@", "natt") for x in TRAD]
    for v, a in (("natt", "3 1.7 -46 0 3 -20"), ("natt_staty", "-7 1.7 -20 0 3 -32"), ("natt_statynara", "1.5 1.7 -26.5 0 2.4 -32"), ("natt_hog", "0 14 -72 0 0 10")):
        L += [f"3500 kam r1 {a}", f"700 bild lj_torg_{v}"]
    L += [x for k, w in (("langs", "0 6 -62 0 1 0"), ("tvars", "24 3 0 -10 1 0"), ("hogt", "0 45 -70 0 0 0")) for x in [f"3500 mark r1 {w}"] + [f"400 fps ljus_r1_{k}_natt"] * 4] + ["300 tid 14.5"]
    K.plan_park = lambda: L
    K.bygg("park")
    slot = next(m for m in json.loads((K.TMP / "fbx/ut_residens_delar_lind.json").read_text())["Lind_Klippt_01"]["mats"] if "LindLov" in m)
    for rel, mall, bas in ((em, f"{K.A}/Data/SO_Miljo_LindLov.emat", None), (pr, "Prefabs/Structures/Cultural/Nordic/Miljo/SO_Lind_Klippt_01.et", 1)):
        t = K.ren(K.SRC / mall)
        if bas:
            t, n = re.subn(r'(  MeshObject "[^"]+" \{\n   Object "[^"]+"\n)', lambda m: m[1] + f'   Materials {{\n    MaterialAssignClass "{{{K.gid("lindb")}}}" {{\n     SourceMaterial "{slot}"\n     AssignedMaterial "{eg(em)}"\n    }}\n   }}\n', t)
        else:
            t, n = re.subn(r"^ Color ([\d.]+) ([\d.]+) ([\d.]+) 1$", lambda m: " Color " + " ".join(f"{float(x) * 1.8:.3g}" for x in m.groups()) + " 1", t, flags=re.M)
        assert n == 1, (rel, n)
        K.skriv(K.SRC / rel, t)
        K.skriv(K.SRC / (rel + ".meta"), re.sub(r'Name "[^"]+"', lambda m: f'Name "{eg(rel)}"', K.ren(K.SRC / (mall + ".meta")), count=1))
    return K.spel(rensa=False)


def ljudlogg():
    """Bara i provet: skriv när fontänens ljud startas och stoppas."""
    f = K.SRC / K.SKRIPT
    t = f.read_text(encoding="utf-8").replace("\r\n", "\n")
    for a, b in (("\t\t\tm_Handle = AudioSystem.PlayEvent(m_rSound, m_sEvent, mat);\n", '\t\t\tPrint("[SO] MI LJUD start " + m_Handle.ToString() + " vid " + mat[3].ToString());\n'),
                 ("\t\t\tAudioSystem.TerminateSoundFadeOut(m_Handle, true, 0.3);\n", '\t\tPrint("[SO] MI LJUD stopp " + m_Handle.ToString());\n')):
        assert t.count(a) == 1, a
        t = t.replace(a, a + b)
    f.write_text(t, encoding="utf-8", newline="\n")


def ljus2():
    """Kort: fyra varianter av lindarnas löv och tre av lyktglaset bredvid spelets lind och lykta, dag och natt, och strålkastarnas kostnad i bildhastighet."""
    subprocess.run([sys.executable, str(K.HERE / "gen_miljo.py"), "in"], check=True, cwd=K.ROOT, stdout=subprocess.DEVNULL)      # vinkeln på strålkastarna
    torr()
    eg = lambda rel: f"{{{K.gid(rel)}}}{rel}"
    slot = next(m for m in json.loads((K.TMP / "fbx/ut_residens_delar_lind.json").read_text())["Lind_Klippt_01"]["mats"] if "LindLov" in m)
    G = next(m for m in json.loads((K.TMP / "fbx/ut_residens_delar_lykta.json").read_text())["Torglykta_Glas"]["mats"] if "TorgGlas" in m)
    P0 = "Prefabs/Structures/Cultural/Nordic/Miljo/SO_"
    farg = lambda k: lambda t: re.sub(r"^ Color ([\d.]+) ([\d.]+) ([\d.]+) 1$", lambda m: " Color " + " ".join(f"{float(x) * k:.3g}" for x in m.groups()) + " 1", t, count=1, flags=re.M)
    himmel = lambda t: t.replace(" SpecularIBL 0.25 0.27 0.2 1\n SpecularMul 0.4\n", " SpecularIBL 0.433 0.456 0.346 1\n")
    lampa = lambda rad: lambda t: re.sub(r" Emissive [^\n]+\n EmissiveLV 6\n", rad, t)
    matt = lambda t: t.replace(" SpecularMul 0.4\n RoughnessScale 1.1\n", " SpecularMul 0.12\n RoughnessScale 1.4\n")
    # första omgången 2026-12-30: spelets himmelsglans (C, D, F) gav grå blad, färg gånger 2,8 (E) var bäst på dagen men vit på natten, glas utan eget ljus (G, H) var mörkt på natten
    V = {"C": ("LindLov", lambda t: matt(farg(2.0)(t))), "D": ("LindLov", lambda t: matt(farg(3.0)(t))), "E": ("LindLov", lambda t: matt(farg(2.4)(t)).replace("SSSColor 0.667 0.667 0.667", "SSSColor 1 1 1").replace("ThicknessScale 0.7", "ThicknessScale 0.35")), "F": ("LindLov", farg(2.0)),
         "G": ("TorgGlas", lampa(" Emissive 1 .70 .42 1\n EmissiveLV 2\n")), "H": ("TorgGlas", lampa(" Emissive 1 .70 .42 1\n EmissiveLV 3.5\n"))}
    filer, plats = [], {}
    def kopia_av(mall, rel, f):
        t0 = K.ren(K.SRC / mall)
        t = f(t0)
        assert t != t0, rel
        filer.append((rel, t))
        filer.append((rel + ".meta", re.sub(r'Name "[^"]+"', lambda m: f'Name "{eg(rel)}"', K.ren(K.SRC / (mall + ".meta")), count=1)))
        plats[rel] = eg(rel)
        return eg(rel)
    byt = lambda s0, em: lambda t: re.sub(r'(  MeshObject "[^"]+" \{\n   Object "[^"]+"\n)', lambda m: m[1] + f'   Materials {{\n    MaterialAssignClass "{{{K.gid("ma" + em)}}}" {{\n     SourceMaterial "{s0}"\n     AssignedMaterial "{em}"\n    }}\n   }}\n', t, count=1)
    R = {}
    for k, (bas, f) in V.items():
        em = kopia_av(f"{K.A}/Data/SO_Miljo_{bas}.emat", f"{K.A}/Data/SO_Miljo_{bas}{k}.emat", f)
        if bas == "LindLov":
            R[k] = kopia_av(P0 + "Lind_Klippt_01.et", f"Prefabs/MiljoProv/Lind{k}.et", byt(slot, em))
        else:
            gl = kopia_av(P0 + "Torglykta_Glas.et", f"Prefabs/MiljoProv/Glas{k}.et", byt(G, em))
            R[k] = kopia_av(P0 + "Torglykta.et", f"Prefabs/MiljoProv/Lykta{k}.et", lambda t: t.replace(K.gref(P0 + "Torglykta_Glas.et", K.IN), gl))
    R["A"] = K.gref(P0 + "Torglykta.et", K.IN)
    K.PLATS_PARK = ["a0 lind1 0.5 205", "f1 ny2 0.5 205", "f2 ny1 0.5 205", "f3 tfont 0.5 205", "b1 svardhog 0.5 205", "r1 restorgsten 300 0"]
    L = ["12000 ut", "1500 tid 14.5", "6000 kam f1 1.2 1.2 1.6 0 .5 0", "300 bild l2ljud_fore", "200 flytta f1 40 0 0"]
    L += [x for k, u in (("gamla", -40), ("nya", 1.2), ("gamla2", -40), ("nya2", 1.2)) for x in (f"5000 mark f1 {u} 1.3 1.6 {u} .3 0", f"300 bild l2ljud_{k}")] + ["200 riv f1", "4000 mark f1 1.2 1.3 1.6 1.2 .3 0", "300 bild l2ljud_riven"]
    L += [x.replace(" f1", f" {n}").replace("l2ljud", f"l2ljud{n}") for n in ("f2", "f3") for x in L[2:] if "gamla2" not in x and "nya2" not in x]
    L += [f"300 modell r1 9 -80 {LIND}"] + [f"300 modell r1 {-6 - 6 * i} -80 {R[k]}" for i, k in enumerate("CDEF")] + ["300 modell r1 -31 -80 {B9003EF716A534D4}Prefabs/Structures/Infrastructure/Lamps/LampStreet_E_02/LampStreet_E_02_single.et"]
    L += [f"300 modell r1 {x} -76 {R[k]}" for x, k in ((3, "A"), (-3, "G"), (-9, "H"), (-15, "A"), (-21, "G"))]
    VY = (("alla", "-9 1.7 -50 -9 3.6 -80"), ("bak", "-9 1.7 -106 -9 3.6 -80"), ("tva", "-9 1.7 -70 -9 3.6 -80"), ("tva2", "-21 1.7 -70 -21 3.6 -80"), ("spel", "4 1.7 -70 6 3.8 -80"), ("spelslykta", "-31 1.7 -70 -31 5 -80"))
    for tid, n in (("14.5", "dag"), ("22.5", "natt")):
        L += [f"5000 tid {tid}", f"300 lampor {n}"] + [x for v, a in VY for x in (f"3000 mark r1 {a}", f"700 bild l2_{v}_{n}")]
        L += ["2500 mark r1 -3 2.6 -73.5 -3 4 -76", f"700 bild l2_glasG_{n}", "2500 mark r1 -9 2.6 -73.5 -9 4 -76", f"700 bild l2_glasH_{n}", "2500 mark r1 3 2.6 -73.5 3 4 -76", f"700 bild l2_glasA_{n}"]
    L += [x for v, a in (("staty", "1.5 1.7 -25 0 2.6 -32"), ("oga", "-7 1.7 -20 0 3 -32")) for x in (f"3500 kam r1 {a}", f"700 bild l2_{v}_natt")]
    K.plan_park = lambda: L
    K.bygg("park")
    for rel, t in filer:
        K.skriv(K.SRC / rel, t)
    ljudlogg()
    return K.spel(rensa=False)


def resimp():
    return res() and K.imp(RESMOD, [K.SRC / K.A / f"Data/SO_Miljo_{t}.tif" for t in RESTEX])


def resprov():
    return res() and K.spel(rensa=False)


def foto():
    """Bilderna till Game Master-listan: varje nytt objekt på plan mark, varje färdig plats, och installationens kontroll av materialen."""
    subprocess.run([sys.executable, str(K.HERE / "gen_miljo.py"), "in"], check=True, cwd=K.ROOT, stdout=subprocess.DEVNULL)
    torr()
    PL = {"torgstor": ("0.6 205", "2 6 23", "0 1 0"), "torg": ("0.6 205", "1.5 4.5 17", "0 1 0"), "torglilla": ("0.6 205", ".9 2.8 10.5", "0 .8 0"), "domring": ("0.5 205", "2.5 3.2 10.5", "0 .3 0"),
          "restorg": ("300 0", "22 17 -74", "0 0 -14"), "restorgsten": ("300 0", "22 17 -74", "0 0 -14")}
    P = [f"{'abcdegijklmnopqrstuvwxyz'[i // 9]}{i % 9} {o} {'-1 0' if o == 'brygga' else '300 0' if o == 'golv' else '0.5 205'}" for i, o in enumerate([*K.STAD, "stang"])] + [f"T{i} {o} {v[0]}" for i, (o, v) in enumerate(PL.items())]
    L = ["12000 ut", "1500 tid 14.5"]
    for p in P:
        n, o = p.split()[:2]
        if o in PL:
            L += [f"4500 kam {n} {PL[o][1]} {PL[o][2]}", f"700 bild {o}_0.5_0"]
        else:
            L += ["2800 kam %s %s %s" % (n, *vy(o)), f"700 bild gm_{o}"]
    K.PLATS_PARK, K.plan_park = P, lambda: L
    K.bygg("park")
    return K.spel(rensa=False)


OMTAG = ("nack", "dammros", "grav3", "grav4", "grav5", "grav6", "mur", "murhorn", "cykeltom", "baut2", "dom1", "dom3", "milst", "eld", "ankare", "natst", "vpost", "minne", "vagb", "tlykt", "tfont", "svard", "svardhog", "svardtorg")


def foto2():
    """Listbilder som gömdes av gräs, stod i molnskugga eller saknade objekt: ett objekt i taget på hårt underlag i klart väder."""
    torr()
    PL = {"restorgsten": ("300 0", "22 17 -74", "0 0 -14"), "golv": ("300 0", "24 22 -84", "0 0 -14"), "restorg": ("400 0", "22 17 -74", "0 0 -14"), "torglilla": ("0.6 205", ".9 2.8 10.5", "0 .8 0"), "torg": ("0.6 205", "1.5 4.5 17", "0 1 0"), "torgstor": ("0.6 205", "2 6 23", "0 1 0"), "domring": ("0.5 205", "2.5 3.2 10.5", "0 .3 0")}
    P = [f"T{i} {o} {v[0]}" for i, (o, v) in enumerate(PL.items())]
    L = ["12000 ut", "1500 tid 14.5", "3000 vader Clear"]
    for i, (o, (_, a, b)) in enumerate(PL.items()):
        L += [f"4500 kam T{i} {a} {b}", f"700 bild {'gm_golv' if o == 'golv' else o + '_0.5_0'}"]
    for o in OMTAG:
        L += [f"300 stall T1 205 {K.gref(K.prel(K.OBJ[o]), K.SRC)}", "2800 kam T1 %s %s" % vy(o), f"700 bild gm_{o}"]
    K.PLATS_PARK, K.plan_park = P, lambda: L
    K.bygg("park")
    return K.spel(rensa=False)


def foto3():
    """Näcken efter att stenen vänts rätt: båda listbilderna och närbilder från fyra håll."""
    torr()
    if not K.imp(("Nacken",), [K.SRC / K.A / f"Data/SO_Miljo_Nack{t}.tif" for t in ("Brons_BCR", "Brons_NMO", "Berg_BCR", "Berg_NMO")]):
        return False
    P = ["T1 restorgsten 300 0"]
    L = ["12000 ut", "1500 tid 14.5", "3000 vader Clear"]
    for o in ("nack", "dammnack"):
        L += [f"300 stall T1 205 {K.gref(K.prel(K.OBJ[o]), K.SRC)}", "4500 kam T1 %s %s" % vy(o), f"700 bild gm_{o}"]
        h = 0 if o == "nack" else .33
        for i, (x, z) in enumerate(((1.3, 1.6), (-1.6, 1.0), (-1.0, -1.8), (1.8, -.6))):
            L += [f"2500 kam T1 {x} {1.1 + h} {z} 0 {.45 + h} 0", f"500 bild nara_{o}_{i}"]
    K.PLATS_PARK, K.plan_park = P, lambda: L
    K.bygg("park")
    return K.spel(rensa=False) and listbilder()


def nat():
    """Server och två spelare, den ena ansluter sent."""
    torr()
    return K.nat()


def kyrk():
    satt("kyrk")
    K.bygg("park")
    return K.spel(rensa=False)


def listbilder():
    """Bygger .edds i provaddonet av de granskade fotona."""
    sk = {**I.SKOTT, "SO_Midsommarstang": "gm_stang"}
    I.bilder(sk)
    return I.bygg_bilder(sk)


def lagg():
    if not listbilder():
        return False
    for f in (K.MOD / K.A / "Data").glob("SO_*.emat.meta"):                      # metafiler från gamla vindprov: deras material finns inte
        if re.fullmatch(r"SO_([GST]\d+|Lag)\.emat\.meta", f.name) and not f.with_suffix("").exists():
            shutil.move(f, kopia() / f.name)
            print("flyttad ut", f.name)
    return I.dampa() and I.installera()


def mod():
    satt(True)
    return K.prov_mod("park", False, False)


def mod2():
    """Ur modden: det som inte fick plats i mod, alltså platserna, stenläggningen och fontänens ljud."""
    for r in I.CONF.read_text(encoding="utf-8").splitlines():
        if (m := re.search(r'"(\{\w+\}\S+/E_(SO_\w+)\.et)"', r)):
            K.EGNA[m[2]] = m[1]
    torr()
    PL = {"restorgsten": ("300 0", "22 17 -74", "0 0 -14"), "golv": ("300 0", "24 22 -84", "0 0 -14"), "restorg": ("400 0", "22 17 -74", "0 0 -14"), "torglilla": ("0.6 205", ".9 2.8 10.5", "0 .8 0"), "torg": ("0.6 205", "1.5 4.5 17", "0 1 0"), "torgstor": ("0.6 205", "2 6 23", "0 1 0"), "domring": ("0.5 205", "2.5 3.2 10.5", "0 .3 0")}
    P = [f"T{i} {o} {v[0]}" for i, (o, v) in enumerate(PL.items())] + ["F0 font 0.5 205"]
    L = ["12000 ut", "1500 tid 14.5"]
    for i, (o, (_, a, b)) in enumerate(PL.items()):
        L += ([] if o in ("golv", "domring") else [f"300 delar T{i}"]) + [f"4500 kam T{i} {a} {b}", f"700 bild mod_{o}"]
    L += ["6000 kam F0 1.2 1.2 1.6 0 .5 0", "300 bild modljud_fore", "200 flytta F0 40 0 0", "6000 mark F0 -40 1.3 1.6 -40 .3 0", "300 bild modljud_gamla", "5000 mark F0 1.2 1.3 1.6 1.2 .3 0", "300 bild modljud_nya", "300 riv F0",
          "4500 tid 22.5", "3500 kam T0 3 1.7 -46 0 3 -20", "700 bild mod_restorgsten_natt"]
    K.PLATS_PARK, K.plan_park = P, lambda: L
    return K.prov_mod("park", False, False)


KOPIA = []


def kopia():
    if not KOPIA:
        KOPIA.append(K.TMP / ("fore_mod_" + time.strftime("%m%d_%H%M")))
        KOPIA[0].mkdir()
    return KOPIA[0]


def slot(steg):
    K.vanta_tur("etapp 2: " + ", ".join(steg) + (" (skriver i mod)" if "in" in steg else " (eget provaddon, ror inte mod)"), 30 if "prov" in steg else 35 if "nat" in steg and len(steg) > 2 else 4 if steg[0].startswith("foto") or steg == ["mod2"] else 10)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with I.wb.WorkbenchLock(K.WBQ / "wb.lock", K.SESSION):
            for f in (I.CONF, K.dampa.MINNE, K.ROOT / "tools/gm/matt.txt"):
                shutil.copy2(f, kopia() / f.name)
            for s in steg:
                ok = {"import": imp, "prov": prov, "kyrk": kyrk, "in": lagg, "mod": mod, "mod2": mod2, "nat": nat, "ljus": ljus, "ljus2": ljus2, "foto": foto, "foto2": foto2, "foto3": foto3, "klocka": klocka, "torg": torg, "byimport": byimp, "by": byprov, "resimport": resimp, "res": resprov}[s]()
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
    raise SystemExit(slot(STEG[1].split(",")) if STEG[0] == "slot" else not torr())
