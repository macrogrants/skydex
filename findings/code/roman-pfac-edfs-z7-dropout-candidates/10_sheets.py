"""Cutouts of candidates in every filter, from the L3 per-visit coadds (rows fetched by range request).
For each position and filter: 81 x 81 px (4.5 arcsec) cutouts from at most 6 visit coadds covering the position (same choice as
06_forced.py), each minus its median, combined with inverse-variance weights (variance = robust pixel scatter of each cutout); cutouts
with fewer than half of their pixels valid are skipped.  Also kept: the individual visit cutouts of the reference filter (constancy,
moving objects).
outputs: work/highz/stamps/<cid>.npz (arrays s_<filter>, n_<filter>, v_<filter>_<visit>) and work/highz/stamps/<cid>.png
         (one panel per filter, linear stretch -2..+8 sigma of that panel; north up, east left; circle r = 0.4 arcsec)
usage: 10_sheets.py <list.csv with cid,prog,cell,x,y[,ref]> [nthr 4]"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, "code/highz"); import photlib as P, cellwcs
ORDER = ["f062", "f087", "f106", "f129", "f158", "f184", "f213"]; SH = 40; MAXVIS = 6
C = pd.read_csv(sys.argv[1], dtype={"prog": str}); nthr = int(sys.argv[2]) if len(sys.argv) > 2 else 4
os.makedirs("work/highz/stamps", exist_ok=True)
metas = {}
def meta(prog):
    if prog not in metas:
        m = pd.concat([pd.read_csv(f, dtype={"visit": str}) for f in glob.glob("work/highz/cat/%s/meta_*.csv" % prog)], ignore_index=True).drop_duplicates(["cell", "visit", "filt"])
        m = m[m.cell.isin(cellwcs.cells(prog).index)]
        m["ckey"] = m.key.str.replace("/L4/", "/L3/", regex=False).str.replace("_cat.parquet", "_coadd.asdf", regex=False)
        metas[prog] = {c: g for c, g in m.groupby("cell")}
    return metas[prog]
def cut(a):
    key, x, y = a
    try:
        xi, yi = int(round(x)), int(round(y)); arr, ya = P.read_rows(key, yi - SH, yi + SH)
        st = np.full((2 * SH + 1, 2 * SH + 1), np.nan, "f4"); xa, xb = max(0, xi - SH), min(P.NX - 1, xi + SH)
        st[ya - (yi - SH):ya - (yi - SH) + arr.shape[0], xa - (xi - SH):xb - (xi - SH) + 1] = arr[:, xa:xb + 1]
        return st
    except Exception as e:
        return None
for c in C.itertuples():
    mg = meta(c.prog).get(c.cell)
    if mg is None: continue
    cat = pd.read_parquet("work/highz/cat/%s/%s.parquet" % (c.prog, c.cell), columns=["x_centroid", "y_centroid", "visit", "filt"])
    cat["visit"] = cat.visit.astype(str); cat["filt"] = cat.filt.astype(str); cg = {k: v for k, v in cat.groupby(["visit", "filt"])}
    jobs = []
    for filt, mf in mg.groupby("filt"):
        n = 0
        for r in mf.sort_values("exptime", ascending=False).itertuples():
            g = cg.get((r.visit, filt))
            if g is None or len(g) < 3 or n >= MAXVIS: continue
            rcov = float(np.clip(np.sqrt(8 * 2.5e7 / (np.pi * len(g))), 6 / 0.055, 20 / 0.055))
            if cKDTree(g[["x_centroid", "y_centroid"]].to_numpy("f8")).query_ball_point([c.x, c.y], rcov, return_length=True) >= 2: jobs.append((filt, r.visit, str(r.t_mean)[:10], r.ckey)); n += 1
    with ThreadPoolExecutor(nthr) as ex: cuts = list(ex.map(cut, [(j[3], c.x, c.y) for j in jobs]))
    out = {}; per = {}
    for (filt, visit, date, key), st in zip(jobs, cuts):
        if st is None or np.isfinite(st).mean() < 0.5: continue
        st = st - np.nanmedian(st); sig = 1.4826 * np.nanmedian(np.abs(st)); per.setdefault(filt, []).append((st, sig, visit, date))
        out["v_%s_%s_%s" % (filt, visit, date)] = st
    filts = [f for f in ORDER if f in per]
    if not filts: print(c.cid, "no data"); continue
    for f in filts:
        cube = np.array([p[0] for p in per[f]]); w = np.array([1 / p[1] ** 2 for p in per[f]])[:, None, None] * np.isfinite(cube)
        with np.errstate(invalid="ignore", divide="ignore"): out["s_" + f] = (np.nansum(cube * w, axis=0) / w.sum(axis=0)).astype("f4")
        out["n_" + f] = np.array(len(per[f]))
    np.savez_compressed("work/highz/stamps/%s.npz" % c.cid, **out)
    fig, ax = plt.subplots(1, len(filts), figsize=(2.2 * len(filts), 2.5))
    ax = np.atleast_1d(ax)
    for a, f in zip(ax, filts):
        s = out["s_" + f]; sg = 1.4826 * np.nanmedian(np.abs(s - np.nanmedian(s)))
        a.imshow(s, origin="lower", cmap="gray_r", vmin=-2 * sg, vmax=8 * sg, interpolation="nearest")
        a.add_patch(plt.Circle((SH + c.x - round(c.x), SH + c.y - round(c.y)), 0.4 / 0.055, fill=False, color="tab:red", lw=0.7))
        a.set_title("%s (%d)" % (f.upper(), int(out["n_" + f])), fontsize=8); a.set_xticks([]); a.set_yticks([])
    fig.suptitle("%s  4.5 arcsec, N up E left" % c.cid, fontsize=7); fig.tight_layout(); fig.savefig("work/highz/stamps/%s.png" % c.cid, dpi=110); plt.close(fig)
    print(c.cid, {f: int(out["n_" + f]) for f in filts}, flush=True)
