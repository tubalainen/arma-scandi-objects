r"""Dämpar moddens egna material till spelets nivå (ägaren 2026-12-23: 1.0.2:s halvering räckte inte, "jämför mot vanilla").

Husens generatorer skriver ursprungsfärgerna, så skriptet körs efter dem. bygg_publik.py kör det före varje packning.
Det går att köra hur många gånger som helst: dampning.json minns varje fils ursprungstext, och resultatet räknas alltid ur den.
Redan dämpade filer räknas inte om. Ändras reglerna här: kör med om.

    python tools\ljus\dampa.py             -> skriver det som inte stämmer med reglerna
    python tools\ljus\dampa.py om          -> räknar om alla filer
    python tools\ljus\dampa.py kontroll    -> skriver inget, exit 1 om något återstår
    python tools\ljus\dampa.py lista       -> ljushet per färgrad: ursprung, 1.0.2, nu

Regeln (mätt i Workbench mot en gråskala, 21 bilder med våra hus bredvid spelets, tools\ljus\matning):
ytans ljushet L = Color x texturens medel. Spelets putsade och målade fasader ligger på 0.13 till 0.24, de vitaste på 0.24 till 0.33,
plåt på 0.09 till 0.16. Våra låg på 0.22 till 0.42 och saknar spelets smutslager. L halveras och pressas sedan ihop mot TAK:
L' = TAK (1 - e^(-L / TAK)). Mörka färger rörs knappt, vitt hamnar kring 0.2. Neutralt ljusa ytor får spelets varma ton.
Blank målad plåt (ST_MetalPaint_Mate, strävhet 0.29) speglade himlen och såg nymålad ut: strävheten dubblas.
Rum inomhus behåller 1.0.2:s nivå. Rörs inte: dekaler, smutslager, felsökning, tavlor, foton, affischer, mattor och flaggor.
SLITAGE: korvkioskens och mackens målade ytor får en sliten textur (tools\slitage\make_slitage.py).
"""
import hashlib, io, json, math, re, struct, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MOD = ROOT / "mod/SkandinaviskaObjekt"
MINNE = HERE / "dampning.json"
sys.path[:0] = [str(ROOT / "tools/tavlor"), str(ROOT / "tools/objektlista")]
from edds2png import lz4_block  # noqa: E402
TAK, SVART = 0.25, 0.10
RAD = re.compile(r"^( Color(_[1-4])?) ([\d.]+) ([\d.]+) ([\d.]+)( [\d.]+)?[ \t]*$", re.M)
GRAFIK = re.compile(r"SO_(Skylt_|Reklam_|Butik_(Skylt|Reklam|Varor)$|Bensin_(Grafik|Reklam|Varor)$|Bolag_Varor$|Station_Grafik$|HA_Skylt$|Skola_Anslag)")
LJUSSKYLT = re.compile(r"SO_(Bensin|Station|Smaobjekt)_GrafikLjus$|SO_Utemiljo_GrafikUteLjus$")
INNE = re.compile(r"(_INT|_int|IntWall|Innervagg|Innerdorr|Invandig|_Inner|_Wainscot|_Loft)(_|$)|SO_Butik_(Hylla|Kassa|Varor)|SO_Bensin_(Vagg|Golv|Varor|Hylla|VitInne|Innertak|Bok|Laminat|Krom|Gummi|Rod)$|SO_Bolag_Varor$|Moraklocka|Kakelugn|_Kakel|SO_Smaobjekt_(Papper|Brod|Korv|Ketchup|Golv|Lampa|Massing)$")
MORKA = re.compile(r"/Nordic/Falu/Data/|SO_Villa60_PanelBrun_|SO_Utemiljo_Lek(?!Skylt)")          # var redan lika mörka som spelets, halveras inte först
VAGG = '"{5A0C8E11B7A37001}Assets/Structures/Commercial/Nordic/Slitage/Data/SO_Slitage_Vagg_BCR.edds"'
ALLMAN = '"{5A0C8E11C4D17001}Assets/Structures/Commercial/Nordic/Slitage/Data/SO_Slitage_Allman_BCR.edds"'
SLITAGE = {**{"SO_Butik_" + k: ALLMAN for k in ("Hylla", "Vit", "Rod", "Gron")},
           "SO_Bensin_Panel": VAGG, "SO_Bensin_Trim": VAGG, "SO_Bensin_Vit": ALLMAN, "SO_Bensin_Teal": ALLMAN, "SO_Bensin_Gul": ALLMAN,
           "SO_Smaobjekt_Panel": VAGG, "SO_Smaobjekt_Trim": VAGG, "SO_Smaobjekt_Vit": ALLMAN, "SO_Smaobjekt_Rod": ALLMAN,
           **{"SO_Hus6_" + k: VAGG for k in ("PutsLjus", "PanelRod", "PanelBrun", "KakelVit")},
           **{"SO_Hus6_" + k: ALLMAN for k in ("Vit", "Trapanel", "PlatBla", "Gron", "Rod", "PolisBla", "PolisSvart", "PolisMarin")}}
