"""Karta (png), lista (md + csv) och checklista (html att fylla i, md att läsa) till granskaren. Anropas av granskning.py."""
import csv, html, io, json, math
from pathlib import Path
import granskning as K

U = K.U
FARG = ["#d9705f", "#e0a458", "#b98b5e", "#a58bc9", "#5fa8d3", "#7a8f6a", "#7fb8a4", "#e58fb1", "#f2c14e", "#6f8fd0", "#c9a27a", "#4b9fb5"]
PUNKTER = ["Dörrar", "Klotter, tavlor, skyltar", "Knappar, lampor, stegar", "Flyter eller sticker igenom"]
STRAND = "Sjöbodar och båthus vid stranden"


def avdnamn(u):
    return list(dict.fromkeys(t["avd"] for t in u))


def karta(ting, u, spawn, avdel, us):
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, fet=False: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if fet else "segoeui.ttf"), n)  # noqa: E731
    namn, sk = avdnamn(u), 9
    # rader på papperet: husen i tre, det lilla i en egen med större skala
    rader = [(avdel[0][1] - 11, avdel[2][2], sk), (avdel[3][1], avdel[4][2], sk), (avdel[5][1], avdel[6][2], 14), (avdel[7][1], avdel[-1][2], 27)]
    B = max(int((b - a) * s) for a, b, s in rader) + 90
    hojd = [int(82 * s) + 90 for _, _, s in rader]
    kol, radh = 4, 25
    lh = (math.ceil((len(u) + len(namn)) / kol) + 1) * radh
    im = Image.new("RGB", (B, 130 + sum(hojd) + 620 + lh), "#f7f5ef")
    d = ImageDraw.Draw(im)
    d.text((40, 20), "Swedish Objects: granskningskarta (TEST)", fill="#222", font=F(44, True))
    d.text((40, 78), "Arlands flygplats, landningsbanan. Väster till vänster, norr uppåt. S = startplats för civila, US = startplats för US.", fill="#444", font=F(24))
    y0 = 130
    for (a, b, s), h in zip(rader, hojd):
        X, Y = lambda v: 40 + (v - a) * s, lambda q: y0 + 50 + (81 - q) * s                   # noqa: B023,E731
        d.rectangle([X(a), Y(81), X(b), Y(-1)], fill="#dedbd1")
        for i, (n, sa, sb, _) in enumerate(avdel):
            if a <= sa < b:
                d.line([X(sa), Y(81), X(sa), Y(-1)], fill="#fff", width=4)
                txt = f"{i + 1}. {n}"
                f = F(24, True)
                while d.textlength(txt, font=f) > (sb - sa) * s - 8 and f.size > 13:
                    f = F(f.size - 1, True)
                d.text((X(sa) + 5, y0 + 12), txt, fill="#333", font=f)
        klar = set()
        for t in ting:
            r = t["ruta"]
            if t["avd"] == STRAND or not a <= r[0] < b:
                continue
            ruta = [X(r[0]), Y(r[3]), X(r[2]), Y(r[1])]
            if tuple(r) not in klar:
                klar.add(tuple(r))
                d.rectangle(ruta, fill=FARG[namn.index(t["avd"])], outline="#333")
        per = {}
        for t in u:
            r = t["ruta"]
            if t["avd"] != STRAND and a <= r[0] < b:
                per.setdefault(tuple(r), []).append(t)
        for r, ts in per.items():
            for t in ts:
                p = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
                if len(ts) > 1:                                     # på mur eller bord: numret där saken hänger
                    p = tuple(U.till_sq([(t["x"], t["z"])])[0])
                f = F(26 if r[2] - r[0] > 7 and t["hus"] else 15 if len(ts) == 1 else 13, True)
                j = ts.index(t)
                d.text((X(p[0]), Y(p[1]) + ((j % 2) * 26 - 13 if len(ts) > 1 else 0)), str(t["nr"]), fill="#111", font=f, anchor="mm", stroke_width=1 if len(ts) > 1 else 0, stroke_fill="#fff")
        for n, x, z, _ in spawn[:-1]:
            sv, q = U.till_sq([(x, z)])[0]
            if a <= sv < b:
                d.ellipse([X(sv) - 15, Y(q) - 15, X(sv) + 15, Y(q) + 15], fill="#1d6f42")
                d.text((X(sv), Y(q)), "S", fill="#fff", font=F(20, True), anchor="mm")
        sv, q = U.till_sq([us[:2]])[0]
        if a <= sv < b:
            d.ellipse([X(sv) - 17, Y(q) - 17, X(sv) + 17, Y(q) + 17], fill="#1f4e9c")
            d.text((X(sv), Y(q)), "US", fill="#fff", font=F(17, True), anchor="mm")
        y0 += h
    # stranden, i spelets väderstreck
    st = [t for t in u if t["avd"] == STRAND]
    sx, sz = spawn[-1][1:3]
    x0, x1, z0, z1 = min([t["x"] for t in st] + [sx]) - 25, max([t["x"] for t in st] + [sx]) + 25, min([t["z"] for t in st] + [sz]) - 25, max([t["z"] for t in st] + [sz]) + 25
    s = min(520 / (z1 - z0), (B - 80) / (x1 - x0))
    d.text((40, y0 + 8), f"{len(namn)}. {STRAND} (norra kusten, x {st[0]['x']:.0f}, z {st[0]['z']:.0f}; börja på platsen \"{len(spawn)} Sjöbodar och båthus\")", fill="#333", font=F(24, True))
    X, Y = lambda v: 40 + (v - x0) * s, lambda v: y0 + 50 + (z1 - v) * s                       # noqa: E731
    for i in range(int((x1 - x0) * s) // 6):
        for j in range(int((z1 - z0) * s) // 6):
            h = U.mark(x0 + i * 6 / s, z1 - j * 6 / s)
            d.rectangle([40 + i * 6, y0 + 50 + j * 6, 46 + i * 6, y0 + 56 + j * 6], fill="#a9cbd6" if h < 0 else "#d9dcc0")
    for t in st:
        d.ellipse([X(t["x"]) - 17, Y(t["z"]) - 17, X(t["x"]) + 17, Y(t["z"]) + 17], fill="#fff", outline="#333")
        d.text((X(t["x"]), Y(t["z"])), str(t["nr"]), fill="#111", font=F(17, True), anchor="mm")
    d.ellipse([X(sx) - 15, Y(sz) - 15, X(sx) + 15, Y(sz) + 15], fill="#1d6f42")
    d.text((X(sx), Y(sz)), "S", fill="#fff", font=F(20, True), anchor="mm")
    y0 += 620
    celler = []
    for i, n in enumerate(namn):
        celler += [(f"{i + 1}. {n}", None)] + [(f"{t['nr']}  {t['titel'].split(' (')[0]}", FARG[i]) for t in u if t["avd"] == n]
    per = math.ceil(len(celler) / kol)
    for i, (t, f) in enumerate(celler):
        x, yy = 40 + i // per * ((B - 80) // kol), y0 + i % per * radh
        if f:
            d.rectangle([x, yy + 6, x + 12, yy + 18], fill=f)
        d.text((x + (20 if f else 0), yy), t, fill="#222", font=F(18, not f))
    im.save(K.UT / "karta.png", optimize=True)


def lista(u, spawn, bort, us):
    L = ["# Granskningskartan: vad som står var", "", "Genererad av `tools/granskning/granskning.py`, ändra inte här. Numren är samma som på `karta.png`. x och z är spelets koordinater.", ""]
    for i, n in enumerate(avdnamn(u), 1):
        L += [f"## {i}. {n}", "", "| Nr | Namn | Prefab | x | z |", "|---|---|---|---|---|"] + [f"| {t['nr']} | {t['titel']} | `{t['namn']}` | {t['x']:.0f} | {t['z']:.0f} |" for t in u if t["avd"] == n] + [""]
    L += ["## Startplatser", "", f"- US, US - Utställningens början: x {us[0]:.0f}, z {us[1]:.0f}", "", "Civila:", "", *[f"- {i:02d} {a}: x {x:.0f}, z {z:.0f}" for i, (a, x, z, _) in enumerate(spawn, 1)], "", "## Inte uppställda", "", *[f"- `{n}`: {v}" for n, v in bort], ""]
    U.skriv(K.UT / "lista.md", "\n".join(L))
    f = io.StringIO()
    w = csv.writer(f, delimiter=";", lineterminator="\n")
    w.writerow(["nr", "namn", "prefab", "avdelning", "x", "z"])
    w.writerows([t["nr"], t["titel"], t["namn"], t["avd"], round(t["x"]), round(t["z"])] for t in u)
    (K.UT / "lista.csv").write_text("\ufeff" + f.getvalue(), encoding="utf-8", newline="")


def checklista(u):
    E = html.escape
    data, kropp = [], []
    M = ["# Checklista för granskningskartan", "", "Enklast är att öppna `checklista.html` i en webbläsare, kryssa och trycka på **Kopiera svaret**.", "",
         "Skriv annars en rad per fel: nummer, vad som är fel, gärna en skärmbild. Hus utan rad räknas som godkända.", ""]
    for i, n in enumerate(avdnamn(u), 1):
        ts = [t for t in u if t["avd"] == n]
        stor = any(t["hus"] for t in ts)
        kropp.append(f"<details {'open' if i == 1 else ''}><summary>{i}. {E(n)} ({len(ts)} st)</summary>")
        M += [f"## {i}. {n}", ""] + (["Leta efter fel i varje hus: " + ", ".join(p.lower() for p in PUNKTER) + ".", ""] if stor else [])
        for t in ts:
            data.append([t["nr"], t["titel"]])
            val = "".join(f"<label><input type=checkbox data-p='{E(p)}'>{E(p)}</label>" for p in (PUNKTER if t["hus"] else [])) or ""
            kropp.append(f"<div class=rad data-nr={t['nr']}><b>{t['nr']}</b> {E(t['titel'])}<span class=val><label class=ok><input type=checkbox class=allt>OK</label>"
                         f"{'<em>Fel på:</em>' + val if val else ''}</span><input class=txt placeholder='Vad är fel? (lämna tomt om allt är bra)'></div>")
            M.append(f"- [ ] {t['nr']} {t['titel']}")
        kropp.append("</details>")
        M.append("")
    U.skriv(K.UT / "checklista.md", "\n".join(M))
    sida = """<!DOCTYPE html><html lang=sv><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Checklista: Swedish Objects granskningskarta</title>
<style>body{font:16px/1.45 system-ui,sans-serif;max-width:900px;margin:0 auto;padding:16px;background:#f7f5ef;color:#222}summary{font-size:20px;font-weight:600;padding:10px 0;cursor:pointer}
.rad{background:#fff;border:1px solid #ddd;border-radius:8px;padding:10px;margin:8px 0}.val{display:flex;flex-wrap:wrap;gap:4px 16px;margin:6px 0}.ok{font-weight:600;color:#1d6f42}.txt{width:100%;box-sizing:border-box;padding:7px;font:inherit}
em{color:#a33}.bar{position:sticky;top:0;background:#f7f5ef;padding:10px 0;border-bottom:1px solid #ccc}button{font:inherit;padding:8px 16px;margin-right:8px}textarea{width:100%;height:180px;box-sizing:border-box}</style>
<h1>Checklista: Swedish Objects granskningskarta</h1>
<p>Gå runt på kartan. Välj US för att börja vid utställningens början, eller civil för att välja bland tolv startplatser. Numren står på karta.png. Kryssa <b>OK</b> om allt är bra. Är något fel: kryssa vad och skriv en kort rad. Svaren sparas i webbläsaren medan du håller på.</p>
<p><b>I varje hus:</b> öppna och stäng alla dörrar, gå upp på alla våningar. Titta om klotter, tavlor och skyltar sitter rätt på väggen. Prova knappar, lampor och stegar. Se efter om något flyter i luften, sticker igenom en vägg eller spärrar vägen.</p>
<div class=bar><button id=k>Kopiera svaret</button><span id=s></span></div>@KROPP@<h2>Övrigt</h2><textarea id=o placeholder="Annat du såg, till exempel hack eller låg bildfrekvens"></textarea><h2>Svaret att skicka</h2><textarea id=ut readonly></textarea>
<script>
const R=[...document.querySelectorAll('.rad')],N='so-granskning',o=document.getElementById('o'),ut=document.getElementById('ut'),s=document.getElementById('s');
function las(r){return{a:r.querySelector('.allt').checked,p:[...r.querySelectorAll('[data-p]:checked')].map(x=>x.dataset.p),t:r.querySelector('.txt').value.trim()}}
function upp(){let ok=[],fel=[],d={o:o.value};for(const r of R){const v=las(r),nr=r.dataset.nr;d[nr]=v;if(v.p.length||v.t)fel.push(nr+' '+r.childNodes[1].textContent.trim()+': '+[v.p.join(', '),v.t].filter(Boolean).join(' - '));else if(v.a)ok.push(nr)}
try{localStorage[N]=JSON.stringify(d)}catch(e){}const kvar=R.length-ok.length-fel.length;s.textContent=ok.length+' OK, '+fel.length+' med fel, '+kvar+' kvar';
ut.value='GRANSKNING Swedish Objects 1.0.11\\nFel ('+fel.length+'):\\n'+(fel.join('\\n')||'inga')+'\\n\\nOK ('+ok.length+'): '+ok.join(', ')+'\\nInte tittat på: '+kvar+'\\nÖvrigt: '+(o.value||'-')}
try{const d=JSON.parse(localStorage[N]||'{}');o.value=d.o||'';for(const r of R){const v=d[r.dataset.nr];if(!v)continue;r.querySelector('.allt').checked=v.a;r.querySelector('.txt').value=v.t;r.querySelectorAll('[data-p]').forEach(x=>x.checked=v.p.includes(x.dataset.p))}}catch(e){}
document.addEventListener('input',upp);document.getElementById('k').onclick=()=>{upp();ut.select();(navigator.clipboard?navigator.clipboard.writeText(ut.value):Promise.reject()).catch(()=>document.execCommand('copy'));s.textContent='Kopierat. Klistra in det i ett meddelande.'};upp();
</script></html>"""
    U.skriv(K.UT / "checklista.html", sida.replace("@KROPP@", "\n".join(kropp)))


def skriv_allt(ting, u, spawn, avdel, bort, us):
    K.UT.mkdir(exist_ok=True)
    karta(ting, u, spawn, avdel, us)
    lista(u, spawn, bort, us)
    checklista(u)
