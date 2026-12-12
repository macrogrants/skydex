---
parent: roman-j035439-492257-transient
id: prism-null-and-classification
title: No prism spectrum or redshift; class still open; RAPID reported eight transients in this field, not three
kind: follow-up
author: '@pmcao, Anna Cao, Alex Cao'
date: '2026-12-11'
summary: 'Twelve Roman prism exposures show only the neighbouring galaxy''s continuum: no line, no redshift, and the candidate is too faint to extract. Fits allow Type Ia, II or stripped-envelope. RAPID
  reported eight transients in this field, not three; all eight brightened.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1062 ''CAR-915: Early Demonstration of HLTDS observation strategy and performance'' (PI Rebekah Hounsell);
    data processed and served by the Roman Science Operations Center at STScI (MAST). RAPID transient reports: Transient Name Server, read through the Fink broker''s public copy. Rubin alerts: ALeRCE broker.
    Galaxy redshift estimates: Euclid (ESA) via IRSA, Legacy Surveys.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
evidence:
- label: Prism data
  value: 12 exposures of 303 s (6 on 2026-09-29, 6 on 2026-10-11), public only as Level-1 ramps; reduced here from the raw reads
- label: Candidate in the prism
  value: expected signal-to-noise 0.4 to 0.6 per resolution element; trace 0.4 to 2.5 px from the galaxy's; date difference consistent with zero in four bands
- label: Neighbouring galaxy in the prism
  value: continuum at signal-to-noise 9.7 per resolution element in 3636 s; highest line peak 2.5 sigma (80 percent of blank spectra are higher); no break; no redshift
- label: Photometry, measured again
  value: within +0.08 to -0.04 mag of the parent entry in six filters; 2026-09-29 flux 13.0 ± 3.2 nJy is 2.1 sigma against ring positions
- label: Class fits
  value: 'Ia, II and stripped-envelope allowed with or without the galaxy''s photo-z; IIn and superluminous excluded or disfavoured; label: unclassified'
- label: RAPID in this field
  value: 8 transients with discovery date 2026-10-11, at 374 to 1700 arcsec; all brightened in 6 of 6 filters (22 to 306 sigma); 7 on a galaxy
- label: Blind re-search, frozen cuts
  value: recovers the candidate (tier 1, four filters) and 4 of 12 known transients in the field; 7 of the 8 missed have no usable catalogue row, 1 fails row-quality cuts
- label: Alert and name checks
  value: 'Transient Name Server (Fink mirror, 30 arcsec) and Rubin alerts (ALeRCE, 5 arcsec): nothing at the position; controls returned'
images:
  figure: findings/followups/roman-j035439-492257-transient/assets/prism-null-and-classification/spec_prism_spectrum.webp
  figure_caption: Prism spectrum of the neighbouring galaxy per visit and combined, and the date difference against the candidate's imaging fluxes
