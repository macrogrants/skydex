"""Check the three published K2 ephemerides on supplied EVEREST residuals. Python 3.9+, no packages."""
import csv
import json
import math
import statistics as st
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def summarize(xs):
    return [len(xs), round(st.mean(xs), 2), round(st.stdev(xs) / math.sqrt(len(xs)), 2)]


def measure(points, period, t0):
    # Work in BKJD throughout. Equal weights per transit, even when sampling differs.
    sequence = defaultdict(list)
    for t, flux in points:
        cycle = round((t - t0) / period)
        hours = (t - t0 - period * cycle) * 24
        sequence[cycle].append((hours, flux))
    depths = []
    midpoint = (min(t for t, _ in points) + max(t for t, _ in points)) / 2
    for cycle, visits in sequence.items():
        core = [f for h, f in visits if abs(h) <= 0.5]
        before = [f for h, f in visits if -3 <= h <= -1.5]
        after = [f for h, f in visits if 1.5 <= h <= 3]
        if core and before and after:
            depth = st.mean(before + after) - st.mean(core)
            depths.append((t0 + cycle * period, depth))
    return dict(full=summarize([d for _, d in depths]),
                first=summarize([d for t, d in depths if t < midpoint]),
                last=summarize([d for t, d in depths if t >= midpoint]))


def fold(points, period, t0):
    # Plot at the old, published timing. Errors show scatter of individual cadences.
    bins = defaultdict(list)
    for t, flux in points:
        hours = math.remainder(t - t0, period) * 24
        if -3 <= hours < 3:
            bins[math.floor(hours * 4)].append(flux)
    return [[(i + 0.5) / 4, *summarize(fs)[1:]] for i, fs in sorted(bins.items()) if len(fs) >= 2]


def analyze():
    results = {}
    with (ROOT / "catalog.csv").open() as table:
        for row in csv.DictReader(table):
            epic = row["epic"]
            with (ROOT / (epic + ".csv")).open() as data:
                points = [(float(r["bkjd"]), float(r["residual_ppm"])) for r in csv.DictReader(data)]
            p, e, fit_p, fit_e = (float(row[k]) for k in ("published_P_d", "published_BKJD", "fit_P_d", "fit_BKJD"))
            dt = math.remainder(fit_e - e, fit_p) * 1440
            results[epic] = dict(cadences=len(points), fitted_minus_published_minutes=round(dt, 3),
                                 published=measure(points, p, e), half_orbit=measure(points, p, e + p / 2),
                                 fitted=measure(points, fit_p, fit_e), plot=fold(points, p, e))
    return results


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2))
