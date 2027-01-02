r"""Skriver Game Master-varianten (PrefabsEditable/Auto/.../E_*.et) av varje objekt utan Workbench.

Spelets egen metod (EditablePrefabsConfig.CreateEditablePrefab) bygger om hela huset i Workbench för varje värde
den sätter: 80 s för lamellhuset, över 4 min för fabriken. Här räknas samma innehåll fram ur prefab-filerna:
Hierarchy på barn som saknar den, förhandsvisningens modeller, etiketter och RplComponent.
    python tools\gm\gor_e.py jamfor <mapp med E_-filer gjorda av spelet>
"""
import copy, hashlib, math, re, sys
from functools import lru_cache
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "objektlista"), str(HERE.parents[2] / "workbench-api-baseline/tools")]
import gen_objektlista as G  # noqa: E402

STRUKT = '"{7933327C6791C5D0}Prefabs/Editor/Components/Structures_SCR_EditableEntityComponent.ct"'
LODRATT = re.compile(r"/(SO_Flaggstang_\w+|SO_Polis_Flagga_SE)\.et$")     # står lodrätt fast marken lutar. Spelet läser m_Flags på SCR_EditableEntityComponent (64 = HORIZONTAL); hus har den i sin mall
ANNAT = '"{996046FE206C699A}Prefabs/Editor/Components/Default_SCR_EditableEntityComponent.ct"'
PREVIEW = '"{6CADA7A88A6265FD}Prefabs/Editor/Components/PreviewEntityComponentClass.ct"'
RPL = '"{B193E926C1935A4C}Prefabs/Editor/Components/Default_RplComponent.ct"'
TEMAN = {"Agricultural": "AGRICULTURE", "Agriculture": "AGRICULTURE", **{x: x.upper() for x in (          # ur EditablePrefabsComponent_EditableEntity.conf
    "Airport", "Commercial", "Cultural", "Forest", "Houses", "Industrial", "Infrastructure", "Military", "Recreation", "Ruins", "Services", "Signs", "Walls")}}
RAD = re.compile(r'(\w+)(?: (?!")([\w.\-]+))?(?: "(\{[0-9A-F]{16}\})")?(?: : "\{[0-9A-F]{16}\}([^"]+)")? \{')


def block(rader, i):
    """Raderna i ett block som öppnas på rad i-1: (innehåll, index efter '}'). Räknar klamrar, för indragen är inte alltid rätt."""
    djup, j = 1, i
    while j < len(rader):
        r = rader[j].strip()
        djup += r.endswith("{") - (r == "}")
        if not djup:
            return rader[i:j], j + 1
        j += 1
    raise ValueError(f"block utan slut: {rader[i - 1]!r}")


def nod(huvud, inre):
    """En entitet i en prefab-fil: {klass, arv, id, komp {klass: (guid, rader)}, barn [...], prop {...}}."""
    m = RAD.match(huvud.strip())
    if not m:
        raise ValueError("okänd rad: " + huvud)
    n = {"klass": m[1], "arv": m[4], "id": None, "komp": {}, "barn": [], "prop": {}}
    i = 0
    while i < len(inre):
        r = inre[i].strip()
        i += 1
        if r == "components {":
            b, i = block(inre, i)
            k = 0
            while k < len(b):
                h = b[k].strip()
                k += 1
                if h.endswith("{"):
                    c, k = block(b, k)
                    mk = RAD.match(h)
                    n["komp"][mk[1]] = (mk[3], c)
        elif r == "{":
            b, i = block(inre, i)
            k = 0
            while k < len(b):
                h = b[k]
                k += 1
                if h.strip().endswith("{"):
                    c, k = block(b, k)
                    if h.strip().startswith("$grp "):        # flera entiteter av samma sort: "$grp Klass : ... {" med ett block per entitet
                        hh, q = h.strip()[5:], 0
                        while q < len(c):
                            q += 1
                            d, q = block(c, q)
                            n["barn"].append(nod(hh, d))
                    else:
                        n["barn"].append(nod(h, c))
                elif h.strip().endswith("{ }") or h.strip().endswith("{}"):
                    raise ValueError(h)
        elif r.endswith("{"):
            _, i = block(inre, i)
        elif r:
            a, _, v = r.partition(" ")
            if a == "ID":
                n["id"] = v.strip('"')
            else:
                n["prop"][a] = v.strip('"')
    return n


def egen(komp, arv):
    """Komponentens värden: egna rader går före ärvda."""
    ut = dict(arv or {})
    ut["guid"] = komp[0] or ut.get("guid")
    rad = komp[1]
    djup = 0                                                     # klamrar, inte indrag: Materials-block står ibland med eget indrag
    for i, r in enumerate(rad):
        r = r.rstrip()
        if r.strip() == "}":
            djup -= 1
        elif r.endswith("{"):
            djup += 1
        elif djup == 0 and r.strip():
            a, _, v = r.strip().partition(" ")
            ut[a] = v.strip('"')
        m = re.match(r'\s*PivotID "?([^"]*)"?$', r)
        if m:
            ut["PivotID"] = m[1]
    return ut


