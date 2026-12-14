#!/usr/bin/env python3
"""Stacked pixel-profile measurement (frozen RULES.md): the 40 frozen muse_lmcbf
exposures (work/muse_lmcbf/exposures_subset.csv), detectors 1/9/18, flux bins
B1-B4, 41x41 L2 stamps by HTTP range reads, frozen masking/exclusion rules.
Slim catalogues are read-only inputs from work/muse_lmcbf/cat_slim; the slim
file suffix is the group tag (f146e1/f146e2 for 1018) while the L2 filter
token is the real filter (f146). Per-star radial bin SB (normalised),
quadrant (+rotated) profiles, and offset (+60,-60) profiles are saved;
stacking/widths are in 04_analysis.py. Run on kurn (1 worker, gated)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, re, sys, time
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stacklib as S
from calio import read_cal

WORK = "work/muse_lmcbfpixel"
SLIM = "work/muse_lmcbf/cat_slim"
SUBSET = "work/muse_lmcbf/exposures_subset.csv"
DETS = [1, 9, 18]
KEEP_MAX = 12
TEST_MAX = 40
BINS = [(17.0, 18.0), (18.0, 19.0), (19.0, 20.0), (20.0, 21.5)]
BASE = "roman/public"
rng = np.random.default_rng(20261214)

def parse(fn):
    m = re.match(r"(.+)_wfi(\d\d)_f(\w+)\.parquet$", os.path.basename(fn))
    return m.group(1), int(m.group(2)), m.group(3).upper()

def real_filt(tag):
    t = str(tag).upper()
    for suf in ("E1", "E2"):
        if t.endswith(suf):
            return t[:-len(suf)]
    return t

def stamp_profile(data, dq, xi, yi, nbrs, theta):
    """Returns (status, payload). status in kept/core_sat/bad_core/masked_frac/bad_total."""
    st = data[yi - 20:yi + 21, xi - 20:xi + 21]
    sd = dq[yi - 20:yi + 21, xi - 20:xi + 21]
    if st.shape != (41, 41):
        return "bad_total", None
    r = S.G["r"]
    sat = (sd & 2) != 0
    bad_dq = ((sd & 1) != 0) | sat | ~np.isfinite(st)
    if np.any(sat & (r <= 2.5)):
        return "core_sat", None
    if np.any(bad_dq & (r <= 1.5)):
        return "bad_core", None
    valid = ~bad_dq
    # neighbour mask: pixels within 4 pix of any other catalogue centre
    if len(nbrs):
        yy, xx = np.mgrid[yi - 20:yi + 21, xi - 20:xi + 21]
        for nx, ny in nbrs:
            m = (xx - nx) ** 2 + (yy - ny) ** 2 <= 16.0
            if m.any():
                valid = valid & ~m
    core = r <= 12
    masked_frac = 1.0 - float(np.mean(valid[core]))
    if masked_frac > 0.10:
        return "masked_frac", None
    ann = (r >= 17) & (r <= 20) & valid
    if ann.sum() < 50:
        return "bad_total", None
    bkg = float(np.median(st[ann]))
    vals = np.where(np.isfinite(st), st, 0.0) - bkg
    p = S.profile_stamp(vals, valid, theta_rot=theta)
    F = np.nan_to_num(p["mean"]) * S.G["npix"]
    tot14 = float(np.sum(F[:7]))
    if not np.isfinite(tot14) or tot14 <= 0:
        return "bad_total", None
    return "kept", dict(mean=p["mean"], quad=p["quad"], quad_rot=p["quad_rot"],
                         masked_frac=p["masked_frac"], bkg=bkg, tot14=tot14,
                         masked_core=masked_frac)

def main():
    os.makedirs(WORK, exist_ok=True)
    star_rows = []; count_rows = []; fail_rows = []
    t0 = time.time()
    subset = pd.read_csv(SUBSET, dtype=str)
    segmap = {str(r.exp): str(r.seg) for r in subset.itertuples()}
    plan = []
    for r in subset.itertuples(index=False):
        for det in DETS:
            plan.append((str(r.prog), str(r.filt), str(r.exp), det))
    plan.sort()
    print(f"plan det-exposures: {len(plan)}", flush=True)
    for (prog, filt, exp, det) in plan:
        seg = segmap.get(exp, "")
        fp = os.path.join(SLIM, f"{exp}_wfi{det:02d}_{filt.lower()}.parquet")
        if not os.path.exists(fp):
            fail_rows.append(dict(prog=prog, filt=filt, exp=exp, det=det, why="no_slim"))
            continue
        df = pq.read_table(fp).to_pandas()
        flux = df["psf_flux"].to_numpy(dtype=float)
        with np.errstate(divide="ignore", invalid="ignore"):
            mag = 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
            sn = flux / df["psf_flux_err"].to_numpy(dtype=float)
        xs = df["x_psf"].to_numpy(dtype=float); ys = df["y_psf"].to_numpy(dtype=float)
        base = ((sn > 50) & (df["nn_distance"].to_numpy(dtype=float) > 1.0)
                & (~df["is_extended"].fillna(True).to_numpy(dtype=bool))
                & (xs >= 25) & (xs <= 4063) & (ys >= 25) & (ys <= 4063))
        nbr_all = np.column_stack([xs, ys])[np.isfinite(xs) & np.isfinite(ys)]
        key = f"{BASE}/{prog}/L2/{exp}_wfi{det:02d}_{real_filt(filt).lower()}_cal.asdf"
        try:
            arr, meta = read_cal(key, names=("data", "dq"), nchunk=4)
        except Exception as e:
            fail_rows.append(dict(prog=prog, filt=filt, exp=exp, det=det, why=f"read_fail:{type(e).__name__}"))
            print(f"READ_FAIL {prog} {filt} {exp} det{det}: {e}", flush=True)
            continue
        data = np.asarray(arr["data"], dtype=float) * float(meta["njy_per_pix"])
        dq = np.asarray(arr["dq"])
        scale = float(meta["njy_per_pix"])
        for bi, (lo, hi) in enumerate(BINS):
            m = base & (mag >= lo) & (mag < hi if bi < 3 else mag <= hi)
            idx = np.where(m)[0]
            order = idx[np.lexsort((ys[idx], xs[idx]))]
            tested = kept = 0
            stat = dict(core_sat=0, bad_core=0, masked_frac=0, bad_total=0)
            for j in order:
                if kept >= KEEP_MAX or tested >= TEST_MAX:
                    break
                tested += 1
                xi = int(round(float(xs[j]))); yi = int(round(float(ys[j])))
                dist2 = (nbr_all[:, 0] - xs[j]) ** 2 + (nbr_all[:, 1] - ys[j]) ** 2
                nbrs = nbr_all[(dist2 > 1.0) & (dist2 <= 625.0)]
                theta = float(rng.uniform(0, 2 * np.pi))
                status, pay = stamp_profile(data, dq, xi, yi, nbrs, theta)
                if status != "kept":
                    stat[status] = stat.get(status, 0) + 1
                    continue
                kept += 1
                tot = pay["tot14"]
                row = dict(prog=prog, filt=filt, seg=seg, exp=exp, det=det, bin=bi + 1,
                           x_psf=float(xs[j]), y_psf=float(ys[j]), mag=float(mag[j]),
                           psf_flux=float(flux[j]), total14=tot, bkg=pay["bkg"],
                           scale_njy_per_pix=scale, masked_core=float(pay["masked_core"]))
                norm = pay["mean"] / tot
                for k in range(S.NB):
                    row[f"sb{k}"] = float(norm[k])
                    row[f"mfrac{k}"] = float(pay["masked_frac"][k])
                qn = pay["quad"] / tot; qr = pay["quad_rot"] / tot
                for k in range(S.NB):
                    for q in range(4):
                        row[f"q{k}_{q}"] = float(qn[k, q]); row[f"qr{k}_{q}"] = float(qr[k, q])
                # offset control stamp (+60,-60) from the same centre
                ox, oy = xi + 60, yi - 60
                row["offset_ok"] = 0
                if 25 <= ox <= 4063 and 25 <= oy <= 4063:
                    st_status, st_pay = stamp_profile(data, dq, ox, oy, nbr_all[(np.hypot(nbr_all[:,0]-ox, nbr_all[:,1]-oy) <= 28)], theta)
                    # offset exclusion rules do not apply to a control stamp:
                    # recompute directly if stamp_profile rejected it
                    if st_pay is None:
                        st = data[oy - 20:oy + 21, ox - 20:ox + 21]
                        sd = dq[oy - 20:oy + 21, ox - 20:ox + 21]
                        if st.shape == (41, 41):
                            valid_o = np.isfinite(st) & ((sd & 3) == 0)
                            ann = (S.G["r"] >= 17) & (S.G["r"] <= 20) & valid_o
                            if ann.sum() >= 50:
                                bkg_o = float(np.median(st[ann]))
                                po = S.profile_stamp(np.where(np.isfinite(st), st, 0.0) - bkg_o, valid_o)
                                for k in range(S.NB):
                                    row[f"off{k}"] = float(po["mean"][k] / tot)
                                row["offset_ok"] = 1
                    else:
                        for k in range(S.NB):
                            row[f"off{k}"] = float(st_pay["mean"][k] / tot)
                        row["offset_ok"] = 1
                star_rows.append(row)
            count_rows.append(dict(prog=prog, filt=filt, seg=seg, exp=exp, det=det, bin=bi + 1,
                                   n_candidates=int(len(order)), n_tested=int(tested), n_kept=int(kept),
                                   n_core_sat=int(stat.get("core_sat", 0)), n_bad_core=int(stat.get("bad_core", 0)),
                                   n_masked_frac=int(stat.get("masked_frac", 0)), n_bad_total=int(stat.get("bad_total", 0))))
        print(f"{prog} {filt} seg{seg} {exp} det{det}: kept_cum={len(star_rows)} exptime={meta.get('exptime')} elapsed={time.time()-t0:.0f}s", flush=True)
        del data, dq, arr
    pd.DataFrame(star_rows).to_csv(f"{WORK}/per_star_profiles.csv", index=False)
    pd.DataFrame(count_rows).to_csv(f"{WORK}/star_counts.csv", index=False)
    pd.DataFrame(fail_rows).to_csv(f"{WORK}/read_failures.csv", index=False)
    print(f"DONE stars={len(star_rows)} failures={len(fail_rows)} elapsed={time.time()-t0:.0f}s")

if __name__ == "__main__":
    main()
