"""muse_eclipticgain 01_census: Stage A grid census (RULES frozen
2026-12-14T15:57Z). Read-only reuse of the complete muse_eclipticskyflat
sample (1151 OK non-BADQ det-exposures, 342 groups keyed by
(prog, texp_class, filt, det); units = epoch_id (T307) or strip units).
Frozen kepgain gates verbatim; r_xdet within (prog,texp,filt), r_xfilt
within (prog,texp,det); never pooled across texp classes in any
primary statistic. C1 shuffle: 20 realisations, seed 20261214 +
1000*realisation + gfi. No network; writes only work/muse_eclipticgain/.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eclipticgain_lib as L

W = "work/muse_eclipticgain"


def main():
    os.makedirs(W, exist_ok=True)
    frames = L.load_frames_ok()
    print(f"frames: {len(frames)} det-exposures, "
          f"{frames.groupby(['prog','texp_class','filt','det']).ngroups} groups", flush=True)
    rows, store = [], {}
    for (prog, texp, filt, det), g in frames.groupby(["prog", "texp_class", "filt", "det"], sort=True):
        g = g.sort_values("unit_id")
        recs = g.to_dict("records")
        unit_type = str(recs[0].get("unit_type", ""))
        rec = dict(prog=int(prog), texp_class=str(texp), filt=str(filt), det=str(det),
                   unit_type=unit_type)
        df_f, df_G, G_list = L.load_group_frames(recs)
        col = L.group_pipeline(df_f, "col")
        row = L.group_pipeline(df_f, "row")
        df_fb, _, _ = L.load_group_frames(recs, key="Gb")
        bri = L.group_pipeline(df_fb, "col")
        rec.update(n_units=col["n_units"], n_bound=col["n_bound"],
                   measurable=bool(col["measurable"]),
                   stepRMS=col["stepRMS"], stepRMS_raw=col["stepRMS_raw"],
                   r_split=col["r_split"],
                   rowStepRMS=row["stepRMS"], row_n_bound=row["n_bound"],
                   stepRMS_bright=bri["stepRMS"], r_split_bright=bri["r_split"],
                   bright_measurable=bool(bri["measurable"]))
        gfi = g["gfi"].to_numpy()
        sh_rms, sh_row, sh_r, sh_SL = [], [], [], []
        if col["measurable"]:
            for real in range(L.N_SHUF):
                dsh = {}
                for i, r in enumerate(recs):
                    dsh.setdefault(r["unit_id"], []).append(
                        L.shuffled_f(G_list[i], L.SEED + 1000 * real + int(gfi[i])))
                pc = L.group_pipeline(dsh, "col")
                pr = L.group_pipeline(dsh, "row")
                sh_rms.append(pc["stepRMS"] if pc["measurable"] else np.nan)
                sh_row.append(pr["stepRMS"] if pr["measurable"] else np.nan)
                sh_r.append(pc["r_split"])
                sh_SL.append(pc["SL"])
        sh_rms = np.array(sh_rms, float); sh_row = np.array(sh_row, float); sh_r = np.array(sh_r, float)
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
        key = f"{int(prog)}_{texp}_{filt}_{det}"
        store[key] = dict(SL=SL, SE=col["SE"], sigma_sh=sig_sh, valid_b=vb,
                          L=col["L"], Pbar=col["Pbar"], rawSL=col["rawSL"],
                          SL_early=col["SL_early"], SL_late=col["SL_late"],
                          SLd=col["SLd"] if col["SLd"] is not None else np.full((0, 31), np.nan),
                          units=np.array(col["units_used"], dtype="<U24"),
                          SL_bright=bri["SL"], rowSL=row["SL"],
                          row_stepRMS=row["stepRMS"], row_valid_b=row["valid_b"],
                          stepRMS_sh=sh_rms, r_split_sh=sh_r, row_stepRMS_sh=sh_row,
                          SL_sh=sh_SL, r_split=col["r_split"], stepRMS=col["stepRMS"])
        print(f"{key}: meas={rec['measurable']} stepRMS={rec['stepRMS']:.3e} "
              f"shuf={rec['shuf_med']:.3e} r_split={rec['r_split']:.3f}", flush=True)
        # incremental save (resume-safe: census is idempotent, store rebuilt each run)
    cen = pd.DataFrame(rows)

    def slv(prog, texp, filt, det):
        k = f"{int(prog)}_{texp}_{filt}_{det}"
        return store[k]["SL"], store[k]["valid_b"]

    xd, xf = [], []
    for r in cen.itertuples():
        s1, v1 = slv(r.prog, r.texp_class, r.filt, r.det)
        cands_d, cands_f = [], []
        for r2 in cen.itertuples():
            if r2.prog == r.prog and r2.texp_class == r.texp_class and r2.filt == r.filt and r2.det != r.det:
                s2, v2 = slv(r2.prog, r2.texp_class, r2.filt, r2.det)
                c = L.pear(np.where(v1 & v2, s1, np.nan), np.where(v1 & v2, s2, np.nan))
                if np.isfinite(c):
                    cands_d.append(c)
            if r2.prog == r.prog and r2.texp_class == r.texp_class and r2.det == r.det and r2.filt != r.filt:
                s2, v2 = slv(r2.prog, r2.texp_class, r2.filt, r2.det)
                c = L.pear(np.where(v1 & v2, s1, np.nan), np.where(v1 & v2, s2, np.nan))
                if np.isfinite(c):
                    cands_f.append(c)
        xd.append(float(np.nanmedian(cands_d)) if cands_d else np.nan)
        xf.append(float(np.nanmedian(cands_f)) if cands_f else np.nan)
    cen["r_xdet"] = xd
    cen["r_xfilt"] = xf

    cen["gate1"] = cen["stepRMS"] > 2 * cen["shuf_med"]
    cen["gate2"] = (cen["r_split"] >= 0.5) & (cen["r_split"] > cen["r_split_sh_p95"])
    cen["gate3"] = cen["stepRMS"] >= 1.5 * cen["rowStepRMS"]
    cen["gate4"] = (cen["stepRMS_bright"] >= 0.5 * cen["stepRMS"]) & (cen["r_split_bright"] >= 0.5) & cen["bright_measurable"]
    for gg in ["gate1", "gate2", "gate3", "gate4"]:
        cen[gg] = cen[gg].fillna(False)
    cen["verdict"] = np.where(~cen["measurable"], "UNMEASURABLE",
                       np.where(cen["gate1"] & cen["gate2"] & cen["gate3"] & cen["gate4"],
                                "STEP-PATTERN", "NO-STEP-PATTERN"))
    cen["near_miss"] = (cen["measurable"] & cen["gate1"] & cen["gate2"] & cen["gate3"]
                        & ~cen["bright_measurable"])
    cen["classification"] = ""
    sp = cen["verdict"] == "STEP-PATTERN"
    cen.loc[sp & ((cen["r_split"] - cen["r_xdet"]) >= 0.2), "classification"] = "DETECTOR-SPECIFIC"
    cen.loc[sp & (cen["classification"] == "") & (cen["r_xdet"] >= cen["r_split"] - 0.05),
            "classification"] = "FIELD-COMMON"
    cen.loc[sp & (cen["classification"] == ""), "classification"] = "ORIGIN-UNRESOLVED"
    cen["flag_filter_common"] = sp & (cen["r_xfilt"] >= 0.5)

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
    lines = []
    lines.append("muse_eclipticgain Stage A census (frozen RULES 2026-12-14T15:57Z)")
    lines.append(f"frames: {len(frames)} det-exposures; groups: {len(cen)}")
    lines.append(f"measurable: {n_meas}; UNMEASURABLE: {len(cen)-n_meas}")
    lines.append(f"verdicts: STEP-PATTERN {n_sp}, NO-STEP-PATTERN {int((cen['verdict']=='NO-STEP-PATTERN').sum())}")
    for texp, sub in cen.groupby("texp_class"):
        mm = sub[sub["measurable"]]
        lines.append(f"[PER-TEXP {texp}] groups {len(sub)} measurable {len(mm)} "
                     f"STEP-PATTERN {int((sub['verdict']=='STEP-PATTERN').sum())} "
                     f"gates(among meas) g1 {int(mm['gate1'].sum())} g2 {int(mm['gate2'].sum())} "
                     f"g3 {int(mm['gate3'].sum())} g4 {int(mm['gate4'].sum())} "
                     f"near-miss {int(sub['near_miss'].sum())}" +
                     (f"; median stepRMS {mm['stepRMS'].median():.3e} vs floor {mm['shuf_med'].median():.3e}; "
                      f"median r_split {mm['r_split'].median():+.3f} vs p95 {mm['r_split_sh_p95'].median():+.3f}; "
                      f"median col/row {np.nanmedian(mm['stepRMS']/mm['rowStepRMS']):.3f}"
                      if len(mm) else ""))
    lines.append(f"gate passes total (measurable): gate1 {int(cen.loc[cen['measurable'],'gate1'].sum())}, "
                 f"gate2 {int(cen.loc[cen['measurable'],'gate2'].sum())}, "
                 f"gate3 {int(cen.loc[cen['measurable'],'gate3'].sum())}, "
                 f"gate4 {int(cen.loc[cen['measurable'],'gate4'].sum())}")
    lines.append(f"near-misses (pass 1+2+3, bright unmeasurable): {int(cen['near_miss'].sum())}")
    lines.append(f"leave-one-detector-out STEP-PATTERN count range: {loo_min}-{loo_max} (full {n_sp})")
    if n_meas:
        m = cen[cen["measurable"]]
        ses = np.array([store[f"{int(r.prog)}_{r.texp_class}_{r.filt}_{r.det}"]['SE'] for r in m.itertuples()])
        lines.append(f"OVERALL (descriptive only, never pooled for verdicts): median stepRMS {m['stepRMS'].median():.3e} "
                     f"vs floor {m['shuf_med'].median():.3e}; median per-boundary SE {np.nanmedian(ses):.3e}")
    txt = "\n".join(lines)
    open(f"{W}/controls_summary.txt", "w").write(txt + "\n")
    with open(f"{W}/census_report.txt", "w") as f:
        f.write(txt + "\n\n")
        cols = ["prog", "texp_class", "filt", "det", "unit_type", "n_units", "n_bound", "measurable",
                "stepRMS", "shuf_med", "r_split", "r_split_sh_p95", "rowStepRMS",
                "stepRMS_bright", "r_split_bright", "bright_measurable", "r_xdet", "r_xfilt",
                "max_abs_SL", "max_boundary", "gate1", "gate2", "gate3", "gate4",
                "near_miss", "verdict", "classification"]
        f.write(cen[cols].to_string(index=False) + "\n")
        f.write("\nleave-one-detector-out:\n" + "\n".join(f"  {d}: {v}" for d, v in loo) + "\n")
    print(txt)
    # shuffle false-positive tally: gate1, gate2, joint (per realisation vs own-group floors)
    fp1 = fp2 = fpj = nsh = 0
    for r in cen.itertuples():
        k = f"{int(r.prog)}_{r.texp_class}_{r.filt}_{r.det}"
        s = store[k]
        if not len(s["stepRMS_sh"]):
            continue
        ok = np.isfinite(s["stepRMS_sh"]) & np.isfinite(s["r_split_sh"])
        c1 = s["stepRMS_sh"][ok] > 2 * r.shuf_med
        c2 = (s["r_split_sh"][ok] >= 0.5) & (s["r_split_sh"][ok] > r.r_split_sh_p95)
        fp1 += int(c1.sum()); fp2 += int(c2.sum()); fpj += int((c1 & c2).sum()); nsh += int(ok.sum())
    with open(f"{W}/controls_summary.txt", "a") as f:
        f.write(f"shuffle realisations: {nsh}; gate1 passes: {fp1}; gate2 passes: {fp2}; joint gate1+2: {fpj}\n")
    print(f"shuffle FP: n={nsh} gate1 {fp1} gate2 {fp2} joint {fpj}")


if __name__ == "__main__":
    main()
