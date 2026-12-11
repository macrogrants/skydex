"""Linkage test: is the moving candidate (CT1, one 13-minute Roman arc on 2026-12-08) a recovery of a known short-arc object?
Rules L1-L5 of work/transients/followup/CT1_recovery_tolerances.txt; library orbfit.py (N-body model described there).
For one designation (published astrometry cached by the fetch step in run_all.sh as followup/mpc/obs_<desig>.json):
 1 systematic ranging of the object's OWN astrometry: grid of topocentric distance rho (3-200 au, 2.5 per cent steps) and radial
   velocity (15 values over the bound range) at the mid-arc epoch; 4-parameter fit of the attributable at each grid point.
 2 the family (Dchi2_own <= 11.8, bound) is propagated to the candidate's time as seen from Roman: predicted region and rates.
 3 own-alone 6-parameter best fit; joint 6-parameter fit with the candidate's normal point; Dchi2, residuals, elements.
 4 guard: the same joint fit with the candidate's position displaced by 3 and 5 arcmin in 16 directions.
 5 brightness: reported magnitudes of the object vs the candidate, with the distance/phase change from the joint orbit.
usage: 32_linkage.py <field> <id> <epoch> "<designation>" [--guard] [--tag name] [--shift dE dN (arcsec; for tests)]
                     [--stn CODE] [--tmin MJD] [--tmax MJD]      use only part of the published astrometry (controls)
                     [--cand ra dec rateE rateN]                 replace the candidate's position/rate (time, Roman state and
                                                                 sigmas kept); used for the positive control with a known object
-> work/transients/followup/linkage_<id>_<desig>.json (+ _family.csv, _guard.csv), appended to by 33_linkage_summary.py"""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbfit as of, l2lib
from astropy.time import Time
from scipy.optimize import least_squares
field, cid, ep0, desig = sys.argv[1:5]; out = "work/transients/followup"; guard = "--guard" in sys.argv
shift = [float(sys.argv[sys.argv.index("--shift") + 1]), float(sys.argv[sys.argv.index("--shift") + 2])] if "--shift" in sys.argv else [0.0, 0.0]
tag = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else desig.replace(" ", "_"); L = []
opt = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
candov = [float(v) for v in sys.argv[sys.argv.index("--cand") + 1:sys.argv.index("--cand") + 5]] if "--cand" in sys.argv else None
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
SIG_POS = 0.05
# ---------------- candidate normal point (same fit as 28_ct1_family.py)
ex = pd.read_csv("work/transients/%s/exposures_labeled.csv" % field, dtype={"prog": str}).set_index("exp")
d = pd.read_csv("work/transients/%s/dossier_%s_rows.csv" % (field, cid)); s = d[(d.sep < 0.6) & (d.epoch == ep0)].sort_values("mjd")
th = (s.mjd.values - s.mjd.mean()) * 24; fit = {}
for nm, v, e in (("E", s.ra_psf.values * np.cos(np.radians(s.dec_psf.mean())) * 3600, np.hypot(s.ra_psf_err.values, 0.008)), ("N", s.dec_psf.values * 3600, np.hypot(s.dec_psf_err.values, 0.008))):
    w = 1 / e ** 2; A = np.c_[np.ones_like(th), th]; C = np.linalg.inv((A.T * w) @ A); p_ = C @ (A.T * w) @ v; fit[nm] = (p_[0], p_[1], C[1, 1] ** 0.5)
