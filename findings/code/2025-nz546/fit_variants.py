import sys, json, numpy as np
sys.path.insert(0, '.')
import nbfit, loadobs
from astropy.time import Time
desig, packed = "2025 NZ546", "K25Ns6Z"
rub = loadobs.mpc_rows(desig); dec = loadobs.decam_rows(packed)
alerts = json.load(open(sys.argv[1]))  # list of dict(mjd_tai, ra, dec, raerr_deg, decerr_deg, band, mag, id)
al = []
for a in alerts:
    t = Time(a['mjd_tai'], format='mjd', scale='tai').utc.isot
    s = max(np.hypot(a['raerr'] * 3600, 0.05), 0.1)
    al.append(dict(t=t, ra=a['ra'], dec=a['dec'], sra=s, sdec=max(np.hypot(a['decerr'] * 3600, 0.05), 0.1), stn='X05', src='Rubin alert 2026', band=a['band'], mag=a['mag']))
jd0 = 2461200.5
F = json.load(open('./work/fit_K25Ns6Z.json'))
res = dict(F)
x0 = np.array(F['rubin+decam']['state'])
for name, rows in [("rubin+alert", rub + al), ("rubin+decam+alert", rub + dec + al)]:
    o = nbfit.Obs(rows)
    x, cov, dra, dde, chi2 = nbfit.fit(x0, jd0, o, verbose=False)
    el = nbfit.bary_elements(x, jd0)
    rng = np.random.default_rng(1); C = rng.multivariate_normal(x, cov, 300)
    E = [nbfit.bary_elements(c, jd0) for c in C]
    sd = {k: float(np.std([e[k] for e in E])) for k in ("a", "e", "i", "q", "node", "peri", "M")}
    print(f"== {name}: N={len(rows)} chi2={chi2:.1f} dof={2*len(rows)-6}")
    print("   el:", {k: round(float(v), 5) for k, v in el.items()}, "\n   sd:", {k: round(v, 5) for k, v in sd.items()})
    for r, a, b in zip(rows, dra, dde):
        if r["src"] != "MPC": print(f"   {r['t'][:19]} {r['stn']} {r['src']:16s} dRA*cos {a:+.3f} dDec {b:+.3f}")
    res[name] = dict(state=x.tolist(), cov=cov.tolist(), jd0=jd0, el={k: float(v) for k, v in el.items()}, sd=sd, chi2=chi2, n=len(rows),
                     resid=[dict(t=r['t'], stn=r['stn'], src=r['src'], dra=float(a), ddec=float(b)) for r, a, b in zip(rows, dra, dde)])
    if name == "rubin+alert":
        # predict the 2019 DECam positions from the DECam-free orbit
        od = nbfit.Obs(dec)
        rng = np.random.default_rng(2); CC = np.vstack([x, rng.multivariate_normal(x, cov, 300)])
        ra, de, _ = nbfit.predict(CC, jd0, od.jd_tdb, od.R)
        for j, r in enumerate(dec):
            dra_ = ((od.ra[j] - ra[:, j] + np.pi) % (2*np.pi) - np.pi) * np.cos(od.dec[j]) / nbfit.ARC
            dde_ = (od.dec[j] - de[:, j]) / nbfit.ARC
            cc = np.cov(np.vstack([dra_[1:], dde_[1:]])); v = np.array([dra_[0], dde_[0]])
            print(f"   DECam {r['t'][:19]} predicted by Rubin2025+alert2026 orbit: obs-pred {dra_[0]:+.1f}\" {dde_[0]:+.1f}\"; clone sd {dra_[1:].std():.1f}\" {dde_[1:].std():.1f}\"; Mahalanobis {np.sqrt(v@np.linalg.inv(cc)@v):.2f}")
json.dump(res, open('./work/fit_K25Ns6Z.json', 'w'), indent=1)
