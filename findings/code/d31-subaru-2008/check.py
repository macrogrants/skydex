"""Recalculate D31 summary statistics from the accompanying measurements."""
import csv
import json
from math import hypot, sqrt
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def chi2(cov, residual):
    """Compute r^T C^-1 r by solving L y = r with L L^T = C."""
    n = len(residual)
    lower = [[0.0] * n for _ in range(n)]
    y = []
    for i in range(n):
        for j in range(i + 1):
            assert abs(cov[i][j] - cov[j][i]) < 1e-12
            v = cov[i][j] - sum(lower[i][k] * lower[j][k] for k in range(j))
            lower[i][j] = sqrt(v) if i == j else v / lower[j][j]
        y.append((residual[i] - sum(lower[i][j] * y[j] for j in range(i))) / lower[i][i])
    return sum(x * x for x in y)


positions = rows("positions.csv")
axes = ["E", "N"]
labels = [p["ID"] + "_" + a for p in positions for a in axes]
matrix = rows("covariance.csv")
assert len(positions) == 6 and labels == [r["component"] for r in matrix]
covariance = [[float(row[k]) for k in labels] for row in matrix]
for i, p in enumerate(positions):
    for j, a in enumerate(axes):
        k = 2*i + j
        assert abs(sqrt(covariance[k][k]) - float(p["sigma_" + a + "_arcsec"])) < 1e-10

for orbit in rows("orbits.csv"):
    name = orbit["trial"]
    data = [r for r in rows("residuals.csv") if r["trial"] == name]
    assert [(r["ID"], r["UTC"]) for r in data] == [(r["ID"], r["UTC"]) for r in positions]
    offsets = [float(r[f"predicted_minus_measured_{axis}_arcsec"]) for r in data for axis in axes]
    rms = sqrt(sum(v*v for v in offsets) / len(positions))
    cost = chi2(covariance, offsets)
    print(f"{name:10}  radial RMS {rms:.6f} arcsec   chi-square {cost:.6f}")
    assert abs(rms - float(orbit["RMS_radial_arcsec"])) < 1e-7
    assert abs(cost - float(orbit["chi2"])) < 1e-5

frames = rows("frames.csv")
shared = [r for r in frames if r["shared"] == "True"]
assert len({r["mosaic"] for r in frames}) == len(frames) == 196 and len(shared) == 195
assert sum(min(float(r[k + "_difference_weight"]) for k in ["D31", "D101"]) > 0 for r in shared) == 194
deltas = [hypot(*(float(r[f"compact_{k}_arcsec"]) - float(r[f"passing_{k}_arcsec"])
                  for k in ("east", "north"))) for r in shared]
print(f"Largest Q10 vs passing offset over {len(shared)} shared exposures {max(deltas):.6f} arcsec")
assert 0.02335 < max(deltas) < 0.02337

reference = json.loads((ROOT / "controls.json").read_text(encoding="utf-8"))
maps = rows("maps.csv")
for night in reference["simultaneous"]:
    day = night["UTC"]
    sample = [r for r in shared if r["mid_utc"].startswith(day)]
    assert len(sample) == night["common_exposures"]
    assert sum(r["matched_ccd2_control"] == "True" for r in sample) == 23
    separation = median(float(r["sep_arcsec"]) for r in sample)
    assert abs(separation - night["median_separation_arcsec"]) < 1e-5
    moons = [r for r in rows("moons.csv") if r["date"] == day]
    assert len(moons) == 29
    nearest = min(moons, key=lambda r: float(r["D31_min"]))
    assert nearest["name"] == night["D31_nearest_satellite"]
    assert abs(float(nearest["D31_min"]) - night["D31_min_sep_arcsec"]) < 1e-5
    for s in rows("stacks.csv"):
        if s["UTC"] == day:
            grid = [r for r in maps if r["UTC"] == day and r["track"] == s["track"]]
            assert len(grid) == 77 and grid[38]["row"] == "38"
            assert abs(float(grid[38]["col38"]) - float(s["contrast"])) < 0.000006
    scores = [round(float(r["test_score"]), 2) for r in rows("splits.csv")
              if r["track"] == "D31" and r["UTC"] == day and r["sign"] == "1"]
    print(f"{day}  D101 median separation {separation:.2f} arcsec   D31 split contrasts {scores}")
print("September 2 held out", [round(float(r["score"]), 2) for r in rows("held-date.csv") if r["source"] == "D31"])
assert all(r["D101_added_chi2"] < r["D31_added_chi2"] for r in reference["weighting_tests"])
print("D101 adds less chi-square than D31 for u24108b under", len(reference["weighting_tests"]), "weightings")
