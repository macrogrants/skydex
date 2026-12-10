"""Independent hostile-audit line fits for J0618-4841 (A=-946991745486929996, B=-946977938486931786).
Fits FREE line centres for H-alpha and [O III]5007 (with tied 4959 and free-amp H-beta) per dither,
per grism orientation coadd, and on the archive combined spectrum. Run: python -I fit_lines.py <sir_dithers_dir> <out_json>
"""
import sys, json
import numpy as np
from astropy.io import fits
from scipy.optimize import curve_fit

C = 299792.458
HA, O3, O3b, HB = 6564.61, 5008.24, 4960.30, 4862.68  # vacuum rest wavelengths
IDS = {'A': '-946991745486929996', 'B': '-946977938486931786'}
WIN = {'Ha': (16150., 17350.), 'OIII': (12150., 13250.)}


def g(x, a, mu, s):
    return a * np.exp(-0.5 * ((x - mu) / s) ** 2)


def m_ha(x, c0, c1, a, mu, s):
    return c0 + c1 * (x - 16750.) + g(x, a, mu, s)


def m_o3(x, c0, c1, a, mu, s, ab):
    r = mu / O3
    return (c0 + c1 * (x - 12750.) + g(x, a, mu, s) + g(x, a / 2.98, O3b * r, s * O3b / O3)
            + g(x, ab, HB * r, s * HB / O3))


def fit(w, f, v, mask, line, lsf, strict=True):
    lo, hi = WIN[line]
    ok = (w > lo) & (w < hi) & np.isfinite(f) & (v > 0)
    ok &= (mask == 0) if strict else (mask < 8)
    if ok.sum() < 25:
        return {'status': 'INSUFFICIENT_PIXELS', 'n': int(ok.sum())}
    x, y, e = w[ok], f[ok], np.sqrt(v[ok])
    if line == 'Ha':
        mu0 = 6564.61 * 2.55
        p0 = [np.median(y), 0, max(y.max() - np.median(y), 1e-3), mu0, 30.]
        lb = [-np.inf, -np.inf, -10, mu0 - 400, 5.]
        ub = [np.inf, np.inf, 50, mu0 + 400, 400.]
        fn = m_ha
    else:
        mu0 = O3 * 2.55
        p0 = [np.median(y), 0, max(y.max() - np.median(y), 1e-3), mu0, 20., 0.]
        lb = [-np.inf, -np.inf, -10, mu0 - 300, 5., -10]
        ub = [np.inf, np.inf, 50, mu0 + 300, 300., 50]
        fn = m_o3
    best = None
    for mus in (mu0 - 150, mu0, mu0 + 150):  # several starts, keep min chi2
        p = list(p0); p[3] = mus
        try:
            popt, pcov = curve_fit(fn, x, y, p0=p, sigma=e, absolute_sigma=True, bounds=(lb, ub), maxfev=20000)
        except Exception:
            continue
        chi2 = float(np.sum(((y - fn(x, *popt)) / e) ** 2))
        if best is None or chi2 < best[2]:
            best = (popt, pcov, chi2)
    if best is None:
        return {'status': 'FIT_FAILED', 'n': int(ok.sum())}
    popt, pcov, chi2 = best
    dof = len(x) - len(popt)
    perr = np.sqrt(np.diag(pcov)) * max(1.0, np.sqrt(chi2 / dof))  # inflate if chi2_nu>1
    a, mu, s = popt[2], popt[3], popt[4]
    flux = a * s * np.sqrt(2 * np.pi)
    ferr = flux * np.sqrt((perr[2] / a) ** 2 + (perr[4] / s) ** 2) if a > 0 else np.nan
    sint2 = s ** 2 - lsf ** 2
    fwhm_kms = 2.3548 * np.sqrt(sint2) / mu * C if sint2 > 0 else 0.0
    rest = HA if line == 'Ha' else O3
    out = {'status': 'OK', 'n': int(ok.sum()), 'mu': float(mu), 'mu_err': float(perr[3]),
           'z': float(mu / rest - 1), 'sigma_A': float(s), 'sigma_err': float(perr[4]),
           'amp': float(a), 'amp_err': float(perr[2]), 'flux': float(flux), 'flux_err': float(ferr),
           'snr_amp': float(a / perr[2]) if perr[2] > 0 else None,
           'fwhm_kms_intrinsic': float(fwhm_kms), 'lsf_sig': float(lsf), 'chi2nu': float(chi2 / dof)}
    if line == 'OIII':
        out['hb_amp'] = float(popt[5]); out['hb_amp_err'] = float(perr[5])
    return out


def coadd(tabs):
    w = tabs[0]['WAVELENGTH']
    num = np.zeros_like(w, dtype=float); den = np.zeros_like(w, dtype=float)
    for t in tabs:
        good = (t['MASK'] == 0) & np.isfinite(t['SIGNAL']) & (t['VAR'] > 0)
        wt = np.where(good, 1.0 / np.where(t['VAR'] > 0, t['VAR'], 1), 0)
        num += wt * np.where(good, t['SIGNAL'], 0); den += wt
    f = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)
    v = np.where(den > 0, 1.0 / np.where(den > 0, den, 1), np.nan)
    m = np.where(den > 0, 0, 1)
    return w, f, v, m


def main(ddir, outp):
    res = {}
    for lab, oid in IDS.items():
        h = fits.open(f'{ddir}/{oid}.fits')
        R = {'dithers': {}, 'orient_coadd': {}, 'combined': {}}
        groups = {'RGS000': [], 'RGS180': []}
        lsfs = {'RGS000': [], 'RGS180': []}
        for x in h:
            if 'DITH1D' in x.name and x.name.endswith('SIGNAL'):
                H, d = x.header, x.data
                ptg = str(H['PTGID']); gwa = H['GWA_POS']
                cont = f"{x.name.split('_')[0]}_DITH1D_{ptg}_CONTAMINANTS"
                cl = [int(c) for c in h[cont].data.field(0)] if cont in [y.name for y in h] else []
                ent = {'gwa': gwa, 'tilt': H['GWA_TILT'], 'det': H['DET_ID'], 'contaminants': cl,
                       'other_component_is_contaminant': int(IDS['B' if lab == 'A' else 'A']) in cl}
                for line in ('Ha', 'OIII'):
                    ent[line] = fit(d['WAVELENGTH'], d['SIGNAL'], d['VAR'], d['MASK'], line, H['LSF_SIG'])
                    ent[line + '_relaxedmask'] = fit(d['WAVELENGTH'], d['SIGNAL'], d['VAR'], d['MASK'], line, H['LSF_SIG'], strict=False)
                R['dithers'][ptg] = ent
                groups[gwa].append((d, ent['other_component_is_contaminant']))
                lsfs[gwa].append(H['LSF_SIG'])
            if x.name.endswith('COMBINED1D_SIGNAL'):
                d = x.data
                for line in ('Ha', 'OIII'):
                    R['combined'][line] = fit(d['WAVELENGTH'], d['SIGNAL'], d['VAR'], d['MASK'], line, x.header['LSF_SIG'])
        for gwa, lst in groups.items():
            for tag, use in (('all', lst), ('excl_flagged_partner', [t for t in lst if not t[1]])):
                if not use:
                    continue
                w, f, v, m = coadd([t[0] for t in use])
                R['orient_coadd'][f'{gwa}_{tag}'] = {line: fit(w, f, v, m, line, float(np.mean(lsfs[gwa]))) for line in ('Ha', 'OIII')}
                R['orient_coadd'][f'{gwa}_{tag}']['n_dithers'] = len(use)
        res[lab] = R
    json.dump(res, open(outp, 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
