import os
os.environ.setdefault("OMP_NUM_THREADS","1")
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1")
os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd, pyarrow.parquet as pq
OUT = "work/muse_photrepeat"
os.makedirs(OUT, exist_ok=True)
lines = []
def log(s):
    lines.append(str(s))
    print(s, flush=True)
for prog, path in [("1062", "work/ucd/edfs1062/det.parquet"), ("1084", "work/ucd/p1084_p00/det.parquet")]:
    pf = pq.ParquetFile(path)
    log("== %s %s rows=%d cols=%s" % (prog, path, pf.metadata.num_rows, pf.schema_arrow.names))
    need = [c for c in ["lab","ie","det","filt","epoch","psf_flux","psf_flux_err","is_extended","psf_flags","image_flags","edge","image_flags"] if c in pf.schema_arrow.names]
    need = sorted(set(need))
    t = pq.read_table(path, columns=need).to_pandas()
    log("read rows=%d" % len(t))
    if "psf_flux" in t and "psf_flux_err" in t:
        err = t.psf_flux_err.values.astype(float)
        sn = t.psf_flux.values.astype(float) / np.where(err > 0, err, np.nan)
        ok = np.isfinite(sn) & (sn >= 10) & (t.psf_flux.values > 0) & (err > 0)
        if "is_extended" in t:
            ok &= ~(t.is_extended.values.astype(bool))
        if "psf_flags" in t:
            ok &= (t.psf_flags.values == 0)
        if "edge" in t:
            ok &= (t.edge.values >= 20.0)
        ff = float((t.image_flags.values[ok] != 0).mean()) if ok.sum() and "image_flags" in t else float("nan")
        log("kept_primary_cuts=%d frac=%.4f flagged_image_frac_among_kept=%.4f" % (int(ok.sum()), ok.mean(), ff))
        if "epoch" in t and "filt" in t:
            log("epoch_filt_counts=%s" % (t.groupby(["epoch","filt"]).size().to_dict(),))
    del t
for det in ["wfi01","wfi02","wfi03","wfi04"]:
    for d in [0,1]:
        base = "work/lmc/lc/%s_d%d" % (det, d)
        try:
            e = pd.read_csv(base + "_exposures.csv")
            ref = pq.read_table(base + "_ref.parquet").to_pandas()
            psf = np.load(base + "_psf.npy", mmap_mode="r")
            err = np.load(base + "_err.npy", mmap_mode="r")
            clipf = float((np.asarray(err[::20, :]) >= 6e4).mean())
            extf = float(ref.is_extended.astype(bool).mean()) if "is_extended" in ref else float("nan")
            log("== 1018 %s d%d exposures=%d ref_rows=%d ref_cols=%s psf_shape=%s err_shape=%s mjd=%.3f-%.3f err_clip_frac_subsample=%.5f ref_ext_frac=%.4f" % (det, d, len(e), len(ref), list(ref.columns), psf.shape, err.shape, e.mjd_mid.min(), e.mjd_mid.max(), clipf, extf))
        except Exception as ex:
            log("== 1018 %s d%d ERROR %r" % (det, d, ex))
open(OUT + "/audit.txt", "w").write(chr(10).join(lines) + chr(10))
print("DONE audit")
