"""muse_1043gain 01_census: Stage A grid census (RULES.md frozen 2026-12-14T15:56Z).

Read-only reuse of the complete muse_1043skyflat sample (432 det-exposures,
24 exposures, 6 dates, 3 epochs, 36 (1043,filt,det) groups). Computes the
frozen per-group segment-step statistics on both axes + bright variant,
the epoch-stability statistics (r_cross_min, r_within_median), the C1
block-shuffle null (20 realisations per measurable group, seed includes
the realisation index), cross-detector/cross-filter correlations, the
chronological-split diagnostic, verdicts under the frozen gates, and the
leave-one-detector-out control. No network access; writes only under
work/muse_1043gain/.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gain1043_lib as L

W = "work/muse_1043gain"
KSW = "work/muse_1043skyflat"
PROG = 1043


def p95(x):
    x = np.array(x, float)
    x = x[np.isfinite(x)]
    return float(np.percentile(x, 95)) if len(x) else np.nan


def main():
    os.makedirs(W, exist_ok=True)
    fr = pd.read_csv(f"{KSW}/frames_new.csv", dtype={"exp": str})
    frames = fr[(fr["status"] == "OK")].copy()
    frames["badq_s"] = frames["badq"].fillna("").astype(str).str.strip()
    frames = frames[frames["badq_s"] != "BADQ"]
    frames = frames.sort_values(["prog", "filt", "det", "date", "start", "exp"]).reset_index(drop=True)
    frames["gfi"] = np.arange(len(frames))
    print(f"frames: {len(frames)} det-exposures, "
          f"{frames.groupby(['prog', 'filt', 'det']).ngroups} groups", flush=True)

    rows, store = [], {}
    for (prog, filt, det), g in frames.groupby(["prog", "filt", "det"], sort=True):
        g = g.sort_values(["date", "start", "exp"])
        rec = dict(prog=int(prog), filt=str(filt), det=str(det))
        recs = g.to_dict("records")
        date_epoch = {}
        for r in recs:
            date_epoch[str(r["date"])] = str(r["epoch"])
        df_f, df_G, G_list = L.load_group_frames(recs)
        col = L.group_pipeline(df_f, "col", date_epoch)
        row = L.group_pipeline(df_f, "row", date_epoch)
        df_fb, _, _ = L.load_group_frames(recs, key="Gb")
        bri = L.group_pipeline(df_fb, "col", date_epoch)
        rec.update(n_dates=col["n_dates"], n_epochs=col["n_epochs"],
                   n_bound=col["n_bound"], measurable=bool(col["measurable"]),
                   stepRMS=col["stepRMS"], stepRMS_raw=col["stepRMS_raw"],
                   r_cross_min=col["r_cross_min"], r_within_median=col["r_within_median"],
                   r_split_chron=col["r_split"],
                   rowStepRMS=row["stepRMS"], row_n_bound=row["n_bound"],
                   stepRMS_bright=bri["stepRMS"], r_cross_min_bright=bri["r_cross_min"],
                   r_within_median_bright=bri["r_within_median"],
                   r_split_bright_chron=bri["r_split"],
                   bright_measurable=bool(bri["measurable"]))
        for e in ("E1", "E2", "E3"):
            rec[f"r_within_{e}"] = col["r_within"].get(e, np.nan)
        for pair in ("E1E2", "E1E3", "E2E3"):
            rec[f"r_cross_{pair}"] = col["r_cross"].get(pair, np.nan)
        # C1 shuffle null (20 realisations, col + row, incl. epoch stats)
        gfi = g["gfi"].to_numpy()
        sh_rms, sh_row, sh_rc, sh_rw, sh_rs, sh_SL = [], [], [], [], [], []
        if col["measurable"]:
            for real in range(L.N_SHUF):
                dsh = {}
                for i, r in enumerate(recs):
                    dsh.setdefault(str(r["date"]), []).append(
                        L.shuffled_f(G_list[i], L.SEED + 1000 * real + int(gfi[i])))
                pc = L.group_pipeline(dsh, "col", date_epoch)
                pr = L.group_pipeline(dsh, "row", date_epoch)
                sh_rms.append(pc["stepRMS"] if pc["measurable"] else np.nan)
                sh_row.append(pr["stepRMS"] if pr["measurable"] else np.nan)
                sh_rc.append(pc["r_cross_min"])
                sh_rw.append(pc["r_within_median"])
                sh_rs.append(pc["r_split"])
                sh_SL.append(pc["SL"])
        sh_rms = np.array(sh_rms, float); sh_row = np.array(sh_row, float)
        sh_rc = np.array(sh_rc, float); sh_rw = np.array(sh_rw, float)
        sh_rs = np.array(sh_rs, float)
        sh_SL = np.array(sh_SL, float) if len(sh_SL) else np.full((0, 31), np.nan)
        rec.update(shuf_med=float(np.nanmedian(sh_rms)) if len(sh_rms) else np.nan,
                   r_cross_sh_p95=p95(sh_rc), r_within_sh_p95=p95(sh_rw),
                   r_split_sh_p95=p95(sh_rs),
                   row_shuf_med=float(np.nanmedian(sh_row)) if len(sh_row) else np.nan)
        with np.errstate(invalid="ignore"):
            sig_sh = np.nanstd(sh_SL, axis=0) if sh_SL.shape[0] else np.full(31, np.nan)
        SL, vb = col["SL"], col["valid_b"]
        if vb.any() and np.isfinite(SL[vb]).any():
            k = int(np.nanargmax(np.abs(np.where(vb, SL, np.nan))))
            rec.update(max_abs_SL=float(abs(SL[k])), max_boundary=k,
                       max_z=float(SL[k] / col["SE"][k]) if col["SE"][k] > 0 else np.nan)
        rows.append(rec)
        key = f"{int(prog)}_{filt}_{det}"
        spd = col.get("SL_perdate") or {}
        spd_mat = np.stack([spd[d] for d in col["dates_used"]]) if col["dates_used"] else np.full((0, 31), np.nan)
        store[key] = dict(SL=SL, SE=col["SE"], sigma_sh=sig_sh, valid_b=vb,
                          L=col["L"], Pbar=col["Pbar"], rawSL=col["rawSL"],
                          SL_early=col["SL_early"], SL_late=col["SL_late"],
                          SLd=col["SLd"] if col["SLd"] is not None else np.full((0, 31), np.nan),
                          SL_perdate=spd_mat,
                          SL_E1=col["SL_epoch"].get("E1", np.full(31, np.nan)),
                          SL_E2=col["SL_epoch"].get("E2", np.full(31, np.nan)),
                          SL_E3=col["SL_epoch"].get("E3", np.full(31, np.nan)),
                          dates=np.array(col["dates_used"], dtype="<U16"),
                          SL_bright=bri["SL"], rowSL=row["SL"],
                          row_stepRMS=row["stepRMS"], row_valid_b=row["valid_b"],
                          stepRMS_sh=sh_rms, r_cross_sh=sh_rc, r_within_sh=sh_rw,
                          r_split_sh=sh_rs, row_stepRMS_sh=sh_row, SL_sh=sh_SL,
                          r_cross_min=col["r_cross_min"], r_within_median=col["r_within_median"],
                          r_split_chron=col["r_split"], stepRMS=col["stepRMS"])
        print(f"{key}: meas={rec['measurable']} stepRMS={rec['stepRMS']:.3e} "
              f"shuf={rec['shuf_med']:.3e} rcross={rec['r_cross_min']:+.3f} "
              f"rwithin={rec['r_within_median']:+.3f}", flush=True)
    cen = pd.DataFrame(rows)

    def slv(r):
        s = store[f"{int(r.prog)}_{r.filt}_{r.det}"]
        return s["SL"], s["valid_b"]

    xd, xf = [], []
    for r in cen.itertuples():
        s1, v1 = slv(r)
        cxd, cxf = [], []
        for r2 in cen.itertuples():
            if r2.filt == r.filt and r2.det != r.det and r2.prog == r.prog:
                s2, v2 = slv(r2)
                c = L.pear(np.where(v1 & v2, s1, np.nan), np.where(v1 & v2, s2, np.nan))
                if np.isfinite(c):
                    cxd.append(c)
            if r2.det == r.det and r2.filt != r.filt and r2.prog == r.prog:
                s2, v2 = slv(r2)
                c = L.pear(np.where(v1 & v2, s1, np.nan), np.where(v1 & v2, s2, np.nan))
                if np.isfinite(c):
                    cxf.append(c)
        xd.append(float(np.nanmedian(cxd)) if cxd else np.nan)
        xf.append(float(np.nanmedian(cxf)) if cxf else np.nan)
    cen["r_xdet"] = xd
    cen["r_xfilt"] = xf

    # frozen gates (kepgain numbers; gate 2 = epoch stability, both parts)
    cen["gate1"] = cen["stepRMS"] > 2 * cen["shuf_med"]
    cen["gate2a"] = (cen["r_cross_min"] >= 0.5) & (cen["r_cross_min"] > cen["r_cross_sh_p95"])
    cen["gate2b"] = (cen["r_within_median"] >= 0.5) & (cen["r_within_median"] > cen["r_within_sh_p95"])
    cen["gate2"] = cen["gate2a"] & cen["gate2b"]
    cen["gate3"] = cen["stepRMS"] >= 1.5 * cen["rowStepRMS"]
    cen["gate4"] = (cen["bright_measurable"] &
                    (cen["stepRMS_bright"] >= 0.5 * cen["stepRMS"]) &
                    (cen["r_cross_min_bright"] >= 0.5) &
                    (cen["r_within_median_bright"] >= 0.5))
    for gg in ["gate1", "gate2a", "gate2b", "gate2", "gate3", "gate4"]:
        cen[gg] = cen[gg].fillna(False)
    cen["verdict"] = np.where(~cen["measurable"], "UNMEASURABLE",
                       np.where(cen["gate1"] & cen["gate2"] & cen["gate3"] & cen["gate4"],
                                "STEP-PATTERN", "NO-STEP-PATTERN"))
    cen["near_miss"] = (cen["measurable"] & cen["gate1"] & cen["gate2"] & cen["gate3"]
                        & ~cen["bright_measurable"])
    cen["classification"] = ""
    sp = cen["verdict"] == "STEP-PATTERN"
    cen.loc[sp & ((cen["r_cross_min"] - cen["r_xdet"]) >= 0.2), "classification"] = "DETECTOR-SPECIFIC"
    cen.loc[sp & (cen["classification"] == "") & (cen["r_xdet"] >= cen["r_cross_min"] - 0.05),
            "classification"] = "FIELD-COMMON"
    cen.loc[sp & (cen["classification"] == ""), "classification"] = "ORIGIN-UNRESOLVED"
    cen["flag_filter_common"] = cen["r_xfilt"] >= 0.5

    loo = []
    for d in range(1, 19):
        det = f"wfi{d:02d}"
        sub = cen[cen["det"] != det]
        loo.append((det, int((sub["verdict"] == "STEP-PATTERN").sum())))
    loo_min = min(v for _, v in loo); loo_max = max(v for _, v in loo)

    cen.to_csv(f"{W}/census.csv", index=False)
    flat = {}
    for key, d in store.items():
        for k2, v in d.items():
            flat[f"{key}__{k2}"] = v
    np.savez_compressed(f"{W}/step_store.npz", **flat)

    n_meas = int(cen["measurable"].sum()); n_sp = int(sp.sum())
    m = cen[cen["measurable"]]
    lines = []
    lines.append("muse_1043gain Stage A census (frozen RULES 2026-12-14T15:56Z)")
    lines.append(f"frames: {len(frames)} det-exposures; groups: {len(cen)}")
    lines.append(f"measurable: {n_meas}; UNMEASURABLE: {len(cen) - n_meas}")
    lines.append(f"verdicts: STEP-PATTERN {n_sp}, NO-STEP-PATTERN "
                 f"{int((cen['verdict'] == 'NO-STEP-PATTERN').sum())}")
    lines.append(f"gate passes among measurable: gate1 {int(m['gate1'].sum())}, "
                 f"gate2a(cross-epoch) {int(m['gate2a'].sum())}, "
                 f"gate2b(within-epoch) {int(m['gate2b'].sum())}, gate2(both) {int(m['gate2'].sum())}, "
                 f"gate3 {int(m['gate3'].sum())}, gate4 {int(m['gate4'].sum())}")
    lines.append(f"near-misses (pass 1+2+3, bright unmeasurable): {int(cen['near_miss'].sum())}")
    lines.append(f"leave-one-detector-out STEP-PATTERN count range: {loo_min}-{loo_max} "
                 f"(full-sample {n_sp})")
    if n_meas:
        lines.append(f"median stepRMS_seg {m['stepRMS'].median():.3e} vs median shuffle floor "
                     f"{m['shuf_med'].median():.3e}; median r_cross_min {m['r_cross_min'].median():+.3f} "
                     f"vs shuffle p95 {m['r_cross_sh_p95'].median():.3f}; median r_within_median "
                     f"{m['r_within_median'].median():+.3f} vs shuffle p95 {m['r_within_sh_p95'].median():.3f}; "
                     f"median chronological r_split {m['r_split_chron'].median():+.3f}")
        lines.append(f"median col/row stepRMS ratio {np.nanmedian(m['stepRMS'] / m['rowStepRMS']):.3f}")
        lines.append(f"median per-boundary SE {np.nanmedian(np.array([store[k]['SE'] for k in store])):.3e}")
    txt = "\n".join(lines)
    open(f"{W}/controls_summary.txt", "w").write(txt + "\n")
    with open(f"{W}/census_report.txt", "w") as f:
        f.write(txt + "\n\n")
        cols = ["prog", "filt", "det", "n_dates", "n_epochs", "n_bound", "measurable",
                "stepRMS", "shuf_med", "r_cross_min", "r_cross_sh_p95", "r_within_median",
                "r_within_sh_p95", "r_split_chron", "rowStepRMS", "stepRMS_bright",
                "r_cross_min_bright", "r_within_median_bright", "bright_measurable",
                "r_xdet", "r_xfilt", "max_abs_SL", "max_boundary",
                "gate1", "gate2a", "gate2b", "gate2", "gate3", "gate4",
                "near_miss", "verdict", "classification", "flag_filter_common"]
        f.write(cen[cols].to_string(index=False) + "\n")
        f.write("\nleave-one-detector-out:\n" + "\n".join(f"  {d}: {v}" for d, v in loo) + "\n")
    print(txt)
    # shuffle false-positive tally
    fp1 = fp2a = fp2b = fp2 = nsh = 0
    for k, s in store.items():
        prow = cen[(cen["prog"] == int(k.split("_")[0])) & (cen["filt"] == k.split("_")[1]) &
                   (cen["det"] == k.split("_")[2])].iloc[0]
        ok = np.isfinite(s["stepRMS_sh"])
        if not ok.any():
            continue
        g1 = s["stepRMS_sh"][ok] > 2 * prow["shuf_med"]
        a2 = (s["r_cross_sh"][ok] >= 0.5) & (s["r_cross_sh"][ok] > prow["r_cross_sh_p95"])
        b2 = (s["r_within_sh"][ok] >= 0.5) & (s["r_within_sh"][ok] > prow["r_within_sh_p95"])
        fp1 += int(g1.sum()); fp2a += int(a2.sum()); fp2b += int(b2.sum())
        fp2 += int((g1 & a2 & b2).sum()); nsh += int(ok.sum())
    msg = (f"shuffle realisations: {nsh}; passing gate1 (amp): {fp1}; "
           f"gate2a component: {fp2a}; gate2b component: {fp2b}; "
           f"joint gate1+gate2: {fp2}\n")
    with open(f"{W}/controls_summary.txt", "a") as f:
        f.write(msg)
    print("shuffle FP tally: " + msg.strip())


if __name__ == "__main__":
    main()
