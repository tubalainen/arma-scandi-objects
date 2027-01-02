r"""Workbench-prov av tre förbättringar: ärende 80 (ruinernas material), 57 (slitaget på långt håll), 91 (gräset vid minnet, lyktans ögla). Modden läses ur arbetsträdet, aldrig ur den delade mappen.

    python tools\miljo\prov_forb.py <arbetsträd> torr  <steg,...>             bygger provaddonet och planen, ingen Workbench
    python tools\miljo\prov_forb.py <arbetsträd> slot  <steg,...> <minuter>   egen rad i kön (miljövariabeln KONAMN), sedan stegen under ett lås
Steg: ruin, mpr80 | import, station | fore57, import, efter57 | import, lykta, mpr91. import bygger om de .fbx som grenen har ändrat mot main. Bygger på tools\feedback\run_wb.py i samma träd."""
import json, os, re, subprocess, sys, time
from pathlib import Path
TRA = Path(sys.argv[1]).resolve(); sys.dont_write_bytecode = True
_a, sys.argv = sys.argv, sys.argv[:1]
sys.path[:0] = [str(TRA / "tools/feedback")]; sys.path.append(r"Q:\Claude\workbench-api-baseline\tools")
import types  # noqa: E402,E401
_f = TRA / "tools/feedback/run_wb.py"; _k, _n = re.subn(r"(?m)^DELAD = .*$", "DELAD = Path(r'Q:/Claude/skandinaviska objekt/mod/SkandinaviskaObjekt/Worlds/SO_Test_GM.ent')      # läses bara", _f.read_text(encoding="utf-8")); assert _n == 1      # arbetsträden ligger inte under den delade mappen
R = types.ModuleType("run_wb"); R.__file__ = str(_f); sys.modules["run_wb"] = R; exec(compile(_k, str(_f), "exec"), R.__dict__)
sys.argv = _a
K, prov = R.K, R.prov
assert os.environ.get("KONAMN", "").startswith("nordic-forb"), "sätt KONAMN=nordic-forb<n>: utan den används en annan tråds namn i kön"
assert K.MOD == TRA / "mod/SkandinaviskaObjekt", K.MOD
ref = lambda r: re.search(r'Name "([^"]+)"', K.ren(K.MOD / (r + ".meta")))[1]
MILJO = "Prefabs/Structures/Cultural/Nordic/Miljo/SO_{}.et"
HART = (1475, 2885)                                                          # flygfältets betong, samma yta som i de tidigare proven
vy = lambda n, namn, v, t=2500, cmd="kam": [f"{t} {cmd} {n} {v}", f"900 bild {namn}"]

# ---- ärende 80
RUIN = {"kyrka": ("Kyrka_Landsort", 18, {"fram": "14 4 32 0 5 0", "nara": "8 1.8 17 0 1.5 6", "bak": "-14 4 -30 0 4 0", "sida": "24 2.5 4 0 2 0"}), "gard": ("FarmHouse_E_1L01_Falu", 16, {"fram": "10 3 22 -2 2 0", "nara": "3 1.8 15 -1 1.2 4", "bak": "-14 3 -20 -2 2 0", "sida": "17 2.5 3 0 1.5 0"}),
        "station": ("Station_01_Rod", 24, {"fram": "18 4 30 0 2 0", "nara": "9 1.8 13 4 1.2 2", "bak": "-18 4 -30 0 2 0", "sida": "28 3 3 10 1.5 0"}), "ggul": ("Garage_Gul", 9, {"fram": "5 2 12 0 1 0", "nara": "1.8 1.6 8.5 0 .7 3", "bak": "-5 2 -11 0 1 0"}), "gvit": ("Garage_Vit", 9, {"fram": "5 2 12 0 1 0", "nara": "1.8 1.6 8.5 0 .7 3", "bak": "-5 2 -11 0 1 0"})}
