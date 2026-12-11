---
id: gaia-dr4-published-unbound-stars-audit
name: Gaia DR4 audit of 55 published 'unbound' high-velocity stars
short_description: All 55 Gaia DR2/EDR3 unbound candidates are slower in DR4; none has P_ub ≥ 0.5
claim: Re-measured with Gaia DR4, none of the 55 stars published as probably unbound from Gaia DR2/EDR3 radial velocities (Hattori+2018, Marchetti+2019, Marchetti 2021) is unbound at its median speed; 17 are bound even at their 3-sigma upper speed with a low escape speed, 33 are not yet excluded, and 5 have low-quality DR4 data.
claim_type: null-result
kind: hypervelocity-star-audit
moving: false
discoverer: Sam Shapley (@samshapley)
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Gaia DR4 (55 sources, listed in reproduce/results/audit.csv)
summary_rows:
- label: sample
  value: 55 published P_ub ≥ 0.5 stars
  dim: Hattori+2018 (23 unique), Marchetti+2019 (20), Marchetti 2021 (12)
- label: DR4 speed
  value: lower for 55 / 55
  dim: median 578 → 413 km/s; DR4 parallax larger for 35 / 44 DR2 stars
- label: unbound at median
  value: 0 / 50 with good DR4 data
  dim: largest DR4 P_ub = 0.12 (McMillan17, escape to infinity)
- label: bound at 3σ
  value: 17 / 50
  dim: would need v_esc(R0) < 478 km/s (Deason+2019 2σ low)
- label: not excluded
  value: 33 / 50
  dim: 3σ parallax tails still reach escape speed
viewer_data:
  plot:
    mode: scatter
    x_label: Published Galactocentric speed (km/s)
    y_label: Gaia DR4 median Galactocentric speed (km/s)
    x_min: 450
    x_max: 950
    y_min: 150
    y_max: 650
    y_ref: 606
    legend_pos: bottom-right
    annotations:
    - x: 460
      y: 615
      text: v_esc at the Sun (McMillan17)
      align: left
      color: '#475569'
    series:
    - label: bound at 3σ (17)
      color: '#2563eb'
      style: points
      points:
      - - 504.4
        - 397.4
      - - 523.4
        - 407.5
      - - 530.4
        - 337.4
      - - 541.6
        - 312.6
      - - 563.0
        - 243.0
      - - 581.1
        - 382.9
      - - 500.9
        - 384.0
      - - 598.3
        - 188.8
      - - 508.9
        - 412.8
      - - 536.3
        - 346.2
      - - 574.7
        - 380.9
      - - 605.0
        - 253.4
      - - 579.0
        - 225.5
      - - 545.0
        - 239.0
      - - 567.0
        - 209.0
      - - 875.0
        - 269.6
      - - 583.0
        - 376.4
    - label: not excluded at 3σ (33)
      color: '#d97706'
      style: points
      points:
      - - 604.0
        - 425.7
      - - 524.0
        - 404.0
      - - 555.0
        - 418.2
      - - 606.0
        - 456.8
      - - 496.5
        - 401.9
      - - 523.6
        - 489.7
      - - 539.2
        - 435.8
      - - 566.7
        - 436.8
      - - 695.0
        - 482.1
      - - 613.0
        - 423.5
      - - 585.0
        - 456.6
      - - 766.0
        - 497.9
      - - 702.0
        - 478.7
      - - 671.0
        - 383.5
      - - 617.0
        - 295.5
      - - 536.9
        - 438.5
      - - 528.9
        - 465.0
      - - 572.9
        - 474.4
      - - 609.0
        - 299.8
      - - 577.1
        - 471.1
      - - 502.9
        - 433.6
      - - 502.6
        - 384.1
      - - 537.3
        - 439.2
      - - 747.0
        - 514.2
      - - 729.0
        - 441.6
      - - 630.0
        - 438.5
      - - 642.0
        - 511.1
      - - 560.0
        - 435.2
      - - 547.0
        - 438.8
      - - 578.1
        - 436.8
      - - 658.0
        - 401.5
      - - 698.0
        - 444.2
      - - 587.0
        - 484.0
    - label: low-quality DR4 RV or parallax (5)
      color: '#94a3b8'
      style: points
      points:
      - - 693.0
        - 344.3
      - - 551.0
        - 249.7
      - - 600.0
        - 360.1
      - - 664.0
        - 447.2
      - - 747.0
        - 183.1
