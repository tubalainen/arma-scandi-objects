r"""Rättade lägen för väggsaker (tavlor, affischer, klotter, skyltar). Listan rattat.json gäller före generatorernas ritningar.

rattat.json: {prefabfil: {barnets ID: {"namn", "fran": "x y z", "till": "x y z", "angles": "p y r", "scale": tal, "bort": true, "arvt": true}}}, i modfilens färdiga
(vridna) koordinater. Generatorerna anropar satt(rel, text) sist i sin write(). En rättning görs bara när saken står kvar på "fran":
har ritningen flyttat den gäller ritningen, och det skrivs ut.
    python tools\vaggsaker\ratta.py <moddmapp> [--skriv]"""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; FIL = HERE / "rattat.json"


def tal(s):
    return [float(x) for x in s.split()]


def satt(rel, text, tyst=False):
    rel = str(rel).replace("\\", "/")
    alla = json.loads(FIL.read_text(encoding="utf-8")).get(rel) if FIL.exists() else None
    if not alla:
        return text
    rader = text.split("\n")
    for gid, r in alla.items():
        i = next((k for k, l in enumerate(rader) if l.strip() == f'ID "{gid}"'), None)
        if i is None:
            if not r.get("bort") and not tyst:
                print(f"RATTA {rel}: {r['namn']} {gid} finns inte längre")
            continue
        ind = rader[i][:len(rader[i]) - len(rader[i].lstrip())]; j = i
        while not (rader[j].startswith(ind[:-1] + "}") and len(rader[j]) - len(rader[j].lstrip()) == len(ind) - 1):
            j += 1
        c = next((k for k in range(i, j) if rader[k].startswith(ind + "coords ")), None); nu = tal(rader[c].split(None, 1)[1]) if c is not None else None
        if c is None and r.get("arvt"):                             # ärvd del: läget står i vanilla, här läggs ett eget till
            rader[j:j] = [f"{ind}coords {r['till']}"] + ([f"{ind}angles {r['angles']}"] if "angles" in r else []); continue
        nara = lambda t: nu is not None and max(abs(a - b) for a, b in zip(nu, tal(t))) < .002
        if not nara(r["fran"]) and not ("till" in r and nara(r["till"])):
            if not tyst:
                print(f"RATTA {rel}: {r['namn']} {gid} har flyttats till {nu}, rättningen gäller inte")
            continue
        if r.get("bort"):
            del rader[i - 1:j + 1]
            continue
        ny = [l for k, l in enumerate(rader[i:j]) if not (l.startswith(ind + "coords ") or ("angles" in r and l.startswith(ind + "angles ")) or ("scale" in r and l.startswith(ind + "scale ")))]
        p = next(k for k, l in enumerate(rader[i:j]) if l.startswith(ind + "coords "))
        satts = [f"{ind}coords {r['till']}"] + ([f"{ind}angles {r['angles']}"] if "angles" in r else []) + ([f"{ind}scale {r['scale']}"] if "scale" in r else [])
        rader[i:j] = ny[:p] + satts + ny[p:]
    return "\n".join(rader)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); mod, n = Path(sys.argv[1]), 0
    for rel in json.loads(FIL.read_text(encoding="utf-8")):
        f = mod / rel; b = f.read_bytes(); t = b.decode("utf-8"); crlf = "\r\n" in t; ny = satt(rel, t.replace("\r\n", "\n")); ny = ny.replace("\n", "\r\n") if crlf else ny
        if ny != t:
            n += 1; a, c = t.splitlines(), ny.splitlines(); print(rel, "ändrade rader", len(set(c) - set(a)))
            if "--skriv" in sys.argv:
                f.write_bytes(ny.encode("utf-8"))
    print("filer", n, "skrivna" if "--skriv" in sys.argv else "(torrt)")
