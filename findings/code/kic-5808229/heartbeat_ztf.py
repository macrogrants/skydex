import argparse
import csv
import hashlib
import json
import os
import sys
from pathlib import Path

from astropy import units as u
from astropy.coordinates import EarthLocation, SkyCoord
from astropy.time import Time
from astropy.utils import iers
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stats import cluster_covariance
from heartbeat_fit import heartbeat
import inputs

SID = inputs.SID


def main(OUT):
    iers.conf.auto_download = False
    iers.conf.iers_degraded_accuracy = 'warn'
    fit_path = OUT / f'{SID}-heartbeat-fit.json'
    parameters = np.array(json.loads(fit_path.read_text())['parameters'])
    plan = dict(source_id=str(SID), frozen_parameters=parameters.tolist(),
                parameter_sha256=hashlib.sha256(fit_path.read_bytes()).hexdigest(),
                predicted_magnitude_coefficient='negative',
                models=['calendar-year offsets', 'calendar-year offsets, airmass and limiting magnitude'],
                filter='catflags == 0 and 0 < magerr < 0.1; no magnitude clipping',
                note='Kepler ephemeris and shape fixed; no phase or period fitted to ZTF. The period is close to a lunar month, so both nuisance models are reported.')
    (OUT / f'{SID}-heartbeat-ztf-plan.json').write_text(json.dumps(plan, indent=2) + '\n')
    grid = np.linspace(-.5, .5, 2048)
    base = heartbeat(parameters[3] + grid * parameters[4], parameters)
    center, scale = np.mean(base), np.ptp(base)
    wave = (base - center) / scale
    location = EarthLocation.from_geodetic(-116.863 * u.deg, 33.356 * u.deg, 1706 * u.m)
    coordinate = SkyCoord(296.48860068090517 * u.deg, 41.085650775600875 * u.deg)
    result = dict(plan=plan, bands={})
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for band, ax in zip(['g', 'r'], axes):
        path = inputs.fetch(f'ztf_{band}', OUT)
        raw = list(csv.DictReader(path.open()))
        rows = [r for r in raw if int(r['catflags']) == 0 and 0 < float(r['magerr']) < .1]
        mjd, mag, err, airmass, limit = [np.array([float(r[k]) for r in rows])
                                       for k in ['mjd', 'mag', 'magerr', 'airmass', 'limitmag']]
        utc = Time(mjd, format='mjd', scale='utc', location=location)
        t = (utc.tdb + utc.light_travel_time(coordinate, kind='barycentric')).jd - 2454833
        year = utc.decimalyear.astype(int)
        offsets = np.column_stack([year == yy for yy in np.unique(year)]).astype(float)
        template = (heartbeat(t, parameters) - center) / scale
        phase = ((t - parameters[3]) / parameters[4] + .5) % 1 - .5
        models = {}
        for name, nuisance in [('annual', offsets), ('annual_systematics', np.column_stack([
                offsets, (airmass - np.mean(airmass)) / np.std(airmass),
                (limit - np.mean(limit)) / np.std(limit)]))]:
            design = np.column_stack([nuisance, template])
            c = np.linalg.lstsq(design / err[:, None], mag / err, rcond=None)[0]
            residual = mag - design @ c
            cov = cluster_covariance(design, residual, err, np.floor(mjd))
            c0 = np.linalg.lstsq(nuisance / err[:, None], mag / err, rcond=None)[0]
            delta = np.sum(((mag - nuisance @ c0) / err) ** 2) - np.sum((residual / err) ** 2)
            models[name] = dict(coefficient_mag=float(c[-1]), cluster_night_se_mag=float(np.sqrt(cov[-1, -1])),
                                delta_chi2=float(delta), reduced_chi2=float(np.sum((residual / err) ** 2) / (len(mag) - len(c))))
            if name == 'annual_systematics':
                centered = mag - nuisance @ c[:-1]
                ax.scatter(phase, centered * 1000, s=4, color='.65', alpha=.3)
                bins = np.floor((phase + .5) * 20).astype(int)
                means, ses = [], []
                for b in range(20):
                    use = bins == b
                    means.append(np.average(centered[use], weights=err[use] ** -2) if use.any() else np.nan)
                    ses.append(1 / np.sqrt(np.sum(err[use] ** -2)) if use.any() else np.nan)
                ax.errorbar((np.arange(20) + .5) / 20 - .5, np.array(means) * 1000,
                            yerr=np.array(ses) * 1000, fmt='o', ms=4, color='tab:blue')
                ax.plot(grid, wave * c[-1] * 1000, color='tab:orange', lw=2)
                np.savez_compressed(OUT / f'{SID}-heartbeat-ztf-{band}.npz', time=t, mjd=mjd,
                                    phase=phase, magnitude=centered, error=err, template=template,
                                    phase_grid=grid, predicted=wave * c[-1])
        result['bands'][band] = dict(raw_n=len(raw), n=len(rows), nights=len(np.unique(np.floor(mjd))),
                                    mjd_range=[float(mjd.min()), float(mjd.max())],
                                    sha256=hashlib.sha256(path.read_bytes()).hexdigest(), models=models)
        ax.set(xlabel='Phase from Kepler periastron', ylabel=f'ZTF {band} relative magnitude (mmag)',
               ylim=(70, -70))
        print(band, json.dumps(result['bands'][band]), flush=True)
    result['limits'] = 'Fixed-template test with errors clustered by night; correlations between nights are not modelled. Coefficients are signed peak-to-peak template scales.'
    (OUT / f'{SID}-heartbeat-ztf.json').write_text(json.dumps(result, indent=2) + '\n')
    fig.tight_layout()
    fig.savefig(OUT / f'{SID}-heartbeat-ztf.png', dpi=170)


