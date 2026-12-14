#!/usr/bin/env python3
"""Stacking, widths, growth curves, bootstrap, scramble null (C1), split halves
(C2), offset gate (C4, faintest measured bin reference), rotation diagnostic
(C5), C8 nn>3 sensitivity, frozen gate: RULES.md recipes applied to
per_star_profiles.csv. Groups: sf0-sf5 F146 + ALL_F146 (gated, overlapping)
and 7 other-filter single-exposure descriptive groups. Run on kurn."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stacklib as S

WORK = "work/muse_bulgebfpixel"
SB = [f"sb{k}" for k in range(S.NB)]
BINS = [1, 2, 3, 4]
BOOT_N = 200
SCRAM_N = 200

def slope_fit(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 3 or np.ptp(x[m]) < 1.5:
        return np.nan
    return float(np.polyfit(x[m], y[m], 1)[0])

def stack_W(dfbin):
    if len(dfbin) == 0:
        return np.nan, np.full(6, np.nan), np.nan
    med = np.nanmedian(dfbin[SB].to_numpy(dtype=float), axis=0)
    W, g = S.width_from_stack(med)
    return W, g, (float(np.log(W)) if np.isfinite(W) and W > 0 else np.nan)

def group_slope(df):
    xs, ys = [], []
    for b in BINS:
        sub = df[df["bin"] == b]
        if len(sub) < 20:
            continue
        W, g, lnW = stack_W(sub)
        if np.isfinite(lnW):
            xs.append(float(np.median(sub["mag"]))); ys.append(lnW)
    return slope_fit(xs, ys)

def exp_parity(gdf, kind_group):
    """exp -> 0/1 parity sorted by start (within sf for ALL_F146)."""
    half = {}
    if kind_group == "gated_all":
        for sf, sub in gdf.groupby("sf"):
            exps = sorted(sub.groupby("exp")["start"].min().items(), key=lambda kv: kv[1])
            for i, (e, _) in enumerate(exps):
                half[e] = i % 2
    else:
        exps = sorted(gdf.groupby("exp")["start"].min().items(), key=lambda kv: kv[1]) if len(gdf) else []
        for i, (e, _) in enumerate(exps):
            half[e] = i % 2
    return half

def main():
    os.makedirs(WORK, exist_ok=True)
    _pf = f"{WORK}/per_star_profiles.csv"
    if os.path.exists(_pf) and os.path.getsize(_pf) > 0:
        try:
            df = pd.read_csv(_pf)
        except Exception:
            df = pd.DataFrame()
    else:
        df = pd.DataFrame()
    if len(df) == 0 and "sf" not in df.columns:
        _cols = (["sf", "kind", "filt", "exp", "start", "det", "bin", "mag", "nn_distance",
                  "masked_core", "offset_ok"] + SB
                 + [f"off{k}" for k in range(S.NB)]
                 + [f"q{k}_{q}" for k in range(S.NB) for q in range(4)]
                 + [f"qr{k}_{q}" for k in range(S.NB) for q in range(4)])
        df = pd.DataFrame(columns=_cols)
    counts = pd.read_csv(f"{WORK}/star_counts.csv")
    planted = pd.read_csv(f"{WORK}/planted.csv")
    planted_pass = bool(len(planted) >= 2 and abs(planted["slope_recovered"].iloc[0] + 0.025) <= 0.0075
                        and abs(planted["slope_recovered"].iloc[1]) < 0.0075
                        and planted["dG5_bf"].iloc[0] < 0)
    rng = np.random.default_rng(20261214)
    stacks = []; widths = []; growth_rows = []; control_rows = []

    groups = []  # (name, filt, sf_filter_or_None, kind_group, gate_eligible)
    for sf in range(6):
        groups.append((f"sf{sf}_F146", "F146", sf, "gated_sf", True))
    groups.append(("ALL_F146", "F146", None, "gated_all", True))
    other_filts = sorted(counts[counts["filt"] != "F146"]["filt"].unique()) if len(counts) else []
    for f in other_filts:
        groups.append((f"other_{f}", f, 2, "descriptive_other", False))

    for gname, filt, sf_filter, kind_group, gate_eligible in groups:
        if len(df):
            gdf = df[df["filt"] == filt] if sf_filter is None else df[(df["filt"] == filt) & (df["sf"] == sf_filter)]
        else:
            gdf = df
        half = exp_parity(gdf, kind_group) if len(gdf) else {}
        bin_info = {}
        for b in BINS:
            sub = gdf[gdf["bin"] == b] if len(gdf) else gdf
            n = len(sub)
            med = np.nanmedian(sub[SB].to_numpy(dtype=float), axis=0) if n else np.full(S.NB, np.nan)
            mean = np.nanmean(sub[SB].to_numpy(dtype=float), axis=0) if n else np.full(S.NB, np.nan)
            W, g, lnW = stack_W(sub)
            measured = n >= 20 and np.isfinite(lnW)
            bin_info[b] = dict(n=n, W=W, lnW=lnW, growth=g, measured=measured,
                               mag_med=float(np.median(sub["mag"])) if n else np.nan,
                               med_masked_core=float(np.median(sub["masked_core"])) if n else np.nan)
            for k in range(S.NB):
                stacks.append(dict(group=gname, kind=kind_group, filt=filt, det="pooled", bin=b, k=k,
                                   sb_edge=float(S.EDGES[k + 1]), sb_med=float(med[k]), sb_mean=float(mean[k]),
                                   n_stars=int(n)))
            for gi, rn in enumerate([1.5, 2.5, 3.5, 5, 7, 10]):
                growth_rows.append(dict(group=gname, kind=kind_group, filt=filt, det="pooled", bin=b,
                                        r_edge=rn, G=float(g[gi]) if np.isfinite(g[gi]) else np.nan, n_stars=int(n)))
            for det in sorted(gdf["det"].unique()) if len(gdf) and n else []:
                subd = sub[sub["det"] == det]
                Wd, gd, lnWd = stack_W(subd)
                growth_rows.append(dict(group=gname, kind=kind_group, filt=filt, det=int(det), bin=b,
                                        r_edge=5.0, G=float(gd[3]) if np.isfinite(gd[3]) else np.nan,
                                        n_stars=int(len(subd))))
        meas = [b for b in BINS if bin_info[b]["measured"]]
        xs = [bin_info[b]["mag_med"] for b in meas]; ys = [bin_info[b]["lnW"] for b in meas]
        b_slope = slope_fit(xs, ys)
        span = (max(xs) - min(xs)) if len(xs) >= 2 else np.nan
        boot_slopes = []; boot_dlnW = []
        bright = meas[0] if meas else None; faint = meas[-1] if meas else None
        for _ in range(BOOT_N):
            bx, by = [], []
            for b in meas:
                sub = gdf[gdf["bin"] == b]
                samp = sub.iloc[rng.integers(0, len(sub), len(sub))]
                W, g, lnW = stack_W(samp)
                bx.append(float(np.median(samp["mag"]))); by.append(lnW)
            bs = slope_fit(bx, by)
            if np.isfinite(bs):
                boot_slopes.append(bs)
            if len(by) >= 2 and np.isfinite(by[0]) and np.isfinite(by[-1]):
                boot_dlnW.append(by[0] - by[-1])
        se_slope = float(np.std(boot_slopes)) if boot_slopes else np.nan
        dlnW = float(ys[0] - ys[-1]) if len(ys) >= 2 else np.nan
        se_dlnW = float(np.std(boot_dlnW)) if boot_dlnW else np.nan
        halves = []
        for h in (0, 1):
            subh = gdf[gdf["exp"].map(half) == h] if len(gdf) else gdf
            halves.append(group_slope(subh) if len(subh) else np.nan)
        scr = []
        if len(gdf) and meas:
            xs_fixed = [bin_info[b]["mag_med"] for b in meas]
            for s in range(SCRAM_N):
                lab = gdf["bin"].to_numpy().copy()
                perm = lab.copy()
                for _, idx in gdf.groupby(["sf", "det", "exp"]).groups.items():
                    pos = gdf.index.get_indexer(idx)
                    perm[pos] = rng.permutation(lab[pos])
                tmp = gdf.assign(bin=perm)
                ys_p = []
                for b in meas:
                    subp = tmp[tmp["bin"] == b]
                    Wp, gp, lnWp = stack_W(subp) if len(subp) else (np.nan, None, np.nan)
                    ys_p.append(lnWp)
                bs = slope_fit(xs_fixed, ys_p)
                if np.isfinite(bs):
                    scr.append(bs)
        scr_sd = float(np.std(scr)) if scr else np.nan
        scr_p99 = float(np.percentile(np.abs(scr), 99)) if scr else np.nan
        # C4 offset gate vs faintest measured bin stack
        off_ratios = []
        if faint is not None and bin_info[faint]["n"]:
            faint_med = np.nanmedian(gdf[gdf["bin"] == faint][SB].to_numpy(dtype=float), axis=0)
            for b in meas:
                sub = gdf[(gdf["bin"] == b) & (gdf["offset_ok"] == 1)] if len(gdf) else gdf
                if len(sub) and "off0" in sub:
                    offmed = np.nanmedian(sub[[f"off{k}" for k in range(S.NB)]].to_numpy(dtype=float), axis=0)
                    for k in range(3):
                        if np.isfinite(faint_med[k]) and faint_med[k] > 0:
                            off_ratios.append(float(offmed[k] / faint_med[k]))
        off_max = float(np.max(np.abs(off_ratios))) if off_ratios else np.nan
        off_pass = bool(np.isfinite(off_max) and off_max < 0.05)
        # C5 rotation diagnostic
        rot_rms = {}
        rot_bins = sorted(set([1, 2] + ([faint] if faint is not None else [])))
        for name, pref in (("aligned", "q"), ("rotated", "qr")):
            sub = gdf[gdf["bin"].isin(rot_bins)] if len(gdf) else gdf
            if len(sub):
                cols = [f"{pref}{k}_{q}" for k in (2, 3, 4) for q in range(4)]
                M = np.nanmedian(sub[cols].to_numpy(dtype=float), axis=0).reshape(3, 4)
                vals = M - np.nanmean(M, axis=1, keepdims=True)
                rot_rms[name] = float(np.sqrt(np.nanmean(vals ** 2))) if np.isfinite(vals).any() else np.nan
            else:
                rot_rms[name] = np.nan
        # per-detector descriptive slopes (bins n>=8)
        det_slopes = {}
        for det in sorted(gdf["det"].unique()) if len(gdf) else []:
            dxs, dys = [], []
            for b in BINS:
                sub = gdf[(gdf["bin"] == b) & (gdf["det"] == det)]
                if len(sub) >= 8:
                    W, g, lnW = stack_W(sub)
                    if np.isfinite(lnW):
                        dxs.append(float(np.median(sub["mag"]))); dys.append(lnW)
            det_slopes[int(det)] = slope_fit(dxs, dys)
        # C8 nn>3 sensitivity (ALL_F146 only)
        c8_b = np.nan; c8_n = 0; c8_bins = ""
        if kind_group == "gated_all" and len(gdf):
            sub3 = gdf[gdf["nn_distance"] > 3.0]
            c8_n = int(len(sub3))
            xs3, ys3, bs3 = [], [], []
            for b in BINS:
                s3 = sub3[sub3["bin"] == b]
                if len(s3) >= 20:
                    W, g, lnW = stack_W(s3)
                    if np.isfinite(lnW):
                        xs3.append(float(np.median(s3["mag"]))); ys3.append(lnW); bs3.append(b)
            c8_b = slope_fit(xs3, ys3); c8_bins = ";".join(str(b) for b in bs3)
        def gslope(gi):
            if len(meas) < 3:
                return np.nan
            return slope_fit(xs, [bin_info[b]["growth"][gi] for b in meas])
        g25 = gslope(1); g5 = gslope(3)
        dG5 = float(bin_info[bright]["growth"][3] - bin_info[faint]["growth"][3]) if bright and faint else np.nan
        span_ok = bool(np.isfinite(span) and span >= 2.0)
        gate = bool(gate_eligible and np.isfinite(b_slope) and b_slope < 0 and np.isfinite(scr_p99)
                    and abs(b_slope) > scr_p99 and np.isfinite(scr_sd) and abs(b_slope) > 3 * scr_sd
                    and span_ok and np.isfinite(dlnW) and dlnW > 0.04 and np.isfinite(se_dlnW)
                    and dlnW > 3 * se_dlnW and all(np.isfinite(h) and h < 0 for h in halves)
                    and off_pass and planted_pass)
        if gate:
            status = "STACKED_BF_SIGNAL"
        elif not np.isfinite(b_slope):
            status = "NOT_MEASURED"
        else:
            status = "MEASURED_NOT_ATTRIBUTED"
        gate_note = "" if gate_eligible else "NOT_MEASURED_single_exposure_descriptive"
        widths.append(dict(group=gname, kind=kind_group, filt=filt, gate_eligible=gate_eligible,
                           gate_note=gate_note, n_stars=int(len(gdf)), n_bins_measured=len(meas),
                           bins_measured=";".join(str(b) for b in meas), mag_span=span,
                           b_lnW=b_slope, se_boot_slope=se_slope, dlnW_bf=dlnW, se_dlnW=se_dlnW,
                           W_bright=bin_info[bright]["W"] if bright else np.nan,
                           W_faint=bin_info[faint]["W"] if faint else np.nan,
                           scramble_sd=scr_sd, scramble_abs_p99=scr_p99, n_scramble=len(scr),
                           half0=halves[0], half1=halves[1], g25_slope=g25, g5_slope=g5, dG5_bf=dG5,
                           offset_max_ratio=off_max, offset_pass=off_pass,
                           rot_rms_aligned=rot_rms.get("aligned", np.nan),
                           rot_rms_rotated=rot_rms.get("rotated", np.nan),
                           c8_nn3_b=c8_b, c8_nn3_n=c8_n, c8_nn3_bins=c8_bins,
                           det_slopes=";".join(f"{d}:{v:.4f}" if np.isfinite(v) else f"{d}:nan" for d, v in sorted(det_slopes.items())),
                           planted_pass=planted_pass, status=status, gate_pass=gate))
        control_rows.append(dict(group=gname, kind=kind_group, filt=filt, b_lnW=b_slope,
                                 scramble_sd=scr_sd, scramble_abs_p99=scr_p99, n_scramble=len(scr),
                                 half0=halves[0], half1=halves[1], offset_max_ratio=off_max,
                                 offset_pass=off_pass, rot_rms_aligned=rot_rms.get("aligned", np.nan),
                                 rot_rms_rotated=rot_rms.get("rotated", np.nan),
                                 g25_slope=g25, g5_slope=g5, dG5_bf=dG5,
                                 c8_nn3_b=c8_b, c8_nn3_n=c8_n, c8_nn3_bins=c8_bins,
                                 status=status, gate_pass=gate))
        print(gname, status, f"b={b_slope}", f"n={len(gdf)}", flush=True)
    pd.DataFrame(stacks).to_csv(f"{WORK}/stacks.csv", index=False)
    pd.DataFrame(widths).to_csv(f"{WORK}/widths.csv", index=False)
    pd.DataFrame(growth_rows).to_csv(f"{WORK}/growth.csv", index=False)
    pd.DataFrame(control_rows).to_csv(f"{WORK}/controls.csv", index=False)
    print("ANALYSIS_DONE planted_pass=", planted_pass)

if __name__ == "__main__":
    main()
