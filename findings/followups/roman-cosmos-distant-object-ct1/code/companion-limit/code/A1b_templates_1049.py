"""Static-sky templates for the program-1049 (COSMOS) targets, which barely move against the background within a 13-20 min visit:
for every target-exposure, the same sky position (RA, Dec of the target at that exposure) in exposures of the OTHER dates of
program 1049 in the same filter. Rows have a pseudo-identifier '<sid>@<exposure>' and the target's rate, so that A2_fetch.py also
cuts the displaced blank positions used by the controls. -> work/satellite/targets_1049_tmpl.csv (fetch into work/satellite/cut_tmpl)"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib_copy as mlib
W = "work/satellite"; T = pd.read_csv(W + "/targets.csv"); T = T[T.prog.astype(str) == "1049"]; CFG = mlib.stares(); rows = []; _c = {}
def cat(catdir, exp, filt):
    k = (exp, filt)
    if k not in _c:
        t = pd.read_parquet("%s/%s_%s.parquet" % (catdir, exp, filt), columns=["x_psf", "y_psf", "ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "det", "psf_flags"]); _c[k] = t[(t.psf_flux / t.psf_flux_err > 10) & (t.psf_flags == 0)]
    return _c[k]
for stare, g in T.groupby("stare"):
    cfg = CFG[stare]; ra0, dec0 = cfg["ra0"], cfg["dec0"]; O = pd.DataFrame(cfg["other"]); FOOT = pd.read_csv(cfg["catdir"] + "/footprints.csv"); FOOT["filt"] = FOOT.filt.str.lower(); FP = mlib.polygons(FOOT, ra0, dec0)
    for r in g.itertuples():
        x, y = mlib.tan_project(r.ra, r.dec, ra0, dec0)
        for o in O[O.filt == r.filt].itertuples():
            if (o.exp, o.filt) not in FP: continue
            cov, det = mlib.covered(np.array([float(x)]), np.array([float(y)]), FP[(o.exp, o.filt)], 5.0)
            if not cov[0]: continue
            c = cat(cfg["catdir"], o.exp, o.filt); c = c[c.det == det[0]]; cxi, ceta = mlib.tan_project(c.ra_psf.values, c.dec_psf.values, r.ra, r.dec)
            def fit(m):
                A = np.c_[np.ones(m.sum()), cxi[m], ceta[m]]; cx, *_ = np.linalg.lstsq(A, c.x_psf.values[m], rcond=None); cy, *_ = np.linalg.lstsq(A, c.y_psf.values[m], rcond=None)
                return cx, cy, np.hypot(A @ cx - c.x_psf.values[m], A @ cy - c.y_psf.values[m])
            m = np.isfinite(cxi) & np.isfinite(c.x_psf.values)
            if m.sum() < 10: continue
            cx, cy, res = fit(m); m2 = m & (np.hypot(c.x_psf.values - cx[0], c.y_psf.values - cy[0]) < 400)
            if m2.sum() < 12: m2 = m & (np.hypot(c.x_psf.values - cx[0], c.y_psf.values - cy[0]) < 800)
            if m2.sum() < 8: continue
            for _ in range(3):
                cx, cy, res = fit(m2); keep = res < max(3 * 1.4826 * np.median(res), 0.05); idx = np.where(m2)[0]; m2 = np.zeros(len(m2), bool); m2[idx[keep]] = True
            cx, cy, res = fit(m2); J = np.linalg.inv(np.array([[cx[1], cx[2]], [cy[1], cy[2]]])).ravel()
            rows.append(dict(sid="%s@%s" % (r.sid, r.exp), stare=stare, prog="1049", exp=o.exp, filt=o.filt, det=int(det[0]), name="%s_wfi%02d_%s" % (o.exp, det[0], o.filt), mjd=o.mjd, t_h=np.nan, exptime=60.0, ra=r.ra, dec=r.dec,
                             x=float(cx[0]), y=float(cy[0]), rateE=r.rateE, rateN=r.rateN, nfit=int(m2.sum()), rfit=float(np.median(res)), Jxe=J[0], Jye=J[1], Jxn=J[2], Jyn=J[3], mag_med=r.mag_med, sn_med=r.sn_med, catdir=cfg["catdir"]))
D = pd.DataFrame(rows); D = D[(D.x > 35) & (D.x < 4052) & (D.y > 35) & (D.y < 4052)]; D.to_csv(W + "/targets_1049_tmpl.csv", index=False)
print(len(D), "template rows;", D.name.nunique(), "cal files;", D.sid.str.split("@").str[0].nunique(), "targets; template exposures per target-exposure:", D.groupby("sid").size().describe()[["min", "50%", "max"]].to_dict())
