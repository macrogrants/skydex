"""One light-curve table per object: every date and filter (F158/F184 at up to two exposures per date from the screening run,
F087/F106/F129/F146 at up to six from tag p1084_b), flux, statistical error, error with the 2 per cent floor, AB or 3 sigma limit,
exposures, detectors, within-date chi2; reference level per filter (weighted mean of the reference dates, floor included), the
flux above it and its significance.  usage: p1084b_table.py -> work/transients2/p1084_b/<id>/by_date.csv, reference.csv; summary lc_all.txt"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p1084b_lib as B
txt = []
for cid in B.IDS:
    sense, rr, cr = B.CFG[cid]; l = B.lc(cid); os.makedirs(B.OUT + cid, exist_ok=True); refs = []
    l["is_ref"] = B.in_range(l.epoch, rr); l["is_chg"] = B.in_range(l.epoch, cr); l["ref_nJy"] = np.nan; l["ref_err"] = np.nan
    for filt, g in l.groupby("filt"):
        r = g[g.is_ref]
        if len(r):
            m, e = B.wmean(r.flux_nJy, r.err_fl); chi = float((((r.flux_nJy - m) / r.err_fl) ** 2).sum()); l.loc[g.index, "ref_nJy"] = m; l.loc[g.index, "ref_err"] = e
            refs.append(dict(filt=filt, n_ref_dates=len(r), ref_dates=" ".join(r.epoch.astype(str).str[5:]), ref_nJy=round(m, 1), ref_err=round(e, 1), ref_chi2=round(chi, 1), ref_dof=len(r) - 1,
                             ref_ab=round(31.4 - 2.5 * np.log10(m), 2) if m > 3 * e else np.nan, ref_ab_3sig_limit=round(31.4 - 2.5 * np.log10(3 * e), 2)))
    l["d_nJy"] = l.flux_nJy - l.ref_nJy; l["d_err"] = np.hypot(l.err_fl, l.ref_err); l["d_sig"] = l.d_nJy / l.d_err
    l["ab"] = np.where(l.flux_nJy > 3 * l.err_fl, 31.4 - 2.5 * np.log10(l.flux_nJy.clip(lower=1e-3)), np.nan); l["ab_err"] = np.where(np.isfinite(l.ab), 1.0857 * l.err_fl / l.flux_nJy.clip(lower=1e-3), np.nan)
    l["ab_3sig_limit"] = 31.4 - 2.5 * np.log10(3 * l.err_fl)
    c = ["epoch", "mjd", "filt", "n_exp", "detectors", "flux_nJy", "err_nJy", "err_fl", "ab", "ab_err", "ab_3sig_limit", "chi2", "dof", "is_ref", "is_chg", "ref_nJy", "ref_err", "d_nJy", "d_err", "d_sig"]
    l[c].round(3).to_csv(B.OUT + cid + "/by_date.csv", index=False); pd.DataFrame(refs).to_csv(B.OUT + cid + "/reference.csv", index=False)
    txt.append("\n%s (%s; reference %s..%s, change %s..%s)" % (cid, sense, rr[0], rr[1], cr[0], cr[1]))
    for filt, g in l.groupby("filt"):
        txt.append("  %s ref %s | " % (filt, ("%.0f+-%.0f" % (g.ref_nJy.iloc[0], g.ref_err.iloc[0])) if np.isfinite(g.ref_nJy.iloc[0]) else "none") + " ".join("%s:%.0f(%.0f)%s" % (str(a)[5:], b, e, "*" if ch else "") for a, b, e, ch in zip(g.epoch, g.flux_nJy, g.err_fl, g.is_chg)))
open(B.OUT + "lc_all.txt", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