reproduce:
  command: cd findings/code/gaia-dr4-published-unbound-stars-audit && sh run.sh
  files:
  - path: findings/code/gaia-dr4-published-unbound-stars-audit/run.sh
    label: Runs the audit (Gaia archive TAP; builds the McMillan17 grid on first run)
  - path: findings/code/gaia-dr4-published-unbound-stars-audit/audit.py
    label: ID mapping DR2→DR3→DR4, Monte Carlo speeds, 3σ test, categories
  - path: findings/code/gaia-dr4-published-unbound-stars-audit/kin.py
    label: Galactocentric frame, McMillan17 escape speed, Monte Carlo draws
  - path: findings/code/gaia-dr4-published-unbound-stars-audit/tap.py
    label: Gaia archive TAP helper
  - path: findings/code/gaia-dr4-published-unbound-stars-audit/audit_list.csv
    label: 'Input list: the 56 published rows with P_ub ≥ 0.5 (55 unique stars), fixed before scoring'
  - path: findings/code/gaia-dr4-published-unbound-stars-audit/results/audit.csv
    label: Per-star result table
  - path: findings/code/gaia-dr4-published-unbound-stars-audit/results/audit_summary.json
    label: Category counts
  repo: null
  data_inputs: 'Gaia DR4 gaia_source, gaiadr4.dr3_neighbourhood, gaiadr3.dr2_neighbourhood and gaiadr2.gaia_source from the ESA Gaia archive TAP (queried 2026-12-11). Published lists read from the papers'' LaTeX source on arXiv: 1805.03194 Table 1, 1804.10607 Table 1, 2012.02123 P_ub > 0.5 table.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Gaia DR4 astrometry and RVS radial velocities
  found_by: 'Original candidates: Hattori et al. 2018; Marchetti, Rossi & Brown 2019; Marchetti 2021. This audit: Sam Shapley'
data:
  survey: Gaia
  release: DR4 (with DR2/EDR3 for identifiers and comparison)
  usage_rules: ESA Gaia data, cite Gaia Collaboration
known_check:
  date: '2026-12-11'
  sources:
  - Skydex findings (only DESI-based HVS finding desi-2305843022006328308; no overlap)
  - arXiv Gaia DR4 listing (no DR4 hypervelocity paper found)
  - 'Marchetti 2022 (arXiv:2206.06962): no robust DR3 candidates above 700 km/s'
  result: No published DR4 re-assessment of these stars found.
reported_to: not yet
---

## Evidence

- **Same method on every star.** Each published ID was mapped to Gaia DR4 using the archive's own neighbourhood tables (DR2→DR3→DR4, best match; all 55 matched, largest separation 0.77″). We drew 20,000 samples of the DR4 parallax and proper motion (with correlations, `tentative_parallax_bias` removed and 0.015 mas added in quadrature) and of the RV. Each sample was put in the astropy Galactocentric frame (R0 = 8.122 kpc, v_sun = (12.9, 245.6, 7.78) km/s) and compared with the McMillan (2017) escape speed (to infinity; 606.6 km/s at the Sun).
- **Speeds dropped for every star.** For all 55 stars the DR4 median speed is below the published one (median 578 → 413 km/s). The DR4 parallax is larger than DR2's for 35 of the 44 DR2-era stars, so they are closer and slower. The radial velocities barely changed (median |ΔRV| < 1 km/s for the Hattori stars), with one exception: Gaia DR2 5932173855446728064, published at −614 km/s, has a DR4 RV of +22 km/s (low S/N, ESN 6).
- **3σ test with a low escape speed.** For each star we found the escape speed at the Sun that would be needed for its 99.87th-percentile speed to just escape, rescaling the McMillan17 curve by one factor. 17 stars would need v_esc(R0) < 478 km/s, the 2σ low end of Deason et al. (2019): they are bound. The other 33 stars with good DR4 data are not excluded. Their 3σ tails come from parallaxes with parallax_over_error ≈ 6–20.
- **Category rules were fixed before scoring.** They are in the pre-registration of the project this came from (Gaia DR4 search for unbound stars, amendment A5).

## Measured

Per-star DR4 source_id, RV, parallax, speed percentiles, critical escape speed and category: `results/audit.csv`.

## Inferred

None of the published DR2/EDR3 "probably unbound" stars is unbound in DR4 at the median speed: the largest DR4 P_ub is 0.12. The earlier unbound status came from parallaxes that were too small (or negative) in DR2/EDR3. This assumes the McMillan17 potential and the astropy solar motion; with a lower escape speed, the 33 "not excluded" stars are the ones that could still become unbound.

## Confidence

High for "none is unbound at the median speed in DR4": this is computed, and the largest P_ub (0.12) is far from 0.5. Moderate for "17 are bound beyond doubt": it depends on the escape-speed floor chosen.

## Left out

- 5 stars have low-quality DR4 data (rv_expected_sig_to_noise < 10 or parallax_over_error < 5) and are reported but not judged.
- One star appears in both Marchetti+2019 and Marchetti 2021 and is counted once.
- Context from the same search: S5-HVS1 (Koposov+2020) has no valid DR4 RV. It is flagged invalid, and the invalid value is −489 km/s against a true value of about +1017. Gaia RVs cannot test the known faint hypervelocity stars.

## Open questions

- Whether any of the 33 "not excluded" stars becomes unbound with a better distance (spectrophotometric, or DR5).
- An independent RV for the star whose DR2 RV changed sign.

## Reproduce

`sh run.sh` in the code folder; output in `results/`. Needs numpy, scipy, astropy, pyvo and galpy, and the public ESA Gaia archive.

## Corrections
