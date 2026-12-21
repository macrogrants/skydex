"""Empirical optical profile fitting with and without nearby faint optical sources."""

from register import *
from scipy.optimize import minimize
from scipy.ndimage import spline_filter
from optical_deep import ap

n = np.array([-0.0643, 0.2774])
sites = np.array(
    [[0, 0], n, [-0.24, 0.12], [0.2, 0.08], [0.16, 0.2], [-0.24, -0.08], [0.04, -0.36]]
)


def get_psf(d):
    p, v = peaks(d, 1.2, 9, 6, 5000)
    loc = (p - 480) * 0.04
    p = p[(radius(loc) > 1) & (radius(loc) < 15)][:60]
    gridp = grid(30, 0.02)
    a = sample(d, p[:, None, None, :] + gridp / 0.04)
    a -= np.median(a[:, radius(gridp) > 0.41], axis=1)[:, None, None]
    a = a / a[:, 30:31, 30:31]
    ps = np.median(a, axis=0)
    ps /= ps[radius(gridp) < 0.20].sum() / 4
    return spline_filter(ps)


def fit(d, shape, fitr, mode, controls):
    g = grid(11, 0.04)
    g = g[radius(g) < fitr]

    def profile(x):
        return mc(shape, (30 + x[:, ::-1] / 0.02).T, prefilter=False)

    pts = grid(19, 0.66).reshape(-1, 2)
    pts = pts[(radius(pts) > 1.5) & (radius(pts) < 12)]
    val = sample(d, 480 + (controls[:, None, :] + g) / 0.04)
    rand = sample(d, 480 + (pts[:, None, :] + g) / 0.04)
    mat = np.column_stack(
        [*[profile(g - q) for q in sites[1:mode]], np.ones(len(g)), g]
    )

    def calc(off):
        X = np.column_stack([profile(g - off), mat])
        coeff = np.linalg.pinv(X)
        flux = coeff @ val.T
        return np.sum((X @ flux[:, 0] - val[0]) ** 2), flux, rand @ coeff[0]

    err, f, sky = calc(np.zeros(2))
    best = minimize(lambda u: 1e6 * calc(u)[0], [0, 0], bounds=[(-0.065, 0.065)] * 2)
    return [
        *best.x,
        f[0, 0],
        f[1, 0],
        calc(best.x)[1][0, 0],
        mad(sky),
        np.sum(sky >= f[0, 0]),
        len(sky),
        *f[0, 1:],
    ]


if __name__ == "__main__":
    rows = []
    for name in ["B03", "V03", "I03", "g23", "V23", "I23", "Ha01", "Ha25"]:
        d = np.load("deep_" + name + ".npy")
        ps = get_psf(d)
        for mode in [2, 7]:
            for fitr in [0.31, 0.37, 0.43]:
                row = fit(d, ps, fitr, mode, np.zeros((1, 2)))
                if fitr == 0.37:
                    print(name, mode, np.round(row, 4))
                rows.append([name, mode, fitr, *row])
    pd.DataFrame(
        rows,
        columns="filter stars radius dx dy target neighbor free_target mad higher n".split(),
    ).to_csv("optical_psf.csv", index=False)