SLITMEDEL = np.array([.87, .87, .867])
# "inte lika slitna och nedgångna som vanillahusen, detta är Sverige" (ägaren 2026-12-23): mindre smuts, ingen mossa på taket
VARDAT = {"SO_Ladu_": {"DirtOpacity": .5, "MudOpacity": .6}, "SO_Skola_Walls_Tegel": {"DirtOpacity": .5, "MudOpacity": .5},
          "SO_House_Wooden_E_1I01_EXT_Falu": {"DirtOpacity": .5}, "SO_FarmHouse_E_1L01_Ext1_Falu": {"MudOpacity": .5},
          "SO_Kyrka_walls": {"DirtOpacity": .5, "MudOpacity": .5}}
UTAN_MOSSA = {"SO_Ladu_Roof"}
ARVFARG = {"SO_Maskinhall_Betong": .72}     # sockeln: samma färg som spelets men utan dess smuts, alltså ljusare
# Maskinhallens tak är lager 3 i "metal" (blank plåt, ärvd). Utan spelets rost speglar den solen: 0.55 mot 0.33 för spelets hall.
# Med detta 0.325 mot 0.319 från solsidan och 0.167 mot 0.172 från andra sidan (12 bilder 2026-12-25).
FAST = {"SO_Maskinhall_Ljusgra_Detaljer": {"Color_3": "0.671 0.671 0.671 1", "Roughness_3": "2", "Metalness_3": "0.3"}}
FAST["SO_Maskinhall_Falu_Detaljer"] = FAST["SO_Maskinhall_Ljusgra_Detaljer"]
# Omålat trä utomhus såg bränt ut (ärende 53): åldrat grått och brunt i nivå med lekplatsens trä (0.11) i stället för 0.05 till 0.06
FAST["SO_Smaobjekt_Tra"] = {"Color_1": "0.225 0.209 0.176 1"}
FAST["SO_Sjo_Raw"] = {"Color_1": "0.60 0.52 0.42 1"}
LUM = np.array([.2126, .7152, .0722])


@lru_cache(None)
def fil(rel):
    import gen_objektlista as G
    return G.data(rel)


@lru_cache(None)
def medel(rel):
    """Texturens linjära medelfärg, ur en liten mipnivå."""
    d = fil(rel) if rel else None
    if d is None:
        return None
    h, w = struct.unpack_from("<II", d, 12)
    mips = struct.unpack_from("<I", d, 28)[0] or 1
    he = 128 + (20 if d[84:88] == b"DX10" else 0)
    tab = [(d[he + 8 * i:he + 8 * i + 4], struct.unpack_from("<I", d, he + 8 * i + 4)[0]) for i in range(mips)]
    k = min(5, mips - 1)                                   # minsta mippen ligger först i filen
    p = he + 8 * mips + sum(s for _, s in tab[:k])
    b = d[p:p + tab[k][1]]
    if tab[k][0] == b"LZ4 ":
        storlek, q, ut = struct.unpack_from("<I", b, 0)[0], 4, b""
        while len(ut) < storlek:
            hd = struct.unpack_from("<I", b, q)[0]
            q += 4
            ut += lz4_block(b[q:q + (hd & 0xFFFFFF)], None, ut[-65536:])
            q += hd & 0xFFFFFF
            if hd >> 31:
                break
        b = ut
    niva = mips - 1 - k
    huvud = bytearray(d[:he])
    struct.pack_into("<II", huvud, 12, max(1, h >> niva), max(1, w >> niva))
    struct.pack_into("<I", huvud, 28, 1)
    v = np.asarray(Image.open(io.BytesIO(bytes(huvud) + b)).convert("RGB"), float).reshape(-1, 3) / 255
    return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4).mean(0)


def textur(t, lager, djup=0):
    """BCR-texturen för ett lager, genom arvet."""
    m = re.search(rf'^ BCR(?:Map)?{lager} "\{{\w+\}}([^"]+)"', t, re.M)
    if m:
        return m[1]
    upp = re.match(r'\w+ : "\{\w+\}([^"]+)"', t)
    b = fil(upp[1]) if upp and djup < 6 else None
    return textur(b.decode("utf-8", "replace"), lager, djup + 1) if b else None


