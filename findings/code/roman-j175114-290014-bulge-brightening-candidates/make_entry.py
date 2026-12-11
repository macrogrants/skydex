"""Assemble the Skydex batch entry (lead Roman J175114.97-290014.5 + 12) from body.md, the tables in attach/ and the
fixed header below; writes plot_series.json and <ID>.md.
usage (from the project root): python skydex/bulge2/make_entry.py"""
import json, yaml, numpy as np, pandas as pd
ID = 'roman-j175114-290014-bulge-brightening-candidates'
D = 'skydex/bulge2/'; A = D + 'attach/'; MJD0 = 61298.0; LEAD = 'B2_30_25_33433'
P = pd.read_csv(A + 'candidates_published.csv').set_index('internal_id'); X = pd.read_csv(A + 'lightcurves_per_exposure.csv'); E4 = pd.read_csv(A + 'lead_1012_estimates.csv')
L = X[(X.id == LEAD) & ~X.note.fillna('').str.contains('bad detector pixel')]


def date_point(f, d):
    """Weighted mean of the exposures of one filter and date: (mjd, flux relative to the filter's reference level, error, n)."""
    g = L[(L.filt == f) & (L.date == d)]
    if d == '2026-09-15/16':      # that night the first exposure of each pair is trailed (about 2 mag zero-point loss) and reads
        g = g[g.exp.str.endswith('_0002')]   # the star 2 to 4 times too bright in every filter; only the second exposures are used
    g = g[np.isfinite(g.rel_flux_02) & (g.rel_flux_02_err > 0)]
    w = 1 / g.rel_flux_02_err ** 2; m = float((w * g.rel_flux_02).sum() / w.sum()); e = float(1 / np.sqrt(w.sum()))
    if len(g) >= 3:
        e = max(e, float(g.rel_flux_02.std(ddof=1) / np.sqrt(len(g))))
    return float((w * g.mjd).sum() / w.sum()), m, e, len(g)


ref = float(P.loc[LEAD].reference_level_excess)       # mag by which the F213 reference level (flux 1) exceeds the 2010-2019 VVV level
sig = float(P.loc[LEAD].baseline_calibration_sigma)
mag = lambda m: 2.5 * np.log10(m)
pt = lambda t, y, e: [round(float(t) - MJD0, 4), round(float(y), 4), round(float(e), 4)]
DATES = ['2026-09-15/16', '2026-09-29/30', '2026-10-07/08', '2026-10-19/20']
f213 = {d: date_point('F213', d) for d in DATES}
s213 = [pt(f213[d][0], ref + mag(f213[d][1]), 1.0857 * f213[d][2] / f213[d][1]) for d in DATES]
y08 = ref + mag(f213['2026-10-07/08'][1]); y30 = ref + mag(f213['2026-09-29/30'][1])


def tied(f, d_tie, y_tie, dates):
    """A filter without its own baseline: shifted so that its d_tie point equals the F213 value of that date; the error of a
    point other than the tie point includes the error of the tie point."""
    a = date_point(f, d_tie); rows = []
    for d in dates:
        b = date_point(f, d); ea = 1.0857 * a[2] / a[1]; eb = 1.0857 * b[2] / b[1]
        rows.append(pt(b[0], y_tie + mag(b[1] / a[1]), eb if d == d_tie else np.hypot(ea, eb)))
    return rows


s184 = tied('F184', '2026-10-07/08', y08, ['2026-10-07/08', '2026-10-19/20'])
s062 = tied('F062', '2026-10-07/08', y08, ['2026-10-07/08', '2026-10-19/20'])
s146 = tied('F146', '2026-09-29/30', y30, ['2026-09-15/16', '2026-09-29/30'])
q = E4[(E4.filter_1012 == 'F158') & (E4.anchor == '2026-10-07/08')].iloc[0]
s1012 = [pt(q.mjd_1012, y08 - q.dmag_1012_minus_anchor, q.null_sigma)]
col = dict(blue='#257de0', orange='#f47230', aqua='#00b894', yellow='#f2a600', magenta='#ee7fac')
series = [dict(label='Lead · F213 (4 dates)', color=col['blue'], style='points', points=s213),
          dict(label='Lead · F184 (2 dates; tied to F213 on Oct 8)', color=col['orange'], style='points', points=s184),
          dict(label='Lead · F062 (2 dates; tied to F213 on Oct 8)', color=col['aqua'], style='points', points=s062),
          dict(label='Lead · F146 (2 dates; tied to F213 on Sep 30)', color=col['yellow'], style='points', points=s146),
          dict(label='Lead · Oct 12 estimate from F158 (colour relation of neighbours)', color=col['magenta'], style='points', points=s1012)]
