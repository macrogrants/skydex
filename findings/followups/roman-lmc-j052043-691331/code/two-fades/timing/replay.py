"""Reproduce the J052043.53−691331.8 timing audit offline. See methods.txt."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from astropy.coordinates import SkyCoord
from astropy.time import Time
from astropy.utils import iers
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import median_filter
from scipy.optimize import least_squares, minimize_scalar
from scipy.spatial import cKDTree

iers.conf.auto_download = False
HERE = Path(__file__).resolve().parent
RA, DEC = 80.181387, -69.225504
DAY = 86400.0
CYCLES = (13, 14, 17, 18, 20, 23)


def read_frame(path):
    """Optional local reconstruction from an original L4 Parquet catalog."""
    import pyarrow.parquet as pq

    cols = "ra_psf dec_psf nn_distance psf_flux warning_flags psf_flags image_flags"
    table = pq.read_table(path, columns=cols.split())
    meta = table.schema.metadata
    start = Time(meta[b'roman.meta.exposure.start_time'].decode(), format='isot', scale='utc')
    mjd = start.mjd + float(meta[b'roman.meta.exposure.exposure_time']) / (2 * DAY)
    data = {key: table[key].to_numpy() for key in cols.split()}
    x = (data['ra_psf'] - RA) * 3600 * np.cos(np.deg2rad(DEC))
    y = (data['dec_psf'] - DEC) * 3600
    ok = ((abs(x) < 60) & (abs(y) < 60) & (data['psf_flags'] == 0)
          & (data['warning_flags'] == 0) & ((data['image_flags'] & 3) == 0)
          & (data['psf_flux'] > 0))
    return mjd, np.column_stack((x[ok], y[ok], data['psf_flux'][ok], data['nn_distance'][ok]))


def verify_catalogs(folder, frames):
    data = []
    for row in frames.itertuples():
        mjd, stars = read_frame(folder / row.url.split('/')[-1])
        assert abs(mjd - row.mjd) < 2e-9
        data.append(stars)
    # Largest clean comparison field in which the target has a good match.
    good = [q for q in data if np.hypot(q[:, 0], q[:, 1]).min() < .15]
    ref = max(good, key=len)
    target = np.argmin(np.hypot(ref[:, 0], ref[:, 1]))
    tree = cKDTree(ref[:, :2])
    flux = np.full((len(data), len(ref)), np.nan)
    for i, stars in enumerate(data):
        dist, idx = tree.query(stars[:, :2], distance_upper_bound=.15)
        keep = dist < .15
        # Assign farthest first, so the closest match wins a collision.
        order = np.argsort(dist[keep])[::-1]
        flux[i, idx[keep][order]] = stars[keep, 2][order]
    mag = 31.4 - 2.5 * np.log10(flux)
    valid = np.isfinite(mag[:, target])
    med = np.nanmedian(mag, axis=0)
    refs = ((16.5 < med) & (med < 19.5) & (ref[:, 3] > .50)
            & (np.isfinite(mag[valid]).sum(axis=0) >= int(.75 * valid.sum())))
    controls = mag[:, refs]
    deltas = controls - med[refs]
    first = np.nanmedian(deltas, axis=1)
    m = controls - first[:, None]
    quiet = 1.4826 * np.nanmedian(abs(m - np.nanmedian(m, axis=0)), axis=0) < .03
    zp = np.nanmedian(deltas[:, quiet], axis=1)
    nref = np.isfinite(controls[:, quiet]).sum(axis=1)
    assert (valid.sum(), refs.sum(), quiet.sum()) == (59, 319, 313)
    assert np.array_equal(valid, frames.psf_flags == 0)
    assert np.array_equal(nref[valid], frames.references[valid])
    np.testing.assert_allclose(zp[valid], frames.zp_mag[valid], rtol=0, atol=1e-8)
    np.testing.assert_allclose(flux[valid, target], frames.nearest_nJy[valid], rtol=1e-8)
    print('Calibrations verified against the 61 local L4 catalogs.')


def inputs(catalogs):
    d = pd.read_csv(HERE / 'program1018.csv')
    frames = pd.read_csv(HERE / 'program1006.csv')
    s = pd.read_csv(HERE / 'anchors.csv').sort_values('ephem_time')
    if catalogs is not None:
        verify_catalogs(catalogs, frames)
    v = frames[frames.psf_flags == 0]
    assert (len(d), len(frames), len(v), len(s)) == (830, 61, 59, 18)
    assert (v.nearest_arcsec < .15).all()
    mag = 31.4 - 2.5 * np.log10(v.nearest_nJy) - v.zp_mag
    z = v.relative_mag.to_numpy()
    np.testing.assert_allclose(mag - np.median(mag), z, rtol=0, atol=2e-9)
    t, y = d.mjd_utc.to_numpy(), d.f146_mag.to_numpy()
    x = v.mjd.to_numpy()
    detector = v.url.str.extract(r'_(wfi\d+)_', expand=False)
    assert detector.notna().all()
    direction = SkyCoord(RA, DEC, unit='deg').cartesian.xyz.value
    seconds = s[['x', 'y', 'z']].to_numpy() @ direction / 299792.458

    def bary(mjd):
        return (Time(mjd, format='mjd', scale='utc').tdb.mjd
                + np.interp(mjd, s.ephem_time, seconds) / DAY)

    # 1018 starts, 1006 already includes half the effective exposure.
    T = bary(t + (66.41188 + 3.16247) / (2 * DAY))
    X = bary(x + 3.16247 / (2 * DAY))
    E = np.median(T[(t > 61362) & (y > 22.65)])
    print('1006 P98 minus P02 in mag', round(np.ptp(np.percentile(z, [2, 98])), 7))
    print('Late center (BJD TDB minus 2400000.5)', round(E, 7))
    return t, T, y, E, X, z, x < 61354, detector.to_numpy()


def rms(values):
    return np.sqrt(np.mean(values**2))


def profile(time, flux, width):
    return PchipInterpolator(time, median_filter(flux, size=width, mode='nearest'),
                             extrapolate=False)


def register(t, T, flux, center):
    early = t < 61362
    t1, t2, f1 = T[early], T[~early], flux[early]
    template = profile(t2, flux[~early], 5)
    # Check the local robust fit against all shifts with full data overlap.
    lags = np.linspace(t2[0] - t1[0], t2[-1] - t1[-1], 6001)
    trial = template(np.clip(lags[:, None] + t1, t2[0], t2[-1]))
    errs = np.mean((trial - f1)**2, axis=1)**.5
    best = lags[errs.argmin()]
    print('Full-overlap copy scan, lag and RMS, best RMS at least .01 d away',
          round(best, 7), round(errs.min(), 7), round(errs[abs(lags - best) >= .01].min(), 7))
    middle = (t1[0] + t1[-1]) / 2
    init = np.array([12.423, 1., 1., 0., 0.])
    bounds = np.array([[12.39, .55, .65, -.05, -.2], [12.48, 1.5, 1.5, .05, .2]])

    def residual(params, idx):
        lag, scale, stretch, offset, slope = params
        u = center + (t1[idx] + lag - center) / stretch
        model = 1 + scale * (template(u) - 1) + offset + slope * (t1[idx] - middle)
        return f1[idx] - model

    rows = []
    last = t[early] > 61361.90
    models = {'copy': [0], 'baseline': [0, 3], 'depth': [0, 1, 3], 'free': [0, 1, 2, 3, 4]}
    for start in (61361.675, 61361.84, 61361.90):
        use = t[early] > start
        for name, active in models.items():
            def expand(p):
                params = init.copy()
                params[active] = p
                return params
            opt = least_squares(lambda p: residual(expand(p), use), init[active],
                                bounds=bounds[:, active], loss='soft_l1', f_scale=.015)
            assert opt.success
            p = expand(opt.x)
            rows.append([start, name, *p, rms(residual(p, use)), rms(residual(p, last))])
    cols = 'from_mjd model spacing_d scale stretch offset slope rms rms_last'.split()
    fits = pd.DataFrame(rows, columns=cols)
    print('Nominal spacing and model range in days', round(fits.spacing_d.iloc[0], 7),
          np.round([fits.spacing_d.min(), fits.spacing_d.max()], 7))
    for end in (61361.915, 61361.925, 61361.935, 61361.945):
        train = t[early] < end
        def error(lag, ix):
            return rms(residual([lag, 1, 1, 0, 0], ix))
        fit = minimize_scalar(lambda lag: error(lag, train), method='bounded',
                              bounds=(12.40, 12.45), options={'xatol': 1e-8})
        print('Withheld samples, lag, prediction RMS', sum(~train), round(fit.x, 6),
              round(error(fit.x, ~train), 6))
    return fits


def max_range(data, groups, trim=0):
    out = []
    for group in groups:
        a = data[..., group]
        if trim:
            a = np.sort(a, axis=-1)[..., trim:-trim]
        out.append(np.ptp(a, axis=-1))
    return np.max(out, axis=0)


def group_rms(data, groups, omit_one=False):
    counts = np.array([g.sum() for g in groups])
    ss = np.stack([np.var(data[..., g], axis=-1) * g.sum() for g in groups])
    if omit_one:
        den = (counts.sum() - counts).reshape((len(groups),) + (1,) * (data.ndim - 1))
        return np.sqrt(((ss.sum(axis=0) - ss) / den).min(axis=0))
    return np.sqrt(ss.sum(axis=0) / counts.sum())


def second_range(data, groups):
    # Maximum range left if the most discrepant detector/visit is discarded.
    ranges = np.stack([np.ptp(data[..., g], axis=-1) for g in groups])
    return np.sort(ranges, axis=0)[-2]


def test_clocks(spacing, T, flux, E, X, z, visit, detector, density=1):
    late = T > 61362
    assert T[late].min() < E - .40 and E + .40 < T[late].max()
    labels = np.array([f'{i}/{j}' for i, j in zip(visit, detector)])
    groups = [labels == k for k in np.unique(labels) if sum(labels == k) > 1]
    visits = [visit, ~visit]
    print('Repeated visit/detector group sizes', [sum(g).item() for g in groups])
    print('Observed max ranges for visits, trimmed visits and detector groups, flat RMS',
          np.round([max_range(z, visits), max_range(z, visits, 2),
                    max_range(z, groups), group_rms(z, groups)], 8))
    print('Observed second-largest group range and smallest flat RMS omitting a group',
          np.round([second_range(z, groups), group_rms(z, groups, omit_one=True)], 8))
    rows = []
    for n in CYCLES:
        periods = np.linspace(12.400, 12.445, 100*density+1)[:, None, None] / n
        phase = (X - E) - np.linspace(-.010, .010, 80*density+1)[None, :, None]
        delta = phase - np.rint(phase / periods) * periods
        if n not in (13, 14):
            assert abs(delta).max() < .40
        for width in (5, 13):
            template = profile(T[late], flux[late], width)
            pred = 21.61 - 2.5 * np.log10(template(E + np.clip(delta, -.40, .40)))
            diff = pred - z
            vals = [max_range(pred, visits), max_range(pred, visits, 2), max_range(pred, groups),
                    max_range(diff, groups), group_rms(diff, groups), second_range(pred, groups),
                    group_rms(diff, groups, omit_one=True)]
            rows.append([n, spacing/n, width] + [q.min() for q in vals])
    names = ('n nominal_d filter visit trim2 visit_detector residual_range '
             'residual_rms second_range omit_rms').split()
    result = pd.DataFrame(rows, columns=names)
    assert np.isfinite(result.to_numpy()).all()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalogs', type=Path, help='Optional directory of 61 original L4 files')
    parser.add_argument('--dense', action='store_true', help='Check a finer grid of 201 x 161 trials')
    parser.add_argument('--write', action='store_true', help='Regenerate alignment.csv and tests.csv')
    args = parser.parse_args()
    t, T, y, E, X, z, visit, detector = inputs(args.catalogs)
    flux = 10**(-.4 * (y - 21.61))
    fits = register(t, T, flux, E)
    tests = test_clocks(fits.spacing_d.iloc[0], T, flux, E, X, z, visit, detector)
    print(tests.round(6).to_string(index=False))
    if args.dense:
        dense = test_clocks(fits.spacing_d.iloc[0], T, flux, E, X, z, visit, detector, density=2)
        print('Maximum absolute changes on finer grid')
        print((dense-tests).abs().max().round(7))
    if args.write:
        fits.to_csv(HERE / 'alignment.csv', index=False, float_format='%.9f')
        tests.to_csv(HERE / 'tests.csv', index=False, float_format='%.9f')


if __name__ == '__main__':
    main()
