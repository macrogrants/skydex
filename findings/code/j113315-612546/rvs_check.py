"""rvs_check.py: does Gaia DR4's high-resolution mean spectrum (RVS, 847 to 870 nm, vacuum wavelengths) show the calcium triplet? (It cannot tell.)
A pattern of three lines is slid over the spectrum; the control is 300 patterns of three lines at random places.
Run: uv run --with numpy,pandas python rvs_check.py"""
import numpy as np, pandas as pd
d = pd.read_csv('gaia_rvs.csv'); w, f, e = d.nm.values, d.flux.values, d.error.values; print(f'{len(w)} pixels, median signal-to-noise per pixel {np.median(f/e):.1f}')
c = np.array([np.median(f[abs(w-x) < 2.5]) for x in w]); y = f/c-1; s = e/c; s = s*max(np.std(y/s), 1)
CA, CW = np.array([850.036, 854.444, 866.452]), np.array([.6, 1., .9]); V = np.arange(-500, 501, 10.); rng = np.random.default_rng(3)
def significance(L, v, width):                                      # negative = absorption; velocities in km/s
    m = np.zeros(len(w))
    for l, q in zip(L, CW): l2 = l*(1+v/299792.458); m += q*np.exp(-.5*((w-l2)/(l2*width/299792.458))**2)
    m -= np.average(m, weights=1/s**2); return (m*y/s**2).sum()/np.sqrt((m*m/s**2).sum())
for width in (40, 100, 200):
    t = np.array([significance(CA, v, width) for v in V]); R = np.array([[significance(L, v, width) for v in V] for L in np.sort(rng.uniform(848, 868, (300, 3)), 1)])
    print(f'line width {width} km/s: deepest absorption {-t.min():.1f} sigma at {V[t.argmin()]:.0f} km/s ({100*np.mean(R.min(1) <= t.min()):.1f} percent of random patterns as deep); strongest emission {t.max():.1f} sigma at {V[t.argmax()]:.0f} km/s ({100*np.mean(R.max(1) >= t.max()):.1f} percent as strong)')
