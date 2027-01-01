r"""Fästpunkterna (socket_*) i en modellfil (.xob) med läge och vridning, utan Workbench: ben(xob) -> {namn med små bokstäver: (läge, 3x3)}.

Spelet sätter element, dörrar och fönster på dem (Hierarchy PivotID). Utan dem hamnar sådana delar i husets nollpunkt i en mätning,
och det var därför skolans möbelkontroll aldrig såg elementen (ärende 53, 2027-01-01).
HEAD: strängar, tal, sedan en post på 36 byte per ben: namnets nummer i32, läge 3f, kvaternion x y z w 4f, nästa syskon i16, första barnet i16. Roten först."""
import re, struct, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "feedback")]
import spelfil as S  # noqa: E402


@lru_cache(None)
def ben(xob):
    b = S.las(xob) or b""; i = b.find(b"HEAD")
    if i < 0: return {}
    H = b[i + 8:i + 8 + struct.unpack(">I", b[i + 4:i + 8])[0]]; rot_ = re.search(rb"(....)" + re.escape(struct.pack("<7f", 0, 0, 0, 0, 0, 0, 1)) + rb"\xff\xff..", H, re.S)
    if not rot_ or b"socket" not in H.lower(): return {}
    poster, q, n0 = [], rot_.start(), struct.unpack("<i", rot_[1])[0]
    while q + 36 <= len(H):
        r = struct.unpack_from("<i7f2h", H, q)
        if not abs(sum(v * v for v in r[4:8]) - 1) < .01 or not n0 <= r[0] < n0 + 4000: break
        poster.append(r); q += 36
    namn = [m.decode("latin1") for m in re.findall(rb"([^\x00]+)\x00", H[:rot_.start()])]; r0 = namn.index("Scene_Root") if "Scene_Root" in namn else None
    if r0 is None: return {}
    ut = {}
    for r in poster[1:]:
        x, y, z, w = r[4:8]; R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        ut[namn[r0 + r[0] - n0].lower()] = (np.array(r[1:4]), R)
    return ut
