import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import numpy as np, pandas as pd, pyarrow.parquet as pq

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LC = os.path.join(ROOT, "work/lmc/lc"); OUT = os.path.join(ROOT, "work/muse_oldclusters")
os.makedirs(OUT, exist_ok=True)
RA0, DEC0 = 80.5, -69.5; COSD = np.cos(np.deg2rad(DEC0))
COLS = ["ra","dec","psf_flux","psf_flux_err","sharpness","is_extended"]

def tangent(ra, dec):
    return (ra - RA0) * COSD * 3600.0, (dec - DEC0) * 3600.0

def load_epoch(d):
    rows_all, rows_cut = [], []
    for i in range(1, 19):
        det = f"wfi{i:02d}"
        t = pq.read_table(os.path.join(LC, f"{det}_d{d}_ref.parquet"), columns=COLS).to_pandas()
        xi, eta = tangent(t.ra.values, t.dec.values)
        t["xi"], t["eta"], t["epoch"], t["det"] = xi, eta, d, det
        rows_all.append(t[["xi","eta"]])
        mag = 31.4 - 2.5*np.log10(t.psf_flux.values.clip(min=1e-9))
        snr = t.psf_flux.values / t.psf_flux_err.values
        ok = (t.psf_flux_err.values > 0) & (snr >= 10) & (mag <= 22.5) & \
             (t.sharpness.values >= 0.35) & (t.sharpness.values <= 1.10)
        sub = t.loc[ok, ["xi","eta","epoch","det","is_extended"]].copy()
        sub["mag"], sub["snr"] = mag[ok], snr[ok]
        rows_cut.append(sub)
        print(det, d, len(t), int(ok.sum()), flush=True)
    return pd.concat(rows_all, ignore_index=True), pd.concat(rows_cut, ignore_index=True).reset_index(drop=True)

all0, samp0 = load_epoch(0)
_, samp1 = load_epoch(1)
all0.to_parquet(os.path.join(OUT, "pooled_all.parquet"))   # d0 mask sources (name kept)
samp0.to_parquet(os.path.join(OUT, "sample.parquet"))      # d0 primary
samp1.to_parquet(os.path.join(OUT, "sample_d1.parquet"))   # d1 confirmation
summary = {
    "d0_all": int(len(all0)), "d0_cut": int(len(samp0)), "d1_cut": int(len(samp1)),
    "d0_bright_mag<=20.5": int((samp0.mag <= 20.5).sum()),
    "d0_extended_frac": float(samp0.is_extended.mean()),
    "xi_range_d0": [float(samp0.xi.min()), float(samp0.xi.max())],
    "eta_range_d0": [float(samp0.eta.min()), float(samp0.eta.max())],
}
print(summary)
with open(os.path.join(OUT, "sample_summary.txt"), "w") as f:
    f.write(repr(summary) + "\n")
