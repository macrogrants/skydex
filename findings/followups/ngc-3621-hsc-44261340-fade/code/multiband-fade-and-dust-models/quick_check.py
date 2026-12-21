"""Recompute reported quantities from the attached tables with standard Python."""

import csv
import math
from pathlib import Path
from statistics import median

here = Path(__file__).resolve().parent


def table(key):
    with (here / (key + ".csv")).open() as f:
        return list(csv.DictReader(f))


def flux(rows, key, prefix):
    a = [float(r[key]) for r in rows if r["frame"].startswith(prefix)]
    assert len(a) == 4
    return median(a)


acs = table("acs")
for source in ["target", "neighbor"]:
    for r in [1.6, 2.1, 2.6, 3.1]:
        column = f"{source}_{r}"
        ratio = flux(acs, column, "j8") / flux(acs, column, "je")
        print(
            "ACS",
            source,
            r,
            "pixels",
            round(ratio, 3),
            "ratio",
            round(2.5 * math.log10(ratio), 3),
            "mag",
        )
        if r == 2.1:
            assert round(2.5 * math.log10(ratio), 2) == (
                3.77 if source == "target" else 0.10
            )

recoveries = {r["group"]: r for r in table("injections")}
for day in ["01", "02"]:
    key = f"stack_2013-01-{day}_Ks_10.0.npz"
    row = next(r for r in table("ks") if r["group"] == key)
    pct = 100 * float(row["scaled_epoch"]) / float(row["early"])
    scatter = 100 * float(row["epoch_MAD"]) / float(row["early"])
    inj = recoveries[key]
    assert math.isclose(pct, 100 * float(inj["target_fraction"]))
    assert (inj["n_at_or_below_target"], inj["n_injected"]) == ("0", "320")
    print(
        key,
        f"{pct:.1f}% of 2004, local scatter {scatter:.1f}%, 0/320 at or below target",
    )

for ch in (1, 2):
    obs = table(f"irac{ch}")
    assert len(obs) == 21 and len({r["mjd"] for r in obs}) == 21
    early = [r for r in obs if float(r["mjd"]) < 54000]
    assert len(early) == 2
    print(
        "IRAC",
        ch,
        "2004 differences (microJy)",
        [round(float(r["ap15_uJy"]), 2) for r in early],
    )

for row in table("miri"):
    if row["control_radius_arcsec"] == "12" and float(row["aperture_correction"]) > 1:
        print(
            "MIRI",
            row["filter_number"],
            "mean and median sky fluxes (microJy)",
            *[round(float(row[k]), 2) for k in ("mean_sky_uJy", "median_sky_uJy")],
        )
