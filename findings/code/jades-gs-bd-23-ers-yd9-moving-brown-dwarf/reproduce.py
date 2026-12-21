#!/usr/bin/env python3
"""Reproduce every number in the JADES-GS-BD-23 / [LBW2011] ERS.YD9 finding from public archives.

Claim tested: the z ~ 8 galaxy candidate [LBW2011] ERS.YD9 (HST/WFC3 ERS, 2009) is the moving brown dwarf
JADES-GS-BD-23 (arXiv:2510.00111); its proper motion, with the published SED distances, is tested against thin-disk,
thick-disk and halo velocity ellipsoids as a distance threshold.

Steps (each writes a block of results.json):
  1. epochs      live MAST query: JWST NIRCam L3 and HST WFC3/IR images covering the target, with program PIs
  2. jwst_pairs  JWST-only relative proper motion, every public same-filter long-wave pair >= 0.9 yr apart
  3. hst         two HST stacks (2009 ERS; 2010-2012 CANDELS/3D-HST), each tied to the JWST 2023-11 F150W image
                 in a local frame of field sources. Identity test: search at the position predicted from the
                 JWST-only motion with a 1-FWHM radius; radius scan from the ERS.YD9 catalogue start; the 2023
                 position must be empty; false-association rate from random positions in the same stack;
                 precision of real faint field sources through the same HST->JWST tie (not a significance test)
  4. absence     forced photometry in JWST images at the HST-measured positions (transformed to the JWST
                 frame) and at the ERS.YD9 catalogue position: must be empty
  5. controls    published brown-dwarf motions (arXiv:2611.08346 Table 5) and a spectroscopic galaxy (~0),
                 with attempt denominators
  6. injection   stationary fakes at the target's per-epoch flux through the JWST-pair measurement; the
                 largest motion the search window allows is reported, so the test can fail
  7. kinematics  thin disk, thick disk and halo velocity ellipsoids (Bensby, Feltzing & Oey 2014, Table A.1) projected onto the
                 sky at each published SED distance (and its +/- error); Mahalanobis distance and p-value
  8. gate0       live prior-report queries (arXiv metadata with a known-object control, SIMBAD, Skydex)

Usage:
  python3 -I findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/reproduce.py --cache ./bd23_cache \
      --out findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/results.json [--n-inject 150] [--skip-gate0]

Inputs are public: JWST L3 mosaics read in place from the STScI AWS Open Data bucket (stpubdata), HST
HAP single-visit drz files downloaded from MAST into --cache (about 120 MB). Literature constants (SED
distances, catalogue positions, published control motions) are declared below with their sources.
Downloaded files are data only and are never executed.
"""
from __future__ import annotations

import argparse, datetime as dt, json, math, os, sys, time, urllib.parse, urllib.request
import itertools
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FINDING_ID = 'jades-gs-bd-23-ers-yd9-moving-brown-dwarf'
import astrometry as am  # noqa: E402

# ---------------------------------------------------------------- literature constants (cited)
TARGET = dict(name='JADES-GS-BD-23', jades_id=153326, ra=53.112896, dec=-27.742144,
              source='arXiv:2510.00111 Table 3')
YD9 = dict(name='[LBW2011] ERS.YD9', ra=53.112558333333325, dec=-27.742025, z_phot=8.0,
           source='SIMBAD (2011MNRAS.414.1455L); also [BIO2015] ERSZ-2270244312')
SED_FITS = {  # arXiv:2510.00111 Table 7 (NIFTY): model -> (Teff K, [M/H], distance pc, -err, +err, chi2_red)
    'LOWZ': (849.0, -1.5, 1020.0, 10.0, 20.0, 8.61),
    'ATMO2020': (872.0, -1.0, 1090.0, 40.0, 30.0, 8.8),
    'Sonora Elf Owl': (527.0, -0.9, 1330.0, 200.0, 170.0, 0.93),
}
PUBLISHED_PM = {  # arXiv:2611.08346 Table 5: (mu_E, mu_N, sig_E, sig_N) mas/yr, errors symmetrised
    'JADES-GN-BD-5': (-21.1, -5.2, 1.6, 2.0), 'JADES-GN-BD-8': (-21.8, 7.4, 2.6, 3.3),
    'JADES-GN-BD-9': (-9.9, 1.9, 2.9, 3.9), 'JADES-GN-BD-11': (-19.0, 18.0, 11.0, 13.0),
    'JADES-GS-BD-4': (10.4, -1.0, 5.9, 5.9), 'JADES-GS-BD-8': (12.8, -11.3, 2.7, 1.7),
    'JADES-GS-BD-21': (9.0, 15.0, 11.5, 9.5),
}
CONTROL_POS = {  # arXiv:2510.00111 Table 3/4 positions
    'JADES-GN-BD-5': None, 'JADES-GN-BD-8': None, 'JADES-GN-BD-9': None, 'JADES-GN-BD-11': None,
    'JADES-GS-BD-4': (53.076733, -27.889942), 'JADES-GS-BD-8': (53.13376, -27.825521), 'JADES-GS-BD-21': None,
}
FIXED_CONTROLS = {'JADES-GS-z14-0': (53.08294, -27.85563, 'arXiv:2405.18485 (z_spec = 14.18)')}
HST_2009 = ['hst_11359_58_wfc3_ir_f125w_ib6o58', 'hst_11359_a8_wfc3_ir_f125w_ib6oa8',
            'hst_11359_b8_wfc3_ir_f125w_ib6ob8', 'hst_11359_b8_wfc3_ir_f160w_ib6ob8',
            'hst_11359_c8_wfc3_ir_f160w_ib6oc8']
HST_2011 = ['hst_12061_gy_wfc3_ir_f125w_ibeugy', 'hst_12061_gy_wfc3_ir_f160w_ibeugy', 'hst_12062_eq_wfc3_ir_f125w_ibeveq',
            'hst_12062_eq_wfc3_ir_f160w_ibeveq', 'hst_12177_17_wfc3_ir_f140w_ibhj17', 'hst_12177_30_wfc3_ir_f140w_ibhj30',
            'hst_12062_dz_wfc3_ir_f125w_ibevdz', 'hst_12062_dz_wfc3_ir_f160w_ibevdz']
JWST_REF = ('jw01180-o022_t018_nircam_clear-f150w', 'F150W')
JWST_PAIR = ('F444W', 'jw01895-o001_t002_nircam_clear-f444w', 'jw01180-o022_t018_nircam_clear-f444w')
POPULATIONS = {  # Bensby, Feltzing & Oey 2014, A&A 562, A71, Table A.1 (arXiv:1309.2631): (sigma_U, sigma_V, sigma_W, V_asym) km/s, checked against the paper source 2026-12-15
    'thin_disk': (35.0, 20.0, 16.0, -15.0), 'thick_disk': (67.0, 38.0, 35.0, -46.0), 'halo': (160.0, 90.0, 90.0, -220.0)}
SWEEP = json.load(open(os.path.join(HERE, 'sweep_sources.json')))  # the 2026-12-14 sweep that turned up this target
CSWEEP = json.load(open(os.path.join(HERE, 'contamination_sweep.json')))  # the 2026-12-15 follow-up sweep (summary only)
HST_WINDOWS = {'hst_2009': (2009.0, 2010.0), 'hst_2010_2012': (2010.0, 2013.0)}  # decimal-year windows for the two stacks
HST_FILTERS = ('F125W', 'F140W', 'F160W')  # the target is a Y-band dropout: F098M/F105W excluded
VIZIER_MIRRORS = ('https://vizier.cds.unistra.fr', 'https://vizier.cfa.harvard.edu', 'https://vizier.idia.ac.za')
BOUWENS15 = 'J/ApJ/803/34'  # Bouwens et al. 2015, ApJ 803, 34: z ~ 4-10 HST catalogue (GOODS frame; source of [BIO2015] ERSZ-2270244312)
FRAME_RADIUS_ARCSEC = 120.0
HST_CONTROLS_FROZEN = ('JADES-GS-BD-8', 'JADES-GS-BD-4')  # named in the frozen rules; both proved too faint in HST
HST_CONTROLS = tuple(PUBLISHED_PM)  # all published motions (arXiv:2611.08346), added after the frozen two failed
N_HST_INJ = 200
N_RING_INJ = 100
BRIGHT_GALAXY_ARCSEC = 6.0  # added after the round-2 review: the bright galaxy 4.6 arcsec NE lies outside the frozen 1.0-3.5 arcsec ring
N_ABSENCE_INJ = 300
STRESS_THICK = (1.3, 2.0)  # stress-test thick disk: dispersions x 1.3, asymmetric drift x 2 (not a published ellipsoid)
FALSE_ASSOC_POSITIONS = 3000
LW = ('F444W', 'F356W', 'F277W', 'F410M')
MIN_DT_YR = 0.9
SOLAR_PECULIAR = (11.1, 12.24, 7.25)  # km/s, Schoenrich, Binney & Dehnen 2010
TIMEOUT_S = (10, 120)


def log(msg):
    print(f'[{dt.datetime.now(dt.timezone.utc).strftime("%H:%M:%S")}] {msg}', flush=True)


# ---------------------------------------------------------------- 1. epochs
def mast_query(ra, dec, collection, instrument, radius_deg=0.0003):
    import requests
    req = {"service": "Mast.Caom.Filtered.Position", "format": "json", "pagesize": 5000, "page": 1,
           "params": {"columns": "obs_id,proposal_id,proposal_pi,filters,t_min,t_exptime,dataRights,calib_level,provenance_name",
                      "filters": [{"paramName": "obs_collection", "values": [collection]},
                                  {"paramName": "instrument_name", "values": [instrument]},
                                  {"paramName": "dataproduct_type", "values": ["image"]}],
                      "position": f"{ra}, {dec}, {radius_deg}"}}
    for attempt in range(3):
        try:
            r = requests.post('https://mast.stsci.edu/api/v0/invoke', data={'request': json.dumps(req)}, timeout=TIMEOUT_S)
            r.raise_for_status()
            js = r.json()
            break
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(5)
    if js.get('status') != 'COMPLETE':
        raise RuntimeError(f'MAST query status {js.get("status")}: {js.get("msg")}')
    if js['paging']['rows'] > len(js['data']):
        raise RuntimeError('MAST page limit hit: results truncated')
    return js['data']


def jwst_epochs(ra, dec):
    rows = mast_query(ra, dec, 'JWST', 'NIRCAM/IMAGE')
    return [d for d in rows if d['calib_level'] == 3]


def decimal_year(mjd):
    return 1858.87 + mjd / 365.25  # within ~1 day of astropy's decimalyear; used only to bin into year windows


