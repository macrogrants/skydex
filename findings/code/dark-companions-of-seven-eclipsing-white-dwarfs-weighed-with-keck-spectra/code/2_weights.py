"""2_weights.py: from the swing to the weight of the dark companion.

Reads   data/weights_input.csv   (orbit, swing K1, weight of the white dwarf, tilt; the values adopted after the checks),
        data/infrared_light.csv  (light at 3.4 microns; for J0804 and J1458 while the dark side of the companion faces us),
        data/brown_dwarf_models.csv (absolute W1 magnitudes of brown dwarfs: Sonora Bobcat models, Marley et al. 2021) and data/pairs.csv.
Does    draws K1 and the weight of the white dwarf from their errors (200,000 times) and solves Kepler's law for a round orbit
            K1 = 212.9 km/s * M2 / (M1 + M2)^(2/3) * P^(-1/3) * sin(tilt)        (weights in suns, P in days).
        For three pairs each draw is then weighed by the light: a heavier companion would add light at 3.4 microns that is not there.
        Ages are drawn evenly from 1 to 10 billion years, metals of the sun or a third of that, models may be wrong by 0.25 mag.
Prints  middle value, the range that holds 68 and 95 % of the draws, and the share below the border of 0.075 suns (78.6 Jupiters).
Needs   numpy, pandas.     Run:  python code/2_weights.py
"""
import pathlib, numpy as np, pandas as pd

HERE = pathlib.Path(__file__).resolve().parent.parent; JUP = 1047.57; BORDER = .075; N = 200000
W = pd.read_csv(HERE / 'data' / 'weights_input.csv'); L = pd.read_csv(HERE / 'data' / 'infrared_light.csv').set_index('pair'); M = pd.read_csv(HERE / 'data' / 'brown_dwarf_models.csv'); T = pd.read_csv(HERE / 'data' / 'pairs.csv').set_index('pair')
rng = np.random.default_rng(1)

def swing(m1, m2, days, tilt): return 212.9 * m2 / (m1 + m2) ** (2 / 3) * days ** (-1 / 3) * np.sin(np.radians(tilt))

def companion(K1, m1, days, tilt):          # weight of the companion in suns, by halving the interval 0 to 3
    lo, hi = np.zeros(np.shape(K1)), np.full(np.shape(K1), 3.)
    for _ in range(60): mid = (lo + hi) / 2; low = swing(m1, mid, days, tilt) < K1; lo, hi = np.where(low, mid, lo), np.where(low, hi, mid)
    return mid

def model_W1(mass, age, z):                 # absolute W1 magnitude (Vega), between the points of the table (straight lines in weight and log age)
    t = M[np.isclose(M.metallicity.astype(float), z)].pivot(index='mass_jupiters', columns='age_billion_years', values='WISE_W1'); m, a = t.index.values.astype(float), np.log(t.columns.values.astype(float)); v = t.interpolate(limit_direction='both').values
    x, y = np.clip(mass, m[0], 90.), np.log(age); i, j = np.clip(np.searchsorted(m, x) - 1, 0, len(m) - 2), np.clip(np.searchsorted(a, y) - 1, 0, len(a) - 2); f, g = (x - m[i]) / (m[i + 1] - m[i]), (y - a[j]) / (a[j + 1] - a[j])
    return (1 - f) * (1 - g) * v[i, j] + f * (1 - g) * v[i + 1, j] + (1 - f) * g * v[i, j + 1] + f * g * v[i + 1, j + 1]

def light(absolute, parsecs): return 10 ** (.4 * (22.5 - (absolute + 5 * np.log10(parsecs / 10) + 2.699)))      # nanomaggies (AB); 2.699 = AB minus Vega in W1

def quant(x, w=None):
    if w is None: return np.percentile(x, [2.5, 16, 50, 84, 97.5])
    o = np.argsort(x); return np.interp([.025, .16, .5, .84, .975], np.cumsum(w[o]) / w.sum(), x[o])

print('%-14s %-16s %31s   %-15s %-22s %s' % ('pair', 'from', 'Jupiters (68 % range)', '95 % range', 'below 0.075 suns', 'value of the note'))
for r in W.itertuples():
    K1 = np.maximum(rng.normal(r.K1_kms, r.K1_error, N), .1); m1 = np.clip(rng.normal(r.white_dwarf_suns, r.white_dwarf_error, N), .15, 1.3); m2 = companion(K1, m1, r.orbit_min / 1440, r.tilt_deg) * JUP; a = T.loc[r.pair]
    q = quant(m2); print('%-14s %-16s %12.0f (%.0f to %.0f) %14.0f to %-12.0f %-22s %s (%.0f to %.0f), %s' % (r.pair, 'speed alone', q[2], q[1], q[3], q[0], q[4], '%.1f %%' % (100 * (m2 < BORDER * JUP).mean()), a.companion_jupiters, a.low_68, a.high_68, a.companion_from))
    if r.pair not in L.index: continue
    l = L.loc[r.pair]; e_wd = np.nanmax([(l.white_dwarf_high - l.white_dwarf_low) / 2, 0]) if l.white_dwarf_low == l.white_dwarf_low else .3; extra, e = l.light_W1_nMgy - l.white_dwarf_alone_nMgy, np.hypot(l.light_error, e_wd)
    age = rng.uniform(1, 10, N); z = rng.integers(0, 2, N); mag = np.where(z == 0, model_W1(m2, age, 0.), model_W1(m2, age, -.5)); f = light(mag + rng.normal(0, .25, N), l.distance_pc); w = np.exp(-.5 * ((extra - f) / e) ** 2)
    q = quant(m2, w); print('%-14s %-16s %12.0f (%.0f to %.0f) %14.0f to %-12.0f %-22s' % ('', 'speed and light', q[2], q[1], q[3], q[0], q[4], '%.1f %%' % (100 * w[m2 < BORDER * JUP].sum() / w.sum())))
    star = light(model_W1(np.array([BORDER * JUP]), np.array([10.]), 0.)[0], l.distance_pc)
    print('%-14s %-16s light besides the white dwarf %.1f +- %.1f nanomaggies; a star of 0.075 suns (metals of the sun, 10 billion years) would add %.1f: %.1f sigma too much' % ('', '', extra, e, star, (star - extra) / e))

print('\nLimits only')
for p, K, m1, tilt in (('ZTFJ0217+0248', 25., .82, 83.5), ('ZTFJ0508-1225', 60., .46, 85.), ('ZTFJ0003+0152', 56., .69, 81.)):
    d = T.loc[p].orbit_days; print('%-14s swing below %.0f km/s (95 %%), white dwarf %.2f suns: companion below %.0f Jupiters. A companion of 0.075 suns would cause %.0f km/s' % (p, K, m1, companion(np.array([K]), m1, d, tilt)[0] * JUP, swing(m1, BORDER, d, tilt)))
