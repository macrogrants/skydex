---
id: roman-orion-j05345802-deep-dimming
name: 2MASS J05345802-0537587
short_description: A young star in Orion two magnitudes fainter in Roman 2026 infrared images than in four surveys from 2000 to 2014
claim: The disc-bearing young star 2MASS J05345802-0537587 in Orion A was 2.0 to 2.3 mag fainter in J, 1.6 to 1.8 mag in H and 1.0 to 1.2 mag in Ks in Roman images of 2026-10-08 than in 2MASS (2000), UKIDSS
  (2005), VISION (2013) and VHS (2014), which agree with one another to 0.2 mag. The fading is deeper at shorter wavelengths, as extra dust in front of the star would make it. The star is a known irregular
  variable (range 0.6 mag in J in 2006 to 2008, and a mid-infrared fading in 2014 to 2018 in NEOWISE); a near-infrared fading of this depth has not been reported for it.
claim_type: confirmation
status: candidate
kind: young-star-deep-dimming-event
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-orion-j05345802-deep-dimming/vhs_j.webp
    label: VISTA VHS J · 2014-10-25 · target at centre, comparison star 17" to the north-east
  - src: findings/assets/roman-orion-j05345802-deep-dimming/roman_f106.webp
    label: 'Roman WFI F106 · 2026-10-08 · same field: the target has faded, the comparison star has not'
  - src: findings/assets/roman-orion-j05345802-deep-dimming/tmass_j.webp
    label: 2MASS J · 2000-11-24
  - src: findings/assets/roman-orion-j05345802-deep-dimming/vhs_k.webp
    label: VISTA VHS Ks · 2014-10-25
  - src: findings/assets/roman-orion-j05345802-deep-dimming/roman_f213.webp
    label: Roman WFI F213 · 2026-10-08
  cutout_label: N up, E left, 40 arcsec across, target at the centre
  crosshair: true
  fov_arcsec: 40.0
  scale_label: 40" (about 16,000 au at 400 pc)
coords:
  ra_deg: 83.74176
  dec_deg: -5.633009
  epoch_mjd: 61321.5
identifiers:
- 2MASS J05345802-0537587
- Gaia DR3 3017251054138574080
- '[MGM2012] 1354'
- '[H97b] 10324'
- VISION J05345802-0537587
- WISEA J053458.01-053758.6
summary_rows:
- label: fading in J
  value: 2.0 to 2.3 mag
  dim: Roman 2026.77 against 2MASS, UKIDSS, VISION, VHS (J 14.65 to 14.81 then, 16.85 to 17.02 now)
- label: fading in H, Ks
  value: 1.6 to 1.8, 1.0 to 1.2 mag
  dim: Y band 2.7 mag (UKIDSS 2005); deeper at shorter wavelengths
- label: calibration scatter
  value: 0.03 to 0.06 mag
  dim: 'comparison stars of the same brightness; neighbours within 60": median +0.04, rms 0.14 mag'
- label: Roman magnitudes (AB)
  value: F106 18.79, F158 17.04, F213 16.27
  dim: F062 23.35, F146 17.38; three exposures per filter, 2026-10-08
- label: earlier variability
  value: 0.6 mag in J (2006 to 2008)
  dim: Rice et al. 2015; NEOWISE W1 fell 1.8 mag in 2014.7 to 2018.7 and recovered
- label: extra extinction (inferred)
  value: about 8 to 10 mag in V
  dim: if interstellar-type dust and an unchanged star
