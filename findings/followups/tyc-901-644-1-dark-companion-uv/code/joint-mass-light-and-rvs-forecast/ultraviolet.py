from dynamics import *
from scipy.interpolate import RegularGridInterpolator
from scipy.optimize import least_squares
import itertools


def grid(kind):
    t = np.genfromtxt("montreal_" + kind + ".csv", delimiter=",", names=True)
    mm = np.unique(t["mass"])
    tt = np.arange(4500, 35001, 10)
    return RegularGridInterpolator(
        (mm, tt),
        np.array(
            [
                [np.interp(tt, a["teff"], a[k]) for k in ["NUV", "FUV", "G3"]]
                for m in mm
                for a in [t[t["mass"] == m]]
            ]
        ).transpose(0, 2, 1),
    )


G = 11.415804 + 5 * np.log10(12.801852 / 100)
uv = np.array([12.105, 13.839])
err = np.array([0.024, 0.103])
da = grid("da")


def pair(m1, m2, target=uv):
    def objective(T, rep=False):
        mag = -2.5 * np.log10((10 ** (-0.4 * da([[m1, T[0]], [m2, T[1]]]))).sum(0))
        if rep:
            return 100 * 10 ** (-0.4 * (mag[2] - G))
        return (mag[:2] - target) / err

    sol = []
    for guess in [[8000, 12000], [12000, 8000], [10500, 10500]]:
        r = least_squares(objective, guess, bounds=(4501, 34999), max_nfev=70)
        sol.append([r.fun @ r.fun, objective(r.x, True), *r.x])
    return np.array(sorted(sol, key=lambda x: (round(x[0], 5), x[1])))
