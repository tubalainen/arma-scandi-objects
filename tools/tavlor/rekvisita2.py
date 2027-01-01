"""Round 2: put the own motifs from omgang2.py into vanilla atlases, then (after the import) write
materials and prefabs.  Step 1: python tools/tavlor/rekvisita2.py tex   Step 2 (after import_asset): ... gen

Layouts measured 2026-12-21 from the decoded vanilla textures (edds2png.py):
  poster A3 / A1: content in x 0..683, y 0..1023 of 1024 (right part unused paper); painted at the A-format
                  aspect 0.707 and squeezed into the rect (assumes the UV maps that rect onto the sheet).
  TablePhotoFrame_01 photo: grey margins, photo in x 70..443, y 0..511 of 512.
  Carpet_03: rug in x 265..1781, y 21..1000 of 2048 x 1024, beige outside.
"""
import json, os, re, sys, secrets
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
MOD = os.path.join(ROOT, 'mod', 'SkandinaviskaObjekt')
VAN = os.path.join(ROOT, '.tmp', 'tavlor', 'van2')
SRC = os.path.join(ROOT, '.tmp', 'tavlor', 'src2')
DATA = 'Assets/Props/Decorations/Rekvisita/Data'
PREF = 'Prefabs/Props/Decorations/Rekvisita'
GFILE = os.path.join(HERE, 'rekvisita_guids.json')

# affischer med nästan helvitt papper: dämpas i materialet, inga helvita ytor (#53)
VITA = {f'Affisch_{n}' for n in 'Allemansratten Arvikafestivalen2004 Fika Kraftskiva Loppis Socialmoderaterna'.split()}
LJUS = ' Color .80 .79 .76 1\n'

KINDS = {
    'A3': dict(atlas='Poster_dubenmesiclesu01_BCR.png', rect=(0, 0, 684, 1024), aspect=297 / 420, scale=2,
               parent='{BA95440BAAD0BE56}Prefabs/Props/Commercial/Posters/PosterSingle_A3.et', src='Poster_A3_mat',
               emat='{8D597086A7C5D6A4}Assets/Props/Commercial/Posters/Data/Poster_dubenmesiclesu01.emat',
               cls='MatPBRBasic', key='BCRMap', id='F0DBA538AC2A0552', what='affisch A3 (vägg)'),
    'A1': dict(atlas='Poster_motoservisnehoda02_BCR.png', rect=(0, 0, 684, 1024), aspect=594 / 841, scale=2,
               parent='{335D3C121AF1A613}Prefabs/Props/Commercial/Posters/PosterSingle_A1.et', src='Poster_A1_mat',
               emat='{6B8F1F3B06763CCF}Assets/Props/Commercial/Posters/Data/Poster_motoservisnehoda02.emat',
               cls='MatPBRBasic', key='BCRMap', id='F0DBA538AC2A0552', what='affisch A1 (vägg)'),
    'Foto': dict(atlas='TablePhotoFrame_01_Photo_V2_BCR.png', rect=(70, 0, 374, 512), aspect=None, scale=2,
                 parent='{1A08789B13DFBAB5}Prefabs/Props/Civilian/TablePhotoFrame_01/TablePhotoFrame_01_base.et',
                 src='TablePhotoFrame_01_Photo',
                 emat='{64523FC7F46BFADD}Assets/Props/Civilian/TablePhotoFrame_01/Data/TablePhotoFrame_01_Photo_V2.emat',
                 cls='MatPBRBasic', key='BCRMap', id='F0DBA538AC2A0552', what='fotoram (bord/hylla)'),
    'Matta': dict(atlas='Carpet_03_Red_BCR.png', rect=(265, 21, 1517, 980), aspect=None, scale=1,
                  parent='{56FB185A7697E02A}Prefabs/Props/Furniture/Carpet_03_base.et', src='Carpet_03',
                  emat='{7C5F00FA6EB9E09F}Assets/Props/Furniture/Carpet_03/Data/Carpet_03_Red.emat',
                  cls='MatPBRBasic', key='BCRMap', id='F0DBA538AC2A0552', what='matta (golv)'),
}

