"""Parallel ranged downloads of JWST products from the public AWS mirror (stpubdata).
usage: s3get.py DESTDIR FILE...   (product file names like jw04711002001_04101_00001-seg001_nrs1_x1dints.fits)"""
import os, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
CHUNK = 8 * 2**20
def url(name):
    prog = name[2:7]; vis = name[:13]
    return f"https://stpubdata.s3.amazonaws.com/jwst/public/jw{prog}/{vis}/{name}"
def size(u):
    r = urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=60)
    return int(r.headers["Content-Length"])
def part(u, fn, a, b):
    for k in range(6):
        try:
            req = urllib.request.Request(u, headers={"Range": f"bytes={a}-{b}"})
            data = urllib.request.urlopen(req, timeout=120).read()
            if len(data) != b - a + 1:
                raise IOError("short read")
            with open(fn, "r+b") as f:
                f.seek(a); f.write(data)
            return len(data)
        except Exception as e:
            time.sleep(5 * (k + 1))
    raise RuntimeError(f"failed {fn} {a}-{b}")
def get(dest, names, workers=12):
    os.makedirs(dest, exist_ok=True)
    jobs = []
    for n in names:
        u = url(n); fn = os.path.join(dest, n); tmp = fn + ".part"
        if os.path.exists(fn):
            continue
        s = size(u)
        with open(tmp, "wb") as f:
            f.truncate(s)
        jobs.append((n, u, tmp, fn, s))
    with ThreadPoolExecutor(workers) as ex:
        futs = {}
        for n, u, tmp, fn, s in jobs:
            futs[n] = [ex.submit(part, u, tmp, a, min(a + CHUNK, s) - 1) for a in range(0, s, CHUNK)]
        for n, u, tmp, fn, s in jobs:
            got = sum(f.result() for f in futs[n])
            assert got == s, (n, got, s)
            os.rename(tmp, fn)
            print("ok", n, s, flush=True)
if __name__ == "__main__":
    get(sys.argv[1], sys.argv[2:], int(os.environ.get("S3_WORKERS", "12")))
