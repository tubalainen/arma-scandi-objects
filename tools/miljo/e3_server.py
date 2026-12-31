r"""Kort serverprov av hela modden som den ligger på grenen: server utan fönster och en klient i taget (könamn nordic-miljo).

    python tools\miljo\e3_server.py bygg <arbetsträd>   modden ur grenens senaste commit (som e3_kontroll.py) och ett litet provaddon ovanpå
    python tools\miljo\e3_server.py slot                väntar på sin tur, packar båda och kör
Besök 1: servern ställer ut allt och flyttar det medan spelaren är inne. Besök 2: spelaren ansluter igen och tar bort allt. Besök 3: spelaren ansluter en sista gång."""
import os, re, shutil, subprocess, sys
import e3_kontroll as V  # noqa: E401
import e3_prov as E
K = E.K
S, C, Q = "PrefabsEditable/Auto/Structures/Cultural/Nordic/Miljo/E_SO_", "PrefabsEditable/Auto/Compositions/Nordic/Miljo/E_SO_", "PrefabsEditable/Auto/Props/Nordic/Miljo/E_SO_"
OBJ = {"nacken": S + "Damm_Nacken", "vardeld": S + "Vardkas_Brinner", "staty": S + "Svardsbryterskan_Torg", "jarnt": Q + "Gravlykta_Jarn_Tand", "restorg": C + "Torg_Residensstaden", "restorgsten": C + "Torg_Residensstaden_Sten"}
BORT = ("nacken", "vardeld", "staty", "jarnt", "restorgsten")                 # tas bort som i Game Master; restorg rivs del för del
K.SRC, K.PACKAD = K.TMP / "addons_server/SO_MiljoProv", K.TMP / "packad_mod"
K.BESOK = [("klient1", []), ("klient2", ["-soRiv"]), ("klient3", ["-soEfter"])]