viewer_data:
  export_pill: J faded 2.2 mag · 2MASS to VHS against Roman 2026
  plot:
    mode: timeseries
    x_label: Year
    y_label: Magnitude (Vega; J, H, Ks, W1, W2)
    invert_y: true
    legend_pos: bottom-left
    series:
    - label: J (archives, then Roman 2026)
      style: points
      color: '#2563eb'
      points:
      - - 2000.898
        - 14.699
        - 0.032
      - - 2005.892
        - 14.649
        - 0.02
      - - 2012.982
        - 14.716
        - 0.02
      - - 2014.814
        - 14.807
        - 0.02
      - - 2026.769
        - 16.915
        - 0.065
    - label: H (archives, then Roman 2026)
      style: points
      color: '#16a34a'
      points:
      - - 2000.898
        - 13.569
        - 0.035
      - - 2005.892
        - 13.642
        - 0.02
      - - 2013.117
        - 13.685
        - 0.02
      - - 2026.769
        - 15.329
        - 0.059
    - label: Ks (archives, then Roman 2026)
      style: points
      color: '#dc2626'
      points:
      - - 2000.898
        - 13.008
        - 0.021
      - - 2005.892
        - 13.018
        - 0.02
      - - 2012.758
        - 13.227
        - 0.02
      - - 2014.814
        - 13.126
        - 0.02
      - - 2026.769
        - 14.236
        - 0.05
    - label: NEOWISE W1 (visit means)
      style: points
      color: '#9333ea'
      points:
      - - 2010.183
        - 12.806000000000001
        - 0.043075287309153144
      - - 2010.706
        - 12.601
        - 0.05744484534238259
      - - 2014.191
        - 13.036
        - 0.020434284915308427
      - - 2014.717
        - 13.749
        - 0.040481407067712166
      - - 2015.176
        - 13.134
        - 0.03180903764707537
      - - 2015.708
        - 13.781
        - 0.0881797028799711
      - - 2016.159
        - 14.448
        - 0.10943376992500986
      - - 2016.705
        - 14.618
        - 0.18824331121632737
      - - 2017.158
        - 13.563
        - 0.089896368124482
      - - 2017.71
        - 13.681999999999999
        - 0.06253800414406734
      - - 2018.136
        - 14.3045
        - 0.12249714735907566
      - - 2018.707
        - 13.952
        - 0.12847691583017784
      - - 2019.139
        - 13.308499999999999
        - 0.05056376439720142
      - - 2019.705
        - 12.88
        - 0.05605532277175257
      - - 2020.136
        - 12.682
        - 0.03437684774540153
      - - 2020.709
        - 12.786000000000001
        - 0.04055960592329596
      - - 2021.134
        - 12.929
        - 0.0415976785879371
      - - 2021.706
        - 12.802
        - 0.04265159386934981
      - - 2022.138
        - 12.882
        - 0.02
      - - 2022.704
        - 12.9855
        - 0.06342318188170627
      - - 2023.135
        - 12.937000000000001
        - 0.05143535709602843
      - - 2023.709
        - 13.047
        - 0.07017028350283828
      - - 2024.141
        - 12.919
        - 0.08898092740681487
    - label: NEOWISE W2 (visit means)
      style: points
      color: '#f59e0b'
      points:
      - - 2010.183
        - 12.042000000000002
        - 0.023085271252957063
      - - 2010.706
        - 12.121
        - 0.02
      - - 2014.191
        - 12.268
        - 0.02
      - - 2014.717
        - 12.7225
        - 0.025141418199674182
      - - 2015.176
        - 12.228
        - 0.02
      - - 2015.708
        - 12.848
        - 0.05319642845154176
      - - 2016.159
        - 13.232
        - 0.061040116590102673
      - - 2016.705
        - 13.036
        - 0.05696018420821716
      - - 2017.158
        - 12.407
        - 0.02
      - - 2017.71
        - 12.632
        - 0.030287217462177874
      - - 2018.136
        - 12.841000000000001
        - 0.02
      - - 2018.707
        - 12.878
        - 0.23142446038437148
      - - 2019.139
        - 12.338000000000001
        - 0.02
      - - 2019.705
        - 12.149
        - 0.05246884113396088
      - - 2020.136
        - 11.8245
        - 0.02
      - - 2020.709
        - 12.131
        - 0.02468154313304929
      - - 2021.134
        - 12.144
        - 0.02
      - - 2021.706
        - 12.068000000000001
        - 0.02
      - - 2022.138
        - 12.082
        - 0.02
      - - 2022.704
        - 12.1645
        - 0.02
      - - 2023.135
        - 12.231
        - 0.02
      - - 2023.709
        - 12.351500000000001
        - 0.02
      - - 2024.141
        - 12.172
        - 0.02
