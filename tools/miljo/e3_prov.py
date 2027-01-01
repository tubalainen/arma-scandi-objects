r"""Etapp 3 (ärende 17): prov i ett eget litet addon med bara de åtta nya objekten (könamn nordic-miljo). Rör aldrig mod\, som bara läses.

    python tools\miljo\e3_prov.py torr                 bygger provaddonet i .tmp\miljo\addons3 (ingen Workbench)
    python tools\miljo\e3_prov.py slot import,spel     väntar på turen i kön och kör stegen under ett lås
Steg: import, spel (utsättning, bilder dag och natt, vind, eld, flytt, rivning), fps (30 ljus), nat (server utan fönster och en klient i taget), foto (listbilder).
Addonet hänger bara på grundspelet: de två material som lånas från etapp 2 kopieras in, så att moddens version inte spelar någon roll."""
import json, os, re, shutil, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_miljo as K  # noqa: E402
import e3_texter as X  # noqa: E402
import gen_e3 as E  # noqa: E402
A, P, PP = K.A, "Prefabs/Structures/Cultural/Nordic/Miljo", "Prefabs/Props/Nordic/Miljo"
K.IN, K.SRC = K.TMP / "in3", K.TMP / "addons3/SO_MiljoProv"
LAN = ("VxGras", "VxGrasMark", "TorgJarn")                                                # material från etapp 2
KORT = {"vardeld": "Vardkas_Brinner", "kraft": "Kraftlyktor", "jarnt": "Gravlykta_Jarn_Tand", "vard": "Vardkas", "kiosk": "Glasskiosk", "kiosks": "Glasskiosk_Stangd", "kraftl": "Kraftlyktor_Lina", **{f"lykta{i}": f"Kraftlykta_{i}" for i in range(1, 6)},
        "troll": "Skogstroll", "sjo": "Sjojungfru", "minne": "Sjomansminne", "kummel": "Kummel", "jarn": "Gravlykta_Jarn", "rund": "Gravlykta_Rund", "rundt": "Gravlykta_Rund_Tand", "vitt": "Gravljus_Vitt", "vittt": "Gravljus_Vitt_Tand", "rott": "Gravljus_Rott", "rottt": "Gravljus_Rott_Tand"}
# ljusprov: lyktor och gravljus med olika styrka bredvid varandra (papprets EmissiveLV, ljuskällans LV), bara i provet
_LY, _GR = ((-1.5, .5), (-.5, 1), (.5, 1.5), (1.25, 2), (2, 3)), ((-1, 0), (0, .5), (1, 1), (2, 2), (3, 3))
SVEP = {"Kraftlykta_2": ("SgKraftlyktor", _LY), "Kraftlykta_3": ("SgKraftlyktor", _LY), "Gravljus_Vitt_Tand": ("SgGravljusTand", _GR), "Gravljus_Rott_Tand": ("SgGravljusTand", _GR), "Gravlykta_Jarn_Tand": ("SgGravljusTand", _GR)}
sref = lambda n, i: (lambda r: f"{{{K.gid(r)}}}{r}")(f"Prefabs/Prov/SO_Svep_{n}_{i}.et")
rel = lambda n: f"{PP if 'SO_' + n in X.PROPS else P}/SO_{n}.et"
erel = lambda n: "PrefabsEditable/Auto/" + rel(n)[8:].rsplit("/", 1)[0] + f"/E_SO_{n}.et"
# kamera och mål i objektets egna koordinater (framsidan +Z)
VY = {"vard": ("3.0 2.2 9.2", "0 2.2 0"), "kiosk": ("2.6 1.9 5.6", "0 1.45 0"), "kraft": ("1.8 1.7 6.4", "0 1.75 0"), "kraftl": ("1.8 1.7 6.0", "0 2.1 0"), "lykta": (".25 .75 1.25", "0 .42 0"), "troll": ("1.5 1.9 4.6", "0 1.05 0"), "sjo": ("1.3 1.9 5.2", "0 .35 0"),
      "minne": ("1.7 1.7 4.4", "0 .9 0"), "kummel": ("1.5 1.9 5.2", "0 1.1 0"), "jarn": (".28 .46 .80", "0 .16 0"), "rund": (".17 .34 .52", "0 .09 0"), "vitt": (".16 .32 .50", "0 .09 0"), "rott": (".14 .28 .42", "0 .07 0")}
vy = lambda o: VY[max((k for k in VY if o.startswith(k)), key=len)]


