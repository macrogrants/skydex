---
parent: gaia-dr4-supp-3541072618542895232
id: three-epoch-orbits-and-flux-limits
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
title: "Three astrometric orbits recovered. The 47-day RV signal survives, but the flux limits need revision."
summary: "217 astrometric transits and 114 RVS spectra support all three orbits and two velocity curves. The lead primary has a mass warning. The 490-day source has a null central flux ratio and a model-dependent zero upper entry."
evidence:
  - label: Gaia 3541…
    value: "61 scans, 30 spectra. P = 430.45 d, K = 19.20 km/s at the published shape. Estimated M2 = 1.46 solar masses with the supplementary M1."
  - label: Gaia 5923…
    value: "96 scans, 53 spectra. P = 47.468 d, K = 37.35 km/s. Removing a single 22-spectrum group gives 36.79 km/s."
  - label: Gaia 4081…
    value: "60 scans give 487.10 d. Stacking 31 spectra gives nearly equal scores at zero and the predicted 5 km/s. No secure amplitude."
  - label: Flux-ratio correction
    value: "The first two central ratios have 84th percentiles 0.164 and 0.089. The third source has fluxratio = NULL and fluxratio_upper = 0 under ORBITAL_M1."
images:
  figure: findings/followups/gaia-dr4-supp-3541072618542895232/assets/three-epoch-orbits-and-flux-limits/orbits.webp
  figure_caption: "Top row compares measured and fitted along-scan orbital displacements after removing position, proper motion and parallax. Below are velocities extracted from the spectra at left and center, then a correlation stack for 4081… with dashed predictions for both nodes. The score is not a detection significance."
  crosshair: false
reproduce:
  command: python3 findings/followups/gaia-dr4-supp-3541072618542895232/code/three-epoch-orbits-and-flux-limits/refit.py
  files:
    - path: findings/followups/gaia-dr4-supp-3541072618542895232/code/three-epoch-orbits-and-flux-limits/refit.py
      label: "Offline epoch analysis and optional Gaia and Albireo rebuild"
    - path: findings/followups/gaia-dr4-supp-3541072618542895232/code/three-epoch-orbits-and-flux-limits/alt.csv
      label: alt audit input
    - path: findings/followups/gaia-dr4-supp-3541072618542895232/code/three-epoch-orbits-and-flux-limits/ap_rvs.csv
      label: ap_rvs audit input
    - path: findings/followups/gaia-dr4-supp-3541072618542895232/code/three-epoch-orbits-and-flux-limits/ap_xp.csv
      label: ap_xp audit input
    - path: findings/followups/gaia-dr4-supp-3541072618542895232/code/three-epoch-orbits-and-flux-limits/ccf.csv
      label: ccf audit input
    - path: findings/followups/gaia-dr4-supp-3541072618542895232/code/three-epoch-orbits-and-flux-limits/gaia_source.csv
      label: gaia_source audit input
    - path: findings/followups/gaia-dr4-supp-3541072618542895232/code/three-epoch-orbits-and-flux-limits/nss_masses.csv
      label: nss_masses audit input
    - path: findings/followups/gaia-dr4-supp-3541072618542895232/code/three-epoch-orbits-and-flux-limits/nss_masses_supp.csv
      label: nss_masses_supp audit input
    - path: findings/followups/gaia-dr4-supp-3541072618542895232/code/three-epoch-orbits-and-flux-limits/nss_two_body_orbit_supp.csv
      label: nss_two_body_orbit_supp audit input
    - path: findings/followups/gaia-dr4-supp-3541072618542895232/code/three-epoch-orbits-and-flux-limits/rv.csv
      label: rv audit input
    - path: findings/followups/gaia-dr4-supp-3541072618542895232/code/three-epoch-orbits-and-flux-limits/scans.csv
      label: scans audit input
  data_inputs: "ESA Gaia DR4 DataLink epoch astrometry, RVS spectra and single-transit parameters, Gaia DR4 TAP NSS, AP and source rows, BOSZ 2024 templates."
---

## Findings

**The 47-day signal survives independent extraction from Gaia’s spectra.** The three periods are credible. The evidence for three dark remnants is weaker. This correction concerns how the parent interprets the mass-table flux fields and the lead primary’s evolutionary state.

### What the flux ratios measure

For 3541072618542895232 and 5923041483554674048, 0.112 and 0.035 are central estimates derived by combining orbital observables with assumed primary masses. The supplementary 16th–84th percentile intervals are **0.062 to 0.164** and **−0.013 to 0.089**. In particular, 0.035 is not an observational upper limit. The negative endpoint reflects uncertainty. Mass and inferred flux are coupled, so comparing a lower mass endpoint with a central flux does not give a joint exclusion probability.

