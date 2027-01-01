"""Altanens lösa saker: trädgårdsbord och stolar i slitet trä, klotgrill."""
from form import *  # noqa: F401,F403
import form
A = "enaltan"


def bord():
    for i in range(7): y = -.40 + i * .80 / 7; lada(-.76, .76, y + .004, y + .80 / 7 - .004, .705, .732, A, .004, adr=0)
    for x in (-.60, .60):
        for s in (-1, 1): lada(x - .030, x + .030, *sorted((s * .31, s * .37)), 0, .703, A, .005, adr=2)
        lada(x - .025, x + .025, -.38, .38, .635, .706, A, .004, adr=1); lada(x - .020, x + .020, -.32, .32, .16, .22, A, .004, adr=1)
    lada(-.60, .60, -.022, .022, .168, .212, A, .004, adr=0); kol(-.76, .76, -.40, .40, .66, .732, "wood"); [kol(x - .03, x + .03, -.37, .37, 0, .66, "wood") for x in (-.6, .6)]


def stol():
    for sx in (-1, 1):
        lada(*sorted((sx * .25, sx * .295)), .20, .25, 0, .62, A, .005, adr=2); lada(*sorted((sx * .245, sx * .315)), -.27, .28, .62, .645, A, .006, adr=1)
        with at(0, -.21, 0, rx=9): lada(*sorted((sx * .25, sx * .295)), -.025, .022, .01, .98, A, .005, adr=2)
        lada(*sorted((sx * .255, sx * .29)), -.24, .22, .345, .395, A, .004, adr=1)
    for i in range(6): y = -.21 + i * .078; lada(-.25, .25, y, y + .066, .395, .415, A, .004, adr=0)
    with at(0, -.21, 0, rx=9):
        for i in range(5): z = .50 + i * .092; lada(-.252, .252, -.012, .008, z, z + .070, A, .004, adr=0)
    kol(-.29, .29, -.25, .25, .30, .415, "wood"); kolp_ = kol(-.29, .29, -.36, -.27, .415, .97, "wood")


def grill():
    """Klotgrill: svart skål och lock på tre ben, asktallrik och två hjul."""
    S_, M = "mhplat", form.nn(28, 10); prof = [(.0, .48), (.10, .495), (.19, .545), (.25, .62), (.276, .70), (.280, .712)]
    svarv(prof, S_, M, 50, tat=False); svarv([(.286, .700), (.289, .722), (.262, .80), (.20, .872), (.10, .915), (.0, .925)], S_, M, 50, tat=False); ror([(-.07, 0, .915), (-.07, 0, .965), (.07, 0, .965), (.07, 0, .915)], .009, S_, 8, .015); lada(-.055, .055, -.014, .014, .955, .982, "mhsteg", .006)
    B = [(.24 * cos(a), .24 * sin(a)) for a in (pi / 2, pi * 7 / 6, pi * 11 / 6)]
    for i, (x, y) in enumerate(B): ror([(x * .72, y * .72, .56), (x * 1.18, y * 1.18, .03 if i == 0 else .07)], .012, "stal", 8)
    svarv([(.0, .245), (.15, .240), (.17, .255)], "stal", form.nn(20, 8), 50, tat=False)
    (x0, y0), (x1, y1) = B[1], B[2]; ror([(x0 * 1.18 - .05, y0 * 1.18, .07), (x1 * 1.18 + .05, y1 * 1.18, .07)], .007, "stal", 6); [cyl_(x, y0 * 1.18) for x in (x0 * 1.18 - .05, x1 * 1.18 + .05)]
    lada(-.10, .10, .285, .335, .655, .675, "mhsteg", .005); kol(-.27, .27, -.27, .27, 0, .92, "metal")


def cyl_(x, y):
    with at(x, y, .07, ry=90): cyl(0, 0, -.012, .012, .068, "gummi", 18)


PRYLAR = {"Tradbord": (bord,), "Tradstol": (stol,), "Klotgrill": (grill,)}
