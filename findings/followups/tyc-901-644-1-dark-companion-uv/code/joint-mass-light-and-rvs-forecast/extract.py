from orbit import *
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline

lam = 846 + np.arange(961) * 0.025
centers = np.array([850.036, 854.444, 866.452])
x, f = np.loadtxt("template.csv", delimiter=",").T


def extract(R=11500, mode="all"):
    temp = CubicSpline(
        x,
        gaussian_filter1d(
            f, np.sqrt(R**-2 - 20000.0**-2) / (2.35482 * np.median(np.diff(np.log(x))))
        ),
    )
    out = []
    for r in rows("SPECTRUM_RVS"):
        y = arr(r, "flux")
        err = arr(r, "flux_error")
        k = (lam > 846.3) & (lam < 869.7) & np.isfinite(y + err) & (err > 0)
        if mode == "metals":
            k &= np.min(abs(lam[:, None] - centers), 1) > 0.42
        q = lam[k]
        e = err[k]
        u = (q - 858) / 10

        def fun(v):
            m = temp(q / (1 + v[0] / 299792.458))
            a = np.c_[np.ones(len(u)), u, u * u, m] / e[:, None]
            b = y[k] / e
            return b - a @ np.linalg.lstsq(a, b, rcond=None)[0]

        v = np.arange(-40.0, 71, 4)
        init = v[np.argmin([np.sum(fun([z]) ** 2) for z in v])]
        o = least_squares(fun, [init])
        out.append([float(r["obs_time_rv"]), o.x[0], 1 / np.linalg.norm(o.jac)])
    return np.array(sorted(out))


if __name__ == "__main__":
    d = extract()
    b = extract(10000)
    m = extract(mode="metals")
    c = spectra().T
    assert np.allclose(d[:, 0], c[:, 0])
    np.savetxt(
        "velocities.csv",
        np.c_[d, b[:, 1:], m[:, 1:], c[:, 1:3]],
        delimiter=",",
        header="t,rv,error,rv10k,err10k,metals,errmetals,Ca,errCa",
        comments="",
    )
