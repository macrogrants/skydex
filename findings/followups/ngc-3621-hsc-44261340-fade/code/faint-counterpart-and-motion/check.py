"""Verify the counterpart claims from the committed tables with standard Python."""

import csv
from pathlib import Path
from statistics import median

here = Path(__file__).resolve().parent


def read(name):
    with (here / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


stars = read("local_field")
(target,) = [s for s in stars if float(s["x"]) == float(s["y"]) == 0]
controls = [
    float(s["ratio_2.1"])
    for s in stars
    if s != target and 0 < float(s["vi"]) < 0.13 and 0.4 < float(s["rel"]) < 2.5
]
assert len(controls) == 29
print(
    "Hubble retained fractions",
    round(float(target["ratio_2.1"]), 4),
    round(median(controls), 4),
)
for s in read("residual"):
    if s["subset"] == "long" and float(s["width"]) == 0.04 and float(s["radius"]) == 10:
        print(
            "Peak offset east, north and control fraction",
            s["offset_e"],
            s["offset_n"],
            s["within_004"],
        )
for s in read("ks02"):
    if float(s["cutoff"]) == 1.1:
        print("2002/2004 excess", s["subset"], round(float(s["ratio02"]), 3))
blank = [s for s in read("injections") if s["group"] == "sky"]
assert len(blank) == 1444
for band, counts in [("770", (4, 1307, 1293, 8)), ("2100", (6, 1374, 1277, 99))]:
    exps = [s for s in read("dithers") if s["band"] == band]
    n = sum(float(s["sse_target"]) < float(s["sse_neighbor"]) for s in exps)
    valid = [s for s in blank if s[band + "_score_t"] and s[band + "_score_n"]]
    wins = [sum(float(s[band + "_score_" + k]) > 0 for s in valid) for k in ["t", "n"]]
    print(
        band,
        "exposures favoring target",
        n,
        "of",
        len(exps),
        "target wins per injection site",
        wins,
        "of",
        len(valid),
    )
    assert (n, len(valid), *wins) == counts
for s in read("tailcheck"):
    if s["band"] == "average":
        print(
            "Spitzer",
            s["method"],
            round(float(s["tail"]), 3),
            "larger controls",
            s["exceed"],
            "of",
            s["n"],
        )
