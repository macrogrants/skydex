"""Check direct F814W transmission and residuals. Optional --refit uses compact.fit."""

from concurrent.futures import ProcessPoolExecutor
import csv
from datetime import date
from math import exp, isclose
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
EVENT = {253: 2008.5, 3621: 2007.0}
POWERS = {"radial": 0.0, "contract": 2 / 3, "delayed": 5 / 3}
FACTORS = (1, 3, 10, 30)


def read(table):
    with (ROOT / ("sightline-" + table + ".csv")).open() as f:
        return list(csv.DictReader(f))


def direct(r, ceiling):
    """Smallest transmitted fraction and direct flux through any emitting region."""
    day = date(2009, 10, 22) if r["galaxy"] == "253" else date(2013, 1, 2)
    start = day.year + (day - date(day.year, 1, 1)).days / 365.25
    event, t, shift = map(float, [r["event"], ceiling["date"], r["scale"]])
    power = ((t - event + shift) / (start - event + shift)) ** (-POWERS[r["law"]])
    # Restore the exact grid of radial expansion rates from rounded output.
    zones = [z.split() for z in r["zones"].split(" / ")]
    rates = [round(6 * float(z[1])) / 6 for z in zones if float(z[2][:-4]) > 0]
    # All regions share the initial depth. The slowest growth gives the
    # greatest depth at both later dates, so one direction must pass both.
    growth = 1 + min(rates) * (t - start) / (start - event)
    depth = float(r["contrast"] or 1) * float(r["tau"]) / growth**2
    transmission = exp(-depth)
    flux = (
        float(ceiling["initial_uJy"])
        * float(r["initial_source"])
        / float(ceiling["benchmark_Lsun"])
    )
    return transmission, flux * power * transmission


def check():
    inputs = read("inputs")
    results = {}
    for r in read("models"):
        g = int(r["galaxy"])
        assert float(r["event"]) == EVENT[g]
        subset = [x for x in inputs if x["galaxy"] == r["galaxy"]]
        obs = [x for x in subset if x["label"] != "direct_red"]
        assert len(obs) == int(r["terms"]) == (17 if g == 253 else 7)
        score = sum(
            ((float(r[x["label"]]) - float(x["uJy"])) / float(x["scale"])) ** 2 for x in obs
        )
        assert abs(score - float(r["score"])) < 0.0002
        factor = int(r["contrast"] or 0)
        key = g, r["mode"], factor, r["law"]
        assert key not in results
        results[key] = score
        for x in subset:
            if x["label"] != "direct_red":
                continue
            fraction, flux = direct(r, x)
            limit = float(x["ceiling_uJy"])
            if factor:
                assert flux <= limit + 1e-6, (key, x, flux)
            elif r["mode"] == "fine" and r["law"] == "radial":
                print(
                    g,
                    x["date"],
                    "transmission %.2f%%, ceiling %.2f%%"
                    % (100 * fraction, 100 * limit / float(x["initial_uJy"])),
                )
    assert len(results) == 36
    print("Galaxy grid contrast  steady  contraction  accretion")
    for g in EVENT:
        for grid, c in [("fine", 0), ("base", 0)] + [("base", c) for c in FACTORS]:
            row = [results[g, grid, c, law] for law in POWERS]
            print(g, grid, c or "free", *(round(v, 4) for v in row))
    return results


def refit(pair):
    from compact import fit

    g, c = pair
    trials = list(fit(g, EVENT[g], "base", 45, None, ["radial"], c))
    for q in [None, 0.3, 1, 3, 5, 7, 10, 15, 20, 30, 50, 70, 100, 150, 300, 500]:
        trials.extend(fit(g, EVENT[g], "base", 45, q, ["contract", "delayed"], c))
    return {
        (g, "base", c, law): min(
            r["score"] for r in trials if r["law"] == law and r["red_satisfied"]
        )
        for law in POWERS
    }


if __name__ == "__main__":
    scores = check()
    if "--refit" in sys.argv:
        with ProcessPoolExecutor(4) as pool:
            for block in pool.map(refit, [(g, c) for g in EVENT for c in FACTORS]):
                for key, score in block.items():
                    assert isclose(score, scores[key], abs_tol=0.0002), (key, score, scores[key])
        print("All 24 constrained fits reproduced.")
