"""First-moment check of Ca II variability in Gaia DR4 epoch RVS spectra.

Run: python hip90717_moment.py epochs.csv.gz --out moment
Requires numpy and astropy. Input is a single-source EPOCH_SPECTRUM_RVS
CSV export, optionally gzip compressed. No catalogue RV or scan model is used.
The statistic measures profile asymmetry, not a component's radial velocity.
"""
import argparse
import csv
import gzip
from pathlib import Path

import numpy as np
from astropy.timeseries import LombScargle


def read_spectra(path):
    with path.open('rb') as raw:
        compressed = raw.read(2) == b'\x1f\x8b'
    with (gzip.open if compressed else open)(path, 'rt', encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(line for line in f if not line.startswith('#')))
    if not rows or len({r['source_id'] for r in rows}) != 1:
        raise ValueError('Expected spectra from exactly one source')
    if len({r['transit_id'] for r in rows}) != len(rows):
        raise ValueError('Duplicate transit_id in input')
    rows.sort(key=lambda r: float(r['obs_time_rv']))
    t = np.array([float(r['obs_time_rv']) for r in rows])
    flux = np.array([np.fromstring(r['flux'].strip().strip('()[]'), sep=',') for r in rows])
    if flux.shape != (len(t), 961) or not np.isfinite(t).all():
        raise ValueError('Expected finite epoch times and the 961-bin DR4 wavelength grid')
    return rows, t, flux


def write(path, records):
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)


def run(path, out):
    rows, t, flux = read_spectra(path)
    wavelength = 846.0 + 0.025 * np.arange(961)  # vacuum nm
    visits = np.cumsum(np.r_[0, np.diff(t) > 2.0])
    count = np.bincount(visits)
    if len(count) < 5:
        raise ValueError('Not enough independent visits')
    def average(values):
        return np.bincount(visits, weights=values) / count
    t_visit = average(t)
    peaks = []
    moments = [dict(source_id=r['source_id'], transit_id=r['transit_id'],
                    obs_time_rv=ti, visit=g) for r, ti, g in zip(rows, t, visits)]
    for halfwidth in (45, 28, 38, 60):  # km/s, primary window first
        series = {}
        for line in (850.035, 854.444, 866.452):
            velocity = 299792.458 * (wavelength / line - 1.0)
            use = np.abs(velocity) < halfwidth
            f = flux[:, use]
            if not np.isfinite(f).all():
                raise ValueError(f'Invalid line-core samples around {line} nm')
            # Unnormalised first moment of flux after removing a constant.
            series[str(line)] = (f - f.mean(axis=1, keepdims=True)) @ velocity[use]
        series['combined'] = np.mean(list(series.values()), axis=0)
        for name, values in series.items():
            for record, v in zip(moments, values):
                record[f'm{halfwidth}_{name}'] = float(v)
            ls = LombScargle(t_visit, average(values), fit_mean=True)
            freq, power = ls.autopower(minimum_frequency=0.001, maximum_frequency=2.,
                                       samples_per_peak=25, method='cython')
            k = np.argmax(power)
            peaks.append(dict(source_id=rows[0]['source_id'], transits=len(rows), visits=len(count),
                              halfwidth_kms=halfwidth, line_nm=name, period_days=1 / freq[k],
                              power=power[k], frequency_step_per_day=freq[1]-freq[0],
                              power_at_365_25_days=ls.power(1/365.25)))
            if name == 'combined':
                print(f'Window +/-{halfwidth} km/s, peak {1/freq[k]:.3f} days, power {power[k]:.4f}')
    out.mkdir(exist_ok=True, parents=True)
    write(out / 'moments.csv', moments)
    write(out / 'peaks.csv', peaks)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--out', type=Path, default=Path('moment'))
    args = parser.parse_args()
    run(args.csv, args.out)
