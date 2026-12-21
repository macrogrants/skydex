#!/usr/bin/env python3
"""Write findings/<id>.md from results.json and gate0_manual.json. Every number on the page comes from those
files, from the cited constants in reproduce.py, or from make_figures.py's FOV; nothing is typed by hand.

Usage: python3 -I build_md.py --results findings/code/<id>/results.json --out findings/<id>.md
"""
import argparse, json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from reproduce import TARGET, YD9, SED_FITS, JWST_REF, POPULATIONS, FINDING_ID, SOLAR_PECULIAR, BOUWENS15  # noqa: E402
from make_figures import FOV_ARCSEC  # noqa: E402

ID = FINDING_ID
CREDIT_PROGRAMS = ('JWST 1180', 'JWST 1286', 'JWST 1895', 'JWST 6541', 'HST 11359', 'HST 12061', 'HST 12062', 'HST 12177')


def f(x, nd=1):
    return f'{x:.{nd}f}'


def year(mjd):
    from astropy.time import Time
    return float(Time(mjd, format='mjd').decimalyear)


def date(mjd):
    from astropy.time import Time
    return Time(mjd, format='mjd').iso[:10]


def pfmt(p):
    return f'{p:.2g}'


def pct(x):
    return f'{100 * x:.2g}%'


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--results', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    R = json.load(open(a.results))
    G = json.load(open(os.path.join(HERE, 'gate0_manual.json')))
    m = R['adopted_motion']; K = R['kinematics']['models']; ab = R['absence']; jp = R['jwst_pairs']
    h09, h11 = R['hst']['hst_2009'], R['hst']['hst_2010_2012']
    t09, t11 = h09['tie'], h11['tie']
    inj = R['injection']['jwst_pair']; ctl = R['controls']; tr = R['trials']; g0 = R.get('gate0', {})
    cs = R['contamination_sweep']
    pis = R['epochs']['program_pis']
    yd9_year = re.search(r'(\d{4})MNRAS', YD9['source']).group(1)
    best = min(SED_FITS, key=lambda mm: SED_FITS[mm][5])
    vt_all = [v for x in SED_FITS for v in K[x]['vtan_helio_range_kms']]
    zs = [K[x]['by_distance'][dl]['z_kpc'] for x in SED_FITS for dl in ('d_minus', 'd', 'd_plus')]
    kb = K[best]['by_distance']['d']
    id09 = h09['identity_scans']['jwst_only_prediction'][f"{h09['search_fwhm_arcsec']:.3f}"]
    id11 = h11['identity_scans']['jwst_only_prediction'][f"{h11['search_fwhm_arcsec']:.3f}"]
    empty09 = all(v is None for v in h09['identity_scans']['JADES_2023_position'].values())
    empty11 = all(v is None for v in h11['identity_scans']['JADES_2023_position'].values())
    yd9_scan = h09['identity_scans']['ERS_YD9_catalogue']
    yd9_min_radius = min((float(r) for r, v in yd9_scan.items() if v is not None), default=None)
    y09, y11, y23 = year(t09['mjd_a']), year(t11['mjd_a']), year(t09['mjd_b'])
    absent_keys = [k for k in ab['images'][0] if k.startswith('forced_snr_') and 'measured_in_JWST_frame' in k]
    fs09 = h09['field_source_precision']; fs11 = h11['field_source_precision']
    credit = '; '.join(f"{p} (PI {pis[p]})" for p in CREDIT_PROGRAMS if p in pis).replace('OConnell', "O'Connell")
    tr_n, tr_s, tr_c = tr['noise_peak'], tr['static_source'], tr['catalogue_coincidence']
    fr = h09['catalogue_frame']; hi = h09['hst_injection']; hi11 = h11['hst_injection']; gb = h09['galaxy_bias']; lb = h09['local_background']
    st09 = ab['static_source_test']['hst_2009']; ps09 = st09['added_peak_search']
    ds = R['distance_scan'] if 'distance_scan' in R else R['kinematics']['distance_scan']
    exb = ds['excluded_beyond_pc']; hcons = ds['halo_consistent_pc']
    dmin = min(SED_FITS[x][2] - SED_FITS[x][3] for x in SED_FITS)
    hc = R['hst_controls']; fx = ctl['fixed_chi2']
    yd11_scan = h11['identity_scans']['ERS_YD9_catalogue']
    yd11_min = min((float(r) for r, v in yd11_scan.items() if v is not None), default=None)
    from collections import Counter
    def bucket(r):
        if r.startswith('grism'):
            return 'grism exposures'
        if r.startswith('not a HAP'):
            return 'older-pipeline products (not HAP single-visit)'
        if r.startswith('filter'):
            fl = r.split(' ')[1]
            return 'grism' if fl.startswith('G') else ('detection images' if fl == 'detection' else f'{fl} images')
        return 'outside the 2009-2012 windows'
    excl = Counter(bucket(e['reason']) for e in R['epochs']['hst_excluded'])
    PUB_NAMES = list(R['controls']['published_names']) if 'published_names' in R['controls'] else sorted({r['name'] for r in R['hst_controls']['rows']})
    def rate_txt(d):
        return f"{d['joint_n']} of {st09['n_trials']}" if d['joint_rate'] is not None else f"0 of {st09['n_trials']} (< {d['joint_rate_upper']})"
    s11 = f"{date(h11['stack']['mjd_start'])[:7]} to {date(h11['stack']['mjd_end'])[:7]}"
    st11 = ab['static_source_test']['hst_2010_2012']; sw09, sw11 = st09['short_wave_only'], st11['short_wave_only']
    span11_yr = (h11['stack']['mjd_end'] - h11['stack']['mjd_start']) / 365.25
    smear11_mas = m['mu_tot'] * span11_yr
    dens = [n / (k * math.pi * h09['search_fwhm_arcsec'] ** 2) * 3600 for n, k in zip(tr_n['hits_per_stack'], tr_n['n_positions'])]
    fr11 = h11['catalogue_frame']
    dfr = [(fr11['offset_cat_minus_hst_mas'][i] - fr['offset_cat_minus_hst_mas'][i]) / math.hypot(fr11['offset_err_mas'][i], fr['offset_err_mas'][i]) for i in (0, 1)]
    ps11 = st11['added_peak_search']
    imgs = [img['filt'] + ' ' + img['obs'].split('_')[0] for img in ab['images']]
    bgb = h09.get('bright_galaxy_bias')
    bgb11 = h11.get('bright_galaxy_bias')
    SUP = json.load(open(os.path.join(HERE, 'superseded_runs.json')))['round2_run_2026_12_15']
    sup11 = SUP['static_source_test']['hst_2010_2012']['frozen_forced']
    n_bd_stack = len({r['name'] for r in hc['rows'] if r.get('error') != 'no HST products in this window'})
    sim = g0.get('simbad') or {}
    sim_ok = 'rows' in sim
    sim_src = (sim.get('service') or '').split('//')[-1].split('/')[0]
    p_stat_up = pfmt(tr_s['p_combined_upper95'])
    gaps = ([] if sim_ok else ['SIMBAD']) + (['NED'] if G['skydex_checker_2026_12_20'].get('NED') == 'timed out' else []) + list(G.get('not_checked', {}))
    def en(g):
        e, n = g['galaxy']['offset_from_target_EN_arcsec']
        return f"{abs(e):.1f}\" {'E' if e > 0 else 'W'}, {abs(n):.1f}\" {'N' if n > 0 else 'S'}"
    d_lo = min(SED_FITS[x][2] - SED_FITS[x][3] for x in SED_FITS); d_hi = max(SED_FITS[x][2] + SED_FITS[x][4] for x in SED_FITS)
    z14_scale = math.sqrt(fx['chi2'] / fx['dof'])
    later_hst = sorted({(e['filt'], e['year']) for e in R['epochs']['hst_excluded'] if e['year'] > 2013 and e['filt'].startswith('F') and e['filt'] not in ('F098M', 'F105W')})
    pts = [[round(y09, 3), round(-t09['shift_E_mas'] / 1000, 3), round(t09['shift_err_mas'] / 1000, 3)],
           [round(y11, 3), round(-t11['shift_E_mas'] / 1000, 3), round(t11['shift_err_mas'] / 1000, 3)]]
    ref_pair = next(p for p in jp['pairs'] if p['ok'] and p['obs_b'] == JWST_REF[0].replace('f150w', 'f444w'))
    pts.append([round(year(ref_pair['mjd_a']), 3), round(-ref_pair['shift_E_mas'] / 1000, 3), round(ref_pair['shift_err_mas'] / 1000, 3)])
    for p in jp['pairs']:
        if p['ok'] and p is not ref_pair:
            pts.append([round(year(p['mjd_b']), 3), round((p['shift_E_mas'] - ref_pair['shift_E_mas']) / 1000, 3), round(math.hypot(p['shift_err_mas'], ref_pair['shift_err_mas']) / 1000, 3)])
    pts.append([round(y23, 3), 0.0, 0.0])
    pts.sort()
    x0, x1 = pts[0][0], pts[-1][0]
    line = [[x0, round(m['mu_E'] * (x0 - y23) / 1000, 3)], [x1, round(m['mu_E'] * (x1 - y23) / 1000, 3)]]
    ref = R['jwst_reference_position']
    short = f"A z ~ 8 galaxy candidate catalogued since {yd9_year} is a cold brown dwarf moving {f(m['mu_tot'], 0)} mas/yr at an SED distance of {f(d_lo / 1000, 1)}-{f(d_hi / 1000, 1)} kpc"
    if len(short) > 120:  # Skydex check_finding.py hard limit
        raise SystemExit(f'short_description is {len(short)} chars (Skydex limit 120)')
    p_noise = pfmt(tr_n['p_combined']); p_stat = pfmt(tr_s['p_combined'])
    unreachable = list(G['unreachable']) + ([] if sim_ok else ['SIMBAD TAP in reproduce.py (CDS and Harvard mirrors, each tried 3 times)'])
    claim = (f"The HST z ~ 8 galaxy candidate [LBW2011] ERS.YD9 (Lorenzoni et al. {yd9_year}) is the JWST brown dwarf JADES-GS-BD-23 "
             f"(Hainline et al. 2025): a source sits where the JWST-only motion predicts in the HST {date(t09['mjd_a'])} stack (tie SNR {f(t09['snr_a'])}), "
             f"with weaker support from a {s11} stack (tie SNR {f(t11['snr_a'])}), and JWST forced photometry at those positions is empty, "
             f"so it moved {f(m['displacement_mas'] / 1000, 2)}\\\" in {f(m['baseline_yr'], 2)} yr ({f(m['mu_tot'])} ± {f(m['err_axis'])} mas/yr). "
             f"Chance that noise peaks sit at both predicted spots: {p_noise}; that a static source sits near the prediction and JWST misses it: {p_stat} "
             f"(95% upper limit {p_stat_up}; it depends on the assumed Gaussian position error and the 3-sigma search radius). With solar-neighbourhood velocity ellipsoids (Gaussian tails, approximate) the thick disk is "
             f"disfavoured at > 3 sigma for d > {exb['thick_disk']} pc (all three published SED distances are >= {int(dmin)} pc); the halo is "
             f"consistent for {hcons[0]}-{hcons[-1]} pc.")
    fm = f'''---
id: {ID}
name: "JADES-GS-BD-23 = [LBW2011] ERS.YD9"
short_description: "{short}"
claim: "{claim}"
claim_type: link
status: candidate
kind: brown-dwarf
moving: false
discoverer: "HST source: Lorenzoni et al. {yd9_year} (2011MNRAS.414.1455L); brown dwarf: Hainline et al. 2025 (arXiv:2510.00111); link and proper motion: Andrew Montague (@montnyc)"
discovered_date: "2026-12-15"
viewer: data-plot
images:
  cutout: findings/assets/{ID}/cutout.webp
  cutout_label: "JWST NIRCam {JWST_REF[1]} · {date(t09['mjd_b'])} · {FOV_ARCSEC:g}\\" field (N up, E left)"
  cutouts:
    - src: findings/assets/{ID}/blink_2009.webp
      label: "HST WFC3/IR stack · {date(t09['mjd_a'])}"
      crosshair: {{ ra_deg: {t09['target_A'][0]:.6f}, dec_deg: {t09['target_A'][1]:.6f} }}
    - src: findings/assets/{ID}/blink_2011.webp
      label: "HST WFC3/IR stack · {s11}"
      crosshair: {{ ra_deg: {t11['target_A'][0]:.6f}, dec_deg: {t11['target_A'][1]:.6f} }}
    - src: findings/assets/{ID}/blink_2023.webp
      label: "JWST NIRCam {JWST_REF[1]} · {date(t09['mjd_b'])}"
      crosshair: {{ ra_deg: {ref['ra']:.6f}, dec_deg: {ref['dec']:.6f} }}
  crosshair: false
  fov_arcsec: {FOV_ARCSEC:g}
  scale_label: '1" = {int(SED_FITS[best][2])} AU at {int(SED_FITS[best][2])} pc'
  figure: findings/assets/{ID}/three_epoch.webp
  figure_caption: "The same {FOV_ARCSEC:g}\\" field in HST {date(t09['mjd_a'])[:4]}, HST {s11} and JWST {date(t09['mjd_b'])[:4]}, centred on the {date(t09['mjd_b'])[:4]} position. Red ticks mark the position measured in each image; green + is the ERS.YD9 catalogue position (not corrected for the catalogue frame offset), purple x the JADES catalogue position."
coords:
  ra_deg: {ref['ra']:.6f}
  dec_deg: {ref['dec']:.6f}
  epoch_mjd: {ref['mjd']}
identifiers:
  - "JADES-GS-BD-23"
  - "JADES {TARGET['jades_id']}"
  - "[LBW2011] ERS.YD9"
  - "[BIO2015] ERSZ-2270244312"
summary_rows:
  - label: proper motion
    value: "{f(m['mu_tot'])} ± {f(m['err_axis'])} mas/yr"
    dim: "(E, N) = ({f(m['mu_E'])}, {f(m['mu_N'])}) · HST {date(t09['mjd_a'])[:4]} -> JWST {date(t09['mjd_b'])[:4]}, {f(m['baseline_yr'], 2)} yr"
  - label: identity
    value: "found at the predicted spot in HST {date(t09['mjd_a'])[:4]}, supported in {s11[:4]}-{s11[-7:-3]}; gone in JWST forced photometry"
    dim: "chance: noise peaks at both spots {p_noise} · static source near the prediction and missed by JWST {p_stat} (model-dependent)"
  - label: tangential velocity
    value: "{min(vt_all)}-{max(vt_all)} km/s (heliocentric)"
    dim: "over the three SED fits and their statistical distance errors ({int(d_lo)}-{int(d_hi)} pc)"
  - label: population test
    value: "thick disk disfavoured (> 3 sigma, approximate) for d > {exb['thick_disk']} pc"
    dim: "{exb['thick_disk_stress']} pc with a hotter, more lagging thick disk · halo consistent at {hcons[0]}-{hcons[-1]} pc · Bensby+2014 local ellipsoids"
  - label: catalogue frame
    value: "ERS.YD9 offset consistent with the catalogue frame offset (2009 stack)"
    dim: "Bouwens+2015 frame offset ({f(fr['offset_cat_minus_hst_mas'][0], 0)}, {f(fr['offset_cat_minus_hst_mas'][1], 0)}) mas from {fr['n_matched']} sources in the 2009 stack; ERS.YD9 residual at the {f(h09['yd9_residual_percentile_among_field'], 0)}th percentile"
viewer_data:
  export_pill: "HST + JWST · JADES-GS-BD-23 = ERS.YD9"
  plot:
    title: "East offset of JADES-GS-BD-23 relative to its {date(t09['mjd_b'])} JWST position"
    mode: scatter
    x_label: "Year"
    y_label: "East offset (arcsec)"
    series:
      - label: "measured (HST stacks tied to JWST; JWST pairs)"
        color: "#c62828"
        style: points
        points: {json.dumps(pts)}
      - label: "adopted motion: {f(m['mu_E'])} mas/yr East"
        color: "#455a64"
        style: line
        points: {json.dumps(line)}
reproduce:
  command: "python3 -I findings/code/{ID}/reproduce.py --cache ./bd23_cache --out findings/code/{ID}/results.json && python3 -I findings/code/{ID}/make_figures.py --results findings/code/{ID}/results.json --cache ./bd23_cache --assets findings/assets/{ID} && python3 -I findings/code/{ID}/build_md.py --results findings/code/{ID}/results.json --out findings/{ID}.md"
  files:
    - path: findings/code/{ID}/reproduce.py
      label: End-to-end measurement, identity tests, controls, nulls, kinematics, prior-report queries
    - path: findings/code/{ID}/astrometry.py
      label: Relative astrometry (windowed centroids, local affine frame tie, error model)
    - path: findings/code/{ID}/make_figures.py
      label: North-up cutouts
    - path: findings/code/{ID}/build_md.py
      label: Writes this page from results.json
    - path: findings/code/{ID}/results.json
      label: Every number on this page
    - path: findings/code/{ID}/DETAILS.md
      label: Full evidence, error budget, controls and caveats (written from results.json)
    - path: findings/code/{ID}/sweep_sources.json
      label: The proper-motion sweep that found this target (trials count)
    - path: findings/code/{ID}/contamination_sweep.json
      label: Summary of the follow-up sweep for other movers in the same catalogue (sweep code not included)
    - path: findings/code/{ID}/superseded_runs.json
      label: Earlier runs for this target, kept unedited
    - path: findings/code/{ID}/gate0_manual.json
      label: Prior-report checks done by hand
    - path: findings/code/{ID}/AMENDMENTS.md
      label: Dated method changes and the rules written before round-2 tests (freeze unverified)
  data_inputs: "JWST NIRCam L3 mosaics (STScI AWS Open Data, stpubdata); HST HAP single-visit drz products: {h09['n_products']} from {h09['n_visits']} visits ({date(h09['stack']['mjd_start'])}) and {h11['n_products']} from {h11['n_visits']} visits ({s11}) (MAST); Bouwens et al. 2015 catalogue (VizieR {BOUWENS15})"
credit:
  observed_by: "{credit}"
  measured_by: "Andrew Montague (@montnyc)"
  found_by: "HST source: Lorenzoni et al. {yd9_year}; brown dwarf: Hainline et al. 2025; link and motion: Andrew Montague (@montnyc)"
data:
  survey: "JWST NIRCam / HST WFC3-IR deep-field programs (see observed_by)"
  release: "MAST public"
  usage_rules: "Public archival data"
known_check:
  date: "{g0.get('date_utc', '')[:10]}"
  sources: ["arXiv API metadata (reproduce.py)", "{(sim_src + ' SIMBAD TAP (reproduce.py)') if sim_ok else 'SIMBAD TAP (reproduce.py; FAILED on the check date)'}", "Skydex {g0.get('skydex', {}).get('method', 'scan')} ({g0.get('skydex', {}).get('n_findings', '?')} findings, reproduce.py) and open PRs (manual)", "arXiv full text of {len(G['arxiv_full_text']['papers'])} brown-dwarf papers, OpenAlex, Zenodo (manual)"]
  result: "No published proper motion for JADES-GS-BD-23 and no published link to ERS.YD9. Unreachable on the check date: {', '.join(unreachable)}. Not checked: {', '.join(G.get('not_checked', {}))}. Through the Skydex checker on {G['skydex_checker_2026_12_20']['date_utc'][:10]}: {'; '.join(f'{k}: {v}' for k, v in G['skydex_checker_2026_12_20'].items() if k != 'date_utc').replace('"', chr(92) + '"')}."
reported_to: "not yet"
---
'''
    exl = '; '.join(f'{n} {k}' for k, n in sorted(excl.items(), key=lambda kv: -kv[1]))
    details = f'''# JADES-GS-BD-23 = [LBW2011] ERS.YD9: full evidence

Written by `build_md.py` from `results.json`, like the finding page. The page gives the summary; this file keeps every test, caveat and control.

## Evidence

- **What is new here.** Hainline et al. 2025 (arXiv:2510.00111) found JADES-GS-BD-23 as a brown dwarf. They fit it with sub-solar metallicity models and note that such objects are consistent with being thick-disk and halo subdwarfs. Lorenzoni et al. {yd9_year} catalogued the HST source ERS.YD9 as a z ~ 8 galaxy candidate. The same paper (arXiv:2510.00111) links a different source, JADES-GS-BD-7, to a Lorenzoni et al. object. This page adds the link between ERS.YD9 and JADES-GS-BD-23 and a 14-year proper motion.
- **Identity (a post-hoc check, not a prediction made in advance).** The method was not frozen before the HST source was first seen; `AMENDMENTS.md` lists every change, and `superseded_runs.json` keeps the earlier runs.
  - The JWST-only motion ({jp['n_ok']} F444W pairs, all from first epoch {', '.join(jp['first_epochs_used'])}) predicts where the dwarf was in each HST stack. A 1-FWHM ({f(h09['search_fwhm_arcsec'], 3)}") search there finds a source in both. Each source has three SNRs, from local noise in a 20" box, from the search cutout, and from the tie cutout.
    - HST {date(t09['mjd_a'])}: SNR {f(h09['local_snr'])} / {f(id09['snr'])} / {f(t09['snr_a'])}, {f(id09['offset_from_prediction_arcsec'], 3)}" from the prediction.
    - HST {s11}: SNR {f(h11['local_snr'])} / {f(id11['snr'])} / {f(t11['snr_a'])}, {f(id11['offset_from_prediction_arcsec'], 3)}" from the prediction. The tie SNR is below 5, so this stack is supporting evidence, not a second detection. The stack also spans {f(span11_yr, 2)} yr, over which the dwarf moves about {f(smear11_mas, 0)} mas ({f(smear11_mas / 1000 / h09['search_fwhm_arcsec'], 1)} FWHM), so its image is smeared.
  - **Noise peak.** The same 1-FWHM search at random positions in the same stacks finds a peak at or above the search SNR ({f(id09['snr'])} and {f(id11['snr'])}) {tr_n['hits_per_stack'][0]} of {tr_n['n_positions'][0]} and {tr_n['hits_per_stack'][1]} of {tr_n['n_positions'][1]} times ({pfmt(tr_n['p_per_stack'][0])} and {pfmt(tr_n['p_per_stack'][1])}). These per-stack rates include real faint sources (about {f(dens[0], 0)} and {f(dens[1], 0)} per arcmin² at that SNR). Noise is independent between the stacks, so the product {p_noise} (95% upper limit {pfmt(tr_n['p_combined_upper95'])}) bounds only noise peaks, or {tr_n['expected_in_sweep']} expected across the {tr['n_swept_measured']} sources measured in the sweep that found this one (`sweep_sources.json`). A real unrelated source would appear in both stacks: that is the static case below.
  - **Static source.** A static object at the HST position would serve both stacks, so the test that matters is JWST. Such a source would have the dwarf's own JWST flux (SNR {', '.join(f(v) for v in st09['expected_snr_static'].values())}). In {st09['n_trials']} trials with fakes of that flux, each displaced by the HST-to-JWST position error ({f(st09['pos_err_mas'], 0)} mas per axis), a peak search within {f(ps09['radius_arcsec'], 2)}" ({ps09['search_multiple_of_pos_err']:g} × the position error) reads at or below the observed maximum (SNR {f(ps09['threshold'])}) in all three JWST images {rate_txt(ps09)} times. Combined with the {pfmt(tr_s['p_near_prediction'])} chance of an unrelated source near the prediction: {p_stat} (95% upper limit {p_stat_up}). Each trial draws one Gaussian position error and searches out to 3 sigma, so about 0.011 of bright fakes are missed whatever the data: this rate measures the tail of the assumed error, not JWST's depth.
    - The forced-aperture version follows the frozen threshold (the largest absence SNR, {f(st09['frozen_forced']['threshold'], 2)}), but it was changed after its first run to per-epoch position errors and a joint test across images (`AMENDMENTS.md`). It gives {rate_txt(st09['frozen_forced'])} for 2009 and {rate_txt(st11['frozen_forced'])} for 2010-2012. The round-2 run had used a 2010-2012 threshold of {sup11['threshold']} and got {sup11['joint_n']} of {SUP['static_source_test']['hst_2010_2012']['n_trials']} (`superseded_runs.json`). The very first run of the frozen test was overwritten; its per-image rates are quoted in `AMENDMENTS.md`.
    - The forced-aperture version gets most of its power from the two F444W images, which assumes an impostor as red as the dwarf. In F150W alone the false-absence rates are {sw09['frozen_forced_rate']} (forced) and {sw09['peak_search_rate']} (peak search) for 2009, and {sw11['frozen_forced_rate']} and {sw11['peak_search_rate']} for 2010-2012. With the F150W-only peak-search rate, the static chance for 2009 is {pfmt(tr_s['p_near_prediction'] * sw09['peak_search_rate'])}{', the same as with all three images, because the peak-search rate is set by the geometry of the Gaussian error, not by image depth' if sw09['peak_search_rate'] == ps09['joint_rate'] else ''}.
    - All these rates depend on the search radius and on the Gaussian model of the HST-to-JWST position error, whose size is set by an error scale measured on JWST, not HST.
  - **Independent start.** The ERS.YD9 catalogue position, corrected by the measured catalogue frame offset (below), uses no JWST information. It lands {f(h09['independent_start_minus_prediction_arcsec'], 3)}" from the JWST-only prediction, and its 1-FWHM search finds the {'same' if h09['independent_start_same_peak'] else 'a DIFFERENT'} source. For a Bouwens et al. 2015 source landing within 1 FWHM of a given point by chance, the catalogue density gives {pfmt(tr_c['p_within_fwhm'])}. This rate was added after the frozen rules and is not used in the claim.
  - **Catalogue frame offset.** {fr['n_matched']} Bouwens et al. 2015 sources within {int(R['catalogue']['radius_arcsec'])}" sit at ({f(fr['offset_cat_minus_hst_mas'][0], 0)}, {f(fr['offset_cat_minus_hst_mas'][1], 0)}) ± ({f(fr['offset_err_mas'][0], 0)}, {f(fr['offset_err_mas'][1], 0)}) mas (E, N) from their positions in the 2009 stack, with a per-source scatter of ({f(fr['scatter_per_source_mas'][0], 0)}, {f(fr['scatter_per_source_mas'][1], 0)}) mas. ERS.YD9's catalogue position sits at ({f(h09['yd9_catalogue_minus_hst_mas'][0], 0)}, {f(h09['yd9_catalogue_minus_hst_mas'][1], 0)}) mas, and the Bouwens et al. 2015 entry for the same object at ({f(h09['bouwens15_ersz_minus_hst_mas'][0], 0)}, {f(h09['bouwens15_ersz_minus_hst_mas'][1], 0)}) mas. After removing the frame offset, ERS.YD9's residual is ({f(h09['yd9_minus_frame_offset_mas'][0], 0)}, {f(h09['yd9_minus_frame_offset_mas'][1], 0)}) mas, larger than {f(h09['yd9_residual_percentile_among_field'], 0)}% of field sources: ordinary in 2009. In the shallower 2010-2012 stack, only {fr11['n_matched']} sources match: the offset is ({f(fr11['offset_cat_minus_hst_mas'][0], 0)}, {f(fr11['offset_cat_minus_hst_mas'][1], 0)}) ± ({f(fr11['offset_err_mas'][0], 0)}, {f(fr11['offset_err_mas'][1], 0)}) mas ({f(dfr[0], 1)} and {f(dfr[1], 1)} sigma from 2009), and ERS.YD9's residual is {'the largest of them' if h11['yd9_residual_percentile_among_field'] >= 100 else 'larger than ' + f(h11['yd9_residual_percentile_among_field'], 0) + '% of them'}, as expected for a source that moved about {f(m['mu_tot'] * (y11 - y09) / 1000, 2)}" between the 2009 catalogue epoch and this stack.
  - The {date(t09['mjd_b'])[:4]} position is empty in both HST stacks at every radius scanned ({'confirmed' if empty09 and empty11 else 'NOT CONFIRMED'}). Searching from the uncorrected ERS.YD9 catalogue position finds the source only at radius >= {yd9_min_radius}" in the 2009 stack and >= {yd11_min}" in the 2010-2012 stack.
- **Now empty.** At the HST-measured positions, moved into the JWST frame with the measured frame offset, JWST forced SNR is {', '.join(f(img[k]) for img in ab['images'] for k in absent_keys)} in {', '.join(img['filt'] + ' ' + img['obs'].split('_')[0] for img in ab['images'])} (per HST epoch). The dwarf itself is at SNR {', '.join(f(img['forced_snr_JADES_2023_position']) for img in ab['images'])}. "Empty" holds for forced apertures. A peak search within {f(ps09['radius_arcsec'], 2)}" of the 2009 position finds at most SNR {f(max(ps09['observed_peak_snr']))}; within {f(ps11['radius_arcsec'], 2)}" of the 2010-2012 position it finds an SNR {f(max(ps11['observed_peak_snr']))} source in {imgs[ps11['observed_peak_snr'].index(max(ps11['observed_peak_snr']))]}. The static-source test uses these observed peaks as its thresholds.
- **Motion.**
  - HST {date(t09['mjd_a'])[:4]} -> JWST: ({f(t09['mu_E_masyr'])}, {f(t09['mu_N_masyr'])}) mas/yr over {f(t09['dt_yr'], 2)} yr, tied through {t09['n_ref']} field sources; adopted error ± {f(m['err_axis'])} per axis.
  - HST {s11} -> JWST: ({f(t11['mu_E_masyr'])}, {f(t11['mu_N_masyr'])}) ± {f(m['hst_2010_2012_tie']['err_axis'])} mas/yr over {f(t11['dt_yr'], 2)} yr. Stack epochs are exposure-time-weighted.
  - JWST only: ({f(m['jwst_only']['mu_E'])}, {f(m['jwst_only']['mu_N'])}) ± {f(m['jwst_only']['err_axis_single_pair'])} mas/yr. Its pairs share one epoch, so it counts as one measurement. It differs from the adopted motion by {m['jwst_minus_hst_sigma']['E']} sigma (E) and {m['jwst_minus_hst_sigma']['N']} sigma (N). {'This comparison can fail: the HST position was confirmed from the independent catalogue start, not only from the JWST prediction.' if m['agreement_can_fail'] else 'This agreement holds by construction: the HST search was centred on the JWST prediction.'}
- **Null that can fail (JWST pair).** {inj['n_recovered']} stationary fakes at the target's flux. The largest apparent motion the search allows is {f(inj['max_reachable_mu_masyr'], 0)} mas/yr; the fakes reach at most {f(inj['null_mu_tot_max'])} (99th percentile {f(inj['null_mu_tot_p99'])}), against the observed {f(inj['real_mu_tot'])}.
- **HST error budget.**
  - {hi['n_recovered']} fakes at the target's flux in the 2009 stack: centroid scatter ({f(hi['sigma_inj_mas'][0])}, {f(hi['sigma_inj_mas'][1])}) mas per axis, {hi['ratio_empirical_to_analytic']} times the analytic error ({hi['psf_model']}). The 2010-2012 stack: ({f(hi11['sigma_inj_mas'][0])}, {f(hi11['sigma_inj_mas'][1])}) mas.
  - The injection-based shift error is {f(hi['empirical_shift_err_mas'])} mas; the pipeline error (systematic floor plus the faint-source scale {m['err_scale_source'].replace('_', ' ')}) is {f(hi['pipeline_shift_err_mas'])} mas. The larger is adopted, by the rule written before the test (that freeze is unverified: `AMENDMENTS.md`).
  - Neighbour galaxy {f(gb['galaxy']['sep_arcsec'], 2)}" away ({en(gb)}, SNR {gb['galaxy']['snr']}; the brightest point-like detection 1.0-3.5" away, by the frozen rule; extended galaxies are not in the detection list): {gb['n_recovered']} fakes on a ring at the target's distance show a bias at the target of ({f(gb['bias_at_target_mas'][0])}, {f(gb['bias_at_target_mas'][1])}) ± ({f(gb['bias_at_target_se_mas'][0])}, {f(gb['bias_at_target_se_mas'][1])}) mas; {'applied' if gb['applied'] else 'not significant, not applied'}. {f"The much brighter galaxy {f(bgb['galaxy']['sep_arcsec'], 2)}\" away ({en(bgb)}, SNR {f(bgb['galaxy']['snr'], 0)}), tested the same way after the review ({bgb['n_recovered']} of {bgb['n_injected']} ring fakes recovered; lost fakes sit a median {f(bgb['angle_from_target_direction_deg']['lost_median'], 0)} deg from the target's direction around the galaxy, recovered ones {f(bgb['angle_from_target_direction_deg']['recovered_median'], 0)} deg; the {bgb['within_60deg_of_target']['n']} recovered within 60 deg show a pull toward the galaxy of {f(bgb['within_60deg_of_target']['bias_toward_galaxy_mas'])} ± {f(bgb['within_60deg_of_target']['se_mas'])} mas): bias ({f(bgb['bias_at_target_mas'][0])}, {f(bgb['bias_at_target_mas'][1])}) ± ({f(bgb['bias_at_target_se_mas'][0])}, {f(bgb['bias_at_target_se_mas'][1])}) mas in 2009, {'significant' if bgb['significant'] else 'not significant'}. " if bgb else ''}{f"In 2010-2012 it is ({f(bgb11['bias_at_target_mas'][0])}, {f(bgb11['bias_at_target_mas'][1])}) ± ({f(bgb11['bias_at_target_se_mas'][0])}, {f(bgb11['bias_at_target_se_mas'][1])}) mas, {'significant: it would move that stack' + chr(39) + 's motion by (' + f(bgb11['bias_at_target_mas'][0] / t11['dt_yr'], 2) + ', ' + f(bgb11['bias_at_target_mas'][1] / t11['dt_yr'], 2) + ') mas/yr, small against its ± ' + f(m['hst_2010_2012_tie']['err_axis']) + ' mas/yr error' if bgb11['significant'] else 'not significant'}. Both are reported, not applied. " if bgb11 else ''}Ring fakes within {gb['excluded_within_arcsec_of_other_sources']}" of other sources are rejected. A local-background subtraction changes the motion by ({lb.get('delta_mu_masyr', ['n/a', 'n/a'])[0]}, {lb.get('delta_mu_masyr', ['n/a', 'n/a'])[1]}) mas/yr (sensitivity only).
  - Real faint field sources through the tie: n = {fs09['n_sources']} (2009) and {fs11['n_sources']} (2010-2012), too few to be informative.
- **Known answers.**
  - Published brown-dwarf motions through JWST pairs (arXiv:2611.08346 Table 5): {ctl['n_compared']} of {ctl['n_attempted']} attempted pairs measured, max |z| = {ctl['max_abs_z']} per axis. Failures ({ctl['n_failed']}): {', '.join(f'{v} {k}' for k, v in ctl['failure_reasons'].items())}. Those published motions come from JWST epochs that overlap these, so agreement is partly shared data.
  - Spectroscopic z = 14 galaxy: {ctl['fixed_ok']} of {ctl['fixed_attempted']} pairs measured, at most {ctl['max_fixed_signif']} sigma ({f(ctl['max_fixed_mu_tot'])} mas/yr); chi2 = {fx['chi2']} on {fx['dof']} dof against zero (p = {fx['p']}, approximate: its pairs share an epoch). Read as an error check, JWST pair errors may be low by about {f(z14_scale, 2)}x (point estimate); scaled up by that factor, the JWST-only check of this target would agree even more closely. The adopted motion uses the HST tie, not these errors.
  - Through the HST tie: none. Of the {len(PUB_NAMES)} brown dwarfs with published motions, {hc['n_with_hst_stack']} stacks could be built for {n_bd_stack} of them and {hc['n_detected']} gave a measurable HST detection. The fake-source test above is the only check of the HST tie.

## Measured

- Adopted motion (HST {date(t09['mjd_a'])[:4]} -> JWST {date(t09['mjd_b'])[:4]}): mu_E = {f(m['mu_E'])}, mu_N = {f(m['mu_N'])} mas/yr, ± {f(m['err_axis'])} per axis.
- Displacement {f(m['displacement_mas'] / 1000, 3)}" = {f(m['displacement_signif'])} sigma.
- HST detections (local noise / tie): SNR {f(h09['local_snr'])} / {f(t09['snr_a'])} ({h09['n_products']} products, {h09['n_visits']} visits) and {f(h11['local_snr'])} / {f(t11['snr_a'])} ({h11['n_products']} products, {h11['n_visits']} visits). JWST {JWST_REF[1]} reference: SNR {f(ref['snr'])} at the centroided peak ({f(ab['images'][-1]['forced_snr_JADES_2023_position'])} in a forced aperture at the JADES catalogue position).

## Inferred

- **Distances** are not measured here. They are the three SED fits of arXiv:2510.00111 Table 7, with statistical errors only: {'; '.join(f"{x}: T_eff {int(SED_FITS[x][0])} K, [M/H] {SED_FITS[x][1]}, {int(SED_FITS[x][2])} (-{int(SED_FITS[x][3])}/+{int(SED_FITS[x][4])}) pc, chi2_red {SED_FITS[x][5]}" for x in SED_FITS)}. The best by chi2 is {best}. The other two fit poorly, and the three disagree by more than their errors.
- **Tangential velocity:** 4.74 mu d = {min(vt_all)}-{max(vt_all)} km/s across all fits and distance errors.
- **Population test.** Each Bensby, Feltzing & Oey (2014, Table A.1) velocity ellipsoid (thin {POPULATIONS['thin_disk']}, thick {POPULATIONS['thick_disk']}, halo {POPULATIONS['halo']}; sigma_U, sigma_V, sigma_W, V_asym in km/s) is projected onto the sky at each distance from {ds['grid_pc'][0]} to {ds['grid_pc'][1]} pc, with the measurement error included. These are solar-neighbourhood, in-plane ellipsoids; at about 1 kpc below the plane the thick disk is hotter and lags more, so only approximate 3-sigma threshold distances are given, not tail probabilities.
  - Thin disk disfavoured at > 3 sigma (p < {ds['p_3sigma']}) for d > {exb['thin_disk']} pc.
  - Thick disk disfavoured at > 3 sigma for d > {exb['thick_disk']} pc. With a stress-test thick disk ({R['kinematics']['stress_thick_disk']['rule']}): d > {exb['thick_disk_stress']} pc. The stress factors are a judgement, not taken from a model of the thick disk at this height. These thresholds come from Gaussian tails of the ellipsoids, so read them as approximate.
  - Halo consistent (p >= {ds['p_3sigma']}) for {hcons[0]}-{hcons[-1]} pc.
  - All three SED distances, including their lower errors, are >= {int(dmin)} pc.
- **Expected motions** at the best-fit distance ({int(SED_FITS[best][2])} pc): thin disk ({kb['thin_disk']['mu_E']}, {kb['thin_disk']['mu_N']}), thick disk ({kb['thick_disk']['mu_E']}, {kb['thick_disk']['mu_N']}), halo ({kb['halo']['mu_E']}, {kb['halo']['mu_N']}) mas/yr.
- **Height:** {f(min(abs(z) for z in zs), 2)}-{f(max(abs(z) for z in zs), 2)} kpc below the plane.
- **Assumptions:** astropy Galactocentric v4.0 solar motion; solar peculiar motion {SOLAR_PECULIAR} km/s (Schönrich, Binney & Dehnen 2010); flat rotation at {R['kinematics']['v_circ_kms']} km/s; radial velocity unmeasured and marginalised (the test uses the projection of each 3-D ellipsoid onto the sky).

## Confidence

- **That ERS.YD9 is this brown dwarf:** high, computed. Noise peaks at both predicted spots have chance {p_noise}; a static source near the prediction that JWST misses has chance {p_stat} (model-dependent, see above); and the catalogue position, once corrected for the measured frame offset, lands {f(h09['independent_start_minus_prediction_arcsec'], 3)}" from the JWST prediction.
- **That it moves at the stated rate:** high, computed, from one HST stack at tie SNR {f(t09['snr_a'])}, a weaker second stack (tie SNR {f(t11['snr_a'])}) and one JWST pair, with the JWST fake-source null and the HST fake-source error budget. No known-answer object could be put through the HST tie.
- **Thick disk disfavoured:** computed, from Gaussian tails, for distances beyond {exb['thick_disk']} pc ({exb['thick_disk_stress']} pc in the stress test). The published distances sit beyond both, but they come from SED fits that disagree.
- **Halo membership:** a judgment call. It is consistent at the published distances, rests on tangential motion only, and needs a parallax or radial velocity to become a measurement.

## Left out

- HST WFC3/IR products not used ({len(R['epochs']['hst_excluded'])} of {R['epochs']['n_hst_wfc3ir']}; each listed with its reason in results.json): {exl}.
- HST single visits: they are used only inside the two stacks.
- Not tried: {'; '.join(f'a {yr:.2f} {fl} image' for fl, yr in later_hst) or 'none'}, a possible third HST epoch left out by the product rule (not a HAP single-visit product).

## Open questions

- A parallax (about {f(1000 / SED_FITS[best][2], 2)} mas at {int(SED_FITS[best][2])} pc) or a NIRSpec radial velocity would turn the halo inference into a measurement.
- **Other moving brown dwarfs in the same catalogue?** A follow-up sweep (`contamination_sweep.json`) checked Bouwens et al. 2015 z >= 6 candidates for motion between HST (2009-2013) and JWST. This target is the only mover: {cs['n_movers']} of {cs['screened']} screened ({pct(cs['mover_fraction'])}; 95% upper limit {pct(cs['mover_fraction_upper95'])}). {cs['untestable_missing']} missing sources were too faint in HST to test, so up to {pct(cs['ceiling_if_all_untestable_move'])} is not excluded; {cs['not_screened']} of {cs['catalogue_zge6']} candidates were not screened. The test that removed {cs['first_pass_impostors']} first-pass impostors was added after results were read.

## Reproduce

Run, in order:
1. `python3 -I findings/code/{ID}/reproduce.py --cache ./bd23_cache --out findings/code/{ID}/results.json`
2. `python3 -I findings/code/{ID}/make_figures.py --results findings/code/{ID}/results.json --cache ./bd23_cache --assets findings/assets/{ID}`
3. `python3 -I findings/code/{ID}/build_md.py --results findings/code/{ID}/results.json --out findings/{ID}.md`

This run: started {R['run_started_utc']}, finished {R['run_finished_utc']}, Python {R['python']}, {', '.join(f'{k} {v}' for k, v in R['packages'].items())}. Method changes, and the rules written before the round-2 tests, are in `AMENDMENTS.md`. That freeze is not verifiable: there is no hash or earlier commit.

## Corrections

- none
'''
    body = f'''
## Evidence

- **What is new.** Hainline et al. 2025 (arXiv:2510.00111) identified JADES-GS-BD-23 as a brown dwarf. Lorenzoni et al. {yd9_year} catalogued the HST source ERS.YD9 as a z ~ 8 galaxy candidate. This page shows they are the same object and measures its {f(m['baseline_yr'], 0)}-year proper motion. The prior-report check is incomplete: {', '.join(gaps)} {'was' if len(gaps) == 1 else 'were'} not reachable or not checked (`known_check`).
- **Same object** (a post-hoc check: the method was not frozen before the HST source was seen). The JWST-only motion predicts where the dwarf was in each HST stack. The HST {date(t09['mjd_a'])} stack has a source {f(id09['offset_from_prediction_arcsec'], 3)}" from that prediction (tie SNR {f(t09['snr_a'])}). A weaker {s11} stack supports it (tie SNR {f(t11['snr_a'])}). Without using JWST, the ERS.YD9 catalogue position, corrected for the measured catalogue frame offset, lands {f(h09['independent_start_minus_prediction_arcsec'], 3)}" from the prediction. The {date(t09['mjd_b'])[:4]} position is empty in HST, and the old positions are empty in JWST forced photometry.
- **Chance alternatives.** Noise peaks at both predicted spots: {p_noise} (95% upper limit {pfmt(tr_n['p_combined_upper95'])}; the second stack's peak has search SNR {f(id11['snr'])} and tie SNR {f(t11['snr_a'])}, and the motion smears it by about {f(smear11_mas, 0)} mas). A static source near the prediction that JWST misses: {p_stat} (95% upper limit {p_stat_up}); this number is set mostly by the assumed Gaussian position error. A peak search near the 2010-2012 position does find an SNR {f(max(ps11['observed_peak_snr']))} source in one F444W image (`DETAILS.md`).
- **Tests that could fail.** Stationary fakes through the JWST pair reach at most {f(inj['null_mu_tot_max'])} mas/yr, against the observed {f(inj['real_mu_tot'])}. The JWST-only motion agrees with the adopted one to {m['jwst_minus_hst_sigma']['E']} and {m['jwst_minus_hst_sigma']['N']} sigma (E, N), though a stationary z = 14 galaxy control was marginal (p = {fx['p']}; JWST pair errors may be low by about {f(z14_scale, 1)}x). Published brown-dwarf motions are recovered through JWST pairs ({ctl['n_compared']} of {ctl['n_attempted']} pairs measured, max |z| = {ctl['max_abs_z']}; partly shared data). No known-answer object could be put through the HST tie.

## Measured

- Adopted motion (HST {date(t09['mjd_a'])[:4]} -> JWST {date(t09['mjd_b'])[:4]}): (mu_E, mu_N) = ({f(m['mu_E'])}, {f(m['mu_N'])}) ± {f(m['err_axis'])} mas/yr per axis; {f(m['mu_tot'])} mas/yr in total. Displacement {f(m['displacement_mas'] / 1000, 3)}" = {f(m['displacement_signif'])} sigma.
- HST {s11} -> JWST: ({f(t11['mu_E_masyr'])}, {f(t11['mu_N_masyr'])}) ± {f(m['hst_2010_2012_tie']['err_axis'])} mas/yr.

## Inferred

- **Distance** is not measured here. The three SED fits of arXiv:2510.00111 disagree and span {int(d_lo)}-{int(d_hi)} pc. That gives a tangential velocity of {min(vt_all)}-{max(vt_all)} km/s and a height of {f(min(abs(z) for z in zs), 2)}-{f(max(abs(z) for z in zs), 2)} kpc below the plane.
- **Population.** With Bensby et al. 2014 solar-neighbourhood velocity ellipsoids, which are only approximate at this height, the thin disk is disfavoured at > 3 sigma beyond {exb['thin_disk']} pc and the thick disk beyond {exb['thick_disk']} pc ({exb['thick_disk_stress']} pc with a hotter, more lagging thick disk). The halo is consistent at {hcons[0]}-{hcons[-1]} pc.

## Confidence

- **Same object:** high, computed.
- **The motion:** high, computed. It rests mainly on one HST stack.
- **Thick disk disfavoured:** computed, approximate.
- **Halo membership:** a judgment call. It needs a parallax or a radial velocity.

## Left out

- The full error budget, neighbour-galaxy tests, static-source details, controls, catalogue frame offsets and every excluded HST product: `findings/code/{ID}/DETAILS.md`. Method changes, and a rule freeze that cannot be verified: `AMENDMENTS.md`.
- Not tried: {'; '.join(f'a {yr:.2f} {fl} image' for fl, yr in later_hst) or 'none'}, a possible third HST epoch.

## Open questions

- A parallax (about {f(1000 / SED_FITS[best][2], 2)} mas at {int(SED_FITS[best][2])} pc) or a NIRSpec radial velocity would test halo membership.
- A follow-up sweep of Bouwens et al. 2015 z >= 6 candidates found this target as the only mover: {cs['n_movers']} of {cs['screened']} screened ({pct(cs['mover_fraction'])}; up to {pct(cs['ceiling_if_all_untestable_move'])} if every untestable source moved; {cs['not_screened']} of {cs['catalogue_zge6']} were not screened, and the test that removed {cs['first_pass_impostors']} first-pass impostors was added after results were read; `contamination_sweep.json`).

## Reproduce

Run, in order:
1. `python3 -I findings/code/{ID}/reproduce.py --cache ./bd23_cache --out findings/code/{ID}/results.json`
2. `python3 -I findings/code/{ID}/make_figures.py --results findings/code/{ID}/results.json --cache ./bd23_cache --assets findings/assets/{ID}`
3. `python3 -I findings/code/{ID}/build_md.py --results findings/code/{ID}/results.json --out findings/{ID}.md` (also writes `DETAILS.md`)

This run: started {R['run_started_utc']}, finished {R['run_finished_utc']}, Python {R['python']}, {', '.join(f'{k} {v}' for k, v in R['packages'].items())}.

## Corrections

- none
'''
    with open(a.out, 'w') as fo:
        fo.write(fm + body)
    with open(os.path.join(HERE, 'DETAILS.md'), 'w') as fo:
        fo.write(details)
    print('wrote', a.out)


if __name__ == '__main__':
    main()
