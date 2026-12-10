---
id: gaia-dr4-ns-candidates-10
name: Gaia DR4 6687541573416724608
batch_count: 10
short_description: Ten Gaia DR4 neutron-star candidates; archival spectra agree with the lead star's DR4 orbit
subtitle: Dark companions of 1.5–2.3 Msun in Gaia DR4 astrometric orbits · 3 tier A, 4 B, 3 C · candidates
claim: Ten Gaia DR4 astrometric binaries whose orbits imply unseen companions above 1.4 Msun (neutron-star candidates),
  each refitted from DR4's per-visit astrometry. For the lead star, Gaia DR4 6687541573416724608 (already a DR3
  candidate of El-Badry et al. 2026), Gaia's own epoch velocities and three archival FEROS velocities agree with
  the DR4 orbit, which implies a 1.51–1.58–1.66 Msun companion.
claim_type: 'batch of candidates: independent check of 1 known candidate, independent recovery of 4 listed a day
  earlier by another author, and 5 with no earlier listing found'
status: candidate
kind: compact-object-candidate
moving: false
discoverer: Yuvraj Fowdar (@Antimatter543)
discovered_date: '2026-12-04'
viewer: data-plot
coords:
  ra_deg: 301.926899
  dec_deg: -39.801545
  epoch_mjd: 57936.375
identifiers:
- Gaia DR4 6687541573416724608
- Gaia DR3 6687541573416724608
- UCAC4 251-188563
- Gaia DR4 3723361785181985280
- Gaia DR4 5256040690352632064
- Gaia DR4 1826472402163269120
- Gaia DR4 5805568321200905728
- Gaia DR4 4483329000943305344
- Gaia DR4 1339962382546739072
- Gaia DR4 1850894135919411840
- Gaia DR4 1319279645410447744
- Gaia DR4 2820326936759269760
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 60
  survey: auto
  blink_surveys: [dss2, 2mass]
  scale_label: 10" (~3,500 AU at 354 pc)
  figure: null
  figure_caption: null
summary_rows:
- label: sample
  value: 10 refitted candidates · 3 A, 4 B, 3 C
  dim: from 104 sources passing the catalogue steps; dark masses 1.56–2.27 Msun (medians)
- label: lead orbit
  value: P 1267.2 d · e 0.79 · m2 1.51–1.58–1.66 Msun
  dim: Gaia DR4 astrometric orbit, dark-companion mass, 16–50–84%
- label: velocity test
  value: '39 Gaia epoch RVs: χ² 41.8 for 38 dof'
  dim: 3 archival FEROS RVs within 0.7σ of DR4; DR3 orbit missed by 12–15σ
- label: RV-based mass
  value: 1.44–1.54–1.64 Msun
  dim: Gaia + FEROS velocities, without the parallax; 7% of draws below 1.4
- label: prediction
  value: +18.7 (17.3–20.2) km/s, mid-March 2027
  dim: Gaia's velocity scale, Gaia+FEROS fit; without a companion ~+3.6 km/s
- label: newness
  value: 1 known · 4 recovered · 5 earliest listing found
  dim: checked 2026-12-10 against SIMBAD, VizieR, Gaia, arXiv, Zenodo, Skydex
