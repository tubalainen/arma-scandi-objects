r"""Lägger de provade filerna i mod\ och i Game Master-listan (könamn nordic-miljo).

    python tools\miljo\in_i_mod.py bilder                 beskär menybilderna ur provet till provaddonet (.tif + .meta)
    python tools\miljo\in_i_mod.py slot                   väntar på turen: bygger menybilderna, lägger in allt i mod\, provar ur mod\ i Workbench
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
NAMN = ["SO_" + n for n in K.OBJ.values()]
SKOTT = dict(zip(NAMN, ("gm_font", "gm_lov", "gm_lom", "gm_lag", "gm_lomsno", "gm_lagsno")))


def bilder():
    mall = (MOD / BILD / "SO_Lek_Alg.edds.meta").read_text(encoding="utf-8")
    ark = Image.new("RGB", (1200, 600))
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
        ark.paste(im, (i % 3 * 400, i // 3 * 300))
    ark.save(TMP / "menybilder.png")


def dampa():
    """Materialen med samma dämpning som resten av modden. Bara våra rader i dampning.json ändras."""
    import json
    d = K.dampa
    minne = json.loads(d.MINNE.read_text(encoding="utf-8"))
    for f in sorted(K.IN.rglob("*.emat")):
        rel = f.relative_to(K.IN).as_posix()
        u = f.read_bytes().decode("utf-8")
        r = d.rakna(rel, u)
        minne.pop(rel, None)
        if r is not None:
            minne[rel] = {"ursprung": u, "efter": d.sha(r)}
        (MOD / rel).write_bytes((r or u).encode("utf-8"))
        assert (MOD / rel).read_bytes() == (SRC / rel).read_bytes(), rel     # exakt det som provats
    d.MINNE.write_text(json.dumps(minne, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8", newline="\n")
    return True


def installera():
    n = 0
    for d in ("Assets", "Prefabs", "Particles", "Sounds", "UI"):
        for f in sorted((SRC / d).rglob("*")):
            if f.is_file():
                m = MOD / f.relative_to(SRC)
                if f.suffix == ".emat":                                      # dampa.py ska minnas ursprungsfärgen: se dampa_koll
                    continue
                assert not m.exists() or "Miljo" in m.as_posix() or m.stem.split(".")[0] in (*NAMN, "SO_Fontan"), m
                if not m.exists() or m.read_bytes() != f.read_bytes():
                    m.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, m)
                    n += 1
    print("filer lagda i mod", n)
    rader = {r.split("|")[1]: r.split("|") for r in (TMP / "matt_rader.txt").read_text(encoding="utf-8").splitlines()}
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
    return True


def slot():
    while not K.M.min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with wb.WorkbenchLock(K.WBQ / "wb.lock", K.SESSION):
            tif = [SRC / BILD / f"{n}.tif" for n in NAMN]
            for s, f in (("bilder", lambda: K.imp((), tif)), ("dampa", lambda: (MOD / K.A / "Data").mkdir(parents=True, exist_ok=True) or dampa()), ("installera", installera), ("prov", K.prov_mod)):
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
    raise SystemExit(slot() if sys.argv[1] == "slot" else bilder())