reproduce:
  command: null
  files:
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_run_all.sh
    label: 'Prism: commands in the order they were run'
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_run.sh
    label: 'Photometry and class fits: commands in the order they were run'
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/make_followup.py
    label: Assembles this follow-up from followup_body.md and the tables
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/followup_body.md
    label: Text of this follow-up before the front matter is added
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_prism_exposures.csv
    label: The 12 prism exposures covering the position
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_prism_bands.csv
    label: Band averages of the blended galaxy and candidate spectrum per visit
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_prism_epoch_difference.csv
    label: Date difference of the blend against the same difference for field galaxies
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_host_prism_spectrum.csv
    label: 'Prism spectrum of the neighbouring galaxy: all visits, before, after, difference'
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_host_line_limits.csv
    label: Line statistic and 5 sigma limits at the published redshift candidates
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/t03_prism_summary.txt
    label: 'Prism analysis log: trace offsets, flux controls, noise, line search, continuum shape'
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_photometry.csv
    label: Forced photometry of the candidate on both dates against the parent entry's values
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_ring_test.csv
    label: Same photometry at 12 positions on a ring around the neighbouring galaxy
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_class_table.csv
    label: Class fits with the galaxy's photo-z as a prior and with free redshift
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_class_table_variants.csv
    label: Class fits under six other redshift and error assumptions
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_chi2_vs_z.csv
    label: Chi-square of each class against redshift
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_decam_2013_2014_entries.csv
    label: The three DECam single-exposure entries of 2013-2014 and the CCD pixel of the feature
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/RULES_classification.txt
    label: Classification rules fixed before the fits, with dated amendments
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/sim_C.csv
    label: 'Simulated objects with the candidate''s sampling: fit results per class'
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/rapid1062_photometry.csv
    label: Forced photometry of the eight RAPID transients on both dates, six filters, with nearest extended source
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/rapid_2026_tns_mirror.csv
    label: RAPID entries in the Fink copy of the Transient Name Server (11 objects; 8 in this field)
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/known_recovery_1062.csv
    label: Recovery of known transients by the catalogue-level search with frozen cuts
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/akho_forced.csv
    label: Forced photometry of AT 2026akho on both dates
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/rubin_cone_t03.csv
    label: Rubin alert query at the position and at the control position
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/CUTS_v2_2026-12-11.txt
    label: Search cuts frozen on 2026-12-11, with dated amendments
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_uncal_rate.py
    label: Reduce a Level-1 prism ramp to a count-rate image
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_lib.py
    label: Combine rate images, rectify a trace, apply the prism sensitivity
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_t03_trace.py
    label: Trace geometry of the prism from field stars
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_t03_cal.py
    label: Trace position, wavelength anchor and flux scale per visit, from stars
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_t03_extract.py
    label: Extraction of the blend with blank-sky, known-flux and galaxy-difference controls
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_t03_report.py
    label: Combination, expected signal-to-noise, line search, figures
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_t03_followup.py
    label: Writes the prism tables and figures
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_probe_1062.py
    label: Finds the program 1062 prism exposures missing from the MAST observation table
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_coverage.py
    label: Which prism or grism exposures cover a position
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_build_index.py
    label: Index of dispersed exposures in the public bucket, with footprints
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_caom_dump.py
    label: MAST observation table rows for prism and grism
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_calio.py
    label: Range reader for arrays of dispersed Level-2 files
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_hf_fetch.py
    label: Prism images of another known transient (listed in the run script; not used in this follow-up)
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/spec_hf_extract.py
    label: Prism spectrum of another known transient (not used in this follow-up)
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_cover.py
    label: Which imaging detector-exposures contain a position
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_lightcurve.py
    label: Forced-photometry light curves at fixed positions from Level-2 images
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_measure.py
    label: Measurement stage of the light-curve builder
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_host.py
    label: Nearest extended source and host rule in the Roman catalogues
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_hostz.py
    label: Host redshift table from external look-ups
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_redshift.py
    label: Redshift look-ups through public table services
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_rapid.py
    label: Two-date verdict table (brightened, faded, constant) for forced photometry
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_t03_ring.py
    label: Ring test of the flux at the position before detection
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_t03_decam.py
    label: DECam exposures behind the three 2013-2014 catalogue entries
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_fit.py
    label: 'Class fits: models, luminosity ranges, verdict rules'
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_classify.py
    label: Driver for the class fits
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_t03.py
    label: Fits of the candidate under other redshift and error assumptions
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_sim.py
    label: Simulated objects for testing the rules
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_sim_summary.py
    label: Summary of the simulation test
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_objects.py
    label: Object list for the fits
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_objects_all.py
    label: Combined object list
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_table.py
    label: Classification table
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_validate.py
    label: Validation of the light-curve builder on known objects
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/cls_t03_followup.py
    label: Writes the photometry and class tables and figures
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/calio.py
    label: Range reader for arrays of Level-2 images in the public bucket
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/t2lib.py
    label: Shared library of the catalogue-level search
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/17_rubin_cone.py
    label: Rubin alert objects near a position, through ALeRCE
  - path: findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/tns_mirror.py
    label: Reader for the Fink copy of the Transient Name Server
  data_inputs: Roman Level-1 prism ramps of program 1062 from MAST; Roman Level-2 images and Level-4 catalogues from the public bucket; Transient Name Server through the Fink broker's public copy; Rubin
    alerts through ALeRCE; NED, SIMBAD, DESI DR1, Euclid catalogues at IRSA, Legacy Surveys viewer
