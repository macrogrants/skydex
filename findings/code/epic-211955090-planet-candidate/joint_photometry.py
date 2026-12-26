"""New photometry of EPIC 211955090 from the public K2 Campaign 5 pixel file: star, telescope and dip in one model.

The aperture flux is described by a Gaussian process per 25-day piece: white noise, slow brightness changes (Matern 3/2),
first- and second-order terms in the normalised pixel fluxes, and a smooth function of the roll position. Its settings
come from the marginal likelihood, without any knowledge of a transit. The script then measures the dip at the published
clock, and searches 1 to 19 days for the strongest period. Needs numpy, scipy and astropy; takes about two minutes.
Run: python joint_photometry.py
"""
import gzip, io, urllib.request
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.linalg import cholesky
from scipy.optimize import minimize

URL = "https://archive.stsci.edu/missions/k2/target_pixel_files/c5/211900000/55000/ktwo211955090-c05_lpd-targ.fits.gz"
P, T0 = 2.86541, 2309.5067          # days, BKJD = BJD_TDB - 2454833


def read_pixels():
    f = Path(__file__).with_name(URL.rsplit("/", 1)[1])
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(URL, timeout=120).read())
    with fits.open(io.BytesIO(gzip.decompress(f.read_bytes()))) as h:
        d, a, H = h[1].data, h[2].data, h[0].header
        x, y = WCS(h[2].header).all_world2pix([[H["RA_OBJ"], H["DEC_OBJ"]]], 0)[0]
        return dict(t=np.asarray(d["TIME"], float), cube=np.asarray(d["FLUX"], "f4"), q=np.asarray(d["QUALITY"], "i4"), p1=np.asarray(d["POS_CORR1"], "f4"),
                    p2=np.asarray(d["POS_CORR2"], "f4"), ap=a > 0, opt=(a & 2) > 0, xy=np.array([x, y]))


BAD = sum(1 << b for b in (0, 1, 2, 3, 4, 5, 6, 8, 11, 12, 13, 15, 16, 20))
def cd(t, f, n=4):
    m = np.array([np.median(f[max(0, i - 24):i + 25]) for i in range(len(f))]); r = f / m - 1; s = 1.4826 * np.median(abs(r)); r = np.clip(r, -4 * s, 4 * s); k = len(r) // n; return 1.4826 * np.median(abs(r[:n * k].reshape(k, n).mean(1)))
def shape(x, D):          # dip of unit depth averaged over the 29.4-min exposure, x = time from mid-dip (d)
    u = np.abs(x[..., None] + np.linspace(-.5, .5, 7) * .0204); return np.clip((D / 2 - u) / (.1 * D) + .5, 0, 1).mean(-1)
