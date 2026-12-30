r"""Målat glas i kyrkans korfönster (ovanför altartavlan): solkors, himmel och vågor, eget motiv. Tio rutor som går sönder var för sig.

    python tools\kyrka\korfonster.py                                                  textur (BCR + A), material, .xob.meta och prefabs
    blender.exe -b --factory-startup --python tools\kyrka\korfonster.py -- <fbx-mapp>  modellerna
Bågen är spelets Win_ChurchSmall_E_A_74x159_B; rutornas mått är lästa ur spelets glas och spröjsar (spelets glas är fyra rutor bakom spröjsen)."""
import hashlib, json, math, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; MOD = HERE.parents[1] / "mod/SkandinaviskaObjekt"
A, P, N = "Assets/Structures/Cultural/Nordic/Kyrka", "Prefabs/Structures/Cultural/Nordic/Kyrkfonster", "SO_Kyrka_Korglas"
MATSLOT, Z = "SO_Kyrka_Korglas", .101
X0, X1, Y0, Y1 = -.336, .328, -.657, .761                                   # hela glasytan = hela bilden
BAGE_V = [(-.330, .436), (-.319, .503), (-.302, .551), (-.280, .594), (-.251, .635), (-.219, .671), (-.182, .701), (-.142, .726), (-.098, .744), (-.052, .756), (-.032, .757)]
SPROJS = .598                                                               # övre rutornas tvärspröjs


def rutor():
    """namn -> hörn moturs i fönstrets plan"""
    ut = {}
    for s, (a, b) in {"V": (-.332, -.033), "H": (.024, .324)}.items():
        for i, (c, d) in enumerate(((-.653, -.324), (-.324, .037), (.037, .364)), 1):
            ut[f"{s}{i}"] = [(a, c), (b, c), (b, d), (a, d)]
        kant = BAGE_V if s == "V" else [(-.008 - x, y) for x, y in BAGE_V]
        inre = b if s == "V" else a
        p = next(i for i, q in enumerate(kant) if q[1] > SPROJS); q0, q1 = kant[p - 1], kant[p]
        t = (SPROJS - q0[1]) / (q1[1] - q0[1]); m = (q0[0] + (q1[0] - q0[0]) * t, SPROJS)
        for i, k in ((4, kant[:p] + [m, (inre, SPROJS), (inre, .436)]), (5, [m] + kant[p:] + ([] if abs(kant[-1][0] - inre) < .002 else [(inre, .757)]) + [(inre, SPROJS)])):
            ut[f"{s}{i}"] = k if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(k, k[1:] + k[:1])) > 0 else k[::-1]
    return ut


def blender(utmapp):
    mats = Path(utmapp) / "mats.json"; Path(utmapp).mkdir(parents=True, exist_ok=True); mats.write_text(json.dumps({"Glas": MATSLOT}))
    sys.argv = sys.argv[:sys.argv.index("--") + 1] + [str(utmapp), str(mats), str(Path(utmapp) / "info.json")]
    sys.path.insert(0, str(HERE.parent / "smaobjekt"))
    from modell import ALL, GM, M, spara
    for i, (n, k) in enumerate(rutor().items()):
        cx, cy = (sum(p[j] for p in k) / len(k) for j in (0, 1))
        uv = lambda x, y: ((x - X0) / (X1 - X0), (y - Y0) / (Y1 - Y0))
        m = M(f"Kyrka_Korglas_{n}"); m.usage = (("", "GlassFire"),)
        m.face([(x, y, Z) for x, y in k], [uv(x, y) for x, y in k], (0, 0, 1), "Glas", ALL)
        a, b, c, d = min(x for x, _ in k), max(x for x, _ in k), min(y for _, y in k), max(y for _, y in k)
        S = [[(a, c, z), (b, c, z), (b, d, z), (a, d, z)] for z in (Z - .002, Z + .002)]
        m.col.append((S + [[S[0][j], S[0][(j + 1) % 4], S[1][(j + 1) % 4], S[1][j]] for j in range(4)], (cx, cy, Z), GM["glass"]))
        m.build()
        t = M(f"Kyrka_Korglas_{n}_Trasig")
        skarvor(t, k, cx, cy, uv, i, ALL)
        t.build()
    spara()


def skarvor(t, k, cx, cy, uv, i, lods):
    class Plan:
        W = (0., 0., 1.)

        def __call__(s, u, v, w):
            return cx + u, cy + v, Z + w
    t.skarvor_i(Plan(), [(x - cx, y - cy) for x, y in k], lambda u, v: uv(cx + u, cy + v), "Glas", lods, 20 + i, .10)


