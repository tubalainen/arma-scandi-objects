r"""Alla delar i ett hus med läge i husets egna koordinater, utan Workbench (delar som sitter på socklar i dörrkarmar får karmens läge).
    python tools\vaggsaker\platt.py          listar alla sorters väggsaker och hur många det finns"""
import math, re, sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; MOD = ROOT / "mod/SkandinaviskaObjekt"
sys.path[:0] = [str(ROOT / "tools/gm"), str(ROOT / "tools/objektlista"), str(ROOT.parent / "workbench-api-baseline/tools")]
import gen_objektlista as G, gor_e  # noqa: E401,E402
HUS = """SO_Radhus_4 SO_Lamellhus_3van SO_FarmHouse_E_1L01_Falu SO_House_Wooden_E_1I01_Falu SO_Villa60_PanelGul SO_Villa60_PanelBrun SO_Villa60_TegelRod
SO_Garage_Vit SO_Garage_Gul SO_Friggebod_Falu SO_Forrad_Falu SO_Forrad_Liten_Falu SO_Vedbod_Falu SO_Carport_01 SO_Dass_01 SO_Ladugard_01 SO_Maskinhall_Falu SO_Fabrik SO_Vattentorn_Svamp SO_Vattentorn_Tegel
SO_Skola_Tegel SO_Skola_Tegel_UtanKlotter SO_Kyrka_Landsort SO_Lanthandel_01 SO_Bensinstation_Butik SO_Bensinstation_Mackapar SO_Korvkiosk_01 SO_Station_01 SO_Telefonkiosk_01 SO_Sjobod_01 SO_Bathus_01
SO_Systembolaget_01 SO_Polishus_SE SO_Polishus_SE_Villa""".split()
VAGG = re.compile(r"/(SO_(Tavla|Affisch|Skola_Text|Skola_Anslag|Kyrkkonst|Reklam|Skylt)\w*|\w*(Graffiti|NoticeBoard|Poster|Painting|WallMap|ClockWall|Mirror|Calendar|Whiteboard|Blackboard|Chalkboard|Sign|Flag|Trophy|Antler|Bulletin)\w*)\.et$", re.I)


def rot(v):          # motorn: plus i första talet lyfter +z (sett på gitarren i radhuset)
    p, y, r = (math.radians(float(x)) for x in v)
    cy, sy, cp, sp, cr, sr = math.cos(y), math.sin(y), math.cos(p), math.sin(p), math.cos(r), math.sin(r)
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); P = np.array([[1, 0, 0], [0, cp, sp], [0, -sp, cp]]); Z = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    return Y @ P @ Z


@lru_cache(None)
def grans(x):
    b = x
    try:
        return G.bounds(x)
    except Exception:
        return None


def delar(rel, fasten=False):
    """fasten: delar på husmodellens fästpunkter (element, dörrar, fönster) hamnar där spelet sätter dem; annars i nollpunkten som förut"""
    ut = []
    if fasten: from ben import ben

    def ga(n, R, t, s, rot_, vag, upp=""):
        p = n["prop"]; piv = n["komp"].get("Hierarchy", {}).get("PivotID", "").strip('"').lower(); saknas = False
        if fasten and piv and piv != "scene_root":
            q = ben(upp).get(piv) if upp else None; saknas = q is None
            if q: t = t + R @ q[0] * s; R = R @ q[1]
        if not rot_:
            c = np.array([float(x) for x in p.get("coords", "0 0 0").split()]); t = t + R @ c * s
            R = R @ rot(p.get("angles", "0 0 0").split()); s = s * float(p.get("scale", 1))
        o = n["komp"].get("MeshObject", {}).get("Object", "").partition("}")[2]
        ut.append(dict(arv=n["arv"] or "", id=n["id"], R=R, t=t, s=s, xob=o, b=grans(o) if o else None, vag=vag + [n["id"]], piv=piv, saknas=saknas, komp=n["komp"]))
        for b in n["barn"]:
            ga(b, R, t, s, False, vag + [n["id"]], o)
    ga(gor_e.las(rel), np.eye(3), np.zeros(3), 1.0, True, [])
    return ut


def rel(namn):
    return next((MOD / "Prefabs").rglob(namn + ".et")).relative_to(MOD).as_posix()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); tot = Counter()
    for h in HUS:
        d = delar(rel(h)); c = Counter(re.sub(r"_P_\w+", "_P_*", x["arv"].rsplit("/", 1)[-1][:-3]) for x in d if VAGG.search(x["arv"])); tot += c
        print(h, len(d), sum(c.values()), dict(c.most_common(60)))
    print(sum(tot.values()))
