"""Measure broadening from the time-variable absorption after fitting out stationary light."""

from common import *
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, least_squares


def roche(q):
    return 0.49 * q ** (2 / 3) / (0.6 * q ** (2 / 3) + np.log1p(q ** (1 / 3)))


def qsync(w, kk=k1, f=1):
    if w <= 0:
        return 0.0
    return brentq(lambda q: (1 + q) * roche(q) * f - w / kk, 1e-10, 5)


def fitwidth(temp=4500, inst=11.6, extra=0, eps=0.6, side=0, fixed=False):
    mask = (d > 1.15) & (abs(lam - 860.08) > 0.75) & (abs(lam - 846.97) > 0.65)
    if side:
        mask &= side * (lam - 858) > 0
    i, j = np.where(good & mask)
    order = np.argsort(i)
    w = 1 / sig[i]
    m2 = np.bincount(j, w * w, minlength=len(lam))

    def remove(a):
        # Profile out independent continuum in each epoch and arbitrary stationary spectrum
        for _ in range(3):
            a = (
                a
                - (np.bincount(j, w * w * a, minlength=len(lam)) / np.maximum(m2, 1))[j]
            )
            a = a - (np.bincount(i, a) / np.bincount(i))[i]
        return a * w

    D = remove(y[i, j])
    x, f = np.loadtxt(str(temp) + ".csv", delimiter=",").T
    dv = np.median(np.diff(np.log(x))) * C
    f = gaussian_filter1d(
        f - 1, np.sqrt(inst**2 + extra**2 - (C / 20000 / 2.35482) ** 2) / dv
    )

    # Integrate the rotation kernel within each sampled velocity pixel.
    def fun(par, raw=False):
        if fixed:
            speed, depth = par
            k, g = k1, gamma
        else:
            speed, k, g, depth = par
        v = (np.arange(-15, 16)[:, None] + (np.arange(80) - 39.5) / 80) * dv
        z = np.maximum(1 - (v / max(speed, 0.01)) ** 2, 0)
        a = (2 * (1 - eps) * np.sqrt(z) + 0.5 * np.pi * eps * z).mean(1)
        T = CubicSpline(x, np.convolve(f, a / a.sum(), mode="same"))
        return D - depth * remove(T(lam[j] / (1 + (g - k * s[i]) / C)))

    sol = least_squares(
        fun,
        [18, 0.35] if fixed else [18, k1, gamma, 0.35],
        bounds=([1, 0.05], [45, 0.9])
        if fixed
        else ([1, 55, -28, 0.05], [45, 95, 5, 0.9]),
        diff_step=0.002,
        ftol=1.0e-9,
    )
    if fixed:
        u, l = sol.x
        k, g = k1, gamma
    else:
        u, k, g, l = sol.x
    # Cluster sandwich estimate, evaluated with stationary/continuum terms already profiled out
    score = np.stack([np.bincount(groups[i], sol.fun * col) for col in sol.jac.T])
    V = np.linalg.pinv(sol.jac.T @ sol.jac) @ score
    se = np.linalg.norm(V, axis=1)
    if fixed:
        se = [se[0], 0, 0, se[1]]
    se = np.array(se)
    print(
        fixed,
        temp,
        inst,
        extra,
        eps,
        side,
        "v K g scale",
        np.round([u, k, g, l], 3),
        "SE",
        se.round(3),
        "qsync",
        round(qsync(u, k), 4),
    )
    return np.r_[fixed, temp, inst, extra, eps, side, u, k, g, l, se, qsync(u, k)]


if __name__ == "__main__":
    fits = np.array(
        [
            fitwidth(*p)
            for p in [
                (),
                (4000,),
                (5000,),
                (4500, 10.5),
                (4500, 13.0),
                (4500, 11.6, 5),
                (4500, 11.6, 8),
                (4500, 11.6, 0, 0.4, -1),
                (4500, 11.6, 0, 0.4, 1),
            ]
        ]
    )
    fits = np.vstack(
        [fits] + [fitwidth(4500, i, fixed=True) for i in (10.5, 11.07, 11.6, 13)]
    )
    np.savetxt(
        "width.csv",
        fits,
        fmt="%.6f",
        delimiter=",",
        header="fixed,teff,sigma_inst,sigma_extra,limb,side,rotation,Kcool,gamma,scale,se_rot,se_K,se_gamma,se_scale,q_sync",
    )
    for q in [0.08, 0.1, 0.134, 0.20, 0.35]:
        print(q, q * k1, (1 + q) * roche(q) * k1, (1 + q) ** 2 * 1.332)
