"""Check the published tables using the Python standard library."""
import csv
import json
import math
from pathlib import Path

root = Path(__file__).resolve().parent

def read(name):
    with (root / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def rms(values):
    return math.sqrt(sum(x * x for x in values) / len(values))

def offsets(rows, x, y):
    return rms([math.hypot(float(a[x]), float(a[y])) for a in rows])

observations = read("observations.csv")
original = (root / "itf.txt").read_text().splitlines()
assert len(original) == len(set(original)) == len(observations) == 85
for a, line in zip(observations, original):
    assert len(line) == 80 and line[5:12].strip() == a["trkSub"] and line[-3:] == a["station"]
    assert a["date_utc"] == line[15:25].replace(" ", "-")
    h, m, s = map(float, line[32:44].split())
    d, am, sec = map(float, line[45:56].split())
    assert abs(float(a["ra_deg"]) - 15 * (h + m/60 + s/3600)) < 1e-7
    sign = -1 if line[44] == "-" else 1
    assert abs(float(a["dec_deg"]) - sign * (d + am/60 + sec/3600)) < 1e-7

for c in read("catalog.csv"):
    sample = [a for a in observations if a["case"] == c["case"]]
    assert len(sample) == int(c["positions"])
    assert len({a["date_utc"] for a in sample}) == int(c["nights"])
    assert {a["trkSub"] for a in sample} == set(c["tracklets"].split())
    value = offsets(sample, "east_oc_arcsec", "north_oc_arcsec")
    assert abs(value - float(c["radial_rms_arcsec"])) < 1e-8
    print(c["primary_tracklet"], len(sample), "positions, radial RMS", round(value, 5), "arcsec")

blanco = read("blanco.csv")
assert len(blanco) == 10 and {x["image"] for x in blanco} == {a["md5sum"] for a in read("frames.csv")}
b = offsets(blanco, "catalogue_east_oc_arcsec", "catalogue_north_oc_arcsec")
k = offsets(read("wfi.csv"), "east_obs_minus_forecast_arcsec", "north_obs_minus_forecast_arcsec")
assert abs(b - .407) < .001 and abs(k - .315) < .001
print("Blanco 2009 RMS and WFI offset, arcsec", round(b, 3), round(k, 3))

for case, year, size, expected in [("first_two_equal", "2022", 4, 69.737), ("through_2022_equal", "2026", 2, .608)]:
    selected = [a for a in read("j-tests.csv") if a["test"] == case and a["date"].startswith(year)]
    distance = offsets(selected, "east_arcsec", "north_arcsec")
    assert len(selected) == size and abs(distance - expected) < .001
    print("j17E09a", case, year, "radial RMS, arcsec", round(distance, 3))

i = json.loads((root / "i-tests.json").read_text())
chosen = min(i["candidates"], key=lambda a: a["train_rms"])
distance = offsets(chosen["heldout_residuals"], "east_arcsec", "north_arcsec")
assert len(chosen["heldout_residuals"]) == 5 and abs(distance - .254344) < 1e-5
print("j1161c4 Jan 20-21 radial RMS, arcsec", round(distance, 3))
