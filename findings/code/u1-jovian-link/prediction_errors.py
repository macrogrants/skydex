"""Print the plotted prediction errors as CSV. Run next to fit.py and its inputs."""

import csv
import json
import sys

import numpy as np
from astropy.time import Time

from fit import ROOT, Directions, refit


def prediction_errors(rows):
    # Refit once per UTC observing night. No MPC check rows enter any fit.
    nights = np.array([int(float(r["mjd"])) for r in rows])
    images = np.array([r["sample"] == "fit" for r in rows])
    errors = np.full(len(rows), np.nan)
    for night in np.unique(nights[images]):
        index = np.flatnonzero(images & (nights == night))
        state = refit(omit_night=int(night))[0]
        delta = Directions([rows[i] for i in index]).evaluate(state)[0]
        errors[index] = np.linalg.norm(delta, axis=1)
    # The previously reported positions are checked against the full image fit.
    errors[~images] = refit()[3]
    if not np.isfinite(errors).all():
        raise ValueError("Missing prediction")
    return errors


if __name__ == "__main__":
    with (ROOT / "positions.csv").open() as stream:
        records = list(csv.DictReader(stream))
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["utc", "year", "error_arcsec", "test", "source"])
    for row, error in zip(records, prediction_errors(records), strict=True):
        t = Time(float(row["mjd"]), format="mjd", scale="utc")
        image = row["sample"] == "fit"
        out.writerow([t.isot, round(t.decimalyear, 7), round(error, 5 if image else 6),
                      "night omitted" if image else "MPC report", row["source"]])

    # These CFHT exposures were opened after the 28-position orbit was frozen.
    with (ROOT / "test_y.csv").open() as stream:
        test = list(csv.DictReader(stream))
    assert {int(float(r["mjd"])) for r in test}.isdisjoint(
        int(float(r["mjd"])) for r in records
    )
    state = np.array(json.loads((ROOT / "orbit.json").read_text())["state"])
    errors = np.linalg.norm(Directions(test).evaluate(state)[0], axis=1)
    for row, error in zip(test, errors, strict=True):
        t = Time(float(row["mjd"]), format="mjd", scale="utc")
        out.writerow([t.isot, round(t.decimalyear, 7), round(error, 6),
                      "2009 held out", row["source"]])