plot:
  mode: spectrum
  x_label: Wavelength (micron; zero point not verified against lines)
  y_label: Flux density (micro-Jy)
  y_ref: 0
  legend_pos: top-left
  series:
  - label: 'Neighbouring galaxy, prism, four visits (3636 s), per wavelength sample'
    color: '#334155'
    style: points
    points:
    - [0.8006, -0.01, 0.74]
    - [0.803, 0.49, 0.81]
    - [0.8054, -0.1, 0.74]
    - [0.8078, -0.64, 0.71]
    - [0.8103, 0.18, 0.72]
    - [0.8127, 1.26, 0.73]
    - [0.8152, 0.04, 0.72]
    - [0.8177, 0.11, 0.77]
    - [0.8203, -0.78, 0.75]
    - [0.8229, -0.38, 0.7]
    - [0.8254, 1.29, 0.76]
    - [0.8281, -0.34, 0.71]
    - [0.8307, 0.18, 0.75]
    - [0.8333, 0.61, 0.65]
    - [0.836, 0.83, 0.77]
    - [0.8387, 1.52, 0.78]
    - [0.8415, 1.83, 0.72]
    - [0.8442, 0.83, 0.69]
    - [0.847, 1.19, 0.74]
    - [0.8499, 1.64, 0.7]
    - [0.8527, 1.08, 0.64]
    - [0.8556, 0.73, 0.62]
    - [0.8585, 0.99, 0.64]
    - [0.8614, 1.35, 0.71]
    - [0.8643, 1.5, 0.56]
    - [0.8673, 0.64, 0.54]
    - [0.8703, 1.31, 0.66]
    - [0.8734, 1.34, 0.58]
    - [0.8765, 1.53, 0.49]
    - [0.8796, 0.02, 0.49]
    - [0.8827, 0.36, 0.61]
    - [0.8859, 0.12, 0.59]
    - [0.8891, 1.76, 0.56]
    - [0.8923, 1.3, 0.6]
    - [0.8955, 0.48, 0.54]
    - [0.8988, 0.79, 0.59]
    - [0.9022, 1.17, 0.48]
    - [0.9055, 0.74, 0.56]
    - [0.9089, 0.8, 0.55]
    - [0.9123, 1.49, 0.52]
    - [0.9158, 1.74, 0.5]
    - [0.9193, 1.95, 0.54]
    - [0.9228, 1.29, 0.53]
    - [0.9264, 0.71, 0.54]
    - [0.93, 1.4, 0.53]
    - [0.9337, 1.12, 0.52]
    - [0.9374, 1.95, 0.51]
    - [0.9411, 1.26, 0.47]
    - [0.9449, 1.64, 0.54]
    - [0.9487, 1.59, 0.52]
    - [0.9525, 1.58, 0.46]
    - [0.9564, 1.43, 0.48]
    - [0.9603, 0.64, 0.55]
    - [0.9643, 1.4, 0.48]
    - [0.9683, 2.17, 0.51]
    - [0.9723, 2.07, 0.45]
    - [0.9764, 0.7, 0.47]
    - [0.9806, 1.09, 0.42]
    - [0.9847, 1.87, 0.44]
    - [0.989, 1.69, 0.45]
    - [0.9932, 0.65, 0.45]
    - [0.9976, 0.88, 0.43]
    - [1.0019, 1.44, 0.47]
    - [1.0063, 1.49, 0.49]
    - [1.0108, 1.44, 0.39]
    - [1.0153, 1.61, 0.4]
    - [1.0198, 1.65, 0.47]
    - [1.0245, 1.92, 0.47]
    - [1.0291, 1.66, 0.48]
    - [1.0338, 1.59, 0.46]
    - [1.0386, 1.57, 0.47]
    - [1.0434, 1.69, 0.43]
    - [1.0482, 2.59, 0.42]
    - [1.0531, 1.52, 0.43]
    - [1.0581, 1.95, 0.46]
    - [1.0631, 2.16, 0.42]
    - [1.0682, 2.16, 0.41]
    - [1.0733, 1.81, 0.39]
    - [1.0785, 2.02, 0.43]
    - [1.0837, 2.5, 0.39]
    - [1.089, 2.21, 0.41]
    - [1.0944, 2.54, 0.42]
    - [1.0998, 2.06, 0.38]
    - [1.1052, 1.71, 0.41]
    - [1.1107, 2.67, 0.38]
    - [1.1163, 2.31, 0.41]
    - [1.1219, 2.22, 0.37]
    - [1.1276, 2.54, 0.35]
    - [1.1334, 2.53, 0.36]
    - [1.1392, 2.66, 0.39]
    - [1.1451, 2.42, 0.37]
    - [1.151, 2.21, 0.4]
    - [1.157, 2.09, 0.33]
    - [1.1631, 2.28, 0.41]
    - [1.1692, 2.54, 0.39]
    - [1.1754, 2.75, 0.38]
    - [1.1816, 2.57, 0.37]
    - [1.1879, 2.68, 0.34]
    - [1.1943, 2.95, 0.41]
    - [1.2007, 2.64, 0.38]
    - [1.2072, 2.53, 0.42]
    - [1.2137, 2.61, 0.36]
    - [1.2203, 3.32, 0.37]
    - [1.227, 2.37, 0.37]
    - [1.2337, 2.35, 0.39]
    - [1.2405, 2.97, 0.38]
    - [1.2474, 2.77, 0.34]
    - [1.2543, 2.69, 0.34]
    - [1.2613, 2.67, 0.4]
    - [1.2684, 2.24, 0.36]
    - [1.2755, 2.79, 0.39]
    - [1.2826, 2.24, 0.36]
    - [1.2899, 2.41, 0.36]
    - [1.2972, 2.79, 0.37]
    - [1.3045, 2.07, 0.38]
    - [1.3119, 2.46, 0.36]
    - [1.3194, 2.94, 0.34]
    - [1.3269, 3.05, 0.35]
    - [1.3345, 3.22, 0.3]
    - [1.3422, 2.89, 0.32]
    - [1.3499, 3.5, 0.35]
    - [1.3577, 3.56, 0.34]
    - [1.3655, 3.47, 0.34]
    - [1.3734, 2.8, 0.36]
    - [1.3813, 3.24, 0.36]
    - [1.3893, 3.34, 0.34]
    - [1.3973, 3.2, 0.35]
    - [1.4054, 3.01, 0.3]
    - [1.4135, 2.8, 0.33]
    - [1.4217, 2.61, 0.35]
    - [1.43, 3.23, 0.32]
    - [1.4383, 3.46, 0.34]
    - [1.4466, 3.8, 0.33]
    - [1.455, 3.25, 0.36]
    - [1.4634, 3.15, 0.36]
    - [1.4719, 3.58, 0.37]
    - [1.4804, 3.32, 0.37]
    - [1.489, 3.41, 0.37]
    - [1.4976, 4.06, 0.34]
    - [1.5062, 3.37, 0.36]
    - [1.5149, 3.59, 0.37]
    - [1.5236, 3.97, 0.32]
    - [1.5324, 3.76, 0.32]
    - [1.5412, 3.51, 0.38]
    - [1.55, 2.99, 0.36]
    - [1.5588, 3.33, 0.34]
    - [1.5677, 3.8, 0.4]
    - [1.5766, 3.08, 0.34]
    - [1.5856, 4.1, 0.43]
    - [1.5945, 4.05, 0.31]
    - [1.6035, 4.14, 0.32]
    - [1.6126, 4.04, 0.34]
    - [1.6216, 3.59, 0.36]
    - [1.6307, 3.5, 0.35]
    - [1.6398, 4.03, 0.39]
    - [1.6489, 3.09, 0.37]
    - [1.658, 3.11, 0.36]
    - [1.6671, 3.74, 0.33]
    - [1.6763, 3.67, 0.41]
    - [1.6855, 3.83, 0.36]
    - [1.6946, 4.1, 0.35]
    - [1.7038, 3.78, 0.38]
    - [1.713, 3.69, 0.37]
    - [1.7223, 4.1, 0.4]
    - [1.7315, 3.52, 0.32]
    - [1.7407, 3.71, 0.35]
    - [1.75, 3.61, 0.33]
    - [1.7592, 3.15, 0.35]
    - [1.7684, 3.73, 0.39]
    - [1.7777, 3.47, 0.35]
  - label: 'Neighbouring galaxy, imaging catalogue (Kron)'
    color: '#dc2626'
    style: points
    points:
    - [0.869, 0.58]
    - [1.06, 1.46]
    - [1.293, 2.17]
    - [1.577, 3.1]
  - label: 'Candidate, imaging on 2026-10-11'
    color: '#2563eb'
    style: points
    points:
    - [0.869, 0.17]
    - [1.06, 0.19]
    - [1.293, 0.18]
    - [1.577, 0.15]
  - label: 'Prism noise per resolution element, six exposures of 2026-10-11'
    color: '#94a3b8'
    style: line
    points:
    - [0.9, 0.54]
    - [1.1, 0.36]
    - [1.3, 0.32]
    - [1.5, 0.32]
    - [1.7, 0.34]
