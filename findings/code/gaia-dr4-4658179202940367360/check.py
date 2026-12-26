"""Check one star's dip, spacing and historical prediction from the three local tables."""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares, minimize_scalar

here = Path(__file__).parent


def dip(dt, half, power):
    return np.maximum(0, 1 - (dt / half) ** 2) ** power


# Roman. Measure each star relative to its own out-of-dip level.
r = pd.read_csv(here / "roman.csv").set_index("bjd_wfi")
normal = r.index.to_series().between(61374.35, 61374.72)
target = r.target_njy.dropna()
t = target.index.to_numpy() - 61374
y = (target / target[normal].median()).to_numpy()


def residual(par):
    mid, depth, half, power, base, trend = par
    model = base - depth * dip(t - mid, half, power)
    model -= trend * np.cos(np.pi * (t - mid) / 1.407138) ** 2
    return (y - model) / 0.012


mid, depth, half, power, *_ = least_squares(
    residual, [0.09, 0.28, 0.16, 2.5, 1, 0], loss="soft_l1"
).x
epoch = 61374 + mid
print(f"Roman: {len(target)} target, {r.neighbor_njy.count()} neighbor")
print(f"Minimum BJD(TDB) {epoch + 2400000.5:.6f}, depth {depth:.2%}")
print(f"Hours at half depth: {48 * half * np.sqrt(1 - 0.5 ** (1 / power)):.2f}")


def loss(s):
    low = abs(s.index - epoch) < 0.035
    return 1 - s[low].median() / s[normal].median()


print(
    f"Alternating exposures: {loss(target.iloc[::2]):.1%}, {loss(target.iloc[1::2]):.1%}"
)
pair = r.dropna()
print(
    f"Same frames: target {loss(pair.target_njy):.2%}, blended {loss(pair.target_njy + pair.neighbor_njy):.2%}"
)

# Refit the interval near the reported value. Allow each band its own level and depth.
a = pd.read_csv(here / "timing.csv")
dt = a.bjd.to_numpy() - epoch
cycles = np.rint(dt / 1.407138)
flux = a.flux.to_numpy()
band = pd.factorize(a.series)[0]


def period(counts, shift):
    def sums(v):
        return np.bincount(band, weights=counts * v)

    n = np.maximum(sums(1), 1)
    centered = flux - (sums(flux) / n)[band]

    def objective(delta):
        model = dip(dt - shift - cycles * (1.407138 + delta * 1e-6), half, power)
        variance = sums(model**2) - sums(model) ** 2 / n
        # Reduction in squared residuals for a nonnegative dip in each band.
        return -np.sum(
            np.minimum(sums(centered * model), 0) ** 2 / np.maximum(variance, 1e-10)
        )

    best = minimize_scalar(objective, bounds=(-24, 24), method="bounded")
    return 1.407138 + best.x * 1e-6


p = period(np.ones(len(a)), 0)
hours, minutes = divmod(round(p * 1440), 60)
print(
    f"{len(a)} measurements: {p:.6f} d = {hours} h {minutes} min. Twice this: {2 * p:.2f} d"
)
halfway = y[abs(t - mid - p / 2) < 50 / 1440]
print(f"Halfway to next dip: {len(halfway)} readings, median {np.median(halfway):.1%}")
rng = np.random.default_rng(11)
survey = a.series.str.split().str[0]
night = pd.factorize(pd.MultiIndex.from_arrays([survey, np.floor(a.bjd - 0.7)]))[0]
groups = [np.unique(night[i]) for i in a.groupby(survey, sort=False).indices.values()]
draws = []
for _ in range(1000):
    shift = rng.normal(0, 0.0015)
    sample = np.concatenate([rng.choice(g, len(g)) for g in groups])
    draws.append(period(np.bincount(sample, minlength=night.max() + 1)[night], shift))
print(
    f"Night resampling, half the central 68% range: {np.diff(np.quantile(draws, [0.16, 0.84]))[0] / 2:.6f} d"
)

# The prediction below was fixed before the Mosaic II archive test.
b = pd.read_csv(here / "blanco.csv")
prediction = 1.4071373829883298
dt_old = b.bjd - 61374.091225860444
b["expected"] = dip(
    dt_old - np.rint(dt_old / prediction) * prediction, 0.175217, 3.37846
)
stars = ["target", "neighbor"]
b[stars] /= b.groupby("processing")[stars].transform("median")
by_date = b.groupby(b.utc.str[:10])
nights = by_date[["expected", *stars]].median()
deep = nights.expected > 0.5
baseline = nights.loc[nights.expected == 0, stars].median()
relative = nights[stars] / baseline
print(
    f"{len(b)} exposures on {len(nights)} nights, {(nights.expected == 0).sum()} outside dips"
)
dec21 = (b.set_index("utc")[stars] / baseline).filter(like="2001-12-21", axis=0)
print(dec21.round(4))
print(
    f"Dec 21: first {dec21.target.iloc[0]:.0%}, median of next three {dec21.target.iloc[1:].median():.0%}"
)
print(
    f"Below baseline on {(relative.target[deep] < 1).sum()} of {deep.sum()} predicted deep nights"
)
print(relative[deep].round(4))
print("Medians:", relative[deep].median().round(4).to_dict())


def depth_fit(table):
    design = np.column_stack([np.ones(len(table)), -table.expected])
    level, drop = np.linalg.lstsq(design, table.target, rcond=None)[0]
    return drop / level


omissions = [depth_fit(nights.drop(day)) for day in nights.index]
error = np.std(omissions) * np.sqrt(len(nights) - 1)
print(f"Mosaic II depth: {depth_fit(nights):.1%} +/- {error:.1%}")

# Shuffle among nights of the same processing type. Keep the prediction fixed.
groups = by_date.processing.first()
expected = (
    nights.expected - nights.expected.groupby(groups).transform("mean")
).to_numpy()
observed = -expected @ nights.target.to_numpy()
rng = np.random.default_rng(251218)
exceed = 0
for _ in range(100):
    shuffled = np.empty((1000, len(nights)))
    for idx in groups.groupby(groups).indices.values():
        block = np.broadcast_to(
            nights.target.to_numpy()[idx], (len(shuffled), len(idx))
        )
        shuffled[:, idx] = rng.permuted(block, axis=1)
    exceed += np.count_nonzero(-shuffled @ expected >= observed)
print(f"Date shuffles matching or beating the observed agreement: {exceed}/100000")
