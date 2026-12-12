"""Multi-epoch pixel-level summary for fields with many dates (programs 1084, 1042): per filter the epoch light curve from
cls_lightcurve.py, the max-min change with a 2 per cent flux floor added to each epoch error (photometric systematics between
detectors/dithers; rule added 2026-12-12 after seeing that 18.8 mag stars 'change' by 1.3 per cent at > 100 sigma), and the
within-epoch chi2.  usage: 19_multiepoch_verdict.py <out.csv> <cands.csv> <tag> [<tag> ...]"""
import sys, os, numpy as np, pandas as pd
out = sys.argv[1]; c = pd.read_csv(sys.argv[2], dtype={"id": str}); tags = sys.argv[3:]; rows = []
for r in c.itertuples():
    f = [("work/transients2/cls/%s/lc_%s.csv" % (t, r.id)) for t in tags]; f = [x for x in f if os.path.exists(x)]
    if not f: continue
    l = pd.read_csv(f[0]); d = dict(id=r.id, ra=r.ra, dec=r.dec, chan=r.chan, sense=r.sense, known=r.known if isinstance(r.known, str) else ""); sig = {}
    for filt, g in l.groupby("filt"):
        g = g.sort_values("mjd"); g = g[np.isfinite(g.flux_nJy) & (g.err_nJy > 0)]
        if len(g) < 2: continue
        e = np.hypot(g.err_nJy.values, 0.02 * np.abs(g.flux_nJy.values)); fl = g.flux_nJy.values; i, j = np.argmax(fl), np.argmin(fl)
        s = (fl[i] - fl[j]) / np.hypot(e[i], e[j]) * (1 if i > j else -1); sig[filt] = s
        w = 1 / e ** 2; m = (fl * w).sum() / w.sum(); d["chi2_" + filt] = round(float((((fl - m) / e) ** 2).sum()), 1); d["n_" + filt] = len(g)
        d["sig_" + filt] = round(float(s), 1); d["fmin_" + filt] = round(float(fl[j]), 1); d["fmax_" + filt] = round(float(fl[i]), 1); d["dmin_" + filt] = g.epoch.values[j]; d["dmax_" + filt] = g.epoch.values[i]
        d["bad_epochs_" + filt] = int((g.chi2 / g.dof.clip(lower=1) > 6).sum()) if "chi2" in g else -1
        d["lc_" + filt] = " ".join("%s:%.0f(%.0f)" % (str(a)[5:], b, cc) for a, b, cc in zip(g.epoch, fl, g.err_nJy))
    s = np.array(list(sig.values())); npos = (s >= 5).sum(); nneg = (s <= -5).sum()
    d["verdict2"] = "confirmed" if max(npos, nneg) >= 2 else ("one filter" if max(npos, nneg) == 1 else "not confirmed"); rows.append(d)
o = pd.DataFrame(rows); o.to_csv(out, index=False); print(o.verdict2.value_counts().to_dict())
for r in o[o.verdict2 != "not confirmed"].itertuples():
    print("\n%s %.6f %.6f %s %s %s => %s" % (r.id, r.ra, r.dec, r.chan, r.sense, r.known, r.verdict2))
    for k in [x[3:] for x in o.columns if x.startswith("lc_")]:
        if isinstance(getattr(r, "lc_" + k, None), str): print("  %s sig %+.1f chi2 %.0f/%d bad %d: %s" % (k, getattr(r, "sig_" + k), getattr(r, "chi2_" + k), getattr(r, "n_" + k) - 1, getattr(r, "bad_epochs_" + k), getattr(r, "lc_" + k)))
