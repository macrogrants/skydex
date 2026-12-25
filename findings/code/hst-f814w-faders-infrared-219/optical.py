"""Recompute optical forecasts and fit diagnostics. Requires NumPy and SciPy."""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.special import softmax
from scipy.stats import qmc

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
DRAWS = qmc.Sobol(4, seed=92813).random_base2(14).T[:, :, None]
MODELS = {"steady": 0, "remnant": 2 / 3, "fallback": 5 / 3}
TESTS = [("", 0.05, 1), ("floor10_", 0.10, 1), ("broad_", 0.10, 2)]


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def usable(row):
    return (
        int(row["ok"]) >= 2
        and float(row["cc"]) >= 0.4
        and int(row["nstar"]) >= 5
        and float(row["spread"]) <= 0.25
    )


def site_fit(visits):
    (bright,) = [r for r in visits if r["role"] == "b"]
    (faint,) = [r for r in visits if r["role"] == "f"]
    good = sorted(
        (r for r in visits if usable(r) and r["role"] != "b"), key=lambda r: float(r["mjd"])
    )

    def column(k):
        return np.array([float(r[k]) for r in good])

    ratios = np.stack([column(k) for k in ("rp", "ra", "rg")])
    measured = np.median(ratios, axis=0)
    var = (
        (column("pe") / float(bright["p"])) ** 2
        + (column("ae") / float(bright["a"])) ** 2
        + np.var(ratios, axis=0)
    )
    days = column("mjd")
    first, last = float(bright["mjd"]), float(faint["mjd"])
    test = (days - last) >= 120
    result = {"usable_visits": len(good) + 1, "follow_visits": int(test.sum())}
    if test.any():
        low = np.median([float(faint[k]) for k in ("rp", "ra", "rg")])
        result["first_obs"] = measured[test][0]

    time, dust, blend, amplitude = DRAWS
    elapsed = (days - first) / 365.25 - time * (last - first) / 365.25
    age = np.maximum(elapsed, 0)
    depth = 10 ** (-3 + 5 * dust) * (10 / (age + 0.3)) ** 2
    visible = (1 - 0.25 * blend) * np.exp(-depth)
    for prefix, floor, span in TESTS:
        scale2 = var + floor**2 * (1 + measured**2)
        for name, exponent in MODELS.items():
            power = (
                10 ** (span * (2 * amplitude - 1)) * (1 + age) ** (-exponent) if exponent else 1
            )
            model = np.where(elapsed >= 0, 0.25 * blend + visible * power, 1.0)
            cost = (measured - model) ** 2 / scale2
            # The all-date descriptive minimum is never used to form predictions.
            best = cost.sum(axis=1).min()
            result[prefix + name + "_rms_floor_units"] = np.sqrt(best / len(good))
            if not prefix:
                result[name + "_min_cost"] = best
            if test.any():
                weights = softmax(-0.5 * cost[:, ~test].sum(axis=1))
                forecast = (weights[:, None] * model[:, test]).sum(axis=0)
                result[prefix + name + "_test_MAE"] = abs(measured[test] - forecast).mean()
                if not prefix:
                    result[name + "_first_pred"] = forecast[0]
        if test.any():
            for name, baseline in [("halflight", 0.5), ("constant_low", low)]:
                result[prefix + name + "_test_MAE"] = abs(measured[test] - baseline).mean()
    return result


def main():
    errors = {(r["site"], r["mjd"]): r for r in rows(HERE / "optical-errors.csv")}
    assert len(errors) == 1058
    groups = defaultdict(list)
    for r in rows(ROOT / "recovery-visits.csv"):
        r.update(errors.pop((r["site"], r["mjd"])))
        groups[r["site"]].append(r)
    assert not errors and len(groups) == 219
    scored = []
    for reference in rows(ROOT / "forecasts.csv"):
        site = reference["site"]
        data = groups.pop(site)
        (bright,) = [r for r in data if r["role"] == "b"]
        assert usable(bright) and all(float(bright[k]) > 0 for k in "pag")
        assert bright["date"] == reference["bright_date"]
        assert [r["date"] for r in data if r["role"] == "f"] == [reference["faint_date"]]
        for row in data:
            if usable(row):
                for key in "pag":
                    ratio = float(row[key]) / float(bright[key])
                    assert abs(ratio - float(row["r" + key])) < 1e-7
        fit = site_fit(data)
        for key, value in fit.items():
            assert np.isclose(value, float(reference[key]), rtol=2e-6, atol=1e-9), (
                site,
                key,
                value,
                reference[key],
            )
        if reference["faint_check"] == "low" and fit["follow_visits"]:
            scored.append(fit)
    assert not groups and len(scored) == 45
    print("Verified 219 optical fits. Mean absolute forecast errors for 45 eligible sites")
    names = [*MODELS, "constant_low", "halflight"]
    print("Setting", *names)
    for prefix, _, _ in TESTS:
        print(
            prefix.rstrip("_") or "primary",
            *[
                f"{np.mean([f[prefix + name + '_test_MAE'] for f in scored]):.6f}"
                for name in names
            ],
        )


if __name__ == "__main__":
    main()
