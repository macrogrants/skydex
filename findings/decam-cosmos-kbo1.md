---
id: decam-cosmos-kbo1
name: "DECam COSMOS KBO1"
short_description: "Four oppositions support this candidate beyond Neptune, with a possible fifth"
claim: "One orbit links DECam, CFHT and Subaru measurements of a candidate trans-Neptunian object across four oppositions. A weaker VST signal supports a fifth."
claim_type: new discovery
kind: trans-neptunian object candidate
moving: true
discoverer: "Álvaro Menjón (@alvaromenjon)"
discovered_date: "2026-12-10"

viewer: solar-orbit
images:
  cutout: "findings/assets/decam-cosmos-kbo1/subaru_20200122_i_diff.webp"
  cutout_label: "Subaru HSC-i2 · 22 Jan 2020 · difference image · N up, E left"
  cutouts:
    - src: "findings/assets/decam-cosmos-kbo1/epoch1_20130210_z.webp"
      label: "10 Feb 2013 · DECam z · 3-frame stack"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/epoch2_20130211_i.webp"
      label: "11 Feb 2013 · DECam i · 4-frame stack"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/epoch3_20130212_r.webp"
      label: "12 Feb 2013 · DECam r · 11-frame stack"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/epoch4_20130213_i.webp"
      label: "13 Feb 2013 · DECam i · 4-frame stack"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/epoch5_null_blank.webp"
      label: "11 and 13 Feb 2013 · DECam blank-sky control"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/decam_201403_g_stack.webp"
      label: "1–5 Mar 2014 · DECam g · 20-frame filtered stack"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/cfht_20150223_g.webp"
      label: "23 Feb 2015 · CFHT MegaPrime g · 345 s (matched-filter)"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/vst_20190215_r_stack.webp"
      label: "15 Feb 2019 · VST OmegaCAM r · 4×360 s filtered stack"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/subaru_20200103_g_diff.webp"
      label: "3 Jan 2020 · Subaru HSC-g · off-date reference (grey = masked)"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/subaru_20200122_i_diff.webp"
      label: "22 Jan 2020 · Subaru HSC-i2 · coadd reference (grey = masked)"
      crosshair: [0.50, 0.50]
  fov_arcsec: 20
  scale_label: "5″"
  figure: "findings/assets/decam-cosmos-kbo1/five_opp_season_checks.webp"
  figure_caption: "Each cyan ring marks the prediction with that season omitted from the orbit. Its 0.8″ radius is a visual guide. White crosses mark the original 29-position predictions. The two DECam panels use disjoint nights. Each panel spans 8″, with north up and east left."

coords:
  ra_deg: 149.99920
  dec_deg: 2.04576
  epoch_mjd: 56335.24435

identifiers:
  - "CKB1301 (internal)"

summary_rows:
  - label: "Time span"
    value: "6.97 years"
    dim: "10 Feb 2013 – 30 Jan 2020 · four strong + one supporting opposition"
  - label: "Positions"
    value: "32 positions + 1 supporting VST stack"
    dim: "21 DECam (2013) · 2 DECam stacks (2014) · 1 CFHT (2015) · 1 VST stack (2019) · 8 Subaru"
  - label: "Brightness"
    value: "r = 24.54 mag"
    dim: "DECam 2013 mean (scatter 0.16 mag) · proxy g ≈ 24.9–25.2 in 2014–2015"

