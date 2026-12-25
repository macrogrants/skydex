"""Recalculates the brightness numbers of the entry from lightcurve.csv. Python 3, nothing to install."""
import csv
import math
import pathlib

ROWS = list(csv.DictReader(open(pathlib.Path(__file__).with_name("lightcurve.csv"), encoding="utf-8")))


def rows(band, survey=None, start=0.0, end=9999.0):
    """Measured rows (limits left out) of one band."""
    return [r for r in ROWS if r["band"] == band and r["error"] and start <= float(r["year"]) < end
            and (survey is None or r["survey"] == survey)]


def one(band, survey, start, end):
    r = rows(band, survey, start, end)[0]
    return float(r["magnitude"]), float(r["error"])


print("1. July 2006 against 2MASS 1998 (magnitudes brighter, times the light)")
for band in "JHK":
    old, new = one(band, "2MASS", 1998, 1999), one(band, "UKIDSS", 2006, 2007)
    d = old[0] - new[0]
    print(f"   {band}: {old[0]:.2f} -> {new[0]:.2f} +- {new[1]:.2f}, brighter by {d:.2f}, {10 ** (0.4 * d):.1f} times")

old, last = one("K", "2MASS", 1998, 1999), one("K", "VVVX", 2019, 2020)
d = last[0] - old[0]
print(f"2. 2.2 micrometers, April 2019: {last[0]:.2f} +- {last[1]:.2f}, {d:.2f} below 1998, 1/{10 ** (0.4 * d):.0f} of the light")
print(f"   below July 2006: {last[0] - one('K', 'UKIDSS', 2006, 2007)[0]:.2f}")

print("3. Fall from March 2014 to September 2021, and without burnt-out pictures")
for band in ("3.4", "4.6"):
    all_rows = rows(band, "WISE", 2014, 2021.9)
    clean = [r for r in all_rows if "burnt" not in r["kind"]]
    m = lambda r: float(r["magnitude"])
    print(f"   {band}: {m(all_rows[0]):.2f} -> {m(all_rows[-1]):.2f}, fall {m(all_rows[-1]) - m(all_rows[0]):.2f}; "
          f"clean pictures only ({clean[0]['year']} on): {m(clean[-1]) - m(clean[0]):.2f}")
k = rows("K", "VVVX")
print(f"   2.2: clean pictures only ({k[0]['year']} to {k[-1]['year']}): {float(k[-1]['magnitude']) - float(k[0]['magnitude']):.2f}")

print("4. Rise since 2021: middle of 2019 to 2021 (6 visits) against 2022 to 2024 (5 visits)")
for band in ("3.4", "4.6"):
    a = [float(r["magnitude"]) for r in rows(band, "WISE", 2019, 2022)]
    b = [float(r["magnitude"]) for r in rows(band, "WISE", 2022, 2025)]
    mean = lambda v: sum(v) / len(v)
    err2 = lambda v: sum((x - mean(v)) ** 2 for x in v) / (len(v) - 1) / len(v)
    print(f"   {band}: brighter by {mean(a) - mean(b):.2f} +- {math.sqrt(err2(a) + err2(b)):.2f} ({len(a)} and {len(b)} visits)")
