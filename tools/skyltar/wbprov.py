"""Skyltseriens prov i Workbench (m = tätt i rutnät på asfalt): varje märke framifrån, några bakifrån, på avstånd och i mörker, kollision och rivning."""
import serie as D
ALLA = sorted(f"Vagskylt_{n}" for n in (*D.SERIE, *D.FLER, "Kryssmarke")); NYCK = {n: f"m{i}" for i, n in enumerate(ALLA)}; VANILJ = {}
VAL = [f"Vagskylt_{n}" for n in ("Stopp", "Hastighet_50", "Kryssmarke", "Tatort", "Huvudled", "Varning_Alg", "Busshallplats")]
PLATS = {"ute": [f"{k} {n} 0.5 205 3" for n, k in NYCK.items()], "riv": [f"m{2 * i} {n} 0.5 205 3" for i, n in enumerate(VAL)], "flytt": [f"r0 {VAL[0]} 0.5 120 3"]}


def plan(steg):
    vy = lambda o, a, b, n, t=900: [f"{t} kam {o} {a} {b}", f"350 bild {n}"]; fram = lambda n: ("0.35 1.75 3.1", "0 1.62 0") if "Tatort" in n or "Kryss" in n else ("0.3 1.7 2.5", "0 1.55 0")
    if steg == "ute":
        L = vy("m0", *fram("x"), "varm", 6000) + [x for n, k in NYCK.items() for x in vy(k, *fram(n), "u_" + n)]
        for n in VAL: L += vy(NYCK[n], "-0.6 1.9 -1.9", "0 1.6 0", "b_" + n, 2000) + vy(NYCK[n], "1.5 1.7 12", "0 1.5 0", "m_" + n, 2000)
        L += vy(NYCK[VAL[0]], "0.5 0.7 1.1", "0 0.05 0", "fot", 2000) + vy(NYCK[VAL[0]], "4 1.8 45", "0 1.5 0", "langt", 2500)
        return L + [f"300 lista {NYCK[n]} ute" for n in VAL[:3]] + ["300 kollision", "9000 tid 23"] + vy(NYCK[VAL[1]], *fram("x"), "natt", 3000)
    if steg == "flytt": return ["3000 flytta r0 6 -4 35"] + vy("r0", "0.8 1.9 4.5", "0 1.2 0", "l_flytt", 4000)
    return [x for i, n in enumerate(VAL) for x in vy(f"m{2 * i}", "1.5 1.9 5", "0 1.1 0", f"r_{n}_fore", 2500) + [f"300 riv m{2 * i}", f"1200 bild r_{n}_strax", f"6000 bild r_{n}_efter", f"300 kvar m{2 * i} rivet"]]