---

## Findings
The parent entry is a transient candidate at RA 58.66332, Dec -49.38262 (called T03 below). Three things were done on 2026-12-11, all with public data: the Roman prism exposures at the position were reduced and examined; the photometry was measured again with separate code and every supernova class was fitted to it; and the parent entry's statement about the RAPID pipeline's reports in this field was checked and found wrong. Nothing here confirms or classifies the candidate.

- **Prism: no spectrum of the candidate, no redshift for the neighbouring galaxy.** Twelve exposures cover the position (six before the event, six on the detection night). The candidate is too faint for them and its trace is blended with the galaxy's. The galaxy shows continuum only: no emission line and no break.
- **Class: still unknown.** Type Ia, Type II and stripped-envelope supernovae all fit the six-filter photometry, with or without the galaxy's photometric redshift. Type IIn and the superluminous stand-in are excluded or disfavoured. A simulation with the same sampling shows that these rules cannot separate Type Ia from core-collapse events with one detection date.
- **Correction: RAPID reported eight transients in this field, not three.** All eight brightened between the two Roman dates in our forced photometry. The candidate is not among them.

## What was done
- **Prism.** Program 1062 took 12 prism exposures of 303 s whose detector footprint contains the position, in four visits of three. They are public only as Level-1 raw ramps at MAST; there is no Level-2 image and no extracted spectrum. The 2026-09-29 exposures are missing from the MAST observation table and were found by product name. Each ramp was reduced to a count-rate image (reference-pixel correction, jump repair, straight-line fit). The three exposures of a visit were median-combined, the reference dark rate was subtracted, the F158 imaging flat was applied and static bad pixels were masked. The trace was registered on field stars of each visit. The wavelength scale is the reference sensitivity grid (0.75 to 1.80 micron) anchored on the red cut-off. Fluxes use the reference prism sensitivity, scaled per visit so that isolated stars reproduce their catalogue fluxes. Errors come from the same extraction at 300 blank positions per visit.
- **Photometry.** Forced photometry in a 0.2 arcsec aperture on the same exposures as the parent entry, with separate code: 4 detector-exposures per date and filter, aperture correction from stars on the same detector-exposure, noise from sky apertures. The same measurement was made at 11 other positions on a ring of radius 1.31 arcsec around the neighbouring galaxy.
- **Class fits.** Twelve points were fitted (six filters on each of two dates). Models: SALT3-NIR for Type Ia; 7 Type II, 3 Type IIn and 10 stripped-envelope spectral templates with free host dust; a blackbody with a rise and a decline as a stand-in for superluminous supernovae. Each class has a peak-luminosity range. The rules were written to a dated file before the fits. A class is excluded at a chi-square difference of 11.8 or more from the best class together with p below 0.01, and disfavoured at 6.2 or more.
- **RAPID objects.** The Transient Name Server list was read through the public copy held by the Fink broker (control object AT 2026amvp returned at 0.03 arcsec). The eight RAPID positions in this field were measured on both dates with the same forced-photometry code, and the nearest extended source was taken from the Roman catalogues.
- **Other checks.** Rubin alert objects within 5 arcsec were queried through the ALeRCE broker on 2026-12-11 at 23:32 UT; a control position returned its alert object. The field was searched again at catalogue level with cuts frozen on 2026-12-11 at 20:43 UT; six dated amendments to those cuts were made afterwards, four of them after this field's survivors had been seen, and the counts below are after all of them (the attached cuts file records each with its reason). The candidate passes both before and after the amendments.

