---
id: tess-exomoon-trojan-limits
name: TESS exomoon and Trojan limits for 281 planets
batch_count: 281
short_description: No Trojan companions at L4/L5 of 281 TESS planets and no moons of 42; radius limits from injections
claim: A search of TESS 2-minute light curves finds no transiting Trojan companion at the L4 or L5 point of 281 planets (median
  limit 1.0 Earth radius for a body fixed at the point, 1.75 for 10 degrees of libration; stacked limit about 0.6 Earth radius
  per planet) and no moon of 42 planets with periods of 10 to 232 days (orbital-sampling test; moons of 2 to 4 Earth radii
  excluded for 10 of them). Ten Trojan windows and one moon statistic exceed the fixed thresholds; each is traced to the planet's
  own displaced transit, a single event, a phase curve, stellar variability or the planet's controls.
claim_type: null-result
status: candidate
kind: exomoon-and-trojan-null-result
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- GJ 143 b
- HAT-P-15 b
- HATS-17 b
- HD 191939 c
- HD 207897 b
- HD 332231 b
- HR 858 b
- HR 858 c
- K2-115 b
- NGTS-35 b
- TOI-1136 d
- TOI-1227 b
- TOI-1231 b
- TOI-1232 b
- TOI-1278 b
- TOI-1386 b
- TOI-1669 c
- TOI-1670 c
- TOI-1710 b
- TOI-1775 b
- TOI-1823 b
- TOI-1836 b
- TOI-1899 b
- TOI-199 b
- TOI-201 b
- TOI-2145 b
- TOI-216.01
- TOI-2202 b
- TOI-2267 c
- TOI-2322 c
- TOI-2525 c
- TOI-257 b
- TOI-431 d
- TOI-4406 b
- TOI-4409 b
- TOI-4504 c
- TOI-4504 d
- TOI-4507 b
- TOI-4600 b
- TOI-4641 b
- TOI-481 b
- TOI-5153 b
- TOI-558 b
- TOI-700 c
- TOI-712 c
- TOI-791 b
- TOI-791 c
- TOI-883 b
- WASP-130 b
- WASP-18 b
- pi Men c
summary_rows:
- label: Trojan search
  value: 291 planets, 243 stars
  dim: 3267 sector light curves, about 32,800 planet orbits; own transit recovered for 281
- label: L4/L5 windows above 5 sigma
  value: 10 of 562; no candidate
  dim: 'controls: 3 of 562 offset windows, 4 of 562 inverted, 32 of 5620 wrong-period'
- label: Trojan radius limit, per planet
  value: median 1.0 R_earth
  dim: fixed at L4/L5, 270 planets; 1.75 R_earth with 10 deg libration (264); best 0.3
- label: Trojan stack
  value: 'no dip: +0.16, +0.25 ppm'
  dim: control scatter 0.44 ppm; a 0.6 R_earth body at every planet would have been claimed
- label: Moon search
  value: 42 planets, 457 transits
  dim: P = 10 to 232 d; 1 of 42 at D >= 25, below its own controls; controls 18 of 967
- label: Moon radius limit
  value: 2.0 to 4.0 R_earth
  dim: 10 planets (registered rule); no tested radius recovered for 32
- label: Timing
  value: 18 of 37 planets with significant TTV
  dim: none attributed to a moon; one formal pass of the phase test needs a moon heavier than the planet
