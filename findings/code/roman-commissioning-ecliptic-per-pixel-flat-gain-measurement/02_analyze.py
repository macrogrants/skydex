"""muse_eclipticflatpix 02_analyze: frozen gates + cross controls.

Reads work/muse_eclipticflatpix/group_rows.csv and maps_stride4/*.npz,
applies the frozen RULES decision rules exactly (measurable;
REPRODUCIBLE-PIXEL-GAIN gates 1-4), computes r_xdet/r_xfilt WITHIN
(prog,texp_class) only, cross-texp descriptive D-XT for 1020 (never
pooled, gates nothing), per-texp ensemble counts and the C1
false-positive calibration. False-positive form (fixed here before
this script runs): a control realisation cov_i counts as a false
positive if cov_i > 0, sqrt(cov_i) >= 1e-3, implied
r_i = cov_i/sqrt(var_e*var_l) > 5/sqrt(N_h), and cov_i exceeds the
real gate-1 floor 10*max(cov_null_med, sigma_cov) of its group.
Writes verdicts_prepixel.csv + summary.txt. Pixel verification is 04.
Stride-4 intermediates are deleted at the end of a successful run."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import shutil
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_eclipticflatpix"


def corr_maps(a, b):
    av, bv = a.ravel(), b.ravel()
    m = np.isfinite(av) & np.isfinite(bv)
    if int(m.sum()) < 1000:
        return np.nan
    return float(np.corrcoef(av[m].astype(np.float64), bv[m].astype(np.float64))[0, 1])


def is_true(x):
    return isinstance(x, (bool, np.bool_)) and bool(x) or str(x).lower() in ("true", "1")


def main():
    G = pd.read_csv(f"{W}/group_rows.csv", dtype={"filt": str, "det": str, "texp_class": str})
    maps = {}
    for r in G.itertuples():
        p = f"{W}/maps_stride4/{int(r.prog)}_{r.texp_class}_{r.filt}_{r.det}.npz"
        if os.path.exists(p):
            maps[(int(r.prog), str(r.texp_class), str(r.filt), str(r.det))] = np.load(p)["Fh4"]
    rows = []
    for r in G.itertuples():
        meas = bool(is_true(r.measurable))
        cov = float(r.cov_h) if np.isfinite(r.cov_h) else np.nan
        covrms = float(r.covRMS_h_1e3) / 1000 if np.isfinite(r.covRMS_h_1e3) else np.nan
        covrms_b = float(r.covRMS_bh_1e3) / 1000 if np.isfinite(r.covRMS_bh_1e3) else np.nan
        floor_cov = max(float(r.cov_null_med), float(r.sigma_cov)) if np.isfinite(r.cov_null_med) and np.isfinite(r.sigma_cov) else np.nan
        g1 = bool(meas and np.isfinite(cov) and np.isfinite(floor_cov) and floor_cov > 0 and cov > 10 * floor_cov and covrms >= 1e-3)
        g2 = bool(meas and np.isfinite(r.tiles_cov_pos) and int(r.tiles_cov_pos) >= 12 and np.isfinite(r.median_tile_A_repro_1e3) and float(r.median_tile_A_repro_1e3) > 0)
        g3 = bool(meas and np.isfinite(r.r_h) and int(r.common_h) > 0 and float(r.r_h) > 5.0 / np.sqrt(int(r.common_h)))
        g4 = bool(meas and np.isfinite(covrms) and np.isfinite(covrms_b) and covrms > 0 and covrms_b >= 0.5 * covrms
                  and np.isfinite(r.r_brightcorr_h) and float(r.r_brightcorr_h) >= 0.5)
        passed = bool(g1 and g2 and g3 and g4)
        my = maps.get((int(r.prog), str(r.texp_class), str(r.filt), str(r.det)))
        xd, xf = [], []
        if my is not None:
            for (p2, t2, f2, d2), m2 in maps.items():
                if (p2, t2) != (int(r.prog), str(r.texp_class)):
                    continue  # never across texp classes/programs in primary controls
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
        # cross-texp descriptive D-XT (1020 only, gates nothing)
        r_xt = np.nan
        if int(r.prog) == 1020 and my is not None:
            other_texp = "P1020_T307" if str(r.texp_class) == "P1020_T120" else ("P1020_T120" if str(r.texp_class) == "P1020_T307" else None)
            if other_texp:
                m2 = maps.get((1020, other_texp, str(r.filt), str(r.det)))
                if m2 is not None:
                    r_xt = corr_maps(my, m2)
        flags = []
        if np.isfinite(r_xdet) and r_xdet >= 0.5:
            flags.append("COMMON-GEOMETRY")
        if np.isfinite(r_xfilt) and r_xfilt >= 0.5:
            flags.append("FILTER-COMMON")
        if np.isfinite(r.r_rot_h) and float(r.r_rot_h) >= 0.5:
            flags.append("SYMMETRIC")
        rows.append(dict(prog=int(r.prog), texp_class=str(r.texp_class), filt=str(r.filt), det=str(r.det),
                         measurable=meas, common_h=int(r.common_h) if np.isfinite(r.common_h) else 0,
                         common_bh=int(r.common_bh) if np.isfinite(r.common_bh) else 0,
                         cov_h=cov, covRMS_h_1e3=r.covRMS_h_1e3, r_h=r.r_h, sigma_cov=r.sigma_cov,
                         cov_null_med=r.cov_null_med, shmax_amp_1e3=r.shmax_amp_1e3, floor_amp_1e3=r.floor_amp_1e3,
                         r_perm_p95=r.r_perm_p95, covRMS_bh_1e3=r.covRMS_bh_1e3, r_bh=r.r_bh,
                         r_brightcorr_h=r.r_brightcorr_h, r_rot_h=r.r_rot_h,
                         A_pix_h_1e3=r.A_pix_h_1e3, cov_raw=r.cov_raw, r_raw=r.r_raw,
                         tiles_cov_pos=r.tiles_cov_pos, median_tile_A_repro_1e3=r.median_tile_A_repro_1e3,
                         gate1=bool(g1), gate2=bool(g2), gate3=bool(g3), gate4=bool(g4),
                         verdict="REPRODUCIBLE-PIXEL-GAIN" if passed else ("MEASURABLE-NO-PATTERN" if meas else "UNMEASURABLE"),
                         r_xdet=r_xdet, r_xfilt=r_xfilt, r_xt_descriptive=r_xt, flags=";".join(flags)))
    V = pd.DataFrame(rows)
    V.to_csv(f"{W}/verdicts_prepixel.csv", index=False)
    mm = V[V.measurable]
    pas = V[V.verdict == "REPRODUCIBLE-PIXEL-GAIN"]
    # C1 false-positive calibration over shift/shuffle realisations
    fp = 0; tot = 0
    grow = {(int(r.prog), str(r.texp_class), str(r.filt), str(r.det)): r for r in G.itertuples()}
    for r in V.itertuples():
        if not r.measurable:
            continue
        gr = grow.get((int(r.prog), str(r.texp_class), str(r.filt), str(r.det)))
        if gr is None:
            continue
        try:
            covs = [float(x) for x in str(gr.null_covs).split(";") if x]
        except Exception:
            continue
        floor_cov = max(float(gr.cov_null_med), float(gr.sigma_cov)) if np.isfinite(gr.cov_null_med) and np.isfinite(gr.sigma_cov) else np.nan
        den = float(np.sqrt(gr.var_early_h * gr.var_late_h)) if np.isfinite(gr.var_early_h) and np.isfinite(gr.var_late_h) and gr.var_early_h > 0 and gr.var_late_h > 0 else np.nan
        for c in covs:
            tot += 1
            cr = np.sqrt(c) if c > 0 else 0.0
            rr = c / den if np.isfinite(den) and den > 0 else np.nan
            if c > 0 and cr >= 1e-3 and np.isfinite(rr) and np.isfinite(r.common_h) and r.common_h > 0 and rr > 5.0 / np.sqrt(int(r.common_h)) \
                    and np.isfinite(floor_cov) and c > 10 * floor_cov:
                fp += 1
    lines = [f"muse_eclipticflatpix 02_analyze {pd.Timestamp.utcnow().isoformat()}",
             f"groups={len(V)} measurable={len(mm)} REPRODUCIBLE-PIXEL-GAIN(pre-pixel)={len(pas)}",
             f"control FP (gate1+3 form on C1 realisations): {fp} of {tot}"]
    for (prog, texp), sub in V.groupby(["prog", "texp_class"], sort=True):
        msub = sub[sub.measurable]
        psub = sub[sub.verdict == "REPRODUCIBLE-PIXEL-GAIN"]
        lines.append(f"class prog={prog} {texp}: groups={len(sub)} measurable={len(msub)} passers={len(psub)} "
                     f"median covRMS_1e3={np.nanmedian(msub.covRMS_h_1e3) if len(msub) else np.nan:.4f} "
                     f"median floor_amp_1e3={np.nanmedian(msub.floor_amp_1e3) if len(msub) else np.nan:.4f} "
                     f"median r_h={np.nanmedian(msub.r_h) if len(msub) else np.nan:.5f} "
                     f"median A_pix_h_1e3={np.nanmedian(msub.A_pix_h_1e3) if len(msub) else np.nan:.2f}")
        lines.append(f"  gate singles (measurable): g1={int(msub.gate1.sum()) if len(msub) else 0} g2={int(msub.gate2.sum()) if len(msub) else 0} "
                     f"g3={int(msub.gate3.sum()) if len(msub) else 0} g4={int(msub.gate4.sum()) if len(msub) else 0} all={int((msub.gate1 & msub.gate2 & msub.gate3 & msub.gate4).sum()) if len(msub) else 0}")
        # ensemble: >=5/18 in >=2 filters of this class
        maj = []
        for f, s in psub.groupby("filt"):
            if len(s) >= 5:
                maj.append(f)
        lines.append(f"  ensemble >=5/18 detectors passing in filter(s): {maj or 'none'} (majority pattern iff >=2 filters)")
        xt = sub[np.isfinite(sub.r_xt_descriptive)] if "r_xt_descriptive" in sub else sub
        if len(xt):
            lines.append(f"  D-XT descriptive (1020 cross-texp only): n={len(xt)} median r_xt={np.nanmedian(xt.r_xt_descriptive):.3f}")
    lines.append("passers: " + (", ".join(f"{int(r.prog)} {r.texp_class} {r.filt} {r.det} covRMS={r.covRMS_h_1e3:.3f}e-3 floor={r.floor_amp_1e3:.3f}e-3 r={r.r_h:.4f}"
                                          for r in pas.itertuples()) if len(pas) else "none"))
    # near misses: measurable passing g1+g2+g3 fail g4, and passing g1 only etc (informative)
    nm = mm[(mm.gate1) & (mm.gate2) & (mm.gate3) & (~mm.gate4)] if len(mm) else mm
    lines.append(f"near-misses (g1+g2+g3 pass, g4 fail): {len(nm)}: " + (", ".join(f"{int(r.prog)} {r.texp_class} {r.filt} {r.det}" for r in nm.itertuples()) or "none"))
    lines.append("flags among passers: " + ("; ".join(f"{int(r.prog)} {r.texp_class} {r.filt} {r.det}:{r.flags}" for r in pas.itertuples()) if len(pas) else "n/a"))
    txt = "\n".join(lines) + "\n"
    open(f"{W}/summary.txt", "w").write(txt)
    print(txt)
    # delete stride-4 intermediates (no longer needed; pixelcheck recomputes from frames)
    mdir = f"{W}/maps_stride4"
    if os.path.isdir(mdir):
        shutil.rmtree(mdir)
        print(f"deleted stride-4 intermediates {mdir}")


if __name__ == "__main__":
    main()
