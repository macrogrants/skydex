from sky_utils import *


def peaks(a, sm, box, sig, maxn=1200):
    a = np.nan_to_num(a, nan=np.nanmedian(a))
    g = gf(a, sm) - gf(a, sm * 4)
    y, x = np.where((g == maximum_filter(g, box)) & (g > sig * mad(g)))
    ok = (x > box) & (x < a.shape[1] - box) & (y > box) & (y < a.shape[0] - box)
    x, y = x[ok], y[ok]
    v = g[y, x]
    ids = np.argsort(-v)[:maxn]
    x, y, v = x[ids], y[ids], v[ids]
    dx, dy = [
        0.5 * (lo - hi) / (lo + hi - 2 * v)
        for lo, hi in ((g[y, x - 1], g[y, x + 1]), (g[y - 1, x], g[y + 1, x]))
    ]
    return np.c_[x + dx, y + dy], v


def fit_map(base, obs, lim=5, blur=0.12, minrad=0.10, refine=True):
    # Fit sky offsets (east, north in arcsec) from reference to image. Exclude target.
    base = base[radius(base) > 1.0]
    obs = obs[radius(obs) > 1.0]
    dif = (obs[:300, None, :] - base[None, :, :]).reshape(-1, 2)
    n = round(lim / blur)
    step = lim / n
    hist = np.histogram2d(
        *dif.T, bins=2 * n + 1, range=[(-lim - step / 2, lim + step / 2)] * 2
    )[0]
    d = (np.array(np.unravel_index(np.argmax(gf(hist, 1.35)), hist.shape)) - n) * step
    tree = cKDTree(obs)
    A = np.vstack([np.eye(2), d])
    M = np.c_[base, np.ones(len(base))]
    for rad in [blur * 4, blur * 3, blur * 2, blur * 1.5, max(minrad, blur), minrad]:
        sep, idx = tree.query(M @ A)
        ok = sep < rad
        if ok.sum() < 5:
            break
        if refine:
            A = np.linalg.lstsq(M[ok], obs[idx[ok]], rcond=None)[0]
        else:
            A[2] = np.median(obs[idx[ok]] - base[ok], axis=0)
    sep, idx = tree.query(M @ A)
    ok = sep < minrad
    return A, ok.sum(), np.median(sep[ok])


def hstdat(f):
    h = fits.open(f)
    for e in [e for e in h if e.name == "SCI"]:
        w = WCS(e.header, h).celestial
        p = topix(w)[0]
        if (p > 0).all() and (p < e.shape[::-1]).all():
            d, o = cut(e.data, p, 640)
            if len(d) != 1281:
                raise ValueError("edge")
            dq, _ = cut(h["DQ", e.header["EXTVER"]].data, p, 640)
            d /= h[0].header["EXPTIME"]
            d[(dq.astype(int) & (4096 | 8192 | 256 | 4 | 32 | 1024)) > 0] = np.nan
            # Replace obvious cosmic-ray spikes for catalogue only
            clean = np.nan_to_num(d, nan=np.nanmedian(d))
            m = median_filter(clean, 3)
            clean = np.minimum(clean, np.maximum(4 * m, m + 0.35))
            pos, v = peaks(clean, 1.5, 9, 5, maxn=1600)
            loc = toloc(w, pos + o)
            return d, o, w, loc, e.header


def refcat():
    f = "j8d708mqq_flc.fits"
    d, o, w, loc, header = hstdat(f)
    delta = loc[radius(loc).argmin()]
    print("ref", len(loc), delta)
    np.savez("ref.npz", loc=loc - delta, raw=loc, delta=delta)


if __name__ == "__main__":
    refcat()