viewer_data:
  export_pill: No Trojans at 281 TESS planets, no moons at 42
  plot:
    mode: scatter
    x_label: Longitude offset from the planet (deg; L4 = -60, L5 = +60)
    y_label: Stacked relative flux (ppm)
    highlight_x:
    - -60
    - 60
    y_ref: 0
    series:
    - label: Stack of 281 planets, 6-deg bins
      color: '#257de0'
      style: points
      points:
      - - -171.0
        - 2.288
        - 1.528
      - - -165.0
        - 0.203
        - 0.713
      - - -159.0
        - -1.094
        - 0.625
      - - -153.0
        - 1.227
        - 0.604
      - - -147.0
        - -0.153
        - 0.598
      - - -141.0
        - 0.652
        - 0.594
      - - -135.0
        - 0.4
        - 0.595
      - - -129.0
        - 0.458
        - 0.596
      - - -123.0
        - 2.917
        - 0.596
      - - -117.0
        - 0.972
        - 0.593
      - - -111.0
        - 1.051
        - 0.592
      - - -105.0
        - 1.528
        - 0.591
      - - -99.0
        - 1.028
        - 0.59
      - - -93.0
        - -0.554
        - 0.592
      - - -87.0
        - 0.165
        - 0.592
      - - -81.0
        - -0.293
        - 0.588
      - - -75.0
        - -0.032
        - 0.588
      - - -69.0
        - -1.495
        - 0.586
      - - -63.0
        - 1.01
        - 0.588
      - - -57.0
        - 1.225
        - 0.589
      - - -51.0
        - 1.645
        - 0.592
      - - -45.0
        - -0.178
        - 0.59
      - - -39.0
        - -2.782
        - 0.59
      - - -33.0
        - -2.52
        - 0.59
      - - -27.0
        - -0.183
        - 0.596
      - - -21.0
        - -0.633
        - 0.598
      - - -15.0
        - 1.683
        - 0.607
      - - -9.0
        - 0.687
        - 0.655
      - - -3.0
        - -1.165
        - 1.157
      - - 3.0
        - 1.822
        - 1.15
      - - 9.0
        - 0.997
        - 0.658
      - - 15.0
        - -0.229
        - 0.611
      - - 21.0
        - -1.513
        - 0.598
      - - 27.0
        - -1.723
        - 0.599
      - - 33.0
        - 0.976
        - 0.593
      - - 39.0
        - 0.395
        - 0.594
      - - 45.0
        - -0.421
        - 0.589
      - - 51.0
        - 0.331
        - 0.59
      - - 57.0
        - -0.406
        - 0.591
      - - 63.0
        - 0.142
        - 0.591
      - - 69.0
        - -0.008
        - 0.588
      - - 75.0
        - 1.552
        - 0.586
      - - 81.0
        - 1.424
        - 0.587
      - - 87.0
        - 2.136
        - 0.587
      - - 93.0
        - 1.51
        - 0.589
      - - 99.0
        - -2.122
        - 0.59
      - - 105.0
        - -0.016
        - 0.589
      - - 111.0
        - 1.982
        - 0.587
      - - 117.0
        - 1.978
        - 0.586
      - - 123.0
        - 0.817
        - 0.584
      - - 129.0
        - -0.021
        - 0.583
      - - 135.0
        - -0.429
        - 0.586
      - - 141.0
        - -0.115
        - 0.587
      - - 147.0
        - 0.476
        - 0.594
      - - 153.0
        - -0.406
        - 0.602
      - - 159.0
        - 0.806
        - 0.626
      - - 165.0
        - 1.186
        - 0.718
      - - 171.0
        - 0.912
        - 1.536
    - label: Same after per-planet harmonic subtraction
      color: '#f47230'
      style: points
      points:
      - - -171.0
        - 1.534
        - 1.528
      - - -165.0
        - -0.124
        - 0.713
      - - -159.0
        - -1.441
        - 0.625
      - - -153.0
        - 0.826
        - 0.604
      - - -147.0
        - -0.606
        - 0.598
      - - -141.0
        - -0.055
        - 0.594
      - - -135.0
        - -0.414
        - 0.595
      - - -129.0
        - -0.403
        - 0.596
      - - -123.0
        - 2.041
        - 0.596
      - - -117.0
        - 0.106
        - 0.593
      - - -111.0
        - 0.192
        - 0.592
      - - -105.0
        - 0.722
        - 0.591
      - - -99.0
        - 0.279
        - 0.59
      - - -93.0
        - -1.236
        - 0.592
      - - -87.0
        - -0.431
        - 0.592
      - - -81.0
        - -0.728
        - 0.588
      - - -75.0
        - -0.324
        - 0.588
      - - -69.0
        - -1.641
        - 0.586
      - - -63.0
        - 1.039
        - 0.588
      - - -57.0
        - 1.434
        - 0.589
      - - -51.0
        - 2.004
        - 0.592
      - - -45.0
        - 0.347
        - 0.59
      - - -39.0
        - -2.116
        - 0.59
      - - -33.0
        - -1.722
        - 0.59
      - - -27.0
        - 0.344
        - 0.596
      - - -21.0
        - -0.135
        - 0.598
      - - -15.0
        - 1.986
        - 0.607
      - - -9.0
        - 0.638
        - 0.655
      - - -3.0
        - -2.104
        - 1.157
      - - 3.0
        - 0.83
        - 1.15
      - - 9.0
        - 0.837
        - 0.658
      - - 15.0
        - -0.141
        - 0.611
      - - 21.0
        - -1.37
        - 0.598
      - - 27.0
        - -1.633
        - 0.599
      - - 33.0
        - 1.306
        - 0.593
      - - 39.0
        - 0.616
        - 0.594
      - - 45.0
        - -0.347
        - 0.589
      - - 51.0
        - 0.225
        - 0.59
      - - 57.0
        - -0.697
        - 0.591
      - - 63.0
        - -0.269
        - 0.591
      - - 69.0
        - -0.528
        - 0.588
      - - 75.0
        - 0.926
        - 0.586
      - - 81.0
        - 0.711
        - 0.587
      - - 87.0
        - 1.349
        - 0.587
      - - 93.0
        - 0.708
        - 0.589
      - - 99.0
        - -2.942
        - 0.59
      - - 105.0
        - -0.826
        - 0.589
      - - 111.0
        - 1.213
        - 0.587
      - - 117.0
        - 1.261
        - 0.586
      - - 123.0
        - 0.155
        - 0.584
      - - 129.0
        - -0.609
        - 0.583
      - - 135.0
        - -0.953
        - 0.586
      - - 141.0
        - -0.547
        - 0.587
      - - 147.0
        - 0.277
        - 0.594
      - - 153.0
        - -0.496
        - 0.602
      - - 159.0
        - 0.77
        - 0.626
      - - 165.0
        - 1.095
        - 0.718
      - - 171.0
        - 0.131
        - 1.536
    legend_pos: top-right
