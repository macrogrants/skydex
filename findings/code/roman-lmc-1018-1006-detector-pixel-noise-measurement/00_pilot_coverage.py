import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
spec = importlib.util.spec_from_file_location("meas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "02_measure.py"))
meas = importlib.util.module_from_spec(spec); spec.loader.exec_module(meas)

# Coverage-only pilot (run BEFORE RULES freeze, bulge-readnoise precedent):
# L4 catalogue counts and mask fractions only. No L2 pixel values are read
# and no noise statistic is computed. Compares the PR1084 arcsec-disc mask
# with the bulge pixel-halo mask on the trimmed 3968x3968 grid.

ARCSEC_PER_PIX = 0.1092
SHAPE = (4088, 4088)
TRIM = 3968
B = 128

def radius_arcsec(mag):
    if not np.isfinite(mag): return 0.8
    if mag < 17: return 20.0
    if mag < 18: return 12.0
    if mag < 19: return 8.0
    if mag < 20: return 5.0
    if mag < 21: return 3.0
    if mag < 22: return 2.0
    if mag < 24: return 1.2
    return 0.8

def pr1084_mask(cat):
    H, W = SHAPE
    mask = np.zeros(SHAPE, dtype=bool)
    col = meas.cat_cols(cat)
    x = col("x_psf").astype(float); y = col("y_psf").astype(float)
    mag = meas.mags_from_flux(col("psf_flux").astype(float))
    xmin = col("bbox_xmin").astype(float); xmax = col("bbox_xmax").astype(float)
    ymin = col("bbox_ymin").astype(float); ymax = col("bbox_ymax").astype(float)
    for i in range(len(x)):
        if np.isfinite(xmin[i]) and np.isfinite(xmax[i]) and np.isfinite(ymin[i]) and np.isfinite(ymax[i]):
            x0 = max(0, int(xmin[i]) - 2); x1 = min(W, int(xmax[i]) + 3)
            y0 = max(0, int(ymin[i]) - 2); y1 = min(H, int(ymax[i]) + 3)
            if x1 > x0 and y1 > y0:
                mask[y0:y1, x0:x1] = True
        if not (np.isfinite(x[i]) and np.isfinite(y[i])):
            continue
        rad = radius_arcsec(float(mag[i])) / ARCSEC_PER_PIX
        x0 = max(0, int(np.floor(x[i] - rad))); x1 = min(W, int(np.ceil(x[i] + rad)) + 1)
        y0 = max(0, int(np.floor(y[i] - rad))); y1 = min(H, int(np.ceil(y[i] + rad)) + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        dx = np.arange(x0, x1, dtype=np.float32) - np.float32(x[i])
        dy = np.arange(y0, y1, dtype=np.float32) - np.float32(y[i])
        mask[y0:y1, x0:x1] |= (dy[:, None]**2 + dx[None, :]**2) <= np.float32(rad*rad)
    return mask

def block_stats(usable_t):
    nb = TRIM // B
    cov = np.zeros(nb * nb)
    u = usable_t.reshape(nb, B, nb, B).sum(axis=(1, 3)) / float(B * B)
    cov = u.ravel()
    return dict(block_frac_ge50=float((cov >= 0.50).mean()),
                block_frac_ge25=float((cov >= 0.25).mean()),
                block_frac_ge1000px=float(((cov * B * B) >= 1000).mean()),
                block_cov_ge1000_and_ge25=float(((cov * B * B >= 1000) & (cov >= 0.25)).mean()),
                block_cov_median=float(np.median(cov)))

targets = []  # (label, prog, exp, det, filt)
d18 = pd.read_csv("data/index/exposures_1018.csv", dtype={"exp": str})
d18 = d18[(d18.filt == "F146") & (d18.quality == "OK") & (d18.exptime > 60)].sort_values("start").reset_index(drop=True)
expA = str(d18[d18.start.str[:10] == "2026-11-17"].iloc[1]["exp"])  # drop-first guard as in sample design
expB = str(d18[d18.start >= "2026-11-29"].iloc[1]["exp"])
for det in ("wfi01", "wfi09", "wfi18"):
    targets.append(("1018A_F146", 1018, expA, det, "F146"))
targets.append(("1018B_F146", 1018, expB, "wfi01", "F146"))

d06 = pd.read_csv("work/transients/followup/CT1_third_roman_visits.csv", dtype={"exp": str})
d06 = d06[d06.prog == 1006].sort_values("start").reset_index(drop=True)
for filt in ("f146", "f062", "f213"):
    sub = d06[d06.filt == filt]
    first_date = str(sub.iloc[0]["start"])[:10]
    day = sub[sub.start.str[:10] == first_date]
    exp = str(day.iloc[1]["exp"])  # drop-first guard
    for det in ("wfi01", "wfi09"):
        targets.append((f"1006_{filt.upper()}", 1006, exp, det, filt.upper()))

rows = []
for label, prog, exp, det, filt in targets:
    t0 = time.time()
    cat = meas.fetch_cat(prog, exp, det, filt)
    n = int(cat.num_rows)
    col = meas.cat_cols(cat)
    mag = meas.mags_from_flux(col("psf_flux").astype(float))
    fin = np.isfinite(mag)
    t1 = time.time()
    pmask, cmask = meas.catalogue_masks(SHAPE, cat)
    t2 = time.time()
    row = dict(label=label, prog=prog, exp=exp, det=det, filt=filt, ncat=n,
               mag_median=float(np.median(mag[fin])) if fin.any() else np.nan,
               mag_p10=float(np.percentile(mag[fin], 10)) if fin.any() else np.nan,
               frac_masked_halo=float(pmask[:TRIM, :TRIM].mean()),
               frac_masked_core=float(cmask[:TRIM, :TRIM].mean()),
               halo_mask_seconds=t2 - t1, fetch_seconds=t1 - t0)
    row.update({f"halo_{k}": v for k, v in block_stats(~pmask[:TRIM, :TRIM]).items()})
    row.update({f"core_{k}": v for k, v in block_stats(~cmask[:TRIM, :TRIM]).items()})
    del pmask, cmask
    t3 = time.time()
    m84 = pr1084_mask(cat)
    t4 = time.time()
    row["frac_masked_pr1084"] = float(m84[:TRIM, :TRIM].mean())
    row["pr1084_mask_seconds"] = t4 - t3
    row.update({f"pr1084_{k}": v for k, v in block_stats(~m84[:TRIM, :TRIM]).items()})
    del m84, cat
    rows.append(row)
    print(label, exp, det, "ncat", n, "halo_frac", round(row["frac_masked_halo"], 4),
          "pr1084_frac", round(row["frac_masked_pr1084"], 4),
          "halo_blocks>=25%&1000px", round(row["halo_block_cov_ge1000_and_ge25"], 3),
          "halo_mask_s", round(row["halo_mask_seconds"], 1), flush=True)

out = pd.DataFrame(rows)
os.makedirs("work/muse_lmcreadnoise", exist_ok=True)
out.to_csv("work/muse_lmcreadnoise/pilot_coverage.csv", index=False)
print(out.to_string(index=False))
print("PILOT_COVERAGE_DONE")
