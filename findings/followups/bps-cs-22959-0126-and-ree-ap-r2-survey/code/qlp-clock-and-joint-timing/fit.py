import numpy as np
from scipy.optimize import least_squares

P = 85.11286
f0 = 129.1757
tw = 2 * np.pi
ref = 3800.0


def make(ap=0, clock=0, f=f0, src="phot"):
    data = np.load(src + ".npy")
    t = data[:, clock]
    j = data[:, 3].astype(int)
    y, e = data[:, 4 + 2 * ap : 6 + 2 * ap].T
    ok = (abs(y) < 5 * e) & (e > 0) & np.isfinite(e)
    t, j, y, e = (v[ok] for v in [t, j, y, e])
    ix = np.unique(np.floor(t * 4) + j * 1e5, return_inverse=True)[1]

    def add(v):
        return np.bincount(ix, v)

    w = e**-2
    # local measured cosine/sine quadratures
    c = np.cos(tw * f * (t - ref))
    s = np.sin(tw * f * (t - ref))
    a, b, d, g, h = [add(w * u) for u in [c * c, c * s, s * s, c * y, s * y]]
    v = a * d - b * b
    m = add(w)
    k = (v > 0.2 * m * m) & (add(w * 0 + 1) > 25)
    return np.array(
        [
            add(w * t) / m,
            np.rint(add(w * j) / m),
            (g * d - b * h) / np.maximum(v, 1e-90),
            (a * h - b * g) / np.maximum(v, 1e-90),
            np.sqrt(m / 2),
        ]
    ).T[k]


def fit(
    D,
    period=P,
    mode=3,
    start=None,
    free=False,
    null=False,
    f=f0,
    drift=False,
    season=False,
    ret=False,
):
    t, j, x, y, w = D.T
    j = j.astype(int)
    ep = np.minimum(j // 2, 2)
    gr = {1: j * 0, 3: ep, 7: j}[mode]
    u = t - ref
    z = x + 1j * y

    def calc(p):
        df, aa, bb, dp, dd = p[:5]
        if season:
            df = p[[0, 5, 6]][ep]
        q = tw * u / (period + dp)
        delay = aa * np.sin(q) + bb * np.cos(q)
        arg = tw * (f * delay / 86400 - df * 0.001 * u - dd * 1e-6 * u * u / 2)
        a = z * np.exp(-1j * arg)
        # shared phase per observing season, free amplitude per sector
        v = np.bincount(j, a.real * w * w, minlength=7) + 1j * np.bincount(
            j, a.imag * w * w, minlength=7
        )
        den = np.bincount(j, w * w, minlength=7) + 1e-12
        U = (
            np.minimum(np.arange(7) // 2, 2)
            if mode == 3
            else (np.arange(7) if mode == 7 else np.zeros(7, int))
        )
        H = np.bincount(U, (v * v).real / den) + 1j * np.bincount(U, (v * v).imag / den)
        ph = np.exp(0.5j * np.angle(H))[U]
        pred = (ph * ((v / ph).real / den))[j]
        if ret and start is not None:
            return pred * np.exp(1j * arg)
        r = (a - pred) * w * np.exp(1j * arg)
        return np.r_[r.real, r.imag]

    base = np.zeros(7 if season else 5)
    idx = (
        [0]
        + ([] if null else [1, 2])
        + ([3] if free else [])
        + ([4] if drift else [])
        + ([5, 6] if season else [])
    )

    def fun(vals):
        base[idx] = vals
        return calc(base)

    if ret:
        return calc(start)
    v = least_squares(
        fun, (np.array(start) if start is not None else base)[idx], ftol=1e-10
    )
    r = fun(v.x)
    cov = np.zeros((len(base), len(base)))
    cov[np.ix_(idx, idx)] = np.linalg.pinv(v.jac.T @ v.jac)
    a, b = base[1:3]
    amp = np.hypot(a, b)
    ang = np.degrees(np.arctan2(b, a))
    J = np.array([[a, b], [-b, a]]) / max(amp, 1e-10)
    err = np.sqrt(np.diag(J @ cov[1:3, 1:3] @ J.T))
    return np.r_[r @ r, amp, err[0], ang, 57.296 * err[1] / max(amp, 1e-10), base], cov
