r"""Skolans rum efter tools\skola\plan\skola_A.png: vad som står var, och kontrollerna. Anropas av gen_skola.py (bygg), skriver inget själv.

Mått i husets koordinater (x längs huset, z tvärs, y upp), uppmätta med strålar mot husets egen modell. Allt läggs efter föremålens uppmätta ytterkanter
(mobler.json för våra, matt_spel.json för spelets). Vridning yaw: framsidan (+z) mot norr 0, öster 90, söder 180, väster 270."""
import json, math, random, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
GOLV = (.90, 4.32, 7.75); KN, KS = 1.04, -1.25                                     # golven, korridorens väggar mot norr och söder
RUM = {"N1": (-26.08, -19.71), "N2": (-19.51, -13.43), "N3": (-13.22, -6.62), "N4": (-6.42, -.03), "N5": (.17, 6.47), "N6": (6.67, 13.02), "N7": (13.22, 19.57), "N8": (19.77, 26.14),
       "S1": (-9.69, -6.62), "S2": (-6.42, -3.34), "S3": (-3.14, -.07), "S4": (.13, 3.20), "S5": (3.40, 6.47), "S6": (6.67, 9.75), "KL": (13.22, 22.84), "MT": (23.04, 26.13)}
RUM0 = {"N5": (.17, 3.20), "MATSAL": (3.40, 9.79)}                                 # bottenvåningen: serveringsrum och matsal, entrén tar resten av N6
# dörrar: gångjärn (x, z), bladets riktning stängt, öppningens riktning; alla slår in i rummet
BL = 1.315                                                                         # bladets verkliga bredd; karmen och listerna går .15 utanför på var sida
DORR = {"N1": (-20.597, 1.24, -1, 0, 0, 1), "N2": (-18.636, 1.24, 1, 0, 0, 1), "N3": (-7.506, 1.24, -1, 0, 0, 1), "N4": (-5.546, 1.24, 1, 0, 0, 1), "N5": (5.584, 1.24, -1, 0, 0, 1), "N6": (7.546, 1.24, 1, 0, 0, 1),
        "N7": (18.676, 1.24, -1, 0, 0, 1), "N8": (20.636, 1.24, 1, 0, 0, 1), "S1": (-7.5, -1.46, -1, 0, 0, -1), "S3": (-.955, -1.46, -1, 0, 0, -1), "S4": (1.006, -1.46, 1, 0, 0, -1), "S6": (7.552, -1.46, 1, 0, 0, -1),
        "S2": (-3.341, -2.08, 0, -1, -1, 0), "S5": (3.391, -2.08, 0, -1, 1, 0), "MT": (23.03, -1.98, 0, -1, 1, 0), "KL": (18.682, -1.46, -1, 0, 0, -1)}
KVAR = re.compile(r"^(SocketElectrical.*|LightSwitch.*|RadiatorCastIron.*|LampFluorescent.*|SO_Tavla_.*|NoticeBoardCork_01)$")      # det som blir kvar av spelets saker i rummen
VAN = {k: v for k, v in json.loads((HERE / "matt_spel.json").read_text(encoding="utf-8")).items()} if (HERE / "matt_spel.json").exists() else {}
EGNA = json.loads((HERE / "mobler.json").read_text(encoding="utf-8"))


# Elementen under fönstren hänger på husmodellens fästpunkter, inte i möbelfilen: [x0, x1, z0, z1], lika på alla våningar, från golvet till .88 m. Rören följer med (.2 m bredvid).
# Framkanten ligger 18-22 cm in i rummet. Det som står framför dem ska sluta vid FRI, så att det finns synlig luft. krock.py mäter mot de riktiga ytorna.
FRI = 4.66


FRAM = {"Fridge_01": -90}          # kylskåpets dörr sitter åt modellens +x, inte +z som på de andra möblerna
def rot(x, z, yaw):
    t = math.radians(yaw); return x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)


def vaning(y):
    return 2 if y > GOLV[2] - .3 else 1 if y > GOLV[1] - .3 else 0


