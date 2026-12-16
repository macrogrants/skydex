"""Select DECam detections of 2025 NM236 (extracted, S/N >= 5, within 4 sigma of the prediction) and write
fit rows (extra_rows.json) and a table. Position uncertainty per coordinate: sqrt((0.6*FWHM/SNR)^2 + sol_err^2 + 0.03^2) arcsec.
Usage: select_decam.py ls/measure.json ls/static_check.json out_rows.json out.csv"""
import sys, json, csv, numpy as np
from astropy.time import Time
M = json.load(open(sys.argv[1])); SC = {s['name']: s for s in json.load(open(sys.argv[2]))}
rows = []; tab = []
for m in M:
    c = (m.get('cands') or [None])[0]
    if not c or c['snr'] < 5 or c['mahal'] >= 4: continue
    fwhm = m['fwhm_pix'] * 0.262
    sig = float(np.sqrt((0.6 * fwhm / c['snr']) ** 2 + m['sol_err'] ** 2 + 0.03 ** 2))
    t = Time(m['mjd_mid'], format='mjd', scale='utc').isot + 'Z'
    nb = [x for x in SC.get(m['name'], {}).get('tractor', []) if x['sep'] < 2.5]
    rows.append(dict(t=t, ra=c['ra'], dec=c['dec'], sra=round(sig, 3), sdec=round(sig, 3), stn='W84', src='DECam'))
    tab.append(dict(time_utc=t, exposure=m['name'], band=m['band'], exptime=m['exptime'], propid=m['propid'], observer=m['observer'], ra=round(c['ra'], 7), dec=round(c['dec'], 7),
                    sigma_arcsec=round(sig, 3), snr=round(c['snr'], 1), mag=round(c['mag'], 2), offset_from_prediction_arcsec=round(c['sep'], 3), pred_1sigma_major_arcsec=round(m['pred_smaj'], 3),
                    n_gaia=m['n_gaia'], gaia_rms_arcsec=round(m['sol_rms'], 3), dr10_neighbours_within_2p5=';'.join(f"{x['type']} r={x['r']} at {x['sep']}\"" for x in nb)))
json.dump(rows, open(sys.argv[3], 'w'), indent=1)
with open(sys.argv[4], 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(tab[0])); w.writeheader(); w.writerows(tab)
for r in tab: print(r['time_utc'][:19], r['band'], r['snr'], r['mag'], r['sigma_arcsec'], r['offset_from_prediction_arcsec'], r['observer'], r['dr10_neighbours_within_2p5'])
print(len(rows))
