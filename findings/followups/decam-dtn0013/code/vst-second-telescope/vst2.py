"""vst2: second look at known moving objects in raw VST/OmegaCAM pictures. Shares no code with vst.py.

  python vst2.py 0013:oct [...]      results in $VST_DIR/second/out/ (raw files in $VST_DIR/raw, flats in $VST_DIR/flat, Gaia tables $VST_DIR/gaia_oct.tsv and gaia_nov.tsv)

Way of working (other than in the first program at every step):
  1. one detector at a time: overscan by a low-order line, twilight flat as a trimmed mean, sky from a mesh with stars left out, spline
  2. plate solution from the picture to the sky (cubic), stars centred by a parabola through the logarithm of the smoothed peak
  3. star pattern (PSF) measured from the stars of the picture, not a Gaussian
  4. difference picture by crossed convolution, filter in Fourier space (Zackay, Ofek and Gal-Yam 2016, ApJ 830, 27), the trail of the object in 10 minutes included
  5. every picture stays on its own pixels; the filtered maps are read at the predicted places; empty places are the same set of places shifted together"""
import glob, json, os, sys, warnings, numpy as np
from astropy.io import fits
from scipy import ndimage as nd
from scipy.interpolate import RectBivariateSpline
from numpy.fft import rfft2, irfft2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import eph2
warnings.filterwarnings('ignore')
VST = os.environ.get('VST_DIR', '.') + '/'; RAW = VST + 'raw/'; FLAT = VST + 'flat/'; HERE = VST + 'second/'; SC = 0.21343; H = 380       # half size of the working area in pixels
os.makedirs(HERE + 'cal', exist_ok=True); os.makedirs(HERE + 'out', exist_ok=True)
FILES = dict(oct=sorted(glob.glob(RAW + 'OMEGA.2024-10-*.fits.fz')), nov=sorted(glob.glob(RAW + 'OMEGA.2024-11-*.fits.fz'))); FL = dict(oct='2024-10-03', nov='2024-11-29')

def ccd(path, e):
    """overscan taken away, electrons; bad = saturated"""
    with fits.open(path, memmap=False) as h: d = h[e].data.astype(np.float64); hd = h[e].header
    y = np.arange(4100); o = d[:4100, 2102:2140].mean(1); c = np.polynomial.chebyshev.Chebyshev.fit(y, o, 5); k = abs(o - c(y)) < 4 * np.std(o - c(y)); c = np.polynomial.chebyshev.Chebyshev.fit(y[k], o[k], 5)
    s = d[:4100, 48:2096]; return (s - c(y)[:, None]) * 2.26, s > 58000, hd
def flat(tag, e):
    f = HERE + 'cal/flat_%s_%02d.npy' % (tag, e)
    if not os.path.exists(f):
        A = np.stack([(lambda q: (q / np.mean(q[1000:3000, 500:1500])).astype(np.float32))(ccd(p, e)[0]) for p in sorted(glob.glob(FLAT + 'OMEGA.%s*.fits.fz' % FL[tag]))]); A.sort(0); z = A[1:-1].mean(0); t = f + '%d.npy' % os.getpid(); np.save(t, z); os.replace(t, f)
    return np.load(f)
def mesh(d, bad, b=100):
    """sky: mesh of clipped means, bicubic spline"""
    ny, nx = d.shape[0] // b, d.shape[1] // b; q = np.where(bad, np.nan, d)[:ny * b, :nx * b].reshape(ny, b, nx, b).swapaxes(1, 2).reshape(ny, nx, -1)[:, :, ::3]
    for _ in range(6): m = np.nanmedian(q, 2, keepdims=True); s = np.nanstd(q, 2, keepdims=True); q = np.where((q > m + 2 * s) | (q < m - 3 * s), np.nan, q)
    m = np.nanmean(q, 2); m = np.where(np.isfinite(m), m, np.nanmedian(m)); m = nd.median_filter(m, 3); s = float(np.nanmedian(np.nanstd(q, 2)))
    f = RectBivariateSpline((np.arange(ny) + .5) * b, (np.arange(nx) + .5) * b, m, kx=3, ky=3, s=0); return f(np.arange(d.shape[0]) + .5, np.arange(d.shape[1]) + .5), s
