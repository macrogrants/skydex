"""Orbit of the moving candidate from its Roman astrometry at more than one epoch, and the checks that a longer arc allows.
Model and fitter: orbfit.py (barycentric N-body, Sun + 8 planets, light-time; observer = Roman from the exposure metadata).
 1 astrometry table: detection-epoch rows from <field>/dossier_<id>_rows.csv, other epochs from tracklets given as
   --track <epoch>:<row index in followup/tracklets_<field>_<epoch>.csv> (catalogue rows nearest to the tracklet positions).
 2 frame check: Gaia DR3 stars (proper motion applied) within 150 arcsec of each detection, same detector-exposure:
   median catalogue-minus-Gaia offset. The per-position error is hypot(catalogue error, FLOOR).
 3 systematic ranging (topocentric distance x radial velocity at the detection epoch, bound orbits), 6-parameter best fit;
   element ranges from the grid samples with Dchi2 <= 1 and <= 9 (no Gaussian approximation).
 4 prediction for the remaining epochs of the field (position range, footprint coverage, catalogue rows near the prediction).
 5 known objects: (a) JPL sb_ident from Roman at each detection epoch, box +-0.15 deg; (b) every short-arc distant object of
   followup/mpc/census_near_<id>.csv with cached MPC astrometry: smallest distance between the candidate's orbit family
   (Dchi2 <= 11.8) and the object's published positions, then a joint 6-parameter fit of both data sets.
usage: 34_ct1_orbit.py <field> <id> <det_epoch> --track E2:1401 [--floor 0.015] [--no-linkage]
                       [--extra STN,MJD_UTC,RA,DEC,SIGMA_ARCSEC,LABEL ...] [--tag _name]
   --extra adds ground-based positions (MPC station code) to the fit, e.g. a single survey detection whose identification with
   the candidate is being tested; use --tag so that the Roman-only products are not overwritten.
-> work/transients/followup/<id>_astrometry.csv, <id>_orbit.txt/.json, <id>_orbit_samples.csv, <id>_orbit_family.npz, <id>_pred_<epoch>.csv, <id>_linkage_longarc.csv"""
import sys, os, json, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbfit as of, l2lib, tlib
from fields import FIELDS
from astropy.time import Time
from scipy.optimize import least_squares
field, cid, ep0 = sys.argv[1:4]; cfg = FIELDS[field]; out = "work/transients/followup"; L = []
FLOOR = float(sys.argv[sys.argv.index("--floor") + 1]) if "--floor" in sys.argv else 0.015
tracks = [a.split(":") for a in sys.argv[sys.argv.index("--track") + 1:sys.argv.index("--track") + 2] if ":" in a] if "--track" in sys.argv else []
extra = [a.split(",") for a in sys.argv[sys.argv.index("--extra") + 1:] if a.count(",") == 5] if "--extra" in sys.argv else []
TAG = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else ""; cid_out = cid + TAG
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
ex = pd.read_csv("work/transients/%s/exposures_labeled.csv" % field, dtype={"prog": str}); exi = ex.set_index("exp")
# ---------------- 1 astrometry
d = pd.read_csv("work/transients/%s/dossier_%s_rows.csv" % (field, cid)); s = d[(d.sep < 0.6) & (d.epoch == ep0)]
rows = [dict(epoch=ep0, exp=r.exp, filt=r.filt, det=int(r.det), mjd_utc=r.mjd, ra=r.ra_psf, dec=r.dec_psf, ra_err=r.ra_psf_err, dec_err=r.dec_psf_err, flux=r.psf_flux, flux_err=r.psf_flux_err, image_flags=int(r.image_flags), sharpness=r.sharpness) for r in s.itertuples()]
for ep, idx in tracks:
    t = pd.read_csv("%s/tracklets_%s_%s.csv" % (out, field, ep)).iloc[int(idx)]; cl = []
    for km, m in enumerate(t.members.split(";")):
        e = m.split(":")[0]; filt = exi.filt[e]; dth = (exi.mjd_mid[e] - t.mjd) * 24; x, y = t.xi + t.rateE * dth, t.eta + t.rateN * dth
        ra_t, dec_t = tlib.tan_deproject(np.array([x]), np.array([y]), cfg["ra0"], cfg["dec0"]); cl.append(dict(id="%s%s%s" % (cid, ep, "abcdefghijklmnop"[km]), ra=round(float(ra_t[0]), 7), dec=round(float(dec_t[0]), 7), comparison="track position at %s %s" % (e, filt)))
        c = pd.read_parquet("work/transients/cat/%s/%s_%s.parquet" % (exi.prog[e], e, filt)); cx, cy = tlib.tan_project(c.ra_psf.values, c.dec_psf.values, cfg["ra0"], cfg["dec0"]); j = int(np.nanargmin(np.hypot(cx - x, cy - y))); r = c.iloc[j]
        assert np.hypot(cx[j] - x, cy[j] - y) < 0.1
        rows.append(dict(epoch=ep, exp=e, filt=filt, det=int(r.det), mjd_utc=exi.mjd_mid[e], ra=r.ra_psf, dec=r.dec_psf, ra_err=r.ra_psf_err, dec_err=r.dec_psf_err, flux=r.psf_flux, flux_err=r.psf_flux_err, image_flags=int(r.image_flags), sharpness=r.sharpness))
    pd.DataFrame(cl).to_csv("work/transients/%s/cands_%s%s.csv" % (field, cid, ep), index=False)      # positions for 06_forced.py (one per exposure of the tracklet)
