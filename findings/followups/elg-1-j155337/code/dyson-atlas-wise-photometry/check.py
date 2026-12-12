"""Recalculate the WISE excess statistics from the per-fit fluxes, using Python 3."""
from pathlib import Path
from math import hypot, isfinite
import csv

def run():
    with Path(__file__).with_name("photometry.csv").open(encoding="utf8") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 40
    for band, calibration in [("W3", 0.045), ("W4", 0.057)]:
        sample = [r for r in rows if r["band"] == band]
        assert len(sample) == 20
        columns = ("half", "sky_order", "dx_arcsec", "dy_arcsec")
        assert len({tuple(r[k] for k in columns) for r in sample}) == 20
        for half in ("A", "B"):
            ids = {r["frames"] for r in sample if r["half"] == half}
            assert len(ids) == 1 and len(set(next(iter(ids)).split())) == 4
        assert len({k for r in sample for k in r["frames"].split()}) == 8
        for fit, star in [("point", "best"), ("point", "upper"), ("broad", "upper")]:
            scores = []
            for row in sample:
                flux = float(row[fit + "_mjy"])
                err = float(row[fit + "_err_mjy"])
                ref = float(row[star + "_star_mjy"])
                value = (flux - ref) / hypot(err, calibration * flux)
                assert isfinite(value) and err > 0
                scores.append(value)
            print(f"{band}  {fit:5}  {star:5}  {min(scores):6.2f} to {max(scores):6.2f}"
                  f"   {sum(v >= 3 for v in scores):2}/20 at or above 3")

if __name__ == "__main__":
    run()