def arv(t, monster, djup=0):
    """Första träffen på mönstret i materialet eller det som det ärver från."""
    m = re.search(monster, t, re.M)
    if m:
        return m
    upp = re.match(r'\w+ : "\{\w+\}([^"]+)"', t)
    b = fil(upp[1]) if upp and djup < 6 else None
    return arv(b.decode("utf-8", "replace"), monster, djup + 1) if b else None


def varda(namn, t):
    """Mindre smuts än spelets, på utvalda hus."""
    nl = "\r\n" if "\r\n" in t else "\n"

    def satt(t, nyckel, varde):
        if re.search(rf"^ {nyckel} ", t, re.M):
            return re.sub(rf"^ {nyckel} [^\r\n]*", f" {nyckel} {varde}", t, flags=re.M)
        return re.sub(r"\{\r?\n", lambda m: "{" + nl + f" {nyckel} {varde}" + nl, t, count=1)
    for stam, regler in VARDAT.items():
        if namn.startswith(stam):
            for k, f in regler.items():
                m = arv(t, rf"^ {k} ([\d.]+)")
                if m:
                    t = satt(t, k, f"{float(m[1]) * f:.3f}".rstrip("0"))
    if namn in UTAN_MOSSA:
        t = satt(t, "Enabled_2", "0")
    for k, v in FAST.get(namn, {}).items():
        t = satt(t, k, v)
    if namn in ARVFARG:
        for i in "1234":
            m = arv(t, rf"^ Color_{i} ([\d.]+) ([\d.]+) ([\d.]+)")
            if m:
                t = satt(t, f"Color_{i}", " ".join(f"{float(x) * ARVFARG[namn]:.4f}" for x in m.groups()) + " 1")
    return t


def tryck(L):
    return TAK * (1 - math.exp(-L / TAK))


def skriv(namn, v, slut):
    return namn + "".join(f" {x:.4f}".rstrip("0").rstrip(".") for x in v) + (slut or "")


def rakna(rel, t, faktorer=None):
    """Ny text ur ursprungstexten, eller None om filen ska lämnas."""
    namn = Path(rel).stem
    if "MatPBRDecal" in t.split("{")[0] or "/Nordic/PolisVilla/" in rel or "/Nordic/Forskola/" in rel or "/Rekvisita/Data/SO_Affisch_" in rel or re.search("/Nordic/(Brandstation|Stad|Nat|Fyr|Verk|Jakttorn)/", rel) or re.search(r"/Skola/Inredning/Data/SO_Skola_(Bok|Grafik|Plagg|Skap|Slit|Verkstad)\.", rel) or re.search(r"/SO_Miljo_(Grav_|(Blom4|LindLov|LindInne|Syren)(Mark)?\.|Res(Bage|Rod|Mork)\.)", rel):   # omklädda polisstationen: spelets lager med samma ljushet och spelets smuts kvar
        return None
    if LJUSSKYLT.match(namn):                              # lyser på natten, men ska inte vara vitare än spelets skyltar på dagen
        return re.sub(r"\{(\r?\n)", lambda m: "{" + m[1] + " Color 0.35 0.35 0.35 1" + m[1], t, count=1) if not RAD.search(t) else None
    if re.search(r"^ Emissive", t, re.M):
        return None
    bas = 1.0 if MORKA.search(rel) else 0.5
    if not RAD.search(t):
        if varda(namn, t) != t:
            return varda(namn, t)
        if not GRAFIK.match(namn):
            return None
        m = medel(textur(t, "") or textur(t, "_4") or "")
        L = .5 * float((m if m is not None else np.ones(3)) @ LUM)
        f = .5 * (1 if INNE.search(namn) else tryck(L) / L)
        return re.sub(r"\{(\r?\n)", lambda m: "{" + m[1] + f" Color {f:.3f} {f:.3f} {f:.3f} 1" + m[1], t, count=1)
    inne, slit, fakt = INNE.search(namn), SLITAGE.get(namn), []

    def rad(m):
        v = np.array([float(m[i]) for i in (3, 4, 5)])
        if v.max() < SVART:
            return m[0]
        if inne:
            return skriv(m[1], v * bas, m[6])
        tex = medel(textur(t, m[2] or "") or "")
        tex = np.ones(3) if tex is None else tex
        e = v * bas * tex
        L = float(e @ LUM)
        if faktorer:                                       # fjärrmodell: samma dämpning som husets egna väggar
            f = faktorer
        else:
            f = tryck(L) / L
            fakt.append((L, f))
        n = v * bas * f
        if min(e) > .75 * max(e) and L > .12:
            n = n * np.array([1.05, 1.0, .88])
        if slit:
            n = np.minimum(n * tex / SLITMEDEL, 1)
        return skriv(m[1], n, m[6])
    ut = RAD.sub(rad, t)
    nl = "\r\n" if "\r\n" in t else "\n"
    if slit:
        ut = re.sub(r'^ BCR_1 "[^"]+"', f" BCR_1 {slit}", ut, flags=re.M)
        ut = re.sub(r"^  Tiling([UV]) \S+", r"  Tiling\1 0.5", ut, flags=re.M)
    elif "ST_MetalPaint_Mate_1m_BCR" in ut and not inne and " Roughness_1 " not in ut:
        ut = re.sub(r"^ Metalness_1 ", f" Roughness_1 2{nl} Metalness_1 ", ut, count=1, flags=re.M)
    rakna.fakt = fakt
    ut = varda(namn, ut)
    return ut if ut != t else None


