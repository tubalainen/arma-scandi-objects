"""Kyrklig konst för landsortskyrkan: korsstygnsbonader med bibelord (1917 års översättning,
fri att använda), en psalmtavla och en altartavla. Allt ritas här från grunden; bonaderna
använder stygnrenderingen i tools/tavlor/bonader.py (bara läses, ändras inte).

  python tools/kyrka/kyrkkonst.py tex    motiv -> .tmp/kyrka/konst/*.png och *_BCR.tif i moddens
                                         Assets/Props/Decorations/Kyrka/Data/ (importeras sedan med
                                         import_asset.py --texture i en Workbench-slot)
  python tools/kyrka/kyrkkonst.py gen    .emat + prefabs (kräver att .edds.meta finns)

Ramarna är vanillans tavelramar, samma recept som tools/tavlor (duken = övre vänstra rutan i
atlasen, BCR_4 i <ram>_V1.emat). Filer skrivs bara om innehållet ändrats; befintliga .meta
skrivs aldrig om (GUID oförändrad).
"""
import json
import math
import random
import re
import secrets
import shutil
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MOD = ROOT / "mod" / "SkandinaviskaObjekt"
TMP = ROOT / ".tmp" / "kyrka" / "konst"
sys.path.insert(0, str(ROOT / "tools" / "tavlor"))
import bonader as B  # noqa: E402  (text_mask, tulip, border, render, PAL)

