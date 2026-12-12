"""Assemble the draft Skydex entry for the deep dimming of 2MASS J05345802-0537587 from body.md, the tables written by
make_tables.py, the cutouts written by code/irvar/20_cutouts.py and the novelty table of code/irvar/14_novelty.py.
usage (from the project root): python skydex/irvar/orion-j05345802-deep-dimming/make_entry.py"""
import json, yaml, shutil, os, glob
import pandas as pd
ID = 'roman-orion-j05345802-deep-dimming'
D = 'skydex/irvar/orion-j05345802-deep-dimming/'
series = json.load(open(D + 'plot_series.json')); P = pd.read_csv(D + 'photometry.csv')
A = 'findings/assets/%s/' % ID; F = 'findings/code/%s/' % ID
def rng(b):
    a = P[(P.band == b) & P.eligible]; return a.roman_minus_archive.min(), a.roman_minus_archive.max()
dJ, dH, dK = rng('J'), rng('H'), rng('K')
cut = [dict(src=A + 'vhs_j.webp', label='VISTA VHS J · 2014-10-25 · target at centre, comparison star 17" to the north-east'),
       dict(src=A + 'roman_f106.webp', label='Roman WFI F106 · 2026-10-08 · same field: the target has faded, the comparison star has not'),
       dict(src=A + 'tmass_j.webp', label='2MASS J · 2000-11-24'),
       dict(src=A + 'vhs_k.webp', label='VISTA VHS Ks · 2014-10-25'),
       dict(src=A + 'roman_f213.webp', label='Roman WFI F213 · 2026-10-08')]
cut = [c for c in cut if os.path.exists(D + os.path.basename(c['src']))]
short = 'A young star in Orion two magnitudes fainter in Roman 2026 infrared images than in four surveys from 2000 to 2014'
assert len(short) <= 120, len(short)
front = dict(
    id=ID, name='2MASS J05345802-0537587',
    short_description=short,
    claim=('The disc-bearing young star 2MASS J05345802-0537587 in Orion A was %.1f to %.1f mag fainter in J, %.1f to %.1f mag in H and %.1f to %.1f mag in Ks in Roman images of 2026-10-08 '
           'than in 2MASS (2000), UKIDSS (2005), VISION (2013) and VHS (2014), which agree with one another to 0.2 mag. The fading is deeper at shorter wavelengths, as extra dust in front of the star would make it. '
           'The star is a known irregular variable (range 0.6 mag in J in 2006 to 2008, and a mid-infrared fading in 2014 to 2018 in NEOWISE); a near-infrared fading of this depth has not been reported for it.')
          % (dJ[0], dJ[1], dH[0], dH[1], dK[0], dK[1]),
    claim_type='confirmation', status='candidate', kind='young-star-deep-dimming-event', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-12', viewer='data-plot',
    images=dict(cutouts=cut, cutout_label='N up, E left, 40 arcsec across, target at the centre', crosshair=True, fov_arcsec=40.0, scale_label='40" (about 16,000 au at 400 pc)'),
    coords=dict(ra_deg=83.741760, dec_deg=-5.633009, epoch_mjd=61321.5),
    identifiers=['2MASS J05345802-0537587', 'Gaia DR3 3017251054138574080', '[MGM2012] 1354', '[H97b] 10324', 'VISION J05345802-0537587', 'WISEA J053458.01-053758.6'],
    summary_rows=[
        dict(label='fading in J', value='%.1f to %.1f mag' % dJ, dim='Roman 2026.77 against 2MASS, UKIDSS, VISION, VHS (J 14.65 to 14.81 then, 16.85 to 17.02 now)'),
        dict(label='fading in H, Ks', value='%.1f to %.1f, %.1f to %.1f mag' % (dH + dK), dim='Y band 2.7 mag (UKIDSS 2005); deeper at shorter wavelengths'),
        dict(label='calibration scatter', value='0.03 to 0.06 mag', dim='comparison stars of the same brightness; neighbours within 60": median +0.04, rms 0.14 mag'),
        dict(label='Roman magnitudes (AB)', value='F106 18.79, F158 17.04, F213 16.27', dim='F062 23.35, F146 17.38; three exposures per filter, 2026-10-08'),
        dict(label='earlier variability', value='0.6 mag in J (2006 to 2008)', dim='Rice et al. 2015; NEOWISE W1 fell 1.8 mag in 2014.7 to 2018.7 and recovered'),
        dict(label='extra extinction (inferred)', value='about 8 to 10 mag in V', dim='if interstellar-type dust and an unchanged star')],
    viewer_data=dict(export_pill='J faded %.1f mag · 2MASS to VHS against Roman 2026' % (0.5 * (dJ[0] + dJ[1])),
                     plot=dict(mode='timeseries', x_label='Year', y_label='Magnitude (Vega; J, H, Ks, W1, W2)', invert_y=True, legend_pos='bottom-left', series=series)))
