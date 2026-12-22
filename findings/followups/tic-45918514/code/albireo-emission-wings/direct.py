from solver import *
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from templates import build


# Replace the putative companion in the masked model, preserving donor and actual residual noise.
def project(name):
    d0 = np.load(name + ".npz")
    w = d0["wave"]
    weight = float(d0["lc"])
    func = lambda arr: CubicSpline(w, gaussian_filter1d(arr, 11 / 10))
    a = weight * func(d0["p"])(lam / (1 + (gamma - k1 * s[:, None]) / C))
    h = (1 - weight) * func(d0["h"])(
        lam / (1 + (gamma + d0["k"][d0["D"].argmax()] * s[:, None]) / C)
    )
    return a, h


if __name__ == "__main__":
    f, w = data(1.15)
    p, h = project("masked")
    for rot in [30, 150, 250]:
        for k in [0, 10, 26, 50]:
            hot = 0.60 * build(16000, rot)(lam / (1 + (gamma + k * s[:, None]) / C))
            hot = data(1.15, hot)[0]
            run(f"inj{rot}_{k}", 1.15, 20000, inj=hot - h)
    a, gas = project("all")
    f, w = data(-1)
    # Hold the fitted gas profile stationary. Retain the residuals.
    for k in [0, 10, 26]:
        ds = np.load("all.npz")
        gh = 0.6 * CubicSpline(ds["wave"], gaussian_filter1d(ds["h"], 11 / 10))(
            lam / (1 + (gamma + k * s[:, None]) / C)
        )
        run(f"gas{k}", -1, 20000, inj=gh - gas)
