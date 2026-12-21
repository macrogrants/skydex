"""Reproduce the (594913) July/August 2026 Palomar recovery checks offline.

Run with Python 3, NumPy, SciPy and Astropy. The table is the published
selection. This is a light-time corrected, two-body consistency check.
The reference state is heliocentric and equatorial, with distances in au,
velocities in au/day and epoch expressed as photon reception JD UTC.
The fit also moves the observatory, using Astropy's built-in ephemeris.

Positions are ZTF PSF centroids. Angles use degrees unless marked as
arcseconds (as) or arcseconds/hour (asph, east includes cos(dec)).
Blank gaia_as means no Gaia DR3 object in the queried region. Blank
static_as means no other selected field exposure that night for comparison.
score is the local image contrast statistic, not a Gaussian significance.
The last column is populated only for the six positions after August 23.
"""
import csv
from pathlib import Path

import numpy as np
from astropy import units as u
from astropy.coordinates import EarthLocation, get_body_barycentric_posvel
from astropy.time import Time
from astropy.utils import iers
from scipy.optimize import least_squares

iers.conf.auto_download = False
SITE = EarthLocation.from_geodetic(-116.8598, 33.3573, 1706)
MU = 0.01720209895**2
EPOCH = 2461267.0087808757
# Initial guess from 14 mid-August positions through Aug 23.
SEED = np.array([0.470952024792, 0.341789834989, 0.259478346990,
                 -0.014787169717, 0.010014477748, 0.008776132634])


def norm(x):
    return np.linalg.norm(x, axis=-1)


def station(jd):
    t = Time(jd, format="jd", scale="utc")
    earth, _ = get_body_barycentric_posvel("earth", t)
    sun, _ = get_body_barycentric_posvel("sun", t)
    obs, _ = SITE.get_gcrs_posvel(t)
    return (earth.xyz - sun.xyz + obs.xyz.to(u.au)).value.T


def propagate(p, dt):
    """Elliptic f and g propagation in the neighborhood of the known orbit."""
    x, v = p[:3], p[3:]
    r = norm(x)
    a = 1 / (2 / r - v @ v / MU)
    n = np.sqrt(MU / a**3)
    m = n * dt
    c = 1 - r / a
    s = x @ v / np.sqrt(MU * a)
    e = m.copy()
    for _ in range(12):
        step = ((e + s * (1 - np.cos(e)) - c * np.sin(e) - m)
                / (1 + s * np.sin(e) - c * np.cos(e)))
        e -= np.clip(step, -0.92, 0.92)
        if max(abs(step)) < 5e-12:
            break
    f = 1 - a / r * (1 - np.cos(e))
    g = dt - (e - np.sin(e)) / n
    return f[:, None] * x + g[:, None] * v


def main():
    with Path(__file__).with_name("positions.csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    def col(name):
        return np.array([float(r[name]) for r in rows])

    assert len({r["file"] for r in rows}) == len(rows) == 62
    jd = col("mjd") + 2400000.5
    ra, dec = np.deg2rad(col("ra_deg")), np.deg2rad(col("dec_deg"))
    sky = np.c_[np.cos(ra)*np.cos(dec), np.sin(ra)*np.cos(dec), np.sin(dec)]
    offset = 3600*np.hypot((col("ra_deg")-col("horizons_ra"))*np.cos(dec),
                           col("dec_deg")-col("horizons_dec"))
    assert max(abs(offset-col("offset_as"))) < 0.0001
    print("Positions, nights, median and largest Horizons offsets in arcsec",
          len(rows), len({r["utc"][:10] for r in rows}), np.median(offset), max(offset))
    site, start = station(jd), station([EPOCH])[0]

    def residual(p):
        r0 = norm(p[:3] - start)
        dt = jd - EPOCH
        for _ in range(4):
            ray = propagate(p, dt) - site
            dt = jd - EPOCH - (norm(ray) - r0) / 173.14463
        return (ray/norm(ray)[:, None]-sky)*206264.806

    early = np.array([r["utc"][:10] <= "2026-08-23" for r in rows])
    for label, mask in [("All", jd > 0), ("Through Aug 23", early),
                        ("Zero image bits", col("infobits") == 0),
                        ("Elongation up to 35 degrees", col("elong_deg") <= 35)]:
        sol = least_squares(lambda p: residual(p)[mask].ravel(), SEED,
                            x_scale=[0.5]*3 + [0.01]*3, ftol=1e-11, xtol=1e-12)
        assert sol.success
        x, v = sol.x[:3], sol.x[3:]
        a = 1 / (2/norm(x) - v @ v/MU)
        e = np.sqrt(1 - norm(np.cross(x, v))**2 / (MU*a))
        err = norm(residual(sol.x))
        print(label, mask.sum(), "radial RMS (arcsec)", np.sqrt(np.mean(err[mask]**2)),
              "aphelion (au)", a*(1+e))
        if label == "Through Aug 23":
            print("Six held-out errors (arcsec)", err[~mask])
            assert sum(~mask) == 6 and max(err[~mask]) < 0.3


if __name__ == "__main__":
    main()
