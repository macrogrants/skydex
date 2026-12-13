---
id: roman-program-1054-bulge-new-variable-candidates
name: 'Roman program 1054 bulge new periodic variable candidates from a night-2 F146 period search'
short_description: '1054 night-2 Roman-native period search: 3 pixel-vetted new periodic variable candidates'
claim: 'A Roman-native period search was run on program 1054 night-2 (2026-09-29/30) F146 light curves (108 units x 35 exposures, 2738641 varindex stars, mag 15.5-21.0) with the prior bulge detrending reused read-only, for periodic variables absent from the on-disk OGLE/VSX/VIVACE bulge catalogues. Rules were frozen on 2026-12-13 before any OGLE matching (Amendments A1-A2 recorded in the rules). A fine 1-harmonic and 2-harmonic grid (0.25-12 h) refit of the frozen screen (3020 stars) plus per-star 199-permutation scrambled false-alarm gates leaves 1051 candidate(s) passing all gates, 529 of them unknown to the on-disk catalogues at 1 arcsec; 3 capped pixel-vetted finalist(s) pass Level-2 pixel, saturation-proxy and preceding-exposure latent checks and are listed in the UNKNOWN-OBJECTS table with periods. No variable-star subclass is claimed for any candidate. Candidates already present in the earlier unvetted bycatch-A table are flagged as such and are not claimed as first discoveries.'
claim_type: candidate list
batch_count: 3
status: candidate
kind: bulge-new-variable-candidates
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-program-1054-bulge-new-variable-candidates/stage_counts.webp
  figure_caption: 'Stage counts: frozen screen, harmonic refit gates, scrambled-FAP gate, on-disk OGLE/VSX/VIVACE exclusion, and pixel PASS.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1054 (Galactic bulge), F146 night 2 2026-09-29/30 (primary) and night 1 2026-09-15/16 (consistency diagnostic)
- On-disk catalogues (read-only): work/bulge2/known_variables.csv (VSX, OGLE-OCVS, VIVACE, assembled 2026-12-11); earlier unvetted bycatch-A table flagged per candidate
summary_rows:
- label: 'searched varindex stars (night 2)'
  value: '2738641'
  dim: '108 units x 35 F146 exposures; frozen screen 3020 stars (Track S 1008 + Track H 2026, overlap 14)'
- label: 'pass all gates (incl. scrambled FAP)'
  value: '1051'
  dim: 'global scrambled coarse control in tables.txt (summary02)'
- label: 'unknown to on-disk catalogues'
  value: '529'
  dim: 'no known_variables row within 1 arcsec and no lpv/o3lpv row within 3 arcsec'
- label: 'pixel PASS headline candidates'
  value: '3'
  dim: 'cap 12 pixel-selected finalists; saturation tiers and latent test in tables'
- label: 'cuts frozen'
  value: '2026-12-13'
  dim: 'before OGLE matching; Amendments A1 (screen breadth, aggregates only) and A2 (cones scope)'
