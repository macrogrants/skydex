"""Binned phase folds of the K2 candidates in this entry (EVEREST, detrended as in the vetting).
Writes fold_data.json: for each signal, bins of 0.025 d around mid-transit as [hours_from_mid_transit, flux_ppm, error_ppm].
Needs the k2lib / exolib helpers of the search (load_k2, apply_bad, detrend); ephemerides are the fitted values of the search."""
import sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/workspace/exo-search/scripts'); sys.path.insert(0, '/workspace/k2-search/scripts')
import k2lib
from exolib import detrend
R = '/workspace/k2-search/results/'
def eph(f):
    j = json.load(open(R + f)); return j['P'], j['T0']
SIG = {
 'EPIC 248731669 b (2.62 d)': (248731669, 14, eph('e248b_phot.json'), [(14.039, 3074.325), (21.950, 3077.965)]),
 'EPIC 248731669 c (21.95 d)': (248731669, 14, eph('e248d_phot.json'), [(2.62417, 3076.0376), (14.039, 3074.325)]),
 'EPIC 247455141 (3.07 d)': (247455141, 13, eph('e247_phot.json'), []),
 'EPIC 247335183 (8.40 d)': (247335183, 13, eph('e335_phot.json'), []),
 'EPIC 248780202 (3.05 d)': (248780202, 14, eph('e248_phot.json'), []),
}
out = {}
for name, (epic, camp, (P, T0), masks) in SIG.items():
    lc = k2lib.load_k2(epic, [camp]); lc, _ = k2lib.apply_bad(lc); t = lc['t']; fl, _ = detrend(t, lc['f'], 0.5)
    ok = np.isfinite(fl)
    for Pm, Tm in masks:
        phm = ((t - Tm + 0.5 * Pm) % Pm) - 0.5 * Pm; ok &= np.abs(phm) > 0.12
    ph = ((t - T0 + 0.5 * P) % P) - 0.5 * P
    m = ok & (np.abs(ph) < 0.3)
    bins = np.arange(-0.3, 0.30001, 0.025); rows = []
    for lo, hi in zip(bins[:-1], bins[1:]):
        s = m & (ph >= lo) & (ph < hi)
        if s.sum() > 3: rows.append([round(0.5 * (lo + hi) * 24, 3), round(float(np.mean(fl[s] - 1) * 1e6), 0), round(float(np.std(fl[s]) / np.sqrt(s.sum()) * 1e6), 0)])
    out[name] = dict(epic=epic, campaign=camp, P_days=P, T0_bkjd=T0, bins=rows)
    print(name, len(rows), 'bins; in-transit mean ppm', round(float(np.mean(fl[m & (np.abs(ph) < 0.02)] - 1) * 1e6)))
json.dump(out, open('/workspace/skydex-drafts/prB_fold.json', 'w'))