OTH = [('BR_13_38_2311', '#3d3d3d'), ('BR_17_42_6951', '#7a7a7a'), ('BR_11_33_1755', '#a8a8a8')]
for i, c in OTH:
    r = P.loc[i]; g = X[(X.id == i) & (X.filt == 'F213')]
    t = {d: float(g[g.date == d].mjd.mean()) for d in ('2026-10-07/08', '2026-10-19/20')}
    series.append(dict(label='%s · F213 (2 dates)' % r['name'].replace('Roman ', ''), color=c, style='points',
                       points=[pt(t['2026-10-07/08'], r.excess_over_baseline_1008, r.dm_F213_err), pt(t['2026-10-19/20'], r.excess_over_baseline_1019, r.dm_F213_err)]))
json.dump(dict(x='days since MJD 61298.0 (2026-09-15 00:00 UTC)', y='magnitudes brighter than the 2010-2019 VVV level transferred to F213 (positive = brighter)', yerr='1 sigma, mag; excludes the error of the baseline level',
               baseline_error_mag={P.loc[i]['name']: float(P.loc[i].baseline_calibration_sigma) for i in [LEAD] + [o for o, _ in OTH]},
               notes=['lead F213: 0.2 arcsec aperture, differential against comparison stars; y = reference_level_excess + 2.5 log10(relative flux)',
                      'lead 2026-09-15/16: second exposure of each pair only (the first is trailed)', 'tied series have no baseline of their own; see make_entry.py',
                      'other objects: catalogue PSF magnitudes minus the transferred VVV level; error = error of the pixel-level change'],
               series=series), open(D + 'plot_series.json', 'w'), indent=1)

N = lambda i: P.loc[i]['name'].replace('Roman ', '')
A_ = 'findings/assets/%s/' % ID
cut = [('lead_f213_2026-09-16', '2026-09-16 · F213 · lead (N up, E left); trailed exposure'), ('lead_f213_2026-09-30', '2026-09-30 · F213 · lead, %.2f mag above its 2010-2019 level' % s213[1][1]),
       ('lead_f213_2026-10-08', '2026-10-08 · F213 · lead, %.2f mag above' % s213[2][1]), ('lead_f213_2026-10-19', '2026-10-19 · F213 · lead, %.2f mag above' % s213[3][1]),
       ('lead_f213_difference_10-19_minus_09-30', 'F213 difference · lead, 10-19 minus 09-30'),
       ('lead_f062_2026-10-07', '2026-10-07 · F062 · lead'), ('lead_f062_2026-10-19', '2026-10-19 · F062 · lead, %.2f mag brighter' % (s062[1][1] - s062[0][1]))]
for i, _ in OTH:
    r = P.loc[i]
    cut += [('%s_f213_2026-10-08' % i.lower(), '2026-10-08 · F213 · %s, %.2f mag above its 2010-2019 level' % (N(i), r.excess_over_baseline_1008)),
            ('%s_f213_2026-10-19' % i.lower(), '2026-10-19 · F213 · %s, %.2f mag above' % (N(i), r.excess_over_baseline_1019))]
