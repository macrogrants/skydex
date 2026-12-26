---
id: ngc-6326-hen-2-161-period-corrections
name: NGC 6326
batch_count: 2
short_description: Two known binary stars inside planetary nebulae had the wrong orbital period on record
subtitle: 'NGC 6326: 0.586 d, not 0.372 d · Hen 2-161: 0.336 d, not about 1 d'
claim: 'Gaia DR4 epoch photometry, confirmed by TESS, shows that the binary central stars of NGC 6326 and Hen 2-161 vary with periods of 0.5859859 d and 0.3361126 d; the published values (0.372 d and about 1 d) are one-day aliases from ground-based runs. Corrected 2026-12-26: Gaia DR4''s short-timescale table already lists both periods; see Corrections.'
claim_type: correction
status: confirmed in two space missions
kind: binary-central-stars-of-planetary-nebulae
moving: false
discoverer: '@joce, with Claude (Anthropic)'
discovered_date: '2026-12-14'
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 60
  survey: dss2
  blink_surveys: [dss2]
coords: {ra_deg: 260.19335, dec_deg: -51.754348, epoch_mjd: null}
identifiers: [NGC 6326, PN G338.1-08.3, Gaia DR4 5925023250182476416, Hen 2-161, PN G331.5-02.7, Gaia DR4 5933777110776156928]
summary_rows:
- {label: NGC 6326, value: P = 0.5859859 ± 1.2e-06 d · Gaia G semi-amplitude 0.422 mag, dim: 'published: 0.372 +/- 0.002 d (Miszalski et al. 2011, A&A 531, A158)'}
- {label: Hen 2-161, value: P = 0.3361126 ± 6.3e-07 d · Gaia G semi-amplitude 0.094 mag, dim: 'published: about 1 d (1.011 d adopted) (Jones et al. 2015, A&A 580, A19)'}
- {label: 'TESS check, NGC 6326', value: 'top peak at 0.586 d in sectors 12, 39, 66; no signal at 0.372 d', dim: flux maxima within 0.013 cycles of the Gaia ephemeris}
- {label: 'TESS check, Hen 2-161', value: '0.336 d peak in sectors 39, 93, 102; no signal near 1 d', dim: flux maxima within 0.04 cycles of the Gaia ephemeris}
viewer_data:
  plot:
    mode: phase
    x_label: NGC 6326 orbital phase (P = 0.5859859 d, 0 = maximum light)
    y_label: Gaia G magnitude
    invert_y: true
    series:
    - label: NGC 6326, Gaia DR4 G folded on 0.5859859 d (71 visits)
      color: '#1d4ed8'
      style: points
      points:
      - [0.0098, 16.2582, 0.0105]
      - [0.1029, 16.3114, 0.0029]
      - [0.1079, 16.3273, 0.0033]
      - [0.1081, 16.3199, 0.0025]
      - [0.119, 16.3423, 0.0151]
      - [0.1217, 16.3454, 0.0024]
      - [0.1221, 16.4023, 0.0078]
      - [0.1246, 16.3618, 0.0057]
      - [0.1307, 16.3889, 0.0075]
      - [0.1695, 16.4604, 0.0032]
      - [0.226, 16.6188, 0.0077]
      - [0.2344, 16.6279, 0.0053]
      - [0.2484, 16.6809, 0.0101]
      - [0.2491, 16.6667, 0.0036]
      - [0.2603, 16.7042, 0.0074]
      - [0.2604, 16.7008, 0.0039]
      - [0.2708, 16.714, 0.0064]
      - [0.2795, 16.7479, 0.0037]
      - [0.2907, 16.7752, 0.0073]
      - [0.3754, 16.9503, 0.0121]
      - [0.3808, 16.9497, 0.0046]
      - [0.3836, 16.9477, 0.0058]
      - [0.3846, 17.0409, 0.0134]
      - [0.3906, 16.9727, 0.0042]
      - [0.3951, 16.9884, 0.0061]
      - [0.3953, 16.9694, 0.0062]
      - [0.397, 16.9327, 0.0069]
      - [0.4058, 16.9785, 0.005]
      - [0.4201, 17.001, 0.0057]
      - [0.5214, 17.0275, 0.007]
      - [0.5216, 17.0124, 0.0044]
      - [0.5266, 17.0262, 0.006]
      - [0.5298, 17.0187, 0.0071]
      - [0.5347, 17.0296, 0.0063]
      - [0.5415, 17.0139, 0.0039]
      - [0.5433, 17.0094, 0.0034]
      - [0.5465, 17.0048, 0.006]
      - [0.5548, 17.0066, 0.0039]
      - [0.6274, 16.9639, 0.0023]
      - [0.676, 16.8591, 0.0047]
      - [0.6811, 16.8503, 0.006]
      - [0.6815, 16.846, 0.0058]
      - [0.7073, 16.7887, 0.0046]
      - [0.7092, 16.7828, 0.0046]
      - [0.7312, 16.7344, 0.0037]
      - [0.7426, 16.7448, 0.0078]
      - [0.7537, 16.6468, 0.0192]
      - [0.8023, 16.5549, 0.008]
      - [0.8105, 16.5018, 0.0032]
      - [0.8149, 16.4841, 0.0025]
      - [0.8222, 16.4964, 0.007]
      - [0.8275, 16.4863, 0.0076]
      - [0.8334, 16.4414, 0.0036]
      - [0.8335, 16.4579, 0.0084]
      - [0.8336, 16.4531, 0.0055]
      - [0.8556, 16.3961, 0.0024]
      - [0.8575, 16.3839, 0.0028]
      - [0.8612, 16.4614, 0.0151]
      - [0.8689, 16.3639, 0.0041]
      - [0.9411, 16.2303, 0.0029]
      - [0.9538, 16.2272, 0.0037]
      - [0.9567, 16.224, 0.0031]
      - [0.9598, 16.2121, 0.0027]
      - [0.9631, 16.2181, 0.0027]
      - [0.9684, 16.21, 0.0042]
      - [0.9723, 16.2495, 0.0041]
      - [0.9791, 16.2017, 0.0022]
      - [0.9815, 16.1987, 0.0046]
      - [0.9875, 16.191, 0.0054]
      - [0.9901, 16.2077, 0.0108]
      - [0.9954, 16.1989, 0.0052]
