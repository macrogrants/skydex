---
id: tyc-9020-02110-1-ellipsoidal-high-mass-function
name: "TYC 9020-02110-1"
short_description: "F giant in a 51.7-day orbit shows phase-locked ellipsoidal tides from a 5–7 solar-mass dark or close-pair companion"
claim: "Independent analysis of Gaia DR4 epoch photometry, RVS velocities, and 1D along-scan astrometry for TYC 9020-02110-1 (Gaia DR4 5874632597976076928; ESA AstroSpectroSB1 P = 51.7164 d, f(M) = 2.73 Msun, i = 64.3 deg, M2 = 7.27 Msun) discovers 5.3-year coherent BP/G/RP ellipsoidal modulation (A2 = 16.30/16.03/14.60 mmag, phase-locked to RVS conjunctions to 0.4 deg, FAP = 0.001), resolves ESA's 9.85-sigma JerkColour signal as orbital leakage with zero residual acceleration (Delta chi^2 = 1.7), and rules out a single 5.3-7.3 Msun B-type companion at 4.7-6.8 sigma—leaving a dormant ~5-7 Msun black hole with third light or an HR 6819-like stripped-giant + close B8V-B9V pair triple."
claim_type: "new discovery"
kind: "ellipsoidal-compact-companion-candidate"
uat:
  - Ellipsoidal variable stars
  - Stellar mass black holes
  - Compact objects
  - Spectroscopic binary stars
hunt: ellipsoidal-compact-companions
moving: false
discoverer: "Siam Siraji (@SSJ2024)"
discovered_date: "2026-12-21"
viewer: figure
images:
  cutout: "findings/assets/tyc-9020-02110-1-ellipsoidal-high-mass-function/cutout.webp"
  cutout_label: 'DECaPS DR2 g/r/z · 60"×60" (N up, E left)'
  fov_arcsec: 60
  survey: dss2
  scale_label: '60"×60" (~0.55 pc at 1.9 kpc)'
  figure: "findings/assets/tyc-9020-02110-1-ellipsoidal-high-mass-function/figure.webp"
  figure_caption: "Multi-probe Gaia DR4 analysis of TYC 9020-02110-1 (P = 51.7164 d). (A) Gaia DR4 RVS radial velocities (n = 24, K1 = 80.2 km/s, f(M) = 2.76 Msun, RMS = 1.23 km/s) with predicted conjunctions at orbital phases 0.25 and 0.75. (B) 5.3-year Gaia DR4 BP, G, and RP light curves folded on the exact RVS ephemeris, showing coherent double-peaked ellipsoidal minima aligned with conjunctions to 0.4 deg in G and chromatic ratio A(BP)/A(RP) = 1.116 +/- 0.067. (C) Raw 1D along-scan epoch astrometry minus 5-parameter motion versus the 51.7 d orbital model split by Gaia FoV 0 (a0 = 0.196 mas) and FoV 1 (a0 = 0.169 mas; Delta chi^2 = +401.6, zero residual acceleration)."
coords:
  ra_deg: 226.295619
  dec_deg: -61.743300
  epoch_mjd: 57935.5
identifiers:
  - "TYC 9020-02110-1"
  - "TIC 454387913"
  - "Gaia DR4 5874632597976076928"
  - "Gaia DR3 5874632597976076928"
  - "2MASS J15051095-6144359"
summary_rows:
  - label: "Spectroscopic orbit"
    value: "P = 51.7164 d, K1 = 79.9 km/s"
    dim: "e = 0.010, f(M) = 2.73 Msun (ESA AstroSpectroSB1)"
  - label: "Ellipsoidal modulation"
    value: "A2 = 16.03 +/- 0.59 mmag (G)"
    dim: "Phase offset 0.4 deg from RVS conj.; shuffle FAP = 0.001"
  - label: "Chromatic ratio"
    value: "A(BP)/A(RP) = 1.116 +/- 0.067"
    dim: "Rules out single 5.3-7.3 Msun B2V-B5V star at 4.7-6.8 sigma"
  - label: "Raw 1D-AL astrometry"
    value: "a0 = 0.1876 mas, i = 64.8 deg"
    dim: "FoV0 0.196 / FoV1 0.169 mas; residual accel Delta chi^2 = 1.7"
  - label: "Photocenter ratio"
    value: "a0/a1 = 0.826 (raw) / 0.743 (ZP-corr)"
    dim: "Implies ~18-28% unresolved light (ESA fluxratio = 0.223)"