n_up = int((P.direction_1008_to_1019 == 'brightening').sum()); n_dn = len(P) - n_up
front = dict(
    id=ID, name='Roman J175114.97-290014.5', batch_count=len(P),
    short_description='Thirteen Galactic bulge stars brighter than their nine-year infrared baseline, changing equally in every Roman filter',
    claim='Thirteen stars in the Galactic bulge, each quiet in VVV from 2010 to 2019, were 0.5 to 2.2 mag brighter than that level in public Roman WFI images of September and October 2026 and changed by the same factor '
          'in F213 and F184 (and in F062 for the four where it is measured); the lead rose by 1.2 mag between 2026-09-30 and 2026-10-19 with its peak not observed. Microlensing is the favoured but unproven reading for the lead '
          'and one possible reading for the other twelve.',
    claim_type='new discovery', status='candidate', kind='stellar-brightening-candidate', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=[dict(src=A_ + f + '.webp', label=l) for f, l in cut],
                cutout_label='Roman WFI single exposures (difference: date stacks) · asinh stretch shared per star and filter · each panel centred on the star named in its label',
                fov_arcsec=20.48, scale_label='5" (45 Roman pixels)'),
    coords=dict(ra_deg=267.812356, dec_deg=-29.004034, epoch_mjd=61332.9),
    identifiers=['VIRAC2 13538279007917 (lead)', 'Roman program 1054 candidate B2_30_25_33433 (lead)', 'ICRS 267.812356 -29.004034 (l = 0.58, b = -1.09)'] +
                ['%s = %s (ICRS %.6f %.6f)' % (r['name'], i, r.ra_deg, r.dec_deg) for i, r in P.iterrows() if i != LEAD],
    summary_rows=[
        dict(label='lead: rise', value='%.2f, %.2f, %.2f mag above the 2010-2019 level (F213)' % (s213[1][1], s213[2][1], s213[3][1]), dim='on 2026-09-30, 10-08 and 10-19; the level itself is uncertain by %.2f mag; peak not observed' % sig),
        dict(label='lead: colour', value='flux ratio 2.42, 2.46, 2.67 ± 0.15', dim='10-19 over 10-08 in F213, F184, F062; chi-square 2.4 for 2 degrees of freedom against one common ratio'),
        dict(label='lead: position', value='0.003 ± 0.004 arcsec from the star', dim='centroid of the F213 difference image; neighbours at 0.7 arcsec do not change'),
        dict(label='lead: before 2026', value='Ks = 15.59, scatter 0.13 mag', dim='316 VVV epochs, 2010-04 to 2019-04; median error 0.09; yearly medians 15.54 to 15.65; nothing after 2019 was reached'),
        dict(label='batch', value='%d stars: %d brightening, %d fading from a brighter state' % (len(P), n_up, n_dn), dim='between 2026-10-08 and 10-19; 11 of the other 12 have only two F213 dates, so shape says nothing'),
        dict(label='completeness', value='1 of 32 known 2026 events recovered blind', dim='OGLE and KMTNet events predicted to change by more than 0.1 mag; none reached the final list'),
        dict(label='controls', value='0 of 573 control survivors reach the final grade', dim='split-date, inverted and scrambled lists pushed through every later stage; real list 20 + 1 known')],
    viewer_data=dict(export_pill='13 bulge stars above their 2010-2019 level · same change in F213 and F184 · Roman program 1054',
                     plot=dict(mode='timeseries', x_label='Days since 2026-09-15 00:00 UTC (MJD 61298.0)', y_label='Magnitudes brighter than the 2010-2019 level (F213 scale)',
                               y_ref=0.0, legend_pos='top-left',
                               annotations=[dict(x=1.0, y=-0.12, text='zero = brightness in VVV 2010-2019; uncertain by %.2f mag for the lead, 0.06 to 0.07 for the three grey stars' % sig, align='left')],
                               series=series)))
