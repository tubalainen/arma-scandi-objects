"""Förhandsbilder av torget: blender -b --python torget_bild.py -- <mapp med SO_*.blend> <prefix> [namn...]"""
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bild
from mil_mat import MAT, BAKAT, GOLV
import slitage
IN, UT, *VAL = sys.argv[sys.argv.index("--") + 1:]
S = os.environ.get("PEL", "")
SCENER = {                                                                   # namn: ([(modell, x)], kamera, mål, lins, lod)
    "granit": ([("Fontan_Granit", 0), ("Fontan_Granit_Vatten", 0)], (2.2, 3.4, 1.9), (0, 0, .35), 45, 0),
    "lykta1": ([("Gatlykta_01", -1.2), ("Gatlykta_01_Glas", -1.2), ("Gatlykta_02", 1.0), ("Gatlykta_02_Glas", 1.0)], (1.0, 7.5, 1.9), (0, 0, 1.75), 50, 0),
    "lykta2": ([("Gatlykta_01", 0), ("Gatlykta_01_Glas", 0)], (1.7, 1.2, 2.8), (0, .35, 3.05), 45, 0),
    "soffa": ([("Parksoffa", 0)], (1.6, 2.3, 1.2), (0, 0, .42), 45, 0), "gavel": ([("Parksoffa", 0)], (2.6, .5, .75), (0, 0, .42), 60, 0),
    "urna": ([("Blomurna", -.95), ("Blomurna_Pense", -.95), ("Blomurna", 0), ("Blomurna_Pelargon", 0), ("Blomurna", .95), ("Blomurna_Ljung", .95)], (0, 3.6, 1.5), (0, 0, .58), 48, 0),
    "nara": ([("Blomurna", 0), ("Blomurna_Pense", 0)], (.5, 1.1, 1.45), (0, 0, .82), 50, 0),
    "kattingen": ([("Pollare_Kedja", -2), ("Pollare_Kedja", 0), ("Pollare", 2)], (.9, 3.4, 1.35), (0, 0, .42), 42, 0),
    "ljungen": ([("Blomurna", 0), ("Blomurna_Ljung", 0)], (.5, 1.1, 1.45), (0, 0, .85), 50, 0), "pelargonen": ([("Blomurna", 0), ("Blomurna_Pelargon", 0)], (.5, 1.1, 1.45), (0, 0, .85), 50, 0),
    "lod2": ([("Gatlykta_02", -1.6), ("Gatlykta_02_Glas", -1.6), ("Parksoffa", .2), ("Blomurna", 1.7), ("Blomurna_Pelargon", 1.7)], (.8, 6, 1.9), (0, 0, 1.3), 40, 2)}
RB = lambda f, t, x, *r: [(f"Rabatt_{f}", x, *r), (f"Rabatt_{f}_{t}", x, *r)]
SCENER.update({                                                              # park.py: (modell, x[, z, vridning])
    "runor": ([("Runsten_01", 1.5), ("Runsten_02", 0), ("Runsten_03", -1.5)], (0, 5.6, 1.5), (0, 0, 1.0), 45, 0), "runa": ([("Runsten_01", 0)], (.9, 2.3, 1.5), (0, 0, 1.15), 45, 0), "runbak": ([("Runsten_02", 0)], (1.6, -2.6, 1.6), (0, 0, .8), 45, 0),
    "stang": ([("Midsommarstang", 2.2), ("Midsommarstang_Kal", -2.2)], (0, 15, 1.8), (0, 0, 4.6), 45, 0), "krans": ([("Midsommarstang", 0)], (1.8, 3.4, 6.2), (.7, 0, 6.75), 45, 0), "kalkrans": ([("Midsommarstang_Kal", 0)], (1.8, 3.4, 6.2), (.7, 0, 6.75), 45, 0),
    "gard": ([("Gardesgard_Rak", 4), ("Gardesgard_Rak", 2), ("Gardesgard_Horn", -1, 0, 0), ("Gardesgard_Rak", 0 + 6)] if 0 else [("Gardesgard_Rak", -4), ("Gardesgard_Rak", -2), ("Gardesgard_Horn", 0), ("Gardesgard_Rak", 0, 2, 270)], (-2.6, 5.2, 1.8), (-1.3, .3, .6), 40, 0),
    "gardnara": ([("Gardesgard_Rak", -1), ("Gardesgard_Rak", 1)], (.5, 2.2, 1.2), (0, 0, .65), 45, 0), "grind": ([("Gardesgard_Rak", -2.4), ("Gardesgard_Grind", 0), ("Gardesgard_Grindblad", -1.21), ("Gardesgard_Rak", 2.4)], (.6, 4.6, 1.5), (0, 0, .6), 42, 0),
    "var": (RB("Rund", "Var", 0), (1.2, 2.7, 1.7), (0, 0, .15), 42, 0), "sommar": (RB("Rund", "Sommar", 0), (1.2, 2.7, 1.7), (0, 0, .15), 42, 0), "host": (RB("Rund", "Host", 0), (1.2, 2.7, 1.7), (0, 0, .15), 42, 0),
    "rader": (RB("Ande", "Sommar", -3.0, 0, 180) + RB("Rak", "Sommar", -2.0) + RB("Rak", "Sommar", 0) + RB("Horn", "Sommar", 1.9) + RB("Ande", "Sommar", 1.9, .9, 270), (-.4, 4.2, 2.6), (-.4, 0, .1), 38, 0),
    "stangnara": ([("Midsommarstang", 0)], (.5, 2.0, 1.7), (0, 0, 1.6), 45, 0), "stangfot": ([("Midsommarstang", 0)], (.7, 1.5, 1.1), (0, 0, .25), 45, 0), "stang30": ([("Midsommarstang", 0)], (4, 30, 1.7), (0, 0, 4.4), 90, 1),
    **{f"{k}2m": (RB("Rund", t, 0), (.6, 1.9, 1.35), (0, .5, .22), 40, 0) for k, t in (("var", "Var"), ("som", "Sommar"), ("hos", "Host"))}, **{f"rak{k}": (RB("Rak", t, 0) + RB("Rak", t, 2), (.6, 2.0, 1.4), (.4, 0, .15), 38, 0) for k, t in (("var", "Var"), ("som", "Sommar"), ("hos", "Host"))},
    "parklod": (RB("Rund", "Var", -2) + [("Gardesgard_Rak", .3), ("Runsten_01", 2.2)], (.3, 7, 1.7), (0, 0, .7), 45, 2)})