def matt(n):
    """Prefabens yttermått ur modellerna: (min, max)."""
    I = {}
    for f in (K.TMP / "e3spel").glob("ut_*.json"):
        I.update(json.loads(f.read_text()))
    n = n.removesuffix("_Tand").removesuffix("_Brinner")
    L = {"Kraftlyktor": [("Kraftlina_Stolpar", 0)], "Kraftlyktor_Lina": [("Kraftlina_Andar", 0), ("Kraftlina", 0)], "Sjojungfru": [("Sjojungfru", 0), ("Sjojungfru_Figur", 0)], "Glasskiosk": [("Glasskiosk", 0), ("Glasskiosk_Oppen", 0)], "Glasskiosk_Stangd": [("Glasskiosk", 0), ("Glasskiosk_Stangd", 0)],
         **{f"Kraftlykta_{i}": [(f"Kraftlykta_{i}", .6)] for i in range(1, 6)}}.get(n, [(n, 0)])
    b = [[v + (h if i in (1, 4) else 0) for i, v in enumerate(I[m]["bounds"])] for m, h in L]
    return [min(x[i] for x in b) for i in range(3)], [max(x[i + 3] for x in b) for i in range(3)]


def gproj(_=True):
    K.skriv(K.SRC / "addon.gproj", f'GameProject {{\n ID "SO_MiljoProv"\n GUID "{K.GUID}"\n TITLE "Miljoprov"\n Dependencies {{\n  "58D0FB3206B6F859"\n }}\n}}\n')


K.gproj = gproj


