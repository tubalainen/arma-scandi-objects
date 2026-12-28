"""Körs inifrån lom_pose.py: gör grundansiktet till en egen, gammal och mager man, och ställer huvudet."""
urval = (V[:, 2] > 1.36) & (abs(V[:, 0]) < .13)
nr = -np.ones(len(V), int)
nr[urval] = np.arange(urval.sum())
h = objekt("huvud", V[urval], [tuple(nr[list(f)]) for f in F if urval[list(f)].all()])
s = h.modifiers.new("s", "SUBSURF")
s.levels = 2
m = h.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
P = np.array([v.co for v in m.vertices])
HF = np.array([tuple(p.vertices) for p in m.polygons])


def g(p, r, spegel=True):
    """Mjuk vikt kring p, på båda sidor av ansiktet."""
    r = np.broadcast_to(r, 3)
    q = P.copy()
    if spegel:
        q[:, 0] = abs(q[:, 0])
    return np.exp(-(((q - p) / r) ** 2).sum(1))[:, None]


def fara(punkter, djup, bredd, spegel=True):
    """Fåra längs en linje i ansiktet, med en liten valk bredvid."""
    q = P.copy()
    if spegel:
        q[:, 0] = abs(q[:, 0])
    d = np.full(len(P), 9.)
    a = np.zeros(len(P))
    n = len(punkter) - 1
    for i in range(n):
        p0, p1 = np.array(punkter[i]), np.array(punkter[i + 1])
        u = np.clip(((q - p0) @ (p1 - p0)) / ((p1 - p0) @ (p1 - p0)), 0, 1)
        e = np.linalg.norm(q - (p0 + u[:, None] * (p1 - p0)), axis=1)
        a = np.where(e < d, (i + u) / n, a)
        d = np.minimum(d, e)
    ton = np.sin(np.pi * np.clip(a * .84 + .08, 0, 1)) ** .6
    k = (-np.exp(-(d / bredd) ** 2) + .45 * np.exp(-((d - 2.1 * bredd) / (1.1 * bredd)) ** 2)) * ton
    P[:] += nor * (k * djup)[:, None]


fram_ = np.clip((-.02 - P[:, 1]) / .05, 0, 1)[:, None]                  # bara ansiktssidan
P += g((.033, -.137, 1.583), (.020, .02, .0055)) * (0, -.0015, -.0042)     # tunga ögonlock
# smalare och längre skalle
P[:, 0] *= 1 - .07 * np.exp(-((P[:, 2] - 1.53) / .06) ** 2)
P -= g((.062, -.085, 1.522), (.026, .04, .026)) * fram_ * (.011, 0, 0) * np.sign(P[:, :1]) * (1, 1, 1)      # insjunkna kinder
P += g((.058, -.105, 1.556), (.018, .03, .011)) * fram_ * np.c_[np.sign(P[:, 0]) * .005, -.004 + 0 * P[:, 0], .001 + 0 * P[:, 0]]  # kindben
P -= g((.058, -.02, 1.605), (.03, .05, .03)) * np.c_[np.sign(P[:, 0]) * .005, 0 * P[:, 0], 0 * P[:, 0]]      # tinningar
P += g((0, -.158, 1.548), (.015, .035, .020)) * (0, -.012, -.007)          # större näsa, lite nedåt
P += g((0, -.147, 1.572), (.010, .03, .010)) * (0, -.007, .001)            # knöl på näsryggen
P += g((.014, -.145, 1.541), (.008, .02, .009)) * np.c_[np.sign(P[:, 0]) * .003, 0 * P[:, 0], 0 * P[:, 0]]   # näsvingar
P += g((.031, -.136, 1.594), (.022, .02, .009)) * (0, -.0075, -.003)       # buskiga ögonbryn
P += g((0, -.145, 1.466), (.020, .03, .013)) * (0, -.008, -.003)           # hakan fram
P += g((0, -.152, 1.507), (.030, .02, .009)) * (0, .0055, 0)               # tunna, indragna läppar
P += g((.082, -.04, 1.585), (.02, .04, .06)) * np.c_[np.sign(P[:, 0]) * .005, 0 * P[:, 0], .003 + 0 * P[:, 0]]  # stora öron
P += g((.082, -.04, 1.535), (.02, .04, .016)) * (0, 0, -.007)
_n = bpy.data.meshes.new("n2")
_n.from_pydata(P.tolist(), [], HF.tolist())
nor = np.array([v.normal for v in _n.vertices])
fara([(.019, -.146, 1.549), (.030, -.141, 1.532), (.038, -.130, 1.512), (.040, -.122, 1.492)], .0050, .0030)     # näsa till mun
fara([(.033, -.128, 1.500), (.036, -.122, 1.484), (.034, -.120, 1.468)], .0032, .0026)                              # mungipa ned
fara([(.018, -.137, 1.559), (.034, -.134, 1.553), (.048, -.120, 1.558)], .0032, .0024)                              # påsar under ögonen
fara([(.049, -.115, 1.573), (.062, -.097, 1.580)], .0022, .0018)
fara([(.049, -.115, 1.570), (.063, -.095, 1.568)], .0022, .0018)
fara([(.048, -.116, 1.566), (.061, -.097, 1.556)], .0022, .0018)
fara([(.006, -.147, 1.585), (.0075, -.146, 1.602)], .0032, .0022)                                                     # mellan brynen
for z, y in ((1.614, -.141), (1.625, -.138), (1.636, -.134)):
    fara([(0, y, z), (.025, y + .004, z + .003), (.048, y + .020, z - .002)], .0022, .0022)                          # pannan