class Skola:
    def __init__(self, own, kept, namn, lage, vinkel):
        self.own, self.ut, self.lad, self.fel, self.platser, self.namn = own, [], [], [], {}, namn; self.r = random.Random(1962); self.gang = []
        self.borta = {}; self.kvar = []
        sedda = set()
        for e in kept:
            n, p = namn(e[1]), lage(e[2]); f = vaning(p[1]); rum = self.rum_vid(f, p[0], p[2])
            if p[1] > GOLV[0] - .3 and n.startswith("LampFluorescent"):                      # spelet har lysrör som ligger dubbelt på samma plats
                k = (n, *(round(v, 1) for v in p))
                if k in sedda:
                    self.borta[n] = self.borta.get(n, 0) + 1; continue
                sedda.add(k)
            if rum and not KVAR.match(n):
                self.borta[n] = self.borta.get(n, 0) + 1; continue
            self.kvar.append(e); self.lad.append((*self.lada(n, *p, vinkel(e[2])), n, f, rum, len(self.kvar) - 1))

    def rum(self, f, r):
        return (RUM0 if f == 0 and r in RUM0 else RUM)[r]

    def ruta(self, f, r):
        a, b = self.rum(f, r); return (a, b, 1.24, 4.94) if r[0] == "N" or r == "MATSAL" else (a, b, -6.85, -1.46)

    def rum_vid(self, f, x, z, m=.22):
        for r in [*RUM, "MATSAL"]:
            if f == 0 and r == "N6" or r == "MATSAL" and f:
                continue
            a, b, c, d = self.ruta(f, r); mz = .12
            if a - m / 2 <= x <= b + m / 2 and c - mz <= z <= d + (.4 if d > 0 else .15) and z >= c - (.4 if d < 0 else mz):
                return r

    def matt(self, n):
        return EGNA.get(n) or VAN.get(n, [None, [-.25, -.25, -.05, .25, .25, .05]])[1]

    def lada(self, n, x, y, z, yaw):
        b = self.matt(n); p = [rot(i, k, yaw) for i in (b[0], b[3]) for k in (b[2], b[5])]
        return x + min(q[0] for q in p), x + max(q[0] for q in p), y + b[1], y + b[4], z + min(q[1] for q in p), z + max(q[1] for q in p)

    def ref(self, n):
        return self.own("Prefabs/Props/Nordic/Skola", n) if n in EGNA else VAN[n][0]

    # ------------------------------------------------------------------ lägga ut
    def o(self, f, r, n, x, z, yaw=0, h=0., fri=False, vinklar=None):
        """origo på (x, z), h över golvet"""
        n = "SO_Skola_" + n if "SO_Skola_" + n in EGNA else n; y = GOLV[f] + h; b = self.lada(n, x, y, z, yaw) if not vinklar else (x - .23, x + .23, y - .56, y + .56, z - .12, z + .2); k = sum(1 for q in self.ut if q[0].startswith(f"{f}:{r}:{n}:"))
        self.ut.append((f"{f}:{r}:{n}:{k}", self.ref(n), x, y, z, yaw, vinklar)); self.lad.append((*b, n, f, None if fri else r, None)); return b

    def m(self, f, r, n, cx, cz, yaw=0, h=0.):
        """ytterkanternas mitt på (cx, cz)"""
        b = self.lada("SO_Skola_" + n if "SO_Skola_" + n in EGNA else n, 0, 0, 0, yaw); return self.o(f, r, n, cx - (b[0] + b[1]) / 2, cz - (b[4] + b[5]) / 2, yaw, h)

    def v(self, f, r, n, sida, langs, h=0., bak=False, luft=.012, prova=False):
        """ryggen mot rummets vägg: sida V Ö N S, langs = mitt längs väggen; bak: framsidan mot väggen (skrivbord man sitter vid)"""
        a, b, c, d = self.ruta(f, r); yaw = {"V": 90, "Ö": 270, "N": 180, "S": 0}[sida]; yy = (yaw + 180 * bak + FRAM.get(n, 0)) % 360
        q = self.lada("SO_Skola_" + n if "SO_Skola_" + n in EGNA else n, 0, 0, 0, yy)
        x = {"V": a + luft - q[0], "Ö": b - luft - q[1]}.get(sida, langs - (q[0] + q[1]) / 2); z = {"S": c + luft - q[4], "N": d - luft - q[5]}.get(sida, langs - (q[4] + q[5]) / 2)
        if prova:
            return self.lada("SO_Skola_" + n if "SO_Skola_" + n in EGNA else n, x, GOLV[f] + h, z, yy)
        return self.o(f, r, n, x, z, yy, h)

    def ledig(self, f, b, m=.04):
        return next((q for q in self.lad if q[7] == f and b[0] - m < q[1] and q[0] < b[1] + m and b[2] - m < q[3] and q[2] < b[3] + m and b[4] - m < q[5] and q[4] < b[5] + m), None) is None

    def tavla(self, f, r, n, sida, helst, h=1.5, krav=True):
        """på väggen där det är ledigt, så nära helst som möjligt; bara på väggar utan fönster och inte i dörrhålet"""
        a, b, c, d = self.ruta(f, r); lo, hi = (a, b) if sida in "NS" else (c, d); dr = [DORR[q] for q in DORR if q in (r, {"N5": "MATSAL"}.get(r))]
        for k in range(120):
            for s in (1, -1):
                l = helst + s * k * .05; q = self.v(f, r, n, sida, l, h, prova=True); u, w = (q[0], q[1]) if sida in "NS" else (q[4], q[5])
                if u < lo + .06 or w > hi - .06 or not self.ledig(f, q):
                    continue
                if any(min(x, x + dx * BL) - (.18 if dx else .3) < q[1] and q[0] < max(x, x + dx * BL) + (.18 if dx else .3) and min(z, z + dz * BL) - (.18 if dz else .3) < q[5] and q[4] < max(z, z + dz * BL) + (.18 if dz else .3) for x, z, dx, dz, ux, uz in self.dorrar(f)):
                    continue
                return self.v(f, r, n, sida, l, h)
        if krav:
            self.fel.append(f"{f}:{r}: ingen ledig plats för {n} på {sida}")

    def dorrar(self, f):
        ut = [DORR[k] for k in DORR if not (f == 0 and k in ("N6",))]
        if f == 0:
            ut.append((3.208, 1.456, 0, 1, -1, 0))                                  # serveringsrummet - matsalen
        return ut

    def bort_vid(self, f, ruta, vilka="SO_Tavla|LightSwitch|Socket"):
        """spelets väggsaker som hamnar bakom en tavla eller ett skåp tas bort"""
        for i, q in enumerate(self.lad):
            if q[9] is not None and q[9] >= 0 and self.kvar[q[9]] is not None and re.match(vilka, q[6]) and q[7] == f and ruta[0] < q[1] and q[0] < ruta[1] and ruta[2] < q[3] and q[2] < ruta[3] and ruta[4] < q[5] and q[4] < ruta[5]:
                self.borta[q[6]] = self.borta.get(q[6], 0) + 1; self.kvar[q[9]] = None
        self.lad = [q for q in self.lad if q[9] is None or q[9] < 0 or self.kvar[q[9]] is not None]

    # ------------------------------------------------------------------ rummen
    def klass(self, f, r, nr, motiv, extra, bank=("Bank_A", "Bank_B", "Bank_C")):
        a, b, c, d = self.ruta(f, r); stor = r == "KL"; x0 = DORR[r][0]; s = 1 if stor or x0 - a < b - x0 else -1; vagg, bak = ("V", "Ö") if s > 0 else ("Ö", "V"); t = a if s > 0 else b; yaw_e = 270 if s > 0 else 90
        zt = -3.58 if stor else 3.55; q = self.v(f, r, f"Tavla_{motiv}", vagg, zt, 1.5, prova=True); self.bort_vid(f, (q[0] - .1, q[1] + .1, q[2], q[3] + .45, q[4], q[5])); self.v(f, r, f"Tavla_{motiv}", vagg, zt, 1.5)
        self.v(f, r, "ClockWall_01", vagg, zt, 2.4 if f == 0 else 2.38)
        if stor:
            self.v(f, r, "Skapbank", "Ö", -5.76); self.o(f, r, "Kateder", 14.75, -5.65, 90); kol = [(-6.17, (16.0, 17.3, 18.6, 19.9)), (-4.11, (16.0, 17.3, 18.6, 19.9)), (-2.05, (15.35, 16.4, 19.25, 20.35))]
        else:
            self.o(f, r, "Kateder", t + s * 1.15, 3.76, 90 if s > 0 else 270); rader = [t + s * (2.63 + 1.17 * i) for i in range(3)]; kol = [(4.0, rader), (2.03, rader[1:])]                                # ingen bänk närmast dörren: man ska komma rakt in
        for z, xs in kol:
            for x in xs:
                self.o(f, r, self.r.choice(bank), x + self.r.uniform(-.035, .035) * (1 - .7 * stor), z + self.r.uniform(-.05, .05) * (not stor), yaw_e + self.r.uniform(-3.5, 3.5) * (1 - .6 * stor))          # raderna är aldrig helt raka
        self.platser[nr] = 2 * sum(len(x) for z, x in kol)
        zb = -4.25 if stor else 2.58 if r in ("N1", "N8") else 3.07; self.v(f, r, "Bokhylla_Lag", bak, zb); hy = EGNA["SO_Skola_Bokhylla_Lag"][4]
        self.v(f, r, extra, bak, zb + self.r.choice((-.25, .25)), hy, luft=.03)
        self.tavla(f, r, "Blad_Regler", "N" if stor else "S", x0 - s * .9 if stor else x0 + s * 1.6)
        if nr % 2:
            self.tavla(f, r, "Blad_Tabell" if nr % 4 == 1 else "Blad_Vatten" if f == 0 else "Blad_Schema", bak, zb + .9, 1.55)
        else:
            self.tavla(f, r, ("SO_Fsk_Teckningar_01", "SO_Fsk_Teckningar_03", "SO_Fsk_Malningar_02", "SO_Fsk_Teckningar_05")[nr // 2 % 4], "N" if stor else "S", 21.4 if stor else x0 + s * 3.6, 1.55, krav=False)
        if not stor and f == 0:                                                    # lågt handfat innanför dörren
            m = t + s * .415; self.v(f, r, "Sink_01", "S", m, -.12); self.v(f, r, "Faucet_01", "S", m, 1.028)
        self.gang.append((f, r, (x0 + (.45 if DORR[r][2] > 0 else -.45), c + .5 if not stor else d - .5), [((t + s * .62), (-4.6 if stor else 3.0)), (t + s * (5.6 if not stor else 8.9), -3.05 if stor else 3.07 if False else 2.95)]))

    def grupprum(self, f, r, blad):
        a, b, c, d = self.ruta(f, r); self.m(f, r, "Grupprumsbord", (a + b) / 2, -5.35, 0); self.tavla(f, r, blad, "V" if r in ("S1", "S2") else "Ö", -5.4, 1.5)

    def alla(self):
        S = self
        # -------------------------------------------------------------- bottenvåningen
        f = 0; S.klass(0, "N1", 1, "Svenska", "Globe_01"); S.klass(0, "N2", 2, "Matte", "PlantRoom_03"); S.klass(0, "N3", 3, "Sverige", "Globe_01")
        S.klass(0, "N7", 5, "Engelska", "PlantRoom_03"); S.klass(0, "N8", 6, "Natur", "Globe_01"); S.klass(0, "KL", 4, "Svenska", "Globe_01")
        r = "N4"; b = S.m(f, r, "Desk_01_short", -2.5, 3.55, 270); S.m(f, r, "ChairOffice_01", -1.72, 3.6, 270); S.o(f, r, "Computer_E_01_on", -2.35, 3.9, 80, .907); S.o(f, r, "PhoneTable_01_grey", -2.4, 2.95, 270, .907)
        S.v(f, r, "CabinetCardFile_01_grey", "Ö", 1.75); S.v(f, r, "CabinetCardFile_01_grey", "Ö", 2.25); S.v(f, r, "CabinetMetal_01_grey_V2", "Ö", 4.45); S.v(f, r, "Chair_03_grey", "V", 3.2); S.v(f, r, "Chair_03_grey", "V", 3.85); S.v(f, r, "PlantRoom_02", "V", 4.55)
        S.tavla(f, r, "Blad_Schema", "S", -2.9)
        r = "N5"; S.m(f, r, "Serveringsdisk", 1.25, 2.96, 180); S.v(f, r, "Stove_01", "N", .53); S.v(f, r, "Fridge_01", "Ö", 4.45); S.tavla(f, r, "Blad_Matsal", "V", 1.8)
        r = "MATSAL"
        for i, x in enumerate((4.42, 6.58, 8.74)):
            S.m(f, r, "Matbord_" + "ABA"[i], x, FRI - .905, 90)
        S.v(f, r, "Dresser_01", "S", 6.75); S.v(f, r, "SO_Fsk_Serveringsvagn", "Ö", 1.95); S.tavla(f, r, "SO_Fsk_Matsedel", "S", 6.4); S.tavla(f, r, "Blad_Matsal", "S", 7.2); S.tavla(f, r, "SO_Tavla_Big_AffischMidsommar", "Ö", 3.6, 1.6, krav=False); S.platser["matsal"] = 18
        for r, x in (("N5", 1.7), ("MATSAL", 5.1), ("MATSAL", 8.3)):                 # spelet har inget ljus här
            S.o(f, r, "LampFluorescent_01", x, 3.15, 0, 3.0)
        r = "S1"; S.m(f, r, "BedMedical_01", -9.08, -5.28, 0); S.v(f, r, "Desk_01_short", "S", -7.5, bak=True, luft=.24); S.m(f, r, "ChairOffice_01", -7.5, -5.47, 180); S.v(f, r, "CabinetMetal_01_grey_V2", "Ö", -4.6)
        S.v(f, r, "Sink_01", "Ö", -3.55); S.v(f, r, "Faucet_01", "Ö", -3.55, 1.148); S.tavla(f, r, "FirstAidBox_01", "V", -3.6, 1.3); S.tavla(f, r, "SO_Fsk_Affisch_Hander", "Ö", -2.75, 1.55)
        r = "S2"; S.v(f, r, "Forradshylla_Forrad", "V", -5.2); S.v(f, r, "Forradshylla_Stad", "Ö", -5.6); S.v(f, r, "CardboardBoxStack_01", "V", -3.4)
        r = "S3"; S.v(f, r, "Dresser_01", "V", -5.6); S.v(f, r, "CabinetMetal_02", "Ö", -5.3); S.v(f, r, "CardboardBox_06", "V", -4.45); S.tavla(f, r, "Blad_Schema", "Ö", -3.7)
        r = "S4"; S.v(f, r, "Sofa_02_green", "V", -5.0); S.m(f, r, "TableSmall_01_LightWood", 1.62, -5.0); S.v(f, r, "Armchair_01", "Ö", -5.4); S.v(f, r, "Armchair_01", "Ö", -4.45); S.m(f, r, "PlantRoom_02", .5, -6.45); S.tavla(f, r, "SO_Tavla_Small_AffischFika", "V", -5.0, 1.65, krav=False)
        r = "S5"; S.v(f, r, "Kitchen_01_blue", "Ö", -5.6, .025); S.v(f, r, "Fridge_01", "Ö", -4.0); S.m(f, r, "Table_02", 4.2, -5.52); S.m(f, r, "Chair_03_red", 4.2, -4.77, 180); S.m(f, r, "Chair_03_red", 4.2, -6.3, 0)
        r = "S6"; S.v(f, r, "Workbench_01", "V", -5.4); S.tavla(f, r, "ToolRack_Filled_01", "V", -5.4, 1.75); S.v(f, r, "CabinetMetal_01_olive_V2", "Ö", -6.35); S.v(f, r, "CabinetMetal_01_olive_V2", "Ö", -5.55); S.v(f, r, "Broom_01", "V", -3.6); S.v(f, r, "Bucket_01", "V", -3.2)
        S.material(0)
        # -------------------------------------------------------------- våning 1
        f = 1; S.klass(1, "N1", 7, "Sverige", "PlantRoom_03"); S.klass(1, "N2", 8, "Engelska", "Globe_01"); S.klass(1, "N3", 9, "Natur", "PlantRoom_03"); S.klass(1, "N7", 10, "Matte", "Globe_01"); S.klass(1, "N8", 11, "Svenska", "PlantRoom_03"); S.klass(1, "KL", 12, "Matte", "Globe_01")
        r = "N4"
        for i, z in enumerate((2.75, 3.74)):
            S.v(f, r, "Bokhylla_" + "AB"[i], "V", z)
        for i, z in enumerate((1.80, 2.79, 3.78)):
            S.v(f, r, "Bokhylla_" + "BAB"[i], "Ö", z)
        for x, sort in ((-4.25, ("Lag", "Lag")), (-2.2, ("Lag", "Lag"))):
            for i, z in enumerate((3.17, 4.16)):
                S.m(f, r, "Bokhylla_" + sort[i], x - .152, z, 270); S.m(f, r, "Bokhylla_" + sort[1 - i], x + .152, z, 90)
        S.m(f, r, "Globe_01", -4.25, 3.05, 200, EGNA["SO_Skola_Bokhylla_Lag"][4]); S.tavla(f, r, "Blad_Bibliotek", "S", -3.6)
        r = "N5"; S.m(f, r, "Grupprumsbord", 1.05, FRI - .83); S.m(f, r, "Grupprumsbord", 2.95, FRI - .83); S.v(f, r, "Sofa_02_green", "S", 1.6); S.m(f, r, "Desk_01_short", 4.75, 3.75, 270); S.m(f, r, "ChairOffice_01", 5.55, 3.7, 270); S.o(f, r, "Computer_E_01_on", 4.85, 4.2, 80, .907)
        S.v(f, r, "Bokhylla_A", "Ö", 3.4); S.v(f, r, "Bokhylla_B", "Ö", 4.39); S.tavla(f, r, "Blad_Bibliotek", "S", 3.3); S.tavla(f, r, "SO_Tavla_Big_Tuvstarr", "V", 3.2, 1.6)
        r = "N6"; S.m(f, r, "Grupprumsbord", 9.3, 3.95); S.v(f, r, "Sofa_02_green", "Ö", 3.3); S.m(f, r, "TableSmall_01_LightWood", 11.55, 3.2); S.m(f, r, "Armchair_01", 11.3, 4.16, 150); S.v(f, r, "Cupboard_01_F", "S", 10.3); S.v(f, r, "Dresser_01", "S", 11.7); S.v(f, r, "PlantRoom_02", "V", 4.5); S.tavla(f, r, "Blad_Schema", "V", 2.9)
        for r, bl in (("S1", "Blad_Tabell"), ("S2", "Blad_Schema"), ("S3", "Blad_Regler"), ("S4", "Blad_Tabell")):
            S.grupprum(f, r, bl)
        r = "S5"; S.v(f, r, "Forradshylla_Scen", "Ö", -5.2); S.v(f, r, "CardboardBoxStack_01", "V", -6.2); S.v(f, r, "CabinetMetal_01_grey_V2", "Ö", -3.3)
        r = "S6"; S.v(f, r, "Desk_01_short", "S", 8.5, bak=True, luft=.24); S.m(f, r, "ChairOffice_01", 8.5, -5.52, 180); S.o(f, r, "Computer_E_01_on", 8.95, -6.27, 10, .907); S.v(f, r, "Armchair_01", "Ö", -4.4); S.v(f, r, "Armchair_01", "Ö", -3.45); S.v(f, r, "PlantRoom_01", "V", -6.3); S.v(f, r, "Bokhylla_A", "V", -4.6); S.tavla(f, r, "SO_Tavla_Small_Dalahast", "Ö", -3.9, 1.7, krav=False)
        S.material(1)
        # -------------------------------------------------------------- våning 2
        f = 2; S.klass(2, "N1", 13, "Engelska", "Globe_01"); S.klass(2, "N2", 14, "Sverige", "PlantRoom_03"); S.klass(2, "N7", 15, "Svenska", "PlantRoom_03"); S.klass(2, "N8", 16, "Matte", "Globe_01"); S.klass(2, "KL", 17, "Natur", "Globe_01", ("Bank_NO",)); S.tavla(2, "KL", "Blad_Grundamnen", "N", 16.0, 1.6)
        r = "N3"; S.v(f, r, "Piano_01_brown", "V", 2.6); S.m(f, r, "StoolPiano_01", -11.85, 2.6); S.v(f, r, "Bokhylla_Lag", "V", 4.3)
        for x, zz in ((-10.2, (2.5, 3.35, 4.2)), (-8.85, (2.92, 3.77))):             # förskjutna rader, så att ingen sitter bakom någon annans notställ
            for z in zz:
                S.o(f, r, "Musikplats", x, z, 270)
        S.o(f, r, "Guitar_01", -10.35, 1.365, 180, .575, vinklar="78 180 0"); S.o(f, r, "Guitar_01", -9.75, 1.365, 180, .575, vinklar="78 180 0"); S.tavla(f, r, "SO_Affisch_Dansband", "Ö", 3.3, 1.5, krav=False)
        r = "N4"
        for x in (-4.35, -2.6, -.85):
            S.m(f, r, "Grupprumsbord", x, FRI - .83)
        S.v(f, r, "SO_Fsk_Staffli", "V", 2.4); S.v(f, r, "SO_Fsk_Staffli_02", "S", -1.95); S.v(f, r, "Sink_01", "S", -.55, -.12); S.v(f, r, "Faucet_01", "S", -.55, 1.028); S.tavla(f, r, "Blad_Fargcirkel", "Ö", 2.4); S.tavla(f, r, "SO_Fsk_Malningar_01", "Ö", 3.6, 1.55); S.tavla(f, r, "SO_Fsk_Malningar_03", "V", 3.9, 1.55); S.tavla(f, r, "SO_Fsk_Teckningar_02", "S", -3.2, 1.55, krav=False)
        r = "N5"
        for x in (1.4, 2.85, 4.3):
            S.m(f, r, "Hyvelbank", x, FRI - .84, 90)
        S.v(f, r, "Skapbank", "Ö", 3.75); S.tavla(f, r, "ToolRack_Filled_01", "V", 3.0, 1.65); S.bort_vid(f, (1., 4.4, 8.6, 10.7, 1.1, 1.4), "SO_Tavla"); S.tavla(f, r, "Tavla_Slojd", "S", 2.3, 1.5); S.tavla(f, r, "Blad_Slojd", "S", 3.9)
        r = "N6"
        for i, x in enumerate((8.1, 9.5, 10.9, 12.3)):
            S.v(f, r, "Sybord_" + "ABCA"[i], "N", x, bak=True, luft=4.94 - FRI)
        S.m(f, r, "Desk_01_short", 9.9, 2.45, 0); S.v(f, r, "Tygrullar", "Ö", 2.4); S.v(f, r, "Cupboard_01_F", "V", 3.55); S.tavla(f, r, "Blad_Slojd", "S", 11.0)
        for r, bl in (("S1", "Blad_Regler"), ("S2", "Blad_Tabell"), ("S3", "Blad_Grundamnen"), ("S4", "Blad_Regler")):
            S.grupprum(f, r, bl)
        r = "S5"; S.v(f, r, "Forradshylla_Arkiv", "Ö", -5.2); S.v(f, r, "CardboardBox_06", "V", -6.2); S.v(f, r, "Bokhylla_B", "V", -4.4)
        r = "S6"; S.v(f, r, "Desk_01_short", "V", -5.7, bak=True); S.m(f, r, "ChairOffice_01", 7.8, -5.7, 270); S.v(f, r, "Desk_01_short", "Ö", -5.7, bak=True); S.m(f, r, "ChairOffice_01", 8.65, -5.7, 90); S.o(f, r, "Computer_E_01_on", 7.0, -6.1, 90, .907); S.v(f, r, "Bokhylla_A", "Ö", -4.1); S.v(f, r, "Bokhylla_B", "Ö", -3.1)
        S.o(2, "KL", "LampFluorescent_01", 20.84, -4.18, 0, 3.04); S.material(2); S.korridor()

    def material(self, f):
        r = "MT"; self.v(f, r, "Forradshylla_" + ("Papper", "Bocker", "Bild")[f], "Ö", -4.9); self.v(f, r, "Bokhylla_" + "ABA"[f], "V", -4.4); self.v(f, r, ("CardboardBoxStack_01", "CardboardBox_06", "CardboardBoxStack_01")[f], "V", -6.3)

    def korridor(self):
        SK = [dict(N1="Klass1", N2="Klass2", N3="Klass3", N4="Expedition", N5="Matsal", N7="Klass5", N8="Klass6", KL="Klass4", S1="Skoterska", S3="Kopiering", S4="Lararrum", S6="Vaktmastare"),
              dict(N1="Klass7", N2="Klass8", N3="Klass9", N4="Bibliotek", N5="Bibliotek", N6="Lararrum", N7="Klass10", N8="Klass11", KL="Klass12", S1="Grupprum", S3="Grupprum", S4="Grupprum", S6="Kurator"),
              dict(N1="Klass13", N2="Klass14", N3="Musiksal", N4="Bildsal", N5="Traslojd", N6="Textilslojd", N7="Klass15", N8="Klass16", KL="Nosal", S1="Grupprum", S3="Grupprum", S4="Grupprum", S6="Arbetsrum")]
        for f in range(3):
            for r, n in {**SK[f], "TV": "Omkladning"}.items():
                nord = r[0] == "N"; x, dx = (DORR[r][0], DORR[r][2]) if r != "TV" else (-18.75, 1); yaw, z = (180, KN - .004) if nord else (0, KS + .004); lada = None
                for k in range(14):
                    for c in (x + dx * (BL + .36 + .04 * k), x - dx * (.36 + .04 * k)):                    # vid låssidan, annars vid gångjärnen
                        b = self.lada("SO_Skola_Skylt_" + n, c, GOLV[f] + 1.62, z, yaw)
                        if lada is None and self.ledig(f, b, .02):
                            lada = c
                if lada is None:
                    self.fel.append(f"{f}:{r}: ingen plats för skylten"); continue
                self.o(f, r, "Skylt_" + n, lada, z, yaw, 1.62, fri=True)
            rader = []                                                              # krokrader utanför klassrummen, där väggen är ledig
            for r in ("N1", "N2", "N3", "N7", "N8", "KL"):
                bast = None
                for nord in (True, False):
                    for k in range(140):
                        x = (DORR[r][0] + DORR[r][2] * BL / 2) + (k // 2 + 1) * .05 * (1 if k % 2 else -1); n = "Krokrad_" + "AB"[len(rader) % 2]; yaw, z = (180, KN - .008) if nord else (0, KS + .008)
                        q = self.lada("SO_Skola_" + n, x, GOLV[f], z, yaw)
                        if SK[f][r].startswith("Klass") and self.vagg_fri(f, q, nord) and self.ledig(f, q, .05) and (bast is None or abs(x - DORR[r][0]) < abs(bast[1] - DORR[r][0])):
                            bast = (n, x, z, yaw)
                if bast:
                    rader.append(r); self.o(f, r, bast[0], bast[1], bast[2], bast[3], fri=True)
            if len(rader) < 3:
                self.fel.append(f"våning {f}: bara {len(rader)} krokrader {rader}")

    def vagg_fri(self, f, q, nord):
        """väggen bakom är hel: inga dörrhål, pelare, trappor eller branddörrar"""
        hal = [(min(x, x + dx * BL) - .2, max(x, x + dx * BL) + .2) for x, z, dx, dz, ux, uz in self.dorrar(f) if dx and (z > 0) == nord]
        hal += [(-14.6, -11.7), (11.7, 14.6)] + ([(-1.5, 1.5), (9.9, 13.2)] if nord and f == 0 else []) + ([] if nord else [(-19.9, -17.4), (-11.6, -9.8), (9.9, 13.2), (-6.8, -6.2), (-.2, .3), (6.4, 6.85), (19.45, 19.95), (-4.4, -2.75), (2.85, 4.5)])
        return q[0] > -25.9 and q[1] < 26. and not any(a < q[1] and q[0] < b for a, b in hal)

    # ------------------------------------------------------------------ kontroller
    def kontroll(self):
        ihop = lambda a, b: {a, b} & {"ChairOffice_01", "StoolPiano_01"} and {a, b} & {"Desk_01_short", "Piano_01_brown", "SO_Skola_Kateder"} or {a, b} <= {"Sink_01", "Faucet_01"} or {a, b} == {"Chair_03_red", "Table_02"}
        L = [q for q in self.lad]; nya = [q for q in L if q[9] is None]
        for q in nya:
            if q[8]:
                a, b, c, d = self.ruta(q[7], q[8])
                if q[0] < a - .005 or q[1] > b + .005 or q[4] < c - .005 or q[5] > d + .005:
                    self.fel.append(f"{q[7]}:{q[8]}: {q[6]} utanför rummet {[round(v, 2) for v in q[:6]]}")
            for p in L:
                if p is q or p[7] != q[7] or p[9] is None and id(p) < id(q) or ihop(p[6], q[6]):
                    continue
                e = [min(p[1], q[1]) - max(p[0], q[0]), min(p[3], q[3]) - max(p[2], q[2]), min(p[5], q[5]) - max(p[4], q[4])]
                if min(e) > .012:
                    self.fel.append(f"{q[7]}:{q[8]}: {q[6]} i {p[6]} {[round(v, 2) for v in e]} vid {q[0]:.1f},{q[4]:.1f}")
            for x, z, dx, dz, ux, uz in self.dorrar(q[7]):
                if q[2] - GOLV[q[7]] > 2.05:
                    continue
                for i in range(19):                                                 # bladets väg, 5 grader i taget, 5 cm tjockt blad
                    t = math.radians(5 * i); ex, ez = dx * math.cos(t) + ux * math.sin(t), dz * math.cos(t) + uz * math.sin(t)
                    if any(q[0] - .03 < x + ex * BL * k / 12 < q[1] + .03 and q[4] - .03 < z + ez * BL * k / 12 < q[5] + .03 for k in range(1, 13)):
                        self.fel.append(f"{q[7]}:{q[8]}: {q[6]} står i dörrens väg (gångjärn {x:.2f},{z:.2f}, {5 * i} grader)"); break
        import numpy as np
        self.rap = []
        for f in range(3):                                                          # 90 cm fri gång från dörren
            for r in [*RUM, "MATSAL"]:
                if f == 0 and r == "N6" or r == "MATSAL" and f:
                    continue
                a, b, c, d = self.ruta(f, r); st = .05; X, Z = np.arange(a, b, st) + st / 2, np.arange(c, d, st) + st / 2; h = np.zeros((len(X), len(Z)), bool); P = [q for q in L if q[7] == f and q[2] - GOLV[f] < 1.7 and q[0] < b and q[1] > a and q[4] < d and q[5] > c and q[3] - q[2] > .05]
                gx, gz = np.meshgrid(X, Z, indexing="ij"); av = np.minimum.reduce([gx - a, b - gx, gz - c, d - gz])
                for q in P:
                    av = np.minimum(av, np.hypot(np.maximum(np.maximum(q[0] - gx, gx - q[1]), 0), np.maximum(np.maximum(q[4] - gz, gz - q[5]), 0)))
                D = DORR.get(r) if r != "MATSAL" else DORR["N5"]
                if f == 0 and r == "N5":
                    D = (3.208, 1.456, 0, 1, -1, 0)
                p = (D[0] + D[2] * BL / 2 + D[4] * .5, D[1] + D[3] * BL / 2 + D[5] * .5); ut = {}
                for namn, m in (("90 cm", .45), ("60 cm", .30)):
                    ok = av >= m - .026; i, j = int((p[0] - a) / st), int((p[1] - c) / st); sedd = np.zeros_like(ok); ko = [(i, j)] if ok[i, j] else []
                    while ko:
                        i, j = ko.pop()
                        if 0 <= i < ok.shape[0] and 0 <= j < ok.shape[1] and ok[i, j] and not sedd[i, j]:
                            sedd[i, j] = True; ko += [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]
                    ut[namn] = sedd
                n = ut["90 cm"].sum() * st * st; yta = (b - a) * (d - c); langd = max((X[ut["90 cm"].any(1)].max() - X[ut["90 cm"].any(1)].min()) if n else 0, (Z[ut["90 cm"].any(0)].max() - Z[ut["90 cm"].any(0)].min()) if n else 0)
                self.rap.append((f, r, round(float(langd), 1), round(float(n), 1)))
                if not n:
                    self.fel.append(f"{f}:{r}: dörren har inte 90 cm fritt innanför")
        return self.fel
