"""Post-selection validation. B0–B2 are VSX EA benchmarks, C0–C12 are Gaia field
positions (omit duplicate C10). Cache MAST images in the working directory.
Scores are relative BLS depth S/N, not Gaussian significance."""
import os, subprocess
from concurrent.futures import ThreadPoolExecutor
import matplotlib
matplotlib.use('Agg')
import numpy as np, zipfile, io, json, glob
from astropy.io import fits
from astropy.wcs import WCS
from astropy.timeseries import BoxLeastSquares
from scipy.ndimage import median_filter

def read(k):
    with zipfile.ZipFile(k + '.zip') as z:
        a = fits.open(io.BytesIO(z.read(z.namelist()[0])))
    return a

def lc(k, pos):
    a = read(k)
    xy = WCS(a[2].header).all_world2pix([pos], 0)[0]
    y, x = np.indices((11, 11))
    r = np.hypot(x - xy[0], y - xy[1])
    z = a[1].data
    f = z['FLUX'].astype(float)
    t = z['TIME']
    v = (f[:, r < 2.5] - np.nanmedian(f[:, r > 4], axis=1)[:, None]).sum(axis=1)
    j = (z['QUALITY'] == 0) & np.isfinite(t + v) & (v > 0)
    t, v = (t[j], v[j])
    w = v / median_filter(v, size=145) - 1
    ok = abs(w) < 0.6
    return (t[ok], w[ok])

def search(t, w):
    noise = 1.4826 * np.median(abs(w - np.median(w)))
    model = BoxLeastSquares(t, w, dy=noise)
    res = model.autopower([0.04, 0.08, 0.12, 0.16], minimum_period=0.7, maximum_period=7, frequency_factor=2, objective='snr')
    i = res.power.argmax()
    return [float(res[key][i]) for key in ('period', 'depth', 'depth_snr', 'transit_time', 'duration')]
import matplotlib.pyplot as plt
P = 3.236933

def process(k, shift=0):
    k2 = k == 'K2'
    a = fits.open('pixels.gz') if k2 else read('p' + k)
    z = a[1].data
    ok = (z['QUALITY'] == 0) & np.isfinite(z['TIME'])
    if k2:
        ok &= np.isfinite(z['POS_CORR1'] + z['POS_CORR2'])
    t = z['TIME'][ok] + (a[1].header['BJDREFI'] - 2457431.5514)
    f = z['FLUX'][ok].astype(float)
    x0, y0 = WCS(a[2].header).all_world2pix([[20.890296, 2.724701]], 0)[0]
    y, x = np.indices(f.shape[1:])
    r = np.hypot(x - x0, y - y0)
    f -= np.nanmedian(f[:, r > 4], axis=1)[:, None, None]
    f = np.nan_to_num(f)
    q = np.c_[z['POS_CORR1'][ok], z['POS_CORR2'][ok]]

    def calc(shift):
        u = t - shift
        n = np.rint(u / P)
        dt = u - P * n
        base = []
        diff = []
        cycle = []
        for m in np.unique(n):
            mid = np.where((n == m) & (abs(dt) < 0.023))[0]
            if len(mid) == 0:
                continue
            b = (n == m) & (abs(dt) > 0.085) & (abs(dt) < 0.21)
            if not b[dt < 0].any() or not b[dt > 0].any():
                continue
            if k2:
                idx = np.where((abs(dt) > 0.09) & (abs(t - np.rint(t / (P / 2)) * P / 2) > 0.09))[0]
                pred = []
                for i in mid:
                    delta = q[idx] - q[i]
                    ix = np.argsort(np.sum(delta ** 2, axis=1) + ((t[idx] - t[i]) * 0.0007) ** 2)[:45]
                    X, Y = delta[ix].T
                    mat = np.c_[np.ones(len(X)), X, Y, X * X, X * Y, Y * Y]
                    pred.append(np.einsum('i,ijk->jk', np.linalg.pinv(mat)[0], f[idx[ix]]))
                ref = np.mean(pred, axis=0)
            else:
                ref = (np.median(f[b & (dt < 0)], axis=0) + np.median(f[b & (dt > 0)], axis=0)) / 2
            base.append(ref)
            diff.append(ref - np.mean(f[mid], axis=0))
            cycle.append(m)
        return (np.array(base), np.array(diff), np.array(cycle))
    stack = np.mean if k2 else np.median

    def centroid(b):
        h = b * (r < 3)
        return np.array([(h * x).sum(), (h * y).sum()]) / h.sum()
    b, d, n = calc(shift)

    def summarize(j):
        h = stack(b[j], axis=0)
        g = stack(d[j], axis=0)
        mask = r < 3
        return np.r_[g[mask].sum() / h[mask].sum(), centroid(g) - centroid(h), np.corrcoef(g[mask], h[mask])[0, 1]]
    rng = np.random.default_rng(33)
    vals = summarize(n == n)
    errs = np.std([summarize(rng.integers(len(n), size=len(n))) for _ in range(500)], axis=0)
    shifts = []
    for off in np.linspace(0.25, 1.35, 18):
        l, o, _ = calc(off)
        shifts.append(stack(o, axis=0)[r < 3].sum() / stack(l, axis=0)[r < 3].sum())
    h = stack(b, axis=0)
    g = stack(d, axis=0)
    print(k, len(n), 'depth dx dy correlation', vals, 'scatter', errs, 'odd even', summarize(n % 2 == 1)[0], summarize(n % 2 == 0)[0], 'max absolute control', max(abs(np.array(shifts))), 'star', centroid(h), 'WCS', x0, y0)
    return (h, g, centroid(h), centroid(g))