_g = {}
def gaia(tag):
    if tag not in _g:
        A = []
        for l in open(VST + 'gaia_%s.tsv' % tag):
            if l[:1].isdigit(): v = [float(x) if x.strip() else np.nan for x in l.rstrip('\n').split('\t')]; A.append(v)
        A = np.array(A); yr = (2024.76 if tag == 'oct' else 2024.91) - 2016.0; pa, pd = np.nan_to_num(A[:, 2]), np.nan_to_num(A[:, 3]); c = A[:, 5] - A[:, 6]
        _g[tag] = dict(ra=A[:, 0] + pa * yr / 3.6e6 / np.cos(np.radians(A[:, 1])), de=A[:, 1] + pd * yr / 3.6e6, G=A[:, 4], c=c, g=A[:, 4] - 0.2199 + 0.6365 * c + 0.1548 * c ** 2 - 0.0064 * c ** 3)
    return _g[tag]
def plane(ra, de, a, b):
    """gnomonic projection about a, b (degrees); arcsec"""
    ra, de, a, b = np.radians(ra), np.radians(de), np.radians(a), np.radians(b); n = np.array([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de) * np.ones_like(ra)]); z = np.array([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)]); E = np.array([-np.sin(a), np.cos(a), 0]); N = np.cross(z, E); w = np.tensordot(z, n, 1); return np.tensordot(E, n, 1) / w * 206264.806, np.tensordot(N, n, 1) / w * 206264.806
def cube(x, y): x = x / 1000.; y = y / 1000.; return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y, x ** 3, x * x * y, x * y * y, y ** 3], -1)
def stars(d, bad, s):
    """peaks of the smoothed picture and their centres (parabola through the logarithm)"""
    z = nd.gaussian_filter(np.where(bad, 0, d), 1.7); lim = 9 * s / (2 * np.sqrt(np.pi) * 1.7); p = (z > lim) & (z == nd.maximum_filter(z, 11)) & ~nd.binary_dilation(bad, iterations=6); p[:12] = p[-12:] = False; p[:, :12] = p[:, -12:] = False
    y, x = np.nonzero(p); L = np.log(np.maximum(np.stack([z[y, x - 1], z[y, x], z[y, x + 1], z[y - 1, x], z[y + 1, x]]), 1e-3)); dx = (L[0] - L[2]) / (L[0] + L[2] - 2 * L[1]) / 2; dy = (L[3] - L[4]) / (L[3] + L[4] - 2 * L[1]) / 2; k = (abs(dx) < 1) & (abs(dy) < 1); return x[k] + dx[k], y[k] + dy[k], z[y, x][k]