# ------------------------------------------------------------------ textur
def textur():
    import numpy as np
    from PIL import Image, ImageFilter
    W, H, K = 512, 1024, 2
    x = X0 + (np.arange(W * K) + .5) / (W * K) * (X1 - X0); y = Y1 - (np.arange(H * K) + .5) / (H * K) * (Y1 - Y0)
    x, y = np.meshgrid(x, y); C = -.004; r = np.random.default_rng(7)
    dx, dy = np.abs(x - C), y - .20
    lab = np.zeros(x.shape, int); farg = {}

    def satt(mask, nr, f):
        """f(delnummer) -> färg; nr skiljer bitarna åt så att blyet hamnar mellan dem"""
        lab[mask] = nr[mask]
        for q in np.unique(nr[mask]):
            farg[int(q)] = f(int(q))
    ton = lambda b, s=.13: lambda q: np.clip(np.array(b) * r.uniform(1 - s, 1 + s) + r.uniform(-.02, .02, 3), 0, 1)
    d = .105                                                               # himmel: rombiska rutor i bleka blå och gröna toner
    a, b = np.floor((x / .62 + y) / d).astype(int), np.floor((x / .62 - y) / d).astype(int)
    himmel = [(.52, .70, .80), (.62, .77, .82), (.45, .63, .77), (.68, .80, .78), (.58, .72, .72)]
    satt(np.ones_like(lab, bool), 1000 + (a + 40) * 100 + b + 40, lambda q: ton(himmel[(q * 7) % 5], .08)(q))
    v = np.arctan2(dy, x - C); R = np.hypot(x - C, dy)                     # strålar från korsets mitt
    s = np.floor((v + math.pi) / (2 * math.pi) * 24 + .5).astype(int) % 24
    satt((R > .17) & (R < .335 + .035 * (s % 2)) & (s % 2 == 0), 100 + s, ton((.90, .74, .36)))
    satt((R > .115) & (R < .17), 140 + np.floor((v + math.pi) / (2 * math.pi) * 12).astype(int) % 12, ton((.66, .10, .09), .2))
    satt(R <= .115, 160 + (v > 0) * 2 + (x > C), ton((.16, .27, .56)))
    satt((dx < .078) & (y > -.47) & (y < .47), 180 + np.floor((y + .47) / .157).astype(int), ton((.88, .62, .16), .1))
    satt((np.abs(dy) < .038) & (dx < .235), 200 + np.floor((x - C + .235) / .1175).astype(int), ton((.88, .62, .16), .1))
    for i, (h, f) in enumerate((((-.43), (.20, .47, .52)), ((-.505), (.13, .33, .52)), ((-.575), (.08, .20, .40)))):       # vågor
        satt(y < h + .022 * np.sin(x * 19 + i * 2.1), 300 + 20 * i + np.floor((x - X0 + .05 * i) / .15).astype(int), ton(f, .16))
    hb = np.interp(np.minimum(np.abs(x - C), .326), [abs(q[0] - C) for q in BAGE_V[::-1]], [q[1] for q in BAGE_V[::-1]])     # bård längs ytterkanten
    ka = np.minimum(np.minimum(.328 - dx, y + .653), np.where(y > .436, (hb - y) * .72, 1))
    g = np.floor((np.where(y > .60, x + 1, y + 2)) / .075).astype(int)
    satt(ka < .030, 500 + g + 60 * (x > C), lambda q: ton((.62, .12, .10) if q % 2 else (.86, .66, .28), .15)(q))
    bly = np.zeros_like(lab, bool)
    bly[:, 1:] |= lab[:, 1:] != lab[:, :-1]; bly[1:] |= lab[1:] != lab[:-1]
    bly = np.asarray(Image.fromarray((bly * 255).astype("u1")).filter(ImageFilter.MaxFilter(9)), "f4") / 255
    lut = np.zeros((max(farg) + 1, 3))
    for q, f in farg.items():
        lut[q] = f
    F = lut[lab]
    brus = sum(np.asarray(Image.fromarray(r.normal(0, 1, (H * K // n, W * K // n)).astype("f4")).resize((W * K, H * K), 3)) * w for n, w in ((64, .035), (12, .03)))
    smuts = np.asarray(Image.fromarray((bly * 255).astype("u1")).filter(ImageFilter.GaussianBlur(9)), "f4") / 255    # smuts samlas intill blyet
    F = np.clip(F * (1 + brus)[..., None] * (1 - .30 * smuts)[..., None], 0, 1)
    F = F * (1 - bly[..., None]) + np.array((.17, .17, .165)) * (1 + brus)[..., None] * bly[..., None]
    alfa = np.clip(.66 + brus * .5 + .12 * smuts, 0, 1) * (1 - bly) + bly
    grov = .20 + .35 * bly + .1 * smuts
    im = lambda q: Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype("u1")).resize((W, H), Image.LANCZOS)
    bcr = im(np.dstack([F, grov])); al = im(np.dstack([alfa] * 3)); ut = MOD / A / "Data"; ut.mkdir(parents=True, exist_ok=True)
    bcr.save(ut / f"{N}_BCR.tif"); al.save(ut / f"{N}_A.tif")
    return bcr, al


# ------------------------------------------------------------------ material, metafiler, prefabs
def gid(s):
    return hashlib.sha256(("SO_Kyrka_Korglas:" + s).encode()).hexdigest()[:16].upper()


def filer():
    PL = ("XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"); r = lambda q: f"{{{gid(q)}}}{q}"

    def skriv(rel, text):
        p = MOD / rel; p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists() or p.read_bytes() != text.encode():
            p.write_bytes(text.encode())

    def meta(rel, cls, inre=""):
        skriv(rel + ".meta", f'MetaFileClass {{\n Name "{r(rel)}"\n Configurations {{\n  {cls} PC {{\n{inre}  }}\n' + "".join(f"  {cls} {p} : PC {{\n  }}\n" for p in PL) + " }\n}\n")
    D = f"{A}/Data/{N}"
    for k, mall in (("BCR", "Assets/Structures/Commercial/Nordic/Lanthandel/Data/SO_Butik_Varor_BCR.edds"), ("A", "Assets/Props/Nordic/Utemiljo/Data/SO_Utemiljo_Vimpel_A.edds")):
        t = (MOD / (mall + ".meta")).read_text(encoding="utf-8-sig"); a = t.index(' Name "'); b = t.index("\n", a)
        skriv(f"{D}_{k}.edds.meta", t[:a] + f' Name "{r(f"{D}_{k}.edds")}"' + t[b:])
    skriv(D + ".emat", f"""MatPBRBasicGlass {{
 DiffuseIBL 0.9 0.9 0.9 1
 SpecularIBL 0.6 0.6 0.6 1
 Cull none
 Sort translucent
 SurfaceProperties "{{3DC7C8A918E3F4A5}}Common/Materials/Game/glass.gamemat"
 SpecularMul 0.11
 WetnessScale 0
 BlendMode AlphaBlend
 CrossFade 0
 MetalnessScale 0
 DielectricReflectance 0.076
 BCRMap "{r(D + "_BCR.edds")}"
 OpacityMap "{r(D + "_A.edds")}"
 ManualCascadesShadows 1
 FrontFaceInterior 1
 FresnelPower 3.04
 FresnelBias 0.07
 Backscatterig 0.6
}}
"""); meta(D + ".emat", "EMATResourceClass")
    barn = ""
    for n in rutor():
        for e in ("", "_Trasig"):
            x = f"{A}/{N}_{n}{e}.xob"; mo = f"Kyrka_Korglas_{n}{e}"
            geo = "" if e else (f'   GeometryParams {{\n    GeometryParam UTM_{mo} {{\n     LayerPreset "GlassFire"\n     SurfaceProperties {{\n      "{{3DC7C8A918E3F4A5}}Common/Materials/Game/glass.gamemat"\n     }}\n'
                                "     Mass 0\n     Margin 0\n    }\n   }\n")
            meta(x, "FBXResourceClass", f'   MaterialAssigns {{\n    MaterialAssignClass "{{{gid("ma" + n + e)}}}" {{\n     SourceMaterial "{MATSLOT}"\n     AssignedMaterial "{r(D + ".emat")}"\n    }}\n   }}\n'
                 f"   MeshParams {{\n    MeshParam {mo} {{\n    }}\n   }}\n" + geo)
        et = f"{P}/{N}_{n}.et"
        skriv(et, f"""GenericEntity : "{{86834A0D5920F32F}}Prefabs/Structures/Core/DestructibleGlass_Base.et" {{
 ID "51C4DA20FAD8904E"
 components {{
  MeshObject "{{51C4DA208DB0E200}}" {{
   Object "{r(f"{A}/{N}_{n}.xob")}"
  }}
  RigidBody "{{51C4DA2091875CD5}}" {{
   ResponseIndex "TinyDestructible"
  }}
  SCR_DestructionMultiPhaseComponent "{{51C4DA20F6C21A24}}" {{
   m_aDamagePhases {{
    SCR_DamagePhaseData "{{52B6E4A66D596523}}" {{
     m_PhaseModel "{r(f"{A}/{N}_{n}_Trasig.xob")}"
    }}
   }}
  }}
 }}
}}
"""); meta(et, "EntityPrefabResourceClass")
        barn += f'  GenericEntity : "{r(et)}" {{\n   ID "{gid("barn" + n)}"\n  }}\n'
    et = f"{P}/SO_Kyrka_Korfonster.et"
    skriv(et, f"""Building {{
 ID "50AAD981C1858FC8"
 components {{
  MeshObject "{{0FD32831A0EEB363}}" {{
   Object "{{59CB7DE71B7DD5E9}}Assets/Structures/BuildingsParts/Windows/Win_ChurchSmall_E_A/Win_ChurchSmall_E_A_74x159_B.xob"
  }}
  RigidBody "{{0FD3283195541F4B}}" {{
   ModelGeometry 1
   Static 1
  }}
 }}
 {{
{barn} }}
}}
"""); meta(et, "EntityPrefabResourceClass")
    return r(et)


if __name__ == "__main__":
    if "--" in sys.argv:
        blender(sys.argv[sys.argv.index("--") + 1])
    else:
        b, a = textur(); print(filer())
        if len(sys.argv) > 1:
            from PIL import Image
            u = Image.new("RGB", b.size, (225, 232, 238)); u.paste(b.convert("RGB"), mask=a.convert("L")); u.save(sys.argv[1])
