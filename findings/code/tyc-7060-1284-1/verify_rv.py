#!/usr/bin/env python3
"""Standalone standard-library verifier for TYC 7060-1284-1 (Gaia DR4 2900973541973793792).

Reads the 53 Gaia DR4 radial velocities from velocities.csv in the same folder
and recomputes the weighted Keplerian RV fit (K, gamma, chi2) and the winter
2026-2027 velocity forecast using the published Gaia DR4 orbital elements.
"""
from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path
import math

P = 3012.7514913161517
E = 0.08099414514956167
W = math.radians(25.56320137109689)
TP = -966.2274898467558
D0 = dt.datetime(2017, 7, 2, 9)


def factor(t):
    """Dimensionless velocity for fixed orbital elements, t in days."""
    mean = math.tau * ((t - TP) / P % 1)
    anomaly = mean
    for _ in range(12):
        step = (anomaly - E * math.sin(anomaly) - mean) / (1 - E * math.cos(anomaly))
        anomaly -= step
        if abs(step) < 1e-14:
            break
    true = math.atan2(math.sqrt(1 - E**2) * math.sin(anomaly), math.cos(anomaly) - E)
    return math.cos(true + W) + E * math.cos(W)


def main():
    with Path(__file__).with_name("velocities.csv").open(newline="") as stream:
        rows = [(float(r["days_since_J2017.5"]), float(r["rv_kms"]), float(r["rv_err_kms"]))
                for r in csv.DictReader(stream)]
    if len(rows) != 53 or any(row[2] <= 0 or not all(map(math.isfinite, row))
                              for row in rows):
        raise ValueError("Expected 53 finite measurements with positive errors")

    # Fit velocity = gamma + K * factor by weighted least squares.
    data = [(factor(t), v, 1 / s**2) for t, v, s in rows]
    weight = sum(w for x, v, w in data)
    xbar = sum(w * x for x, v, w in data) / weight
    vbar = sum(w * v for x, v, w in data) / weight
    xx = sum(w * (x - xbar)**2 for x, v, w in data)
    K = sum(w * (x - xbar) * (v - vbar) for x, v, w in data) / xx
    gamma = vbar - K * xbar
    chi2 = sum(w * (v - gamma - K * x)**2 for x, v, w in data)
    span = max(rows)[0] - min(rows)[0]
    print(f"N = {len(rows)}, span = {span:.1f} d (P/span = {P/span:.2f}x)")
    print(f"K = {K:.2f} +/- {1/math.sqrt(xx):.2f} km/s, gamma = {gamma:.2f} km/s, "
          f"chi2 = {chi2:.1f} for {len(rows)-2} dof")
    results = [round(K, 1), round(1/math.sqrt(xx), 1), round(gamma, 1), round(chi2, 1)]
    for iso in ("2026-12-15", "2027-03-15"):
        days = (dt.datetime.fromisoformat(iso) - D0).total_seconds() / 86400
        pred = gamma + K * factor(days)
        print(f"Forecast {iso}: {pred:.1f} km/s")
        results.append(round(pred, 1))
    if results != [5.2, 0.2, 38.4, 46.5, 33.7, 34.0]:
        raise SystemExit("Fit or forecasts differ from the reported values")


if __name__ == "__main__":
    main()
