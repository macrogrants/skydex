"""WDJ2044+0713: DECam (NOIRLab Source Catalog DR2) control. Do nearby stars on the same exposures show the same change?

    uv run --with pandas --with numpy --with requests python -I -u runs/dr4_Cfaint/wdj2044/decam_control.py

Takes NSC objects within 4 arcmin with 10+ detections and mean r between 18.3 and 20.3 that look stellar, reads their
single-exposure measurements (one query per object, 1 s apart, cached in decam_control/), and for the target and each
control prints r(2019-07) - r(2016-08) and g(2018-08) - g(2016-08), using mag_auto, flags = 0.
"""
import io, os, time
import numpy as np, pandas as pd, requests
D = './runs/dr4_Cfaint/wdj2044'; C = f'{D}/decam_control'; os.makedirs(C, exist_ok=True)
RA, DEC = 311.13020, 7.22895
H = {'User-Agent': 'generic-astro-client/1.0 (python-requests)', 'X-DL-AuthToken': 'anonymous.0.0.anon_access'}
def q(sql):
    for k in range(3):
        try:
            r = requests.get('https://datalab.noirlab.edu/query/query', params=dict(sql=sql, ofmt='csv', **{'async': 'false'}), headers=H, timeout=240)
            if r.status_code == 200 and not r.text.lstrip().startswith(('<', 'Error')): return r.text
        except Exception: pass
        time.sleep(10)
    raise SystemExit('no answer from Data Lab')
po = f'{C}/objects.csv'
if not os.path.exists(po):
    open(po, 'w').write(q(f"SELECT id, ra, dec, ndet, gmag, rmag, rrms, class_star, fwhm, deltamjd FROM nsc_dr2.object WHERE q3c_radial_query(ra, dec, {RA}, {DEC}, {4 / 60}) AND ndet >= 10 AND rmag BETWEEN 18.3 AND 20.3"))
o = pd.read_csv(po); o['sep'] = np.hypot((o.ra - RA) * np.cos(np.radians(DEC)), o.dec - DEC) * 3600
o = o[(o.class_star > 0.7) | (o.sep < 1.5)].sort_values('sep'); print(len(o), 'objects (target included)')
rows = []
for r in o.head(40).itertuples():
    pm = f'{C}/{r.id}.csv'
    if not os.path.exists(pm):
        open(pm, 'w').write(q(f"SELECT objectid, mjd, filter, mag_auto, magerr_auto, mag_aper4, fwhm, flags FROM nsc_dr2.meas WHERE objectid = '{r.id}'")); time.sleep(1)
    m = pd.read_csv(pm); m = m[(m['flags'] == 0) & (m.magerr_auto < 0.1)]
    def lvl(f, a, b):
        w = m[(m['filter'] == f) & (m.mjd > a) & (m.mjd < b)]; return (w.mag_auto.median(), len(w)) if len(w) else (np.nan, 0)
    r16, r17, r18, r19 = lvl('r', 57590, 57620), lvl('r', 57940, 57970), lvl('r', 58330, 58370), lvl('r', 58690, 58705); g16, g18 = lvl('g', 57590, 57620), lvl('g', 58330, 58370)
    rows.append(dict(id=r.id, sep=round(r.sep, 1), rmag=round(r.rmag, 2), gmag=round(r.gmag, 2), n=int(r.ndet), r19_minus_r16=r19[0] - r16[0], r18_minus_r16=r18[0] - r16[0], g18_minus_g16=g18[0] - g16[0], n_r16=r16[1], n_r19=r19[1], n_g16=g16[1], n_g18=g18[1]))
T = pd.DataFrame(rows); T.to_csv(f'{D}/decam_control.csv', index=False)
pd.set_option('display.width', 200); print(T.round(3).to_string(index=False))
c = T[T.sep > 3]
for col in ('r19_minus_r16', 'r18_minus_r16', 'g18_minus_g16'):
    v = c[col].dropna(); t = T[T.sep < 1.5][col].iloc[0]
    print(f'{col}: target {t:+.3f}; {len(v)} controls: median {v.median():+.3f}, sd {v.std():.3f}, min {v.min():+.3f}, max {v.max():+.3f}')
