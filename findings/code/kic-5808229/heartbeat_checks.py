import hashlib
import json
import os
import sys
from pathlib import Path

from astropy.io import fits
import numpy as np
from scipy.optimize import minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parent))
from heartbeat_fit import integrated
from stats import cluster_covariance
import inputs

SID = inputs.SID


def main():
    OUT = inputs.run_dir()
    parameters = np.array(json.loads((OUT / f'{SID}-heartbeat-fit.json').read_text())['parameters'])
    path = inputs.fetch('kbonus', OUT)
    result = dict(source_id=str(SID), fits_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  quarter_measurements=[], checksum_status=[])
    grid = np.linspace(-.5, .5, 4096)
    peak_to_peak = np.ptp(integrated(parameters[3] + grid * parameters[4], parameters))
    with fits.open(path) as h:
        for ext in h:
            result['checksum_status'].append(dict(name=ext.name, checksum=ext.verify_checksum(), datasum=ext.verify_datasum()))
            if not ext.name.startswith('LIGHTCURVE_Q'):
                continue
            q = int(ext.name.split('Q')[-1])
            data = ext.data
            for view, flux, error in [('PSF', 'FLUX', 'FLUX_ERR'), ('SAP', 'SAP_FLUX', 'SAP_FLUX_ERR'),
                                      ('NOVA', 'PSF_FLUX_NOVA', 'PSF_FLUX_ERR_NOVA')]:
                t, y, e = [np.asarray(data[k], dtype=float) for k in ['TIME', flux, error]]
                good = np.isfinite(t + y + e) & (e > 0) & (data['SAP_QUALITY'] == 0)
                t, y, e = t[good], y[good], e[good]
                if len(t) < 150 or np.median(y) <= 0:
                    continue
                median = np.median(y)
                y, e = y / median - 1, e / median
                x = (t - np.mean(t)) / np.ptp(t)
                nuisance = np.column_stack([x ** k for k in range(4)])

                def fit(shift):
                    design = np.column_stack([nuisance, integrated(t - shift, parameters)])
                    c = np.linalg.lstsq(design / e[:, None], y / e, rcond=None)[0]
                    residual = y - design @ c
                    return design, c, residual

                design, c, residual = fit(0)
                covariance = cluster_covariance(design, residual, e, np.floor(t / 2))
                record = dict(quarter=q, view=view, n=len(t), midpoint_bkjd=float(np.mean(t)),
                              signed_peak_to_peak=float(c[-1] * peak_to_peak),
                              cluster_two_day_se=float(np.sqrt(covariance[-1, -1]) * peak_to_peak),
                              relative_residual_rms=float(np.std(residual)))
                if view == 'PSF':
                    objective = lambda dt: np.sum(2 * 9 * (np.sqrt(1 + (fit(dt)[2] / e / 3) ** 2) - 1))
                    opt = minimize_scalar(objective, bounds=(-2, 2), method='bounded')
                    record['template_time_shift_days'] = float(opt.x)
                    record['time_shift_success'] = bool(opt.success)
                result['quarter_measurements'].append(record)
                print(q, view, record['signed_peak_to_peak'], record.get('template_time_shift_days'), flush=True)
    result['limits'] = 'Amplitude errors are clustered in two-day blocks. Timing shifts translate a fixed template with profiled amplitude and cubic continuum; no timing uncertainty is given.'
    (OUT / f'{SID}-heartbeat-checks.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    os.nice(10)
    main()