reproduce:
  command: sh findings/code/tess-exomoon-trojan-limits/run_all.sh
  files:
  - path: findings/code/tess-exomoon-trojan-limits/PREREG_2026-12-11.md
    label: Target cuts, statistics, thresholds and controls, with seven dated amendments
  - path: findings/code/tess-exomoon-trojan-limits/LITERATURE.md
    label: What had been done before, with a note on which statements were read where
  - path: findings/code/tess-exomoon-trojan-limits/xlib.py
    label: 'Shared helpers: light curves, ephemeris refinement, masks, flattening'
  - path: findings/code/tess-exomoon-trojan-limits/01_targets.py
    label: Sector index and catalogue-only predictions
  - path: findings/code/tess-exomoon-trojan-limits/02_select.py
    label: Target selection
  - path: findings/code/tess-exomoon-trojan-limits/03_download.py
    label: Light-curve download from the public STScI bucket
  - path: findings/code/tess-exomoon-trojan-limits/04_expected.py
    label: Hill radius, stable range and expected moon signals
  - path: findings/code/tess-exomoon-trojan-limits/10_trojan.py
    label: Trojan windows, matched filter, controls, injections
  - path: findings/code/tess-exomoon-trojan-limits/11_trojan_summary.py
    label: Trojan tables, stack and limits
  - path: findings/code/tess-exomoon-trojan-limits/12_trojan_vet.py
    label: Follow-up of windows above threshold
  - path: findings/code/tess-exomoon-trojan-limits/20_moon.py
    label: 'Moon test: detrending, orbital-sampling fit, controls, timing, injections'
  - path: findings/code/tess-exomoon-trojan-limits/21_moon_summary.py
    label: Moon tables and limits
  - path: findings/code/tess-exomoon-trojan-limits/30_figures.py
    label: Figures
  - path: findings/code/tess-exomoon-trojan-limits/31_skydex_draft.py
    label: Tables and plot series for this entry
  - path: findings/code/tess-exomoon-trojan-limits/32_make_entry.py
    label: This entry
  - path: findings/code/tess-exomoon-trojan-limits/run_all.sh
    label: Commands in order
  - path: findings/code/tess-exomoon-trojan-limits/trojan_planets.csv
    label: 'Per planet: data, own-transit recovery, L4/L5 and control statistics, noise, limits'
  - path: findings/code/tess-exomoon-trojan-limits/trojan_summary.json
    label: Counts, distributions, stack values and stack limits
  - path: findings/code/tess-exomoon-trojan-limits/trojan_vet.json
    label: Follow-up numbers for the ten windows above threshold
  - path: findings/code/tess-exomoon-trojan-limits/trojan_injection_recovery_by_radius.csv
    label: Fraction of planets recovering an injected Trojan, by radius
  - path: findings/code/tess-exomoon-trojan-limits/moon_planets.csv
    label: 'Per planet: fit, statistic, controls, subsets, timing, limits'
  - path: findings/code/tess-exomoon-trojan-limits/moon_controls.csv
    label: Every shifted-phase control
  - path: findings/code/tess-exomoon-trojan-limits/moon_injections.csv
    label: Moon injection and recovery by radius and orbit
  - path: findings/code/tess-exomoon-trojan-limits/moon_timing.csv
    label: Mid-time and duration of every fitted transit
  - path: findings/code/tess-exomoon-trojan-limits/moon_expected_signals.csv
    label: Hill radius, stable range and predicted signals for the 42 moon targets
  - path: findings/code/tess-exomoon-trojan-limits/moon_summary.json
    label: Counts and pooled recovery fractions
  repo: null
  data_inputs: 'TESS SPOC 2-minute PDCSAP light curves, sectors 1 to 109, from the public STScI bucket (stpubdata: tess/public/tid),
    listed through the MAST bulk-download scripts; NASA Exoplanet Archive pscomppars via TAP and the ExoFOP-TESS TOI table,
    both retrieved 2026-12-11'
