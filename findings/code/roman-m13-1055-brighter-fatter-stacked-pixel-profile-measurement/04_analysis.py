#!/usr/bin/env python3
"""Stacking, widths, growth curves, bootstrap, scramble null (C1), split
halves (C2), offset gate (C4), rotation diagnostic (C5), mandatory radial/
isolation splits (C8): frozen RULES.md recipes on per_star_profiles.csv.
Scramble slopes use frozen REAL bin design points (pre-stated mechanics).
Run on kurn."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stacklib as S

WORK = "work/muse_m13bfpixel"
SB = [f"sb{k}" for k in range(S.NB)]
BINS = [1, 2, 3, 4]
BOOT_N = 200
SCRAM_N = 200
SUBGROUPS = ["pooled", "core60", "inner60_180", "mid180_540", "outer540p", "r_ge180", "isolated", "iso_rge180"]

def slope_fit(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 3 or np.ptp(x[m]) < 1.5:
        return np.nan
    return float(np.polyfit(x[m], y[m], 1)[0])

def stack_W_from_med(med):
    W, g = S.width_from_stack(med)
    return W, g, (float(np.log(W)) if np.isfinite(W) and W > 0 else np.nan)

def median_profile(mat):
    if len(mat) == 0:
        return np.full(mat.shape[1] if mat.ndim == 2 else S.NB, np.nan)
    return np.nanmedian(mat, axis=0)

def group_slope_arrays(bin_arr, mag_arr, sb_mat, min_n=20):
    xs, ys = [], []
    for b in BINS:
        m = bin_arr == b
        if m.sum() < min_n:
            continue
        W, g, lnW = stack_W_from_med(median_profile(sb_mat[m]))
        if np.isfinite(lnW):
            xs.append(float(np.median(mag_arr[m]))); ys.append(lnW)
    return slope_fit(xs, ys)

def subgroup_mask(dfdate, name):
    if name == "pooled": return np.ones(len(dfdate), bool)
    if name == "core60": return (dfdate["radial_idx"] == 0).to_numpy()
    if name == "inner60_180": return (dfdate["radial_idx"] == 1).to_numpy()
    if name == "mid180_540": return (dfdate["radial_idx"] == 2).to_numpy()
    if name == "outer540p": return (dfdate["radial_idx"] == 3).to_numpy()
    if name == "r_ge180": return (dfdate["radial_idx"] >= 2).to_numpy()
    if name == "isolated": return (dfdate["nn_distance"] > 3.0).to_numpy()
    if name == "iso_rge180": return ((dfdate["nn_distance"] > 3.0) & (dfdate["radial_idx"] >= 2)).to_numpy()
    raise ValueError(name)

def analyse_subgroup(dfdate, name, exp_half, rng):
    mask = subgroup_mask(dfdate, name)
    sub = dfdate[mask]
    n = len(sub)
    bin_arr = sub["bin"].to_numpy(dtype=int) if n else np.array([], dtype=int)
    mag_arr = sub["mag"].to_numpy(dtype=float) if n else np.array([])
    sb_mat = sub[SB].to_numpy(dtype=float) if n else np.empty((0, S.NB))
    bin_info = {}
    for b in BINS:
        m = bin_arr == b
        med = median_profile(sb_mat[m]) if m.any() else np.full(S.NB, np.nan)
        mean = np.nanmean(sb_mat[m], axis=0) if m.any() else np.full(S.NB, np.nan)
        W, g, lnW = stack_W_from_med(med)
        bin_info[b] = dict(n=int(m.sum()), W=W, lnW=lnW, growth=g, med=med, mean=mean,
                           measured=bool(m.sum() >= 20 and np.isfinite(lnW)),
                           mag_med=float(np.median(mag_arr[m])) if m.any() else np.nan,
                           med_masked_core=float(np.median(sub["masked_core"].to_numpy(dtype=float)[m])) if m.any() else np.nan)
    meas = [b for b in BINS if bin_info[b]["measured"]]
    xs = [bin_info[b]["mag_med"] for b in meas]; ys = [bin_info[b]["lnW"] for b in meas]
    b_slope = slope_fit(xs, ys)
    span = (max(xs) - min(xs)) if len(xs) >= 2 else np.nan
    # bootstrap
    boot_slopes = []; boot_dlnW = []
    for _ in range(BOOT_N):
        bx, by = [], []
        for b in meas:
            pos = np.where(bin_arr == b)[0]
            samp = rng.integers(0, len(pos), len(pos))
            idx = pos[samp]
            W, g, lnW = stack_W_from_med(median_profile(sb_mat[idx]))
            bx.append(float(np.median(mag_arr[idx]))); by.append(lnW)
        bs = slope_fit(bx, by)
        if np.isfinite(bs): boot_slopes.append(bs)
        if len(by) >= 2 and np.isfinite(by[0]) and np.isfinite(by[-1]):
            boot_dlnW.append(by[0] - by[-1])
    se_slope = float(np.std(boot_slopes)) if boot_slopes else np.nan
    dlnW = float(ys[0] - ys[-1]) if len(ys) >= 2 else np.nan
    se_dlnW = float(np.std(boot_dlnW)) if boot_dlnW else np.nan
    # C2 halves
    halves = []
    if n:
        half_arr = sub["exp"].map(exp_half).to_numpy()
        for h in (0, 1):
            m = half_arr == h
            halves.append(group_slope_arrays(bin_arr[m], mag_arr[m], sb_mat[m]) if m.any() else np.nan)
    else:
        halves = [np.nan, np.nan]
    # C1 scramble within (det,exp,radial_idx) cells; REAL design points frozen
    scr = []
    if n and meas:
        cells = {}
        keys = list(zip(sub["det"].tolist(), sub["exp"].tolist(), sub["radial_idx"].tolist()))
        for i, k in enumerate(keys):
            cells.setdefault(k, []).append(i)
        cell_pos = [np.array(v) for v in cells.values()]
        xs_fixed = xs
        for s in range(SCRAM_N):
            perm = bin_arr.copy()
            for pos in cell_pos:
                if len(pos) > 1:
                    perm[pos] = rng.permutation(bin_arr[pos])
            ys_p = []
            for b in meas:
                m = perm == b
                if m.any():
                    W, g, lnW = stack_W_from_med(median_profile(sb_mat[m])); ys_p.append(lnW)
                else:
                    ys_p.append(np.nan)
            bs = slope_fit(xs_fixed, ys_p)
            if np.isfinite(bs): scr.append(bs)
    scr_sd = float(np.std(scr)) if scr else np.nan
    scr_p99 = float(np.percentile(np.abs(scr), 99)) if scr else np.nan
    # C4 offset
    off_ratios = []
    faint_med = bin_info[4]["med"] if bin_info[4]["n"] else np.full(S.NB, np.nan)
    if n and (sub["bin"] == 4).any() and "off0" in sub:
        off_mat_all = sub[[f"off{k}" for k in range(S.NB)]].to_numpy(dtype=float)
        ok_arr = (sub["offset_ok"] == 1).to_numpy() if "offset_ok" in sub else np.zeros(n, bool)
        for b in meas:
            m = (bin_arr == b) & ok_arr
            if m.sum():
                offmed = np.nanmedian(off_mat_all[m], axis=0)
                for k in range(3):
                    if np.isfinite(faint_med[k]) and faint_med[k] > 0:
                        off_ratios.append(float(offmed[k] / faint_med[k]))
    off_max = float(np.max(np.abs(off_ratios))) if off_ratios else np.nan
    off_pass = bool(np.isfinite(off_max) and off_max < 0.05)
    # C5 rotation (pooled diagnostic computed for every subgroup as-is)
    rot_rms = {}
    for nm, pref in (("aligned", "q"), ("rotated", "qr")):
        m = np.isin(bin_arr, [1, 2, 4]) if n else np.array([], bool)
        if n and m.any():
            cols = [f"{pref}{k}_{q}" for k in (2, 3, 4) for q in range(4)]
            M = np.nanmedian(sub[cols].to_numpy(dtype=float)[m], axis=0).reshape(3, 4)
            vals = M - np.nanmean(M, axis=1, keepdims=True)
            rot_rms[nm] = float(np.sqrt(np.nanmean(vals ** 2))) if np.isfinite(vals).any() else np.nan
        else:
            rot_rms[nm] = np.nan
    def gslope(gi):
        if len(meas) < 3: return np.nan
        return slope_fit(xs, [bin_info[b]["growth"][gi] for b in meas])
    g25 = gslope(1); g5 = gslope(3)
    bright = meas[0] if meas else None; faint = meas[-1] if meas else None
    dG5 = float(bin_info[bright]["growth"][3] - bin_info[faint]["growth"][3]) if bright and faint else np.nan
    # per-detector descriptive slopes (pooled in widths; recorded per subgroup too)
    det_slopes = {}
    if n:
        det_arr = sub["det"].to_numpy(dtype=int)
        for det in sorted(np.unique(det_arr).tolist()):
            dxs, dys = [], []
            for b in BINS:
                m = (bin_arr == b) & (det_arr == det)
                if m.sum() >= 8:
                    W, g, lnW = stack_W_from_med(median_profile(sb_mat[m]))
                    if np.isfinite(lnW):
                        dxs.append(float(np.median(mag_arr[m]))); dys.append(lnW)
            det_slopes[int(det)] = slope_fit(dxs, dys)
    result = dict(subgroup=name, n_stars=int(n), n_bins_measured=len(meas),
                  bins_measured=";".join(str(b) for b in meas), mag_span=span,
                  b_lnW=b_slope, se_boot_slope=se_slope, dlnW_bf=dlnW, se_dlnW=se_dlnW,
                  W_bright=bin_info[bright]["W"] if bright else np.nan,
                  W_faint=bin_info[faint]["W"] if faint else np.nan,
                  scramble_sd=scr_sd, scramble_abs_p99=scr_p99, n_scramble=len(scr),
                  half0=halves[0], half1=halves[1], g25_slope=g25, g5_slope=g5, dG5_bf=dG5,
                  offset_max_ratio=off_max, offset_pass=off_pass,
                  rot_rms_aligned=rot_rms.get("aligned", np.nan), rot_rms_rotated=rot_rms.get("rotated", np.nan),
                  det_slopes=";".join(f"{d}:{v:.4f}" if np.isfinite(v) else f"{d}:nan" for d, v in sorted(det_slopes.items())),
                  n_det_slopes=int(sum(1 for v in det_slopes.values() if np.isfinite(v))))
    return result, bin_info

def main():
    os.makedirs(WORK, exist_ok=True)
    df = pd.read_csv(f"{WORK}/per_star_profiles.csv") if os.path.exists(f"{WORK}/per_star_profiles.csv") else pd.DataFrame()
    counts = pd.read_csv(f"{WORK}/star_counts.csv")
    planted = pd.read_csv(f"{WORK}/planted.csv")
    planted_pass = bool(len(planted) >= 2 and abs(planted["slope_recovered"].iloc[0] + 0.025) <= 0.0075
                        and abs(planted["slope_recovered"].iloc[1]) < 0.0075
                        and planted["dG5_bf"].iloc[0] < 0)
    rng = np.random.default_rng(20261214)
    stacks = []; growth_rows = []; splits = []
    dates = sorted(counts["date"].unique().tolist())
    pooled_by_date = {}
    for date in dates:
        exp_sorted = sorted(counts[counts["date"] == date]["exp"].unique())
        exp_half = {e: i % 2 for i, e in enumerate(exp_sorted)}
        dfdate = df[df["date"] == date] if len(df) else df
        for name in SUBGROUPS:
            res, bin_info = analyse_subgroup(dfdate, name, exp_half, rng)
            res2 = dict(date=int(date)); res2.update(res); splits.append(res2)
            if name == "pooled":
                pooled_by_date[int(date)] = res
            for b in BINS:
                bi = bin_info[b]
                for k in range(S.NB):
                    stacks.append(dict(date=int(date), subgroup=name, bin=b, k=k, sb_edge=S.EDGES[k + 1],
                                       sb_med=float(bi["med"][k]), sb_mean=float(bi["mean"][k]), n_stars=bi["n"]))
                for gi, rn in enumerate([1.5, 2.5, 3.5, 5, 7, 10]):
                    growth_rows.append(dict(date=int(date), subgroup=name, bin=b, r_edge=rn,
                                            G=float(bi["growth"][gi]) if np.isfinite(bi["growth"][gi]) else np.nan, n_stars=bi["n"]))
            print(date, name, res["bins_measured"], f"b={res['b_lnW']}", f"n={res['n_stars']}", flush=True)
    splits_df = pd.DataFrame(splits)
    # widths.csv = pooled per date + frozen gate incl C8
    widths = []
    for date in dates:
        date = int(date)
        p = pooled_by_date[date]
        def sub_b(sname):
            r = splits_df[(splits_df["date"] == date) & (splits_df["subgroup"] == sname)]
            return float(r["b_lnW"].iloc[0]) if len(r) else np.nan
        b_rge = sub_b("r_ge180"); b_iso = sub_b("isolated")
        c8_pass = bool(np.isfinite(b_rge) and b_rge < 0 and np.isfinite(b_iso) and b_iso < 0)
        span_ok = bool(np.isfinite(p["mag_span"]) and p["mag_span"] >= 2.0)
        gate = bool(np.isfinite(p["b_lnW"]) and p["b_lnW"] < 0 and np.isfinite(p["scramble_abs_p99"])
                    and abs(p["b_lnW"]) > p["scramble_abs_p99"] and np.isfinite(p["scramble_sd"])
                    and abs(p["b_lnW"]) > 3 * p["scramble_sd"] and span_ok
                    and np.isfinite(p["dlnW_bf"]) and p["dlnW_bf"] > 0.04
                    and np.isfinite(p["se_dlnW"]) and p["dlnW_bf"] > 3 * p["se_dlnW"]
                    and all(np.isfinite(h) and h < 0 for h in (p["half0"], p["half1"]))
                    and p["offset_pass"] and planted_pass and c8_pass)
        status = "STACKED_BF_SIGNAL" if gate else ("NOT_MEASURED" if not np.isfinite(p["b_lnW"]) else "MEASURED_NOT_ATTRIBUTED")
        w = dict(date=date); w.update(p)
        w.update(dict(b_rge180=b_rge, b_isolated=b_iso, c8_pass=c8_pass, planted_pass=planted_pass, status=status, gate_pass=gate))
        widths.append(w)
    widths_df = pd.DataFrame(widths)
    splits_df.to_csv(f"{WORK}/radial_splits.csv", index=False)
    widths_df.to_csv(f"{WORK}/widths.csv", index=False)
    pd.DataFrame(stacks).to_csv(f"{WORK}/stacks.csv", index=False)
    pd.DataFrame(growth_rows).to_csv(f"{WORK}/growth.csv", index=False)
    splits_df.to_csv(f"{WORK}/controls.csv", index=False)
    print("ANALYSIS_DONE planted_pass=", planted_pass)
    print(widths_df[["date", "status", "b_lnW", "b_rge180", "b_isolated", "c8_pass"]].to_string())

if __name__ == "__main__":
    main()