def select_hst_products(rows):
    """The product rule: HAP single-visit (HAP-SVM, calib level 3) WFC3/IR images in HST_FILTERS, binned into
    HST_WINDOWS. Every other product is listed with the reason it was left out."""
    chosen = {k: [] for k in HST_WINDOWS}; excluded = []
    for d in sorted(rows, key=lambda d: (d['t_min'], d['obs_id'])):
        yr = decimal_year(d['t_min']); why = None
        if str(d['filters']).startswith('G'):
            why = f"grism {d['filters']} (spectroscopic, not an image)"
        elif d.get('provenance_name') != 'HAP-SVM' or d.get('calib_level') != 3:
            why = f"not a HAP single-visit product ({d.get('provenance_name')}, level {d.get('calib_level')}, filter {d['filters']}, {yr:.2f})"
        elif d['filters'] not in HST_FILTERS:
            why = f"filter {d['filters']} (detection images and grisms are not single-filter images; F098M/F105W miss a Y dropout)"
        win = next((k for k, (a, b) in HST_WINDOWS.items() if a <= yr < b), None)
        if why is None and win is None:
            why = f'epoch {yr:.2f} outside the stack windows'
        if why is None:
            chosen[win].append(d['obs_id'])
        else:
            excluded.append(dict(obs_id=d['obs_id'], filt=d['filters'], year=round(yr, 2), reason=why))
    return chosen, excluded


def step_epochs():
    j = jwst_epochs(TARGET['ra'], TARGET['dec'])
    h = mast_query(TARGET['ra'], TARGET['dec'], 'HST', 'WFC3/IR')
    lw = sorted([d for d in j if d['filters'] in LW], key=lambda d: d['t_min'])
    chosen, excluded = select_hst_products(h)
    if chosen['hst_2009'] != HST_2009 or sorted(chosen['hst_2010_2012']) != sorted(HST_2011):
        raise RuntimeError(f'HST product rule no longer gives the stacks used: {chosen}')
    used_hst = {n.split('_')[1] for n in HST_2009 + HST_2011}
    pis = {f"JWST {d['proposal_id']}": d.get('proposal_pi') for d in j}
    pis.update({f"HST {d['proposal_id']}": d.get('proposal_pi') for d in h if d['proposal_id'] in used_hst})
    return dict(n_jwst_l3=len(j), n_jwst_lw=len(lw), n_hst_wfc3ir=len(h), program_pis=dict(sorted(pis.items())),
                hst_product_rule=dict(provenance='HAP-SVM', calib_level=3, filters=HST_FILTERS, windows=HST_WINDOWS),
                hst_chosen=chosen, hst_excluded=excluded,
                jwst_lw=[dict(obs_id=d['obs_id'], filt=d['filters'], mjd=round(d['t_min'], 3), texp_s=d['t_exptime'], rights=d['dataRights']) for d in lw])


# ---------------------------------------------------------------- 2. JWST pairs
def same_filter_pairs(epochs, min_dt=MIN_DT_YR):
    pub = [e for e in epochs if e['rights'] == 'PUBLIC']
    out = []
    for f in LW:
        es = sorted([e for e in pub if e['filt'] == f], key=lambda e: e['mjd'])
        for a, b in itertools.combinations(es, 2):
            if (b['mjd'] - a['mjd']) / 365.25 >= min_dt:
                out.append((f, a['obs_id'], b['obs_id']))
    return out


def run_pair(ra, dec, f, a, b, **kw):
    try:
        r = am.proper_motion(ra, dec, a, b, f, **kw)
        return dict(ok=True, **r)
    except Exception as e:  # coverage / SNR limits are recorded, never retried
        return dict(ok=False, filt=f, obs_a=a, obs_b=b, error=f'{type(e).__name__}: {e}'[:200])


def wmean(rows):
    w = np.array([1 / r['err_axis_masyr'] ** 2 for r in rows])
    e = float((w * np.array([r['mu_E_masyr'] for r in rows])).sum() / w.sum())
    n = float((w * np.array([r['mu_N_masyr'] for r in rows])).sum() / w.sum())
    return e, n, float(1 / math.sqrt(w.sum()))


def step_jwst_pairs(epochs):
    pairs = same_filter_pairs(epochs['jwst_lw'])
    rows = [run_pair(TARGET['ra'], TARGET['dec'], f, a, b) for f, a, b in pairs]
    ok = [r for r in rows if r['ok']]
    first = sorted({r['obs_a'].split('_')[0] for r in ok})
    e, n, s = wmean(ok) if ok else (None, None, None)
    return dict(pairs=rows, n_pairs=len(rows), n_ok=len(ok), first_epochs_used=first,
                note='pairs share epochs, so the weighted-mean error understates the true uncertainty',
                wmean_mu_E=e, wmean_mu_N=n, wmean_err_axis_naive=s)


# ---------------------------------------------------------------- 3. HST 2009
def fetch_hst(name, cache):
    path = os.path.join(cache, f'{name}_drz.fits')
    if not os.path.exists(path) or os.path.getsize(path) < 1_000_000:
        url = f'https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HST/product/{name}_drz.fits'
        log(f'download {name}_drz.fits')
        with urllib.request.urlopen(url, timeout=300) as r, open(path + '.part', 'wb') as fo:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                fo.write(b)
        os.replace(path + '.part', path)
    return path


def stack_hst(paths, out):
    import warnings
    from astropy.io import fits
    from astropy.wcs import WCS, FITSFixedWarning
    from scipy.ndimage import map_coordinates
    warnings.simplefilter('ignore', FITSFixedWarning)
    with fits.open(paths[0]) as h0:
        base = h0['SCI'].header.copy(); w0 = WCS(base); ny, nx = h0['SCI'].data.shape
        t0, t1 = [h0[0].header['EXPSTART']], [h0[0].header['EXPEND']]
        texp = [float(h0[0].header['EXPTIME'])]
    yy, xx = np.mgrid[0:ny, 0:nx]
    ra, dec = w0.pixel_to_world_values(xx, yy)
    num = np.zeros((ny, nx)); den = np.zeros((ny, nx))
    for p in paths:
        with fits.open(p) as h:
            sci = np.nan_to_num(h['SCI'].data.astype(float)); wht = np.nan_to_num(h['WHT'].data.astype(float))
            w = WCS(h['SCI'].header)
            if p != paths[0]:
                t0.append(h[0].header['EXPSTART']); t1.append(h[0].header['EXPEND']); texp.append(float(h[0].header['EXPTIME']))
        x, y = w.world_to_pixel_values(ra, dec)
        s = map_coordinates(sci, [y, x], order=1, cval=0.0); v = map_coordinates(wht, [y, x], order=1, cval=0.0)
        num += s * v; den += v
    img = np.where(den > 0, num / np.where(den > 0, den, 1), 0.0)
    mid = (np.array(t0) + np.array(t1)) / 2; wt = np.array(texp)
    if not (wt > 0).all():
        raise RuntimeError(f'non-positive EXPTIME in stack inputs: {texp}')
    mjd_w = float((mid * wt).sum() / wt.sum())  # exposure-time-weighted epoch (cutout() reads EXPMID first)
    ph = fits.Header(); ph['EXPSTART'] = min(t0); ph['EXPEND'] = max(t1); ph['EXPMID'] = mjd_w; ph['NCOMBINE'] = len(paths)
    fits.HDUList([fits.PrimaryHDU(header=ph), fits.ImageHDU(img, header=base, name='SCI'),
                  fits.ImageHDU(den, header=base, name='WHT')]).writeto(out, overwrite=True)
    return dict(mjd_start=min(t0), mjd_end=max(t1), mjd_weighted=mjd_w, mjd_midpoint_of_extremes=(min(t0) + max(t1)) / 2,
                exptime_s=[round(t, 1) for t in texp], n=len(paths))


def sep_arcsec(a, b):
    return math.hypot((a[0] - b[0]) * math.cos(math.radians(b[1])), a[1] - b[1]) * 3600


def offset_pos(pos, dE_mas, dN_mas):
    return (pos[0] + dE_mas / 3.6e6 / math.cos(math.radians(pos[1])), pos[1] + dN_mas / 3.6e6)


def jwst_reference_position():
    sci, w, scale, mjd = am.cutout(JWST_REF[0], TARGET['ra'], TARGET['dec'], 40)
    _, ctx = am.measure(sci, w, scale, am.FWHM_ARCSEC[JWST_REF[1]], TARGET['ra'], TARGET['dec'])
    t = am.measure_at(ctx, TARGET['ra'], TARGET['dec'])
    if t is None:
        raise RuntimeError('target not measured in the JWST reference image')
    return dict(ra=t['ra'], dec=t['dec'], snr=round(t['snr'], 2), mjd=round(mjd, 3))


def poisson_upper95(k, n):
    from scipy.stats import chi2
    return round(float(0.5 * chi2.ppf(0.95, 2 * k + 2) / n), 5)


def false_association(ctx, w, snr_min, radii, n=FALSE_ASSOC_POSITIONS, seed=11):
    """Fraction of random positions (2.5-30" from the target, on data) where the same search finds a source with
    SNR >= snr_min within each radius: the chance that an unrelated peak sits near a predicted point."""
    rng = np.random.default_rng(seed)
    hits = {r: 0 for r in radii}; tried = 0
    while tried < n:
        ang, rad = rng.uniform(0, 2 * math.pi), 30 * math.sqrt(rng.uniform(0.01, 1))
        pos = offset_pos((TARGET['ra'], TARGET['dec']), rad * math.cos(ang) * 1000, rad * math.sin(ang) * 1000)
        if sep_arcsec(pos, (TARGET['ra'], TARGET['dec'])) < 2.5:
            continue
        x, y = w.world_to_pixel_values(*pos); ix, iy = int(round(float(x))), int(round(float(y))); k = 6
        st = ctx['img'][max(0, iy - k):iy + k + 1, max(0, ix - k):ix + k + 1]
        if st.shape != (2 * k + 1, 2 * k + 1) or (st == 0).any():
            continue
        tried += 1
        for r in radii:
            t = am.measure_at(ctx, *pos, search_arcsec=r)
            if t is not None and t['snr'] >= snr_min:
                hits[r] += 1
    return dict(n_positions=tried, snr_min=snr_min, rate_within_radius={f'{r:.3f}': round(hits[r] / tried, 5) for r in radii},
                hits_within_radius={f'{r:.3f}': hits[r] for r in radii},
                poisson_upper95_within_radius={f'{r:.3f}': poisson_upper95(hits[r], tried) for r in radii})