credit:
  observed_by: NASA TESS mission (PI G. Ricker, MIT); 2-minute light curves from the Science Processing Operations Center
    (SPOC, NASA Ames); archived at the Mikulski Archive for Space Telescopes (MAST) at STScI; planet parameters from the NASA
    Exoplanet Archive (Caltech/IPAC) and ephemerides from ExoFOP-TESS (Caltech/IPAC)
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: TESS, 2-minute cadence, sectors 1 to 109
  release: SPOC light curves as served by MAST on 2026-12-11
  usage_rules: Public NASA mission data, no proprietary period; cite TESS, SPOC, MAST, the NASA Exoplanet Archive and ExoFOP
known_check:
  date: '2026-12-11'
  sources:
  - 'arXiv listing API: exomoon and TESS; exotrojan, co-orbital or trojan and TESS; orbital sampling effect; newest 60 exomoon
    titles'
  - Abstract pages of the Kepler moon and Trojan searches named in LITERATURE.md, and of Zhang et al. 2026 (A&A 709, A35)
    and the TROY papers
  - arXiv listings for TOI-396 (HR 858), TOI-1232 and TOI-1669
  - 'Skydex index (commit 5617940, 431 findings): keyword search for moons, Trojans, co-orbitals and each system named here'
  result: 'No photometric search of TESS light curves for transits at L4/L5 over a sample, and no orbital-sampling moon search
    of TESS planets, was found; TESS Trojan work so far uses transit timing (Zhang et al. 2026, 260 hot Jupiters) and radial
    velocities (TROY). Skydex has no exomoon or exoplanet co-orbital entry. Not checked: the target lists of the published
    Trojan searches (whether any of the nine systems above threshold is in them); ADS full text (needs a token); the A&A full
    text (HTTP 403).'
