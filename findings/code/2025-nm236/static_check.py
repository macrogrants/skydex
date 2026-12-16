"""Static-source checks for each DECam detection of 2025 NM236:
(1) Legacy Surveys DR10 Tractor catalogue within 2" (viewer cat.json); (2) forced aperture photometry at the same
sky position in every other downloaded CCD image taken at least 30 min earlier or later (the object moves >5" by then).
Usage: static_check.py ls/measure.json ls/ccd out.json"""
import sys, re, json, numpy as np, requests, sep
from astropy.io import fits
from astropy.wcs import WCS
M = json.load(open(sys.argv[1])); ccd = sys.argv[2]
dets = [(m, m['cands'][0]) for m in M if m.get('cands') and m['cands'][0]['mahal'] < 4 and m['cands'][0]['snr'] >= 4]
imgs = {}
def load(name):
    if name not in imgs:
        H = fits.open(f"{ccd}/{name}.fits.gz"); imgs[name] = (H[1].data.astype(float), WCS(H[1].header), H[0].header['MJD-OBS'], H[1].header.get('FWHM', 4.5))
    return imgs[name]
def tractor(ra, dec, r=2.0):
    d = r / 3600
    t = requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.json', params=dict(ralo=ra - d / np.cos(np.radians(dec)), rahi=ra + d / np.cos(np.radians(dec)), declo=dec - d, dechi=dec + d), timeout=120).text
    rows = {}
    for tr in re.findall(r'<tr>(.*?)</tr>', t, re.S):
        th = re.search(r'<th>(.*?)</th>', tr, re.S)
        if th: rows[th.group(1).strip()] = [x.strip() for x in re.findall(r'<td>(.*?)</td>', tr, re.S)]
    out = []
    for k in range(len(rows.get('ra', []))):
        out.append({c: rows[c][k] for c in ('ra', 'dec', 'type', 'flux_g', 'flux_r', 'flux_z') if c in rows})
    return out
res = []
for m, c in dets:
    tr = tractor(c['ra'], c['dec'])
    near = []
    for s in tr:
        sp = np.hypot((float(s['ra']) - c['ra']) * np.cos(np.radians(c['dec'])), float(s['dec']) - c['dec']) * 3600
        fr = float(s.get('flux_r', 'nan') or 'nan')
        near.append(dict(sep=round(sp, 2), type=s.get('type'), r=round(22.5 - 2.5 * np.log10(fr), 2) if fr > 0 else None))
    others = []
    for o in M:
        if o['name'] == m['name'] or not o.get('on_ccd'): continue
        if abs(o['mjd_mid'] - m['mjd_mid']) * 24 < 0.5: continue
        img, w, mjd, fw = load(o['name'])
        x, y = w.world_to_pixel_values(c['ra'], c['dec'])
        if not (110 < x < img.shape[1] - 110 and 110 < y < img.shape[0] - 110): continue
        sub = np.ascontiguousarray(img[int(y) - 100:int(y) + 100, int(x) - 100:int(x) + 100]); sub[~np.isfinite(sub)] = 0
        b = sep.Background(sub, bw=32, bh=32); d = sub - b
        f, e, _ = sep.sum_circle(d, [x - int(x) + 100], [y - int(y) + 100], 0.75 * fw, err=b.rms())
        others.append(dict(name=o['name'], band=o['band'], dt_hr=round((o['mjd_mid'] - m['mjd_mid']) * 24, 2), snr=round(float(f[0] / e[0]), 1)))
    res.append(dict(name=m['name'], band=m['band'], snr=round(c['snr'], 1), tractor=near, others=others))
    print(m['name'], m['band'], m['date_obs'][:16], f"snr {c['snr']:.1f}", '| tractor:', near, '| other images:', [(x['band'], x['dt_hr'], x['snr']) for x in others], flush=True)
json.dump(res, open(sys.argv[3], 'w'), indent=1)
