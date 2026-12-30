"""Brandstationens prov i Workbench: bilder dag och natt, gångvägar, dörrar, lutning, flytt och rivning. Husets koordinater, framsidan mot +z."""
import plan as P
VANILJ = {"station": "Prefabs/Structures/Services/Fire/FireStation_E_01/FireStation_E_01.et", "portar": "Prefabs/Structures/Services/Nordic/Brandstation/Delar/SO_Bst_Portar.et", "bolag": "Prefabs/Structures/Services/Nordic/SO_Systembolaget_01.et",
          "jvg": "Prefabs/Structures/Infrastructure/Nordic/Station/SO_Station_01.et", "maskin": "Prefabs/Structures/Industrial/Nordic/Maskinhall/SO_Maskinhall_Falu.et"}
B = "Brandstation_01"; HUS = {"h": (B, "FireStation_E_01")}
PLATS = {"ute": [f"h0 {B} 0.5 205 26", "v0 v_station 0.5 205 26"], "lut": [f"h8 {B} 8 120 20", f"h15 {B} 15 200 20", f"h9 {B} 8 300 20"], "riv": [f"h0 {B} 0.5 205 26", f"h8 {B} 8 120 20"], "prob": [f"h0 {B} 0.5 205 26", "v0 v_station 0.5 205 26", f"h8 {B} 8 120 20", "p0 v_portar 0.5 205 8", "u1 v_bolag 0.5 205 26", "u2 v_jvg 0.5 205 26", "u3 v_maskin 0.5 205 26"]}
UTE = {"u_fram": ("-13.5 2.6 26", "-3.2 3.9 3"), "u_hoger": ("17 3 20", "-1 3 1.5"), "u_bak": ("13 3.2 -20", "-2.5 2.4 -2"), "u_vast": ("-27 3 6", "-9 2.4 -1"), "u_port": ("-7 1.7 13.5", "-5.5 2.3 4.5"), "u_tegel": ("9.4 1.6 2.6", "7.5 1.4 0"), "u_entre": ("1.8 1.7 11.5", "-.2 1.7 7.4"),
       "u_fog": ("-6.4 1.7 7.6", "-8.1 1.8 4.2"), "u_gavel": ("13 4 -3", "7.5 5 0"), "u_60m": ("-30 6 60", "-2 3 0"), "u_150m": ("-60 14 140", "-2 3 0")}
INNE = {k: (f"{a[0]} {a[2]} {a[1]}", f"{b[0]} {b[2]} {b[1]}") for k, (a, b, *_) in P.KAM.items()}
VAN = {"v_fram": UTE["u_hoger"], "v_inne": INNE["i_hall"], "v_dag": INNE["i_dag"]}
GANG = {"entre": "-.2 9 -.2 5.2 -.2 1 -.2 -5.8", "bak": "-.2 -5.6 -.2 -7.4 -.2 -9.6", "dagrum": "-.2 -.55 2.9 -.6 3.7 -2.1 4.9 -1.95", "ledning": "-.2 1.45 3 1.6 4 1.75", "wc": "-.2 -5.05 2.9 -5.05", "hall": "-.8 -2.2 -3.6 -2.2 -3.6 2.6 -5.1 7.5", "hall2": "-3.6 -2.2 -3.6 -5.6", "till": "-10.95 7.5 -10.95 2 -10.95 -5.4"}


DM = "Assets/Structures/BuildingsParts/Doors/Data/door_garage_e_02_EXT_COV_Metal_06"; LK = [f"Door_Garage_E_03_A_{s}_EXT_COV_{v}.xob door_garage_e_02_EXT_COV_Metal_04_handle {{676DFD6FC608B88F}}{DM}_INT.emat {{3FC0C90B06EB9702}}{DM}.emat" for s in ("LEFT", "RIGHT") for v in ("B", "V")]
PROB = ("{BCE2639D07515DE3}" + DM.replace("_06", "_Orange") + ".emat", LK, ("Assets/Structures/Services/Nordic", "Assets/Structures/Infrastructure/Nordic/Station", "Assets/Structures/Industrial/Nordic/Maskinhall"))      # kontrollmaterial, spelets egen port med och utan raden, utgivna hus


def vy(o, d, t=2300): return [x for n, (a, b) in d.items() for x in (f"{t} kam {o} {a} {b}", f"500 bild {n}")]