F = 'findings/code/%s/' % ID
files = [('candidates_published.csv', 'The 13 stars: positions, magnitudes per date, changes, colour terms, baseline, flags and catalogue checks'),
         ('candidates_flagged.csv', 'Seven further stars that met the same grade but are not counted, with the reason'),
         ('lightcurves_per_exposure.csv', 'Pixel-level photometry of every exposure of the 13 stars, with flags'),
         ('lightcurves_per_date.csv', 'Per date and filter: pixel photometry and catalogue magnitudes'),
         ('plot_series.json', 'Series of the plot on this page'), ('cutouts.json', 'Metadata of the cutouts on this page'),
         ('lead_difference_centroids.csv', 'Lead: centroids of the difference images against the star, with comparison-star errors'),
         ('lead_neighbours.csv', 'Lead: neighbours within 2 arcsec and their change'), ('lead_psf_flags_per_exposure.csv', 'Lead: data-quality bits, peak pixel and concentration per exposure'),
         ('lead_psf_width.csv', 'Lead: image width per date against comparison stars'), ('lead_1012_estimates.csv', 'Lead: 2026-10-12 estimates from F158, F129, F106'),
         ('lead_points.csv', 'Lead: per-date points used in the fits'), ('lead_fits.json', 'Lead: colour test, point-lens and non-lensing fits with ranges'),
         ('lead_virac2_lightcurve.csv', 'Lead: VVV VIRAC2 time series 2010 to 2019'), ('lead_gaia_dr3_15as.csv', 'Lead: Gaia DR3 sources within 15 arcsec'),
         ('lead_ps1_detections.csv', 'Lead: Pan-STARRS DR2 detections at the position'),
         ('br_13_38_2311_difference_centroids.csv', 'J174322.75-274614.6: difference-image centroids'), ('br_17_42_6951_difference_centroids.csv', 'J174500.74-272329.1: difference-image centroids'),
         ('br_11_33_1755_difference_centroids.csv', 'J174224.96-281533.3: difference-image centroids'),
         ('br_13_38_2311_psf_flags_per_exposure.csv', 'J174322.75-274614.6: flags and peak pixels'), ('br_17_42_6951_psf_flags_per_exposure.csv', 'J174500.74-272329.1: flags and peak pixels'),
         ('br_11_33_1755_psf_flags_per_exposure.csv', 'J174224.96-281533.3: flags and peak pixels'),
         ('br_13_38_2311_1012_estimates.csv', 'J174322.75-274614.6: 2026-10-12 estimates'), ('br_17_42_6951_1012_estimates.csv', 'J174500.74-272329.1: 2026-10-12 estimates'),
         ('br_11_33_1755_1012_estimates.csv', 'J174224.96-281533.3: 2026-10-12 estimates'),
         ('gradeA_measured_summary.csv', 'One line per grade-A star: dates, direction, excess, flags'),
         ('cuts.json', 'Selection rules with the dates they were written and amended'),
         ('cutflow_main.csv', 'Counts at each cut, real and controls'), ('cutflow_bright_channel.csv', 'Counts at each cut, bright channel (added after unblinding)'),
         ('threshold_ladder.txt', 'Real and control counts against the amplitude threshold'), ('control_counts.csv', 'Real and control counts through the baseline, pixel and grade stages'),
         ('controls_later_stages.csv', 'Control objects measured at pixel level'), ('known_variables_graded_as_if_new.csv', 'Catalogued variables that passed the baseline rule, graded as if not catalogued'),
         ('variables_achromatic.csv', 'Pass rates of the colour cut for catalogued variable classes'),
         ('efficiency_classA.csv', 'Injected point-lens signals: efficiency per cut'), ('efficiency_any.csv', 'Injected signals: efficiency by amplitude and timescale'),
         ('known_recovery.csv', 'Known 2026 OGLE and KMTNet events: predicted and measured changes'), ('known_recovery_summary.txt', 'Known-event recovery counts'),
         ('known_recovery_summary_bright_channel.txt', 'Known-event recovery counts, bright channel'), ('known_events_pixel_level.csv', 'Known events measured at pixel level'),
         ('quality_filter_epoch.csv', 'Data quality per filter and date'), ('map_area_ndates.csv', 'Area against number of dates'),
         ('earlier_year_alerts_match.csv', 'Match against OGLE 2002 to 2025 and KMTNet 2016 to 2025 event lists'),
         ('tns_mirror_cone.txt', 'Transient Name Server check through the Fink mirror, with the control'), ('tns_mirror.py', 'Cone search of the Fink copy of the Transient Name Server catalogue'),
         ('s00200_independent.txt', 'Independent remeasurement of the published entry roman-j174700-285411-microlensing-candidate'),
         ('run_all.sh', 'Command sequence'), ('make_entry.py', 'Assembles this entry and its plot from the tables'), ('common.py', 'Shared helpers'), ('pix.py', 'Range reads of calibrated images'),
         ('01_fetch.py', 'Fetches the per-exposure catalogues'), ('02_map.py', 'Footprint and area per filter and date'), ('03_index.py', 'Index of catalogue units and sky tiles'),
         ('03b_index_e4.py', 'Units of the single-date filters of 2026-10-12'), ('04_tiles.py', 'Per-tile multi-date photometry and quality mask'), ('05_known.py', 'Known events and variables'),
         ('05b_ocvs.py', 'OGLE variable-star lists'), ('07_select.py', 'Selection and controls'), ('08_inject.py', 'Injection of point-lens signals'), ('09_virac.py', 'VVV VIRAC2 baseline'),
         ('10_post.py', 'Freezes the survivor list; colour cut on catalogued variables'), ('11_recover.py', 'Blind recovery of known events'), ('12_quality.py', 'Measured quality per unit'),
         ('15b_merge.py', 'Merges the main and bright channels'), ('16_known_pixel.py', 'Known events at pixel level'), ('17_context.py', 'Context of each candidate'),
         ('06_forced.py', 'Forced pixel photometry'), ('13_candidates.py', 'Per-candidate light curves and fits'), ('14_xmatch.py', 'Catalogue checks with controls'), ('15_s3s4.py', 'Baseline and pixel rules'),
         ('18_virac_lc.py', 'VVV light-curve statistics'), ('19_e4.py', '2026-10-12 estimate through a colour relation'), ('20_grade.py', 'Grades'),
         ('22_controls.py', 'Controls through the baseline stage'), ('23_control_grade.py', 'Controls through the pixel and grade stages'), ('24_deep.py', 'Difference images, centroids, widths, flags'),
         ('25_lead_fits.py', 'Colour test and joint fits'), ('26_assets.py', 'Cutouts'), ('27_prev_alerts.py', 'Earlier-year alert lists'), ('28_skydex_tables.py', 'Tables for this page')]