KARM = "DoorFrame_Village_E_A_EXT"                                           # ytterkarmens modell är samma åt båda hållen
DORR = {"v1": ("Verkstad_01", 2, "-8.5 1.75 14 0 1.9 0"), "v2": ("Verkstad_02", 1, "11 1.75 7.5 0 1.8 0"), "v3": ("Verkstad_03", 2, "-10.5 1.8 16 0 2.4 -.5")}
ruin = []
for i, (k, (n, _, V)) in enumerate(RUIN.items()):
    ruin += vy(k, f"r_{k}_fore", V["fram"], 6000, "kamv") + [f"300 riv {k}", "17000 kvar %s rivet" % k, f"300 ruiner {k}"]
    for s, v in V.items():
        ruin += vy(k, f"r_{k}_{s}", v, cmd="kamv")
    for d in (70, 130, 260):                                                 # det enkla ruinnätet på långt håll har eget material
        ruin += vy(k, f"r_{k}_{d}m", f"{d * .35:g} {3 + d * .05:g} {d * .94:g} 0 2 0", 3000, "kamv")
for k, (n, D, v) in DORR.items():
    ruin += vy(k, f"d_{k}_fram", v, 6000) + [f"300 lista {k} delar"]
    for d in range(D):
        for s, q in (("ut", "0 1.3 2.4 0 1.1 0"), ("in", "0 1.3 -2.4 0 1.1 0"), ("snett", "1.0 1.6 1.1 .3 1.3 0"), ("snett2", "-1.0 1.6 -1.1 -.3 1.3 0")):
            ruin += [f"2500 kamnr {k} {KARM} {d} {q}", f"900 bild d_{k}_{d}_{s}"]
for k in ("s1", "s2"):
    ruin += vy(k, f"b_{k}_hel", "1.0 1.2 1.9 0 .45 0", 5000) + vy(k, f"b_{k}_nara", ".55 .85 .75 .2 .45 0") + vy(k, f"b_{k}_bak", "-.9 1.1 -1.5 0 .5 0")
prov.STEG["ruin"] = {"plats": [f"{k} {n} 0.5 205 {r}" for k, (n, r, _) in RUIN.items()] + [f"{k} {n} 0.5 205 12" for k, (n, *_) in DORR.items()] + ["s1 Parksoffa_01_Sliten 0.5 205 5", "s2 Parksoffa_01 0.5 205 5"], "plan": ["3000 vader Clear"] + ruin}
SV = {**RUIN["station"][2], "nara2": "-9 1.8 13 -4 1.2 2", "ovan": "10 9 16 0 1 0", "mitt": "3 2.6 9 4 2.2 -4", "bak2": "-6 3 -11 0 1.5 0", "bak3": "8 3 -11 4 1.5 0"}      # stationen igen utan de svävande bitarna, när röken har lagt sig
prov.STEG["station"] = {"plats": ["station Station_01_Rod 0.5 205 24"], "plan": ["3000 vader Clear"] + vy("station", "s_fore", SV["fram"], 6000, "kamv") + ["300 riv station", "60000 kvar station rivet", "300 ruiner station"] + [r for s, v in SV.items() for r in vy("station", f"s_{s}", v, cmd="kamv")]}
prov.STEG["mpr80"] = {"plats": [f"{k} {n} 0.5 205 12" for k, (n, *_) in RUIN.items()], "plan": []}

# ---- ärende 57: samma kameror framifrån som i de gamla proven
SLIT = {"nt": ("Natstation_01", "-6.5 13.5 4.7"), "nr": ("Natstation_02", "6.5 13.5 4.7"), "ns": ("Stallverk_01", "-9 19 2.6"), "nn": ("Stallverk_02", "10 19 4.6"), "sb": ("Stadshus_01", "-8.5 21 5"), "sk": ("Stadshus_02", "8.5 20 4.7"),
        "vm": ("Verkstad_01", "-8.5 14 1.9"), "vg": ("Verkstad_02", "11 7.5 1.8"), "vw": ("Verkstad_03", "-10.5 16 2.4"), "fm": ("Fyr_01", "-16 52 16.5"), "fs": ("Fyr_02", "13 40 12.4"), "fo": ("Fyr_03", "-15 40 14.4"), "fb": ("Fyr_04", "-6.5 15.5 4.8"), "ja": ("Jakttorn_01", "5 9 3.5"), "jb": ("Jakttorn_02", "5 9 3.5")}