reproduce:
  command: sh findings/code/roman-orion-j05345802-deep-dimming/run_all.sh
  files:
  - path: findings/code/roman-orion-j05345802-deep-dimming/photometry.csv
    label: Archival magnitudes, Roman 2026 magnitudes in each survey's system, differences and calibration scatter (the plotted J, H, Ks points)
  - path: findings/code/roman-orion-j05345802-deep-dimming/neowise_visits.csv
    label: NEOWISE visit means in W1 and W2 (the plotted mid-infrared points)
  - path: findings/code/roman-orion-j05345802-deep-dimming/neighbours.csv
    label: Roman minus archive for the other stars within 60 arcsec
  - path: findings/code/roman-orion-j05345802-deep-dimming/orion_final.csv
    label: All carried candidates of the Orion search with consensus label, known names and class
  - path: findings/code/roman-orion-j05345802-deep-dimming/orion_summary.json
    label: Counts at every step, controls and injection efficiencies of the Orion search
  - path: findings/code/roman-orion-j05345802-deep-dimming/orion_cutflow.txt
    label: Real against displaced-control counts at each veto
  - path: findings/code/roman-orion-j05345802-deep-dimming/orion_latent_control.txt
    label: Latent-image positive control (bright stars, next exposure on the same pixel)
  - path: findings/code/roman-orion-j05345802-deep-dimming/orion_latent_AD_summary.csv
    label: Latent-image test of every brightening candidate
  - path: findings/code/roman-orion-j05345802-deep-dimming/orion_novelty.csv
    label: Literature and catalogue checks with their controls
  - path: findings/code/roman-orion-j05345802-deep-dimming/field_table.csv
    label: Roman filters, dates, area, depth and bright limits of the field
  - path: findings/code/roman-orion-j05345802-deep-dimming/cutouts.json
    label: Cutout list with exposure names
  - path: findings/code/roman-orion-j05345802-deep-dimming/RULES_2026-12-12.md
    label: Search rules written before any large-amplitude object was looked at, with dated amendments
  - path: findings/code/roman-orion-j05345802-deep-dimming/run_all.sh
    label: Command sequence
  - path: findings/code/roman-orion-j05345802-deep-dimming/make_tables.py
    label: Tables of this page
  - path: findings/code/roman-orion-j05345802-deep-dimming/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-orion-j05345802-deep-dimming/common.py
    label: Shared settings, load gate
  - path: findings/code/roman-orion-j05345802-deep-dimming/vz.py
    label: VizieR helper (CfA and IDIA mirrors) with query log
  - path: findings/code/roman-orion-j05345802-deep-dimming/arch.py
    label: Archival catalogue loaders and quality cuts
  - path: findings/code/roman-orion-j05345802-deep-dimming/cmp.py
    label: Master loading, beam sums, calibration helpers
  - path: findings/code/roman-orion-j05345802-deep-dimming/l2cut.py
    label: Roman L2 cutouts by HTTP range requests
  - path: findings/code/roman-orion-j05345802-deep-dimming/hips.py
    label: Archival image cutouts (CDS hips2fits)
  - path: findings/code/roman-orion-j05345802-deep-dimming/wise.py
    label: NEOWISE light curves (IRSA TAP)
  - path: findings/code/roman-orion-j05345802-deep-dimming/01_fetch_l4.py
    label: Roman L4 per-exposure catalogues
  - path: findings/code/roman-orion-j05345802-deep-dimming/02_fetch_arch.py
    label: Archival catalogues
  - path: findings/code/roman-orion-j05345802-deep-dimming/03_master.py
    label: Roman master source list and WCS fits
  - path: findings/code/roman-orion-j05345802-deep-dimming/04_known.py
    label: SIMBAD and published lists
  - path: findings/code/roman-orion-j05345802-deep-dimming/05_calibrate.py
    label: Blind differential calibration
  - path: findings/code/roman-orion-j05345802-deep-dimming/05a_saturation_check.py
    label: Aggregate check of the SATURATED bit
  - path: findings/code/roman-orion-j05345802-deep-dimming/06_select.py
    label: Selection, displaced controls, injections
  - path: findings/code/roman-orion-j05345802-deep-dimming/07_arch_vs_arch.py
    label: Archive-against-archive control
  - path: findings/code/roman-orion-j05345802-deep-dimming/08_candidates.py
    label: Vetoes for real and control runs
  - path: findings/code/roman-orion-j05345802-deep-dimming/09_triage.py
    label: Pixel triage of disappearances and appearances
  - path: findings/code/roman-orion-j05345802-deep-dimming/10_sheet.py
    label: Inspection sheets
  - path: findings/code/roman-orion-j05345802-deep-dimming/11_positive.py
    label: Known-variable positive control
  - path: findings/code/roman-orion-j05345802-deep-dimming/12_epochs.py
    label: Multi-epoch consensus
  - path: findings/code/roman-orion-j05345802-deep-dimming/13_latent.py
    label: Latent-image predecessor test
  - path: findings/code/roman-orion-j05345802-deep-dimming/13a_latent_control.py
    label: Latent-image positive control
  - path: findings/code/roman-orion-j05345802-deep-dimming/14_novelty.py
    label: Literature checks with controls
  - path: findings/code/roman-orion-j05345802-deep-dimming/15_dcheck.py
    label: Split-source check
  - path: findings/code/roman-orion-j05345802-deep-dimming/16_fieldtable.py
    label: Field table
  - path: findings/code/roman-orion-j05345802-deep-dimming/17_summary.py
    label: Summary and final table
  - path: findings/code/roman-orion-j05345802-deep-dimming/20_cutouts.py
    label: Entry cutouts
  - path: findings/code/roman-orion-j05345802-deep-dimming/run_suite.py
    label: Launcher of the selection runs
  - path: findings/code/roman-orion-j05345802-deep-dimming/gated.sh
    label: Load-gated launcher
  - path: findings/code/roman-orion-j05345802-deep-dimming/lookup.py
    label: Per-position lookup
  repo: null
  data_inputs: Roman WFI program 1083 L4 per-exposure catalogues and L2 calibrated images (STScI public bucket, stpubdata/roman/public/1083); 2MASS (II/246), UKIDSS GCS DR9 (II/319), VISION (J/A+A/587/A153),
    VHS DR5 (II/367) and DENIS from VizieR; NEOWISE single-exposure photometry from IRSA; archival images through the CDS hips2fits service
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1083 "CAR-916.5: Orion Nebula/Trapezium Cluster" (PI Christina Hedges), data processed and served by STScI/MAST;
    2MASS (UMass/IPAC), UKIDSS Galactic Clusters Survey (UKIRT/WFCAM), VISTA VISION (Meingast et al. 2016) and VISTA Hemisphere Survey (ESO/VISTA), DENIS, WISE/NEOWISE (NASA/IPAC), Gaia DR3 (ESA)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1083 (Orion mosaic, F062, F106, F146, F158, F213), compared with 2MASS, UKIDSS GCS, VISION and VHS
  release: First public Roman commissioning release; catalogues and images read on 2026-12-12
  usage_rules: Public, non-proprietary data. Cutouts are derived from the public Roman L2 images and from public 2MASS and VISTA VHS images served by CDS.