def vizier_cone(cat, ra, dec, radius_arcsec, cols):
    q = urllib.parse.urlencode({'-source': cat, '-c': f'{ra} {dec}', '-c.rs': radius_arcsec, '-out.max': 5000, '-out': ','.join(cols)})
    errs = []
    for base in VIZIER_MIRRORS:
        try:
            st, t = http_get(f'{base}/viz-bin/asu-tsv?{q}')
        except Exception as e:
            errs.append(f'{base}: {type(e).__name__}'); continue
        rows = [l.split('\t') for l in t.splitlines() if l and l[0].isdigit()]
        if st == 200 and rows:
            if len(rows) >= 5000:
                raise RuntimeError(f'VizieR {cat}: row limit hit, results truncated')
            return base, rows
        errs.append(f'{base}: HTTP {st}, {len(rows)} rows')
    raise RuntimeError(f'VizieR {cat} unreachable on every mirror: {errs}')


def bouwens15(ra, dec):
    base, rows = vizier_cone(BOUWENS15, ra, dec, FRAME_RADIUS_ARCSEC, ['_RAJ2000', '_DEJ2000', 'ID', 'F160W'])
    return base, [dict(ra=float(r[0]), dec=float(r[1]), id=r[2].strip(), f160w=r[3].strip()) for r in rows]


def tan_mas(p, ref):
    return np.array([(p[0] - ref[0]) * math.cos(math.radians(ref[1])) * 3.6e6, (p[1] - ref[1]) * 3.6e6])


def catalogue_frame(ctx, cat, fw):
    """Catalogue-minus-HST offset (E, N; mas) from catalogue sources detected in this HST image. Two passes: 0.6"
    around the catalogue position, then 1 FWHM around the catalogue position minus the first-pass median."""
    def pass_(shift_mas, radius):
        offs = []
        for c in cat:
            if sep_arcsec((c['ra'], c['dec']), (TARGET['ra'], TARGET['dec'])) < 1.5:
                continue  # never use the target itself
            st = offset_pos((c['ra'], c['dec']), -shift_mas[0], -shift_mas[1])
            try:
                t = am.measure_at(ctx, *st, search_arcsec=radius)
            except Exception:
                t = None
            if t is not None and t['snr'] >= 5:
                offs.append(tan_mas((c['ra'], c['dec']), (t['ra'], t['dec'])))
        return np.array(offs)
    o1 = pass_((0.0, 0.0), 0.6)
    if len(o1) < 10:
        raise RuntimeError(f'catalogue frame: only {len(o1)} first-pass matches (need >= 10)')
    m1 = np.median(o1, axis=0)
    o2 = pass_(tuple(m1), fw)
    if len(o2) < 10:
        raise RuntimeError(f'catalogue frame: only {len(o2)} second-pass matches (need >= 10)')
    med = np.median(o2, axis=0); mad = 1.4826 * np.median(np.abs(o2 - med), axis=0)
    return dict(n_catalogue=len(cat), n_first_pass=len(o1), n_matched=len(o2),
                offset_cat_minus_hst_mas=[round(float(v), 1) for v in med],
                offset_err_mas=[round(float(v / math.sqrt(len(o2))), 1) for v in mad],
                scatter_per_source_mas=[round(float(v), 1) for v in mad], per_source_mas=[[round(float(a), 1), round(float(b), 1)] for a, b in o2],
                note='catalogue RA is quantised to 0.01 s (0.13") and Dec to 0.1", which adds about 40 mas of scatter per source')


def sub_ctx(ctx, x, y, half):
    ix, iy = int(round(x)), int(round(y))
    y0, y1, x0, x1 = max(0, iy - half), min(ctx['img'].shape[0], iy + half), max(0, ix - half), min(ctx['img'].shape[1], ix + half)
    c = dict(ctx); c['img'] = ctx['img'][y0:y1, x0:x1].copy(); c['wcs'] = ctx['wcs'][y0:y1, x0:x1]
    return c


def add_fake(img, x, y, sp, flux, rap):
    r = int(math.ceil(5 * sp)); ix, iy = int(round(x)), int(round(y))
    yy, xx = np.mgrid[iy - r:iy + r + 1, ix - r:ix + r + 1]
    g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * sp ** 2))
    g *= flux / g[(xx - x) ** 2 + (yy - y) ** 2 <= rap ** 2].sum()
    img[iy - r:iy + r + 1, ix - r:ix + r + 1] += g


def fake_recovery(ctx, positions, flux, fw, scale, ref_pos):
    """Inject a Gaussian fake (pipeline width) at each position and re-measure it with a 1-FWHM search from the true
    position. Returns recovered-minus-true offsets (E, N; mas) and SNRs."""
    sp = max(fw / scale / 2.355, 0.85 if scale > am.COARSE_SCALE_ARCSEC else 0.0)
    half = int(math.ceil(3.0 / scale))
    out, lost, idx = [], 0, []
    for i, pos in enumerate(positions):
        x, y = (float(v) for v in ctx['wcs'].world_to_pixel_values(*pos))
        c = sub_ctx(ctx, x, y, half)
        xs, ys = (float(v) for v in c['wcs'].world_to_pixel_values(*pos))
        add_fake(c['img'], xs, ys, sp, flux, ctx['rap'])
        t = am.measure_at(c, *pos, search_arcsec=fw)
        if t is None:
            lost += 1; continue
        out.append([*tan_mas((t['ra'], t['dec']), pos), t['snr']]); idx.append(i)
    return np.array(out), lost, idx


def blank_positions(ctx, w, centre, n, rmin, rmax, rng, avoid=()):
    pix_sig = ctx['ap_noise'] / math.sqrt(math.pi * ctx['rap'] ** 2)
    k = max(int(math.ceil(1.5 * ctx['fwhm_pix'])) + 1, 5)
    out, tries = [], 0
    while len(out) < n:
        tries += 1
        if tries > 50 * n:
            raise RuntimeError(f'only {len(out)} of {n} blank positions found')
        ang, rad = rng.uniform(0, 2 * math.pi), math.sqrt(rng.uniform(rmin ** 2, rmax ** 2))
        pos = offset_pos(centre, rad * math.cos(ang) * 1000, rad * math.sin(ang) * 1000)
        if any(sep_arcsec(pos, a) < 0.6 for a in avoid):
            continue
        x, y = w.world_to_pixel_values(*pos); ix, iy = int(round(float(x))), int(round(float(y)))
        st = ctx['img'][max(0, iy - k):iy + k + 1, max(0, ix - k):ix + k + 1]
        if st.shape != (2 * k + 1, 2 * k + 1) or (st == 0).any() or np.abs(st).max() > 9 * pix_sig:
            continue
        out.append(pos)
    return out


def robust(v):
    return float(1.4826 * np.median(np.abs(v - np.median(v))))


