r"""Ärende 50: låter kyrkan, moraklockan och ställverket kvar på den gamla platsen när de flyttas i Game Master? (könamn nordic-miljo)

    python tools\miljo\ljud_prov.py bygg    provaddonet i .tmp\miljo\addons_ljud (skriver inte i mod\)
    python tools\miljo\ljud_prov.py slot    väntar på sin tur och kör i Workbench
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
VARIANT = ("nu", "B", "A", "D")
LANGT = 150


def bygg():
    shutil.rmtree(K.SRC.parent, ignore_errors=True)
    amp = "{6AF012E167B3F145}Sounds/_SharedData/Configs/Amplitude/_SharedData/Amplitude_-25LUFS_to_-20LUFS.conf"
    acpmeta = K.ren(K.MOD / "Sounds/Nordic/SO_Fontan.acp.meta")
    res = {}

    def prefab(rel, t, fran):
        r = f"{{{K.gid(rel)}}}{rel}"
        K.skriv(K.SRC / rel, t)
        K.skriv(K.SRC / (rel + ".meta"), re.sub(r'Name "[^"]+"', f'Name "{r}"', K.ren(K.MOD / (fran + ".meta")), count=1))
        return r

    for n, (ef, acp, ev, kid, _) in SAK.items():
        a = f"Sounds/Prov/SO_Prov_{n}.acp"
        t = K.ren(UT / "Sounds" / acp)
        t, x = re.subn(r'"\{\w+\}Sounds/_SharedData/Configs/Amplitude/_SharedData/[^"]+"', f'"{amp}"', t)
        t, y = re.subn(r"^(   Volume )-\d+$", r"\g<1>0", t, count=1, flags=re.M)
        assert x == 2 and y == 1, (n, x, y)
        ar = f"{{{K.gid(a)}}}{a}"
        K.skriv(K.SRC / a, t)
        K.skriv(K.SRC / (a + ".meta"), re.sub(r'Name "[^"]+"', f'Name "{ar}"', acpmeta, count=1))
        e = K.ren(K.MOD / ef)
        klass, eid = re.match(r'(\w+) :', e)[1], re.search(r'^ ID "(\w+)"', e, re.M)[1]
        gm = re.search(r'Name "([^"]+)"', K.ren(K.MOD / (ef + ".meta")))[1]
        egen = re.search(r'   StaticSoundComponent "\{' + kid + r'\}" \{.*?\n  \}\n', K.ren(K.MOD / re.match(r'\w+ : "\{\w+\}([^"]+)"', e)[1]).replace("  StaticSoundComponent", "   StaticSoundComponent"), re.S)
        assert egen, n
        egen = re.sub(r'"\{\w+\}Sounds/[^"]+"', f'"{ar}"', egen[0])
        bar = prefab(f"Prefabs/Prov/SO_Ljud_{n}.et", f'GenericEntity {{\n ID "{K.gid("ent" + n)}"\n components {{\n{egen} }}\n}}\n', ef)
        for v in VARIANT if n != "stallverk" else VARIANT[:2]:
            hog = f'  StaticSoundComponent "{{{kid}}}" {{\n' + ("   Enabled 0\n" if v in "AD" else "") + f'   Filenames {{\n    "{ar}"\n   }}\n  }}\n'
            nytt = {"nu": "", "B": f'  SO_SoundMoveProvComponent "{{{K.gid("b" + n)}}}" {{\n  }}\n',
                    "A": f'  SO_LjudProvAComponent "{{{K.gid("a" + n)}}}" {{\n   m_rSound "{ar}"\n   m_sEvent "{ev}"\n  }}\n',
                    "D": f'  SO_LjudProvDComponent "{{{K.gid("d" + n)}}}" {{\n   m_rPrefab "{bar}"\n  }}\n'}[v]
            res[f"{n}_{v}"] = prefab(f"Prefabs/Prov/SO_{n}_{v}.et", f'{klass} : "{gm}" {{\n ID "{eid}"\n components {{\n{nytt}{hog} }}\n}}\n', ef)
    L = ["12000 ut", "1500 tid 12", "3000 vader Clear", "500 vind 0", "6000 plats T1 %d %d" % E.HART, "8000 mark T1 2 1.7 4 0 1 0"]
    for k, r in res.items():
        n = k.split("_")[0]
        x, y, z = (float(q) for q in SAK[n][4].split())

        def lyssna(dx, vad, s):
            L.append(f"300 mark T1 {dx + x} {y} {z} {dx} {y} 0")
            L.append(f"200 fps {k}|{vad}|{s}")
            if n == "klocka":                                                # klockan tickar en gång per spelminut: ställ fram tiden en minut i taget
                L.extend(f"1000 tid {12 + i / 60:.5f}" for i in range(s))
            else:
                L.append(f"{s * 1000} fps vantar")
        s = 14 if n == "klocka" else 26
        L += ["300 plats T1 %d %d" % E.HART, f"1500 stall T1 0 {r}"]
        lyssna(0, "fore", s)
        L.append(f"1500 flytta T1 {LANGT} 0 0")
        lyssna(-LANGT, "gamla", s)
        lyssna(0, "nya", s)
        L.append("1500 radera T1")
        lyssna(0, "borta", s)
    c = (K.HERE / "SO_MiljoProv.c").read_text(encoding="utf-8").replace("@OBJ@", f'"tom {res["klocka_nu"]}"').replace("@PLATS@", '"T1 tom 0.6 205"')
    K.skriv(K.SRC / "Scripts/Game/SO_MiljoProv.c", c)
    for q in ("SO_LjudProv.c", "SO_SoundMoveProv.c"):
        K.skriv(K.SRC / "Scripts/Game" / q, (K.HERE / q).read_text(encoding="utf-8"))
    k = "".join(f"  ENTResourceClass {p}{'' if p == 'PC' else ' : PC'} {{\n  }}\n" for p in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    gm = re.search(r'Parent "([^"]+)"', K.ren(K.ROOT / "mod/SkandinaviskaObjekt/Worlds/SO_Test_GM.ent"))[1]
    K.skriv(K.SRC / "Worlds/SO_Miljo.ent", f'SubScene {{\n Parent "{gm}"\n}}\n')
    K.skriv(K.SRC / "Worlds/SO_Miljo.ent.meta", f'MetaFileClass {{\n Name "{{{K.VARLD}}}Worlds/SO_Miljo.ent"\n Configurations {{\n{k} }}\n}}\n')
    K.skriv(K.SRC / "Worlds/SO_Miljo_Layers/default.layer", "")
    K.skriv(K.SRC / "addon.gproj", f'GameProject {{\n ID "SO_MiljoProv"\n GUID "{K.GUID}"\n TITLE "Miljoprov"\n Dependencies {{\n  "58D0FB3206B6F859"\n  "4011137F1A614505"\n }}\n}}\n')
    K.skriv(K.TMP / "plan.txt", "\n".join(L) + "\n")
    print("byggt", len(res), "varianter,", round(sum(int(r.split()[0]) for r in L) / 1000), "s")


def tabell(logg, niva):
    t = lambda x: sum(float(a) * b for a, b in zip(x.split(":"), (3600, 60, 1)))
    N = [(t(a), float(b)) for a, b in (r.split() for r in open(niva, encoding="utf-8-sig"))]
    R = {}
    for r in open(logg, encoding="utf-8", errors="replace"):
        if (m := re.search(r"(\d\d:\d\d:[\d.]+).*MI FPS WB (\S+?)\|(\w+)\|(\d+) ", r)) and N[0][0] <= t(m[1]) <= N[-1][0]:
            v = [y for x, y in N if t(m[1]) + 1 <= x <= t(m[1]) + int(m[4])]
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
        E.TEXT = "ljud som foljer med vid flytt (#50), en start i Workbench, skriver inte i mod: "
        E.STEG["ljud"] = lambda: K.spel(rensa=False)
        raise SystemExit(E.slot(["ljud"], int(os.environ.get("MIN", 25))))
