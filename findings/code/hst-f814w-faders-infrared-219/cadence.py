"""Refit the two-channel forecasts from daily differential measurements. Requires NumPy."""

import csv
from collections import defaultdict
from datetime import date
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parent


def rows(path):
    with path.open(newline="") as source:
        yield from csv.DictReader(source)


def mjd(day):
    return (date.fromisoformat(day) - date(1858, 11, 17)).days


def fit(data, fraction=0.7):
    """Fit the first block only. Return test errors in the two channels separately."""
    if len(data) < 12:
        return
    t = data[:, 0] - data[0, 0]
    train = np.arange(len(t)) < int(fraction * len(t))
    if t[-1] < 600 or t[train][-1] < 400 or np.ptp(t[~train]) < 90:
        return
    x = data[:, 1:]
    y = (x - x[train].mean(0)) / np.maximum(x[train].std(0), 1.0e-9)
    periods = 1 / np.linspace(1 / min(t[train][-1] / 1.5, 1500), 1 / 120, 401)
    phase = 2 * np.pi * t[None, :] / periods[:, None]
    basis = np.stack([np.ones_like(phase), np.cos(phase), np.sin(phase)], axis=2)
    design = basis[:, train]
    weights = np.linalg.pinv(design, rcond=1.0e-7) @ y[train]
    costs = np.sum((design @ weights - y[train]) ** 2, axis=(1, 2))
    costs[np.linalg.cond(design) > 30] = np.inf
    if not np.isfinite(costs).any():
        return
    j = np.argmin(costs)
    wave = basis[j, ~train] @ weights[j]
    linear = np.column_stack([np.ones_like(t), t / 365.25])
    line = linear[~train] @ np.linalg.lstsq(linear[train], y[train], rcond=None)[0]
    target = y[~train]
    flat = np.mean(target**2, axis=0)
    trend = np.mean((target - line) ** 2, axis=0)
    error = np.mean((target - wave) ** 2, axis=0)
    return dict(
        period=periods[j],
        wave=error,
        flat=flat,
        line=trend,
        both=np.all(error < np.minimum(flat, trend)),
        half=np.all(error < 0.5 * np.minimum(flat, trend)),
        y=y,
        train=train,
    )


def cooling(data, row, model, response):
    """Three power histories. Select each shape before inspecting its test error."""
    t, train, y = data[:, 0], model["train"], model["y"]
    b, f = (mjd(row[k]) for k in ("bright_date", "faint_date"))
    grid = np.meshgrid(
        np.linspace(b, f, 5),
        [0, 0.25, 0.5, 0.75, 1],
        np.geomspace(200, 1800, 22),
        [1, 5, 20, 1.0e8],
    )
    event, rate, temp, tau = [x.reshape(-1, 1) for x in grid]
    age = (t[None, :] - event) / 365.25
    radius = 1 + rate * (age - age[:, :1]) / (age[:, :1] + 0.3)
    absorbed = -np.expm1(-tau / radius**2)
    for name, alpha in [("star", 0.0), ("remnant", 2.0 / 3), ("fallback", 5.0 / 3)]:
        power = ((1 + age) / (1 + age[:, :1])) ** (-alpha)
        logtemp = np.log(temp * power**0.25 / radius**0.5)
        shapes = np.stack(
            [np.interp(logtemp, response[0], curve, left=0) for curve in response[1:]], axis=2
        )
        shapes *= (power * absorbed)[:, :, None]
        centered = shapes - shapes[:, train].mean(1, keepdims=True)
        trial = centered[:, train]
        amp = np.maximum((trial * y[train]).sum(1), 0) / np.maximum((trial**2).sum(1), 1.0e-25)
        loss = (centered * amp[:, None, :] - y) ** 2
        i = np.argmin(loss[:, train].sum((1, 2)))
        model[name] = loss[i, ~train].mean(0)


