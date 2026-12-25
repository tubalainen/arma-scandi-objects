"""Fabrikens påbyggnad och bilder ur mätningen.

    python tools\\hallar\\fabrik_plan.py ut       portar, ytterdörrar, våningsplan, tak -> förslag på påbyggnad (fabrik_ute.json)
    python tools\\hallar\\fabrik_plan.py auto 0.1 6.19   dörrar, påbyggnad, ventilation, kameror -> fabrik_ute/_dorr/_bilder.json
    python tools\\hallar\\fabrik_plan.py bilder   väljer plana väggytor -> fabrik_bild.json
    python tools\\hallar\\fabrik_plan.py detaljer  småsaker på vanillas bord och längs väggarna -> fabrik_detalj.json
Sedan slås de ihop till fabrik_plac.json, som gen_hallar.py läser. Rådata sparas i probe_1.txt / probe_2.txt.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import inred

HERE = Path(__file__).resolve().parent
TMP = inred.TMP
MODE = sys.argv[1]
OUTDIR = {(0, -1): 0, (0, 1): 180, (-1, 0): 90, (1, 0): 270}       # utåt -> yaw så att lokal -Z pekar utåt


def merge():
    out = []
    for f in ("fabrik_ute.json", "fabrik_bild.json", "fabrik_detalj.json"):
        if (HERE / f).exists():
            out += json.loads((HERE / f).read_text(encoding="utf-8"))
    (HERE / "fabrik_plac.json").write_text(json.dumps(out, indent=0, ensure_ascii=False), encoding="utf-8")
    print("placerat:", len(out))


roots, rays, multi = inred.parse()
fk = next((v for k, v in roots.items() if "/SO_Fabrik.et" in k), None)
fa = {(x, z): ys for (t, x, z), ys in multi.items() if t == "fa"}


def levels():
    c = Counter(round(y * 20) / 20 for ys in fa.values() for y in ys)
    return [(round(y, 2), n) for y, n in sorted(c.items()) if n > 60]


def outside(x, z):
    k = (round(x * 2) / 2, round(z * 2) / 2)
    return not [y for y in fa.get(k, []) if y > 1.5]


def inne(x, z, f):
    """Mätpunkten står på ett golv på höjden f och har tak över sig (alltså inte ute och inte i en vägg)."""
    ys = fa.get((round(x * 2) / 2, round(z * 2) / 2), [])
    return any(abs(y - f) < .15 for y in ys) and any(y > f + 1.9 for y in ys)


if MODE in ("bilder", "detaljer"):
    VAN = inred.vanillamobler(*inred.FABRIKSMOBLER)
    fk["kids"] += VAN
    print("vanillamöbler", len(VAN))
    TRAFF = [(x + dx * d, y, z + dz * d) for (t, x, y, z, dx, dz), d in rays.items() if t == "fw" and d is not None]      # väggar, pelare, maskiner
    rays = {k: d for k, d in rays.items() if k[0] == "fw" and inne(k[1], k[3], min((float(a) for a in sys.argv[2:]), key=lambda q: abs(k[2] - 1.6 - q)))}
if MODE == "ut":
    print("nivåer (höjd, antal):", levels())
    res = []
    for k in fk["kids"]:
        if k["d"] or not re.search("door", k["m"], re.I):
            continue
        lo, hi = k["lo"], k["hi"]
        cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
        nrm = (1, 0) if hi[0] - lo[0] < hi[2] - lo[2] else (0, 1)
        o = [d for d in (nrm, (-nrm[0], -nrm[1])) if outside(cx + 2 * d[0], cz + 2 * d[1])]
        tag = f"UTE {o[0]}" if len(o) == 1 else "inne"
        print(f"{k['m']:48} x {lo[0]:7.2f}..{hi[0]:7.2f} y {lo[1]:6.2f}..{hi[1]:6.2f} z {lo[2]:7.2f}..{hi[2]:7.2f} fwd {[round(v) for v in k['ax'][2]]} {tag}")
        if len(o) == 1:
            res.append((k["m"], lo, hi, o[0]))
    print("tak: ", [(round(y, 1), n) for y, n in Counter(round(ys[0] * 5) / 5 for ys in fa.values() if ys).most_common(14)])
    for z in range(-9, 20):
        print(f"{z:4}", "".join(" ." if not fa.get((float(x), float(z))) else f"{min(99, max(0, round(fa[(float(x), float(z))][0]))):2d}" for x in range(-21, 21)))
elif MODE == "auto":
    # ---- ytterdörrar: vilka, åt vilket håll ut, slår de ut?
    FASAD = {}                                   # (axel, tecken) -> {(u, y): plan}
    for (t, x, y, z, dx, dz), d in rays.items():
        if t == "fx" and d is not None:
            FASAD.setdefault((int(-dx), int(-dz)), {})[(z if dx else x, y)] = (x + dx * d) if dx else (z + dz * d)

    def ute(k):
        lo, hi = k["lo"], k["hi"]
        cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
        n = (1, 0) if hi[0] - lo[0] < hi[2] - lo[2] else (0, 1)
        o = [d for d in (n, (-n[0], -n[1])) if outside(cx + 2 * d[0], cz + 2 * d[1])]
        return o[0] if len(o) == 1 else None

    dorrar = [(k, ute(k)) for k in fk["kids"] if not k["d"] and re.search("door", k["m"], re.I)]
    dorrar = [(k, o) for k, o in dorrar if o and k["hi"][1] > 1]
    for k, o in dorrar:
        print("ytterdörr", k["m"], [round(v, 2) for v in k["lo"] + k["hi"]], "ut", o)
    flip = set()
    for nr, karm, blad, ut in inred.sving(fk["kids"], ute):
        typ = "garage" if "garage" in karm.lower() else "metal" if "metal" in karm.lower() else "village" if "village" in karm.lower() else None
        print("blad", nr, blad, "slår ut" if ut else "slår in", typ)
        if not ut and typ:
            flip.add((typ, nr))
    (HERE / "fabrik_dorr.json").write_text(json.dumps(sorted(flip)))
    # ---- fasadrutor
    from math import ceil as np_ceil
    glas = [(k["lo"], k["hi"]) for k in fk["kids"] if not k["d"] and re.search("win|glass|door|ladder", k["m"], re.I)]
    upptaget = []                                # (o, u0, u1, y0, y1)

    def ruta(o, u0, u1, y0, y1, tol, hel=False):
        """Planet längst ut om hela rutan är vägg utan öppningar, annars None. hel: varje mätpunkt måste träffa."""
        if hel and any(FASAD.get(o, {}).get((a / 2, b / 2)) is None for a in range(int(np_ceil(u0 * 2)), int(u1 * 2 // 1) + 1)
                       for b in range(int(np_ceil(y0 * 2)), int(y1 * 2 // 1) + 1)):
            return None
        pts = [p for (u, y), p in FASAD.get(o, {}).items() if u0 <= u <= u1 and y0 <= y <= y1]
        full = (int((u1 - u0) / .5)) * max(1, int((y1 - y0) / .5))
        if len(pts) < full * .9:
            return None
        if max(pts) - min(pts) > tol:
            return None
        plan, i = (max if sum(o) > 0 else min)(pts), 2 if o[0] else 0
        for lo, hi in glas:
            c = (lo[2 - i] + hi[2 - i]) / 2
            if abs(c - plan) < 1 and lo[i] < u1 and u0 < hi[i] and lo[1] < y1 and y0 < hi[1]:
                return None
        if any(q[0] == o and q[1] < u1 and u0 < q[2] and q[3] < y1 and y0 < q[4] for q in upptaget):
            return None
        return plan

    ute_json = []

    def satt(namn, o, u, y, plan, b=None):
        p = (plan, u) if o[0] else (u, plan)
        ute_json.append([namn, round(p[0], 3), round(y, 3), round(p[1], 3), OUTDIR[o]])
        if b:
            upptaget.append((o, u + b[0], u + b[1], y + b[2], y + b[3]))
        print("PÅ:", namn, "fasad", o, "u", round(u, 2), "y", round(y, 2), "plan", round(plan, 2))

    grupper = defaultdict(list)
    for k, o in dorrar:
        if "garage" in k["m"].lower():
            grupper[o].append(k)
    for o, ks in sorted(grupper.items(), key=lambda q: -len(q[1])):
        i = 2 if o[0] else 0
        a, b, top = min(k["lo"][i] for k in ks), max(k["hi"][i] for k in ks), max(k["hi"][1] for k in ks)
        print("portgrupp", o, len(ks), round(a, 2), round(b, 2), "topp", round(top, 2))
        ok = False
        for tol in (.15, .4):
            for dy in (.25, .4, .6, .8, 1.0, 1.3):
                for s_ in (0, .5, -.5, 1, -1, 1.5, -1.5, 2, -2, 3, -3):
                    u = (a + b) / 2 + s_
                    if ok or (b - a <= 12 and not (u - 6.1 <= a + .1 and b - .1 <= u + 6.1)):
                        continue
                    pl = ruta(o, u - 6.05, u + 6.05, top + dy - .1, top + dy + .5, tol)
                    if pl is not None:
                        satt("SO_Fabrik_Lasttak", o, u, top + dy, pl, (-6.05, 6.05, -.1, 2.4))
                        ok = True
        if not ok:
            print("INGEN PLATS för lasttak", o)
        break                                    # ett lasttak: största portgruppen
    for k, o in dorrar:
        if "village" in k["m"].lower():
            i = 2 if o[0] else 0
            u, top = (k["lo"][i] + k["hi"][i]) / 2, k["hi"][1]
            for dy in (.15, .3, .5, .8):
                pl = ruta(o, u - 1.3, u + 1.3, top + dy - .05, top + dy + .4, .4)
                if pl is not None:
                    satt("SO_Fabrik_Entretak", o, u, top + dy, pl, (-1.35, 1.35, -.1, .7))
                    break
    sidor = [o for o, _ in sorted(grupper.items(), key=lambda q: -len(q[1]))] + [d for d in OUTDIR if d not in grupper]
    for skala, tol in ((1, .3), (.85, .3), (.75, .3), (.65, .3), (.55, .3), (.4, .3)):       # stor skylt om den får plats, annars mindre
        cand, hb, hh = [], 4.1 * skala, 1.1 * skala
        for r_, o in enumerate(sidor):
            us = sorted({u for u, _ in FASAD.get(o, {})})
            for u in [a + b for a in us for b in (0, .25)]:
                for iy in range(20, 76):
                    y = iy * .25
                    pl = ruta(o, u - hb - .1, u + hb + .1, y - hh - .1, y + hh + .1, tol, True)
                    if pl is not None:
                        cand.append((-r_ * 6 - abs(y - 7) * .5 - abs(u - (us[0] + us[-1]) / 2) * .1, o, u, y, pl))
        if cand:
            _, o, u, y, pl = max(cand, key=lambda q: q[0])
            satt("SO_Fabrik_Skylt", o, u, y, pl, (-hb, hb, -hh, hh))
            ute_json[-1].append(skala)
            print("skyltens skala", skala)
            break
    else:
        print("INGEN PLATS för skylt")
    # ---- ventilation på plan takyta
    tak = {k: ys[0] for k, ys in fa.items() if ys and ys[0] > 4}
    ytor = []
    for (x, z), y in tak.items():
        n = [tak.get((x + a * .5, z + b * .5)) for a in range(-4, 5) for b in range(-4, 5)]
        if all(v is not None and abs(v - y) < .06 for v in n):
            ytor.append((round(y), x, z, y))
    print("takytor", Counter(q[0] for q in ytor))
    valda = []
    for q in sorted(ytor, key=lambda q: (-q[0], abs(q[1]) + abs(q[2]))):
        if len(valda) < 2 and all(abs(q[1] - w[1]) + abs(q[2] - w[2]) > 6 for w in valda):
            valda.append(q)
            ute_json.append(["SO_Fabrik_Ventilation", q[1], round(q[3], 3), q[2], 0])
            print("PÅ: ventilation", q[1:])
    (HERE / "fabrik_ute.json").write_text(json.dumps(ute_json), encoding="utf-8")
    # ---- kamerapunkter: långa vyer inne, fasadsidan med skylten ute
    bilder = []
    for f in (float(a) for a in sys.argv[2:]):
        c = []
        for (t, x, y, z, dx, dz), d in rays.items():
            if t == "fw" and abs(y - f - 1.95) < .02 and inne(x, z, f):
                b = rays.get((t, x, y, z, -dx, -dz))
                if b is not None and .4 < b < 1.5:
                    c.append((8 if d is None else d, x, z, dx, dz))
        c.sort(key=lambda q: -q[0])
        v = []
        for q in c:
            if q[0] > 3 and len(v) < 4 and all(abs(q[1] - w[1]) + abs(q[2] - w[2]) > 5 for w in v):
                v.append(q)
                sid = .35 if len(v) % 2 else -.35
                bilder.append([f"v{int(f)}_{len(v)}", q[1], f + 1.95, q[2], q[3] + (sid if q[4] else 0), -.12, q[4] + (sid if q[3] else 0)])
    for n, o in enumerate(sidor[:2]):
        lx, lz = (24 * o[0], 5) if o[0] else (0, 22 * o[1] + 5)
        bilder.append([f"fasad{n + 1}", lx, 6, lz, -o[0], 0.02, -o[1]])
    (HERE / "fabrik_bilder.json").write_text(json.dumps(bilder))
    print("bilder", len(bilder))
elif MODE == "detaljer":
    import random
    rnd = random.Random(7)
    M = inred.MATT
    boxes = [(k["lo"], k["hi"], k["m"]) for k in fk["kids"] if (k["hi"][0] - k["lo"][0]) * (k["hi"][2] - k["lo"][2]) < 40]
    out = []

    def fits(name, x, y, z, yaw, luft=0.03):
        b = M[name]["b"]
        q = [inred.rot(a, c, yaw) for a in (b[0], b[3]) for c in (b[2], b[5])]
        lo = [x + min(p[0] for p in q) - luft, y + 0.02, z + min(p[1] for p in q) - luft]
        hi = [x + max(p[0] for p in q) + luft, y + b[4], z + max(p[1] for p in q) + luft]
        if any(all(lo[i] < h[i] and l[i] < hi[i] for i in range(3)) for l, h, _ in boxes):
            return None
        return lo, hi

    def place(name, x, y, z, yaw):
        r = fits(name, x, y, z, yaw)
        if not r:
            return False
        boxes.append((*r, name))
        out.append([name, round(x, 3), round(y - min(M[name]["b"][1], 0), 3), round(z, 3), round(yaw, 1)])
        return True

    SKRIV = ["Notebook_01_Open", "SodaBottle_01", "Notebook_01_Stack", "Ashtray_01_Full_clear", "FileOffice_01_Stack", "CarrierFood_01"]
    FOTON = ["Fyren", "Algen", "Skargarden", "Fjall", "Blabar", "Bjorkar", "Norrsken", "Eka"]      # egna bordstavlor på skrivborden
    for n in FOTON:
        M["Foto_" + n] = {"b": [-.081, 0, -.045, .081, .207, .01]}
    stolar = [((q["lo"][0] + q["hi"][0]) / 2, (q["lo"][2] + q["hi"][2]) / 2) for q in fk["kids"] if q["m"].startswith("Chair") and q["hi"][1] - q["lo"][1] < 1.3]
    VERK = ["ScrubBrush_01", "PaintCan_01", "SodaBottle_01", "ToolBox_02_lightblue", "BoxWooden_01", "BeerBottle_01_empty_brown", "Bucket_02"]
    for k in list(fk["kids"]):
        m = re.match(r"(Desk_01|MeetingTable_01|TableWorkshop_01|Workbench_0\d)", k["m"])
        if not m:
            continue
        lo, hi = k["lo"], k["hi"]
        # bordsskivans höjd = underkanten på vanillas saker som står på bordet
        on = [q["lo"][1] for q in fk["kids"] if lo[0] < (q["lo"][0] + q["hi"][0]) / 2 < hi[0] and lo[2] < (q["lo"][2] + q["hi"][2]) / 2 < hi[2]
              and lo[1] + .6 < q["lo"][1] < hi[1] + .05 and q is not k]
        top = min(on) if on else hi[1] if m.group(1).startswith("TableW") else None
        if top is None:
            print("okänd skivhöjd", k["m"], lo)
            continue
        lst = (VERK if m.group(1).startswith(("TableW", "Work")) else SKRIV)[:]
        rnd.shuffle(lst)
        n0 = len(out)
        if lst[0] in SKRIV and FOTON:       # bordstavla vid bakkanten, vänd mot stolen
            import math
            cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
            st = min(stolar, key=lambda q: (q[0] - cx) ** 2 + (q[1] - cz) ** 2, default=None)
            if st and (st[0] - cx) ** 2 + (st[1] - cz) ** 2 < 2.2 ** 2:
                ut = (0, 1 if st[1] > cz else -1) if hi[0] - lo[0] >= hi[2] - lo[2] else (1 if st[0] > cx else -1, 0)
                yaw = math.degrees(math.atan2(ut[0], ut[1])) % 360
                own_box = [b for b in boxes if b[2] == k["m"] and b[0] == lo]
                for b in own_box:
                    boxes.remove(b)
                L, D = ((hi[0] - lo[0]), (hi[2] - lo[2])) if ut[1] else ((hi[2] - lo[2]), (hi[0] - lo[0]))
                for u in (.3, -.3, .15, -.15, .4, -.4, 0):
                    a, c = u * L, D / 2 - .1
                    x, z = (cx + a, cz - ut[1] * c) if ut[1] else (cx - ut[0] * c, cz + a)
                    if place("Foto_" + FOTON[0], x, top, z, yaw + (12 if u < 0 else -12)):
                        FOTON.pop(0)
                        break
                boxes.extend(own_box)
        for nm in lst:
            if len(out) - n0 >= 4:
                continue
            for _ in range(25):
                yaw = rnd.uniform(0, 360)
                x, z = rnd.uniform(lo[0] + .2, hi[0] - .2), rnd.uniform(lo[2] + .15, hi[2] - .15)
                saved = [b for b in boxes if b[2] == k["m"] and b[0] == lo]      # bordet självt räknas inte
                for b in saved:
                    boxes.remove(b)
                ok = place(nm, x, top, z, yaw)
                boxes.extend(saved)
                if ok:
                    break
        print(k["m"], [round(v, 1) for v in lo], "->", [o[0] for o in out[n0:]])
    # ---- arbetsplatser mot vägg. Fabrikens egna maskiner och skräp sitter i husets modell: undvik dem med golvmätningen.
    fl = [float(a) for a in sys.argv[2:]]
    doors = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2) for a, b, n in boxes if re.search("door", n, re.I)]
    LANES = [(.1, -4.8, 4.0, 9.5, 17.5), (.1, 9.5, 18.5, -1.8, 2.6), (.1, -19, -15.5, -.9, 1.7), (.1, 10.5, 13.3, 9.5, 12.2), (6.19, 10.5, 13.3, 9.5, 12.2)]
    spots = [(t, y, x, z, dx, dz, d) for (t, x, y, z, dx, dz), d in rays.items() if t == "fw" and d is not None and 0.2 < d < 1.6]

    def fritt(f, r, bak):
        """Alla golvpunkter i rektangeln är tomt golv. bak = (dx, dz) mot väggen: där hoppas 0,3 m över."""
        a, b, c, e = r
        a, b, c, e = a + (.3 if bak[0] < 0 else -.1), b - (.3 if bak[0] > 0 else -.1), c + (.3 if bak[1] < 0 else -.1), e - (.3 if bak[1] > 0 else -.1)
        n = 0
        for x2 in range(int(a * 2 // 1), int(b * 2 // 1) + 2):
            for z2 in range(int(c * 2 // 1), int(e * 2 // 1) + 2):
                x, z = x2 / 2, z2 / 2
                if not (a <= x <= b and c <= z <= e):
                    continue
                ys = fa.get((x, z), [])
                if not any(abs(y - f) < .15 for y in ys) or any(.15 < y - f < 2.2 for y in ys):
                    return False
                n += 1
        return n > 0

    import numpy as np
    PKT = np.array(TRAFF)

    def krock(f, r, bak, h, bakom=.8):
        """Vanillas möbler i ytan (även mellan ryggen och väggen) eller pelare/väggar genom saken."""
        a, b, c, e = r
        s_ = (a + .08 if bak[0] < 0 else a, b - .08 if bak[0] > 0 else b, c + .08 if bak[1] < 0 else c, e - .08 if bak[1] > 0 else e)
        if ((PKT[:, 0] > s_[0]) & (PKT[:, 0] < s_[1]) & (PKT[:, 2] > s_[2]) & (PKT[:, 2] < s_[3]) & (PKT[:, 1] > f) & (PKT[:, 1] < f + max(h, 1.3))).any():
            return True
        a, b, c, e = a - (bakom if bak[0] < 0 else 0), b + (bakom if bak[0] > 0 else 0), c - (bakom if bak[1] < 0 else 0), e + (bakom if bak[1] > 0 else 0)
        return any(k["lo"][0] < b and a < k["hi"][0] and k["lo"][2] < e and c < k["hi"][2] and k["lo"][1] < f + h and k["hi"][1] > f + .06 for k in VAN)

    golvyta, kam = [], []

    def station(f, nm, zon, topp=(), fram=(), bild=None, luft=.06, gang=1.1):
        b = M[nm]["b"]
        c = []
        for t, y, x, z, dx, dz, d in spots:
            if abs(y - f - 1.6) > .3 or not (zon[0] <= x <= zon[1] and zon[2] <= z <= zon[3]):
                continue
            c.append((abs(x - zon[0]) + abs(z - zon[2]), x, y, z, dx, dz, d))
        for _, x, y, z, dx, dz, d in sorted(c):
            alla = [rays.get(("fw", x, h, z, dx, dz)) for h in (round(f + 1.25, 2), round(f + 1.6, 2), round(f + 1.95, 2))]
            alla = [q for q in alla if q is not None]
            if len(alla) < 2 or max(alla) - min(alla) > .12:
                continue
            d = min(alla)
            yaw = inred.WALL_YAW[("+" if dx + dz > 0 else "-") + ("x" if dx else "z")]
            px, pz = x + dx * (d + b[2] - .05), z + dz * (d + b[2] - .05)
            q = [inred.rot(a, e, yaw) for a in (b[0], b[3]) for e in (b[2], b[5])]
            r = (px + min(v[0] for v in q) - luft, px + max(v[0] for v in q) + luft, pz + min(v[1] for v in q) - luft, pz + max(v[1] for v in q) + luft)
            g = (r[0] - (gang if dx > 0 else 0), r[1] + (gang if dx < 0 else 0), r[2] - (gang if dz > 0 else 0), r[3] + (gang if dz < 0 else 0))
            if any(abs(f - h) < 1 and g[0] < e1 and e0 < g[1] and g[2] < e3 and e2 < g[3] for h, e0, e1, e2, e3 in LANES + golvyta):
                continue
            if any(abs(f + 1.2 - v[1]) < 2 and g[0] - .9 < v[0] < g[1] + .9 and g[2] - .9 < v[2] < g[3] + .9 for v in doors) or not fritt(f, g, (dx, dz)) or krock(f, r, (dx, dz), b[4]) or krock(f, g, (dx, dz), .9, 0):
                continue
            # hela ryggen mot samma vägg
            ok = True
            for s_ in (-1, 1):
                hu = (r[1] - r[0]) / 2 - .1 if dz else (r[3] - r[2]) / 2 - .1
                gx, gz = round((x + (s_ * hu if dz else 0)) * 2) / 2, round((z + (s_ * hu if dx else 0)) * 2) / 2
                e = rays.get(("fw", gx, round(f + 1.25, 2), gz, dx, dz))
                if e is None or abs(e - d) > .15:
                    ok = False
            if not ok or not place(nm, px, f, pz, yaw):
                continue
            golvyta.append((f, *r))
            mx, mz = inred.rot((b[0] + b[3]) / 2, (b[2] + b[5]) / 2, yaw)      # sakerna räknas från möbelns mitt
            for n, dxl, h, dzl, tv in topp:
                ox, oz = inred.rot(dxl, dzl, yaw)
                out.append([n, round(px + mx + ox, 3), round(f + h - (M[n]["b"][1] if n in M else 0), 3), round(pz + mz + oz, 3), round((yaw + tv) % 360, 1)])
            for n, dxl, dzl, tv in fram:
                ox, oz = inred.rot(dxl, dzl, yaw)
                place(n, px + ox, f, pz + oz, (yaw + tv) % 360)
            if bild:
                ox, oz = inred.rot(.9, 2.7, yaw)
                kam.append([bild, px + ox, f + 1.75, pz + oz, -ox / 2.9, -.28, -oz / 2.9])
            print("station", f, nm, [round(v, 2) for v in (px, pz)], int(yaw))
            return True
        print("FÅR INTE PLATS", f, nm, zon)
        return False

    BANK = [("Workbench_Vice_01", .95, 1.0, .12, 0), ("ToolBox_01_red", -.7, 1.0, 0, 4), ("Notebook_01_Open", 0, 1.0, .1, 12), ("PaintCan_01", -.2, 1.0, -.15, 20),
            ("ScrubBrush_01", .35, 1.0, .18, 65), ("SodaBottle_01", .42, 1.0, -.15, 40)]
    BANK2 = [("Workbench_Vice_01", -.95, 1.0, .12, 0), ("ToolBox_02_lightblue", .6, 1.0, 0, -8), ("Notebook_01_Stack", .05, 1.0, .1, -20), ("BeerBottle_01_empty_brown", -.3, 1.0, -.2, 0)]
    FIKA = [("CarrierFood_01", -.45, 1.004, -.1, 0), ("SodaBottle_01", .15, 1.004, .1, 30), ("Ashtray_01_Full_clear", -.1, 1.004, .2, 0), ("GlassBeer_01", .35, 1.004, .2, 60),
            ("Foto_Skargarden", .1, 1.004, -.25, 8), ("Notebook_01_Stack", .45, 1.004, -.2, -20)]
    RADIO = [("RadioSmall_01_red", .3, 1.004, 0, -6), ("ToolBox_02_lightblue", -.3, 1.004, 0, 5), ("Foto_Fyren", 0, 1.004, -.26, -8), ("SodaBottle_01", -.05, 1.004, .2, 0)]

    def hylla(a):
        k = ("Crate_01_orange", "Crate_01_green", "Crate_01_red", "Crate_01_yellow")
        return [(n, dx * (1 - 2 * (a % 2)), h + .002, 0, tv) for dx, h, n, tv in (
            (-1.45, .136, k[a % 4], 4), (-.8, .136, "PaintCan_01", 0), (-.45, .136, "PaintCan_01", 70), (.1, .136, "Bucket_02", 0), (.65, .136, "Jerrycan_01", 85), (1.35, .136, k[(a + 2) % 4], -5),
            (-1.4, .645, "BoxWooden_01", 6), (-.75, .645, "CardboardBox_01", 92), (0, .645, k[(a + 3) % 4], 3), (1.3, .645, "CardboardBox_03", 86),
            (-.6, 1.155, "PaintCan_01", 15), (-.2, 1.155, "PaintCan_01", 200), (.6, 1.155, k[(a + 1) % 4], 8), (1.45, 1.155, "PaintCan_01", 90),
            (-1.2, 1.663, "CardboardBox_05", 95), (.2, 1.663, "CardboardBox_07", 84))]

    PALL = [("CardboardBoxStack_01", 0, M["Pallet_01"]["b"][4], 0, 0)]
    SYD, OST, VAST, UPP = (-9, 17.5, -7, 8), (-9, 17.5, 8, 17), (-20, -9.5, -7, 8), (-8.8, 17.5, -7, 17)      # väster på övervåningen är kontor
    G, U = fl[0], fl[1]
    # bottenvåningen: verkstad i söder, lager i nordost vid portarna, omklädning och fika i väster
    for a in ((G, "Workbench_02", SYD, BANK, [("Stool_01", -.3, .8, 25)], "bank"), (G, "BenchDrill_01_set", SYD), (G, "Lathe_01", SYD, (), (), "svarv"), (G, "AirCompressor_01", SYD),
              (G, "GasWelder_01", SYD), (G, "TableWorkshop_01", SYD, RADIO, [("Stool_01", -.1, .75, 25)], "radio"), (G, "CabinetMetal_01_grey_V1", SYD), (G, "CabinetMetal_01_grey_V3", SYD),
              (G, "BinInterior_01_green", SYD), (G, "FireExtinguisherBox_01", SYD), (G, "CableReelMetal_01", SYD),
              (G, "Rack_03", (-9, 17.5, -7, 17), hylla(0), (), "lager"), (G, "Rack_03", (-9, 17.5, -7, 17), hylla(1)), (G, "WoodenPalletBox_01", OST, [("WoodenPalletBox_01", 0, 1.0, 0, 0)]), (G, "WoodenPalletBox_01", OST),
              (G, "Pallet_01", OST, PALL), (G, "Pallet_01", OST, PALL), (G, "Pallet_01_Pile", OST), (G, "PalletJack_01", OST), (G, "SackTruck_01", OST), (G, "CableReelWooden_01", OST),
               
              # övervåningen: montering och förråd mellan de gamla maskinerna
              (U, "Workbench_02", UPP, BANK2, [("Stool_01", .3, .8, -20)], "montering"), (U, "TableWorkshop_01", (0, 17.5, 8, 17), FIKA[:4] + [("Foto_Norrsken", .1, 1.004, -.25, 8)], [("Stool_02", .1, .8, 15)], "paus"),
              (U, "Rack_03", UPP, hylla(2), (), "forrad"), (U, "Pallet_01", UPP, PALL), (U, "Pallet_01", (0, 17.5, 8, 17), PALL),
              (U, "CableReelWooden_01", (0, 17.5, 8, 17)), (U, "CabinetMetal_01_grey_V3", (0, 17.5, 8, 17)), (U, "FireExtinguisherBox_01", (0, 17.5, 8, 17)), (U, "StepladderWooden_01", UPP),
              (U, "SackTruck_01", (-10, 17.5, 8, 17)), (U, "BinInterior_01_green", (-10, 17.5, 8, 17)), (U, "Broom_01", (-10, 17.5, 8, 17)), (U, "WoodenPalletBox_01", (-10, 17.5, 8, 17)), (U, "CardboardBoxStack_01", UPP)):
        station(*a)
    fb = HERE / "fabrik_bilder.json"
    gam = [q for q in json.loads(fb.read_text()) if not str(q[0]).startswith("st_")]
    fb.write_text(json.dumps(gam + [["st_" + q[0], *q[1:]] for q in kam]))
    print("stationer", len(golvyta), "totalt", len(out))
    (HERE / "fabrik_detalj.json").write_text(json.dumps(out), encoding="utf-8")
else:
    fl = [float(a) for a in sys.argv[2:]]
    walls = defaultdict(dict)             # (våning, axel, tecken, plan cm) -> u -> {höjd}
    for (t, x, y, z, dx, dz), d in rays.items():
        if t != "fw" or d is None:
            continue
        f = min(fl, key=lambda q: abs(y - 1.6 - q))
        p, u, s = (x + dx * d, z, dx) if dx else (z + dz * d, x, dz)
        walls[(f, "x" if dx else "z", int(s), round(p * 100))].setdefault(u, {})[round(y - f, 2)] = p
    ops = [(k["lo"], k["hi"]) for k in fk["kids"] if not k["d"]]
    cand = []
    for (f, ax, s, cm), us in walls.items():
        good = sorted(u for u, h in us.items() if len(h) == 3)
        run = []
        for u in good + [1e9]:
            if run and u - run[-1] > 0.51:
                if run[-1] - run[0] >= 1.5:
                    cand.append((run[-1] - run[0], f, ax, s, cm / 100, run[0], run[-1]))
                run = []
            run.append(u)
    cand.sort(reverse=True)
    want = [("Affisch_Nationaldag", "A1"), ("Affisch_Norrland", "A1"), ("Affisch_Dansband", "A1"), ("Affisch_Midsommar", "A1"),
            ("Tavla_Big_Stadshuset", None), ("Tavla_Big_AlgarVinter", None), ("Affisch_Allemansratten", "A3"), ("Affisch_Fika", "A3"),
            ("Tavla_Big_BonadHallTruten", None), ("Tavla_Small_BonadSvenskTiger", None), ("Affisch_Loppis", "A3"), ("Affisch_Kraftskiva", "A3")]
    out, used = [], []
    for ln, f, ax, s, p, a, b in cand:
        if not want:
            break
        for u in ((a + b) / 2, a + 0.6, b - 0.6):
            pos = (p, u) if ax == "x" else (u, p)
            if any(abs(f - g) < 1 and abs(pos[0] - q[0]) + abs(pos[1] - q[1]) < 4.5 for g, q in used):
                continue
            hit = False
            for lo, hi in ops:                       # inga öppningar bakom bilden
                i, j = (2, 0) if ax == "x" else (0, 2)
                if lo[i] - .7 < u < hi[i] + .7 and lo[j] - .4 < p < hi[j] + .4 and lo[1] < f + 2.2 and f + 1.1 < hi[1]:
                    hit = True
            if hit:
                continue
            nm, fr = want.pop(0)
            if fr is None:
                t = (inred.ROOT / f"mod/SkandinaviskaObjekt/Prefabs/Props/Decorations/Tavlor/SO_{nm}.et").read_text(encoding="utf-8")
                fr = re.search(r"Paintings/(Painting(?:Big|Small)_0\d)", t).group(1)
            fb = inred.FB[fr]
            w = ("+" if s > 0 else "-") + ax
            exact = [v for hs in (walls[(f, ax, s, round(p * 100))][q] for q in walls[(f, ax, s, round(p * 100))] if abs(q - u) < .8) for v in hs.values()]
            pl = (min(exact) if s > 0 else max(exact)) - s * (-fb[2] + 0.005)
            x, z = (pl, u) if ax == "x" else (u, pl)
            out.append([nm, round(x, 3), round(f + 1.6 - (fb[1] + fb[4]) / 2, 3), round(z, 3), inred.WALL_YAW[w]])
            used.append((f, pos))
            print(nm, "våning", f, w, out[-1][1:4], f"väggbit {ln + .5:.1f} m")
            break
    (HERE / "fabrik_bild.json").write_text(json.dumps(out), encoding="utf-8")
merge()