reproduce:
  command: sh findings/code/roman-program-1054-bulge-new-variable-candidates/run_all.sh
  files:
  - path: findings/code/roman-program-1054-bulge-new-variable-candidates/tables.txt
    label: 'Concatenated result tables: stage summaries, headline and failure tables, pixel results, cones log, injections'
  - path: findings/code/roman-program-1054-bulge-new-variable-candidates/run_all.sh
    label: 'Gated chain (1 worker, load<27): screen, refit, exclusion, night-1, pixel, cones, figures, entry'
  - path: findings/code/roman-program-1054-bulge-new-variable-candidates/01_screen.py
    label: 'Frozen Track S/H screen over all night-2 varindex stars'
  - path: findings/code/roman-program-1054-bulge-new-variable-candidates/02_refit.py
    label: 'Fine 1h/2h harmonic refit, pointing model, per-star scrambled FAP, global scramble control, injections'
  - path: findings/code/roman-program-1054-bulge-new-variable-candidates/03_exclude.py
    label: 'On-disk OGLE/VSX/VIVACE exclusion (unknown definition), bycatch-A overlap, VSX P<1d positive control'
  - path: findings/code/roman-program-1054-bulge-new-variable-candidates/02b_n1.py
    label: 'Night-1 fixed-period consistency diagnostic'
  - path: findings/code/roman-program-1054-bulge-new-variable-candidates/04_pixel.py
    label: 'Level-2 pixel vetting (cap 12) with saturation-proxy and latent predecessor checks'
  - path: findings/code/roman-program-1054-bulge-new-variable-candidates/05_cones.py
    label: 'Fresh VSX/SIMBAD/GaiaDR4-vari/Skydex disposition cones with per-service controls'
  - path: findings/code/roman-program-1054-bulge-new-variable-candidates/06_figs.py
    label: 'Stage-count, light-curve and stamp figures'
  - path: findings/code/roman-program-1054-bulge-new-variable-candidates/07_entry.py
    label: 'This entry generator'
  - path: findings/code/roman-program-1054-bulge-new-variable-candidates/calcut.py
    label: 'Level-2 cutout range-request reader (copied from earlier bulge pixel work)'
  - path: findings/code/roman-program-1054-bulge-new-variable-candidates/occ_common.py
    label: 'Range-request helpers'
  data_inputs: Roman program 1054 F146 light-curve products of the earlier bulge searches (night-2 varindex and night-1/night-2 light-curve matrices, read-only) detrended with the prior bulge code read-only; on-disk VSX/OGLE-OCVS/VIVACE tables (2026-12-11) for exclusion; public Level-2 cal images by range request for pixel vetting; fresh read-only TAP cones 2026-12-13 (see body)
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, program 1054 (public commissioning release)'
reported_to: not yet
---
# Roman program 1054 bulge new periodic variable candidates

## Headline UNKNOWN-OBJECTS table

Pixel-PASS candidates absent from the on-disk catalogues (rules frozen 2026-12-13). Periods are Roman night-2 harmonic-refit periods; no subclass is claimed. Candidates flagged in bycatch A were already listed in that earlier unvetted table (see Novelty); the new content here is the expanded harmonic search, scrambled-FAP gate, night-1 diagnostic, saturation tiers, pixel vetting and fresh cones applied uniformly.

| # | unit star | RA deg | Dec deg | F146 mag | tier | P h | model | amp frac | dchi | p_scr | night-1 | in bycatch A | nearest on-disk known |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | f0_n2_wfi04 3787 | 266.699122 | -29.313200 | 18.92 | CLEAN | 5.1627 | 1h | 0.099 | 3520 | 0.005 | N1_NOMATCH | yes | VIVACE 373174 (VIVACE, 25.51 arcsec) |
| 2 | f0_n2_wfi08 23121 | 266.970216 | -29.294117 | 19.07 | CLEAN | 4.9442 | 1h | 0.076 | 2745 | 0.005 | N1_INCONSISTENT | yes | VIVACE 431497 (VIVACE, 64.69 arcsec) |
| 3 | f3_n2_wfi02 20264 | 268.051246 | -29.284978 | 18.38 | CLEAN | 5.5088 | 1h | 0.111 | 2720 | 0.005 | N1_NOMATCH | yes | Gaia DR3 4056571253792042624 (VSX, 7.22 arcsec) |

## What was searched

Program 1054 F146 night 2 (2026-09-29/30): 108 field-detector units, 35 exposures each over about 5.0 h, 2,738,641 stars in the existing varindex product (mag 15.5-21.0). Detrending, masked-core epoch cleaning and errors reuse code/bulge (lcproc, 04_search.prepare, 04b_varindex.clean_f) read-only, with each star varindex sigma. Night 1 (2026-09-15/16, 10 exposures per unit over about 1.35 h, matrices on disk) is a fixed-period consistency diagnostic only (position-matched, phase free); no cross-gap phase coherence is claimed.

## Novelty (why this is not bulgecross, bulgevar4 or bycatch A)

