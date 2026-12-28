"""Procedurmaterialen. Färger är linjära och ligger nära spelets nivå (vitt cirka 0.42, inte kritvitt)."""
from kit import d
BRUN, FETT = (.055, .036, .018), (.075, .042, .014)


def rutnat(q, u, v, s, fog):
    """(fogmask, slumpvärde per platta) för ett rutnät i två axlar."""
    a, b = q.m("DIVIDE", u, s), q.m("DIVIDE", v, s)
    f = [q.m("ABSOLUTE", q.m("SUBTRACT", q.m("FRACT", x), .5)) for x in (a, b)]
    k = q.ramp(q.m("MAXIMUM", *f), .5 - fog / s, .5 - fog / s * .45)
    r = q.n("ShaderNodeTexWhiteNoise", 0, Vector=q.n("ShaderNodeCombineXYZ", X=q.m("FLOOR", a), Y=q.m("FLOOR", b), Z=0.0))
    return k, r, b


def _kakel(q, pos, C, R, axel):
    xyz = [q.n("ShaderNodeSeparateXYZ", i, Vector=pos) for i in range(3)]
    k, r, rad = rutnat(q, xyz[axel], q.m("SUBTRACT", xyz[2], .15), .15, .0022)
    bård = q.m("COMPARE", q.m("FLOOR", rad), 10.0, .1)
    C = q.mix(bård, C, (.21, .022, .016))
    C = q.mix(q.m("MULTIPLY", r, .35), C, q.mix(1.0, C, (.80, .78, .70), "MULTIPLY"))
    fogf = q.mix(q.ramp(q.brus(pos, 6, 4), .35, .65), (.26, .235, .185), (.125, .098, .064))
    C = q.mix(k, C, fogf)
    # fettfilm som blir starkare nedåt mot bänken
    h = q.m("SUBTRACT", 1.0, q.ramp(xyz[2], 1.05, 1.75))
    f = q.m("MULTIPLY", h, q.ramp(q.brus(pos, 9, 6, .7), .42, .72), clamp=True)
    C = q.mix(q.m("MULTIPLY", f, .45), C, q.mix(1.0, C, (.72, .56, .32), "MULTIPLY"))
    R = q.m("ADD", q.m("ADD", R, q.m("MULTIPLY", k, .55)), q.m("MULTIPLY", f, .18))
    H = q.m("ADD", q.m("MULTIPLY", k, -.0016), q.m("MULTIPLY", q.brus(pos, 11, 2), .0007))
    return C, R, H


def kakel(q, pos, C, R):
    return _kakel(q, pos, C, R, 0)


def kakel_y(q, pos, C, R):
    return _kakel(q, pos, C, R, 1)


def klinker(q, pos, C, R):
    x, y = (q.n("ShaderNodeSeparateXYZ", i, Vector=pos) for i in range(2))
    k, r, _ = rutnat(q, x, y, .148, .0032)
    C = q.mix(q.m("MULTIPLY", r, .7), C, q.mix(1.0, C, (.62, .60, .62), "MULTIPLY"))
    C = q.mix(k, C, (.045, .038, .030))
    g = q.m("SUBTRACT", 1.0, q.ramp(q.m("ABSOLUTE", q.m("SUBTRACT", y, .02)), .05, .62))        # upptrampad, matt gång i mitten
    s = q.ramp(q.brus(pos, 5, 7, .72), .38, .66)
    C = q.mix(q.m("MULTIPLY", s, .55), C, (.060, .042, .028))
    C = q.mix(q.m("MULTIPLY", g, .22), C, (.24, .185, .14))
    R = q.m("SUBTRACT", q.m("ADD", R, q.m("MULTIPLY", k, .25)), q.m("MULTIPLY", s, .16))
    return C, R, q.m("ADD", q.m("MULTIPLY", k, -.0022), q.m("MULTIPLY", q.brus(pos, 60, 3), .0006))


