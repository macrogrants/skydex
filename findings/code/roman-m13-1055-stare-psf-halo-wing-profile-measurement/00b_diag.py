import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Pre-freeze catalogue diagnostic ONLY (counts): can a secondary tier
# (is_extended dropped; nn>2 core tier) populate F146 visit02 / core?
import os.path
import numpy as np, pandas as pd
from collections import Counter
OUT = "work/muse_m13halo"; RA0, DEC0 = 250.4234, 36.4615
def sep(ra, dec): return np.hypot((ra - RA0) * np.cos(np.radians(DEC0)), dec - DEC0) * 60
def main():
    exps = pd.read_csv(f"{OUT}/exposures_candidate.csv", dtype={"exp": str})
    C = Counter()
    for _, e in exps.iterrows():
        for det in range(1, 19):
            f = f"{OUT}/cat_slim/{e.exp}_wfi{det:02d}_{e.filt.lower()}.parquet"
            if not os.path.exists(f): continue
            t = pd.read_parquet(f); flux = t.psf_flux.values.astype(float)
            mag = 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
            snr = flux / np.where(t.psf_flux_err.values > 0, t.psf_flux_err.values, np.nan)
            r = sep(t.ra_psf.values.astype(float), t.dec_psf.values.astype(float))
            st = np.where(r < 5, "core", np.where(r < 10, "mid", "outer"))
            marg = (t.x_psf.values >= 1020) & (t.x_psf.values <= 3068) & (t.y_psf.values >= 1020) & (t.y_psf.values <= 3068)
            ext = t.is_extended.fillna(False).values.astype(bool)
            for lab, mlo, mhi in (("bright", 16, 18.5), ("faint", 20.5, 22)):
                base = (snr > 20) & (mag >= mlo) & (mag < mhi) & marg & np.isfinite(r)
                for nnlab, nnm in (("nn3", t.nn_distance.values > 3), ("nn2", t.nn_distance.values > 2), ("nn15", t.nn_distance.values > 1.5)):
                    for extlab, extm in (("notext", ~ext), ("anyext", np.ones(len(t), bool)), ("extonly", ext)):
                        mm = base & nnm & extm
                        for s in ("core", "mid", "outer"):
                            C[(e.filt, e.visit, lab, nnlab, extlab, s)] += int((mm & (st == s)).sum())
    lines = []
    for k in sorted(C):
        if k[2] == "bright" and k[5] == "core": lines.append(f"{k} {C[k]}")
    lines.append("---F146 bright all strata---")
    for k in sorted(C):
        if k[0] == "F146" and k[2] == "bright": lines.append(f"{k} {C[k]}")
    open(f"{OUT}/diag_counts.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
if __name__ == "__main__": main()
