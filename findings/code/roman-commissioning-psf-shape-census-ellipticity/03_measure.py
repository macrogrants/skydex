import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
# Step 3: PSF-shape census per frozen RULES (2026-12-12 + tile amendment).
# Catalogue-column estimators only. Outputs tables in work/muse_psfshape/.
import glob
import numpy as np, pandas as pd

SEED = 20261212

def e_of(d, col):
    pa = np.deg2rad(d[col].values.astype(float))
    return d["ellipticity"].values.astype(float) * np.exp(2j * pa)

def medvec(e):
    return np.median(e.real) + 1j * np.median(e.imag)

def sigma_of(e, med):
    dev = np.concatenate([e.real - med.real, e.imag - med.imag])
    return float(1.4826 * np.median(np.abs(dev - np.median(dev))))

def pa_deg(med):
    return float((0.5 * np.angle(med, deg=True)) % 180.0) if np.isfinite(med) else np.nan

def boot_se(e, rng, nb=200):
    n = len(e)
    if n < 10:
        return np.nan
    idx = rng.integers(0, n, size=(nb, n))
    meds = np.median(e.real[idx], axis=1) + 1j * np.median(e.imag[idx], axis=1)
    return float(np.sqrt(np.mean(np.abs(meds - medvec(e)) ** 2)))

def pct(v, qs):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    if len(v) == 0:
        return [np.nan] * len(qs)
    return [float(np.percentile(v, q)) for q in qs]

def group_stats(d, e, group_cols, rng, with_boot=True, extra_prefix=""):
    rows = []
    for keys, idx in d.groupby(group_cols).groups.items():
        idx = np.asarray(idx)
        sub = d.iloc[idx] if hasattr(d, "iloc") else d.loc[idx]
        ee = e[idx]
        med = medvec(ee); sig = sigma_of(ee, med)
        ae = np.abs(ee)
        rec = {}
        if not isinstance(keys, tuple):
            keys = (keys,)
        for c, k in zip(group_cols, keys):
            rec[c] = k
        rec.update(dict(n=int(len(idx)), n_exp=int(sub["exp"].nunique()),
            e1_med=float(med.real), e2_med=float(med.imag),
            e_med_abs=float(abs(med)), e_med_pa=pa_deg(med),
            sigma_e=float(sig), boot_se=boot_se(ee, rng) if with_boot else np.nan,
            e_p5=float(pct(ae, [5])[0]), e_p16=float(pct(ae, [16])[0]),
            e_p50=float(pct(ae, [50])[0]), e_p84=float(pct(ae, [84])[0]),
            e_p95=float(pct(ae, [95])[0]), e_p99=float(pct(ae, [99])[0]),
            frac_e_gt005=float(np.mean(ae > 0.05)), frac_e_gt010=float(np.mean(ae > 0.10)),
            frac_e_gt020=float(np.mean(ae > 0.20)), frac_e_gt030=float(np.mean(ae > 0.30)),
            semi_med=float(np.nanmedian(sub["semimajor"].values)),
            semi_p16=float(pct(sub["semimajor"].values, [16])[0]),
            semi_p84=float(pct(sub["semimajor"].values, [84])[0]),
            seminor_med=float(np.nanmedian(sub["semiminor"].values)),
            fwhm_med=float(np.nanmedian(sub["fwhm"].values)),
            sharp_med=float(np.nanmedian(sub["sharpness"].values)),
            axis_ell_med=float(np.nanmedian(1.0 - sub["semiminor"].values / np.where(sub["semimajor"].values > 0, sub["semimajor"].values, np.nan))),
            ))
        rows.append(rec)
    return pd.DataFrame(rows)