reported_to: not yet
---

## Evidence
This is a null result with stated sensitivity. Nothing here is a detection, and nothing is called a candidate.

- **What was looked for.** (A) Moons, through the orbital sampling effect (Heller 2014): a moon seen over many transits adds a shallow shoulder before and after the planet's transit. (B) Trojan companions: a body or swarm near the L4 or L5 point transits one sixth of an orbit before or after the planet.
- **Rules fixed first.** Target cuts, statistics, thresholds and controls were written to a dated file before any light curve was opened (`PREREG_2026-12-11.md`). Seven amendments are logged there with date and reason. Two were made after results had been read: amendment 6 (stale catalogue periods, see Corrections) and amendment 7 (how limits are reported).
- **Trojan search, real against control.** 291 planets of 243 stars with 2-minute data and a predicted 5-sigma sensitivity of 1 Earth radius or better; 3267 sector light curves, about 32,800 planet orbits. The planet's own transit, run through the same matched filter, is recovered at 5 sigma or more for 281 (median recovered-to-catalogue depth 0.96); the other 10 are excluded. Windows of half-width 24 to 48 degrees (libration 20 degrees, eccentricity, transit duration) at L4 and L5, three box widths, noise from ten wrong-period folds. Above the threshold Z >= 5: 10 of 562 real windows (9 planets); 3 of 562 control windows offset in phase; 4 of 562 with the light curve inverted; 32 of 5620 wrong-period windows. The real distribution is not shifted high (median 1.82 against 1.89 for wrong-period folds; KS p = 0.023 against wrong-period folds, 0.63 against control windows).
- **The ten windows above threshold, all explained** (numbers in `trojan_vet.json`):
  - HR 858 b, L4 (Z 19.0, 92 ppm, 35 degrees ahead): present only in sectors 105 to 108 (149 to 178 ppm), where the depth at the planet's own predicted phase falls from 126 to 217 ppm (sectors 4, 30, 31) to 12 to 89 ppm. The dip is the planet's own transit arriving about 8 hours early. Bonfanti et al. (2024, arXiv:2411.14911) report timing variations of planets b and c with predicted semi-amplitudes up to 5 hours.
  - HR 858 c, L4 (Z 5.1): one epoch (BTJD 4252.03, 180 ppm) carries 25 % of the signal and is one of planet b's displaced, therefore unmasked, transits; without it 27 ppm.
  - TOI-1136 d, L4 (Z 5.5): one epoch, the last hours of sector 48, where the star's rotational modulation falls by 1.9 % per day up to the end of the data; a flattening edge effect. Without it 47 ppm (Z about 1.5).
  - TOI-1669 c, L4 (Z 5.7): a single 0.65 % dip lasting about 2 hours at BTJD 2942.03 (sector 60), also in the simple-aperture flux, no quality flag; without it 0 ppm, and it does not repeat at this phase in the other 89 epochs. During exactly those 2 hours the pipeline's background estimate is 10 % above its level just before and after, and the centroid moves by 0.002 to 0.004 pixel, which points to a background over-subtraction or a blend rather than the star; with one event this is not established. Reported as a single unexplained event, not as a Trojan candidate.
  - TOI-2322 c, L5 (Z 9.1): a single 1.2 % event in sector 96 that is absent from the simple-aperture flux (-40 +- 22 ppm overall): an artefact of the systematics correction.
  - TOI-712 c, L5 (Z 5.8): one epoch in sector 7 carries 63 %; it starts 0.05 day after a data gap with the background at 1.9 times its local median. Simple-aperture flux 28 +- 23 ppm against 266 ppm; second half of the data 29 +- 33 ppm.
  - TOI-2267 c, L5 (Z 7.2): control windows 7.0 and 6.0, wrong-period folds up to 7.6, per-sector depths from -880 to +2580 ppm: stellar variability at the orbital period scale.
  - WASP-18 b, L4 and L5 (Z 6.2, 5.4; symmetric at +-38 degrees, every sector): after subtracting two orbital harmonics Z = -5.2 and -2.7; inverted-light-curve Z 18 to 21. The known phase curve (ellipsoidal variation and reflection).
  - pi Men c, L5 (Z 5.7): one event in sector 4, the first hours of data after the 2.7-day gap that ends at BTJD 1421.21 (flux ramp of 0.3 to 1.5 % with the background 20 % high); control window 13.1, wrong-period folds up to 16.0; without it -1 ppm.
