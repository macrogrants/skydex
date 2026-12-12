"""Offline replay. Run with Python 3.10+, NumPy and pandas."""
from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
a = pd.read_csv(root / 'astrometry.csv')
assert len(a) == a.exposure.nunique() == 8
start = pd.to_datetime(a.start_utc, utc=True)
mid = start + pd.to_timedelta(a.exptime_s / 2, unit='s')
t = (mid - mid.iloc[0]).dt.total_seconds().to_numpy() / 3600
sky = a[['ra', 'dec']].to_numpy()
xy = (sky - sky[0]) * [3600 * np.cos(np.deg2rad(sky[:, 1].mean())), 3600]

def fit(t, xy):
    design = np.column_stack([np.ones(len(t)), t])
    intercept, velocity = np.linalg.lstsq(design, xy, rcond=None)[0]
    residual = xy - intercept - t[:, None] * velocity
    rms = np.sqrt(np.mean(np.sum(residual**2, axis=1)))
    print('east, north, speed (arcsec/h), radial RMS (arcsec)',
          *velocity, np.linalg.norm(velocity), rms)
    return intercept, velocity

print('UTC reference', mid.iloc[0], 'minutes', t[-1] * 60,
      'displacement (arcsec)', np.linalg.norm(xy[-1]))
fit(t, xy)
p, v = fit(t[:4], xy[:4])
fit(t[4:], xy[4:])
print('F158 extrapolation residuals (arcsec)',
      np.linalg.norm(xy[4:] - p - t[4:, None] * v, axis=1))
print('median AB by filter', a.groupby(a.exposure.str[-4:]).kron_abmag.median())
assert (a.flux_r4 > 0).all() and (a.masked_r4 == 0).all()

w = pd.read_csv(root / 'selection.csv')
for method, b in w.groupby('run'):
    print(method, len(b), 'retained', b.clean.sum())
k = pd.read_csv(root / 'known.csv')
k = k[k.eligible]
print('eligible known object-dates', len(k))
for cut in ['linked', 'n == 8', 'rms < 0.05', 'warning == 0', 'flags',
            'width < 1.2', 'significance > 7']:
    k = k.query(cut)
    print(cut, len(k))
