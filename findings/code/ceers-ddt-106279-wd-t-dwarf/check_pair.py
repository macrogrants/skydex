"""Main numbers of the entry ceers-ddt-106279-wd-t-dwarf from the attached tables.  python check_pair.py [folder]"""
import sys
import numpy as np, pandas as pd
from scipy.ndimage import gaussian_filter1d
D = (sys.argv[1] if len(sys.argv) > 1 else '.') + '/'
s = pd.read_csv(D + 'spectrum.csv'); w, f, e = s.wavelength_micron.values, s.flux_uJy.values, s.error_uJy.values
def bb(T, w=w): x = 14387.77 / (w * T); return x**3 / np.expm1(x)

# 1. near infrared, 0.85 to 2.4 micron: a blackbody, with and without one dwarf spectrum (SpeX), 2 per cent error floor
edge = np.r_[w[0] - (w[1] - w[0]) / 2, (w[1:] + w[:-1]) / 2, w[-1] + (w[-1] - w[-2]) / 2]; n = np.arange(len(edge))
def on_pixels(lw, lf, shift, blur):
    a = np.interp(n + shift, n, edge); p = a[:-1, None] + np.diff(a)[:, None] * (np.arange(10) + .5) / 10
    r = np.interp(p.ravel(), lw, lf, left=np.nan, right=np.nan).reshape(p.shape).mean(1); g = np.isfinite(r)
    r = gaussian_filter1d(np.where(g, r, 0), blur / 2.355) / np.maximum(gaussian_filter1d(g * 1., blur / 2.355), 1e-6); r[~g] = np.nan; return r
use = (w > .85) & (w < 2.4)
def fit(*parts):
    m = use & np.all([np.isfinite(p) for p in parts], 0); er = np.hypot(e[m], .02 * f[m]); A = np.column_stack([p[m] / er for p in parts])
    k = np.linalg.lstsq(A, f[m] / er, rcond=None)[0]; return (((f[m] / er - A @ k)**2).sum() if (k >= 0).all() else np.inf), k, m.sum()
TT = np.arange(4500, 7001, 100); c0, T0 = min((fit(bb(T))[0], T) for T in TT); print(f'blackbody alone: chi2 {c0:.0f} for {use.sum()} pixels ({T0} K)')
d = pd.read_csv(D + 'dwarf_spectra.csv'); L = pd.read_csv(D + 'dwarf_list.csv'); c = [-28.3129, 16.3986, -2.74405, .232771, -.0103332, 2.27641e-4, -1.94920e-6]   # Dupuy & Liu 2012, M_J (MKO), scatter 0.39 mag
j = (w > 1.17) & (w < 1.33)
for r in L.itertuples():
    best = (np.inf,); alone = np.inf
    for sh in np.arange(0, 1.51, .25):
        for bl in (1.5, 2.5):
            t = on_pixels(d.wavelength_micron.values, d[r.column].values, sh, bl); alone = min(alone, fit(t)[0])
            for T in TT:
                x, k, _ = fit(bb(T), t)
                if x < best[0]: best = (x, T, sh, np.nanmean(k[1] * t[j]))
    J = -2.5 * np.log10(best[3] * 1e-6 / 1545) if best[3] > 0 else np.nan; far = ''
    if r.type in ('T4.5', 'T5.5', 'T6', 'T6.5'): n_ = 20 + float(r.type[1:]); far = f'; J = {J:.2f}, distance {10**((J - sum(k * n_**i for i, k in enumerate(c))) / 5 + 1):.0f} pc +- 20%'
    print(f'  + {r.type:7s} chi2 {best[0]:5.0f} ({best[1]} K, shift {best[2]:.2f} pixel); this dwarf alone {alone:.0f}{far}')
x, k, _ = fit(bb(5500)); a = np.median((f / bb(5500))[(w > .65) & (w < .9)])        # microJy per unit x^3/(e^x-1)
Bnu = 2 * 6.62607e-34 * 2.99792e8 / (14387.77e-6 / 5500)**3 * 1e26 * 1e6              # same unit, sky brightness in microJy per steradian
print(f'white dwarf of 0.0126 solar radii and 5,500 K: {.0126 * 6.957e8 / np.sqrt(a / Bnu / np.pi) / 3.0857e16:.0f} pc')

