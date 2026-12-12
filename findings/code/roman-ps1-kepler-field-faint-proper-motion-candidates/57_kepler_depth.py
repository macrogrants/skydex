"""Field C: depth of the Roman per-exposure catalogues (F146, 28 s) from the catalogue's own PSF-flux errors: the median
magnitude of sources at S/N 5 and 10 in 40 randomly chosen exposures. usage: 57_kepler_depth.py   out: work/pm/kepler1087/depth.txt"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import glob, numpy as np, pandas as pd
OUT = "work/pm/kepler1087"; fs = sorted(glob.glob(OUT + "/roman/r*_f146.parquet")); rs = np.random.RandomState(5); out = []
for f in rs.choice(fs, 40, replace=False):
    d = pd.read_parquet(f, columns=["psf_flux", "psf_flux_err"]); s = d.psf_flux.values / d.psf_flux_err.values; m = 31.4 - 2.5 * np.log10(np.maximum(d.psf_flux.values, 1e-3))
    for lo, hi, t in ((4.5, 5.5, 5), (9, 11, 10)):
        k = (s > lo) & (s < hi) & np.isfinite(m); out.append((t, np.median(m[k]), k.sum(), len(d)))
o = pd.DataFrame(out, columns=["snr", "mag", "n", "ntot"]); txt = ["depth from the PSF-flux errors of %d exposures drawn at random from %d (formal errors; no injection test of completeness was made)" % (40, len(fs))]
for t in (5, 10):
    a = o[o.snr == t].mag; txt.append("S/N %d: F146 AB median %.2f (5-95%% of exposures %.2f to %.2f)" % (t, a.median(), a.quantile(0.05), a.quantile(0.95)))
txt.append("sources per exposure (18 detectors): median %d" % o.ntot.median())
txt.append("the proper-motion search is limited by the first epoch (PS1 mean objects with 5 or more detections, about i 21.5 to 22), not by Roman")
open(OUT + "/depth.txt", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
