from optical import *
from scipy.ndimage import shift
from scipy.signal import fftconvolve
from scipy.optimize import minimize_scalar


def filt(d):
    return d - gf(d, 1.0 / s)


I1, I2, V = [filt(np.load(f + ".npy")) for f in ("i03", "i23", "v03")]
r = radius(g)
fit = (r > 2) & (r < 21)
fit = fit & (np.indices(fit.shape) % 3 == 1).all(axis=0)
base = np.where(r < 0.23, I1 - I2, 0.0)


def solve(f):
    y = filt(np.load(f))

    def model(width, I=I2):
        i = gf(I, width / s)
        v = gf(V, width / s)
        return np.array([i, v, *np.gradient(i), *np.gradient(v), np.ones(i.shape)])

    def coef(M, iter):
        X = M[:, fit].T
        z = y[fit]
        b = np.linalg.lstsq(X, z, rcond=None)[0]
        for _ in range(iter):
            err = X @ b - z
            wt = np.sqrt(1 / (1 + (err / (3 * mad(err))) ** 2))
            b = np.linalg.lstsq(X * wt[:, None], z * wt, rcond=None)[0]
        return b

    def score(width):
        m = model(width)
        b = coef(m, 2)
        return mad(m[:, fit].T @ b - y[fit])

    width = minimize_scalar(
        score, bounds=(0.18, 0.6), method="bounded", options={"xatol": 0.002}
    ).x
    print(f, "FWHM", width * 2.355)
    for i in [I1, I2]:
        M = model(width, i)
        b = coef(M, 5)
        residual = y - np.einsum("kij,k->ij", M, b)
        pred = gf(base * b[0], width / s)
        P = pred[305:346, 305:346]
        P -= P.mean()
        allvals = (
            fftconvolve(np.nan_to_num(residual), P[::-1, ::-1], mode="same")
            / (P * P).sum()
        )
        x = allvals[fit]
        print(
            "fit to",
            "early" if i is I1 else "late",
            "b",
            b.round(3),
            "amp,median,MAD,quantile",
            np.round(
                [
                    allvals[325, 325],
                    np.median(x),
                    mad(x),
                    np.mean(x < allvals[325, 325]),
                ],
                3,
            ),
        )
        if i is I1:
            np.save("map" + f[4], allvals)
        if i is I2:
            np.save("diff" + f, residual)


for f in folder("fors*.npy"):
    solve(f)
