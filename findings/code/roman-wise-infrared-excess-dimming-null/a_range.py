"""Read a rectangular row range of the 'data' and 'dq' arrays of a Roman L2 _cal.asdf directly from the public bucket with
HTTP range requests (about 10 MB instead of 207 MB). Handles uncompressed blocks and lz4 blocks (ASDF lz4 layout: a
sequence of chunks, each a 4-byte big-endian length followed by an lz4 block with a 4-byte little-endian uncompressed
size; chunk headers are walked with small range requests and only the chunks holding the wanted rows are fetched). The block order is taken from the YAML tree ('source: N'), block
offsets from the ASDF block index at the end of the file."""
import re, struct, numpy as np, requests
B = "https://stpubdata.s3.amazonaws.com/"; S = requests.Session(); UA = {"User-Agent": "dyson-ir-check/1.0"}
def rget(key, a, b):
    for att in range(4):
        try:
            r = S.get(B + key, headers=dict(UA, Range="bytes=%d-%d" % (a, b)), timeout=120)
            if r.status_code in (200, 206): return r.content
        except Exception: pass
    raise IOError("range request failed " + key)
def rows(key, size, y0, y1, names=("data", "dq")):
    """returns dict name -> array[y0:y1, :]"""
    head = rget(key, 0, 400000); end = head.find(b"\n...\n")
    while end < 0 and len(head) < 8000000: head += rget(key, len(head), len(head) + 2000000); end = head.find(b"\n...\n")
    tree = head[:end].decode("utf-8", "replace"); tail = rget(key, size - 4096, size - 1); i = tail.find(b"#ASDF BLOCK INDEX")
    if i < 0: raise IOError("no block index")
    offs = [int(x) for x in re.findall(r"^- (\d+)", tail[i:].decode(), flags=re.M)]; out = {}
    for nm in names:
        m = re.search(r"\n  %s: !core/ndarray-[\d.]+\n((?:    .*\n)+)" % nm, tree)
        if not m: m = re.search(r"\n  %s: !core/ndarray-[\d.]+ \{([^}]*)\}" % nm, tree)
        if not m: raise IOError("array %s not found in tree" % nm)
        blk = m.group(1); src = int(re.search(r"source: (\d+)", blk).group(1)); dt = re.search(r"datatype: (\w+)", blk).group(1); bo = re.search(r"byteorder: (\w+)", blk).group(1)
        shp = [int(x) for x in re.search(r"shape: \[([^\]]*)\]", blk).group(1).split(",")]
        h = rget(key, offs[src], offs[src] + 63)
        if h[:4] != b"\xd3BLK": raise IOError("bad block magic")
        hs = struct.unpack(">H", h[4:6])[0]; flags, comp, alloc, used, dsize = struct.unpack(">I4sQQQ", h[6:38])
        d0 = offs[src] + 6 + hs; dtp = np.dtype(dt).newbyteorder("<" if bo == "little" else ">"); rowb = shp[1] * dtp.itemsize
        a, b = max(y0, 0), min(y1, shp[0]); want0, want1 = a * rowb, b * rowb
        if comp == b"\0\0\0\0": raw = rget(key, d0 + want0, d0 + want1 - 1)
        elif comp == b"lz4\0":
            import lz4.block
            pos = d0; upos = 0; buf = b""; first = None
            while pos < d0 + used and upos < want1:
                hh = rget(key, pos, pos + 7); clen = struct.unpack(">I", hh[:4])[0]; ulen = struct.unpack("<I", hh[4:8])[0]
                if upos + ulen > want0:
                    ch = rget(key, pos + 4, pos + 4 + clen - 1); buf += lz4.block.decompress(ch)
                    if first is None: first = upos
                pos += 4 + clen; upos += ulen
            raw = buf[want0 - first:want1 - first]
        else: raise IOError("unsupported compression %r" % comp)
        out[nm] = (np.frombuffer(raw, dtp).reshape(b - a, shp[1]), a, shp)
    return out
