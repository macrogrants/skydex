#!/usr/bin/env python3
"""Stacked pixel-profile measurement (frozen RULES.md): first 3 sorted
stride-subset exposures per date (1055 F146 stare), all 18 detectors,
mag bins B1-B4 x radial bins core60/inner/mid/outer, 41x41 L2 stamps by
HTTP range reads, frozen masking/exclusion rules (bfpixelstacksdeep form).
Per-star radial-bin SB (normalised), quadrant (+rotated) profiles, offset
(+60,-60) profiles, r_arcsec/nn/is_extended recorded. Run on kurn (gated)."""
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

WORK = "work/muse_m13bfpixel"
SLIM = "work/muse_m13bf/cat_slim1055"
SUBSET = "work/muse_m13bf/exposures_1055_subset.csv"
DETS = list(range(1, 19))
NEXP = 3
KEEP_MAX = 8
TEST_MAX = 32
BINS = [(17.0, 18.0), (18.0, 19.0), (19.0, 20.0), (20.0, 21.5)]
RBINS = [(0.0, 60.0, "core60"), (60.0, 180.0, "inner60_180"), (180.0, 540.0, "mid180_540"), (540.0, 1e18, "outer540p")]
CRA, CDEC = 250.4218, 36.4599
BASE = "roman/public"
rng = np.random.default_rng(20261214)
# stamp coordinate grids (pixel offsets)
_YY, _XX = np.mgrid[-20:21, -20:21]