def main():
    rng = np.random.default_rng(SEED)
    files = sorted(glob.glob("work/muse_psfshape/cat_slim/*/*.parquet"))
    print("slim files:", len(files), flush=True)
    assert len(files) >= 900, f"expected >=900 slim files, got {len(files)} (run 02_fetch first)"
    df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    print("slim rows (mag 17.0-21.5):", len(df), flush=True)
    df["snr"] = df["psf_flux"] / df["psf_flux_err"]
    df["magbin"] = np.floor((df["mag"] - 17.5) / 0.5).astype(int)
    primary = ((df["mag"] >= 17.5) & (df["mag"] <= 21.0) & (df["snr"] > 50) &
               (df["nn_distance"] > 1.0) & (~df["is_extended"].fillna(False)) &
               (df["x_psf"] >= 20) & (df["x_psf"] <= 4060) & (df["y_psf"] >= 20) & (df["y_psf"] <= 4060))
    df["primary"] = primary
    print("primary rows:", int(primary.sum()), flush=True)
    prim = df[df["primary"]].copy().reset_index(drop=True)
    prim["qx"] = (prim["x_psf"] >= 2044).astype(int); prim["qy"] = (prim["y_psf"] >= 2044).astype(int)
    prim["bx"] = np.clip((prim["x_psf"] // 1024).astype(int), 0, 3)
    prim["by"] = np.clip((prim["y_psf"] // 1024).astype(int), 0, 3)
    prim["e_sky"] = e_of(prim, "orientation_sky")
    prim["e_pix"] = e_of(prim, "orientation_pix")

    # ---- flag costs (measured, not cuts) ----
    lines = []
    lines.append(f"slim files: {len(files)}; slim rows: {len(df)}; primary rows: {int(primary.sum())}")
    lines.append(f"exposures: {prim['exp'].nunique()} (selected {len(pd.read_csv('work/muse_psfshape/exposures_selected.csv'))})")
    for col in ["image_flags", "warning_flags", "psf_flags"]:
        v = prim[col].fillna(0).astype(np.int64).values
        costs = []
        for b in range(32):
            frac = float(np.mean((v >> b) & 1)) if len(v) else 0.0
            if frac > 0.005:
                costs.append(f"bit{b}(2^{b})={frac:.3f}")
        lines.append(f"{col}: bits >0.5% of primary: " + (", ".join(costs) if costs else "none"))
    lines.append(f"OTHER_BAD_PIXEL bit30 fraction of primary: {float(np.mean(((prim['image_flags'].fillna(0).astype(np.int64).values>>30)&1))):.4f}")
    lines.append(f"primary rows with image_flags==0: {float(np.mean(prim['image_flags'].fillna(0).values==0)):.4f}")

    # ---- per (exp,det,magbin) locus excesses (binaries v1 recipe) ----
    e = prim["e_sky"].values
    de = np.full(len(prim), np.nan); ze = np.full(len(prim), np.nan)
    ssig_arr = np.full(len(prim), np.nan); shsig_arr = np.full(len(prim), np.nan)
    def locus(idx):
        ee = e[idx]; med = medvec(ee); sig = max(sigma_of(ee, med), 1e-4)
        sm = prim["semimajor"].values[idx]; smed = np.median(sm)
        ss = max(1.4826 * np.median(np.abs(sm - smed)), 1e-4)
        sh = prim["sharpness"].values[idx]; shmed = np.median(sh)
        shs = max(1.4826 * np.median(np.abs(sh - shmed)), 1e-4)
        return med, sig, smed, ss, shmed, shs
    pooled = {}
    for k, idx in prim.groupby(["exp", "det"]).groups.items():
        pooled[k] = locus(np.asarray(idx))
    for k, idx in prim.groupby(["exp", "det", "magbin"]).groups.items():
        idx = np.asarray(idx)
        med, sig, smed, ss, shmed, shs = locus(idx) if len(idx) >= 30 else pooled[(k[0], k[1])]
        de[idx] = np.abs(e[idx] - med); ze[idx] = de[idx] / sig
        ssig_arr[idx] = (prim["semimajor"].values[idx] - smed) / ss
        shsig_arr[idx] = (prim["sharpness"].values[idx] - shmed) / shs
    prim["de"] = de; prim["z_e"] = ze; prim["semi_z"] = ssig_arr; prim["sharp_z"] = shsig_arr
    prim["e1_sky"] = prim["e_sky"].values.real; prim["e2_sky"] = prim["e_sky"].values.imag
    prim["e1_pix"] = prim["e_pix"].values.real; prim["e2_pix"] = prim["e_pix"].values.imag
    prim.drop(columns=["e_sky", "e_pix"]).to_parquet("work/muse_psfshape/primary_with_excess.parquet")

    # axis sanity
    axis_ell = 1.0 - prim["semiminor"].values / prim["semimajor"].values
    ok = np.isfinite(axis_ell) & np.isfinite(prim["ellipticity"].values)
    corr_axis = float(np.corrcoef(axis_ell[ok], prim["ellipticity"].values[ok])[0, 1])
    lines.append(f"corr(catalogue ellipticity, 1-semiminor/semimajor) = {corr_axis:.4f} (n={int(ok.sum())})")

    # ---- main tables ----
    per_det = group_stats(prim, prim["e_sky"].values, ["prog", "filt", "det"], rng)
    per_det_pix = group_stats(prim, prim["e_pix"].values, ["prog", "filt", "det"], rng, with_boot=False)
    per_det["e_med_abs_pix"] = per_det_pix["e_med_abs"].values
    per_det["e_med_pa_pix"] = per_det_pix["e_med_pa"].values
    per_det["sigma_e_pix"] = per_det_pix["sigma_e"].values
    per_det.to_csv("work/muse_psfshape/per_detector.csv", index=False)

    per_exp = group_stats(prim, prim["e_sky"].values, ["prog", "filt", "exp", "det"], rng, with_boot=False)
    per_exp.to_csv("work/muse_psfshape/per_exposure_detector.csv", index=False)

    quad = group_stats(prim, prim["e_sky"].values, ["prog", "filt", "det", "qx", "qy"], rng, with_boot=False)
    quad.to_csv("work/muse_psfshape/spatial_quadrant.csv", index=False)
    bin44 = group_stats(prim, prim["e_sky"].values, ["prog", "filt", "det", "bx", "by"], rng, with_boot=False)
    bin44.to_csv("work/muse_psfshape/spatial_4x4.csv", index=False)

    # stellar locus baseline per det + per magbin
    base_rows = []
    for keys, idx in prim.groupby(["prog", "filt", "det"]).groups.items():
        idx = np.asarray(idx); sub = prim.iloc[idx]
        base_rows.append(dict(prog=keys[0], filt=keys[1], det=int(keys[2]), n=int(len(idx)),
            de_p50=float(np.percentile(sub["de"], 50)), de_p90=float(np.percentile(sub["de"], 90)),
            de_p99=float(np.percentile(sub["de"], 99)),
            ze_p50=float(np.percentile(sub["z_e"], 50)), ze_p90=float(np.percentile(sub["z_e"], 90)),
            ze_p99=float(np.percentile(sub["z_e"], 99)),
            frac_z_gt3=float(np.mean(sub["z_e"] > 3)), frac_z_gt5=float(np.mean(sub["z_e"] > 5)),
            frac_z_gt6=float(np.mean(sub["z_e"] > 6)), frac_de_gt012=float(np.mean(sub["de"] > 0.12))))
    pd.DataFrame(base_rows).to_csv("work/muse_psfshape/stellar_locus_baseline.csv", index=False)
    mb_rows = []
    for keys, idx in prim.groupby(["prog", "filt", "magbin"]).groups.items():
        idx = np.asarray(idx); ee = prim["e_sky"].values[idx]
        mb_rows.append(dict(prog=keys[0], filt=keys[1], magbin=int(keys[2]),
            mag_lo=17.5 + 0.5 * int(keys[2]), n=int(len(idx)),
            e_med_abs=float(abs(medvec(ee))), sigma_e=float(sigma_of(ee, medvec(ee))),
            e_p50=float(np.percentile(np.abs(ee), 50)), frac_e_gt010=float(np.mean(np.abs(ee) > 0.10)),
            semi_med=float(np.median(prim["semimajor"].values[idx])),
            sharp_med=float(np.nanmedian(prim["sharpness"].values[idx]))))
    pd.DataFrame(mb_rows).to_csv("work/muse_psfshape/magbin_baseline.csv", index=False)

    # ---- filter dependence ----
    fd_rows = []
    for prog in ["1049", "1062"]:
        sub = per_det[per_det["prog"] == prog]
        ref_filt = "F062"
        ref = sub[sub["filt"] == ref_filt].set_index("det")
        for _, r in sub.iterrows():
            if r["det"] not in ref.index:
                continue
            rr = ref.loc[r["det"]]
            pa_diff = abs((float(r["e_med_pa"]) - float(rr["e_med_pa"]) + 90) % 180 - 90)
            fd_rows.append(dict(prog=prog, filt=r["filt"], det=int(r["det"]), ref_filt=ref_filt,
                e_med_abs=float(r["e_med_abs"]), e_med_abs_ref=float(rr["e_med_abs"]),
                d_e_med_abs=float(r["e_med_abs"] - rr["e_med_abs"]), pa_diff_deg=float(pa_diff),
                sigma_e=float(r["sigma_e"]), sigma_e_ratio=float(r["sigma_e"] / rr["sigma_e"]) if rr["sigma_e"] > 0 else np.nan,
                semi_med=float(r["semi_med"]), semi_ref=float(rr["semi_med"]),
                fwhm_med=float(r["fwhm_med"]), sharp_med=float(r["sharp_med"])))
    pd.DataFrame(fd_rows).to_csv("work/muse_psfshape/filter_dependence.csv", index=False)

    # ---- exposure scatter + split half ----
    scat_rows = []
    exp_order = {}
    for (prog, filt), exps in prim.groupby(["prog", "filt"])["exp"].unique().items():
        exp_order[(prog, filt)] = sorted(exps)
    e_sky = prim["e_sky"].values
    for (prog, filt, det), idx in prim.groupby(["prog", "filt", "det"]).groups.items():
        idx = np.asarray(idx)
        exps_sorted = exp_order[(prog, filt)]
        par = {ex: (i % 2) for i, ex in enumerate(exps_sorted)}
        sub_exp = prim["exp"].values[idx]
        odd = idx[np.array([par[x] == 1 for x in sub_exp])]
        even = idx[np.array([par[x] == 0 for x in sub_exp])]
        if len(odd) >= 20 and len(even) >= 20:
            diff = float(abs(medvec(e_sky[odd]) - medvec(e_sky[even])))
        else:
            diff = np.nan
        # per-exposure medians scatter
        meds = []
        for ex in exps_sorted:
            sel = idx[sub_exp == ex]
            if len(sel) >= 10:
                meds.append(medvec(e_sky[sel]))
        if len(meds) >= 2:
            mm = np.array(meds)
            scat = float(np.sqrt(np.var(mm.real) + np.var(mm.imag)))
        else:
            scat = np.nan
        scat_rows.append(dict(prog=prog, filt=filt, det=int(det), n_exp_scatter=int(len(meds)),
            exp_scatter_e=float(scat), split_half_diff=float(diff)))
    scat = pd.DataFrame(scat_rows)
    scat.to_csv("work/muse_psfshape/exposure_scatter.csv", index=False)

    # ---- controls: PA scramble x20 ----
    real_med = float(np.median(per_det["e_med_abs"].values))
    real_mean = float(np.mean(per_det["e_med_abs"].values))
    scr_meds = []
    gkeys = list(prim.groupby(["exp", "det", "magbin"]).groups.items())
    pa_sky = prim["orientation_sky"].values.astype(float)
    for it in range(20):
        r2 = np.random.default_rng(1000 + it)
        pa2 = pa_sky.copy()
        for k, idx in gkeys:
            idx = np.asarray(idx)
            pa2[idx] = r2.permutation(pa2[idx])
        e2 = prim["ellipticity"].values.astype(float) * np.exp(2j * np.deg2rad(pa2))
        vals = []
        for (prog, filt, det), idx in prim.groupby(["prog", "filt", "det"]).groups.items():
            vals.append(abs(medvec(e2[np.asarray(idx)])))
        scr_meds.append(float(np.median(vals)))
        print(f"scramble {it}: median |e_med| over dets = {scr_meds[-1]:.5f}", flush=True)
    # Uniform-PA null (amendment 2026-12-12): the within-cell shuffle above preserves
    # each (exp,det,magbin) PA histogram and hence its median vector in expectation,
    # so it cannot test group-median coherence. Primary null: uniform PA per row.
    uni_meds = []
    ell_all = prim["ellipticity"].values.astype(float)
    for it in range(20):
        r2 = np.random.default_rng(2000 + it)
        pa2 = r2.uniform(-90.0, 90.0, size=len(prim))
        e2 = ell_all * np.exp(2j * np.deg2rad(pa2))
        vals = []
        for (prog, filt, det), idx in prim.groupby(["prog", "filt", "det"]).groups.items():
            vals.append(abs(medvec(e2[np.asarray(idx)])))
        uni_meds.append(float(np.median(vals)))
        print(f"uniformPA {it}: median |e_med| over dets = {uni_meds[-1]:.5f}", flush=True)
    # planted vector recovery
    delta = 0.05 * np.exp(2j * np.deg2rad(30.0))
    plant_errs = []
    for (prog, filt, det), idx in prim.groupby(["prog", "filt", "det"]).groups.items():
        idx = np.asarray(idx)
        m0 = medvec(e_sky[idx]); m1 = medvec(e_sky[idx] + delta)
        plant_errs.append(float(abs(m1 - (m0 + delta))))
    # column-level planted check on one group (1018 F146 det 1)
    sel = prim[(prim["prog"] == "1018") & (prim["filt"] == "F146") & (prim["det"] == 1)].index.values
    e_new = e_sky[sel] + delta
    mag_new = np.abs(e_new); pa_new = (0.5 * np.angle(e_new, deg=True))
    e_rec = mag_new * np.exp(2j * np.deg2rad(pa_new))
    col_err = float(abs(medvec(e_rec) - (medvec(e_sky[sel]) + delta)))
    ctrl = pd.DataFrame([dict(test="real_median_e_med_abs", value=real_med),
        dict(test="real_mean_e_med_abs", value=real_mean),
        dict(test="scramble_median_of_median", value=float(np.median(uni_meds))),
        dict(test="scramble_mean_of_median", value=float(np.mean(uni_meds))),
        dict(test="scramble_sd_of_median", value=float(np.std(uni_meds))),
        dict(test="scramble_max_of_median", value=float(np.max(uni_meds))),
        dict(test="within_group_shuffle_median_of_median", value=float(np.median(scr_meds))),
        dict(test="within_group_shuffle_mean_of_median", value=float(np.mean(scr_meds))),
        dict(test="planted_median_err", value=float(np.median(plant_errs))),
        dict(test="planted_max_err", value=float(np.max(plant_errs))),
        dict(test="planted_column_level_err_1018F146_det1", value=col_err),
        dict(test="split_half_diff_median", value=float(np.nanmedian(scat["split_half_diff"].values))),
        dict(test="split_half_diff_max", value=float(np.nanmax(scat["split_half_diff"].values))),
        dict(test="exp_scatter_median", value=float(np.nanmedian(scat["exp_scatter_e"].values))),
        dict(test="corr_axis_ellipticity", value=corr_axis)])
    for i, v in enumerate(uni_meds):
        ctrl.loc[len(ctrl)] = dict(test=f"scramble_{i}_median", value=v)
    for i, v in enumerate(scr_meds):
        ctrl.loc[len(ctrl)] = dict(test=f"within_group_shuffle_{i}_median", value=v)
    ctrl.to_csv("work/muse_psfshape/controls.csv", index=False)
    lines.append(f"real median |e_med| over per-det groups: {real_med:.5f}; mean {real_mean:.5f}")
    lines.append(f"uniform-PA null x20 median-of-medians: mean {np.mean(uni_meds):.5f} sd {np.std(uni_meds):.5f} max {np.max(uni_meds):.5f}")
    lines.append(f"within-cell PA shuffle x20 (diagnostic, preserves cell PA histograms): median-of-medians {np.median(scr_meds):.5f}")
    lines.append(f"planted +0.05 at PA30 recovery err: median {np.median(plant_errs):.2e} max {np.max(plant_errs):.2e}; column-level err {col_err:.2e}")
    lines.append(f"split-half e_med diff: median {np.nanmedian(scat["split_half_diff"].values):.5f} max {np.nanmax(scat["split_half_diff"].values):.5f}")
    lines.append(f"per-exposure e_med scatter: median {np.nanmedian(scat["exp_scatter_e"].values):.5f}")
    open("work/muse_psfshape/measure_log.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
