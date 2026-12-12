"""Forced aperture photometry in the L3 per-visit coadds at a list of positions (pixel coordinates in a sky cell).
Work is organised per coadd file: all listed positions of the cell that need that file are measured from the least data that holds
their rows.  The 'data' array is stored as 24 lz4 sub-blocks of 4 MiB (about 210 image rows each):
  - a sub-block stored as one literal run is read partially (19 full-width rows per position), unless more than `WHOLE` positions need it;
  - any other sub-block is fetched whole once and serves every position in it.
Measurement (photlib.strip_measure): sky-subtracted sums in r = 0.2 and 0.4 arcsec apertures centred on the position (sub-pixel mask);
error = 1.4826 MAD of the same aperture at integer positions along the same rows within +-400 px (none within 20 px of the source or
touching a pixel without data); background = median of those sums.  No catalogue error is used.
Which coadds: for each position and filter, at most MAXVIS (6) visit coadds, the longest exposures among those that cover the position
according to the catalogue-level proxy of 04_master.py (>= 2 catalogue sources of that coadd within the radius holding 8 at its mean
density).  Whether the pixels really hold data is then seen in the strip itself (frac_valid, non-finite pixels).
usage: 06_forced.py <list.csv> <tag> [k n] [--nthr 5] [--filters f062,f087 | --filters col:<column>] [--maxvis 6]
   list.csv columns: cid, prog, cell, x, y  (0-indexed cell pixels); with --filters col:<column> that column holds, per row, the comma
   list of filters to measure
   --blank : also measure, for every position, a companion blank position in the same rows at a random column (cid + "~b"); these are
             the noise realisations for the depth, false-positive and injection tests
   k n : take the cells with index k modulo n (cells sorted by name), so that parallel parts never share a coadd
output: work/highz/phot/<tag>_<k>_visits.parquet, one row per (cid, visit, filter); resumable (finished coadds are skipped)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, time, threading, numpy as np, pandas as pd, lz4.block
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "code/highz")
import photlib as P, cellwcs
_av = sys.argv[1:]; args = [a for i, a in enumerate(_av) if not a.startswith("--") and not (i > 0 and _av[i - 1] in ("--nthr", "--filters", "--maxvis"))]
def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
cfile, tag = args[0], args[1]; kpart, npart = (int(args[2]), int(args[3])) if len(args) > 3 else (0, 1)
nthr = int(opt("--nthr", 5)); FILT = opt("--filters", "all"); MAXVIS = int(opt("--maxvis", 6))
from scipy.spatial import cKDTree
R = [3.638661, 7.277322]; HR = 9; WHOLE = 8; BLANK = "--blank" in sys.argv
C = pd.read_csv(cfile, dtype={"prog": str})
cells = sorted(C.cell.unique())[kpart::npart]; C = C[C.cell.isin(cells)].reset_index(drop=True)
import zlib
bx = {}
for c in C.itertuples():      # column of the companion blank position: uniform in [100, 4900), at least 60 px from the source
    rs = np.random.default_rng(zlib.crc32(c.cid.encode())); xb = rs.uniform(100, 4900)
    while abs(xb - c.x) < 60: xb = rs.uniform(100, 4900)
    bx[c.cid] = float(np.round(xb))
metas = {}
def meta(prog):
    if prog not in metas:
        m = pd.concat([pd.read_csv(f, dtype={"visit": str}) for f in glob.glob("work/highz/cat/%s/meta_*.csv" % prog)], ignore_index=True).drop_duplicates(["cell", "visit", "filt"])
        m = m[m.cell.isin(cellwcs.cells(prog).index)]
        m["mjd"] = pd.to_datetime(m.t_mean, format="mixed").map(lambda t: t.to_julian_date() - 2400000.5)
        m["ckey"] = m.key.str.replace("/L4/", "/L3/", regex=False).str.replace("_cat.parquet", "_coadd.asdf", regex=False)
        metas[prog] = {c: g for c, g in m.groupby("cell")}
    return metas[prog]
os.makedirs("work/highz/phot", exist_ok=True)
outp = "work/highz/phot/%s_%d_visits.parquet" % (tag, kpart)
done = set(); rows = []
if os.path.exists(outp):
    old = pd.read_parquet(outp); rows = old.to_dict("records"); done = set(zip(old.cell, old.visit, old.filt)); print("resuming:", len(done), "coadds done", flush=True)
# tasks: one per (cell, visit, filter) with the positions needing it
tasks = []
for (prog, cell), g in C.groupby(["prog", "cell"]):
    mg = meta(prog).get(cell)
    if mg is None: continue
    g = g.reset_index(drop=True); pxy = g[["x", "y"]].to_numpy("f8")
    cat = pd.read_parquet("work/highz/cat/%s/%s.parquet" % (prog, cell), columns=["x_centroid", "y_centroid", "visit", "filt"])
    cat["visit"] = cat.visit.astype(str); cat["filt"] = cat.filt.astype(str); cg = {k: v for k, v in cat.groupby(["visit", "filt"])}
    if FILT == "all": want = np.ones((len(g), 1), bool); wf = None
    elif FILT.startswith("col:"): wf = [set(str(p).split(",")) for p in g[FILT[4:]]]
    else: wf = [set(FILT.split(","))] * len(g)
    for filt, mf in mg.groupby("filt"):
        sel = np.array([True if wf is None else (filt in w) for w in wf]) if wf is not None else np.ones(len(g), bool)
        if not sel.any(): continue
        mf = mf.sort_values("exptime", ascending=False); used = np.zeros(len(g), int)
        for r in mf.itertuples():
            c = cg.get((r.visit, filt))
            if c is None or len(c) < 3: continue
            rcov = float(np.clip(np.sqrt(8 * 2.5e7 / (np.pi * len(c))), 6 / 0.055, 20 / 0.055))
            cov = cKDTree(c[["x_centroid", "y_centroid"]].to_numpy("f8")).query_ball_point(pxy, rcov, return_length=True) >= 2
            take = sel & cov & (used < MAXVIS); used += take
            if take.any() and (cell, r.visit, r.filt) not in done: tasks.append((prog, cell, r, g[take]))
print(len(C), "positions in", len(cells), "cells;", len(tasks), "coadd tasks;", sum(len(t[3]) for t in tasks), "measurements", flush=True)
nbytes = [0]; lock = threading.Lock()
def one(task):
    prog, cell, r, g = task; out = []
    try:
        blocks, scale, shape = P.chain(r.ckey)
    except Exception as e:
        return [dict(cid=c.cid, prog=prog, cell=cell, visit=r.visit, filt=r.filt, mjd=r.mjd, exptime=float(r.exptime), err=repr(e)[:80]) for c in g.itertuples()], 0
    nb = 0
    # sub-blocks needed by each position
    need = {}
    for c in g.itertuples():
        yi = int(round(c.y)); a = max(0, yi - HR) * P.ROWB; e = (min(P.NX - 1, yi + HR) + 1) * P.ROWB
        for b in range(a // P.SUB, (e - 1) // P.SUB + 1): need.setdefault(b, []).append(c.cid)
    cache = {}; berr = [""]
    for b, lst in need.items():
        ulen = min(P.SUB, P.NX * P.NX * 4 - b * P.SUB)
        try:
            lit = P.lit(r.ckey, b, blocks, ulen)
            if lit < 0 or len(lst) > WHOLE:
                raw = P._rng(r.ckey, blocks[b][0], blocks[b][0] + blocks[b][1] - 1); nb += len(raw)
                cache[b] = lz4.block.decompress(raw)
                assert len(cache[b]) == ulen
        except Exception as e:
            cache[b] = None; berr[0] = repr(e)[:60]
    def rows_of(y0, y1):
        a = y0 * P.ROWB; e = (y1 + 1) * P.ROWB; parts = []; n = 0
        for b in range(a // P.SUB, (e - 1) // P.SUB + 1):
            ulen = min(P.SUB, P.NX * P.NX * 4 - b * P.SUB); lo = max(a, b * P.SUB) - b * P.SUB; hi = min(e, b * P.SUB + ulen) - b * P.SUB
            if b in cache:
                if cache[b] is None: raise IOError("sub-block failed: " + berr[0])
                parts.append(cache[b][lo:hi])
            else:
                off = P.lit(r.ckey, b, blocks, ulen); q = P._rng(r.ckey, blocks[b][0] + off + lo, blocks[b][0] + off + hi - 1); n += len(q); parts.append(q)
        return np.frombuffer(b"".join(parts), dtype="<f4").reshape(y1 - y0 + 1, P.NX) * np.float32(scale), n
    for c in g.itertuples():
        row = dict(cid=c.cid, prog=prog, cell=cell, visit=r.visit, filt=r.filt, mjd=r.mjd, exptime=float(r.exptime), err="")
        try:
            yi = int(round(c.y)); y0 = max(0, yi - HR); y1 = min(P.NX - 1, yi + HR); arr, n = rows_of(y0, y1); nb += n
            ph = P.strip_measure(arr, y0, c.x, c.y, R, HR)
            for rr, nm in zip(R, ("2", "4")):
                f, s, ne, bk, fv = ph[rr]; row.update({"f" + nm: f, "e" + nm: s, "n" + nm: ne, "fv" + nm: fv})
            if BLANK:      # companion blank position: same rows, random column (fixed by the source id), at no extra download
                xb = bx[c.cid]; pb = P.strip_measure(arr, y0, xb, float(yi), R, HR); rb = dict(row); rb["cid"] = c.cid + "~b"
                for rr, nm in zip(R, ("2", "4")):
                    f, s, ne, bk, fv = pb[rr]; rb.update({"f" + nm: f, "e" + nm: s, "n" + nm: ne, "fv" + nm: fv})
                out.append(rb)
        except Exception as e:
            row["err"] = repr(e)[:80]
        out.append(row)
    return out, nb
t00 = time.time(); last = time.time()
with ThreadPoolExecutor(nthr) as ex:
    for i, (out, nb) in enumerate(ex.map(one, tasks)):
        rows += out; nbytes[0] += nb
        if time.time() - last > 120 or i == len(tasks) - 1:
            last = time.time(); pd.DataFrame(rows).to_parquet(outp + ".tmp", index=False); os.replace(outp + ".tmp", outp)
            print("%d/%d coadds  %.1f GB  %.0f s  %.2f MB/s" % (i + 1, len(tasks), nbytes[0] / 1e9, time.time() - t00, nbytes[0] / 1e6 / (time.time() - t00)), flush=True)
if rows: pd.DataFrame(rows).to_parquet(outp + ".tmp", index=False); os.replace(outp + ".tmp", outp)
print("done", len(C), "positions", len(rows), "measurements  %.1f GB  %.0f s" % (nbytes[0] / 1e9, time.time() - t00), flush=True)