- **Trojan stack.** Inverse-variance mean of the folded flux of the 281 planets, 40 to 80 degrees ahead and behind: +0.16 and +0.25 ppm (positive means no dip) against a scatter of 0.44 ppm in 22 control values; after per-planet harmonic subtraction +0.28 and -0.06 ppm against 0.34. No subset (planets of 8 Earth radii or more; below 4) and no leave-one-out version reaches the 4-scatter rule. The two deepest 6-degree bins in the plotted profile lie outside the L4/L5 ranges and come from single systems: HR 858 b's displaced transit at -36 degrees and the pi Men post-gap ramp in sector 4 at +100 degrees.
- **Moon search, real against control.** 42 planets of 40 stars with P of 10 to 232 days, a stable prograde orbit range of at least 5 planet radii and at least 4 expected transits; 457 transits used. Each transit is detrended with a polynomial fitted to flanks outside the whole moon window, and the fold is fitted with the planet alone and with the planet plus the orbital-sampling profile. D = chi-squared improvement. One planet of 42 has D >= 25 with positive amplitude: TOI-1232 b (D = 33.5). It is not above threshold, because 3 of its 24 shifted-phase controls are as high or higher (up to 51.7); the signal is in the odd transits only (D 46.8 against 0.6) and the planet has 25-minute timing variations and significant duration changes. Both effects are documented: the discovery paper (arXiv:2603.18395) reports a background eclipsing binary of period 1.37 days in the TESS aperture and timing variations of 27 minutes semi-amplitude caused by an outer planet. Controls overall: 18 of 967 at D >= 25, in 6 planets.
- **Timing.** 18 of 37 planets with at least 4 timed transits have significant timing variations (p < 0.001), 4 have significant duration variations. The registered moon signature (both significant, common period, 90 degree lag) was testable for three: TOI-1232 b (lag 56 degrees) and TOI-4641 b (24 degrees) fail; TOI-4504 c passes formally (102 degrees, 8 transits) but its timing variations of up to 2.2 days would need a moon 5.5 times heavier than the planet at the outermost stable orbit, and its duration changes monotonically; the known cause is the resonant outer planet. No timing signal is attributed to a moon.
- **Injections.** Trojans injected into the raw flux before flattening: recovery at both points rises from 8 % of planets at 0.5 Earth radius to 50 % at 1.0, 93 % at 1.5 and 99 % at 3 for a body fixed at the point, and from 3 % to 20 %, 49 % and 97 % with 10 degrees of libration. The flattening keeps 87.5 % of a 2-hour dip (measured). Physical moons (not the averaged profile) injected before detrending: pooled recovery 28 % at 4 Earth radii, 12 % at 2.8, 5 % at 2.0, none at 1.0 or below; the fitted amplitude is 0.92 of the injected one at the outer stable orbit and 0.49 at a quarter of it, where the planet's own shape and mid-time absorb the moon.