sha = lambda t: hashlib.md5(t.encode("utf-8")).hexdigest()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    bara_kolla = sys.argv[1:] == ["kontroll"]
    minne = json.loads(MINNE.read_text(encoding="utf-8")) if MINNE.exists() else {}
    urs, nu, lamnade = {}, {}, []
    for f in sorted((MOD / "Assets").rglob("*.emat")):
        rel = f.relative_to(MOD).as_posix()
        if re.search("debug|_dbg", rel, re.I):
            continue
        nu[rel] = f.read_bytes().decode("utf-8")
        urs[rel] = minne[rel]["ursprung"] if rel in minne and minne[rel]["efter"] == sha(nu[rel]) else nu[rel]
    ut, fakt = {}, {}
    fjarr = [r for r in urs if re.search("mlod", Path(r).stem, re.I)]
    for rel in urs:
        if rel not in fjarr:
            rakna.fakt = []
            ut[rel] = rakna(rel, urs[rel])
            fakt[rel] = rakna.fakt
    for rel in fjarr:
        stam = re.split("_(?:EXT_|Ext_|Ruin_)*mlod", Path(rel).stem, flags=re.I)[0]
        syskon = [x for r, v in fakt.items() if r.rsplit("/", 1)[0] == rel.rsplit("/", 1)[0] and Path(r).stem.startswith(stam) and not INNE.search(Path(r).stem) for x in v]
        f = sum(L * k for L, k in syskon) / sum(L for L, _ in syskon) if syskon else None
        if f and MORKA.search(rel):                        # bara knutar och foder är ljusa där
            f = max(f, .8)
        ut[rel] = rakna(rel, urs[rel], f)
        if sys.argv[1:] == ["lista"]:
            print("fjärr", Path(rel).stem, f and round(f, 2))
    if sys.argv[1:] == ["lista"]:
        for rel, v in sorted(fakt.items(), key=lambda x: -max([L for L, _ in x[1]] or [0])):
            print(f"{Path(rel).stem:42}", "  ".join(f"{L:.2f}>{L * k:.2f}" for L, k in v))
        return 0
    # Redan dämpade filer lämnas som de är. Annars ändras provade färger när en textur packas om (bantningen, ärende 69).
    for rel, t in ut.items():
        if t is not None and "om" not in sys.argv and rel in minne and minne[rel]["efter"] == sha(nu[rel]):
            ut[rel] = nu[rel]
    skilda, nytt = 0, {}
    for rel, t in ut.items():
        if t is None:
            lamnade.append(rel)
            t = urs[rel]
        else:
            nytt[rel] = {"ursprung": urs[rel], "efter": sha(t)}
        if t != nu[rel]:
            skilda += 1
            if not bara_kolla:
                (MOD / rel).write_bytes(t.encode("utf-8"))
    if not bara_kolla and nytt != minne:
        MINNE.write_text(json.dumps(nytt, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8", newline="\n")
    print(f"dämpning: {skilda} {'återstår' if bara_kolla else 'skrivna nu'}, {len(nytt)} dämpade, {len(lamnade)} lämnade")
    if "-v" in sys.argv:
        print(*(Path(r).stem for r in lamnade))
    return 1 if skilda and bara_kolla else 0


if __name__ == "__main__":
    raise SystemExit(main())