## Measured

### Prism exposures

| Visit | Start (UT) | Detector | Exposures | Pixel of the position without the prism |
|---|---|---|---|---|
| before | 2026-09-29 03:56 | WFI01 | 3 x 303 s | (996, 2449) |
| before | 2026-09-29 06:54 | WFI01 | 3 x 303 s | (572, 2373) |
| detection night | 2026-10-11 18:37 | WFI01 | 3 x 303 s | (105, 2330) |
| detection night | 2026-10-11 22:01 | WFI10 | 3 x 303 s | (4062, 2329) |

- Trace registration on field stars: 0.1 to 0.2 px across the dispersion, 0.4 to 0.5 px for the red cut-off.
- Flux control after scaling, prism over catalogue for 22 to 39 isolated compact sources per visit: 1.05 to 1.10 (F087), 0.99 to 1.02 (F106), 1.02 to 1.06 (F129), 0.97 (F158).
- The blank-sky scatter of a band average is about twice the white-noise expectation.

### The candidate in the prism data
- The neighbouring galaxy lies 1.31 arcsec away, almost exactly along the dispersion direction. The two traces are 0.5, 0.4, 1.5 and 2.5 px apart across the dispersion in the four visits (the stellar profile has sigma 1.4 px) and 12 px apart along it. The galaxy is 3 times brighter in F087 and 21 times brighter in F158 (Kron fluxes 0.58 to 3.10 micro-Jy against 0.15 to 0.19 micro-Jy for the candidate).
- Noise in the six exposures of 2026-10-11, 1 sigma per resolution element of 2 px: 0.54 micro-Jy at 0.9 micron and 0.32 to 0.36 micro-Jy from 1.1 to 1.7 micron. A source of 0.19 micro-Jy would have a signal-to-noise of 0.4 to 0.6 per resolution element. Over a whole filter band the candidate would reach 0.7 (F087), 1.2 (F106), 1.3 (F129) and 1.0 (F158) if it were isolated.
- Difference of the blended spectrum between the two dates. The error is the scatter of the same difference for non-variable field galaxies (111 on WFI01, 19 on WFI10):

| Band | 2026-10-11 minus 2026-09-29 (micro-Jy) | 1 sigma from field galaxies | Candidate from imaging | Expected signal-to-noise |
|---|---|---|---|---|
| F087 | +0.05 | 0.47 | 0.17 | 0.4 |
| F106 | -0.01 | 0.45 | 0.19 | 0.4 |
| F129 | -0.01 | 0.42 | 0.18 | 0.4 |
| F158 | +0.15 | 0.30 | 0.15 | 0.5 |

### The neighbouring galaxy in the prism data
- Continuum is detected in all four visits at the predicted trace position. In the four visits combined (3636 s) the median signal-to-noise is 9.7 per resolution element. In bins of 6 samples it is 3.0 from 0.8 to 1.0 micron, 11.2 from 1.0 to 1.4 micron and 15.8 from 1.4 to 1.78 micron.
- Band averages in micro-Jy (errors are blank-sky scatter per visit):