def step_hst(label, names, cache, jwst_mu, ref23, cat):
    from scipy.ndimage import median_filter
    paths = [fetch_hst(n, cache) for n in names]
    stack = os.path.join(cache, f'{label}_stack_drz.fits')
    meta = stack_hst(paths, stack)
    visits = sorted({f"{n.split('_')[1]}-{n.split('_')[2]}" for n in names})
    filt = 'HST-F140W'  # mixed F125W/F140W/F160W stack: mean WFC3/IR FWHM
    sci, w, scale, mjd = am.cutout(stack, TARGET['ra'], TARGET['dec'], 70)  # same cutout as round 1 for the target
    srcs, ctx = am.measure(sci, w, scale, am.FWHM_ARCSEC[filt], TARGET['ra'], TARGET['dec'])
    fw = am.FWHM_ARCSEC[filt]
    sci_f, w_f, _, _ = am.cutout(stack, TARGET['ra'], TARGET['dec'], 2 * FRAME_RADIUS_ARCSEC + 20)  # wide, frame only
    _, ctx_f = am.measure(sci_f, w_f, scale, fw, TARGET['ra'], TARGET['dec'])
    dt_back = (mjd - ref23['mjd']) / 365.25
    pred = offset_pos((ref23['ra'], ref23['dec']), jwst_mu[0] * dt_back, jwst_mu[1] * dt_back)
    # catalogue frame and the start that uses no JWST information
    frame = catalogue_frame(ctx_f, cat, fw)
    om = frame['offset_cat_minus_hst_mas']
    ind_start = offset_pos((YD9['ra'], YD9['dec']), -om[0], -om[1])
    scans = {}
    for slab, st in (('jwst_only_prediction', pred), ('independent_start_catalogue_minus_frame_offset', ind_start),
                     ('ERS_YD9_catalogue', (YD9['ra'], YD9['dec'])), ('JADES_2023_position', (TARGET['ra'], TARGET['dec']))):
        scans[slab] = {}
        for r in (fw, 0.20, 0.25, 0.30, 0.35, 0.45, 0.60):
            t = am.measure_at(ctx, *st, search_arcsec=r)
            scans[slab][f'{r:.3f}'] = None if t is None else dict(
                snr=round(t['snr'], 2), offset_from_start_arcsec=round(t['offset_from_expected_arcsec'], 3),
                offset_from_prediction_arcsec=round(sep_arcsec((t['ra'], t['dec']), pred), 3))
    hit = am.measure_at(ctx, *pred, search_arcsec=fw)
    hit_ind = am.measure_at(ctx, *ind_start, search_arcsec=fw)
    out = dict(stack=meta, inputs=names, n_products=len(names), visits=visits, n_visits=len(visits), search_fwhm_arcsec=fw,
               predicted_from_jwst_only=pred, years_before_2023=round(-dt_back, 3), catalogue_frame=frame,
               independent_start=ind_start, independent_start_minus_prediction_arcsec=round(sep_arcsec(ind_start, pred), 3),
               identity_scans=scans)
    if hit is None:
        out.update(tie=dict(ok=False, error='no source within 1 FWHM of the JWST-only prediction'), false_association=None)
        return out
    hpos = (hit['ra'], hit['dec'])
    out['independent_start_hit'] = None if hit_ind is None else dict(
        ra=hit_ind['ra'], dec=hit_ind['dec'], snr=round(hit_ind['snr'], 2),
        sep_from_prediction_hit_arcsec=round(sep_arcsec((hit_ind['ra'], hit_ind['dec']), hpos), 3))
    same = hit_ind is not None and sep_arcsec((hit_ind['ra'], hit_ind['dec']), hpos) < 0.05
    out['independent_start_same_peak'] = same
    # ERS.YD9 catalogue offset against the measured frame offset, and its percentile among field sources
    yd = tan_mas((YD9['ra'], YD9['dec']), hpos)
    per = np.array(frame['per_source_mas']); dv = np.hypot(*(per - np.array(om)).T)
    out['yd9_catalogue_minus_hst_mas'] = [round(float(v), 1) for v in yd]
    out['yd9_minus_frame_offset_mas'] = [round(float(yd[0] - om[0]), 1), round(float(yd[1] - om[1]), 1)]
    out['yd9_residual_percentile_among_field'] = round(float((dv < math.hypot(yd[0] - om[0], yd[1] - om[1])).mean() * 100), 1)
    bz = [c for c in cat if c['id'] == 'ERSZ-2270244312']
    if bz:
        b = tan_mas((bz[0]['ra'], bz[0]['dec']), hpos)
        out['bouwens15_ersz_minus_hst_mas'] = [round(float(v), 1) for v in b]
    # one SNR, from local noise (20" box), for the identity text
    out['local_snr'], _ = forced_snr(stack, filt, *hpos)
    off = sep_arcsec(hpos, pred)
    fa = false_association(ctx, w, round(hit['snr'], 2), sorted({round(off + 0.005, 3), 0.10, round(fw, 3)}))
    fa['observed_offset_arcsec'] = round(off, 3)
    fa['p_at_observed_offset'] = fa['rate_within_radius'][f'{round(off + 0.005, 3):.3f}']
    fa['p_at_search_radius'] = fa['rate_within_radius'][f'{round(fw, 3):.3f}']
    fa['hits_at_search_radius'] = fa['hits_within_radius'][f'{round(fw, 3):.3f}']
    fa['poisson_upper95_at_search_radius'] = fa['poisson_upper95_within_radius'][f'{round(fw, 3):.3f}']
    out['false_association'] = fa
    # the tie, from the start fixed by the frozen rule
    start_used = pred if (same or hit_ind is None) else ind_start
    kw = dict(filt_b=JWST_REF[1], size_arcsec=120.0, start_b=(TARGET['ra'], TARGET['dec']))
    tie = run_pair(TARGET['ra'], TARGET['dec'], filt, stack, JWST_REF[0], start_a=start_used, **kw)
    if not same and hit_ind is not None:
        out['tie_from_jwst_prediction_superseded'] = run_pair(TARGET['ra'], TARGET['dec'], filt, stack, JWST_REF[0], start_a=pred, **kw)
        out['tie_from_jwst_prediction_superseded'].pop('matched_field_residuals_mas', None)
    out['tie_start'] = 'jwst_only_prediction (same peak as the independent start)' if same else (
        'independent_start' if hit_ind is not None else 'jwst_only_prediction (independent start found nothing)')
    field = None
    if tie.get('ok'):
        snr_lo, snr_hi = 4.0, 10.0
        res = [d for d in tie['matched_field_residuals_mas'] if snr_lo <= d[2] <= snr_hi]
        if res:
            ax = np.array([v / tie['dt_yr'] for d in res for v in d[:2]])
            field = dict(snr_range=[snr_lo, snr_hi], n_sources=len(res), sigma_axis_masyr=round(robust(ax), 2),
                         informative=len(res) >= 10, matching_cap_masyr=round(tie['match_tol_arcsec'] * 1000 / tie['dt_yr'], 1),
                         note='real faint field sources through the same tie; fewer than 10 is uninformative')
        tie.pop('matched_field_residuals_mas', None)
    out['tie'] = tie; out['field_source_precision'] = field
    if not tie.get('ok'):
        return out
    tpos = tuple(tie['target_A'])
    flux = hit['snr'] * ctx['ap_noise']
    rng = np.random.default_rng([am.RNG_BASE_SEED, 7, len(label)])
    # (a) fake-source precision at the target's flux, blank sky 3-25" from the target
    pos = blank_positions(ctx, w, tpos, N_HST_INJ, 3.0, 25.0, rng)
    rec, lost, _ = fake_recovery(ctx, pos, flux, fw, scale, tpos)
    sig_inj = [robust(rec[:, 0]), robust(rec[:, 1])]
    ec = tie['err_components_mas']
    emp = math.sqrt(max(sig_inj) ** 2 + ec['target_b'] ** 2 + 2 * ec['sys_floor_per_epoch'] ** 2 + ec['fit'] ** 2)
    out['hst_injection'] = dict(n_injected=len(pos), n_recovered=len(rec), n_lost=lost, flux_snr=round(hit['snr'], 2),
                                recovered_snr_median=round(float(np.median(rec[:, 2])), 2),
                                sigma_inj_mas=[round(v, 1) for v in sig_inj], bias_mas=[round(float(np.median(rec[:, 0])), 1), round(float(np.median(rec[:, 1])), 1)],
                                analytic_target_a_mas=ec['target_a'], ratio_empirical_to_analytic=round(max(sig_inj) / ec['target_a'], 2),
                                empirical_shift_err_mas=round(emp, 1), pipeline_shift_err_mas=tie['shift_err_mas'],
                                adopted_shift_err_mas=round(max(emp, tie['shift_err_mas']), 1),
                                adopted_err_axis_masyr=round(max(emp, tie['shift_err_mas']) / tie['dt_yr'], 2),
                                psf_model='Gaussian with the pipeline HST width (FWHM %.3f")' % fw)
    # (b) neighbour-galaxy bias: fakes on a ring around a galaxy, at the target's distance from it
    def ring_bias(g):
        gpos = (g['ra'], g['dec'])
        rt = sep_arcsec(tpos, gpos)
        others = [(s['ra'], s['dec']) for s in srcs if s is not g and sep_arcsec((s['ra'], s['dec']), gpos) < rt + 1.0]
        ring = []; tries = 0
        while len(ring) < N_RING_INJ and tries < 50 * N_RING_INJ:
            tries += 1
            a = rng.uniform(0, 2 * math.pi)
            p = offset_pos(gpos, rt * 1000 * math.cos(a), rt * 1000 * math.sin(a))
            if sep_arcsec(p, tpos) < 0.6 or any(sep_arcsec(p, o) < 0.4 for o in others):
                continue
            ring.append(p)
        rr, lost_r, idx = fake_recovery(ctx, ring, flux, fw, scale, tpos)
        if len(rr) < 20:
            raise RuntimeError(f'{label}: only {len(rr)} ring fakes recovered')
        # rotate each error into (toward galaxy, perpendicular), average, rotate back into the target's geometry
        u = np.array([tan_mas(gpos, ring[i]) / np.hypot(*tan_mas(gpos, ring[i])) for i in idx])
        para = (rr[:, 0] * u[:, 0] + rr[:, 1] * u[:, 1]); perp = (-rr[:, 0] * u[:, 1] + rr[:, 1] * u[:, 0])
        ut = tan_mas(gpos, tpos) / np.hypot(*tan_mas(gpos, tpos))
        bpar, bper = float(para.mean()), float(perp.mean())
        se_par, se_per = float(para.std(ddof=1) / math.sqrt(len(para))), float(perp.std(ddof=1) / math.sqrt(len(perp)))
        bE = bpar * ut[0] - bper * ut[1]; bN = bpar * ut[1] + bper * ut[0]
        seE = math.hypot(se_par * ut[0], se_per * ut[1]); seN = math.hypot(se_par * ut[1], se_per * ut[0])
        dEN = tan_mas(gpos, tpos)  # galaxy minus target, (E, N)
        tdir = math.atan2(*tan_mas(tpos, gpos)[::-1])
        ang = [abs((math.atan2(*tan_mas(q, gpos)[::-1]) - tdir + math.pi) % (2 * math.pi) - math.pi) * 180 / math.pi for q in ring]
        kept = set(idx); lost_ang = [a for i, a in enumerate(ang) if i not in kept]; kept_ang = [ang[i] for i in idx]
        near60 = [k for k, i in enumerate(idx) if ang[i] <= 60.0]
        return dict(galaxy=dict(ra=g['ra'], dec=g['dec'], snr=round(g['snr'], 1), sep_arcsec=round(rt, 3),
                                offset_from_target_EN_arcsec=[round(float(dEN[0]) / 1000, 2), round(float(dEN[1]) / 1000, 2)]),
                    n_injected=len(ring), n_recovered=len(rr), n_lost=lost_r,
                    bias_toward_galaxy_mas=round(bpar, 1), bias_toward_galaxy_se_mas=round(se_par, 1),
                    bias_at_target_mas=[round(bE, 1), round(bN, 1)], bias_at_target_se_mas=[round(seE, 1), round(seN, 1)],
                    significant=bool(abs(bE) > 2 * seE or abs(bN) > 2 * seN), excluded_within_arcsec_of_other_sources=0.4,
                    angle_from_target_direction_deg=dict(lost_median=round(float(np.median(lost_ang)), 0) if lost_ang else None,
                                                         recovered_median=round(float(np.median(kept_ang)), 0)),
                    within_60deg_of_target=dict(n=len(near60), bias_toward_galaxy_mas=round(float(para[near60].mean()), 1) if len(near60) > 1 else None,
                                                se_mas=round(float(para[near60].std(ddof=1) / math.sqrt(len(near60))), 1) if len(near60) > 1 else None),
                    detections='DAOStarFinder point-like detections (sharpness 0.2-1.0, roundness within 0.6); extended galaxies may be missed')
    near = [s for s in srcs if 1.0 <= sep_arcsec((s['ra'], s['dec']), tpos) <= 3.5]
    if near:
        g = max(near, key=lambda s: s['snr'])
        gb = ring_bias(g); signif = gb['significant']
        gb.update(applied=signif, rule='subtract when |bias| > 2 SE on either axis (frozen before the run)')
        out['galaxy_bias'] = gb
        if signif:
            bE, bN = gb['bias_at_target_mas']
            # HST position = true + bias, so the measured shift is short by the bias: add it back
            out['galaxy_bias']['corrected_mu'] = [round(tie['mu_E_masyr'] + bE / tie['dt_yr'], 2), round(tie['mu_N_masyr'] + bN / tie['dt_yr'], 2)]
    else:
        g = None
        out['galaxy_bias'] = dict(galaxy=None, note='no detection 1.0-3.5" from the target')
    # added after the round-2 review (reported only): the brightest detection within BRIGHT_GALAXY_ARCSEC, if not the one above
    wide = [s for s in srcs if 1.0 <= sep_arcsec((s['ra'], s['dec']), tpos) <= BRIGHT_GALAXY_ARCSEC]
    gw = max(wide, key=lambda s: s['snr']) if wide else None
    if gw is not None and gw is not g:
        out['bright_galaxy_bias'] = dict(ring_bias(gw), applied=False,
                                         note=f'added after the round-2 review: brightest detection 1.0-{BRIGHT_GALAXY_ARCSEC}" from the target; reported, never adopted')
    # (c) local-background sensitivity (reported, never adopted)
    size = int(round(1.5 / scale)) | 1
    lb = dict(ctx); lb['img'] = ctx['img'] - median_filter(ctx['img'], size=size)
    t_lb = am.measure_at(lb, *start_used, search_arcsec=fw)
    if t_lb is not None:
        d = tan_mas((t_lb['ra'], t_lb['dec']), tpos)
        out['local_background'] = dict(median_filter_px=size, shift_of_hst_position_mas=[round(float(v), 1) for v in d],
                                       delta_mu_masyr=[round(float(-v / tie['dt_yr']), 2) for v in d], snr=round(t_lb['snr'], 2),
                                       note='HST position moved by d changes the motion by -d / baseline; sensitivity only')
    else:
        out['local_background'] = dict(median_filter_px=size, note='target not recovered after local-background subtraction')
    return out


