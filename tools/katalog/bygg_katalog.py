#!/usr/bin/env python3
"""Bygger PDF-katalogen för kartbyggare (svenska + engelska). Körs från valfri mapp:

    python3 tools/katalog/bygg_katalog.py --version 1.0.11 --datum 2026-12-29

Läser objekten ur Game Master-registret (SkandinaviskaObjekt.conf), texterna ur texter.txt,
måtten ur objektlista/objekt.json och tools/gm/matt.txt, bild 1 ur moddens EditorPreviews och bild 2-3 ur bilder/.
Stannar om ett objekt saknar text, eller om en text saknar objekt. Kräver Pillow, PyMuPDF och Node med Playwright."""
import argparse, base64, fnmatch, glob, html, io, json, os, re, subprocess, sys, tempfile
from PIL import Image
import pymupdf
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..'); M = os.path.join(R, 'mod', 'SkandinaviskaObjekt')
UT = {'sv': 'katalog/Swedish_Objects_katalog_sv.pdf', 'en': 'katalog/Swedish_Objects_catalogue_en.pdf'}
SIDA = 'https://reforger.armaplatform.com/workshop/4011137F1A614505'
las = lambda p: open(p, encoding='utf-8-sig').read()

def register():
    ut = []
    for e in re.findall(r'"\{[0-9A-F]+\}([^"]+\.et)"', las(f'{M}/Configs/Editor/PlaceableEntities/SkandinaviskaObjekt.conf')):
        t = las(f'{M}/{e}')
        g = lambda m: (re.search(m, t) or [None, None])[1]
        bild = g(r'm_Image "\{\w+\}([^"]+)"')
        ut.append(dict(e=e, prefab=g(r': "\{\w+\}([^"]+\.et)"'), titel=g(r'\n\s+Name "([^"]*)"'), bild=bild, namn=os.path.basename(bild)[3:-5]))
    return ut

def texter():
    typer, namn = [], {}
    for r in las(f'{H}/texter.txt').splitlines():
        if not r.strip() or r[0] == '#': continue
        d = [x.strip() for x in r.lstrip('= ').split('|')]
        if r.startswith('=='): typer.append(dict(sv=d[0], en=d[1], obj=[])); continue
        if d[0] in namn: sys.exit(f'Dubbel text: {d[0]}')
        namn[d[0]] = d; typer[-1]['obj'].append(d[0])
    return typer, namn

def matt():
    ut = {}
    for r in las(f'{R}/tools/gm/matt.txt').splitlines():
        if r.startswith('M|'):
            f = r.split('|'); ut[f[1].split('}')[1]] = [[float(x) for x in f[i].split()] for i in (4, 5)]
    # listan för kartgeneratorn har noggrannare mått på husen (utan trädfria zoner), men lägre höjd där taket är en egen del
    for o in json.loads(las(f'{R}/objektlista/objekt.json'))['objekt']:
        b, d, g = o['bredd_x'], o['djup_z'], o['grund_m'] or 0; h = o['hojd']
        if o['prefab'] in ut and 'Flaggstang' not in o['prefab']: h = max(h, ut[o['prefab']][1][1]); ut[o['prefab']] = [[0, -g, 0], [b, h, d]]
    return ut

def pa_vagg(m):   # hänger på väggen, origo i mitten
    return m[0][1] < 0 and abs(m[0][1] + m[1][1]) <= .1 and m[1][2] - m[0][2] < .4

def mattext(m, sp):
    if not m: return ''
    (x0, y0, z0), (x1, y1, z1) = m; vagg = pa_vagg(m)
    d = [x1 - x0, z1 - z0, y1 - y0 if vagg or y0 > -.05 else y1]
    # under 1 m överallt: centimeter
    if max(d) < 1: t = ' × '.join(str(max(1, round(v * 100))) for v in d) + ' cm'
    else:
        t = ' × '.join((f'{v:.1f}' if v >= 1 else f'{v:.2f}') for v in d) + ' m'
        if sp == 'sv': t = t.replace('.', ',')
    if y0 <= -.3 and not vagg:
        g = f'{-y0:.1f}'; t += (f', går {g.replace(".", ",")} m ner i marken' if sp == 'sv' else f', reaches {g} m below ground')
    return t

