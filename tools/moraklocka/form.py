"""Moraklockans mått (meter), delas av texturen och modellen. Origo som vanillas ClockFloor_01: mitten på golvet, ryggen i z = -.20, framsidan +Z."""
import math
H, K, TW, TH = 2.12, 2048 / 2.12, 1024, 2048                # texturens höjd i meter, pixlar per meter, texturens mått
CY, R, RD = 1.745, .205, .150                                # huvudets mitt och radie, urtavlans radie
HY, HR = .87, .047                                           # tittglaset på magen
BAS = [(.06, .236), (.14, .222), (.28, .200), (.42, .186), (.52, .180), (.585, .182)]
MAGE = [(.655, .182), (.74, .196), (.84, .201), (.95, .191), (1.08, .166), (1.22, .144), (1.34, .132), (1.44, .130), (1.495, .136)]
LUCKA_B, LUCKA_M = (.115, .545, .042), (.70, 1.40, .040)     # upphöjda fält: y0, y1, indrag


def hw(P, y):
    """Halva bredden på höjden y: mjuk kurva (Catmull-Rom) genom punkterna."""
    i = max(0, min(len(P) - 2, next((k for k in range(len(P) - 1) if y <= P[k + 1][0]), len(P) - 2)))
    (y1, a), (y2, b) = P[i], P[i + 1]
    y0, z = P[i - 1] if i else (2 * y1 - y2, 2 * a - b)
    y3, w = P[i + 2] if i + 2 < len(P) else (2 * y2 - y1, 2 * b - a)
    m1, m2 = (b - z) / (y2 - y0) * (y2 - y1), (w - a) / (y3 - y1) * (y2 - y1)
    t = (y - y1) / (y2 - y1)
    return (2 * t**3 - 3 * t**2 + 1) * a + (t**3 - 2 * t**2 + t) * m1 + (3 * t**2 - 2 * t**3) * b + (t**3 - t**2) * m2


def falt(P, L, y):
    """Fältets halva bredd: följer kroppen, rundas in upptill och nedtill."""
    y0, y1, d = L
    e = min(1, (y - y0) / .05, (y1 - y) / .09)
    return (hw(P, y) - d) * (.62 + .38 * math.sqrt(max(0, 1 - (1 - e) ** 2)))


def krona(n=60):
    """Solfjäderskrönet, från höger bas till vänster."""
    P = []
    for i in range(n + 1):
        t = math.pi * i / n
        s = .84 + .16 * abs(math.sin(5 * t)) ** .7
        P.append((.108 * math.cos(t) * s, 1.935 + .172 * math.sin(t) * s))
    return P
