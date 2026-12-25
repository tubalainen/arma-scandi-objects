"""Arlands markhöjder och alla vanilla-objekt, lästa ur spelets paket utan Workbench. Cache: .tmp/utstallning/arland.npz + arland.json.

Höjd: .ttile HGHT, raw * 0.03125 - 204.78125 (harnessen docs/terrain-files.md), [z][x] med 2 m steg.
Objekt: Arland.ent är "EBIN": namntabell, GUID-tabell, sedan egenskaper. 0d 07 00 08 = coords + 3 float32,
0d 01 00 05 + u16 = prefab (index i GUID-tabellen). Kontrollerat mot Workbench-mätta markhöjder (39/38 m vid flygfältet).
"""
import json, re, struct, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/objektlista"), str(ROOT.parent / "workbench-api-baseline/tools")]
import gen_objektlista as G  # noqa: E402
import pak, rdb  # noqa: E401,E402
TMP = ROOT / ".tmp/utstallning"
COORDS, PREFAB = b"\x0d\x07\x00\x08", b"\x0d\x01\x00\x05"
# syns bara på marken eller är hjälpobjekt: inget hinder för hus och bilar
MJUKA = re.compile(r"Decal|CurbsideWeeds|WEGenerators|/Runway_|/Plant/|Prefabs/World/|Sounds?/|^\?$")


def _las():
    ix = {}
    for p in sorted(G.DATA.glob("*.pak")):
        m, ut = pak.entries(str(p))
        ix.update({f: (m, *e) for f, *e in ut if f.startswith("worlds/Arland/")})
    H, n = np.zeros((2049, 2049), np.float32), 0
    for f in ix:
        m = re.match(r"worlds/Arland/Terrain/\.Data/Terrain_(\d+)\.ttile$", f)
        if m:
            b, i = pak.read(*ix[f]), int(m[1])
            o = b.index(b"HGHT") + 8
            x, z, n = i % 16 * 128, i // 16 * 128, n + 1
            H[z:z + 129, x:x + 129] = np.frombuffer(b, "<u2", 129 * 129, o).reshape(129, 129) * 0.03125 - 204.78125
    assert n == 256, f"{n} terrängrutor, väntade 256: spelet kan ha uppdaterats"
    b = pak.read(*ix["worlds/Arland/Arland.ent"])
    o = 12
    names = struct.unpack_from("<H", b, 8)[0]
    for _ in range(names):
        o += 2 + struct.unpack_from("<H", b, o)[0]
    g2p = {int(v, 16): k for k, v in rdb.parse_rdb(G.DATA / "resourceDatabase.rdb").items()}
    tab = []
    while (p := g2p.get(struct.unpack_from("<Q", b, o + 8 * len(tab))[0])) or len(tab) < 1000:
        tab.append(p or "?")
    at = [m.start() for m in re.finditer(re.escape(PREFAB), b)]
    vem = [struct.unpack_from("<H", b, a + 4)[0] for a in at]
    q, k, obj = 0, 0, []
    while (q := b.find(COORDS, q)) >= 0:
        while k < len(at) and at[k] < q:
            k += 1
        x, y, z = struct.unpack_from("<3f", b, q + 4)
        if 1 < x < 4095 and 1 < z < 4095:
            i = vem[k - 1] if k else -1
            obj.append((round(x, 2), round(y, 2), round(z, 2), tab[i] if 0 <= i < len(tab) else "?"))
        q += 4
    return H, obj


def las():
    npz, js = TMP / "arland.npz", TMP / "arland.json"
    if not (npz.exists() and js.exists()):
        TMP.mkdir(parents=True, exist_ok=True)
        H, obj = _las()
        np.savez_compressed(npz, H=H)
        js.write_text(json.dumps(obj), encoding="utf-8")
    return np.load(npz)["H"], json.loads(js.read_text(encoding="utf-8"))


def radie(rel):
    """Hindrets halva diagonal i plan, ur modellens gränser. Träd: stammen med marginal."""
    if "/Tree/" in rel:
        return 1.5
    b = G.bounds(G.prefab(rel)[1])
    return min(12.0, max(np.hypot(b[0], b[2]), np.hypot(b[3], b[5]))) if b else 1.0


if __name__ == "__main__":
    H, o = las()
    print("höjder", H.min(), H.max(), "objekt", len(o), "okänd prefab", sum(p[3] == "?" for p in o))
