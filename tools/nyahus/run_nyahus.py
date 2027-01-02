r"""De nya hustyperna: prov i ett eget litet addon (könamn nordic-nyahus). mod\ rörs inte.

    python tools\nyahus\run_nyahus.py brand torr                bygger provaddonet (ingen Workbench)
    python tools\nyahus\run_nyahus.py brand slot import,ute,... [stad import,ute ...]    väntar på turen och kör stegen under ett lås, sedan fler hus
Steget meny = Game Masters menybilder ur ute, mp = server med två klienter (mp.py). Övriga steg (kameror, gångvägar, rivning) ligger i <hus>\prov.py. Bygger på förskolans och fontänens provkit."""
import hashlib, importlib, json, os, re, shutil, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True
HUSM = next(d / sys.argv[1] for d in (HERE, HERE.parent) if (d / sys.argv[1]).is_dir())          # skyltserien ligger i tools\skyltar
sys.path[:0] = [str(ROOT / "tools/miljo"), str(HERE), str(HUSM)]
import run_miljo as K, gen  # noqa: E401,E402
prov = importlib.import_module("wbprov" if (HUSM / "wbprov.py").exists() else "prov")          # i mansard och enplan är prov.py möbleringens mätning
MOD, skriv, gor_e, NAMN = K.MOD, K.skriv, K.gor_e, sys.argv[1]
TMP = K.TMP = ROOT / f".tmp/nyahus/spel/{NAMN}"; IN = K.IN = TMP / "in"; SRC = K.SRC = TMP / "addons/SO_MiljoProv"
K.SESSION = K.M.SESSION = "nordic-nyahus"
K.GUID, K.VARLD, K.A, K.PACKAD = "5A07E57A11D1E000", "5A07E57A11D1E001", importlib.import_module("spel").A, MOD.parent
K.VISA = r"\[SO\] MI (?!shot|KOMP)|SCRIPT +\(E\)|Hierarchy cannot|SO_(Loge|Man|Enp|Mansard|Enplansvilla|Vagskylt|Bst|Stad|Nat|Fyr|Verk|Jakt|Brandstation)|RplCreationError"
RADER = [r.split("|") for r in (TMP / "matt_rader.txt").read_text(encoding="utf-8").splitlines()]
kort = lambda n: n.replace("SO_", "")


def egen(r):
    m = IN / (r + ".meta"); return re.search(r'Name "([^"]+)"', m.read_text(encoding="utf-8"))[1] if m.exists() else gen.ref(r)


def e_filer(mal):
    """Game Master-varianterna, så att husen sätts ut som i Game Master."""
    ur = gor_e.G.data; gor_e.G.data = lambda r: next((d / r for d in (IN, SRC) if (d / r).exists()), None).read_bytes() if (IN / r).exists() or (SRC / r).exists() else ur(r); gor_e.G.data.cache_clear = lambda: None; gor_e.las.cache_clear(); ut = {}
    k = "".join(f"  EntityTemplateResourceClass {p}{'' if p == 'PC' else ' : PC'} {{\n  }}\n" for p in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    for v in RADER:
        rel = v[1].split("}")[1]; n = Path(rel).stem; e = "PrefabsEditable/Auto/" + rel[8:].rsplit("/", 1)[0] + f"/E_{n}.et"; ut[n] = f"{{{gor_e.guid(rel, 'META')}}}{e}"
        t = gor_e.gor(v[1], n, "105", "", [float(x) for x in v[4].split()], [float(x) for x in v[5].split()], 401100); assert t.count("{") == t.count("}"), e
        skriv(mal / e, t); skriv(mal / (e + ".meta"), f'MetaFileClass {{\n Name "{ut[n]}"\n Configurations {{\n{k} }}\n}}')
    gor_e.G.data = ur; return ut


def lana():
    """Delar som hör till de andra hustyperna: hämtas färdigbyggda ur deras provaddon."""
    kvar, sett = [f for f in SRC.rglob("*") if f.suffix in (".et", ".emat", ".meta")], set(); saknas = set()
    while kvar:
        for m in re.findall(r'"\{\w+\}([^"]+)"', kvar.pop().read_text(encoding="utf-8", errors="replace")):
            if m in sett or (IN / (m + ".meta")).exists() or (MOD / (m + ".meta")).exists() or m in gen.R: continue
            sett.add(m); q = next((d / m for u in ("addons/SO_MiljoProv", "in") for d in (ROOT / f".tmp/nyahus/spel/{h}" / u for h in gen.MAPP.values() if h != NAMN) if (d / m).exists()), None)
            if q is None: saknas.add(m); continue
            for f in (q, q.with_name(q.name + ".meta")): z = SRC / f.relative_to(q.parents[len(Path(m).parts) - 1]); z.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, z); kvar += [z] if z.suffix in (".et", ".emat", ".meta") else []
    print("lånade delar", len(sett) - len(saknas), "saknas", sorted(saknas)[:8], len(saknas), flush=True)