DATA_REL = "Assets/Props/Decorations/Kyrka/Data"
PREF_REL = "Prefabs/Props/Decorations/Kyrka"
GFILE = HERE / "kyrkkonst_guids.json"
PLATFORMS = ["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]

V = "Assets/Props/Decorations"
FRAMES = {   # samma vanilla-ramar som tools/tavlor/gen_tavlor.py
    "PaintingBig_01": dict(base="{A0683DD8CEF09277}Prefabs/Props/Decorations/Paintings/PaintingBig_01_base.et",
                           emat="{AF1CDD2BA786B6CD}" + V + "/PaintingBig_01_620x1000/Data/PaintingBig_01_V1.emat",
                           mlod="{6B03B2C17871B421}" + V + "/PaintingBig_01_620x1000/Data/PaintingBig_01_MLOD.emat",
                           id="6093E737DAF723A7", atlas=1024, canvas=(1024, 610)),
    "PaintingSmall_01": dict(base="{EAEF48AB7A0B6420}Prefabs/Props/Decorations/Paintings/PaintingSmall_01_base.et",
                             emat="{C2B04E5420AD10A6}" + V + "/PaintingSmall_01_400x600/Data/PaintingSmall_01_V1.emat",
                             mlod="{AD8B60E891DEDE13}" + V + "/PaintingSmall_01_400x600/Data/PaintingSmall_01_MLOD.emat",
                             id="6093E737D53E5603", atlas=1024, canvas=(655, 1024)),
    "PaintingBig_02": dict(base="{0F12FAFA2E6655E6}Prefabs/Props/Decorations/Paintings/PaintingBig_02_base.et",
                           emat="{C148F973C654CF53}" + V + "/PaintingBig_02_550x770/Data/PaintingBig_02_V1.emat",
                           mlod=None, id="F0DBA538AC2A0552", atlas=512, canvas=(348, 512)),
    "PaintingSmall_02": dict(base="{97AF32CAFC5983A8}Prefabs/Props/Decorations/Paintings/PaintingSmall_02_base.et",
                             emat="{5D46DF3FF93E0C10}" + V + "/PaintingSmall_02_450x650/Data/PaintingSmall_02_V1.emat",
                             mlod=None, id="F0DBA538AC2A0552", atlas=512, canvas=(512, 367)),
}

# namn, ram, titel (för NOTES), källa för texten
KONST = [
    ("Bonad_Herde", "PaintingBig_01", "Bonad: Herren är min herde, mig skall intet fattas", "Ps. 23:1 (1917)"),
    ("Bonad_Kommen", "PaintingBig_01", "Bonad: Kommen till mig, I alla som arbeten och ären betungade ...", "Matt. 11:28 (1917)"),
    ("Bonad_Frid", "PaintingBig_02", "Bonad: Frid vare med eder", "Joh. 20:19 (1917)"),
    ("Bonad_GudKarlek", "PaintingSmall_02", "Bonad: Gud är kärlek", "1 Joh. 4:16 (1917)"),
    ("Bonad_Barnen", "PaintingSmall_02", "Bonad: Låten barnen komma till mig", "Mark. 10:14 (1917)"),
    ("Bonad_Valkommen", "PaintingSmall_02", "Bonad: Välkommen till Guds hus", "egen text"),
    ("Psalmtavla", "PaintingBig_02", "Psalmtavla med dagens psalmnummer", "egen"),
    ("Altartavla", "PaintingBig_02", "Altartavla: korset i gryningsljus, Se, jag är med eder alla dagar", "Matt. 28:20 (1917)"),
]

SERIF = "C:/Windows/Fonts/georgia.ttf"
SERIF_B = "C:/Windows/Fonts/georgiab.ttf"


# ------------------------------------------------------------------ stygnmotiv
def cross(g, cx, top, col, h=11, arm=7):
    for y in range(top, top + h):
        g[y, cx - 1:cx + 2] = col
    ya = top + h // 3
    g[ya - 1:ya + 2, cx - arm // 2 - 1:cx + arm // 2 + 2] = col


def dove(g, cx, cy, col=7, outline=5):
    art = ["......KKK.......",
           ".....KWWWK......",
           "....KWWEWK......",
           "..KKWWWWWWKY....",
           ".KWWWWWWWWKYY...",
           "KWWWWWWWWWWK....",
           ".KWWWWWWWWWWK...",
           "..KKWWWWWWWWWK..",
           "....KKWWWWWWWWK.",
           "......KKKKWWWWWK",
           "..........KKKKK."]
    cmap = {"K": outline, "W": col, "E": 5, "Y": 4}
    for y, row in enumerate(art):
        for x, ch in enumerate(row):
            if ch in cmap:
                g[cy - 5 + y, cx - 8 + x] = cmap[ch]


def bonad(w, h, lines, tcol, acol, top_motif="cross", bottom="tulips"):
    g = np.zeros((h, w), dtype=np.uint8)
    B.border(g, tcol, acol)
    portrait = h > w
    top = 24 if top_motif else 12
    band = 22 if bottom else 10
    m = B.text_mask(lines, w - 18, h - top - band - 6)
    ty = top + (h - top - band - m.shape[0]) // 2
    g[ty:ty + m.shape[0], 9:9 + m.shape[1]][m] = tcol
    if top_motif == "cross":
        cross(g, w // 2, 8, 4, h=13, arm=9)
        B.heart(g, 15, 14, acol); B.heart(g, w - 16, 14, acol)
    elif top_motif == "dove":
        dove(g, w // 2, 13)
        cross(g, 14, 8, 4); cross(g, w - 15, 8, 4)
    elif top_motif == "heart":
        B.heart(g, w // 2, 13, 1)
        cross(g, 16, 8, 4); cross(g, w - 17, 8, 4)
    if bottom:
        n = 5 if w > 120 else 3
        for i in range(n):
            cx = int(w * (i + 1) / (n + 1))
            B.tulip(g, cx, h - 7, [1, 4, 2][i % 3], 3)
    return g


def motif_bonad(name):
    if name == "Bonad_Herde":
        g = bonad(168, 100, ["Herren är min herde,", "mig skall intet fattas"], 2, 1)
    elif name == "Bonad_Kommen":
        g = bonad(168, 100, ["Kommen till mig, I alla som", "arbeten och ären betungade,",
                             "så skall jag giva eder ro"], 1, 2, top_motif="cross")
    elif name == "Bonad_Frid":
        g = bonad(100, 146, ["Frid", "vare", "med", "eder"], 2, 1, top_motif="dove")
    elif name == "Bonad_GudKarlek":
        g = bonad(140, 100, ["Gud är", "kärlek"], 1, 2, top_motif="heart")
    elif name == "Bonad_Barnen":
        g = bonad(140, 100, ["Låten barnen", "komma till mig"], 3, 1, top_motif="heart")
    elif name == "Bonad_Valkommen":
        g = bonad(140, 100, ["Välkommen", "till Guds hus"], 2, 4, top_motif="cross")
    else:
        raise KeyError(name)
    return B.render(g, 2048 // max(g.shape), seed=zlib.crc32(name.encode()) & 0xFFFF)


# ------------------------------------------------------------------ psalmtavla
def wood(w, h, base=(78, 46, 26), seed=1):
    rng = np.random.default_rng(seed)
    y = np.arange(h)[:, None]
    x = np.arange(w)[None, :]
    grain = np.sin(x / w * 40 + np.sin(y / h * 7) * 3 + rng.normal(0, 0.15, (h, w))) * 0.5 + 0.5
    a = np.zeros((h, w, 3), np.float32)
    for c in range(3):
        a[..., c] = base[c] * (0.82 + 0.3 * grain)
    a += rng.normal(0, 4, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def gilt(d, box, width):
    x0, y0, x1, y1 = box
    for i in range(width):
        t = i / max(1, width - 1)
        col = (int(150 + 90 * math.sin(t * math.pi)), int(110 + 70 * math.sin(t * math.pi)), int(30 + 30 * t))
        d.rectangle((x0 + i, y0 + i, x1 - i, y1 - i), outline=col)


def motif_psalmtavla():
    W, H = 1392, 2048          # 348 x 512 * 4 (stående duk)
    im = wood(W, H)
    d = ImageDraw.Draw(im)
    gilt(d, (0, 0, W - 1, H - 1), 34)
    gilt(d, (70, 70, W - 71, H - 71), 10)
    # krön: förgyllt kors i en halvbåge
    d.arc((W // 2 - 260, 110, W // 2 + 260, 560), 180, 360, fill=(212, 170, 70), width=14)
    d.rectangle((W // 2 - 22, 150, W // 2 + 22, 420), fill=(214, 172, 72))
    d.rectangle((W // 2 - 110, 220, W // 2 + 110, 262), fill=(214, 172, 72))
    head = ImageFont.truetype(SERIF_B, 120)
    d.text((W // 2, 520), "PSALM", font=head, fill=(226, 196, 120), anchor="mm")
    num = ImageFont.truetype(SERIF_B, 200)
    rows = ["21", "297", "149", "362", "249"]
    y = 760
    for r in rows:
        d.rectangle((150, y - 120, W - 150, y + 120), fill=(30, 22, 18))           # svart nummerlist
        d.rectangle((150, y - 120, W - 150, y + 120), outline=(160, 120, 50), width=6)
        d.text((W // 2 + 4, y + 6), r, font=num, fill=(10, 8, 6), anchor="mm")
        d.text((W // 2, y), r, font=num, fill=(245, 240, 228), anchor="mm")
        y += 270
    return im.filter(ImageFilter.GaussianBlur(0.8))


# ------------------------------------------------------------------ altartavla
def motif_altartavla():
    W, H = 1392, 2048
    yy = np.linspace(0, 1, H)[:, None]
    top = np.array([40, 58, 110], np.float32)
    mid = np.array([210, 150, 110], np.float32)
    low = np.array([250, 214, 140], np.float32)
    t = np.clip(yy / 0.72, 0, 1)[..., None]
    sky = np.where(t < 0.6, top + (mid - top) * (t / 0.6), mid + (low - mid) * ((t - 0.6) / 0.4))
    a = np.broadcast_to(sky, (H, W, 3)).copy()
    # ljusstrålar från korset
    cx, cy = W / 2, H * 0.40
    X, Y = np.meshgrid(np.arange(W), np.arange(H))
    ang = np.arctan2(Y - cy, X - cx)
    dist = np.hypot(X - cx, Y - cy)
    rays = (np.cos(ang * 18) * 0.5 + 0.5) ** 6 * np.exp(-dist / 900)
    glow = np.exp(-(dist / 420) ** 2)
    a += (rays * 70 + glow * 90)[..., None] * np.array([1.0, 0.9, 0.6])
    # mjuka kullar och en sjö (svenskt landskap) i nederkanten
    rng = np.random.default_rng(3)
    xs = np.arange(W)
    hill1 = H * 0.74 + 40 * np.sin(xs / W * 5.0 + 1.2) + 25 * np.sin(xs / W * 13)
    hill2 = H * 0.80 + 30 * np.sin(xs / W * 3.3 + 0.4)
    for x in range(W):
        a[int(hill1[x]):, x] = a[int(hill1[x]):, x] * 0.25 + np.array([46, 70, 52]) * 0.75
        a[int(hill2[x]):, x] = np.array([34, 56, 44])
    lake = int(H * 0.86)
    a[lake:lake + 90, :] = a[lake:lake + 90, :] * 0.3 + np.array([150, 160, 170]) * 0.7
    a += rng.normal(0, 3, a.shape)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    # korset med mörk kontur
    cw, ch, ah = 96, 820, 96
    cx_, top_ = W // 2, int(H * 0.40) - 430
    for o, col in ((10, (60, 40, 20)), (0, (236, 200, 120))):
        d.rectangle((cx_ - cw // 2 - o, top_ - o, cx_ + cw // 2 + o, top_ + ch + o), fill=col)
        d.rectangle((cx_ - 300 - o, top_ + 200 - o, cx_ + 300 + o, top_ + 200 + ah + o), fill=col)
    # text på en ljus banderoll
    d.rectangle((80, H - 330, W - 80, H - 90), fill=(242, 232, 206), outline=(150, 110, 50), width=8)
    f = ImageFont.truetype(SERIF_B, 96)
    d.text((W // 2, H - 262), "Se, jag är med eder", font=f, fill=(90, 30, 30), anchor="mm")  # Matt. 28:20
    d.text((W // 2, H - 152), "alla dagar", font=f, fill=(90, 30, 30), anchor="mm")
    gilt(d, (0, 0, W - 1, H - 1), 26)
    return im.filter(ImageFilter.GaussianBlur(1.0))


# ------------------------------------------------------------------ filer
def put(p: Path, data, binary=False) -> bool:
    raw = data if binary else data.encode("utf-8")
    if p.exists() and p.read_bytes() == raw:
        return False
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(raw)
    return True


def tex():
    TMP.mkdir(parents=True, exist_ok=True)
    VAN = ROOT / ".tmp" / "tavlor" / "png"          # avkodade vanilla-atlaser (tools/tavlor)
    sheet = Image.new("RGB", (len(KONST) * 260, 270), "white")
    for i, (name, frame, _t, _s) in enumerate(KONST):
        mot = motif_psalmtavla() if name == "Psalmtavla" else motif_altartavla() if name == "Altartavla" \
            else motif_bonad(name)
        mp = TMP / f"{name}.png"
        mot.save(mp)
        f = FRAMES[frame]
        atlas = Image.open(VAN / f"{frame}_V1_BCR.png").convert("RGBA")
        s = 2
        atlas = atlas.resize((f["atlas"] * s, f["atlas"] * s), Image.LANCZOS)
        cw, ch = f["canvas"][0] * s, f["canvas"][1] * s
        m = ImageOps.fit(mot.convert("RGB"), (cw, ch), Image.LANCZOS)
        r, g, b, a = atlas.split()
        rgb = Image.merge("RGB", (r, g, b))
        rgb.paste(m, (0, 0))
        out = Image.merge("RGBA", (*rgb.split(), a))
        tif = MOD / DATA_REL / f"SO_Kyrkkonst_{name}_BCR.tif"
        tmp_tif = TMP / tif.name
        out.save(tmp_tif, compression="tiff_lzw")
        if put(tif, tmp_tif.read_bytes(), binary=True):
            print("skrev", tif.relative_to(ROOT))
        th = m.copy(); th.thumbnail((250, 250)); sheet.paste(th, (i * 260, 10))
    sheet.save(TMP / "oversikt.png")
    print("översikt:", TMP / "oversikt.png")


def gen():
    guids = json.loads(GFILE.read_text(encoding="utf-8")) if GFILE.exists() else {}

    def gid(k):
        if k not in guids:
            guids[k] = secrets.token_hex(8).upper()
        return guids[k]

    def write(rel, text, cls):
        p = MOD / rel
        m = MOD / (rel + ".meta")
        if m.exists():
            guids[rel] = re.search(r'Name "\{([0-9A-F]{16})\}', m.read_text(encoding="utf-8-sig")).group(1)
        g = gid(rel)
        if put(p, text):
            print("skrev", rel)
        if not m.exists():
            conf = "\n".join(f'  {cls} {pl}{"" if pl == "PC" else " : PC"} {{\n  }}' for pl in PLATFORMS)
            put(m, f'MetaFileClass {{\n Name "{{{g}}}{rel}"\n Configurations {{\n{conf}\n }}\n}}\n')
        return "{" + g + "}" + rel

    out = []
    for name, frame, title, src in KONST:
        f = FRAMES[frame]
        meta = MOD / DATA_REL / f"SO_Kyrkkonst_{name}_BCR.edds.meta"
        if not meta.exists():
            print("saknar import:", meta.name); continue
        tex_ref = re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', meta.read_text(encoding="utf-8-sig")).group(1)
        em = write(f"{DATA_REL}/SO_Kyrkkonst_{name}.emat",
                   f'MatPBRMulti : "{f["emat"]}" {{\n BCR_4 "{tex_ref}" \n}}\n', "EMATResourceClass")
        assigns = [(frame, em)]
        if f["mlod"]:
            ml = write(f"{DATA_REL}/SO_Kyrkkonst_{name}_MLOD.emat",
                       f'MatPBRBasic : "{f["mlod"]}" {{\n BCRMap "{tex_ref}" \n}}\n', "EMATResourceClass")
            assigns.append((frame + "_MLOD", ml))
        mats = "".join(f'    MaterialAssignClass "{{{gid(name + ":" + s)}}}" {{\n     SourceMaterial "{s}"\n'
                       f'     AssignedMaterial "{r}"\n    }}\n' for s, r in assigns)
        et = (f'GenericEntity : "{f["base"]}" {{\n ID "{f["id"]}"\n components {{\n'
              f'  MeshObject "{{5872F0EB7FA40561}}" {{\n   Materials {{\n{mats}   }}\n  }}\n }}\n}}\n')
        pref = write(f"{PREF_REL}/SO_Kyrkkonst_{name}.et", et, "EntityPrefabResourceClass")
        out.append({"name": name, "prefab": pref, "frame": frame, "title": title, "source": src})
    put(GFILE, json.dumps(guids, indent=1, sort_keys=True) + "\n")
    put(HERE / "kyrkkonst_prefabs.json", json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    for o in out:
        print(o["prefab"], "|", o["title"])


if __name__ == "__main__":
    {"tex": tex, "gen": gen}[sys.argv[1] if len(sys.argv) > 1 else "tex"]()