known_check:
  date: '2026-12-12'
  sources:
  - 'SIMBAD (Harvard mirror TAP, cone 5 arcsec; control cone at V1118 Ori returned it): 2MASS J05345802-0537587 [Y*O] 0.0" refs=11. Eleven references; none reports a deep fading (reference list read from
    the SIMBAD tables)'
  - 'AAVSO VSX (VizieR B/vsx, CfA mirror; control returned V1118 Ori): [H97b] 10324, type TTS, I = 17.5 with an amplitude of 0.14 mag'
  - 'Rice et al. 2015 (UKIRT JHK monitoring 2006 to 2008, VizieR J/AJ/150/132): variable, ranges 0.57, 0.36, 0.23 mag in J, H, K'
  - 'Park et al. 2021 (NEOWISE 2013 to 2020, VizieR J/ApJ/920/132): source M1354, "irregular", W2 range 1.37 mag'
  - 'Morales-Calderon et al. 2011 (YSOVAR, Spitzer 2009): listed with a light curve'
  - 'Gaia DR3 (VizieR I/355 and variable classification I/358): DR3 3017251054138574080 G=20.484587 plx=+- pm= RUWE= var=NOT_AVAILABLE ; variable class: none'
  - 'Transient Name Server, checked through the Fink broker mirror (cached tables for 2024 to 2026; control cone returned AT 2026amvp): 0 within 10 arcsec; nearest AT 2024ash at 429.6 arcsec'
  - 'Skydex position index (skydex commit: 901c0603ed23184a35b0c01d5303fbd49724cc23 2026-12-12T17:29:27Z; findings: 600): none within 10 arcsec (nearest 39 arcsec)'
  - 'NOT CHECKED: Gaia Science Alerts (the alerts server timed out twice); Gaia DR3 epoch photometry; ZTF and ATLAS light curves (the star is G 20.5); CDS VizieR and SIMBAD main sites (down, mirrors used)'
  result: A catalogued young star and known low-amplitude irregular variable. Its 2014 to 2018 mid-infrared fading is in the NEOWISE data and in the statistical catalogue of Park et al. (2021) but has not
    been discussed individually. No report of a near-infrared fading of 2 mag was found; the 2026 event is new data on a known variable, hence "confirmation".
