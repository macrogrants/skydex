from scipy.interpolate import CubicSpline
from orbit import wave
import numpy as np

files = ["344116200.csv", "566816214.csv"]


def read(name):
    return np.loadtxt(name, delimiter=",").T


blocks = [
    (4200, 4570),
    (4570, 4950),
    (4950, 5350),
    (5350, 5570),
    (5590, 5850),
    (5920, 6250),
    (6370, 6670),
    (6670, 6840),
    (7020, 7150),
    (7400, 7540),
    (7750, 8090),
    (8400, 8700),
    (8700, 8900),
]


def main():
    x, *f = np.loadtxt("lowres.csv", delimiter=",").T
    v = np.arange(-155.0, 32.0, 1)
    scores = []
    for name in files:
        wl, y, iv = read(name)
        out = []
        for spectrum in f:
            tpl = CubicSpline(x, spectrum)
            grids = []
            for l, h in blocks:
                use = (wl > l) & (wl < h) & (iv > 0) & np.isfinite(y)
                wave0, Y = wl[use], y[use]
                err = np.hypot(iv[use] ** -0.5, np.median(Y) * 0.035)
                poly = (
                    np.polynomial.legendre.legvander((wave0 - l) * 2 / (h - l) - 1, 3)
                    / err[:, None]
                )
                m = (
                    tpl(wave0[None, :] / (1 + v[:, None] / 299792.458))[:, :, None]
                    * poly
                )
                wt = 1.0
                for _ in range(5):
                    mt = (m * wt).transpose(0, 2, 1)
                    h0 = np.linalg.solve(mt @ m, (mt @ (Y / err))[..., None])
                    res = (m @ h0)[:, :, 0] - Y / err
                    wt = 1 / (1 + (res[:, :, None] / 2.5) ** 2)
                grids.append((6.25 * np.log1p((res / 2.5) ** 2)).sum(axis=1))
            out.append(grids)
        scores.append(out)
    scores = np.array(scores)
    chi = scores.sum(axis=2)
    print("robust velocities and minima", v[chi.argmin(-1)], chi.min(-1).round())
    j = chi.min(-1).sum(0).argmin()
    print(
        "choice",
        j,
        "blue,red",
        v[scores[:, j, :4].sum(1).argmin(-1)],
        v[scores[:, j, 4:].sum(1).argmin(-1)],
    )
    rng = np.random.default_rng(821)
    ids = rng.multinomial(len(blocks), np.ones(len(blocks)) / len(blocks), size=10000)
    vals = v[(ids @ scores[:, j]).argmin(axis=-1)]
    print(
        "block resampling",
        np.percentile(
            np.vstack([vals, vals[1] - vals[0]]), [2.5, 16, 50, 84, 97.5], axis=1
        ),
    )
    t = np.array([float(open(k).readline().split()[1]) for k in files]) - 55197
    a = wave(t, 904.70655, 0.638673, 2409.45215, np.radians(325.25754)) * 18.21
    print("tdays", t, "predicted", a, "observed", v[chi[:, j].argmin(-1)])
    np.savez("rob.npz", v=v, chi=chi[:, j], vals=vals, model=a)


if __name__ == "__main__":
    main()
