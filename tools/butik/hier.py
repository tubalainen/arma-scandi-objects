"""Vilka barn behöver en egen Hierarchy för att följa med huset ner vid rivning? Regeln kommer från radhusen (NOTES.md, "Radhus"):
saknas den i hela baskedjan OCH är saken egen, utan fysik eller en SCR_DestructibleEntity -> lägg till. Finns den redan: lägg ALDRIG till."""
import importlib.util, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MOD = ROOT / "mod/SkandinaviskaObjekt"
_s = importlib.util.spec_from_file_location("bensin_matt", ROOT / "tools/bensin/matt.py")
_m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
_m.OUT = ROOT / ".tmp/butik/vanilla"


def chain(path):
    t = []
    while path:
        f = MOD / path
        f = f if f.exists() else _m.get(path)
        assert f, f"hittar inte prefaben {path}"
        x = f.read_text(encoding="utf-8-sig", errors="replace"); t.append(x)
        m = re.match(r'[^{]*"\{\w+\}([^"]+)"', x); path = m and m[1]
    return "\n".join(t)


def has(ref):
    return re.search(r"^  Hierarchy\b", chain(ref.split("}")[1]), re.M) is not None


def loose(ref):
    p = ref.split("}")[1]; t = chain(p)
    return not re.search(r"^  Hierarchy\b", t, re.M) and ("/SO_" in p or not re.search(r"^  RigidBody\b", t, re.M)
                                                          or re.search(r"^SCR_DestructibleEntity\b", t, re.M) is not None)
