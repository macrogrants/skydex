import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, json
rng = np.random.default_rng(20261213)
def plane_from_vals(u, v, vals):
    A = np.column_stack([np.ones_like(u), u, v])
    coef, *_ = np.linalg.lstsq(A, vals, rcond=None)
    return coef
def med(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    return float(np.median(a)) if len(a) else float("nan")
def p16_84(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    return (float(np.percentile(a,16)), float(np.percentile(a,84))) if len(a) else (float("nan"), float("nan"))
frames = pd.read_csv("work/muse_skyslope/frames.csv", dtype={"exp": str})
ok = frames[(frames.status == "OK") & (frames.badq != "BADQ")].copy()
ok["chk_mag"] = np.hypot(ok.chk_dbx_njy_as2, ok.chk_dby_njy_as2)
ok["bright_vecdiff"] = np.hypot(ok.dbx_bright, ok.dby_bright)
S = {}
S["n_frames_total"] = int(len(frames)); S["n_ok"] = int(len(ok))
S["n_badq"] = int((frames.badq == "BADQ").sum()); S["n_error"] = int((frames.status == "ERROR").sum())
S["n_exposures"] = int(ok.drop_duplicates(["prog","exp"]).shape[0])
lo, hi = p16_84(ok.grad_mag)
S["grad_mag_median"] = med(ok.grad_mag); S["grad_mag_p16"] = lo; S["grad_mag_p84"] = hi
S["grad_mag_frac_level_median"] = med(ok.grad_mag / ok.plane_a_njy_as2.replace(0, np.nan))
S["level_median"] = med(ok.plane_a_njy_as2)
S["chk_mag_median"] = med(ok.chk_mag)
S["grad_over_chk_median"] = med(ok.grad_mag / ok.chk_mag.replace(0, np.nan))
S["frac_grad_gt_2chk"] = float(np.mean(ok.grad_mag > 2*ok.chk_mag)) if len(ok) else float("nan")
S["bright_vecdiff_median"] = med(ok.bright_vecdiff)
S["bright_vecdiff_frac_grad_median"] = med(ok.bright_vecdiff / ok.grad_mag.replace(0, np.nan))
S["frac_usable_median"] = med(ok.frac_usable0)
pa = np.radians(ok.grad_pa_deg.to_numpy(float))
S["pa_unit_R_all"] = float(np.hypot(np.mean(np.cos(pa)), np.mean(np.sin(pa)))) if len(pa) else float("nan")
S["pa_circular_mean_deg"] = float(np.degrees(np.arctan2(np.mean(np.sin(pa)), np.mean(np.cos(pa))))) if len(pa) else float("nan")
rows = []
for (prog, filt), g in ok.groupby(["prog","filt"]):
    rows.append(dict(prog=int(prog), filt=filt, n=len(g), level_med=med(g.plane_a_njy_as2),
                     grad_med=med(g.grad_mag), bx_med=med(g.bx_njy_as2), by_med=med(g.by_njy_as2),
                     chk_med=med(g.chk_mag), brightdiff_med=med(g.bright_vecdiff)))
pf = pd.DataFrame(rows); pf.to_csv("work/muse_skyslope/per_prog_filt.csv", index=False)
S["per_prog_filt"] = {f"{r.prog}_{r.filt}": float(r.grad_med) for r in pf.itertuples()}
erows = []
for (prog, exp, filt), g in ok.groupby(["prog","exp","filt"]):
    vec = g[["bx_njy_as2","by_njy_as2"]].to_numpy(float); mags = np.hypot(vec[:,0], vec[:,1])
    R = float(np.hypot(np.mean(vec[:,0]), np.mean(vec[:,1])) / np.mean(mags)) if len(g) and np.mean(mags) > 0 else float("nan")
    erows.append(dict(prog=int(prog), exp=exp, filt=filt, ndet=len(g), R_exp=R,
                      mean_bx=float(np.mean(vec[:,0])), mean_by=float(np.mean(vec[:,1])),
                      mean_mag=float(np.mean(mags)), med_mag=med(mags)))
expdf = pd.DataFrame(erows)
nullR = {}
for prog, g in ok.groupby("prog"):
    vec = g[["bx_njy_as2","by_njy_as2"]].to_numpy(float); mags = np.hypot(vec[:,0], vec[:,1])
    vals = []
    for _ in range(1000):
        idx = rng.integers(0, len(vec), size=18); v = vec[idx]; m = mags[idx]
        vals.append(float(np.hypot(np.mean(v[:,0]), np.mean(v[:,1])) / np.mean(m)) if np.mean(m) > 0 else np.nan)
    nullR[int(prog)] = vals
    mask = expdf["prog"] == prog
    expdf.loc[mask, "R_null_med"] = float(np.nanmedian(vals))
    expdf.loc[mask, "R_null_p95"] = float(np.nanpercentile(vals, 95))
expdf = expdf.sort_values(["prog","filt"]); expdf.to_csv("work/muse_skyslope/per_exposure_coherence.csv", index=False)
S["R_exp_median"] = med(expdf.R_exp); S["R_exp_max"] = float(expdf.R_exp.max()) if len(expdf) else float("nan")
S["n_exp_R_gt_nullp95"] = int((expdf.R_exp > expdf.R_null_p95).sum()) if len(expdf) else 0
S["null_R_med_by_prog"] = {str(k): float(np.nanmedian(v)) for k, v in nullR.items()}
S["null_R_p95_by_prog"] = {str(k): float(np.nanpercentile(v, 95)) for k, v in nullR.items()}
drows = []
for (prog, det), g in ok.groupby(["prog","det"]):
    vec = g[["bx_njy_as2","by_njy_as2"]].to_numpy(float); mags = np.hypot(vec[:,0], vec[:,1])
    R = float(np.hypot(np.mean(vec[:,0]), np.mean(vec[:,1])) / np.mean(mags)) if len(g) and np.mean(mags) > 0 else float("nan")
    drows.append(dict(prog=int(prog), det=det, n=len(g), R_det=R, mean_bx=float(np.mean(vec[:,0])),
                      mean_by=float(np.mean(vec[:,1])), mean_mag=float(np.mean(mags))))
detdf = pd.DataFrame(drows); detdf.to_csv("work/muse_skyslope/per_detector.csv", index=False)
S["R_det_median"] = med(detdf.R_det) if len(detdf) else float("nan")
crows = []; flips = []
for r in ok.itertuples():
    path = f"work/muse_skyslope/blocks/{r.exp}_{r.det}_{r.filt.lower()}.npz"
    if not os.path.exists(path):
        continue
    z = np.load(path); G = z["G"]
    ys, xs = np.where(np.isfinite(G)); vals = G[ys, xs]
    if len(vals) < 100:
        continue
    u = (xs*128.0 + 64.0 - 2043.5) / 2043.5; v = (ys*128.0 + 64.0 - 2043.5) / 2043.5
    A = np.column_stack([np.ones_like(u), u, v]); pinv = np.linalg.pinv(A)
    coef = pinv @ vals
    sh = []
    for _ in range(200):
        c = pinv @ rng.permutation(vals); sh.append(float(np.hypot(c[1], c[2])))
    crows.append(dict(prog=int(r.prog), filt=r.filt, exp=r.exp, det=r.det,
                      grad_mag=float(np.hypot(coef[1], coef[2])),
                      shuffle_mag_med=float(np.median(sh)), shuffle_mag_p95=float(np.percentile(sh, 95))))
    devs = []
    for Gf, sx, sy in [(np.fliplr(G), -1, 1), (np.flipud(G), 1, -1), (np.rot90(G, 2), -1, -1)]:
        ys2, xs2 = np.where(np.isfinite(Gf))
        u2 = (xs2*128.0 + 64.0 - 2043.5) / 2043.5; v2 = (ys2*128.0 + 64.0 - 2043.5) / 2043.5
        c2 = plane_from_vals(u2, v2, Gf[ys2, xs2])
        devs.append(abs(float(c2[1] - sx*coef[1]))); devs.append(abs(float(c2[2] - sy*coef[2])))
    flips.append(dict(prog=int(r.prog), exp=r.exp, det=r.det, max_flip_dev=float(np.nanmax(devs)) if devs else np.nan))
cdf = pd.DataFrame(crows); cdf.to_csv("work/muse_skyslope/block_shuffle_controls.csv", index=False)
fdf = pd.DataFrame(flips); fdf.to_csv("work/muse_skyslope/flip_checks.csv", index=False)
S["shuffle_mag_median_med"] = med(cdf.shuffle_mag_med) if len(cdf) else float("nan")
S["shuffle_mag_p95_med"] = med(cdf.shuffle_mag_p95) if len(cdf) else float("nan")
S["frac_real_gt_shuffle_p95"] = float(np.mean(cdf.grad_mag > cdf.shuffle_mag_p95)) if len(cdf) else float("nan")
S["flip_max_dev_max"] = float(fdf.max_flip_dev.max()) if len(fdf) else float("nan")
S["flip_max_dev_median"] = med(fdf.max_flip_dev) if len(fdf) else float("nan")
rep = {}
try:
    old = pd.read_csv("work/muse_skybg/frames.csv", dtype={"exp": str})
    old = old[(old.tier == "earliest") & (old.status == "OK") & (old.badq != "BADQ")]
    m = ok.merge(old, on=["prog","filt","det"], suffixes=("_new", "_old"))
    if len(m):
        rep["n_matched"] = int(len(m))
        rep["corr_bx"] = float(np.corrcoef(m["bx_njy_as2"], m["plane_bx_njy_as2"])[0,1])
        rep["corr_by"] = float(np.corrcoef(m["by_njy_as2"], m["plane_by_njy_as2"])[0,1])
        dv = np.hypot(m["bx_njy_as2"] - m["plane_bx_njy_as2"], m["by_njy_as2"] - m["plane_by_njy_as2"])
        rep["vecdiff_med"] = float(np.median(dv))
        rep["vecdiff_frac_newmag_med"] = float(np.median(dv / m["grad_mag"].replace(0, np.nan)))
        rep["old_grad_med"] = float(np.median(m["grad_mag_njy_as2"]))
        rep["new_grad_med_matched"] = float(np.median(m["grad_mag"]))
        rep["frac_new_gt_old_mag"] = float(np.mean(m["grad_mag"] > m["grad_mag_njy_as2"]))
    m.to_csv("work/muse_skyslope/repeatability_vs_pr921.csv", index=False)
except Exception as e:
    rep["error"] = f"{type(e).__name__}: {e}"
S["repeatability_vs_pr921"] = rep
S["per_exposure_rows"] = expdf.to_dict("records")
with open("work/muse_skyslope/summary.json", "w") as fh:
    json.dump(S, fh, indent=2, default=float)
with open("work/muse_skyslope/controls_summary.txt", "w") as fh:
    for k in sorted(S):
        if k != "per_exposure_rows":
            fh.write(f"{k}: {S[k]}\n")
print(json.dumps({k: v for k, v in S.items() if k != "per_exposure_rows"}, indent=2, default=float))
print("exposures:\n", expdf.to_string(index=False))
