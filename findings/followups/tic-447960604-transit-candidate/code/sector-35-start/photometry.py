"""From the TESS cut-outs (run fetch.sh first) to the five tables read by measure.py.
Run: uv run --with numpy,astropy python photometry.py [folder with s8/ s9/ ..., default work]"""
import sys, glob, csv, warnings, numpy as np, astropy.units as u; from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
from astropy.coordinates import SkyCoord, EarthLocation; from astropy.utils import iers; from common import *
warnings.filterwarnings('ignore'); iers.conf.auto_download = False; FOLDER = sys.argv[1] if len(sys.argv) > 1 else 'work'; RADII = (1.0, 1.4, 1.8)
R = list(csv.DictReader(open('stars.csv'))); ra, de, G = (np.array([float(r[k]) for r in R]) for k in ('ra', 'dec', 'G'))
star = SkyCoord(ra[0] * u.deg, de[0] * u.deg); centre = EarthLocation.from_geocentric(0, 0, 0, u.m)

class Sector:
    def __init__(s, n):
        s.h = fits.open(glob.glob(f'{FOLDER}/s{n}/*.fits')[0], memmap=True); d = s.h[1].data; s.t = np.array(d['TIME'], float); s.c = np.array(d['TIMECORR'], float); s.q = np.array(d['QUALITY'], int)
        s.good = np.where((s.q == 0) & np.isfinite(s.t))[0]; s.x, s.y = WCS(s.h[2].header).all_world2pix(ra, de, 0)
    def cut(s, lo, hi):
        """Light of every star that stands alone, in three soft-edged circles, for the good images between lo and hi; sky = tilted plane through dark pixels 3 to 11 pixels away."""
        g = s.good[(s.t[s.good] > lo) & (s.t[s.good] < hi)]; C = np.array(s.h[1].data['FLUX'][g[0]:g[-1] + 1], np.float32)[g - g[0]].astype(float); C[:, np.isnan(C).all(0)] = 0; ok = np.isfinite(C).all((1, 2)); g, C = g[ok], C[ok]
        C = np.moveaxis(C, 0, 2); ny, nx = C.shape[:2]; yy, xx = np.mgrid[:ny, :nx]; med = np.median(C, 2); on = med > 5; near = np.full((ny, nx), 99.); x, y = s.x, s.y      # pixels past the detector edge read about 0 (sector 89)
        for a in np.where((G < 15.5) & (x > -4) & (x < nx + 4) & (y > -4) & (y < ny + 4))[0]: near = np.minimum(near, np.hypot(xx - x[a], yy - y[a]))
        ids, L = [], []
        for k in np.where((G < 15.3) & (x > 5) & (x < nx - 6) & (y > 5) & (y < ny - 6))[0]:
            if k and ((np.hypot(x - x[k], y - y[k]) < 2.2) & (G < G[k] + 1) & (np.arange(len(G)) != k)).any(): continue
            d = np.hypot(xx - x[k], yy - y[k]); S = (d > 3) & (d < 11) & (near > 2) & on
            if not on[d < 3].all() or S.sum() < 20: continue
            S &= med < np.percentile(med[S], 45); p = np.linalg.pinv(np.c_[np.ones(S.sum()), xx[S] - x[k], yy[S] - y[k]]) @ C[S]; l = []
            for r in RADII:
                w = np.clip(r + .5 - d, 0, 1); m = w > 0; l.append(((C[m] - np.c_[np.ones(m.sum()), xx[m] - x[k], yy[m] - y[k]] @ p) * w[m][:, None]).sum(0))
            if min(np.median(l, 1)) <= 0: continue
            ids.append(k); L.append(np.array(l) / np.median(l, 1)[:, None])
            if k == 0: s.stamp = (C, p, int(round(x[0])), int(round(y[0])))
        raw = Time(s.t[g] - s.c[g] + 2457000, format='jd', scale='tdb'); t = s.t[g] - s.c[g] + raw.light_travel_time(star, 'barycentric', location=centre).to_value(u.day)      # corrected for this star
        return t, np.array(ids), np.array(L).transpose(1, 0, 2)
def ten(t, L):                                                                        # 200-second images to 10-minute means
    i = np.unique(np.floor((t - t[0]) * 144 + 1e-6).astype(int), return_inverse=True)[1]; n = np.bincount(i); return np.bincount(i, t) / n, np.array([[np.bincount(i, v) / n for v in a] for a in L])

