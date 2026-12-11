"""Own light-curve preparation, periodogram and dip filter for the LMC variable-star catalogue
(Roman program 1018, F146).  Reads the light-curve matrices in work/lmc/lc (read-only); shares no
code with code/lmc.  All paths relative to the project root.
"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LC = os.path.join(ROOT, "work", "lmc", "lc")
W = os.path.join(ROOT, "work", "lmcvar")
DETS = [f"wfi{i:02d}" for i in range(1, 19)]
NPIX = 4088
BAD_PSF = (1 << 1) | (1 << 12)
MAGB = np.array([19.0, 20.0, 21.0, 22.0])
NC = 4
PMIN_D, PMAX_D = 4.0 / 1440, 8.5 / 24
OVERS = 8
DIPW = (3, 5, 8, 12, 20, 30, 45, 70, 100)


def mad(a, axis=None, keepdims=False):
    m = np.nanmedian(a, axis=axis, keepdims=True)
    return 1.4826 * np.nanmedian(np.abs(a - m), axis=axis, keepdims=keepdims)


def load(det, date, with_ap=True):
    p = os.path.join(LC, f"{det}_d{date}_")
    ref = pd.read_parquet(p + "ref.parquet")
    inf = pd.read_csv(p + "exposures.csv")
    psf = np.array(np.load(p + "psf.npy", mmap_mode="r"), "f4")
    pf = np.load(p + "pflag.npy", mmap_mode="r"); fl = np.load(p + "iflag.npy", mmap_mode="r")
    bad = ~np.isfinite(psf) | (psf <= 0) | ((np.asarray(pf) & BAD_PSF) != 0) | ((np.asarray(fl) & 1) != 0)
    satfrac = ((np.asarray(fl) >> 1) & 1).mean(1).astype("f4")
    psf[bad] = np.nan
    out = dict(ref=ref, inf=inf, F=psf, satfrac=satfrac, t=(inf.mjd_mid.values - inf.mjd_mid.values[0]), mjd=inf.mjd_mid.values)
    if with_ap:
        ap = np.array(np.load(p + "ap02.npy", mmap_mode="r"), "f4")
        ap[bad | ~np.isfinite(ap) | (ap <= 0)] = np.nan
        out["Fap"] = ap
    return out


def pix_pos(ref, inf, idx):
    xr = ref.x_psf.values[idx].astype("f8") - 2044; yr = ref.y_psf.values[idx].astype("f8") - 2044
    X = (inf.sx.values + 2044)[None] + inf.axx.values[None] * xr[:, None] + inf.axy.values[None] * yr[:, None]
    Y = (inf.sy.values + 2044)[None] + inf.ayx.values[None] * xr[:, None] + inf.ayy.values[None] * yr[:, None]
    return X, Y


class CommonMode:
    """Per-exposure median residual of quiet stars in (mag bin, 4x4 cell); bilinear in position."""

    def __init__(self, r, mag, x, y, quiet):
        ne = r.shape[1]
        self.grid = np.zeros((len(MAGB) + 1, NC, NC, ne), "f4")
        mb = np.digitize(mag, MAGB); cx = np.clip((x / NPIX * NC).astype(int), 0, NC - 1); cy = np.clip((y / NPIX * NC).astype(int), 0, NC - 1)
        for b in range(len(MAGB) + 1):
            inb = quiet & (mb == b)
            allb = np.nanmedian(r[inb], axis=0) if inb.sum() > 30 else np.zeros(ne, "f4")
            for j in range(NC):
                for i in range(NC):
                    m = inb & (cx == i) & (cy == j)
                    self.grid[b, j, i] = np.nanmedian(r[m], axis=0) if m.sum() >= 40 else allb
        self.grid = np.nan_to_num(self.grid)
        self.exp_med = np.nanmedian(r[quiet], axis=0)

    def at(self, mag, x, y):
        b = np.digitize(mag, MAGB)
        fx = np.clip(x / NPIX * NC - 0.5, 0, NC - 1); fy = np.clip(y / NPIX * NC - 0.5, 0, NC - 1)
        ix = np.clip(np.floor(fx).astype(int), 0, NC - 2); iy = np.clip(np.floor(fy).astype(int), 0, NC - 2)
        wx = (fx - ix).astype("f4")[:, None]; wy = (fy - iy).astype("f4")[:, None]
        g = self.grid
        return ((1 - wy) * ((1 - wx) * g[b, iy, ix] + wx * g[b, iy, ix + 1]) +
                wy * ((1 - wx) * g[b, iy + 1, ix] + wx * g[b, iy + 1, ix + 1]))


def pixphase_fit(r, X, Y, clip=4.0):
    """Remove per-star linear model in the intra-pixel-phase Fourier basis (2 harmonics in x and y)."""
    tp = 2 * np.pi
    M = np.stack([np.ones_like(X), np.cos(tp * X), np.sin(tp * X), np.cos(tp * Y), np.sin(tp * Y),
                  np.cos(2 * tp * X), np.sin(2 * tp * X), np.cos(2 * tp * Y), np.sin(2 * tp * Y)], -1).astype("f4")
    ok = np.isfinite(r); y0 = np.where(ok, r, 0).astype("f4"); w = ok.copy()
    for it in range(2):
        Mw = M * w[..., None]
        N = np.einsum("nek,nel->nkl", Mw, M).astype("f8")
        b = np.einsum("nek,ne->nk", Mw, y0).astype("f8")
        N += 1e-7 * np.eye(9)[None] * np.maximum(np.trace(N, axis1=1, axis2=2), 1e-12)[:, None, None]
        c = np.linalg.solve(N, b[..., None])[..., 0].astype("f4")
        mod = np.einsum("nek,nk->ne", M, c)
        res = y0 - mod
        if it == 0:
            rr = np.where(ok, res, np.nan); s = mad(rr, axis=1, keepdims=True)
            w = ok & (np.abs(res - np.nanmedian(rr, axis=1, keepdims=True)) < clip * s)
    out = np.where(ok, res, np.nan).astype("f4")
    return out, np.std(mod - c[:, :1], axis=1)


class Nuisance:
    """Pointing-position nuisance model for a date whose pointings repeat (date B): for each cluster of
    pointing positions (complete-linkage clusters of (sx, sy), diameter <= 0.3 px: the 12 dither steps,
    separately for the offset middle third of the night) one offset and one gradient in x and y of the
    residual sub-pixel offset inside the cluster (the 3-step sub-dither and jitter).  Common to all stars
    of a detector.  proj(r) removes the least-squares nuisance model (missing points handled by iterated
    filling); Q is the projector applied to any basis vector."""

    def __init__(self, inf, good, diam=0.3):
        from scipy.cluster.hierarchy import linkage, fcluster
        xy = np.c_[inf.sx.values, inf.sy.values][good]
        lab = fcluster(linkage(xy, "complete"), diam, "distance") - 1
        K = lab.max() + 1; N = len(xy); cols = []
        for k in range(K):
            m = lab == k
            c = np.zeros(N); c[m] = 1; cols.append(c)
            for j in (0, 1):
                c = np.zeros(N); c[m] = xy[m, j] - xy[m, j].mean(); cols.append(c)
        G = np.array(cols).T
        P = G @ np.linalg.pinv(G)
        self.G = G; self.K = K; self.lab = lab; self.good = good; self.npar = int(np.linalg.matrix_rank(G))
        self.H = P.astype("f4")           # hat matrix (N, N)
        self.Q = np.eye(N) - P

    def proj(self, r, niter=4):
        g = self.good; y = r[:, g]; ok = np.isfinite(y)
        y0 = np.where(ok, y, 0).astype("f4"); fill = y0.copy()
        for it in range(niter):
            mod = fill @ self.H
            fill = np.where(ok, y0, mod)
        out = np.full_like(r, np.nan)
        out[:, g] = np.where(ok, y0 - mod, np.nan)
        return out


def detrend_set(D, name="F", cm=None, idx=None, Fin=None, badexp=None, chunk=4000, nuis=None, use_nuis=False):
    """Detrend all stars (idx None) or a subset with given flux rows Fin (injections), using the
    ensemble common mode `cm` (computed here if None).  Returns dict(r, med, mag, cm, badexp, quiet)."""
    ref, inf = D["ref"], D["inf"]
    F = D[name] if Fin is None else Fin
    if idx is None: idx = np.arange(len(ref))
    ne = F.shape[1]
    med = np.nanmedian(F, axis=1)
    r = (F / med[:, None] - 1).astype("f4")
    with np.errstate(all="ignore"): mag = 31.4 - 2.5 * np.log10(med)
    x = ref.x_psf.values[idx]; y = ref.y_psf.values[idx]
    quiet = None
    if cm is None:
        nval = np.isfinite(r).sum(1); s = mad(r, axis=1)
        quiet = (nval >= 0.9 * ne) & np.isfinite(mag)
        mb = np.digitize(np.nan_to_num(mag, nan=99), MAGB)
        for b in range(len(MAGB) + 1):
            inb = quiet & (mb == b)
            if inb.any(): quiet[inb] = s[inb] < 2 * np.nanmedian(s[inb])
        cm = CommonMode(r, np.nan_to_num(mag, nan=22.0), x, y, quiet)
    magc = np.nan_to_num(mag, nan=22.0)
    for s0 in range(0, len(r), 20000):
        sl = slice(s0, s0 + 20000)
        r[sl] -= cm.at(magc[sl], x[sl], y[sl])
    if badexp is None:
        z = r[quiet] / mad(r[quiet], axis=1, keepdims=True)
        sexp = 1.4826 * np.nanmedian(np.abs(z), axis=0)
        badexp = ~np.isfinite(sexp) | (sexp > 2 * np.nanmedian(sexp)) | (cm.exp_med < -0.01)
    r[:, badexp] = np.nan
    amp = np.zeros(len(r), "f4")
    if use_nuis:
        if nuis is None: nuis = Nuisance(inf, ~badexp)
        raw_sd = np.nanstd(r, axis=1)
        for s0 in range(0, len(r), 20000):
            sl = slice(s0, s0 + 20000); r[sl] = nuis.proj(r[sl])
        amp = np.sqrt(np.maximum(raw_sd ** 2 - np.nanstd(r, axis=1) ** 2, 0)).astype("f4")
    else:
        for s0 in range(0, len(r), chunk):
            sl = slice(s0, s0 + chunk)
            X, Y = pix_pos(ref, inf, idx[sl])
            r[sl], amp[sl] = pixphase_fit(r[sl], X, Y)
        r -= np.nanmedian(r, axis=1, keepdims=True)
    return dict(r=r, med=med, mag=mag, cm=cm, badexp=badexp, quiet=quiet, pp_amp=amp, nuis=nuis)


def searched_mask(D, det_out):
    ref = D["ref"]; r = det_out["r"]; ne_ok = int((~det_out["badexp"]).sum())
    nval = np.isfinite(r).sum(1)
    x = ref.x_psf.values; y = ref.y_psf.values; mag = det_out["mag"]
    return (np.isfinite(mag) & (mag >= 16) & (mag <= 24) & (nval >= 0.8 * ne_ok) & (D["satfrac"] <= 0.1) &
            (x > 20) & (x < NPIX - 20) & (y > 20) & (y < NPIX - 20)), nval


def freq_grid(t):
    T = t.max() - t.min(); dt = np.median(np.diff(t))
    return np.arange(0.5 / T, 0.5 / dt, 1.0 / (OVERS * T)), T, dt


class GLS:
    """Floating-mean Lomb-Scargle for many light curves on a common time grid (missing points are
    set to the star's mean, i.e. zero residual; exact for complete series)."""

    def __init__(self, t, good, nuis=None):
        self.t = t; self.good = good; self.nuis = nuis
        self.f, self.T, self.dt = freq_grid(t)
        ph = 2 * np.pi * np.outer(t[good], self.f)
        C = np.cos(ph); S = np.sin(ph)
        n0 = (C * C).sum(0) + (S * S).sum(0)
        if nuis is None:
            C -= C.mean(0); S -= S.mean(0); self.npar = 3
        else:
            C = nuis.Q @ C; S = nuis.Q @ S; self.npar = nuis.npar + 2
        self.ret = ((C * C).sum(0) + (S * S).sum(0)) / n0       # fraction of a sinusoid's variance surviving the nuisance model
        self.C = C.astype("f4"); self.S = S.astype("f4")
        self.CC = (C * C).sum(0); self.SS = (S * S).sum(0); self.CS = (C * S).sum(0)
        self.den = self.CC * self.SS - self.CS ** 2
        self.band = (self.f >= 1 / PMAX_D) & (self.f <= 1 / PMIN_D) & (self.ret >= 0.5)
        self.fd = 1.0 / (12 * self.T / (len(t) - 1))

    def power(self, r):
        y = r[:, self.good]
        if self.nuis is None: y = y - np.nanmean(y, axis=1, keepdims=True)
        y = np.nan_to_num(y).astype("f4")
        YY = (y.astype("f8") ** 2).sum(1)
        YC = (y @ self.C).astype("f8"); YS = (y @ self.S).astype("f8")
        p = (self.SS * YC ** 2 + self.CC * YS ** 2 - 2 * self.CS * YC * YS) / (self.den * np.maximum(YY, 1e-30)[:, None])
        return p

    def best(self, r, chunk=8000):
        """Per star: best in-band frequency, power, Z, local contrast, global best frequency, semi-amplitude."""
        n = len(r); nf = len(self.f)
        out = {k: np.full(n, np.nan) for k in ("f", "p", "Z", "contrast", "f_all", "p_all", "amp", "p2", "f2nd", "p2nd", "edge")}
        ib = np.where(self.band)[0]
        w20 = 20 * OVERS; w2 = 2 * OVERS
        nv = np.isfinite(r[:, self.good]).sum(1)
        for s0 in range(0, n, chunk):
            sl = slice(s0, min(n, s0 + chunk)); p = self.power(r[sl]); m = p.shape[0]
            ka = np.argmax(p, axis=1); out["f_all"][sl] = self.f[ka]; out["p_all"][sl] = p[np.arange(m), ka]
            k = ib[np.argmax(p[:, ib], axis=1)]; pk = p[np.arange(m), k]
            out["f"][sl] = self.f[k]; out["p"][sl] = pk
            out["edge"][sl] = (p[np.arange(m), np.maximum(k - 1, 0)] > pk) | (p[np.arange(m), np.minimum(k + 1, nf - 1)] > pk)
            out["Z"][sl] = (nv[sl] - self.npar) / 2.0 * pk / np.maximum(1 - pk, 1e-9)
            # local contrast
            con = np.empty(m); p2 = np.empty(m); f2 = np.empty(m); p2nd = np.empty(m)
            for i in range(m):
                a = max(0, k[i] - w20); b = min(nf, k[i] + w20 + 1)
                loc = np.r_[p[i, a:max(a, k[i] - w2)], p[i, min(b, k[i] + w2 + 1):b]]
                con[i] = pk[i] / max(np.median(loc), 1e-12) if len(loc) else np.nan
                k2 = np.searchsorted(self.f, 2 * self.f[k[i]])
                p2[i] = p[i, max(0, k2 - OVERS // 2):min(nf, k2 + OVERS // 2 + 1)].max() if k2 < nf else np.nan
                q = p[i, ib].copy(); lo = np.searchsorted(ib, k[i] - w2); hi = np.searchsorted(ib, k[i] + w2 + 1)
                q[lo:hi] = 0; j = np.argmax(q); f2[i] = self.f[ib[j]]; p2nd[i] = q[j]
            out["contrast"][sl] = con; out["p2"][sl] = p2; out["f2nd"][sl] = f2; out["p2nd"][sl] = p2nd
        out["nval"] = nv
        return out


def sinfit(t, r, f, nharm=1, Q=None, sel=None):
    """Per-star least-squares Fourier fit at each star's own frequency f (n,), NaN-aware.
    t, r are on the same grid.  If Q (projector on that grid) is given the Fourier columns are projected
    (the series r must already be projected); column 0 is then a dummy.  `sel` restricts the fit to a
    subset of the grid AFTER projection.  Returns coefficients (n, 1+2*nharm), model, rss, n points."""
    n, ne = r.shape
    ph = 2 * np.pi * f[:, None] * t[None]
    cols = [np.ones((n, ne))]
    for h in range(1, nharm + 1): cols += [np.cos(h * ph), np.sin(h * ph)]
    if Q is not None:
        cols = [np.zeros((n, ne))] + [c @ Q for c in cols[1:]]
    M = np.stack(cols, -1)
    if sel is not None:
        M = M[:, sel]; r = r[:, sel]; ne = r.shape[1]
    ok = np.isfinite(r); y = np.where(ok, r, 0.0)
    Mw = M * ok[..., None]
    N = np.einsum("nek,nel->nkl", Mw, M); b = np.einsum("nek,ne->nk", Mw, y)
    N += 1e-9 * np.eye(M.shape[-1])[None] * np.maximum(np.trace(N, axis1=1, axis2=2), 1e-12)[:, None, None]
    c = np.linalg.solve(N, b[..., None])[..., 0]
    mod = np.einsum("nek,nk->ne", M, c)
    rss = (np.where(ok, y - mod, 0) ** 2).sum(1)
    return c, mod, rss, ok.sum(1)


def split_test(t, r, f, good, Q=None):
    """Amplitude ratio and phase difference (cycles) of sinusoid fits to the two halves."""
    g = np.where(good)[0]; h = len(g) // 2
    res = []
    for sel in (np.arange(h), np.arange(h, len(g))):
        c, _, _, _ = sinfit(t[g], r[:, g], f, Q=Q, sel=sel)
        res.append((np.hypot(c[:, 1], c[:, 2]), np.arctan2(c[:, 2], c[:, 1])))
    ratio = res[1][0] / np.maximum(res[0][0], 1e-12)
    dph = np.abs(((res[1][1] - res[0][1]) / (2 * np.pi) + 0.5) % 1.0 - 0.5)
    return ratio, dph


def dip_filter(r, sig, good, sign=-1.0):
    """Box matched filter.  Returns best S, start index (in full exposure indexing) and width."""
    z = sign * r[:, good] / sig[:, None]
    ok = np.isfinite(z); z = np.clip(np.nan_to_num(z), -8, 8)   # clip so single wild points cannot dominate
    cs = np.concatenate([np.zeros((len(z), 1), "f4"), np.cumsum(z, axis=1, dtype="f8")], axis=1)
    cn = np.concatenate([np.zeros((len(z), 1), "f4"), np.cumsum(ok, axis=1, dtype="f8")], axis=1)
    gi = np.where(good)[0]
    S = np.full(len(z), -np.inf); i0 = np.zeros(len(z), int); wb = np.zeros(len(z), int)
    for w in DIPW:
        if w >= z.shape[1]: continue
        s = (cs[:, w:] - cs[:, :-w]) / np.sqrt(np.maximum(cn[:, w:] - cn[:, :-w], 1))
        k = np.argmax(s, axis=1); v = s[np.arange(len(z)), k]
        up = v > S; S[up] = v[up]; i0[up] = gi[k[up]]; wb[up] = w
    return S, i0, wb


def shuffle_rows(r, good, rng):
    out = np.full_like(r, np.nan)
    out[:, good] = rng.permuted(r[:, good], axis=1)
    return out


def block_shuffle(r, rng, B=36):
    """Permute whole pointing cycles (blocks of B exposures) independently per star; the order inside a
    block and the pointing-cycle phase (index mod B) of every point are preserved."""
    n, ne = r.shape; nb = ne // B
    perm = np.argsort(rng.random((n, nb)), axis=1)
    idx = (perm[:, :, None] * B + np.arange(B)[None, None]).reshape(n, nb * B)
    out = r.copy()
    out[:, :nb * B] = np.take_along_axis(r[:, :nb * B], idx, axis=1)
    return out
