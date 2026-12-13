"""Compare two preselected ZTF frequencies on independent Pan-STARRS1 DR2 epochs.

Run from any directory with Python 3.10+, numpy, astropy and requests.
python ps1check.py                   # download from STScI MAST
python ps1check.py --csv ps1.csv     # reuse a raw download

Source: ZTF J211151.04+324408.5, kernl, frozen_689208200019101_{adopted,alias}.json
Pan-STARRS1 DR2 photometry from the PS1 Consortium and STScI MAST.
Each fit estimates a common sine and cosine plus a constant per filter.
Only periods transfer from ZTF. This is not a fixed-epoch forecast.
"""
import argparse
import csv
import hashlib
import io
from pathlib import Path

import numpy as np
import requests
from astropy import units as u
from astropy.coordinates import SkyCoord, get_body_barycentric
from astropy.time import Time

RA, DEC = 317.96268, 32.73569
PERIODS = np.array([0.16849710690467445, 0.1441420664206642])
URL = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv"
PARAMS = dict(ra=RA, dec=DEC, radius=1.2/3600, pagesize=5000,
              columns="[objID,detectID,obsTime,filterID,ra,dec,psfFlux,psfFluxErr,psfQf,infoFlag,infoFlag2,infoFlag3]")
EXPECTED = "93c348b9072e6df7aa3a263bb176865ce9ac823469eb031fcfb44aa95b604658"


def observations(path):
    if path:
        raw = path.read_bytes()
    else:
        response = requests.get(URL, params=PARAMS, timeout=60)
        response.raise_for_status()
        raw = response.content
        print(response.url)
    digest = hashlib.sha256(raw).hexdigest()
    print("SHA256", digest, "matches archived bytes", digest == EXPECTED)
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    if not 0 < len(rows) < PARAMS["pagesize"]:
        raise ValueError("Empty or possibly truncated response")
    if {r["objID"] for r in rows} != {"147283179627083402"}:
        raise ValueError("Check counterpart association")
    if len({r["detectID"] for r in rows}) != len(rows):
        raise ValueError("Repeated PS1 detection ID")
    columns = ["obsTime", "filterID", "psfFlux", "psfFluxErr", "psfQf"]
    data = np.array([[float(r[c]) for c in columns] for r in rows])
    t, band, flux, error, quality = data.T
    use = np.all(np.isfinite(data), axis=1) & (quality >= .85) & (error > 0) & (flux > 10*error)
    t, band, flux, error, _ = data[use].T
    mag = -2.5*np.log10(flux/3631)
    sigma = np.hypot(.02, 1.08574*error/flux)
    # Approximate heliocentric UTC from the geocenter, ignoring observatory displacement.
    time = Time(t, format="mjd", scale="utc")
    vector = get_body_barycentric("earth", time) - get_body_barycentric("sun", time)
    direction = SkyCoord(RA, DEC, unit="deg").cartesian.xyz.value
    hmjd = t + vector.xyz.to_value(u.au).T @ direction * 499.005 / 86400
    print("raw, used, HMJD span", len(rows), len(t), hmjd.min(), hmjd.max())
    print("filter counts", np.unique(band, return_counts=True))
    return hmjd, band, mag, sigma


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="optional raw MAST CSV")
    t, band, mag, sigma = observations(parser.parse_args().csv)
    blocks, group = np.unique(np.floor(t), return_inverse=True)
    n = len(blocks)
    print("integer HMJD nights", n, "period order in days", PERIODS)
    offsets = (band[:, None] == np.unique(band)).astype(float)
    phase = 2*np.pi*(t[:, None]-58218.5966)/PERIODS
    weight = 1/sigma

    def scores(w, angles=phase, y=mag):
        def rss(x):
            xw, yw = x*w[:, None], y*w
            coeff = np.linalg.lstsq(xw, yw, rcond=None)[0]
            return np.linalg.norm(xw @ coeff - yw)**2
        base = rss(offsets)
        return np.array([1-rss(np.c_[offsets, np.cos(a), np.sin(a)])/base for a in angles.T])

    r2 = scores(weight)
    print("weighted and equal-weight R2", r2, scores(np.ones_like(weight)))
    print("per-filter R2")
    for b in np.unique(band):
        print(int(b), scores(weight*(band == b)))
    loo = np.array([scores(weight*(group != j)) for j in range(n)])
    print("minimum leave-one-night short minus long", min(loo[:, 1]-loo[:, 0]))
    rng = np.random.default_rng(607)
    counts = rng.multinomial(n, np.ones(n)/n, size=2000)
    bs = np.array([scores(weight*np.sqrt(c[group])) for c in counts])
    delta = bs[:, 1] - bs[:, 0]
    print("bootstrap short wins / 2000", int(sum(delta > 0)), "percentiles 2.5/50/97.5",
          np.quantile(delta, [.025, .5, .975]))
    # Same random timing offset for both models and all measurements within a night.
    def shifted():
        dt = rng.uniform(-10, 10, n)[group]
        return scores(weight, phase + 2*np.pi*dt[:, None]/PERIODS)
    null = np.array([shifted() for _ in range(1999)])
    print("night-shift maxima >= observed maximum / 1999", int(sum(null.max(1) >= max(r2))))
    # Sensitivity diagnostic using either synthetic clock sampled at these exact epochs.
    noise = rng.normal(size=len(t))*sigma
    for j in range(2):
        print("synthetic period", PERIODS[j], "R2", scores(weight, y=.074*np.cos(phase[:, j])+noise))


if __name__ == "__main__":
    main()
