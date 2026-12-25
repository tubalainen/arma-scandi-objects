"""Trianglar, material och LOD-nivåer direkt ur en modellfil (.xob), utan Workbench.

HEAD-blocket har en post per LOD (inleds med "LZO4") och i den en post per delmodell:
18 nollbyte, u16 trianglar, u16 hörn, u16 hörn efter UV-delning, u32, 0xFFFF, u16 delnummer.
"""
from __future__ import annotations

import re
import struct

DEL = re.compile(rb"\x00{16}(..)(..)(..)....\xff\xff(..)", re.S)


def lods(b: bytes):
    """-> [(trianglar, hörn, delmodeller)] med LOD0 först"""
    i = b.find(b"HEAD")
    if i < 0:
        return []
    n = struct.unpack(">I", b[i + 4:i + 8])[0]
    ut = []
    for s in b[i + 8:i + 8 + n].split(b"LZO4")[1:]:
        d = [struct.unpack("<4H", b"".join(m.groups())) for m in DEL.finditer(s)]
        ut.append((sum(x[0] for x in d), sum(x[2] for x in d), len(d)))
    return ut
