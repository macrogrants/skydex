"""Forced look at known moving objects in raw VST/OmegaCAM images (g, 600 s), 2024: a telescope that was never used to find them.

calib(path, ext)        overscan, twilight flat, electrons, sky taken out, mask of saturated and bad pixels
solve(im, hdr, gaia)    cubic plate solution on Gaia DR3 stars, seeing and zero point (g from Gaia colours, Riello et al. 2021)
patch(...)              one common grid of the sky for all exposures (no filter on the way: cubic interpolation)
look(...)               template from the OTHER nights is taken away, exposures are added along the predicted motion, weighted matched filter;
                        S at the predicted place, best place within the search radius, and the same at random empty places of the same patch"""
import glob, json, math, os, sys, warnings, numpy as np
from astropy.io import fits
from scipy import ndimage as nd
warnings.filterwarnings('ignore')
R = os.environ.get('VST_DIR', '.') + '/'; PX = 0.2134; X0, X1, Y1 = 48, 2096, 4100     # data part of a CCD
def raw(p, e):
    with fits.open(p, memmap=False) as h: q = h[e]; d = q.data.astype(np.float32); H = q.header
    o = np.median(d[:, X1 + 4:], 1); o = nd.median_filter(o, 101, mode='nearest'); s = d[:Y1, X0:X1]; return s - o[:Y1, None], s >= 60000, H
def flat(night, e):
    f = R + 'flat/ff_%s_%02d.npy' % (night, e)
    if not os.path.exists(f):
        L = []
        for p in sorted(glob.glob(R + 'flat/OMEGA.%s*.fits.fz' % night)): d = raw(p, e)[0]; L.append(d / np.median(d[200:-200, 100:-100]))
        assert len(L) >= 3, 'no flats'; z = np.median(L, 0).astype(np.float32); z[(z < .5) | (z > 1.6)] = np.nan; t = f + '.%d.npy' % os.getpid(); np.save(t, z); os.replace(t, f)
    return np.load(f)
def sky(d, m, b=128):
    ny, nx = d.shape[0] // b, d.shape[1] // b; G = np.empty((ny, nx), np.float32); S = np.empty((ny, nx), np.float32)
    for j in range(ny):
        for i in range(nx):
            v = d[j * b:(j + 1) * b, i * b:(i + 1) * b][~m[j * b:(j + 1) * b, i * b:(i + 1) * b]]; v = v[::3]
            if len(v) < 500: G[j, i] = S[j, i] = np.nan; continue
            for _ in range(5): c = np.median(v); s = 1.4826 * np.median(abs(v - c)); v = v[abs(v - c) < 3 * s]
            G[j, i] = 2.5 * np.median(v) - 1.5 * np.mean(v); S[j, i] = s
    G = np.where(np.isfinite(G), G, np.nanmedian(G)); G = nd.median_filter(G, 3); y = (np.arange(d.shape[0]) + .5) / b - .5; x = (np.arange(d.shape[1]) + .5) / b - .5
    B = nd.map_coordinates(G, np.meshgrid(y, x, indexing='ij'), order=1, mode='nearest'); return B, float(np.nanmedian(S))
def calib(p, e, night):
    d, m, H = raw(p, e); f = flat(night, e); d = d / f * float(H.get('HIERARCH ESO DET OUT1 CONAD') or 2.1); m = m | ~np.isfinite(d); d[m] = np.nanmedian(d); B, s = sky(d, m); return (d - B).astype(np.float32), nd.binary_dilation(m, iterations=2), H, s
_G = {}
def gaia(tag):
    if tag not in _G:
        L = [l.split('\t') for l in open(R + 'gaia_%s.tsv' % tag) if l[:1].isdigit()]; f = lambda v: float(v) if v.strip() else np.nan; a = np.array([[f(v) for v in l] for l in L]); dt = 2024.8 - 2016.0; pm = np.nan_to_num(a[:, 2:4]); a[:, 0] += pm[:, 0] * dt / 3.6e6 / np.cos(np.radians(a[:, 1])); a[:, 1] += pm[:, 1] * dt / 3.6e6
        c = a[:, 5] - a[:, 6]; g = a[:, 4] - (0.2199 - 0.6365 * c - 0.1548 * c ** 2 + 0.0064 * c ** 3); _G[tag] = np.c_[a[:, 0], a[:, 1], a[:, 4], g, c]
    return _G[tag]
