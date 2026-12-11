"""Library of the slow-mover catalogue search. Every number here is fixed in work/movers/RULES_preregistered_2026-12-11.txt.
Tangent-plane coordinates in arcsec (xi east, eta north), times in hours from the first exposure of the stare, rates arcsec/h."""
import os, json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
ARC = 3600.0; W = "work/movers"
P = dict(VMAX=6.0, R_STAT_X=0.30, R_STAT_I=0.12, T_STAT_I=1.2, XDATE_GAP_H=12.0, XDATE_MINCOV=2, SEED_DT_MIN_H=2 / 60.0, SEED_DT_FRAC=1 / 20.0, R0=0.08, R1=0.10, RMAX=0.5,
         TOL0=0.04, NMIN0=3, SPAN_MIN_H=5 / 60.0, CHI2_MAX=4.0, FLUX_RATIO=3.0, M_SIG=5.0, M_DISP=0.20, M_RATE=0.2, SIG_FLOOR=0.006, SIG_SCALE=2.0, CTRL_MAX=0.2, BLEND_R=0.25, SEED_DT_MAX_H=16.0 / 6.0, Q_FWHM=0.45, Q_OTHER=0.5, Q_CHI2=2.0)
COLS = ["ra", "dec", "ra_psf", "dec_psf", "ra_psf_err", "dec_psf_err", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "aper02_flux", "aper02_flux_err", "sharpness", "fwhm", "is_extended",
        "ellipticity", "image_flags", "psf_flags", "warning_flags", "det_significance", "det"]

def tan_project(ra, dec, ra0, dec0):
    ra = np.radians(np.asarray(ra, float)); dec = np.radians(np.asarray(dec, float)); a0 = np.radians(ra0); d0 = np.radians(dec0)
    c = np.sin(d0) * np.sin(dec) + np.cos(d0) * np.cos(dec) * np.cos(ra - a0)
    return np.degrees(np.cos(dec) * np.sin(ra - a0) / c) * ARC, np.degrees((np.cos(d0) * np.sin(dec) - np.sin(d0) * np.cos(dec) * np.cos(ra - a0)) / c) * ARC

def tan_deproject(xi, eta, ra0, dec0):
    xi = np.radians(np.asarray(xi, float) / ARC); eta = np.radians(np.asarray(eta, float) / ARC); a0 = np.radians(ra0); d0 = np.radians(dec0)
    rho = np.hypot(xi, eta); c = np.arctan(rho)
    with np.errstate(invalid="ignore", divide="ignore"):
        dec = np.arcsin(np.cos(c) * np.sin(d0) + np.where(rho > 0, eta * np.sin(c) * np.cos(d0) / rho, 0)); ra = a0 + np.arctan2(xi * np.sin(c), rho * np.cos(d0) * np.cos(c) - eta * np.sin(d0) * np.sin(c))
    return np.degrees(np.where(rho > 0, ra, a0)) % 360, np.degrees(np.where(rho > 0, dec, d0))

def abmag(f): return 31.4 - 2.5 * np.log10(np.maximum(f, 1e-9))

def stares(): return json.load(open(W + "/stares_cfg.json"))

def load_exposure(catdir, exp, filt, ra0, dec0):
    c = pd.read_parquet("%s/%s_%s.parquet" % (catdir, exp, filt), columns=COLS)
    c["xi"], c["eta"] = tan_project(c.ra_psf.values, c.dec_psf.values, ra0, dec0); c["xic"], c["etac"] = tan_project(c.ra.values, c.dec.values, ra0, dec0)
    c["sn"] = (c.psf_flux / c.psf_flux_err).astype("float32"); c["sig"] = np.hypot(P["SIG_FLOOR"], P["SIG_SCALE"] * 0.5 * (c.ra_psf_err + c.dec_psf_err)).astype("float32")
    return c

