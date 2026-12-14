"""Replace the CCD-center TESS geometric light-time correction with a source-specific correction."""

import io
from pathlib import Path

import numpy as np
import requests
from scipy.interpolate import CubicSpline


def spacecraft(left, right):
    params = {
        "format": "json",
        "COMMAND": "'-95'",
        "CENTER": "'500@0'",
        "EPHEM_TYPE": "VECTORS",
        "START_TIME": f"'JD{left}.0'",
        "STOP_TIME": f"'JD{right}.0'",
        "STEP_SIZE": "'3 h'",
        "REF_PLANE": "FRAME",
        "CSV_FORMAT": "YES",
        "VEC_TABLE": "1",
        "OBJ_DATA": "NO",
    }
    resp = requests.get(
        "https://ssd.jpl.nasa.gov/api/horizons.api", params=params, timeout=90
    )
    resp.raise_for_status()
    data = resp.json()["result"]
    assert "TESS (spacecraft)" in data and "ICRF" in data and "KM-S" in data
    return np.loadtxt(
        io.StringIO(data.split("$$SOE")[1].split("$$EOE")[0]),
        delimiter=",",
        usecols=[0, 2, 3, 4],
    )


def target_time(time, timecorr, ra, dec, cache):
    raw = np.asarray(time, dtype="float64") - timecorr
    left, right = int(np.nanmin(raw)) + 2456999, int(np.nanmax(raw)) + 2457002
    fn = Path(cache) / f"tess_orbit_{left}_{right}.csv"
    if not fn.exists():
        np.savetxt(
            fn,
            spacecraft(left, right),
            delimiter=",",
            header="jd_tdb,x_km,y_km,z_km",
            fmt="%.12f",
        )
    orbit = np.loadtxt(fn, delimiter=",")
    a, d = np.deg2rad([ra, dec])
    direction = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
    corr = CubicSpline(
        orbit[:, 0] - 2457000,
        (orbit[:, 1:] @ direction) / (299792.458 * 86400),
        extrapolate=False,
    )
    return raw + corr(raw)