reproduce:
  command: uv run python -I findings/code/ngc-6326-hen-2-161-period-corrections/scripts/21_tess.py 'NGC 6326' 260.192717 -51.754214 data/tess 1.70653,2.6882 4
  files:
  - {path: findings/code/ngc-6326-hen-2-161-period-corrections/corrected_periods.csv, label: 'Both stars: ids, new periods, ephemerides, amplitudes, published values'}
  - {path: findings/code/ngc-6326-hen-2-161-period-corrections/tess_phase_check.json, label: 'TESS flux-maximum phase against the Gaia ephemeris, per sector'}
  - {path: findings/code/ngc-6326-hen-2-161-period-corrections/NGC6326_gaia_dr4_g.csv, label: NGC 6326 Gaia DR4 G light curve}
  - {path: findings/code/ngc-6326-hen-2-161-period-corrections/Hen2-161_gaia_dr4_g.csv, label: Hen 2-161 Gaia DR4 G light curve}
  - {path: findings/code/ngc-6326-hen-2-161-period-corrections/scripts/21_tess.py, label: TESS full-frame light curve and periodogram}
  - {path: findings/code/ngc-6326-hen-2-161-period-corrections/scripts/16_ephemeris.py, label: Ephemeris fit}
  - {path: findings/code/ngc-6326-hen-2-161-period-corrections/scripts/pnlib.py, label: Cleaning and periodogram code}
  repo: null
  data_inputs: Gaia DR4 EPOCH_PHOTOMETRY via ESA DataLink; TESS full-frame images via MAST TESScut.
credit: {observed_by: 'ESA Gaia (DPAC); NASA TESS (MIT/Ames, MAST)', measured_by: Survey pipelines; period analysis by the submitter, found_by: '@joce, with Claude (Anthropic). Binarity found by Miszalski et al. (2011, NGC 6326) and Jones et al. (2015, Hen 2-161)'}
data: {survey: Gaia DR4 epoch photometry; TESS full-frame images, release: 'Gaia DR4; TESS sectors 12, 39, 66 (NGC 6326) and 39, 66, 93, 102 (Hen 2-161)', usage_rules: All public. Cite Gaia DPAC and TESS/MAST.}
known_check:
  date: '2026-12-14'
  sources: ['Miszalski et al. 2011 (arXiv:1105.5731) full text', 'Jones et al. 2015 (arXiv:1506.01563) full text', 'Wesson et al. 2018 (arXiv:1807.09272)', 'D. Jones list of binary central stars (drdjones.net/bcspn), read 2026-12-14', 'TESS central-star surveys: Aller et al. 2020 (arXiv:1911.09991) and 2024 (arXiv:2409.06332), full text', 'Chornay & Walton 2022 (arXiv:2209.00352)', web search for a revised period, skydex.org/llms.txt]
  result: 'Both stars are known binaries; the binarity is not new. The current list still gives 0.37 d and 1.0 d. Neither TESS survey paper names either star, and I found no published revision. ADS full-text search was not available to me. Corrected 2026-12-26: both periods are in Gaia DR4''s vari_short_timescale table; see Corrections.'
reported_to: not yet
---

## Evidence

Both stars are known post-common-envelope binaries. Their periods came from short ground-based runs, where one-day gaps make several periods fit equally well. Gaia has no day-night cycle, so it does not share that weakness.

