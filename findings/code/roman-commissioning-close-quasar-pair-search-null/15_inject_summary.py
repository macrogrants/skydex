"""Injection summary: efficiency of the whole chain against separation, flux ratio and primary S/N, and the
resolving limit of rules section 7 (separation at which the CONFIRMED efficiency reaches 50% for q >= 0.3 and
primary S/N >= 60). usage: 15_inject_summary.py [injdir]   Writes efficiency.csv, limit.json
Modes: "model"          PSF-model companions injected on the parents themselves (the quoted limit);
       "model_on_stars" the same on Gaia control stars, i.e. on primaries that are certainly point sources;
       "star"           real star stamps added to the parents, single-exposure detection only (checks the PSF model)."""
import os, sys, glob, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import pandas as pd
os.chdir(ROOT)
D = sys.argv[1] if len(sys.argv) > 1 else WORK + "/inj"
EDG = np.array([0.05, 0.07, 0.10, 0.14, 0.20, 0.28, 0.40, 0.60, 0.90, 1.4, 2.2, 3.4, 5.0])
QB = [(0.03, 0.1), (0.1, 0.3), (0.3, 1.0)]; SB = [(20, 60), (60, 150), (150, 1e9)]
cen = np.sqrt(EDG[:-1] * EDG[1:])


def cross50(sep_c, eff):
    """Smallest separation at which the efficiency rises through 0.5 and stays >= 0.5 in the next bin (log interpolation)."""
    for i in range(1, len(eff)):
        if np.isfinite(eff[i - 1]) and np.isfinite(eff[i]) and eff[i - 1] < 0.5 <= eff[i] and (i + 1 >= len(eff) or not np.isfinite(eff[i + 1]) or eff[i + 1] >= 0.5):
            f = (0.5 - eff[i - 1]) / (eff[i] - eff[i - 1])
            return float(np.exp(np.log(sep_c[i - 1]) + f * (np.log(sep_c[i]) - np.log(sep_c[i - 1]))))
    return None


out = {}; rows = []
for MODE, PRE, files in (("model", "", sorted(glob.glob(D + "/model_[0-9]*.parquet"))), ("model_on_stars", "stars_", sorted(glob.glob(D + "/modelS_*.parquet")))):
    if not files: continue
    I = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    I = I[I.n_use >= 2]                                   # confirmation needs two usable exposures
    out[MODE + "_injections"] = int(len(I)); out[MODE + "_objects"] = int(I.oid.nunique())
    for filt in ["all"] + sorted(I.filt.unique()):
        Jf = I if filt == "all" else I[I.filt == filt]
        for (qa, qb) in QB:
            for (sa, sb) in SB + [(60, 1e9)]:
                g = Jf[(Jf.q >= qa) & (Jf.q < qb) & (Jf.sn_med >= sa) & (Jf.sn_med < sb)]
                n = np.histogram(g.sep, EDG)[0]; k = np.histogram(g.sep[g.found], EDG)[0]; k1 = np.histogram(g.sep[g.n_single >= 1], EDG)[0]
                eff = np.where(n >= 8, k / np.maximum(n, 1), np.nan)
                for i in range(len(cen)):
                    rows.append(dict(mode=MODE, filt=filt, q_lo=qa, q_hi=qb, sn_lo=sa, sn_hi=sb, sep_lo=EDG[i], sep_hi=EDG[i + 1], n=int(n[i]), confirmed=int(k[i]),
                                     eff=k[i] / n[i] if n[i] else np.nan, single_exposure=int(k1[i]), eff_single=k1[i] / n[i] if n[i] else np.nan))
                if (qa, qb) == (0.3, 1.0) and (sa, sb) == (60, 1e9):
                    out[PRE + "limit50_arcsec_q0.3_sn60_" + filt] = cross50(cen, eff)
                    out[PRE + "plateau_eff_0.6_5_" + filt] = float(k[7:].sum() / max(n[7:].sum(), 1)); out[PRE + "n_" + filt] = int(n.sum())
                if (qa, qb) == (0.1, 0.3) and (sa, sb) == (60, 1e9):
                    out[PRE + "limit50_arcsec_q0.1-0.3_sn60_" + filt] = cross50(cen, eff)
                    out[PRE + "plateau_eff_q0.1-0.3_0.6_5_" + filt] = float(k[7:].sum() / max(n[7:].sum(), 1))
                if (qa, qb) == (0.3, 1.0) and (sa, sb) == (20, 60):
                    out[PRE + "limit50_arcsec_q0.3_sn20-60_" + filt] = cross50(cen, eff)
    f = I[I.found]      # recovered flux ratio and separation of found injections
    out[PRE + "q_rec_over_q_median"] = float((f.q_rec / f.q).median()); out[PRE + "sep_rec_minus_sep_rms_arcsec"] = float(np.sqrt(((f.sep_rec - f.sep) ** 2).mean()))
fs = sorted(glob.glob(D + "/star_*.parquet"))
if fs:
    S = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True); S = S[S.usable]
    out["star_injections"] = int(len(S))
    for (qa, qb) in QB:
        for (sa, sb) in SB + [(60, 1e9)]:
            g = S[(S.q >= qa) & (S.q < qb) & (S.sn >= sa) & (S.sn < sb)]
            n = np.histogram(g.sep, EDG)[0]; k = np.histogram(g.sep[g.found], EDG)[0]
            for i in range(len(cen)):
                rows.append(dict(mode="star", filt="all", q_lo=qa, q_hi=qb, sn_lo=sa, sn_hi=sb, sep_lo=EDG[i], sep_hi=EDG[i + 1], n=int(n[i]), confirmed=np.nan, eff=np.nan,
                                 single_exposure=int(k[i]), eff_single=k[i] / n[i] if n[i] else np.nan))
            if (qa, qb) == (0.3, 1.0) and (sa, sb) == (60, 1e9):
                out["star_limit50_single_arcsec_q0.3_sn60"] = cross50(cen, np.where(n >= 8, k / np.maximum(n, 1), np.nan))
                out["star_n_q0.3_sn60"] = int(n.sum())
R = pd.DataFrame(rows); R.to_csv(D + "/efficiency.csv", index=False)
m = R[(R["mode"] == "model") & (R.filt == "all") & (R.q_lo == 0.3) & (R.sn_lo == 60) & (R.sn_hi == 1e9)]
if len(m):
    out["model_limit50_single_arcsec_q0.3_sn60"] = cross50(cen, np.where(m.n >= 8, m.eff_single, np.nan))
json.dump(out, open(D + "/limit.json", "w"), indent=1)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
print(json.dumps(out, indent=1))
if len(R):
    t = R[(R.filt == "all") & (R.sn_lo == 60) & (R.sn_hi == 1e9)]
    print(t.pivot_table(index=["sep_lo", "sep_hi"], columns=["mode", "q_lo"], values="eff").round(2).to_string())
    print(t.pivot_table(index=["sep_lo", "sep_hi"], columns=["mode", "q_lo"], values="eff_single").round(2).to_string())
    print(t.pivot_table(index=["sep_lo", "sep_hi"], columns=["mode", "q_lo"], values="n").to_string())
