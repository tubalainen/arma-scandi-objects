r"""Omklädd polisstation: hela Workbench-turen under ETT lås (könamn nordic-polisreskin). Återanvänder stegen i tools\sexhus\run_sexhus.py.

    python tools\polis_reskin\run.py mat,import,prefab,ljus,varld,bilder,test,gmrader,gmkopia,gmbilder,gmspel,gminstall
varld   egen testvärld Worlds\SO_Test_PolisVilla (undantas ur den publika modden): spelets station och vår bredvid varandra"""
import json, math, sys, time, types
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(ROOT / "tools/sexhus")); sys.dont_write_bytecode = True
import run_sexhus as B  # noqa: E402
B.SESSION, B.TMP, B.HERE = "nordic-polisreskin", ROOT / ".tmp/polis_reskin", HERE
B.VNAMN, B.VGUID = "SO_Test_PolisVilla", "5A07E57A11D1DA91"; B.VARLD = f"{{{B.VGUID}}}Worlds/{B.VNAMN}.ent"
HUS, SKYLT = "SO_Polishus_SE_Villa", ["SO_Polis_Vaggskylt_SE", "SO_Polis_Flaggskylt_SE"]
B.MODELLER = SKYLT; B.D = types.SimpleNamespace(HUS={HUS: {}}, PROPS=SKYLT); B.affischer = types.SimpleNamespace(A={}); B.NYA = r"SO_Polishus_SE_Villa|SO_Polis_(Vagg|Flagg)skylt_SE"
VAN = "{151CFDB2968ADB77}Prefabs/Structures/Houses/Villa/Villa_E_2I01/Villa_E_2I01_Police.et"
UTE = [("fram", (-9, 3.5, 21), (.42, .02, -.9)), ("entre", (3.6, 2.2, 14), (-.42, .08, -.9)), ("bak", (11, 4, -18), (-.55, .02, .83)), ("sida", (-22, 4, 3), (1, .02, -.08)), ("fjarr", (-60, 14, 110), (.48, -.07, -.87))]
INNE = [("i_hall", (-1.6, 1.8, 3.0), (.35, -.1, -.93)), ("i_celldorr", (.4, 1.7, -.3), (-.85, -.1, -.52)), ("i_cell", (-2.5, 1.75, -3.2), (-.86, -.16, .5)), ("i_cell2", (-6.4, 1.75, -.9), (.88, -.14, -.45)), ("i_kontor", (1.6, 1.85, 2.9), (.42, -.14, -.9)),
        ("i_kontor2", (5.4, 1.85, -3.3), (-.45, -.12, .88)), ("i_kok", (5.6, 1.8, 3.8), (-.85, -.1, .5)), ("i_chef", (5.4, 5.6, 2.2), (-.6, -.12, .8)), ("i_uppe", (1.5, 5.6, 1.1), (.7, -.12, -.7)), ("i_vapen", (.3, 5.6, -3.2), (-.97, -.1, .25))]