c_dec = fit["N"][0] / 3600 + shift[1] / 3600; c_ra = fit["E"][0] / 3600 / np.cos(np.radians(s.dec_psf.mean())) + shift[0] / 3600 / np.cos(np.radians(c_dec)); c_rate = np.array([fit["E"][1], fit["N"][1]]); c_sig = np.array([fit["E"][2], fit["N"][2]])
if candov is not None: c_ra, c_dec = candov[0], candov[1]; c_rate = np.array(candov[2:4])
tcu = Time(s.mjd.mean(), format="mjd", scale="utc"); tc = tcu.tdb.mjd; em = s.iloc[len(s) // 2]; _, te, rb, vb = l2lib.exp_meta(ex.prog[em.exp], em.exp, em.filt)
Rc = ((rb + vb * (tcu - te).to_value("s")) / of.AU)[None, :]; Vc = (vb * 86400 / of.AU)[None, :]
P("candidate %s: RA %.6f Dec %.6f at %s UTC (shift applied: %s arcsec); rate %.3f+-%.3f, %.3f+-%.3f arcsec/h; position sigma %.2f arcsec" % (cid, c_ra, c_dec, tcu.isot, shift, c_rate[0], c_sig[0], c_rate[1], c_sig[1], SIG_POS))
# ---------------- object's astrometry
o = of.load_mpc(desig); msel = np.ones(len(o["mjd"]), bool)
if opt("--stn"): msel &= o["stn"] == opt("--stn")
if opt("--tmin"): msel &= o["t"].utc.mjd >= float(opt("--tmin"))
if opt("--tmax"): msel &= o["t"].utc.mjd <= float(opt("--tmax"))
o = {k: (v[msel] if k != "skipped" else v) for k, v in o.items()}; n = len(o["mjd"]); t0 = float(np.round(o["mjd"].mean())); eph = of.Ephem(min(o["mjd"].min(), tc) - 2, max(o["mjd"].max(), tc) + 2)
Rref, Vref = of.earth_bary(Time([t0], format="mjd", scale="tdb")); Rref, Vref = Rref[0], Vref[0]
P("%s: %d published positions, %s to %s (%.1f d), stations %s; skipped %d %s" % (desig, n, o["t"].min().isot[:10], o["t"].max().isot[:10], o["mjd"].max() - o["mjd"].min(), dict(zip(*np.unique(o["stn"], return_counts=True))), len(o["skipped"]), sorted(set(o["skipped"]))))
ora = np.radians(o["ra"]); odec = np.radians(o["dec"]); cosd = np.cos(odec)
def res_own(p, sig):
    """p (N,6) -> residuals (N, 2n) in units of sig"""
    r, v = of.state_from_attr(p, Rref, Vref); ra, dec, _ = of.observe(eph, r, v, t0, o["mjd"], o["R"])
    dra = (ra - ora[:, None] + np.pi) % (2 * np.pi) - np.pi; return np.concatenate([dra * cosd[:, None], dec - odec[:, None]]).T * of.ASEC / sig
def res_cand(p, cra, cdec):
    r, v = of.state_from_attr(p, Rref, Vref); ra, dec, rho, ma, md, rd = of.observe(eph, r, v, t0, np.array([tc]), Rc, Vc)
    dE = ((ra[0] - np.radians(cra) + np.pi) % (2 * np.pi) - np.pi) * np.cos(np.radians(cdec)) * of.ASEC; dN = (dec[0] - np.radians(cdec)) * of.ASEC
    return np.stack([dE / SIG_POS, dN / SIG_POS, (ma[0] * of.RATE - c_rate[0]) / c_sig[0], (md[0] * of.RATE - c_rate[1]) / c_sig[1]], -1), rho[0]
# initial attributable: linear fit of the observed positions (as seen from the sites)
tt = o["mjd"] - t0; A = np.c_[np.ones(n), tt]; ca = np.linalg.lstsq(A, ora * np.cos(odec.mean()), rcond=None)[0]; cd = np.linalg.lstsq(A, odec, rcond=None)[0]
a0 = np.array([ca[0] / np.cos(odec.mean()), cd[0], ca[1], cd[1]])
# ---------------- 1 ranging grid
n_, e_, nn_ = of.basis(a0[0:1], a0[1:2]); n_, e_, nn_ = n_[0], e_[0], nn_[0]; H = np.array([1e-7, 1e-7, 1e-9, 1e-9]); SIG0 = 0.1
def ranging(rho, NR):
    """bound (rho, rho_dot) grid; 4-parameter Gauss-Newton fit of the attributable at every grid point. returns p (N,6), chi2 (sigma SIG0)"""
    w = Vref[None, :] + rho[:, None] * (a0[2] * e_ + a0[3] * nn_)[None, :]; rr = np.linalg.norm(Rref[None, :] + rho[:, None] * n_[None, :], axis=1); b = w @ n_; c = (w * w).sum(1) - 2 * of.GMTOT / rr; disc = b * b - c; G = []
    for i in np.where(disc > 0)[0]:
        lo, hi = -b[i] - np.sqrt(disc[i]), -b[i] + np.sqrt(disc[i])
        for f in (np.arange(NR) + 0.5) / NR: G.append((rho[i], lo + f * (hi - lo)))
    G = np.array(G); p = np.c_[np.tile(a0, (len(G), 1)), G]
    for it in range(7):
        r0_ = res_own(p, SIG0); J = np.stack([(res_own(p + np.eye(6)[k] * H[k], SIG0) - r0_) / H[k] for k in range(4)], -1)
        AA = np.einsum("nij,nik->njk", J, J); bb = np.einsum("nij,ni->nj", J, r0_); p[:, :4] += -np.linalg.solve(AA + 1e-12 * np.eye(4)[None] * np.trace(AA, axis1=1, axis2=2)[:, None, None], bb[..., None])[..., 0]
    return p, (res_own(p, SIG0) ** 2).sum(1)
# coarse pass (2.5 per cent steps in rho, 3-200 au), then a fine pass over the rho range where the coarse chi2 is within 200 of its minimum
pc, chic = ranging(np.exp(np.arange(np.log(3.0), np.log(200.0), 0.025)), 9); nco = len(pc); near = pc[chic - chic.min() < 200 * max(1.0, chic.min() / (2 * n))][:, 4]
rho_grid = np.linspace(near.min() / 1.03, near.max() * 1.03, 90); NR = 21; p, chi0 = ranging(rho_grid, NR); G = p[:, 4:6]; ibest = int(np.nanargmin(chi0))
# ---------------- 3a own-alone 6-parameter fit, sigma from its rms
def lsq(fun, p0):
    sc = np.array([1e-6, 1e-6, 1e-8, 1e-8, 0.01 * p0[4], 1e-5]); f = lambda q: fun((p0 + q * sc)[None, :]); s_ = least_squares(f, np.zeros(6), diff_step=1e-2, x_scale=1.0, max_nfev=60); return p0 + s_.x * sc, s_, sc
p_own, s_own, _ = lsq(lambda pp: res_own(pp, SIG0)[0], p[ibest]); chi_own0 = 2 * s_own.cost; dof = 2 * n - 6 if 2 * n > 6 else 1
rms_own = float(np.sqrt((res_own(p_own[None], 1.0)[0] ** 2).mean())); SIG = max(0.03, SIG0 * np.sqrt(min(chi_own0, chi0[ibest]) / dof)); scale2 = (SIG0 / SIG) ** 2
chi_grid = chi0 * scale2; chi_own = min(chi_own0, chi0[ibest]) * scale2
p = np.vstack([p, p_own[None, :]]); chi_grid = np.r_[chi_grid, chi_own0 * scale2]; G = p[:, 4:6]      # the own-alone best fit is always a member of the family (long arcs: family smaller than the grid step)
st, _v = of.state_from_attr(p_own[None], Rref, Vref); el_own = of.elements_helio(eph, st, _v, t0)
P("own-arc fit: rms %.3f arcsec (per coordinate), adopted sigma %.3f arcsec, chi2 %.1f for %d values; best-fit rho %.2f au at MJD %.0f TDB; nominal own-alone a %.1f e %.2f i %.1f (poorly constrained for a short arc)" % (rms_own, SIG, chi_own, 2 * n, p_own[4], t0, el_own["a"][0], el_own["e"][0], el_own["inc"][0]))
ra_o, dec_o, rho_o, ma_o, md_o, _ = of.observe(eph, st, _v, t0, np.array([tc]), Rc, Vc); own_pred = dict(ra=float(np.degrees(ra_o[0, 0])), dec=float(np.degrees(dec_o[0, 0])), rateE=float(ma_o[0, 0] * of.RATE), rateN=float(md_o[0, 0] * of.RATE), delta=float(rho_o[0, 0]))
P("own-alone best-fit orbit seen from Roman at the candidate's time: RA %.6f Dec %.6f, rate %.4f %.4f arcsec/h, distance %.3f au" % (own_pred["ra"], own_pred["dec"], own_pred["rateE"], own_pred["rateN"], own_pred["delta"]))
# ---------------- 2 family at the candidate's time
fam = np.where(chi_grid - chi_own <= 11.83)[0]
rc_, rho_c = res_cand(p[fam], c_ra, c_dec); r_, v_ = of.state_from_attr(p[fam], Rref, Vref); ra_f, dec_f, rho_f, ma_f, md_f, _ = of.observe(eph, r_, v_, t0, np.array([tc]), Rc, Vc)
F = pd.DataFrame(dict(rho_ref=p[fam, 4], rhodot_ref=p[fam, 5], dchi2_own=chi_grid[fam] - chi_own, ra=np.degrees(ra_f[0]), dec=np.degrees(dec_f[0]), rateE=ma_f[0] * of.RATE, rateN=md_f[0] * of.RATE, delta_at_cand=rho_f[0]))
F["dE"] = (F.ra - c_ra) * np.cos(np.radians(c_dec)) * 3600; F["dN"] = (F.dec - c_dec) * 3600; F["sep"] = np.hypot(F.dE, F.dN); F["chi2_cand"] = (rc_ ** 2).sum(1); F.to_csv("%s/linkage_%s_%s_family.csv" % (out, cid, tag), index=False)
P("ranging: coarse grid %d bound points (rho 3-200 au); fine grid rho %.2f..%.2f au x %d radial velocities = %d bound points, %d within Dchi2_own<=11.8: rho at mid-arc %.2f..%.2f au" % (nco, rho_grid.min(), rho_grid.max(), NR, len(G), len(fam), F.rho_ref.min(), F.rho_ref.max()))
P("family at the candidate's time from Roman: RA %.3f..%.3f Dec %.3f..%.3f; rate E %.2f..%.2f N %.2f..%.2f arcsec/h; distance %.1f..%.1f au" % (F.ra.min(), F.ra.max(), F.dec.min(), F.dec.max(), F.rateE.min(), F.rateE.max(), F.rateN.min(), F.rateN.max(), F.delta_at_cand.min(), F.delta_at_cand.max()))
j = F.sep.idxmin(); P("closest family grid sample to the candidate: %.0f arcsec (rho_ref %.1f au; its rate %.2f, %.2f vs candidate %.2f, %.2f)" % (F.sep[j], F.rho_ref[j], F.rateE[j], F.rateN[j], c_rate[0], c_rate[1]))
# ---------------- 3b joint fit: multi-start from the object's own family AND from the candidate's own orbit family
# (28_ct1_family.py: all bound orbits through the candidate's position with its rate within 3 sigma), propagated back to the
# object's observation times. The second set makes the "smallest achievable residual" a global statement on that grid.
USE_CS = candov is None; FC = np.load("%s/family_%s.npz" % (out, cid)); gsel = np.where(FC["delta"] >= 8.0)[0][::2]; ksub = np.array([0, n // 2, n - 1])
def cand_side(cra, cdec, nbest=3):
    """for every orbit of the candidate's family: rms distance (arcsec) to the object's first/middle/last published position"""
    Dl = FC["delta"][gsel]; r, v = l2lib.state_from_obs(cra, cdec, FC["mE"][gsel], FC["mN"][gsel], Dl, FC["rdot"][gsel], Rc[0], Vc[0]); lt = Dl / of.CL; r = r + v * lt[:, None]     # emission time -> tc (linear, error < 1e-7 au)
    ra, dec, _ = of.observe(eph, r, v, tc, o["mjd"][ksub], o["R"][ksub]); dE = ((ra - ora[ksub, None] + np.pi) % (2 * np.pi) - np.pi) * cosd[ksub, None] * of.ASEC; dN = (dec - odec[ksub, None]) * of.ASEC
    rms = np.sqrt((dE ** 2 + dN ** 2).mean(0)); kb = np.argsort(rms)[:nbest]; Rk, Vk = of.propagate(eph, r[kb], v[kb], tc, [t0])
    return float(rms.min()), float(Dl[np.argmin(rms)]), [of.attr_from_state(Rk[0, i], Vk[0, i], Rref, Vref) for i in range(len(kb))]
def joint(cra, cdec, nstart=4):
    rcs, _ = res_cand(p[fam], cra, cdec); tot = chi_grid[fam] + (rcs ** 2).sum(1); sep = np.hypot(*(rcs[:, :2].T)); starts = [p[fam[k]] for k in dict.fromkeys(list(np.argsort(tot)[:nstart]) + list(np.argsort(sep)[:2]))]; best = None
    cs_rms, cs_delta, cs_starts = cand_side(cra, cdec) if USE_CS else (np.nan, np.nan, []); starts += cs_starts
    def fun(pp):
        r_, v_ = of.state_from_attr(pp, Rref, Vref); ke = (v_[0] @ v_[0]) * np.linalg.norm(r_[0]) / (2 * of.GMTOT)      # >1: unbound (barycentric); soft penalty keeps the fit on bound orbits
        return np.concatenate([res_own(pp, SIG)[0], res_cand(pp, cra, cdec)[0][0], [100 * max(0.0, ke - 0.98)]])
    for ps_ in starts:
        try: pj, sj, sc = lsq(fun, ps_)
        except Exception as e_: continue
        if best is None or sj.cost < best[1].cost: best = (pj, sj, sc)
    return best + (cs_rms, cs_delta)
def describe(best, cra, cdec):
    pj, sj, sc, cs_rms, cs_delta = best; ro = res_own(pj[None], SIG)[0]; rcd, rho_c = res_cand(pj[None], cra, cdec); rcd = rcd[0]; r1, v1 = of.state_from_attr(pj[None], Rref, Vref); el = of.elements_helio(eph, r1, v1, t0)
    return dict(cand_family_min_rms_arcsec=cs_rms, cand_family_delta_at_min=cs_delta, chi2_own_joint=float((ro ** 2).sum()), chi2_cand=float((rcd ** 2).sum()), dchi2=float((ro ** 2).sum() + (rcd ** 2).sum() - chi_own), rms_own_joint=float(np.sqrt((ro ** 2).mean()) * SIG),
                cand_dE=float(rcd[0] * SIG_POS), cand_dN=float(rcd[1] * SIG_POS), cand_drateE=float(rcd[2] * c_sig[0]), cand_drateN=float(rcd[3] * c_sig[1]), delta_at_cand=float(rho_c[0]),
                a=float(el["a"][0]), e=float(el["e"][0]), inc=float(el["inc"][0]), q=float(el["q"][0]), r_helio_ref=float(el["r"][0]), bound=bool(el["e"][0] < 1 and el["a"][0] > 0))
best = joint(c_ra, c_dec); D = describe(best, c_ra, c_dec)
verdict = "consistent (linkage candidate)" if D["dchi2"] <= 13.8 and D["bound"] else ("excluded" if D["dchi2"] >= 30 else "undetermined")
P("joint fit: chi2 own %.1f (alone %.1f), candidate terms %.1f, Dchi2 = %.1f; rms own %.3f (alone %.3f) arcsec; candidate residuals: position %.2f, %.2f arcsec, rate %.3f, %.3f arcsec/h" % (D["chi2_own_joint"], chi_own, D["chi2_cand"], D["dchi2"], D["rms_own_joint"], rms_own, D["cand_dE"], D["cand_dN"], D["cand_drateE"], D["cand_drateN"]))
P("candidate-side test: over all bound orbits through the candidate (Delta 8-100 au, rate within 3 sigma, grid) the smallest rms distance to the object's first/middle/last published positions is %.1f arcsec (at Delta %.1f au)" % (D["cand_family_min_rms_arcsec"], D["cand_family_delta_at_min"]))
P("joint orbit: a %.2f au, e %.3f, i %.2f deg, q %.2f au; distance from Roman at the candidate's time %.2f au; bound %s" % (D["a"], D["e"], D["inc"], D["q"], D["delta_at_cand"], D["bound"]))
P("VERDICT (rule L4) for %s vs %s: %s" % (cid, desig, verdict))
res = dict(desig=desig, cand=cid, shift=shift, own_pred=own_pred, cand_ra=c_ra, cand_dec=c_dec, cand_rate=list(map(float, c_rate)), fam_ra=[float(F.ra.min()), float(F.ra.max())], fam_dec=[float(F.dec.min()), float(F.dec.max())], fam_rateE=[float(F.rateE.min()), float(F.rateE.max())], fam_rateN=[float(F.rateN.min()), float(F.rateN.max())], fam_rho=[float(F.rho_ref.min()), float(F.rho_ref.max())], fam_delta_cand=[float(F.delta_at_cand.min()), float(F.delta_at_cand.max())], n_obs=n, arc_d=float(o["mjd"].max() - o["mjd"].min()), rms_own=rms_own, sigma=SIG, chi2_own_alone=float(chi_own), family_n=len(fam), family_min_sep=float(F.sep.min()), verdict=verdict, **D)
if verdict.startswith("consistent"):
    # uncertainties from the joint-fit Jacobian; elements by sampling
    pj, sj, sc = best[:3]; cov = np.linalg.inv(sj.jac.T @ sj.jac); rng = np.random.default_rng(1); q = rng.multivariate_normal(np.zeros(6), cov, 4000); ps = pj[None, :] + q * sc[None, :]
    r1, v1 = of.state_from_attr(ps, Rref, Vref); el = of.elements_helio(eph, r1, v1, t0); g = el["e"] < 1
    for k in ("a", "e", "inc", "q", "Q", "node", "argp", "r"): res[k + "_sig"] = float(np.std(el[k][g])); res[k + "_fit"] = float(of.elements_helio(eph, *of.state_from_attr(pj[None], Rref, Vref), t0)[k][0])
    res["frac_bound_samples"] = float(g.mean()); res["p_joint"] = list(map(float, pj)); res["t0_tdb_mjd"] = t0; res["Rref"] = list(map(float, Rref)); res["Vref"] = list(map(float, Vref)); res["cov_scaled"] = cov.tolist(); res["scale"] = sc.tolist()
    P("joint-orbit elements (heliocentric osculating at MJD %.0f TDB, ecliptic J2000) with 1-sigma from the fit covariance: a %.2f+-%.2f au, e %.3f+-%.3f, i %.3f+-%.3f deg, q %.2f+-%.2f au, node %.2f+-%.2f, arg. peri %.1f+-%.1f deg, heliocentric distance %.2f+-%.2f au" % (
      t0, res["a_fit"], res["a_sig"], res["e_fit"], res["e_sig"], res["inc_fit"], res["inc_sig"], res["q_fit"], res["q_sig"], res["node_fit"], res["node_sig"], res["argp_fit"], res["argp_sig"], res["r_fit"], res["r_sig"]))
# ---------------- 5 brightness
mg = pd.DataFrame(dict(mag=o["mag"], band=o["band"])).dropna(); res["mags"] = {b: [round(float(g_.mag.median()), 2), int(len(g_))] for b, g_ in mg.groupby("band")}
pb = best[0] if verdict.startswith("consistent") else p_own; r1, v1 = of.state_from_attr(pb[None], Rref, Vref); el0 = of.elements_helio(eph, r1, v1, t0); Rn, Vn = of.propagate(eph, r1, v1, t0, [tc]); el1 = of.elements_helio(eph, Rn[0], Vn[0], tc)
dl1 = float(np.linalg.norm(Rn[0, 0] - Rc[0])); dmag = 5 * np.log10(el1["r"][0] * dl1 / (el0["r"][0] * pb[4])); res["dmag_geometry"] = float(dmag); res["r_helio_cand_time"] = float(el1["r"][0]); res["delta_cand_time"] = dl1
P("brightness (%s orbit): published magnitudes (median, n) per band %s at r_helio %.2f, Delta %.2f au; at the candidate's time r_helio %.2f, Delta %.2f au -> %+.2f mag from distance alone (phase effect not included)" % ("joint" if verdict.startswith("consistent") else "own-alone", res["mags"], el0["r"][0], pb[4], el1["r"][0], dl1, dmag))
# ---------------- 4 guard
if guard:
    rng = np.random.default_rng(7); rows = []; ang0 = rng.uniform(0, 360)
    for rad in (180.0, 300.0):
        for k in range(8):
            ang = np.radians(ang0 + 45 * k + (22.5 if rad > 200 else 0)); dE, dN = rad * np.sin(ang), rad * np.cos(ang); cdec = c_dec + dN / 3600; cra = c_ra + dE / 3600 / np.cos(np.radians(cdec))
            bg = joint(cra, cdec, nstart=3); Dg = describe(bg, cra, cdec); rows.append(dict(shift_arcsec=rad, pa_deg=round(np.degrees(ang) % 360, 1), cand_family_min_rms_arcsec=Dg["cand_family_min_rms_arcsec"], dchi2=Dg["dchi2"], chi2_cand=Dg["chi2_cand"], rms_own_joint=Dg["rms_own_joint"], cand_dpos=np.hypot(Dg["cand_dE"], Dg["cand_dN"]), cand_drate=np.hypot(Dg["cand_drateE"], Dg["cand_drateN"]), e=Dg["e"], a=Dg["a"]))
    Gd = pd.DataFrame(rows); Gd.to_csv("%s/linkage_%s_%s_guard.csv" % (out, cid, tag), index=False); res["guard_n"] = len(Gd); res["guard_n_dchi2_ge30"] = int((Gd.dchi2 >= 30).sum()); res["guard_n_dchi2_le13.8"] = int((Gd.dchi2 <= 13.8).sum()); res["guard_min_dchi2"] = float(Gd.dchi2.min()); res["guard_median_dchi2"] = float(Gd.dchi2.median())
    P("guard (candidate displaced by 3 and 5 arcmin, 16 trials): Dchi2 min %.1f median %.1f max %.1f; %d of %d have Dchi2>=30; %d would pass as consistent" % (Gd.dchi2.min(), Gd.dchi2.median(), Gd.dchi2.max(), res["guard_n_dchi2_ge30"], len(Gd), res["guard_n_dchi2_le13.8"]))
    P(Gd.round(3).to_string(index=False))
json.dump(res, open("%s/linkage_%s_%s.json" % (out, cid, tag), "w"), indent=1); open("%s/linkage_%s_%s.txt" % (out, cid, tag), "w").write("\n".join(L) + "\n")
