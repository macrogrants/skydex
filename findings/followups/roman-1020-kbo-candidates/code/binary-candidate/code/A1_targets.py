"""Part A target table: every slow mover known to us in Roman footprints, with its predicted pixel position in every covering exposure.
Sources: (1) survivors of the mover agent's catalogue search (work/movers/survivors_final.csv, read-only), which include CT1 on both
nights, MOV-1049-A/B, the program-1020 tracks (35 of them published by others as roman-1020-kbo-candidates) and the known TNO
131696 (2001 XT254). Tracks the mover agent rejected at pixel level (static flux) are dropped.
Positions: the linear track fitted by the mover search in the stare's tangent plane, evaluated at each exposure mid-time and inverted
with a local affine sky->pixel solution fitted to the exposure's own L4 catalogue (x_psf, y_psf against ra_psf, dec_psf of the S/N > 10
sources within 400 px; opening each gwcs object took 4 s, this takes milliseconds and uses the same astrometric solution).
-> work/satellite/targets.csv"""
import sys, os, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib_copy as mlib, slib
W = "work/satellite"; S = pd.read_csv("work/movers/survivors_final.csv"); S = S[~S.verdict.fillna("").str.startswith("rejected")].reset_index(drop=True)
CFG = mlib.stares(); rows = []; _c = {}
def cat(catdir, exp, filt):
    k = (exp, filt)
    if k not in _c:
        if len(_c) > 3: _c.clear()
        t = pd.read_parquet("%s/%s_%s.parquet" % (catdir, exp, filt), columns=["x_psf", "y_psf", "ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "det", "psf_flags"]); _c[k] = t[(t.psf_flux / t.psf_flux_err > 10) & (t.psf_flags == 0)]
    return _c[k]
for stare, g in S.groupby("stare"):
    cfg = CFG[stare]; ra0, dec0 = cfg["ra0"], cfg["dec0"]; EX = pd.DataFrame(cfg["exps"]).sort_values("mjd").reset_index(drop=True); Texp = (EX.mjd.values - EX.mjd.min()) * 24.0
    FOOT = pd.read_csv(cfg["catdir"] + "/footprints.csv"); FOOT["filt"] = FOOT.filt.str.lower(); FP = mlib.polygons(FOOT, ra0, dec0)
    for r in g.itertuples():
        for k, e in enumerate(EX.itertuples()):
            dt = Texp[k] - r.t_h; x = r.xi + r.rateE * dt; y = r.eta + r.rateN * dt
            if (e.exp, e.filt) not in FP: continue
            cov, det = mlib.covered(np.array([x]), np.array([y]), FP[(e.exp, e.filt)], 4.0)
            if not cov[0]: continue
            ra, dec = mlib.tan_deproject(x, y, ra0, dec0); name = "%s_wfi%02d_%s" % (e.exp, det[0], e.filt)
            c = cat(cfg["catdir"], e.exp, e.filt); c = c[c.det == det[0]]
            cxi, ceta = mlib.tan_project(c.ra_psf.values, c.dec_psf.values, float(ra), float(dec))            # arcsec from the target
            def fit(m):
                A = np.c_[np.ones(m.sum()), cxi[m], ceta[m]]; cx, *_ = np.linalg.lstsq(A, c.x_psf.values[m], rcond=None); cy, *_ = np.linalg.lstsq(A, c.y_psf.values[m], rcond=None)
                res = np.hypot(A @ cx - c.x_psf.values[m], A @ cy - c.y_psf.values[m]); return cx, cy, res
            m = np.isfinite(cxi) & np.isfinite(c.x_psf.values)
            if m.sum() < 10: continue
            cx, cy, res = fit(m); px, py = cx[0], cy[0]; m2 = m & (np.hypot(c.x_psf.values - px, c.y_psf.values - py) < 400)
            if m2.sum() < 12: m2 = m & (np.hypot(c.x_psf.values - px, c.y_psf.values - py) < 800)
            if m2.sum() < 8: continue
            for _ in range(3):
                cx, cy, res = fit(m2); keep = res < max(3 * 1.4826 * np.median(res), 0.05); idx = np.where(m2)[0]; m2 = np.zeros(len(m2), bool); m2[idx[keep]] = True
            cx, cy, res = fit(m2); px, py = float(cx[0]), float(cy[0]); nfit = int(m2.sum()); rfit = float(np.median(res))
            Jinv = np.array([[cx[1], cx[2]], [cy[1], cy[2]]]); J = np.linalg.inv(Jinv).ravel()        # [dE/dx, dE/dy, dN/dx, dN/dy] arcsec per pixel
            rows.append(dict(sid=r.sid, stare=stare, prog=cfg["prog"], exp=e.exp, filt=e.filt, det=int(det[0]), name=name, mjd=e.mjd, t_h=Texp[k], exptime=e.exptime, ra=float(ra), dec=float(dec), x=px, y=py,
                             rateE=r.rateE, rateN=r.rateN, nfit=nfit, rfit=rfit, Jxe=J[0], Jye=J[1], Jxn=J[2], Jyn=J[3], mag_med=r.mag_med, sn_med=r.sn_med, catdir=cfg["catdir"]))
    print(stare, len(g), len(rows), flush=True)
T = pd.DataFrame(rows); T = T[(T.x > 35) & (T.x < 4052) & (T.y > 35) & (T.y < 4052)]; T.to_csv(W + "/targets.csv", index=False)
print(len(T), "target-exposures;", T.sid.nunique(), "objects;", T.name.nunique(), "cal files;", T.groupby("sid").size().describe().to_dict())