reported_to: not yet
---

## Evidence
- **Four archival surveys agree with each other and disagree with Roman.** 2MASS (2000.9), UKIDSS GCS (2005.9), VISTA VISION (2012.8 to 2013.1) and VISTA VHS (2014.8) give J = 14.65 to 14.81, H = 13.57 to 13.69 and Ks = 13.01 to 13.23 for this star. The Roman images of 2026-10-08, transformed into each survey's own photometric system, give J = 16.85 to 17.02, H = 15.28 to 15.41 and Ks = 14.21 to 14.27. Every one of the eleven comparisons (four surveys, three bands, VHS has no H) shows a fading, by 2.0 to 2.3 mag in J, 1.6 to 1.8 mag in H and 1.0 to 1.2 mag in Ks; against the UKIDSS Y band the fading is 2.7 mag.
- **The comparison is differential.** Roman fluxes were not put on an absolute scale. For each survey and band a colour-term transformation from the Roman filters was fitted on stars in common, and a local zero point was taken from the 50 nearest non-variable stars. The scatter of comparison stars of the same brightness about that calibration is 0.03 to 0.06 mag. The 39 comparisons available for other stars within 60 arcsec of the target have a median difference of +0.04 mag and an rms of 0.14 mag (several are young stars themselves); the star 17 arcsec to the north-east (2MASS J05345903-0537507) differs by at most 0.09 mag in all bands and surveys. The cutouts show the same thing by eye: in the VHS J image of 2014 the target is nearly as bright as that neighbour, in the Roman F106 image it is far fainter.
- **Pixels.** In all three Roman exposures of each of the five filters the star is a single, unblended point source with no neighbour within 3 arcsec, no bad (DO_NOT_USE) pixels in its core, and exposure-to-exposure agreement of 0.02 to 0.05 mag (one F158 exposure is 0.12 mag fainter than the other two). Forced aperture photometry on the calibrated exposures reproduces the catalogue fluxes. Its catalogue width (FWHM) is at the 13th to 37th percentile of stars of the same brightness, so it is not extended.
- **Saturation flag.** The Roman catalogue sets the SATURATED bit for this star in F146, F158 and F213 (not in F106 or F062). That bit is set for essentially every star brighter than about H = 16.5 in these 294 s exposures, and a check on all such stars showed that their fluxes still agree with VISION and 2MASS to 0.03 to 0.08 mag down to H = 11.5 to 12.5; this star (H = 15.3 now) is 3 mag inside that range. The J-band result rests on F106, where the bit is not set.
- **How it was found.** A blind differential search of the Roman Orion mosaic (program 1083, 2.8 square degrees, five filters) against 2MASS, VISION, UKIDSS GCS and VHS, for changes of at least 1.5 mag and 5 sigma. Rules were written to a dated file before any large-amplitude object was looked at; later changes are dated amendments, and those made after candidate tables had been read are marked as such. This star was selected independently against three of the surveys (two bands above threshold in 2MASS and in VISION, three in UKIDSS) and confirmed against VHS, but the rules as first written removed it as "extended" because its FWHM exceeded 1.5 times the median FWHM of faint stars. That criterion turned out to fire for most bright stars (their FWHM grows with brightness in this catalogue), and the star was brought back by a rule written after it had been seen in the tables (amendment 7, label `rescued(A7)`). This is the one object in the search to which that applies.
- **Controls of the search.** Injected wavelength-independent brightness changes of 2 to 4 mag in the comparison with VISION were recovered with 76 to 89% efficiency for brightenings and 50 to 53% for fadings after all vetoes (38 to 73% and 29 to 35% against 2MASS, which is shallower); for changes that are stronger at shorter wavelengths the efficiency falls to 32% at 2 mag. Of 534 catalogued large-amplitude or eruptive variables in the footprint, 161 had a usable comparison, 5 of them differed by 1.5 mag or more, and all 5 were selected. Latent images of saturated stars, which can fake a brightening in these data, cannot fake a fading; the test was run on every brightening candidate of the search (102 after the rerun described next, all clear) and is not relevant to this object.
- **A fault found and fixed before publication.** The archival catalogue extractions listed every source in the overlap of two query strips twice (about 2% of the Orion stars), so those stars were counted twice in the calibration and the counts and were removed from the disappearance channel by their own copy. The duplicates were removed (amendment 10 of the rules, 2026-12-12) and the whole Orion search was rerun, including calibration, controls and injections. The differences measured for this star changed by at most 0.02 mag (VISION J, from 2.17 to 2.15 mag), and all numbers in this entry are from the rerun.