| Visit | F087 | F106 | F129 | F158 |
|---|---|---|---|---|
| 2026-09-29 03:56 UT WFI01 | 0.66 ± 0.33 | 2.04 ± 0.27 | 2.88 ± 0.24 | 3.52 ± 0.27 |
| 2026-09-29 06:54 UT WFI01 | 1.06 ± 0.39 | 1.81 ± 0.27 | 2.51 ± 0.24 | 3.25 ± 0.21 |
| 2026-10-11 18:37 UT WFI01 | 0.98 ± 0.36 | 2.01 ± 0.29 | 2.94 ± 0.24 | 3.73 ± 0.23 |
| 2026-10-11 22:01 UT WFI10 | 1.24 ± 0.43 | 1.97 ± 0.29 | 2.88 ± 0.26 | 3.64 ± 0.26 |
| Imaging catalogue (Kron) | 0.58 | 1.46 | 2.17 | 3.10 |

- The mean of the four visits is above the imaging Kron flux by 14 percent in F158, 29 percent in F129, 34 percent in F106 and 70 percent in F087 (where the error of one visit is a third of the value). The fixed extraction profile (sigma 2.0 px) overestimates a compact source by up to 16 percent, and the candidate adds about 0.09 micro-Jy to the four-visit mean.
- Line search with a matched filter for an unresolved line: the highest peak is 2.5 sigma at 1358 nm. 80 percent of the 300 blank-sky pseudo-spectra have a higher maximum, and so do 76 percent of 113 field galaxies of similar brightness.
- 5 sigma limits on an unresolved line, in units of 1e-17 erg/s/cm2: 6.6 at 850 nm, 5.1 at 1000 nm, 4.5 at 1150 nm, 4.3 at 1300 nm, 3.6 at 1450 nm, 3.1 at 1600 nm, 3.5 at 1750 nm.
- At the published redshift candidates (photometric 1.08; Euclid grism 1.253, 1.321, 1.816) the statistic at the expected place of H-alpha, [O III], H-beta and [O II] is between -2.2 and +1.4 sigma, and nothing exceeds 2.5 sigma within 9 samples of an expected place.
- Continuum shape from 0.79 to 1.30 micron: a straight line gives chi-square 15.5 for 27 degrees of freedom; a two-level step gives 36.1.

### Photometry of the candidate, measured again

| Filter | AB on 2026-10-11, this work | AB, parent entry | Difference (mag) | Flux on 2026-09-29 (nJy) | 3 sigma limit on 2026-09-29 |
|---|---|---|---|---|---|
| F062 | 26.80 ± 0.10 | 26.72 ± 0.11 | +0.08 | 14.6 ± 5.9 | 28.28 |
| F087 | 25.85 ± 0.05 | 25.83 ± 0.05 | +0.02 | 9.9 ± 7.2 | 28.07 |
| F106 | 25.70 ± 0.05 | 25.70 ± 0.04 | 0.00 | 10.7 ± 8.2 | 27.93 |
| F129 | 25.72 ± 0.05 | 25.76 ± 0.05 | -0.04 | 14.5 ± 8.5 | 27.88 |
| F158 | 25.93 ± 0.06 | 25.97 ± 0.10 | -0.04 | 13.2 ± 9.1 | 27.81 |
| F184 | 26.13 ± 0.11 | 26.12 ± 0.14 | +0.01 | 18.9 ± 11.8 | 27.53 |

- The two measurements use the same exposures and the same kind of aperture. The agreement checks the arithmetic and the calibration path, not the data.
- The four exposures of each filter agree with each other on both dates (chi-square 0.4 to 5.5 for 3 degrees of freedom).
- On 2026-09-29 the six filters combine to 13.0 ± 3.2 nJy at the position (formally 4.0 sigma). The 11 ring positions give a mean of -0.8 nJy with a scatter of 6.7 nJy, about twice the formal error; one of them reaches 15.0 nJy. Against that scatter the value at the position is 2.1 sigma.
- No source is catalogued at the position in any exposure of 2026-09-29.
- A hot pixel that the data-quality array marks without the do-not-use bit corrupted one ring position. Masking such pixels changes the candidate's fluxes by less than 0.5 nJy.
- Low-response pixels. In the first visit of 2026-10-11 (WFI01) the position falls on a patch of about 110 pixels with flat-field values down to 0.2 (x 97 to 108, y 2319 to 2342). The second visit (WFI10) is on clean pixels. In the parent entry's per-detector table, WFI01 minus WFI10 is within 0.6 sigma in F062, F087, F106 and F129, +1.8 sigma in F158 and -2.4 sigma in F184 (chi-square 9.5 for the six comparisons).

