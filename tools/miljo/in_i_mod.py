r"""Lägger de provade filerna i mod\ och i Game Master-listan (könamn nordic-miljo).

    python tools\miljo\in_i_mod.py torget|park bilder                 beskär menybilderna ur provet till provaddonet (.tif + .meta)
    python tools\miljo\in_i_mod.py torget|park slot[,nat]                   väntar på turen: bygger menybilderna, lägger in allt i mod\, provar ur mod\ i Workbench
Bara de egna objekten rörs: raderna läggs till sist i registret och alla andra objekts filer lämnas som de är."""
import os, re, shutil, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_miljo as K  # noqa: E402
from PIL import Image  # noqa: E402
import gm_objekt, gor_e  # noqa: E402,E401
MOD, SRC, TMP, wb = K.MOD, K.SRC, K.TMP, K.wb
BILD = "UI/Textures/EditorPreviews/SkandinaviskaObjekt"
CONF = MOD / "Configs/Editor/PlaceableEntities/SkandinaviskaObjekt.conf"
DEL = sys.argv[1]                                                            # torget eller park: en leverans i taget
assert DEL in ("torget", "park", "bada")                                      # bada: hela etappen i en köplats
SKOTT = {"SO_" + n: "gm_" + o for o, n in K.OBJ.items() if o not in K.FARDIGA and (DEL == "bada" or (o in K.PARK) == (DEL == "park"))}      # nya objekt i den här leveransen
NAMN = ["SO_" + n for o, n in K.OBJ.items() if "SO_" + n in SKOTT or o in K.FARDIGA]
PARKFIL = re.compile(r"SO_(Alg_Brons|Dalahast|Runsten_|Midsommarstang|Gardesgard_|Rabatt_)|SO_Miljo_(AlgBrons|AlgBerg|Dala|Runsten|Vx(?!Pelargon|Ljung)\w+?|\w+?Mark|RabattJord|RabattSten|StangTra|StangStenMork|StangSkugga|GardTra(?:Mork|Ljus)?|GardVidja)[_.]")
STANG = re.compile(r"E_SO_Flaggstang_(Flagga|Tom|Vimpel)\.et")
med = lambda f: "FontanProv" not in f.name and (DEL != "torget" or not PARKFIL.match(f.name))       # provets kopior ska aldrig in


def bilder():
    mall = (MOD / BILD / "SO_Lek_Alg.edds.meta").read_text(encoding="utf-8")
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
        rel = f"{BILD}/{n}.edds"
        p.with_name(f"{n}.edds.meta").write_text(re.sub(r'Name "[^"]+"', f'Name "{{{K.gid("BILD" + n)}}}{rel}"', mall, count=1), encoding="utf-8", newline="\n")
        ark.paste(im, (i % 4 * 400, i // 4 * 300))
    ark.save(TMP / f"menybilder_{DEL}.png")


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
            if f.is_file() and med(f):
                m = MOD / f.relative_to(SRC)
                if f.suffix == ".emat":                                      # dampa.py ska minnas ursprungsfärgen: se dampa_koll
                    continue
                assert not m.exists() or "Miljo" in m.as_posix() or m.stem.split(".")[0] in (*NAMN, "SO_Fontan", "SO_Fontan_Granit") or m.parent.name == "Data" and m.stem.startswith("SO_Fontan_"), m
                if not m.exists() or m.read_bytes() != f.read_bytes():
                    m.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, m)
                    n += 1
    print("filer lagda i mod", n)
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


def slot(steg=()):
    K.vanta_tur(f"etapp 1: {sys.argv[1]} in i mod, prov", 22)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with wb.WorkbenchLock(K.WBQ / "wb.lock", K.SESSION):
            tif = [SRC / BILD / f"{n}.tif" for n in SKOTT]
            kopia = TMP / ("fore_mod_" + time.strftime("%m%d_%H%M"))                 # så att de delade filerna går att lägga tillbaka
            kopia.mkdir()
            for f in (CONF, K.dampa.MINNE, K.ROOT / "tools/gm/matt.txt", *(MOD / "PrefabsEditable/Auto/Props/Nordic/Utemiljo").glob("E_SO_Flaggstang_*.et")):
                shutil.copy2(f, kopia / f.name)
            ny = tuple(f"Gardesgard_{x}" for x in ("Ande_V", "Ande_H", "Kort"))
            for s, f in (*((("import", lambda: K.imp(ny, [SRC / K.A / f"Data/SO_Miljo_GardSnitt_{k}.tif" for k in ("BCR", "NMO")])), ("gard", K.spel_gard), ("beskar", lambda: bilder() or True)) if DEL == "bada" else ()), ("bilder", lambda: K.imp((), tif)), ("dampa", dampa), ("installera", installera), *((("torget", lambda: K.prov_mod("torget", True, False)), ("park", lambda: K.prov_mod("park", True, False))) if DEL == "bada" else (("prov", lambda: K.prov_mod(DEL)),)), *((("nat", K.nat),) if "nat" in steg else ())):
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
