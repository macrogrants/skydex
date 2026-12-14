import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
"""Static-exclusion unions for muse_edfcosmic (RULES.md frozen windows),
shared by 05_analyze.py and 06_catrows.py. Per detector over 24 frozen
exposures: (a) HOT/WARM any, (b) static-DNU >=3/24, (c2) pooled seed >=3/24.
Per (filter,date,detector): (c1) pair-persistent seed >=2 of 2.
Union keyed (filt, date, det); chunk npz must carry 'date'."""
import glob
import numpy as np

H = W = 4088
FILTS = ["f062", "f087", "f106", "f129", "f158", "f184"]
DATES = ["2026-09-29", "2026-10-11"]


def build(work="work/muse_edfcosmic"):
    files = sorted(glob.glob(f"{work}/chunks/*.npz"))
    data = {}
    seed_pool = {d: np.zeros((H, W), dtype=np.uint8) for d in range(1, 19)}
    dnu_pool = {d: np.zeros((H, W), dtype=np.uint8) for d in range(1, 19)}
    seed_pair = {(f, dt, d): np.zeros((H, W), dtype=np.uint8) for f in FILTS for dt in DATES for d in range(1, 19)}
    hwa = {d: set() for d in range(1, 19)}
    nexp = {d: 0 for d in range(1, 19)}
    nexp_pair = {(f, dt, d): 0 for f in FILTS for dt in DATES for d in range(1, 19)}
    for fpath in files:
        z = np.load(fpath)
        d = int(z["det"]); filt = str(z["filt"]); date = str(z["date"])
        data[fpath] = z
        nexp[d] += 1; nexp_pair[(filt, date, d)] += 1
        s = np.zeros((H, W), bool); s[z["seed_y"], z["seed_x"]] = True
        seed_pool[d] += s.astype(np.uint8)
        seed_pair[(filt, date, d)] += s.astype(np.uint8)
        t = np.zeros((H, W), bool); t[z["dn_y"], z["dn_x"]] = True
        dnu_pool[d] += t.astype(np.uint8)
        hwa[d].update(zip(z["hw_y"].tolist(), z["hw_x"].tolist()))
    union = {}; stats = []
    for d in range(1, 19):
        pers_pool = seed_pool[d] >= 3
        sdnu = dnu_pool[d] >= 3
        pooled = pers_pool.copy(); pooled |= sdnu
        if hwa[d]:
            yy = np.array([p[0] for p in hwa[d]]); xx = np.array([p[1] for p in hwa[d]])
            pooled[yy, xx] = True
        for filt in FILTS:
            for date in DATES:
                pers_pair = seed_pair[(filt, date, d)] >= 2
                m = pooled.copy(); m |= pers_pair
                union[(filt, date, d)] = m
                stats.append(dict(filt=filt, date=date, det=d, union=int(m.sum()), pooled_union=int(pooled.sum()),
                                  persistent_pool=int(pers_pool.sum()), persistent_pair=int(pers_pair.sum()),
                                  staticdnu=int(sdnu.sum()), hotwarm_union=len(hwa[d]),
                                  nexp_det=nexp[d], nexp_pair=nexp_pair[(filt, date, d)]))
    return data, union, stats


def clean_mask(z, prefix, union_map):
    hu = union_map
    starts = z[prefix + "_pix_start"]; py = z[prefix + "_pix_y"]; px = z[prefix + "_pix_x"]
    keep = np.ones(len(z[prefix + "_y"]), bool)
    for i in range(len(keep)):
        a, b = int(starts[i]), int(starts[i + 1])
        if hu[py[a:b], px[a:b]].any():
            keep[i] = False
    return keep