## Measured
- Per-planet Trojan limits (smallest injected radius recovered at both L4 and L5; `trojan_planets.csv`): body fixed at the point, 270 planets, median 1.0 Earth radius, 21 at 0.5 or below, best 0.3 (L 98-59 b and c); with 10 degrees of libration, 264 planets, median 1.75, 55 at 1.0 or below; Gaussian swarm of 5 degrees with the same total area, 235 planets, median 1.5. Limits are void for the 9 planets with a window above threshold.
- Noise of the matched filter (median over planets): 23.5 ppm for a box of the transit duration, 9.5 ppm for the widest box.
- Stack: the registered rule would have fired for a body of 0.47 to 0.48 Earth radius at every planet (10 degrees libration), 0.55 to 0.60 after harmonic subtraction; in area-weighted form 0.30 to 0.38 Earth radius.
- Per-planet moon limits (smallest radius with at least 50 % recovery over all orbits and phases; `moon_planets.csv`): TOI-216.01 2.0; TOI-1710 b, TOI-1823 b, TOI-4600 b 2.8; HD 332231 b, TOI-1278 b, TOI-1670 c, TOI-201 b, TOI-4409 b, TOI-791 c 4.0 Earth radii. For moons at the outer stable orbit only, 20 planets have a limit (median 2.8, best 1.4 for HD 207897 b). No tested radius (up to 4 Earth radii, or the planet's radius) is recovered for 32 planets under the registered rule.
- Mid-times and durations of 457 transits (`moon_timing.csv`); median mid-time error 1.7 minutes.

## Inferred
- Radii assume a dark, opaque body and the catalogue stellar radius. A Trojan is assumed to share the planet's impact parameter; a body inclined enough not to transit is not constrained.
- The stack limit assumes every planet has the same body; it does not exclude rare large Trojans below the per-planet limits.
- Moon mass limits from timing (moon at the outer stable orbit, circular and coplanar; 95 % bound on the timing scatter) are below 2 Earth masses for six planets without significant timing variations (TOI-4507 b 0.6, TOI-700 c 0.9, TOI-1231 b 1.0, TOI-431 d 1.1, GJ 143 b 1.7, TOI-1710 b 1.7). Where timing variations are significant they are attributed to other planets and no mass limit is meaningful.

## Confidence
The counts and limits are computed. The explanations of the ten windows rest on the listed measurements; nine are firm (displaced transit, phase curve, artefact absent from the simple-aperture flux, edge or post-gap effect, variable star). One is a single event whose cause is not established (TOI-1669, sector 60); the statement made about it is only that it does not repeat at the Trojan phase and coincides with a jump in the background estimate.

## Left out
- 10 of 291 planets whose own transit was not recovered at 5 sigma (K2-209 b, K2-229 b, Kepler-102 c, Kepler-1446 b, Kepler-1869 c, Kepler-37 b, Kepler-408 b, TOI-1136 b, TOI-2076 e, TOI-406 c). TOI-406 c was lost because an unmatched TOI at twice its period masked half of its transits.
- Planets with P < 10 days (moons unstable) and planets whose predicted moon sensitivity was worse than half the planet's radius: dropped from the moon channel on numbers in `moon_expected_signals.csv`.
- TESS full-frame-image and 20-second light curves, and Kepler/K2 data, were not used. Sectors 110 and later were not available.

## Open questions
- Checks not run: whether any of the nine systems is in the target list of a published Trojan search; a second instrument for any window (CHEOPS or ground-based); a pixel-level look at the TOI-1669 event; a zero-radius injection at the real transit phase (the shifted-phase controls stand in for it).
- The moon statistic has outlying controls for 6 planets (variable or contaminated stars); a per-transit noise model would tighten those limits.
- A refit of the HR 858 ephemeris with timing variations would recover that planet for the stack.

## Reproduce
`sh findings/code/tess-exomoon-trojan-limits/run_all.sh` from a directory with Python 3.12, numpy, scipy, pandas, astropy, batman-package and matplotlib; at most three single-threaded processes. Inputs are public and listed under `data_inputs`. The first Trojan run, before amendment 6, is described in the amendment itself.

## Corrections
- 2026-12-11: after the first complete Trojan run, three windows above threshold proved to be the planet's own transit, displaced because the catalogue period was stale (HD 110113 b, TOI-277 b, TOI-880.02). The ephemeris step was changed for all planets (wider period scan, ExoFOP ephemeris as a second starting point, unmatched TOIs masked) and the whole run repeated; the numbers above are from the repeated run. First run: 13 windows above threshold in 12 planets, 278 planets recovered.