def plan57(nar):
    L = ["3000 vader Clear", "500 vind 0"]
    for k, (n, v) in SLIT.items():
        x, z, h = map(float, v.split()); l = (x * x + z * z) ** .5
        for j, d in enumerate((12, 30, 60, 110, 200, 350)):
            L += vy(k, f"{nar}_{k}_{d}", f"{x / l * d:.2f} {2 + d * .06:.2f} {z / l * d:.2f} 0 {h} 0", 6000 if not j else 2500)
    L += ["300 plats nt %d %d" % HART, f"4000 kopior nt 24 {ref('Prefabs/Structures/Houses/Nordic/Nat/SO_Stallverk_02.et')}"]
    for varv in (1, 2, 3):
        for d in (40, 90, 180):
            L += [f"5000 mark nt 0 {6 + d * .08:g} {-d - 35} 0 3 0", f"3600 mat {nar}_{d}m_{varv}"] + ([f"600 bild {nar}_fps_{d}"] if varv == 1 else [])
    return {"plats": [f"{k} {n} 0.5 {(205, 120, 300, 30)[i % 4]} 14" for i, (k, (n, _)) in enumerate(SLIT.items())], "plan": L}


# ---- ärende 91
def plan91():
    st = lambda n: f"300 stall T1 205 {ref(MILJO.format(n))}"
    L = ["3000 vader Clear", "500 vind 3", "300 plats T1 %d %d" % HART, st("Sjomansminne")]
    for i, v in enumerate(("1.7 1.7 4.4 0 .9 0", ".9 .8 1.5 .2 .1 .5", "-.9 .5 1.6 -.3 .06 .7", ".6 .4 -1.6 .1 .06 -.5", "0 .35 1.9 0 .06 .9", "1.9 .5 .3 .7 .06 0", "-1.9 .5 .2 -.7 .06 0", "0 3.2 .9 0 0 .1")):
        L += vy("T1", f"m_{i}", v, 5000 if not i else 2500)
    L += ["2500 vind 12", "2000 kam T1 .9 .8 1.5 .2 .1 .5"] + [f"600 bild m_vind_{i}" for i in range(3)] + ["500 vind 3"]
    KROK = ("1.35 1.25 2.55 .17 .80 0", ".55 1.62 .75 .28 1.42 0", ".52 1.52 .26 .322 1.455 0", ".10 1.50 -.28 .322 1.455 0")
    for i in range(1, 6):
        L += [st(f"Kraftlykta_{i}")]
        for j, v in enumerate(KROK):
            L += vy("T1", f"l{i}_{j}", v, 4500 if not j else 2000)
    for f in (1, 12):
        L += [st("Kraftlykta_2"), f"3000 vind {f}", f"2500 kam T1 {KROK[2]}"] + [f"370 bild v{f}_nara_{i}" for i in range(8)] + [f"2000 kam T1 {KROK[1]}"] + [f"370 bild v{f}_hel_{i}" for i in range(4)]
    for k, n in (("st", "Kraftlyktor"), ("li", "Kraftlyktor_Lina")):
        L += [st(n)] + vy("T1", f"{k}_hel", "1.8 1.7 6.0 0 2.0 0", 4500)
        for i in range(1, 6):                                                # närbild av varje lykta i raden, letas upp efter modellens namn
            L += [f"1800 kamnr T1 Kraftlykta_ {i - 1} .22 .10 .42 0 -.02 0", f"700 bild {k}_{i}", f"1500 kamnr T1 Kraftlykta_ {i - 1} -.06 .05 -.26 0 -.01 0", f"700 bild {k}_{i}_bak"]
        L += ["200 kam T1 1.0 2.1 1.4 .4 1.95 0"] + [f"370 bild {k}_vind_{i}" for i in range(4)]
    L += [st("Kraftlykta_2"), "2500 kam T1 1.35 1.25 2.55 .17 .80 0", "900 riv T1", "5000 bild riv_lykta", "300 kvar T1 rivet"]
    return {"plats": ["T1 Kraftlykta_1 0.5 205 5"], "plan": L}