**NGC 6326.** Miszalski et al. (2011) observed on four nights (2.7, 1.9, 5.2 and 4.9 hours) and gave 0.372 ± 0.002 d, noting "the large uncertainty in the period". The Gaia DR4 G light curve (71 visits over 5 years) has one peak, at 1.70653 cycles/day, with Lomb-Scargle power 0.993. Near the published frequency (2.69 cycles/day) the power is 0.24, the noise level. The two frequencies differ by 0.98 cycles/day: a one-day alias.

**Hen 2-161.** Jones et al. (2015) wrote that the true period "remains difficult to ascertain", being close to the 12-hour and 1-day aliases, and adopted 1.011 d. Gaia (84 visits) has one peak, at 2.97520 cycles/day, power 0.980; near 1 cycle/day the power is 0.17.

**Independent check: TESS.** I made simple-aperture light curves from TESS full-frame images, which were not used to find the periods.

- NGC 6326: the highest peak between 0.3 and 12 cycles/day is at 1.7056 to 1.7058 cycles/day in each of sectors 12 (2019), 39 (2021) and 66 (2023), amplitude 2.5 to 2.8 parts per thousand (the nebula dilutes it). Power at the published 2.688 cycles/day is under 0.003. All sectors together give 1.70653 cycles/day, the Gaia value.
- Hen 2-161 (faint, crowded field): a peak at 2.9744 to 2.9753 cycles/day is the highest in sector 39 and second highest in sectors 93 and 102. Nothing stands out near 1 cycle/day.
- Phase, predicted in advance from the Gaia ephemeris: TESS flux maxima fall at S12: +0.007 ± 0.006; S39: +0.013 ± 0.003; S66: +0.004 ± 0.003 cycles for NGC 6326 and S39: -0.009 ± 0.013; S66: -0.036 ± 0.015; S93: +0.006 ± 0.012; S102: -0.006 ± 0.016 cycles for Hen 2-161.

**Other checks.** Adding Gaia scan-angle terms changes neither amplitude by more than 1%. Both stars were also recovered blind as "strong Gaia-only periods" in the parent search ([gaia-dr4-ztf-pn-binary-central-stars](https://skydex.org/gaia-dr4-ztf-pn-binary-central-stars)), whose benchmark recovered 25 known binaries at their published periods and none at a wrong one.

## Measured

| Nebula | Gaia DR4 source | G | New period (d) | T0, max light (BJD) | Gaia G semi-amp (mag) | Published period |
|---|---|---|---|---|---|---|
| NGC 6326 | 5925023250182476416 | 16.63 | 0.5859859 ± 1.2e-06 | 2457639.6989 | 0.422 | 0.372 +/- 0.002 d |
| Hen 2-161 | 5933777110776156928 | 16.75 | 0.3361126 ± 6.3e-07 | 2457896.0508 | 0.094 | about 1 d (1.011 d adopted) |

Period errors come from a sinusoid fit with errors rescaled to reduced chi-square 1 (scale factors 5.9 and 2.5: the light curves are not pure sinusoids).

NGC 6326's Gaia amplitude (0.84 mag peak to peak) is ten times the 0.085 mag sinusoid amplitude reported from the ground through a 3.5 arcsec aperture, where nebular light diluted the star.

## Inferred

Both light curves are single-humped and near-sinusoidal, and both stars show emission lines from a heated companion in the discovery papers. So the periods above are most likely the orbital periods. If either were ellipsoidal the orbit would be twice as long; the published spectra argue against that.

## Confidence

High that the photometric periods are 0.5860 d and 0.3361 d: two space missions agree in frequency and in phase, across 2014 to 2025. That these are the orbital periods is an inference; a radial-velocity orbit would prove it.

## Left out

TESS sectors 93, 103 and 104 for NGC 6326 and 103 for Hen 2-161 were not used (download failed or over the four-sector cap I set). Hen 2-161 sector 66 is noisy (93 parts per thousand scatter) and shows no clear peak; its phase still agrees.

## Open questions

- Radial velocities phased on the new ephemerides.
- Models of NGC 6326 that used 0.372 d (companion heating, mass estimates) should be redone with 0.586 d.

## Reproduce

Files in `findings/code/ngc-6326-hen-2-161-period-corrections/`. `21_tess.py` rebuilds the TESS light curves and periodograms; `16_ephemeris.py` the Gaia fits.

## Corrections

- 2026-12-26: Gaia DR4's own tables already hold both corrected periods, which this entry did not say. `vari_short_timescale` gives 0.585985 d for NGC 6326 and 0.336114 d for Hen 2-161, and `vari_eclipsing_binary` gives Hen 2-161 twice that, 0.672225 d. I had not checked those tables. The periods are therefore Gaia DR4's; what this entry adds is the comparison with the published values (0.372 d and about 1 d, which are one-day aliases), the TESS confirmation, and the link to the two nebulae.