if __name__ == '__main__':
    stops, dips, hours = [], [], []; WINDOWS = {9: (1565.3, 1567.3), 89: (3745.9, 3747.0), 110: (4368.8, 4370.5), 8: (1521.95, 1523.8), 36: (2285.2, 2286.9), -110: (4356.8, 4358.35)}
    for n in (8, 9, 35, 36, 62, 89, 110):
        s = Sector(n); T = s.t[s.good]
        for e in [T[i] for i in np.where(np.diff(T) > .25)[0]] + [T[-1]]:             # every data stop: the last 0.77 day before it, same recipe as measure.py uses for the drop
            t, ids, L = s.cut(e - .77, e + .001)
            if t[-1] - t[0] < .6: continue
            fit, end, like = t < t[-1] - .125, t > t[-1] - .09, np.abs(G[ids] - G[0]) < 1.4
            D = np.array([[rest(Y[k], design(t, shared(Y, like, k, 3), 0), fit)[end].mean() * 1e3 for Y in L] for k in range(len(ids))]); stops += [[n, f'{t[-1]:.3f}', i] + [f'{v:.1f}' for v in d] for i, d in zip(ids, D)]
            if n == 35 and abs(e - 2267.145) < .01:
                with open('sector35_end.csv', 'w') as f:
                    f.write('radius_px,btjd,' + ','.join(f's{i}' for i in ids) + '\n'); f.writelines(f'{r},{t[j]:.5f},' + ','.join(f'{v:.4f}' for v in L[a][:, j]) + '\n' for a, r in enumerate(RADII) for j in range(len(t)))
                C, p, ix, iy = s.stamp; h = 2; yy, xx = np.mgrid[iy - h:iy + h + 1, ix - h:ix + h + 1]; F = C[iy - h:iy + h + 1, ix - h:ix + h + 1].reshape(25, -1) - np.c_[np.ones(25), xx.ravel() - s.x[0], yy.ravel() - s.y[0]] @ p
                with open('sector35_pixels.csv', 'w') as f:
                    k = [i for i in np.where((np.hypot(s.x - s.x[0], s.y - s.y[0]) < 1) & (G < 16.6))[0] if i]; f.write('# target at pixel %.3f %.3f of this 5 x 5 square; other stars within 1 pixel brighter than G 16.6: %s\n' % (s.x[0] - ix + h, s.y[0] - iy + h, '; '.join(f'G {G[i]:.1f} at {s.x[i] - ix + h:.3f} {s.y[i] - iy + h:.3f}' for i in k)))
                    f.write('btjd,' + ','.join(f'y{a}x{b}' for a in range(5) for b in range(5)) + '\n'); f.writelines(f'{t[j]:.5f},' + ','.join(f'{v:.1f}' for v in F[:, j]) + '\n' for j in range(len(t)))
        for key, (lo, hi) in WINDOWS.items():
            if abs(key) == n:
                t, ids, L = s.cut(lo, hi); t, L = ten(t, L) if n > 80 else (t, L); row = np.full((len(t), len(R)), np.nan); row[:, ids] = L[1].T; dips += [[n, f'{v:.5f}'] + list(r) for v, r in zip(t, row)]
        for lo in np.arange(T[0], T[-1], 2.):                                         # whole sector in 2-day pieces, hourly means: the target, the G 13.0 variable star 1.1 arcmin away (star 7), and similar stars
            t, ids, L = s.cut(lo - 1e-6, lo + 2) if ((T >= lo) & (T < lo + 2)).sum() > 3 else ([], [], []); k = list(ids).index(7) if 7 in ids else None
            if k is None: continue
            f = L[1] * 1.; like = np.abs(G[ids] - G[0]) < 1.4; like[[0, k]] = False; i = np.floor((t - T[0]) * 24 + 1e-6).astype(int); m = np.median(f[like], 0)
            hours += [[n, f'{lo:.2f}', f'{t[i == j].mean():.4f}', f'{(f[0] / m)[i == j].mean():.4f}', f'{(f[k] / m)[i == j].mean():.4f}'] for j in np.unique(i)]
        print('sector', n, 'done', flush=True)
    with open('stops.csv', 'w') as f: f.write('sector,last_image_btjd,star,change_r1.0_ppt,change_r1.4_ppt,change_r1.8_ppt\n'); f.writelines(','.join(map(str, r)) + '\n' for r in stops)
    with open('hourly.csv', 'w') as f: f.write('sector,piece_start,btjd,target,star7\n'); f.writelines(','.join(map(str, r)) + '\n' for r in hours)
    use = [i for i in range(len(R)) if any(np.isfinite(r[2 + i]) for r in dips)]
    with open('dips.csv', 'w') as f: f.write('sector,btjd,' + ','.join(f's{i}' for i in use) + '\n'); f.writelines(f'{r[0]},{r[1]},' + ','.join('' if np.isnan(r[2 + i]) else f'{r[2 + i]:.4f}' for i in use) + '\n' for r in dips)