SCENER.update({"svard": ([("Svardsbryterskan", 1.4), ("Svardsbryterskan_Hog", -1.4)], (1.0, 9.0, 1.8), (0, 0, 1.8), 42, 0), "svardnara": ([("Svardsbryterskan", 0)], (1.1, 2.1, 1.9), (0, 0, 1.55), 50, 0), "svardskylt": ([("Svardsbryterskan", 0)], (.25, 2.3, .8), (0, 0, .3), 60, 0), "svardhogskylt": ([("Svardsbryterskan_Hog", 0)], (.4, 3.2, 1.6), (0, 0, 1.2), 50, 0),
               "svardlod1": ([("Svardsbryterskan", 1.4), ("Svardsbryterskan_Hog", -1.4)], (1.0, 9.0, 1.8), (0, 0, 1.8), 42, 1), "svardlod2": ([("Svardsbryterskan", 1.4), ("Svardsbryterskan_Hog", -1.4)], (1.0, 9.0, 1.8), (0, 0, 1.8), 42, 2)})
GG = lambda n, *r: ("Gardesgard_" + n, *r)
SCENER.update({"ga_v": ([GG("Ande_V", 0), GG("Rak", -2)], (1.9, 1.9, 1.25), (.75, 0, .6), 40, 0), "ga_h": ([GG("Ande_H", 0), GG("Rak", 2)], (-1.9, 1.9, 1.25), (-.75, 0, .6), 40, 0), "ga_kort": ([GG("Kort", 0)], (.9, 4.2, 1.5), (0, 0, .6), 45, 0),
               "ga_rad": ([GG("Ande_V", 4), GG("Rak", 2), GG("Rak", 0), GG("Rak", -2), GG("Ande_H", -4)], (0, 13.5, 1.7), (0, 0, .6), 42, 0), "ga_snitt": ([GG("Ande_V", 0)], (1.75, .35, .95), (.95, 0, .72), 45, 0), "ga_lod2": ([GG("Kort", 0)], (.9, 4.2, 1.5), (0, 0, .6), 45, 2),
               "ga_grind": ([GG("Ande_V", -2.4), GG("Grind", 0), GG("Grindblad", -1.21), GG("Ande_H", 2.4)], (.6, 6, 1.5), (0, 0, .6), 42, 0)})
DM = [("Damm", 0), ("Damm_Vatten", 0), ("Damm_Vaxter", 0)]
SCENER.update({"pav": ([("Musikpaviljong", 0)], (4.5, 10.5, 1.9), (0, 0, 2.7), 36, 0), "pavnara": ([("Musikpaviljong", 0)], (2.3, 6.2, 2.2), (.2, 0, 2.2), 32, 0), "pavinne": ([("Musikpaviljong", 0)], (0, 2.2, 2.3), (-.6, -4, 2.6), 24, 0), "pavlod2": ([("Musikpaviljong", 0)], (4.5, 10.5, 1.9), (0, 0, 2.7), 36, 2),
               "damm": (DM, (1.4, 5.2, 2.2), (0, 0, .3), 36, 0), "dammnara": (DM, (-1.6, 2.2, 1.5), (-1.0, -.2, .45), 35, 0), "ros": (DM, (1.4, 1.9, 1.0), (1.2, .5, .36), 50, 0), "dammlod2": (DM, (1.4, 5.2, 2.2), (0, 0, .3), 36, 2),
               "bro": ([("Trabro", 0)], (2.6, 6.2, 1.8), (0, 0, .7), 38, 0), "broga": ([("Trabro", 0)], (4.6, .5, 1.8), (0, 0, .8), 34, 0), "bronara": ([("Trabro", 0)], (1.4, 2.6, 1.6), (.9, .8, .9), 36, 0),
               "hack": ([("Hack_Rak", -4), ("Hack_Rak", -2), ("Hack_Port", .27), ("Hack_Rak", 2.54), ("Hack_Rak", 4.54)], (1.5, 7.5, 1.8), (0, 0, 1.1), 34, 0), "hacknara": ([("Hack_Rak", 0), ("Hack_Rak", 2)], (.6, 2.4, 1.6), (.3, 0, .75), 38, 0), "hackhorn": ([("Hack_Horn", 0), ("Hack_Rak", -2)], (-2.6, 3.6, 2.1), (-.5, .2, .6), 36, 0),
               "hacklod1": ([("Hack_Rak", -2), ("Hack_Port", .27), ("Hack_Rak", 2.54)], (1.5, 12, 1.7), (0, 0, 1.1), 60, 1), "hacklod2": ([("Hack_Rak", -2), ("Hack_Port", .27), ("Hack_Rak", 2.54)], (1.5, 25, 1.7), (0, 0, 1.1), 110, 2)})
