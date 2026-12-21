"""Local joint orbit and held-out comparisons for Gaia DR4 545313928648169728."""
from itertools import product
from pathlib import Path
import json
import math

import numpy as np
from scipy.optimize import least_squares
from scipy.signal import lombscargle

ROOT = Path(__file__).resolve().parent
ta, ya, se, angle, pf, chi, dof = np.loadtxt(
    ROOT / "scan.csv", delimiter=",", skiprows=1).T
tv, yv, sv = np.loadtxt(ROOT / "velocity.csv", delimiter=",", skiprows=1).T
n = len(ta)
assert n == 99 and len(tv) == 42 and min(dof) > 0
epoch = np.median(ta)
times = np.r_[ta, tv] - epoch
data = np.r_[ya, yv]
error = np.r_[np.hypot(se * np.sqrt(np.clip(chi / dof, 1, 16)), .03), sv]
s, c = np.sin(angle), np.cos(angle)
base = np.column_stack((s, c, pf, s*times[:n]/365.25, c*times[:n]/365.25))
blocks = np.minimum(5, (6*(times - times.min()) / np.ptp(times)).astype(int))
TAU = 2 * math.pi


def kepler(t, period, e, w, m):
    """In-plane coordinates and dimensionless velocity, with a shared phase."""
    mean = (TAU*t/period + m + np.pi) % TAU - np.pi
    E = mean + .85 * e * np.sign(mean)
    for _ in range(10):
        E -= (E - e*np.sin(E) - mean) / (1 - e*np.cos(E))
    co, sn = np.cos(E), np.sin(E)
    b = np.sqrt(1-e*e)
    x = (co-e)*np.cos(w) - b*sn*np.sin(w)
    y = (co-e)*np.sin(w) + b*sn*np.cos(w)
    v = -b*(b*co*np.cos(w)-sn*np.sin(w))/(1-e*co)
    return x, y, v


def fit(train, annual=False):
    """Refit all parameters on the training subset, including parallax."""
    weights = train/error
    wa, wv = weights[:n], weights[n:]
    lower = [360., .001, -12., -12., .02, -4., .001]
    upper = [445., .93, 12., 12., np.pi-.02, 4., 10.]

    def unpack(z):
        return np.r_[365.25, z] if annual else z

    def predict(z):
        period, e, w, m, inc, node, size = unpack(z)
        x, y, v = kepler(times, period, e, w, m)
        projection = x[:n]*np.cos(angle-node) + y[:n]*np.sin(angle-node)*np.cos(inc)
        matrix = base.copy()
        matrix[:, 2] += size*projection
        coeff = np.linalg.lstsq(matrix*wa[:, None], ya*wa, rcond=None)[0]
        k = TAU*(149597870.7/86400)*size*np.sin(inc)/(period*np.sqrt(1-e*e))
        systemic = np.average(yv-k*v[n:], weights=wv**2)
        return np.r_[matrix @ coeff, systemic+k*v[n:]], k, systemic, coeff[2]

    def residual(z):
        return (predict(z)[0] - data)*weights

    fits = []
    offset = int(annual)
    for w, m, node in product([-2., .9], [-2.3, 0., 2.3], [-.5, 2.65]):
        start = [400., .45, w, m, 2.25, node, .65]
        opt = least_squares(residual, start[offset:],
                            bounds=(lower[offset:], upper[offset:]), max_nfev=300)
        if opt.success and predict(opt.x)[3] > 0:
            fits.append(opt)
    opt = min(fits, key=lambda result: result.cost)
    model, k, systemic, plx = predict(opt.x)
    p, e, w, m, inc, node, size = unpack(opt.x)
    return model, dict(days=p, eccentricity=e, omega_rad=w, mean_anomaly_rad=m,
                       node_rad=node, inclination_rad=inc, semiamplitude_kms=k,
                       systemic_kms=systemic, parallax_mas=plx, a1_au=size)


def comparison():
    errors = {k: np.full(len(times), np.nan) for k in ["joint", "year", "constant"]}
    fold_rms = []
    for fold in range(6):
        train = blocks != fold
        wa = train[:n]/error[:n]
        coeff = np.linalg.lstsq(base*wa[:, None], ya*wa, rcond=None)[0]
        gamma = np.average(yv, weights=train[n:]/sv**2)
        control = np.r_[base @ coeff, np.full(len(tv), gamma)]
        for key in errors:
            pred = control if key == "constant" else fit(train, key == "year")[0]
            errors[key][~train] = (pred - data)[~train]
        fold_rms.append({k: float(np.mean(r[n:][~train[n:]]**2)**.5)
                         for k, r in errors.items()})
    pooled = {k: dict(velocity_kms=np.mean(r[n:]**2)**.5,
                      along_scan_mas=np.mean(r[:n]**2)**.5) for k, r in errors.items()}
    return dict(pooled=pooled, velocity_folds=fold_rms,
                wins=sum(f["joint"] < f["year"] for f in fold_rms))


def check_velocities():
    """Scan velocities without positions or an orbital-period starting guess."""
    freq = np.linspace(1/2200, 1/2, 30001)

    def peak(y, floor=0.):
        power = lombscargle(tv-epoch, y, TAU*freq, weights=1/(sv**2+floor**2),
                            floating_mean=True, normalize=True)
        i = np.argmax(power)
        return dict(days=1/freq[i], power=power[i])

    # Sampling diagnostics only. These use uncorrelated noise at the quoted errors.
    rng = np.random.default_rng(402)
    noise = rng.normal(size=len(tv))*sv
    injected = 20*np.sin(TAU*(tv-epoch)/250.) + noise
    return dict(original=peak(yv), floor5=peak(yv, 5.), noise=peak(noise),
                injected250=peak(injected))


if __name__ == "__main__":
    _, best = fit(np.ones(len(times), bool))
    result = dict(epoch_day=epoch, n_scan=n, n_velocity=len(tv),
                  fit=best, check=check_velocities(), validation=comparison())
    print(json.dumps(result, indent=2, allow_nan=False))
