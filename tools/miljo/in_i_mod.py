r"""Lägger de provade filerna i mod\ och i Game Master-listan (könamn nordic-miljo).

    python tools\miljo\in_i_mod.py torget|park bilder                 beskär menybilderna ur provet till provaddonet (.tif + .meta)
    python tools\miljo\in_i_mod.py torget|park slot[,nat]                   väntar på turen: bygger menybilderna, lägger in allt i mod\, provar ur mod\ i Workbench
Bara de egna objekten rörs: raderna läggs till sist i registret och alla andra objekts filer lämnas som de är."""
import os, re, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_miljo as K  # noqa: E402
from PIL import Image  # noqa: E402
import gm_objekt, gor_e, torgplats  # noqa: E402,E401
MOD, SRC, TMP, wb = K.MOD, K.SRC, K.TMP, K.wb
if not (K.ROOT / "tools/gm/bildmeta.py").exists():                             # ärende 48: tills PR 52 är mergad ligger en kopia från grenen gm-bilder-farg i .tmp
    sys.path.insert(0, str(TMP / "gmbild"))
import bildmeta  # noqa: E402
BILD = "UI/Textures/EditorPreviews/SkandinaviskaObjekt"
CONF = MOD / "Configs/Editor/PlaceableEntities/SkandinaviskaObjekt.conf"
DEL = sys.argv[1]                                                            # torget eller park: en leverans i taget
assert DEL in ("torget", "park", "bada", "stad")                                      # bada: hela etappen i en köplats
SKOTT = {"SO_" + n: "gm_" + o for o, n in K.OBJ.items() if o not in K.FARDIGA and (DEL == "bada" or (o in K.PARK) == (DEL == "park"))}      # nya objekt i den här leveransen
NAMN = ["SO_" + n for o, n in K.OBJ.items() if "SO_" + n in SKOTT or o in K.FARDIGA]
if DEL == "stad":                                                               # etapp 2, omgång 1: bara de nya objekten
    SKOTT = {"SO_" + n: "gm_" + o for o, n in K.STAD.items()}
    NAMN = [*SKOTT, "SO_Midsommarstang"]
    SKOTT.update({n: f"{v[2]}_0.5_0" for n, v in torgplats.PLATSER.items()})                                        # torget som färdig plats har ingen egen prefab, bara en Game Master-fil
else:
    SKOTT = {n: b for n, b in SKOTT.items() if n[3:] not in K.STAD.values()}
    NAMN = [n for n in NAMN if n[3:] not in K.STAD.values()]
PARKFIL = re.compile(r"SO_(Alg_Brons|Dalahast|Runsten_|Midsommarstang|Gardesgard_|Rabatt_)|SO_Miljo_(AlgBrons|AlgBerg|Dala|Runsten|Vx(?!Pelargon|Ljung)\w+?|\w+?Mark|RabattJord|RabattSten|StangTra|StangStenMork|StangSkugga|GardTra(?:Mork|Ljus)?|GardVidja)[_.]")
STANG = re.compile(r"E_SO_Flaggstang_(Flagga|Tom|Vimpel)\.et")
PROVFIL = re.compile(r"SO_(Fontan(Prov|Utgiven|VarB|Ny)|Miljo_(LindLov|TorgGlas)[A-H]\.)")
foraldralos = lambda f: f.name.endswith(".emat.meta") and not (K.IN / f.relative_to(SRC)).with_suffix("").exists() if f.is_relative_to(SRC) else False      # metafil efter ett gammalt prov, materialet finns inte
med = lambda f: not PROVFIL.match(f.name) and "MiljoProv" not in f.parts[-2] and not foraldralos(f) and (DEL != "torget" or not PARKFIL.match(f.name))       # provets kopior ska aldrig in


