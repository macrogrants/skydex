import numpy as np

tab = np.loadtxt("rvs.csv", delimiter=",")
t, rv, sig = tab[:, :3].T
y = np.where(tab[:, 3:] == -9999999, np.nan, tab[:, 3:] * 1.0e-6)
lam = np.linspace(846.0, 870.0, 961)
b = np.array(
    [-12.18189079880095, 74.49130702278005, 31.108880599086174, 2306.25067552014]
)
C = 299792.458
gamma, k1, P, t0 = b
phase = (t - t0) / P % 1
s = np.sin(2 * np.pi * phase)
groups = np.cumsum(np.r_[0, np.diff(t) > 1.5])
ca = np.array([850.035, 854.444, 866.452])
d = abs(lam[:, None] - ca).min(1)
good = np.isfinite(y)


def data(w=1.15, flux=y):
    sel = good & (d > w)
    X = np.stack([np.ones(len(lam)), (lam - 858) / 12], axis=1)
    mu = (
        np.array(
            [
                np.linalg.lstsq(X[k], yi[k], rcond=None)[0]
                for k, yi in zip(good & (d > 1.15), flux)
            ]
        )
        @ X.T
    )
    return np.where(sel, flux - mu, 0), sel / sig[:, None] ** 2