def aperture_sum(ctx, w, ra, dec, img=None):
    x, y = w.world_to_pixel_values(ra, dec)
    ix, iy = int(round(float(x))), int(round(float(y)))
    r, disk = ctx['rap'], ctx['disk']
    sl = (slice(iy - int(r) - 1, iy + int(r) + 2), slice(ix - int(r) - 1, ix + int(r) + 2))
    return float((ctx['img'] if img is None else img)[sl][disk].sum())


def forced_snr(obs, filt, ra, dec, return_ctx=False):
    sci, w, scale, mjd = am.cutout(obs, ra, dec, 20)
    _, ctx = am.measure(sci, w, scale, am.FWHM_ARCSEC[filt], TARGET['ra'], TARGET['dec'])
    snr = round(aperture_sum(ctx, w, ra, dec) / ctx['ap_noise'], 2)
    return (snr, round(mjd, 3), ctx, w, scale) if return_ctx else (snr, round(mjd, 3))


def static_trials(images, flux_by_obs, pos_err_mas, thr, n, seed, search_mult=3.0):
    """Fake static sources with the dwarf's own flux in each JWST image. Each trial draws ONE position error (the static
    source would sit at the same wrong place in every image) and a blank position per image. Returns, per trial, the
    forced SNR at the predicted position (frozen rule) and the peak SNR found within search_mult x pos_err (added later)."""
    rng = np.random.default_rng(seed)
    ctxs = []
    for obs, f in images:
        sci, w, scale, mjd = am.cutout(obs, TARGET['ra'], TARGET['dec'], 20)
        _, ctx = am.measure(sci, w, scale, am.FWHM_ARCSEC[f], TARGET['ra'], TARGET['dec'])
        pos = blank_positions(ctx, w, (TARGET['ra'], TARGET['dec']), n, 1.5, 8.0, rng, avoid=[(TARGET['ra'], TARGET['dec'])])
        ctxs.append((obs, f, ctx, w, scale, pos))
    r_s = search_mult * pos_err_mas / 1000
    forced = np.zeros((n, len(images))); peak = np.zeros((n, len(images)))
    for i in range(n):
        dE, dN = rng.normal(0, pos_err_mas), rng.normal(0, pos_err_mas)
        for j, (obs, f, ctx, w, scale, pos) in enumerate(ctxs):
            img = ctx['img'].copy()
            x, y = (float(v) for v in w.world_to_pixel_values(*pos[i]))
            add_fake(img, x, y, am.FWHM_ARCSEC[f] / scale / 2.355, flux_by_obs[obs], ctx['rap'])
            q = offset_pos(pos[i], -dE, -dN)  # where we would look: true position minus the position error
            forced[i, j] = aperture_sum(ctx, w, *q, img=img) / ctx['ap_noise']
            c = dict(ctx); c['img'] = img
            t = am.measure_at(c, *q, search_arcsec=r_s)
            peak[i, j] = 0.0 if t is None else t['snr']
    return forced, peak, r_s


def step_absence(hst_blocks):
    """JWST images must be empty where HST saw the source (positions moved into the JWST frame with the
    measured frame offset), and at the ERS.YD9 catalogue position."""
    places = {'ERS_YD9_catalogue': (YD9['ra'], YD9['dec']), 'JADES_2023_position': (TARGET['ra'], TARGET['dec'])}
    for lab, blk in hst_blocks.items():
        t = blk['tie']
        if t.get('ok'):
            places[f'{lab}_measured_in_JWST_frame'] = offset_pos(tuple(t['target_A']), *t['frame_offset_at_target_mas'])
    out = []
    images = ((JWST_PAIR[1], JWST_PAIR[0]), (JWST_PAIR[2], JWST_PAIR[0]), JWST_REF)
    for obs, f in images:
        row = dict(obs=obs, filt=f)
        for lab, pos in places.items():
            row[f'forced_snr_{lab}'], row['mjd'] = forced_snr(obs, f, *pos)
        out.append(row)
    seps = {lab: round(sep_arcsec(pos, (TARGET['ra'], TARGET['dec'])), 3) for lab, pos in places.items()}
    absent_keys = [f'forced_snr_{lab}' for lab in places if lab.endswith('_measured_in_JWST_frame')]
    thr = max(abs(r[k]) for r in out for k in absent_keys)
    flux, expected = {}, {}
    for obs, f in images:
        expected[obs], _, ctx_d, w_d, _ = forced_snr(obs, f, TARGET['ra'], TARGET['dec'], return_ctx=True)
        flux[obs] = aperture_sum(ctx_d, w_d, TARGET['ra'], TARGET['dec'])
    static = {}
    for k, (lab, blk) in enumerate(hst_blocks.items()):
        if not blk['tie'].get('ok'):
            continue
        pos_err = blk['tie']['shift_err_mas']  # this epoch's HST -> JWST position error, per axis
        thr_e = thr  # frozen rule: the largest observed absence SNR over all HST positions and images
        forced, peak, r_s = static_trials(images, flux, pos_err, thr_e, N_ABSENCE_INJ, 20261215 + k)
        # observed: the strongest peak within the same search radius around this epoch's position, in each image
        obs_peak = []
        for obs, f in images:
            sci, w, scale, mjd = am.cutout(obs, TARGET['ra'], TARGET['dec'], 20)
            _, ctx = am.measure(sci, w, scale, am.FWHM_ARCSEC[f], TARGET['ra'], TARGET['dec'])
            t = am.measure_at(ctx, *places[f'{lab}_measured_in_JWST_frame'], search_arcsec=r_s)
            obs_peak.append(0.0 if t is None else round(t['snr'], 2))
        thr_p = max(obs_peak)
        jf = int((forced <= thr_e).all(axis=1).sum()); jp_ = int((peak <= thr_p).all(axis=1).sum()); n = forced.shape[0]
        sw = [j for j, (o, f) in enumerate(images) if f == JWST_REF[1]]  # the short-wave image alone
        sw_only = dict(filter=JWST_REF[1], frozen_forced_rate=round(float((forced[:, sw] <= thr_e).all(axis=1).mean()), 4),
                       peak_search_rate=round(float((peak[:, sw] <= thr_p).all(axis=1).mean()), 4),
                       note='an impostor need not share the T dwarf\'s very red colour, so the F444W images may not apply to it')
        static[lab] = dict(pos_err_mas=pos_err, n_trials=n, expected_snr_static={o: expected[o] for o, _ in images},
                           frozen_forced=dict(threshold=thr_e, per_image_rate=[round(float((forced[:, j] <= thr_e).mean()), 4) for j in range(len(images))],
                                              joint_n=jf, joint_rate=round(jf / n, 4) if jf else None, joint_rate_upper=None if jf else round(1 / (n + 1), 4)),
                           added_peak_search=dict(radius_arcsec=round(r_s, 3), observed_peak_snr=obs_peak, threshold=thr_p,
                                                  fake_peak_snr_median=[round(float(np.median(peak[:, j])), 1) for j in range(len(images))],
                                                  per_image_rate=[round(float((peak[:, j] <= thr_p).mean()), 4) for j in range(len(images))],
                                                  search_multiple_of_pos_err=3.0,
                                                  joint_n=jp_, joint_rate=round(jp_ / n, 4) if jp_ else None, joint_rate_upper=None if jp_ else round(1 / (n + 1), 4),
                                                  note='added after the frozen forced-aperture test proved weak for the 0.05" F150W PSF; see AMENDMENTS.md'),
                           short_wave_only=sw_only)
    return dict(positions=places, separation_from_JADES_arcsec=seps, images=out, largest_absence_snr=thr,
                static_source_test=static,
                note='a static source at the HST position would have the dwarf\'s own flux in each JWST image; the false-absence '
                     'rate is how often such a source would still read at or below the largest observed absence SNR')


# ---------------------------------------------------------------- 5. controls
def step_controls(bd_positions):
    rows = []
    for name, (pe, pn, se, sn) in PUBLISHED_PM.items():
        pos = bd_positions.get(name)
        if pos is None:
            rows.append(dict(name=name, ok=False, error='no position')); continue
        eps = [dict(obs_id=d['obs_id'], filt=d['filters'], mjd=d['t_min'], texp=d['t_exptime'], rights=d['dataRights'])
               for d in jwst_epochs(*pos) if d['filters'] in LW]
        pairs = same_filter_pairs(eps)
        pairs.sort(key=lambda p: -abs(next(e['mjd'] for e in eps if e['obs_id'] == p[2]) - next(e['mjd'] for e in eps if e['obs_id'] == p[1])))
        for f, a, b in pairs[:2]:
            r = run_pair(pos[0], pos[1], f, a, b)
            if r['ok']:
                e = r['err_axis_masyr']
                r['z_E'] = round((r['mu_E_masyr'] - pe) / math.hypot(e, se), 2)
                r['z_N'] = round((r['mu_N_masyr'] - pn) / math.hypot(e, sn), 2)
            r.pop('matched_field_residuals_mas', None)
            rows.append(dict(name=name, published=(pe, pn), **r))
    fixed = []
    for name, (ra, dec, src) in FIXED_CONTROLS.items():
        eps = [dict(obs_id=d['obs_id'], filt=d['filters'], mjd=d['t_min'], texp=d['t_exptime'], rights=d['dataRights'])
               for d in jwst_epochs(ra, dec) if d['filters'] in LW]
        for f, a, b in same_filter_pairs(eps)[:3]:
            r = run_pair(ra, dec, f, a, b); r.pop('matched_field_residuals_mas', None)
            fixed.append(dict(name=name, source=src, **r))
    ok = [r for r in rows if r.get('ok')]
    zs = [abs(z) for r in ok for z in (r['z_E'], r['z_N'])]
    fixed_ok = [r for r in fixed if r.get('ok')]
    from scipy.stats import chi2 as chi2d
    def why(e):
        e = e or ''
        return ('reference sources' if 'reference sources' in e else 'target SNR or centroid' if 'not measured' in e or 'SNR' in e
                else 'coverage or edge' if 'edge' in e or 'outside' in e or 'mostly empty' in e or 'blank apertures' in e else 'other')
    fail_reasons, fixed_fail_reasons = {}, {}
    for r in rows:
        if not r.get('ok'):
            k = why(r.get('error')); fail_reasons[k] = fail_reasons.get(k, 0) + 1
    for r in fixed:
        if not r.get('ok'):
            k = why(r.get('error')); fixed_fail_reasons[k] = fixed_fail_reasons.get(k, 0) + 1
    fx = None
    if fixed_ok:
        c2 = float(sum((r['mu_E_masyr'] / r['err_axis_masyr']) ** 2 + (r['mu_N_masyr'] / r['err_axis_masyr']) ** 2 for r in fixed_ok))
        shared_b = len({r['obs_b'] for r in fixed_ok}) < len(fixed_ok); shared_a = len({r['obs_a'] for r in fixed_ok}) < len(fixed_ok)
        fx = dict(chi2=round(c2, 2), dof=2 * len(fixed_ok), p=round(float(chi2d.sf(c2, 2 * len(fixed_ok))), 4),
                  pairs_share_an_epoch=bool(shared_a or shared_b),
                  note='chi2 of the stationary control against zero motion; pairs that share an epoch are correlated, so this p is approximate')
    return dict(published=rows, n_attempted=len(rows), n_compared=len(ok), n_failed=len(rows) - len(ok), failure_reasons=fail_reasons, fixed_failure_reasons=fixed_fail_reasons,
                fixed_chi2=fx, published_motions_note='arXiv:2611.08346 motions come from JWST epochs that overlap the ones used here, so agreement is partly shared data',
                fixed_attempted=len(fixed), fixed_ok=len(fixed_ok),
                max_fixed_mu_tot=round(max(r['mu_tot_masyr'] for r in fixed_ok), 2) if fixed_ok else None,
                max_abs_z=round(max(zs), 2) if zs else None,
                frac_abs_z_lt_2=round(sum(z < 2 for z in zs) / len(zs), 3) if zs else None, fixed=fixed,
                max_fixed_signif=round(max(r['mu_tot_signif'] for r in fixed if r.get('ok')), 2) if any(r.get('ok') for r in fixed) else None)


