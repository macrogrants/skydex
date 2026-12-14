"""muse_1043flatpix 02_analyze: frozen gates + cross-detector/filter.
Reads group_rows.csv and maps_stride4/*.npz; applies frozen RULES
decision rules exactly (measurable; REPRODUCIBLE-PER-PIXEL-FLAT
gates 1-5). Writes verdicts_prepixel.csv + summary.txt."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_1043flatpix"


def corr_maps(a, b, va, vb):
    m = va & vb & np.isfinite(a) & np.isfinite(b)
    if int(m.sum()) < 1000:
        return np.nan
    return float(np.corrcoef(a[m].astype(np.float64), b[m].astype(np.float64))[0, 1])


def main():
    G = pd.read_csv(f"{W}/group_rows.csv", dtype={"filt": str, "det": str})
    maps = {}
    for r in G.itertuples():
        p = f"{W}/maps_stride4/{r.filt}_{r.det}.npz"
        if os.path.exists(p):
            z = np.load(p)
            maps[(r.filt, r.det)] = (z["Hall4"], z["valid4"])
    rows = []
    for r in G.itertuples():
        meas = bool(r.measurable) if isinstance(r.measurable, (bool, np.bool_)) else str(r.measurable).lower() in ("true", "1")
        g1 = bool(meas and np.isfinite(r.cov_min) and np.isfinite(r.cov_roll_med)
                  and np.isfinite(r.sigma_cov_max)
                  and r.cov_min > 10 * max(r.cov_roll_med, r.sigma_cov_max))
        g2 = bool(meas and np.isfinite(r.A_pix_1e3) and np.isfinite(r.noise_cons_1e3)
                  and r.A_pix_1e3 > 2 * r.noise_cons_1e3)
        g3 = bool(meas and np.isfinite(r.r_epoch_min) and np.isfinite(r.r_roll_p95)
                  and np.isfinite(r.N_minpair) and r.N_minpair > 0
                  and r.r_epoch_min > r.r_roll_p95 and r.r_epoch_min > 5 / np.sqrt(r.N_minpair))
        g4 = bool(meas and np.isfinite(r.cov_R) and np.isfinite(r.sigma_cov_R)
                  and r.cov_R > 0 and r.cov_R > 10 * r.sigma_cov_R)
        g5 = bool(meas and np.isfinite(r.A_repro_min_1e3) and np.isfinite(r.A_repro_b_1e3)
                  and np.isfinite(r.covb_min) and np.isfinite(r.sigma_cov_b_max)
                  and r.A_repro_min_1e3 > 0
                  and r.A_repro_b_1e3 >= 0.5 * r.A_repro_min_1e3
                  and r.covb_min > 10 * r.sigma_cov_b_max)
        passed = bool(g1 and g2 and g3 and g4 and g5)
        my = maps.get((r.filt, r.det))
        xd, xf = [], []
        if my is not None:
            ma, mv = my
            for (f2, d2), (m2, v2) in maps.items():
                if f2 == r.filt and d2 != r.det:
                    c = corr_maps(ma, m2, mv, v2)
                    if np.isfinite(c):
                        xd.append(c)
                if d2 == r.det and f2 != r.filt:
                    c = corr_maps(ma, m2, mv, v2)
                    if np.isfinite(c):
                        xf.append(c)
        r_xdet = float(np.median(xd)) if xd else np.nan
        r_xfilt = float(np.median(xf)) if xf else np.nan
        flags = []
        if passed and np.isfinite(r.r_epoch_min):
            if np.isfinite(r_xdet) and (r.r_epoch_min - r_xdet) >= 0.2:
                flags.append("DETECTOR-SPECIFIC")
            elif np.isfinite(r_xdet) and r_xdet >= r.r_epoch_min - 0.05:
                flags.append("FIELD-COMMON")
            else:
                flags.append("ORIGIN-UNRESOLVED")
            if np.isfinite(r.r_rot) and r.r_rot >= r.r_epoch_min:
                flags.append("SYMMETRIC")
            if np.isfinite(r_xfilt) and r_xfilt >= 0.5:
                flags.append("FILTER-COMMON")
        rows.append(dict(filt=r.filt, det=r.det, measurable=meas, valid_frac=r.valid_frac,
                         A_pix_1e3=r.A_pix_1e3, noise_cons_1e3=r.noise_cons_1e3,
                         robust_s_1e3=r.robust_s_1e3, frac_gt5s=r.frac_gt5s, frac_gt10s=r.frac_gt10s,
                         cov_min=r.cov_min, r_epoch_min=r.r_epoch_min, N_minpair=r.N_minpair,
                         A_repro_min_1e3=r.A_repro_min_1e3, sens_floor_1e3=r.sens_floor_1e3,
                         cov_roll_med=r.cov_roll_med, r_roll_p95=r.r_roll_p95,
                         cov_R=r.cov_R, r_R=r.r_R, sigma_cov_R=r.sigma_cov_R,
                         A_repro_b_1e3=r.A_repro_b_1e3, covb_min=r.covb_min,
                         r_epoch_min_b=r.r_epoch_min_b, r_rot=r.r_rot,
                         gate1=g1, gate2=g2, gate3=g3, gate4=g4, gate5=g5,
                         verdict="REPRODUCIBLE-PER-PIXEL-FLAT" if passed else ("MEASURABLE-NO-PATTERN" if meas else "UNMEASURABLE"),
                         r_xdet=r_xdet, r_xfilt=r_xfilt, flags=";".join(flags)))
    V = pd.DataFrame(rows)
    V.to_csv(f"{W}/verdicts_prepixel.csv", index=False)
    mm = V[V.measurable]
    pas = V[V.verdict == "REPRODUCIBLE-PER-PIXEL-FLAT"]
    # roll false-positive calibration: rolls whose cov exceeds the group's
    # own min-pair cov (would-be false gate-1 hits at the group level)
    n_roll_exceed = 0
    n_roll_tot = 0
    for r in G.itertuples():
        if not np.isfinite(r.cov_min):
            continue
        try:
            covs = [float(x) for x in str(r.roll_covs).split(";") if x and x != "nan"]
        except Exception:
            continue
        n_roll_tot += len(covs)
        n_roll_exceed += int(sum(1 for c in covs if c > r.cov_min))
    loo = []
    for filt, sub in mm.groupby("filt"):
        base = int((sub.verdict == "REPRODUCIBLE-PER-PIXEL-FLAT").sum())
        drop = [base - int(sub[sub.det == d].verdict.iloc[0] == "REPRODUCIBLE-PER-PIXEL-FLAT") for d in sub.det]
        loo.append(f"{filt}: pass {base}/18; leave-one-detector-out range {min(drop)}-{base}")
    lines = [
        f"muse_1043flatpix 02_analyze {pd.Timestamp.utcnow().isoformat()}",
        f"groups={len(V)} measurable={len(mm)} REPRODUCIBLE-PER-PIXEL-FLAT(pre-pixel)={len(pas)}",
        "gate singles (measurable): " + " ".join(f"g{i}={int(mm[f'gate{i}'].sum())}" for i in range(1, 6))
        + f" all={int((mm.gate1 & mm.gate2 & mm.gate3 & mm.gate4 & mm.gate5).sum())}",
        f"median A_repro_min_1e3={np.nanmedian(mm.A_repro_min_1e3):.4f} median sens_floor_1e3={np.nanmedian(mm.sens_floor_1e3):.4f} "
        f"median r_epoch_min={np.nanmedian(mm.r_epoch_min):.4f} median A_pix_1e3={np.nanmedian(mm.A_pix_1e3):.3f} "
        f"median noise_cons_1e3={np.nanmedian(mm.noise_cons_1e3):.3f}",
        f"median r_R={np.nanmedian(mm.r_R):.4f} median r_roll_p95={np.nanmedian(mm.r_roll_p95):.4f}",
        f"roll FP indicator: {n_roll_exceed} of {n_roll_tot} roll covariances exceed their group's min-pair cov",
        "passers: " + (", ".join(f"{r.filt} {r.det} A_repro={r.A_repro_min_1e3:.3f}e-3 r_min={r.r_epoch_min:.3f} A_pix={r.A_pix_1e3:.2f}e-3" for r in pas.itertuples()) if len(pas) else "none"),
        "near-misses (gates1-4 pass, g5 fail): " + (", ".join(f"{r.filt} {r.det}" for r in mm[(mm.gate1) & (mm.gate2) & (mm.gate3) & (mm.gate4) & (~mm.gate5)].itertuples()) or "none"),
        "leave-one-detector-out: " + "; ".join(loo),
        "filter ensemble >=5/18: " + (", ".join(f for f, s in pas.groupby('filt') if len(s) >= 5) or "none"),
        "flags among passers: " + ("; ".join(f"{r.filt} {r.det}:{r.flags}" for r in pas.itertuples()) if len(pas) else "n/a"),
    ]
    txt = "\n".join(lines) + "\n"
    open(f"{W}/summary.txt", "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