reproduce:
  command: "python3 findings/code/tyc-9020-02110-1-ellipsoidal-high-mass-function/reproduce.py"
  files:
    - path: "findings/code/tyc-9020-02110-1-ellipsoidal-high-mass-function/reproduce.py"
      label: "Joint RVS, BP/G/RP phase-lock/FAP, and 1D-AL astrometry (FoV0/1 + residual accel/jerk) script"
    - path: "findings/code/tyc-9020-02110-1-ellipsoidal-high-mass-function/gaia_rvs_5874632597976076928.csv"
      label: "Raw Gaia DR4 EPOCH_PARAMETERS_RVS_SINGLE velocities (n = 24)"
    - path: "findings/code/tyc-9020-02110-1-ellipsoidal-high-mass-function/gaia_ep_5874632597976076928.csv"
      label: "Raw Gaia DR4 EPOCH_PHOTOMETRY light curves (BP/G/RP)"
    - path: "findings/code/tyc-9020-02110-1-ellipsoidal-high-mass-function/gaia_astrom_5874632597976076928.csv"
      label: "Raw Gaia DR4 EPOCH_ASTROMETRY 1D-AL transits (n = 110)"
  repo: null
  data_inputs: "ESA Gaia DR4 TAP & DataLink (source_id=5874632597976076928; nss_two_body_orbit, nss_two_body_orbit_supp, nss_masses_supp, nss_acceleration_astro); DECaPS DR2; SkyMapper DR4; APASS; 2MASS; AllWISE; eRASS1/XMM/CSC/Swift/RASS."
credit:
  observed_by: "ESA Gaia (DPAC); DECam/DECaPS DR2; SkyMapper DR4; APASS; 2MASS; WISE"
  measured_by: "Siam Siraji (@SSJ2024) with AI-assisted archival analysis"
  found_by: "SB1, AstroSpectroSB1, and nss_masses_supp catalogued by ESA Gaia DR4 DPAC; unconstraining TESS self-lensing upper limit noted in Skydex gaia-dr4-bright-nss-tess-self-lensing-bh-null; phase-locked BP/G/RP ellipsoidal discovery, JerkColour resolution, FoV0/1 AL verification, and chromatic companion audit by Siam Siraji (@SSJ2024)"
data:
  survey: "Gaia DR4 + DECaPS DR2 + SkyMapper DR4 + APASS + 2MASS + AllWISE"
  release: "Gaia DR4 (Dec 2026); DECaPS DR2"
  usage_rules: "Public archival catalogs and DECaPS DR2 cutout."
known_check:
  date: "2026-12-21"
  sources:
    - "Skydex index (1,889 findings) + GitHub code search"
    - "SIMBAD CfA TAP (data to 2026-10-14) & ALeRCE/ZTF"
    - "Gaia DR4 (nss_two_body_orbit, nss_two_body_orbit_supp, nss_masses_supp, bh_two_body_orbit, nss_acceleration_astro, vari_classifier_result, vari_compact_companion)"
    - "VizieR CfA: B/vsx/vsx (2026-10-18 snapshot), B/wds/wds"
    - "HEASARC eRASS1, 5XMM-DR14, Chandra CSC, Swift 2SXPS, RASS"
    - "OpenAlex, arXiv, Zenodo, Google Search"
  result: "SIMBAD CfA (data to 2026-10-14) lists only TYC 9020-2110-1 (*, 0 bibliographic references). ESA Gaia DR4 already published the SB1, AstroSpectroSB1 (nss_two_body_orbit_supp), nss_masses_supp (m1=2.86, m2=7.27 Msun, fluxratio=0.223, flag=M), and JerkColour entries, and Skydex gaia-dr4-bright-nss-tess-self-lensing-bh-null lists an unconstraining self-lensing limit (M2,95=850 Msun). Not in gaiadr4.bh_two_body_orbit, vari_compact_companion, ALeRCE/ZTF, VSX (CfA 2026-10-18 snapshot), WDS, X-ray catalogs, or literature; ellipsoidal variability (prob_ell=0.003 in Gaia DR4) was missed by prior automated pipelines."
reported_to: "not yet"
---

## Plain-language summary
A luminous F-type giant star in the southern Galactic plane orbits an unseen 5 to 7 solar-mass companion every 51.7 days and shows a clear, previously missed 1.6% tidal stretching wave locked precisely to its orbital motion. Our chromatic and astrometric audit rules out a single bright massive star or cool giant companion, narrowing the invisible partner to either a dormant stellar-mass black hole with unresolved third light or a close pair of lower-mass B stars in a hierarchical triple.