def step_hst_controls(bd_positions, cache):
    """Published brown dwarfs through the same HST-stack -> JWST F150W tie as the target. Same product rule; the
    search is 0.35" around the JWST position in both epochs, with no motion prior; SNR >= 10 in HST to count."""
    rows = []
    for name in HST_CONTROLS:
        pos = bd_positions.get(name); pe, pn, se, sn = PUBLISHED_PM[name]
        if pos is None:
            rows.append(dict(name=name, ok=False, error='no position')); continue
        chosen, _ = select_hst_products(mast_query(pos[0], pos[1], 'HST', 'WFC3/IR'))
        j = [d for d in jwst_epochs(*pos) if d['filters'] == 'F150W' and d['dataRights'] == 'PUBLIC']
        if not j:
            rows.append(dict(name=name, ok=False, error='no public JWST F150W L3 image')); continue
        jref = max(j, key=lambda d: d['t_min'])['obs_id']
        for lab, names in chosen.items():
            if not names:
                rows.append(dict(name=name, window=lab, ok=False, error='no HST products in this window')); continue
            stack = os.path.join(cache, f'ctl_{name}_{lab}_stack_drz.fits')
            meta = stack_hst([fetch_hst(n, cache) for n in names], stack)
            try:
                snr_h, _ = forced_snr(stack, 'HST-F140W', *pos)
            except Exception as e:
                rows.append(dict(name=name, window=lab, ok=False, error=f'{type(e).__name__}: {e}'[:160])); continue
            r = run_pair(pos[0], pos[1], 'HST-F140W', stack, jref, filt_b='F150W', size_arcsec=120.0,
                         start_a=pos, start_b=pos, search_arcsec=0.35)
            r.pop('matched_field_residuals_mas', None)
            row = dict(name=name, window=lab, published=(pe, pn), jwst_ref=jref, n_products=len(names), stack_mjd=meta['mjd_weighted'],
                       hst_forced_snr_at_jwst_position=snr_h, **r)
            if r.get('ok'):
                row['counts'] = bool(min(r['snr_a'], r['snr_b']) >= 10)
                e = r['err_axis_masyr']
                row['z_E'] = round((r['mu_E_masyr'] - pe) / math.hypot(e, se), 2)
                row['z_N'] = round((r['mu_N_masyr'] - pn) / math.hypot(e, sn), 2)
            rows.append(row)
    ok = [r for r in rows if r.get('ok') and r.get('counts')]
    tried = [r for r in rows if r.get('n_products')]
    return dict(rows=rows, n_with_hst_stack=len(tried), n_detected=sum(1 for r in tried if r.get('ok')), n_counted=len(ok),
                frozen_controls=HST_CONTROLS_FROZEN, max_abs_z=round(max(abs(z) for r in ok for z in (r['z_E'], r['z_N'])), 2) if ok else None)


# ---------------------------------------------------------------- 6. injection null
def injection_null(ra_t, dec_t, filt, oa, ob, filt_b, n, seed, start_a=None, size=80.0, r_inj=25.0, search=None):
    """search: target search radius used for the real measurement; the fakes use the same radius."""
    rng = np.random.default_rng(seed)
    big_size = size + 60.0
    real = am.proper_motion(ra_t, dec_t, oa, ob, filt, filt_b=filt_b, size_arcsec=size, start_a=start_a,
                            start_b=(ra_t, dec_t) if start_a else None, search_arcsec=search)
    orig = am.cutout
    big = {o: orig(o, ra_t, dec_t, big_size) for o in (oa, ob)}
    fw = {oa: am.FWHM_ARCSEC[filt], ob: am.FWHM_ARCSEC[filt_b or filt]}
    flux, ctxs = {}, {}
    for o in (oa, ob):
        sci, w, scale, mjd = big[o]
        _, ctxs[o] = am.measure(sci, w, scale, fw[o], ra_t, dec_t)
        t = am.measure_at(ctxs[o], *(start_a if (start_a and o == oa) else (ra_t, dec_t)), search_arcsec=search)
        if t is None:
            raise RuntimeError(f'target not measured in {o} for flux scaling')
        flux[o] = t['snr'] * ctxs[o]['ap_noise']

    def inj_sigma(o):
        sci, w, scale, mjd = big[o]
        return max(fw[o] / scale / 2.355, 0.85 if scale > am.COARSE_SCALE_ARCSEC else 0.0)

    def inject(o, ra, dec):
        sci, w, scale, mjd = big[o]
        img = sci.copy()
        x, y = w.world_to_pixel_values(ra, dec); x, y = float(x), float(y)
        sp = inj_sigma(o)
        r = int(math.ceil(5 * sp)); ix, iy = int(round(x)), int(round(y))
        yy, xx = np.mgrid[iy - r:iy + r + 1, ix - r:ix + r + 1]
        g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * sp ** 2))
        ap = (xx - x) ** 2 + (yy - y) ** 2 <= ctxs[o]['rap'] ** 2
        g *= flux[o] / g[ap].sum()
        img[iy - r:iy + r + 1, ix - r:ix + r + 1] += g
        return img

    res, tries = [], 0
    while len(res) < n and tries < 4 * n:
        tries += 1
        ang, rad = rng.uniform(0, 2 * math.pi), r_inj * math.sqrt(rng.uniform(0.04, 1))
        ra = ra_t + rad * math.cos(ang) / 3600 / math.cos(math.radians(dec_t)); dec = dec_t + rad * math.sin(ang) / 3600
        blank = True
        for o in (oa, ob):
            sci, w, scale, mjd = big[o]
            x, y = w.world_to_pixel_values(ra, dec); ix, iy = int(round(float(x))), int(round(float(y)))
            c = ctxs[o]
            # window covers both the blank-sky test and the full injected profile (5 sigma)
            k = max(int(math.ceil(1.5 * c['fwhm_pix'])) + 1, int(math.ceil(5 * inj_sigma(o))))
            st = c['img'][max(0, iy - k):iy + k + 1, max(0, ix - k):ix + k + 1]
            pix_sig = c['ap_noise'] / math.sqrt(math.pi * c['rap'] ** 2)
            # reject mosaic edges, chip gaps (zero / masked pixels) and positions near sources
            if st.shape != (2 * k + 1, 2 * k + 1) or (st == 0).any() or np.abs(st).max() > 9 * pix_sig:
                blank = False
        if not blank:
            continue
        imgs = {o: inject(o, ra, dec) for o in (oa, ob)}

        def fake_cutout(o, ra_c, dec_c, sz, _imgs=imgs):
            sci, w, scale, mjd = big[o]
            x, y = w.world_to_pixel_values(ra_c, dec_c); half = int(sz / scale / 2)
            x0, y0 = max(0, int(x) - half), max(0, int(y) - half)
            x1, y1 = min(sci.shape[1], int(x) + half), min(sci.shape[0], int(y) + half)
            return _imgs[o][y0:y1, x0:x1], w[y0:y1, x0:x1], scale, mjd
        am.cutout = fake_cutout
        try:
            r = am.proper_motion(ra, dec, oa, ob, filt, filt_b=filt_b, size_arcsec=size, search_arcsec=search)
            res.append(dict(mu_E=r['mu_E_masyr'], mu_N=r['mu_N_masyr'], mu_tot=r['mu_tot_masyr'], snr_a=r['snr_a'], snr_b=r['snr_b']))
        except Exception as e:
            res.append(dict(fail=str(e)[:80]))
        finally:
            am.cutout = orig
    ok = [r for r in res if 'mu_tot' in r]
    mt = np.array([r['mu_tot'] for r in ok])
    mE = np.array([r['mu_E'] for r in ok]); mN = np.array([r['mu_N'] for r in ok])
    obs = real['mu_tot_masyr']
    reach = (search or am.FWHM_ARCSEC[filt_b or filt]) * 1000 / real['dt_yr']
    return dict(max_reachable_mu_masyr=round(reach, 1), can_fail=bool(reach > obs), pair=[oa, ob], filt=filt, filt_b=filt_b or filt, search_arcsec=search or 'default 1 FWHM', real_mu_tot=obs, real_snr=(real['snr_a'], real['snr_b']),
                n_injected=len(res), n_recovered=len(ok),
                inj_snr_median=(float(np.median([r['snr_a'] for r in ok])), float(np.median([r['snr_b'] for r in ok]))) if ok else None,
                null_sigma_axis_masyr=round(float(1.4826 * np.median(np.abs(np.concatenate([mE - np.median(mE), mN - np.median(mN)])))), 2) if ok else None,
                null_mu_tot_p99=round(float(np.percentile(mt, 99)), 2) if ok else None,
                null_mu_tot_max=round(float(mt.max()), 2) if ok else None,
                n_ge_observed=int((mt >= obs).sum()) if ok else None,
                p_value_upper_bound=round(1.0 / (len(ok) + 1), 4) if ok and (mt >= obs).sum() == 0 else (round(float((mt >= obs).mean()), 4) if ok else None))


def step_injection(n):
    f, a, b = JWST_PAIR
    return dict(jwst_pair=injection_null(TARGET['ra'], TARGET['dec'], f, a, b, None, n, 20261216))