# 2. nine exposures
x = pd.read_csv(D + 'exposures.csv').set_index('exposure'); print('nine exposures, peak over neighbouring light:'); print(x.agg(['mean', 'std', 'min']).round(2).to_string())

# 3. motion in the Hubble images. hubble_controls.csv: every compact object measured in both filters of the 2004 visit, nothing removed;
#    each shift is 2004 minus 2013 in the same filter, in the frame of the field objects
k = pd.read_csv(D + 'hubble_controls.csv').set_index('object'); base = 2013.395 - 2004.483
k['E'] = (k.F606W_dE_mas + k.F814W_dE_mas) / 2; k['N'] = (k.F606W_dN_mas + k.F814W_dN_mas) / 2; k['size'] = np.hypot(k.E, k.N)
k['disagree'] = np.hypot(k.F606W_dE_mas - k.F814W_dE_mas, k.F606W_dN_mas - k.F814W_dN_mas); t = k.loc['target']; o = k.drop('target')
mu = {q: (-t[q] / base, 1.4826 * (o[q] - o[q].median()).abs().median() / base) for q in 'EN'}; tot = np.hypot(mu['E'][0], mu['N'][0])
print(f"motion: east {mu['E'][0]:+.1f} +- {mu['E'][1]:.1f}, north {mu['N'][0]:+.1f} +- {mu['N'][1]:.1f}, total {tot:.1f} mas a year; {4.74 * tot:.0f} km/s at 1 kpc, {4.74 * tot * 38:.0f} km/s at 38 kpc")
print(f"   target: shift {t['size']:.0f} mas, the two filters differ by {t.disagree:.0f} mas. {len(o)} comparison objects: {(o['size'] >= t['size']).sum()} shift as much or more:")
print(o[o['size'] >= t['size']][['size', 'disagree', 'signal_to_noise_F606W']].round(0).to_string())
h = pd.read_csv(D + 'hubble_positions.csv')   # all images against one 2013 F606W image; scatter columns: comparison objects after a 4-sigma clip, so too small
fitted = [np.polyfit(h.year, h[f'd{q}_mas'], 1, w=1 / h[f'scatter_{q}_mas'])[0] for q in 'EN']; print(f'   all nine images: east {fitted[0]:+.1f}, north {fitted[1]:+.1f} mas a year')

# 4. Webb, 2023: where the light fell compared with the planned position (from an older catalogue)
p = pd.read_csv(D + 'webb_plan_frame.csv'); q = p[p.target != 106279]; i = p[p.target == 106279].iloc[0]; yr = 2023.23 - 2013.395
E = i.hubble_minus_plan_E_mas - q.hubble_minus_plan_E_mas.median() + mu['E'][0] * yr; N = i.hubble_minus_plan_N_mas - q.hubble_minus_plan_N_mas.median() + mu['N'][0] * yr
sx = (3.6765 * E + .5297 * N) / 1e3 * 2.6; sy = (.2436 * E - 1.8558 * N) / 1e3 * 5.0   # sky to shutters (fit to the shutter plan), shutters to detector pixels
z = pd.read_csv(D + 'webb_shutters.csv'); y = z[(z.target != 106279) & (z.light_width_px < .5)].offset_along_slit_px; ys = 1.4826 * (y - y.median()).abs().median()
print(f'Webb: light expected {sy:.1f} pixel lower along the slit and features {sx:.1f} pixel bluer than planned; measured along the slit {z[z.target == 106279].offset_along_slit_px.iloc[0] - y.median():.2f} +- {ys:.2f} pixel ({len(y)} other narrow targets), features 0.75 +- 0.35 pixel bluer (measured on the spectra of other T dwarfs)')
print(f'chance of an unrelated T dwarf in 0.2 x 0.2 arcsec at 0.1 per square arcmin: {.1 * .04 / 3600:.1e}; times 47,616 spectra: {.1 * .04 / 3600 * 47616:.2f}')