def bygg(steg):
    if steg == "ga" and "ga" not in prov.PLATS: import ga; ga.forbered(prov, RADER, gen.R)
    for d in ("Prefabs", "PrefabsEditable", "Scripts", "Worlds"): shutil.rmtree(SRC / d, ignore_errors=True)
    for f in IN.rglob("*"):
        if f.is_file():
            m, b = SRC / f.relative_to(IN), f.read_bytes()
            if m.exists() and (m.read_bytes() == b or f.name.endswith(".edds.meta")): continue
            if f.name.endswith(".xob.meta") and m.exists():                             # Workbench har skrivit om filen: byt bara om vår har ändrats
                spar = TMP / "xobmeta.json"; h = json.loads(spar.read_text()) if spar.exists() else {}; nu = hashlib.sha1(b).hexdigest()
                if h.get(f.name) == nu: continue
            m.parent.mkdir(parents=True, exist_ok=True); m.write_bytes(b)
    (TMP / "xobmeta.json").write_text(json.dumps({f.name: hashlib.sha1(f.read_bytes()).hexdigest() for f in IN.rglob("*.xob.meta")}))
    for f in (SRC / K.A).glob("*.fbx"):
        if not (IN / K.A / f.name).exists(): [f.with_name(f.name.replace(".fbx", e)).unlink(missing_ok=True) for e in (".fbx", ".xob", ".xob.meta")]                      # delar som inte längre finns
    for f in (SRC / K.A / "Data").glob("*.emat*"):
        if not (IN / K.A / "Data" / f.name).exists(): f.unlink()                          # material som inte längre används, och vita reservmaterial från importen
    lana(); E = e_filer(SRC); obj = [f"{kort(n)} {r}" for n, r in E.items()] + [f"v_{k} {egen(r)}" for k, r in ({} if steg == "mp" else getattr(prov, "VANILJ", {})).items()]
    li = lambda L: ", ".join(f'"{x}"' for x in L); c = (ROOT / "tools/forskola/SO_ForskProv.c").read_text(encoding="utf-8").replace("@OBJ@", li(obj)).replace("@PLATS@", li(prov.PLATS[steg if steg in prov.PLATS else "ute"]))
    assert "QueryEntitiesBySphere(s_aPos[i], 5, Samla)" in c; g = "\t\tstring tr;\n\t\tfor (int k = 4; k + 3 < v.Count(); k += 2)"; c = c.replace("\r", ""); assert c.count(g) == 1
    kam = "Kam(s_aEnt[i].CoordToParent(Vec(v, 3)), s_aEnt[i].CoordToParent(Vec(v, 6)));"; fr = 'v[1] == "kam" && i >= 0 && s_aEnt[i])'; ut = '\t\tif (v[1] == "ut")\n'; assert c.count(kam) == c.count(fr) == c.count(ut) == 1          # kameran ska stå kvar när huset är rivet
    c = c.replace(fr, 'v[1] == "kam" && i >= 0)').replace(kam, "Kam(Lage(i, Vec(v, 3)), Lage(i, Vec(v, 6)));").replace(ut, "\t\tif (v[1] == \"riv\")\n\t\t\ts_bRivet = true;\t\t// huset rör sig när det rasar: läget från före rivningen gäller\n\t\tif (!s_bRivet)\n\t\t\tSparaLage();\n" + ut)
    c = c.replace("\tstatic void Kam(vector a, vector b)", """\tstatic bool s_bRivet;
\tstatic ref array<vector> s_aLage = {};
\tstatic void SparaLage()
\t{
\t\tfor (int k = 0; k < s_aEnt.Count(); k++)
\t\t{
\t\t\twhile (s_aLage.Count() < k * 4 + 4)
\t\t\t\ts_aLage.Insert("0 0 0");
\t\t\tif (!s_aEnt[k])
\t\t\t\tcontinue;
\t\t\tvector m[4];
\t\t\ts_aEnt[k].GetWorldTransform(m);
\t\t\tfor (int r = 0; r < 4; r++)
\t\t\t\ts_aLage[k * 4 + r] = m[r];
\t\t}
\t}

\tstatic vector Lage(int i, vector p)
\t{
\t\treturn s_aLage[i * 4 + 3] + s_aLage[i * 4] * p[0] + s_aLage[i * 4 + 1] * p[1] + s_aLage[i * 4 + 2] * p[2];
\t}

\tstatic void Kam(vector a, vector b)""", 1); assert "s_aLage.Insert" in c
    c = c.replace(g, '\t\tint at = v[3].IndexOf("@");\t\t// golvhöjden efter @\n\t\tif (at >= 0)\n\t\t\tbas = v[3].Substring(at + 1, v[3].Length() - at - 1).ToFloat();\n' + g); 
    shutil.rmtree(SRC / "Assets/ProbProv", ignore_errors=True)
    if steg == "ga": import ga; c = ga.kod(c)
    c = plan_plats(c); c = plan_yta(c) if steg == "flytt" else c
    if steg == "mp": import mp; c = mp.gor(c)
    if steg == "prob": import prob; c = prob.gor(c, SRC, IN, MOD, skriv, *prov.PROB)
    skriv(SRC / "Scripts/Game/SO_ForskProv.c", c.replace("QueryEntitiesBySphere(s_aPos[i], 5, Samla)", "QueryEntitiesBySphere(s_aPos[i], 17, Samla)"))
    k = "".join(f"  ENTResourceClass {c}{'' if c == 'PC' else ' : PC'} {{\n  }}\n" for c in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")); gm = "{77C41EA429B6AC35}worlds/GameMaster/GM_Arland.ent"
    skriv(SRC / "Worlds/SO_Miljo.ent", f'SubScene {{\n Parent "{gm}"\n}}\n'); skriv(SRC / "Worlds/SO_Miljo.ent.meta", f'MetaFileClass {{\n Name "{{{K.VARLD}}}Worlds/SO_Miljo.ent"\n Configurations {{\n{k} }}\n}}\n'); skriv(SRC / "Worlds/SO_Miljo_Layers/default.layer", ""); K.gproj(True)
    L = ["14000 ut", "1500 tid 14.5"] + ([] if steg == "mp" else prov.plan(steg)); skriv(TMP / "plan.txt", "\n".join(L) + "\n"); print("provaddon", steg, len(L), "steg", round(sum(int(p.split()[0]) for p in L) / 1000), "s", flush=True); return True


def plan_plats(c):
    """Husen sätts ut där marken är plan under hela huset, annars sticker den upp genom golvet: först 8 cm skillnad, sedan mer om ingen sådan plats finns."""
    f, l, g = "\tstatic void Flytta(IEntity e", "\tstatic bool Leta(float vill, float radie, out vector pos, out vector ned, out float grad)\n", "\t\t\tfloat varst = 0;\n"; assert c.count(f) == c.count(l) == c.count(g) == 1
    c = c.replace(f, """\tstatic void Mark(vector p, out float lag, out float hog)
\t{
\t\tlag = 9999;
\t\thog = -9999;
\t\tfor (int x = -12; x <= 12; x += 3)
\t\t{
\t\t\tfor (int z = -12; z <= 12; z += 3)
\t\t\t{
\t\t\t\tfloat y = Y(p[0] + x, p[2] + z);
\t\t\t\tlag = Math.Min(lag, y);
\t\t\t\thog = Math.Max(hog, y);
\t\t\t}
\t\t}
\t}

""" + f)
    c = c.replace(l, """\tstatic float s_fTal;

\tstatic bool Leta(float vill, float radie, out vector pos, out vector ned, out float grad)
\t{
\t\tfor (s_fTal = 0.08; s_fTal < 1.5; s_fTal = s_fTal * 1.6)
\t\t{
\t\t\tif (LetaPlan(vill, radie, pos, ned, grad))
\t\t\t{
\t\t\t\tSay("plan plats, skillnad hogst " + s_fTal.ToString(-1, 2));
\t\t\t\treturn true;
\t\t\t}
\t\t}
\t\treturn false;
\t}

""" + l.replace("Leta(", "LetaPlan("))
    return c.replace(g, """\t\t\tfloat lag, hog;
\t\t\tMark(Vector(x, 0, z), lag, hog);
\t\t\tif (hog - lag > s_fTal)
\t\t\t\tcontinue;
""" + g)


def plan_yta(c):
    """Flyttprovet på plan mark: husen flyttas till den planaste ytan inom 24 m, och marken under huset skrivs mot dess golvnivå."""
    a = "\t\tp[1] = Y(p[0], p[2]);\n\t\tvector t[4];\n"; b = '\t\tSay("flyttad till " + V(e.GetOrigin()));\n'; assert c.count(a) == c.count(b) == 1
    c = c.replace(a, """\t\tfloat lag, hog, bast = 9999;
\t\tvector mitt = p;
\t\tfor (int fx = -24; fx <= 24; fx += 4)
\t\t{
\t\t\tfor (int fz = -24; fz <= 24; fz += 4)
\t\t\t{
\t\t\t\tvector q = mitt + Vector(fx, 0, fz);
\t\t\t\tMark(q, lag, hog);
\t\t\t\tif (hog - lag < bast)
\t\t\t\t{
\t\t\t\t\tbast = hog - lag;
\t\t\t\t\tp = q;
\t\t\t\t}
\t\t\t}
\t\t}
""" + a)
    return c.replace(b, b + """\t\tvector o = e.GetOrigin();
\t\tMark(o, lag, hog);
\t\tSay("mark mot golvniva " + (lag - o[1]).ToString(-1, 2) + " till " + (hog - o[1]).ToString(-1, 2));
""")


def fel_material():
    """Modeller i provaddonet vars .xob inte hänvisar till just de material som importreglerna säger. Spelets ljusöppningar (Portals) i dörrar och fönster räknas inte."""
    ut = []
    for f in sorted((IN / K.A).glob("*.xob.meta")):
        x = SRC / K.A / f.name[:-5]; vill = set(re.findall(r'AssignedMaterial "\{(\w+)\}', f.read_text(encoding="utf-8")))
        har = {g.decode() for g in re.findall(rb"\{([0-9A-F]{16})\}(?!Assets/_SharedMaterials/Portals/)[^{}\x00]*?\.emat", x.read_bytes())} if x.exists() else set()
        if vill != har: ut.append((f.name[3:-9], sorted(vill - har), sorted(har - vill)))
    return ut


def importera():
    """Bara det som ändrats sedan förra lyckade importen."""
    bygg("ute"); shutil.rmtree(SRC / "Scripts", ignore_errors=True); minne = TMP / "importerat.json"; old = json.loads(minne.read_text()) if minne.exists() else {}; d = SRC / K.A
    h = lambda *fs: hashlib.sha1(b"".join(f.read_bytes() for f in fs)).hexdigest(); nu = {str(f.relative_to(IN)): h(f, f.with_suffix(".xob.meta")) for f in (IN / K.A).glob("*.fbx")}; nu.update({str(f.relative_to(IN)): h(f) for f in IN.rglob("*.tif")})
    klar = lambda n: (SRC / n).with_suffix(".xob" if n.endswith("fbx") else ".edds").exists(); fm = {str((IN / K.A / f"SO_{n}.fbx").relative_to(IN)) for n, *_ in fel_material()}; kvar = [n for n in nu if old.get(n) != nu[n] or not klar(n) or n in fm]
    for n in kvar:
        if n.endswith(".fbx"): os.utime(SRC / n)                                      # Workbench bygger bara om när .fbx är nyare än .xob; ändrade importregler räcker inte
    mo, te = [Path(n).stem[3:] for n in kvar if n.endswith(".fbx")], [SRC / n for n in kvar if n.endswith(".tif")]; print("importerar", len(mo), "modeller", len(te), "texturer", flush=True)
    if not kvar: return True
    lan = {m[1] for f in IN.rglob("*.xob.meta") for m in re.finditer(r'AssignedMaterial "\{\w+\}([^"]+)"', f.read_text(encoding="utf-8")) if (MOD / (m[1] + ".meta")).exists() and not (IN / m[1]).exists()}      # importen känner inte till modden: låna in dess material så länge
    try:
        for r in lan: skriv(SRC / r, "MatPBRBasic {\n}\n"); shutil.copyfile(MOD / (r + ".meta"), SRC / (r + ".meta"))
        ok = K.imp(tuple(mo), te)
    finally:
        for r in lan: (SRC / r).unlink(missing_ok=True); (SRC / (r + ".meta")).unlink(missing_ok=True)
    saknas = [n for n in nu if not klar(n)] + [str(x) for x in fel_material()]; print("saknas", saknas, flush=True)
    if ok and not saknas: minne.write_text(json.dumps(nu))
    return ok and not saknas


def spel(steg):
    bygg(steg); ok = K.spel(rensa=False); shutil.copyfile(TMP / "wb_park.log", TMP / f"{steg}.log"); fel = re.findall(r"\[SO\] MI (FEL .*)", (TMP / f"{steg}.log").read_text(encoding="utf-8", errors="replace")); print(steg, len(fel), "fel", fel[:5], flush=True)
    if steg == "ga" and ok:
        import ga; prof = TMP / "wb/profile/profile"; ok = prov.ga_koll(prov, prof) if hasattr(prov, "ga_koll") else ga.jamfor(prov, prof) is None
    return ok and not fel


def kor_mp():
    import mp; bygg("mp"); return mp.kor(K, TMP)


FRAM = {"brand": ["u_fram"], "stad": ["u_b_fram", "u_k_fram"], "nat": [f"u_{x}_fram" for x in "trsn"], "fyr": [f"u_{x}_fram" for x in "msob"], "verkstad": [f"u_{x}_fram" for x in "mgw"], "jakt": ["u_a_fram", "u_d_fram"], "loge": ["u_l_fram"], "mansard": [f"u_{x}_fram" for x in "rgv"], "enplan": [f"u_{x}_fram" for x in "rgwtu"]}
UTSNITT = {"brand": [(.49, .44, .60)], "stad": [(.49, .42, .70), (.50, .42, .70)], "nat": [(.50, .50, .62), (.51, .50, .62), (.545, .46, .78), (.53, .48, .64)], "fyr": [(.50, .47, .62), (.50, .50, .58), (.50, .50, .62), (.50, .49, .58)],
           "verkstad": [(.50, .48, .60), (.47, .45, .56), (.465, .48, .56)], "jakt": [(.50, .50, .56)] * 2, "loge": [(.50, .48, .62)], "mansard": [(.50, .48, .62)] * 3, "enplan": [(.50, .49, .62)] * 5}            # menybildens mitt och höjd som andelar av 4:3-bilden


def meny():
    """Game Masters menybilder ur steget ute: samma beskärning som för de andra objekten."""
    from PIL import Image
    import subprocess
    sys.path[:0] = [str(ROOT / "tools/gm"), str(ROOT / ".tmp/nyahus")]; import bildmeta          # importklass med färgrymd (#48, PR 52): i tools/gm när den är inne i main, tills dess en kopia i .tmp/nyahus
    d = bildmeta.REL; L = []
    for v, s, u in zip(RADER, FRAM.get(NAMN) or ["u_" + kort(Path(r[1]).stem) for r in RADER], UTSNITT.get(NAMN) or [(.50, .46, .62)] * len(RADER), strict=True):
        n = Path(v[1].split("}")[1]).stem; im = Image.open(TMP / f"shots/{s}.png").convert("RGB"); x0, y0, x1, y1 = K.VY; assert im.size == K.FONSTER, im.size
        h = y1 - y0; br, m = h * 4 // 3, (x0 + x1) // 2; p = SRC / d / f"{n}.tif"; p.parent.mkdir(parents=True, exist_ok=True); im.crop((X := round(m - br / 2 + br * (u[0] - u[2] / 2)), Y := round(y0 + h * (u[1] - u[2] / 2)), X + round(br * u[2]), Y + round(h * u[2]))).resize((400, 300), Image.LANCZOS).save(p); L.append(p)
        bildmeta.meta(p, guid=K.gid("BILD" + n)); p.with_suffix(".edds").unlink(missing_ok=True)
    shutil.rmtree(SRC / "Scripts", ignore_errors=True); las = K.WBQ / "wb.lock"; assert las.exists() and las.read_text(encoding="utf-8").split("|")[0].strip() == K.SESSION, "importen kräver kölåset"
    skriv(TMP / "import.txt", "".join(f"rebuild|{p}\n" for p in L)); K.gproj(False)          # rebuild, inte import_asset.py --texture: det skriver över .meta
    try: r = subprocess.run([K.PY, str(K.KIT / "wb.py"), "run", "--plugin", "WBB_ImportPlugin", "--module", "ResourceManager", "--project", str(SRC), "--input", str(TMP / "import.txt"), "--work", str(TMP / "imp_meny"), "--session", K.SESSION, "--timeout", "600", "--close-when-built", *[a for p in L for a in ("--expect-file", str(p.with_suffix(".edds")))], "--", "-wbbStay", "1"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    finally: K.gproj(True)
    fel = bildmeta.fel(L[0].parent); print(r.stdout[-1200:], r.stderr[-800:], "menybilder", len(L), "fel", fel, flush=True); return r.returncode == 0 and not fel


def inne(steg):
    """Kör stegen; låset hålls redan."""
    for s in ["flytt" if s == "lut" else s for s in steg]:                                   # lut fanns förut, nu provas bara plan mark
        ok = importera() if s == "import" else kor_mp() if s == "mp" else meny() if s == "meny" else spel(s); print("STEG", NAMN, s, "OK" if ok else "FEL", time.strftime("%H:%M:%S"), flush=True)
        if not ok: return 1
    return 0


def slot(steg, sedan=()):
    import subprocess
    upptaget = lambda: "ArmaReforgerWorkbench" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout          # kön är inget klartecken om någon annan (Garphyttan) har Workbench öppet
    borjan = os.environ.get("GO_EFTER") or time.strftime("%Y-%m-%dT%H:%M:%S"); ny = lambda: (K.WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace").strip().split("|")[-1] > borjan          # ett gammalt klartecken gäller inte
    while not K.M.min_tur() or not ny() or upptaget(): time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with K.wb.WorkbenchLock(K.WBQ / "wb.lock", K.SESSION):
            r = inne(steg)
            for h, st in sedan: print("HUS", h, flush=True); r |= subprocess.run([sys.executable, __file__, h, "inne", st]).returncode          # fler hus under samma lås
        return r
    finally:
        q = K.WBQ / "queue.txt"; q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != K.SESSION.encode())); print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); a = sys.argv[2:]
    raise SystemExit(slot(a[1].split(","), list(zip(a[2::2], a[3::2]))) if a[0] == "slot" else inne(a[1].split(",")) if a[0] == "inne" else not all(bygg(s) for s in prov.PLATS))