def tra(q, pos, C, R):
    v = q.n("ShaderNodeVectorMath", prop={"operation": "MULTIPLY"}, i0=pos, i1=(30, 30, 1.6))
    a = q.n("ShaderNodeTexNoise", Vector=v, Scale=1.0, Detail=6.0, Roughness=.65, Distortion=.8)
    C = q.mix(q.ramp(a, .32, .70), C, q.mix(1.0, C, (.66, .55, .42), "MULTIPLY"))
    p = q.ramp(q.brus(pos, 1.0, 2, .5, (420, 420, 14)), .60, .72)
    return q.mix(q.m("MULTIPLY", p, .35), C, (.16, .085, .035)), R, q.m("MULTIPLY", p, -.0002)


def grillad(q, pos, C, R):
    """Korv: stekta partier, blåsor och fett."""
    a = q.ramp(q.brus(pos, 26, 5, .65, (.45, 1, 1)), .46, .68)
    C = q.mix(q.m("MULTIPLY", a, .85), C, (.045, .012, .006))
    return C, q.m("ADD", R, q.m("MULTIPLY", a, .15)), q.m("MULTIPLY", q.brus(pos, 130, 4), .0012)


def brod(q, pos, C, R):
    nz = q.n("ShaderNodeSeparateXYZ", 2, Vector=q.n("ShaderNodeNewGeometry", 1))
    a = q.m("MULTIPLY", q.ramp(nz, -.1, .8), q.ramp(q.brus(pos, 14, 4), .2, .6))
    return q.mix(a, C, (.24, .085, .022)), q.m("SUBTRACT", R, q.m("MULTIPLY", a, .2)), q.m("MULTIPLY", q.brus(pos, 60, 6, .7), .0018)


def stekyta(q, pos, C, R):
    a = q.ramp(q.brus(pos, 9, 7, .7), .40, .62)
    b = q.ramp(q.brus(pos, 1.0, 3, .6, (7, 130, 7)), .55, .75)
    C = q.mix(a, C, (.045, .024, .012))
    C = q.mix(q.m("MULTIPLY", b, .5), C, (.20, .19, .18))
    return C, q.m("ADD", R, q.m("MULTIPLY", a, .25)), q.m("MULTIPLY", a, .0008)


def patty(q, pos, C, R):
    a = q.brus(pos, 90, 5, .7)
    return q.mix(q.ramp(a, .35, .65), C, (.028, .012, .006)), R, q.m("MULTIPLY", a, .004)


def pommes(q, pos, C, R):
    a = q.ramp(q.brus(pos, 40, 4), .5, .75)
    return q.mix(q.m("MULTIPLY", a, .7), C, (.30, .11, .02)), R, q.m("MULTIPLY", q.brus(pos, 200, 3), .0008)


def vav(q, pos, C, R):
    x, y, z = (q.n("ShaderNodeSeparateXYZ", i, Vector=pos) for i in range(3))
    s = q.m("GREATER_THAN", q.m("FRACT", q.m("MULTIPLY", q.m("ADD", x, y), 22.0)), .72)
    C = q.mix(s, C, (.20, .026, .022))
    return C, R, q.m("MULTIPLY", q.brus(pos, 420, 2), .0010)


def skarbrada(q, pos, C, R):
    r = q.m("MAXIMUM", q.ramp(q.brus(pos, 1.0, 2, .5, (16, 420, 1)), .62, .70), q.ramp(q.brus(pos, 1.0, 2, .5, (240, 30, 1)), .66, .72))
    return q.mix(q.m("MULTIPLY", r, .6), C, (.13, .09, .05)), R, q.m("MULTIPLY", r, -.0005)


def korrugerad(q, pos, C, R):
    a = q.brus(pos, 1.0, 2, .5, (4, 4, 160))
    return q.mix(q.m("MULTIPLY", a, .3), C, q.mix(1.0, C, (.7, .66, .58), "MULTIPLY")), R, q.m("MULTIPLY", a, .0004)


