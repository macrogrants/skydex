from epoch import *
from scipy.stats import chi2

D = get("A")
fit, opt, design = solve(D)
M = design(None)
t = D[:, 0] / 365.25
g = np.r_[0, np.cumsum(np.diff(t) > 4 / 365.25)]
for degree in range(2, 6):
    M = np.column_stack((M, M[:, :2] * t[:, None] ** degree))
    y = D[:, 4] / D[:, 5]
    X = M / D[:, 5, None]
    x = np.linalg.lstsq(X, y, rcond=None)[0]
    r = X @ x - y
    cv = np.zeros_like(y)
    for l in np.unique(g):
        m = g != l
        beta = np.linalg.lstsq(X[m], y[m], rcond=None)[0]
        cv[~m] = ((X @ beta - y) * D[:, 5])[~m]
    print(degree, "polynomial chi2", r @ r, "held-out RMS", np.mean(cv**2) ** 0.5)
R = np.eye(12)
R[np.tril_indices(12, -1)] = np.fromstring(o["correlations"].strip("()"), sep=",")
R += np.tril(R, -1).T
idx = [2, 5, 10]
sig = vals(o, "parallax_error semi_major_axis_error period_error")
C = R[np.ix_(idx, idx)] * np.outer(sig, sig)
for f in [0.174, 0.928]:

    def fun(v):
        px, p = v
        return np.linalg.solve(
            np.linalg.cholesky(C),
            np.array([px, px * (f * (p / 365.25) ** 2) ** (1 / 3), p]) - [plx, axis, P],
        )

    z = least_squares(fun, [plx, P], bounds=(0, np.inf))
    print(f, "closest point", z.x, "Mahalanobis", np.linalg.norm(z.fun))