files = [('photometry.csv', 'Archival magnitudes, Roman 2026 magnitudes in each survey\'s system, differences and calibration scatter (the plotted J, H, Ks points)'),
         ('neowise_visits.csv', 'NEOWISE visit means in W1 and W2 (the plotted mid-infrared points)'),
         ('neighbours.csv', 'Roman minus archive for the other stars within 60 arcsec'),
         ('orion_final.csv', 'All carried candidates of the Orion search with consensus label, known names and class'),
         ('orion_summary.json', 'Counts at every step, controls and injection efficiencies of the Orion search'),
         ('orion_cutflow.txt', 'Real against displaced-control counts at each veto'),
         ('orion_latent_control.txt', 'Latent-image positive control (bright stars, next exposure on the same pixel)'),
         ('orion_latent_AD_summary.csv', 'Latent-image test of every brightening candidate'),
         ('orion_novelty.csv', 'Literature and catalogue checks with their controls'),
         ('field_table.csv', 'Roman filters, dates, area, depth and bright limits of the field'),
         ('cutouts.json', 'Cutout list with exposure names'),
         ('RULES_2026-12-12.md', 'Search rules written before any large-amplitude object was looked at, with dated amendments'),
         ('run_all.sh', 'Command sequence'), ('make_tables.py', 'Tables of this page'), ('make_entry.py', 'Assembles this entry')]
files += [(os.path.basename(f), l) for f, l in [
    ('common.py', 'Shared settings, load gate'), ('vz.py', 'VizieR helper (CfA and IDIA mirrors) with query log'), ('arch.py', 'Archival catalogue loaders and quality cuts'),
    ('cmp.py', 'Master loading, beam sums, calibration helpers'), ('l2cut.py', 'Roman L2 cutouts by HTTP range requests'), ('hips.py', 'Archival image cutouts (CDS hips2fits)'), ('wise.py', 'NEOWISE light curves (IRSA TAP)'),
    ('01_fetch_l4.py', 'Roman L4 per-exposure catalogues'), ('02_fetch_arch.py', 'Archival catalogues'), ('03_master.py', 'Roman master source list and WCS fits'), ('04_known.py', 'SIMBAD and published lists'),
    ('05_calibrate.py', 'Blind differential calibration'), ('05a_saturation_check.py', 'Aggregate check of the SATURATED bit'), ('06_select.py', 'Selection, displaced controls, injections'),
    ('07_arch_vs_arch.py', 'Archive-against-archive control'), ('08_candidates.py', 'Vetoes for real and control runs'), ('09_triage.py', 'Pixel triage of disappearances and appearances'),
    ('10_sheet.py', 'Inspection sheets'), ('11_positive.py', 'Known-variable positive control'), ('12_epochs.py', 'Multi-epoch consensus'), ('13_latent.py', 'Latent-image predecessor test'),
    ('13a_latent_control.py', 'Latent-image positive control'), ('14_novelty.py', 'Literature checks with controls'), ('15_dcheck.py', 'Split-source check'), ('16_fieldtable.py', 'Field table'),
    ('17_summary.py', 'Summary and final table'), ('20_cutouts.py', 'Entry cutouts'), ('run_suite.py', 'Launcher of the selection runs'), ('gated.sh', 'Load-gated launcher'), ('lookup.py', 'Per-position lookup')]]
# ---- collect the attached files into code/
os.makedirs(D + 'code', exist_ok=True)
src = {'neighbours.csv': 'work/irvar/cand/orion_J0534580_neighbours.csv', 'orion_final.csv': 'work/irvar/cand/orion_final.csv', 'orion_summary.json': 'work/irvar/cand/orion_summary.json',
       'orion_cutflow.txt': 'work/irvar/cand/orion_cutflow.txt', 'orion_latent_control.txt': 'work/irvar/logs/latent_control_orion.log', 'orion_latent_AD_summary.csv': 'work/irvar/cand/orion_latent_AD2_summary.csv',
       'orion_novelty.csv': 'work/irvar/cand/orion_novelty.csv', 'field_table.csv': 'work/irvar/field_table.csv', 'RULES_2026-12-12.md': 'work/irvar/RULES_2026-12-12.md',
       'photometry.csv': D + 'photometry.csv', 'neowise_visits.csv': D + 'neowise_visits.csv', 'cutouts.json': D + 'cutouts.json', 'make_tables.py': D + 'make_tables.py', 'make_entry.py': D + 'make_entry.py'}