viewer_data:
  export_pill: Gaia DR4 6687541573416724608 + 9 · lead star's RVs follow its DR4 orbit · m2 ≈ 1.58 Msun
  plot:
    mode: timeseries
    x_label: Year
    y_label: Radial velocity (km/s, Gaia scale)
    y_ref: 3.6
    legend_pos: top-left
    series:
    - label: Gaia DR4 epoch RVs (39)
      color: '#2563eb'
      style: points
      points:
      - [2014.8942, 4.62, 5.27]
      - [2014.8947, 4.17, 5.25]
      - [2014.9221, 10.35, 6.2]
      - [2014.9223, 13.41, 8.05]
      - [2015.1772, 8.19, 3.75]
      - [2015.6801, 0.99, 2.62]
      - [2015.6803, 2.56, 2.7]
      - [2015.733, 0.12, 2.99]
      - [2015.8212, -5.23, 3.58]
      - [2016.2019, -4.34, 3.81]
      - [2016.3448, -25.68, 5.12]
      - [2016.7064, 18.27, 10.53]
      - [2016.8492, 18.37, 2.43]
      - [2017.2289, 12.29, 3.41]
      - [2017.3021, 13.71, 8.77]
      - [2017.3733, 9.45, 2.81]
      - [2017.7348, 10.11, 3.76]
      - [2017.8146, 10.5, 3.71]
      - [2018.2569, 3.82, 3.6]
      - [2018.3438, 1.89, 3.18]
      - [2018.4006, 0.01, 5.07]
      - [2018.8537, -9.5, 5.33]
      - [2018.901, 4.09, 3.03]
      - [2018.9012, -2.03, 3.92]
      - [2019.1567, -3.93, 4.06]
      - [2019.18, 1.01, 7.31]
      - [2019.286, 2.34, 3.45]
      - [2019.3905, -6.64, 2.54]
      - [2019.3907, 2.29, 3.0]
      - [2019.4222, -0.75, 3.13]
      - [2019.4227, -2.83, 3.95]
      - [2019.6663, -12.75, 3.55]
      - [2019.6665, -15.03, 3.91]
      - [2019.6932, -5.79, 3.01]
      - [2019.7981, -8.94, 3.68]
      - [2019.9014, -12.69, 2.91]
      - [2019.9016, -20.56, 4.74]
      - [2019.9277, -22.26, 5.2]
      - [2019.9284, -18.48, 3.83]
    - label: FEROS archival RVs (3, measured here)
      color: '#dc2626'
      style: points
      points:
      - [2022.644, -1.36, 0.16]
      - [2023.3478, -15.75, 0.16]
      - [2023.4519, -21.87, 0.16]
    - label: 'Prediction: DR4 orbit fitted to Gaia RVs (median)'
      color: '#6b7280'
      style: line
      points:
      - [2026.8323, -15.99]
      - [2026.8734, -18.4]
      - [2026.9144, -21.29]
      - [2026.9555, -24.21]
      - [2026.9966, -23.16]
      - [2027.0376, -7.6]
      - [2027.0787, 8.95]
      - [2027.1198, 15.13]
      - [2027.1608, 16.96]
      - [2027.2019, 17.4]
      - [2027.243, 17.29]
      - [2027.2841, 16.98]
      - [2027.3251, 16.59]
      - [2027.3662, 16.15]
      - [2027.4073, 15.7]
      - [2027.4483, 15.27]
      - [2027.4894, 14.85]
      - [2027.5305, 14.44]
      - [2027.5715, 14.04]
      - [2027.6126, 13.67]
      - [2027.6537, 13.3]
      - [2027.6947, 12.94]
      - [2027.7358, 12.59]
      - [2027.7769, 12.26]
      - [2027.8179, 11.94]
      - [2027.859, 11.61]
      - [2027.9001, 11.3]
      - [2027.9411, 11.0]
      - [2027.9822, 10.7]
      - [2028.0233, 10.41]
      - [2028.0643, 10.11]
      - [2028.1054, 9.83]
      - [2028.1465, 9.54]
      - [2028.1875, 9.27]
      - [2028.2286, 9.0]
      - [2028.2697, 8.73]
      - [2028.3107, 8.46]
      - [2028.3518, 8.2]
      - [2028.3929, 7.94]
      - [2028.4339, 7.68]
      - [2028.475, 7.42]
      - [2028.5161, 7.15]
      - [2028.5572, 6.88]
      - [2028.5982, 6.63]
      - [2028.6393, 6.37]
      - [2028.6804, 6.1]
      - [2028.7214, 5.84]
      - [2028.7625, 5.58]
      - [2028.8036, 5.3]
      - [2028.8446, 5.03]
      - [2028.8857, 4.76]
      - [2028.9268, 4.49]
      - [2028.9678, 4.22]
      - [2029.0089, 3.94]
      - [2029.05, 3.65]
      - [2029.091, 3.35]
      - [2029.1321, 3.05]
      - [2029.1732, 2.75]
      - [2029.2142, 2.43]
      - [2029.2553, 2.1]
      - [2029.2964, 1.78]
      - [2029.3374, 1.45]
      - [2029.3785, 1.11]
      - [2029.4196, 0.77]
      - [2029.4606, 0.4]
      - [2029.5017, 0.02]
      - [2029.5428, -0.38]
      - [2029.5838, -0.79]
      - [2029.6249, -1.22]
      - [2029.666, -1.67]
      - [2029.707, -2.13]
      - [2029.7481, -2.63]
      - [2029.7892, -3.15]
      - [2029.8303, -3.7]
      - [2029.8713, -4.29]
      - [2029.9124, -4.93]
      - [2029.9535, -5.61]
      - [2029.9945, -6.36]
      - [2030.0356, -7.21]
      - [2030.0767, -8.12]
      - [2030.1177, -9.17]
      - [2030.1588, -10.31]
      - [2030.1999, -11.65]
      - [2030.2409, -13.18]
      - [2030.282, -15.01]
      - [2030.3231, -17.23]
      - [2030.3641, -19.85]