front['reproduce'] = dict(command='sh %srun_all.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI program 1054 (CAR-910 Early GBTDS observations), L2 calibrated images and L4 per-exposure catalogues, public bucket s3://stpubdata/roman/public/1054/ (anonymous HTTPS), as listed on 2026-12-11. '
                                      'VVV VIRAC2 time series from the ESO catalogue TAP service. OGLE and KMTNet public event lists.')
front['credit'] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 'CAR-910 Early GBTDS observations'; data processed and served by the Roman Science Operations Center at STScI (MAST). "
                                   "Pre-2026 baseline: VISTA Variables in the Via Lactea survey (ESO), VIRAC2 catalogue. Event lists: OGLE Early Warning System, KMTNet.",
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products', found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1054 (Galactic bulge)', release='First public commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'SIMBAD, 3 arcsec (CfA mirror; the CDS service returned HTTP 404), 2026-12-11: no object at any of the 13 positions (control V4459 Sgr returned)',
    'AAVSO VSX, 3 arcsec, 2026-12-11: no entry at any of the 13 (control V4459 Sgr returned)',
    'Gaia DR3, 1 arcsec, 2026-12-11: no source for 12 of the 13; J174224.96-281533.3 has source 4060582310662534784 at 0.09 arcsec (G = 20.03; variability flag not available). Lead: nearest Gaia source 2.86 arcsec away (G = 19.03)',
    'Chandra CSC 2.1, 4XMM-DR13, Swift 2SXPS (HEASARC), 5 arcsec, 2026-12-11: no source at any of the 13 (control: Sgr A* region)',
    'OGLE Early Warning System 2026 (952 events) and KMTNet 2026 (events to KMT-2026-BLG-2248), lists of 2026-12-11: no event within 3 arcsec of any of the 13',
    'OGLE Early Warning System 2002 to 2009, 2011 to 2019 and 2022 to 2025, KMTNet 2016 to 2025 (54,737 events with 2026), fetched 2026-12-11: no event within 10 arcsec of any of the 13. Parsing control: 1,151 of 1,526 OGLE 2019 events have a KMTNet 2019 event within 2 arcsec. OGLE has no 2020 or 2021 list',
    'OGLE variable-star collection, VSX and VIVACE local tables, 2 arcsec: no match; the VSX and VIVACE bulk tables cover only the six central fields (VizieR was down), VSX was also queried per star as above',
    'VVV VIRAC2 (ESO TAP), 2026-12-11: every star has a counterpart within 0.7 arcsec with 71 to 431 Ks epochs between 2010 and 2019; lead: source 13538279007917 at 0.07 arcsec after frame alignment. No VVV or VVVX measurement after 2019-09 exists in the ESO catalogue tables that were reached',
    'Pan-STARRS DR2 (MAST), lead only, 2026-12-11: object 73192678124575584 at 0.17 arcsec, detected on one night (2013-08-21, z = 20.85 ± 0.12), not in the stack catalogue; too uncertain to compare with the Roman F087 level',
    'Skydex position index (commit 7cf99fb, 443 findings), 2026-12-11: no entry within 10 arcsec of any of the 13 and none within 60 arcsec of the lead; the other Roman program 1054 entry, roman-j174700-285411-microlensing-candidate, is a different star found by the same team',
    'Transient Name Server, checked through the Fink mirror (82,360 objects of 2024 to 2026, latest discovery 2026-12-10; the control AT 2026amvp is returned), 2026-12-11: no object within 30 arcsec of any of the 13; nearest to the lead is AT 2024scf at 876 arcsec',
    'NOT CHECKED: MOA alerts of 2026 and earlier years (alert pages returned HTTP 404 or timed out on 2026-12-11)',
    'NOT CHECKED: Transient Name Server queried directly (it refuses scripted requests), and its objects from before 2024',
    'NOT CHECKED: KMTNet before 2016, OGLE 2010, 2020 and 2021, Gaia Science Alerts, PRIME; DECaPS2 (the NOIRLab query service returned a database connection error twice)',
    'Weak check: whether each position lies inside an OGLE or KMTNet monitored field was judged from the density of their events and variables nearby, not from field maps'],
    result='No catalogued variable, transient, X-ray source or microlensing event at any of the 13 positions in the sources that could be queried. MOA could not be reached, so an existing alert is not excluded.')
