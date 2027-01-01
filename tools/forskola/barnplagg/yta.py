r"""Barnplaggens ytor, målade i mönstrets plan med skolans verktyg (tools\skola\klader\yta.py), men med barnkläders egna detaljer i verklig storlek:
tryckknappar och svetsade sömmar på galonjackan, vadderade kanaler och reflexer på vinterjackan, ok och knäppbar vindslå på skaljackan, noppig fleece. Varje plagg i två färger.
    python tools\forskola\barnplagg\yta.py <mapp> [plagg]      -> <plagg>[2]_{farg,hojd,matt}.png, 2048 (hojd bara för den första, formen är densamma)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import importlib.util as U_
_s = U_.spec_from_file_location("barnmonster", Path(__file__).with_name("monster.py")); BM = U_.module_from_spec(_s); _s.loader.exec_module(BM); MO = BM.MO
_s = U_.spec_from_file_location("skolyta", Path(__file__).resolve().parents[2] / "skola/klader/yta.py"); Y = U_.module_from_spec(_s); _s.loader.exec_module(Y)
S = Y.S; Y.SKALA = SK = 1400.
# tyg, foder, detaljer; två utföranden. Dova, tvättade färger
FARG = {"Galonjacka": (((46, 66, 98), (70, 74, 78), (34, 46, 68)), ((62, 88, 62), (70, 74, 70), (44, 62, 46))), "Vinterjacka": (((118, 44, 42), (58, 52, 52), (44, 42, 46)), ((146, 106, 50), (62, 58, 52), (52, 48, 44))),
        "Skaljacka_barn": (((52, 92, 98), (66, 68, 70), (38, 50, 62)), ((96, 66, 92), (66, 64, 68), (54, 44, 60))), "Fleecetroja": (((84, 96, 116), (88, 98, 114), (50, 60, 78)), ((142, 96, 92), (140, 98, 94), (96, 62, 64))),
        "Brandrock": (((48, 50, 56), (70, 68, 60), (34, 35, 40)),), "Riddarrock": (((112, 114, 114), (100, 100, 98), (122, 42, 42)),)}
REFLEX = np.array((150, 152, 149), np.float32)


def lagg(s, m, farg=None, hojd=0., matt=None, skugga=.5):
    """Ett påsytt stycke: skugga runt kanten, färg, höjd och matthet."""
    s.C *= 1 - (np.clip(gaussian_filter(m, 5) - m, 0, 1) * skugga)[..., None]; s.H += m * hojd
    if farg is not None: s.C = s.C * (1 - m[..., None]) + np.array(farg, np.float32) * m[..., None]
    if matt is not None: s.M = s.M * (1 - m) + matt * m


def gor(n, v):
    Y.FARG[n] = FARG[n][v]; s = Y.Duk(n); p = s.p; k = p["k"]; X, Z, D = s.faltet(); K = MO.kontur(p); yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); vi = np.radians(p["vinkel"]); dr = np.array([np.cos(vi), -np.sin(vi)]); nn = np.array([np.sin(vi), np.cos(vi)]); axel = np.array([p["bredd"] * .86, -.055 * k])
    langs = (np.abs(X) - axel[0]) * dr[0] + (Z - axel[1]) * dr[1]; tvars = (np.abs(X) - axel[0]) * dr[1] - (Z - axel[1]) * dr[0]; fz = -p["langd"]; u0 = -.075 * k; b = p["bredd"]
    arm = (D < 2) & (np.abs(X) > np.interp(-Z, [.04, .04 + 2 * p["avidd"] + .03, p["langd"]], [b * .84, b, p["fall"] + .006])); bal = (D < 2) & ~arm; rekt = lambda x0, z0, x1, z1, d=0, mj=1.2: s.mask(lambda t: t.rectangle([*s.P(x0, z0, d), *s.P(x1, z1, d)], fill=255), mj)                                    # noqa: E731
    rund = lambda x, z, r, d=0: np.clip((r * SK - np.hypot(xx - s.P(x, z, d)[0], yy - s.P(x, z, d)[1])) * .8, 0, 1)                                           # noqa: E731
    skr = s.brus(9, 11) * s.brus(26, 12); arv = np.exp(-((langs - p["arm"] * .48) / .05) ** 2) * arm
    if n == "Galonjacka":                                                                      # slät belagd väv: fin apelsinhud, mjuka stora skrynklor, blankare
        s.H += s.brus(1.6, 1) * .06 + np.clip(s.brus(16, 2) * s.brus(40, 3), -2, 2) * .7 + arv * np.clip(s.brus(12, 13), -2, 2) * 1.2; s.C *= (1 + .015 * s.brus(1.4, 1) + .03 * s.brus(30, 2))[..., None]; s.M += -.34 + .05 * s.brus(18, 3)
    elif n == "Vinterjacka":
        s.H += s.brus(1.4, 1) * .08 + np.clip(skr, -2, 2) * .5; s.C *= (1 + .016 * s.brus(1.1, 1))[..., None]; s.M -= .14
        t = np.where(arm, langs + .012, np.where(D == 2, Z + 9, -Z)) / .066; q = np.abs(np.sin(np.pi * t)); dun = np.where(D == 2, 0., 1.) * np.clip((-fz + Z - .02) / .03, 0, 1) ** .5 * np.clip((-Z - .085) / .01, 0, 1) ** np.where(arm, 0, 1); s.H += (np.sqrt(q) * 9 - 4.5) * dun
        rynk = gaussian_filter(np.random.default_rng(3).normal(size=(S, S)).astype(np.float32), (8, 2.2)); rynk /= rynk.std(); s.H += np.exp(-(q / .28) ** 2) * rynk * 1.9 * dun; s.C *= (1 - np.exp(-(q / .035) ** 2) * .42 * dun)[..., None]
    elif n == "Skaljacka_barn": s.H += s.brus(.9, 1) * .06 + s.brus(4, 5) * .10 + np.clip(skr, -2, 2) * .9 + arv * np.clip(s.brus(8, 13), -2, 2) * 1.3; s.C *= (1 + .03 * s.brus(.9, 1) + .02 * s.brus(3, 2))[..., None]
    elif n == "Brandrock": s.H += s.brus(.9, 1) * .10 + s.brus(3, 5) * .12 + np.clip(skr, -2, 2) * .6 + arv * np.clip(s.brus(9, 13), -2, 2) * 1.1; rip = ((np.mod(xx, 11) < 1.3) | (np.mod(yy, 11) < 1.3)) * .22; s.H += rip; s.C *= (1 + .03 * s.brus(.9, 1) + .02 * s.brus(5, 2) + rip * .25)[..., None]
    elif n == "Riddarrock":                                                                    # brynja: glänsande trikå med tryckta ringar i förskjutna rader
        a_ = 9.; ry = np.floor(yy / (a_ * .75)); dx_ = np.mod(xx + (ry % 2) * a_ / 2, a_) - a_ / 2; dy_ = np.mod(yy, a_ * .75) - a_ * .32; ring = np.clip(1 - np.abs(np.hypot(dx_, dy_) - a_ * .40) / 1.15, 0, 1); s.H += ring * .9 + np.clip(skr, -2, 2) * .8; s.C *= (.66 + .50 * ring + .03 * s.brus(6, 2))[..., None]; s.M += -.22 * ring
    else:                                                                                      # fleece: korta krusade lockar, noppor där det nöts
        lock = np.clip(s.brus(1.5, 1) * 1.1, -1.6, 2); s.H += lock * .30 + s.brus(.9, 2) * .16; s.C *= (1 + .060 * lock + .03 * s.brus(6, 3))[..., None]; s.M += .1; nop = np.clip(s.brus(2.6, 9) - 2.0, 0, 1); s.H += nop * .8; s.C *= (1 + .16 * nop)[..., None]
    # konstruktionssömmar: ärmhål, axlar, fåll, muddar
    for d in (0, 1):
        for g in (1, -1):
            s.som([(g * b * .86, -.045), (g * b * .845, -.095), (g * b * .90, axel[1] - 2 * p["avidd"] - .012)], d, n == "Skaljacka_barn"); s.som([(g * a[0] * .995, a[1] - .005) for a in K["axel"][:14]], d, False)
            if n in ("Galonjacka", "Skaljacka_barn"): a = axel + dr * (p["arm"] - .022); s.som([(g * a[0], a[1]), (g * (a - nn * 2 * p["mudd"])[0], (a - nn * 2 * p["mudd"])[1])], d, False)
        if n in ("Galonjacka", "Skaljacka_barn"): s.som([(-p["fall"], fz + .020), (0, fz + .015), (p["fall"], fz + .020)], d, False)
    if n in ("Vinterjacka", "Fleecetroja"):
        bm, ab = (.034, .030) if n == "Vinterjacka" else (.030, .032); s.mudd((((langs > p["arm"] - ab) & arm).astype(np.float32), tvars * SK), 3.6); s.mudd(((bal & (Z < fz + bm)).astype(np.float32), X * SK), 3.6)
    if n == "Galonjacka":                                                                      # slå med fyra stora tryckknappar, svetsade fickor med lock, ventilhål på ryggens ok
        lagg(s, rekt(-.004, u0, .034, fz + .008), hojd=2.4); [lagg(s, s.linje([(.030, u0), (.030, fz + .010)], 0, 4), hojd=-1.3, skugga=.2)]
        for z in np.linspace(-.095, fz + .055, 4): lagg(s, rund(.015, z, .0078), (172, 166, 148), 2.6, .5); lagg(s, np.clip(rund(.015, z, .0052) - rund(.015, z, .0038), 0, 1), (120, 116, 104), -1.6, skugga=0)
        for g in (1, -1):
            lagg(s, rekt(g * .105 - .050, -.275, g * .105 + .050, -.375, mj=1.5), hojd=2.0); lagg(s, rekt(g * .105 - .055, -.262, g * .105 + .055, -.300, mj=1.2), hojd=3.0); lagg(s, rund(g * .105, -.290, .0068), (172, 166, 148), 2.2, .5)
        lagg(s, rekt(-.30, -.168, .30, -.172, 1), hojd=-1.2, skugga=.3); m = np.clip(1 - np.abs((Z + .150) / .0105) ** 14, 0, 1) * ((D == 1) & ~arm); m = gaussian_filter(m.astype(np.float32), .7); lagg(s, m, REFLEX * .96, 1.1, .46, .3)
        [lagg(s, rund(.012 * j, -.118, .0026, 1), (28, 28, 30), -2, skugga=.2) for j in (-3, -1, 1, 3)]
    if n == "Vinterjacka":                                                                     # slätt ok i detaljfärg, dragkedja med hakskydd, två sneda fickor, reflexpasspoal
        ok = gaussian_filter(((bal & (Z > -.088 - .0 * X))).astype(np.float32), .8); s.C = s.C * (1 - ok[..., None]) + np.array(s.f[2], np.float32) * (1 + .03 * s.brus(3, 6))[..., None] * ok[..., None]; [s.som([(-b * .84, -.088), (b * .84, -.088)], d) for d in (0, 1)]
        [lagg(s, s.linje([(-b * .84, -.094), (b * .84, -.094)], d, 6), REFLEX, 1.6, .42, .4) for d in (0, 1)]; s.dragkedja(0, u0, fz + .012, br=.0036); s.lopare(0, u0 - p["oppen"] - .002, l=.030)
        for g in (1, -1): q = [(g * .075, -.235), (g * .118, -.315)]; lagg(s, s.linje(q, 0, 16), np.array(s.f[2]), 2.0); lagg(s, s.linje(q, 0, 4), (26, 26, 28), -2.4, skugga=0)
        m = rekt(-.108, -.122, -.060, -.152); lagg(s, m, np.array((176, 166, 138)), 1.6); [lagg(s, rund(-.084 + dx, -.137 + dz, r_), (82, 60, 44), .6, skugga=0) for dx, dz, r_ in ((0, -.002, .0085), (-.007, .006, .0034), (.007, .006, .0034))]; s.som([(-.1065, -.1235), (-.0615, -.1235), (-.0615, -.1505), (-.1065, -.1505), (-.1065, -.1235)], 0, False)          # märke: en björn
    if n == "Skaljacka_barn":
        ok = gaussian_filter((((D < 2) & (Z > -.128)) & ~arm | (arm & (tvars > -p["avidd"] * .55) & (langs < p["arm"] * .55))).astype(np.float32), .8); s.C = s.C * (1 - ok[..., None]) + np.array(s.f[2], np.float32) * (1 + .03 * s.brus(3, 6))[..., None] * ok[..., None]; [s.som([(-b * .86, -.128), (b * .86, -.128)], d) for d in (0, 1)]
        lagg(s, rekt(-.020, u0, .020, fz + .006), np.array(s.f[0]) * .94, 2.2); s.som([(.018, u0), (.018, fz + .008)], 0, False), s.som([(-.018, u0), (-.018, fz + .008)], 0, False); [lagg(s, rund(0, z, .0062), (66, 66, 68), 2.0, .45) for z in np.linspace(-.100, fz + .03, 5)]
        for g in (1, -1):
            s.dragkedja(g * .088, -.255, -.350, br=.0030); m = gaussian_filter((np.clip(1 - np.abs((langs - p["arm"] * .66) / .0095) ** 12, 0, 1) * arm).astype(np.float32), .7)
        lagg(s, m, REFLEX, 1.2, .42, .3); lagg(s, rekt(-.035, fz + .055, .035, fz + .036, 1), REFLEX, 1.2, .42)
    if n == "Fleecetroja":                                                                     # dragkedja i kontrast, bröstficka i slätt tyg, flatlocksömmar
        s.dragkedja(0, u0, fz + .030, br=.0034); s.lopare(0, u0 - p["oppen"] - .002, l=.026); lagg(s, rekt(-.112, -.135, -.050, -.200), np.array(s.f[2]), 1.4, .7); s.som([(-.110, -.137), (-.052, -.137), (-.052, -.198), (-.110, -.198), (-.110, -.137)], 0, False); s.dragkedja(-.081, -.146, -.150, br=.0030) if False else lagg(s, rekt(-.108, -.1445, -.054, -.1485), (30, 30, 32), -1.4, skugga=.2)
    if n == "Brandrock":                                                                       # slå med kardborre, tre reflexband gult-silver-gult, två lådfickor med lock, märke på bröstet
        GUL = np.array((172, 158, 62), np.float32); lagg(s, rekt(-.026, u0, .026, fz + .004), hojd=2.4); s.som([(.023, u0), (.023, fz + .006)], 0), s.som([(-.023, u0), (-.023, fz + .006)], 0)
        def band(m, t_):                                                                           # m = var, t_ = avstånd från bandets mitt i meter
            for lo, hi, f_ in ((-.021, -.0075, GUL), (.0075, .021, GUL), (-.0075, .0075, REFLEX)): q = gaussian_filter((m & (t_ > lo) & (t_ <= hi)).astype(np.float32), .7); lagg(s, q, f_, 1.2, .46, .25)
        band(bal, Z + .175), band(bal, Z - fz - .050), band(arm, langs - p["arm"] + .062)
        for d in (0, 1): [s.som([(-b, z_ + e_), (b, z_ + e_)], d, False) for z_ in (-.175, fz + .050) for e_ in (.0195, -.0195)]
        for g in (1, -1): lagg(s, rekt(g * .092 - .040, -.255, g * .092 + .040, -.345, mj=1.5), hojd=2.2); lagg(s, rekt(g * .092 - .044, -.243, g * .092 + .044, -.275, mj=1.2), hojd=3.0); s.som([(g * .092 - .041, -.2725), (g * .092 + .041, -.2725)], 0, False)
        lagg(s, rund(-.088, -.115, .0195), (128, 42, 38), 1.8, .6), lagg(s, np.clip(rund(-.088, -.115, .0180) - rund(-.088, -.115, .0160), 0, 1), GUL, .6, skugga=0), lagg(s, s.mask(lambda t: t.polygon([s.P(-.088 + a, -.115 + c) for a, c in ((0, .013), (.005, .004), (.008, -.002), (.006, -.009), (0, -.012), (-.006, -.009), (-.008, -.001), (-.003, .003))], fill=255), .8), GUL, .8, skugga=0)
    if n == "Riddarrock":                                                                      # vapenrock i rött ylle med guldband, stjärna och brunt bälte
        GULD = np.array((166, 132, 66), np.float32); ROCK = np.array(s.f[2], np.float32) * (1 + .05 * s.brus(1.1, 21) + .022 * s.brus(14, 22))[..., None]
        for d in (0, 1):
            m = gaussian_filter((rekt(-.120, .05, .120, fz + .018, d, .1) > .5).astype(np.float32) * bal, .9); s.C *= 1 - (np.clip(gaussian_filter(m, 6) - m, 0, 1) * .6)[..., None]; s.C = s.C * (1 - m[..., None]) + ROCK * m[..., None]; s.H = s.H * (1 - m * .75) + m * (3.2 + .10 * s.brus(1.1, 21)); s.M = s.M * (1 - m) + .88 * m
            for q in ([(-.112, -.02), (-.112, fz + .026), (.112, fz + .026), (.112, -.02)],): lagg(s, s.linje(q, d, 15), GULD, 1.0, .6, .25)
            lagg(s, rekt(-b * 1.02, -.287, b * 1.02, -.313, d), np.array((74, 52, 36)), 2.4, .55); [s.som([(-b, z_), (b, z_)], d, False) for z_ in (-.2905, -.3095)]
        pk = [(.050 * (1 if i % 2 == 0 else .42) * np.sin(i * np.pi / 5), -.185 + .050 * (1 if i % 2 == 0 else .42) * np.cos(i * np.pi / 5)) for i in range(10)]; st = s.mask(lambda t: t.polygon([s.P(*q) for q in pk], fill=255), 1.); lagg(s, st, GULD, 1.6, .6, .4)
        sp = np.clip(rekt(-.022, -.280, .022, -.320) - rekt(-.014, -.287, .014, -.313), 0, 1); lagg(s, sp, (150, 142, 112), 2.2, .4)
    if p["luva"]:                                                                              # luvans sömmar och resårkant
        h, m_ = p["luva"], .17 * k; s.som([(m_, .008), (m_, h)], 2); s.som([(.014, 0), (.014, h)], 2, False), s.som([(.34 * k - .014, 0), (.34 * k - .014, h)], 2, False)
    # namnlapp i nacken, på insidan syns den inte; på utsidan hanken
    # bruk: blekt på axlar, smutsigare muddar, armbågar, fickor och fåll; en torkad lerstänkt fläck nertill, aldrig trasigt
    blek = np.clip(1 - np.abs(Z) / .16, 0, 1) * (D < 2) * .07; smuts = np.clip((langs - p["arm"] + .06) / .06, 0, 1) * arm * .17 + np.clip((fz + .06 - Z) / .06, 0, 1) * bal * .12; s.C = s.C * (1 + blek - smuts + .035 * s.brus(60, 31) + .02 * s.brus(22, 32))[..., None]
    fl = np.clip(s.brus(30, 33) - 1.5, 0, 1) * .15 * (D < 2); stank = np.clip(s.brus(3.2, 41) + .6 * s.brus(40, 42) - 3.0 + 1.1 * np.clip((fz + .14 - Z) / .14, 0, 1), 0, 1) * (D < 2) * .30; s.C = s.C * (1 - fl - stank)[..., None] + np.array((98, 84, 66), np.float32) * (fl * .6 + stank)[..., None]; s.M = s.M + .04 * s.brus(40, 34) + stank * .2
    s.C *= (1 + np.clip((s.H - gaussian_filter(s.H, 3)) * .05, -.18, .12))[..., None]; return s


if __name__ == "__main__":
    M = Path(sys.argv[1])
    for n in sys.argv[2:] or FARG:
        for v in range(len(FARG[n])):
            s = gor(n, v); e = n + ("2" if v else ""); Image.fromarray(s.C.clip(6, 214).astype("uint8")).save(M / f"{e}_farg.png"); Image.fromarray((s.M.clip(.3, .98) * 255).astype("uint8")).save(M / f"{e}_matt.png")
            if not v: Image.fromarray((s.H * 900 + 32768).clip(0, 65535).astype("uint16")).save(M / f"{n}_hojd.png")
        print(n, "höjd", float(s.H.min()), float(s.H.max()), flush=True)