FUNK = """\tstatic void FbVind(float fbf)
\t{
\t\tChimeraWorld fbw = ChimeraWorld.CastFrom(GetGame().GetWorld());
\t\tif (!fbw || !fbw.GetTimeAndWeatherManager())
\t\t\treturn;
\t\tfbw.GetTimeAndWeatherManager().SetWindDirectionOverride(true, 60);
\t\tfbw.GetTimeAndWeatherManager().SetWindSpeedOverride(true, fbf);
\t\tSay("VIND " + fbf.ToString());
\t}

\tstatic void FbVader(string fbn)
\t{
\t\tChimeraWorld fbw = ChimeraWorld.CastFrom(GetGame().GetWorld());
\t\tif (fbw && fbw.GetTimeAndWeatherManager())
\t\t\tfbw.GetTimeAndWeatherManager().ForceWeatherTo(true, fbn);
\t}

\tstatic IEntity FbStall(vector fbp, float yaw, ResourceName res)
\t{
\t\tEntitySpawnParams fbs = new EntitySpawnParams();
\t\tfbs.TransformMode = ETransformMode.WORLD;
\t\tMath3D.AnglesToMatrix(Vector(yaw, 0, 0), fbs.Transform);
\t\tfbp[1] = Y(fbp[0], fbp[2]);
\t\tfbs.Transform[3] = fbp;
\t\tIEntity fbe = GetGame().SpawnEntityPrefab(Resource.Load(res), GetGame().GetWorld(), fbs);
\t\tif (!fbe)
\t\t\tSay("FEL inte utsatt " + res);
\t\treturn fbe;
\t}

\tstatic void FbKamnr(IEntity hus, array<string> fbv)
\t{
\t\tarray<IEntity> fbl = {};
\t\tAlla(hus, fbl);
\t\tint fbn;
\t\tforeach (IEntity fbx : fbl)
\t\t{
\t\t\tif (!fbx.GetVObject() || !fbx.GetVObject().GetResourceName().Contains(fbv[3]))
\t\t\t\tcontinue;
\t\t\tif (fbn == fbv[4].ToInt())
\t\t\t{
\t\t\t\tKam(fbx.CoordToParent(Vec(fbv, 5)), fbx.CoordToParent(Vec(fbv, 8)));
\t\t\t\treturn;
\t\t\t}
\t\t\tfbn++;
\t\t}
\t\tSay("FEL ingen del " + fbv[3] + " nr " + fbv[4] + ", antal " + fbn.ToString());
\t}

\t// vilken ruinprefab som kom fram: modellen är samma i alla färger
\tstatic void FbRuiner(int i)
\t{
\t\ts_aFunna.Clear();
\t\tGetGame().GetWorld().QueryEntitiesBySphere(s_aPos[i], 17, Samla);
\t\tforeach (IEntity fbx : s_aFunna)
\t\t{
\t\t\tif (fbx.GetPrefabData() && fbx.GetPrefabData().GetPrefabName().Contains("Ruin"))
\t\t\t\tSay("RUIN " + PLATS[i] + " " + fbx.GetPrefabData().GetPrefabName());
\t\t}
\t}

\t// punkt i objektets koordinater från den plats där det ställdes ut: huset sjunker när det rasar
\tstatic vector FbLage(int i, vector q)
\t{
\t\tarray<string> fbv = {};
\t\tPLATS[i].Split(" ", fbv, true);
\t\tvector fbm[4];
\t\tMath3D.AnglesToMatrix(Vector(fbv[3].ToFloat(), 0, 0), fbm);
\t\treturn s_aPos[i] + fbm[0] * q[0] + fbm[1] * q[1] + fbm[2] * q[2];
\t}

"""
CMD = """\t\telse if (v[1] == "vind")
\t\t\tFbVind(v[2].ToFloat());
\t\telse if (v[1] == "vader")
\t\t\tFbVader(v[2]);
\t\telse if (v[1] == "kamv" && i >= 0)
\t\t\tKam(FbLage(i, Vec(v, 3)), FbLage(i, Vec(v, 6)));
\t\telse if (v[1] == "mark" && i >= 0)
\t\t\tKam(s_aPos[i] + Vec(v, 3), s_aPos[i] + Vec(v, 6));
\t\telse if (v[1] == "plats" && i >= 0)
\t\t\ts_aPos[i] = Vector(v[3].ToFloat(), Y(v[3].ToFloat(), v[4].ToFloat()), v[4].ToFloat());
\t\telse if (v[1] == "stall" && i >= 0)
\t\t{
\t\t\tif (s_aEnt[i])
\t\t\t\tSCR_EntityHelper.DeleteEntityAndChildren(s_aEnt[i]);
\t\t\ts_aEnt[i] = FbStall(s_aPos[i], v[3].ToFloat(), v[4]);
\t\t}
\t\telse if (v[1] == "kopior" && i >= 0)
\t\t{
\t\t\tfor (int fbk = 0; fbk < v[3].ToInt(); fbk++)
\t\t\t{
\t\t\t\tint fbr = fbk / 6;
\t\t\t\tint fbc = fbk - fbr * 6;
\t\t\t\tFbStall(s_aPos[i] + Vector((fbc - 2.5) * 17, 0, (fbr - 1.5) * 16), 180, v[4]);
\t\t\t}
\t\t}
\t\telse if (v[1] == "kamnr" && i >= 0 && s_aEnt[i])\t\t// som kamdel, men delen med ett visst nummer
\t\t\tFbKamnr(s_aEnt[i], v);
\t\telse if (v[1] == "ruiner" && i >= 0)
\t\t\tFbRuiner(i);
"""
MP91 = ["Kraftlykta_2", "Kraftlykta_1", "Kraftlykta_3", "Kraftlykta_4", "Kraftlykta_5", "Kraftlyktor", "Kraftlyktor_Lina", "Sjomansminne"]
prov.STEG["mpr91"] = {"plats": [f"{n} {n} 0.5 205 5" for n in MP91], "plan": []}
_bygg = R.bygg