def bygg(tra):
    V.bygg(tra)
    mod = V.R.KOPIA
    for f in (mod / "Worlds").glob("SO_GMT*"):                               # menyprovets värld hör inte hit
        shutil.rmtree(f) if f.is_dir() else f.unlink()
    shutil.rmtree(K.SRC.parent, ignore_errors=True)
    namn = lambda r: re.search(r'Name "([^"]+)"', K.ren(mod / (r + ".et.meta")))[1]
    c = (K.HERE / "SO_MiljoProv.c").read_text(encoding="utf-8").replace("@OBJ@", ", ".join(f'"{k} {namn(r)}"' for k, r in OBJ.items())).replace("@PLATS@", '"T1 nacken 0.6 205"')
    for a, b in (('MPFLYTTAS = {"font", "dammros", "torgkl", "kgrind", "lykt1", "stand", "restorg", "restorgsten"}', "MPFLYTTAS = {" + ", ".join(f'"{k}"' for k in OBJ) + "}"),
                 ('IEntity f = HittaKort("font");', 'IEntity f = HittaKort("vardeld");'),
                 ('if (k != "lykt1" && k != "lykt2")', 'if (k != "vardeld" && k != "jarnt" && k != "staty")'),
                 ('\t\tif (k.StartsWith("restorg"))\n', '\t\tif (k == "nacken" || k == "staty")		// räkna allt på platsen, även delar som har lossnat\n\t\t\treturn 8;\n\t\tif (k.StartsWith("restorg"))\n'),
                 ('\t\t\t\tListaTorg(sida, nar, i, k);\n', '\t\t\t\tListaTorg(sida, nar, i, k);\n\t\t\t\tIEntity fast = HittaMp(i);\n\t\t\t\tif (!k.StartsWith("restorg"))\n\t\t\t\t\tLista(sida, nar, fast, k + "_fast");\n\t\t\t\tif (fast)\n\t\t\t\t\tSay("PLATS " + sida + " " + nar + " " + k + " z " + (fast.GetOrigin()[2] - MpPlats(i)[2]).ToString(-1, 2));\n'),
                 ('\t\t\tif (k == "restorgsten")', '\t\t\tif (k != "restorg")'),
                 ('\t\t\tMpLista("SERVER", "ute");\n', '\t\t\tif (s_iBesok > 2)		// allt är redan borttaget\n\t\t\t{\n\t\t\t\tMpLista("SERVER", "rivet");\n\t\t\t\tcontinue;\n\t\t\t}\n\t\t\tMpLista("SERVER", "ute");\n'),
                 ('\t\tstring jag = "KLIENT1";\n', '\t\tstring jag = "KLIENT1";\n\t\tif (System.IsCLIParam("soEfter"))		// ansluter när allt redan är borttaget\n\t\t\tjag = "KLIENT3";\n'),
                 ('\t\tif (s_iSteg == 1)\n\t\t{\n\t\t\tMpLista(jag, "ute");', '\t\tif (s_iSteg == 1 && jag == "KLIENT3")\n\t\t{\n\t\t\tMpLista(jag, "rivet");\n\t\t\tSay("shot " + jag + "_efter");\n\t\t\ts_iSteg = 103;\n\t\t\ts_iNasta = nu + 6000;\n\t\t}\n\t\telse if (s_iSteg == 1)\n\t\t{\n\t\t\tMpLista(jag, "ute");'),
                 ('{"dammros 2.6 1.6 3.4 0 .1 0", "torgkl .5 3.3 2.2 0 3.45 0", "torgkl -.5 3.3 -2.2 0 3.45 0", "kgrind 1.4 1.8 5.4 0 .9 0", "stand 1.9 1.75 4.6 0 1.2 0", "lykt1 2.5 1.8 6 0 1.7 0"}',
                  '{"nacken 2.6 2 4.5 0 .8 0", "staty 3 2.4 7.5 0 2 0", "vardeld 3 2.2 9.2 0 2.2 0", "jarnt .28 .46 .8 0 .16 0", "restorg 20 14 70 0 0 0", "restorgsten 20 14 70 0 0 0"}')):
        assert c.count(a) == 1, (c.count(a), a)
        c = c.replace(a, b)
    K.skriv(K.SRC / "Scripts/Game/SO_MiljoProv.c", c)
    k = "".join(f"  ENTResourceClass {p}{'' if p == 'PC' else ' : PC'} {{\n  }}\n" for p in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    gm = re.search(r'Parent "([^"]+)"', K.ren(K.MOD / "Worlds/SO_Test_GM.ent"))[1]
    K.skriv(K.SRC / "Worlds/SO_Miljo.ent", f'SubScene {{\n Parent "{gm}"\n}}\n')
    K.skriv(K.SRC / "Worlds/SO_Miljo.ent.meta", f'MetaFileClass {{\n Name "{{{K.VARLD}}}Worlds/SO_Miljo.ent"\n Configurations {{\n{k} }}\n}}\n')
    K.skriv(K.SRC / "Worlds/SO_Miljo_Layers/default.layer", "")
    K.skriv(K.SRC / "addon.gproj", f'GameProject {{\n ID "SO_MiljoProv"\n GUID "{K.GUID}"\n TITLE "Miljoprov"\n Dependencies {{\n  "58D0FB3206B6F859"\n  "4011137F1A614505"\n }}\n}}\n')
    K.skriv(K.TMP / "server_commit.txt", subprocess.run(["git", "-C", tra, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout)
    print("klart:", K.ren(K.TMP / "server_commit.txt").strip())


def server():
    ut = K.PACKAD / "SkandinaviskaObjekt"
    shutil.rmtree(K.PACKAD, ignore_errors=True)
    ut.parent.mkdir(parents=True)
    with K.fonster.ensam():
        r = subprocess.run([K.PY, str(K.KIT / "wb.py"), "pack", str(V.R.KOPIA), str(ut), "--session", K.SESSION], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("PACKAD", r.returncode, (r.stdout + r.stderr)[-500:], flush=True)
    if r.returncode:
        return False
    bra = K.nat()
    bas = sorted((K.TMP / "kor").iterdir())[-1]
    t = K.wb.console_log(bas / "server")
    kvar = {k: re.findall(rf"MI SERVER rivet {k}(?:_fast)? (saknas|delar \d+)", t) for k in BORT}
    rent = all(v and set(v) <= {"saknas", "delar 0"} for v in kvar.values())
    krock = [f"{p.name}: {x.strip()[-160:]}" for p in bas.iterdir() for x in K.wb.console_log(p).splitlines() if "cannot be combined" in x]
    flytt = {k: sorted(set(re.findall(rf"MI PLATS (\w+) flyttat {k} z (\S+)", "\n".join(K.wb.console_log(p) for p in bas.iterdir())))) for k in OBJ}
    print("KVAR EFTER BORTTAGNING", "inget" if rent else kvar, "| KROCKAR", krock[:5] or 0, "\nFLYTTAT", flytt, flush=True)
    ok = bra and rent and not krock and all(len({s for s, _ in v}) == 3 and all(abs(float(z) - 5) < .1 for _, z in v) for v in flytt.values())
    print("SERVERPROV", K.ren(K.TMP / "server_commit.txt").strip()[:8], "GODKÄNT" if ok else "FEL", flush=True)
    return ok


if __name__ == "__main__":
    if sys.argv[1] == "bygg":
        bygg(sys.argv[2])
    else:
        E.STEG["server"] = server
        raise SystemExit(E.slot(["server"], int(os.environ.get("MIN", 20))))
