"""Recalculate the reported statistics from the supplied residuals (Python 3.9+).
The paper's companion supplement contains the orbit solver and full replay.
"""
import csv
import math
from pathlib import Path

def read(file):
    with Path(__file__).with_name(file + ".csv").open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))

def rms(rows, field):
    return math.sqrt(sum(float(r[field]) ** 2 for r in rows) / len(rows))

def check(result, expected):
    if not result:
        raise ValueError(expected)

catalog = read("catalog")
positions = read("positions")
sequences = read("sequences")
years = read("years")
visits = read("visits")
names = {r["label"] for r in catalog}
check(len(catalog) == len(names) == 4, "four objects")
check(len(positions) == len({(r["obj"], r["exposure"]) for r in positions}) == 70, "positions")
check(len({r["exposure"] for r in positions}) == 56, "exposures")
check(len(years) == 18 and sum(int(r["nheld"]) for r in years) == 146, "year tests")
for c in catalog:
    name = c["label"]
    data = [r for r in positions if r["obj"] == name]
    check(len(data) == int(c["n_2025"]), name)
    check(len({r["night"] for r in data}) == int(c["nights_2025"]), name)
    for r in data:
        check(math.isclose(math.hypot(float(r["held_e_as"]), float(r["held_n_as"])),
                           float(r["held_radial_as"]), abs_tol=1e-7), r["exposure"])
    held = rms(data, "held_radial_as")
    check(abs(held - float(c["held_night_rms_arcsec"])) < 1e-6, name)
    yr = [r for r in years if r["obj"] == name]
    check(sum(int(r["nheld"]) for r in yr) == int(c["ref_n"]), name)
    print(name, len(data), "positions, night withheld RMS", round(held, 3), "arcsec")
    for r in yr:
        print("  omitted", r["year"], "RMS", round(float(r["held_rms"]), 3), "arcsec")
    nights = [v for v in visits if v["target"] == name]
    check(len(nights) == 2 and all(v["site"] == "W84" and v["passes"] == "1" for v in nights), name)
    print("  proposed visits", *(r["start_utc"] for r in nights))

check(len(sequences) == len({(r["obj"], r["night"]) for r in sequences}) == 22, "sequences")
for r in sequences:
    sample = [p for p in positions if (p["obj"],p["night"]) == (r["obj"],r["night"])]
    check(len(sample) == int(r["n"]), "sequence length")
    check(abs(rms(sample, "held_radial_as") - float(r["held_rms_as"])) < 1e-6, "night RMS")
    check(float(r["motion"]) > max(float(r[k]) for k in
          ("still", "stellar", "reverse", "rotate90", "rotate270")), "motion comparison")
print("Predicted motion beat all five controls on", len(sequences), "object-nights.")
print("At the predicted coordinates the true order ranked first on",
      sum(int(r["absolute_rank"]) == 1 for r in sequences), "object-nights.")

holdout = read("two_nights")
for day, size in [("2007-07-25",5), ("2025-03-26",2)]:
    group = [r for r in holdout if r["test"] == day]
    check(len(group) == size and all(r["fit"] == "April + 2013-22" for r in group), day)
    for r in group:
        east = (float(r["measured_ra"])-float(r["pred_ra"]))*math.cos(math.radians(float(r["pred_dec"])))
        north = float(r["measured_dec"])-float(r["pred_dec"])
        check(abs(math.hypot(east,north)*3600-float(r["radial_as"])) < 1e-5, r["expnum"])
    print("ELQUI13", day, size, "positions, RMS", round(rms(group, "radial_as"), 3), "arcsec")

screen = read("skybot")
check(len(screen) == 8, "SkyBoT queries")
for r in screen:
    print(r["obj"], r["exposure"], r["status"], r["nearest_arcsec"])

# Verify the correspondence between models, kernel IDs and observing windows.
from datetime import datetime, timedelta
models = read("kernels")
grid = read("ephemeris")
key = lambda r: (r["target"], r["model"])
by_model = {key(m): m for m in models}
check(len(models) == len(by_model) == len({m["spice_id"] for m in models}) == 9, "SPICE IDs")
check(sum(m["primary"] == "1" for m in models) == 4, "reference paths")
for c in catalog:
    m = by_model[c["label"], c["model"]]
    check((m["primary"], m["spice_id"], m["url"], m["n"]) ==
          ("1", c["spice_id"], c["kernel"], c["ref_n"]), "reference ID")
    check(math.isclose(float(c["ref_fit_rms_arcsec"]), float(m["fit_rms_arcsec"]), abs_tol=1e-7), "RMS")
    check(float(c["epoch_mjd_tdb"]) == 60790 and float(c["a_au"]) > 0 and
          0 <= float(c["e"]) < 1 and 0 <= float(c["i_deg"]) <= 180, "orbit")
    for angle in ("node_deg", "peri_deg", "mean_anomaly_deg"):
        check(0 <= float(c[angle]) < 360, angle)
by_visit = {}
for r in grid:
    check(r["primary"] == by_model[key(r)]["primary"], "model")
    check(r["site"] == "W84" and r["passes"] == "1", "site or geometry")
    start, mid, end = [datetime.strptime(r[k + "_utc"], "%Y-%m-%dT%H:%M:%SZ")
                       for k in ("start", "mid", "end")]
    check(mid.year == 2027 and mid - start == end - mid == timedelta(minutes=30), "window")
    check(abs(math.hypot(float(r["east_as_h"]), float(r["north_as_h"])) -
              float(r["speed_as_h"])) < 1e-6, "motion rate")
    by_visit.setdefault((r["target"], mid), []).append(r)
check(len(by_visit) == 385 and len(grid) == 888, "ephemeris size")
for (obj, mid), group in by_visit.items():
    check(sorted(key(r) for r in group) == sorted(k for k in by_model if k[0] == obj), "alternates")
    radius = max(30, max(math.ceil(float(r["offset_as"]) + 3*float(r["formal_major_as"]) + 15)
                         for r in group))
    check(all(int(r["search_radius_as"]) == radius for r in group), "search radius")
preferred = [r for r in grid if r["primary"] == "1" and r["purpose"] == "preferred"]
check(len(visits) == len(preferred) == 8 and all(r in preferred for r in visits), "preferred dates")
print("Verified 9 model IDs, 385 observing windows and 8 preferred visits.")