def bygg(plan, plats, mp=False):
    for d in ("Prefabs", "PrefabsEditable", "Scripts", "Worlds"):
        shutil.rmtree(K.SRC / d, ignore_errors=True)
    mat = lambda f: set(re.findall(r'AssignedMaterial "([^"]+)"', K.ren(f)))
    ny = []
    for f in K.IN.rglob("*"):
        if not f.is_file():
            continue
        m, b = K.SRC / f.relative_to(K.IN), f.read_bytes()
        if f.name.endswith(".xob.meta") and m.exists() and mat(m) != mat(f):
            m.unlink(), m.with_suffix("").unlink(missing_ok=True)
        if f.name.endswith(".edds.meta") and m.exists():
            K.ratt_id(m, b.decode("utf-8-sig"))
        if m.exists() and (f.name.endswith((".xob.meta", ".edds.meta")) or m.stat().st_size == len(b) and m.read_bytes() == b):
            continue
        m.parent.mkdir(parents=True, exist_ok=True)
        m.write_bytes(b)
        if f.suffix in (".fbx", ".tif"):                                    # ändrad källa: den gamla byggda filen får inte se färdig ut
            m.with_suffix(".xob" if f.suffix == ".fbx" else ".edds").unlink(missing_ok=True)
            ny.append(f.name)
    for n in LAN:
        rad = [f"{A}/Data/SO_Miljo_{n}.emat"]
        for r in rad:
            for q in (r, r + ".meta"):
                (K.SRC / q).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(K.MOD / q, K.SRC / q)
            rad += [p for _, p in re.findall(r'"\{(\w+)\}([^"]+)"', K.ren(K.MOD / r)) if "/Nordic/" in p and r.endswith(".emat")]
    g = K.gor_e
    ur = g.G.data
    if not getattr(bygg, "hook", 0):
        ny_ = lambda r: (K.IN / r).read_bytes() if (K.IN / r).exists() else ur(r)
        ny_.cache_clear = lambda: None
        g.G.data, bygg.hook = ny_, 1
    g.las.cache_clear()
    res = {}
    for k, n in KORT.items():
        if not (K.IN / rel(n)).exists():
            continue
        r, (lo, hi), e = K.gref(rel(n), K.IN), matt(n), erel(n)
        t = g.gor(r, n, "401102", "", lo, hi, 401100)
        assert t.count("{") == t.count("}"), e
        res[k] = f"{{{K.gid(e)}}}{e}"
        K.skriv(K.SRC / e, t)
        K.skriv(K.SRC / (e + ".meta"), K.ren(K.IN / (rel(n) + ".meta")).replace(r, res[k]).replace("EntityPrefabResourceClass", "EntityTemplateResourceClass"))
    plats = [p for p in plats if p.split()[1] in res]
    lista = lambda L: ", ".join(f'"{x}"' for x in L)
    c = (K.HERE / "SO_MiljoProv.c").read_text(encoding="utf-8").replace("@OBJ@", lista(f"{k} {r}" for k, r in res.items())).replace("@PLATS@", lista(plats))
    for a, b in (('MPFLYTTAS = {"font", "dammros", "torgkl", "kgrind", "lykt1", "stand", "restorg", "restorgsten"}', 'MPFLYTTAS = {"vardeld", "kraft", "jarnt"}'),
                 ('IEntity f = HittaKort("font");', 'IEntity f = HittaKort("vardeld");'),
                 ('if (k != "lykt1" && k != "lykt2")', 'if (!k.EndsWith("t") && !k.StartsWith("lykta") && k != "vardeld" && k != "kraft" && k != "kraftl")'),
                 ('{"dammros 2.6 1.6 3.4 0 .1 0", "torgkl .5 3.3 2.2 0 3.45 0", "torgkl -.5 3.3 -2.2 0 3.45 0", "kgrind 1.4 1.8 5.4 0 .9 0", "stand 1.9 1.75 4.6 0 1.2 0", "lykt1 2.5 1.8 6 0 1.7 0"}',
                  '{"vardeld 3 2.2 9.2 0 2.2 0", "kraft 1.8 1.7 6.4 0 1.75 0", "kraft -1.4 2.0 2.2 -1.0 1.9 0", "jarnt .28 .46 .8 0 .16 0", "kiosk 2.6 1.9 5.6 0 1.45 0", "kraftl 1.8 1.7 6 0 2.1 0"}')):
        assert c.count(a) == 1, a
        c = c.replace(a, b)
    K.skriv(K.SRC / "Scripts/Game/SO_MiljoProv.c", c)
    for q in K.SKRIPTEN:
        K.skriv(K.SRC / q, (K.HERE / "skript" / Path(q).name).read_text(encoding="utf-8"))
    svep()
    k = "".join(f"  ENTResourceClass {c}{'' if c == 'PC' else ' : PC'} {{\n  }}\n" for c in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    gm = re.search(r'Parent "([^"]+)"', K.ren(K.MOD / "Worlds/SO_Test_GM.ent"))[1]
    K.skriv(K.SRC / "Worlds/SO_Miljo.ent", f'SubScene {{\n Parent "{gm}"\n}}\n')
    K.skriv(K.SRC / "Worlds/SO_Miljo.ent.meta", f'MetaFileClass {{\n Name "{{{K.VARLD}}}Worlds/SO_Miljo.ent"\n Configurations {{\n{k} }}\n}}\n')
    K.skriv(K.SRC / "Worlds/SO_Miljo_Layers/default.layer", "")
    gproj()
    K.skriv(K.TMP / "plan.txt", "\n".join(plan) + "\n")
    print("provaddon", len(res), "objekt,", len(ny), "nya källor,", len(plan), "steg", round(sum(int(p.split()[0]) for p in plan) / 1000), "s", flush=True)
    return True


def svep():
    """Provprefabs med andra ljusstyrkor: kopior av de riktiga med ett annat material och en annan ljuskälla."""
    for n, (mat, L) in SVEP.items():
        t0, m0 = K.ren(K.IN / rel(n)), K.ren(K.IN / (rel(n) + ".meta"))
        er = f"{A}/Data/SO_Miljo_{mat}.emat"
        e0, em0, gammal = K.ren(K.IN / er), K.ren(K.IN / (er + ".meta")), K.gref(er, K.IN)
        for i, (em, lv) in enumerate(L):
            r = f"{A}/Data/SO_Prov_{mat}_{i}.emat"
            ny = f"{{{K.gid(r)}}}{r}"
            K.skriv(K.SRC / r, re.sub(r"EmissiveLV \S+", f"EmissiveLV {em:g}", e0))
            K.skriv(K.SRC / (r + ".meta"), em0.replace(gammal, ny))
            u = re.sub(r"\n   LV \S+", f"\n   LV {lv:g}", t0)
            if "Tand" in n:
                assert u.count(gammal) == 1
                u = u.replace(gammal, ny)
            else:
                o = re.search(r'     Object "[^"]+SO_Kraftlykta_\d\.xob"\n', u)[0]
                u = u.replace(o, o + f'     Materials {{\n      MaterialAssignClass "{{{K.gid("svep:" + n + str(i))}}}" {{\n       SourceMaterial "{E.g.SLOT[mat]}"\n       AssignedMaterial "{ny}"\n      }}\n     }}\n')
            s = sref(n, i)
            K.skriv(K.SRC / s[18:], u)
            K.skriv(K.SRC / (s[18:] + ".meta"), m0.replace(K.gref(rel(n), K.IN), s))


def platser():
    return [f"{'abcdegh'[i // 9]}{i % 9} {o} {'-1 0' if o == 'sjo' else '0.5 205'}" for i, o in enumerate(KORT)]


def plan_spel():
    PL = platser()
    m = {p.split()[1]: p.split()[0] for p in PL}
    B = lambda n, a, b, namn, t=2800: [f"{t} kam {n} {a} {b}", f"1100 bild {namn}"]
    L = ["12000 ut", "1500 tid 14.5", "3000 vader Clear"]
    for o, n in m.items():
        L += B(n, *vy(o), f"gm_{o}")
    for o, namn, a, b in (("kiosk", "lucka", ".55 1.75 1.9", "0 1.4 0"), ("kiosk", "prislista", "-.75 1.6 1.7", "-.75 1.5 0"), ("kiosk", "bak", "-3 1.9 -4.6", "0 1.3 0"), ("kiosk", "vagg", "2.4 1.2 .9", "1.0 .8 .4"), ("troll", "ansikte", ".3 1.9 1.9", "0 1.65 0"), ("troll", "bak", "-1.6 1.9 -4.2", "0 1.05 0"),
                          ("sjo", "nara", ".6 1.7 2.1", "0 1.2 0"), ("sjo", "sida", "5 1.8 .6", "0 .4 .2"), ("sjo", "bak", "-1 1.8 -4.8", "0 .3 0"), ("minne", "text", ".15 1.5 2.0", "0 1.25 0"), ("minne", "ankare", "-1.4 1.0 2.3", "-.3 .3 .7"), ("kummel", "nara", ".5 1.4 2.4", "0 1.2 0"),
                          ("vard", "nara", ".6 1.5 3.6", "0 1.0 0"), ("vard", "topp", "1.5 3.2 5", "0 3.9 0"), ("kraft", "ansikte", "-.05 2.1 1.1", "-.05 1.95 0"), ("kraft", "stolpe", "2.0 1.5 1.5", "2.6 1.4 0"), ("jarn", "glas", ".12 .30 .42", "0 .16 0")):
        L += B(m[o], a, b, f"{o}_{namn}")
    for o, h in (("kiosk", 1.4), ("troll", 1.0), ("minne", .9), ("kummel", 1.1), ("vard", 2.0), ("kraft", 1.8)):      # bredvid spelets hus, björk och buske
        L += K.grannar(m[o]) + [x for d in (5, 15, 40) for x in (f"3000 kam {m[o]} {d * .3:g} 1.7 {d * .954:g} 0 {h} 0", f"600 bild av_{o}_{d}")]
    for f in (2, 12):
        L += [f"2500 vind {f}", "2500 kam %s -.05 2.1 2.6 -.05 1.95 0" % m["kraft"]] + [f"450 bild vind_{f}_{i}" for i in range(5)] + ["2000 kam %s .25 .75 1.25 0 .42 0" % m["lykta2"]] + [f"450 bild vindlos_{f}_{i}" for i in range(3)]
    L += ["1500 vind 3"]
    e = m["vardeld"]
    for d in (5, 9, 25, 90, 240):                                          # elden: på dagen från flera håll
        L += [f"4000 kam {e} {d * .3:g} {2 if d < 30 else 5} {d * .954:g} 0 2.4 0", f"600 bild eld_dag_{d}"]
    L += [f"3000 kam {e} -7 2 -6 0 2.4 0", "600 bild eld_dag_bak", f"300 lista {e} eld"]
    L += ["6000 tid 22.5"]
    for d in (5, 9, 25, 90, 240):
        L += [f"4000 kam {e} {d * .3:g} {2 if d < 30 else 5} {d * .954:g} 0 2.4 0", f"600 bild eld_natt_{d}"]
    for o in ("kraft", "kraftl", "lykta2", "lykta3", "jarnt", "rundt", "vittt", "rottt", "jarn"):
        L += B(m[o], *vy(o), f"natt_{o}", 3500) + [f"300 lampor nara_{o}"]
    L += B(m["kraft"], "4 1.7 14", "0 1.8 0", "natt_kraft_15") + B(m["jarnt"], ".6 1.6 2.4", "0 .2 0", "natt_jarnt_3") + B(m["jarnt"], "3 1.7 14", "0 .2 0", "natt_jarnt_15")
    n = m["jarnt"]
    for d in (30, 38, 46, 60, 30):                                          # räckvidden 40 m: tänt, släckt och tänt igen
        L += [f"3000 kam {n} 0 1.7 {d} 0 .2 0", f"300 lampor avst_{d}"]
    # ljudet och elden följer med vid en flytt
    L += [f"8000 kam {e} 1.5 1.7 5 0 1.5 0", "300 bild ljud_fore", f"200 flytta {e} 60 0 0", f"8000 mark {e} -60 1.7 5 -60 1.5 0", "300 bild ljud_gamla", f"8000 mark {e} 1.5 1.7 5 0 1.5 0", "300 bild ljud_nya", f"300 flytta {m['kraft']} 0 12 90", f"300 flytta {n} 8 0 45"] + B(m["kraft"], *vy("kraft"), "flytt_kraft") + B(n, *vy("jarnt"), "flytt_jarnt")
    L += ["4000 tid 14.5"] + [f"300 lista {x} ute" for x in m.values()] + ["300 kollision"]
    L += [f"300 gang {m['kiosk']} disk 0 1.2 3 0 1.2 -1", f"300 gang {m['kiosks']} lucka 0 1.6 3 0 1.6 -1", f"300 gang {m['kiosk']} trapp .3 1.1 4 .3 1.1 .6", f"300 gang {m['vard']} in 0 1.0 4 0 1.0 -4", f"300 gang {m['troll']} in 0 1 4 0 1 -4", f"300 gang {m['kummel']} in 0 1 4 0 1 -4", f"300 gang {m['minne']} in 0 1 4 0 1 -4"]
    for o, namn in (("kiosk", "kiosk"), ("vardeld", "vardeld"), ("kraft", "kraft"), ("minne", "minne"), ("kummel", "kummel"), ("troll", "troll"), ("sjo", "sjo"), ("jarnt", "jarnt"), ("lykta2", "lykta2"), ("kraftl", "kraftl"), ("vard", "vard"), ("kiosks", "kiosks")):
        L += ["2500 kam %s %s %s" % (m[o], *vy(o)), f"900 riv {m[o]}", f"5000 bild riv_{namn}_1", f"500 bild riv_{namn}_2", f"300 kvar {m[o]} rivet"]
    L += [f"8000 mark {e} 1.5 1.7 5 0 1.5 0", "300 bild ljud_riven"]
    return L, PL


def spel():
    bygg(*plan_spel())
    return K.spel(rensa=True)


def fps():
    """30 tända gravljus i samma bild, mot 30 släckta och mot ingenting, dag och natt. Också fem lyktlinor och tre eldar."""
    G = lambda n: K.gref(rel(n), K.IN)
    PL = ["f0 jarn 0.6 205", "f1 rott 0.6 205", "f2 vitt 0.6 205", "f3 rund 0.6 205"]
    ut = lambda p, N: [f"60 modell {p} {(i % 6) * 1.1 - 2.75:.2f} {(i // 6) * 1.1 + .8:.2f} {G(N[i % len(N)])}" for i in range(30)]
    LJ = ("Gravlykta_Jarn", "Gravljus_Vitt", "Gravljus_Rott", "Gravlykta_Rund")
    mat_ = lambda namn, p: [f"6000 kam {p} .5 1.7 9.5 0 .3 2"] + [f"700 fps {namn}"] * 8 + [f"500 bild fps_{namn}"]
    L = ["12000 ut", "1500 tid 14.5", "3000 vader Clear"] + ut("f1", LJ) + ut("f2", [n + "_Tand" for n in LJ]) + [f"60 modell f3 {x} {z} {G('Kraftlyktor')}" for x, z in ((0, 1.5), (0, 3), (0, 4.5), (0, 6), (0, 7.5))]
    for t, h in (("dag", None), ("natt", 22.5)):
        L += [f"6000 tid {h}"] if h else []
        for varv in (1, 2):
            L += mat_(f"{t}_inga_{varv}", "f0") + mat_(f"{t}_30slackta_{varv}", "f1") + mat_(f"{t}_30tanda_{varv}", "f2") + mat_(f"{t}_25lyktor_{varv}", "f3")
    bygg(L, PL)
    return K.spel(rensa=False)


HART = (1475, 2885)                                                         # flygfältets betong i sydväst, samma yta som serverprovet


def ljus():
    """Lyktor och gravljus med fem ljusstyrkor bredvid varandra (svagast till vänster), dag och natt, på flygfältets betong."""
    L = ["12000 ut", "1500 tid 14.5", "3000 vader Clear", "500 plats T1 %d %d" % HART]
    for j, o in enumerate(SVEP):
        L += [f"60 modell T1 {(2 - i) * .7:.2f} {3 * j} {sref(o, i)}" for i in range(5)]
    for t, h in (("dag", None), ("natt", 22.5)):
        L += [f"8000 tid {h}"] if h else []
        for j, o in enumerate(SVEP):
            z = 3 * j
            L += [f"5000 mark T1 0 .7 {z + 1.9:g} 0 .2 {z}", f"1100 bild svep_{t}_{o}_nara", f"3500 mark T1 1.2 1.6 {z + 6:g} 0 .3 {z}", f"1100 bild svep_{t}_{o}_6m"]
    bygg(L, ["T1 kiosk 0.6 205"])
    return K.spel(rensa=False)


NARA = {"kiosk": ((-.4, 1.55, 1.7, -.4, 1.3, -.2), (.75, 1.5, 1.75, .3, 1.1, .75), (-.9, 1.5, 1.35, -.2, 1.0, .2), (2.3, 1.2, 2.2, 1.1, 1.0, .9), (.6, .9, 2.6, 0, .25, 1.0)), "kiosks": ((0, 1.5, 2.3, .2, 1.4, .7),),
        "vard": ((.4, 1.2, 3.4, 0, .9, 1.4), (1.7, .7, 2.6, 1.2, .1, 1.5)), "kraft": ((-1.0, 1.9, 1.0, -1.02, 1.85, 0), (1.0, 1.9, 1.0, .95, 1.85, 0), (2.6, 2.2, 1.0, 2.6, 2.3, 0)),
        "troll": ((.3, 1.9, 2.3, 0, 1.7, .4), (.9, .8, 2.1, .2, .5, .6)), "minne": ((.1, 1.5, 1.7, 0, 1.2, 0), (.9, .8, 1.5, .2, .1, .5)), "kummel": ((.3, 1.4, 2.3, 0, 1.2, .7), (.9, .6, 2.1, .3, .2, .9)), "sjo": ((.2, 1.9, 1.7, 0, 1.5, 0), (1.1, 1.0, 1.7, 0, .8, 0)),
        **{f"lykta{i}": ((.25, .45, .95, 0, .3, 0),) for i in range(1, 6)}, **{o: ((.12, .28, .5, 0, .12, 0), (.05, .45, .28, 0, .1, 0)) for o in ("jarn", "jarnt", "rund", "rundt", "vitt", "vittt", "rott", "rottt")}}


def nara():
    """Varje objekt på en till två meters håll i dagsljus, på betongen: är det kantigt, slätt eller plastigt? BARA=kiosk,troll väljer."""
    L = ["12000 ut", "1500 tid 14.5", "3000 vader Clear", "300 plats T1 %d %d" % HART]
    for o in os.environ.get("BARA", ",".join(NARA)).split(","):
        L.append(f"300 stall T1 205 {K.gref(rel(KORT[o]), K.IN)}")
        for i, q in enumerate(NARA[o]):
            L += [("3000" if i else "5000") + " kam T1 " + " ".join(f"{x:g}" for x in q), f"1200 bild n_{o}_{i}"]
    bygg(L, ["T1 kiosk 0.6 205"])
    return K.spel(rensa=False)



ELDLV = (5, 6, 7)


def rattat():
    """Rättningarna 2026-12-31: sjömansminnets framsida, mässingslyktans topp och tre svagare eldsken (9 är för ljust)."""
    ut = lambda i: f"Prefabs/Prov/SO_Eld_{i}.et"
    L = ["12000 ut", "1500 tid 14.5", "3000 vader Clear", "300 plats T1 %d %d" % HART]
    for o in ("minne", "rund", "rundt"):
        L += [f"300 stall T1 205 {K.gref(rel(KORT[o]), K.IN)}", "4500 kam T1 %s %s" % vynara(o), f"1500 bild gm_{o}"]
        if o == "minne":
            L += ["3000 kam T1 .1 1.5 2.4 0 1.25 0", "1500 bild minne_text", "3000 kam T1 1.6 1.4 1.7 0 1.1 0", "1500 bild minne_sida", "3000 kam T1 1.5 1.7 7 0 1 0", "1500 bild minne_7m", "3000 kam T1 3 1.8 16 0 1 0", "1500 bild minne_16m"]
    L += ["8000 tid 22.5"]
    for i in ELDLV:
        L += [f"300 stall T1 205 {{{K.gid(ut(i))}}}{ut(i)}", "9000 kam T1 2.5 1.7 9 0 1.6 0", f"1500 bild eld_{i}_9m", "4000 kam T1 7 1.8 24 0 1.6 0", f"1500 bild eld_{i}_25m"]
    bygg(L, ["T1 kiosk 0.6 205"])
    t, m = K.ren(K.IN / rel("Vardkas_Brinner")), K.ren(K.IN / (rel("Vardkas_Brinner") + ".meta"))
    for i in ELDLV:
        u, n = re.subn(r"\n   LV \S+", f"\n   LV {i}", t)
        assert n == 1
        K.skriv(K.SRC / ut(i), u)
        K.skriv(K.SRC / (ut(i) + ".meta"), m.replace(K.gref(rel("Vardkas_Brinner"), K.IN), f"{{{K.gid(ut(i))}}}{ut(i)}"))
    return K.spel(rensa=False)


ALDRE = ("Damm_Nacken", "Svardsbryterskan_Torg")


def med_hierarchy(t):
    """Ger varje barn som är en egen prefab men saknar components ett Hierarchy, så att det följer med föräldern."""
    n = [0]

    def f(m):
        n[0] += 1
        return f'{m[1]}   components {{\n    Hierarchy "{{{K.gid("hi:" + m[2])}}}" {{\n    }}\n   }}\n'
    t = re.sub(r'(  (?:GenericEntity|StaticModelEntity) : "[^"]+" \{\n   ID "(\w+)"\n)(?!   components)', f, t)
    return t, n[0]


def lana():
    """Lägger etapp 2:s två sammansatta objekt med allt de använder i provaddonet: som de är (_fore) och med Hierarchy (_efter)."""
    ut, ko, sett = {}, [], set()
    for n in ALDRE:
        r = f"Prefabs/Structures/Cultural/Nordic/Miljo/SO_{n}.et"
        t = K.ren(K.MOD / r)
        ny, antal = med_hierarchy(t)
        assert antal, n
        for s, x in (("fore", t), ("efter", ny)):
            q = f"Prefabs/Prov/SO_{n}_{s}.et"
            namn = f"{{{K.gid(q)}}}{q}"
            K.skriv(K.SRC / q, x)
            K.skriv(K.SRC / (q + ".meta"), re.sub(r'Name "[^"]+"', f'Name "{namn}"', K.ren(K.MOD / (r + ".meta")), count=1))
            ut[f"{n}_{s}"] = namn
        ko += re.findall(r'\}([^"{}]+\.\w+)"', t)
    while ko:
        r = ko.pop()
        if r in sett or not (K.MOD / r).is_file():
            continue
        sett.add(r)
        for q in (r, r + ".meta"):
            (K.SRC / q).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(K.MOD / q, K.SRC / q)
        ko += [x.decode() for x in re.findall(rb'\{[0-9A-F]{16}\}([\w/ .-]+\.\w+)', (K.MOD / r).read_bytes())]
    print("lånat från modden:", len(sett), "filer")
    return ut


def kvar():
    """Blir delar kvar i luften när ett sammansatt objekt tas bort? Byter ut det mot en mursten i taget och listar vad som finns inom 5 m."""
    L = ["12000 ut", "1500 tid 14.5", "300 plats T1 %d %d" % HART, f"300 stall T1 205 {K.gref(rel('Gravljus_Vitt'), K.IN)}", "2500 kvar T1 tomt"]
    for n, r in {**{k: K.gref(rel(KORT[k]), K.IN) for k in ("kraft", "kraftl", "kiosk", "sjo", "jarnt", "vardeld")}, **{f"{n}_{s}": f"{{{K.gid(q)}}}{q}" for n in ALDRE for s in ("fore", "efter") for q in [f"Prefabs/Prov/SO_{n}_{s}.et"]}}.items():
        L += [f"300 stall T1 205 {r}", f"3500 kvar T1 med_{n}", f"300 bild k_{n}", f"900 stall T1 205 {K.gref(rel('Gravljus_Vitt'), K.IN)}", f"3000 kvar T1 efter_{n}"]
    bygg(L, ["T1 kiosk 0.6 205"])
    lana()
    return K.spel(rensa=False)


def kvall():
    """Det som lyser, ett i taget på betongen i mörker: på nära håll och på 6 m."""
    L = ["12000 ut", "3000 vader Clear", "300 plats T1 %d %d" % HART, "8000 tid 22.5"]
    for o in ("kraft", "lykta2", "jarnt", "rundt", "vittt", "rottt", "vardeld"):
        stor = o in ("kraft", "vardeld")
        L += [f"300 stall T1 205 {K.gref(rel(KORT[o]), K.IN)}", f"4500 kam T1 {'1.2 1.8 3.4 0 1.7 0' if stor else '.15 .45 .95 0 .2 0'}", f"1500 bild q_{o}_nara", f"3000 kam T1 {'2.5 1.7 9 0 1.6 0' if stor else '.6 1.7 5 0 .2 0'}", f"1500 bild q_{o}_hall"]
    bygg(L, ["T1 kiosk 0.6 205"])
    return K.spel(rensa=False)


NARMARE = {"kiosk": .85, "vard": .85, "kraft": .8, "kraftl": .72, "lykta": .55, "troll": .72, "sjo": .55, "minne": .75, "kummel": .75, "jarn": .6, "rund": .55, "vitt": .6, "rott": .6}


def vynara(o):
    """Listbildens kamera: samma riktning som vy() men så nära att objektet fyller bilden."""
    a, b = ([float(x) for x in q.split()] for q in vy(o))
    f = NARMARE[max((k for k in NARMARE if o.startswith(k)), key=len)]
    return " ".join(f"{q + (p - q) * f:g}" for p, q in zip(a, b)), " ".join(f"{q:g}" for q in b)


def ruta(w, h, topp=.006, hojd=.988):
    """Listbildens ruta i 3D-vyn. Workbenchs fönster har olika storlek från gång till gång, men panelerna runt vyn är lika breda."""
    x0, y0, x1, y1 = 354, 122, w - 461, h - 342
    a, m = hojd * (y1 - y0), (x0 + x1) / 2
    y = y0 + topp * (y1 - y0)
    r = tuple(round(k) for k in (m - a * 2 / 3, y, m + a * 2 / 3, y + a))
    assert r[0] >= x0 and r[2] <= x1, (r, w, h)
    return r


def lista():
    """Listbilderna (400 x 300) ur gm_*.png, med rätt importklass och de GUID som e3_in.py använder. Byggs i Workbench."""
    from PIL import Image
    sys.path.insert(0, str(K.ROOT / "tools/gm"))
    import bildmeta, run_gm as R
    D = K.SRC / R.BILD
    D.mkdir(parents=True, exist_ok=True)
    ark = Image.new("RGB", (6 * 404, 4 * 304), "white")
    for i, (o, n) in enumerate(KORT.items()):
        im = Image.open(K.TMP / f"shots/gm_{o}.png").convert("RGB")
        im = im.crop(ruta(*im.size)).resize((400, 300), Image.LANCZOS)
        f = D / f"SO_{n}.tif"
        im.save(f)
        bildmeta.meta(f, R.BILD, K.gid("BILDSO_" + n))
        f.with_suffix(".edds").unlink(missing_ok=True)
        ark.paste(im, (i % 6 * 404, i // 6 * 304))
    ark.save(K.TMP / "listark.jpg", quality=90)
    if os.environ.get("TORR"):
        return True
    R.KOPIA, R.TMP, R.SESSION = K.SRC, K.TMP / "listb", K.SESSION
    R.TMP.mkdir(exist_ok=True)
    R.imp()
    return not bildmeta.fel(D)


def foto():
    """Listbilder: ett objekt i taget på samma hårda, plana underlag i klart väder; sjöjungfrun i vattnet."""
    PL = ["T1 kiosk 0.6 205", "V1 sjo -1 0"]
    L = ["12000 ut", "1500 tid 14.5", "3000 vader Clear", "3000 kam V1 %s %s" % vynara("sjo"), "1500 bild gm_sjo", "300 plats T1 %d %d" % HART]
    for o, n in KORT.items():
        if o != "sjo":
            L += [f"300 stall T1 205 {K.gref(rel(n), K.IN)}", "4500 kam T1 %s %s" % vynara(o), f"1500 bild gm_{o}"]
    bygg(L, PL)
    return K.spel(rensa=False)


def imp():
    bygg(*plan_spel())
    behov = lambda f, e: not f.with_suffix(e).exists() or f.with_suffix(e).stat().st_mtime < f.stat().st_mtime
    D = K.SRC / A
    mo = [f.stem[3:] for f in sorted(D.glob("SO_*.fbx")) if behov(f, ".xob")]
    tx = [f for f in sorted((D / "Data").glob("*.tif")) if behov(f, ".edds")]
    print("att importera:", len(mo), "modeller,", len(tx), "texturer", flush=True)
    return K.imp(mo, tx) if mo or tx else True


def nat():
    bygg(*plan_spel())
    return K.nat()


STEG = {"import": imp, "spel": spel, "fps": fps, "ljus": ljus, "nara": nara, "rattat": rattat, "kvar": kvar, "kvall": kvall, "foto": foto, "lista": lista, "nat": nat}


TEXT = "miljoobjekt etapp 3 (#17): eget litet addon, skriver inte i mod: "


def slot(steg, minuter):
    import subprocess
    K.vanta_tur(TEXT + "+".join(steg), minuter)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        if "armareforger" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower():
            print("spelet eller Workbench kör redan, avbryter")
            return 3
        with K.wb.WorkbenchLock(K.WBQ / "wb.lock", K.SESSION):
            bra = True
            for s in steg:
                ok = STEG[s]()
                print("STEG", s, "OK" if ok else "FEL", time.strftime("%H:%M:%S"), flush=True)
                bra = bra and ok
                if not ok and s == "import":
                    break
        return 0 if bra else 1
    finally:
        q = K.WBQ / "queue.txt"
        q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != K.SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1] == "slot":
        S = sys.argv[2].split(",")
        assert set(S) <= set(STEG), S
        raise SystemExit(slot(S, int(os.environ.get("MIN", 30))))
    raise SystemExit(not bygg(*plan_spel()))