## Measured
| Epoch | Survey | Y | J | H | Ks | Roman 2026 minus this epoch (J, H, Ks) |
|---|---|---|---|---|---|---|
| 2000.90 | 2MASS | | 14.699 ± 0.032 | 13.569 ± 0.035 | 13.008 ± 0.021 | +2.32, +1.73, +1.23 |
| 2005.89 | UKIDSS GCS | 15.738 ± 0.006 | 14.649 ± 0.004 | 13.642 ± 0.003 | 13.018 ± 0.003 | +2.27, +1.77, +1.21 (Y +2.68) |
| 2012.76 to 2013.12 | VISTA VISION | | 14.716 ± 0.009 | 13.685 ± 0.006 | 13.227 ± 0.007 | +2.15, +1.59, +0.98 |
| 2014.81 | VISTA VHS | | 14.807 ± 0.003 | | 13.126 ± 0.003 | +2.04, n/a, +1.14 |
| 2026.77 | Roman WFI, in each system | 18.41 | 16.85 to 17.02 | 15.28 to 15.41 | 14.21 to 14.27 | |

- Roman PSF magnitudes (AB, mean of three exposures each, 2026-10-08 between 07:40 and 18:58 UT): F062 23.35 ± 0.02, F106 18.786, F146 17.375, F158 17.042, F213 16.272 (formal errors 0.002 mag; exposure-to-exposure range 0.04, 0.05, 0.12 and 0.05 mag in the last four).
- Uncertainty of each difference: 0.03 to 0.06 mag (scatter of comparison stars), plus the archival error in the table.
- Published near-infrared monitoring (Rice et al. 2015, UKIRT, 2006 to 2008, about 100 nights): mean J 14.68, H 13.65, K 13.01, full ranges 0.57, 0.36 and 0.23 mag. DENIS (1996 and 1999): J 14.79 and 14.65, Ks 13.12.
- NEOWISE (visit means, 2010 and 2014 to 2024; attached table; the AllWISE catalogue flags possible halo contamination from a nearby bright star in W2, not in W1): W1 12.6 to 13.1 and W2 11.8 to 12.4 in 2010, in early 2014 and from 2019.7 to the last visit in 2024.1; between 2014.7 and 2019.1 the star was fainter at most visits, down to W1 14.6 and W2 13.2 in 2016, with a brief return to W1 13.1 in early 2015. The scatter within a visit is 0.2 to 0.5 mag in the faint state. VHS observed the star 35 days after the first faint NEOWISE visit (2014.72, W1 13.75) and found J and Ks only 0.1 mag below the other surveys.
- Position (Roman, ICRS, epoch 2026.77): 83.741760, -5.633009. Gaia DR3 3017251054138574080 (G 20.48, no parallax or proper motion).

