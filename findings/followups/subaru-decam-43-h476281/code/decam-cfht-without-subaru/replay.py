"""Fit only the specified data. No web access, image search or position correction."""
import csv
import hashlib
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from astropy.time import Time
from jplephem.spk import SPK

from dynamics import Propagator, frame, invert, receive, tangent

HERE = Path(__file__).resolve().parent
PARENT = HERE.parents[3] / 'code' / HERE.parents[1].name


def checked(path, digest):
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError(f'{path.name} differs from the cited input')
    return path


def sexagesimal(text):
    a, b, c = map(float, text.split())
    return a + b/60 + c/3600


def observations():
    with (HERE / 'positions.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            yield (r['source'], r['utc'], r['site'], float(r['ra_deg']),
                   float(r['dec_deg']), float(r['sigma_arcsec']))
    mpc = checked(PARENT / 'F.mpc', '093c39e558da00c6668785bd68b29a4061b0f8e78f2b1f185bd1a3541032d4c2')
    for line in mpc.read_text().splitlines():
        date = datetime(int(line[15:19]), int(line[20:22]), 1) + timedelta(days=float(line[23:32])-1)
        ra = 15 * sexagesimal(line[32:44])
        dec = (-1 if line[44] == '-' else 1) * sexagesimal(line[45:56])
        yield line[5:12], date.isoformat(), line[77:80], ra, dec, 0.16
    endpoints = checked(PARENT / 'precovery.csv', '162aa8bd97668f8a6e0db55b16ebd31bd7595fc19f7f3c6dfe73f55c286a2806')
    with endpoints.open(newline='') as f:
        for r in csv.DictReader(f):
            utc = Time(float(r['mjd_mid']), format='mjd', scale='utc', precision=6).isot
            yield r['expnum'], utc, 'W84', float(r['ra_deg']), float(r['dec_deg']), np.nan


def rms(radial):
    return np.sqrt(np.mean(radial**2))


def replay(kernel):
    names, utc, sites, ra, dec, sigma = map(np.array, zip(*observations()))
    times = receive(kernel, list(utc), sites)
    axes = frame(ra, dec)
    model = Propagator(kernel)
    earlier = utc < '2014'
    subaru = sites == 'T09'
    later = ~earlier & ~subaru
    for label, use in [('DECam + CFHT', later), ('Through 2017 only', later & (utc < '2018')),
                       ('Subaru alone', subaru), ('Combined excluding 2013', ~earlier)]:
        state = invert(model, times.subset(use), axes[use], np.diag(sigma[use]**2))
        oc = -tangent(model.rays(times, state[None]), axes)[:, 0]
        radial = np.linalg.norm(oc, axis=1)
        print(f'{label}: N={use.sum()}, radial RMS {rms(radial[use]):.5f} arcsec')
        print(f'  Subaru RMS {rms(radial[subaru]):.5f}, max {radial[subaru].max():.5f}')
        for i in np.flatnonzero(earlier | (subaru & ~use)):
            print(f'  {names[i]} {utc[i]} E {oc[i,0]:+.5f} N {oc[i,1]:+.5f} radial {radial[i]:.5f}')


if __name__ == '__main__':
    path = checked(Path(sys.argv[1]), 'c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2')
    with SPK.open(str(path)) as ephemeris:
        replay(ephemeris)