reproduce:
  command: python3 -c "import csv; [print(r['source_id'], r['tier'], r['claim_type']) for r in csv.DictReader(open('findings/code/gaia-dr4-ns-candidates-10/catalog.csv'))]"
  files:
  - path: findings/code/gaia-dr4-ns-candidates-10/catalog.csv
    label: 'All 10 candidates: orbit, masses, refit results, tier, prior listings'
  - path: findings/code/gaia-dr4-ns-candidates-10/rvs_6687541573416724608.csv
    label: 'Lead star: 39 Gaia DR4 epoch RVs and 3 FEROS RVs (the plotted points)'
  - path: findings/code/gaia-dr4-ns-candidates-10/rv_forecast_6687541573416724608.csv
    label: 'Lead star: predicted RV 2026-11 to 2030-05 (Gaia-only fit)'
  - path: findings/code/gaia-dr4-ns-candidates-10/known_check_2026-12-10.csv
    label: Known-object check, one row per candidate
  repo: https://github.com/Antimatter543/oddball-worlds/tree/8a265377164074493b6e8e7104b6ea4698488bc8
  data_inputs: 'Gaia DR4 (released 2026-12-02): nss_two_body_orbit, nss_masses, gaia_source, per-visit astrometry
    (DataLink) and epoch RVs; Gaia DR3 nss_two_body_orbit; ESO archive reduced FEROS spectra of the lead star (2022-08-24,
    2023-05-08, 2023-06-15; El-Badry et al.''s programmes).'
credit:
  observed_by: ESA Gaia (DR4, DR3); ESO MPG 2.2 m / FEROS (archival)
  measured_by: Yuvraj Fowdar (analysis code and text written with AI coding agents, Anthropic's Claude, directed
    and checked by the author)
  found_by: Yuvraj Fowdar (@Antimatter543); lead star first flagged by El-Badry et al. 2026 from Gaia DR3
data:
  survey: Gaia DR4 + ESO archive
  release: Gaia DR4 (2026-12-02); ESO Science Archive reduced FEROS spectra
  usage_rules: 'Public archive data. Gaia data: ESA/Gaia/DPAC. ESO data: ESO Science Archive Facility.'