SCENER.update({"grav": ([(f"Gravsten_0{i}", 3.2 - 1.45 * (i - 1)) for i in (1, 2, 3)] + [(f"Gravsten_0{i}", 3.2 - 1.45 * (i - 1)) for i in (4, 5, 6)], (-.4, 5.2, 1.7), (-.4, 0, .5), 28, 0), "gravnara": ([("Gravsten_01", .75), ("Gravsten_02", -.75)], (.1, 2.6, 1.3), (0, 0, .6), 34, 0),
               "gravnara2": ([("Gravsten_04", 1.0), ("Gravsten_05", 0), ("Gravsten_06", -1.0)], (0, 2.6, 1.3), (0, 0, .45), 34, 0),
               "mur": ([("Kyrkogardsmur_Rak", 3.35), ("Kyrkogrind", 0), ("Kyrkogrind_Blad", -1.30), ("Kyrkogardsmur_Rak", -3.35)], (1.5, 7.5, 1.8), (0, 0, .8), 34, 0), "murnara": ([("Kyrkogardsmur_Rak", 0)], (.8, 2.9, 1.5), (0, 0, .55), 34, 0), "murhorn": ([("Kyrkogardsmur_Horn", 0)], (-3.2, 3.6, 2.1), (-.3, .3, .5), 34, 0),
               "grindn": ([("Kyrkogrind", 0), ("Kyrkogrind_Blad", -1.30)], (.4, 3.6, 1.4), (-.3, 0, .9), 34, 0), "murlod2": ([("Kyrkogardsmur_Rak", 0)], (.8, 6, 1.6), (0, 0, .55), 60, 2),
               "minne": ([("Minneslund", 0)], (1.2, 5.6, 1.9), (0, 0, .4), 38, 0), "minnenara": ([("Minneslund", 0)], (.7, 2.6, 1.2), (0, -.3, .45), 34, 0),
               "jarn": ([("Jarnkors", 1.8), ("Gravstaket", -.6)], (.8, 5.6, 1.7), (.2, 0, .6), 38, 0), "jarnnara": ([("Jarnkors", 0)], (.4, 2.0, 1.2), (0, 0, .9), 38, 0),
               "post": ([("Vattenpost", .95), ("Kannstall", -.85)], (.5, 4.6, 1.5), (0, 0, .75), 38, 0), "postnara": ([("Vattenpost", 0)], (.9, 2.3, 1.4), (0, .1, .6), 38, 0), "kannor": ([("Kannstall", 0)], (.3, 2.6, 1.3), (0, 0, 1.05), 38, 0)})