viewer_data:
  export_pill: "CKB1301 · four strong oppositions + VST"
  el:
    a: 47.0098555384
    e: 0.2497344440
    i: 29.4790074001
    node: 167.9635581649
    peri: 348.8841479751
    M0: 355.3195157608
    n: 0.0030578818
    epoch: 2456335.4512088262
  obs_jd:
    - 2456333.7152971
    - 2456333.7324457
    - 2456334.5909891
    - 2456334.5982587
    - 2456334.6154972
    - 2456334.8565533
    - 2456335.6198747
    - 2456335.6271487
    - 2456335.6344271
    - 2456335.6417216
    - 2456335.6489935
    - 2456335.6562713
    - 2456335.8324368
    - 2456335.8397096
    - 2456335.8469863
    - 2456335.8542739
    - 2456335.8615562
    - 2456336.5828286
    - 2456336.5973727
    - 2456336.8412192
    - 2456336.8484836
    - 2456718.1527650
    - 2456721.1248158
    - 2457076.8578019
    - 2458529.7820455
    - 2458822.0446039
    - 2458850.0076315
    - 2458851.0697674
    - 2458852.0023241
    - 2458868.9517682
    - 2458870.9601662
    - 2458874.8925204
    - 2458879.0134716
  nights:
    - [2456333.7152971, 0, "W84"]
    - [2456333.7324457, 0, "W84"]
    - [2456334.5909891, 1, "W84"]
    - [2456334.5982587, 1, "W84"]
    - [2456334.6154972, 1, "W84"]
    - [2456334.8565533, 1, "W84"]
    - [2456335.6198747, 2, "W84"]
    - [2456335.6271487, 2, "W84"]
    - [2456335.6344271, 2, "W84"]
    - [2456335.6417216, 2, "W84"]
    - [2456335.6489935, 2, "W84"]
    - [2456335.6562713, 2, "W84"]
    - [2456335.8324368, 2, "W84"]
    - [2456335.8397096, 2, "W84"]
    - [2456335.8469863, 2, "W84"]
    - [2456335.8542739, 2, "W84"]
    - [2456335.8615562, 2, "W84"]
    - [2456336.5828286, 3, "W84"]
    - [2456336.5973727, 3, "W84"]
    - [2456336.8412192, 3, "W84"]
    - [2456336.8484836, 3, "W84"]
    - [2456718.1527650, 4, "W84"]
    - [2456721.1248158, 5, "W84"]
    - [2457076.8578019, 6, "568"]
    - [2458529.7820455, 7, "X11"]
    - [2458822.0446039, 8, "T09"]
    - [2458850.0076315, 9, "T09"]
    - [2458851.0697674, 10, "T09"]
    - [2458852.0023241, 11, "T09"]
    - [2458868.9517682, 12, "T09"]
    - [2458870.9601662, 13, "T09"]
    - [2458874.8925204, 14, "T09"]
    - [2458879.0134716, 15, "T09"]

reproduce:
  command: "python3 findings/code/decam-cosmos-kbo1/verify_5opp_orbit.py"
  files:
    - path: findings/code/decam-cosmos-kbo1/README.md
      label: "Verification guide"
    - path: findings/code/decam-cosmos-kbo1/verify_5opp_orbit.py
      label: "Five-opposition orbit and season tests"
    - path: findings/code/decam-cosmos-kbo1/results_5opp_orbit.json
      label: "Five-opposition orbit report"
    - path: findings/code/decam-cosmos-kbo1/astrometry.psv
      label: "DECam 2013 astrometry"
    - path: findings/code/decam-cosmos-kbo1/astrometry_568_cfht_2015.psv
      label: "CFHT 2015 astrometry"
    - path: findings/code/decam-cosmos-kbo1/astrometry_T09_subaru_2019_2020.psv
      label: "Subaru 2019–20 astrometry"
    - path: findings/code/decam-cosmos-kbo1/multi_opp_observations.json
      label: "2014 DECam, 2015 CFHT and 2019 VST metadata"
    - path: findings/code/decam-cosmos-kbo1/rubin_april2026_visits.csv
      label: "Five candidate April 2026 Rubin visits"
    - path: findings/code/decam-cosmos-kbo1/hsc_feb2020_candidates.csv
      label: "February 2020 Subaru search (12 of 16 visits selected)"
    - path: findings/code/decam-cosmos-kbo1/catalogue_checks.md
      label: "Identification checks"
    - path: findings/code/decam-cosmos-kbo1/orbit_de440_8planet.py
      label: "DE440s integration"
    - path: findings/code/decam-cosmos-kbo1/requirements.txt
      label: "Python dependencies"
    - path: findings/code/decam-cosmos-kbo1/verify_7yr_recovery.py
      label: "Two-opposition baseline verifier"
    - path: findings/code/decam-cosmos-kbo1/results_7yr_recovery.json
      label: "Two-opposition baseline report"
    - path: findings/code/decam-cosmos-kbo1/hsc_observations.csv
      label: "Subaru sources and image checks"
    - path: findings/code/decam-cosmos-kbo1/verify_hsc_images.py
      label: "Subaru image verification"
    - path: findings/code/decam-cosmos-kbo1/measurements.csv
      label: "DECam 2013 measurements"
    - path: findings/code/decam-cosmos-kbo1/exposure_manifest.csv
      label: "DECam 2013 selection"
    - path: findings/code/decam-cosmos-kbo1/extract_candidate.py
      label: "DECam 2013 extraction and controls"
    - path: findings/code/decam-cosmos-kbo1/results.json
      label: "Original DECam results"
    - path: findings/code/decam-cosmos-kbo1/verify_orbit.py
      label: "Four-night analysis"
    - path: findings/code/decam-cosmos-kbo1/astrometry_mpc80.txt
      label: "Original 80-column export"
    - path: findings/code/decam-cosmos-kbo1/astrometric_residuals.csv
      label: "Four-night residuals"
    - path: findings/code/decam-cosmos-kbo1/orbit_clones.csv
      label: "Four-night orbit samples"
  repo: null
  data_inputs: "DECam exposure IDs, CFHT exposure 1786706p, ESO VST DP IDs and Subaru visit/detector/source IDs accompany the measurements. Fits use JPL DE440s."

