"""Decode an Enfusion .edds (DX10 header + COPY/LZ4 mip table) to PNG via Pillow. Largest mip only."""
import struct, sys, io
from PIL import Image

def lz4_block(src, dst, dict_):
    # plain LZ4 block decompress with optional preceding dictionary
    out = bytearray(dict_); i = 0; n = len(src)
    while i < n:
        tok = src[i]; i += 1
        lit = tok >> 4
        if lit == 15:
            while True:
                b = src[i]; i += 1; lit += b
                if b != 255: break
        out += src[i:i+lit]; i += lit
        if i >= n: break
        off = src[i] | (src[i+1] << 8); i += 2
        ml = tok & 15
        if ml == 15:
            while True:
                b = src[i]; i += 1; ml += b
                if b != 255: break
        ml += 4
        s = len(out) - off
        for k in range(ml): out.append(out[s+k])
    return bytes(out[len(dict_):])

def decode(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'DDS '
    h, w = struct.unpack_from('<II', d, 12)
    mips = struct.unpack_from('<I', d, 28)[0] or 1
    hdr_end = 4 + 124 + (20 if d[84:88] == b'DX10' else 0)
    p = hdr_end; table = []
    for _ in range(mips):
        tag = d[p:p+4]; sz = struct.unpack_from('<I', d, p+4)[0]; p += 8
        table.append((tag, sz))
    blobs = []
    for tag, sz in table:
        blobs.append((tag, d[p:p+sz])); p += sz
    tag, blob = blobs[-1]   # largest mip last
    if tag == b'LZ4 ':
        usize = struct.unpack_from('<I', blob, 0)[0]; q = 4; out = b''
        while len(out) < usize:
            hdr = struct.unpack_from('<I', blob, q)[0]; q += 4
            cs = hdr & 0xFFFFFF; last = hdr >> 31
            out += lz4_block(blob[q:q+cs], None, out[-65536:]); q += cs
            if last: break
        blob = out
    dds = bytearray(d[:hdr_end]); struct.pack_into('<I', dds, 28, 1)
    return Image.open(io.BytesIO(bytes(dds) + blob)), (w, h)

if __name__ == '__main__':
    im, size = decode(sys.argv[1]); print(sys.argv[1].split('/')[-1], size, im.mode)
    im.save(sys.argv[2])
