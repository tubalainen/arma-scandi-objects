r"""python tools\forskola\hembok\i_gren.py <mapp med byggda modeller> ...    lägger in böckernas och barnplaggens material och de ombyggda modellerna i grenens mod\
Namn, sökvägar och GUID behålls: i modellens .xob.meta läggs bara de nya materialplatserna till, och platser som inte längre finns i modellen tas bort."""
import json, re, secrets, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; MOD = ROOT / "mod/SkandinaviskaObjekt"; D = "Assets/Props/Nordic/Forskola/Data"; GF = ROOT / "tools/forskola/guids.json"; G = json.loads(GF.read_text()); gid = lambda k: G.setdefault(k, secrets.token_hex(8).upper())     # noqa: E731
las = lambda f: f.read_bytes().decode("utf-8-sig"); skriv = lambda f, t: f.write_bytes(t.encode("utf-8"))                                                          # noqa: E731
for n, T in (("hembok", "Hembok"), ("barnplagg", "Barnplagg"), ("utkladplagg", "Utkladplagg")):
    g = {k: gid(f"{D}/SO_Fsk_{T}_{k}.edds") for k in ("BCR", "NMO")}; m = gid(f"{D}/SO_Fsk_{n}.emat"); nl = "\r\n" if "\r\n" in las(MOD / D / "SO_Fsk_tyg.emat") else "\n"
    skriv(MOD / D / f"SO_Fsk_{n}.emat", "".join(r + nl for r in ("MatPBRBasic {", " Color .62 .62 .60 1", f' BCRMap "{{{g["BCR"]}}}{D}/SO_Fsk_{T}_BCR.edds"', " RoughnessScale 1", " MetalnessScale 1", f' NMOMap "{{{g["NMO"]}}}{D}/SO_Fsk_{T}_NMO.edds"', "}")))
    for fil, ny in ((f"SO_Fsk_tyg.emat.meta", (f"SO_Fsk_{n}.emat", m)), *((f"SO_Fsk_Tyg_{k}.edds.meta", (f"SO_Fsk_{T}_{k}.edds", g[k])) for k in g)): skriv(MOD / D / (ny[0] + ".meta"), re.sub(r'Name "\{\w+\}[^"]+"', f'Name "{{{ny[1]}}}{D}/{ny[0]}"', las(MOD / D / fil), count=1))
for mapp in sys.argv[1:]:
    for f in sorted(Path(mapp).glob("SO_*.fbx")):
        mal = next(MOD.rglob(f.stem + ".fbx")); b = f.read_bytes(); finns = {x.decode() for x in re.findall(rb"SO_[A-Z][a-z]+_[A-Za-z_0-9]+?_[0-9A-F]{16}", b)}; shutil.copyfile(f, mal); mf = mal.with_suffix(".xob.meta"); t = las(mf); nl = "\r\n" if "\r\n" in t else "\n"; t = t.replace("\r\n", "\n")
        R = dict(re.findall(r'SourceMaterial "([^"]+)"\n\s*AssignedMaterial "([^"]+)"', t)); bort = set(R) - finns; nya = finns - set(R)
        for x in bort: t, k = re.subn(r' *MaterialAssignClass "\{\w+\}" \{\n\s*SourceMaterial "' + re.escape(x) + r'"\n[^\n]*\n\s*\}\n', "", t); assert k == 1, x
        for x in sorted(nya):
            n = x[7:].rsplit("_", 1)[0]; assert n in ("hembok", "barnplagg", "utkladplagg", "slit2"), (f.name, x); t = t.replace("   MaterialAssigns {\n", f'   MaterialAssigns {{\n    MaterialAssignClass "{{{gid(f"ma:{f.stem[3:]}:{n}")}}}" {{\n     SourceMaterial "{x}"\n     AssignedMaterial "{{{x.rsplit("_", 1)[1]}}}{D}/SO_Fsk_{n}.emat"\n    }}\n', 1)
        skriv(mf, t.replace("\n", nl)); print(f.stem, "nya platser", sorted(nya), "borttagna", sorted(bort))
GF.write_text(json.dumps(G, indent=1, sort_keys=True))