class Star:
    def __init__(s, Z, cuts=(), quick=70):
        t, C, q, ap = Z["t"], Z["cube"].astype(float), Z["q"], Z["ap"]; ok = np.isfinite(t) & (t > 0) & ((q & BAD) == 0) & np.isfinite(C[:, ap]).all(1) & np.isfinite(Z["p1"]) & np.isfinite(Z["p2"]); t, C = t[ok], np.nan_to_num(C[ok]); p = np.c_[Z["p1"][ok], Z["p2"][ok]].astype(float); p -= np.median(p, 0)
        far = np.hypot(*p.T) > 6 * np.median(np.hypot(*p.T)) + .3; t, C, p = t[~far], C[~far], p[~far]; ny, nx = ap.shape; yy, xx = np.mgrid[:ny, :nx]; d = np.hypot(xx - Z["xy"][0], yy - Z["xy"][1]); best = None
        for R in (0, 1.6, 2.2, 3, 4, 5.5):                    # aperture: smallest 2-h scatter after a quick pixel correction
            a = Z["opt"] & ap if R == 0 else ap & (d < R)
            if a.sum() < 4: continue
            y = C[:, a].sum(1)
            if np.median(y) <= 0 or y.min() < .3 * np.median(y): continue
            P = C[:, a] / y[:, None]; U, W, _ = np.linalg.svd(P - P.mean(0), full_matrices=False); U = U[:, :10]; m = np.array([np.median(y[max(0, i - 24):i + 25]) for i in range(len(y))]); r = y / m - 1; g = abs(r) < 5 * 1.4826 * np.median(abs(r)); w = np.linalg.lstsq(U[g], r[g], rcond=None)[0]; v = cd(t, y / (1 + U @ w))
            if best is None or v < best[0]: best = (v, R, a)
        s.R, a = best[1], best[2]; y = C[:, a].sum(1); s.npix = int(a.sum()); s.flux = np.median(y); P = C[:, a] / y[:, None]; U, W, _ = np.linalg.svd(P - P.mean(0), full_matrices=False); k = min(20, a.sum() - 1); X1 = U[:, :k] * W[:k] / W[0]; k = min(8, k); X2 = np.c_[tuple(X1[:, i] * X1[:, j] for i in range(k) for j in range(i, k))]; U2, W2, _ = np.linalg.svd(X2 - X2.mean(0), full_matrices=False); X2 = U2[:, :25] * W2[:25] / W2[0]; n = np.sqrt(len(t)); X1, X2 = X1 * n, X2 * n
        j = np.linalg.svd(p - p.mean(0), full_matrices=False)[0][:, 0]; j = j / j.std(); keep = np.ones(len(t), bool)
        for P0, T0, H in cuts: keep &= abs((t - T0 + P0 / 2) % P0 - P0 / 2) > H
        L = []; e = np.linspace(t[0], t[-1] + 1e-6, max(1, int(round(np.ptp(t) / 25))) + 1)
        for lo, hi in zip(e[:-1], e[1:]):
            g = keep & (t >= lo) & (t < hi)
            if g.sum() > 200: L.append([t[g], y[g] / np.median(y[g]) - 1, X1[g], X2[g], j[g]])
        s.L = L; dt = np.concatenate([np.diff(b[1]) for b in L]); w0 = 1.4826 * np.median(abs(dt - np.median(dt))) / 1.414; v0 = max(np.std(np.concatenate([b[1] for b in L])), 2 * w0); th = np.log([w0, v0, 1.5, .3 * v0, .1 * v0, .3 * v0]); mid = len(L) // 2; s.lo, s.hi = th - 4, th + 3
        for rnd in range(2):
            f = lambda q, B: sum(s.nll(b, q) for b in B); r = minimize(f, th, args=([L[mid]],), method="Nelder-Mead", options=dict(maxfev=quick if rnd == 0 else 40, xatol=.05, fatol=.5, initial_simplex=np.vstack([th] + [th + (.8 if rnd == 0 else .3) * np.eye(6)[i] for i in range(6)]))); th = np.clip(r.x, s.lo, s.hi)
            for b in L:                                      # leave-one-out outliers: single exposures only, and anything far too bright
                K = np.linalg.inv(s.cov(b, th)); z = K @ b[1]; dg = np.diag(K); u = z / np.sqrt(dg); nb = np.maximum(-np.r_[0, u[:-1]], -np.r_[u[1:], 0]); bad = (u > 4.5) | ((u < -4.5) & (nb < 2)); b[:] = [q[~bad] for q in b]
        s.th = th; s.K = [np.linalg.inv(s.cov(b, th)) for b in L]; s.z = [K @ b[1] for K, b in zip(s.K, L)]
        s.chi = np.sqrt(np.mean([b[1] @ z / len(z) for b, z in zip(L, s.z)]))
    def cov(s, b, th):
        t, y, X1, X2, j = b; w, v, tau, a1, a2, ar = np.exp(th); D = abs(t[:, None] - t[None]); q = D * (3 ** .5 / tau); K = v * v * (1 + q) * np.exp(-q); K += (a1 * a1) * (X1 @ X1.T) / X1.shape[1] + (a2 * a2) * (X2 @ X2.T) / X2.shape[1]; K += ar * ar * np.exp(-(j[:, None] - j[None]) ** 2 / (2 * .35 ** 2) - D * D / 200); K[np.diag_indices_from(K)] += w * w; K += (10 * v) ** 2; return K
    def nll(s, b, th):
        if (th < s.lo).any() or (th > s.hi).any(): return 1e9
        try: c = cholesky(s.cov(b, th), lower=True, check_finite=False)
        except np.linalg.LinAlgError: return 1e9
        from scipy.linalg import solve_triangular; u = solve_triangular(c, b[1], lower=True, check_finite=False); return .5 * u @ u + np.log(np.diag(c)).sum()
    def fold(s, P, T0, D, Z=None, sign=1):
        num = den = 0.
        for b, K, z in zip(s.L, s.K, Z or s.z):
            x = (b[0] - T0 + P / 2) % P - P / 2; i = np.flatnonzero(abs(x) < D * .56 + .011)
            if len(i): h = shape(x[i], D); num -= sign * h @ z[i]; den += h @ K[np.ix_(i, i)] @ h
        return (num / den ** .5, num / den, den ** -.5) if den > 0 else (0, 0, 9)
    def best(s, P, T0, Z=None, sign=1, Ds=(1, 1.5, 2, 3, 4)):
        """largest strength close to a given clock: mid-dip within 1 h, period within what the published fit leaves open"""
        t0 = s.L[0][0][0]; mid = np.mean([s.L[0][0][0], s.L[-1][0][-1]]); Tm = T0 + round((mid - T0) / P) * P; span = s.L[-1][0][-1] - t0; o = (-9,)
        for D in Ds:
            for dP in (-1, 0, 1):
                Q = P + dP * .5 * D / 24 * P / span
                for d in np.arange(-1, 1.01, .25):
                    r = s.fold(Q, Tm + d / 24, D / 24, Z, sign)
                    if r[0] > o[0]: o = (*r, D, Q, Tm + d / 24)
        return o
    def inject(s, P, T0, D, depth): return [K @ (b[1] - depth * shape((b[0] - T0 + P / 2) % P - P / 2, D) * (1 + b[1])) for b, K in zip(s.L, s.K)]