def controls(OUT):
    iers.conf.auto_download = False
    iers.conf.iers_degraded_accuracy = 'warn'
    parameters = np.array(json.loads((OUT / f'{SID}-heartbeat-fit.json').read_text())['parameters'])
    grid = np.linspace(-.5, .5, 2048)
    curve = heartbeat(parameters[3] + grid * parameters[4], parameters)
    center, scale = np.mean(curve), np.ptp(curve)
    location = EarthLocation.from_geodetic(-116.863 * u.deg, 33.356 * u.deg, 1706 * u.m)
    selected = [dict(s) for s in inputs.CONTROLS['sources']]
    selected.insert(0, dict(oid='728210300063960', ra=296.48860068090517, dec=41.085650775600875,
                            separation_arcsec=0))
    results = []
    for source in selected:
        is_target = source['separation_arcsec'] == 0
        name = 'ztf_r' if is_target else f'ztf_{source["oid"]}'
        rows = list(csv.DictReader(inputs.fetch(name, OUT).open()))
        rows = [r for r in rows if int(r['catflags']) == 0 and 0 < float(r['magerr']) < .1]
        mjd, mag, err, air, limit = [np.array([float(r[k]) for r in rows])
                                   for k in ['mjd', 'mag', 'magerr', 'airmass', 'limitmag']]
        utc = Time(mjd, format='mjd', scale='utc', location=location)
        coordinate = SkyCoord(float(source['ra']) * u.deg, float(source['dec']) * u.deg)
        t = (utc.tdb + utc.light_travel_time(coordinate, kind='barycentric')).jd - 2454833
        years = utc.decimalyear.astype(int)
        wave = (heartbeat(t, parameters) - center) / scale
        offsets = np.column_stack([years == yy for yy in np.unique(years)]).astype(float)
        nuisance = np.column_stack([offsets, (air - np.mean(air)) / np.std(air),
                                    (limit - np.mean(limit)) / np.std(limit)])

        def fit(use):
            nn = nuisance[use]
            nn = nn[:, np.any(nn != 0, axis=0)]
            xx = np.column_stack([nn, wave[use]])
            yy, ee = mag[use], err[use]
            cc = np.linalg.lstsq(xx / ee[:, None], yy / ee, rcond=None)[0]
            residual = yy - xx @ cc
            covariance = cluster_covariance(xx, residual, ee, np.floor(mjd[use]))
            return dict(n=int(use.sum()), coefficient_mag=float(cc[-1]),
                        cluster_night_se_mag=float(np.sqrt(covariance[-1, -1])))

        full = fit(np.ones(len(t), dtype=bool))
        record = dict(source=source, full=full)
        if is_target:
            record['leave_year_out'] = {str(y): fit(years != y) for y in np.unique(years)}
            record['per_year'] = {str(y): fit(years == y) for y in np.unique(years) if (years == y).sum() > 20}
        results.append(record)
        print(json.dumps(record), flush=True)
    (OUT / f'{SID}-heartbeat-ztf-controls.json').write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', nargs='?', default='run')
    parser.add_argument('--controls', action='store_true')
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    os.nice(10)
    controls(out) if args.controls else main(out)