SCENER.update({"stand": ([("Torgstand", 0)], (2.1, 5.0, 1.75), (0, 0, 1.2), 36, 0), "standnara": ([("Torgstand", 0)], (.5, 2.0, 1.65), (.1, 0, 1.0), 32, 0), "standkal": ([("Torgstand", 0)], (-.15, 1.35, 1.35), (-.62, .30, .98), 30, 0), "standvag": ([("Torgstand", 0)], (-1.1, -1.5, 1.35), (-.72, -.3, 1.05), 34, 0), "cykellykta": ([("Cykelstall", 0)], (1.5, -.75, 1.05), (.55, .2, .85), 34, 0), "standbak": ([("Torgstand", 0)], (-2.2, -3.9, 1.7), (0, 0, 1.1), 36, 0),
               "standrb": ([("Torgstand_Rod", 1.9), ("Torgstand_Bla", -1.9)], (.6, 6.6, 1.75), (0, 0, 1.15), 34, 0), "standtom": ([("Torgstand_Tomt", 0)], (-2.0, 4.6, 1.7), (0, 0, 1.2), 36, 0), "grundare": ([("Grundlaggaren", 0)], (-2.6, 6.4, 2.0), (0, 0, 1.75), 45, 0), "grundnara": ([("Grundlaggaren", 0)], (-.7, 2.6, 2.6), (0, 0, 2.55), 45, 0), "grundskylt": ([("Grundlaggaren", 0)], (-.2, 1.7, 1.3), (0, 0, .95), 60, 0), "grundlod1": ([("Grundlaggaren", 0)], (-2.6, 6.4, 2.0), (0, 0, 1.75), 45, 1), "grundlod2": ([("Grundlaggaren", 0)], (-2.6, 6.4, 2.0), (0, 0, 1.75), 45, 2),
               "tant": ([("Torgtanten", 0)], (-1.6, 4.0, 1.4), (0, 0, 1.0), 45, 0), "tantnara": ([("Torgtanten", 0)], (-.3, 1.4, 1.65), (0, .1, 1.6), 45, 0), "tantfall": ([("Torgtanten", 0)], (-.6, 2.0, .9), (0, 0, .7), 45, 0), "tantskylt": ([("Torgtanten", 0)], (-.2, 1.5, .6), (0, 0, .2), 60, 0), "tantkasse": ([("Torgtanten", 0)], (.9, 2.0, 1.2), (.2, 0, .9), 45, 0), "tantlod1": ([("Torgtanten", 0)], (-1.6, 4.0, 1.4), (0, 0, 1.0), 45, 1), "tantlod2": ([("Torgtanten", 0)], (-1.6, 4.0, 1.4), (0, 0, 1.0), 45, 2),
               "standlod": ([("Torgstand", 1.7), ("Torgstand", -1.7)], (.8, 9, 1.7), (0, 0, 1.2), 45, 2),
               "klocka": ([("Torgklocka", 0), ("Torgklocka_Visare", 0)], (1.6, 6.2, 1.7), (0, 0, 2.05), 40, 0), "klocknara": ([("Torgklocka", 0), ("Torgklocka_Visare", 0)], (.7, 2.3, 2.9), (0, 0, 3.35), 42, 0), "klockfot": ([("Torgklocka", 0)], (.7, 1.9, 1.1), (0, 0, .45), 42, 0),
               "cykel": ([("Cykelstall", 0)], (2.4, 4.0, 1.7), (0, .35, .5), 38, 0), "cykelnara": ([("Cykelstall", 0)], (2.5, 1.7, 1.2), (.9, .6, .6), 40, 0), "cykeltom": ([("Cykelstall_Tomt", 0)], (1.6, 2.8, 1.5), (0, 0, .25), 40, 0)})
DS = [(f"Domarsten_0{1 + i % 3}", 3.2 * math.sin(2 * math.pi * i / 9), 3.2 * math.cos(2 * math.pi * i / 9), 40 * i) for i in range(9)]
SCENER.update({"baut": ([("Bautasten_01", .9), ("Bautasten_02", -.9)], (.8, 6, 1.7), (0, 0, 1.1), 40, 0), "dom": (DS, (2.5, 9.5, 2.0), (0, 0, .4), 36, 0), "domnara": ([("Domarsten_01", 1.3), ("Domarsten_02", 0), ("Domarsten_03", -1.3)], (.2, 3.6, 1.5), (0, 0, .5), 38, 0),
               "mil": ([("Milsten", 0)], (.9, 3.4, 1.5), (0, 0, .65), 42, 0), "milnara": ([("Milsten", 0)], (.2, 1.4, 1.2), (0, 0, .95), 42, 0),
               "bord": ([("Langbord", 0)], (2.6, 5.0, 1.9), (0, 0, .55), 36, 0), "bordnara": ([("Langbord", 0)], (-1.0, 1.7, 1.45), (-.9, 0, .8), 36, 0), "bordlod": ([("Langbord", 0)], (2.6, 9.0, 1.9), (0, 0, .55), 60, 1),
               "brunn": ([("Brunn", 0)], (1.6, 3.9, 1.7), (0, .1, .75), 42, 0), "brunnara": ([("Brunn", 0)], (1.0, 1.9, 1.6), (0, 0, .95), 38, 0)})
SCENER.update({"skydd": ([("Vindskydd", 0), ("Eldstad", 0, 3.4, 0)], (3.2, 9.0, 1.9), (0, .8, 1.0), 38, 0), "skyddsida": ([("Vindskydd", 0)], (5.6, 2.6, 2.6), (0, 0, 1.1), 38, 0), "eld": ([("Eldstad", 0)], (.9, 2.6, 1.5), (0, 0, .15), 40, 0),
               "brygga": ([("Badbrygga", 0)], (3.6, 9.0, 1.9), (0, 0, .3), 38, 0), "stege": ([("Badbrygga", 0)], (1.6, 6.4, 1.7), (0, 3.6, .6), 38, 0), "ankare": ([("Ankare", 0)], (1.5, 4.0, 1.5), (0, 0, .95), 42, 0),
               "natst": ([("Natstall", 0)], (2.2, 5.4, 1.6), (0, 0, .95), 38, 0), "natnara": ([("Natstall", 0)], (-.6, 1.9, 1.4), (-1.0, 0, 1.1), 38, 0), "bersa": ([("Syrenbersa", 0)], (2.6, 9.0, 1.8), (0, 0, 1.1), 38, 0), "bersain": ([("Syrenbersa", 0)], (.25, 4.0, 1.65), (0, 0, .75), 28, 0)})