ITEMS = [  # name, kind, motif, title
    ('Affisch_Midsommar', 'A1', 'affisch_midsommar', 'Midsommarfest i bygdegården'),
    ('Affisch_Norrland', 'A1', 'affisch_norrland', 'Norrland – midnattssolens land (reseaffisch)'),
    ('Affisch_Dansband', 'A1', 'affisch_dansband', 'Dansbandskväll i Folkets park'),
    ('Affisch_Nationaldag', 'A1', 'affisch_nationaldag', 'Sveriges nationaldag 6 juni (flagga)'),
    ('Affisch_Socialmoderaterna', 'A1', 'affisch_socialmoderaterna', 'Valaffisch: Socialmoderaterna (fiktivt parti)'),
    ('Affisch_Arvikafestivalen2004', 'A1', 'affisch_arvika2004', 'Arvikafestivalen 2004 (ägarens bild, festivalens OK)'),
    ('Affisch_Kraftskiva', 'A3', 'affisch_kraftskiva', 'Kräftskiva'),
    ('Affisch_Allemansratten', 'A3', 'affisch_allemansratten', 'Allemansrätten'),
    ('Affisch_Loppis', 'A3', 'affisch_loppis', 'Loppis i ladan'),
    ('Affisch_Fika', 'A3', 'affisch_fika', 'Dags för fika'),
    ('Foto_Sommarstugan', 'Foto', 'vykort_stuga', 'Fotoram: Sommarstugan (röd stuga, flagga)'),
    ('Foto_Dalarna', 'Foto', 'vykort_dalarna', 'Fotoram: Hälsningar från Dalarna (dalahäst)'),
    ('Foto_Midsommar', 'Foto', 'vykort_midsommar', 'Fotoram: Midsommarstång'),
    ('Foto_Norrsken', 'Foto', 'foto_norrsken', 'Bordstavla: Norrsken över granskogen'),
    ('Foto_Fyren', 'Foto', 'foto_fyren', 'Bordstavla: Fyren vid havet'),
    ('Foto_Algen', 'Foto', 'foto_algen', 'Bordstavla: Älgen på myren'),
    ('Foto_Skargarden', 'Foto', 'foto_skargarden', 'Bordstavla: Segelbåt i skärgården'),
    ('Foto_Lucia', 'Foto', 'foto_lucia', 'Bordstavla: Luciatåg'),
    ('Foto_GodJul', 'Foto', 'foto_godjul', 'Bordstavla: God Jul (röd stuga i snö)'),
    ('Foto_Blabar', 'Foto', 'foto_blabar', 'Bordstavla: Blåbär och lingon'),
    ('Foto_Bjorkar', 'Foto', 'foto_bjorkar', 'Bordstavla: Höst i björkskogen'),
    ('Foto_Fjall', 'Foto', 'foto_fjall', 'Bordstavla: Midnattssol över fjällen'),
    ('Foto_Eka', 'Foto', 'foto_eka', 'Bordstavla: Sommar vid sjön (eka och brygga)'),
    ('Matta_BlaVit', 'Matta', 'matta_blavit', 'Trasmatta blå/vit'),
    ('Matta_RodGra', 'Matta', 'matta_rodgra', 'Trasmatta röd/grå/grön'),
]


def tex():
    os.makedirs(os.path.join(MOD, DATA), exist_ok=True)
    for name, kind, motif, _ in ITEMS:
        k = KINDS[kind]; sc = k['scale']
        atlas = Image.open(os.path.join(VAN, k['atlas'])).convert('RGBA')
        atlas = atlas.resize((atlas.width * sc, atlas.height * sc), Image.LANCZOS)
        x, y, w, h = [v * sc for v in k['rect']]
        m = Image.open(os.path.join(SRC, motif + '.png')).convert('RGB')
        if k['aspect']:
            m = ImageOps.fit(m, (int(h * k['aspect']), h), Image.LANCZOS).resize((w, h), Image.LANCZOS)
        else:
            m = ImageOps.fit(m, (w, h), Image.LANCZOS)
        r, g, b, a = atlas.split(); rgb = Image.merge('RGB', (r, g, b)); rgb.paste(m, (x, y))
        out = Image.merge('RGBA', (*rgb.split(), a))
        p = os.path.join(MOD, DATA, f'SO_{name}_BCR.tif'); out.save(p, compression='tiff_lzw')
        print(os.path.relpath(p, ROOT), out.size)


def gen():
    guids = json.load(open(GFILE)) if os.path.exists(GFILE) else {}
    plat = ['PC', 'XBOX_ONE', 'XBOX_SERIES', 'PS4', 'PS5', 'HEADLESS']

    def write(rel, text, cls):
        path = os.path.join(MOD, rel); os.makedirs(os.path.dirname(path), exist_ok=True)
        meta = path + '.meta'
        if os.path.exists(meta):
            guids[rel] = re.search(r'Name "\{([0-9A-F]{16})\}', open(meta, encoding='utf-8-sig').read()).group(1)
        g = guids.setdefault(rel, secrets.token_hex(8).upper())
        open(path, 'w', newline='\n').write(text)
        if not os.path.exists(meta):
            conf = '\n'.join(f'  {cls} {p}{"" if p == "PC" else " : PC"} {{\n  }}' for p in plat)
            open(meta, 'w', newline='\n').write(f'MetaFileClass {{\n Name "{{{g}}}{rel}"\n Configurations {{\n{conf}\n }}\n}}\n')
        return '{' + g + '}' + rel

    report = []
    for name, kind, motif, title in ITEMS:
        k = KINDS[kind]
        t = re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"',
                      open(os.path.join(MOD, DATA, f'SO_{name}_BCR.edds.meta'), encoding='utf-8-sig').read()).group(1)
        em = write(f'{DATA}/SO_{name}.emat', f'{k["cls"]} : "{k["emat"]}" {{\n{LJUS if name in VITA else ""} {k["key"]} "{t}"\n}}\n', 'EMATResourceClass')
        srcs = k['src'] if isinstance(k['src'], list) else [k['src']]
        assigns = ''
        for i, sm in enumerate(srcs):
            ag = guids.setdefault(name + ':assign' + ('' if i == 0 else str(i)), secrets.token_hex(8).upper())
            assigns += (f'    MaterialAssignClass "{{{ag}}}" {{\n     SourceMaterial "{sm}"\n'
                        f'     AssignedMaterial "{em}"\n    }}\n')
        et = (f'GenericEntity : "{k["parent"]}" {{\n ID "{k["id"]}"\n components {{\n'
              f'  MeshObject "{{5872F0EB7FA40561}}" {{\n   Materials {{\n'
              f'{assigns}'
              f'   }}\n  }}\n }}\n}}\n')
        pref = write(f'{PREF}/SO_{name}.et', et, 'EntityPrefabResourceClass')
        report.append({'prefab': pref, 'kind': kind, 'what': k['what'], 'title': title})
    json.dump(guids, open(GFILE, 'w'), indent=1, sort_keys=True)
    json.dump(report, open(os.path.join(HERE, 'rekvisita_prefabs.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    for r in report:
        print(r['prefab'])


if __name__ == '__main__':
    {'tex': tex, 'gen': gen}[sys.argv[1]]()