def tan(ra, de, r0, d0):
    r, d, a, b = map(np.radians, (ra, de, r0, d0)); c = np.sin(b) * np.sin(d) + np.cos(b) * np.cos(d) * np.cos(r - a); return np.degrees(np.cos(d) * np.sin(r - a) / c) * 3600, np.degrees((np.cos(b) * np.sin(d) - np.sin(b) * np.cos(d) * np.cos(r - a)) / c) * 3600
def terms(u, v, n): return np.stack([u ** i * v ** j for i in range(n + 1) for j in range(n + 1 - i)], -1)
def centroid(d, x, y, s=1.9, r=6):
    """Gaussian-weighted centre and brightness of a star near x, y"""
    for _ in range(4):
        i, j = int(round(x)), int(round(y))
        if not (r + 1 < i < d.shape[1] - r - 2 and r + 1 < j < d.shape[0] - r - 2): return None
        yy, xx = np.mgrid[j - r:j + r + 1, i - r:i + r + 1]; c = d[j - r:j + r + 1, i - r:i + r + 1]; w = np.exp(-.5 * ((xx - x) ** 2 + (yy - y) ** 2) / s ** 2); t = (w * c).sum()
        if t <= 0: return None
        dx = 2 * (w * c * (xx - x)).sum() / t; dy = 2 * (w * c * (yy - y)).sum() / t; x += np.clip(dx, -1.5, 1.5); y += np.clip(dy, -1.5, 1.5)
    q = (w * c * ((xx - x) ** 2 + (yy - y) ** 2)).sum() / t / 2; return x, y, t, q
def solve(d, m, H, tag, s):
    """pixel = polynomial(tangent plane). Returns the function sky -> pixel, seeing (sigma in pixels), zero point of a Gaussian matched filter, rms."""
    G = gaia(tag); r0, d0 = H['CRVAL1'], H['CRVAL2']; u, v = tan(G[:, 0], G[:, 1], r0, d0); x = H['CRPIX1'] - 1 - X0 + u / 3600 / H['CD1_1']; y = H['CRPIX2'] - 1 + v / 3600 / H['CD2_2']; k = (x > -300) & (x < d.shape[1] + 300) & (y > -300) & (y < d.shape[0] + 300) & (G[:, 2] < 20.8) & (G[:, 2] > 16.5); x, y, u, v, G = x[k], y[k], u[k], v[k], G[k]
    z = nd.gaussian_filter(np.where(m, 0, d), 1.8); n = 1.4826 * np.median(abs(z[::7, ::7])); pk = (z == nd.maximum_filter(z, 9)) & (z > 12 * n); py, px = np.where(pk); fl = z[py, px]; o = np.argsort(-fl)[:400]; px, py = px[o], py[o]
    dx = (px[:, None] - x[None]).ravel(); dy = (py[:, None] - y[None]).ravel(); q = (abs(dx) < 250) & (abs(dy) < 250); h, a, b = np.histogram2d(dx[q], dy[q], bins=125, range=[[-250, 250]] * 2); h = nd.uniform_filter(h, 3) * 9; i, j = np.unravel_index(h.argmax(), h.shape); ox, oy = a[i] + 2, b[j] + 2
    U, V = u / 1800, v / 1800; ex, ey = x + ox, y + oy; tol = 9.
    for it, deg in enumerate((1, 1, 2, 3, 3)):
        C = [centroid(d, *(lambda t: (px[t], py[t]))(np.argmin((px - a) ** 2 + (py - b) ** 2))) if ((px - a) ** 2 + (py - b) ** 2).min() < tol ** 2 else None for a, b in zip(ex, ey)] if it in (0, 1, 2) else C
        ok = np.array([c is not None for c in C]); P = np.array([c[:4] if c else (0,) * 4 for c in C]); T = terms(U, V, deg); good = ok.copy()
        for _ in range(6):
            cx, *_r = np.linalg.lstsq(T[good], P[good, 0], rcond=None); cy, *_r = np.linalg.lstsq(T[good], P[good, 1], rcond=None); rx, ry = P[:, 0] - T @ cx, P[:, 1] - T @ cy; e = np.hypot(rx, ry); lim = max(.35, 3 * 1.4826 * np.median(e[good])) if it > 1 else 4.; good = ok & (e < lim)
        ex, ey = T @ cx, T @ cy; tol = 3.
    rms = float(np.sqrt(np.mean(e[good] ** 2) / 2)) * PX; star = good & (G[:, 2] > 17.8) & (G[:, 2] < 20.2); sg = float(np.sqrt(np.median(P[star, 3]) * 2 * 1.0)) if star.sum() else np.nan
    # Gaussian weight of 1.9 px: the weighted second moment q gives the true width 1/s_true^2 = 1/q - 1/1.9^2
    q = float(np.median(P[star, 3])); st = 1 / math.sqrt(max(1 / q - 1 / 1.9 ** 2, .05)); return dict(r0=r0, d0=d0, cx=cx, cy=cy, deg=3, n=int(good.sum()), rms=rms, sig=st, good=good, G=G, xy=P[:, :2], off=(ox, oy))
