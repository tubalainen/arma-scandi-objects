r"""Radhuslängans mått och planlösning (delas av Blender-skriptet radhus.py och prefab-generatorn gen_radhus.py).

Fyra radhus i två plan, spegelvända parvis och förskjutna från gatan. Allt i Enfusion-koordinater
(x öster, y upp, z norr, meter). Varannan bostad är spegelvänd: lokala (u, v) -> världens (x, z) med ux()/vz().
Lokalt: u 0..W tvärs huset (0 = trappsidan), v 0..D från gatan (söder) till trädgården (norr), invändiga mått.
"""
import math

N = 4
W, D = 6.30, 9.90            # invändigt
T_EXT = 0.30                 # fram- och baksida samt gavlar
T_PARTY = 0.15               # halva lägenhetsskiljande väggen (två skivor = 0.30)
T_PART = 0.12                # innervägg
PITCH_X = W + 2 * T_PARTY    # centrumavstånd
STAG = 1.20                  # förskjutning
F0 = 0.30                    # golv plan 1 över mark
FH = 3.00
SLAB = 0.30
F1 = F0 + FH
TOP = F0 + 2 * FH
CEIL = FH - SLAB
BURY = 0.60
ROOF = math.radians(27)
OVER = 0.50                  # takfot
OVER_G = 0.35                # gavelutsprång
ROOF_T = 0.24                # takets lodräta tjocklek
VC = D / 2                   # nock

S = [1, -1, 1, -1]
ZOFF = [-VC - STAG / 2 + STAG * (i % 2) for i in range(N)]
CX = [(i - (N - 1) / 2) * PITCH_X for i in range(N)]


def ux(i, u):
    return CX[i] + S[i] * (u - W / 2)


def vz(i, v):
    return ZOFF[i] + v


def yaw(i, y):
    return y % 360 if S[i] > 0 else (360 - y) % 360


def tl(i):
    """väggtjocklek på sidan u < 0 (gavel eller lägenhetsskiljande)"""
    return T_EXT if (i == 0 and S[i] > 0) or (i == N - 1 and S[i] < 0) else T_PARTY


def tr(i):
    """väggtjocklek på sidan u > W"""
    return T_EXT if (i == N - 1 and S[i] > 0) or (i == 0 and S[i] < 0) else T_PARTY


# trappa längs sidoväggen u = 0
ST_U = 1.10
ST_V0, ST_V1 = 2.30, 6.60
RISERS = 16
RISE = FH / RISERS
TREAD = (ST_V1 - ST_V0) / (RISERS - 1)
WELL_V0 = 3.00               # hålet i bjälklaget börjar här


def nose(v):
    """höjd över nedre golvet på linjen genom stegnosarna"""
    return (v - ST_V0) / TREAD * RISE + RISE


# öppningar: (typ, vägg, läge längs väggen, höjd över golvet, bredd, höjd, plan)
#   vägg: "front"/"back" (läge = u), ("u", c) = vägg med mittlinje u=c (läge = v), ("v", c) = mittlinje v=c (läge = u)
DOOR_W, DOOR_H = 1.42, 2.45          # vanilla DoorSet_Village / Office_E_Balcony (ytterdörrar)
IDOOR_W, IDOOR_H = 1.02, 2.06        # vanilla DoorSet_Metal_02 (ram 0.576 / 2.11), smal innerdörr
A_U = 2.40                           # väggen mellan hall/korridor och rummen
OPEN = [
    ("door_ext", "front", 1.15, 0.0, DOOR_W, DOOR_H, 0),
    ("win195x142", "front", 4.40, 0.85, 1.95, 1.42, 0),
    ("win195x182", "back", 1.90, 0.55, 1.95, 1.82, 0),
    ("door_patio", "back", 4.60, 0.0, DOOR_W, DOOR_H, 0),
    ("win90x142", "front", 1.15, 0.85, 0.90, 1.42, 1),
    ("win195x142", "front", 4.40, 0.85, 1.95, 1.42, 1),
    ("win90x142", "back", 1.20, 0.85, 0.90, 1.42, 1),
    ("win195x142", "back", 4.60, 0.85, 1.95, 1.42, 1),
    # innerväggar; door_int slår in i rummet (mot +u, eller mot -v)
    ("arch", ("u", A_U), 1.50, 0.0, 1.30, 2.30, 0),             # hall -> kök
    ("door_int", ("u", A_U), 4.75, 0.0, IDOOR_W, IDOOR_H, 0),   # wc/tvätt
    ("door_int", ("u", A_U), 3.56, 0.0, IDOOR_W, IDOOR_H, 1),   # sovrum mot gatan
    ("door_int", ("u", A_U), 5.25, 0.0, IDOOR_W, IDOOR_H, 1),   # badrum
    ("door_int", ("u", A_U), 7.05, 0.0, IDOOR_W, IDOOR_H, 1),   # stora sovrummet
    ("door_int", ("v", 2.94), 1.75, 0.0, IDOOR_W, IDOOR_H, 1),  # lilla sovrummet
]
# innerväggar: (axel, mittlinje, från, till, plan)
P2 = T_PART / 2
WALLS = [
    ("u", A_U, 0.0, 5.82, 0),
    ("v", 3.74, A_U + P2, W, 0),
    ("v", 5.76, A_U + P2, W, 0),
    ("u", A_U, 0.0, D, 1),
    ("v", 2.94, 0.0, A_U - P2, 1),
    ("v", 4.16, A_U + P2, W, 1),
    ("v", 6.34, A_U + P2, W, 1),
]
# rum: (namn, plan, u0, u1, v0, v1, våtrum)
ROOMS = [
    ("kök", 0, 2.46, W, 0.0, 3.68, False),
    ("wc", 0, 2.46, W, 3.80, 5.70, True),
    ("sovrum gata", 1, 2.46, W, 0.0, 4.10, False),
    ("badrum", 1, 2.46, W, 4.22, 6.28, True),
    ("sovrum trädgård", 1, 2.46, W, 6.40, D, False),
    ("litet sovrum", 1, 0.0, 2.34, 0.0, 2.88, False),
]