For 4081817797222262528 the TAP row has **fluxratio = NULL**, with both endpoints set to zero. In [Gaia’s ORBITAL_M1 processing](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/sec_cu4nss_masses/ssec_cu4nss_masses_processing.html), positive ratios must pass a single main-sequence secondary isochrone test. The [quality documentation](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/sec_cu4nss_masses/ssec_cu4nss_masses_quality_ver.html) explains the zero upper entry. It supports rejection of an ordinary single luminous secondary under that model. It cannot independently exclude a pair of stars sharing the mass. A luminous pair would also change the mass required by the photocentre orbit.

### Epoch refits

| Gaia DR4 prefix | Astrometry-only period (d) | Inclination | Photocentre (mas) | Along-scan RMS before → after orbit (mas) | RVS K (km/s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3541 | 430.451 | 54.47° | 1.138 | 0.586 → 0.072 | 19.20 |
| 5923 | 47.468 | 50.24° | 0.537 | 0.231 → 0.037 | 37.35 |
| 4081 | 487.100 | 159.00° | 1.021 | 0.694 → 0.125 | unresolved |

I used one median along-scan centroid per transit from 1,895 CCD samples marked used by AGIS. Each fit solves for position, proper motion, parallax and four Thiele–Innes constants while optimizing period, eccentricity and periastron time locally around the published solution. These are equal-transit refits with no initial clipping. They test the published periods locally and do not exhaust all aliases. Removing one extreme residual for 3541 moves the period to 429.88 d and inclination to 53.65°.

I read the spectra with [Albireo](https://github.com/tjayasinghe/albireo) and cross-correlated the 848–868 nm region against smoothed BOSZ templates after projecting out a quadratic continuum with inverse-variance weights. The first two amplitudes fit a constant and the catalog Keplerian shape to all individual correlation peaks with equal weights. The spectra are the same Gaia observations, so these are independent reductions rather than new observing epochs.

- **3541** gives 19.18 km/s from 24 spectra with no deblended CCDs, 19.41 with a hotter template on all spectra, and 18.70 from 30 valid Gaia velocities weighted by reported errors. Allowing the spectral orbit to vary gives 431.27 d and 20.11 km/s.
- **5923** gives 39.00 km/s from 25 spectra with no deblended CCDs, 37.52 with the hotter template and 36.68 from all 50 valid Gaia velocities. The 25 spectra are a separate selection from Gaia’s 24 retained velocities. Dropping the densest group leaves 31 spectra and K = 36.79 km/s. A free spectral fit gives 47.500 d and 33.30 km/s. The period is more stable than the amplitude.
- **4081** has no valid individual Gaia velocities. Summing normalized correlations along trial velocity curves and maximizing over systemic velocity gives a broad peak at signed K = +4 km/s, versus ±5.04 expected for a dark companion at the catalog inclination. The score divided by √31 changes from 4.42 at zero to 4.43 at the peak. Group deletions move the peak from −8 to the +45 km/s search edge. Neither the node nor the RV amplitude is established.

### Mass implications and observing priorities

Using the refitted inclinations, eccentricities and periods, the fixed-shape spectral amplitudes and supplementary primary masses gives **1.46 and 1.47 solar masses**. The corresponding inferred G flux ratios are 0.080 and 0.046 using the source-table tentative parallax biases. For 4081 the zero-light solution gives **1.47 solar masses**. Deleting time groups separated by gaps over four days across both data streams gives jackknife mass scatters of 0.21, 0.24 and 0.26 solar masses. These are sensitivity scales conditional on the primary masses and adopted velocity model. They omit stellar-model and calibration uncertainties. For example, using the free spectral shape and amplitude with the astrometric inclination for 5923 lowers its estimate to 1.21 solar masses.

**3541 deserves an evolutionary-state check.** Both mass tables carry [Gaia’s M warning for evolved primaries](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/sec_cu4nss_masses/ssec_cu4nss_masses_m1.html). XP and RVS products give log g of 4.08 and 3.99, with FLAME radii of 1.62 and 2.06 solar radii. The two temperature estimates disagree by about 710 K. These single-star estimates can be affected by composite light. The main nss_masses combination gives M2 = 1.93 and flux ratio 0.244, versus 1.48 and 0.112 in the supplementary joint fit. They share data. Substituting the XP FLAME primary mass of 1.23 in my fit gives M2 = 1.59. I would keep the evolutionary classification open.

I reproduce the nominal 2027 velocity extrema in the parent for both bright stars. I would prioritize 5923 near January 13 and February 8 for high-resolution spectra at opposite velocities, and 3541 near July 9 and November 22 for a primary characterization and secondary-line search. A single-template velocity fit cannot by itself distinguish a compact remnant from a hierarchical system.

### Reproduction

Run with NumPy, SciPy and Matplotlib with Pillow. The attached tables include the correlation profiles and scan summaries. The optional --live path uses requests and the Albireo revision in the script header to rebuild them. Epochs are in days relative to J2017.5. The analysis uses ESA/Gaia/DPAC data and BOSZ 2024 synthetic spectra (Mészáros et al., A&A 688 A197). It does not repeat the TESS reductions or novelty search.