def topix(w, ra, de): u, v = tan(np.asarray(ra, float), np.asarray(de, float), w['r0'], w['d0']); T = terms(u / 1800, v / 1800, w['deg']); return T @ w['cx'], T @ w['cy']
def gauss(s, trail=(0, 0), r=9):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]; K = sum(np.exp(-.5 * ((x - a * trail[0]) ** 2 + (y - a * trail[1]) ** 2) / s ** 2) for a in np.linspace(-.5, .5, 9)); return (K / K.sum()).astype(np.float32)
def zero(d, m, w, s):
    """electrons in a matched filter for a star of g = 25, from the Gaia stars of this CCD"""
    K = gauss(w['sig']); A = nd.convolve(np.where(m, 0, d), K, mode='constant') / (K ** 2).sum(); G = w['G']; k = w['good'] & (G[:, 2] > 17.8) & (G[:, 2] < 20.3) & (G[:, 4] > .5) & (G[:, 4] < 1.8); x, y = w['xy'][k].T; f = nd.map_coordinates(A, [y, x], order=3); z = -2.5 * np.log10(np.maximum(f, 1)) - G[k, 3]; c = np.median(z); return 10 ** (-.4 * (25 + c)), float(1.4826 * np.median(abs(z - c))), int(k.sum())
def frames(tag): return sorted(glob.glob(R + 'raw/OMEGA.2024-1%s-*.fits.fz' % dict(oct='0', nov='1')[tag]))
def night(p): return dict(zip(('2024-10-04', '2024-10-05', '2024-11-28', '2024-11-29'), ('n1', 'n2', 'n3', 'n4')))[p.split('OMEGA.')[1][:10]]
FL = dict(oct='2024-10-03', nov='2024-11-29')
CR = None
def ccds():
    """rough outline of every CCD on the tangent plane (arcsec from the pointing), from the header of one file"""
    global CR
    if CR is None:
        with fits.open(frames('oct')[0]) as h: CR = {e: (h[e].header['CRPIX1'], h[e].header['CRPIX2'], h[e].header['CD1_1'], h[e].header['CD2_2'], h[e].header['CRVAL1'], h[e].header['CRVAL2']) for e in range(1, 33)}
    return CR
