r"""Läser spelets prefabs och modeller ur .pak utan Workbench, och våra egna ur mod\. Används av kontrollerna i den här mappen.

    python tools\feedback\spelfil.py <del av prefabnamn> ...     arv, modell, mått, kollisionslager och ytmaterial
"""
import functools, os, re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; MOD = Path(os.environ.get("SO_MOD", ROOT / "mod/SkandinaviskaObjekt"))
KIT = next((p for p in (ROOT.parent / "workbench-api-baseline/tools", Path("Q:/Claude/workbench-api-baseline/tools")) if p.exists()), None)
sys.path.insert(0, str(KIT)); import pak  # noqa: E401,E402
DATA = Path(r"Q:\Program Files (x86)\Steam\steamapps\common\Arma Reforger\addons\data")


@functools.lru_cache(None)
def index():
    d = {}
    for p in sorted(DATA.glob("data*.pak")):
        m, es = pak.entries(p)
        for full, *r in es:
            d[full] = (m, *r)
    return d


@functools.lru_cache(None)
def las(rel):
    f = MOD / rel
    if f.exists():
        return f.read_bytes()
    e = index().get(rel)
    return pak.read(*e) if e else None


def text(rel):
    b = las(rel); return b.decode("utf-8", "replace").replace("\r\n", "\n") if b else ""


def kedja(rel):
    """prefaben och dess föräldrar, närmast först"""
    ut = []
    while rel and rel not in ut and las(rel):
        ut.append(rel); m = re.match(r'\s*\w+ : "\{[0-9A-F]{16}\}([^"]+)"', text(rel)); rel = m and m[1]
    return ut


def modell(rel):
    for r in kedja(rel):
        m = re.search(r'\n  MeshObject [^\n]*\{(?:\n   [^\n]*)*?\n   Object "\{[0-9A-F]{16}\}([^"]+\.xob)"', text(r))
        if m:
            return m[1]


@functools.lru_cache(None)
def granser(xob):
    b = las(xob) or b""; i = b.find(b"HEAD"); return [round(v, 3) for v in struct.unpack_from("<6f", b, i + 12)] if i >= 0 else None


def ytor(xob):
    """läsbara namn i modellen: kollisionsdelar, lager och ytmaterial"""
    b = las(xob) or b""; return sorted({m.decode("latin1") for m in re.findall(rb"[ -~]{4,}", b) if re.search(rb"gamemat|FireGeo|Building|Prop|Door|Glass|UTM_|UCX_|UBX_|UCS_|View", m) and len(m) < 160})


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    alla = [r for r in index() if r.startswith("Prefabs/") and r.endswith(".et")] + [f.relative_to(MOD).as_posix() for f in (MOD / "Prefabs").rglob("*.et")]
    for sok in sys.argv[1:]:
        for r in alla:
            if sok in r:
                x = modell(r); print(r, "\n   arv", [Path(k).stem for k in kedja(r)[1:]], "\n   ", x, granser(x) if x else None); print("   ", ytor(x) if x else "")