# ---------------------------------------------------------------- 7. kinematics
def step_kinematics(mu_e, mu_n, err_axis):
    import astropy.units as u
    from astropy.coordinates import SkyCoord, Galactocentric, ICRS, galactocentric_frame_defaults
    galactocentric_frame_defaults.set('v4.0')
    gc = Galactocentric()
    vsun = np.array([gc.galcen_v_sun.x.to_value(u.km / u.s), gc.galcen_v_sun.y.to_value(u.km / u.s), gc.galcen_v_sun.z.to_value(u.km / u.s)])
    v_lsr = vsun - np.array(SOLAR_PECULIAR)
    vc = float(np.hypot(*v_lsr[:2]))
    gal = SkyCoord(ra=TARGET['ra'] * u.deg, dec=TARGET['dec'] * u.deg).galactic
    out = dict(mu_used=(mu_e, mu_n), err_axis_used=err_axis, l_deg=round(gal.l.deg, 2), b_deg=round(gal.b.deg, 2),
               astropy_galactocentric='v4.0', solar_peculiar_kms=SOLAR_PECULIAR, v_circ_kms=round(vc, 1),
               populations_Bensby2014_tableA1=POPULATIONS, models={})

    def pm_of(x, y, z, v):
        o = SkyCoord(x=x * u.kpc, y=y * u.kpc, z=z * u.kpc, v_x=v[0] * u.km / u.s, v_y=v[1] * u.km / u.s,
                     v_z=v[2] * u.km / u.s, frame=gc).transform_to(ICRS())
        return np.array([o.pm_ra_cosdec.to_value(u.mas / u.yr), o.pm_dec.to_value(u.mas / u.yr)])
    stress = dict(POPULATIONS)
    sU0, sV0, sW0, va0 = POPULATIONS['thick_disk']
    stress = {'thick_disk_stress': (sU0 * STRESS_THICK[0], sV0 * STRESS_THICK[0], sW0 * STRESS_THICK[0], va0 * STRESS_THICK[1])}
    out['stress_thick_disk'] = dict(ellipsoid=stress['thick_disk_stress'], rule=f'Bensby thick disk with dispersions x {STRESS_THICK[0]} and asymmetric drift x {STRESS_THICK[1]}; a stress test, not a published ellipsoid')

    def at_distance(d, pops):
        p = SkyCoord(ra=TARGET['ra'] * u.deg, dec=TARGET['dec'] * u.deg, distance=d * u.pc).transform_to(gc)
        x, y, z = p.x.to_value(u.kpc), p.y.to_value(u.kpc), p.z.to_value(u.kpc)
        R = math.hypot(x, y); rhat = np.array([x / R, y / R, 0.0]); zhat = np.array([0, 0, 1.0])
        rot = math.atan2(y, x) - math.atan2(0.0, -gc.galcen_distance.to_value(u.kpc))
        phat = np.array([v_lsr[0] * math.cos(rot) - v_lsr[1] * math.sin(rot), v_lsr[0] * math.sin(rot) + v_lsr[1] * math.cos(rot), 0.0]) / vc
        B = np.column_stack([rhat, phat, zhat])
        row = dict(z_kpc=round(z, 3))
        if True:
            for pop, (sU, sV, sW, vasym) in pops.items():
                vmean = (vc + vasym) * phat
                mu0 = pm_of(x, y, z, vmean)
                J = np.column_stack([pm_of(x, y, z, vmean + e) - mu0 for e in np.eye(3)])  # mas/yr per km/s
                Sig = B @ np.diag([sU ** 2, sV ** 2, sW ** 2]) @ B.T
                C = J @ Sig @ J.T + np.eye(2) * err_axis ** 2
                dlt = np.array([mu_e, mu_n]) - mu0
                D2 = float(dlt @ np.linalg.solve(C, dlt))
                row[pop] = dict(mu_E=round(float(mu0[0]), 1), mu_N=round(float(mu0[1]), 1),
                                resid_vtan_kms=round(4.74 * d / 1000 * float(np.hypot(*dlt))),
                                mahalanobis=round(math.sqrt(D2), 2), p_value=float(f'{math.exp(-D2 / 2):.3g}'))
        return row
    allpops = {**POPULATIONS, **stress}
    for model, (teff, mh, d0, dm, dp, chi2) in SED_FITS.items():
        res = dict(teff_K=teff, m_h=mh, distance_pc=d0, distance_err_pc=(dm, dp), chi2_red=chi2,
                   vtan_helio_kms=round(4.74 * d0 / 1000 * math.hypot(mu_e, mu_n)),
                   vtan_helio_range_kms=[round(4.74 * dd / 1000 * math.hypot(mu_e, mu_n)) for dd in (d0 - dm, d0 + dp)], by_distance={})
        for dlab, d in (('d_minus', d0 - dm), ('d', d0), ('d_plus', d0 + dp)):
            res['by_distance'][dlab] = dict(distance_pc=d, **at_distance(d, allpops))
        out['models'][model] = res
    # distance scan; threshold = smallest distance beyond which p stays below 3 sigma (0.0027) for every larger distance
    grid = list(range(300, 2001, 25))
    scan = [dict(distance_pc=d, **{k: v['p_value'] for k, v in at_distance(d, allpops).items() if k != 'z_kpc'}) for d in grid]
    def threshold(pop):
        bad = [r['distance_pc'] for r in scan if r[pop] >= 0.0027]
        return None if bad and bad[-1] == grid[-1] else (grid[0] if not bad else grid[grid.index(bad[-1]) + 1])
    out['distance_scan'] = dict(p_3sigma=0.0027, grid_pc=[grid[0], grid[-1], 25], rows=scan,
                                excluded_beyond_pc={k: threshold(k) for k in ('thin_disk', 'thick_disk', 'thick_disk_stress')},
                                halo_consistent_pc=[r['distance_pc'] for r in scan if r['halo'] >= 0.0027][:1] + [r['distance_pc'] for r in scan if r['halo'] >= 0.0027][-1:],
                                sed_distance_errors='statistical only (arXiv:2510.00111 Table 7); the three model fits disagree')
    return out