def one(a):
    """one exposure on the grid of the sky patch: image (e), weight 0 where nothing is measured"""
    p, tag, rc, dc, n = a; t = p.split('OMEGA.')[1][:-8]; out = np.zeros((n, n), np.float32); cov = np.zeros((n, n), bool); info = []; gx, gy = np.meshgrid((np.arange(n) - n // 2) * PX, (np.arange(n) - n // 2) * PX)
    with fits.open(p) as h: c1, c2 = h[1].header['CRVAL1'], h[1].header['CRVAL2']; mjd = h[0].header['MJD-OBS']; exp = h[0].header['EXPTIME']
    r, d = np.radians(rc), np.radians(dc); X, Y = np.radians(gx / 3600), np.radians(gy / 3600); den = np.cos(d) - Y * np.sin(d); RA = np.degrees(r + np.arctan2(X, den)); DE = np.degrees(np.arctan2((np.sin(d) + Y * np.cos(d)) * np.cos(np.arctan2(X, den)), den)); u, v = tan(RA, DE, c1, c2)
    for e, (a1, a2, d1, d2, *_c) in ccds().items():
        x = a1 - 1 - X0 + u / 3600 / d1 + 45; y = a2 - 1 + v / 3600 / d2 + 40
        if not ((x > -90) & (x < 2048 + 90) & (y > -90) & (y < Y1 + 90)).any(): continue
        im, m, H, s = calib(p, e, FL[tag]); w = solve(im, m, H, tag, s); f, sc, nz = zero(im, m, w, s)
        if w['rms'] > .06 or nz < 6: info.append(dict(e=e, bad=(w['rms'], nz))); continue
        x, y = topix(w, RA.ravel(), DE.ravel()); x = x.reshape(n, n); y = y.reshape(n, n); ok = (x > 3) & (x < im.shape[1] - 4) & (y > 3) & (y < im.shape[0] - 4); mm = nd.map_coordinates(m.astype(np.float32), [y[ok], x[ok]], order=1) > .01
        q = nd.map_coordinates(im, [y[ok], x[ok]], order=3).astype(np.float32); q[mm] = 0; k = np.where(ok); out[k] = np.where(mm, out[k], q); cov[k] |= ~mm; info.append(dict(e=e, f=f, s=s, sig=w['sig'], rms=w['rms'], n=w['n'], sc=sc))
    return t, mjd + exp / 2 / 86400, out, cov, info
def cut(name, tag, where, pool, n=1000):
    """all exposures of one field on one grid of the sky around the object, saved; where(mjd) -> ra, dec from an orbit that knows nothing of these nights"""
    F = frames(tag); T = np.array([0.5 * 600 / 86400 + float(fits.getheader(p, 0)['MJD-OBS']) for p in F]); ra, de = where(T); rc, dc = float(ra.mean()), float(de.mean()); Q = list(pool.map(one, [(p, tag, rc, dc, n) for p in F])); N = np.array([night(p) for p in F]); ok = np.array([any('f' in i for i in q[4]) for q in Q])
    f, s, sg = (np.array([np.mean([i[k] for i in q[4] if 'f' in i]) if o else np.nan for q, o in zip(Q, ok)]) for k in ('f', 's', 'sig')); x, y = tan(ra, de, rc, dc)
    np.savez(R + 'out/cut_%s_%s.npz' % (name, tag), I=np.stack([q[2] for q in Q]), C=np.packbits(np.stack([q[3] for q in Q]), axis=-1), f=f, s=s, sig=sg, ok=ok, T=T, N=N, x=x / PX + n // 2, y=y / PX + n // 2, info=json.dumps([q[4] for q in Q], default=str)); return name, tag, int(ok.sum())
def look(name, tag, radius, seed=1, bright=3., shift=(0, 0)):
    z = np.load(R + 'out/cut_%s_%s.npz' % (name, tag)); I = z['I']; n = I.shape[1]; C = np.unpackbits(z['C'], axis=-1)[..., :n].astype(bool); f, s, sg, ok, T, N, x, y = (z[k] for k in ('f', 's', 'sig', 'ok', 'T', 'N', 'x', 'y')); x = x + shift[0]; y = y + shift[1]
    W = (C * (f / s)[:, None, None] ** 2).astype(np.float32); W[~ok] = 0; J = I / f[:, None, None]; J[~ok] = 0                       # in units of a star with g = 25
    res = dict(name=name, field=tag, exposures=int(ok.sum()), f25=[None if not o else round(float(v), 0) for v, o in zip(f, ok)], fwhm=[None if not o else round(float(v) * 2.3548 * PX, 2) for v, o in zip(sg, ok)], nights={}); num = {}; den = {}; rng = np.random.default_rng(seed)
    for g in sorted(set(N)):
        a, b = np.where((N == g) & ok)[0], np.where((N != g) & ok)[0]
        if not len(a) or not len(b): continue
        t = np.average(J[b], axis=0, weights=np.maximum(W[b], 1e-12)); wt = W[b].sum(0); t[wt <= 0] = 0; m = (wt <= 0) | nd.binary_dilation(nd.gaussian_filter(t, 1.5) * np.sqrt(np.median(W[a][W[a] > 0])) * np.sqrt(4 * np.pi * 1.5 ** 2) / 1 > bright, iterations=2); A = np.zeros((n, n)); B = np.zeros((n, n))
        for i in a:
            j = i + 1 if i + 1 < len(T) and N[i + 1] == g else i - 1; vx, vy = (x[j] - x[i]) / (T[j] - T[i]) * 600 / 86400, (y[j] - y[i]) / (T[j] - T[i]) * 600 / 86400; K = gauss(sg[i], (vx, vy)); w = np.where(m, 0, 1 / (1 / np.maximum(W[i], 1e-12) + 1 / np.maximum(wt, 1e-12))).astype(np.float32); r0 = (J[i] - t) * np.sqrt(w); r0 = nd.uniform_filter(r0, 2) * 1.6; w[nd.binary_dilation(abs(r0) > 5, iterations=2)] = 0; d = (J[i] - t) * w       # cosmic rays: far brighter than the object can be in one exposure
            p = nd.convolve(d, K[::-1, ::-1], mode='constant'); q = nd.convolve(w, K[::-1, ::-1] ** 2, mode='constant'); sh = (y[i] - n // 2, x[i] - n // 2); A += nd.shift(p, (-sh[0], -sh[1]), order=1); B += np.maximum(nd.shift(q, (-sh[0], -sh[1]), order=1), 0)
        num[g], den[g] = A, B
    def judge(A, B, key):
        full = np.median(B[B > 0]) if (B > 0).any() else 0; S = np.where(B > .5 * full, A / np.sqrt(np.maximum(B, 1e-12)), np.nan); c = n // 2; e = 60; yy, xx = np.mgrid[:n, :n]; far = (np.hypot(yy - c, xx - c) > 40) & np.isfinite(S) & (yy > 80) & (yy < n - 80) & (xx > 80) & (xx < n - 80); v = S[far]; med = np.median(v); sd = 1.4826 * np.median(abs(v - med)); S = (S - med) / sd; r = max(int(math.ceil(radius / PX)), 1); near = np.hypot(yy - c, xx - c) <= max(radius / PX, 1.01); Z = np.where(near, S, np.nan)
        if not np.isfinite(S[c, c]): res['nights'][key] = dict(S=None, why='masked', cover=float(B[c, c] / full) if full else 0); return S
        k = np.nanargmax(Z); j, i = np.unravel_index(k, Z.shape); py, px = np.where(far); pick = rng.permutation(len(py))[:4000]; E = []; use = np.zeros((n, n), bool)
        for q in pick:
            a, b = py[q], px[q]
            if use[a, b]: continue
            use[max(a - 12, 0):a + 13, max(b - 12, 0):b + 13] = True; w = S[a - r:a + r + 1, b - r:b + r + 1][near[c - r:c + r + 1, c - r:c + r + 1]]
            if np.isfinite(w).all(): E.append(w.max())
            if len(E) >= 400: break
        E = np.array(E); g0 = 25 - 2.5 * np.log10(max(A[c, c] / B[c, c], 1e-3)); res['nights'][key] = dict(S0=round(float(S[c, c]), 2), S=round(float(S[j, i]), 2), off=[round(float((i - c) * PX), 2), round(float((j - c) * PX), 2)], g=round(float(g0), 2), S25=round(float(np.sqrt(B[c, c]) / sd), 1), empty=[int((E >= S[j, i]).sum()), len(E)], cover=round(float(B[c, c] / full), 2), noise=round(float(sd), 2)); return S
    M = {g: judge(num[g], den[g], g) for g in num}
    if len(num) > 1: M['all'] = judge(sum(num.values()), sum(den.values()), 'all')
    return res, M, J, W, (x, y, T, N)
