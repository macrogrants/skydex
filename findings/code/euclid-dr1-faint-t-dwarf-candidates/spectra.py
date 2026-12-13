"""Euclid DR1 NISP red-grism combined spectra (S3, lazy HDU reads) for candidates with has_spectrum = 1, plus two
spectroscopic T-dwarf controls; water and methane flux ratios; figure. Usage: python spectra.py <final.csv> <outdir> [dropped.csv]"""
import sys, os, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.io import fits
sys.path.insert(0, os.path.dirname(__file__)); import irsa
k = pd.read_csv(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
CTL = {-298244988529432861: 'control T7 (2611.34388)', 2640960888609883970: 'control T7 (2611.34388)'}
DROP = pd.read_csv(sys.argv[3]).object_id.tolist() if len(sys.argv) > 3 else []
ids = k[k.has_spectrum == 1].object_id.tolist() + DROP + list(CTL)
a = irsa.sync('SELECT objectid, path, hdu FROM euclid.objectid_spectrafile_association_dr1 WHERE objectid IN (' + ','.join(map(str, ids)) + ')', timeout=180)
B = 'https://nasa-irsa-euclid-dr1.s3.amazonaws.com/'
def band(w, f, lo, hi):
    m = (w >= lo) & (w <= hi) & np.isfinite(f); return np.nanmedian(f[m]) if m.sum() > 3 else np.nan
rows, specs = [], {}
for r in a.itertuples():
    p = r.path.replace('euclid/dr1/', 'dr1/')
    with fits.open(B + p, use_fsspec=True, lazy_load_hdus=True, fsspec_kwargs={'block_size': 2**20}) as f:
        h = f[int(r.hdu)]; d = h.data
        w = d['WAVELENGTH']/1e4; s = d['SIGNAL'].astype(float); v = d['VAR'].astype(float); q = d['MASK']
        good = (v > 0) & (d['QUALITY'] > 0.5) & ((q % 2) == 0)
        s[~good] = np.nan
    J = band(w, s, 1.24, 1.30); W = band(w, s, 1.37, 1.44); Hp = band(w, s, 1.55, 1.60); CH4 = band(w, s, 1.64, 1.70)
    rows.append(dict(object_id=r.objectid, H2O=W/J, CH4=CH4/Hp, snr_J=J/np.sqrt(np.nanmedian(v[(w > 1.24) & (w < 1.30)])), n_good=int(np.isfinite(s).sum())))
    specs[r.objectid] = (w, s)
t = pd.DataFrame(rows); t.to_csv(f'{out}/spectral_indices.csv', index=False); print(t.round(2).to_string())
num = k.set_index('object_id').no
order = sorted(specs, key=lambda o: (o in CTL, o in DROP, num.get(o, 0)))
verd = dict(zip(k.object_id, k.get('nisp_spectrum', pd.Series(dtype=str)))) if 'nisp_spectrum' in k else {}
n = len(specs); fig, ax = plt.subplots(int(np.ceil(n/4)), 4, figsize=(12, 2.2*np.ceil(n/4)), squeeze=False)
for i, oid in enumerate(order):
    w, s = specs[oid]
    a_ = ax.flat[i]; sm = pd.Series(s).rolling(5, center=True, min_periods=2).median().values
    a_.plot(w, s, color='#cbd5e1', lw=0.5); a_.plot(w, sm, color='k', lw=1)
    lab = CTL.get(oid) or ('dropped: not T-like' if oid in DROP else 'No. %d' % num[oid] + (f' ({verd[oid]})' if isinstance(verd.get(oid), str) else ''))
    a_.set_title(lab, fontsize=8); a_.axvspan(1.37, 1.44, color='#93c5fd', alpha=0.3); a_.axvspan(1.64, 1.70, color='#fca5a5', alpha=0.3)
    a_.set_xlim(1.2, 1.9); a_.set_ylim(np.nanpercentile(sm, 1)-abs(np.nanpercentile(sm, 99))*0.2, np.nanpercentile(sm, 99.5)*1.3)
for a_ in ax[-1]: a_.set_xlabel('wavelength (micron)', fontsize=8)
for a_ in ax[:, 0]: a_.set_ylabel('flux (erg/s/cm2/A, scaled)', fontsize=7)
for j in range(n, ax.size): ax.flat[j].axis('off')
plt.tight_layout(); fig.savefig(f'{out}/nisp_spectra.png', dpi=100)