def dip(S, t0, D):
    """matched filter for one dip"""
    for b, K, z in zip(S.L, S.K, S.z):
        if b[0][0] <= t0 <= b[0][-1]:
            i = np.flatnonzero(abs(b[0] - t0) < D * .56 + .011)
            if len(i) >= .7 * D / .0204:
                h = shape(b[0][i] - t0, D); return -(h @ z[i]), h @ K[np.ix_(i, i)] @ h
    return 0., 0.


if __name__ == "__main__":
    S = Star(read_pixels()); q = S.best(P, T0); Pb, Tm, D = q[4], q[5], q[3] / 24
    print(f"at the published clock: strength {q[0]:.2f}, depth {1e6 * q[1]:.0f} +- {1e6 * q[2]:.0f} ppm, {q[3]} h, P {Pb:.4f} d, BKJD {Tm:.3f}")
    lo, hi = S.L[0][0][0], S.L[-1][0][-1]; n = np.arange(np.ceil((lo - Tm) / Pb), np.floor((hi - Tm) / Pb) + 1); A = np.array([dip(S, Tm + k * Pb, D) for k in n]); g = A[:, 1] > 0; n, A = n[g], A[g]; t = Tm + n * Pb
    with open(Path(__file__).with_name("joint_photometry_depths.csv"), "w", newline="") as h:
        h.write("transit,mid_time_bkjd,depth_ppm,error_ppm\n"); h.writelines(f"{int(k)},{x:.4f},{1e6 * a / b:.0f},{1e6 * b ** -.5:.0f}\n" for k, x, (a, b) in zip(n, t, A))
    for name, m in (("first half", t < (lo + hi) / 2), ("second half", t >= (lo + hi) / 2), ("odd", n % 2 == 1), ("even", n % 2 == 0)):
        print(f"{name}: {1e6 * A[m, 0].sum() / A[m, 1].sum():.0f} +- {1e6 * A[m, 1].sum() ** -.5:.0f} ppm")
    st = D / 6; G = np.arange(lo, hi, st); num, den = np.array([dip(S, x, D) for x in G]).T; per = np.exp(np.arange(0, np.log(min((hi - lo) / 4, 20)), .25 * D / (hi - lo))); pw = np.zeros(len(per))
    for i, p in enumerate(per):
        k = int(round(p / st)); ph = np.floor(((G - lo) % p) / p * k).astype(int) % k; a, b = np.bincount(ph, num, k), np.bincount(ph, den, k); pw[i] = np.where(np.bincount(ph, den > 0, k) >= 4, a / np.sqrt(np.maximum(b, 1e-30)), 0).max()
    top = []
    for _ in range(4): i = int(np.argmax(pw)); top.append(f"{per[i]:.4f} d ({pw[i]:.1f})"); pw[abs(per / per[i] - 1) < .01] = 0
    print("search from 1 to 19 days, strongest periods:", ", ".join(top))
