"""Validation of the light-curve builder (task 7).
 (a) AT 2026amvp (= P01): the new light curve (work/transients2/cls/known/lc_AT2026amvp.csv) against the earlier one
     (work/transients/pfac1084/lightcurve_P01.csv), matched on date and filter.
 (b) Published magnitudes of the known transients (as quoted in work/transients2/known/known_transients.csv, from the
     Skydex entries) against the new forced photometry on the nearest date.
Output: work/transients2/cls/validation_P01.csv, validation_published.csv and a printed summary.
usage: cls_validate.py [tag=known]"""
import sys, os, numpy as np, pandas as pd
tag = sys.argv[1] if len(sys.argv) > 1 else "known"; D = "work/transients2/cls/" + tag
def ab(f): return 31.4 - 2.5 * np.log10(f) if f > 0 else np.nan
# (a)
f = D + "/lc_AT2026amvp.csv"
if os.path.exists(f):
    a = pd.read_csv(f); a["filt"] = a.filt.str.lower(); b = pd.read_csv("work/transients/pfac1084/lightcurve_P01.csv"); b["filt"] = b.filt.str.lower(); b["epoch"] = b.date.astype(str)
    m = a.merge(b, on=["epoch", "filt"], suffixes=("_new", "_old")); m["diff"] = m.flux_nJy_new - m.flux_nJy_old; m["pull"] = m["diff"] / np.hypot(m.err_nJy_new, m.err_nJy_old) * np.sqrt(2)
    m["ratio"] = m.flux_nJy_new / m.flux_nJy_old; m["err_ratio"] = m.err_nJy_new / m.err_nJy_old
    m[["epoch", "filt", "n_exp_new", "n_exp_old", "flux_nJy_new", "err_nJy_new", "flux_nJy_old", "err_nJy_old", "diff", "pull", "ratio", "err_ratio"]].to_csv("work/transients2/cls/validation_P01.csv", index=False)
    pd.set_option("display.width", 250); print(m[["epoch", "filt", "n_exp_new", "n_exp_old", "flux_nJy_new", "err_nJy_new", "flux_nJy_old", "err_nJy_old", "diff", "pull", "ratio"]].round(2).to_string(index=False))
    br = m[m.flux_nJy_old > 5 * m.err_nJy_old]
    print("P01: %d matched date/filter points (new curve has %d, old %d). Same exposures in part, so errors are correlated; 'pull' = difference / (combined error / sqrt 2)." % (len(m), len(a), len(b)))
    print("  all points: median difference %.1f nJy, rms difference %.1f nJy, rms pull %.2f, largest |pull| %.1f" % (m["diff"].median(), np.sqrt((m["diff"] ** 2).mean()), np.sqrt((m.pull ** 2).mean()), m.pull.abs().max()))
    print("  %d points above 5 sigma in the old curve: median flux ratio new/old %.3f, scatter (MAD) %.3f, i.e. %.3f mag; median error ratio %.2f" % (len(br), br.ratio.median(), 1.4826 * np.median(np.abs(br.ratio - br.ratio.median())), -2.5 * np.log10(br.ratio.median()), m.err_ratio.median()))
