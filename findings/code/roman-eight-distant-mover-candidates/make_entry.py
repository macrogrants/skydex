"""Assemble the Skydex entry for the eight moving-object candidates from body.md and candidates.csv.
usage (from the project root): python skydex/movers8/make_entry.py"""
import yaml, pandas as pd
ID = 'roman-eight-distant-mover-candidates'
c = pd.read_csv('skydex/movers8/candidates.csv').set_index('id')
R = {'MOV-1049-A': 12, 'MOV-1049-B': 44, 'MOV-1020-A': 42.5, 'MOV-1020-B': 46, 'MOV-1020-C': 41, 'MOV-1020-D': 48, 'MOV-1020-E': 39.6, 'MOV-1020-F': 34.6}   # mid-points of the favoured ranges
lead = 'MOV-1020-E'
A = 'findings/assets/%s/' % ID
lab = {'MOV-1049-A': 'COSMOS 2026-12-08, 6 exposures', 'MOV-1049-B': 'COSMOS 2026-11-12, 8 exposures', 'MOV-1020-A': '2026-11-29, 12 exposures', 'MOV-1020-B': '2026-11-29, 6 exposures',
       'MOV-1020-C': '2026-11-29, 6 exposures', 'MOV-1020-D': '2026-11-29, 6 exposures', 'MOV-1020-E': '2026-09-15, 24 exposures', 'MOV-1020-F': '2026-09-15, 24 exposures'}
order = ['MOV-1020-E', 'MOV-1020-F', 'MOV-1020-A', 'MOV-1020-B', 'MOV-1020-C', 'MOV-1020-D', 'MOV-1049-A', 'MOV-1049-B']
cut = []
for i in order:
    cut.append(dict(src=A + i.lower() + '_track.webp', label='%s · stack along the track · %s' % (i, lab[i])))
    cut.append(dict(src=A + i.lower() + '_ref.webp', label='%s · same sky positions at other times, same stretch' % i))
front = dict(
    id=ID, name='Eight distant moving-object candidates in Roman fields not searched before', batch_count=8,
    short_description='Eight faint slow-moving points in Roman images of COSMOS and of seven unsearched ecliptic stares, each on one short arc',
    claim='Eight uncatalogued point sources of AB 24.2 to 25.5 (F158) move at 1.3 to 3.0 arcsec per hour in Roman WFI programs 1049 (COSMOS) and 1020 (seven stares not covered by the published search), each detected at pixel level in every one of its 6 to 24 covering exposures and absent at other times; single-visit orbit fits exclude main-belt orbits and favour 32 to 51 au for seven and 7 to 18 au for one, but no arc exceeds 7.7 hours and no distance is measured.',
    claim_type='new discovery', status='candidate', kind='trans-neptunian-object-candidates', moving=True,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='solar-orbit',
    images=dict(cutouts=cut, cutout_label='Roman WFI · medians of calibrated-image cutouts, detector frame (not north-up) · 6.7 arcsec across', fov_arcsec=6.7, scale_label='1" (9 Roman pixels)'),
    coords=dict(ra_deg=float(c.ra[lead]), dec_deg=float(c.dec[lead]), epoch_mjd=61298.5024),
    identifiers=['MOV-1020-E (lead, own label)', 'MOV-1020-A … MOV-1020-F and MOV-1049-A, MOV-1049-B (own labels, see candidates.csv)'],
    summary_rows=[
        dict(label='candidates', value='8, AB 24.2 to 25.5 in F158', dim='2 in COSMOS (program 1049), 6 in program 1020'),
        dict(label='motion', value='1.3 to 3.0 arcsec/h', dim='as seen from Roman; arcs 24 min to 7.65 h, one visit each'),
        dict(label='pixel detections', value='every covering exposure', dim='6 to 24 exposures each; nothing at other times above 2.4 sigma'),
        dict(label='favoured distance', value='32 to 51 au for seven; 7 to 18 au for one', dim='inferred from orbit fits; main-belt orbits excluded'),
        dict(label='not excluded', value='retrograde or very eccentric nearer orbits', dim='single short arcs'),
        dict(label='positive controls', value='56 of 57 published tracks; 4 known objects; CT1', dim='recovered blind')],
    viewer_data=dict(export_pill='8 distant mover candidates · Roman WFI · single-visit arcs', default_r_au=41,
                     dots=[[round(float(c.ra[i]), 5), round(float(c.dec[i]), 5), R[i]] for i in order]))