A = pd.DataFrame(rows).sort_values("mjd_utc").reset_index(drop=True)
# Roman barycentric state per detection
RR = []; VV = []
for r in A.itertuples():
    tm, te, rb, vb = l2lib.exp_meta(exi.prog[r.exp], r.exp, r.filt); tu = Time(r.mjd_utc, format="mjd", scale="utc"); RR.append((rb + vb * (tu - te).to_value("s")) / of.AU); VV.append(vb * 86400 / of.AU)
RR = np.array(RR); VV = np.array(VV); A["mjd_tdb"] = Time(A.mjd_utc.values, format="mjd", scale="utc").tdb.mjd
for k, nm in enumerate("xyz"): A["roman_bary_%s_au" % nm] = RR[:, k]
# ---------------- 2 frame check against Gaia
g = pd.read_csv("work/transients/%s/gaia.csv" % field); g = g[g.pmRA.notna()]; fr = []
for r in A.itertuples():
    dt = (Time(r.mjd_utc, format="mjd").jyear - 2016.0); gra = g.RA_ICRS.values + g.pmRA.values * dt / 3.6e6 / np.cos(np.radians(g.DE_ICRS.values)); gde = g.DE_ICRS.values + g.pmDE.values * dt / 3.6e6
    near = np.hypot((gra - r.ra) * np.cos(np.radians(r.dec)), gde - r.dec) * 3600 < 150
    c = pd.read_parquet("work/transients/cat/%s/%s_%s.parquet" % (exi.prog[r.exp], r.exp, r.filt)); c = c[(c.det == r.det) & (c.psf_flux / c.psf_flux_err > 30) & ((c.image_flags.values.astype("int64") & 3) == 0)]
    off = []
    for a_, d_ in zip(gra[near], gde[near]):
        dE = (c.ra_psf.values - a_) * np.cos(np.radians(d_)) * 3600; dN = (c.dec_psf.values - d_) * 3600; sp = np.hypot(dE, dN)
        if len(sp) and np.nanmin(sp) < 0.3: j = np.nanargmin(sp); off.append((dE[j], dN[j]))
    off = np.array(off) if off else np.zeros((0, 2)); fr.append((len(off), np.median(off[:, 0]) if len(off) else np.nan, np.median(off[:, 1]) if len(off) else np.nan, 1.4826 * np.median(np.abs(off - np.median(off, 0))) if len(off) > 2 else np.nan))