known_check:
  date: '2026-12-10'
  sources:
  - SIMBAD (CfA mirror TAP; CDS answered 404), 5" cone around each DR4 position, object types and reference lists;
    control CM Dra resolves
  - 'VizieR 5" cones per candidate (CfA mirror; IDIA answered 502): Shahaf+2023 AMRF (J/MNRAS/518/2991), Mueller-Horn+2026
    (J/A+A/709/A62), Gaia DR3 NSS (I/357), VSX (B/vsx); positive control: the lead star is found in J/A+A/709/A62
    and I/357. The all-VizieR cone answered for 3 of 10 (others recorded as not checked)'
  - 'Gaia DR3 at ESA TAP: nss_two_body_orbit, nss_non_linear_spectro, nss_acceleration_astro and variability tables,
    by source_id'
  - El-Badry et al. 2026 (OJAp, doi:10.33232/001c.172274) candidate tables and their public RV release (CaltechDATA
    doi:10.22002/0jxb3-ny611), by identifier
  - 'Zenodo: metadata search for each identifier, plus the files (text, archives, PDFs via pdftotext) of every Gaia
    DR4 compact-companion record created 2026-12-02 to 2026-12-10 found by eight DR4 searches'
  - arXiv API and OpenAlex search for each identifier
  - 'Skydex: findings/ on main (3ff4cfe, fetched 2026-12-10) and the diffs of all open PRs (#64, #68, #73, #75,
    #80) by identifier'
  result: 'The lead star, Gaia DR4 6687541573416724608, is a known candidate: El-Badry et al. 2026 list it from
    its Gaia DR3 orbit (SIMBAD UCAC4 251-188563, type SB*; also in Mueller-Horn et al. 2026''s DR3 table), so here
    it is an independent check with new velocity evidence, not a discovery. Four others (3723361785181985280, 5805568321200905728,
    4483329000943305344, 1319279645410447744) were listed first by Paliwal (Zenodo doi:10.5281/zenodo.24764959,
    record created 2026-12-03 00:17 UTC); here they are independent recoveries. For the remaining five (5256040690352632064,
    1826472402163269120, 1339962382546739072, 1850894135919411840, 2820326936759269760) no listing earlier than
    this list was found; it was public on GitHub by 2026-12-04 02:46 UTC at the latest (commit 1c0a945, cited by
    the independent cross-check doi:10.5281/zenodo.24810179). Since then all ten have been listed or discussed in
    other Zenodo notes (2026-12-04 to 2026-12-09; per-candidate list in catalog.csv), and 5805568321200905728 has
    its own Skydex entry. None is in Shahaf+2023''s AMRF table or VSX; only the lead star is in Mueller-Horn+2026
    or Gaia DR3''s orbit tables. None has a SIMBAD entry except the lead star and 1850894135919411840 (BDS 11066
    Q); no arXiv or OpenAlex hits. Zenodo search covers record metadata plus the files of 104 DR4-related records
    found by keyword; notes with other wording or only on other servers could be missed. ''Not found'' means not
    found in these sources on 2026-12-10.'
reported_to: Zenodo note doi:10.5281/zenodo.24819951 (Fowdar, 2026-12-04); independently cross-checked in doi:10.5281/zenodo.24810179
  (another author, 2026-12-04)
---