def _fasad(q, pos, C, R, axel):
    """Målad stående spontpanel: brädor à 12 cm, solblekt färg, regnränder, stänk nertill och färgsläpp här och där."""
    a, z = q.n("ShaderNodeSeparateXYZ", axel, Vector=pos), q.n("ShaderNodeSeparateXYZ", 2, Vector=pos)
    u = q.m("DIVIDE", a, .12)
    k = q.ramp(q.m("ABSOLUTE", q.m("SUBTRACT", q.m("FRACT", u), .5)), .462, .488)
    r = q.n("ShaderNodeTexWhiteNoise", 0, Vector=q.n("ShaderNodeCombineXYZ", X=q.m("FLOOR", u), Y=float(axel), Z=0.0))
    C = q.mix(q.m("MULTIPLY", r, .55), C, q.mix(1.0, C, (.84, .82, .78), "MULTIPLY"))
    rand = q.m("MULTIPLY", q.ramp(q.brus(pos, 1.0, 5, .65, (15, 15, .9)), .50, .74), q.ramp(q.brus(pos, 1.6, 3), .35, .65))
    C = q.mix(q.m("MULTIPLY", rand, .45), C, q.mix(1.0, C, (.62, .52, .38), "MULTIPLY"))
    ner = q.m("SUBTRACT", 1.0, q.ramp(z, .15, .80))
    st = q.m("MULTIPLY", ner, q.ramp(q.brus(pos, 7, 7, .72), .30, .66), clamp=True)
    C = q.mix(q.m("MULTIPLY", st, .45), C, (.085, .066, .042))
    slapp = q.m("MULTIPLY", q.ramp(q.brus(pos, 1.0, 6, .7, (34, 34, 9)), .655, .69), q.m("ADD", .25, q.m("MULTIPLY", ner, .75)), clamp=True)
    C = q.mix(slapp, C, (.125, .100, .075))
    C = q.mix(k, C, q.mix(1.0, C, (.34, .30, .25), "MULTIPLY"))
    R = q.m("ADD", q.m("ADD", R, q.m("MULTIPLY", st, .20)), q.m("MULTIPLY", slapp, .25))
    H = q.m("ADD", q.m("MULTIPLY", k, -.0030), q.m("ADD", q.m("MULTIPLY", slapp, -.0004), q.m("MULTIPLY", q.brus(pos, 1.0, 3, .6, (90, 90, 5)), .0006)))
    return C, R, H


def fasad(q, pos, C, R):
    return _fasad(q, pos, C, R, 0)


def fasad_y(q, pos, C, R):
    return _fasad(q, pos, C, R, 1)


def platskarm(q, pos, C, R):
    """Målad plåt under skärmtak och takfot: vattenfläckar och lite rost."""
    f = q.ramp(q.brus(pos, 3.2, 6, .68), .48, .70)
    C = q.mix(q.m("MULTIPLY", f, .50), C, q.mix(1.0, C, (.60, .48, .33), "MULTIPLY"))
    r = q.ramp(q.brus(pos, 21, 6, .7), .66, .72)
    return q.mix(q.m("MULTIPLY", r, .7), C, (.11, .045, .018)), q.m("ADD", R, q.m("MULTIPLY", f, .12)), q.m("MULTIPLY", r, -.0003)


