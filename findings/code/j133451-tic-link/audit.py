"""Test one track against stationary and reversed-time alternatives on all archived visits."""
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
catalog = pd.read_csv(root / 'catalog-track.csv')
tic = pd.read_csv(root / 'tic.csv').sort_values('ra', ascending=False)
rng = np.random.default_rng(133451)


def plane(ra, dec):
    # Arcseconds east and north of an arbitrary common origin, ICRS.
    return 3600 * np.array([(ra - 203.7128) * np.cos(np.deg2rad(36.50365)), dec - 36.50365])


start, end = catalog.year.iloc[[0, 2]]
a, b = [plane(row.ra, row.dec) for row in tic.itertuples()]
velocity = (b - a) / (end - start)
print('Endpoint separation (arcsec)', np.linalg.norm(b - a), 'motion (mas/yr)', 1000 * velocity)
np.testing.assert_allclose([a, b], catalog[['east', 'north']].iloc[[0, 2]], atol=1e-6)


def model(t):
    return a + (np.asarray(t)[..., None] - start) * velocity


def rms(observed, expected):
    return np.sqrt(np.mean(np.sum((observed - expected)**2, axis=-1), axis=-1))


sdss = catalog.iloc[1]
error = np.linalg.norm(model(sdss.year) - [sdss.east, sdss.north])
assert round(error, 3) == .243
print('SDSS offset (arcsec)', error)
for name in ['optical', 'visits']:
    tab = pd.read_csv(root / (name + '.csv'))
    if name == 'optical':
        tab = tab.groupby('night').median()
    t = tab.year.to_numpy()
    obs = tab[['east', 'north']].to_numpy() / 1000 + plane(203.712915, 36.503581)
    pred = model(t)
    draws = np.stack([rng.permutation(len(t)) for _ in range(10000)])
    wins = sum(rms(obs, pred[draws]) <= rms(obs, pred))
    print(name, len(t), 'RMS in arcsec, track / stationary / reversed',
          rms(obs, pred), rms(obs, obs.mean(axis=0)), rms(obs, model(t.min() + t.max() - t)))
    print('Shuffles as good', wins)
    assert len(t) == 21 and not wins
    if name == 'optical':
        assert sum(np.linalg.norm(obs - pred, axis=1) < .08) == 20

ps = pd.read_csv(root / 'ps1.csv').iloc[0]
epoch = 2000 + (ps.epochMean - 51544.5) / 365.25
pm = np.array([ps.pmra, ps.pmdec]) / 1000
optical_track = plane(ps.raMean, ps.decMean) + (catalog.year.to_numpy() - epoch)[:, None] * pm
offsets = np.linalg.norm(catalog[['east', 'north']].to_numpy() - optical_track, axis=1)
np.testing.assert_allclose(offsets, catalog.offset, atol=1e-6)
print('PS1 prediction residuals (arcsec)', offsets)
old = pd.read_csv(root / 'old-position.csv').query("file == 'legacy-z.fits' and r == 1.35").iloc[0]
print('Old aperture / moving star, robust scatter, 10% injection response', old.ratio, old.mad, old.inj01)