F = 'findings/code/%s/' % ID
files = [('candidates.csv', 'The eight candidates: position, motion, brightness, pixel checks, orbit ranges, known-object checks'),
         ('detections.csv', 'Every detection: time, filter, detector, position, flux, flags, Roman position'),
         ('RULES_preregistered_2026-12-11.txt', 'Search rules written before survivors were examined, with dated amendments'),
         ('counts_by_stare_S5.csv', 'Real against shuffled, displaced and mirrored controls for every stare'),
         ('external_1020_recovery.csv', 'Blind recovery of the 57 published program 1020 tracks'),
         ('known_slow_recovery.csv', 'Known objects from JPL (Roman-centred) and whether they were recovered'),
         ('fullfit_summary.csv', 'Orbit-class ranges from full-astrometry fits for every vetted mover'),
         ('itf_check.csv', 'Minor Planet Center isolated-tracklet file check'),
         ('stares.csv', 'The stares: position, dates, exposures, filters'),
         ('trojan_geometry.csv', 'Where the planets\' Trojan regions were as seen from Roman'),
         ('observer_offset_test.txt', 'The 116 km offset between metadata and JPL spacecraft positions'),
         ('euclid_cosmos_link_check.txt', 'Test of links between the COSMOS candidates and the 18 Euclid objects of 2024 on Skydex'),
         ('run_all.sh', 'Command sequence'), ('make_assets.py', 'Cutouts and tables for this page'), ('make_entry.py', 'Assembles this entry'),
         ('mlib.py', 'Search library'), ('l2lib.py', 'Roman position and Roman-centred predictions'), ('orbfit.py', 'N-body orbit fitting'),
         ('01_rank_fields.py', 'Rank programs for a mover search'), ('02_fetch.py', 'Download catalogues'), ('03_define_stares.py', 'Define stares'), ('04_search.py', 'Linking search and controls'),
         ('05_known.py', 'Known objects'), ('06_vet_pixels.py', 'Forced photometry and cutouts'), ('07_orbits.py', 'Orbit ranges'), ('08_external.py', 'Published-track recovery'),
         ('09_candidate_tables.py', 'Candidate tables'), ('10_block_tests.py', 'Time-block tests'), ('11_summary.py', 'Counts'), ('12_trojans.py', 'Trojan geometry and classification'),
         ('13_itf.py', 'Isolated-tracklet check'), ('14_displaced.py', 'Displaced-track stacks'), ('15_fullfit.py', 'Full-astrometry fits'), ('16_final_tables.py', 'Final tables'),
         ('17_observer_offset.py', 'Observer-position test'), ('18_candidate_summary.py', 'Candidate summary')]
front['reproduce'] = dict(command='sh %srun_all.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI program 1049 (RAPID CAR-198 Implementation; COSMOS; 2026-10-24, 11-12, 12-08) and program 1020 (CAR-168: Backgrounds; 20 stares, 2026-09-15 to 2026-11-29): L4 per-exposure catalogues and L2 calibrated images, public bucket s3://stpubdata/roman/public/ (anonymous HTTPS), as listed on 2026-12-11. JPL small-body identification and Horizons; Minor Planet Center isolated-tracklet file.')
front['credit'] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 'CAR-168: Backgrounds' (PI Thomas Barclay) and 1049 'RAPID CAR-198 Implementation' (PI Jacob Jencson); data processed and served by the Roman Science Operations Center at STScI (MAST).",
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products', found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, programs 1020 and 1049', release='First public commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'JPL small-body identification computed for Roman\'s own position at each stare (queried 20:15 to 20:58 UT): no known object within 600 arcsec with a rate within 0.5 arcsec/h of any candidate; the nearest in rate are 18 to 70 arcmin away. The same query recovers the four known Kuiper belt objects in the fields',
    'Minor Planet Center isolated-tracklet file (fetched 20:17 UT): no observation within 1.5 degrees and 30 days of any candidate',
    'Skydex position index (commit 0955318): no moving-object entry within 0.5 degrees of the six program 1020 candidates. In COSMOS, the 18 Euclid objects of 2024 (euclid-dr1-cosmos-18-tnos) were tested for links: those at matching distances have moved 2 to 3.5 degrees and left the field, and the only ones whose motion could bring them to the candidates lie at 49 au or more, beyond the candidates\' ranges. The two candidates are 0.12 and 0.70 degrees from our own CT1 on the same dates and are different objects',
    'Published Roman program 1020 tracks (roman-1020-kbo-candidates): none of the eight is in the list; the six program 1020 candidates are in stares that search did not cover',
    'Skydex checker on the lead position (MOV-1020-E): IMCCE SkyBoT (geocentric) lists one object within its radius, the main-belt asteroid 2008 AC150 at 314 arcsec, V 22.5, about four magnitudes brighter than the candidate; ALeRCE lists two single-detection ZTF alerts 14 arcsec away, far brighter than the candidate could be',
    'NOT CHECKED: the Minor Planet Center MPChecker; links to isolated tracklets from earlier seasons; Rubin alerts along the tracks'],
    result='No known object and no earlier report matches any of the eight in the lists checked.')
front['reported_to'] = 'not yet'
open('skydex/movers8/%s.md' % ID, 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open('skydex/movers8/body.md').read())
print(len(front['short_description']), len(cut), front['coords'])