def bilder(SKOTT=SKOTT):
    ark = Image.new("RGB", (1600, 300 * -(-len(SKOTT) // 4)))
    for i, (n, s) in enumerate(SKOTT.items()):
        im = Image.open(TMP / f"shots/{s}.png").convert("RGB")
        w, h = im.size
        x0, y0, x1, y1 = K.VY                                              # 3D-vyn i fönstret, mätt i en bild
        assert (w, h) == K.FONSTER, (w, h)
        b = (y1 - y0) * 4 // 3
        m = (x0 + x1) // 2
        im = im.crop((m - b // 2, y0, m + b // 2, y1)).resize((400, 300), Image.LANCZOS)
        p = SRC / BILD / f"{n}.tif"
        p.parent.mkdir(parents=True, exist_ok=True)
        im.save(p)
        p.with_name(f"{n}.edds.meta").unlink(missing_ok=True)
        bildmeta.meta(p, BILD, K.gid("BILD" + n))                              # klassen TextureEntityPreview (sRGB), annars urtvättad i listan
        ark.paste(im, (i % 4 * 400, i // 4 * 300))
    ark.save(TMP / f"menybilder_{DEL}.png")


def bygg_bilder(namn):
    """.edds till Game Master-listan med jobbet rebuild. K.imp (import_asset.py --texture) väljer klass efter filnamnet och skriver över vår .meta (#48)."""
    K.gproj(False)
    tif = [SRC / BILD / f"{n}.tif" for n in namn]
    for f in tif:
        f.with_suffix(".edds").unlink(missing_ok=True)
        os.utime(f)
    lista = TMP / "import.txt"                                              # insticket läser bara en fil med just det namnet
    lista.write_text("".join(f"rebuild|{f}\n" for f in tif), encoding="utf-8", newline="\n")
    with K.fonster.ensam():
        r = subprocess.run([K.PY, str(K.KIT / "wb.py"), "run", "--plugin", "WBB_ImportPlugin", "--module", "ResourceManager", "--project", str(SRC), "--input", str(lista), "--work", str(TMP / "imp"),
                        "--session", K.SESSION, "--timeout", "300", "--close-when-built", *[a for f in tif for a in ("--expect-file", str(f.with_suffix(".edds")))], "--", "-wbbStay", "1"],
                       cwd=K.ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    fel = [x for x in bildmeta.fel(SRC / BILD) if x.split(".edds")[0] in set(namn)]
    fel += [f"{n}: fel id i .meta" for n in namn if K.gid("BILD" + n) not in (SRC / BILD / f"{n}.edds.meta").read_text(encoding="utf-8")]
    print("listbilder", len(tif), "kod", r.returncode, "fel", len(fel), *fel[:6], *([r.stdout[-1500:]] if fel or r.returncode else []), sep="\n  ", flush=True)
    return not fel and r.returncode == 0


def dampa():
    """Materialen med samma dämpning som resten av modden. Bara våra rader i dampning.json ändras."""
    import json
    d = K.dampa
    minne = json.loads(d.MINNE.read_text(encoding="utf-8"))
    for f in sorted(K.IN.rglob("*.emat")):
        if not med(f):
            continue
        rel = f.relative_to(K.IN).as_posix()
        u = f.read_bytes().decode("utf-8")
        r = d.rakna(rel, u)
        minne.pop(rel, None)
        if r is not None:
            minne[rel] = {"ursprung": u, "efter": d.sha(r)}
        (MOD / rel).parent.mkdir(parents=True, exist_ok=True)
        (MOD / rel).write_bytes((r or u).encode("utf-8"))
        assert (MOD / rel).read_bytes() == (SRC / rel).read_bytes(), rel     # exakt det som provats
    d.MINNE.write_text(json.dumps(minne, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8", newline="\n")
    return True


def installera():
    n = 0
    for d in ("Assets", "Prefabs", "Particles", "Sounds", "UI"):
        for f in sorted((SRC / d).rglob("*")):
            if f.is_file() and med(f) and (d != "UI" or f.name.split(".")[0] in {*SKOTT, "SO_Midsommarstang"}):      # bara turens egna bilder: provaddonet har kvar gamla
                m = MOD / f.relative_to(SRC)
                if f.suffix == ".emat":                                      # dampa.py ska minnas ursprungsfärgen: se dampa_koll
                    continue
                assert not m.exists() or "Miljo" in m.as_posix() or m.stem.split(".")[0] in (*NAMN, *SKOTT, "SO_Midsommarstang", "SO_Fontan", "SO_Fontan_Granit") or m.parent.name == "Data" and m.stem.startswith("SO_Fontan_"), m
                if not m.exists() or m.read_bytes() != f.read_bytes():
                    m.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, m)
                    n += 1
    for q in K.SKRIPTEN:
        shutil.copyfile(HERE / "skript" / Path(q).name, MOD / q)
    print("filer lagda i mod", n, "+ skripten", *K.SKRIPTEN)
    rader = {r.split("|")[1]: r.split("|") for r in (TMP / "matt_rader.txt").read_text(encoding="utf-8").splitlines() if re.search(r"/(SO_\w+)\.et", r)[1] in NAMN}
    mf = K.ROOT / "tools/gm/matt.txt"
    t = mf.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in t else "\n"
    t = "".join(r for r in t.splitlines(True) if r.split("|")[1:2] and r.split("|")[1].strip() not in rader or not r.startswith("M|"))
    mf.write_bytes((t + ("" if t.endswith("\n") else nl) + "".join("|".join(v) + nl for v in rader.values())).encode("utf-8"))
    gor_e.kalla(MOD)
    alla, _ = gm_objekt.lista(MOD)
    egna = {o["namn"]: o for o in alla if o["namn"] in NAMN}
    assert set(egna) == set(NAMN), set(NAMN) - set(egna)
    c = CONF.read_text(encoding="utf-8")
    nya = ""
    for namn in NAMN:
        o = egna[namn]
        v = rader[o["res"]]
        rel = o["res"].split("}", 1)[1]
        bild = f'{{{K.gid("BILD" + namn)}}}{BILD}/{namn}.edds'
        e = "PrefabsEditable/Auto/" + rel[8:].rsplit("/", 1)[0] + f"/E_{namn}.et"
        K.skriv(MOD / e, gor_e.gor(o["res"], o["titel"], o["tema"], bild, [float(x) for x in v[4].split()], [float(x) for x in v[5].split()], gm_objekt.LABEL))
        res = f'{{{gor_e.guid(rel, "META")}}}{e}'
        k = "".join(f"  EntityTemplateResourceClass {p}{'' if p == 'PC' else ' : PC'} {{\n  }}\n" for p in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
        K.skriv(MOD / (e + ".meta"), f'MetaFileClass {{\n Name "{res}"\n Configurations {{\n{k} }}\n}}')
        if res not in c:
            nya += f'  "{res}"\n'
        K.EGNA[namn] = res
    for plats, (_, delar, _) in torgplats.PLATSER.items() if DEL == "stad" else ():
        e, ny = torgplats.rel(plats), lambda k: gor_e.guid(plats, k)
        epost = lambda n: K.gref(K.erel(n), MOD) if n in torgplats.ANNAN else (lambda rel: f'{{{gor_e.guid(rel, "META")}}}PrefabsEditable/Auto/{rel[8:].rsplit("/", 1)[0]}/E_SO_{n}.et')(K.prel(n))
        for n in {d[0] for d in delar}:
            assert f'"{epost(n)}"' in c + nya and (MOD / epost(n).split("}")[1]).exists(), epost(n)
        res = f'{{{ny("META")}}}{e}'
        K.skriv(MOD / e, torgplats.text(plats, gor_e, lambda n: K.gref(K.prel(n), MOD), epost, ny, f'{{{K.gid("BILD" + plats)}}}{BILD}/{plats}.edds'))
        K.skriv(MOD / (e + ".meta"), f'MetaFileClass {{\n Name "{res}"\n Configurations {{\n{k} }}\n}}')
        if res not in c:
            nya += f'  "{res}"\n'
        K.EGNA[plats] = res
    i = c.rindex(" }\n}")
    CONF.write_text(c[:i] + nya + c[i:], encoding="utf-8", newline="\n")
    print("rader i registret", c.count("PrefabsEditable"), "+", nya.count("\n"))
    stang = 0
    for f in sorted((MOD / "PrefabsEditable/Auto/Props/Nordic/Utemiljo").glob("E_SO_Flaggstang_*.et")):       # stängerna står lodrätt i slänter; namn, GUID och modell är orörda
        b = f.read_bytes()
        nl = b"\r\n" if b"\r\n" in b else b"\n"
        slut = nl.join((b"   }", b"  }", b"  SCR_PreviewEntityComponent"))
        if STANG.fullmatch(f.name) and b.count(b"m_Flags 256") == 1 and b.count(slut) == 1 and b"m_Flags 833" not in b:
            f.write_bytes(b.replace(b"m_Flags 256", b"m_Flags 257").replace(slut, slut.replace(b"   }" + nl, b"   }" + nl + b"   m_Flags 833" + nl, 1)))
            stang += 1
    print("flaggstänger ändrade", stang)
    return True


PUTS_NY = {"SO_" + K.OBJ[o]: "gm_" + o for o in ("stang", "alg", "dala", "urnpense", "urnpelar", "urnljung", "soffa", "lykt1", "lykt2", "poll", "kedja")}      # nya menybilder


def puts_plats(kort=False):
    """Finputsningens egen utsättning: bara det som ändrats, på plan mark och i 15 graders slänt."""
    P = ["f0 font 0.5 205", "f8 font 8 30"] + [f"{k}{g} {o} {max(g, .5)} 205" for k, o in (("s", "stang"), ("a", "alg"), ("d", "dala"), ("b", "rabrak"), ("u", "urnpense"), ("p", "soffa"), ("y", "lykt1")) for g in ((0,) if kort else (0, 15))]
    P += [] if kort else [f"m{i} {o} 0.5 205" for i, o in enumerate(("urnpelar", "urnljung", "lykt2", "poll", "kedja", "soffslit", "rabrund"))]
    L = ["12000 ut", "1500 tid 14.5"]
    for p in P:
        n, o, g, _ = p.split()
        if float(g) < 1:
            L += ["2800 kam %s %s %s" % (n, *K.gmvy(o)), f"700 bild {'mod_' if kort else 'gm_'}{o}"]
        elif n[0] != "f":
            a, h, m = {"s": (15, 2, 4), "a": (6.5, 1.5, 1.1), "d": (7.5, 1.5, 1.4), "b": (5, 1.6, .1), "y": (6.5, 1.5, 1.6)}.get(n[0], (3, 1, .45))
            L += [f"2800 ned {n} {a} 25 {h} {m}", f"700 bild fin_lut_{n}"]
    if not kort:
        for n in ("f0", "f8"):                                              # tuvan i bassängen: runt om, uppifrån
            L += [x for i, (x_, z_) in enumerate(((2.2, 2.2), (-2.2, 2.2), (-2.2, -2.2), (2.2, -2.2))) for x in (f"2200 kam {n} {x_} 2.6 {z_} 0 .4 0", f"500 bild fin_{n}_{i}")]
        L += ["2500 kam a0 .9 .55 1.9 -.1 .82 .4", "600 bild fin_klov1", "2500 kam a0 -2.6 1.3 .7 -1.4 .80 -.2", "600 bild fin_klov2", "2500 kam a0 .2 1.6 2.9 -.2 1.2 0", "600 bild fin_algnara", "2500 kam d0 -.2 1.9 2.2 .05 1.7 0", "600 bild fin_dala",
              "2500 kam b0 1.4 1.1 1.7 0 .1 0", "600 bild fin_rab", "2500 kam u0 .35 1.35 .9 0 .85 0", "600 bild fin_urna", "2500 kam p0 1.6 .9 .9 .5 .5 0", "600 bild fin_soffa", "2500 kam y0 1.0 3.0 1.7 0 3.0 .4", "600 bild fin_lykta", "2500 kam m4 .6 .95 1.0 .35 .6 0", "600 bild fin_kedja", "2500 kam s0 2.2 6.4 3.0 1.0 6.6 0", "600 bild fin_krans"]
        import math
        for d, n in ((15, 2), (30, 4), (60, 8), (100, 8)):                    # flera håll: på något av dem är sikten fri
            L += [x for i in range(n) for x in (f"2200 kam s0 {d * math.sin(2 * math.pi * i / n + .3):.1f} {2 if d < 40 else 4} {d * math.cos(2 * math.pi * i / n + .3):.1f} 0 4.5 0", f"500 bild fin_stang_{d}_{i}")]
    K.PLATS_PARK, K.plan_park = P, lambda: L


def puts_import():
    puts_plats()
    K.bygg("park")
    D = SRC / K.A / "Data"
    return K.imp(("Alg_Brons", "Midsommarstang", "Fontan"), [D / f"SO_Miljo_{t}_{k}.tif" for t in ("AlgBrons", "AlgBerg", "Dala") for k in ("BCR", "NMO")])


def puts_prov():
    puts_plats()
    K.bygg("park")
    return K.spel(rensa=False)


def puts_in():
    bilder(PUTS_NY)
    if not bygg_bilder(PUTS_NY):
        return False
    for f in (MOD / K.A / "Data").glob("SO_*.emat.meta"):                      # metafiler från gamla vindprov: deras material finns inte
        if re.fullmatch(r"SO_([GST]\d+|Lag)\.emat\.meta", f.name) and not f.with_suffix("").exists():
            f.unlink()
            print("bort", f.name)
    return dampa() and installera()


def puts_mod():
    puts_plats(True)
    return K.prov_mod("park", False, False)


def slot(steg=()):
    K.vanta_tur("etapp 1: finputs in i mod, prov" if "puts" in steg else f"etapp 1: {sys.argv[1]} in i mod, prov", 14 if "puts" in steg else 22)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with wb.WorkbenchLock(K.WBQ / "wb.lock", K.SESSION):
            tif = [SRC / BILD / f"{n}.tif" for n in SKOTT]
            kopia = TMP / ("fore_mod_" + time.strftime("%m%d_%H%M"))                 # så att de delade filerna går att lägga tillbaka
            kopia.mkdir()
            for f in (CONF, K.dampa.MINNE, K.ROOT / "tools/gm/matt.txt", *(MOD / "PrefabsEditable/Auto/Props/Nordic/Utemiljo").glob("E_SO_Flaggstang_*.et")):
                shutil.copy2(f, kopia / f.name)
            ny = tuple(f"Gardesgard_{x}" for x in ("Ande_V", "Ande_H", "Kort"))
            for s, f in (("import", puts_import), ("prov", puts_prov), ("in", puts_in), ("mod", puts_mod)) if "puts" in steg else (*((("import", lambda: K.imp(ny, [SRC / K.A / f"Data/SO_Miljo_GardSnitt_{k}.tif" for k in ("BCR", "NMO")])), ("gard", K.spel_gard), ("beskar", lambda: bilder() or True)) if DEL == "bada" else ()), ("bilder", lambda: bygg_bilder(SKOTT)), ("dampa", dampa), ("installera", installera), *((("torget", lambda: K.prov_mod("torget", True, False)), ("park", lambda: K.prov_mod("park", True, False))) if DEL == "bada" else (("prov", lambda: K.prov_mod(DEL)),)), *((("nat", K.nat),) if "nat" in steg else ())):
                ok = f()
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
    raise SystemExit(slot(sys.argv[2].split(",")) if sys.argv[2].startswith("slot") else bilder())