coords = {'B0': [20.14013, 2.76297], 'B1': [21.79147, 0.44516], 'B2': [18.56654, 4.43989], 'C0': [21.008092729798616, 2.6695164434183507], 'C1': [20.770634636811188, 2.622707038090283], 'C2': [21.039659348981104, 2.5407865111324957], 'C3': [21.090523471245913, 2.5457749374280967], 'C4': [21.169496279884015, 3.013510727056526], 'C5': [20.590021105364396, 2.4486690288899626], 'C6': [20.505665885326756, 2.5578517984365736], 'C7': [20.51611181236623, 2.4727330520204287], 'C8': [20.864493550331993, 2.235508392382443], 'C9': [21.37686813533195, 2.4209024827988435], 'C10': [21.376947792777543, 2.420872489119068], 'C11': [20.306621542147546, 2.5921666829190246], 'C12': [20.24883291658814, 2.588718235825943]}
del coords['C10']

def get(k):
    ra, dec = coords.get(k, (20.890296, 2.724701))
    sector = k[1:] if k.startswith('p') else '42'
    url = f'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={ra:.6f}&dec={dec:.6f}&x=11&y=11&units=px&sector={sector}'
    if not zipfile.is_zipfile(k + '.zip'):
        subprocess.run(['curl', '-fsSL', '--retry', '2', url, '-o', k + '.zip'], check=True)
with ThreadPoolExecutor(3) as pool:
    list(pool.map(get, [*coords, 'p42', 'p43', 'p70']))
if not os.path.exists('pixels.gz'):
    subprocess.run(['curl', '-fsSL', 'https://archive.stsci.edu/missions/k2/target_pixel_files/c8/220300000/04000/ktwo220304223-c08_lpd-targ.fits.gz', '-o', 'pixels.gz'], check=True)
if __name__ == '__main__':
    fig, ax = plt.subplots(2, 4, figsize=(11, 6), layout='constrained')
    for i, k in enumerate(['K2', '42', '43', '70']):
        h, g, c, d = process(k)
        ax[0, i].set_title('K2 Campaign 8' if not i else 'TESS ' + k)
        for j, img in enumerate([h, g]):
            a = ax[j, i]
            a.imshow(img, origin='lower', vmin=-0.03 * img.max(), cmap='magma', interpolation='nearest')
            a.plot(*c, 'o', ms=13, mfc='none', mec='cyan')
            if j:
                a.plot(*d, '+', ms=9, color='lime')
            a.set_xticks([])
            a.set_yticks([])
    ax[0, 0].set_ylabel('Outside eclipse')
    ax[1, 0].set_ylabel('Light lost in eclipse')
    fig.suptitle('BD+01 254    /    Cyan circle marks the star. Green cross marks the eclipse centroid.\nEach stamp uses its own brightness scale. K2 pixels span 3.98″ and TESS pixels span 21″.')
    fig.savefig('localization.png', dpi=145)
for k in ['42', '43', '70']:
    process(k, P / 2)
for k, pos in {**coords, 'p42': [20.890296, 2.724701]}.items():
    t, w = lc(k, pos)
    dt = (t + 2457000 - 2457431.5514 + P / 2) % P - P / 2
    dep = np.median(w[(abs(dt) > 0.09) & (abs(dt) < 0.2)]) - np.median(w[abs(dt) < 0.023])
    print(k, 'period depth score epoch duration', search(t, w), 'fixed depth', dep)
print('VSX comparison', [[20.14013, 2.76297, 'KQ Psc', 'EA', '1.462048'], [21.79147, 0.44516, 'ASASSN-V J012709.95+002642.6', 'EA', '5.24186'], [18.56654, 4.43989, 'ASAS J011416+0426.4', 'EA', '2.478000']])
day = np.floor(t - t.min())

def null(seed):
    rng = np.random.default_rng(seed)
    v = np.concatenate([np.roll(w[day == d], rng.integers(sum(day == d))) for d in np.unique(day)])
    return search(t, v)
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as pool:
        a = np.array(list(pool.map(null, range(200))))
    np.savetxt('null.csv', a, delimiter=',', header='period,depth,snr,epoch,duration')
    print(np.percentile(a[:, 2], [50, 95, 100]), np.max(a[:, 1]))