def jpg(o, k):
    p = f'{H}/bilder/{o["namn"]}_{k}.jpg'
    if os.path.exists(p): b = open(p, 'rb').read()
    elif k == 1:
        s = io.BytesIO(); Image.open(f'{M}/{o["bild"][:-5]}.tif').convert('RGB').save(s, 'JPEG', quality=72, optimize=True); b = s.getvalue()
    else: return ''
    return f'<img src="data:image/jpeg;base64,{base64.b64encode(b).decode()}">'

T = {
 'sv': dict(titel='Katalog för kartbyggare', under='Alla objekt med namn i Workbench, beskrivning och bilder', galler='Gäller modversion', datum='Katalogen gjord', inneh='Innehåll', namnreg='Namnregister', bil='Övriga prefabar',
   sida='sida', antal='objekt', gmplac='Game Master-prefab', kort='Senare versioner av modden kan ha fler objekt. Jämför med versionen du har i Workbench.',
   intro=['Så använder du katalogen', '''<p>Varje objekt har sitt <b>namn i Workbench</b> överst, med fast bredd. Sedan kommer vad objektet är, en beskrivning, mått och mappen där prefaben ligger.</p>
<h3>Hitta ett objekt i World Editor</h3><ol><li>Lägg till modden Swedish Objects som beroende i ditt projekt.</li><li>Öppna Resource Browser och sök på namnet, till exempel <code>SO_Lanthandel_01</code>. Sök på <code>SO_</code> för att se allt.</li><li>Dra prefaben till kartan.</li></ol>
<h3>Bra att veta</h3><ul><li><b>Framsidan</b> pekar längs objektets egen Z-axel (den blå pilen). Undantag: Villa60 har entréer på båda långsidorna, och <code>SO_Forrad_Falu</code> har dörren åt vänster (−X).</li>
<li><b>Mått</b> står som bredd × djup × höjd och är objektets ytterkant med takutsprång. Höjden räknas från marken till högsta punkten, även skorsten och antenn. Sådant som hänger på en vägg har sin nollpunkt i mitten. Hus som går ner i marken har grund under sig, så att de klarar en slänt.</li>
<li><b>Möbler ingår</b> i husen. Du behöver inte möblera dem själv.</li>
<li>Samma objekt finns i <b>Game Master</b>, under fliken Swedish Objects.</li></ul>
<h3>Om bilderna</h3><p>Den första bilden är tagen i spelmotorn. Bilder mot ljusgrå bakgrund är förenklade renderingar som visar objektet snett framifrån och snett bakifrån. Färger och ljus kan skilja sig lite från spelet. För tavlor, affischer och skyltar visas motivet för sig.</p>'''],
   biltext='Modden innehåller också prefabar som inte visas i Game Master. De här går bra att placera ut själv:', biltext2='De här är delar av andra objekt. Lägg inte ut dem för sig:', namnkol='Namn i Workbench'),
 'en': dict(titel='Catalogue for map makers', under='Every object with its Workbench name, description and pictures', galler='Applies to mod version', datum='Catalogue made', inneh='Contents', namnreg='Index of names', bil='Other prefabs',
   sida='page', antal='objects', gmplac='Game Master prefab', kort='Later versions of the mod may have more objects. Compare with the version you have in Workbench.',
   intro=['How to use the catalogue', '''<p>Each object starts with its <b>name in Workbench</b>, in fixed-width type. Then comes what it is, a description, its size and the folder where the prefab is stored.</p>
<h3>Finding an object in World Editor</h3><ol><li>Add the Swedish Objects mod as a dependency of your project.</li><li>Open the Resource Browser and search for the name, for example <code>SO_Lanthandel_01</code>. Search for <code>SO_</code> to see everything.</li><li>Drag the prefab onto the map.</li></ol>
<h3>Good to know</h3><ul><li><b>The front</b> points along the object's own Z axis (the blue arrow). Exceptions: Villa60 has entrances on both long sides, and <code>SO_Forrad_Falu</code> has its door to the left (−X).</li>
<li><b>Sizes</b> are width × depth × height, measured to the outer edges including the eaves. Height is counted from the ground to the highest point, including chimneys and aerials. Things that hang on a wall have their origin in the centre. Buildings that reach below ground have a foundation, so they can stand on a slope.</li>
<li><b>Furniture is included</b> in the buildings. You do not need to furnish them yourself.</li>
<li>The same objects are in <b>Game Master</b>, on the Swedish Objects tab.</li></ul>
<h3>About the pictures</h3><p>The first picture is taken in the game engine. Pictures on a light grey background are simplified renders showing the object from the front and from the back, at an angle. Colours and light can differ slightly from the game. For pictures, posters and signs the artwork is shown on its own.</p>'''],
   biltext='The mod also has prefabs that are not shown in Game Master. These are fine to place on their own:', biltext2='These are parts of other objects. Do not place them on their own:', namnkol='Name in Workbench'),
}
CSS = '''@page{size:A4;margin:14mm 12mm 16mm}*{box-sizing:border-box}body{margin:0;font:9pt/1.38 "Noto Sans","DejaVu Sans","Liberation Sans",sans-serif;color:#1d2a35;-webkit-print-color-adjust:exact}
code,.n{font-family:"Liberation Mono","DejaVu Sans Mono",monospace}a{color:inherit;text-decoration:none}
.oms{height:266mm;border-radius:2mm;page-break-after:always;background:#0f3a5f;color:#fff;padding:18mm 16mm;display:flex;flex-direction:column}.oms h1{font-size:44pt;line-height:1.05;margin:0 0 4mm}.oms h2{font-size:20pt;font-weight:400;margin:0 0 2mm}.oms p{font-size:12pt;margin:0;color:#d5e2ec}
.oms .v{margin:9mm 0 9mm;background:#fecb00;color:#0f2436;padding:5mm 7mm;align-self:flex-start;border-radius:2mm}.oms .v b{font-size:25pt;display:block;line-height:1.2}.oms .v span{font-size:12pt}
.oms .g{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm;margin-bottom:auto}.oms .g img{width:100%;display:block;border-radius:1mm}.oms small{font-size:9.5pt;color:#d5e2ec}
h2.s{font-size:20pt;margin:0 0 4mm;color:#0f3a5f}h3{font-size:12pt;margin:5mm 0 1.5mm;color:#0f3a5f}.intro{font-size:10.5pt;page-break-after:always}.intro li{margin-bottom:1.5mm}
.toc{page-break-after:always}.toc a{display:flex;font-size:10.5pt;padding:1.45mm 0;border-bottom:.2mm solid #d6dee4}.toc span{flex:1}.toc i{font-style:normal;color:#5b6b78;width:28mm;text-align:right}.toc b{width:14mm;text-align:right}
.typ{break-before:page}.typ.flyt{break-before:auto;margin-top:7mm}.typ>h2{font-size:17pt;margin:0 0 1mm;color:#fff;background:#0f3a5f;padding:1.6mm 4mm;border-radius:1mm;break-after:avoid;display:flex}.typ>h2 em{font-style:normal;font-size:10pt;margin-left:auto;align-self:center;font-weight:400}
.o{display:flex;gap:4mm;padding:2.4mm 0;border-bottom:.2mm solid #cfd8de;break-inside:avoid}.t{width:66mm;flex:none}.b{flex:1;display:flex;gap:2mm;align-items:flex-start}.b img{width:38.6mm;height:28.95mm;border-radius:.8mm;display:block}
.n{font-size:9.3pt;font-weight:700;color:#0b4f86;overflow-wrap:anywhere;line-height:1.25}.r{font-weight:700;margin:.4mm 0}.t p{margin:0 0 .8mm}.m{font-size:7.8pt;color:#33434f}.p{font-size:6.6pt;color:#5b6b78;overflow-wrap:anywhere;line-height:1.25}
.reg{columns:3;column-gap:5mm;font-size:6.7pt;line-height:1.5}.reg a{display:flex;break-inside:avoid}.reg span{flex:1;overflow-wrap:anywhere}.ny{break-before:page}
table{width:100%;border-collapse:collapse;margin:2mm 0 6mm}td{border-bottom:.2mm solid #cfd8de;padding:1.5mm 2mm 1.5mm 0;vertical-align:top}td:first-child{width:72mm;font-size:8pt;font-weight:700;color:#0b4f86;overflow-wrap:anywhere}'''