def plan(steg):
    if steg == "ute":
        L = vy("h0", {"varm1": UTE["u_fram"]}, 6000) + vy("h0", UTE) + vy("v0", {"v_fram": VAN["v_fram"]}, 5000) + ["300 dorrar h0 stangd -9", "300 yta h0 fram -10.95 9 -10.95 -6", "300 yta h0 port -5.1 9 -5.1 -6", "300 yta h0 dorr -.2 11 -.2 -10"] + vy("h0", {"varm2": INNE["i_hall"]}, 5000) + vy("h0", INNE) + vy("v0", {k: VAN[k] for k in ("v_inne", "v_dag")}, 4000)
        L += ["3500 dorrar h0 oppnar 1", "300 dorrar h0 oppen -9"] + [f"200 gang h0 {n} {p}" for n, p in GANG.items()] + vy("h0", {"o_fram": UTE["u_fram"], "o_inne": INNE["i_larm"], "o_hall": INNE["i_hall"], "o_dag": INNE["i_dag2"]})
        L += ["13000 tid 23"] + vy("h0", {"n_fram": UTE["u_fram"], "n_bak": UTE["u_bak"], "n_hall": INNE["i_hall"], "n_dag": INNE["i_dag"], "n_larm": INNE["i_larm"], "n_till": INNE["i_till"]}, 3500) + ["300 ljus h0 -1 0"]; return L
    if steg == "prob":                                                                # ärende 41: A utan raden, B med raden, A igen, i samma kamera
        def ab(o, n, a, b, L=("A", "B", "A2")): return [f"2500 kam {o} {a} {b}"] + [x for s in L for x in (f"1500 byt {o} {s[0]}", f"600 bild x_{n}_{s}")]
        P0 = ("-5 1.7 9", "0 1.4 0"); L = []
        for tid, nam in ((14.5, "sol"), (8, "skugga")):
            L += [f"4000 tid {tid}"] + ab("h0", f"port_{nam}", *UTE["u_port"], L=("A", "B", "A2") + (("K",) if nam == "sol" else ())) + ab("v0", f"spelet_{nam}", *UTE["u_port"]) + ab("p0", f"fri_{nam}", *P0, L=("A", "B"))
            L += ["500 tillhus p0 -5.1 0.05 9.5 0"] + ab("p0", f"intill_{nam}", *P0, L=("A", "B")) + ["500 tillhus p0 -5.1 0.05 -1 0"] + ab("p0", f"inne_{nam}", "0 1.6 4.5", "0 1.4 0", L=("A", "B")) + ["500 tillhus p0 30 0 0 0"]
            L += ab("h8", f"lut8_{nam}", "-15 5 30", "-3 1 0") + ab("h0", f"gavel_{nam}", *UTE["u_tegel"], L=("A", "B"))
            for u in ("u1", "u2", "u3"): L += ab(u, f"{u}fram_{nam}", "-9 2.2 20", "0 2.5 0", L=("A", "B")) + ab(u, f"{u}bak_{nam}", "9 2.2 -20", "0 2.5 0", L=("A", "B"))
        for n in ("i_hall", "i_dag", "i_larm", "i_till"): L += ab("h0", n, *INNE[n], L=("A", "B"))
        return L
    if steg == "lut":
        L = []
        for g in ("h8", "h15", "h9"): L += vy(g, {f"l_{g}_fram": ("-15 5 30", "-3 1 0"), f"l_{g}_bak": ("16 4 -26", "-2 1 0"), f"l_{g}_vast": ("-32 5 2", "-8 1 -1"), f"l_{g}_flagga": ("11 2 15", "6.6 .5 9.2")}, 3500) + [f"300 yta {g} fram -.2 12 -.2 -10 5"]
        return L + ["2500 flytta h9 9 -7 35"] + vy("h9", {"l_flytt": ("-15 5 30", "-3 1 0"), "l_flytt_in": INNE["i_hall"], "l_flytt_till": INNE["i_till"]}, 5000)
    L = vy("h0", {"r_fore": UTE["u_fram"]}, 6000) + [f"300 kvar {n} fore" for n in ("h0", "h8")] + [f"300 riv {n}" for n in ("h0", "h8")] + ["6000 bild r_strax", "14000 bild r_efter"] + [f"300 kvar {n} rivet" for n in ("h0", "h8")]
    return L + vy("h0", {"r_hoger": UTE["u_hoger"], "r_bak": UTE["u_bak"], "r_till": ("-19 4 10", "-10 .6 -1"), "r_in": ("-5 1.8 9", "-3 .6 0")}) + vy("h8", {"r_8": UTE["u_fram"], "r_8bak": UTE["u_bak"]}, 4000)