def polygons(foot, ra0, dec0):
    """footprint table rows (exp, filt, det, s_region) -> dict (exp, filt) -> list of (det, 4x2 arcsec)"""
    fp = {}
    for r in foot.itertuples():
        v = np.array(r.s_region.replace("POLYGON ICRS", "").split(), float).reshape(-1, 2); x, y = tan_project(v[:, 0], v[:, 1], ra0, dec0); fp.setdefault((r.exp, r.filt), []).append((int(r.det), np.c_[x, y]))
    return fp

def inside(px, py, poly, margin):
    c = poly.mean(0); ok = np.ones(len(px), bool)
    for i in range(len(poly)):
        a = poly[i]; b = poly[(i + 1) % len(poly)]; n = np.array([-(b[1] - a[1]), b[0] - a[0]]); n = n / np.hypot(*n)
        if np.dot(c - a, n) < 0: n = -n
        ok &= ((px - a[0]) * n[0] + (py - a[1]) * n[1]) >= margin
    return ok

def covered(px, py, polys, margin):
    """(n,) bool: inside any detector polygon of one exposure; second return: detector number (0 if none)"""
    cov = np.zeros(len(px), bool); det = np.zeros(len(px), int)
    for d, poly in polys:
        c = poly.mean(0); near = np.hypot(px - c[0], py - c[1]) < 420.0
        if near.any():
            m = np.zeros(len(px), bool); m[near] = inside(px[near], py[near], poly, margin); cov |= m; det[m] = d
    return cov, det

# ------------------------------------------------------------------ linking
def fit_line(X, t, sig):
    """weighted linear fit of positions X (n,2) versus t (n,) with per-axis errors sig (n,). returns c0 (2,), rate (2,), residuals (n,), chi2, sigma_rate"""
    w = 1.0 / sig ** 2; sw = w.sum(); tm = (w * t).sum() / sw; dt = t - tm; stt = (w * dt * dt).sum()
    if stt <= 0: return None
    xm = (w[:, None] * X).sum(0) / sw; rate = (w[:, None] * dt[:, None] * X).sum(0) / stt; res = X - (xm[None, :] + rate[None, :] * dt[:, None])
    return xm, rate, res, float(((res ** 2).sum(1) * w).sum()), float(1 / np.sqrt(stt)), tm

def link(X, Texp, eidx, sig, nmin=3, chunk=400000, log=None):
    """tracklets among detections X (n,2) with exposure index eidx (n,) and exposure times Texp (E,) [h] (any order).
    returns list of (members array, fit tuple). Rule L of the pre-registration."""
    E = len(Texp); idx = [np.where(eidx == k)[0] for k in range(E)]; trees = [cKDTree(X[i]) if len(i) else None for i in idx]
    span = Texp.max() - Texp.min(); dtmin = max(P["SEED_DT_MIN_H"], span * P["SEED_DT_FRAC"]); seen = set(); out = []; nseed = 0; ncand = 0
    for a in range(E):
        if trees[a] is None: continue
        for b in range(E):
            dt = Texp[b] - Texp[a]
            if b == a or trees[b] is None or dt < dtmin or dt > P["SEED_DT_MAX_H"]: continue          # each unordered pair once (dt > 0); amendment A3
            m = trees[a].sparse_distance_matrix(trees[b], P["VMAX"] * dt + 0.1, output_type="coo_matrix")
            if m.nnz == 0: continue
            IA = idx[a][m.row]; IB = idx[b][m.col]; nseed += len(IA); tmid = 0.5 * (Texp[a] + Texp[b])
            for s in range(0, len(IA), chunk):
                ga = IA[s:s + chunk]; gb = IB[s:s + chunk]; rate = (X[gb] - X[ga]) / dt; mem = np.full((len(ga), E), -1, np.int64); mem[:, a] = ga; mem[:, b] = gb
                for k in range(E):
                    if k in (a, b) or trees[k] is None: continue
                    rk = min(P["RMAX"], P["R0"] + P["R1"] * abs(Texp[k] - tmid) / dt); dk, jk = trees[k].query(X[ga] + rate * (Texp[k] - Texp[a]), distance_upper_bound=rk); hit = np.isfinite(dk); mem[hit, k] = idx[k][jk[hit]]
                for h in np.where((mem >= 0).sum(1) >= nmin)[0]:
                    mm = mem[h][mem[h] >= 0]; key = mm.tobytes()
                    if key in seen: continue
                    seen.add(key); ncand += 1; r = clip_fit(X, Texp, eidx, sig, mm, nmin)
                    if r is not None:
                        k2 = r[0].tobytes()
                        if k2 not in seen or k2 == key: seen.add(k2); out.append(r)
    if log: log("    link: %d detections, %d seeds, %d candidate sets, %d fitted tracklets" % (len(X), nseed, ncand, len(out)))
    return out