def solve(d, bad, s, hd, tag, a, b):
    """cubic from pixels to the plane about (a, b); returns forward coefficients, inverse coefficients, list of stars used, scatter in arcsec"""
    G = gaia(tag); u, v = plane(G['ra'], G['de'], hd['CRVAL1'], hd['CRVAL2']); gx = u / 3600 / hd['CD1_1'] + hd['CRPIX1'] - 49; gy = v / 3600 / hd['CD2_2'] + hd['CRPIX2'] - 1; ok = (gx > -250) & (gx < 2300) & (gy > -250) & (gy < 4350) & (G['G'] > 16) & (G['G'] < 20.9); I = np.nonzero(ok)[0]; gx, gy = gx[I], gy[I]; X, Y = plane(G['ra'][I], G['de'][I], a, b)
    x, y, f = stars(d, bad, s); o = np.argsort(-f)[:500]; x, y, f = x[o], y[o], f[o]; D = (x[:, None] - gx[None]).ravel(); E = (y[:, None] - gy[None]).ravel(); best = None
    # the shift between header and sky: the 6-pixel box that holds most pairs
    k = (abs(D) < 240) & (abs(E) < 240); h, p, q = np.histogram2d(D[k], E[k], bins=160, range=[[-240, 240]] * 2); h = h[:-1, :-1] + h[1:, :-1] + h[:-1, 1:] + h[1:, 1:]; i, j = np.unravel_index(h.argmax(), h.shape); sx, sy = p[i + 1], q[j + 1]
    r = 6.0; px, py = gx + sx, gy + sy
    for n in range(6):
        dd = np.hypot(x[:, None] - px[None], y[:, None] - py[None]); j = dd.argmin(1); m = dd[np.arange(len(x)), j] < r; A = cube(x[m], y[m]); w = np.ones(m.sum(), bool)
        A = A[:, :3] if n < 2 else A
        for _ in range(8):
            cu, cv = np.linalg.lstsq(A[w], X[j[m]][w], rcond=None)[0], np.linalg.lstsq(A[w], Y[j[m]][w], rcond=None)[0]; e = np.hypot(A @ cu - X[j[m]], A @ cv - Y[j[m]]); w = e < max(3 * np.median(e[w]), .03)
        gxx, gyy = np.meshgrid(np.linspace(-100, 2150, 40), np.linspace(-100, 4200, 60)); T = cube(gxx.ravel(), gyy.ravel())[:, :A.shape[1]]; U, V = T @ cu, T @ cv; B = cube(U, V); ix, iy = np.linalg.lstsq(B, gxx.ravel(), rcond=None)[0], np.linalg.lstsq(B, gyy.ravel(), rcond=None)[0]; px, py = cube(X, Y) @ ix, cube(X, Y) @ iy; r = 3.0
    ii = I[j[m]][w]; return dict(cu=cu, cv=cv, ix=ix, iy=iy, x=x[m][w], y=y[m][w], g=G['g'][ii], G=G['G'][ii], c=G['c'][ii], rms=float(np.sqrt(np.mean(e[w] ** 2) / 2)), n=int(w.sum()), shift=(float(sx), float(sy)))
def topix(w, X, Y): q = cube(np.asarray(X, float), np.asarray(Y, float)); return q @ w['ix'], q @ w['iy']
R = 14
def psf(d, bad, x, y, k):
    """median of the star pictures brought to the middle of a pixel and to the same light; also the light of each star"""
    P = []; 
    for a, b in zip(x[k], y[k]):
        i, j = int(round(a)), int(round(b))
        if not (R + 3 < i < d.shape[1] - R - 4 and R + 3 < j < d.shape[0] - R - 4) or bad[j - R:j + R + 1, i - R:i + R + 1].any(): continue
        c = nd.shift(d[j - R - 2:j + R + 3, i - R - 2:i + R + 3], (j - b, i - a), order=3, mode='nearest')[2:-2, 2:-2]; yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; r = np.hypot(yy, xx); c = c - np.median(c[r > R - 2.5]); t = c[r < 7].sum()
        if t > 0 and c.max() == c[R - 1:R + 2, R - 1:R + 2].max(): P.append(c / t)
    if len(P) < 5: return None
    z = np.median(P, 0); yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; r = np.hypot(yy, xx); z = np.maximum(z, 0) * np.clip((R - r) / 4, 0, 1); return z / z.sum()
def light(d, bad, x, y, P):
    """light of stars by a fit of the pattern"""
    out = []
    for a, b in zip(x, y):
        i, j = int(round(a)), int(round(b))
        if not (9 < i < d.shape[1] - 10 and 9 < j < d.shape[0] - 10) or bad[j - 6:j + 7, i - 6:i + 7].any(): out.append(np.nan); continue
        Q = nd.shift(P, (b - j, a - i), order=3, mode='constant')[R - 8:R + 9, R - 8:R + 9]; c = d[j - 8:j + 9, i - 8:i + 9]; A = np.stack([Q.ravel(), np.ones(Q.size)], 1); out.append(np.linalg.lstsq(A, c.ravel(), rcond=None)[0][0])
    return np.array(out)