def slaihop(n, bas):
    """Nodens fulla innehåll: arvet (bas, redan färdigt) med nodens egna ändringar ovanpå."""
    up = las(n["arv"]) if n["arv"] else None
    if up:
        bas = up if bas is None else bas
    ut = {"klass": n["klass"], "id": n["id"], "komp": dict(bas["komp"]) if bas else {}, "prop": {**(bas["prop"] if bas else {}), **n["prop"]},
          "arv": n["arv"] or (bas and bas["arv"]), "barn": list(bas["barn"]) if bas else []}
    for k, v in n["komp"].items():
        ut["komp"][k] = egen(v, ut["komp"].get(k))
    plats = {b["id"]: i for i, b in enumerate(ut["barn"])}
    for b in n["barn"]:
        if b["id"] in plats and b["id"]:
            ut["barn"][plats[b["id"]]] = slaihop(b, ut["barn"][plats[b["id"]]])
        else:
            ut["barn"].append(slaihop(b, None))
    return ut


@lru_cache(None)
def las(rel):
    b = G.data(rel)
    if b is None:
        raise FileNotFoundError(rel)
    rader = [r for r in b.decode("utf-8", "replace").lstrip("\ufeff").replace("\r", "").split("\n") if r.strip()]
    try:
        inre, _ = block(rader, 1)
        nod(rader[0], inre)
    except ValueError as ex:
        raise ValueError(f"{rel}: {ex}") from None
    return slaihop(nod(rader[0], inre), None)


def kalla(mod):
    """Läs prefabs ur den här kopian av addonet i stället för mod\\."""
    G.MOD = Path(mod)
    G.data.cache_clear()
    las.cache_clear()


def guid(*s):
    return hashlib.sha256("|".join(("SO_GM",) + s).encode()).hexdigest()[:16].upper()


def modeller(rot, flagga):
    ut = []

    def ga(n, far):
        i = len(ut)
        me, hi = n["komp"].get("MeshObject", {}), n["komp"].get("Hierarchy", {})
        v = n["prop"]
        obj = me.get("Object", "") if me.get("Enabled", "1") != "0" else ""
        ang = v.get("angles", "0 0 0")
        ut.append({"far": far, "mesh": obj, "pivot": hi.get("PivotID", "") if far >= 0 else "", "skala": v.get("scale", "1"),
                   "pos": v.get("coords", "0 0 0") if far >= 0 else "0 0 0", "vink": ang if far >= 0 else "0 0 0"})
        for b in n["barn"]:
            if not int(b["prop"].get("Flags", "0").split()[0], 0) & 0x100000:       # EntityFlags.EDITOR_ONLY: möblernas behållare, som spelet
                ga(b, i)
    ga(rot, -1)
    # tomma grenar utan modell behövs inte
    har = [bool(x["mesh"]) for x in ut]
    for i in range(len(ut) - 1, 0, -1):
        if har[i]:
            har[ut[i]["far"]] = True
    har[0], nytt, ny = True, {}, []
    for i, x in enumerate(ut):
        if har[i]:
            nytt[i] = len(ny)
            ny.append(dict(x, far=nytt.get(x["far"], -1), flagga=flagga if i == 0 else 0))
    return ny


def utan_hierarchy(n):
    """[(klass, id, vad som ska skrivas, barn)] för de grenar där något barn saknar Hierarchy eller har den avstängd.
    Spelets strömbrytare (LightSwitch_02) och element (RadiatorCastIron) har den avstängd: de blev kvar i luften när huset
    togs bort i Game Master. Spelets egen metod missar det."""
    ut = []
    for b in n["barn"]:
        under, sak = utan_hierarchy(b), ""
        h = b["komp"].get("Hierarchy")
        if h is None:
            sak = "ny"
        elif h.get("Enabled") == "0":
            sak = h["guid"]
        if under or sak:
            ut.append((b["klass"], b["id"], sak, under))
    return ut


def skriv_barn(trad, nyckel, ind):
    s = " " * ind
    if not trad:
        return ""
    t = f"{s}{{\n"
    for kl, i, sak, under in trad:
        t += f'{s} {kl} {{\n{s}  ID "{i}"\n'
        if sak:
            h = f'"{{{guid(nyckel, i, "H")}}}" {{\n' if sak == "ny" else f'"{sak}" {{\n{s}    Enabled 1\n'
            t += f'{s}  components {{\n{s}   Hierarchy {h}{s}   }}\n{s}  }}\n'
        t += skriv_barn(under, nyckel + "/" + i, ind + 2) + f"{s} }}\n"
    return t + f"{s}}}\n"