def titel(o, d, sp):
    if len(d) > 4 and sp == 'en': return d[4]
    if len(d) > 3 and d[3] and sp == 'sv': return d[3]
    m = re.match(r'(.*?)\s*\(([^()]*)\)\s*$', o['titel'] or '')
    t = (m[1] if sp == 'sv' else m[2]) if m else o['titel']
    return t[:1].upper() + t[1:]

def dok(sp, reg, typer, namn, mt, a, sidor):
    L = T[sp]; q = html.escape; bn = {o['namn']: o for o in reg}
    vis = lambda o: os.path.basename(o['prefab'] or o['e'])[:-3]
    h = [f'<!doctype html><html lang="{sp}"><meta charset="utf-8"><title>Swedish Objects {a.version}: {L["titel"]}</title><style>{CSS}</style>']
    oms = ''.join(jpg(bn[n], k) for n, k in OMSLAG)
    h.append(f'<section class="oms"><h1>Swedish Objects</h1><h2>{L["titel"]}</h2><p>{L["under"]}</p><div class="v"><span>{L["galler"]}</span><b>{a.version}</b><span>{len(reg)} {L["antal"]}</span></div><div class="g">{oms}</div><small>{L["datum"]} {a.datum}. {L["kort"]}<br>{SIDA}</small></section>')
    h.append(f'<section class="intro"><h2 class="s">{L["intro"][0]}</h2><p><b>{L["galler"]} {a.version}</b> ({a.datum}). {L["kort"]}</p>{L["intro"][1]}</section>')
    h.append(f'<section class="toc"><h2 class="s">{L["inneh"]}</h2>')
    rad = lambda id, t, n: f'<a href="#{id}"><span>{q(t)}</span><i>{n}</i><b>{sidor.get(id, "")}</b></a>'
    h += [rad(f't{i}', t[sp], f'{len(t["obj"])} {L["antal"]}') for i, t in enumerate(typer)] + [rad('bil', L['bil'], ''), rad('reg', L['namnreg'], ''), '</section>']
    for i, t in enumerate(typer):
        h.append(f'<section class="typ{" flyt" if i and len(t["obj"]) < 60 else ""}"><h2 id="t{i}">{q(t[sp])}<em>{len(t["obj"])} {L["antal"]}</em></h2>')
        for n in t['obj']:
            o = bn[n]; d = namn[n]; m = mattext(mt.get(o['prefab']), sp); p = o['prefab'] or o['e']
            h.append(f'<div class="o" id="o_{n}"><div class="t"><div class="n"{f" style=font-size:{300 / len(vis(o)):.1f}pt" if len(vis(o)) > 32 else ""}>{vis(o)}</div><div class="r">{q(titel(o, d, sp))}</div><p>{q(d[1 if sp == "sv" else 2])}</p>'
                     + (f'<div class="m">{m}</div>' if m else '') + f'<div class="p">{os.path.dirname(p)}/' + ('' if o['prefab'] else f' ({L["gmplac"]})') + f'</div></div><div class="b">{"".join(jpg(o, k) for k in (1, 2, 3))}</div></div>')
        h.append('</section>')
    h.append(f'<section class="ny"><h2 class="s" id="bil">{L["bil"]}</h2>')
    for tk, rub in (('+', L['biltext']), ('-', L['biltext2'])):
        h.append(f'<p>{rub}</p><table>' + ''.join(f'<tr><td class="n">{q(d[0])}</td><td>{q(d[1 if sp == "sv" else 2])}</td></tr>' for x, d in BIL if x == tk) + '</table>')
    h.append(f'</section><section class="ny"><h2 class="s" id="reg">{L["namnreg"]}</h2><div class="reg">')
    h += [f'<a href="#o_{o["namn"]}"><span class="n" style="font-size:{6.7 if len(vis(o)) < 34 else 6.1}pt">{vis(o)}</span><b>{sidor.get("o_" + o["namn"], "")}</b></a>' for o in sorted(reg, key=lambda o: vis(o).lower())]
    return '\n'.join(h) + '</div></section></html>'