def area(path, tag, a, b, X0, Y0):
    """the detectors of one exposure that see the area around the plane position X0, Y0 (arcsec about a, b)"""
    out = []
    with fits.open(path) as h: hs = [h[e].header for e in range(1, 33)]; m = h[0].header['MJD-OBS'] + 300 / 86400.
    for e in range(1, 33):
        hd = hs[e - 1]; x = X0 / 3600 / hd['CD1_1'] + (plane(np.array([a]), np.array([b]), hd['CRVAL1'], hd['CRVAL2'])[0][0]) / 3600 / hd['CD1_1'] + hd['CRPIX1'] - 49; y = Y0 / 3600 / hd['CD2_2'] + (plane(np.array([a]), np.array([b]), hd['CRVAL1'], hd['CRVAL2'])[1][0]) / 3600 / hd['CD2_2'] + hd['CRPIX2'] - 1
        if not (-H - 140 < x < 2048 + H + 140 and -H - 140 < y < 4100 + H + 140): continue
        d, bad, hd = ccd(path, e); f = flat(tag, e); bad |= (f < .5) | (f > 1.6) | ~np.isfinite(f); d = d / np.where(bad, 1, f); d[bad] = np.median(d[~bad][::50]); s, sd = mesh(d, nd.binary_dilation(bad, iterations=3)); d = d - s; w = solve(d, bad, sd, hd, tag, a, b)
        if w['n'] < 15 or w['rms'] > .06: out.append(dict(e=e, bad=(w['n'], w['rms']))); continue
        k = (w['G'] > 17.6) & (w['G'] < 20.4); P = psf(d, bad, w['x'], w['y'], k)
        if P is None: out.append(dict(e=e, bad='no pattern')); continue
        F = light(d, bad, w['x'], w['y'], P); q = k & (F > 0) & (w['c'] > .5) & (w['c'] < 2.0); z = np.median(-2.5 * np.log10(F[q]) - w['g'][q]); zs = 1.4826 * np.median(abs(-2.5 * np.log10(F[q]) - w['g'][q] - z)); out.append(dict(e=e, d=d.astype(np.float32), bad=bad, w=w, P=P, sd=sd, f25=float(10 ** (-.4 * (25 + z))), zs=float(zs), nz=int(q.sum())))
    return dict(path=path, mjd=m, night=os.path.basename(path)[6:16], parts=out)
def resample(q, X, Y):
    """picture of one exposure at the plane positions X, Y in units of a star of g = 25; nan where it has nothing"""
    z = np.full(X.shape, np.nan, np.float32)
    for p in q['parts']:
        if 'd' not in p: continue
        x, y = topix(p['w'], X.ravel(), Y.ravel()); x, y = x.reshape(X.shape), y.reshape(X.shape); ok = (x > 4) & (x < 2043) & (y > 4) & (y < 4095)
        if not ok.any(): continue
        i0, i1, j0, j1 = int(max(x[ok].min() - 8, 0)), int(x[ok].max() + 9), int(max(y[ok].min() - 8, 0)), int(y[ok].max() + 9); c = p['d'][j0:j1, i0:i1]; v = nd.map_coordinates(c, [y[ok] - j0, x[ok] - i0], order=3, mode='nearest') / p['f25']; b = nd.map_coordinates(nd.binary_dilation(p['bad'][j0:j1, i0:i1]).astype(np.float32), [y[ok] - j0, x[ok] - i0], order=1) > .02; v[b] = np.nan; t = z[ok]; z[ok] = np.where(np.isfinite(v), v, t)
    return z
def pad(P, n):
    z = np.zeros((n, n)); r = P.shape[0] // 2; z[:P.shape[0], :P.shape[0]] = P; return np.roll(z, (-r, -r), (0, 1))