def gor(res, titel, tema, bild, mins, maxs, etikett):
    """Texten i E_-filen."""
    rel = res.split("}", 1)[1]
    n, hus = las(rel), rel.startswith("Prefabs/Structures/")
    storlek = math.dist(mins, maxs)
    sz = next(s for g, s in ((38, "SIZE_XL"), (20, "SIZE_L"), (4.5, "SIZE_M"), (1, "SIZE_S"), (0, "SIZE_XS")) if storlek >= g)
    auto = " ".join(["THEME_" + TEMAN[d] for d in rel.split("/")[:-1] if d in TEMAN][:1] + ["ENTITYTYPE_OBJECT", sz])
    t = f'{n["klass"]} : "{res}" {{\n ID "{n["id"]}"\n components {{\n'
    t += f'  SCR_EditableEntityComponent "{{{guid(rel, "E")}}}" : {STRUKT if hus else ANNAT} {{\n   m_UIInfo SCR_EditableEntityUIInfo "{{5298E609432D192D}}" {{\n'
    t += f'    Name "{titel}"\n' + (f'    m_Image "{bild}"\n' if bild else "")
    t += f"    m_aAuthoredLabels {{\n     {etikett} {tema}\n    }}\n    m_aAutoLabels {{\n     {auto}\n    }}\n   }}\n" + ("   m_Flags 833\n" if LODRATT.search(rel) and not hus else "") + "  }\n"
    t += f'  SCR_PreviewEntityComponent "{{{guid(rel, "P")}}}" : {PREVIEW} {{\n   m_bRuntime 1\n   m_aEntries {{\n'
    for i, x in enumerate(modeller(n, 257 if hus or LODRATT.search(rel) else 256)):
        s = x["skala"]
        t += (f'    SCR_BasePreviewEntry "{{{guid(rel, "P", str(i))}}}" {{\n     m_iParentID {x["far"]}\n     m_Mesh "{x["mesh"]}"\n     m_Flags {x["flagga"]}\n'
              f'     m_Shape MESH\n     m_iPivotID "{x["pivot"]}"\n     m_vScale {s} {s} {s}\n     m_vPosition {x["pos"]}\n     m_vAngles {x["vink"]}\n    }}\n')
    t += "   }\n  }\n"
    r = n["komp"].get("RplComponent")
    if r is None:
        t += f'  RplComponent "{{{guid(rel, "R")}}}" : {RPL} {{\n  }}\n'
    elif r.get("Enabled") != "1":                           # spelets föremål har den avstängd i grunden
        t += f'  RplComponent "{r["guid"]}" {{\n   Enabled 1\n  }}\n'
    # "placement" finns bara på hus och statiska modeller; på en GenericEntity ger raden fel i loggen
    return t + (" }\n" if n["klass"] == "GenericEntity" else " }\n placement none\n") + skriv_barn(utan_hierarchy(n), rel, 1) + "}"


def jamfor(mapp):
    """Mot E_-filer som spelets egen metod har gjort: samma barn med ny Hierarchy, samma modeller?"""
    mapp, fel = Path(mapp), 0

    def vagar(barn, v=()):
        for b in barn:
            if "Hierarchy" in b["komp"]:
                yield v + (b["id"],)
            yield from vagar(b["barn"], v + (b["id"],))
    for f in sorted(mapp.rglob("E_*.et")):
        rader = [r for r in f.read_text(encoding="utf-8").split("\n") if r.strip()]
        n = nod(rader[0], block(rader, 1)[0])
        ab = lambda tr, v=(): {x for k, i, s, u in tr for x in (({v + (i,)} if s == "ny" else set()) | ab(u, v + (i,)))}
        mina, spel = ab(utan_hierarchy(las(n["arv"]))), set(vagar(n["barn"]))
        me = [x for x in re.findall(r'm_Mesh "([^"]*)"', "\n".join(rader)) if x]
        mm = [x["mesh"] for x in modeller(las(n["arv"]), 257) if x["mesh"]]
        lika = mina == spel and sorted(me) == sorted(mm)
        fel += not lika
        print("OK " if lika else "FEL", f.stem, f"Hierarchy {len(mina)}/{len(spel)}, bara jag {len(mina - spel)}, bara spelet {len(spel - mina)}; modeller {len(mm)}/{len(me)}")
        if not lika:
            print("   ", list(mina - spel)[:2], list(spel - mina)[:2], [x for x in set(mm) ^ set(me)][:3])
    return fel


if __name__ == "__main__":
    raise SystemExit(min(jamfor(sys.argv[2]), 1))
