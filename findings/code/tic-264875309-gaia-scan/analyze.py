"""TIC 264875309. Run with Python 3.12, NumPy, SciPy and pandas, offline."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from scipy.stats import chi2, spearmanr

HERE = Path(__file__).resolve().parent
Q = pd.read_csv(HERE / "visits.csv", float_precision="round_trip")
T = Q.t.to_numpy() / 365.25 - 7.5                # Julian years from 2017.5
A = np.deg2rad(Q.angle.to_numpy())
SCAN = np.column_stack([np.sin(A), np.cos(A)])  # east, north
K = 2 * np.pi * np.arange(1, 5) / (18 * Q.pitch.to_numpy()[:, None])
AMP = Q[["h1", "h2", "h3", "h4"]].to_numpy()
PHASE = Q[["p2", "p3", "p4"]].to_numpy()
FIELD = Q.fov.to_numpy()
ALL = np.arange(len(Q))
BLOCK = np.minimum(4, (5 * (T - min(T)) / np.ptp(T)).astype(int))
DAYS, DAY = np.unique(np.floor(Q.t), return_inverse=True)
PLX, AU_YR = 5.949468057483783, 4.74047          # mas, km/s
MU, DEPTH = 4 * np.pi**2 * 1.4, 15.0           # AU^3/yr^2, AU


def trajectory(x, rv=None):
    """x = [east, north, light fraction, east rate, north rate, inward accel]."""
    pos = np.tile(x[:2], (len(T), 1))
    if rv is None:
        if len(x) >= 5:
            pos += np.outer(T, x[3:5])
        if len(x) == 6:
            pos -= 0.5 * np.outer(T**2, x[5] * x[:2] / np.linalg.norm(x[:2]))
        return pos

    # For each illustrative velocity refit the sky state at fixed mass and depth.
    initial = np.r_[x[:2] / PLX, DEPTH, x[3:5] / PLX, rv / AU_YR]

    def rhs(t, y):
        return np.r_[y[3:], -MU * y[:3] / np.linalg.norm(y[:3])**3]

    for end in (min(T), max(T)):
        use = T * end > 0
        sol = solve_ivp(rhs, (0, end), initial, method="DOP853",
                        rtol=2e-10, atol=1e-11, dense_output=True)
        if not sol.success:
            raise RuntimeError(sol.message)
        pos[use] = sol.sol(T[use])[:2].T * PLX
    return pos


def projection(x, rv=None):
    return (trajectory(x, rv) * SCAN).sum(axis=1)


def fit(n=5, train=ALL, rv=None, start=None):
    """Use integer row indices so repeated bootstrap days keep their weights."""
    def residual(x):
        gap = projection(x, rv)
        z = 1 - x[2] + x[2] * np.exp(-1j * K * gap[:, None])
        amp = np.abs(z)
        for field in [0, 1]:
            j = train[FIELD[train] == field]
            if not len(j):
                j = train
            scale = (amp[j] * AMP[j]).sum(0) / (amp[j]**2).sum(0)
            amp[FIELD == field] *= scale
        phase = np.angle(z[:, 1:] * z[:, :1].conj() ** np.arange(2, 5))
        return np.c_[AMP - amp, 0.6 * np.angle(np.exp(1j * (PHASE - phase)))]

    lo, hi = [-150, 40, .1, -45, -45, -20], [100, 250, .49999, 45, 45, 20]
    if rv is not None:
        lo, hi = [-100, 80, .2, -20, -20], [40, 210, .49, 40, 20]
    if start is None:
        start = [-30., 146., .41, 10., -2., 0.]
    sol = least_squares(lambda x: residual(x)[train].ravel(), start[:n],
                        bounds=(lo[:n], hi[:n]), ftol=1e-10)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.x, residual(sol.x)


def held(groups, n, rv=None):
    errors = []
    for group in np.unique(groups):
        test = groups == group
        _, err = fit(n, ALL[~test], rv)
        errors.append(err[test])
    return np.sqrt(np.mean(np.vstack(errors)**2))


def geometry(x):
    return np.r_[np.linalg.norm(x[:2]), np.degrees(np.arctan2(*x[:2])) % 360,
                 x[2], x[3:5]]


def bootstrap(x):
    # Preserve the original stream position after the preceding 52-day sample.
    rng = np.random.default_rng(6109023)
    rng.integers(52, size=(240, 52))
    groups = [ALL[DAY == i] for i in range(len(DAYS))]
    draws = []
    for ids in rng.integers(len(DAYS), size=(240, len(DAYS))):
        rows = np.concatenate([groups[i] for i in ids])
        draws.append(geometry(fit(train=rows, start=x)[0]))
    return np.percentile(draws, [2.5, 97.5], axis=0)


def velocities(gap):
    use = Q.radial_velocity.notna()
    g = gap[use]
    v, sigma = Q.loc[use, ["radial_velocity", "radial_velocity_error"]].to_numpy().T
    days, group = np.unique(DAY[use], return_inverse=True)
    design = np.c_[np.ones(len(g)), g]

    def regress(w):
        return np.linalg.lstsq(design * w[:, None], v * w, rcond=None)[0]

    rng = np.random.default_rng(264875)
    slopes = []
    for _ in range(3000):
        count = np.bincount(rng.integers(len(days), size=len(days)), minlength=len(days))
        slopes.append(regress(np.sqrt(count[group]) / sigma)[1])
    return regress(1 / sigma), np.percentile(slopes, [2.5, 97.5]), spearmanr(g, v).statistic


def chance():
    # Counts from the DR3 annulus specified in the finding. Uniform Poisson sky.
    def cap(deg):
        return 4 * np.pi * np.sin(np.deg2rad(deg) / 2)**2

    ratio = cap(.15 / 3600) / (cap(2) - cap(.05))
    for count in [2, 2 + 66, 18447]:
        mean95 = .5 * chi2.ppf(.95, 2 * (count + 1)) * ratio
        print(f"Random sight line, N={count}, 95% upper {-np.expm1(-mean95):.3g}")


def main():
    peaks = pd.read_csv(HERE / "peaks.csv")
    assert Q.transit_id.is_unique and len(Q) == 83 and len(DAYS) == 56
    for label, sample in peaks.groupby("sample"):
        for name, subset in [("along", sample.proj > .9), ("across", sample.proj < .35)]:
            print(label, name, (sample.mult[subset] >= .5).sum(), "/", subset.sum())
    x, _ = fit()
    print("Separation, PA, fraction, east rate, north rate", geometry(x))
    print("Day bootstrap 2.5 and 97.5 percent", bootstrap(x))
    gap = projection(x)
    align = abs(gap) / np.linalg.norm(trajectory(x), axis=1)
    for band in ["g_mag", "bp_mag", "rp_mag"]:
        along, across = Q.loc[align > .90, band], Q.loc[align < .35, band]
        print(band, along.count(), across.count(), along.median() - across.median())
    print("Predicted G loss", -2.5 * np.log10(1 - x[2]))
    print("RV (intercept, slope), slope interval, rank correlation", velocities(gap))
    print("Illustrative blend slope", .1451 * x[2])
    print("Acceleration, full and by field", fit(6)[0][5],
          [float(fit(6, ALL[FIELD == f])[0][5]) for f in [0, 1]])
    for label, groups in [("time", BLOCK), ("days", DAY % 5), ("row", Q.row.to_numpy()),
                          ("angle", Q.angle.to_numpy() % 180 // 30)]:
        fixed, linear, curved = [held(groups, n) for n in [3, 5, 6]]
        print(label, "RMS", np.round([fixed, linear, curved], 7),
              "gains", f"{1-linear/fixed:.2%}", f"{1-curved/linear:.2%}")
    print("Projected AU, km/s", geometry(x)[0] / PLX, np.linalg.norm(x[3:5]) * AU_YR / PLX)
    tracks = []
    for rv in [4., 6.]:
        y, _ = fit(rv=rv)
        r = np.hypot(np.linalg.norm(y[:2]) / PLX, DEPTH)
        v = np.hypot(np.linalg.norm(y[3:5]) * AU_YR / PLX, rv)
        escape = AU_YR * np.sqrt(2 * MU / r)
        print(f"Trial {rv:+g}, speed {v:.3f}, escape {escape:.3f}, "
              f"bound {v < escape}, held RMS {held(BLOCK, 5, rv):.8f}")
        tracks.append(trajectory(y, rv))
    print("Max trial difference (mas)", np.linalg.norm(tracks[0] - tracks[1], axis=1).max())
    chance()


if __name__ == "__main__":
    main()
