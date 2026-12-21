"""Reduce the two Gaia DR4 CSV epoch products to transit measurements."""
import csv
import sys
from pathlib import Path
import numpy as np

SID = "545313928648169728"


def product(folder, name, expected):
    with (folder / (name + ".dat")).open() as f:
        rows = list(csv.DictReader(f))
    if len(rows) != expected or len({r["transit_id"] for r in rows}) != expected:
        raise ValueError("Unexpected transit count for " + name)
    if any(r["source_id"] != SID for r in rows):
        raise ValueError("Unexpected source ID")
    return rows


def astrometry(folder):
    for row in product(folder, "EPOCH_ASTROMETRY", 108):
        if row["blended"] != "false" or row["multipeak"] != "false":
            continue
        def values(key):
            return np.fromstring(row[key].strip("()"), sep=",")
        good = np.array([s.strip() == "true" for s in row["used_by_agis_al"].strip("()").split(",")])
        if not good.any():
            continue
        y, err, t, psi = [values(k) for k in ("centroid_pos_al", "centroid_pos_error_al",
                                               "obs_time_tcb", "scan_pos_angle")]
        good &= (err > 0) & np.isfinite([y, err, t, psi]).all(axis=0)
        if not good.any():
            continue
        y, err, t, theta = y[good], err[good], t[good], np.radians(psi[good])
        w = err**-2
        time = (np.average(t, weights=w) + float(row["obs_time_bary_corr"])) / 8.64e13
        pos = np.average(y, weights=w)
        ang = np.arctan2(w @ np.sin(theta), w @ np.cos(theta))
        chi = np.sum(((y - pos) / err)**2)
        yield time, pos, 1 / np.sqrt(w.sum()), ang, float(row["parallax_factor_al"]), chi, len(y)-1


def velocities(folder):
    for r in product(folder, "EPOCH_PARAMETERS_RVS_SINGLE", 49):
        if (r["rv_invalid_reason"] == "0" and r["rv_validity_flag"] == "true"
                and r["rv_assumed_sb2"] == "false" and r["outlier_status"] == "0"):
            yield tuple(float(r[k]) for k in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))


if __name__ == "__main__":
    data = Path(sys.argv[1])
    for output, get, count, labels in [
        ("scan.csv", astrometry, 99, "day,position_mas,error_mas,angle_rad,parallax_factor,chi2,dof"),
        ("velocity.csv", velocities, 42, "day,velocity_kms,error_kms")
    ]:
        rows = np.array(sorted(get(data)))
        if len(rows) != count or not np.isfinite(rows).all():
            raise ValueError("Check input data for " + output)
        np.savetxt(output, rows, delimiter=",", header=labels, comments="", fmt="%.17g")
