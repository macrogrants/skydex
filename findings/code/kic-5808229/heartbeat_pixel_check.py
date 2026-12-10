import json
import os
import sys
from pathlib import Path

from astropy.io import fits
from astropy.wcs import WCS
import lkprf
import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
from heartbeat_fit import integrated
import inputs

SID = inputs.SID


def main():
    OUT = inputs.run_dir()
    parameters = np.array(json.loads((OUT / f'{SID}-heartbeat-fit.json').read_text())['parameters'])
    results = []
    for path in [inputs.fetch('tpf_q5', OUT), inputs.fetch('tpf_q7', OUT)]:
        with fits.open(path) as h:
            wcs = WCS(h[2].header)
            q, channel = h[0].header['QUARTER'], h[0].header['CHANNEL']
            origin = (int(h[1].header['2CRV4P']), int(h[1].header['1CRV4P']))
            d = h[1].data
            t, quality = np.array(d['TIME']), np.array(d['QUALITY'])
            cube, background = np.array(d['FLUX']), np.array(d['FLUX_BKG'])
            pointing = np.column_stack([d['POS_CORR1'], d['POS_CORR2']])
            checksums = [dict(name=x.name, checksum=int(x.verify_checksum()), datasum=int(x.verify_datasum())) for x in h]
        good = np.isfinite(t) & (quality == 0) & np.isfinite(pointing).all(axis=1) & np.isfinite(cube).any(axis=(1, 2))
        t, cube, background, pointing = t[good], cube[good], background[good], pointing[good]
        spatial = np.isfinite(cube).all(axis=0)
        bkg = np.nanmedian(background, axis=(1, 2))
        if not np.isfinite(bkg).all():
            raise ValueError('Non-finite background on selected cadences')
        x = (t - np.mean(t)) / np.ptp(t)
        shape = integrated(t, parameters)
        shape = (shape - np.mean(shape)) / np.std(shape)
        target = dict(xy=[float(v) for v in wcs.all_world2pix(*inputs.TARGET, 0)])
        parent = dict(xy=[float(v) for v in wcs.all_world2pix(*inputs.NEIGHBOUR[1:], 0)])
        cache = OUT / 'prf'
        cache.mkdir(exist_ok=True)
        prf = lkprf.KeplerPRF(channel=channel, cache_dir=str(cache) + '/')
        cases = {}
        for name, extra in [('cubic', np.empty((len(t), 0))), ('pointing_background', np.column_stack([pointing, bkg]))]:
            if extra.shape[1]:
                extra = (extra - np.mean(extra, axis=0)) / np.std(extra, axis=0)
            design = np.column_stack([np.ones(len(t)), x, x * x, x ** 3, extra, shape])
            c = np.linalg.lstsq(design, cube[:, spatial], rcond=None)[0]
            residual = cube[:, spatial] - design @ c
            variance = np.sum(residual ** 2, axis=0) / (len(t) - design.shape[1])
            error = np.sqrt(variance * np.linalg.inv(design.T @ design)[-1, -1])
            amp = c[-1]

            def evaluate(xy):
                profile = prf.evaluate(targets=[(origin[0] + xy[1], origin[1] + xy[0])],
                                       origin=origin, shape=spatial.shape)[0]
                xx = np.column_stack([profile[spatial], np.ones(spatial.sum())])
                cc = np.linalg.lstsq(xx / error[:, None], amp / error, rcond=None)[0]
                return float(np.sum(((amp - xx @ cc) / error) ** 2)), float(cc[0])

            opt = minimize(lambda xy: evaluate(xy)[0], target['xy'], method='Nelder-Mead',
                           options=dict(xatol=1e-5, fatol=1e-5))
            cases[name] = dict(free_xy=opt.x.tolist(), target_offset_pixels=float(np.linalg.norm(opt.x - target['xy'])),
                               free_chi2=evaluate(opt.x)[0], fixed_target_chi2=evaluate(target['xy'])[0],
                               fixed_parent_chi2=evaluate(parent['xy'])[0], target_scale=evaluate(target['xy'])[1],
                               success=bool(opt.success), n_pixels=int(spatial.sum()))
            if name == 'pointing_background':
                full = np.full(spatial.shape, np.nan)
                full[spatial] = amp
                np.savez_compressed(OUT / f'{SID}-pixel-amplitude-q{q}.npz', amplitude=full,
                                    target_xy=target['xy'], neighbour_xy=parent['xy'])
        result = dict(quarter=q, n_cadences=len(t), file=h[0].header.get('FILENAME', path.name), target_xy=target['xy'], neighbour_xy=parent['xy'], checksum_status=checksums, models=cases)
        results.append(result)
        print(json.dumps(result), flush=True)
    output = dict(results=results, limits='White temporal errors; spatial residuals exceed them. The two nuisance models test sensitivity. POS_CORR columns are spacecraft pointing estimates.')
    (OUT / f'{SID}-heartbeat-pixel-check.json').write_text(json.dumps(output, indent=2) + '\n')


if __name__ == '__main__':
    os.nice(10)
    main()
