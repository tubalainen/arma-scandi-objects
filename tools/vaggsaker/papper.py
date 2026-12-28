r"""Pappersgranskning utan Workbench: väggsaker som krockar med varandra eller har möbler i eller nära framför sig (lådor ur .xob).
    python tools\vaggsaker\papper.py [hus,...]"""
import re, sys
import numpy as np
import platt as P
EJ = re.compile(r"Carpet|Matta|Light|Lamp|Probe|_base|DoorSet|/Doors/|/Windows/", re.I)


def saker(hus):
    d = P.delar(P.rel(hus)); rot = d[0]
    v = [x for x in d if P.VAGG.search(x["arv"]) and x["b"] and "Flagga" not in x["arv"]]
    return d, v


def lokal(a, x):
    """Lådan för x i a:s koordinater (meter), a:s framsida z=0."""
    b = np.array(x["b"]).reshape(2, 3); h = np.array([[b[i & 1][0], b[i >> 1 & 1][1], b[i >> 2 & 1][2]] for i in range(8)]) * x["s"]
    q = (h @ x["R"].T + x["t"] - a["t"]) @ a["R"]; q[:, 2] -= a["b"][5] * a["s"]
    return q.min(0), q.max(0)


def namn(x):
    return x["arv"].rsplit("/", 1)[-1][:-3]


def granska(hus):
    d, v = saker(hus); ut = []
    for a in v:
        A = np.array(a["b"]) * a["s"]; yta = (A[3] - A[0]) * (A[4] - A[1])
        for x in d[1:]:
            if x is a or not x["b"] or EJ.search(x["arv"]) or abs(x["t"] - a["t"]).max() > 4 or x["vag"][:len(a["vag"])] == a["vag"] or a["vag"][:len(x["vag"])] == x["vag"]:
                continue
            lo, hi = lokal(a, x); ox, oy = min(hi[0], A[3]) - max(lo[0], A[0]), min(hi[1], A[4]) - max(lo[1], A[1])
            if ox <= .01 or oy <= .01 or hi[2] < -.12 or lo[2] > .6:
                continue
            if "NoticeBoardCork" in a["arv"] + x["arv"] and "Anslag" in a["arv"] + x["arv"]:
                continue
            ut.append((a, x, ox * oy / yta, lo[2], hi[2]))
    return v, ut


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); n = 0
    for h in (sys.argv[1].split(",") if len(sys.argv) > 1 else P.HUS):
        if h in ("SO_Villa60_PanelBrun", "SO_Garage_Gul", "SO_Skola_Tegel_UtanKlotter", "SO_Bensinstation_Mackapar"):
            continue
        v, ut = granska(h); print(f"## {h}: {len(v)} väggsaker, {len({id(a) for a, *_ in ut})} med något över eller framför")
        for a, x, del_, z0, z1 in sorted(ut, key=lambda r: -r[2]):
            print(f"  {namn(a)} {np.round(a['t'], 2)} <- {namn(x)} täcker {del_:.0%}, {z0:+.2f}..{z1:+.2f} m framför"); n += 1
    print(n)
