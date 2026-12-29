"""Jakttornens slitage: regnränder på virket, smuts och löv på golvet, rost och påväxt på taket."""
import form
import patina as p
import ute
v = ute.vid
N, S = "DeerStand_01", ("DeerStand_01_wood",)


def torn(k):
    f = p.egen(*ute.UTE["Fasad_" + k]); p.stod(N, f)
    for i in range(2):
        y0, y1 = (-1.50, .0), (.0, 1.54)
        P = [(-1.44, y0[i]), (1.46, y0[i]), (1.46, y1[i]), (-1.44, y1[i])]; d = .102 if k == "A" else .0665; form.ruta([(*q, ute.tak(0) - .215 * q[1] + d) for q in P], [(q[0] / 2.9 + .13 * i, q[1] / 2.9 + .2) for q in P], "pplat", (0, .215, 1)) if k == "B" else None
    if k == "A": p.plan(N, (form.MN("jplat"),), "pplat", lambda c, m: m[1] > .5, 2.3, e=.0022, fas=(.3, .1), tri=f); p.plan(N, (form.MN("jplat"),), "pgolv", lambda c, m: m[1] > .5 and c[2] > .2, 1.9, e=.0032, fas=(.7, .1), tri=f)
    if k == "B":                                                                       # hörnbrädorna lika väderbitna som panelen
        for j, (x, y, sx, sy) in enumerate(((1.180, -1.168, 1, -1), (-1.142, -1.168, -1, -1), (1.180, 1.090, 1, 1), (-1.142, 1.090, -1, 1))):
            for r, pl, c in (("o" if sx > 0 else "v", x, y - sy * .03), ("n" if sy > 0 else "s", y + sy * .030, x - sx * .06)):
                with v(r, pl): lx = {"o": -c, "v": c, "n": c, "s": -c}[r]; p.marke(f"regn{j % 4}", lx, 5.55, .115, .62, y=.0025); p.marke(f"regn{(j + 1) % 4}", lx, 4.92, .115, .62, y=.0025, vand=True)
    p.plan(N, S, "pgolv", lambda c, m: 4.7 < c[1] < 4.85, 1.7, e=.004, fas=(.2, .5))
    e = .0025 if k == "A" else .0235
    for r, pl, X in (("o", 1.128 if k == "A" else 1.150, (-.75, -.05, .70)), ("v", -1.092 if k == "A" else -1.112, (-.60, .20, .85)), ("s", -1.148 if k == "A" else -1.168, (-.80, -.1, .75))):
        with v(r, pl): [p.rinn(i + len(k), x, 5.86, .75 + .2 * (i % 2), .30, y=e) for i, x in enumerate(X)]


SLIT = {"Slit_A": (torn, "A"), "Slit_B": (torn, "B")}