fara([(.052, -.105, 1.535), (.054, -.098, 1.512), (.050, -.095, 1.492)], .0028, .0028)                              # kindfåra
for x, y in ((.016, -.094), (.026, -.080)):
    fara([(x, y - .012, 1.452), (x + .006, y + .004, 1.415), (x + .012, y + .014, 1.385)], -.0042, .0045)             # senor på halsen
_b = [[] for _ in P]
for f in HF:
    for i in range(len(f)):
        _b[f[i]].append(f[i - 1])
        _b[f[i - 1]].append(f[i])
_b = np.array([(x * 4)[:8] if x else [i] * 8 for i, x in enumerate(_b)])
mun = np.exp(-(((P - (0, -.145, 1.507)) / (.036, .04, .011)) ** 2).sum(1))[:, None]
for _ in range(14):                                                        # jämna ut läpparna
    P += (P[_b].mean(1) - P) * mun * .7
kd = KDTree(len(V))
for i, p in enumerate(V):
    kd.insert(p, i)
kd.balance()
VW = []
for p in P:
    n = kd.find_n(p, 4)
    k = np.array([1 / (d + 1e-5) ** 2 for _, _, d in n])
    VW.append((W[[i for _, i, _ in n]] * k[:, None]).sum(0) / k.sum())
VW = np.array(VW)                                                          # ansiktet är stelt: annars taggar sig läpparna
_k = np.clip((P[:, 2] - 1.435) / .035, 0, 1)[:, None]
VW = VW * (1 - _k) + _k * np.eye(len(NAMN))[NAMN.index("huvud")]
ut = {"v": stall(P, VW), "f": HF, "kropp_v": VP, "kropp_f": np.array([f if len(f) == 4 else f + (-1,) for f in F]), "vikt": W, "namn": NAMN,
      "led": np.array(list(LED.values())), "lednamn": list(LED), "hr": np.array(R["huvud"]), "ht": np.array(T["huvud"]),
      "fr": np.array([np.array(R["fotV"]), np.array(R["fotH"])]), "ft": np.array([np.array(T["fotV"]), np.array(T["fotH"])])}
for i, (p, f) in enumerate(zip(OP, OF)):
    ut[f"oga{i}_v"], ut[f"oga{i}_f"] = p, np.array([x if len(x) == 4 else x + (-1,) for x in f])
spara(ut)
