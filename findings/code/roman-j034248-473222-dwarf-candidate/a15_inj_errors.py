"""Measurement errors from the injected models: fitted minus injected Re, <mu>e and total magnitude for recovered models,
per injected (Re, mu) bin.  usage: a15_inj_errors.py <tag>    output: work/dwarfgal/<tag>/inj_fit_errors.csv"""
import sys, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore"); tag = sys.argv[1]; W = "work/dwarfgal/" + tag
I = pd.read_csv(W + "/inj_recovery.csv"); F = pd.read_csv(W + "/fits_inj16_0.csv"); I = I[I.covered & ~I.real_near & I.det & (I.id.astype(str) != "")]; M = I.merge(F, on="id", how="inner", suffixes=("", "_fit"))
M["mtot_inj"] = M.mu - 2.5 * np.log10(2 * np.pi * M.re ** 2 * 0.7); M["d_m"] = M.mtot - M.mtot_inj; M["d_mu"] = M.mu_e_mean - M.mu; M["r_re"] = M.re_as / M.re; M["fit_ok"] = (M.A8 == True)
rows = []
for (re, mu), g in M.groupby(["re", "mu"]):
    k = g[g.fit_ok]
    if len(k) < 4: rows.append(dict(re=re, mu=mu, n_recovered=len(g), n_fit_ok=len(k))); continue
    q = lambda v: np.percentile(v, [16, 50, 84])
    a, b, c = q(k.d_m); d, e, f = q(k.r_re); g1, g2, g3 = q(k.d_mu)
    rows.append(dict(re=re, mu=mu, n_recovered=len(g), n_fit_ok=len(k), dm_med=b, dm_lo=a, dm_hi=c, re_ratio_med=e, re_ratio_lo=d, re_ratio_hi=f, dmu_med=g2, dmu_lo=g1, dmu_hi=g3, n_med=np.median(k.n), q_med=np.median(k.q)))
R = pd.DataFrame(rows).round(3); R.to_csv(W + "/inj_fit_errors.csv", index=False); pd.set_option("display.width", 220); print(R.to_string(index=False))
