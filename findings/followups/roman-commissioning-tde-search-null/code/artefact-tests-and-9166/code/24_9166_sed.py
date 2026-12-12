"""pfac1084_9166: the five-filter light curve measured independently by the project's general transient search (186 exposures) beside this
search's own two-filter photometry; colour of the gained light, its evolution, blackbody temperature and luminosity at the photometric
redshift, and fits of supernova templates.
usage: 24_9166_sed.py <B_by_date.csv> <B_exposures.csv>      (tables of the transient search, read only)
Model fitted to the per-date fluxes of every filter (0.4-arcsec aperture; 0.2 arcsec as a check): flux_f(t) = H_f + T_f(t) / apc_f,
with a free host constant H_f per filter and the point-source aperture correction apc_f of the tables.
Errors per date: scatter of the exposures / sqrt(n), plus a calibration floor in quadrature: (a) the date-to-date scatter of the baseline
dates of F158 and F184 (empirical, same detectors), (b) 2 per cent of the flux (the transient search's floor, detector to detector).
Output: work/tde/pfac1084/obj9166/{compare_photometry.csv, difference_sed.csv, fits.csv, fits.txt, model_curves.csv}"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, numpy as np, pandas as pd, warnings
from astropy.cosmology import FlatLambdaCDM
warnings.simplefilter("ignore")
W = "work/tde/"; OUT = W + "pfac1084/obj9166/"; cosmo = FlatLambdaCDM(H0=70, Om0=0.3); rng = np.random.default_rng(9166)
Z0, ZE = 0.69, 0.067                                     # Legacy Surveys DR8 photometric redshift (host_redshifts.csv)
B = pd.read_csv(sys.argv[1]); X = pd.read_csv(sys.argv[2]); B = B.sort_values(["filt", "mjd"]).reset_index(drop=True)
EDGE = dict(f087=(0.760, 0.977), f106=(0.927, 1.192), f129=(1.131, 1.454), f158=(1.380, 1.774), f184=(1.683, 2.000))   # micron, half-power band edges
FILT = [f for f in EDGE if f in set(B.filt)]; apc = {a: X[X.filt == f]["apc" + a].mean() for a in ("02", "04") for f in FILT}; APC = {a: {f: X[X.filt == f]["apc" + a].mean() for f in FILT} for a in ("02", "04")}
out = open(OUT + "fits.txt", "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out.write(s + "\n"); out.flush()
# ---------- 1. the two photometries side by side (fractional change against the first date of each filter)
LC = pd.read_csv(W + "pfac1084/cand_lightcurves.csv"); LC = LC[LC.oid == 9166] if "oid" in LC else LC[LC.id.astype(str).str.contains("9166")]
rows = []
for f in FILT:
    b = B[B.filt == f]; m = LC[LC.filt.astype(str) == f].sort_values("mjd") if len(LC) else LC
    for r in b.itertuples():
        d = dict(filt=f, date=r.date, n_exp_transient_search=r.n, flux02=r.flux, flux04=r.flux04, pct02=100 * (r.flux / b.flux.iloc[0] - 1), pct04=100 * (r.flux04 / b.flux04.iloc[0] - 1))
        if len(m):
            q = m[(m.mjd - r.mjd).abs() < 1.0]
            if len(q): fc = [c for c in ("flux", "c03", "f03", "flux_nJy") if c in q][0]; d.update(flux03_this_search=float(q[fc].iloc[0]), pct03_this_search=100 * (float(q[fc].iloc[0]) / float(m[fc].iloc[0]) - 1))
        rows.append(d)
CP = pd.DataFrame(rows); CP.to_csv(OUT + "compare_photometry.csv", index=False)
say("1. PHOTOMETRY SIDE BY SIDE (per cent change against the first date of the filter; 0.2 and 0.4 arcsec: transient search; 0.3 arcsec: this search)")
say(CP.round(2).to_string(index=False))
# ---------- 2. errors and difference fluxes
def errs(ap, floor):
    fl = B.flux if ap == "02" else B.flux04; rms = B.rms if ap == "02" else B.rms04; return np.sqrt((rms / np.sqrt(np.maximum(B.n, 1))) ** 2 + (floor * fl) ** 2)
emp = {}
for ap in ("02", "04"):
    fr = []
    for f in ("f158", "f184"):
        b = B[(B.filt == f) & (B.date <= "2026-10-10")]; fl = b.flux if ap == "02" else b.flux04; fr.append(fl.std(ddof=1) / fl.mean())
    emp[ap] = float(max(fr))
say("\n2. calibration floor: empirical (date-to-date scatter of the four baseline dates of F158 and F184, larger of the two): %.2f per cent (0.2 arcsec), %.2f per cent (0.4 arcsec); conservative: 2 per cent" % (100 * emp["02"], 100 * emp["04"]))
base = {f: B[(B.filt == f)].date.min() if f in ("f087", "f106") else "2026-10-10" for f in FILT}   # baseline dates: up to 10-10; F087 and F106 have a single date before the rise is seen
rows = []
for ap in ("02", "04"):
    for nm, floor in (("empirical", emp[ap]), ("2 per cent", 0.02)):
        e = errs(ap, floor); fl = B.flux if ap == "02" else B.flux04
        for f in FILT:
            m = (B.filt == f).values; bm = m & (B.date <= base[f]).values; wb = 1 / e[bm] ** 2; fb_ = float((fl[bm] * wb).sum() / wb.sum()); eb = float(max(1 / np.sqrt(wb.sum()), floor * fb_ / np.sqrt(bm.sum()) if nm == "empirical" else floor * fb_))
            for i in np.flatnonzero(m & ~bm):
                rows.append(dict(aperture=ap, floor=nm, filt=f, date=B.date[i], mjd=B.mjd[i], base_dates=int(bm.sum()), d_aperture=fl[i] - fb_, d_total=(fl[i] - fb_) * APC[ap][f], err_total=float(np.hypot(e[i], eb)) * APC[ap][f], apc=APC[ap][f]))
DS = pd.DataFrame(rows); DS["sn"] = DS.d_total / DS.err_total; DS.to_csv(OUT + "difference_sed.csv", index=False)
say("\n   gained light (date minus baseline, corrected to total for a point source, nJy), 0.4-arcsec aperture:")
t = DS[DS.aperture == "04"].pivot_table(index=["filt", "date"], columns="floor", values=["d_total", "err_total"]); say(t.round(0).to_string())
# ---------- 3. models
h, c, kB = 6.62607e-27, 2.99792458e10, 1.380649e-16
def bb_band(f, T):      # photon-weighted band average of B_nu(T) over a top-hat band, cgs
    lam = np.linspace(EDGE[f][0], EDGE[f][1], 25) * 1e-4; nu = c / lam; x = np.clip(h * nu / (kB * T), 1e-9, 700); b = 2 * h * nu ** 3 / c ** 2 / np.expm1(x); w = 1 / nu
    return np.trapz(b * w, nu) / np.trapz(w, nu)
def design(ap, tr):   # tr: transient total flux per data row (model shape); returns matrix [hosts | transient]
    A = np.zeros((len(B), len(FILT) + 1))
    for j, f in enumerate(FILT): A[(B.filt == f).values, j] = 1
    A[:, -1] = tr / np.array([APC[ap][f] for f in B.filt]); return A
def solve(A, y, e):
    Aw = A / e[:, None]; yw = y / e; p, *_ = np.linalg.lstsq(Aw, yw, rcond=None); return p, float(((yw - Aw @ p) ** 2).sum())
TREF = float(B[(B.date == "2026-12-01")].mjd.mean()); TG = np.geomspace(2500, 80000, 31); T0G = np.arange(61298.0, 61330.1, 2.0); NG = np.arange(0.5, 3.01, 0.25)
BBT = {T: np.array([bb_band(f, T) for f in B.filt]) for T in TG}
def rise(t0, n): return np.clip((B.mjd.values - t0) / (TREF - t0), 0, None) ** n
GRID = [(T, t0, n) for T in TG for t0 in T0G for n in NG]; DES = {}
def designs(ap):      # all design matrices of the blackbody grid, built once per aperture
    if ap not in DES: DES[ap] = np.array([design(ap, BBT[T] / BBT[T].max() * rise(t0, n)) for T, t0, n in GRID])
    return DES[ap]
def solve_all(A, y, e):   # weighted least squares for a stack of design matrices at once: parameters and chi-square
    Aw = A / e[None, :, None]; yw = y / e; N = np.einsum("gij,gik->gjk", Aw, Aw); b = np.einsum("gij,i->gj", Aw, yw)
    p = np.linalg.solve(N + 1e-12 * np.eye(N.shape[1])[None], b[..., None])[..., 0]; return p, (yw ** 2).sum() - np.einsum("gj,gj->g", b, p)
def fit_bb(ap, y, e, full=False):
    A = designs(ap); p, c2 = solve_all(A, y, e); c2 = np.where(p[:, -1] > 0, c2, np.inf); i = int(np.argmin(c2)); T, t0, n = GRID[i]; best = (float(c2[i]), T, t0, n, p[i])
    if full: ok = np.isfinite(c2); return best, np.c_[np.array(GRID)[ok], c2[ok], (p[:, -1] / np.array([BBT[g[0]].max() for g in GRID]))[ok]]
    return best
def lum(K, Tobs, z):   # f_nu,obs = K B_nu(nu_obs, Tobs) in nJy  ->  bolometric luminosity (erg/s) and rest-frame temperature
    dl = cosmo.luminosity_distance(z).to("cm").value; return 4 * np.pi * dl ** 2 * (K * 1e-32) * 5.670374e-5 * Tobs ** 4 / np.pi, Tobs * (1 + z)
res = []; say("\n3. MODELS fitted to the %d per-date fluxes of %d filters (free host level per filter)" % (len(B), len(FILT)))
import sncosmo
sncosmo.conf.data_dir = W + "sncosmo_data"
BP = {f: sncosmo.Bandpass(np.array([EDGE[f][0] - 0.002, EDGE[f][0], EDGE[f][1], EDGE[f][1] + 0.002]) * 1e4, np.array([0.0, 1.0, 1.0, 0.0]), name="tophat_" + f) for f in FILT}
TEMPL = [("hsiao", "SN Ia (Hsiao)"), ("nugent-sn1bc", "SN Ib/c (Nugent)"), ("nugent-hyper", "broad-lined SN Ic (Nugent)"), ("nugent-sn2p", "SN II-P (Nugent)"), ("nugent-sn2l", "SN II-L (Nugent)"), ("nugent-sn2n", "SN IIn (Nugent)")]
curves = []; TRC = {}; RES = []
for ap in ("04", "02"):
    y = (B.flux if ap == "02" else B.flux04).values.astype(float)
    for nm, floor in (("empirical", emp[ap]), ("2 per cent", 0.02)):
        e = errs(ap, floor).values; A0 = design(ap, np.zeros(len(B)))[:, :-1]; p0, c0 = solve(A0, y, e); res.append(dict(aperture=ap, floor=nm, model="constant (no change)", chi2=c0, dof=len(B) - len(FILT)))
        (c2, T, t0, n, p), G = fit_bb(ap, y, e, full=True); K = p[-1] / BBT[T].max(); L, Tr = lum(K, T, Z0)
        # Monte Carlo: data noise and the redshift error
        Ts, Ls, Ks = [], [], []
        for it in range(300):
            b = fit_bb(ap, y + rng.normal(0, e), e)
            if not np.isfinite(b[0]): continue
            z = max(0.05, rng.normal(Z0, ZE)); Kq = b[4][-1] / BBT[b[1]].max(); l, tr = lum(Kq, b[1], z); Ts.append(tr); Ls.append(l)
        Ts, Ls = np.array(Ts), np.array(Ls); q = lambda v, a: float(np.quantile(v, a))
        # profile over temperature: chi2 minimised over the other parameters
        prof = {Tq: G[G[:, 0] == Tq][:, 3].min() for Tq in TG if (G[:, 0] == Tq).any()}; ok = [Tq for Tq, v in prof.items() if v - c2 <= 1.0]; ok2 = [Tq for Tq, v in prof.items() if v - c2 <= 3.84]
        res.append(dict(aperture=ap, floor=nm, model="blackbody, constant temperature, power-law rise", chi2=c2, dof=len(B) - len(FILT) - 4, T_obs=T, T_rest=Tr, T_rest_lo68=min(ok) * (1 + Z0), T_rest_hi68=max(ok) * (1 + Z0), T_rest_lo95=min(ok2) * (1 + Z0), T_rest_hi95=max(ok2) * (1 + Z0),
                        t0_mjd=t0, rise_index=n, L_bb_12_01=L, T_rest_mc16=q(Ts, .16), T_rest_mc50=q(Ts, .5), T_rest_mc84=q(Ts, .84), L_mc16=q(Ls, .16), L_mc50=q(Ls, .5), L_mc84=q(Ls, .84), grid_edge_hot=bool(max(ok2) >= TG[-1])))
        mod = design(ap, BBT[T] / BBT[T].max() * rise(t0, n)) @ p; RES += [dict(aperture=ap, floor=nm, model="blackbody, constant temperature", filt=B.filt[i], date=B.date[i], flux=y[i], err=e[i], model_flux=mod[i], host_level=p[FILT.index(B.filt[i])], pull=(y[i] - mod[i]) / e[i]) for i in range(len(B))]
        if ap == "04": curves += [dict(floor=nm, model="blackbody", filt=f, mjd=tt, transient_total=K * bb_band(f, T) * max(0, (tt - t0) / (TREF - t0)) ** n) for f in FILT for tt in np.arange(61310, 61385, 3.0)]
        # temperature allowed to change: log T linear in time between 2026-11-06 and 2026-12-01
        TC = float(B[B.date == "2026-11-06"].mjd.mean()); TG2 = np.geomspace(2500, 80000, 16); best2 = (np.inf,)
        for Ta in TG2:
            for Tb in TG2:
                Tt = Ta * (Tb / Ta) ** np.clip((B.mjd.values - TC) / (TREF - TC), -1.0, 1.3); sh = np.array([bb_band(f, tq) for f, tq in zip(B.filt, Tt)]); sh /= np.array([bb_band("f158", tq) for tq in Tt])
                A = design(ap, sh * rise(t0, n)); pp, cc = solve(A, y, e)
                if pp[-1] > 0 and cc < best2[0]: best2 = (cc, Ta, Tb)
        res.append(dict(aperture=ap, floor=nm, model="blackbody, temperature changing between 11-06 and 12-01 (rise as above)", chi2=best2[0], dof=len(B) - len(FILT) - 6, T_rest=best2[2] * (1 + Z0), T_rest_11_06=best2[1] * (1 + Z0), T_rest_12_01=best2[2] * (1 + Z0)))
        # supernova templates at the photometric redshift (and at its 1-sigma ends): amplitude and date free
        for src, label in TEMPL:
            for z in (Z0, Z0 - ZE, Z0 + ZE):
                try:
                    M = sncosmo.Model(source=src); M.set(z=z); bestS = (np.inf,)
                    for ts in np.arange(61240.0, 61400.1, 2.0):
                        M.set(t0=ts)
                        if (src, z, ts) not in TRC: TRC[(src, z, ts)] = np.array([float(M.bandflux(BP[f], t, zp=31.4, zpsys="ab")) for f, t in zip(B.filt, B.mjd)])
                        tr = TRC[(src, z, ts)]
                        if not np.isfinite(tr).all() or tr.max() <= 0: continue
                        A = design(ap, tr / tr.max()); pp, cc = solve(A, y, e)
                        if pp[-1] > 0 and cc < bestS[0]: bestS = (cc, ts, pp[-1] / tr.max(), A @ pp, pp)
                    if not np.isfinite(bestS[0]): continue
                    M.set(t0=bestS[1], amplitude=M.get("amplitude") * bestS[2]); tt = np.arange(bestS[1] - 30 * (1 + z), bestS[1] + 120 * (1 + z), 1.0)
                    try: mb = float(M.source_peakabsmag("bessellb", "ab", cosmo=cosmo))
                    except Exception: mb = np.nan
                    f87 = np.array([float(M.bandflux(BP["f087"], t, zp=31.4, zpsys="ab")) for t in tt]); tpk = float(tt[np.argmax(f87)])
                    if z == Z0: RES += [dict(aperture=ap, floor=nm, model=label, filt=B.filt[i], date=B.date[i], flux=y[i], err=e[i], model_flux=bestS[3][i], host_level=bestS[4][FILT.index(B.filt[i])], pull=(y[i] - bestS[3][i]) / e[i]) for i in range(len(B))]
                    res.append(dict(aperture=ap, floor=nm, model="%s at z = %.3f" % (label, z), chi2=bestS[0], dof=len(B) - len(FILT) - 2, t0_mjd=bestS[1], peak_absmag_B=mb, f087_peak_mjd=tpk, days_last_f087_minus_peak=float(B[B.filt == "f087"].mjd.max() - tpk)))
                    if ap == "04" and z == Z0: curves += [dict(floor=nm, model=label, filt=f, mjd=t, transient_total=float(M.bandflux(BP[f], t, zp=31.4, zpsys="ab"))) for f in FILT for t in np.arange(61310, 61385, 3.0)]
                except Exception as ex: res.append(dict(aperture=ap, floor=nm, model="%s at z = %.3f" % (label, z), note="FAILED " + repr(ex)[:80]))
RS = pd.DataFrame(RES); RS.to_csv(OUT + "fit_residuals.csv", index=False)
R = pd.DataFrame(res); R.to_csv(OUT + "fits.csv", index=False); pd.DataFrame(curves).to_csv(OUT + "model_curves.csv", index=False)
pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 300); pd.set_option("display.max_colwidth", 70)
for ap in ("04", "02"):
    for nm in ("empirical", "2 per cent"):
        q = R[(R.aperture == ap) & (R.floor == nm)]; say("\n   aperture 0.%s arcsec, calibration floor: %s" % (ap[1], nm)); say(q[[c for c in ("model", "chi2", "dof", "T_rest", "T_rest_lo68", "T_rest_hi68", "T_rest_lo95", "T_rest_hi95", "L_bb_12_01", "t0_mjd", "rise_index", "T_rest_11_06", "T_rest_12_01", "peak_absmag_B", "days_last_f087_minus_peak") if c in q]].to_string(index=False, float_format=lambda v: "%.4g" % v))
        b = q[q.model.str.startswith("blackbody, constant")].iloc[0]; say("   Monte Carlo (noise and redshift error): T_rest %.0f (%.0f to %.0f) K; L_bb %.2e (%.2e to %.2e) erg/s; hot edge of the grid inside the 95 per cent range: %s" % (b.T_rest_mc50, b.T_rest_mc16, b.T_rest_mc84, b.L_mc50, b.L_mc16, b.L_mc84, b.grid_edge_hot))
say("\n   residuals of the two best models at the dates before 2026-11-06 that are not baseline (0.4 arcsec; flux minus model, in units of the error):")
q = RS[(RS.aperture == "04") & RS.model.isin(["blackbody, constant temperature", "SN Ia (Hsiao)"]) & (RS.date >= "2026-10-14") & (RS.date <= "2026-10-29")]
say(q.pivot_table(index=["filt", "date"], columns=["floor", "model"], values="pull").round(2).to_string())
for nm in ("empirical", "2 per cent"):
    for md in ("blackbody, constant temperature", "SN Ia (Hsiao)"):
        k = q[(q.floor == nm) & (q.model == md)]; say("   %s, %s: sum of squared residuals of these %d points %.1f; mean residual %+.2f sigma" % (nm, md, len(k), (k.pull ** 2).sum(), k.pull.mean()))
# ---------- 4. monochromatic luminosity and spectral index of the gained light on 2026-12-01 (0.4 arcsec, both floors)
say("\n4. gained light on 2026-12-01 (F087: 12-06), 0.4-arcsec aperture corrected to total")
for nm in ("empirical", "2 per cent"):
    q = DS[(DS.aperture == "04") & (DS.floor == nm) & (DS.date >= "2026-12-01") & (DS.date <= "2026-12-06")]; q = q.sort_values("filt"); lam = np.array([np.mean(EDGE[f]) for f in q.filt]); x = np.log(1 / lam); yv = q.d_total.values; ev = q.err_total.values
    al = []
    for it in range(2000):
        yy = yv + rng.normal(0, ev)
        if (yy <= 0).any(): continue
        al.append(np.polyfit(x, np.log(yy), 1, w=yy / ev)[0])
    dl = cosmo.luminosity_distance(Z0).to("cm").value; nuL = {f: 4 * np.pi * dl ** 2 * d * 1e-32 * c / (np.mean(EDGE[f]) * 1e-4) for f, d in zip(q.filt, q.d_total)}
    say("   floor %s: F_nu ~ nu^alpha with alpha = %.2f (%.2f to %.2f; 68 per cent; %d of 2000 trials usable); nu L_nu at z = %.2f: " % (nm, np.median(al), np.quantile(al, .16), np.quantile(al, .84), len(al), Z0) + ", ".join("%s (rest %.2f um) %.2e" % (f, np.mean(EDGE[f]) / (1 + Z0), v) for f, v in nuL.items()) + " erg/s")
out.close()
