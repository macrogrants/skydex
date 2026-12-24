"""Line widths and the 298.31 s wave in public Keck LRIS spectra of WDJ1926-0034 (Keck Observatory Archive, 2020-09-21).
Run in this folder:  uv run --with numpy,scipy python measure_lines.py [model.txt]
keck_spectrum.csv: star, two comparison stars on the same slit, blank sky. Counts, not flux calibrated; observed wavelengths in air (A).
  Blue: mean of 20 exposures of 60 s, each scaled to the same brightness, outliers over 4 sigma left out; red: one of 900 s.
  The instrument alone makes a line 5 to 6 A wide in the blue and 6 to 7 A in the red.
  Empty cells: a cosmic ray hit (star, 6722 to 6748 A); comparison star 2 is not on the red frame.
keck_fluxes.csv: mean counts per pixel (highest and lowest tenth left out), 3700 to 5400 A, in each blue exposure; mid-exposure times, BJD (TDB). "reference" is a third, brighter
  star on the slit. The star and comparison 2 are divided by the mean of reference and comparison 1; comparison 1 by reference alone.
epochs.csv (ZTF, already here) gives the expected time of maximum. Errors are formal, from 200 noisy copies. The blank windows scatter
  more than that: take 0.9 A as the real error of an equivalent width (12 A windows: 0.6 A, and 1.3 A below 3700 A).
Optional model.txt (two columns: wavelength in air in A, flux) is smoothed to 5.5 A and measured in the same way. Models of ordinary white
  dwarfs (Koester 2010, from the SVO server; 15,000 to 40,000 K, log g 7.5 to 8) give FWHM 32 to 59 A for H-beta, H-gamma and H-delta."""
import sys, csv, warnings, numpy as np
from scipy.optimize import curve_fit
warnings.filterwarnings('ignore'); rng = np.random.default_rng(1); num = lambda v: float(v) if v else np.nan
rows = list(csv.DictReader(open('keck_spectrum.csv'))); arm = np.array([r['arm'] for r in rows]); col = lambda n: np.array([num(r[n]) for r in rows]); W = col('wavelength_air_A')
shape = lambda x, a, b, depth, x0, hw: (a + b * (x - x0)) * (1 - depth / (1 + ((x - x0) / hw) ** 2))      # sloping continuum with one Lorentzian line
def fwhm(w, y, l, half=60):
    m = (abs(w - l) < half) & np.isfinite(y); return 2 * curve_fit(shape, w[m], y[m], p0=[np.median(y[m]), 0, .3, l, 5], bounds=([0, -99, 0, l - 8, .5], [1e6, 99, 1, l + 8, 200]))[0][4]
def width(w, y, l, h=20, a=28, b=65):                      # equivalent width: positive for absorption, negative for emission
    d = abs(w - l); m = d < h; s = (d > a) & (d < b) & np.isfinite(y); return np.sum((1 - y[m] / np.polyval(np.polyfit(w[s] - l, y[s], 1), w[m] - l)) * np.gradient(w)[m])
def both(f, w, y, e, *k): return f(w, y, *k), np.std([f(w, y + rng.normal(0, 1, len(y)) * e, *k) for _ in range(200)])
S = {(n, a): (W[arm == a], col(n + '_counts')[arm == a], col(n + '_error')[arm == a]) for n in ('star', 'comparison1', 'comparison2', 'blank_sky') for a in ('blue', 'red')}
H = (('H-alpha', 6562.8, 'red'), ('H-beta', 4861.33, 'blue'), ('H-gamma', 4340.47, 'blue'), ('H-delta', 4101.74, 'blue'))
for n in ('star', 'comparison1'):
    for h, l, a in H if n == 'star' else H[:2]: print(f'{n:12s}{h:8s} FWHM %5.1f +- %.1f A   equivalent width %5.2f +- %.2f A' % (*both(fwhm, *S[n, a], l), *both(width, *S[n, a], l)))
for h, l in (('H8', 3889.05), ('H9', 3835.39)): print(f'star        {h:8s} equivalent width %.2f +- %.2f A (window 12 A)' % both(width, *S['star', 'blue'], l, 12, 14, 26))
print('star        He II 4686 equivalent width %.2f +- %.2f A' % both(width, *S['star', 'blue'], 4685.7))
for a, c in (('blue', (4220, 4530, 4570, 4610, 4650, 4940, 4980, 5020, 5060, 5100)), ('red', (6000, 6060, 6120, 6180, 6440, 6500, 6630, 6980, 7060, 7120))):
    q = np.array([both(width, *S['star', a], l) for l in c]); print(f'blank windows, {a}: ten equivalent widths, mean {q[:, 0].mean():.2f}, scatter {q[:, 0].std(ddof=1):.2f} A, formal error {q[:, 1].mean():.2f} A')
