"""3_how_many.py: how many white dwarfs with a close dark companion live near the sun?

Reads   data/count_sample.csv                    (the 14 pairs of J. van Roestel's list that qualify: orbit 1 to 12 hours, no gas, companion below 0.075 suns; those beyond D parsecs never enter the sum),
        data/count_chance_of_finding.csv         (chance that such a pair eclipses for us AND is found by ZTF, against distance),
        data/count_loss_towards_faint_stars.csv  (share of eclipsing pairs that the list still holds for faint stars, two ways).
Does    every pair stands for 1 / V pairs per cubic parsec. V is the volume in which the same pair would have been found:
        the sum over shells of space of  chance(distance) * share held at that brightness * density of the disc exp(-|z| / h).
        ZTF sees the sky north of declination -28 degrees. Only stars brighter than G 20 and closer than D parsecs count.
        8,000 rounds draw what is not known: D (200 to 300 pc), h (200, 300 or 400 pc), the share curve (none, A, B and between),
        the completeness of the list (29 of 32 known pairs, or 1), distances, 10 % for the radii, and the luck of small numbers.
Prints  how many such pairs live within 100 parsecs of the sun, with 68 and 95 % ranges; once from published weights alone, once with ours.
Needs   numpy, pandas.  About 10 seconds.   Run:  python code/3_how_many.py
"""
import pathlib, numpy as np, pandas as pd

HERE = pathlib.Path(__file__).resolve().parent.parent / 'data'; S = pd.read_csv(HERE / 'count_sample.csv'); F = pd.read_csv(HERE / 'count_chance_of_finding.csv'); C = pd.read_csv(HERE / 'count_loss_towards_faint_stars.csv')
grid = F.distance_pc.values.astype(float); chance = np.array([F[p].values for p in S.pair]); edges = np.arange(0, 801, 10.); G0 = C.gaia_g.values; A, B = C.curve_A_share_found.values, C.curve_B_share_found.values
S['distance_pc'] = 1000 / S.parallax_mas

# ---- volume of the disc inside r parsecs, density exp(-|z| / h): the sun lies in the middle plane, |z| = r |sin b|
def sin_b(ra, dec): r, d = np.radians(ra), np.radians(dec); p, q = np.radians(27.12825), np.radians(192.85948); return np.sin(d) * np.sin(p) + np.cos(d) * np.cos(p) * np.cos(r - q)
def volume(h, south=-28.):
    rng = np.random.default_rng(20261226); z = rng.uniform(np.sin(np.radians(south)), 1, 8000); sb = np.abs(sin_b(rng.uniform(0, 360, 8000), np.degrees(np.arcsin(z)))); sky = (1 - np.sin(np.radians(south))) / 2
    r = np.arange(0, 802, 2.); y = r ** 2 * np.array([np.exp(-x * sb / h).mean() for x in r]); return r, 4 * np.pi * sky * np.concatenate([[0], np.cumsum((y[1:] + y[:-1]) / 2 * np.diff(r))])
shells, sphere = {}, {}
for h in (200., 300., 400.):
    r, v = volume(h); shells[h] = np.diff(np.interp(edges, r, v)); r, v = volume(h, -90.); sphere[h] = np.interp(100, r, v)
print('volume within 100 parsecs, weighted with the disc: ' + ', '.join('%.2f million cubic parsecs for h = %.0f' % (sphere[h] / 1e6, h) for h in sphere))

def weights(use, D, h, curve, dist, complete):       # one number per pair: chance that it is a brown dwarf / volume
    out = []
    for i in np.flatnonzero(use):
        p = S.iloc[i]; d = dist[i]
        if d >= D or p.gaia_g >= 20: continue
        G = p.gaia_g + 5 * np.log10(grid / d); held = np.interp(G, G0, curve) * (G < 20); seen = np.interp(grid * p.distance_pc / d, grid, chance[i]); out.append(p.chance_brown_dwarf / (complete * (seen * held * shells[h])[grid < D].sum()))
    return np.array(out)

print('\nOne setting (h = 300 pc, curve A, list 90 % complete)')
for name, use in (('published weights alone', (S.weight_from == 'published').values), ('published and ours', np.ones(len(S), bool))):
    print('  %-26s' % name + '; '.join('closer than %d pc: %d pairs give %.1f within 100 pc' % (D, len(w), w.sum() * sphere[300.]) for D in (200, 250, 300) for w in [weights(use, D, 300., A, S.distance_pc.values, .9)]))

print('\nEverything that is not known drawn at random (8,000 rounds)'); rng = np.random.default_rng(77)
for name, use in (('published weights alone', (S.weight_from == 'published').values), ('published and ours', np.ones(len(S), bool))):
    out, n0 = [], []
    for _ in range(8000):
        D = rng.choice([200, 225, 250, 275, 300]); h = rng.choice([200., 300., 400.]); s = rng.random(); curve = np.exp((1 - s) * np.log(A) + s * np.log(np.maximum(B, .05))) if rng.random() < .8 else A ** rng.random()
        dist = 1000 / np.maximum(rng.normal(S.parallax_mas, S.parallax_error_mas), .3); w = weights(use, D, h, curve, dist, rng.beta(30, 4) if rng.random() < .5 else 1.)
        if not len(w): out.append(0); n0.append(0); continue
        w = w * np.exp(rng.normal(0, .1)); m = w.max(); y, v = w.sum() + m / 2, (w ** 2).sum() + m * m / 2; n = rng.gamma(y * y / v, v / y); n0.append(n); out.append(n * sphere[h])      # small numbers: a gamma law with half a pair added
    q = np.percentile(out, [50, 16, 84, 5, 95]); u = np.percentile(n0, [50, 16, 84]) * 1e6
    print('  %-26s %.0f within 100 pc (68 %%: %.0f to %.0f; above %.1f and below %.0f with 95 %% each), %.1f per million cubic parsecs (%.1f to %.1f)' % ((name,) + tuple(q) + tuple(u)))
print("""
The run of the separate reviewer (another AI run) with the same method gave 15.8 (9.9 to 24.5; above 7.0) and, from published weights alone, 8.7 (5.0 to 15.5; above 3.2).
The reviewer writes "about 16 (10 to 25; at least 6)" and "9 (5 to 16; above 2.5)". Its variants gave lower limits from 5.3 to 7.4 for the first number, so "at least about 6".
Known within 100 parsecs: GD 1400 and NLTT 5306; WD 0137-349 lies just outside (102 pc). Only white dwarfs hotter than about 7,000 K can be counted this way.""")
