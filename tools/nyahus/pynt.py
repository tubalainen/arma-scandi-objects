r"""Befintliga prefabs (våra och spelets) till förhandsbilderna, med materialbyten genom arvet.   python tools\nyahus\pynt.py <prefab.et> [fler]   -> .tmp\nyahus\pynt.json och spelmat.json"""
import json, re, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import spelmat as S
import vanilj as V


def byten(rel):
    up, _ = V.prefabtrad(rel); K = byten(up) if up else {}; d = V.data(rel)
    for a, b in re.findall(r'MaterialAssignClass[^{]*(?:"\{[0-9A-F]+\}" )?\{\s*SourceMaterial "([^"]+)"\s*AssignedMaterial "([^"]+)"', d.decode("utf-8", "replace") if d else ""): K[a] = b
    return K


if __name__ == "__main__":
    f = V.ROOT / ".tmp/nyahus/pynt.json"; A = json.loads(f.read_text()) if f.exists() else {}; ny = [a for a in sys.argv[1:]]; xs = set()
    for a in ny:
        L = V.scen(a, djup=3); A[a] = L; xs |= {o["xob"] for o in L if o["xob"]}
    with ProcessPoolExecutor(5) as ex: N = dict(zip(sorted(xs), ex.map(V.mesh, sorted(xs))))
    E = set()
    for a in ny:
        for o in A[a]:
            o["npz"] = N.get(o["xob"]); o["byt"] = byten(o["ref"]) if o.get("ref") else {}; E |= set(o["byt"].values())
            if o["npz"]: E |= {m[1] for m in json.loads(str(np.load(o["npz"])["mats"]))}
        P = [np.load(o["npz"])["P"] @ np.array(o["R"]).T + o["p"] for o in A[a] if o["npz"]]
        if P: P = np.vstack(P); print(a.split("/")[-1], len(A[a]), P.min(0).round(2), P.max(0).round(2))
        else: print(a.split("/")[-1], "INGEN GEOMETRI")
    f.write_text(json.dumps(A)); g = V.ROOT / ".tmp/nyahus/spelmat.json"; M = json.loads(g.read_text())
    with ProcessPoolExecutor(5) as ex: M.update(ex.map(S.en, sorted(E - set(M))))
    g.write_text(json.dumps(M))