# ---------------------------------------------------------------- 8. gate 0
def http_get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {'User-Agent': 'skydex-reproduce/1.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status, r.read().decode('utf-8', 'replace')


SIMBAD_RETRY_WAITS_S = (15, 45)  # waits before each SIMBAD retry, per mirror
ARXIV_RETRY_WAITS_S = (15, 45, 120)  # waits before each retry on HTTP 429 / 5xx; after the last, the run stops


def http_get_retry(url, waits_s=ARXIV_RETRY_WAITS_S):
    import urllib.error
    for attempt in range(len(waits_s) + 1):
        try:
            return http_get(url)
        except urllib.error.HTTPError as e:
            if (e.code == 429 or e.code >= 500) and attempt < len(waits_s):
                log(f'  HTTP {e.code} from {urllib.parse.urlsplit(url).netloc}; retry in {waits_s[attempt]} s')
                time.sleep(waits_s[attempt]); continue
            raise RuntimeError(f'{url}: HTTP {e.code} after {attempt + 1} attempts') from e


def step_gate0():
    out = dict(date_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), arxiv={}, simbad=None, skydex={})
    out['arxiv_note'] = ('the arXiv API searches titles, abstracts, comments and author lists only, not table contents; '
                         'the known-object control below is a name that appears in titles/abstracts')
    for q in ('all:"GS-BD-23"', 'all:"ERS.YD9"', 'all:"BD-23" AND all:JADES', 'all:153326 AND all:JADES', 'all:"JADES-GS-z14-0"'):
        url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode(dict(search_query=q, max_results=20))
        _, t = http_get_retry(url); out['arxiv'][q] = t.count('<entry>')  # a failed prior-report check stops the run
        time.sleep(3)
    adql = ("SELECT main_id, otype, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',%f,%f))*3600 AS sep FROM basic "
            "WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%f,%f,5.0/3600))=1" % (TARGET['ra'], TARGET['dec'], TARGET['ra'], TARGET['dec']))
    body = urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=adql)).encode()
    errors = {}
    for base in ('https://simbad.cds.unistra.fr/simbad/sim-tap/sync', 'https://simbad.harvard.edu/simbad/sim-tap/sync'):
        for wait_s in (0,) + SIMBAD_RETRY_WAITS_S:
            time.sleep(wait_s)
            try:
                st, t = http_get(base, data=body)
                if st == 200 and t.startswith('main_id'):
                    out['simbad'] = dict(service=base, rows=[l for l in t.strip().splitlines()[1:]]); break
                errors.setdefault(base, []).append(f'HTTP {st}')
            except Exception as e:
                errors.setdefault(base, []).append(str(e)[:120])
        if out['simbad']:
            break
    if not out['simbad']:
        out['simbad'] = dict(service=None, error='all SIMBAD mirrors failed', errors=errors)
    elif errors:
        out['simbad']['failed_attempts'] = errors
    # Skydex: authenticated code search when a token is in the environment; otherwise scan the finding
    # front matter on main (ids, names, coordinates) through the unauthenticated tree + raw endpoints.
    tok = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
    hdr = {'User-Agent': 'skydex-reproduce/1.0', 'Accept': 'application/vnd.github+json'}
    if tok:
        hdr['Authorization'] = f'Bearer {tok}'
        for q in ('GS-BD-23', 'ERS.YD9', '53.1128'):
            url = 'https://api.github.com/search/code?' + urllib.parse.urlencode(dict(q=f'{q} repo:macrogrants/skydex'))
            try:
                _, t = http_get(url, headers=hdr); js = json.loads(t)
                out['skydex'][q] = dict(total_count=js.get('total_count'), paths=[it['path'] for it in js.get('items', [])][:20])
            except Exception as e:
                out['skydex'][q] = f'ERROR {str(e)[:80]}'
    else:
        try:
            _, t = http_get('https://api.github.com/repos/macrogrants/skydex/git/trees/main?recursive=1', headers=hdr)
            tree = json.loads(t)
            if tree.get('truncated'):
                raise RuntimeError('tree listing truncated')
            mds = [x['path'] for x in tree['tree'] if x['path'].startswith('findings/') and x['path'].endswith('.md') and x['path'].count('/') == 1]
            hits, near = [], []
            for pth in mds:
                _, md = http_get('https://raw.githubusercontent.com/macrogrants/skydex/main/' + pth)
                if any(k in md for k in ('GS-BD-23', 'ERS.YD9', '153326')):
                    hits.append(pth)
                import re
                ra = re.search(r'ra_deg:\s*([0-9.]+)', md); de = re.search(r'dec_deg:\s*(-?[0-9.]+)', md)
                if ra and de:
                    d = math.hypot((float(ra.group(1)) - TARGET['ra']) * math.cos(math.radians(TARGET['dec'])), float(de.group(1)) - TARGET['dec']) * 3600
                    if d < 10:
                        near.append((pth, round(d, 2)))
            out['skydex'] = dict(method='main branch: all findings/*.md front matter scanned (unauthenticated)', n_findings=len(mds),
                                 name_hits=hits, within_10arcsec=near, open_prs='not checked here (needs GitHub auth); check with gh pr list')
        except Exception as e:
            out['skydex'] = dict(error=str(e)[:160])
    return out


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', required=True, help='directory for downloaded HST drz files')
    ap.add_argument('--out', required=True)
    ap.add_argument('--n-inject', type=int, default=150)
    ap.add_argument('--skip-gate0', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    R = dict(finding=FINDING_ID, target=TARGET, ers_yd9=YD9, sed_fits_arXiv2510_00111=SED_FITS,
             code_version=dict(astrometry=am.__doc__.strip().splitlines()[0], default_search='1 PSF FWHM' if am.SEARCH_ARCSEC is None else am.SEARCH_ARCSEC,
                               sys_cap_arcsec=am.SYS_CAP_ARCSEC, coarse_scale_arcsec=am.COARSE_SCALE_ARCSEC),
             run_started_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'))

    cache_abs = os.path.abspath(a.cache)

    def clean(o):
        if isinstance(o, float):
            return None if (math.isnan(o) or math.isinf(o)) else o
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if hasattr(o, 'item'):
            return clean(o.item())
        return o

    def save():
        txt = json.dumps(clean(R), indent=1, allow_nan=False, default=str)
        txt = txt.replace(cache_abs, '<cache>').replace(a.cache, '<cache>')  # no local paths in published output
        import re as _re
        if os.path.expanduser('~') in txt or _re.search(r'-Users-|/Users/|/private/|scratchpad|claude-[0-9]', txt):
            raise RuntimeError('local path or internal name leaked into results.json')
        with open(a.out + '.partial', 'w') as fo:  # the previous complete results.json survives a crash
            fo.write(txt)
    log('1 epochs'); R['epochs'] = step_epochs(); save()
    log('2 jwst pairs'); R['jwst_pairs'] = step_jwst_pairs(R['epochs']); save()
    jp = R['jwst_pairs']
    if not jp['n_ok']:
        raise RuntimeError('no JWST-only pair measured: cannot predict HST positions')
    jmu = (jp['wmean_mu_E'], jp['wmean_mu_N'])
    jerr_single = min(r['err_axis_masyr'] for r in jp['pairs'] if r['ok'])
    R['jwst_reference_position'] = ref23 = jwst_reference_position(); save()
    base, cat = bouwens15(TARGET['ra'], TARGET['dec'])
    R['catalogue'] = dict(vizier=BOUWENS15, mirror=base, radius_arcsec=FRAME_RADIUS_ARCSEC, n_rows=len(cat))
    R['hst'] = {}
    for label, names in (('hst_2009', HST_2009), ('hst_2010_2012', HST_2011)):
        log(f'3 {label}'); R['hst'][label] = step_hst(label, names, a.cache, jmu, ref23, cat); save()
    log('4 absence'); R['absence'] = step_absence(R['hst']); save()
    bdpos = {**{k: v for k, v in CONTROL_POS.items() if v}, **bd_positions_from_paper()}
    log('5 controls'); R['controls'] = step_controls(bdpos); save()
    log('5b HST controls'); R['hst_controls'] = step_hst_controls(bdpos, a.cache); save()
    log('6 injection'); R['injection'] = step_injection(a.n_inject); save()
    h9 = R['hst']['hst_2009']; m = h9['tie']
    if not m.get('ok'):
        raise RuntimeError(f"HST 2009 tie failed: {m.get('error')}")
    # frozen rules (AMENDMENTS.md, round 2): error = max(pipeline, injection-based); bias subtracted only if > 2 SE
    err = h9['hst_injection']['adopted_err_axis_masyr']
    gb = h9.get('galaxy_bias', {})
    muE, muN = (gb['corrected_mu'] if gb.get('applied') else (m['mu_E_masyr'], m['mu_N_masyr']))
    comb = math.hypot(err, jerr_single)
    disp = math.hypot(muE, muN) * m['dt_yr']
    R['adopted_motion'] = dict(source='HST 2009 stack -> JWST 2023 F150W (independent of the 2022 JWST epoch)',
                               mu_E=round(muE, 2), mu_N=round(muN, 2), err_axis=err, err_axis_pipeline=m['err_axis_masyr'],
                               err_rule='max(pipeline, injection-based)', galaxy_bias_applied=bool(gb.get('applied')),
                               err_scale_source=m['err_scale_source'], mu_tot=round(math.hypot(muE, muN), 2), baseline_yr=m['dt_yr'],
                               tie_start=h9['tie_start'], agreement_can_fail=h9['tie_start'] != 'jwst_only_prediction (independent start found nothing)',
                               displacement_mas=round(disp, 1), displacement_signif=round(disp / (err * m['dt_yr']), 1),
                               jwst_only=dict(mu_E=round(jmu[0], 2), mu_N=round(jmu[1], 2), err_axis_single_pair=jerr_single,
                                              note='all JWST pairs share the first epoch, so they are one measurement'),
                               jwst_minus_hst_sigma=dict(E=round((jmu[0] - muE) / comb, 2), N=round((jmu[1] - muN) / comb, 2)))
    m2 = R['hst']['hst_2010_2012']['tie']
    if m2.get('ok'):
        e2 = R['hst']['hst_2010_2012']['hst_injection']['adopted_err_axis_masyr']
        R['adopted_motion']['hst_2010_2012_tie'] = dict(mu_E=m2['mu_E_masyr'], mu_N=m2['mu_N_masyr'], err_axis=e2, err_axis_pipeline=m2['err_axis_masyr'], baseline_yr=m2['dt_yr'])
    fa = [R['hst'][k]['false_association'] for k in R['hst'] if R['hst'][k]['false_association']]
    p_noise = float(np.prod([f['p_at_search_radius'] for f in fa])) if len(fa) == 2 else None
    p_noise_up = float(np.prod([f['poisson_upper95_at_search_radius'] for f in fa])) if len(fa) == 2 else None
    st = R['absence']['static_source_test']
    def rate(d):
        return d['joint_rate'] if d['joint_rate'] is not None else d['joint_rate_upper']
    # a static impostor needs two accidents: an unrelated source within 1 FWHM of the prediction (one static source
    # serves both stacks, so one stack's rate), AND a false absence in all three JWST images. Adopted epoch: 2009.
    fa09 = R['hst']['hst_2009']['false_association']
    p_absent = rate(st['hst_2009']['added_peak_search']); p_absent_frozen = rate(st['hst_2009']['frozen_forced'])
    p_static = fa09['p_at_search_radius'] * p_absent; p_static_frozen = fa09['p_at_search_radius'] * p_absent_frozen
    n_meas = SWEEP['n_measured']
    inj = R['injection']['jwst_pair']
    R['trials'] = dict(n_swept_targets=SWEEP['n_targets'], n_swept_measured=n_meas,
                       noise_peak=dict(p_per_stack=[f['p_at_search_radius'] for f in fa], hits_per_stack=[f['hits_at_search_radius'] for f in fa],
                                       n_positions=[f['n_positions'] for f in fa], p_combined=p_noise, p_combined_upper95=p_noise_up,
                                       expected_in_sweep=round(n_meas * p_noise, 4) if p_noise is not None else None,
                                       note='independent stacks under this alternative; read at the fixed 1-FWHM radius'),
                       static_source=dict(p_near_prediction=fa09['p_at_search_radius'], p_false_absence=p_absent, p_false_absence_frozen=p_absent_frozen,
                                          p_false_absence_upper95=poisson_upper95(st['hst_2009']['added_peak_search']['joint_n'], st['hst_2009']['n_trials']),
                                          p_combined_upper95=round(fa09['poisson_upper95_at_search_radius'] * poisson_upper95(st['hst_2009']['added_peak_search']['joint_n'], st['hst_2009']['n_trials']), 6),
                                          geometry_note='each trial draws one Gaussian position error and searches 3 sigma, so about exp(-4.5) = 0.011 of bright fakes are missed whatever the data',
                                          p_combined=round(p_static, 6), p_combined_frozen=round(p_static_frozen, 6), expected_in_sweep=round(n_meas * p_static, 4),
                                          note='killed by the JWST absence test; the HST stacks are not independent under this alternative'),
                       catalogue_coincidence=dict(
                           independent_start_minus_prediction_arcsec=h9['independent_start_minus_prediction_arcsec'],
                           surface_density_per_arcsec2=round(R['catalogue']['n_rows'] / (math.pi * FRAME_RADIUS_ARCSEC ** 2), 5),
                           p_within_fwhm=round(R['catalogue']['n_rows'] / (math.pi * FRAME_RADIUS_ARCSEC ** 2) * math.pi * h9['search_fwhm_arcsec'] ** 2, 5),
                           note='added after the frozen rules; chance that an unrelated Bouwens 2015 source lies within 1 FWHM of a given point; not used in the claim'),
                       jwst_null_max_masyr=inj['null_mu_tot_max'], observed_over_null_max=round(inj['real_mu_tot'] / inj['null_mu_tot_max'], 2))
    log('7 kinematics'); R['kinematics'] = step_kinematics(muE, muN, err); save()
    if not a.skip_gate0:
        log('8 gate0'); R['gate0'] = step_gate0()
    if CSWEEP['movers'] != ['ERSZ-2270244312']:  # [BIO2015] ERSZ-2270244312 is this target
        raise RuntimeError(f"contamination sweep movers {CSWEEP['movers']} are not this target alone")
    R['contamination_sweep'] = CSWEEP
    import importlib.metadata as md
    R['packages'] = {p: md.version(p) for p in ('numpy', 'scipy', 'astropy', 'photutils', 's3fs', 'requests')}
    R['python'] = sys.version.split()[0]
    R['run_finished_utc'] = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
    save(); os.replace(a.out + '.partial', a.out); log(f'wrote {a.out}')


def bd_positions_from_paper():
    """JADES brown-dwarf control positions not hard-coded above, from arXiv:2510.00111 Table 3/4 (HTML)."""
    import re, html as H
    st, t = http_get('https://arxiv.org/html/2510.00111')
    if st != 200:
        raise RuntimeError(f'arXiv HTML fetch failed: {st}')
    t = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', t)))
    out = {}
    for m in re.finditer(r'(JADES-G[SN]-BD-\d+) (\d+) (\d{2,3}\.\d{4,}) ([−-]?\d{1,2}\.\d{4,})', t):
        if m.group(1) in PUBLISHED_PM and m.group(1) not in out:
            out[m.group(1)] = (float(m.group(3)), float(m.group(4).replace('−', '-')))
    return out


if __name__ == '__main__':
    main()
