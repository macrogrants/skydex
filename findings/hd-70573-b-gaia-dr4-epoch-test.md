---
id: hd-70573-b-gaia-dr4-epoch-test
name: "HD 70573 b"
short_description: "Gaia DR4 epochs are inconsistent with the proposed 852-day companion of HD 70573"
claim: >-
  Gaia DR4 epoch astrometry of HD 70573 (Gaia DR4 3090083696499829376) is
  inconsistent with the 852-day, m sin i = 6.1 MJ companion of Setiawan et al.
  (2007). The predicted ≥0.18 mas reflex orbit is excluded at 7.0–9.6σ at the
  published elements (8.8σ or more once ESA's detected acceleration is
  modelled), and at ≥3.6σ allowing a 3σ lower RV amplitude, e = 0.3–0.5, and
  free phase and ω. The 95% upper limit is 0.10 mas (M2 about 3.5 MJ).
  This supports Soto, Jenkins & Jones (2015), who found no 852-day signal in
  reanalysed velocities.
claim_type: reanalysis
kind: astrometric-exoplanet-orbit-audit
moving: false
hunt: gaia-dr4-known-exoplanet-astrometry
uat: [Exoplanets, Astrometric exoplanet detection, Space astrometry, Radial velocity]

discoverer: "Rohan Bhatt (@risingmoonscholar)"
discovered_date: "2026-12-18"

viewer: figure

images:
  figure: "findings/assets/hd-70573-b-gaia-dr4-epoch-test/figure.webp"
  figure_caption: >-
    (A) Measured Gaia DR4 along-scan offsets of HD 70573 (59 transits,
    9-parameter background with colour term removed) against the offsets the
    claimed 851.8-day orbit predicts at its best-matching orientation. A real
    companion would follow the red slope-1 line; the fitted slope is
    0.04 ± 0.10. (B) Exclusion of the claimed orbit in this package's
    reproduce script: all 36 fits at the published elements (three backgrounds
    with and without a colour term, three binning rules, two noise treatments),
    the subset that models ESA's acceleration, and the adverse cases (velocity
    amplitude lowered by 1σ and 3σ, e = 0.3–0.5, phase and ω free). The grey band is the worst of 40
    injections of the claimed orbit into the same transits.

coords:
  ra_deg: 125.70789
  dec_deg: 1.85908

identifiers:
  - "HD 70573 b"
  - "HD 70573"
  - "HIP 41184"
  - "Gaia DR4 3090083696499829376"

summary_rows:
  - label: predicted reflex orbit
    value: "a0 sin i = 0.181 mas"
    dim: "K = 148.5 m/s, P = 851.8 d, e = 0.4 (Setiawan et al. 2007), DR4 parallax 16.98 mas"
  - label: measured
    value: "0.03 mas best fit; < 0.10 mas (95%)"
    dim: "59 binned DR4 along-scan transits, 2.2 orbital cycles"
  - label: exclusion at published elements
    value: "7.0–9.6σ"
    dim: "8.8σ or more with ESA's acceleration modelled; 5-, 7- and 9-parameter backgrounds, with and without colour term, three binning rules, two noise treatments"
  - label: most adverse case
    value: "3.6σ (p = 3.2 × 10⁻⁴)"
    dim: "K − 3σ, e = 0.5 (the weakest of e = 0.3–0.5), phase and ω free"
  - label: method validation
    value: "0 false refutations"
    dim: "27 known planets and 78 planet-free stars and binaries not used in tuning"

reproduce:
  command: "python3 findings/code/hd-70573-b-gaia-dr4-epoch-test/hd70573_reproduce.py"
  files:
    - path: "findings/code/hd-70573-b-gaia-dr4-epoch-test/hd70573_reproduce.py"
      label: "Standard-library script (Python 3.9 or later, no packages): predicted amplitude, claim-manifold exclusion for 36 fits (18 background × binning, two noise treatments), adverse cases at e = 0.3–0.5, injection calibration"
    - path: "findings/code/hd-70573-b-gaia-dr4-epoch-test/hd70573_make_figure.py"
      label: "Regenerates figure.webp (numpy, matplotlib, Pillow)"
    - path: "findings/code/hd-70573-b-gaia-dr4-epoch-test/transits_include_dropped_flagged.csv"
      label: "Binned DR4 along-scan transits, 59 (dropped transits kept and flagged)"
    - path: "findings/code/hd-70573-b-gaia-dr4-epoch-test/transits_esa_full_span.csv"
      label: "Binned DR4 along-scan transits, 54 (ESA full-span rule)"
    - path: "findings/code/hd-70573-b-gaia-dr4-epoch-test/transits_esa_timecut.csv"
      label: "Binned DR4 along-scan transits, 51 (ESA time-cut rule)"
    - path: "findings/code/hd-70573-b-gaia-dr4-epoch-test/results.json"
      label: "Output of hd70573_reproduce.py"
    - path: "findings/code/hd-70573-b-gaia-dr4-epoch-test/pipeline_limits.json"
      label: "Upper limit, injection completeness and validation figures from the full fitting pipeline (not recomputed by the script)"
  data_inputs: "ESA Gaia DR4 epoch astrometry (DataLink), gaiadr4.gaia_source, gaiadr4.nss_acceleration_astro, gaiadr4.rv_constrained_single_systems; Setiawan et al. (2007) orbital elements"