ALU = ((.42, .42, .42), .35, .8, .5, .0016)
VITKANT = ((.21, .175, .12), .6, 0, .35, .0014)
# väggar, golv, tak, snickerier
d("Kakel", (.345, .285, .185), .20, smuts=.75, special=kakel, var=.10)
d("KakelY", (.345, .285, .185), .20, smuts=.75, special=kakel_y, var=.10)
d("Klinker", (.215, .092, .058), .46, smuts=.9, special=klinker, var=.2)
d("Tak", (.30, .255, .175), .62, smuts=.8, bump=(90, .0007), fett=.22, var=.2)
d("VaggFarg", (.29, .215, .115), .55, smuts=.7, bump=(110, .0008), fett=.3, var=.2)
d("Bjork", (.40, .255, .125), .40, special=tra, kant=((.24, .165, .10), .85, 0, .75, .003), smuts=.8, fett=.22, repor=.10)
d("Sockel", (.030, .030, .032), .55, kant=((.16, .16, .16), .7, 0, .5, .002), smuts=.9)
d("Stomme", (.235, .20, .14), .55, smuts=.9, kant=VITKANT)
d("Rostfri", (.50, .495, .48), .33, .80, borst="x", smuts=.75, repor=.38, var=.16, kant=((.68, .68, .68), .22, .9, .3, .002))
d("RostfriZ", (.50, .495, .48), .33, .80, borst="z", smuts=.75, repor=.25, var=.16, kant=((.68, .68, .68), .22, .9, .3, .002))
d("RostfriFett", (.46, .445, .41), .36, .72, borst="x", smuts=.95, repor=.30, var=.22, fett=.70, smutsfarg=FETT)
d("Hink", (.46, .455, .44), .30, .80, borst="x", smuts=.6, var=.10)
d("Krom", (.62, .62, .62), .14, .92, smuts=.55, var=.08)
d("Alu", (.44, .44, .43), .42, .8, smuts=.6, borst="x")
# utsidan: gräddgul panel, samma ljushet som spelets målade fasader (0.13 till 0.24)
d("Fasad", (.325, .260, .142), .58, smuts=.7, special=fasad, var=.10)
d("FasadY", (.325, .260, .142), .58, smuts=.7, special=fasad_y, var=.10)
d("Skarm", (.29, .235, .135), .52, smuts=.8, special=platskarm, var=.16, kant=((.13, .06, .03), .8, .1, .45, .004))
# maskiner
d("Stekyta", (.105, .098, .092), .34, .45, special=stekyta, smuts=.8, var=.2, fett=.35)
d("Gjutjarn", (.040, .038, .037), .55, .3, bump=(140, .0012), smuts=.8, fett=.3, smutsfarg=FETT)
d("PlastSvart", (.024, .024, .026), .46, bump=(420, .0004), kant=((.085, .085, .085), .6, 0, .45, .0014), smuts=.4, smutsfarg=(.10, .085, .06), var=.12)
d("PlastMork", (.062, .064, .069), .46, bump=(420, .0004), kant=((.16, .16, .16), .6, 0, .45, .0014), smuts=.6, var=.14)
d("PlastBeige", (.305, .26, .175), .44, bump=(420, .0004), kant=((.23, .20, .145), .6, 0, .4, .0014), smuts=.85, fett=.14, var=.2)
d("PlastGra", (.215, .212, .20), .45, bump=(420, .0004), kant=((.33, .33, .32), .6, 0, .35, .0014), smuts=.75, var=.14)
d("PlastVit", (.32, .285, .215), .38, smuts=.7, var=.12)
d("PlastRod", (.27, .016, .012), .33, smuts=.55, kant=((.36, .07, .05), .55, 0, .4, .0014))
d("PlastGul", (.52, .27, .014), .33, smuts=.55, kant=((.58, .40, .12), .55, 0, .4, .0014))
d("PlastGron", (.030, .125, .040), .36, smuts=.55, kant=((.10, .22, .11), .55, 0, .4, .0014))
d("PlastBla", (.020, .070, .22), .36, smuts=.55, kant=((.10, .16, .32), .55, 0, .4, .0014))
d("Tangent", (.35, .315, .235), .42, smuts=.9, var=.1)
d("LackVit", (.285, .25, .18), .30, kant=((.10, .055, .03), .8, .1, .28, .002), smuts=.8, fett=.12, var=.12)
d("LackRod", (.25, .018, .014), .30, kant=((.30, .29, .28), .45, .6, .45, .002), smuts=.6)
d("Gummi", (.020, .020, .020), .80, bump=(160, .0010), smuts=.6, smutsfarg=(.09, .07, .045))
d("Halslang", (.018, .017, .016), .12, 0, smuts=.1, var=.05)
d("Lampglas", (.55, .52, .42), .25, smuts=.5, fett=.4)
# mat och förbrukning
d("Korv", (.235, .052, .018), .26, special=grillad, smuts=.35, var=.2)
d("KorvKokt", (.30, .085, .040), .20, smuts=.35, var=.2, bump=(110, .0008))
d("Brod", (.47, .29, .115), .70, special=brod, smuts=.3)
d("Patty", (.085, .036, .016), .48, special=patty, smuts=.4)
d("Pommes", (.52, .30, .055), .50, special=pommes, smuts=.5, var=.2)
d("Lok", (.47, .40, .23), .28, smuts=.4, var=.2)
d("RostLok", (.33, .155, .040), .60, smuts=.7, var=.3, bump=(160, .003))
d("Tomat", (.30, .024, .010), .20, smuts=.3)
d("Sallad", (.105, .20, .030), .42, smuts=.5, var=.3, bump=(60, .002))
d("Gurka", (.17, .20, .035), .30, smuts=.6, var=.4, bump=(120, .004))
d("Senap", (.46, .235, .010), .24, smuts=.2)
d("Ketchup", (.25, .012, .006), .20, smuts=.2)
d("Olja", (.135, .066, .010), .07, smuts=.15, bump=(24, .0006))
d("Vatten", (.105, .080, .050), .06, smuts=.15, bump=(20, .0012))
d("Kaffe", (.022, .010, .005), .08, smuts=.1)
d("Papper", (.35, .32, .25), .78, smuts=.6, bump=(200, .0006), var=.1)
d("Kartong", (.265, .165, .082), .82, special=korrugerad, smuts=.7, var=.2, kant=((.34, .24, .14), .9, 0, .5, .003))
d("Handduk", (.34, .31, .24), .92, special=vav, smuts=.5, var=.2)
d("Forklade", (.030, .034, .052), .90, bump=(420, .0010), smuts=.4, var=.3, fett=.15)
d("Skarbrada", (.34, .30, .22), .52, special=skarbrada, smuts=.7, var=.2)
d("TraMork", (.150, .078, .034), .50, special=tra, smuts=.6)
d("Glasflaska", (.045, .040, .030), .08, smuts=.1, var=.05)
d("PetKlar", (.30, .34, .33), .10, smuts=.2)
d("PetGron", (.045, .135, .040), .10, smuts=.2)
d("PetOrange", (.40, .125, .010), .12, smuts=.2)
d("PetRod", (.22, .012, .045), .12, smuts=.2)
d("KylVit", (.315, .295, .245), .35, smuts=.6)
d("Lila", (.03, .02, .20), .3, smuts=.2)


