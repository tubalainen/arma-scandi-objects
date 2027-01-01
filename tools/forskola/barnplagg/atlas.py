r"""python tools\forskola\barnplagg\atlas.py <mapp> [drakt]    packar barnplaggen (fyra modeller, två färger) i SO_Fsk_Barnplagg_{BCR,NMO}.tif, eller utklädningshörnans dräkter i SO_Fsk_Utkladplagg_*, och näten i plagg.npz"""
import importlib.util as U_, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
M, H = Path(sys.argv[1]), Path(__file__).resolve().parent; UT = H.parents[2] / "mod/SkandinaviskaObjekt/Assets/Props/Nordic/Forskola/Data"; DRAKT = sys.argv[2:3] == ["drakt"]; S, N_, KARTA = (1024, ("Brandrock", "Riddarrock"), "Utkladplagg") if DRAKT else (2048, ("Galonjacka", "Vinterjacka", "Skaljacka_barn", "Fleecetroja"), "Barnplagg")
_s = U_.spec_from_file_location("barnyta", H / "yta.py"); _y = U_.module_from_spec(_s); _s.loader.exec_module(_y); FARG = _y.FARG
C, N, MA, AO = np.zeros((S, S, 3), np.float32) + 60, np.zeros((S, S, 2), np.float32) + .5, np.zeros((S, S), np.float32) + 210, np.ones((S, S), np.float32); RUTA, FODER = {}, {}; br = np.random.default_rng(5)


def lagg(n, v, box, x, y, k):
    x0, y0, x1, y1 = box; w, h = round((x1 - x0) * k), round((y1 - y0) * k); assert x + w <= S and y + h <= S, (n, x + w, y + h); d = np.load(M / f"{n}_bak.npz"); sk = lambda a: np.stack([np.asarray(Image.fromarray(a[..., j].astype("f4")).resize((w, h), Image.LANCZOS, box=box)) for j in range(a.shape[2])], -1)          # noqa: E731
    c = np.asarray(Image.open(M / f"{n}{v}_farg.png").convert("RGB"), np.float32); r = np.asarray(Image.open(M / f"{n}{v}_matt.png").convert("L"), np.float32); ao = gaussian_filter(np.where(d["t"], d["ao"], 1).astype("f4"), 1.2); c = c * (.80 + .20 * np.clip(ao * 1.15, 0, 1))[..., None]; q = (slice(y, y + h), slice(x, x + w)); C[q], MA[q], N[q], AO[q] = sk(c), sk(r[..., None])[..., 0], sk(d["n"]), sk(ao[..., None])[..., 0]; RUTA.setdefault(n + v, []).append((box, x, y, k))


i = j = 0
if DRAKT:                                                                                    # utklädningshörnans två dräkter: egen karta, 1024
    for n in N_:
        for b in ((20, 50, 1004, 725), (1044, 50, 2028, 725)): lagg(n, "", b, i % 2 * 512, i // 2 * 350, .51); i += 1
        lagg(n, "", (50, 1910, 510, 2044), j * 320, 706, .61); j += 1
for v in () if DRAKT else ("", "2"):
    for n in N_:
        for b in ((20, 50, 1004, 725), (1044, 50, 2028, 725)): lagg(n, v, b, i % 4 * 512, i // 4 * 350, .51); i += 1
        lagg(n, v, (50, 1626, 560, 2044) if n != "Fleecetroja" else (50, 1910, 510, 2044), j % 6 * 320, 1400 + j // 6 * 262, .61); j += 1
for k, (n, c) in enumerate([(n + v, FARG[n][i][0]) for i, v in enumerate(("",) if DRAKT else ("", "2")) for n in N_]):          # insidan: samma tyg, mörkare. Ett avvikande foder lyste igenom i täta veck
    x, y = 4 + k * 150, 800 if DRAKT else 1914; yy, xx = np.mgrid[0:130, 0:146]; q = gaussian_filter(br.normal(size=(130, 146)), .8); C[y:y + 130, x:x + 146] = (np.array(c, float) * .8)[None, None] * (1 + .05 * q / q.std() + .05 * np.sin((xx + yy) * 1.4))[..., None]; FODER[n] = (x, y)
C = 255 * (C.clip(0, 255) / 255) ** .84          # facken är skuggiga: ljusare mellantoner, samma kulör
z = np.sqrt(np.clip(1 - ((N * 2 - 1) ** 2).sum(-1), 0, 1)); ao8 = ((.42 + .58 * AO.clip(0, 1)) * 255).astype("uint8"); n8 = (N.clip(0, 1) * 255 + .5).astype("uint8")
for a, b in (("BCR", np.dstack([C.clip(4, 214).astype("uint8"), MA.clip(90, 250).astype("uint8")])), ("NMO", np.dstack([n8, np.zeros((S, S), "uint8"), ao8]))): Image.fromarray(b, "RGBA").save(UT / f"SO_Fsk_{KARTA}_{a}.tif", compression="tiff_lzw")
Image.fromarray(C.clip(4, 214).astype("uint8")).save(M / f"atlas{'_drakt' if DRAKT else ''}.png"); ut = {k: q for k, q in np.load(H / "plagg.npz").items() if k.split("|")[0].rstrip("2") not in N_} if (H / "plagg.npz").exists() else {}
for n in N_:
    d = np.load(M / f"{n}_nat.npz")
    for v in ("",) if DRAKT else ("", "2"):
        for l in range(3):
            U = d[f"U{l}"]; P = d[f"P{l}"]; X, Y = U[..., 0] * 2048, (1 - U[..., 1]) * 2048; W = np.zeros_like(U); klart = U[:, 0, 0] < 0; fx, fy = X.mean(1), Y.mean(1); x, y = FODER[n + v]; W[klart, :, 0] = (x + 73 + (P[klart, :, 0] * 180).clip(-70, 70)) / S; W[klart, :, 1] = 1 - (y + 65 + ((P[klart, :, 2] + .2) * 200).clip(-62, 62)) / S
            for t in np.nonzero(~klart)[0]: R = RUTA[n + v]; ut_ = [max(b[0] - fx[t], fx[t] - b[2], b[1] - fy[t], fy[t] - b[3]) for b, *_ in R]; b, x, y, k = R[int(np.argmin(ut_))]; assert min(ut_) < 30, (n, l, fx[t], fy[t]); W[t, :, 0] = (x + (X[t].clip(b[0], b[2]) - b[0]) * k) / S; W[t, :, 1] = 1 - (y + (Y[t].clip(b[1], b[3]) - b[1]) * k) / S
            ut[f"{n + v}|P{l}"], ut[f"{n + v}|U{l}"], ut[f"{n + v}|N{l}"] = P.astype("f4"), W.astype("f4"), d[f"N{l}"].astype("f2")
        ut[f"{n + v}|hank"] = d["hank"]
np.savez_compressed(H / "plagg.npz", **ut); print("PACKAT", {k: v.shape for k, v in ut.items() if k.endswith("P0")})