def score(q, p, tmpl, vel, XY0):
    """one exposure on its own pixels around the object: crossed convolution with the template, filter in Fourier space. Returns map of light (g = 25 units) and its error, both on the pixels, with the way from the plane to the map"""
    x0, y0 = topix(p['w'], XY0[0], XY0[1]); i0, j0 = int(round(float(x0))) - H, int(round(float(y0))) - H; n = 2 * H; yy, xx = np.mgrid[j0:j0 + n, i0:i0 + n]; C = cube(xx.ravel().astype(float), yy.ravel().astype(float)); X, Y = (C @ p['w']['cu']).reshape(n, n), (C @ p['w']['cv']).reshape(n, n)
    S = np.full((n, n), np.nan); a0, a1, b0, b1 = max(j0, 0), min(j0 + n, 4100), max(i0, 0), min(i0 + n, 2048)
    if a1 - a0 < 60 or b1 - b0 < 60: return None
    S[a0 - j0:a1 - j0, b0 - i0:b1 - i0] = np.where(p['bad'][a0:a1, b0:b1], np.nan, p['d'][a0:a1, b0:b1]) / p['f25']
    L = [resample(t, X, Y) for t in tmpl]; v = np.array([np.nanmedian(abs(l - np.nanmedian(l))) if np.isfinite(l).mean() > .3 else np.inf for l in L]) ** 2; L = np.stack(L); med = np.nanmedian(L, 0); W = np.isfinite(L) / v[:, None, None]; far = abs(L - med) > 5 * np.sqrt(v)[:, None, None] * 1.4826 + .25 * abs(med); W[far] = 0; T = np.nansum(np.where(W > 0, L, 0) * W, 0) / np.maximum(W.sum(0), 1e-30); T[W.sum(0) == 0] = np.nan
    # pattern of the template: the patterns of its pictures (each from the stars of a whole detector) added with the same weights
    om = np.where(np.isfinite(v), 1 / v, 0); PT = sum(o_ * max((z for z in t['parts'] if 'd' in z), key=lambda z: z['nz'])['P'] for o_, t in zip(om, tmpl) if o_ > 0) / om.sum()
    sS = 1.4826 * np.nanmedian(abs(S - np.nanmedian(S))); sT = 1.4826 * np.nanmedian(abs(T - np.nanmedian(T)))
    # cosmic rays: pixels far above both the template and their own neighbourhood smoothed by the pattern
    m0 = ~np.isfinite(S) | ~np.isfinite(T); s0, t0 = np.where(m0, 0, S), np.where(m0, 0, T); lap = s0 - nd.median_filter(s0, 5); cr = (lap > 5.5 * sS) & (s0 - t0 > 5.5 * sS + .5 * abs(t0)) & (nd.maximum_filter(t0, 5) < 8 * sS); cr = nd.binary_dilation(cr, iterations=1); s0 = np.where(cr, nd.median_filter(np.where(cr, t0, s0), 7), s0)
    bright = nd.binary_dilation(nd.gaussian_filter(t0, 1.5) > .20, iterations=4); blank = m0 | bright; s0 = np.where(blank, 0, s0); t0 = np.where(blank, 0, t0)       # stars brighter than about g = 23 are cut out of both pictures (0.20 = peak of a star of that light with 1.1" seeing)
    vx, vy = vel; J = p['w']; e = 1e-2; gx, gy = topix(J, XY0[0] + vx * np.linspace(-300, 300, 13), XY0[1] + vy * np.linspace(-300, 300, 13)); PS = p['P']; trail = sum(nd.shift(np.pad(PS, 4), (b - y0, a - x0), order=3) for a, b in zip(gx, gy)) / 13
    fS, fT, fP, fTr = rfft2(s0 - 0), rfft2(t0), rfft2(pad(PS, n)), rfft2(pad(trail, n)); fPT = rfft2(pad(PT, n)); V = sS ** 2 * abs(fPT) ** 2 + sT ** 2 * abs(fP) ** 2; D = fS * fPT - fT * fP; good = V > 1e-4 * V.max(); K = np.where(good, np.conj(fTr * fPT) / np.where(good, V, 1), 0)
    m = irfft2(K * D, (n, n)); unit = irfft2(K * fTr * fPT, (n, n))[0, 0]; A = m / unit; hole = nd.uniform_filter((blank | cr).astype(float), 9); A[hole > .35] = np.nan; A[:R] = A[-R:] = np.nan; A[:, :R] = A[:, -R:] = np.nan; A -= np.nanmedian(A); er = 1.4826 * np.nanmedian(abs(A)); return dict(A=A, er=float(er), i0=i0, j0=j0, w=p['w'], fwhm=float(2 * np.sqrt((PS > PS.max() / 2).sum() / np.pi) * SC), fwhmT=float(2 * np.sqrt((PT > PT.max() / 2).sum() / np.pi) * SC), sS=float(sS), sT=float(sT), cr=int(cr.sum()))
