r"""Ärende 50: låter kyrkan, moraklockan och ställverket kvar på den gamla platsen när de flyttas i Game Master? (könamn nordic-miljo)

    python tools\miljo\ljud_prov.py bygg    provaddonet i .tmp\miljo\addons_ljud (skriver inte i mod\)
    python tools\miljo\ljud_prov.py slot ljud,server    väntar på sin tur och kör
    python tools\miljo\ljud_prov.py tabell <slotlogg> <niva_HHMM.txt>
Ljuden är för tysta för att mäta. Provet har därför egna kopior av spelets ljudprojekt, med samma händelse och samma typ (Timer, One shot) men starkare."""
import os, re, shutil, statistics, subprocess, sys
import e3_kontroll as V  # noqa: E401
import e3_prov as E
K = E.K
K.SRC = K.TMP / "addons_ljud/SO_MiljoProv"
K.MOD = V.R.KOPIA      # grenens version (e3_kontroll.py bygg), inte den delade mappen
K.PACKAD = K.MOD.parent
UT = K.TMP / "ljud50/ut"
E_ = "PrefabsEditable/Auto/"
# namn: (Game Master-fil, spelets ljudprojekt, händelse, ljudkomponentens id i prefaben, lyssnarens höjd och avstånd)
SAK = {"kyrka": (E_ + "Structures/Cultural/Nordic/E_SO_Kyrka_Landsort.et", "Structures/Cultural/Churches/ChurchSmall_E_01/Structures_ChurchSmall_E_01.acp", "SOUND_WINDOWSHUTTER_MOVEMENT", "627D5123B6B7902E", "3 2 14"),
       "klocka": (E_ + "Props/Nordic/Moraklocka/E_SO_Moraklocka_Bla.et", "Props/Furniture/ClockFloor_01/Props_ClockFloor_01.acp", "SOUND_CLOCK", "6636B9D19713CFBB", ".5 1.6 1"),
       "stallverk": (E_ + "Structures/Houses/Nordic/Nat/E_SO_Stallverk_01.et", "Structures/Infrastructure/Power/TransformerStation_E_01/Structures_TransformerStation_E_01.acp", "SOUND_SPARK", "56FC8B5BC252D66F", "-4 2 -7")}
LANGT = 150
KYRKA = "Prefabs/Structures/Cultural/Nordic/SO_Kyrka_Landsort"


