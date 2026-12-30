r"""Rätt importklass för bilderna i Game Master-listan: spelets egen TextureEntityPreview (sRGB).

Utan .edds.meta väljer Workbench TextureUnspecified (ingen färgrymd): bilden blir urtvättad i listan. Namn som
slutar på _A eller _H får TextureOneChannel och blir gråa. Skriv därför .edds.meta med rätt klass FÖRE importen (#48).
Bygg sedan med jobbet rebuild (som run_gm.py import), inte import_asset.py --texture: det väljer klass efter namnet och skriver över filen.

    python tools\gm\bildmeta.py kolla  [mapp]     räknar format i .edds och klass i .edds.meta, exit 1 vid fel
    python tools\gm\bildmeta.py ratta  [mapp]     rättar .edds.meta; .edds måste sedan byggas om i Workbench

Från andra skript: bildmeta.meta(tif, rel, guid=None) före importen, bildmeta.fel(mapp) efteråt.
"""
from __future__ import annotations

import re, secrets, struct, sys
from pathlib import Path

REL = "UI/Textures/EditorPreviews/SkandinaviskaObjekt"
KLASS = {"PC": "865CD89AB649BDB4", "XBOX_ONE": "695C2F012C2F4577", "XBOX_SERIES": "95AF36FCAEB55435",      # ur spelets core/resourceDatabase.rdb
         "PS4": "6A6C8AB20CB27BA5", "PS5": "59E8F4BEF772ED8F", "HEADLESS": "EFB15B79EE1CA4D1"}
SRGB = {72, 99}                                             # BC1 och BC7 sRGB: samma två som spelets egna bilder har


def text(namn):
    """namn = {GUID}sökväg.edds"""
    rader = "".join(f'  TIFFResourceClass {p} : "{{{g}}}Configs/System/ResourceTypes/{p}/TextureEntityPreview.conf" {{\n  }}\n' for p, g in KLASS.items())
    return f'MetaFileClass {{\n Name "{namn}"\n Configurations {{\n{rader} }}\n}}\n'


def meta(tif, rel=REL, guid=None):
    """Skriver .edds.meta bredvid bilden. En befintlig GUID behålls. True om filen ändrades (då ska .edds byggas om)."""
    mf = Path(tif).with_suffix(".edds.meta")
    gammal = mf.read_text(encoding="utf-8-sig") if mf.exists() else ""
    m = re.search(r'Name "([^"]+)"', gammal)
    ny = text(m[1] if m else f"{{{guid or secrets.token_hex(8).upper()}}}{rel}/{Path(tif).stem}.edds")
    if gammal.split() == ny.split():
        return False
    mf.write_text(ny, encoding="utf-8", newline="\n")
    return True


def dxgi(edds):
    with open(edds, "rb") as f:
        b = f.read(132)
    return struct.unpack_from("<I", b, 128)[0] if b[84:88] == b"DX10" else 0


def fel(mapp):
    ut = []
    for mf in sorted(Path(mapp).glob("*.edds.meta")):
        t, e = mf.read_text(encoding="utf-8-sig"), mf.with_suffix("")
        if any(g not in t for g in KLASS.values()):
            ut.append(f"{e.name}: fel importklass i .meta")
        if not e.exists():
            ut.append(f"{e.name}: saknas")
        elif dxgi(e) not in SRGB:
            ut.append(f"{e.name}: inte sRGB (DXGI {dxgi(e)})")
    return ut


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    mapp = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[2] / "mod/SkandinaviskaObjekt" / REL
    if sys.argv[1] == "ratta":
        print(sum(meta(t) for t in sorted(mapp.glob("*.tif"))), "av", len(list(mapp.glob("*.tif"))), ".meta ändrade")
        return 0
    f = fel(mapp)
    print(*f[:20], sep="\n")
    print(len(f), "fel i", len(list(mapp.glob("*.edds.meta"))), "bilder")
    return 1 if f else 0


if __name__ == "__main__":
    raise SystemExit(main())
