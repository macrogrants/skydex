"""Summarise forced photometry (06_forced.py output): per candidate, filter and epoch the mean aperture flux (0.2" radius,
aperture-corrected to total, nJy), AB magnitude and error, and the AM3 confirmation test.
usage: 08_forced_summary.py <field> <tag> <cands.csv>   -> work/transients/<field>/forced_<tag>/summary.csv, am3.csv"""
import sys, numpy as np, pandas as pd
field, tag, cf = sys.argv[1:4]
out = "work/transients/%s/forced_%s" % (field, tag)
f = pd.read_csv(out + "/forced.csv", dtype={"id": str}).drop_duplicates(["id", "exp", "det"]); c = pd.read_csv(cf, dtype={"id": str})
# keep measurements with at most one DO_NOT_USE pixel touching the 0.2" aperture (it is replaced by the image median; first version required zero,
# which silently dropped the second visit of T03 whose aperture edge touches one telegraph pixel)
f = f[(f.nbad_ap02 <= 1) & np.isfinite(f.F_ap02) & np.isfinite(f.E_ap02)]
hrows = []
for (i, filt, ep, half), g in f.groupby(["id", "filt", "epoch", "half"]):
    w = 1 / g.E_ap02 ** 2; m = (g.F_ap02 * w).sum() / w.sum(); e = w.sum() ** -0.5
    hrows.append(dict(id=i, filt=filt, epoch=ep, half=half, det=",".join(sorted(set(g.det.astype(str)))), n=len(g), n_touching_bad_pixel=int((g.nbad_ap02 > 0).sum()), mjd=g.mjd.mean(), flux=m, err=e,
                      ab=31.4 - 2.5 * np.log10(m) if m > 0 else np.nan, ab_err=2.5 / np.log(10) * e / m if m > 0 else np.nan))
pd.DataFrame(hrows).to_csv(out + "/summary_by_visit.csv", index=False)
rows = []
for (i, filt, ep), g in f.groupby(["id", "filt", "epoch"]):
    w = 1 / g.E_ap02 ** 2; m = (g.F_ap02 * w).sum() / w.sum(); e = w.sum() ** -0.5
    sd = g.F_ap02.std() / np.sqrt(len(g)) if len(g) > 1 else np.nan
    e2 = np.nanmax([e, sd])                                      # conservative: larger of formal and scatter-based error of the mean
    w4 = 1 / g.E_ap04 ** 2; m4 = (g.F_ap04 * w4).sum() / w4.sum()
    rows.append(dict(id=i, filt=filt, epoch=ep, n=len(g), mjd=g.mjd.mean(), flux=m, err=e2, err_formal=e, sn=m / e2, flux_ap04=m4, err_ap04=w4.sum() ** -0.5,
                     ab=31.4 - 2.5 * np.log10(m) if m > 0 else np.nan, ab_err=2.5 / np.log(10) * e2 / m if m > 0 else np.nan,
                     ab_lim3=31.4 - 2.5 * np.log10(3 * e2)))
s = pd.DataFrame(rows); s.to_csv(out + "/summary.csv", index=False)
# AM3 test.  Real comparisons: '<appear|disappear>_<S>_vs_<R>' (S, R = epochs).  Scrambled controls 'scrambleK_<e1>_<e2>':
# S and R are the same exposure halves that 03_select.py used, so the control gets the identical confirmation test.
def sets(comp):
    p = comp.split("_")
    if p[0] in ("appear", "disappear"): return [(p[1], "a"), (p[1], "b")], [(p[3], "a"), (p[3], "b")]
    k = int(p[0][-1]); e1, e2 = p[1], p[2]
    return [([(e1, "a"), (e2, "a")], [(e1, "b"), (e2, "b")]), ([(e1, "b"), (e2, "b")], [(e1, "a"), (e2, "a")]),
            ([(e1, "a"), (e2, "b")], [(e1, "b"), (e2, "a")]), ([(e1, "b"), (e2, "a")], [(e1, "a"), (e2, "b")])][k]
def wmean(g):
    if not len(g): return np.nan, np.nan
    w = 1 / g.E_ap02 ** 2; m = (g.F_ap02 * w).sum() / w.sum(); e = w.sum() ** -0.5
    sd = g.F_ap02.std() / np.sqrt(len(g)) if len(g) > 1 else np.nan
    return m, np.nanmax([e, sd])
res = []
for r in c.itertuples():
    S, R = sets(r.comparison); npass = 0; det = []
    for filt, g in f[f.id == r.id].groupby("filt"):
        key = list(zip(g.epoch, g.half))
        fS, eS = wmean(g[[k in S for k in key]]); fR, eR = wmean(g[[k in R for k in key]])
        if not (np.isfinite(fS) and np.isfinite(fR)): continue
        sig = (fS - fR) / np.hypot(eS, eR); ok = (fR < 0.5 * fS) and (sig >= 5)
        npass += ok; det.append("%s:S=%.0f+-%.0f,R=%.0f+-%.0f,%.1fsig%s" % (filt, fS, eS, fR, eR, sig, "*" if ok else ""))
    res.append(dict(id=r.id, comparison=r.comparison, n_filt_pass=npass, AM3_pass=npass >= 2, detail=" | ".join(det)))
res = pd.DataFrame(res); res.to_csv(out + "/am3.csv", index=False)
pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 220)
print(res.to_string())