- muse_bulgecross (PR908 draft) is a known-variable recovery census: its rules state unknowns are counted, never listed. It made no new-candidate list and no pixel vetting of unknowns.
- bulgevar4 (wave 12) was scoped as Gaia DR4 variability tables cross Roman verification; no folders or products exist on disk for it. This search is Roman-native: periods are measured in Roman data first, catalogues are used afterwards for exclusion and disposition.
- The earlier bulge bycatch A (code/bulge/16_bycatch.py, README) listed 584 uncatalogued short-period periodic stars from a night-2 coarse 1-harmonic grid with VSX/VIVACE 0.5 arcsec exclusion only, explicitly not individually vetted: no OGLE-OCVS exclusion, no per-star scrambled FAP, no night-1 check, no saturation tiers, no pixel vetting, no fresh cones. This entry expands (2-harmonic track, finer grid) and vets that material under frozen gates; the bycatch-A column flags overlap per candidate and no vetted bycatch member is presented as a first discovery.
- BLS eclipse (muse_eclipse) and single-dip (muse_occulters) searches are different observables and are out of scope here.

## Frozen gates (2026-12-13, before OGLE matching)

Screen: Track S = bycatch-A cuts verbatim (sin_dchi>=300, sin_rchi<=2.5, beats pointing model by >=100, P<=6 h, amp>=0.02, nvis=10, nbad<=2; 1008 stars). Track H prefilter (Amendment A1, aggregate counts only): strong visit-mean variability or near-threshold sinusoids beating the pointing model (2026 stars; union 3020). Refit: fine log grid 0.25-12 h, 180 points, 1-harmonic and 2-harmonic weighted fits. Candidate gates: claiming-model dchi>=300 (1h) or dchi2>=350 with dchi2-dchi1>=80 (2h); rchi<=2.5; headline period 0.25-6 h (6-12 h diagnostics only); semi-amplitude>=0.02; beats 5-level pointing model by >=100; per-star scrambled FAP from 199 exposure permutations (coarse grid) p<=0.01. Saturation tiers: mag<17.5 is saturation-risk (catalogue fluxes suspect below F146 17.5 in prior LMC/bulge lessons), mag>=17.5 clean; headline saturation-risk candidates require pixel PASS including no saturated-proxy pixel (central 7x7, >=900 DN/s) at maximum phase. Unknown: no on-disk known_variables row within 1.0 arcsec and no OGLE-OCVS lpv/o3lpv row within 3.0 arcsec.

## Real versus controls

```
varindex stars=2738641 units=108
vchi2 T99=564.245 T999=7351.489
TrackS pass=1008 TrackHpre pass=2026 (H1=846 H2=1180) union=3020 both=14
S: SATRISK mag<17.5=247 CLEAN mag>=17.5=761 mag<16=3 units=108
Hpre: SATRISK mag<17.5=759 CLEAN mag>=17.5=1267 mag<16=2 units=108
union: SATRISK mag<17.5=998 CLEAN mag>=17.5=2022 mag<16=5 units=108
screen.csv rows=3020
screen stars=3020 gate15 pass=1051 (1h=969 2h=82)
pass_all (incl p_scr<=0.01)=1051 1h=969 2h=82
global scrambled control (coarse gates 1-5): pass=0 of 3020 screen stars
gate15 track=H tier=CLEAN claim= n=1233 pass_all=0
gate15 track=H tier=CLEAN claim=1h n=1 pass_all=1
gate15 track=H tier=CLEAN claim=2h n=27 pass_all=27
gate15 track=H tier=SATRISK claim= n=695 pass_all=0
gate15 track=H tier=SATRISK claim=1h n=1 pass_all=1
gate15 track=H tier=SATRISK claim=2h n=55 pass_all=55
gate15 track=S tier=CLEAN claim= n=32 pass_all=0
gate15 track=S tier=CLEAN claim=1h n=729 pass_all=729
gate15 track=S tier=SATRISK claim= n=9 pass_all=0
gate15 track=S tier=SATRISK claim=1h n=238 pass_all=238
injections:
 P_in=0.5 amp_in=0.02 rec=4/15
 P_in=0.5 amp_in=0.05 rec=12/12
 P_in=0.5 amp_in=0.1 rec=12/12
 P_in=1.0 amp_in=0.02 rec=5/15
 P_in=1.0 amp_in=0.05 rec=11/12
 P_in=1.0 amp_in=0.1 rec=12/12
 P_in=2.0 amp_in=0.02 rec=5/12
 P_in=2.0 amp_in=0.05 rec=11/12
 P_in=2.0 amp_in=0.1 rec=12/12
 P_in=4.0 amp_in=0.02 rec=4/12
 P_in=4.0 amp_in=0.05 rec=11/12
 P_in=4.0 amp_in=0.1 rec=10/12
control VIVACE 375590: nearest dist=0.000 arcsec name=VIVACE 375590 src=VIVACE cls=EA/EB
control OGLE-BLG-LPV-253773: nearest dist=0.031 arcsec name=OGLE-BLG-LPV-253773 src=VSX cls=M
gate pass_all candidates=1051
unknown=529 known=522
unknown=False tier=CLEAN claim=1h n=283 bycatchA=282
unknown=False tier=CLEAN claim=2h n=26 bycatchA=0
unknown=False tier=SATRISK claim=1h n=158 bycatchA=157
unknown=False tier=SATRISK claim=2h n=55 bycatchA=0
unknown=True tier=CLEAN claim=1h n=447 bycatchA=447
unknown=True tier=CLEAN claim=2h n=1 bycatchA=0
unknown=True tier=SATRISK claim=1h n=81 bycatchA=81
unknown bycatchA overlap=528 of 529; unknown not in bycatchA=1
positive control VSX P<1d varindex-matched n=3331 in_screen=909 pass_all=375 frac_of_matched=0.113
TrackS screen stars in refit=1008 pass_all=967
```

