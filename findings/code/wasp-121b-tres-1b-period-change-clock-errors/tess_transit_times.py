"""Measures one WASP-121 b transit time per TESS sector from the public SPOC 2-minute light curves.

usage: python3 tess_transit_times.py [folder] [--inject]
The seven light curves (about 2 MB each) are read from the folder, or downloaded there from MAST if missing.
Needs numpy, scipy, astropy and batman-package. Writes tess_sector_times_new.csv in the same folder and
compares it with tess_sector_times.csv next to this script.

Method: every transit is cut out with 1.5 hours of baseline on each side and gets its own straight-line trend.
All transits share one shape (depth, scaled orbit size, impact parameter, two limb-darkening terms).
Each sector then gets a single time offset. Its error is the larger of the white-noise error and the
residual-shift ("prayer bead") error. With --inject, fake transits with known offsets are added to the same
light curves away from the real ones, to see how far the recovered times scatter compared with their errors.
"""
import csv, os, sys, urllib.request
import numpy as np, batman
from astropy.io import fits
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ['tess2019006130736-s0007-0000000022529346-0131-s_lc.fits', 'tess2020351194500-s0033-0000000022529346-0203-s_lc.fits',
         'tess2021014023720-s0034-0000000022529346-0204-s_lc.fits', 'tess2023018032328-s0061-0000000022529346-0250-s_lc.fits',
         'tess2024353092137-s0087-0000000022529346-0284-s_lc.fits', 'tess2025014115807-s0088-0000000022529346-0285-s_lc.fits',
         'tess2026277215959-s0109-0000000022529346-0311-s_lc.fits']
MAST = 'https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/'
DAY = 86400.0
P, T0 = 1.274924762, 1661.563783          # days; T0 is BJD_TDB - 2457000, the scale of the TIME column
T14 = 2.89 / 24                           # transit duration, days
HALF = min(T14 + 1.5 / 24, 0.47 * P)      # half width of each cut-out
LD = np.array([0.45 ** 2, 0.5 * 0.25 / 0.45])   # starting limb darkening (q1, q2), also used as a loose prior


def model(t, tc, shape):
    rp, a, b, q1, q2 = shape
    m = batman.TransitParams()
    m.t0, m.per, m.rp, m.a, m.ecc, m.w = tc, P, rp, a, 0, 90
    m.inc = np.degrees(np.arccos(np.clip(b / a, 0, 1)))
    m.limb_dark, m.u = 'quadratic', [2 * np.sqrt(q1) * q2, np.sqrt(q1) * (1 - 2 * q2)]
    return batman.TransitModel(m, t, supersample_factor=5, exp_time=120 / DAY).light_curve(m)


def with_trend(x, flux, curve):
    """The transit curve times its best straight line."""
    A = np.column_stack([curve, x * curve])
    return A @ np.linalg.lstsq(A, flux, rcond=None)[0]


def load(folder, phase=0.0, half=HALF, fake=None):
    """Cut-outs centred on the given orbital phase; fake = (shape, offsets) adds a transit there."""
    cuts = []                             # (sector, epoch, expected mid-time, time, flux)
    for name in FILES:
        path = os.path.join(folder, name)
        if not os.path.exists(path):
            urllib.request.urlretrieve(MAST + name, path)
        with fits.open(path) as h:
            d, sector = h[1].data, int(h[0].header['SECTOR'])
            ok = (d['QUALITY'] == 0) & np.isfinite(d['PDCSAP_FLUX']) & np.isfinite(d['TIME'])
            t = d['TIME'][ok].astype(float)
            f = (d['PDCSAP_FLUX'][ok] / np.nanmedian(d['PDCSAP_FLUX'][ok])).astype(float)
        for E in range(int(np.floor((t[0] - T0) / P)), int(np.ceil((t[-1] - T0) / P)) + 1):
            c = T0 + (E + phase) * P
            m = np.abs(t - c) < half
            inside = np.sum(np.abs(t - c) < 0.5 * T14 + 0.01)
            if inside >= 0.75 * (T14 + 0.02) * 720 and np.sum(t[m] < c - T14 / 2) >= 10 and np.sum(t[m] > c + T14 / 2) >= 10:
                extra = 1.0 if fake is None else model(t[m], c + fake[1][sector], fake[0])
                cuts.append((sector, E, c, t[m], f[m] * extra))
    return cuts


def clip(cuts, shape, shift):
    out = []
    for s, E, c, t, f in cuts:
        r = f - with_trend(t - c, f, model(t, c + shift[s], shape))
        keep = np.abs(r) < 4 * 1.4826 * np.median(np.abs(r - np.median(r)))
        out.append((s, E, c, t[keep], f[keep]))
    return out