def bygg(steg):
    if steg in ("fore57", "efter57"):
        prov.STEG[steg] = plan57(steg[:-2])
    if steg == "lykta":
        prov.STEG[steg] = plan91()
    _bygg(steg)
    f = K.SRC / "Scripts/Game/SO_ForskProv.c"; c = f.read_text(encoding="utf-8")
    for a, b in (("\tstatic void Kollision()\n", FUNK), ('\t\telse if (v[1] == "kvar" && i >= 0)\n', CMD)):
        assert c.count(a) == 1, a
        c = c.replace(a, b + a)
    if steg == "mpr91":                                                      # små saker: tätare, och spelaren alldeles intill den första lyktan
        for a, b, n in (("MpPlats(i), 22, Samla", "MpPlats(i), 9, Samla", 2), ("DistanceXZ(a, p) < 50", "DistanceXZ(a, p) < 25", 1), ('"-17 0 -8" + Vector(-1.5 * id, 0, 2 * id)', '"-2.0 0 -0.9" + Vector(-0.4 * id, 0, 0.5 * id)', 1)):
            assert c.count(a) == n, (a, c.count(a))
            c = c.replace(a, b)
    K.skriv(f, c)


R.bygg = bygg


def inne(steg):
    """Ett steg i taget, slut vid första felet: går inte före-bilderna får importen inte skriva över de gamla modellerna."""
    for s in steg:
        if s == "import":                                                    # har Workbench redan byggt om något är före-bilderna inte av de gamla modellerna
            if subprocess.run(["git", "-C", str(TRA), "diff", "--quiet", "HEAD", "--", "*.xob"]).returncode:
                print("AVBRYTER: .xob är redan ändrade före importen", flush=True); return 1
        if R.inne([s]):
            return 1
        if s != "import" and not s.startswith("mp") and re.search(r"\[SO\] MI FEL|Can't compile|SCRIPT +\(E\)", (R.TMP / f"{s}.log").read_text(encoding="utf-8", errors="replace")):
            print("OBS: fel i loggen för", s, flush=True)
    return 0


def slot(steg, minuter):
    K.vanta_tur("Swedish Objects forbattringar (PR 93, 95, 97): " + "+".join(steg) + ", ur eget arbetstrad, den delade modden ror jag inte", minuter); print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        if K.fonster.oppna():
            print("ett spelfönster är redan öppet, avbryter"); return 3
        with K.wb.WorkbenchLock(K.WBQ / "wb.lock", K.SESSION):
            return inne(steg)
    finally:
        q = K.WBQ / "queue.txt"; q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != K.SESSION.encode())); print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    S = sys.argv[3].split(",")
    if "import" in S:
        fb = [x for x in subprocess.run(["git", "-C", str(TRA), "diff", "--name-only", "origin/main...HEAD"], capture_output=True, text=True, check=True).stdout.splitlines() if x.endswith(".fbx")]
        (TRA / ".tmp/fb").mkdir(parents=True, exist_ok=True); (TRA / ".tmp/fb/imp.json").write_text(json.dumps([fb, []])); print("import:", len(fb), "modeller")
    if sys.argv[2] == "torr":
        [R.bygg(s) for s in S if s != "import"]
    else:
        raise SystemExit(slot(S, int(sys.argv[4])))