def clip_fit(X, Texp, eidx, sig, mm, nmin):
    while True:
        if len(mm) < nmin: return None
        f = fit_line(X[mm], Texp[eidx[mm]], sig[mm])
        if f is None: return None
        r = np.hypot(f[2][:, 0], f[2][:, 1]); tol = np.sqrt(P["TOL0"] ** 2 + (3 * sig[mm]) ** 2); bad = r / tol
        if bad.max() <= 1: return (mm, f)
        mm = np.delete(mm, np.argmax(bad))

def blocks_of(Texp, gap_h=10 / 60.0):
    """block index of every exposure: exposures separated by gaps < 10 min belong to one block (amendment A4)"""
    o = np.argsort(Texp); b = np.zeros(len(Texp), int); b[o] = np.r_[0, np.cumsum(np.diff(Texp[o]) >= gap_h)]; return b

def shuffle_blocks(Texp, blk, rng):
    """permute block times, exposures keep their offset within the block; |Spearman rho| < 0.3 between true and permuted block order"""
    from scipy.stats import spearmanr
    nb = blk.max() + 1; t0 = np.array([Texp[blk == b].min() for b in range(nb)])
    for _ in range(5000):
        p = rng.permutation(nb)
        if abs(spearmanr(np.arange(nb), p)[0]) < 0.3 and (p != np.arange(nb)).mean() > 0.6: break
    return Texp - t0[blk] + t0[p][blk]