A["gaia_n"] = [f[0] for f in fr]; A["gaia_dE"] = np.round([f[1] for f in fr], 4); A["gaia_dN"] = np.round([f[2] for f in fr], 4); A["gaia_scatter"] = np.round([f[3] for f in fr], 4)
A["sig_ra"] = np.hypot(A.ra_err, FLOOR); A["sig_dec"] = np.hypot(A.dec_err, FLOOR); A.to_csv("%s/%s_astrometry.csv" % (out, cid_out), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
P("astrometry of %s (%d positions, %s):" % (cid, len(A), ", ".join("%s: %d" % (e, n) for e, n in A.epoch.value_counts().sort_index().items())))
P(A[["epoch", "exp", "filt", "det", "mjd_utc", "ra", "dec", "ra_err", "dec_err", "flux", "flux_err", "image_flags", "gaia_n", "gaia_dE", "gaia_dN", "gaia_scatter"]].round(7).to_string(index=False))
for e, gg in A.groupby("epoch"): P("frame check %s: median catalogue-minus-Gaia offset over its exposures: dE %+.4f dN %+.4f arcsec (per-exposure medians scatter %.4f, %.4f; stars per exposure %d-%d)" % (e, gg.gaia_dE.median(), gg.gaia_dN.median(), gg.gaia_dE.std(), gg.gaia_dN.std(), gg.gaia_n.min(), gg.gaia_n.max()))
P("adopted error per position: hypot(catalogue error, %.3f arcsec); no frame correction applied" % FLOOR)
# ---------------- 3 fit
tobs = A.mjd_tdb.values; ora = np.radians(A.ra.values); odec = np.radians(A.dec.values); sra = A.sig_ra.values; sde = A.sig_dec.values; lab = A.epoch.values.astype(object); m0 = (A.epoch == ep0).values
for stn, mj, ra_, de_, sg_, lb in extra:
    tu = Time([float(mj)], format="mjd", scale="utc"); Rx, Vx = of.site_bary(stn, tu); tobs = np.r_[tobs, tu.tdb.mjd]; ora = np.r_[ora, np.radians(float(ra_))]; odec = np.r_[odec, np.radians(float(de_))]; sra = np.r_[sra, float(sg_)]; sde = np.r_[sde, float(sg_)]
    lab = np.r_[lab, [lb]]; m0 = np.r_[m0, False]; RR = np.r_[RR, Rx]; VV = np.r_[VV, Vx]; P("extra position: station %s, MJD %s UTC, RA %s Dec %s, sigma %s arcsec (%s)" % (stn, mj, ra_, de_, sg_, lb))
cosd = np.cos(odec); sg = np.concatenate([sra, sde]); n = len(tobs); t0 = float(tobs[m0].mean()); k0 = int(np.argmin(np.abs(tobs - t0))); Rref = RR[k0] + VV[k0] * (t0 - tobs[k0]); Vref = VV[k0]
census = pd.read_csv("%s/mpc/census_near_%s.csv" % (out, cid)) if os.path.exists("%s/mpc/census_near_%s.csv" % (out, cid)) and "--no-linkage" not in sys.argv else pd.DataFrame()
eph = of.Ephem(tobs.min() - 400, tobs.max() + 30)
def res_c(p, eph_=None):
    r, v = of.state_from_attr(p, Rref, Vref); ra, dec, _ = of.observe(eph_ or eph, r, v, t0, tobs, RR)
    dra = (ra - ora[:, None] + np.pi) % (2 * np.pi) - np.pi; return np.concatenate([dra * cosd[:, None], dec - odec[:, None]]).T * of.ASEC / sg[None, :]
th = (tobs[m0] - t0); Am = np.c_[np.ones(m0.sum()), th]; ca = np.linalg.lstsq(Am, ora[m0] * np.cos(odec[m0].mean()), rcond=None)[0]; cd = np.linalg.lstsq(Am, odec[m0], rcond=None)[0]
a0 = np.array([ca[0] / np.cos(odec[m0].mean()), cd[0], ca[1], cd[1]]); n_, e_, nn_ = [b[0] for b in of.basis(a0[0:1], a0[1:2])]; H = np.array([1e-8, 1e-8, 1e-10, 1e-10])
def ranging(rho, NR):
    w = Vref[None, :] + rho[:, None] * (a0[2] * e_ + a0[3] * nn_)[None, :]; rr = np.linalg.norm(Rref[None, :] + rho[:, None] * n_[None, :], axis=1); b = w @ n_; c = (w * w).sum(1) - 2 * of.GMTOT / rr; disc = b * b - c; G = []
    for i in np.where(disc > 0)[0]:
        lo, hi = -b[i] - np.sqrt(disc[i]), -b[i] + np.sqrt(disc[i])
        for f in (np.arange(NR) + 0.5) / NR: G.append((rho[i], lo + f * (hi - lo)))
    G = np.array(G); p = np.c_[np.tile(a0, (len(G), 1)), G]
    for it in range(8):
        r0_ = res_c(p); J = np.stack([(res_c(p + np.eye(6)[k] * H[k]) - r0_) / H[k] for k in range(4)], -1)
        AA = np.einsum("nij,nik->njk", J, J); bb = np.einsum("nij,ni->nj", J, r0_); p[:, :4] += -np.linalg.solve(AA + 1e-12 * np.eye(4)[None] * np.trace(AA, axis1=1, axis2=2)[:, None, None], bb[..., None])[..., 0]
    return p, (res_c(p) ** 2).sum(1)
pc, chic = ranging(np.exp(np.arange(np.log(3.0), np.log(200.0), 0.02)), 11); near = pc[chic - chic.min() < 60][:, 4]
P("ranging, coarse grid (rho 3-200 au, 2 per cent steps, bound orbits): chi2 min %.1f at rho %.2f au; rho range with Dchi2<60: %.2f..%.2f au" % (chic.min(), pc[np.argmin(chic), 4], near.min(), near.max()))
pf, chif = ranging(np.linspace(near.min() / 1.01, near.max() * 1.01, 140), 41); ib = int(np.argmin(chif))
def lsq(fun, p0, nfev=80):
    sc = np.array([1e-7, 1e-7, 1e-9, 1e-9, 0.002 * p0[4], 2e-6]); s_ = least_squares(lambda q: fun((p0 + q * sc)[None, :]), np.zeros(6), diff_step=1e-2, max_nfev=nfev); return p0 + s_.x * sc, s_, sc
pb, sb, sc = lsq(lambda pp: res_c(pp)[0], pf[ib]); chib = 2 * sb.cost; rb_ = res_c(pb[None])[0] * sg
P("best fit (6 parameters, %d values): chi2 %.2f; rms residual %.4f arcsec; residuals per epoch (mean dE, dN, rms):" % (2 * n, chib, np.sqrt((rb_ ** 2).mean())))
for e in sorted(set(lab)):
    m = lab == e; P("   %s: %+.4f %+.4f  rms %.4f arcsec (n=%d)" % (e, rb_[:n][m].mean(), rb_[n:][m].mean(), np.sqrt((np.r_[rb_[:n][m], rb_[n:][m]] ** 2).mean()), m.sum()))
def elem(p_, eph_=None):
    r, v = of.state_from_attr(p_, Rref, Vref); return of.elements_helio(eph_ or eph, r, v, t0)
dchi = chif - min(chib, chif.min()); S = pd.DataFrame(dict(rho=pf[:, 4], rhodot=pf[:, 5], dchi2=dchi)); el = elem(pf)
for k in ("a", "e", "inc", "q", "Q", "node", "argp", "r"): S[k] = el[k]
S["bound"] = (S.e < 1) & (S.a > 0); S.to_csv("%s/%s_orbit_samples.csv" % (out, cid_out), index=False); nun = int(((S.dchi2 <= 9) & ~S.bound).sum()); S = S[S.bound].reset_index(drop=True); pf = pf[(el["e"] < 1) & (el["a"] > 0)]; dchi = S.dchi2.values; elb = elem(pb[None]); res = dict(id=cid, n_pos=n, epochs=sorted(set(lab)), resid_by_label={e: [float(rb_[:n][lab == e].mean()), float(rb_[n:][lab == e].mean())] for e in sorted(set(lab))}, arc_d=float(tobs.max() - tobs.min()), chi2=float(chib), rms=float(np.sqrt((rb_ ** 2).mean())), t0_tdb_mjd=t0, p_best=list(map(float, pb)), Rref=list(map(float, Rref)), Vref=list(map(float, Vref)), floor=FLOOR)
P("orbit (heliocentric osculating elements at MJD %.4f TDB, ecliptic J2000). best fit, then the range over BOUND grid orbits (heliocentric e<1, an assumption) with Dchi2<=1 and with Dchi2<=9:" % t0)
for k, lab, fm in (("rho", "distance from Roman (au)", "%.3f"), ("r", "heliocentric distance (au)", "%.3f"), ("a", "semi-major axis (au)", "%.2f"), ("e", "eccentricity", "%.3f"), ("q", "perihelion distance (au)", "%.2f"), ("Q", "aphelion distance (au)", "%.1f"), ("inc", "inclination (deg)", "%.3f"), ("node", "ascending node (deg)", "%.2f"), ("argp", "argument of perihelion (deg)", "%.1f")):
    bv = pb[4] if k == "rho" else elb[k][0]; r1 = S[S.dchi2 <= 1][k]; r9 = S[S.dchi2 <= 9][k]; res[k] = dict(best=float(bv), lo1=float(r1.min()), hi1=float(r1.max()), lo9=float(r9.min()), hi9=float(r9.max()))
    P(("   %-30s " + fm + "   [" + fm + ", " + fm + "]   [" + fm + ", " + fm + "]") % (lab, bv, r1.min(), r1.max(), r9.min(), r9.max()))
P("   grid: %d bound orbits, %d with Dchi2<=1, %d with Dchi2<=9 (plus %d unbound grid orbits with Dchi2<=9, not used); the grid covers rho %.2f..%.2f au; the allowed set reaches the bound-orbit limit (e>0.97): %s" % (len(S), (S.dchi2 <= 1).sum(), (S.dchi2 <= 9).sum(), nun, S.rho.min(), S.rho.max(), bool(S[S.dchi2 <= 9].e.max() > 0.97)))
s9 = S[S.dchi2 <= 9]; res["frac_a_gt_30.07_dchi2le9"] = float((s9.a > 30.07).mean()); res["a_min_dchi2le9"] = float(s9.a.min()); res["r_min_dchi2le9"] = float(s9.r.min()); res["q_lt_30_frac_dchi2le9"] = float((s9.q < 30.07).mean())
P("   among bound grid orbits with Dchi2<=9: smallest semi-major axis %.1f au; fraction with a > 30.07 au (Neptune) %.3f; fraction with perihelion inside 30.07 au %.3f; smallest heliocentric distance now %.1f au" % (s9.a.min(), (s9.a > 30.07).mean(), (s9.q < 30.07).mean(), s9.r.min()))
fam = np.where(dchi <= 11.83)[0]; rf, vf = of.state_from_attr(pf[fam], Rref, Vref)
np.savez_compressed("%s/%s_orbit_family.npz" % (out, cid_out), p=pf, dchi2=dchi, p_best=pb, t0=t0, Rref=Rref, Vref=Vref)
# ---------------- 4 predictions for the other epochs
fp = tlib.load_footprints(cfg["progs"], cfg["ra0"], cfg["dec0"]); pix = dict(zip(ex.exp, ex.pixset))
for ep in [e for e in cfg["epochs"] if e not in set(A.epoch)]:
    ee = ex[ex.epoch == ep].sort_values("mjd_mid"); rowsP = []; hits = []
    for e in ee.itertuples():
        tm, te, rbk, vbk = l2lib.exp_meta(e.prog, e.exp, e.filt); tu = Time(e.mjd_mid, format="mjd", scale="utc"); Rk = ((rbk + vbk * (tu - te).to_value("s")) / of.AU)[None, :]; Vk = (vbk * 86400 / of.AU)[None, :]
        ra, dec, rho, ma, md, _ = of.observe(eph, np.r_[rf, of.state_from_attr(pb[None], Rref, Vref)[0]], np.r_[vf, of.state_from_attr(pb[None], Rref, Vref)[1]], t0, np.array([tu.tdb.mjd]), Rk, Vk)
        ra, dec = np.degrees(ra[0]), np.degrees(dec[0]); x, y = tlib.tan_project(ra, dec, cfg["ra0"], cfg["dec0"]); cov = np.zeros(len(x), bool); dets = set()
        for det, poly in fp.get((e.exp, e.filt), []):
            mm = tlib.inside_margin(x, y, poly, 1.5); cov |= mm
            if mm.any(): dets.add(det)
        rowsP.append(dict(epoch=ep, exp=e.exp, filt=e.filt, mjd_utc=e.mjd_mid, ra_best=ra[-1], dec_best=dec[-1], ra_min=ra.min(), ra_max=ra.max(), dec_min=dec.min(), dec_max=dec.max(), rateE_best=ma[0, -1] * of.RATE, rateN_best=md[0, -1] * of.RATE, delta_best=rho[0, -1],
                          best_covered=bool(cov[-1]), frac_family_covered=float(cov[:-1].mean()), detectors=",".join(str(d_) for d_ in sorted(dets))))
        if cov.any():
            c = pd.read_parquet("work/transients/cat/%s/%s_%s.parquet" % (e.prog, e.exp, e.filt)); cx, cy = tlib.tan_project(c.ra_psf.values, c.dec_psf.values, cfg["ra0"], cfg["dec0"])
            from scipy.spatial import cKDTree
            dd, jj = cKDTree(np.c_[x, y]).query(np.c_[cx, cy]); mk = np.where(dd < 1.0)[0]
            for j in mk: hits.append(dict(epoch=ep, exp=e.exp, filt=e.filt, det=int(c.det.values[j]), ra=c.ra_psf.values[j], dec=c.dec_psf.values[j], dist_to_family_arcsec=round(float(dd[j]), 3), flux=float(c.psf_flux.values[j]), flux_err=float(c.psf_flux_err.values[j]), image_flags=int(c.image_flags.values[j]), family_dchi2=float(dchi[fam[jj[j]]]) if jj[j] < len(fam) else 0.0))
    Pp = pd.DataFrame(rowsP); Pp.to_csv("%s/%s_pred_%s.csv" % (out, cid_out, ep), index=False); Hh = pd.DataFrame(hits); Hh.to_csv("%s/%s_pred_%s_catalog_rows.csv" % (out, cid_out, ep), index=False)
    ext = np.hypot((Pp.ra_max - Pp.ra_min).max() * 3600 * np.cos(np.radians(Pp.dec_best.mean())), (Pp.dec_max - Pp.dec_min).max() * 3600)
    P("prediction for %s (%s): best-fit position RA %.5f Dec %.5f, rate %.2f %.2f arcsec/h, distance %.2f au; extent of the Dchi2<=11.8 family %.0f arcsec; exposures whose footprint contains the best-fit position: %d of %d; exposures containing any family orbit: %d; catalogue rows within 1 arcsec of a family position: %d" % (
      ep, ee.start.iloc[0][:10], Pp.ra_best.mean(), Pp.dec_best.mean(), Pp.rateE_best.mean(), Pp.rateN_best.mean(), Pp.delta_best.mean(), ext, Pp.best_covered.sum(), len(Pp), (Pp.frac_family_covered > 0).sum(), len(Hh)))
    res["pred_" + ep] = dict(ra=float(Pp.ra_best.mean()), dec=float(Pp.dec_best.mean()), extent_arcsec=float(ext), n_exp_best_covered=int(Pp.best_covered.sum()), n_exp_any_family=int((Pp.frac_family_covered > 0).sum()), n_catalog_rows=len(Hh))
    if len(Hh): P(Hh.round(6).to_string(index=False))
# ---------------- 5a sb_ident from Roman at each detection epoch
for e in sorted(A.epoch.unique()):
    g_ = A[A.epoch == e]; k = g_.index[len(g_) // 2]; tu = Time(A.mjd_utc[k], format="mjd", scale="utc"); r_ = A.loc[k]; Rh, Vh = l2lib.roman_helio(exi.prog[r_.exp], r_.exp, r_.filt, tu)
    kn = l2lib.sb_ident(r_.ra, r_.dec, tu, 0.15, Rh, Vh, "%s/sbident_%s_%s_longarc_L2.json" % (out, cid, e))
    if kn is None: P("sb_ident %s: FAILED" % e); res["sbident_" + e] = "FAILED"; continue
    kn["sep"] = np.hypot((kn.ra - r_.ra) * np.cos(np.radians(r_.dec)), kn.dec - r_.dec) * 3600; kn = kn.sort_values("sep"); cr = (float(g_.ra.iloc[-1] - g_.ra.iloc[0]) * np.cos(np.radians(r_.dec)) * 3600 / ((g_.mjd_utc.iloc[-1] - g_.mjd_utc.iloc[0]) * 24), float(g_.dec.iloc[-1] - g_.dec.iloc[0]) * 3600 / ((g_.mjd_utc.iloc[-1] - g_.mjd_utc.iloc[0]) * 24))
    P("sb_ident from Roman, %s (%s UTC), +-0.15 deg around the candidate: %d known objects; nearest: %s; candidate rate %.2f %.2f arcsec/h" % (e, tu.isot, len(kn), "; ".join("%s at %.0f arcsec (V %.1f, rate %.1f %.1f)" % (q.name, q.sep, q.V, q.ra_rate, q.dec_rate) for q in kn.head(3).itertuples()) if len(kn) else "none", cr[0], cr[1]))
    res["sbident_" + e] = dict(n=len(kn), nearest=[(q.name, round(float(q.sep), 1)) for q in kn.head(3).itertuples()], n_within_60arcsec=int((kn.sep < 60).sum()))
# ---------------- 5b linkage with the short-arc census objects, using the longer arc
LK = []
for cr_ in census.itertuples():
    des = cr_.pdes
    try: o = of.load_mpc(des)
    except Exception as e_: LK.append(dict(desig=des, status="no astrometry: " + repr(e_)[:60])); continue
    if len(o["mjd"]) < 2: LK.append(dict(desig=des, status="fewer than 2 usable positions")); continue
    ep_ = of.Ephem(min(o["mjd"].min(), tobs.min()) - 3, max(o["mjd"].max(), tobs.max()) + 3); no = len(o["mjd"]); ks = np.unique(np.array([0, no // 2, no - 1])); oa = np.radians(o["ra"]); od = np.radians(o["dec"])
    ra, dec, _ = of.observe(ep_, rf, vf, t0, o["mjd"][ks], o["R"][ks]); dE = ((ra - oa[ks, None] + np.pi) % (2 * np.pi) - np.pi) * np.cos(od[ks, None]) * of.ASEC; dN = (dec - od[ks, None]) * of.ASEC; rms = np.sqrt((dE ** 2 + dN ** 2).mean(0)); jb = int(np.argmin(rms))
    # extent of the candidate's family at the object's epoch, for scale
    ext = float(np.hypot(np.ptp(np.degrees(ra[0])) * np.cos(od[ks[0]]), np.ptp(np.degrees(dec[0]))) * 3600)
    sig_o = 0.15
    def fun(pp):
        r, v = of.state_from_attr(pp, Rref, Vref); ra2, dec2, _ = of.observe(ep_, r, v, t0, o["mjd"], o["R"]); d1 = ((ra2[:, 0] - oa + np.pi) % (2 * np.pi) - np.pi) * np.cos(od) * of.ASEC; d2 = (dec2[:, 0] - od) * of.ASEC
        return np.concatenate([res_c(pp, ep_)[0], d1 / sig_o, d2 / sig_o])
    try:
        pj, sj, _ = lsq(fun, pf[fam[jb]], nfev=40); rj = fun(pj[None]); chi_c = float((rj[:2 * n] ** 2).sum()); rms_o = float(np.sqrt((rj[2 * n:] ** 2).mean()) * sig_o); ej = elem(pj[None], ep_)
        LK.append(dict(desig=des, status="OK", n_obs=no, first=o["t"].min().isot[:10], last=o["t"].max().isot[:10], family_extent_at_object_epoch_arcsec=round(ext), family_sampling_arcsec=round(ext / np.sqrt(len(fam))), family_min_rms_dist_arcsec=round(float(rms[jb]), 1), min_dist_in_sampling_units=round(float(rms[jb]) / (ext / np.sqrt(len(fam))), 1), joint_rms_object_arcsec=round(rms_o, 2),
                       joint_chi2_candidate=round(chi_c, 1), candidate_alone_chi2=round(float(chib), 1), joint_e=round(float(ej["e"][0]), 3), joint_a=round(float(ej["a"][0]), 1),
                       verdict=("excluded" if rms[jb] > 5 * ext / np.sqrt(len(fam)) else "excluded by the local joint fit only (family sampling too coarse for a global statement)") if (rms_o > 1.0 or chi_c - chib > 30) else ("consistent (linkage candidate)" if (rms_o < 0.4 and chi_c - chib < 13.8) else "undetermined")))
    except Exception as e_:
        LK.append(dict(desig=des, status="joint fit failed: " + repr(e_)[:60], n_obs=no, family_min_rms_dist_arcsec=round(float(rms[jb]), 1), verdict="excluded" if rms[jb] > 60 else "undetermined"))
if len(LK):
    LKd = pd.DataFrame(LK); LKd.to_csv("%s/%s_linkage_longarc.csv" % (out, cid_out), index=False); P("linkage with short-arc distant objects (JPL SBDB census within 6 deg, q>4.5 au, arc<500 d) using the %d-position, %.1f-day arc:" % (n, tobs.max() - tobs.min()))
    P(LKd.to_string(index=False)); res["linkage_longarc"] = LKd.verdict.value_counts().to_dict() if "verdict" in LKd else {}
json.dump(res, open("%s/%s_orbit.json" % (out, cid_out), "w"), indent=1); open("%s/%s_orbit.txt" % (out, cid_out), "w").write("\n".join(L) + "\n")