### Neighbouring galaxy and catalogue checks
- The nearest galaxy has half-light radius 0.17 arcsec and semi-major axis 0.20 arcsec. The offset divided by the semi-major axis is 6.5. The rule used for every object in this work adopts a host below 4.
- Redshift of that galaxy: no spectroscopic value in NED, SIMBAD or DESI DR1 (6 arcsec). Photometric: Euclid deep 1.08 (0.98 to 1.21), Euclid wide 1.20 (1.05 to 1.34), Euclid Q1 0.80 (0.63 to 0.99), Legacy Surveys DR10 0.99 (0.76 to 2.17), DR9 1.12 (0.90 to 1.28). The Euclid grism candidates 1.253, 1.321 and 1.816 carry catalogue probabilities 0.33, 0.57 and 0.32 and differ between releases.
- Transient Name Server, through the Fink mirror: no entry within 30 arcsec of the position.
- Rubin alerts (ALeRCE, 5 arcsec, 2026-12-11 23:32 UT): no alert object at the position.
- DECam entries of 2013-2014. The three single-exposure NOIRLab Source Catalog DR2 entries within 6 arcsec (g and r on 2014-01-23, z on 2013-12-13) all come from CCD S28. The compact feature sits at the same CCD pixel (x 1197 to 1198, y 3205 to 3206) in all three exposures, while its sky position differs by up to 6 arcsec. The other CCD that covered the position on the same nights (N8) shows nothing.

### The eight RAPID transients in this field
All eight have discovery date 2026-10-11 in the Transient Name Server copy. F129 magnitudes are our forced photometry; the change is the six-filter mean in units of its error.

| Object | RA | Dec | From T03 (arcsec) | F129 AB 2026-09-29 | F129 AB 2026-10-11 | Change (sigma) | On a galaxy | Nearest extended source (arcsec) |
|---|---|---|---|---|---|---|---|---|
| AT 2026amqv | 58.505440 | -49.397472 | 374 | 25.15 | 23.81 | 153 | no | 3.80 |
| AT 2026amqt | 58.466097 | -49.586295 | 866 | 22.29 | 21.90 | 306 | yes | 0.39 |
| AT 2026amrc | 58.877769 | -49.674761 | 1165 | 25.43 | 24.51 | 40 | yes | 0.92 |
| AT 2026amrb | 58.162004 | -49.476677 | 1222 | 24.54 | 24.10 | 61 | yes | 0.55 |
| AT 2026amqz | 58.119067 | -49.302976 | 1308 | 26.09 | 24.85 | 72 | yes | 0.58 |
| AT 2026amra | 58.454068 | -49.029855 | 1362 | 23.53 | 23.27 | 56 | yes | 0.05 |
| AT 2026amqw | 59.293321 | -49.434292 | 1487 | 24.12 | 23.92 | 24 | yes | 0.51 |
| AT 2026amqx | 59.059530 | -48.987786 | 1700 | 25.39 | 24.78 | 22 | yes | 0.44 |

- Each of the eight brightened by more than 5 sigma in 6 of 6 filters.
- Seven lie on a resolved galaxy. AT 2026amqv does not: an unresolved source was already at its position on 2026-09-29, and the nearest resolved galaxy is 3.80 arcsec away.
- The magnitudes are total aperture fluxes at the reported positions and include galaxy light. They are not magnitudes of the transients.
- RAPID has three further objects in the same copy (AT 2026amqr, amqu, amqy). They are in a different field, at RA 294.5 to 294.9, Dec +46.2 to +46.4.

### Catalogue-level search of the field with frozen cuts
- The candidate is recovered: appear channel, tier 1, in F087, F106, F129 and F158.
- Twelve known transients change between the two dates in this field. The search recovers four: the candidate, AT 2026ahmo, AT 2026amqv, and a brightening source at RA 58.92129, Dec -49.44007 reported by others (H-B in the attached table).
- It misses eight: seven RAPID objects and AT 2026akho. All eight sit on or beside a resolved galaxy. Seven have no usable catalogue row of their own on the two dates, so the search never tests them; the eighth, AT 2026amra, coincides with a galaxy nucleus whose catalogue row brightened (F062 by 0.92 mag, 19.9 sigma) but fails the search's row-quality cuts. AT 2026akho brightened by 19 to 25 percent in four filters in forced photometry.

## Inferred
- **No spectrum of the candidate can be extracted from these exposures.** At 0.4 to 0.6 per resolution element the data would be too shallow even without the galaxy, and the two traces cannot be separated. The date difference is consistent with zero and with the imaging flux alike. Broad supernova features cannot be tested.
- **The prism gives no redshift for the galaxy.** It neither confirms nor excludes any of the four published candidates. The red slope agrees with the imaging colours and adds no redshift information.
- **The flux at the position 12 days before detection is not a detection**, and the ring mean near zero shows no galaxy wing under the aperture.
- **The galaxy is the nearest one, not a secure host** under the rule applied here. The parent entry calls the association likely; chance alignment stays open.
- **Class fits** (verdict, chi-square over degrees of freedom, difference from the best class). The difference includes the penalty from the redshift prior, so it is not always the difference of the chi-square values shown.