def verify(scores):
    survey = {r["site"]: r for r in rows(scores)}
    samples = defaultdict(list)
    for r in rows(BASE / "spitzer-days.csv"):
        assert r["HSC"] == survey[r["site"]]["HSC"]
        samples[r["site"]].append([float(r[k]) for k in ("mjd", "I1_delta_uJy", "I2_delta_uJy")])
    assert samples.keys() == survey.keys() and len(samples) == 219
    response = np.loadtxt(BASE / "spitzer-response.csv", delimiter=",", skiprows=1).T
    full, post, triples = [], [], []
    kept = after = 0
    for site, obs in samples.items():
        data = np.asarray(obs)
        r = survey[site]
        assert np.isfinite(data).all() and np.all(np.diff(data[:, 0]) > 0)
        assert len(data) == int(r["paired_days"])
        if r["faint_check"] != "low":
            continue
        kept += len(data)
        trials = [fit(data, f) for f in (0.6, 0.7, 0.8)]
        main = trials[1]
        assert bool(main) == bool(r["TRAIN_period_days"])
        if main:
            full.append(main)
            assert bool(main["both"]) == (r["cycle_wins_both"] == "True")
            assert bool(main["half"]) == (r["cycle_halves_both"] == "True")
            np.testing.assert_allclose(main["period"], float(r["TRAIN_period_days"]), rtol=1.0e-6)
        if all(trials):
            triples.append(trials)
        late = data[data[:, 0] > mjd(r["faint_date"])]
        after += int(len(late) > 0)
        model = fit(late)
        assert bool(model) == bool(r["postIR_holdout"])
        if model:
            cooling(late, r, model, response)
            for k in ("star", "remnant", "fallback"):
                np.testing.assert_allclose(model[k].mean(), float(r["postIR_" + k]), rtol=1.0e-5)
            # The per-channel audit used the seven-digit period printed in the survey table.
            period = float(r["postIR_cycle_TRAIN_period_days"])
            np.testing.assert_allclose(period, model["period"], rtol=1.0e-6)
            t = late[:, 0] - late[0, 0]
            phase = 2 * np.pi * t / period
            a = np.column_stack([np.ones_like(t), np.cos(phase), np.sin(phase)])
            tr, y = model["train"], model["y"]
            prediction = a[~tr] @ np.linalg.lstsq(a[tr], y[tr], rcond=None)[0]
            rounded = ((prediction - y[~tr]) ** 2).mean(0)
            for k, err in [("wave", rounded), ("flat", model["flat"])]:
                np.testing.assert_allclose(
                    err, [float(r["postIR_" + k + i]) for i in "12"], rtol=1.0e-7
                )
            assert np.all(rounded < model["flat"]) == np.all(model["wave"] < model["flat"])
            assert model["both"] == (r["postIR_cycle_cycle_wins_both"] == "True")
            post.append(model)
    assert sum(map(len, samples.values())) == 3176 and kept == 3122 and after == 44
    assert (len(full), sum(m["both"] for m in full), sum(m["half"] for m in full)) == (69, 29, 16)
    periods = [[m["period"] for m in t] for t in triples if all(m["both"] for m in t)]
    assert (len(triples), len(periods), sum(max(p) <= 1.1 * min(p) for p in periods)) == (
        53,
        12,
        8,
    )
    names = ("star", "remnant", "fallback", "wave")
    each = [sum(np.all(m[k] < m["flat"]) for m in post) for k in names]
    avg = [sum(m[k].mean() < m["flat"].mean() for m in post) for k in names]
    assert len(post) == 21 and each == [3, 3, 2, 10] and avg == [6, 5, 5, 13]
    assert sum(m["both"] for m in post) == 6
    print("219 positions, 3176 paired days, 3122 days at 215 retained positions")
    print("69 eligible. Wave beats both baselines at 29 and halves both errors at 16.")
    print("53 eligible at all three splits, 12 win throughout, 8 periods agree to 10%.")
    print(
        "Post-fade wins against a constant in each band among 21 sites",
        dict(zip(names, map(int, each))),
    )
    print("Post-fade wave beats both baselines in both bands at 6 sites.")


if __name__ == "__main__":
    verify(BASE / "forecasts.csv")
