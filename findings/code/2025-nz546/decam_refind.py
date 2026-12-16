"""Re-find the 2019 DECam detections of 2025 NZ546 in the NOIRLab Source Catalog DR2 (independent of the original search).
1. Fit Rubin 2025 (MPC) + the 2026 Rubin alert only (no DECam) and propagate the covariance to the two DECam exposures.
2. Query NSC DR2 measurements in both exposures along the prediction ellipse (Data Lab TAP).
3. Keep sources seen on <= 2 nights in NSC (transients), 21.3 < mag < 23.8, and test every night-1 x night-2 pair
   against the joint 4-D clone distribution (the along-track offsets on the two nights are tightly correlated).
Run from the repository root:  PYTHONPATH=findings/code/2025-nz546:findings/code/2025-nm236 RTP_DATA=./data python3 findings/code/2025-nz546/decam_refind.py
Writes ./work/decam_nsc.json (the matched pair, ready for fit_all.py) and prints the ranked pairs."""
import os, io, csv, json, time, numpy as np, requests
import nbfit
from astropy.time import Time
os.makedirs('./work', exist_ok=True)
TAP = 'https://datalab.noirlab.edu/tap/sync'
def tap(q):
    for _ in range(6):
        try: r = requests.get(TAP, params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=300)
        except requests.RequestException: time.sleep(20); continue
        if 'QUERY_STATUS" value="ERROR"' not in r.text: return list(csv.DictReader(io.StringIO(r.text)))
        time.sleep(20)
    raise RuntimeError('Data Lab TAP query failed')
F = json.load(open('./work/fit_nz546.json'))['rubin+alert']
x = np.array(F['state']); cov = np.array(F['cov']); jd0 = F['jd0']
# exposures (nsc_dr2.exposure): DATE-OBS is shutter open; 90 s exposures -> mid-exposure = DATE-OBS + 45 s
EXP = {'c4d_190607_080245_ooi_g_v1': '2019-06-07T08:02:45.867', 'c4d_190808_004522_ooi_i_v1': '2019-08-08T00:45:22.506'}
mid = {e: (Time(t, scale='utc') + 45 / 86400).isot for e, t in EXP.items()}
o = nbfit.Obs([dict(t=mid[e], ra=0, dec=0, sra=1, sdec=1, stn='W84', src='x') for e in EXP])
rng = np.random.default_rng(3); CC = np.vstack([x, rng.multivariate_normal(x, cov, 4000)])
ra, de, _ = nbfit.predict(CC, jd0, o.jd_tdb, o.R)
off = [np.stack([((ra[1:, j] - ra[0, j] + np.pi) % (2 * np.pi) - np.pi) * np.cos(de[0, j]) / nbfit.ARC, (de[1:, j] - de[0, j]) / nbfit.ARC], 1) for j in range(2)]
cands = []
for j, e in enumerate(EXP):
    C2 = np.cov(off[j].T); Ci = np.linalg.inv(C2)
    r0, d0 = np.degrees(ra[0, j]), np.degrees(de[0, j])
    print(f'{e}: predicted {r0:.5f} {d0:.5f}, 1-sigma ellipse {np.sqrt(np.linalg.eigvalsh(C2)[::-1])} arcsec')
    M = tap(f"SELECT measid, objectid, exposure, mjd, ra, raerr, dec, decerr, mag_auto, magerr_auto, fwhm, class_star, flags FROM nsc_dr2.meas WHERE exposure='{e}' AND ra BETWEEN {r0-0.45} AND {r0+0.45} AND dec BETWEEN {d0-0.18} AND {d0+0.18}")
    L = []
    for m in M:
        v = np.array([(np.radians(float(m['ra'])) - ra[0, j]) * np.cos(de[0, j]) / nbfit.ARC, (np.radians(float(m['dec'])) - de[0, j]) / nbfit.ARC])
        if np.sqrt(v @ Ci @ v) < 4 and 21.3 < float(m['mag_auto']) < 23.8: L.append(dict(m, v=v.tolist(), t=mid[e]))
    cands.append(L); print(f'   {len(M)} NSC measurements in the box, {len(L)} within 4 sigma and 21.3-23.8 mag')
ids = sorted({c['objectid'] for L in cands for c in L})
ndet = {r['id']: int(r['ndet']) for r in tap("SELECT id, ndet FROM nsc_dr2.object WHERE id IN (%s)" % ','.join("'%s'" % i for i in ids))}
X = np.hstack(off); mu = X.mean(0); Si = np.linalg.pinv(np.cov(X.T))
pairs = sorted(((float(np.sqrt((np.array(a['v'] + b['v']) - mu) @ Si @ (np.array(a['v'] + b['v']) - mu))), a, b) for a in cands[0] for b in cands[1]), key=lambda p: p[0])
print(f'{len(pairs)} pairs tested; best ten (D4 = 4-D Mahalanobis distance):')
for d, a, b in pairs[:10]:
    print(f"  D4={d:6.2f}  {a['measid']} mag {float(a['mag_auto']):.2f} ndet {ndet[a['objectid']]} | {b['measid']} mag {float(b['mag_auto']):.2f} ndet {ndet[b['objectid']]}")
best = [p for p in pairs if ndet[p[1]['objectid']] <= 2 and ndet[p[2]['objectid']] <= 2][0]
out = [dict(t=c['t'], ra=float(c['ra']), dec=float(c['dec']), rmsra=float(c['raerr']), rmsdec=float(c['decerr']), band=c['exposure'].split('_')[4], mag=round(float(c['mag_auto']), 2), rmsmag=round(float(c['magerr_auto']), 2), exp=c['exposure'], measid=c['measid'], nsc_ndet=ndet[c['objectid']]) for c in best[1:]]
json.dump(out, open('./work/decam_nsc.json', 'w'), indent=1)
print('selected pair D4 = %.2f; next best D4 = %.2f' % (best[0], [p[0] for p in pairs if p is not best][0]))