| Class | Galaxy photo-z 1.08 (0.98 to 1.21) as a prior | Redshift free (0.1 to 2.5) |
|---|---|---|
| Ia | allowed, 5.7/7 | allowed, 4.8/7 |
| II | allowed, 7.0/8, +1.3 | allowed, 5.0/8, +0.3 |
| IIn | excluded, 23.0/8, +23.0 | disfavoured, 17.2/8, +12.4 |
| Stripped-envelope | allowed, 9.2/8, +3.5 | allowed, 5.2/8, +0.5 |
| Superluminous stand-in | excluded, 18.0/6, +12.3 | disfavoured, 14.7/6, +9.9 |

- The Type Ia fit with the prior has z 1.17, x1 -1.60, c -0.06 and peak M_B -19.4, inside the normal range. This is compatibility, not a classification. The model is not usable above z = 1.30 with these filters.
- The Type IIn exclusion comes from the non-detection 12 days earlier: with the detection date alone Type IIn is allowed. It fails if the event is beyond z of about 1.3. It rests on three templates.
- The superluminous stand-in already fails on the colours of the detection date. It is a blackbody model, not observed superluminous spectra.
- At the fixed grism candidate z = 1.253 only Type Ia is allowed (Type II and stripped-envelope are disfavoured by 13.5 and 15.5). That redshift has a catalogue probability of 0.33 and belongs to a galaxy that is not a secure host, so this is a conditional statement.
- How little the fits constrain, from 16 simulated objects with the candidate's sampling, noise and redshift prior (4 per class, from templates outside the fit library): the true class was never excluded. A simulated Type Ia always left another class allowed (stripped-envelope 4 of 4, Type II 3 of 4). Simulated core-collapse events left Type Ia allowed in 5 of 12 cases with the prior and 8 of 12 with free redshift. Simulated Type IIn had Type Ia disfavoured or excluded in 4 of 4. Four objects per class is a small sample.
- Label under the fixed rules: unclassified, confidence none. A non-supernova origin is not ruled out by one detection date.
- **The DECam entries of 2013-2014 are a fixed feature of one CCD, not sources on the sky.** This replaces the guess in the parent entry's correction note.
- **The eight RAPID objects are real brightenings in the Roman images.** The catalogue-level search is largely blind to transients on resolved galaxies, most of which get no catalogue row of their own, which is why it finds 4 of 12.

## What this changes in the parent entry
- "The RAPID pipeline reported three other transients from the same Roman visit to the Transient Name Server (the nearest, AT 2026amqv, is 374 arcsec away)" is wrong in its count. RAPID reported eight transients in this field with discovery date 2026-10-11: AT 2026amqt, amqv, amqw, amqx, amqz, amra, amrb and amrc, at 374 to 1700 arcsec from the candidate. The nearest is still AT 2026amqv at 374 arcsec, and the candidate is still not among them.
- "Six Roman prism exposures cover the position on the detection night. They have not been examined" is now answered, and so is the open question about them. There are also six from 12 days earlier. They give no spectrum of the candidate and no redshift for the galaxy.
- "Class: unknown. No light curve, no spectrum examined" stays unknown. Type Ia, Type II and stripped-envelope are allowed.
- The parent entry says its first search missed AT 2026ahmo in this field. The search with frozen cuts recovers it, but still misses 8 of 12 known transients.
- The photometry, the position and the limits of the parent entry are unchanged. The limits on 2026-09-29 measured here are within 0.2 mag of the published ones.

## Not done
- The wavelength zero point is not verified against any line. The water band of red stars has its minimum at 1415 to 1475 nm in the four visits against about 1400 nm expected, so an error of up to about 50 nm near 1.4 micron is possible. The line table allows for it.
- No prism flat and no linearity correction were applied. The flux scale is tied to field stars of each visit.
- No joint model of the two overlapping traces was attempted.
- The simulations are limited: 16 objects with the candidate's sampling. A second set with general sampling was stopped early and is indicative only; a third set was not run.
- VizieR and the NOIRLab Astro Data Lab were down on 2026-12-11, so the search for a spectroscopic redshift is incomplete.
- The Transient Name Server was read only through the Fink mirror, not directly.
- Tidal disruption events, kilonovae, active nuclei, novae and foreground variable stars were not tested.
- The hosts and classes of the eight RAPID objects were not studied here.
- Two faults in the fitting code were found and fixed during this work, each recorded as a dated amendment before the candidate was fitted again: an optimiser shortcut that missed good Type Ia fits, and templates that carried constant flux before explosion. The earlier runs are kept aside and not used.
- The steps were run one by one; the sequence was not re-executed end to end.

## Files
The plot attached to this follow-up is the four-visit prism spectrum of the neighbouring galaxy, as in `spec_host_prism_spectrum.csv`. Figures are under `findings/followups/roman-j035439-492257-transient/assets/prism-null-and-classification/`: `spec_prism_spectrum.webp`, `spec_prism_2d.webp`, `spec_prism_controls.webp`, `spec_prism_linesearch.webp`, `cls_fit.webp`, `cls_chi2_vs_z.webp`. Tables and scripts are under `findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/`; `spec_run_all.sh` and `cls_run.sh` list the commands in order.