SCENER.update({n.lower(): ([(n, 0)], (.8, d, 1.6), (0, 0, h), 40, 0) for n, d, h in (("Bautasten_01", 5.4, 1.1), ("Bautasten_02", 4.4, .8), ("Domarsten_01", 3.2, .45), ("Domarsten_02", 3.2, .45), ("Domarsten_03", 3.2, .45))})
SCENER.update({"stralk": ([("Stralkastare", 0), ("Stralkastare_Glas", 0)], (.35, .55, .42), (0, 0, .10), 40, 0)})
LI = [("Lind_Klippt_01", 6.2), ("Lind_Klippt_02", 0), ("Lind_Klippt_03", -6.2)]
SCENER.update({"lind": (LI, (4.5, 13, 1.7), (0, 0, 3.2), 30, 0), "lindunder": (LI, (2.2, 2.6, 1.7), (-1.5, -.3, 3.1), 24, 0), "lindnara": (LI, (.8, 6.5, 1.7), (0, 0, 3.6), 45, 0), "lindlod1": (LI, (4.5, 40, 1.7), (0, 0, 3.2), 90, 1), "lindlod2": (LI, (4.5, 80, 1.7), (0, 0, 3.2), 180, 2)})
SCENER.update({"steg": ([("Residens_Steg", 0)], (3.0, 5.2, 1.7), (0, 0, .1), 34, 0), "stenbank": ([("Stenbank", 0)], (1.3, 2.4, 1.2), (0, 0, .25), 42, 0), "vagbank": ([("Vagbank", 0)], (2.8, 5.2, 1.7), (0, 0, .25), 36, 0), "vagnara": ([("Vagbank", 0)], (1.2, 2.0, 1.2), (.5, 0, .4), 40, 0),
               "kiosk": ([("Torgkiosk", 0)], (3.2, 7.6, 1.7), (0, 0, 1.9), 36, 0), "kioskn": ([("Torgkiosk", 0)], (.8, 3.9, 1.65), (0, 1, 1.5), 34, 0), "kioskbak": ([("Torgkiosk", 0)], (-2.6, -7.0, 1.7), (0, 0, 1.9), 36, 0),
               "resfont": ([("Torgfontan", 0), ("Torgfontan_Vatten", 0)], (3.6, 7.8, 1.9), (0, 0, .3), 34, 0), "resfontn": ([("Torgfontan", 0), ("Torgfontan_Vatten", 0)], (1.4, 2.6, 1.55), (.2, 0, .6), 38, 0)})
ALLT = {"stang": [("Midsommarstang", 0)], "som": RB("Rund", "Sommar", 0), "var": RB("Rund", "Var", 0), "hos": RB("Rund", "Host", 0), "granit": [("Fontan_Granit", 0), ("Fontan_Granit_Vatten", 0)], "lykta": [("Gatlykta_02", 0), ("Gatlykta_Glas", 0)],
        "soffa": [("Parksoffa", 0)], "urna": [("Blomurna", 0), ("Blomurna_Pelargon", 0)], "kedja": [("Pollare_Kedja", -1), ("Pollare", 1)], "gard": [("Gardesgard_Rak", -2), ("Gardesgard_Rak", 0), ("Gardesgard_Rak", 2)], "dala": [("Dalahast", 0)], "run": [("Runsten_02", 0)], "alg": [("Alg_Brons", 0)]}
HOJD = {"stang": (1.6, 4.0, 4.4), "lykta": (1.7, 1.8, 1.8), "dala": (1.6, 1.4, 1.5), "alg": (1.6, 1.3, 1.4), "run": (1.0, .9, 1), "som": (.25, .2, 1), "var": (.25, .2, 1), "hos": (.25, .2, 1), "granit": (.45, .4, 1)}
SCENER.update({f"{k}@{d}": (v, (d * .3, d * .954, 1.7), (0, 0, HOJD.get(k, (.55, .5, 1))[i]), (32, 40, 90)[i], (0, 0, 1)[i]) for k, v in ALLT.items() for i, d in enumerate((2, 8, 30))})      # ögonhöjd 1,7 m
SCENER.update({f"stanglod{l}@{d}": ([("Midsommarstang", 0)], (d * .3, d * .954, 1.7), (0, 0, 4.4), z, l) for l in (0, 1, 2, 3) for d, z in ((30, 90), (60, 180), (100, 300))})
bpy.ops.wm.read_factory_settings(use_empty=True)
bild.scen((int(os.environ.get("STORLEK", 900)),) * 2, 40, .8)
w = bpy.context.scene.world.node_tree                                        # klar dag med riktig himmel, ungefär som spelets ljus klockan 14
sk = w.nodes.new("ShaderNodeTexSky")
sk.sky_type, sk.sun_disc, sk.sun_elevation, sk.sun_rotation = "NISHITA", False, math.radians(42), math.radians(145)
w.links.new(sk.outputs[0], w.nodes["Background"].inputs[0])
w.nodes["Background"].inputs[1].default_value = .22
bpy.context.scene.view_settings.look = "AgX - Medium High Contrast"
bpy.context.scene.view_settings.exposure = 1.0
bpy.context.scene.cycles.transparent_max_bounces = 96                          # standard är 8: täta löv blev kolsvarta i bilden
bpy.data.objects["sol"].rotation_euler = (math.radians(48), 0, math.radians(215))     # solen snett bakom kameran
HIT, MATR = {}, {}
PARK = 0


