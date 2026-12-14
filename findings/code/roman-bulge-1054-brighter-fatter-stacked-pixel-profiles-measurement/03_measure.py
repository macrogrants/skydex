#!/usr/bin/env python3
"""Stacked pixel-profile measurement (frozen RULES.md): frozen muse_bulgebf
1054 exposure subset (24 F146 core sf0-sf5 + 7 other-filter sf2-nearest),
detectors 1/9/18, flux bins B1-B4, nn>2 arcsec MANDATORY isolation,
41x41 L2 stamps by HTTP range reads, frozen masking/exclusion rules
(bad pixels DQ bits 0/1 masked; core-saturated r<=2.5 excluded).
Per-star radial bin SB (normalised), quadrant (+rotated) profiles, offset
(+60,-60) profiles and nn_distance are saved; stacking in 04_analysis.py.
Run on kurn (1 worker, gated)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stacklib as S
from calio import read_cal

WORK = "work/muse_bulgebfpixel"
SLIM = "work/muse_bulgebf/cat_slim1054"
SUBSET = "work/muse_bulgebf/exposures_1054_subset.csv"
DETS = [1, 9, 18]
KEEP_MAX = 12
TEST_MAX = 40
BINS = [(17.0, 18.0), (18.0, 19.0), (19.0, 20.0), (20.0, 21.5)]
BASE = "roman/public/1054/L2"
rng = np.random.default_rng(20261214)

def stamp_profile(data, dq, xi, yi, nbrs, theta):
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
    sub = pd.read_csv(SUBSET)
    star_rows = []; count_rows = []; fail_rows = []
    t0 = time.time()
    plan = []
    for r in sub.itertuples():
        for det in DETS:
            plan.append((r.exp, r.filt, int(r.subfield), r.kind, r.start, float(r.field_dist), det))
    print(f"plan det-exposures: {len(plan)}", flush=True)
    for (exp, filt, sf, kind, start, fdist, det) in plan:
        fp = f"{SLIM}/{exp}_wfi{det:02d}_{filt.lower()}.parquet"
        try:
            df = pq.read_table(fp).to_pandas()
        except Exception as e:
            fail_rows.append(dict(exp=exp, filt=filt, sf=sf, det=det, why=f"no_slim:{type(e).__name__}"))
            continue
        flux = df["psf_flux"].to_numpy(dtype=float)
        with np.errstate(divide="ignore", invalid="ignore"):
            mag = 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
            sn = flux / df["psf_flux_err"].to_numpy(dtype=float)
        xs = df["x_psf"].to_numpy(dtype=float); ys = df["y_psf"].to_numpy(dtype=float)
        nn = df["nn_distance"].to_numpy(dtype=float)
        base = ((sn > 50) & (nn > 2.0)
                & (~df["is_extended"].fillna(True).to_numpy(dtype=bool))
                & (xs >= 25) & (xs <= 4063) & (ys >= 25) & (ys <= 4063))
        nbr_all = np.column_stack([xs, ys])[np.isfinite(xs) & np.isfinite(ys)]
        key = f"{BASE}/{exp}_wfi{det:02d}_{filt.lower()}_cal.asdf"
        try:
            arr, meta = read_cal(key, names=("data", "dq"), nchunk=4)
        except Exception as e:
            fail_rows.append(dict(exp=exp, filt=filt, sf=sf, det=det, why=f"read_fail:{type(e).__name__}"))
            print(f"READ_FAIL {filt} {exp} det{det}: {e}", flush=True)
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
                row = dict(sf=sf, kind=kind, filt=filt, exp=exp, start=start, field_dist=fdist,
                           det=det, bin=bi + 1, x_psf=float(xs[j]), y_psf=float(ys[j]),
                           mag=float(mag[j]), psf_flux=float(flux[j]),
                           nn_distance=float(nn[j]), total14=tot, bkg=pay["bkg"],
                           scale_njy_per_pix=scale, masked_core=float(pay["masked_core"]))
                norm = pay["mean"] / tot
                for k in range(S.NB):
                    row[f"sb{k}"] = float(norm[k])
                    row[f"mfrac{k}"] = float(pay["masked_frac"][k])
                qn = pay["quad"] / tot; qr = pay["quad_rot"] / tot
                for k in range(S.NB):
                    for q in range(4):
                        row[f"q{k}_{q}"] = float(qn[k, q]); row[f"qr{k}_{q}"] = float(qr[k, q])
                ox, oy = xi + 60, yi - 60
                row["offset_ok"] = 0
                for k in range(S.NB):
                    row[f"off{k}"] = np.nan
                if 25 <= ox <= 4063 and 25 <= oy <= 4063:
                    ob = nbr_all[np.hypot(nbr_all[:, 0] - ox, nbr_all[:, 1] - oy) <= 28]
                    st_status, st_pay = stamp_profile(data, dq, ox, oy, ob, theta)
                    if st_pay is None:
                        st = data[oy - 20:oy + 21, ox - 20:ox + 21]
                        sd = dq[oy - 20:oy + 21, ox - 20:ox + 21]
                        if st.shape == (41, 41):
                            valid_o = np.isfinite(st) & ((sd & 3) == 0)
                            if len(ob):
                                yy, xx = np.mgrid[oy - 20:oy + 21, ox - 20:ox + 21]
                                for nx, ny in ob:
                                    mm = (xx - nx) ** 2 + (yy - ny) ** 2 <= 16.0
                                    if mm.any():
                                        valid_o = valid_o & ~mm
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
            count_rows.append(dict(sf=sf, kind=kind, filt=filt, exp=exp, det=det, bin=bi + 1,
                                   n_candidates=int(len(order)), n_tested=int(tested), n_kept=int(kept),
                                   n_core_sat=int(stat.get("core_sat", 0)), n_bad_core=int(stat.get("bad_core", 0)),
                                   n_masked_frac=int(stat.get("masked_frac", 0)), n_bad_total=int(stat.get("bad_total", 0))))
        print(f"{filt} sf{sf} {exp} det{det}: kept_cum={len(star_rows)} elapsed={time.time()-t0:.0f}s", flush=True)
        del data, dq, arr, df
    pd.DataFrame(star_rows).to_csv(f"{WORK}/per_star_profiles.csv", index=False)
    pd.DataFrame(count_rows).to_csv(f"{WORK}/star_counts.csv", index=False)
    pd.DataFrame(fail_rows).to_csv(f"{WORK}/read_failures.csv", index=False)
    print(f"DONE stars={len(star_rows)} failures={len(fail_rows)} elapsed={time.time()-t0:.0f}s")

if __name__ == "__main__":
    main()