# (b) published values: id, filter, date (or 'peak'/'first'/'last'), AB, kind (total / host-subtracted difference / change in uJy)
PUB = [("AT2026amvp", "f106", "2026-12-01", 24.1, "total"), ("AT2026amvq", "f158", "last", 24.14, "host-subtracted"), ("AT2026amvr", "f129", "last", 24.90, "host-subtracted"),
       ("SN149014", "f158", "first", 24.91, "total"), ("SN149014", "f158", "last", 25.47, "total"), ("H-E", "f158", "2026-12-01", 24.3, "total"),
       ("H-F", "f062", "2026-12-06", 21.8, "total"), ("H-G", "f062", "2026-11-06", 23.67, "total"), ("S03", "f062", "2026-12-06", 23.27, "total"),
       ("H-B", "f158", "2026-09-29", 26.40, "total"), ("H-B", "f158", "2026-10-11", 25.40, "total"), ("AT2026ahmo", "f062", "2026-09-29", 23.35, "total"), ("AT2026ahmo", "f062", "2026-10-11", 22.10, "total"),
       ("PFAC-SN-F1", "f158", "first", 25.61, "total"), ("PFAC-SN-R4", "f158", "last", 25.64, "total"), ("PFAC-VAR-R5", "f158", "last", 24.60, "total"), ("PFAC-VAR-R5", "f184", "last", 24.99, "total"),
       ("AT2026amwd", "f158", "last", 26.2, "total"), ("S02", "f062", "peak-min", 22.7, "difference (max minus min)"), ("T05", "f062", "first-last", 22.29, "difference (4.4 uJy fade)")]
rows = []
for oid, filt, when, mag, kind in PUB:
    f = None
    for t in (tag, "rapid1062", "known2"):
        if os.path.exists("work/transients2/cls/%s/lc_%s.csv" % (t, oid)): f = "work/transients2/cls/%s/lc_%s.csv" % (t, oid); break
    if f is None: rows.append(dict(id=oid, filt=filt, when=when, published_ab=mag, kind=kind, note="no light curve built")); continue
    l = pd.read_csv(f); l = l[l.filt.str.lower() == filt].sort_values("mjd")
    if len(l) == 0: rows.append(dict(id=oid, filt=filt, when=when, published_ab=mag, kind=kind, note="filter not covered")); continue
    if when == "first": r = l.iloc[0]; fl, er, ep = r.flux_nJy, r.err_nJy, r.epoch
    elif when == "last": r = l.iloc[-1]; fl, er, ep = r.flux_nJy, r.err_nJy, r.epoch
    elif when == "peak-min": fl = l.flux_nJy.max() - l.flux_nJy.min(); er = np.hypot(l.err_nJy.iloc[l.flux_nJy.values.argmax()], l.err_nJy.iloc[l.flux_nJy.values.argmin()]); ep = "max %s, min %s" % (l.epoch.iloc[l.flux_nJy.values.argmax()], l.epoch.iloc[l.flux_nJy.values.argmin()])
    elif when == "first-last": fl = l.flux_nJy.iloc[0] - l.flux_nJy.iloc[-1]; er = np.hypot(l.err_nJy.iloc[0], l.err_nJy.iloc[-1]); ep = "%s minus %s" % (l.epoch.iloc[0], l.epoch.iloc[-1])
    else:
        q = l[l.epoch == when]
        if len(q) == 0: q = l.iloc[[np.argmin(np.abs(pd.to_datetime(l.epoch) - pd.Timestamp(when)))]]
        r = q.iloc[0]; fl, er, ep = r.flux_nJy, r.err_nJy, r.epoch
    if kind == "host-subtracted": fl2 = fl - l.flux_nJy.min(); note = "new value = flux on %s minus faintest date" % ep; fl = fl2
    else: note = ""
    rows.append(dict(id=oid, filt=filt, when=when, epoch_used=ep, published_ab=mag, kind=kind, new_flux_nJy=round(fl, 1), new_err_nJy=round(er, 1), new_ab=round(ab(fl), 2), diff_mag=round(ab(fl) - mag, 2), note=note))
v = pd.DataFrame(rows); v.to_csv("work/transients2/cls/validation_published.csv", index=False); print(v.to_string(index=False))
ok = v[np.isfinite(v.get("diff_mag", pd.Series(dtype=float)))] if "diff_mag" in v.columns else v.iloc[:0]
if len(ok): print("published values: %d compared; median difference (new - published) %.2f mag, median |difference| %.2f mag, largest %.2f mag (%s)" % (len(ok), ok.diff_mag.median(), ok.diff_mag.abs().median(), ok.diff_mag.abs().max(), ok.loc[ok.diff_mag.abs().idxmax(), "id"]))
