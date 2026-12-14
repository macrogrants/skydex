"""muse_bulgeflatpix 02_analyze: frozen gates + cross-detector/filter.

Reads work/muse_bulgeflatpix/group_rows.csv and maps_stride4/*.npz,
applies the frozen RULES decision rules exactly (measurable;
PIXEL-FLAT-PATTERN gates 1-3), computes r_xdet/r_xfilt descriptive
flags and the leave-one-detector-out ensemble counts. Writes
verdicts_prepixel.csv + summary.txt. Pixel verification is 04."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_bulgeflatpix"


def corr_maps(a, b):
    av, bv = a.ravel(), b.ravel()
    m = np.isfinite(av) & np.isfinite(bv)
    if int(m.sum()) < 1000:
        return np.nan
    return float(np.corrcoef(av[m].astype(np.float64), bv[m].astype(np.float64))[0, 1])


def main():
    G = pd.read_csv(f"{W}/group_rows.csv", dtype={"filt": str, "det": str})
    # Amendment M1: repaired circular-shift covs (01b_shiftcontrols.py);
    # the as-run shift entries in group_rows.shcovs are NaN->0 degenerate
    # and only its finite permutation covs are retained.
    SC = {}
    scp = f"{W}/group_shiftcovs.csv"
    if os.path.exists(scp):
        sdf = pd.read_csv(scp, dtype={"filt": str, "det": str})
        for r in sdf.itertuples():
            try:
                SC[(r.filt, r.det)] = [float(x) for x in str(r.shiftcovs).split(";") if x and str(x).lower() != "nan"]
            except Exception:
                SC[(r.filt, r.det)] = []
    maps = {}
    for r in G.itertuples():
        p = f"{W}/maps_stride4/{r.filt}_{r.det}.npz"
        if os.path.exists(p):
            maps[(r.filt, r.det)] = np.load(p)["fullP4"]
    rows = []
    for r in G.itertuples():
        meas = bool(r.measurable) if isinstance(r.measurable, (bool, np.bool_)) else str(r.measurable).lower() in ("true", "1")
        covrms = float(r.covRMS_1e3) / 1000 if np.isfinite(r.covRMS_1e3) else np.nan
        perm_covs = []
        try:
            perm_covs = [float(x) for x in str(r.shcovs).split(";") if x and str(x).lower() != "nan"]
        except Exception:
            pass
        all_covs = perm_covs + SC.get((r.filt, r.det), [])
        sh_rms_all = [float(np.sqrt(c)) if np.isfinite(c) and c > 0 else 0.0 for c in all_covs]
        shmax = max(sh_rms_all) if sh_rms_all else np.nan
        covrms_b = float(r.covRMSB_1e3) / 1000 if np.isfinite(r.covRMSB_1e3) else np.nan
        g1 = meas and np.isfinite(covrms) and np.isfinite(shmax) and covrms >= 2 * shmax and covrms >= 1e-3
        g2 = meas and np.isfinite(r.r_split) and r.r_split >= 0.01
        g3 = (meas and np.isfinite(covrms) and np.isfinite(covrms_b) and covrms > 0
              and covrms_b >= 0.5 * covrms and np.isfinite(r.r_brightcorr) and r.r_brightcorr >= 0.5)
        passed = bool(g1 and g2 and g3)
        # cross-detector (same filter) and cross-filter (same det)
        my = maps.get((r.filt, r.det))
        xd, xf = [], []
        if my is not None:
            for (f2, d2), m2 in maps.items():
                if f2 == r.filt and d2 != r.det:
                    c = corr_maps(my, m2)
                    if np.isfinite(c):
                        xd.append(c)
                if d2 == r.det and f2 != r.filt:
                    c = corr_maps(my, m2)
                    if np.isfinite(c):
                        xf.append(c)
        r_xdet = float(np.median(xd)) if xd else np.nan
        r_xfilt = float(np.median(xf)) if xf else np.nan
        flags = []
        if np.isfinite(r_xdet) and r_xdet >= 0.5:
            flags.append("COMMON-GEOMETRY")
        if np.isfinite(r_xfilt) and r_xfilt >= 0.5:
            flags.append("FILTER-COMMON")
        if np.isfinite(r.r_rot) and r.r_rot >= 0.5:
            flags.append("SYMMETRIC")
        rows.append(dict(filt=r.filt, det=r.det, measurable=meas, commonP=r.commonP, commonB=r.commonB,
                         covRMS_1e3=r.covRMS_1e3, shmaxRMS_1e3=1000 * shmax if np.isfinite(shmax) else np.nan,
                         shcovs_all=";".join(f"{c:.6e}" for c in all_covs), r_split=r.r_split,
                         covRMSB_1e3=r.covRMSB_1e3, r_split_bright=r.r_split_bright,
                         r_brightcorr=r.r_brightcorr, r_rot=r.r_rot, rmsA_1e3=r.rmsA_1e3,
                         rmsB_1e3=r.rmsB_1e3, rmsFull_1e3=r.rmsFull_1e3, rmsDiff_1e3=r.rmsDiff_1e3,
                         rms_rowprof_1e3=r.rms_rowprof_1e3, rms_colprof_1e3=r.rms_colprof_1e3,
                         gate1=bool(g1), gate2=bool(g2), gate3=bool(g3),
                         verdict="PIXEL-FLAT-PATTERN" if passed else ("MEASURABLE-NO-PATTERN" if meas else "UNMEASURABLE"),
                         r_xdet=r_xdet, r_xfilt=r_xfilt, flags=";".join(flags)))
    V = pd.DataFrame(rows)
    V.to_csv(f"{W}/verdicts_prepixel.csv", index=False)
    mm = V[V.measurable]
    pas = V[V.verdict == "PIXEL-FLAT-PATTERN"]
    # shuffle/shift false-positive calibration for gates 1+2: a control
    # realisation passes if its covRMS >= 2*covRMS_real is false; compute
    # the distribution-free statement: fraction of controls whose cov
    # exceeds the real cov (per group), and controls passing the absolute
    # floor 1e-3 together with r>=0.01 implied by cov/(rmsA*rmsB).
    fp = 0; tot = 0
    for r in V.itertuples():
        try:
            covs = [float(x) for x in str(r.shcovs_all).split(";") if x and str(x).lower() != "nan"]
        except Exception:
            continue
        covrms_real = float(r.covRMS_1e3) / 1000 if np.isfinite(r.covRMS_1e3) else 0.0
        for c in covs:
            tot += 1
            cr = np.sqrt(c) if c > 0 else 0.0
            rr = c / ((r.rmsA_1e3 / 1000) * (r.rmsB_1e3 / 1000)) if np.isfinite(c) and r.rmsA_1e3 and r.rmsB_1e3 else np.nan
            if cr >= 1e-3 and np.isfinite(rr) and rr >= 0.01 and cr >= 2 * covrms_real:
                fp += 1
    loo = []
    for filt, sub in mm.groupby("filt"):
        base = int((sub.verdict == "PIXEL-FLAT-PATTERN").sum())
        loo.append(f"{filt}: pass {base}/18; leave-one-detector-out range "
                   f"{min(base - int(sub[sub.det == d].verdict.iloc[0] == 'PIXEL-FLAT-PATTERN') for d in sub.det)}-{base}")
    lines = [
        f"muse_bulgeflatpix 02_analyze {pd.Timestamp.utcnow().isoformat()}",
        f"groups={len(V)} measurable={len(mm)} PIXEL-FLAT-PATTERN(pre-pixel)={len(pas)}",
        f"gate singles (measurable): g1={int(mm.gate1.sum())} g2={int(mm.gate2.sum())} g3={int(mm.gate3.sum())} all={int((mm.gate1 & mm.gate2 & mm.gate3).sum())}",
        f"median covRMS_1e3={np.nanmedian(mm.covRMS_1e3):.4f} median shmaxRMS_1e3={np.nanmedian(mm.shmaxRMS_1e3):.4f} "
        f"median r_split={np.nanmedian(mm.r_split):.4f} median rmsFull_1e3={np.nanmedian(mm.rmsFull_1e3):.3f}",
        f"control FP (gates1+2 form on shift/shuffle realisations): {fp} of {tot}",
        "passers: " + (", ".join(f"{r.filt} {r.det} covRMS={r.covRMS_1e3:.3f}e-3 shmax={r.shmaxRMS_1e3:.3f}e-3 r={r.r_split:.3f} bright={r.covRMSB_1e3:.3f}e-3 rbc={r.r_brightcorr:.3f}" for r in pas.itertuples()) if len(pas) else "none"),
        "near-misses (g1+g2 pass, g3 fail): " + (", ".join(f"{r.filt} {r.det}" for r in mm[(mm.gate1) & (mm.gate2) & (~mm.gate3)].itertuples()) or "none"),
        "leave-one-detector-out: " + "; ".join(loo),
        f"filter ensemble >=5/18: " + (", ".join(f for f, s in pas.groupby('filt') if len(s) >= 5) or "none"),
        f"flags among passers: " + ("; ".join(f"{r.filt} {r.det}:{r.flags}" for r in pas.itertuples()) if len(pas) else "n/a"),
    ]
    txt = "\n".join(lines) + "\n"
    open(f"{W}/summary.txt", "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