credit:
  observed_by: "CTIO Blanco/DECam (2013A-0351, 2012B-0003, 2014A-0608), CFHT/MegaPrime (15AP08), ESO VST/OmegaCAM (177.A-3016) and Subaru/HSC (o19426)"
  measured_by: "Álvaro Menjón (@alvaromenjon)"
  found_by: "Álvaro Menjón (@alvaromenjon)"

data:
  survey: "COSMOS / HiTS / KiDS / HSC-SSP"
  release: "NOIRLab DECam InstCal, CFHT/CADC MegaPrime, ESO VST/KiDS, HSC-SSP PDR3 Wide and Gaia DR3"
  usage_rules: "Public archival observations. See the verification guide for program credits and access limits."

known_check:
  date: "2026-12-12"
  sources:
    - "MPC Distant, Unusual, MPChecker and Isolated Tracklet File"
    - "Asteroid Institute public Rubin X05 MPC export"
    - "JPL, IMCCE SkyBoT, Gaia and SkyDex"
  result: "The public data screened yielded no compatible counterpart. Identity and discovery credit remain open. See catalogue_checks.md for coverage and limits."

reported_to: "not yet"
---

## Evidence

**Two disjoint DECam stacks from March 2014 predict where the candidate appears in a single CFHT image nearly a year later.** Adding just those stacks to the original 29 DECam and Subaru positions reduces the CFHT prediction error from 2.707″ to **0.179″**. It also reduces the error for the earlier VST centroid from 1.563″ to **0.254″**. Neither CFHT nor VST entered that fit.

The reverse test holds out all of March 2014. The predicted positions differ from the two measured stacks by 0.323″ and 0.082″. The figure shows the filter response at each omitted season’s predicted location. These are retrospective checks on sources identified during the archival search.

## Measured

The observations span **2,545.30 days** from 10 February 2013 to 30 January 2020. All three additional seasons fall inside the original arc.

