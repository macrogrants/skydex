"""Displaced-track control at pixel level, from the cut-outs stored by 06_vet_pixels.py (work/movers/vet/<sid>.npz).
For every 'track' cut-out (61x61 px centred on the predicted position in that exposure) the flux in a 2-pixel-radius aperture is
measured at the centre and at 120 displaced positions (rings of radius 8, 12, 16, 20, 24 px, 24 angles each); the same pixel
offset in all exposures is a track with the same motion displaced on the sky. Per exposure the displaced apertures give the local
background (median) and noise (robust sigma); stacked S/N = sum_i (f_i - med_i)/sigma_i / sqrt(N).
usage: 14_displaced.py <sid> [<sid> ...]   -> work/movers/vet/displaced.csv (appended/updated)"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib
yy, xx = np.mgrid[:61, :61]; OFF = [(r * np.cos(a), r * np.sin(a)) for r in (8, 12, 16, 20, 24) for a in np.linspace(0, 2 * np.pi, 24, endpoint=False)]; rows = []
def ap(im, dx, dy):
    m = np.hypot(xx - 30 - dx, yy - 30 - dy) <= 2.0; v = im[m]; return np.nansum(v) if np.isfinite(v).mean() > 0.8 else np.nan
for sid in sys.argv[1:]:
    z = np.load("%s/vet/%s.npz" % (mlib.W, sid)); keys = [k for k in z.files if k.startswith("track")]; S0 = []; SD = []
    for k in keys:          # sky removed per pixel first (the number of pixels in an aperture depends on the sub-pixel offset)
        im = z[k].astype(float); im = im - np.nanmedian(im); f0 = ap(im, 0, 0); fd = np.array([ap(im, dx, dy) for dx, dy in OFF]); med = np.nanmedian(fd); sg = 1.4826 * np.nanmedian(np.abs(fd - med))
        if not np.isfinite(f0) or not sg > 0: continue
        S0.append((f0 - med) / sg); SD.append((fd - med) / sg)
    S0 = np.array(S0); SD = np.array(SD); n = len(S0); st0 = S0.sum() / np.sqrt(n); std = np.nansum(SD, axis=0) / np.sqrt(np.isfinite(SD).sum(0).clip(1)); std = std[np.isfinite(SD).sum(0) >= max(2, n - 1)]
    rows.append(dict(sid=sid, n_exp=n, on_track_sn_per_exp=" ".join("%.1f" % v for v in S0), on_track_stack_sn=st0, n_displaced=len(std), displaced_stack_max=std.max(), displaced_stack_rms=1.4826 * np.median(np.abs(std - np.median(std))), n_displaced_ge_on=int((std >= st0).sum()),
                     n_exp_on_ge3=int((S0 >= 3).sum()), displaced_frac_exp_ge3=float(np.nanmean(SD >= 3))))
R = pd.DataFrame(rows); f = mlib.W + "/vet/displaced.csv"
if os.path.exists(f): old = pd.read_csv(f); R = pd.concat([old[~old.sid.isin(R.sid)], R], ignore_index=True)
R.to_csv(f, index=False); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 80); print(R.round(2).to_string(index=False))