front['reported_to'] = 'not yet'
# ---- tables of the body
NOTE = {LEAD: 'lead; four F213 dates; F062 23.30 → 22.16',
        'B2_13_22_29468': 'brightest on 10-12; faint baseline (Ks 17.15)', 'B2_16_18_40423': 'already at its 10-19 level on 10-12', 'B2_17_36_2706': '',
        'B2_30_27_25742': '', 'B2_17_13_4015': 'no 10-12 coverage', 'B2_24_37_7717': 'point-lens fit probability 0.07', 'B2_20_32_13497': '',
        'B2_25_15_14864': 'three F213 dates: 0.20, 0.55, 0.03 above level on 09-30, 10-08, 10-19', 'B2_19_40_11592': '',
        'BR_13_38_2311': 'bright channel; saturation flags on 10-08; F062 (unsaturated) 20.23 → 22.19; one exposure per filter and date; point-lens fit probability 0.05',
        'BR_17_42_6951': 'bright channel; saturation flags on 10-08; F062 fades by 0.94 ± 0.17',
        'BR_11_33_1755': 'bright channel; saturation flags on 10-19; F062 (unsaturated) 20.53 → 19.75; Gaia G = 20.0; see Open questions'}
def est(r):
    if np.isfinite(r.est_1012_minus_1008):
        return '%.2f ± %.2f %s' % (abs(r.est_1012_minus_1008), r.est_1012_null_a, 'brighter' if r.est_1012_minus_1008 < 0 else 'fainter')
    if np.isfinite(r.est_1012_minus_1019):
        d = r.dm_F213_pixels + r.est_1012_minus_1019          # (10-19 minus 10-08) + (10-12 minus 10-19)
        return '%.2f ± %.2f %s (through 10-19)' % (abs(d), np.hypot(r.est_1012_null_b, r.dm_F213_err), 'brighter' if d < 0 else 'fainter')
    return 'no coverage'
def trow(i, r, extra=None):
    c = ['%s' % r['name'].replace('Roman ', ''), '%.6f, %.6f' % (r.ra_deg, r.dec_deg), '%.2f → %.2f' % (r.F213_AB_1008, r.F213_AB_1019), '%+.3f ± %.3f' % (r.dm_F213_pixels, r.dm_F213_err),
         '%+.3f ± %.3f' % (r.dm_F184_pixels, r.dm_F184_err), est(r), '%.2f / %.2f (± %.2f)' % (r.excess_over_baseline_1008, r.excess_over_baseline_1019, r.baseline_calibration_sigma), '%d' % r.vvv_n_epochs]
    return '| ' + ' | '.join(c + [extra if extra is not None else NOTE[i]]) + ' |'
HEAD = '| Star (Roman J) | RA, Dec (deg, ICRS) | F213 10-08 → 10-19 | F213 change (mag) | F184 change (mag) | 10-12 estimate against 10-08 | Above level 10-08 / 10-19 | VVV epochs | %s |\n|---|---|---|---|---|---|---|---|---|\n'
P2 = P.reset_index(); t13 = HEAD % 'Notes' + '\n'.join(trow(r.internal_id, r) for _, r in P2.iterrows())
FL = pd.read_csv(A + 'candidates_flagged.csv'); t7 = HEAD % 'Why not counted' + '\n'.join(trow(r.internal_id, r, r.reason_not_counted) for _, r in FL.iterrows())
body = open(D + 'body.md').read().replace('<!-- TABLE13 -->', t13).replace('<!-- TABLE7 -->', t7)
open(D + '%s.md' % ID, 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + body)
print(len(front['short_description']), [len(s['points']) for s in series])
for s in series:
    print(s['label'], s['points'])
import os
miss = [a for a, _ in files if not os.path.exists(A + a) and not os.path.exists(D + a)]
print('listed but missing:', miss); print('attached but not listed:', sorted(set(os.listdir(A)) - {a for a, _ in files}))
