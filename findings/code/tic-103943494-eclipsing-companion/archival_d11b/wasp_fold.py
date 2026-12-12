"""SuperWASP DR1 (Butters+ 2010, CERIT-SC archive) light curve of 1SWASP J130138.32-354209.0 (0.8 arcsec from TIC 103943494, the blend
of both Gaia DR4 stars; 15-arcsec WASP pixels also include the G 17.2 neighbour at 10.8 arcsec). Folded on the TESS ephemeris; box depth
within +-0.5 T14 against the rest; error from the out-of-transit scatter (5-sigma clipped, nightly-median subtracted); null: same box
at 500 random phases. Control: the same procedure on a 1SWASP file of a known EB would be ideal; here the control is injection: a 3.85 ppt
box added at the TESS ephemeris must be recovered at its depth. Usage: wasp_fold.py file.fits out.json"""
import sys, json, numpy as np
from astropy.io import fits
P, T0, dur = 4.098457, 3044.3721 + 2457000, 1.68 / 24
h = fits.open(sys.argv[1]); d = h[1].data; cols = d.columns.names
t = np.asarray(d["TMID"], float) / 86400 + 2453005.5; f = np.asarray(d["TAMFLUX2"], float); fe = np.asarray(d["TAMFLUX2_ERR"], float)
ok = np.isfinite(f) & (f > 0) & np.isfinite(t); t, f = t[ok], f[ok]
night = np.floor(t - 0.3); y = np.empty_like(f)
for n in np.unique(night):
    m = night == n; y[m] = f[m] / np.median(f[m]) if m.sum() > 5 else np.nan
ok = np.isfinite(y); t, y = t[ok], y[ok]; mad = 1.4826 * np.median(np.abs(y - 1)); k = np.abs(y - 1) < 5 * mad; t, y = t[k], y[k]
def box(yy, T0_):
    ph = ((t - T0_) / P + 0.5) % 1 - 0.5; it = np.abs(ph * P) < 0.5 * dur
    return float(np.median(yy[~it]) - np.mean(yy[it])), float(np.std(yy[~it]) / np.sqrt(max(it.sum(), 1))), int(it.sum()), int(len(np.unique(np.floor(t[it] - 0.3))))
dep, err, nin, nn = box(y, T0); rng = np.random.default_rng(3); nul = np.array([box(y, T0 + rng.uniform(0.1, 0.9) * P)[0] for _ in range(500)])
ph = ((t - T0) / P + 0.5) % 1 - 0.5; inj = y - 0.00385 * (np.abs(ph * P) < 0.5 * dur)
out = dict(columns=cols[:20], n=int(len(t)), jd=[round(float(t.min()), 1), round(float(t.max()), 1)], rms_ppt=round(1e3 * float(np.std(y)), 1), robust_rms_ppt=round(1e3 * mad, 1),
           ephemeris_extrapolation_epochs=int(round((t.mean() - T0) / P)), period_err_d=5e-6,
           box_depth_ppt=round(1e3 * dep, 2), err_ppt=round(1e3 * err, 2), n_in=nin, nights_in=nn, null_sd_ppt=round(1e3 * float(np.std(nul)), 2), null_p_ge=float(np.mean(nul >= dep)),
           injected_3p85_recovered_ppt=round(1e3 * box(inj, T0)[0], 2))
ne = out["ephemeris_extrapolation_epochs"]; out["timing_err_at_wasp_h"] = round(24 * abs(ne) * 5e-6, 2)
json.dump(out, open(sys.argv[2], "w"), indent=1); print(out)