credit:
  observed_by: "ESA Gaia DR4"
  measured_by: "Rohan Bhatt with AI assistance"
  found_by: "Setiawan et al. (2007) proposed the companion; Soto, Jenkins & Jones (2015) questioned it"

known_check:
  date: "2026-12-20"
  sources:
    - "arXiv API (HD 70573, HD 70573 b, HIP 41184, Gaia DR4 3090083696499829376)"
    - "Zenodo (same four terms, records since 2026-12-02)"
    - "OpenAlex"
    - "Skydex findings and open pull requests, including all submissions to hunt gaia-dr4-known-exoplanet-astrometry"
    - "ESA Gaia DR4 tables: nss_two_body_orbit, nss_acceleration_astro, rv_constrained_single_systems, rv_combined_orbital_solutions, exoplanet candidates"
    - "NASA Exoplanet Archive"
  result: >-
    No post-DR4 analysis of HD 70573 was found on arXiv, Zenodo or Skydex.
    The prior work is Setiawan et al. (2007), who proposed the companion, and
    Soto, Jenkins & Jones (2015), who found no 852-day signal in reanalysed
    velocities. ESA's DR4 rv_constrained_single_systems rows for this star
    return a0 = 0.032 and 0.065 mas, too small for the published minimum mass,
    without drawing a conclusion; the star has no row in ESA's combined
    RV+astrometry orbit table or in the DR4 two-body orbit table. ESA's
    JerkColour acceleration solution (significance 7.7) is credited as ESA's.

reported_to: "not yet"

data:
  survey: "ESA Gaia DR4"
  release: "Gaia DR4 epoch astrometry (DataLink)"
  usage_rules: "ESA Gaia/DPAC data; public release, cite Gaia collaboration"
---

## Plain-language summary

In 2007 a giant planet was reported around the young star HD 70573 from its radial velocities. If real, it would swing the star around a tiny loop on the sky, about 0.18 milliarcseconds across, which Gaia's DR4 measurements should see. They don't. A later velocity study also found no sign of it.

## Introduction

Setiawan et al. (2007) reported HD 70573 b (P = 852 d, m sin i = 6.1 MJ, e = 0.4) from FEROS velocities. Soto, Jenkins & Jones (2015) reanalysed those data, found no long-period signal, and suggested a sampling alias combined with noisy data; the only significant signal was the 3.3-day rotation. ESA's DR4 RV-constrained solutions for this star already return an orbit too small for the published minimum mass (a0 = 0.032 and 0.065 mas), without drawing a conclusion.

## Methods

We fitted 51–59 binned DR4 along-scan transits, depending on the binning rule, jointly with the published RV orbit. At the published elements, period, eccentricity, ω and periastron time were fixed, and inclination and node were left free. The stress tests also freed ω and phase, lowered the RV amplitude by 1σ and 3σ, and set e = 0.3, 0.4 and 0.5. We tested 5-, 7- and 9-parameter backgrounds, including ESA's JerkColour acceleration and chromaticity term, under three binning rules and two treatments of excess noise. Completeness comes from injecting the claimed orbit into the star's own data. The method was validated on 27 known planets and 78 planet-free stars and binaries it was not tuned on, with no false refutations.

## Results

The claimed orbit is excluded at 7.0–9.6σ at the published elements. The lowest values come from 5-parameter backgrounds that omit ESA's detected acceleration; with the acceleration modelled, the exclusion is 8.8σ or more. In the most adverse case tried, it is excluded at ≥3.6σ. In the full pipeline, injected copies were recovered in all 72 trials at every inclination, and in the bundled script, none of 40 injections at random orientations was excluded (worst 1.2σ). The best-fit amplitude is 0.03 mas; the 95% upper limit is 0.10 mas (55% of the prediction). DR4 also carries ESA's significant acceleration for this star (≈0.065 mas/yr², JerkColour), which may point to an unrecognised outer companion.

## Discussion

DR4 astrometry independently supports Soto et al. (2015): the 852-day companion is not present at the published amplitude. A smaller companion is not excluded, and the source of ESA's acceleration is unknown. Credit: Setiawan et al. (2007); Soto, Jenkins & Jones (2015); Gaia Collaboration/DPAC (arXiv:2612.02820, 2612.04623); Henry et al. (1995) for the rotation period.

## Corrections

- **2026-12-23.** The reproduce script no longer needs numpy. It runs on Python 3.9 or later with no packages and rewrites results.json byte for byte. No number changed.