def bygg():
    """PROV[namn] = (resurs, sak, sista steget). Rättningen ur grenen (bar) och två enklare sätt utan skript (off1, off2)."""
    shutil.rmtree(K.SRC.parent, ignore_errors=True)
    amp = "{6AF012E167B3F145}Sounds/_SharedData/Configs/Amplitude/_SharedData/Amplitude_-25LUFS_to_-20LUFS.conf"
    res = lambda rel: re.search(r'Name "([^"]+)"', K.ren(K.MOD / (rel + ".meta")))[1]

    def ny(rel, t, fran):
        r = f"{{{K.gid(rel)}}}{rel}"
        K.skriv(K.SRC / rel, t)
        K.skriv(K.SRC / (rel + ".meta"), re.sub(r'Name "[^"]+"', f'Name "{r}"', K.ren(K.MOD / (fran + ".meta")), count=1))
        return r

    def arv(namn, rel, komp):
        """En egen prefab som ärver en av moddens filer och får komponenterna komp."""
        e = K.ren(K.MOD / rel)
        return ny(f"Prefabs/Prov/SO_{namn}.et", f'{re.match(r"(\w+) ", e)[1]} : "{res(rel)}" {{\n ID "{re.search(r"^ ID .(\w+)", e, re.M)[1]}"\n components {{\n{komp} }}\n}}\n', rel)

    acp = {}
    for n, (_, a, *_) in SAK.items():
        t = K.ren(UT / "Sounds" / a)
        t, x = re.subn(r'"\{\w+\}Sounds/_SharedData/Configs/Amplitude/_SharedData/[^"]+"', f'"{amp}"', t)
        t, y = re.subn(r"^(   Volume )-\d+$", r"\g<1>0", t, count=1, flags=re.M)
        assert x == 2 and y == 1, (n, x, y)
        acp[n] = ny(f"Sounds/Prov/SO_Prov_{n}.acp", t, "Sounds/Nordic/SO_Fontan.acp")
        if n == "kyrka":                                                     # läget tas ur prefaben i stället, som i ställverkets ljudprojekt
            t, z = re.subn(r"^   offset 0 14 8\.7$", '   offsetName "Shutter"', t, flags=re.M)
            assert z == 1
            acp["kyrka2"] = ny("Sounds/Prov/SO_Prov_kyrka2.acp", t, "Sounds/Nordic/SO_Fontan.acp")
    filer = lambda a: f'   Filenames {{\n    "{a}"\n   }}\n'
    e_ = SAK["kyrka"][0]
    ljud = K.ren(K.MOD / (KYRKA + "_Ljud.et"))
    bar = ny("Prefabs/Prov/SO_Kyrka_Ljud.et", re.sub(r'"\{\w+\}Sounds/[^"]+"', f'"{acp["kyrka"]}"', ljud), KYRKA + ".et")
    kid = re.search(r'SO_SoundCarrierComponent "(\{\w+\})"', K.ren(K.MOD / (KYRKA + ".et")))[1]
    barare = f'  SO_SoundCarrierComponent "{kid}" {{\n   m_rCarrier "{bar}"\n  }}\n'
    offs = lambda a: f'  SO_SoundCarrierComponent "{kid}" {{\n   Enabled 0\n   m_rCarrier ""\n  }}\n  StaticSoundComponent "{{{K.gid("off")}}}" {{\n{filer(a)}   Offsets {{\n    BaseStaticSoundOffsetInfo "{{{K.gid("off1")}}}" {{\n     EventName "SOUND_WINDOWSHUTTER_MOVEMENT"\n     "Position Offset Pi" AttachPoint "{{{K.gid("off2")}}}" {{\n      Offset 0 14 8.7\n     }}\n    }}\n   }}\n   Signals 0 0x1\n  }}\n'
    PROV = {"kyrka_bar": (arv("kyrka_bar", e_, barare), "kyrka", "tabort"), "kyrka_grund": (arv("kyrka_grund", KYRKA + ".et", barare), "kyrka", "radera"), "kyrka_riv": (arv("kyrka_riv", e_, barare), "kyrka", "riv"),
            "kyrka_off1": (arv("kyrka_off1", e_, offs(acp["kyrka"])), "kyrka", "tabort"), "kyrka_off2": (arv("kyrka_off2", e_, offs(acp["kyrka2"])), "kyrka", "tabort")}
    for f in ("Gra", "Rod"):
        PROV["klocka_" + f] = (arv("klocka_" + f, SAK["klocka"][0].replace("Bla", f), f'  StaticSoundComponent "{{{SAK["klocka"][3]}}}" {{\n{filer(acp["klocka"])}  }}\n'), "klocka", "tabort")
    x0, z0 = E.HART
    L = ["12000 ut", "1500 tid 12", "3000 vader Clear", "500 vind 0", "6000 plats T1 %d %d" % E.HART, "8000 mark T1 2 1.7 4 0 1 0", f"300 rest tomt {x0} {z0}", f"300 rest tomt_nya {x0 + LANGT} {z0}"]
    for k, (r, n, slut) in PROV.items():
        x, y, z = (float(q) for q in SAK[n][4].split())
        s = 13 if n == "klocka" else 17

        def lyssna(dx, vad):
            L.append(f"300 mark T1 {dx + x} {y} {z} {dx} {y} 0")
            L.append(f"200 fps {k}|{vad}|{s}")
            L.extend([f"1000 tid {12 + i / 60:.5f}" for i in range(s)] if n == "klocka" else [f"{s * 1000} fps vantar"])      # klockan tickar en gång per spelminut
        L += ["300 plats T1 %d %d" % E.HART, f"1500 stall T1 0 {r}"]
        lyssna(0, "fore")
        L.append(f"1500 flytta T1 {LANGT} 0 0")
        L.append(f"300 rest {k}_gamla {x0} {z0}")
        lyssna(-LANGT, "gamla")
        lyssna(0, "nya")
        L.append(f"200 bild ljud_{k}")
        if slut == "radera":                                                 # grundfilen: bort med skript, som stall gör
            L.append(f"1500 stall T1 0 {TOM}")
        else:
            L.append(f"{9000 if slut == 'riv' else 1500} {slut} T1 {k}")
        L.append(f"300 rest {k}_borta {x0 + LANGT} {z0}")
        lyssna(0, "borta")
        if slut == "riv":
            L.append(f"1500 stall T1 0 {TOM}")
    c = (K.HERE / "SO_MiljoProv.c").read_text(encoding="utf-8").replace("@OBJ@", f'"tom {TOM}"').replace("@PLATS@", '"T1 tom 0.6 205"')
    K.skriv(K.SRC / "Scripts/Game/SO_MiljoProv.c", c)
    k = "".join(f"  ENTResourceClass {p}{'' if p == 'PC' else ' : PC'} {{\n  }}\n" for p in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    gm = re.search(r'Parent "([^"]+)"', K.ren(K.ROOT / "mod/SkandinaviskaObjekt/Worlds/SO_Test_GM.ent"))[1]
    K.skriv(K.SRC / "Worlds/SO_Miljo.ent", f'SubScene {{\n Parent "{gm}"\n}}\n')
    K.skriv(K.SRC / "Worlds/SO_Miljo.ent.meta", f'MetaFileClass {{\n Name "{{{K.VARLD}}}Worlds/SO_Miljo.ent"\n Configurations {{\n{k} }}\n}}\n')
    K.skriv(K.SRC / "Worlds/SO_Miljo_Layers/default.layer", "")
    K.skriv(K.SRC / "addon.gproj", f'GameProject {{\n ID "SO_MiljoProv"\n GUID "{K.GUID}"\n TITLE "Miljoprov"\n Dependencies {{\n  "58D0FB3206B6F859"\n  "4011137F1A614505"\n }}\n}}\n')
    K.skriv(K.TMP / "plan.txt", "\n".join(L) + "\n")
    print("byggt", len(PROV), "varianter,", round(sum(int(r.split()[0]) for r in L) / 1000), "s")


TOM = re.search(r'Name "([^"]+)"', K.ren(K.ROOT / "mod/SkandinaviskaObjekt/Prefabs/Props/Nordic/Moraklocka/SO_Moraklocka_Bla.et.meta"))[1]      # något litet och tyst på 20 m håll


def server():
    """Kyrkan på server: packar grenens modd och provaddonet, tre besök med en klient i taget."""
    ut = K.TMP / "packad_mod/SkandinaviskaObjekt"
    shutil.rmtree(ut.parent, ignore_errors=True)
    ut.parent.mkdir(parents=True)
    with K.fonster.ensam():
        r = subprocess.run([K.PY, str(K.KIT / "wb.py"), "pack", str(K.MOD), str(ut), "--session", K.SESSION], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("PACKAD", r.returncode, (r.stdout + r.stderr)[-300:], flush=True)
    if r.returncode:
        return False
    namn = lambda n: re.search(r'Name "([^"]+)"', K.ren(K.SRC / f"Prefabs/Prov/SO_{n}.et.meta"))[1]
    K.skriv(K.SRC / "Scripts/Game/SO_MiljoProv.c", (K.HERE / "SO_LjudServer.c").read_text(encoding="utf-8").replace("@GM@", namn("kyrka_bar")).replace("@GRUND@", namn("kyrka_grund")))
    K.PACKAD, K.BESOK = ut.parent, [("klient1", []), ("klient2", ["-soRiv"]), ("klient3", ["-soEfter"])]
    bra = K.nat()
    bas = sorted((K.TMP / "kor").iterdir())[-1]
    alla = "\n".join(K.wb.console_log(p) for p in bas.iterdir())
    rest = [x for x in re.findall(r"MI (\w+ rivet \S+ delar \d+.*)", alla) if not x.split(" delar ")[1].startswith("0")]
    print("KVAR", rest or 0, flush=True)
    for n, _ in K.BESOK:
        if not (bas / n).exists():
            continue
        N = nivaer(K.TMP / f"niva_mp_{n}.txt")
        F = [(tid(a), b) for a, b in re.findall(r"(\d\d:\d\d:[\d.]+).*MI FAS \w+ (\w+)", K.wb.console_log(bas / n))]
        for (a, f), (b, _) in zip(F, F[1:]):
            v = [y for x, y in N if a + 2 <= x <= b - .5]
            print(f"LJUD {n} {f:9} {b - a:4.0f} s  högst {max(v, default=-1):.3f}, över .05: {sum(y > .05 for y in v)}", flush=True)
    return bra and not rest


tid = lambda x: sum(float(a) * b for a, b in zip(x.split(":"), (3600, 60, 1)))
nivaer = lambda f: [(tid(a), float(b)) for a, b in (r.split() for r in open(f, encoding="utf-8-sig"))]


def tabell(logg, niva):
    N, R = nivaer(niva), {}
    for r in open(logg, encoding="utf-8", errors="replace"):
        if "MI REST" in r:
            print(r[r.index("MI REST") + 3:].strip()[:200])
        if (m := re.search(r"(\d\d:\d\d:[\d.]+).*MI FPS WB (\S+?)\|(\w+)\|(\d+) ", r)) and N[0][0] <= tid(m[1]) <= N[-1][0]:
            v = [y for x, y in N if tid(m[1]) + 1 <= x <= tid(m[1]) + int(m[4])]
            if v:
                R.setdefault(m[2], {})[m[3]] = f"{max(v):.3f} ({sum(y > .03 for y in v)})"
    print(f"{'':18}" + "".join(f"{q:>14}" for q in ("fore", "gamla", "nya", "borta")) + "   högsta nivå (antal mätningar över .03)")
    for k, d in R.items():
        print(f"{k:18}" + "".join(f"{d.get(q, '-'):>14}" for q in ("fore", "gamla", "nya", "borta")))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1] == "tabell":
        tabell(*sys.argv[2:4])
    elif sys.argv[1] == "bygg":
        bygg()
    else:
        E.TEXT = "kyrkans ljud vid flytt (#50), efter slappet: en start i Workbench, sedan server utan fonster med en klient i taget, skriver inte i mod: "
        E.STEG.update(ljud=lambda: K.spel(rensa=False), server=server)
        raise SystemExit(E.slot(sys.argv[2].split(","), int(os.environ.get("MIN", 25))))
