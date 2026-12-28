"""Var butikens hyllor, kylar och diskar står: namn -> (x, z, vändning, bredd, djup, höjd). Ritningens axlar: x öst, z norr, framsida söder.
Origo är mitt på baksidan (gondolerna: mitten). Djupet är det yttersta varan når. Läses av gen_bensin.py och förhandsbilden."""
INNE = {
    "Kyl": (-7.2, -2.2, 90, 4.8, .78, 2.2),
    "Gondol1": (-5.04, -2.5, 90, 3.4, .86, 1.72),
    "Gondol2": (-1.96, -1.62, 180, 3.4, .86, 1.72),
    "Bilvard": (-5.95, 1.84, 180, 2.3, .36, 1.60),
    "Tidning": (4.40, 1.84, 180, 1.1, .36, 1.70),
    "Tobak": (2.55, 1.84, 180, 2.0, .45, 2.35),
    "Disk": (2.60, .15, 180, 3.82, .77, 1.02),
    "Kampanj": (-2.35, -3.55, 180, 1.12, 1.12, 1.76),
    "Gondol3": (-1.96, .23, 180, 3.4, .86, 1.72),
    "Kampanj2": (1.72, -2.30, 180, 1.12, 1.12, 1.76),
    "Balja": (3.55, -2.05, 180, .78, .78, 1.0),
    "Snurra": (4.82, -.35, 180, .50, .50, 1.67),
    "Fika": (7.2, -2.8, 270, 3.6, .76, .94),
    "Glassbox": (7.2, 0, 270, 1.56, .78, .91),
}
UTE = {
    "UteSpolar": (-2.2, -5.55, 180, 1.0, .50, 1.2),
    "UteVed": (4.99, -5.55, 180, 1.8, .46, 1.36),
}
PYNT = {"Pynt": (0, 0, 180, 14.4, 10.4, 3.3)}      # hör till rummet, tar ingen golvyta
LAMPOR = [(1.40, -.10, 2.05), (3.80, -.10, 2.05), (6.70, -2.10, 2.02), (6.70, -3.55, 2.02)]          # x, z, underkant över golvet
VIMPLAR = [((-7.12, 3.12, -5.12), (-.20, 3.12, -5.12), .14), ((7.12, 3.12, -5.0), (7.12, 3.12, 1.7), .14), ((-7.12, 3.05, 1.0), (-.2, 3.05, -4.6), .22)]
HANGSKYLTAR = [(-2.0, -2.30, 2.32, 0, "s_godis")]                   # x, z, mitthöjd, vändning, bild
MITT = {"Gondol1", "Gondol2", "Gondol3", "Kampanj2", "Balja", "Kampanj", "Snurra", "Pynt"}                     # origo i mitten


def ruta(n):
    """Golvytan (x0, x1, z0, z1) i ritningens axlar."""
    x, z, yaw, w, d, _ = (INNE | UTE | PYNT)[n]
    s, c = {0: (0, 1), 90: (1, 0), 180: (0, -1), 270: (-1, 0)}[yaw]
    a, b = (-d / 2, d / 2) if n in MITT else (0, d)
    if s:
        xs = sorted((x + s * a, x + s * b))
        return xs[0], xs[1], z - w / 2, z + w / 2
    zs = sorted((z + c * a, z + c * b))
    return x - w / 2, x + w / 2, zs[0], zs[1]