keep = []
for name, label in files:
    s = src.get(name, 'code/irvar/' + name)
    if os.path.exists(s):
        shutil.copy(s, D + 'code/' + name); keep.append((name, label))
    else: print('MISSING attachment, left out:', name)
front['reproduce'] = dict(command='sh %srun_all.sh' % F, files=[dict(path=F + a, label=b) for a, b in keep], repo=None,
                          data_inputs='Roman WFI program 1083 L4 per-exposure catalogues and L2 calibrated images (STScI public bucket, stpubdata/roman/public/1083); 2MASS (II/246), UKIDSS GCS DR9 (II/319), VISION (J/A+A/587/A153), VHS DR5 (II/367) and DENIS from VizieR; NEOWISE single-exposure photometry from IRSA; archival images through the CDS hips2fits service')
front['credit'] = dict(observed_by='Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1083 "CAR-916.5: Orion Nebula/Trapezium Cluster" (PI Christina Hedges), data processed and served by STScI/MAST; '
                                   '2MASS (UMass/IPAC), UKIDSS Galactic Clusters Survey (UKIRT/WFCAM), VISTA VISION (Meingast et al. 2016) and VISTA Hemisphere Survey (ESO/VISTA), DENIS, WISE/NEOWISE (NASA/IPAC), Gaia DR3 (ESA)',
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products',
                       found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1083 (Orion mosaic, F062, F106, F146, F158, F213), compared with 2MASS, UKIDSS GCS, VISION and VHS',
                     release='First public Roman commissioning release; catalogues and images read on 2026-12-12',
                     usage_rules='Public, non-proprietary data. Cutouts are derived from the public Roman L2 images and from public 2MASS and VISTA VHS images served by CDS.')
N = pd.read_csv('work/irvar/cand/orion_novelty.csv') if os.path.exists('work/irvar/cand/orion_novelty.csv') else None
nv = N[N.cid.astype(str).str.contains('J05345802')].iloc[0] if N is not None and len(N) else None
vfile = open('work/skydex_index/VERSION.txt').read().split('\n')
front['known_check'] = dict(date='2026-12-12', sources=[
    'SIMBAD (Harvard mirror TAP, cone 5 arcsec; control cone at V1118 Ori returned it): ' + (str(nv.simbad) if nv is not None else 'NOT RUN') + '. Eleven references; none reports a deep fading (reference list read from the SIMBAD tables)',
    'AAVSO VSX (VizieR B/vsx, CfA mirror; control returned V1118 Ori): [H97b] 10324, type TTS, I = 17.5 with an amplitude of 0.14 mag' if nv is not None and '10324' in str(nv.vsx) else 'AAVSO VSX: ' + (str(nv.vsx) if nv is not None else 'NOT RUN'),
    'Rice et al. 2015 (UKIRT JHK monitoring 2006 to 2008, VizieR J/AJ/150/132): variable, ranges 0.57, 0.36, 0.23 mag in J, H, K',
    'Park et al. 2021 (NEOWISE 2013 to 2020, VizieR J/ApJ/920/132): source M1354, "irregular", W2 range 1.37 mag',
    'Morales-Calderon et al. 2011 (YSOVAR, Spitzer 2009): listed with a light curve',
    'Gaia DR3 (VizieR I/355 and variable classification I/358): ' + (str(nv.gaia) + ' ; variable class: ' + str(nv.gaia_var_class) if nv is not None else 'NOT RUN'),
    'Transient Name Server, checked through the Fink broker mirror (cached tables for 2024 to 2026; control cone returned AT 2026amvp): ' + (str(nv.tns_fink_mirror) if nv is not None else 'NOT RUN'),
    'Skydex position index (%s): ' % '; '.join(v for v in vfile[:2] if v) + (str(nv.skydex) if nv is not None else 'NOT RUN'),
    'NOT CHECKED: Gaia Science Alerts (the alerts server timed out twice); Gaia DR3 epoch photometry; ZTF and ATLAS light curves (the star is G 20.5); CDS VizieR and SIMBAD main sites (down, mirrors used)'],
    result='A catalogued young star and known low-amplitude irregular variable. Its 2014 to 2018 mid-infrared fading is in the NEOWISE data and in the statistical catalogue of Park et al. (2021) but has not been discussed individually. No report of a near-infrared fading of 2 mag was found; the 2026 event is new data on a known variable, hence "confirmation".')
front['reported_to'] = 'not yet'
body = open(D + 'body.md').read()
open(D + ID + '.md', 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + body)
print('wrote', D + ID + '.md', 'attachments', len(keep))