## Evidence
- **Lead star, Gaia DR4 6687541573416724608 (tier A).** Its DR4 astrometric orbit (P = 1267.2 d, e = 0.79)
  implies a dark companion of 1.51–1.58–1.66 Msun (16th–50th–84th percentiles). Two velocity data sets that the
  orbit did not use follow it: the 39 Gaia DR4 epoch radial velocities match the predicted curve with only the
  systemic velocity fitted (χ² = 41.8 for 38 degrees of freedom), and radial velocities measured here from the three
  reduced FEROS spectra in the ESO archive (2022–2023, taken by El-Badry et al.'s programmes) agree with the DR4
  orbit to within 0.7σ, while missing the older DR3 orbit's predictions for the 2023 dates by 12–15σ. Gaia and
  FEROS velocities together give, without using the parallax, a companion mass of 1.44–1.54–1.64 Msun (7% of draws
  below 1.4 Msun). The FEROS spectra show no second set of lines (a star giving more than about 5% of the light would
  have been seen at velocity offsets of 30 km/s or more) and no barium or yttrium enhancement.
- **Nine further candidates** rest on DR4 astrometry alone. All ten were refitted from DR4's per-visit astrometry
  (DR4's published orbit reproduces DR4's goodness-of-fit to 1e-7 for every source), with a global period search,
  100 noise and 100 scan-angle simulations, a 200-sample bootstrap, a drop-one-year jackknife and a blend model.
  As a control, the same refit fails all six rows that the DR4 black-hole table refutes and passes both it grades
  solid.
- **Batch method and false-positive rate.** From DR4's mass and orbit tables (4,060,132 astrometric mass rows):
  dark-companion mass recomputed by Monte Carlo from a0, parallax (bias-corrected) and P, 16th percentile
  > 1.4 Msun; astrometric mass-ratio function class III with a0 lowered by 1σ (no main-sequence star or pair fits);
  visible star on the main sequence, m1 ≤ 1.2 Msun and lighter than its companion; orbit quality (significance
  ≥ 8, parallax/error ≥ 10, e < 0.9, 10 < P < 2000 d, no orbit-fit flags). 104 sources outside DR4's black-hole
  table pass; 24 are then excluded (scan-angle harmonic at P < 1 yr, off the main
  sequence, below 1.4 Msun with their own parallax bias, or image-shape flags), and short-period (< 130 d) sources are set
  aside because their Gaia epoch velocities move 3–88σ less than their orbits require. Ten long-period sources were refitted (the cap of this pass). Expected contamination from lighter
  (1.0–1.4 Msun) companions measured high: roughly one in six for precise masses (mass log-width ≤ 0.12), and as
  many as pass the cut for imprecise ones; this estimate is crude and errs high. Two of the ten (4483329000943305344,
  1339962382546739072) are in the imprecise class.

## Measured
| Gaia DR4 | tier | P (d) | e | m2, dark (Msun, 16-50-84%) | d (pc) | G | prior listing (2026-12-10) | note |
|---|---|---:|---:|---|---:|---:|---|---|
| 6687541573416724608 | A | 1267 | 0.79 | 1.51–1.58–1.66 | 354 | 12.1 | independent check of a known candidate | Gaia epoch RVs and archival FEROS RVs follow the DR4 orbit |
| 3723361785181985280 | A | 648 | 0.27 | 1.59–1.68–1.77 | 697 | 15.4 | independent recovery | all tests pass; DR4 astrometry only (too faint for Gaia epoch RVs) |
| 5256040690352632064 | A | 776 | 0.43 | 1.56–1.74–1.95 | 1714 | 15.7 | earliest listing found | all tests pass; DR4 astrometry only; at 1.7 kpc the parallax-bias correction is worth ~30% in mass |
| 1826472402163269120 | B | 975 | 0.54 | 1.51–1.69–1.89 | 1400 | 16.1 | earliest listing found | G = 20.0 star 1.46" away; passes the blend test but could bias some transits |
| 5805568321200905728 | B | 1224 | 0.71 | 1.57–1.71–1.86 | 1133 | 14.7 | independent recovery | scan-angle residual signal at 5.2 sigma |
| 4483329000943305344 | B | 734 | 0.56 | 1.86–2.27–2.77 | 2256 | 16.2 | independent recovery | mass uncertain by about +-20%; lighter companions measured high could explain it |
| 1339962382546739072 | B | 787 | 0.63 | 1.77–2.10–2.55 | 1143 | 17.3 | earliest listing found | mass uncertain by about +-18%; significance 14.4 < 15 |
| 1850894135919411840 | C | 1720 | 0.60 | 1.50–1.56–1.62 | 548 | 12.8 | earliest listing found | joint astrometric + RV solution: astrometric mass 1.50-1.56-1.62, DR4 RV-based 1.20-1.39-1.59 |
| 1319279645410447744 | C | 1716 | 0.49 | 1.84–2.14–2.51 | 1427 | 16.9 | independent recovery | refit fails: period not pinned (dropping single years gives 2,206 or 3,947 d) |
| 2820326936759269760 | C | 1048 | 0.50 | 1.57–1.95–2.46 | 457 | 18.8 | earliest listing found | refit fails the bootstrap; 0.29 Msun M dwarf at 457 pc |

Tiers (assigned by the scripts before the El-Badry et al. listing of the lead star was found): **A**, the refit
passes every test, mass above 1.4 Msun at the 16th percentile in every estimate, significance ≥ 15, no scan-angle
warning, P < 1500 d, mass log-width ≤ 0.12, and not in any list checked at the time; **B**, the refit passes with a named doubt; **C**, a refit test fails or DR4's own mass is
≤ 1.4 Msun at the median. All positions, orbits and masses are from Gaia DR4 (J2017.5); `catalog.csv` has every
column, including the refit results and DR4's own masses.

## Inferred
- A dark companion of 1.4 Msun or more around a main-sequence star is most simply a neutron star, but the data do
  not distinguish a neutron star from a massive white dwarf, a close pair of white dwarfs, or a white dwarf with a
  faint red dwarf. These are candidates, not discoveries.
- The masses assume the companion gives no light; a luminous companion would make the true mass different.
- **Prediction for the lead star** (the test that would strengthen or break it): on Gaia's velocity scale, +18.7
  (17.3–20.2) km/s on 2027-03-15 from the Gaia+FEROS fit (Gaia's velocities alone: +17.4, 16.0–18.8, on
  2027-03-16); subtract about 0.4 km/s on the FEROS scale. Without a companion the star would stay near +3.6 km/s.
  Periastron is about 2027-01-15, near solar conjunction.

## Confidence
- Orbits, masses, refit tests and the FEROS velocities are computed. The lead star's velocity agreement is the only
  test independent of DR4 astrometry; for the other nine, everything rests on DR4 astrometry, and a systematic
  shared by all transits would not be caught by the refit.
- The tier thresholds and the first catalogue cuts were tuned after seeing which known objects they removed, so the
  recovery of known objects is not an independent test. The up-scatter estimate treats measured masses as true.
- "Neutron star" is a judgment call on the mass; no measurement here separates it from white-dwarf alternatives.

## Left out
- The other 94 of the 104 sources (tiers D, E and X) are in the oddball-worlds repo
  (`results/gaia_bh/gaia_ns_candidates.csv`) but not in this batch: 32 long-period sources were not refitted, 38
  short-period ones fail the velocity test as a group, 24 were excluded.
- A search for black holes outside DR4's black-hole table, which left 1 of 2,618 sources (most likely a spurious
  orbit), is not part of this entry.
