"""Orbit fits for 2025 NZ546 with the NSC DR2 DECam positions (decam_refind.py), and the DECam prediction test.
Fits: rubin_only (14 MPC X05 positions), rubin+alert (+ Rubin diaSource 170631102050336863), rubin+decam, rubin+decam+alert.
Run from the repository root (needs ./work/mpc/2025_NZ546_obs.json and _orb.json from the MPC get-obs / get-orb APIs):
  PYTHONPATH=findings/code/2025-nz546:findings/code/2025-nm236 RTP_DATA=./data python3 findings/code/2025-nz546/fit_all.py
Writes ./work/fit_nz546.json (states, covariances, residuals) and ./work/residuals_all.csv."""
import sys, json, os, csv, numpy as np
import nbfit, loadobs
from astropy.time import Time
rub = loadobs.mpc_rows("2025 NZ546")
A = json.load(open('findings/code/2025-nz546/rubin_alert_170631102050336863.json'))[0]
al = [dict(t=Time(A['r:midpointMjdTai'], format='mjd', scale='tai').utc.isot, ra=A['r:ra'], dec=A['r:dec'], sra=max(np.hypot(A['r:raErr'] * 3600, .05), .1), sdec=max(np.hypot(A['r:decErr'] * 3600, .05), .1), stn='X05', src='Rubin alert 2026', band='z', mag=22.31)]
jd0 = 2461200.5
out = json.load(open('./work/fit_nz546.json')) if os.path.exists('./work/fit_nz546.json') else {}
def run(name, rows, x0):
    x, cov, dra, dde, chi2 = nbfit.fit(x0, jd0, nbfit.Obs(rows), verbose=False)
    x = np.asarray(x); cov = np.asarray(cov); el = nbfit.bary_elements(x, jd0)
    rng = np.random.default_rng(1); E = [nbfit.bary_elements(c, jd0) for c in rng.multivariate_normal(x, cov, 300)]
    sd = {k: float(np.std([e[k] for e in E])) for k in ("a", "e", "i", "q")}
    print(f"== {name}: N={len(rows)} chi2={chi2:.2f} dof={2*len(rows)-6}", {k: round(float(v), 5) for k, v in el.items()}, {k: round(v, 5) for k, v in sd.items()})
    out[name] = dict(state=x.tolist(), cov=cov.tolist(), jd0=jd0, el={k: float(v) for k, v in el.items()}, sd=sd, chi2=float(chi2), n=len(rows),
                     resid=[dict(t=r['t'], stn=r['stn'], src=r['src'], dra=float(a), ddec=float(b), sra=float(r['sra']), sdec=float(r['sdec'])) for r, a, b in zip(rows, dra, dde)])
    return x
x1 = run('rubin_only', rub, loadobs.mpc_state("2025 NZ546", jd0))
x2 = run('rubin+alert', rub + al, x1)
if os.path.exists('./work/decam_nsc.json'):
    dec = json.load(open('./work/decam_nsc.json'))
    for d in dec: d.update(sra=float(np.hypot(d['rmsra'], .05)), sdec=float(np.hypot(d['rmsdec'], .05)), stn='W84', src='DECam 2019 (NSC DR2)')
    run('rubin+decam', rub + dec, x2); run('rubin+decam+alert', rub + dec + al, x2)
    F = out['rubin+alert']; x = np.array(F['state']); cov = np.array(F['cov'])
    od = nbfit.Obs(dec); rng = np.random.default_rng(2); CC = np.vstack([x, rng.multivariate_normal(x, cov, 2000)])
    ra, de, _ = nbfit.predict(CC, jd0, od.jd_tdb, od.R); out['decam_prediction_test'] = []
    for j, r in enumerate(dec):
        dra_ = ((od.ra[j] - ra[:, j] + np.pi) % (2 * np.pi) - np.pi) * np.cos(od.dec[j]) / nbfit.ARC; dde_ = (od.dec[j] - de[:, j]) / nbfit.ARC
        cc = np.cov(np.vstack([dra_[1:], dde_[1:]])); v = np.array([dra_[0], dde_[0]]); D = float(np.sqrt(v @ np.linalg.inv(cc) @ v))
        print(f"   DECam {r['t'][:19]} vs Rubin2025+alert orbit (no DECam): obs-pred {dra_[0]:+.1f}\" {dde_[0]:+.1f}\"  Mahalanobis {D:.2f}")
        out['decam_prediction_test'].append(dict(t=r['t'], dra=float(dra_[0]), ddec=float(dde_[0]), mahal=D))
    with open('./work/residuals_all.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['obsTime_utc', 'stn', 'source', 'dRAcosDec_arcsec', 'dDec_arcsec', 'sigma_RA_arcsec', 'sigma_Dec_arcsec'])
        for r in out['rubin+decam+alert']['resid']: w.writerow([r['t'], r['stn'], r['src'], f"{r['dra']:+.3f}", f"{r['ddec']:+.3f}", f"{r['sra']:.3f}", f"{r['sdec']:.3f}"])
json.dump(out, open('./work/fit_nz546.json', 'w'))
