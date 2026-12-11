"""ZZ Ceti candidate RLMCV 09-011245: (1) is the Gaia parallax credible in this crowded field?  Counts of Gaia DR3 sources of
similar brightness within 6 arcmin by parallax significance (negative parallaxes measure the spurious rate).
(2) independent proper-motion test: Roman (2026.91) minus Gaia (2016.0) position of the star relative to its neighbours.
usage (project root): python code/lmcvar/21_zz_astrometry.py"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import io, time, json, requests, numpy as np, pandas as pd
W = "work/lmcvar/zz"; RA, DEC = 80.213913, -69.197687; SID = 4658274112845803520
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"; H = {"User-Agent": "python-catalog-client"}
def tap(q, tag):
    r = requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=H, timeout=300)
    t = pd.read_csv(io.StringIO(r.text)) if r.status_code == 200 else pd.DataFrame()
    open(f"{W}/query_log.csv", "a").write("%s,%s,%s,%d,%d\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), tag, "gea.esac.esa.int", r.status_code, len(t)))
    if r.status_code != 200: print(tag, "FAILED", r.text[:300])
    return t
out = {}
fn = f"{W}/gaia_cone6_g18_20.csv"
if not os.path.exists(fn) or os.path.getsize(fn) < 100:
    q = ("SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,ruwe,astrometric_excess_noise,astrometric_excess_noise_sig,astrometric_params_solved,"
         "phot_g_mean_mag,phot_bp_n_obs,bp_rp,pseudocolour,pseudocolour_error,nu_eff_used_in_astrometry,ipd_frac_odd_win,ipd_frac_multi_peak,visibility_periods_used "
         "FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.5f,%.5f,0.1)) AND phot_g_mean_mag BETWEEN 18.0 AND 20.0 AND parallax IS NOT NULL" % (RA, DEC))
    g = tap(q, "gaia_cone6_g18_20"); g.to_csv(fn, index=False)
g = pd.read_csv(fn); print("Gaia DR3 sources with parallax, G 18-20, within 6 arcmin:", len(g))
g["poe"] = g.parallax / g.parallax_error
me = g[g.source_id == SID].iloc[0]
m = (g.phot_g_mean_mag > 18.5) & (g.phot_g_mean_mag < 19.5)
tab = []
for lab, sel in [("G 18-20", np.ones(len(g), bool)), ("G 18.5-19.5", m), ("G 18.5-19.5, no BP (bp_n_obs=0)", m & (g.phot_bp_n_obs == 0)),
                 ("G 18.5-19.5, ruwe<1.4", m & (g.ruwe < 1.4)), ("G 18.5-19.5, ruwe<1.4, excess-noise sig 2-6", m & (g.ruwe < 1.4) & (g.astrometric_excess_noise_sig > 2) & (g.astrometric_excess_noise_sig < 6))]:
    s = g[sel]
    tab.append(dict(sample=lab, n=len(s), poe_gt5=int((s.poe > 5).sum()), poe_lt_m5=int((s.poe < -5).sum()), poe_gt10=int((s.poe > 10).sum()), poe_lt_m10=int((s.poe < -10).sum()),
                    poe_gt13=int((s.poe > 13).sum()), poe_lt_m13=int((s.poe < -13).sum()), plx_gt3=int(((s.parallax > 3) & (s.poe > 5)).sum()), plx_lt_m3=int(((s.parallax < -3) & (s.poe < -5)).sum())))
tab = pd.DataFrame(tab); print(tab.to_string(index=False)); tab.to_csv(f"{W}/gaia_parallax_significance_counts.csv", index=False)
# LMC proper-motion distribution near the star (5 arcmin, G 18-20, ruwe < 1.4)
d = np.hypot((g.ra - RA) * np.cos(np.radians(DEC)), g.dec - DEC) * 60
loc = g[(d < 5) & (g.ruwe < 1.4) & (g.source_id != SID)]
mu = np.array([np.median(loc.pmra), np.median(loc.pmdec)]); sd = np.array([1.4826 * np.median(np.abs(loc.pmra - mu[0])), 1.4826 * np.median(np.abs(loc.pmdec - mu[1]))])
dp = np.array([me.pmra - mu[0], me.pmdec - mu[1]]); e = np.hypot([me.pmra_error, me.pmdec_error], sd)
print("local Gaia PM (n=%d): median (%.2f, %.2f), robust scatter (%.2f, %.2f) mas/yr; star (%.2f, %.2f) +- (%.2f, %.2f); difference %.2f mas/yr = %.1f sigma (errors incl. local scatter)" % (
    len(loc), mu[0], mu[1], sd[0], sd[1], me.pmra, me.pmdec, me.pmra_error, me.pmdec_error, np.hypot(*dp), np.sqrt(((dp / e) ** 2).sum())))
dpm = np.hypot(loc.pmra - mu[0], loc.pmdec - mu[1])
print("fraction of local stars with PM more than %.1f mas/yr from the local median: %d of %d" % (np.hypot(*dp), (dpm > np.hypot(*dp)).sum(), len(loc)))
big = g[(np.hypot(g.pmra - mu[0], g.pmdec - mu[1]) > np.hypot(*dp)) & m]; print("same within 6 arcmin, G 18.5-19.5: %d of %d; of these with parallax/error > 5: %d" % (len(big), m.sum(), (big.poe > 5).sum()))
out.update(n6=len(g), local_pm=mu.tolist(), local_pm_sd=sd.tolist(), star_pm=[me.pmra, me.pmdec], dpm=float(np.hypot(*dp)), vtan_kms=float(4.74047 * np.hypot(me.pmra, me.pmdec) / me.parallax))
print("tangential velocity at 1/parallax: %.1f km/s (heliocentric, no solar-motion correction)" % out["vtan_kms"])
# (2) Roman minus Gaia positions
s = pd.read_parquet("work/lmcvar/s1/wfi09_d1_stars.parquet", columns=["sid", "ra", "dec", "mag", "nn", "x", "y"])
gl = g[d < 2.0].copy()
fn2 = f"{W}/gaia_cone2_all.csv"
if not os.path.exists(fn2):
    tap("SELECT source_id,ra,dec,ra_error,dec_error,parallax,pmra,pmra_error,pmdec,pmdec_error,ruwe,phot_g_mean_mag,astrometric_params_solved FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.5f,%.5f,%.5f))" % (RA, DEC, 2 / 60), "gaia_cone2_all").to_csv(fn2, index=False)
gl = pd.read_csv(fn2); cd = np.cos(np.radians(DEC))
from scipy.spatial import cKDTree
tr = cKDTree(np.c_[(s.ra - RA) * cd * 3600, (s.dec - DEC) * 3600])
dd, ii = tr.query(np.c_[(gl.ra - RA) * cd * 3600, (gl.dec - DEC) * 3600], k=2)
ok = (dd[:, 0] < 0.3) & (dd[:, 1] > 0.6)
gl = gl[ok].assign(sid=s.sid.values[ii[ok, 0]], rra=s.ra.values[ii[ok, 0]], rdec=s.dec.values[ii[ok, 0]], rmag=s.mag.values[ii[ok, 0]])
gl["dx"] = (gl.rra - gl.ra) * cd * 3.6e6; gl["dy"] = (gl.rdec - gl.dec) * 3.6e6          # mas, Roman (2026.91) minus Gaia (2016.0)
T = 2026.91 - 2016.0
tgt = gl[gl.source_id == SID].iloc[0]
cmp_ = gl[(gl.source_id != SID) & gl.pmra.notna() & (gl.ruwe < 1.4) & (gl.phot_g_mean_mag < 19.5)]
med = np.array([np.median(cmp_.dx), np.median(cmp_.dy)]); sc = np.array([1.4826 * np.median(np.abs(cmp_.dx - med[0])), 1.4826 * np.median(np.abs(cmp_.dy - med[1]))])
# residual of comparison stars after removing their own Gaia PM (tests the method)
rx = cmp_.dx - cmp_.pmra * T; ry = cmp_.dy - cmp_.pmdec * T; m0 = np.array([np.median(rx), np.median(ry)]); s0 = np.array([1.4826 * np.median(np.abs(rx - m0[0])), 1.4826 * np.median(np.abs(ry - m0[1]))])
print("Roman-minus-Gaia offsets within 2 arcmin, %d comparison stars (G<19.5, ruwe<1.4, isolated in Roman): median (%.1f, %.1f) mas, scatter (%.1f, %.1f) mas" % (len(cmp_), med[0], med[1], sc[0], sc[1]))
print("  after removing each star's Gaia PM x %.2f yr: median (%.1f, %.1f), scatter (%.1f, %.1f) mas  [frame zero point]" % (T, m0[0], m0[1], s0[0], s0[1]))
obs = np.array([tgt.dx, tgt.dy]); pm_roman = (obs - m0) / T; epm = s0 / T
print("target: Roman-minus-Gaia (%.1f, %.1f) mas; minus frame zero point -> (%.1f, %.1f) mas in %.2f yr = PM (%.2f, %.2f) +- (%.2f, %.2f) mas/yr [error = comparison-star scatter]" % (obs[0], obs[1], *(obs - m0), T, pm_roman[0], pm_roman[1], epm[0], epm[1]))
print("Gaia DR3 PM of the target: (%.2f, %.2f) +- (%.2f, %.2f); LMC-like local median (%.2f, %.2f)" % (me.pmra, me.pmdec, me.pmra_error, me.pmdec_error, mu[0], mu[1]))
# how unusual is the target's shift among comparison stars (relative to frame)?
sh = np.hypot(cmp_.dx - med[0], cmp_.dy - med[1]); tsh = np.hypot(*(obs - med))
print("target shift relative to the median comparison offset: %.1f mas; comparison stars with a larger shift: %d of %d" % (tsh, (sh > tsh).sum(), len(cmp_)))
out.update(T=T, n_cmp=len(cmp_), zero=m0.tolist(), zero_sc=s0.tolist(), target_offset=obs.tolist(), pm_roman=pm_roman.tolist(), pm_roman_err=epm.tolist(), shift_rel=float(tsh), n_cmp_larger=int((sh > tsh).sum()))
gl.to_csv(f"{W}/roman_minus_gaia_2arcmin.csv", index=False)
json.dump(out, open(f"{W}/astrometry.json", "w"), indent=1)
