"""Colour control for the GRB 060116 host candidate (session 4, 2026-12-12).
Question: is F062 - F106 > 2.2 unusual for galaxies of similar brightness in the same 88-arcsec stack, which share
the same Galactic foreground extinction? Uses work/grb/meas/060116/sources.csv (Kron fluxes in nJy, ekron = noise).
Prints the distribution of F062-F106 (flux ratio based; 3-sigma upper limits where F062 < 3 sigma)."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd
S = pd.read_csv("work/grb/meas/060116/sources.csv")
ab = lambda f: 31.4 - 2.5 * np.log10(f)
cand = S.iloc[(np.hypot(S.ra - 84.692869, S.dec + 5.436943)).argmin()]
sel = S[(S.extended == True) & (S.snr_det >= 5) & (S.kron_f106 > 0)].copy()
sel["m106"] = ab(sel.kron_f106)
sel = sel[(sel.m106 > 24.0) & (sel.m106 < 26.0)]
det = sel.kron_f062 > 3 * sel.ekron_f062
c = np.where(det, ab(sel.kron_f062.clip(lower=1e-9)) - sel.m106, ab(3 * sel.ekron_f062) - sel.m106)
sel["c"] = c; sel["det062"] = det
print("candidate label", int(cand.label), "F106 %.2f" % ab(cand.kron_f106), "F062 flux %.1f +- %.1f nJy" % (cand.kron_f062, cand.ekron_f062),
      "-> F062-F106 %s %.2f" % ((">" if cand.kron_f062 < 3 * cand.ekron_f062 else "="), (ab(max(cand.kron_f062, 3 * cand.ekron_f062)) - ab(cand.kron_f106))))
print("comparison: extended, S/N>=5, 24 < F106 < 26:", len(sel), "galaxies;", int(det.sum()), "detected in F062 at 3 sigma")
print("  detected: F062-F106 median %.2f, 16-84%% %.2f..%.2f" % ((np.median(sel.c[det]),) + tuple(np.percentile(sel.c[det], [16, 84]))) if det.sum() else "  none detected")
print("  undetected (lower limits on colour): n=%d, limits median %.2f" % ((~det).sum(), np.median(sel.c[~det]) if (~det).sum() else np.nan))
print("  fraction of comparison galaxies NOT detected in F062: %.2f" % (1 - det.mean()))
print("  fraction with colour (or limit) >= 2.2: %.2f" % (sel.c >= 2.2).mean())