Pixel vetting (cap 12, frozen selection: clean tier first, night-1 consistent first, claiming dchi descending, at most 2 per unit) uses Level-2 F146 cutouts at catalogue maximum/minimum epochs: PASS requires aperture(r=4 px)/catalogue aper04 in [0.5,1.6] and peak within 3 px at both phases, no saturated-proxy pixel at maximum, and the preceding-exposure latent test passed (same detector pixel 3x3 sum mag<17 flags suspect). Pixel-selected failures:

| unit star | RA | Dec | mag | tier | P h | night-1 | pixel fail reasons |
|---|---|---|---|---|---|---|---|
| f0_n2_wfi03 24804 | 266.804250 | -28.931944 | 20.63 | CLEAN | 3.1394 | N1_NOMATCH | max_ratio;min_ratio |
| f0_n2_wfi10 57565 | 266.549623 | -29.122063 | 20.01 | CLEAN | 5.8780 | N1_INCONSISTENT | max_ratio;min_ratio |
| f0_n2_wfi05 38114 | 266.896319 | -29.144781 | 20.66 | CLEAN | 5.7523 | N1_NOMATCH | max_ratio;min_ratio |
| f0_n2_wfi05 28124 | 266.788091 | -29.196130 | 20.09 | CLEAN | 4.5344 | N1_NOMATCH | max_ratio;min_ratio |
| f0_n2_wfi08 43176 | 266.951253 | -29.337921 | 20.52 | CLEAN | 4.6336 | N1_NOMATCH | max_ratio;min_ratio |
| f0_n2_wfi13 21406 | 266.312814 | -29.063863 | 17.52 | CLEAN | 3.6526 | N1_INCONSISTENT | satproxy_max |
| f1_n2_wfi17 7236 | 267.176912 | -29.881602 | 17.90 | CLEAN | 3.8974 | N1_NOMATCH | satproxy_max |
| f4_n2_wfi02 12202 | 268.393305 | -28.904670 | 17.56 | CLEAN | 4.5344 | N1_NOMATCH | satproxy_max |
| f0_n2_wfi11 2367 | 266.514635 | -29.009903 | 17.60 | CLEAN | 4.5344 | N1_NOMATCH | max_peak;min_peak |

## Fresh disposition cones (2026-12-13)

Each service was controlled first (a service whose control failed is recorded NOT CHECKED in tables.txt / cones_log): VSX via VizieR TAP (control OGLE-BLG-ECL-172899), SIMBAD via CDS/Harvard TAP (control cone in the bulge field), Gaia DR4 via ESA TAP (gaiadr4.gaia_source cone, then DR4 vari tables by source_id, since the vari tables are source_id-keyed), and the Skydex index via match.py at 10 arcsec. Radius 5 arcsec for VSX/SIMBAD/Gaia cones. Per-candidate results:

- f0_n2_wfi03 24804 (pixel_pass=False): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: gaia_source 3 row(s); vari tables containing a cone source_id: none
- f0_n2_wfi10 57565 (pixel_pass=False): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: no gaiadr4.gaia_source within 5 arcsec
- f0_n2_wfi05 38114 (pixel_pass=False): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: no gaiadr4.gaia_source within 5 arcsec
- f0_n2_wfi05 28124 (pixel_pass=False): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: gaia_source 2 row(s); vari tables containing a cone source_id: {'gaiadr4.vari_classifier_result': [4057278686244980352], 'gaiadr4.vari_summary': [4057278686244980352]}
- f0_n2_wfi08 43176 (pixel_pass=False): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: gaia_source 2 row(s); vari tables containing a cone source_id: none
- f0_n2_wfi04 3787 (pixel_pass=True): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: no gaiadr4.gaia_source within 5 arcsec
- f0_n2_wfi13 21406 (pixel_pass=False): SIMBAD: CXOU J174514.9-290347 sep=2.7 X VSX: NOT CHECKED (VSX control failed) GaiaDR4: gaia_source 1 row(s); vari tables containing a cone source_id: {'gaiadr4.vari_classifier_result': [4057479901167351936], 'gaiadr4.vari_summary': [4057479901167351936]}
- f1_n2_wfi17 7236 (pixel_pass=False): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: gaia_source 4 row(s); vari tables containing a cone source_id: {'gaiadr4.vari_classifier_result': [4057182070956066688], 'gaiadr4.vari_summary': [4057182070956066688, 4057182036593779200, 4057182036590523520]}
- f4_n2_wfi02 12202 (pixel_pass=False): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: gaia_source 20 row(s); vari tables containing a cone source_id: {'gaiadr4.vari_classifier_result': [4056607610536187904, 4056607507456968448, 4056607610594866560, 4056607606208525440, 4056607610602785024, 4056607610536187904, 4056607610602785024], 'gaiadr4.vari_summary': [4056607610536187904, 4056607610536188160, 4056607610594866560, 4056607507456968448, 4056607507456978944, 4056607610537219584, 4056607610602785024, 4056607606208525440]}
- f0_n2_wfi08 23121 (pixel_pass=True): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: gaia_source 1 row(s); vari tables containing a cone source_id: none
- f3_n2_wfi02 20264 (pixel_pass=True): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: gaia_source 8 row(s); vari tables containing a cone source_id: {'gaiadr4.vari_classifier_result': [4056571464075491840, 4056571464136962304, 4056571257916869760, 4056571464073312512, 4056571257916869760], 'gaiadr4.vari_summary': [4056571257916869760, 4056571464073312512, 4056571464074886656, 4056571464136962304, 4056571464075491840, 4056571464073312384]}
- f0_n2_wfi11 2367 (pixel_pass=False): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: no gaiadr4.gaia_source within 5 arcsec

## Limits and not checked

- Periods above 6 h, BLS eclipse shapes, single dips/flares and two-epoch-only variables are out of scope; a candidate period is a night-2 (about 5 h span) harmonic period with alias/harmonic ambiguity recorded in tables.txt, not a monitored ephemeris.
- Night 1 spans only about 1.35 h with trailed first exposures removed by the prior quality cuts; its flag is a consistency diagnostic, not confirmation and not a veto (printed per candidate).
- Saturation-risk tier (mag<17.5) catalogue amplitudes are suspect; tier is printed per candidate and pixel saturation-proxy results are in tables.txt.
- Crowded blends (nn_distance) are recorded in tables.txt; a pixel PASS at 0.11 arcsec pixels does not exclude a sub-pixel blend, and no subclass (eclipsing, RR Lyrae, delta Scuti, rotational) is claimed from single-filter 5 h data.
- Services whose control or query failed on 2026-12-13 are recorded as NOT CHECKED per candidate in tables.txt; the offline validator does not test external catalogues. Nothing was submitted to any catalogue or index.

## Artefacts in this folder

- findings/assets/roman-program-1054-bulge-new-variable-candidates/stage_counts.webp
- findings/assets/roman-program-1054-bulge-new-variable-candidates/finalist_lightcurves.webp
- findings/assets/roman-program-1054-bulge-new-variable-candidates/finalist_stamps.webp
- findings/code/roman-program-1054-bulge-new-variable-candidates/tables.txt