def read(m, X, Y):
    x, y = topix(m['w'], X, Y); x, y = x - m['i0'], y - m['j0']; A = m['A']; ok = np.isfinite(A); v = nd.map_coordinates(np.where(ok, A, 0), [y, x], order=1, mode='constant'); c = nd.map_coordinates(ok.astype(float), [y, x], order=1, mode='constant'); return np.where(c > .99, v, np.nan)
def run(k, tag, pool, seed=7):
    F = FILES[tag]; T = np.array([fits.getheader(p, 0)['MJD-OBS'] + 300 / 86400. for p in F]); q = eph2.place(k, T); a, b = float(q[:, 0].mean()), float(q[:, 1].mean()); X, Y = plane(q[:, 0], q[:, 1], a, b); N = np.array([os.path.basename(p)[6:16] for p in F]); res = dict(object='DTN' + k, tag=tag, nights={}); maps = {}
    for g in sorted(set(N)):
        I = np.nonzero(N == g)[0]; X0, Y0 = float(X[I].mean()), float(Y[I].mean()); Q = list(pool.map(_area, [(p, tag, a, b, X0, Y0) for p in F])); info = [[(p['e'], p.get('bad') if 'd' not in p else (round(p['w']['rms'], 3), p['w']['n'], round(p['f25']), round(p['zs'], 3), round(p['sd'], 1))) for p in t['parts']] for t in Q]
        tm = [t for t, n in zip(Q, N) if n != g]; job = []
        for i in I:
            vx, vy = np.polyfit((T[I] - T[i]) * 86400, X[I], 1)[0], np.polyfit((T[I] - T[i]) * 86400, Y[I], 1)[0]
            for p in Q[i]['parts']:
                if 'd' in p:
                    x, y = topix(p['w'], X[i], Y[i])
                    if -60 < x < 2108 and -60 < y < 4160: job.append((i, p['e'], (Q[i], p, tm, (vx, vy), (X[i], Y[i]))))
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(4) as tp: M = list(tp.map(lambda j: (j[0], j[1], score(*j[2])), job))
        M = [m for m in M if m[2] is not None]; del Q, tm, job; maps[g] = M; res['nights'][g] = dict(pictures=[(int(i), int(e), round(m['fwhm'], 2), round(m['fwhmT'], 2), round(m['er'], 3), m['cr']) for i, e, m in M], info=info)
        if not M: res['nights'][g].update(S=None, why='outside the detectors'); continue
        rng = np.random.default_rng(seed); st = 0.09; r = .45; o = np.arange(-5, 6) * st; ox, oy = np.meshgrid(o, o); near = np.hypot(ox, oy) <= r + 1e-9; ox, oy = ox[near], oy[near]
        def stack(dx, dy):
            """dx, dy: arrays of shifts; weighted sum over the pictures, S = light / error"""
            A = {}; 
            for i, e, m in M:
                v = read(m, X[i] + dx, Y[i] + dy); w = np.where(np.isfinite(v), 1 / m['er'] ** 2, 0); s, t = A.get(i, (0, 0)); A[i] = (np.where(t > 0, s, np.nan_to_num(v) * w), np.where(t > 0, t, w))      # one detector per picture
            n = sum(t for _, t in A.values()); s = sum(s for s, _ in A.values()); full = sum(max(1 / m['er'] ** 2 for j, _, m in M if j == i) for i in A); return np.where(n > .6 * full, s / np.maximum(n, 1e-30), np.nan), np.where(n > .6 * full, np.sqrt(n), np.nan), {i: (s, t) for i, (s, t) in A.items()}
        P = []; tries = 0
        while len(P) < 500 and tries < 40000:
            d = rng.uniform(-72, 72, 2); tries += 1
            if np.hypot(*d) < 3.5 or any(abs(d[0] - z[0]) < 2.2 and abs(d[1] - z[1]) < 2.2 for z in P): continue
            f, s, _ = stack(np.array([d[0]]), np.array([d[1]]))
            if np.isfinite(f[0]): P.append(d)
        P = np.array(P); GX, GY = P[:, 0][:, None] + ox[None], P[:, 1][:, None] + oy[None]; f, s, _ = stack(GX, GY); S = f * s; c = np.argmin(np.hypot(ox, oy)); mid, sd = np.nanmedian(S[:, c]), 1.4826 * np.nanmedian(abs(S[:, c] - np.nanmedian(S[:, c]))); E = np.nanmax((S - mid) / sd, 1)
        f, s, each = stack(ox, oy); s1 = (f * s - mid) / sd; out = res['nights'][g]; out.update(empty_places=int(len(P)), width=round(float(sd), 3), middle=round(float(mid), 3), empty_S=[round(float(v_), 2) for v_ in (S[:, c] - mid) / sd])
        if np.isfinite(s1).any() and np.isfinite(s1[c]):
            j = int(np.nanargmax(s1)); out.update(S_at_place=round(float(s1[c]), 2), S=round(float(s1[j]), 2), off=[round(float(ox[j]), 2), round(float(oy[j]), 2)], g=round(float(25 - 2.5 * np.log10(max(f[j], 1e-3))), 2), g_err=round(float(1.0857 / max(s1[j], .1)), 2), as_bright=int((E >= s1[j]).sum()), highest_empty=round(float(E.max()), 2), S25=round(float(s[c] / sd), 2))
            L = [(i, float(v[0][j] / v[1][j]) if v[1][j] > 0 else None, float(1 / np.sqrt(v[1][j]) * sd) if v[1][j] > 0 else None) for i, v in sorted(each.items())]; out['each'] = [(i, None if a_ is None else round(a_, 2), None if b_ is None else round(b_, 2)) for i, a_, b_ in L]
            z = [(a_, b_) for _, a_, b_ in L if a_ is not None]
            if len(z) > 2:
                w = np.array([1 / b_ ** 2 for _, b_ in z]); v = np.array([a_ for a_, _ in z]); lead = v * w; q_ = int(np.argmax(lead)); m_ = np.arange(len(v)) != q_; out['S_without_best'] = round(float((v[m_] * w[m_]).sum() / np.sqrt(w[m_].sum())), 2); mean = (v * w).sum() / w.sum(); out['chi2'] = [round(float((w * (v - mean) ** 2).sum()), 1), len(v) - 1]
        else: out['S'] = None; out['why'] = 'covered by a star, a bad column or the edge'
    return res, maps, (X, Y, T, N)
def _area(a): return area(*a)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    import time
    with ProcessPoolExecutor(4) as pool:
        for z in sys.argv[1:]:
            t = time.time(); k, tag = z.split(':'); r, maps, _ = run(k, tag, pool); json.dump(r, open(HERE + 'out/%s_%s.json' % (k, tag), 'w'), indent=1, default=str); print(z, '%.0f s' % (time.time() - t))
            for g, n in r['nights'].items(): print('  ', g, {a: b for a, b in n.items() if a not in ('info', 'pictures', 'empty_S')}); print('      pictures (number, detector, seeing, seeing of the template, error, cosmic pixels):', n['pictures'])
            print('   detectors:', r['nights'][sorted(r['nights'])[0]]['info'], flush=True)