# ================================================================== Systembolaget: ljust trä, varmgrå plåt, mörkgrönt. Inget kritvitt.
def _traax(axel):
    s, p = [30, 30, 30], [420, 420, 420]
    s[axel], p[axel] = 1.6, 14

    def f(q, pos, C, R):
        v = q.n("ShaderNodeVectorMath", prop={"operation": "MULTIPLY"}, i0=pos, i1=tuple(s))
        a = q.n("ShaderNodeTexNoise", Vector=v, Scale=1.0, Detail=6.0, Roughness=.65, Distortion=.8)
        C = q.mix(q.ramp(a, .32, .70), C, q.mix(1.0, C, (.70, .60, .47), "MULTIPLY"))
        h = q.ramp(q.brus(pos, 1.0, 2, .5, tuple(p)), .60, .72)
        fl = q.m("MULTIPLY", q.ramp(q.brus(pos, 6, 5, .7), .56, .70), .30)                     # torkade spillfläckar
        C = q.mix(fl, C, q.mix(1.0, C, (.62, .50, .38), "MULTIPLY"))
        return q.mix(q.m("MULTIPLY", h, .35), C, (.13, .07, .03)), q.m("ADD", R, fl), q.m("MULTIPLY", h, -.0002)
    f.__name__ = "traax"
    return f


def slitsar(q, pos, C, R):
    z = q.n("ShaderNodeSeparateXYZ", 2, Vector=pos)
    return q.mix(q.m("GREATER_THAN", q.m("FRACT", q.m("MULTIPLY", z, 20.0)), .55), C, (.012, .012, .012)), R, None


