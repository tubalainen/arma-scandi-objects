"""Write the paintings' materials and prefabs (with .meta) after make_textures.py + import_asset.py.

Per picture:
  Assets/Props/Decorations/Tavlor/Data/SO_Tavla_<name>.emat       MatPBRMulti : vanilla <frame>_V1.emat { BCR_4 own }
  Assets/Props/Decorations/Tavlor/Data/SO_Tavla_<name>_MLOD.emat  MatPBRBasic : vanilla MLOD emat { BCRMap own }  (frames whose
                                                                   MLOD texture has the same atlas layout)
  Prefabs/Props/Decorations/Tavlor/SO_Tavla_<name>.et              GenericEntity : vanilla <frame>_base.et, MeshObject Materials

Texture GUIDs come from the .edds.meta files that the import wrote. Own GUIDs are kept in
tavlor_guids.json next to this script so a re-run keeps them.
  python tools/tavlor/gen_tavlor.py   (from the project root)
"""
import json, os, re, secrets

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', '..', 'mod', 'SkandinaviskaObjekt')
GFILE = os.path.join(HERE, 'tavlor_guids.json')
guids = json.load(open(GFILE)) if os.path.exists(GFILE) else {}
PICS = json.load(open(os.path.join(HERE, 'tavlor.json'), encoding='utf-8'))['pictures']

V = 'Assets/Props/Decorations'
FRAMES = {   # vanilla parents (GUIDs looked up with rdb.py / the .xob strings, 2026-12-21)
    'PaintingBig_01': dict(
        base='{A0683DD8CEF09277}Prefabs/Props/Decorations/Paintings/PaintingBig_01_base.et',
        emat='{AF1CDD2BA786B6CD}' + V + '/PaintingBig_01_620x1000/Data/PaintingBig_01_V1.emat',
        mlod='{6B03B2C17871B421}' + V + '/PaintingBig_01_620x1000/Data/PaintingBig_01_MLOD.emat',
        size_mm='1000 x 620 (liggande)', id='6093E737DAF723A7'),
    'PaintingSmall_01': dict(
        base='{EAEF48AB7A0B6420}Prefabs/Props/Decorations/Paintings/PaintingSmall_01_base.et',
        emat='{C2B04E5420AD10A6}' + V + '/PaintingSmall_01_400x600/Data/PaintingSmall_01_V1.emat',
        mlod='{AD8B60E891DEDE13}' + V + '/PaintingSmall_01_400x600/Data/PaintingSmall_01_MLOD.emat',
        size_mm='400 x 600 (stående)', id='6093E737D53E5603'),
    # Big_02 and Small_02: their MLOD texture is a baked front view with an empty canvas, so they get
    # an own MLOD texture (SO_Tavla_<name>_MLOD_BCR, made by mlod02.py), mlod_tex=True.
    'PaintingBig_02': dict(
        base='{0F12FAFA2E6655E6}Prefabs/Props/Decorations/Paintings/PaintingBig_02_base.et',
        emat='{C148F973C654CF53}' + V + '/PaintingBig_02_550x770/Data/PaintingBig_02_V1.emat',
        mlod='{AACF1BB2806BCBBF}' + V + '/PaintingBig_02_550x770/Data/PaintingBig_02_MLOD.emat', mlod_tex=True,
        size_mm='550 x 770 (stående)', id='F0DBA538AC2A0552'),
    'PaintingSmall_02': dict(
        base='{97AF32CAFC5983A8}Prefabs/Props/Decorations/Paintings/PaintingSmall_02_base.et',
        emat='{5D46DF3FF93E0C10}' + V + '/PaintingSmall_02_450x650/Data/PaintingSmall_02_V1.emat',
        mlod='{D12A289BCFB3A8C8}' + V + '/PaintingSmall_02_450x650/Data/PaintingSmall_02_MLOD.emat', mlod_tex=True,
        size_mm='650 x 450 (liggande)', id='F0DBA538AC2A0552'),
}
PLATFORMS = ['PC', 'XBOX_ONE', 'XBOX_SERIES', 'PS4', 'PS5', 'HEADLESS']


def gid(key):
    if key not in guids:
        guids[key] = secrets.token_hex(8).upper()
    return guids[key]


def write(rel, text, cls):
    path = os.path.join(MOD, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    meta = path + '.meta'
    if os.path.exists(meta):   # keep a GUID that already exists on disk
        g = re.search(r'Name "\{([0-9A-F]{16})\}', open(meta, encoding='utf-8-sig').read()).group(1)
        guids[rel] = g
    g = gid(rel)
    open(path, 'w', newline='\n').write(text)
    if not os.path.exists(meta):
        conf = '\n'.join(f'  {cls} {p}{"" if p == "PC" else " : PC"} {{\n  }}' for p in PLATFORMS)
        open(meta, 'w', newline='\n').write(f'MetaFileClass {{\n Name "{{{g}}}{rel}"\n Configurations {{\n{conf}\n }}\n}}\n')
    return '{' + g + '}' + rel


def tex_ref(rel_edds):
    meta = os.path.join(MOD, rel_edds + '.meta')
    txt = open(meta, encoding='utf-8-sig').read()
    return re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', txt).group(1)


report = []
for p in PICS:
    f = FRAMES[p['frame']]
    n = p['name']
    tex = tex_ref(f'Assets/Props/Decorations/Tavlor/Data/SO_Tavla_{n}_BCR.edds')
    em = write(f'Assets/Props/Decorations/Tavlor/Data/SO_Tavla_{n}.emat',
               f'MatPBRMulti : "{f["emat"]}" {{\n BCR_4 "{tex}" \n}}\n', 'EMATResourceClass')
    assigns = [(p['frame'], em)]
    if f['mlod']:
        mtex = tex_ref(f'Assets/Props/Decorations/Tavlor/Data/SO_Tavla_{n}_MLOD_BCR.edds') if f.get('mlod_tex') else tex
        ml = write(f'Assets/Props/Decorations/Tavlor/Data/SO_Tavla_{n}_MLOD.emat',
                   f'MatPBRBasic : "{f["mlod"]}" {{\n BCRMap "{mtex}" \n}}\n', 'EMATResourceClass')
        assigns.append((p['frame'] + '_MLOD', ml))
    mats = ''.join(
        f'    MaterialAssignClass "{{{gid(n + ":" + src)}}}" {{\n     SourceMaterial "{src}"\n     AssignedMaterial "{ref}"\n    }}\n'
        for src, ref in assigns)
    et = (f'GenericEntity : "{f["base"]}" {{\n ID "{f["id"]}"\n components {{\n'
          f'  MeshObject "{{5872F0EB7FA40561}}" {{\n   Materials {{\n{mats}   }}\n  }}\n }}\n}}\n')
    pref = write(f'Prefabs/Props/Decorations/Tavlor/SO_Tavla_{n}.et', et, 'EntityPrefabResourceClass')
    report.append({'prefab': pref, 'frame': p['frame'], 'size_mm': f['size_mm'], 'title': p['title'], 'artist': p['artist']})

json.dump(guids, open(GFILE, 'w'), indent=1, sort_keys=True)
json.dump(report, open(os.path.join(HERE, 'tavlor_prefabs.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
for r in report:
    print(r['prefab'], '|', r['size_mm'], '|', r['title'])