## Inferred
- **More dust in front of the star is the simplest reading.** The fading grows towards shorter wavelengths (Ks 1.1, H 1.7, J 2.2, Y 2.7 mag). For interstellar-type dust the J-band fading corresponds to about 8 mag of extra visual extinction, the H and Ks values to about 10; the wavelength dependence is somewhat flatter than interstellar (J/Ks ratio 1.9 against 2.5), which larger grains or a contribution of scattered light at the shortest wavelengths would give. These numbers assume the star itself did not change.
- The star is a member of the Orion Nebula Cluster population (about 400 pc, assumed) with a circumstellar disc (Spitzer class "disc" in Megeath et al. 2012). Long, deep fadings of such stars are usually ascribed to disc material moving into the line of sight (UX Ori type and "dipper" behaviour). A drop in accretion luminosity would fade the star too, but would not be expected to redden it this way.
- The 2014 to 2018 mid-infrared fading in NEOWISE (up to 1.8 mag in W1 and 1.1 in W2) would need much more interstellar-type extinction than the 2026 event (several magnitudes in J even for the first faint visit), yet J and Ks were almost normal five weeks after that visit. Either the star varied on a time scale of weeks then, or that episode was a change in the emission of the inner disc and not extinction. Whether it and the 2026 fading have the same cause is not known.

## Confidence
The fading at the Roman epoch is secure: eleven comparisons against four independent surveys, each 20 to 70 times the calibration scatter, a clean isolated point source, and neighbours that did not change. It rests on one Roman date (five filters within eleven hours), so the duration, the date of onset (after early 2024 if the NEOWISE level then is taken as normal, but NEOWISE measures a different wavelength) and whether the star has recovered are unknown. The interpretation as extinction is a judgment from the colours. The object was restored to the candidate list by a rule written after it had been seen, as described above.

## Left out
- The other large changes found in the same search are all catalogued variables and are listed in the attached `orion_final.csv`, not claimed here: V2455 Ori (HOPS 66), 1.6 to 2.1 mag brighter in Y, J and H than in 2005 to 2014 and back near its 2MASS level of 2000; V2703 Ori and V2628 Ori, both brighter than in 2MASS; V418 Ori, 3 mag brighter than in 2MASS but at its VISION and VHS level.
- UKIDSS GCS was used for confirmation only: its own single-survey candidates are dominated by catalogue artefacts and were not inspected.
- Channels for stars that disappeared from, or newly appeared in, the Roman images produced no stellar candidate among the entries inspected at pixel level; counts are in the attached summary. After the rerun, 50 further disappearance entries outside UKIDSS GCS passed the automatic pixel triage (49 of them had not been triaged in the first run): 41 exist in one archival catalogue only and 9 have a counterpart in a second survey; these 9 have not yet been inspected by eye.
- The Roman F062 magnitude has no archival counterpart on the same system and is not used in the fading estimate.

## Open questions
- Is the star still faint? A single J, H or K image from a 1 to 2 m telescope (J about 17) answers it; later Roman visits to the Orion field would too.
- Optical and infrared colours during the faint state, to separate extinction by large grains from scattered light.
- A spectrum in the faint state: accretion lines and veiling would test the alternative of an accretion drop.

## Reproduce
Scripts in `findings/code/roman-orion-j05345802-deep-dimming/`, run in the order given in `run_all.sh`: compact copies of the Roman L4 per-exposure catalogues of program 1083 (`01_fetch_l4.py`), archival catalogues from VizieR (`02_fetch_arch.py`), the Roman master list (`03_master.py`), blind calibration (`05_calibrate.py`), selection, displaced controls and injections (`06_select.py`, `run_suite.py`), vetoes (`08_candidates.py`), multi-epoch consensus (`12_epochs.py`), latent-image test and its control (`13_latent.py`, `13a_latent_control.py`), tables of this entry (`make_tables.py`) and cutouts (`20_cutouts.py`). The rules file with its dated amendments is `RULES_2026-12-12.md`.

## Corrections
None.