BIL = []
OMSLAG = [('House_Wooden_E_1I01_Falu', 1), ('Lanthandel_01', 2), ('Kyrka_Landsort', 1), ('Fontan_01', 1), ('Rabatt_Rund_Sommar', 2), ('Dalahast', 1), ('Fsk_Gunghast', 2), ('Butik_Gondol_A', 2), ('Moraklocka_Rod', 2)]
JS = '''const {chromium}=require('playwright');(async()=>{const [,,i,o,f]=process.argv;const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+i,{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:o,format:'A4',printBackground:true,preferCSSPageSize:true,displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:f,tagged:true,outline:true});await b.close()})()'''

def pdf(h, ut, fot):
    with tempfile.TemporaryDirectory() as d:
        open(f'{d}/k.html', 'w', encoding='utf-8').write(h); open(f'{d}/k.js', 'w').write(JS)
        subprocess.run(['node', f'{d}/k.js', f'{d}/k.html', ut, fot], check=True)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--version', required=True, help='modversionen katalogen gäller'); ap.add_argument('--datum', required=True); ap.add_argument('--sprak', nargs='*', default=['sv', 'en'])
    a = ap.parse_args(); reg = register(); typer, namn = texter(); mt = matt()
    R1 = {o['namn'] for o in reg}; utan = sorted(R1 - set(namn)); over = sorted(set(namn) - R1)
    if utan or over: sys.exit(f'Saknar text i texter.txt: {utan}\nText utan objekt i modden: {over}')
    for r in las(f'{H}/bilaga.txt').splitlines():
        if r[:1] in '+-' and r: BIL.append((r[0], [x.strip() for x in r[1:].split('|')]))
    med = {o['prefab'] for o in reg}; monster = [m.strip() for _, d in BIL for m in d[0].split(',')]
    for p in glob.glob(f'{M}/Prefabs/**/*.et', recursive=True):
        n = os.path.basename(p)[:-3]
        if os.path.relpath(p, M).replace(os.sep, '/') not in med and not any(fnmatch.fnmatchcase(n, m) for m in monster): print('OBS, saknas i bilaga.txt:', n)
    print('Utan mått:', [o['namn'] for o in reg if o['prefab'] not in mt]); print('Bara en bild:', [o['namn'] for o in reg if not os.path.exists(f'{H}/bilder/{o["namn"]}_2.jpg')])
    os.makedirs(f'{R}/katalog', exist_ok=True)
    for sp in a.sprak:
        ut = os.path.abspath(f'{R}/{UT[sp]}'); L = T[sp]
        fot = f'<div style="font:7.5pt sans-serif;color:#445;width:100%;padding:0 12mm;display:flex"><span style="flex:1">Swedish Objects: {L["titel"]}. <b>{L["galler"]} {a.version}</b></span><span class="pageNumber"></span></div>'
        sidor = {}
        for varv in range(3):   # sidnumren i innehåll och register kommer ur föregående varv
            pdf(dok(sp, reg, typer, namn, mt, a, sidor), ut, fot); doc = pymupdf.open(ut); nya = {}
            for sid in doc:
                for l in sid.get_links():
                    n = l.get('nameddest') or l.get('name')
                    if n and l.get('page', -1) >= 0: nya[n] = l['page'] + 1
            klar = nya == sidor; sidor = nya
            if klar: break
        if len(sidor) != len(reg) + len(typer) + 2: sys.exit(f'Fel antal länkmål: {len(sidor)}')
        print(UT[sp], len(doc), 'sidor', os.path.getsize(ut) // 1000, 'kB')
if __name__ == '__main__': main()
