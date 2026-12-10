import json
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inputs

SID = inputs.SID
PERIOD0, EPOCH0 = 29.500248924458393, 131.55301553867758


def heartbeat(t, parameters):
    eccentricity, inclination, omega, periastron, period = parameters
    mean_anomaly = 2 * np.pi * (((t - periastron) / period + .5) % 1 - .5)
    eccentric_anomaly = mean_anomaly.copy()
    for _ in range(12):
        eccentric_anomaly -= (eccentric_anomaly - eccentricity * np.sin(eccentric_anomaly) - mean_anomaly) / (1 - eccentricity * np.cos(eccentric_anomaly))
    anomaly = 2 * np.arctan2(np.sqrt(1 + eccentricity) * np.sin(eccentric_anomaly / 2),
                            np.sqrt(1 - eccentricity) * np.cos(eccentric_anomaly / 2))
    return (1 - 3 * np.sin(inclination) ** 2 * np.sin(anomaly + omega) ** 2) / (1 - eccentricity * np.cos(eccentric_anomaly)) ** 3


def integrated(t, parameters):
    half = 1765.5 / 86400 / 2
    return (heartbeat(t - half, parameters) + 4 * heartbeat(t, parameters) + heartbeat(t + half, parameters)) / 6


def prepare(raw, prefix):
    t, y, e, q = [raw[k] for k in ['time_bkjd', f'{prefix}_stitched_flux', f'{prefix}_stitched_flux_err', 'quarter']]
    good = np.isfinite(t + y + e) & (e > 0) & (raw['sap_quality'] == 0)
    parts = []
    for quarter in np.unique(q[good]):
        use = good & (q == quarter)
        scale = np.median(y[use])
        if use.sum() >= 150 and scale > 0:
            parts.append(np.column_stack([t[use], y[use] / scale - 1, e[use] / scale, q[use]]))
    return np.concatenate(parts)


def nuisance(data):
    t, y, e, q = data.T
    pieces = []
    for quarter in np.unique(q):
        use = np.flatnonzero(q == quarter)
        tt = (t[use] - t[use].mean()) / np.ptp(t[use])
        design = np.column_stack([tt ** k for k in range(4)])
        orthogonal, _ = np.linalg.qr(design / e[use, None])
        wy = y[use] / e[use]
        ry = wy - orthogonal @ (orthogonal.T @ wy)
        pieces.append((quarter, use, design, orthogonal, ry))
    return pieces


def model(data, pieces, parameters, retain=False):
    t, y, e, q = data.T
    wave = integrated(t, parameters)
    residual = np.empty(len(t))
    trends = np.empty(len(t))
    prediction = np.empty(len(t))
    quarters = []
    for quarter, use, design, orthogonal, ry in pieces:
        ws = wave[use] / e[use]
        rs = ws - orthogonal @ (orthogonal.T @ ws)
        scale = np.dot(rs, ry) / np.dot(rs, rs)
        residual[use] = ry - scale * rs
        if retain:
            prediction[use] = scale * wave[use]
            c = np.linalg.lstsq(design / e[use, None], (y[use] - prediction[use]) / e[use], rcond=None)[0]
            trends[use] = design @ c
            quarters.append(dict(quarter=int(quarter), n=len(use), fitted_scale=float(scale),
                                  delta_chi2=float(np.dot(ry, ry) - np.dot(residual[use], residual[use])),
                                  peak_to_peak=float(np.ptp(scale * wave[use])),
                                  residual_rms=float(np.std(residual[use] * e[use]))))
    if retain:
        return residual, trends, prediction, quarters
    return residual


def main():
    OUT = inputs.run_dir()
    raw = inputs.lightcurve(OUT)
    psf, sap = prepare(raw, 'psf'), prepare(raw, 'sap')
    period = PERIOD0
    periastron = EPOCH0 + .67 * period
    periastron += round((np.median(psf[:, 0]) - periastron) / period) * period
    initial = np.array([.5, np.deg2rad(45), np.deg2rad(172.5), periastron, period])
    bounds = ([.05, 0, 0, periastron - 3, period - .05],
              [.95, np.pi / 2, np.pi, periastron + 3, period + .05])
    training = psf[psf[:, 3] <= 8]
    pieces = nuisance(training)
    train_fit = least_squares(lambda p: model(training, pieces, p), initial, bounds=bounds,
                              x_scale='jac', loss='soft_l1', f_scale=3, max_nfev=120)
    heldout = psf[psf[:, 3] > 8]
    hr, _, _, hq = model(heldout, nuisance(heldout), train_fit.x, retain=True)
    pieces = nuisance(psf)
    fit = least_squares(lambda p: model(psf, pieces, p), train_fit.x, bounds=bounds,
                        x_scale='jac', loss='soft_l1', f_scale=3, max_nfev=120)
    result = dict(source_id=str(SID), kic=inputs.KIC, model='Kumar tidal-distortion shape with 1765.5-second exposure integration',
                  parameter_order=['eccentricity', 'inclination_rad', 'omega_rad', 'periastron_bkjd', 'period_days'],
                  parameters=fit.x.tolist(), optimizer_success=bool(fit.success), optimizer_nfev=int(fit.nfev),
                  training_parameters=train_fit.x.tolist(), training_success=bool(train_fit.success),
                  heldout_quarters=hq,
                  preparation='Original flux, quality zero, finite positive errors, normalised by the quarter median. A cubic continuum and a template scale per quarter, fitted together; no running-median filter, binning, winsorizing or outlier removal.',
                  objective='Soft-L1 loss, f_scale=3, on error-scaled residuals; per-quarter linear terms profiled by weighted least squares.',
                  limits='Photometric template fit. Reflection, Doppler boosting, blends, correlated noise and stellar variability are not modelled. Chi-square differences are descriptive.')
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.5))
    for name, data, aa in [('PSF', psf, axes[0]), ('SAP', sap, axes[1])]:
        r, trends, prediction, quarters = model(data, nuisance(data), fit.x, retain=True)
        t, y, e, q = data.T
        result[name] = dict(n=len(t), quarters=quarters)
        phase = ((t - fit.x[3]) / fit.x[4] + .5) % 1 - .5
        aa[0].scatter(t, (y - trends) * 1000, c=q, cmap='tab20', s=2, alpha=.6)
        aa[1].scatter(phase, (y - trends) * 1000, c=q, cmap='tab20', s=2, alpha=.15)
        phase_grid = np.linspace(-.5, .5, 1500)
        scale = np.median([r['fitted_scale'] for r in quarters])
        template = heartbeat(fit.x[3] + phase_grid * fit.x[4], fit.x) * scale
        aa[1].plot(phase_grid, template * 1000, color='black', lw=1.5)
        aa[0].set(xlabel='Time (BKJD)', ylabel=f'{name} relative flux (ppt)')
        aa[1].set(xlabel='Phase from fitted periastron', ylabel=f'{name} relative flux (ppt)')
        for ax in aa:
            ax.set_ylim(np.quantile(y - trends, [.002, .998]) * 1000)
        np.savez_compressed(OUT / f'{SID}-heartbeat-{name.lower()}.npz', time=t, quarter=q,
                            flux=y, error=e, detrended=y - trends, prediction=prediction, residual=r * e,
                            phase=phase, phase_grid=phase_grid, template=template)
    fig.suptitle(f'KIC {inputs.KIC} · P = {fit.x[4]:.7f} d')
    fig.tight_layout()
    fig.savefig(OUT / f'{SID}-heartbeat-native.png', dpi=160)
    plt.close(fig)
    (OUT / f'{SID}-heartbeat-fit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    os.nice(10)
    main()