def tracklet_table(trk, D, Texp, eidx, ra0, dec0, exptime=None, blk=None):
    """rule T attributes for a list of (members, fit); D = detection DataFrame (rows aligned with the arrays used in link)"""
    rows = []; filt = D.filt.values; flux = D.psf_flux.values; ferr = D.psf_flux_err.values; sn = D.sn.values
    fw = D.fwhm.values if "fwhm" in D else np.full(len(D), np.nan); fl_ = D.image_flags.fillna(0).values.astype(np.int64) if "image_flags" in D else np.zeros(len(D), np.int64)
    det = D.det.values; et = np.asarray(exptime, float) if exptime is not None else np.zeros(len(Texp))
    for mm, (xm, rate, res, chi2, srate, tm) in trk:
        t = Texp[eidx[mm]]; n = len(mm); span = t.max() - t.min(); v = float(np.hypot(*rate)); fok = True; fl = {}
        for f in set(filt[mm]):
            s = mm[filt[mm] == f]; fl[f] = float(np.median(flux[s]))
            if len(s) > 1:
                wm = (flux[s] / ferr[s] ** 2).sum() / (1 / ferr[s] ** 2).sum()
                if not (flux[s].max() / max(flux[s].min(), 1e-9) <= P["FLUX_RATIO"] or (np.abs(flux[s] - wm) <= 3 * ferr[s]).all()): fok = False
        ra, dec = tan_deproject(xm[0], xm[1], ra0, dec0)
        rows.append(dict(n=n, nblk=len(set(blk[eidx[mm]])) if blk is not None else 0, nfilt=len(fl), span_h=span, t_h=tm, xi=xm[0], eta=xm[1], ra=float(ra), dec=float(dec), rateE=rate[0], rateN=rate[1], rate=v, pa=float(np.degrees(np.arctan2(rate[0], rate[1])) % 360), sig_rate=srate,
                         chi2dof=chi2 / max(2 * n - 4, 1), resmax=float(np.hypot(res[:, 0], res[:, 1]).max()), disp=v * span, flux_ok=fok, sn_med=float(np.median(sn[mm])), sn_min=float(sn[mm].min()),
                         mag_med=float(np.median(abmag(flux[mm]))), fw_med=float(np.nanmedian(fw[mm])) if np.isfinite(fw[mm]).any() else np.nan, otherfrac=float(np.mean((fl_[mm] & ~4) != 0)),
                         jumpfrac=float(np.mean((fl_[mm] & 4) > 0)), trail=v * float(np.median(et[eidx[mm]])) / 3600.0, dets=",".join(str(int(x)) for x in sorted(set(det[mm]))), fluxes=";".join("%s:%.0f" % kv for kv in sorted(fl.items())), members=";".join(str(int(i)) for i in mm)))
    T = pd.DataFrame(rows)
    if not len(T): return T
    T["pass_T"] = (T.n >= P["NMIN0"]) & (T.span_h >= P["SPAN_MIN_H"]) & (T.rate <= P["VMAX"]) & (T.chi2dof <= P["CHI2_MAX"]) & T.flux_ok
    if blk is not None and blk.max() + 1 >= 3: T["pass_T"] &= T.nblk >= 3          # amendment A4(a)
    T["pass_M"] = (T.rate / T.sig_rate >= P["M_SIG"]) & (T.disp >= P["M_DISP"]) & (T.rate >= P["M_RATE"])
    T["pass_Q"] = (T.fw_med.fillna(0) <= P["Q_FWHM"] + T.trail) & (T.otherfrac <= P["Q_OTHER"]) & (T.chi2dof <= P["Q_CHI2"])      # amendment A2 (synthetic detections have no fwhm: pass)
    return T

def dedupe(T):
    """of tracklets sharing >= 2 detections keep the one with most members, then smallest chi2/dof"""
    if not len(T): return T
    T = T.sort_values(["n", "chi2dof"], ascending=[False, True]).reset_index(drop=True); owner = {}; keep = []
    for i, m in enumerate(T.members):
        mem = [int(x) for x in m.split(";")]; cnt = {}
        for d in mem:
            for o in owner.get(d, ()): cnt[o] = cnt.get(o, 0) + 1
        if cnt and max(cnt.values()) >= 2: continue
        keep.append(i)
        for d in mem: owner.setdefault(d, []).append(i)
    return T.iloc[keep].reset_index(drop=True)

def bright_veto(T, gaia):
    """rule B: True where a Gaia star G<17 lies within 4" x 10^(0.2 (17-G)) (max 60")"""
    if not len(T) or gaia is None or not len(gaia): return np.zeros(len(T), bool)
    g = gaia[gaia.G < 17]; tree = cKDTree(np.c_[g.xi, g.eta]); r = np.minimum(60.0, 4.0 * 10 ** (0.2 * (17 - g.G.values))); bad = np.zeros(len(T), bool)
    for i, hits in enumerate(tree.query_ball_point(np.c_[T.xi, T.eta], 60.0)):
        for j in hits:
            if np.hypot(T.xi.values[i] - g.xi.values[j], T.eta.values[i] - g.eta.values[j]) <= r[j]: bad[i] = True; break
    return bad

def shuffle_times(Texp, groups, rng):
    """random permutation of exposure times within pointing groups with |Spearman rho| < 0.3 to the true order"""
    from scipy.stats import spearmanr
    for _ in range(2000):
        T2 = Texp.copy()
        for g in np.unique(groups):
            i = np.where(groups == g)[0]; T2[i] = Texp[rng.permutation(i)]
        if abs(spearmanr(Texp, T2)[0]) < 0.3 and (len(Texp) < 4 or np.mean(T2 == Texp) < 0.3): return T2
    return T2
