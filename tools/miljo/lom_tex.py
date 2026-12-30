r"""Lommannens texturer: de bakade .npy blir .tif, och skylten ritas.   python tools\miljo\lom_tex.py <mapp med lom_*.npy> <ut-mapp>
BCR: alfa = strävhet. NMO: R/G = normal (OpenGL), B = metall, alfa = AO (samma som make_lekplats.py)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
IN, UT = map(Path, sys.argv[1:3])
ALG = len(sys.argv) > 3
PRE, NAMN = {"nack": ("nack", "Nack"), "grund": ("grundst", "Grund"), "tant": ("tantst", "Tant"), "sv": ("svst", "Svard"), "svh": ("svhst", "SvardH")}.get(sys.argv[-1], ("alg", "Alg"))
UT.mkdir(parents=True, exist_ok=True)
sr = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055)
b8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype("uint8")


def spara(namn, rgb, a, px=None):
    im = Image.fromarray(b8(np.dstack([rgb, a])), "RGBA")
    if px and im.size[0] != px:
        im = im.resize((px, px), Image.BOX)
    im.save(UT / f"SO_Miljo_{namn}.tif", compression=None)
    return im


for d, namn in (("brons", NAMN + "Brons"), ("berg", NAMN + "Berg")) if ALG else (("brons", "LomBrons"), ("berg", "LomBerg")):
    L = lambda k: np.load(IN / f"{PRE if ALG else 'lom'}_{d}_{k}.npy").astype(np.float32)
    if not (IN / f"{PRE if ALG else 'lom'}_{d}_ao.npy").exists():         # den höga sockeln har samma brons som den låga
        continue
    ao, n = L("ao")[..., 0], L("normal")
    if namn in ("TantBrons", "SvardBrons"):                                                  # Torgtanten har mer bar metall än Lommannen och såg orange ut i Workbench: dämpa den bara ytan mot patinan
        bar = np.clip((L("metall")[..., :1] - .05) / .70, 0, 1)
        k, L0_ = .42 * bar, L
        BL = {"farg": (np.array([.040, .058, .046], np.float32), k), "stravt": (.74, k), "metall": (.12, k * 1.15)}
        L = lambda q: L0_(q) * (1 - BL[q][1]) + BL[q][0] * BL[q][1] if q in BL else L0_(q)
        if (IN / f"{PRE}_brons_text.npy").exists():                        # bokstäverna på skylten: ljusare, nött metall (text_mask.py)
            tx, L1 = np.clip(np.load(IN / f"{PRE}_brons_text.npy")[..., :1].astype(np.float32), 0, 1) * .92, L
            TX = {"farg": np.array([.40, .31, .185], np.float32), "stravt": .46, "metall": .70}
            L = lambda q: L1(q) * (1 - tx) + TX[q] * tx if q in TX else L1(q)
    if namn == "SvardBrons" and (IN / "svst_huvud.npy").exists():             # håret: tusentals smala bitar i texturen med var sin hård normal glittrade i Workbench. Formen finns i modellen, så kartan jämnas ut där (har_mask.py)
        m = Image.new("L", n.shape[1::-1])
        for t in np.load(IN / "svst_huvud.npy"):
            ImageDraw.Draw(m).polygon([(u * m.size[0], (1 - v) * m.size[1]) for u, v in t], fill=255, outline=255)
        bred = np.asarray(m.filter(ImageFilter.MinFilter(21)).filter(ImageFilter.MaxFilter(27)))      # breda sammanhängande bitar är ansiktet: orört
        m = Image.fromarray(np.where(bred > 0, 0, np.asarray(m)).astype("u1")).filter(ImageFilter.MaxFilter(5))
        w = np.asarray(m, np.float32)[..., None] / 255
        n = n * (1 - .85 * w) + np.array([.5, .5, 1], np.float32) * .85 * w
        L2 = L
        HAR = {"farg": lambda x: x * (1 - .45 * w), "stravt": lambda x: x * (1 - w) + np.maximum(x, .66) * w, "metall": lambda x: x * (1 - .35 * w)}
        L = lambda q: HAR[q](L2(q)) if q in HAR else L2(q)
        print("HAR", round(float(w.mean()), 3))
        # tomrummet mellan bitarna var svart och blankt och blödde in i de smala bitarna på håll: fyll det från närmaste bit
        K_ = {q: np.array(L(q), np.float32) for q in ("farg", "stravt", "metall")} | {"normal": n, "ao": np.repeat(ao[..., None], 3, 2)}
        fylld = K_["farg"].max(2) > .002
        print("TOMT", round(1 - float(fylld.mean()), 3))
        for _ in range(48):
            V = fylld.astype(np.float32)
            v = sum(np.roll(V, d, x) for d in (-1, 1) for x in (0, 1))
            ny = ~fylld & (v > 0)
            if not ny.any():
                break
            for q, x in K_.items():
                B = x * V[..., None]
                x[ny] = sum(np.roll(B, d, y) for d in (-1, 1) for y in (0, 1))[ny] / v[ny][:, None]
            fylld |= ny
        n, ao, L = K_["normal"], K_["ao"][..., 0], K_.__getitem__
    for pre, slut, px in (("", "", 2048), ("sno_", "Sno", 1024))[:1 if ALG else 2]:
        spara(f"{namn}{slut}_BCR", sr(L(pre + "farg")), L(pre + "stravt")[..., 0], px)
        nn = np.dstack([n[..., :2], L(pre + "metall")[..., 0]])
        if pre:                                                             # snön är slät
            nn[..., :2] = .5 + (nn[..., :2] - .5) * .5
        spara(f"{namn}{slut}_NMO", nn, .35 + .65 * ao, px)

if ALG:
    sys.exit()
# skylten: 0,64 x 0,27 m, brons med upphöjd ljus text
W, H = 2048, 864
s = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(s)
f = lambda n, st: ImageFont.truetype(rf"C:\Windows\Fonts\{n}", st)
d.rounded_rectangle((34, 34, W - 34, H - 34), 26, outline=255, width=9)
stor, liten = f("georgiab.ttf", 236), f("georgia.ttf", 132)
d.text((W / 2, 262), "Lommannen", 255, stor, "mm")
d.text((W / 2, 502), "Han lyssnade på sjön", 255, liten, "mm")
d.text((W / 2, 668), "tills den svarade.", 255, liten, "mm")
for x in (84, W - 84):
    for y in (84, H - 84):
        d.ellipse((x - 17, y - 17, x + 17, y + 17), fill=255)
h = np.asarray(s.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
rnd = np.random.default_rng(3)
g = lambda sk: np.asarray(Image.fromarray(rnd.random((H // sk, W // sk), np.float32)).resize((W, H), Image.BICUBIC))
fl = .6 * g(64) + .4 * g(12)
skugga = np.asarray(s.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
bakgr = np.array([.050, .036, .024]) * (.8 + .5 * fl)[..., None]
pat = np.clip((skugga * 1.6 + fl - 1.0) * 1.2, 0, .55)[..., None]
bakgr = bakgr * (1 - pat) + np.array([.10, .17, .135]) * pat
rgb = bakgr * (1 - h[..., None]) + np.array([.52, .36, .19]) * (.85 + .25 * fl)[..., None] * h[..., None]
k = 5.
dx, dy = np.gradient(h * k, axis=1), np.gradient(h * k, axis=0)
l = np.sqrt(dx * dx + dy * dy + 1)


def spara2(namn, a):
    Image.fromarray(b8(a), "RGBA").resize((1024, 512), Image.LANCZOS).save(UT / f"SO_Miljo_{namn}.tif", compression=None)


spara2("LomSkylt_BCR", np.dstack([sr(rgb), .62 - .30 * h]))
spara2("LomSkylt_NMO", np.dstack([.5 - dx / l * .5, .5 + dy / l * .5, .35 + .5 * h, np.ones_like(h)]))
print("TEXTURER OK", sorted(p.name for p in UT.glob("SO_Miljo_Lom*.tif")))