def tex(n, bcr, a):
    m = bild.material(n, (1, 1, 1), 0, .7)
    t, l = m.node_tree, m.node_tree.links
    p = t.nodes["Principled BSDF"]
    for f, ut in ((bcr, "Base Color"), (a, "Alpha")):
        if not f:
            continue
        i = t.nodes.new("ShaderNodeTexImage")
        i.image = bpy.data.images.load(f)
        i.image.alpha_mode = "CHANNEL_PACKED"
        if ut == "Alpha":
            i.image.colorspace_settings.name = "Non-Color"
        l.new(i.outputs[0], p.inputs[ut])
    return m


VX = {"LindLov": ("LindLov", (1.12, .95, 1.05)), "LindInne": ("LindLov", (.52, .48, .46)), "Syren": ("BlomSyren", 1.), "VxSyren": ("lind", (1.0, 1.12, .92)), "VxNat": ("nat", (.50, .47, .37)), "VxAvenTorr": ("avenbok", (1.25, .80, .42)), "VxGras": ("gras", (1.4, 1.5, 1.1)), "VxAvenbok": ("avenbok", (1.05, 1.12, .80)), "VxVass": ("vass", 1.), "Blom4": ("Blom4", .85), "VxBjork": ("bjork3", (.92, 1., .62)), "VxBegonia": ("begonia", .42), "VxTagetes": ("tagetes", .55), "VxPelargon": ("pelargonia", .8), "VxKlover": ("klover", .9), "VxRollika": ("rollika", .8), "VxSedum": ("rollika", (.75, .28, .33)), "VxEchium": ("echium", .5), "VxLjung": ("calluna", .9), "Blom3": ("Blom3", .85), "Blom": ("Blom", .85)}


def vaxt(k):
    """Ungefär spelets lövmaterial: matt, släpper igenom ljus."""
    fil, f = VX[k]
    m = bpy.data.materials.new(k)
    m.use_nodes = True
    t = m.node_tree
    l, ut = t.links, t.nodes["Material Output"]
    t.nodes.remove(t.nodes["Principled BSDF"])
    N = lambda n: t.nodes.new("ShaderNode" + n)
    i = N("TexImage")
    if fil.startswith(("Blom", "Lind")):
        i.image, j = bpy.data.images.load(f"{IN}/Data/SO_Miljo_{fil}_BCR.tif"), N("TexImage")
        i.image.alpha_mode = "CHANNEL_PACKED"
        j.image = bpy.data.images.load(f"{IN}/Data/SO_Miljo_{fil}_A.tif")
        j.image.colorspace_settings.name = "Non-Color"
        alfa = j.outputs[0]
    else:
        i.image = bpy.data.images.load(f"{IN}/../vaxt/{fil}.png")
        i.image.alpha_mode = "CHANNEL_PACKED"
        alfa = i.outputs[1]
    x, d, tr, a, b, g = N("MixRGB"), N("BsdfDiffuse"), N("BsdfTranslucent"), N("AddShader"), N("MixShader"), N("BsdfTransparent")
    x.blend_type, x.inputs[0].default_value, x.inputs[2].default_value = "MULTIPLY", 1, (*(f if isinstance(f, tuple) else (f,) * 3), 1)
    h = N("MixRGB")
    h.blend_type, h.inputs[0].default_value, h.inputs[2].default_value = "MULTIPLY", 1, (.45, .5, .3, 1)
    c = N("Math")
    c.operation, c.inputs[1].default_value = "GREATER_THAN", .4
    l.new(i.outputs[0], x.inputs[1]), l.new(x.outputs[0], d.inputs[0]), l.new(x.outputs[0], h.inputs[1]), l.new(h.outputs[0], tr.inputs[0])
    l.new(d.outputs[0], a.inputs[0]), l.new(tr.outputs[0], a.inputs[1]), l.new(alfa, c.inputs[0]), l.new(c.outputs[0], b.inputs[0]), l.new(g.outputs[0], b.inputs[1]), l.new(a.outputs[0], b.inputs[2]), l.new(b.outputs[0], ut.inputs[0])
    return m