## Introduction
Gaia DR4 published a high-mass-function `SB1` (`P = 51.7155 d`, `f(M) = 2.731 Msun`) plus a supplementary `AstroSpectroSB1` solution (`a0 = 0.1862 +/- 0.0106 mas`, `i = 64.25 +/- 3.24 deg`, `nss_masses_supp` `m2 = 7.27 +0.81/-0.67 Msun`, `fluxratio = 0.223`) and a `9.85-sigma` `JerkColour` acceleration for `TYC 9020-02110-1`, yet omitted it from `bh_two_body_orbit` and missed its optical variability (`prob_ell = 0.003`). Independently testing the raw epoch photometry, velocities, and astrometry separates genuine compact-object candidates from triple-star impostors like HR 6819 and LB-1.

## Methods
We downloaded raw Gaia DR4 `EPOCH_PARAMETERS_RVS_SINGLE` (`n = 24`), `EPOCH_PHOTOMETRY` (`BP/G/RP`, 5.3 yr), and `EPOCH_ASTROMETRY` (`n = 110` 1D along-scan transits) and performed independent joint fits, 1,000-trial phase-shuffle null tests, FoV0/FoV1 astrometric splits, and residual acceleration/jerk checks. We also assembled the dereddened SkyMapper DR4 + APASS + 2MASS + AllWISE SED (`A_V = 2.44`), checked all major X-ray catalogs, and modeled companion flux dilution against both the chromatic ellipsoidal ratio and the photocenter-to-orbit ratio `a0/a1`.

## Results
Folding Gaia DR4 photometry on the RVS ephemeris reveals a coherent ellipsoidal wave (`A2 = 16.30 +/- 0.76`, `16.03 +/- 0.59`, and `14.60 +/- 0.55 mmag` in `BP`, `G`, and `RP`; 1,000-shuffle `FAP = 0.0010`, max null `5.95 mmag`) whose light minima lock onto RVS conjunctions within `0.0010` cycles (`0.4 deg` in `G`, `1.1 deg` in `BP`, `2.2 deg` in `RP`). Refitting the 110 raw 1D-AL transits recovers the 51.7 d orbit in both fields of view (`5p chi^2 = 540.3` to `138.6`, `a0 = 0.1876 mas`, `i = 64.8 deg`; `FoV0 = 0.1963`, `FoV1 = 0.1685 mas`) and removes ESA's `JerkColour` signal completely (residual acceleration `Delta chi^2 = 1.7`, jerk `Delta chi^2 = 4.5`, RVS drift `-0.015 +/- 0.189 km s^-1 yr^-1`). The chromatic ratio `A(BP)/A(RP) = 1.116 +/- 0.067` and clean dereddened SED (`(B-V)_0 = +0.244`, `(J-Ks)_0 = +0.080`, `(Ks-W1)_0 = +0.034`, 0 X-ray detections) rule out a single `5.3-7.3 Msun` B2V-B5V star at `4.7-6.8 sigma` as well as a cool giant companion, while `a0/a1 = 0.826 +/- 0.047` (raw parallax) or `0.743 +/- 0.042` (zero-point corrected) matches ESA's `fluxratio = 0.223` (`~18-28%` unresolved optical light).

| Probe | Measured Result | Interpretation |
|---|---|---|
| Gaia RVS (`n = 24`) | `K1 = 80.2 km/s`, `f(M) = 2.76 Msun`, drift `-0.015 +/- 0.189 km/s/yr` | Circular (`e = 0.010`), no outer RV trend |
| Gaia `BP/G/RP` ellip. | `A2 = 16.3 / 16.0 / 14.6 mmag`, `Delta phi = 0.4 deg` | Tidally distorted giant; `A(BP)/A(RP) = 1.116 +/- 0.067` |
| Raw 1D-AL (`n = 110`) | `a0 = 0.1876 mas`, `i = 64.8 deg` (`Delta chi^2 = +401.6`) | `FoV0/1` match; residual accel `Delta chi^2 = 1.7` |

## Discussion
We omitted TESS QLP photometry (`b = -2.9 deg`, diluted `k2 = 7.2 ppt` with sector baseline drifts) from our quantitative amplitude ratio due to Galactic-plane crowding, and note that `a0/a1 < 1` (plus `ap_rvs` flag `mh_gspspec = +1.09`) argues against an isolated, completely dark companion without additional light. Two hypotheses remain viable: (1) an `HR 6819`/`LB-1`-style hierarchical triple hosting a stripped F giant plus a close pair of `~2.6-3.6 Msun` B8V-B9V stars (`a0/a1 ~ 0.82`), or (2) a dormant `~5-7 Msun` stellar-mass black hole diluted by an unresolved third star. A single high-resolution blue/UV spectrum (`3800-4600 A`) searching for broad Balmer wings, He I absorption, or secondary velocity lines will cleanly separate a B-star pair from a black hole.