for a, b in ((4160, 5440), (3440, 3700)):
    q = np.array([both(width, *S['star', 'blue'], l, 12, 14, 26) for l in range(a, b, 24) if min(abs(l - x[1]) for x in H) > 40]); print(f'blank windows of 12 A, {a} to {b} A: {len(q)} equivalent widths, mean {q[:, 0].mean():.2f}, scatter {q[:, 0].std(ddof=1):.2f} A, formal error {q[:, 1].mean():.2f} A')
for n in ('star', 'blank_sky'):
    w, y, _ = S[n, 'blue']; q = [y[abs(w - l) < 6].mean() - y[(abs(w - l) > 28) & (abs(w - l) < 65)].mean() for _, l, _ in H[1:]]
    print(f'{n}: counts in the cores of H-beta, H-gamma and H-delta, minus beside them:', *(f'{v:.1f}' for v in q))
w, y, _ = S['star', 'blue']; c = S['comparison1', 'blue'][1]; k = lambda v, a, b: v[(w > a) & (w < b)].mean(); print('blue: counts at 3700-4000 over 5000-5300 A: star %.2f, comparison1 %.2f' % (k(y, 3700, 4000) / k(y, 5000, 5300), k(c, 3700, 4000) / k(c, 5000, 5300)))
F = list(csv.DictReader(open('keck_fluxes.csv'))); G = {n: np.array([float(r[n + '_counts']) for r in F]) for n in ('star', 'comparison1', 'comparison2', 'reference')}; G = {n: v / v.mean() for n, v in G.items()}
t = np.array([float(r['mid_time_bjd_tdb']) for r in F]) - 2459000.5; phase = lambda x: 2 * np.pi * (289.63102 * x + .5 * 7.35e-7 * x * x)     # ZTF period and its change (check_period.py)
Z = [r for r in csv.DictReader(open('epochs.csv')) if r['band'] == 'ZTF g']; p = phase(np.array([float(r['bjd_tdb']) for r in Z]) - 2459000.5); u = 1 / np.array([float(r['err']) for r in Z])
c = np.linalg.lstsq(np.c_[np.ones(len(p)), np.cos(p), np.sin(p)] * u[:, None], -u * np.array([float(r['dmag']) for r in Z]), rcond=None)[0]; top = np.arctan2(c[2], c[1])
A = np.c_[np.ones(20), np.cos(phase(t) - top), np.sin(phase(t) - top)]; pinv = np.linalg.pinv(A); r2 = lambda Y: 1 - ((Y - Y @ pinv.T @ A.T) ** 2).sum(-1) / ((Y - Y.mean(-1, keepdims=True)) ** 2).sum(-1)
for n in ('star', 'comparison1', 'comparison2'):
    y = G[n] / (G['reference'] if n == 'comparison1' else (G['reference'] + G['comparison1']) / 2); y /= y.mean(); q = pinv @ y; s = (y - A @ q).std(ddof=3) / np.sqrt(10); a = np.hypot(q[1], q[2]); late = np.arctan2(q[2], q[1]) / 2 / np.pi * 298.31
    print(f'{n:12s}298.31 s wave: half-size {a:.3f} +- {s:.3f}, chance {np.mean(r2(rng.permuted(np.tile(y, (50000, 1)), axis=1)) >= r2(y)):.4f} (50,000 shuffles)' + (f', maximum {late:+.0f} +- {s / a / 2 / np.pi * 298.31:.0f} s from the ZTF prediction' if n == 'star' else ''))
if len(sys.argv) > 1:
    m = np.loadtxt(sys.argv[1]); x = np.arange(3500, 5600, .25); g = np.exp(-.5 * (np.arange(-60, 61) * .25 * 2.3548 / 5.5) ** 2); y = np.interp(w, x, np.convolve(np.interp(x, m[:, 0], m[:, 1]), g / g.sum(), 'same'))
    for h, l, a in H[1:]: print(f'model       {h:8s} FWHM {fwhm(w, y / y.max() * 100, l):.1f} A, equivalent width {width(w, y, l):.1f} A')