def spelmat(k, stam, farg, ti, ro, me):
    """Spelets egen textur (avkodad till .tmp, bara för bilden) med samma färg, upprepning och strävhet som .emat-filen får."""
    m = bpy.data.materials.new(k)
    m.use_nodes = True
    t = m.node_tree
    l, p, N = t.links, t.nodes["Principled BSDF"], lambda n: t.nodes.new("ShaderNode" + n)
    uv, mp, b, nm = N("TexCoord"), N("Mapping"), N("TexImage"), N("TexImage")
    mp.inputs["Scale"].default_value = (ti, ti, 1)
    l.new(uv.outputs["UV" if k != "mark" else "Object"], mp.inputs[0])
    b.image = bpy.data.images.load(f"{IN}/../spel/{stam.rsplit('/', 1)[1]}_BCR.png")
    b.image.alpha_mode = "CHANNEL_PACKED"
    x = N("MixRGB")
    x.blend_type, x.inputs[0].default_value, x.inputs[2].default_value = "MULTIPLY", 1, (*farg, 1)
    q = N("Math")
    q.operation, q.use_clamp, q.inputs[1].default_value = "MULTIPLY", True, ro
    l.new(mp.outputs[0], b.inputs[0]), l.new(b.outputs[0], x.inputs[1]), l.new(x.outputs[0], p.inputs["Base Color"]), l.new(b.outputs[1], q.inputs[0]), l.new(q.outputs[0], p.inputs["Roughness"])
    if k != "mark":
        nm.image = bpy.data.images.load(f"{IN}/../spel/{stam.rsplit('/', 1)[1]}_NMO.png")
        nm.image.colorspace_settings.name = "Non-Color"
        se, co, no = N("SeparateColor"), N("CombineColor"), N("NormalMap")
        inv = N("Math")
        inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1
        co.inputs[2].default_value = 1
        l.new(mp.outputs[0], nm.inputs[0]), l.new(nm.outputs[0], se.inputs[0]), l.new(se.outputs[0], co.inputs[0]), l.new(se.outputs[1], inv.inputs[1]), l.new(inv.outputs[0], co.inputs[1]), l.new(co.outputs[0], no.inputs[1]), l.new(no.outputs[0], p.inputs["Normal"])
    p.inputs["Metallic"].default_value = me
    ge, iv = N("NewGeometry"), N("Math")                                    # spelet ritar bara framsidan: baksidor ska vara osynliga här också
    iv.operation, iv.inputs[0].default_value = "SUBTRACT", 1
    l.new(ge.outputs["Backfacing"], iv.inputs[1]), l.new(iv.outputs[0], p.inputs["Alpha"])
    return m


def vader(k, m, grupp, typ):
    """Som MatPBRMulti med GlobalMCRMap och MaskMap på UV set 2."""
    t = m.node_tree
    l, p, N = t.links, t.nodes["Principled BSDF"], lambda n: t.nodes.new("ShaderNode" + n)
    u2, mc, ma, se = N("UVMap"), N("TexImage"), N("TexImage"), N("SeparateColor")
    u2.uv_map = "UVMap2"
    for i, x in ((mc, "MCR"), (ma, "MASK")):
        i.image = bpy.data.images.load(f"{IN}/Data/SO_Miljo_{grupp}_{x}.tif")
        i.image.colorspace_settings.name, i.image.alpha_mode = "Non-Color", "CHANNEL_PACKED"
        l.new(u2.outputs[0], i.inputs[0])
    l.new(ma.outputs[0], se.inputs[0])
    ut = p.inputs["Base Color"].links[0].from_socket
    LAG = {"sten": (("Granite_Lichen_DT_01", (1.15, 1.13, 1.0), 2), ("ST_Moss_Green_01", (.34, .42, .27), 2)), "jarn": (("ST_Metal_Rust_01", (.62, .56, .52), 3),), "tra": (("ST_WoodPlain_Rough_01", (.33, .30, .26), 1), ("ST_Moss_Green_01", (.34, .42, .27), 2))}[typ]
    for i, (fil, c, ti) in enumerate(LAG):
        uv, mp, b, x, y = N("UVMap"), N("Mapping"), N("TexImage"), N("MixRGB"), N("MixRGB")
        uv.uv_map, mp.inputs["Scale"].default_value = "UVMap", (ti, ti, 1)
        b.image = bpy.data.images.load(f"{IN}/../spel/{fil}_BCR.png")
        b.image.alpha_mode = "CHANNEL_PACKED"
        x.blend_type, x.inputs[0].default_value, x.inputs[2].default_value = "MULTIPLY", 1, (*c, 1)
        l.new(uv.outputs[0], mp.inputs[0]), l.new(mp.outputs[0], b.inputs[0]), l.new(b.outputs[0], x.inputs[1])
        l.new(se.outputs[i], y.inputs[0]), l.new(ut, y.inputs[1]), l.new(x.outputs[0], y.inputs[2])
        ut = y.outputs[0]
    a, d, ga = N("VectorMath"), N("VectorMath"), N("Gamma")                 # kartan ligger sist, även över lav och mossa, och räknas i sRGB
    ga.inputs[1].default_value = 2.2
    a.operation, d.operation, d.inputs[3].default_value = "MULTIPLY", "SCALE", 2 ** 2.2 * slitage.LJUS(k.split("_")[0])
    l.new(ut, a.inputs[0]), l.new(mc.outputs[0], ga.inputs[0]), l.new(ga.outputs[0], a.inputs[1]), l.new(a.outputs[0], d.inputs[0])
    l.new(d.outputs[0], p.inputs["Base Color"])
    rs = p.inputs["Roughness"].links[0].from_socket
    q = N("Math")
    q.operation, q.use_clamp = "MULTIPLY_ADD", True
    q.inputs[1].default_value = 1
    r0 = N("Math")
    r0.operation, r0.inputs[1].default_value = "SUBTRACT", .5
    l.new(mc.outputs[1], r0.inputs[0]), l.new(rs, q.inputs[0]), l.new(r0.outputs[0], q.inputs[2]), l.new(q.outputs[0], p.inputs["Roughness"])