- No new spectra were taken; only one low-resolution LAMOST velocity exists for any of the nine (1850894135919411840),
  and it neither supports nor undermines the orbit.
- The Zenodo note (doi:10.5281/zenodo.24819951) says no dedicated DR4 neutron-star list was found on 3–4 December
  2026; that is superseded: Paliwal's list (doi:10.5281/zenodo.24764959) was created on Zenodo at 2026-12-03
  00:17 UTC and shares four candidates.

## Open questions
- Radial velocities of the lead star in 2027 (from mid-March, when it is observable from La Silla) test the
  prediction above; a velocity curve over the periastron passage would fix the mass function directly.
- Spectra or epoch RVs of the nine DR4-only candidates; the two tier-A ones (3723361785181985280, 5256040690352632064)
  are G = 15.4–15.7.
- 5805568321200905728 has a separate Skydex entry (Sullivan, 2026-12-09), which finds the orbit preferred over a
  scan-angle harmonic model. Here its refit passes but leaves a 3rd/5th scan-angle harmonic in the residuals at
  5.2σ (the criterion DR4's black-hole paper applies to short periods), so it is tier B; the two analyses have not
  been compared in detail.

## Reproduce
Analysis code: [oddball-worlds](https://github.com/Antimatter543/oddball-worlds) at commit `8a26537`,
`spikes/gaia_bh/ns_search/` (catalogue steps, refits, `rv_standout.py`, `feros_rv.py`, `upscatter.py`); full
write-up `docs/spikes/gaia_ns_search.md`; paper source `paper/` (also on Zenodo, doi:10.5281/zenodo.24819951).
An independent cross-check of the list (doi:10.5281/zenodo.24810179, another author) reproduced the catalogue
masses of all 104 rows to within 1.3%. The attached `catalog.csv` and RV tables need no code to read.

## Corrections
- 2026-12-10: first posting. Adds the 2026-12-10 known-object check, which found Paliwal's earlier list and later
  notes by other authors on six of the ten.
