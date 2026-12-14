"""muse_kepgain 01_census: Stage A grid census (RULES.md frozen 2026-12-14T15:20Z).

Read-only reuse of the complete muse_kepskyflat sample (648 det-exposures,
36 exposures, 3 dates, 18 (1087,F146,det) groups). Computes the frozen
per-group segment-step statistics on both axes + bright variant, the C1
block-shuffle null (20 realisations per measurable group, seed includes
the realisation index), cross-detector correlations, the r_dateA
within-epoch diagnostic, verdicts under the frozen gates, and the
leave-one-detector-out control. r_xfilt is N/A (single filter; stated).
No network access; writes only under work/muse_kepgain/.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kepgain_lib as L

W = "work/muse_kepgain"
KSW = "work/muse_kepskyflat"
PROG, FILT = 1087, "F146"


def main():
    os.makedirs(W, exist_ok=True)
    fr = pd.read_csv(f"{KSW}/frames_new.csv", dtype={"exp": str})
    frames = frames_ok = fr[(fr["status"] == "OK")].copy()
    frames["badq_s"] = frames["badq"].fillna("").astype(str).str.strip()
    frames = frames[frames["badq_s"] != "BADQ"]
    # global frame index for shuffle seeds (frozen seed formula in RULES)
    frames = frames.sort_values(["prog", "filt", "det", "date", "exp"]).reset_index(drop=True)
    frames["gfi"] = np.arange(len(frames))
    print(f"frames: {len(frames)} det-exposures, "
          f"{frames.groupby(['prog', 'filt', 'det']).ngroups} groups", flush=True)

    rows, store = [], {}
    for (prog, filt, det), g in frames.groupby(["prog", "filt", "det"], sort=True):
        g = g.sort_values("date")
        rec = dict(prog=int(prog), filt=str(filt), det=str(det))
        recs = g.to_dict("records")
        df_f, df_G, G_list = L.load_group_frames(recs)
        col = L.group_pipeline(df_f, "col")
        row = L.group_pipeline(df_f, "row")
        df_fb, _, _ = L.load_group_frames(recs, key="Gb")
        bri = L.group_pipeline(df_fb, "col")
        rec.update(n_dates=col["n_dates"], n_bound=col["n_bound"],
                   measurable=bool(col["measurable"]),
                   stepRMS=col["stepRMS"], stepRMS_raw=col["stepRMS_raw"],
                   r_split=col["r_split"],
                   rowStepRMS=row["stepRMS"], row_n_bound=row["n_bound"],
                   stepRMS_bright=bri["stepRMS"], r_split_bright=bri["r_split"],
                   bright_measurable=bool(bri["measurable"]))
        # r_dateA diagnostic (within-epoch-A date reproducibility; reported ungated)
        spd = col.get("SL_perdate") or {}
        dts = [d for d in spd if np.isfinite(spd[d]).sum() >= 8]
        r_dateA = np.nan
        if "2026-10-09" in spd and "2026-10-10" in spd:
            r_dateA = L.pear(spd["2026-10-09"], spd["2026-10-10"])
        rec["r_dateA"] = r_dateA
        # C1 shuffle null (20 realisations, col + row, per-boundary values)
        gfi = g["gfi"].to_numpy()
        sh_rms, sh_row, sh_r, sh_SL = [], [], [], []
        if col["measurable"]:
            for real in range(L.N_SHUF):
                dsh = {}
                for i, r in enumerate(recs):
                    dsh.setdefault(r["date"], []).append(
                        L.shuffled_f(G_list[i], L.SEED + 1000 * real + int(gfi[i])))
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
        # max boundary
        SL, vb = col["SL"], col["valid_b"]
        if vb.any() and np.isfinite(SL[vb]).any():
            k = int(np.nanargmax(np.abs(np.where(vb, SL, np.nan))))
            rec.update(max_abs_SL=float(abs(SL[k])), max_boundary=k,
                       max_z=float(SL[k] / col["SE"][k]) if col["SE"][k] > 0 else np.nan)
        rows.append(rec)
        key = f"{int(prog)}_{filt}_{det}"
        store[key] = dict(SL=SL, SE=col["SE"], sigma_sh=sig_sh, valid_b=vb,
                          L=col["L"], Pbar=col["Pbar"], rawSL=col["rawSL"],
                          SL_early=col["SL_early"], SL_late=col["SL_late"],
                          SLd=col["SLd"] if col["SLd"] is not None else np.full((0, 31), np.nan),
                          dates=np.array(col["dates_used"], dtype="<U16"),
                          SL_bright=bri["SL"], rowSL=row["SL"],
                          row_stepRMS=row["stepRMS"], row_valid_b=row["valid_b"],
                          stepRMS_sh=sh_rms, r_split_sh=sh_r, row_stepRMS_sh=sh_row,
                          SL_sh=sh_SL, r_split=col["r_split"], stepRMS=col["stepRMS"])
        print(f"{key}: meas={rec['measurable']} stepRMS={rec['stepRMS']:.3e} "
              f"shuf={rec['shuf_med']:.3e} r_split={rec['r_split']:.3f} "
              f"r_dateA={rec['r_dateA']:.3f}", flush=True)
    cen = pd.DataFrame(rows)

    # cross-detector correlations on the primary step vectors (single filter:
    # r_xfilt is N/A by design, stated in RULES/entry)
    def slv(r):
        return store[f"{int(r.prog)}_{r.filt}_{r.det}"]["SL"], \
               store[f"{int(r.prog)}_{r.filt}_{r.det}"]["valid_b"]

    xd = []
    for r in cen.itertuples():
        s1, v1 = slv(r)
        cands = []
        for r2 in cen.itertuples():
            if r2.prog == r.prog and r2.filt == r.filt and r2.det != r.det:
                s2, v2 = slv(r2)
                c = L.pear(np.where(v1 & v2, s1, np.nan), np.where(v1 & v2, s2, np.nan))
                if np.isfinite(c):
                    cands.append(c)
        xd.append(float(np.nanmedian(cands)) if cands else np.nan)
    cen["r_xdet"] = xd
    cen["r_xfilt"] = np.nan  # N/A single filter (stated)

    # frozen gates
    cen["gate1"] = cen["stepRMS"] > 2 * cen["shuf_med"]
    cen["gate2"] = (cen["r_split"] >= 0.5) & (cen["r_split"] > cen["r_split_sh_p95"])
    cen["gate3"] = cen["stepRMS"] >= 1.5 * cen["rowStepRMS"]
    cen["gate4"] = (cen["stepRMS_bright"] >= 0.5 * cen["stepRMS"]) & (cen["r_split_bright"] >= 0.5)
    for gg in ["gate1", "gate2", "gate3", "gate4"]:
        cen[gg] = cen[gg].fillna(False)
    cen["verdict"] = np.where(~cen["measurable"], "UNMEASURABLE",
                       np.where(cen["gate1"] & cen["gate2"] & cen["gate3"] & cen["gate4"],
                                "STEP-PATTERN", "NO-STEP-PATTERN"))
    # near-miss discipline: passes 1+2+3, bright variant unmeasurable
    cen["near_miss"] = (cen["measurable"] & cen["gate1"] & cen["gate2"] & cen["gate3"]
                        & ~cen["bright_measurable"])
    cen["classification"] = ""
    sp = cen["verdict"] == "STEP-PATTERN"
    cen.loc[sp & ((cen["r_split"] - cen["r_xdet"]) >= 0.2), "classification"] = "DETECTOR-SPECIFIC"
    cen.loc[sp & (cen["classification"] == "") & (cen["r_xdet"] >= cen["r_split"] - 0.05),
            "classification"] = "FIELD-COMMON"
    cen.loc[sp & (cen["classification"] == ""), "classification"] = "ORIGIN-UNRESOLVED"

    # leave-one-detector-out on the STEP-PATTERN count
    loo = []
    for d in range(1, 19):
        det = f"wfi{d:02d}"
        sub = cen[cen["det"] != det]
        loo.append((det, int((sub["verdict"] == "STEP-PATTERN").sum())))
    loo_min = min(v for _, v in loo)
    loo_max = max(v for _, v in loo)

    cen.to_csv(f"{W}/census.csv", index=False)
    flat = {}
    for key, d in store.items():
        for k2, v in d.items():
            flat[f"{key}__{k2}"] = v
    np.savez_compressed(f"{W}/step_store.npz", **flat)

    # reports
    n_meas = int(cen["measurable"].sum())
    n_sp = int(sp.sum())
    lines = []
    lines.append(f"muse_kepgain Stage A census (frozen RULES 2026-12-14T15:20Z)")
    lines.append(f"frames: {len(frames)} det-exposures; groups: {len(cen)}")
    lines.append(f"measurable: {n_meas}; UNMEASURABLE: {len(cen) - n_meas}")
    lines.append(f"verdicts: STEP-PATTERN {n_sp}, NO-STEP-PATTERN "
                 f"{int((cen['verdict'] == 'NO-STEP-PATTERN').sum())}")
    lines.append(f"gate passes among measurable: gate1 {int(cen.loc[cen['measurable'],'gate1'].sum())}, "
                 f"gate2 {int(cen.loc[cen['measurable'],'gate2'].sum())}, "
                 f"gate3 {int(cen.loc[cen['measurable'],'gate3'].sum())}, "
                 f"gate4 {int(cen.loc[cen['measurable'],'gate4'].sum())}")
    lines.append(f"near-misses (pass 1+2+3, bright unmeasurable): "
                 f"{int(cen['near_miss'].sum())}")
    lines.append(f"leave-one-detector-out STEP-PATTERN count range: {loo_min}-{loo_max} "
                 f"(full-sample {n_sp})")
    if n_meas:
        m = cen[cen["measurable"]]
        lines.append(f"median stepRMS_seg {m['stepRMS'].median():.3e} vs median shuffle floor "
                     f"{m['shuf_med'].median():.3e}; median r_split {m['r_split'].median():.3f} "
                     f"vs shuffle p95 {m['r_split_sh_p95'].median():.3f}")
        lines.append(f"median r_dateA (within-epoch-A) {m['r_dateA'].median():.3f}")
        lines.append(f"median col/row stepRMS ratio {np.nanmedian(m['stepRMS'] / m['rowStepRMS']):.3f}")
        lines.append(f"median per-boundary SE {np.nanmedian(np.array([store[k]['SE'] for k in store])):.3e}")
    lines.append("shuffle gate1+2 false-positive check on shuffled realisations: "
                 "tally appended after the store pass (see end of this file)")
    txt = "\n".join(lines)
    open(f"{W}/controls_summary.txt", "w").write(txt + "\n")
    with open(f"{W}/census_report.txt", "w") as f:
        f.write(txt + "\n\n")
        cols = ["prog", "filt", "det", "n_dates", "n_bound", "measurable", "stepRMS",
                "shuf_med", "r_split", "r_split_sh_p95", "r_dateA", "rowStepRMS",
                "stepRMS_bright", "r_split_bright", "bright_measurable", "r_xdet",
                "max_abs_SL", "max_boundary", "gate1", "gate2", "gate3", "gate4",
                "near_miss", "verdict", "classification"]
        f.write(cen[cols].to_string(index=False) + "\n")
        f.write("\nleave-one-detector-out:\n" + "\n".join(f"  {d}: {v}" for d, v in loo) + "\n")
    print(txt)
    # shuffle false-positive tally (gate1+2 on shuffled realisations)
    fp1 = fp2 = nsh = 0
    for k, s in store.items():
        if not len(s["stepRMS_sh"]):
            continue
        prow = cen[(cen["prog"] == int(k.split("_")[0])) & (cen["filt"] == k.split("_")[1]) &
                   (cen["det"] == k.split("_")[2])].iloc[0]
        ok = np.isfinite(s["stepRMS_sh"])
        fp1 += int((s["stepRMS_sh"][ok] > 2 * prow["shuf_med"]).sum())
        fp2 += int((s["r_split_sh"][ok] > prow["r_split_sh_p95"]).sum())
        nsh += int(ok.sum())
    with open(f"{W}/controls_summary.txt", "a") as f:
        f.write(f"shuffle realisations: {nsh}; passing gate1 (amp): {fp1}; passing gate2 "
                f"(r_split > own p95): {fp2}\n")
    print(f"shuffle FP tally: {nsh} realisations, gate1 {fp1}, gate2 {fp2}")


if __name__ == "__main__":
    main()