def laminat(q, pos, C, R):
    a = q.ramp(q.brus(pos, 260, 2, .5), .52, .66)
    b = q.ramp(q.brus(pos, 1.0, 2, .5, (14, 300, 90)), .69, .75)
    C = q.mix(q.m("MULTIPLY", a, .55), C, q.mix(1.0, C, (.55, .53, .50), "MULTIPLY"))
    return q.mix(q.m("MULTIPLY", b, .4), C, (.30, .29, .26)), q.m("ADD", R, q.m("MULTIPLY", b, .15)), None


def bandvav(q, pos, C, R):
    """Kassaband: blanknött mitt, damm, fina tvärlinjer."""
    y = q.n("ShaderNodeSeparateXYZ", 1, Vector=pos)
    l = q.ramp(q.m("ABSOLUTE", q.m("SUBTRACT", q.m("FRACT", q.m("MULTIPLY", y, 160.0)), .5)), .30, .48)
    d_ = q.ramp(q.brus(pos, 5, 6, .7), .42, .70)
    C = q.mix(q.m("MULTIPLY", d_, .55), C, (.085, .078, .066))
    return C, q.m("ADD", R, q.m("MULTIPLY", d_, .15)), q.m("MULTIPLY", l, -.0004)


def rapall(q, pos, C, R):
    a = q.ramp(q.brus(pos, 1.0, 6, .7, (9, 9, 9)), .35, .70)
    C = q.mix(q.m("MULTIPLY", a, .6), C, (.105, .085, .062))
    k = q.ramp(q.brus(pos, 11, 3, .5), .70, .74)
    return q.mix(k, C, (.055, .028, .012)), R, q.m("MULTIPLY", q.brus(pos, 1.0, 4, .7, (120, 120, 120)), .0012)


TRAKANT = ((.20, .125, .065), .85, 0, .8, .003)
PLATKANT = ((.085, .072, .058), .62, .35, .62, .0024)
for n, k in (("X", 0), ("Y", 1), ("Z", 2)):
    d("Bok" + n, (.330, .205, .098), .42, special=_traax(k), kant=TRAKANT, smuts=.85, repor=.12, var=.2)
    d("Pall" + n, (.265, .185, .100), .86, special=rapall, kant=((.16, .115, .07), .9, 0, .6, .004), smuts=.9, var=.35)
d("HyllLack", (.185, .178, .155), .40, kant=PLATKANT, smuts=.8, repor=.22, var=.16)
d("HyllSlits", (.185, .178, .155), .42, special=slitsar, smuts=.7)
d("LackGron", (.004, .068, .024), .36, kant=((.10, .115, .095), .6, .3, .5, .0022), smuts=.55, repor=.18, var=.14)
d("SockelSvart", (.034, .033, .032), .58, kant=((.13, .125, .115), .7, 0, .7, .003), smuts=1.0, repor=.5, var=.2, smutsfarg=(.12, .10, .075))
d("RailPlast", (.215, .205, .170), .36, kant=((.14, .125, .10), .6, 0, .4, .0015), smuts=.85, var=.16)
d("Trad", (.30, .295, .28), .40, .80, smuts=.6, var=.1)
d("Laminat", (.200, .188, .158), .38, special=laminat, kant=((.16, .10, .055), .8, 0, .55, .002), smuts=.7, var=.12)
d("Band", (.030, .030, .031), .50, special=bandvav, smuts=.8, var=.2, smutsfarg=(.10, .085, .06))
d("Skanglas", (.008, .009, .010), .10, smuts=.35, repor=.3, var=.05)
d("Kassett", (.255, .150, .070), .85, special=korrugerad, smuts=.6, var=.2)
d("RostfriX", (.46, .45, .42), .36, .80, borst="x", smuts=.8, repor=.40, var=.16, kant=((.60, .60, .58), .22, .9, .3, .002))
d("RostfriY", (.46, .45, .42), .36, .80, borst="y", smuts=.8, repor=.40, var=.16, kant=((.60, .60, .58), .22, .9, .3, .002))