def stamp_profile(data, dq, xi, yi, nbrs, theta):
    """nbrs: (N,2) finite neighbour centres (x,y) in detector pixels,
    pre-filtered by caller to a 30-pix x-window. Rules as frozen."""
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
        for nx, ny in nbrs:
            dx = nx - xi; dy = ny - yi
            if dx * dx + dy * dy > 625.0 or (dx * dx + dy * dy <= 1.0):
                continue
            x0 = max(-20, int(np.floor(dx)) - 4); x1 = min(20, int(np.ceil(dx)) + 4)
            y0 = max(-20, int(np.floor(dy)) - 4); y1 = min(20, int(np.ceil(dy)) + 4)
            if x1 < x0 or y1 < y0:
                continue
            subx = _XX[y0 + 20:y1 + 21, x0 + 20:x1 + 21] - dx
            suby = _YY[y0 + 20:y1 + 21, x0 + 20:x1 + 21] - dy
            valid[y0 + 20:y1 + 21, x0 + 20:x1 + 21] &= (subx * subx + suby * suby > 16.0)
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
    plan = []
    for d, g in sub.groupby("date"):
        for e in sorted(g["exp"].unique())[:NEXP]:
            for det in DETS:
                plan.append((int(d), e, det))
    print(f"plan det-exposures: {len(plan)}", flush=True)
    star_rows = []; count_rows = []; fail_rows = []
    t0 = time.time()
    for (date, exp, det) in plan:
        fp = f"{SLIM}/{exp}_wfi{det:02d}_f146.parquet"
        if not os.path.exists(fp):
            fail_rows.append(dict(date=date, exp=exp, det=det, why="no_slim")); continue
        df = pq.read_table(fp).to_pandas()
        flux = df["psf_flux"].to_numpy(dtype=float)
        with np.errstate(divide="ignore", invalid="ignore"):
            mag = 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
            sn = flux / df["psf_flux_err"].to_numpy(dtype=float)
        xs = df["x_psf"].to_numpy(dtype=float); ys = df["y_psf"].to_numpy(dtype=float)
        nn = df["nn_distance"].to_numpy(dtype=float)
        ext = df["is_extended"].fillna(False).to_numpy(dtype=bool)
        r_arc = np.hypot((df["ra_psf"].to_numpy(dtype=float) - CRA) * np.cos(np.deg2rad(CDEC)),
                         df["dec_psf"].to_numpy(dtype=float) - CDEC) * 3600.0
        base = ((sn > 50) & (nn > 1.0) & (xs >= 25) & (xs <= 4063) & (ys >= 25) & (ys <= 4063)
                & np.isfinite(r_arc))
        # neighbours: all finite slim centres, sorted by x for window lookup
        fin = np.isfinite(xs) & np.isfinite(ys)
        nbr_all = np.column_stack([xs[fin], ys[fin]])
        nbr_all = nbr_all[np.argsort(nbr_all[:, 0])]
        def window(cx, half=30.0):
            lo = np.searchsorted(nbr_all[:, 0], cx - half); hi = np.searchsorted(nbr_all[:, 0], cx + half)
            return nbr_all[lo:hi]
        key = f"{BASE}/1055/L2/{exp}_wfi{det:02d}_f146_cal.asdf"
        try:
            arr, meta = read_cal(key, names=("data", "dq"), nchunk=4)
        except Exception as e:
            fail_rows.append(dict(date=date, exp=exp, det=det, why=f"read_fail:{type(e).__name__}"))
            print(f"READ_FAIL date{date} {exp} det{det}: {e}", flush=True); continue
        data = np.asarray(arr["data"], dtype=float) * float(meta["njy_per_pix"])
        dq = np.asarray(arr["dq"]); scale = float(meta["njy_per_pix"])
        for ri, (rlo, rhi, rname) in enumerate(RBINS):
            rsel = base & (r_arc >= rlo) & (r_arc < rhi)
            for bi, (lo, hi) in enumerate(BINS):
                m = rsel & (mag >= lo) & (mag < hi if bi < 3 else mag <= hi)
                idx = np.where(m)[0]
                order = idx[np.lexsort((ys[idx], xs[idx]))]
                tested = kept = 0
                stat = dict(core_sat=0, bad_core=0, masked_frac=0, bad_total=0)
                for j in order:
                    if kept >= KEEP_MAX or tested >= TEST_MAX:
                        break
                    tested += 1
                    xi = int(round(float(xs[j]))); yi = int(round(float(ys[j])))
                    theta = float(rng.uniform(0, 2 * np.pi))
                    status, pay = stamp_profile(data, dq, xi, yi, window(float(xs[j])), theta)
                    if status != "kept":
                        stat[status] = stat.get(status, 0) + 1; continue
                    kept += 1
                    tot = pay["tot14"]
                    row = dict(prog=1055, filt=146, date=date, exp=exp, det=det, bin=bi + 1,
                               radial=rname, radial_idx=ri, r_arcsec=float(r_arc[j]),
                               nn_distance=float(nn[j]), is_extended=int(bool(ext[j])),
                               x_psf=float(xs[j]), y_psf=float(ys[j]), mag=float(mag[j]),
                               psf_flux=float(flux[j]), total14=tot, bkg=pay["bkg"],
                               scale_njy_per_pix=scale, masked_core=float(pay["masked_core"]),
                               offset_ok=0)
                    norm = pay["mean"] / tot
                    for k in range(S.NB):
                        row[f"sb{k}"] = float(norm[k]); row[f"mfrac{k}"] = float(pay["masked_frac"][k])
                    qn = pay["quad"] / tot; qr = pay["quad_rot"] / tot
                    for k in range(S.NB):
                        for q in range(4):
                            row[f"q{k}_{q}"] = float(qn[k, q]); row[f"qr{k}_{q}"] = float(qr[k, q])
                    ox, oy = xi + 60, yi - 60
                    if 25 <= ox <= 4063 and 25 <= oy <= 4063:
                        st_status, st_pay = stamp_profile(data, dq, ox, oy, window(float(ox)), theta)
                        if st_pay is None:
                            st = data[oy - 20:oy + 21, ox - 20:ox + 21]; sd = dq[oy - 20:oy + 21, ox - 20:ox + 21]
                            if st.shape == (41, 41):
                                valid_o = np.isfinite(st) & ((sd & 3) == 0)
                                ann = (S.G["r"] >= 17) & (S.G["r"] <= 20) & valid_o
                                if ann.sum() >= 50:
                                    bkg_o = float(np.median(st[ann]))
                                    po = S.profile_stamp(np.where(np.isfinite(st), st, 0.0) - bkg_o, valid_o)
                                    for k in range(S.NB): row[f"off{k}"] = float(po["mean"][k] / tot)
                                    row["offset_ok"] = 1
                        else:
                            for k in range(S.NB): row[f"off{k}"] = float(st_pay["mean"][k] / tot)
                            row["offset_ok"] = 1
                    star_rows.append(row)
                count_rows.append(dict(date=date, exp=exp, det=det, bin=bi + 1, radial=rname, radial_idx=ri,
                                       n_candidates=int(len(order)), n_tested=int(tested), n_kept=int(kept),
                                       n_core_sat=int(stat.get("core_sat", 0)), n_bad_core=int(stat.get("bad_core", 0)),
                                       n_masked_frac=int(stat.get("masked_frac", 0)), n_bad_total=int(stat.get("bad_total", 0))))
        print(f"date{date} {exp} det{det}: kept_cum={len(star_rows)} elapsed={time.time()-t0:.0f}s", flush=True)
        del data, dq, arr
    pd.DataFrame(star_rows).to_csv(f"{WORK}/per_star_profiles.csv", index=False)
    pd.DataFrame(count_rows).to_csv(f"{WORK}/star_counts.csv", index=False)
    pd.DataFrame(fail_rows).to_csv(f"{WORK}/read_failures.csv", index=False)
    print(f"DONE stars={len(star_rows)} failures={len(fail_rows)} elapsed={time.time()-t0:.0f}s")

if __name__ == "__main__":
    main()