- **10–13 February 2013 · DECam.** The 21 positions span 4.52′ of motion. Mean r = 24.54 mag.
- **1–5 March 2014 · DECam HiTS.** The predicted track spans 371″ across 20 g exposures. Two eight-frame stacks from 1–2 and 4–5 March enter the fit. Their fixed-position scores are +5.10 and +5.13 after suppressing outliers, or +4.54 and +4.93 without suppression.
- **23 February 2015 · CFHT MegaPrime.** A 345 s g exposure shows a source with a local score of +6.55 using masked background samples and +5.25 using all samples. The exposure midpoint was 08:35:14.086 UTC. One exposure alone cannot establish motion.
- **15 February 2019 · VST OmegaCAM.** Four 360 s r exposures give a combined score of +3.70 at the position predicted with VST omitted. All four responses are positive. The predicted frame order scores highest among 24 permutations.
- **4 December 2019–30 January 2020 · Subaru HSC.** Eight positions span 27.03′. The catalogue magnitudes are g = 25.77, r2 = 24.80–24.81, i2 = 24.49–24.85 and z = 24.12.

## Inferred

**Four oppositions strongly support the orbit.** The 32-position fit without VST gives a barycentric semimajor axis of **46.79585 ± 0.00550 AU** and χ² = 63.65 for 58 degrees of freedom.

Adding the weaker VST stack as a fifth opposition moves the semimajor axis by only 0.00049 AU. The 33-position fit gives **a = 46.79536 ± 0.00536 AU**, e = 0.246511 ± 0.000073, i = 29.48096° and a barycentric perihelion distance of **35.260 AU**, beyond Neptune. The period is about 320 years. The fit has χ² = 64.03 for 60 degrees of freedom. The viewer displays the corresponding heliocentric orbit.

## Confidence

The February 2019 VST measurement is supporting evidence. The 2015 CFHT prediction misses by 0.010″ when the fit uses the earlier VST centroid and by 0.067″ when it uses the remeasured one. The second test shares information with CFHT because the VST remeasurement started near a prediction that included CFHT.

The 2014 outlier rule was chosen after inspecting the search. Several Subaru sources require deblending and six Subaru image checks share noise with their reference images. Local scores measure filter response in units of nearby image scatter. They do not give a global false-alarm probability. The quoted orbit errors are formal 1σ estimates.

## Left out

Five UltraVISTA stacks helped guide the search but carry no weight in either fit. Weak signals on 7 April 2019 (HSC), 14 February 2020 (DECam) and 25 February 2023 (VST) also remain excluded. The 2023 images reach an estimated 5σ depth of r ≈ 23.70–23.81. A source at r ≈ 24.8 would produce a score of only about 1.8–2.0.

## Open questions

Can a later observation extend the arc? Reports of other asteroids suggest five possible Rubin visits in April 2026. On 14 April, two reports of 2015 GZ80 lie 32.1″ and 20.5″ from the predicted track. Detector coverage and depth remain unverified. Twelve February 2020 Subaru visits could extend the existing season by several weeks.

For Rubin Observatory (`X05`) on **15 March 2027 at 06:00 UTC**, the 33-position fit predicts **RA 176.73797°, Dec +5.68558°**. The formal 1σ ellipse has semiaxes 0.94″ × 0.08″. The major semiaxis was 10.67″ with the original 29 positions and is 1.00″ with VST omitted. Changing the weights gives 0.80″–1.31″ for the 33-position fit.

## Reproduce

Run `verify_5opp_orbit.py` to refit the supplied astrometry and check omitted seasons, weighting assumptions and Rubin predictions. The verification guide describes how the images were measured and which tests the code reproduces.

## Acknowledgments

Álvaro Menjón directed the search and used AI tools for code, image analysis, orbit fitting, cross-checks and drafting. The verification guide lists the observing programs and archives.

## Corrections

- 2026-12-11 · [Original four-night DECam finding and revision history](https://github.com/macrogrants/skydex/blob/0e9c01cccb31d515916e52d12ef4ce767df9b4af/findings/decam-cosmos-kbo1.md#corrections).
- 2026-12-12 · Eight Subaru positions extended the arc to two oppositions (6.97 years), superseding the four-night distance estimate.
- 2026-12-12 · New DECam and CFHT measurements support two further oppositions. The revised orbit also predicts the previously uncertain February 2019 VST feature. The VST stack remains a separate sensitivity check. The guide documents the revised 2014 calibration, CFHT shutter timing, VST exposure lengths and 2023 depth estimate.
