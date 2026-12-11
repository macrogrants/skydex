#!/usr/bin/env python
"""Step 6: own forced photometry on L2 calibrated pixels for one detector strip (date B).

The cal images store the science array as incompressible lz4 blocks of 4 MiB (~256.5 detector rows each).
For one detector and one block index k, the block is fetched from each of the 648 date-B exposures with
HTTP range requests (about 4.2 MB per exposure; nothing else of the 207 MB file is read) and, on the fly,
  * every reference star whose aperture stays inside the strip in all exposures gets fixed-position aperture
    sums (r = 1.5 and 2.5 px, soft edge) at the position predicted from the exposure's affine transform,
    with the sky taken as the median in a 5-7.5 px ring;
  * the stars listed in --targets also get their 15x15 px stamps saved (for variability localisation).
Positions come from the reference list + per-exposure affine fit only; no catalogue flux is used.

  06_pixphot.py --det wfi05 --chunk 7 --targets work/lmcvar/pix/targets.csv [--threads 4] [--step 1]
Output: work/lmcvar/pix/{det}_c{chunk}.npz
"""
import os, sys, re, argparse, struct, time
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V
sys.path.insert(0, os.path.join(V.ROOT, "code", "lmc"))
import common as LC, calcut as CC       # earlier agent's remote-I/O helpers (range requests, ASDF block reader)

PIX = os.path.join(V.W, "pix"); CH = 4 * 1024 * 1024; ROWB = V.NPIX * 4
H = 7                                    # stamp half-size
yy, xx = np.mgrid[-H:H + 1, -H:H + 1]


def fetch_rows(det, exp, k):
    """Rows fully contained in lz4 block k of the science array.  Returns (row0, array (nrow, 4088))."""
    key = LC.cal_key(exp, det)
    head = LC.http_range(key, 0, 120000); i = head.find(b"\xd3BLK")
    tail = LC.http_range(key, suffix=4096)
    j = tail.find(b"#ASDF BLOCK INDEX"); offs = [int(v) for v in re.findall(rb"\n- (\d+)", tail[j:])]
    if i < 0: head = LC.http_range(key, 0, offs[0] + 3); i = offs[0]
    yaml = head[:i].decode("utf8", "replace")
    m = re.search(r"\n  data: !core/ndarray-[\d.]+\s*\n?\s*\{?([^\n]*(?:\n    [^\n]*){0,6})", yaml)
    src = int(re.search(r"source: (\d+)", m.group(1)).group(1))
    start, comp, used, datasz = CC._block_header(key, offs[src])
    raw = CC._read_chunks(key, start, used, datasz, k, k)
    r0 = -(-(k * CH) // ROWB); r1 = min(((k + 1) * CH) // ROWB, V.NPIX)
    arr = np.frombuffer(raw, "<f4", count=(r1 - r0) * V.NPIX, offset=r0 * ROWB - k * CH).reshape(r1 - r0, V.NPIX)
    return r0, arr


def phot(arr, r0, X, Y):
    """Aperture sums at (X, Y) (detector pixels, 0-indexed centres).  Returns a15, a25, sky, stamps, (ix, iy)."""
    ix = np.rint(X).astype(int); iy = np.rint(Y).astype(int)
    st = arr[(iy - r0)[:, None, None] + yy[None], ix[:, None, None] + xx[None]]          # (n, 15, 15)
    d = np.hypot(xx[None] - (X - ix)[:, None, None], yy[None] - (Y - iy)[:, None, None])
    ring = (d >= 5.0) & (d < 7.5)
    sky = np.nanmedian(np.where(ring, st, np.nan), axis=(1, 2))
    out = []
    for rad in (1.5, 2.5):
        w = np.clip(rad + 0.5 - d, 0, 1)
        out.append(((st - sky[:, None, None]) * w).sum((1, 2)))
    return out[0], out[1], sky, st


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--det", required=True); ap.add_argument("--chunk", type=int, required=True)
    ap.add_argument("--targets", default=""); ap.add_argument("--threads", type=int, default=4); ap.add_argument("--step", type=int, default=1)
    a = ap.parse_args()
    os.makedirs(PIX, exist_ok=True)
    out = os.path.join(PIX, f"{a.det}_c{a.chunk}.npz")
    if os.path.exists(out): print("exists", out); sys.exit()
    p = os.path.join(V.LC, f"{a.det}_d1_")
    ref = pd.read_parquet(p + "ref.parquet"); inf = pd.read_csv(p + "exposures.csv")
    r0 = -(-(a.chunk * CH) // ROWB); r1 = min(((a.chunk + 1) * CH) // ROWB, V.NPIX)
    X, Y = V.pix_pos(ref, inf, np.arange(len(ref)))
    m = H + 2
    ins = (Y.min(1) > r0 + m) & (Y.max(1) < r1 - 1 - m) & (X.min(1) > m) & (X.max(1) < V.NPIX - 1 - m)
    idx = np.where(ins)[0]; sids = ref.sid.values[idx]
    tg = np.zeros(0, int)
    if a.targets:
        T = pd.read_csv(a.targets); T = T[T.det == a.det]
        tg = np.where(np.isin(sids, T.sid.values))[0]
    use = np.arange(0, len(inf), a.step)
    print(f"{a.det} block {a.chunk}: rows {r0}-{r1}, {len(idx)} stars inside, {len(tg)} targets with stamps, {len(use)} exposures", flush=True)
    A15 = np.full((len(idx), len(use)), np.nan, "f4"); A25 = A15.copy(); SKY = A15.copy()
    ST = np.full((len(tg), len(use), 2 * H + 1, 2 * H + 1), np.nan, "f4"); OFF = np.zeros((len(tg), len(use), 2), "f4")
    t0 = time.time(); nfail = 0

    def one(j):
        i = use[j]
        for attempt in range(3):
            try:
                rr0, arr = fetch_rows(a.det, inf.exp[i], a.chunk)
                a15, a25, sky, st = phot(arr, rr0, X[idx, i], Y[idx, i])
                return j, a15, a25, sky, st[tg], np.c_[X[idx[tg], i] - np.rint(X[idx[tg], i]), Y[idx[tg], i] - np.rint(Y[idx[tg], i])]
            except Exception as e:
                err = repr(e); time.sleep(2 * (attempt + 1))
        return j, None, err, None, None, None

    with ThreadPoolExecutor(a.threads) as ex:
        for n, (j, a15, a25, sky, st, off) in enumerate(ex.map(one, range(len(use)))):
            if a15 is None:
                nfail += 1; print("FAILED", inf.exp[use[j]], a25, flush=True); continue
            A15[:, j] = a15; A25[:, j] = a25; SKY[:, j] = sky; ST[:, j] = st; OFF[:, j] = off
            if n % 100 == 0: print(n, f"{time.time() - t0:.0f} s", flush=True)
    np.savez_compressed(out, sid=sids, a15=A15, a25=A25, sky=SKY, tsid=sids[tg], stamps=ST, off=OFF, use=use,
                        mjd=inf.mjd_mid.values[use], r0=r0, r1=r1, nfail=nfail)
    print(f"done {out}: {nfail} failed exposures, {time.time() - t0:.0f} s", flush=True)
