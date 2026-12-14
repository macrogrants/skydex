"""muse_m13gain 01_census: Stage A grid census (RULES.md frozen 2026-12-14T15:18Z).

Read-only reuse of the complete muse_m13skyflat sample (756 det-exposures,
42 exposures, 144 (filt,det) groups: 72 PRIMARY multi-date
F146/F087/F158/F213 + 72 SECONDARY single-date F062/F106/F129/F184 run as
pseudo-half within-date groups). Computes the frozen per-group segment-step
statistics on both axes + bright (A1 mask) + core-exclusion variants, the
C1 block-shuffle null (20 realisations per measurable group, seed
20261214 + 1000*gfi + real), the F146 epoch-pure diagnostic (reported),
cross-detector / cross-filter correlations, verdicts under the 5 frozen
gates, and the leave-one-detector-out control. No network access; writes
only under work/muse_m13gain/.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m13gain_lib as L

W = "work/muse_m13gain"
EPOCH_A = "2026-10-02"
EPOCH_B = ["2026-11-04", "2026-11-05"]


def build_date_frames(keys, grids):
    d = {}
    for k, g in zip(keys, grids):
        d.setdefault(k, []).append(g)
    return d


def main():
    os.makedirs(W, exist_ok=True)
    frames = L.load_frames()
    print(f"frames: {len(frames)} det-exposures (expected 756), "
          f"{frames.groupby(['filt', 'det']).ngroups} groups (expected 144)", flush=True)

    rows, store = [], {}
    for (filt, det), g in frames.groupby(["filt", "det"], sort=True):
        g = g.sort_values(["date", "start", "exp"])
        recs = g.to_dict("records")
        dates = sorted(set(str(r["date"]) for r in recs))
        gclass = "primary" if len(dates) >= 2 else "secondary"
        if gclass == "secondary":
            # frozen pseudo-halves: exposures of the single date by start
            hA, hB = recs[0::2], recs[1::2]
            keys, G_list, f_list, fb_list, fc_list, gfi_list = L.load_group_arrays(recs)
            keymap = {}
            for i, r in enumerate(recs):
                keymap[i] = "A" if r in hA else "B"
            df_keys = [keymap[i] for i in range(len(recs))]
        else:
            keys, G_list, f_list, fb_list, fc_list, gfi_list = L.load_group_arrays(recs)
            df_keys = keys
        rec = dict(filt=filt, det=det, group_class=gclass, n_real_dates=len(dates),
                   dates=";".join(dates), n_frames=len(recs))
        df_f = build_date_frames(df_keys, f_list)
        df_fb = build_date_frames(df_keys, fb_list)
        df_fc = build_date_frames(df_keys, fc_list)
        col = L.group_pipeline(df_f, "col")
        row = L.group_pipeline(df_f, "row")
        bri = L.group_pipeline(df_fb, "col")
        cor = L.group_pipeline(df_fc, "col")
        rkey = "r_wdate" if gclass == "secondary" else "r_split"
        rec.update(n_dates=col["n_dates"], n_bound=col["n_bound"],
                   measurable=bool(col["measurable"]),
                   stepRMS=col["stepRMS"], stepRMS_raw=col["stepRMS_raw"],
                   r_split=col["r_split"],
                   rowStepRMS=row["stepRMS"], row_n_bound=row["n_bound"],
                   stepRMS_bright=bri["stepRMS"], r_split_bright=bri["r_split"],
                   bright_meas=bool(bri["measurable"]),
                   stepRMS_core=cor["stepRMS"], r_split_core=cor["r_split"],
                   core_meas=bool(cor["measurable"]))
        # epoch-pure diagnostic (F146 primary only; REPORTED, never gated)
        rec["r_epoch"] = np.nan
        if filt == "F146" and gclass == "primary" and col["n_dates"] >= 2:
            rec["r_epoch"] = L.halves_r(col["dprof"], col["dvalid"], [EPOCH_A], EPOCH_B)
        # C1 shuffle null (20 realisations, col + row, per-boundary values)
        sh_rms, sh_row, sh_r, sh_SL = [], [], [], []
        if col["measurable"]:
            for real in range(L.N_SHUF):
                dsh = {}
                for k, G, gfi in zip(df_keys, G_list, gfi_list):
                    dsh.setdefault(k, []).append(
                        L.shuffled_f(G, L.SEED + 1000 * gfi + real))
                pc = L.group_pipeline(dsh, "col")
                pr = L.group_pipeline(dsh, "row")
                sh_rms.append(pc["stepRMS"] if pc["measurable"] else np.nan)
                sh_row.append(pr["stepRMS"] if pr["measurable"] else np.nan)
                sh_r.append(pc["r_split"])
                sh_SL.append(pc["SL"])
        sh_rms = np.array(sh_rms, float)
        sh_row = np.array(sh_row, float)
        sh_r = np.array(sh_r, float)
        sh_SL = np.array(sh_SL, float) if len(sh_SL) else np.full((0, 31), np.nan)
        rec.update(shuf_med=float(np.nanmedian(sh_rms)) if len(sh_rms) else np.nan,
                   shuf_p95=float(np.nanpercentile(sh_rms, 95)) if len(sh_rms) else np.nan,
                   r_split_sh_p95=float(np.nanpercentile(sh_r, 95)) if len(sh_r) else np.nan,
                   row_shuf_med=float(np.nanmedian(sh_row)) if len(sh_row) else np.nan)
        with np.errstate(invalid="ignore"):
            sig_sh = np.nanstd(sh_SL, axis=0) if sh_SL.shape[0] else np.full(31, np.nan)
        SL, vb = col["SL"], col["valid_b"]
        if vb.any() and np.isfinite(SL[vb]).any():
            k = int(np.nanargmax(np.abs(np.where(vb, SL, np.nan))))
            rec.update(max_abs_SL=float(abs(SL[k])), max_boundary=k,
                       max_z=float(SL[k] / col["SE"][k]) if col["SE"][k] > 0 else np.nan)
        rows.append(rec)
        key = f"{filt}_{det}"
        store[key] = dict(SL=SL, SE=col["SE"], sigma_sh=sig_sh, valid_b=vb,
                          L=col["L"], Pbar=col["Pbar"], rawSL=col["rawSL"],
                          SL_early=col["SL_early"], SL_late=col["SL_late"],
                          SLd=col["SLd"] if col["SLd"] is not None else np.full((0, 31), np.nan),
                          dates=np.array(col["dates_used"], dtype="<U16"),
                          SL_bright=bri["SL"], SL_core=cor["SL"],
                          rowSL=row["SL"], row_stepRMS=row["stepRMS"],
                          row_valid_b=row["valid_b"],
                          stepRMS_sh=sh_rms, r_split_sh=sh_r, row_stepRMS_sh=sh_row,
                          SL_sh=sh_SL, r_split=col["r_split"], stepRMS=col["stepRMS"])
    cen = pd.DataFrame(rows)

    # cross-detector (same filt, same class by construction) / cross-filter
    def slv(r):
        return store[f"{r.filt}_{r.det}"]["SL"], store[f"{r.filt}_{r.det}"]["valid_b"]

    xd, xf = [], []
    for r in cen.itertuples():
        s1, v1 = slv(r)
        cands = []
        for r2 in cen.itertuples():
            if r2.filt == r.filt and r2.det != r.det:
                s2, v2 = slv(r2)
                c = L.pear(np.where(v1 & v2, s1, np.nan), np.where(v1 & v2, s2, np.nan))
                if np.isfinite(c):
                    cands.append(c)
        xd.append(float(np.nanmedian(cands)) if cands else np.nan)
        cands = []
        for r2 in cen.itertuples():
            if r2.det == r.det and r2.filt != r.filt:
                s2, v2 = slv(r2)
                c = L.pear(np.where(v1 & v2, s1, np.nan), np.where(v1 & v2, s2, np.nan))
                if np.isfinite(c):
                    cands.append(c)
        xf.append(float(np.nanmedian(cands)) if cands else np.nan)
    cen["r_xdet"], cen["r_xfilt"] = xd, xf

    # frozen gates (same columns for both classes; for secondary groups
    # r_split IS the within-date r_wdate by construction)
    cen["gate1"] = cen["stepRMS"] > 2 * cen["shuf_med"]
    cen["gate2"] = (cen["r_split"] >= 0.5) & (cen["r_split"] > cen["r_split_sh_p95"])
    cen["gate3"] = cen["stepRMS"] >= 1.5 * cen["rowStepRMS"]
    cen["gate4"] = (cen["bright_meas"]) & (cen["stepRMS_bright"] >= 0.5 * cen["stepRMS"]) \
        & (cen["r_split_bright"] >= 0.5)
    cen["gate5"] = (cen["core_meas"]) & (cen["stepRMS_core"] >= 0.5 * cen["stepRMS"]) \
        & (cen["r_split_core"] >= 0.5)
    for gc in ["gate1", "gate2", "gate3", "gate4", "gate5"]:
        cen[gc] = cen[gc].fillna(False)
    is_prim = cen["group_class"] == "primary"
    all5 = cen["gate1"] & cen["gate2"] & cen["gate3"] & cen["gate4"] & cen["gate5"]
    cen["verdict"] = np.where(~cen["measurable"], "UNMEASURABLE",
                       np.where(is_prim & all5, "STEP-PATTERN",
                         np.where(~is_prim & all5, "WITHIN-DATE-STEP-PATTERN",
                                  np.where(is_prim, "NO-STEP-PATTERN",
                                          "NO-WITHIN-DATE-STEP-PATTERN"))))
    cen["classification"] = ""
    sp = cen["verdict"] == "STEP-PATTERN"
    cen.loc[sp & ((cen["r_split"] - cen["r_xdet"]) >= 0.2), "classification"] = "DETECTOR-SPECIFIC"
    cen.loc[sp & (cen["classification"] == "") & (cen["r_xdet"] >= cen["r_split"] - 0.05),
            "classification"] = "FIELD-COMMON"
    cen.loc[sp & (cen["classification"] == ""), "classification"] = "ORIGIN-UNRESOLVED"
    cen["filter_common"] = (sp | (cen["verdict"] == "WITHIN-DATE-STEP-PATTERN")) & (cen["r_xfilt"] >= 0.5)

    # leave-one-detector-out on the primary STEP-PATTERN counts
    loo = []
    for d in range(1, 19):
        det = f"wfi{d:02d}"
        sub = cen[cen["det"] != det]
        loo.append((det, int((sub["verdict"] == "STEP-PATTERN").sum())))
    loo_min = min(v for _, v in loo)
    loo_max = max(v for _, v in loo)

    cen = cen.sort_values(["filt", "det"]).reset_index(drop=True)
    cen.to_csv(f"{W}/census.csv", index=False)
    flat = {}
    for key, d in store.items():
        for k2, v in d.items():
            flat[f"{key}__{k2}"] = v
    np.savez_compressed(f"{W}/step_store.npz", **flat)

    # reports
    n_meas = int(cen["measurable"].sum())
    n_sp = int((cen["verdict"] == "STEP-PATTERN").sum())
    n_wd = int((cen["verdict"] == "WITHIN-DATE-STEP-PATTERN").sum())
    prim = cen[is_prim]
    sec = cen[~is_prim]
    lines = []
    lines.append("muse_m13gain Stage A census (frozen RULES 2026-12-14T15:18Z)")
    lines.append(f"frames: {len(frames)} det-exposures; groups: {len(cen)} "
                 f"(72 primary multi-date + 72 secondary single-date)")
    lines.append(f"measurable: {n_meas} (primary {int(prim['measurable'].sum())}, "
                 f"secondary {int(sec['measurable'].sum())}); UNMEASURABLE {len(cen) - n_meas}")
    lines.append(f"verdicts: STEP-PATTERN {n_sp}, WITHIN-DATE-STEP-PATTERN {n_wd}")
    for cls, sub2 in (("primary", prim), ("secondary", sec)):
        mm = sub2[sub2["measurable"]]
        lines.append(f"[{cls}] gate passes among measurable: "
                     f"g1 {int(mm['gate1'].sum())}, g2 {int(mm['gate2'].sum())}, "
                     f"g3 {int(mm['gate3'].sum())}, g4 {int(mm['gate4'].sum())}, "
                     f"g5 {int(mm['gate5'].sum())}")
    lines.append(f"leave-one-detector-out STEP-PATTERN count range: {loo_min}-{loo_max} "
                 f"(full-sample {n_sp})")
    if n_meas:
        m = cen[cen["measurable"]]
        lines.append(f"median stepRMS_seg {m['stepRMS'].median():.3e} vs median shuffle floor "
                     f"{m['shuf_med'].median():.3e}; median r_split {m['r_split'].median():.3f} "
                     f"vs shuffle p95 {m['r_split_sh_p95'].median():.3f}")
        lines.append(f"median col/row stepRMS ratio {np.nanmedian(m['stepRMS'] / m['rowStepRMS']):.3f}")
        SEs = np.concatenate([store[k]["SE"] for k in store])
        lines.append(f"median per-boundary SE {np.nanmedian(SEs):.3e}")
    if prim["r_epoch"].notna().any():
        lines.append(f"F146 epoch-pure r_epoch (reported): median "
                     f"{prim['r_epoch'].median():.3f}, range "
                     f"{prim['r_epoch'].min():.3f}..{prim['r_epoch'].max():.3f}")
    lines.append("shuffle gate1+2 false-positive tally: appended after the store pass")
    txt = "\n".join(lines)
    open(f"{W}/controls_summary.txt", "w").write(txt + "\n")
    with open(f"{W}/census_report.txt", "w") as f:
        f.write(txt + "\n\n")
        cols = ["filt", "det", "group_class", "n_real_dates", "n_frames", "n_bound",
                "measurable", "stepRMS", "shuf_med", "r_split", "r_split_sh_p95",
                "rowStepRMS", "stepRMS_bright", "r_split_bright", "bright_meas",
                "stepRMS_core", "r_split_core", "core_meas", "r_epoch", "r_xdet",
                "r_xfilt", "max_abs_SL", "max_boundary", "gate1", "gate2", "gate3",
                "gate4", "gate5", "verdict", "classification"]
        f.write(cen[cols].to_string(index=False) + "\n")
        f.write("\nleave-one-detector-out:\n" + "\n".join(f"  {d}: {v}" for d, v in loo) + "\n")
    print(txt, flush=True)

    # shuffle false-positive tally (gates 1+2 on shuffled realisations)
    fp1 = fp2 = nsh = 0
    for k, s in store.items():
        if not len(s["stepRMS_sh"]):
            continue
        row = cen[(cen["filt"] == k.split("_")[0]) & (cen["det"] == k.split("_")[1])].iloc[0]
        ok = np.isfinite(s["stepRMS_sh"])
        fp1 += int((s["stepRMS_sh"][ok] > 2 * row["shuf_med"]).sum())
        fp2 += int((s["r_split_sh"][ok] > row["r_split_sh_p95"]).sum())
        nsh += int(ok.sum())
    with open(f"{W}/controls_summary.txt", "a") as f:
        f.write(f"shuffle realisations: {nsh}; passing gate1 (amp): {fp1}; passing gate2 "
                f"(r_split > own p95): {fp2}\n")
    print(f"shuffle FP tally: {nsh} realisations, gate1 {fp1}, gate2 {fp2}")
    print("DONE census", flush=True)


if __name__ == "__main__":
    main()