def matr(k):
    if k in MATR:
        return MATR[k]
    if "_" in k:
        t, g = k.split("_")
        MATR.pop(t, None)
        m = matr(t)
        MATR.pop(t)
        m.name = k
        if not os.environ.get("RENT"):
            vader(k, m, g, "jarn" if t in slitage.JARN else "tra" if t in slitage.TRA else "sten")
        MATR[k] = m
        return m
    if k in VX:
        MATR[k] = vaxt(k)
        return MATR[k]
    if k == "Blom":
        m = tex(k, f"{IN}/Data/SO_Miljo_Blom_BCR.tif", f"{IN}/Data/SO_Miljo_Blom_A.tif")
    elif k == "Blom2":
        m = tex(k, f"{IN}/Data/SO_Miljo_Blom2_BCR.tif", f"{IN}/Data/SO_Miljo_Blom2_A.tif")
    elif k in BAKAT or k in GOLV or k == "Grav" or k.startswith("Lom"):
        m = tex(k, f"{IN}/Data/SO_Miljo_{k}_BCR.tif", None)
        t, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
        i, se, co, no, inv = (t.nodes.new("ShaderNode" + n) for n in ("TexImage", "SeparateColor", "CombineColor", "NormalMap", "Math"))
        i.image = bpy.data.images.load(f"{IN}/Data/SO_Miljo_{k}_NMO.tif")
        i.image.colorspace_settings.name = "Non-Color"
        inv.operation, inv.inputs[0].default_value, co.inputs[2].default_value = "SUBTRACT", 1, 1
        L = t.links.new
        L(i.outputs[0], se.inputs[0]), L(se.outputs[0], co.inputs[0]), L(se.outputs[1], inv.inputs[1]), L(inv.outputs[0], co.inputs[1]), L(co.outputs[0], no.inputs[1]), L(no.outputs[0], p.inputs["Normal"]), L(se.outputs[2], p.inputs["Metallic"])
        L(next(n for n in t.nodes if n.type == "TEX_IMAGE" and n != i).outputs[1], p.inputs["Roughness"])
        if k in GOLV:                                                       # fläckkartan över hela torget
            u2, mc, ga, a, d = (t.nodes.new("ShaderNode" + n) for n in ("UVMap", "TexImage", "Gamma", "VectorMath", "VectorMath"))
            u2.uv_map, mc.image = "UVMap2", bpy.data.images.load(f"{IN}/Data/SO_Miljo_ResTorg_MCR.tif")
            mc.image.colorspace_settings.name, mc.image.alpha_mode = "Non-Color", "CHANNEL_PACKED"
            ga.inputs[1].default_value, a.operation, d.operation, d.inputs[3].default_value = 2.2, "MULTIPLY", "SCALE", 2 ** 2.2
            ut = p.inputs["Base Color"].links[0].from_socket
            L(u2.outputs[0], mc.inputs[0]), L(mc.outputs[0], ga.inputs[0]), L(ga.outputs[0], a.inputs[1]), L(ut, a.inputs[0]), L(a.outputs[0], d.inputs[0]), L(d.outputs[0], p.inputs["Base Color"])
    elif k == "Pelargon":
        m = tex(k, S + "/pel_BCR.png", S + "/pel_A.png")
    elif k == "TorgGlas":
        m = bild.material(k, (.75, .72, .62), 0, .3)
    elif k in MAT:
        m = spelmat(k, *MAT[k])
    else:
        m = bild.material(k, (.55, .65, .68), 0, .04)
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Transmission Weight"].default_value, p.inputs["IOR"].default_value = 1, 1.33
    MATR[k] = m
    return m


def hamta(n, l):
    if (n, l) not in HIT:
        with bpy.data.libraries.load(f"{IN}/{'slit/' if os.path.exists(f'{IN}/slit/SO_{n}.blend') else ''}SO_{n}.blend") as (a, b):
            b.objects = [x for x in a.objects if x == f"{n}_LOD{l}"]
        o = b.objects[0]
        for s in o.material_slots:
            s.material = matr("_".join(s.material.name.split(".")[0].split("_")[2:-1]))
        HIT[n, l] = o
    return HIT[n, l]


gr = bpy.data.meshes.new("mark")
V = [(r * math.cos(a), r * math.sin(a), 0) for r in (.001, 40) for a in (2 * math.pi * i / 64 for i in range(64))]
gr.from_pydata(V, [], [(i, 64 + i, 64 + (i + 1) % 64, (i + 1) % 64) for i in range(64)])
gr.materials.append(spelmat("mark", "x/GrassLawn_01", (1.5, 1.55, 1.3), .35, 1.2, 0))
bpy.context.scene.collection.objects.link(bpy.data.objects.new("mark", gr))
for namn, (saker, fran, mot, lins, lod) in SCENER.items():
    if VAL and namn not in VAL:
        continue
    nya = []
    for n, x, *r in saker:                                                  # x räknas åt spelets håll: framifrån sett ligger +x till vänster
        z, v = r or (0, 0)
        o = hamta(n, lod).copy()
        o.location, o.rotation_euler = (x if not PARK else -x, z if not PARK else -z, 0), (0, 0, math.radians(v))
        o.location.z += .8 if n.startswith("Blomurna_") else 0
        bpy.context.scene.collection.objects.link(o)
        nya.append(o)
    bild.ta(f"{UT}{namn}.png", fran, mot, lins)
    for o in nya:
        bpy.data.objects.remove(o)
print("BILD KLAR")