def varld():
    import utstallning as U
    P = json.loads((B.TMP / "prefabs.json").read_text()); g = U.Gata(); lager, plats, S = [], [], []
    for kort, ref, vyer in (("van", VAN, UTE[:4] + [v for v in INNE if v[0] in ("i_celldorr", "i_cell", "i_kontor")]), ("ny", P["hus"], UTE + INNE)):
        x, z, yaw, r = g.stall((-8.5, -.4, -5.5, 7.5, 13, 9.5), 0, 14.0); lo, hi = U.markspann(r); lyft = round(max(0, hi - U.mark(x, z) - .02), 3); y0 = U.mark(x, z) + lyft; t = math.radians(yaw)
        lager.append(f'SCR_DestructibleBuildingEntity SO_PV_{kort} : "{ref}" {{\n coords {x:.3f} {lyft} {z:.3f}\n angles 0 {yaw:.3f} 0\n}}\n')
        if kort == "ny":
            plats.append(dict(nr=1, namn=HUS, kv="handel", x=x, z=z, y=lyft, rel=True, yaw=yaw, ruta=[float(v) for v in r]))
        for n, p, d in vyer:
            a, e = ((q[0] * math.cos(t) + q[2] * math.sin(t), q[1], -q[0] * math.sin(t) + q[2] * math.cos(t)) for q in (p, d)); S.append(f"{kort}_{n}|{x + a[0]:.2f} {y0 + a[1]:.2f} {z + a[2]:.2f}|{e[0]:.3f} {e[1]:.3f} {e[2]:.3f}")
    klasser = "".join(f"  ENTResourceClass {k}{'' if k == 'PC' else ' : PC'} {{\n  }}\n" for k in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")); W = B.MOD / "Worlds"
    U.skriv(W / f"{B.VNAMN}.ent", f'SubScene {{\n Parent "{U.GM}"\n}}\n'); U.skriv(W / f"{B.VNAMN}.ent.meta", f'MetaFileClass {{\n Name "{B.VARLD}"\n Configurations {{\n{klasser} }}\n}}\n'); U.skriv(W / f"{B.VNAMN}_Layers/default.layer", "".join(lager))
    (B.TMP / "platser.json").write_text(json.dumps(plats), encoding="utf-8"); (B.TMP / "shots.txt").write_text("\n".join(S) + "\n", encoding="utf-8"); print(len(S), "bilder; hus vid", x, z, "vridning", yaw, "lyft", lyft)


def cell(mp=False):
    """Prova låset på celldörren i spelläget med celltestet i tools\\celler: en celldörr i vårt hus (huset står vridet, så karmens sida provas inte mot husets axlar)."""
    sys.path.insert(0, str(ROOT / "tools/celler")); namn = B.SESSION
    import run_celler as C, os
    C.SESSION = B.SESSION = os.environ["SO_SLOT"] = namn; C.TMP, C.HUS = B.TMP / "celltest", [HUS]; skriv, kod = C.skriv, C.testkod

    def vand(hus):                      # cellen ligger på karmens -Z här, i de egna husen på +Z: provet ställer gubbarna tvärtom och kollar sidan mot husets x-axel
        t = kod(hus)
        for a, b in (("vector ut = k[2];", "vector ut = -k[2];"), ("\t\t\tut = -k[2];", "\t\t\tut = k[2];"), ('" cellen pa karmens +Z", inne[2] > kant[2]', '" cellen pa karmens -Z", inne[0] > kant[0] && kant[0] < -2')):
            assert t.count(a) == 1, a
            t = t.replace(a, b)
        return t
    C.skriv, C.testkod = (lambda f, t: skriv(f, t.replace(" 2 Z\n", " 1 X\n") if f.name == "celltest.txt" else t)), vand
    if mp:
        return mpkor(C)
    C.celltest()


def mpkor(C):
    """Server och spelets klient på samma dator (UDP 2001): celltestets mp-prov, men med spelets polisstation och exakt den överskrivna celldörr som vårt hus har."""
    import re, utstallning as U
    t = (B.MOD / "Prefabs/Structures/Services/Nordic/SO_Polishus_SE_Villa.et").read_text(encoding="utf-8")
    bas, dorr = re.search(r'^SCR_DestructibleBuildingEntity : "([^"]+)"', t)[1], re.search(r'^  GenericEntity \{\n   ID "5572C8BE5DA39A3D"\n.*?^  \}\n', t, re.S | re.M)[0]; assert "SO_CellLockComponent" in dorr and "m_bCellOnMinusZ 1" in dorr
    hus = f'SCR_DestructibleBuildingEntity : "{bas}" {{\n ID "F0DBA538AC2A0552"\n {{\n{dorr} }}\n}}\n'; x, z = C.PLATS; STEG = 40
    lager = "".join(f'SCR_DestructibleBuildingEntity SO_D{i} : "{C.HUSREF}" {{\n coords {x + STEG * i:g} {U.mark(x + STEG * i, z):.3f} {z:g}\n}}\n' for i in (0, 1)); skriv, kod = C.skriv, C.testkod
    C.skriv = lambda f, s: skriv(f, hus if f.name == "SO_CellMpHus.et" else lager if f.name == "default.layer" else s)

    def glest(h):                       # husen är 15 m breda: 40 m mellan dörrarna i stället för 4, och bladet letas på alla djup
        s = kod(h)
        for a, b in (("QueryEntitiesBySphere(p, 12, Samla)", f"QueryEntitiesBySphere(p, {STEG * 3}, Samla)"), ("- p[0]) / 4)", f"- p[0]) / {STEG})"), ('p + "8 0 0"', f'p + "{STEG * 2} 0 0"'),
                     ("\t\t\talla.Insert(e);\n\t\t\tIEntity c = e.GetChildren();", "\t\t\tif (!SCR_DestructibleBuildingEntity.Cast(e))\n\t\t\t\tcontinue;\n\t\t\tAllaBarn(e, alla);\n\t\t\tIEntity c;"),
                     ("\tstatic void MpHitta()\n", "\tstatic void AllaBarn(IEntity e, array<IEntity> ut)\n\t{\n\t\tIEntity c = e.GetChildren();\n\t\twhile (c)\n\t\t{\n\t\t\tif (!ut.Contains(c))\n\t\t\t\tut.Insert(c);\n\t\t\tAllaBarn(c, ut);\n\t\t\tc = c.GetSibling();\n\t\t}\n\t}\n\n\tstatic void MpHitta()\n"),
                     ("while (c && djup < 4)", "while (c && djup < 0)")):
            assert s.count(a) == 1, a
            s = s.replace(a, b)
        return s
    C.testkod = glest
    if "--torrmp" in sys.argv:
        (B.TMP / "mp_torr.c").write_text(glest(C.HUSREF), encoding="utf-8"); (B.TMP / "mp_torr.et").write_text(hus + lager, encoding="utf-8"); return
    C.mp()


G = [B.PY, HERE / "gen.py"]
B.STEG |= {"mat": lambda: B.must(G), "prefab": lambda: B.must(G + ["--prefab"]), "varld": varld, "cell": cell, "mp": lambda: cell(True)}
if __name__ == "__main__":
    if sys.argv[1] == "torr":
        B.MOD = B.TMP / "mod"; varld(); raise SystemExit
    if "--torrmp" in sys.argv:
        cell(True); raise SystemExit
    steg = sys.argv[1].split(","); assert all(s in B.STEG for s in steg), steg
    while not B.min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with B.wb.WorkbenchLock(B.WBQ / "wb.lock", B.SESSION):
            for s in steg:
                t0 = time.time()
                try:
                    B.STEG[s](); print(f"== {s}: OK, {time.time() - t0:.0f} s", flush=True)
                except Exception as ex:
                    print(f"== {s}: FEL {ex!r}, {time.time() - t0:.0f} s", flush=True)
                    if s != "bilder":
                        break
    finally:
        raw = (B.WBQ / "queue.txt").read_bytes().splitlines(keepends=True); (B.WBQ / "queue.txt").write_bytes(b"".join(r for r in raw if r.split(b"|")[0].strip() != B.SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
