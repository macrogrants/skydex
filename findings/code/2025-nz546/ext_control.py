# Extendedness of Rubin alerts for known distant SSOs (TNOs, phase < 2.5 deg, H < 9) vs the NZ546 alert
import json, numpy as np
A = json.load(open('./work/fink/tno_alerts.json'))
ext = np.array([a['r:extendedness'] if a['r:extendedness'] is not None else np.nan for a in A], float)
snr = np.array([a['r:snr'] for a in A], float)
rate = np.array([a['r:ephRate'] for a in A], float)
band = np.array([a['r:band'] for a in A])
sz = np.array([(a['r:ixx'] + a['r:iyy']) / (a['r:ixxPSF'] + a['r:iyyPSF']) if a['r:ixx'] is not None and a['r:ixxPSF'] else np.nan for a in A], float)
ok = np.isfinite(ext)
print('TNO alerts', len(A), 'with extendedness', ok.sum(), '; ephRate median %.3f (units as served)' % np.nanmedian(rate))
for lo, hi in [(5, 8), (8, 15), (15, 30), (30, 1e9)]:
    m = ok & (snr >= lo) & (snr < hi)
    if m.sum(): print(f'  snr {lo}-{hi}: n={m.sum()} ext median {np.median(ext[m]):.3f}  16-84% {np.percentile(ext[m],16):.3f}-{np.percentile(ext[m],84):.3f}  frac>=0.888 {np.mean(ext[m]>=0.888):.2f}  size ratio median {np.nanmedian(sz[m]):.2f} frac>=1.89 {np.nanmean(sz[m]>=1.89):.2f}')
m = ok & (snr >= 8) & (snr < 15)
print('alert NZ546: ext 0.888, size ratio (ixx+iyy)/(psf) = %.2f' % ((0.22756281+0.18006721)/(0.1068439+0.10709389)))
json.dump(dict(n=int(ok.sum()), n_8_15=int(m.sum()), ext_med_8_15=float(np.median(ext[m])), frac_ge_888_8_15=float(np.mean(ext[m] >= 0.888)), sz_med_8_15=float(np.nanmedian(sz[m])), frac_sz_ge=float(np.nanmean(sz[m] >= 1.89)), n_obj=len(set(a['r:ssObjectId'] for a in A))), open('./work/ext_control.json', 'w'), indent=1)