def fit_shape(cuts, shape, shift):
    """Folds all transits, removes their trends, averages into 2-minute bins and fits the common shape."""
    for _ in range(4):
        X, Y, W = [], [], []
        for s, E, c, t, f in cuts:
            m = model(t, c + shift[s], shape)
            full = with_trend(t - c, f, m)
            X.append(t - c - shift[s]); Y.append(f / (full / m)); W.append(np.full(len(t), 1 / np.std(f - full) ** 2))
        X, Y, W = map(np.concatenate, (X, Y, W))
        k = np.unique(np.round(X * 720).astype(int), return_inverse=True)[1]
        w = np.bincount(k, W); x = np.bincount(k, W * X) / w; y = np.bincount(k, W * Y) / w

        def res(p):
            return np.r_[(y - model(x, p[7], p[:5]) * (p[5] + p[6] * x)) * np.sqrt(w), (p[3:5] - LD) / [0.08, 0.1]]
        q = least_squares(res, np.r_[shape, 1, 0, 0], x_scale=[.01, 1, .1, .1, .1, 1e-4, 1e-3, 1e-3],
                          bounds=([.01, 1.5, 0, .001, .001, .9, -1, -.02], [.3, 20, 1.1, .999, .999, 1.1, 1, .02]))
        shape = q.x[:5]
    return shape


def fit_sector(cuts, shape, ref):
    """One time offset for all transits of a sector. Returns offset and error in days."""
    noise = [np.std(np.diff(f)) / 2 ** 0.5 for *_, f in cuts]

    def res(d):
        return np.concatenate([(f - with_trend(t - c, f, model(t, ref(E) + d, shape))) / n for (_, E, c, t, f), n in zip(cuts, noise)])
    d = (least_squares(lambda p: res((p[0] - 100) * 1e-3), [100], x_scale=0.1, diff_step=1e-3).x[0] - 100) * 1e-3
    slope = (res(d + 1e-4) - res(d - 1e-4)) / 2e-4
    r, ss = res(d), np.sum(slope ** 2)
    white = np.std(r) / ss ** 0.5
    bead = np.std(np.fft.irfft(np.conj(np.fft.rfft(slope)) * np.fft.rfft(r), len(r)) / ss)
    return d, max(white, bead)


def inject(folder, shape, sectors):
    """Scatter of recovered minus injected times, in units of the quoted errors."""
    rng, pulls = np.random.default_rng(7), []
    half = min(HALF, 0.28 * P - 0.5 * T14 - 0.01)     # keeps the real transit out of the cut-out
    for phase in (0.28, 0.72):
        true = {s: rng.uniform(-300, 300) / DAY for s in sectors}
        cuts = clip(load(folder, phase, half, (shape, true)), shape, true)
        for s in sectors:
            d, e = fit_sector([c for c in cuts if c[0] == s], shape, lambda E: T0 + (E + phase) * P)
            pulls.append((d - true[s]) / e)
    print('injection test: %d sector times, rms of (recovered - true) / error = %.2f' % (len(pulls), np.mean(np.square(pulls)) ** 0.5))


def main(folder, run_injection=False):
    cuts = load(folder)
    sectors = sorted({c[0] for c in cuts})
    shape = np.r_[0.1225, 3.80, 0.10, LD]
    shift = dict.fromkeys(sectors, 0.0)
    ref = lambda E: T0 + P * E
    for step in range(3):
        for s in sectors:
            shift[s] = fit_sector([c for c in cuts if c[0] == s], shape, ref)[0]
        if step == 0:
            cuts = clip(cuts, shape, shift)
        shape = fit_shape(cuts, shape, shift)
    print('shape (radius ratio, a/R, impact, q1, q2):', np.round(shape, 4), ' transits:', len(cuts))
    old = {r['sector']: r for r in csv.DictReader(open(os.path.join(HERE, 'tess_sector_times.csv')))}
    rows = []
    for s in sectors:
        mine = [c for c in cuts if c[0] == s]
        d, e = fit_sector(mine, shape, ref)
        E = int(round(np.mean([c[1] for c in mine])))
        rows.append((s, E, ref(E) + d + 2457000, e))
        o = old[str(s)]
        print('sector %3d  epoch %5d  %2d transits  BJD_TDB %.6f +- %.1f s   minus the csv: %+.1f s'
              % (s, E, len(mine), rows[-1][2], e * DAY, (rows[-1][2] - float(o['bjd_tdb']) - (E - int(o['epoch'])) * P) * DAY))
    with open(os.path.join(folder, 'tess_sector_times_new.csv'), 'w') as f:
        f.write('sector,epoch,bjd_tdb,err_d\n' + ''.join('%d,%d,%.6f,%.6f\n' % r for r in rows))
    if run_injection:
        inject(folder, shape, sectors)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--inject']
    main(args[0] if args else '.', '--inject' in sys.argv)
