---
parent: hd-241325
id: light-hints-match-hidden-f-pair
title: "Orbit and ~3 Msun companion reproduced; every hint of companion light (about 2% of G) matches a hidden F-star pair"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "An independent DR4 refit confirms P = 942 d and M2 = 3.2 Msun if dark (M1 = 2.55). But K/K_dark = 1.034, DR4's flux ratio 0.021 and the authors' XP blue excess all point to ~2% of G light from the companion, which two ~1.55 Msun F0 stars give. No UV data exist."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (57 transits after nssvet parsing), EPOCH_PARAMETERS_RVS_SINGLE (20 epochs), EPOCH_PHOTOMETRY; gaiadr4 gaia_source, nss_two_body_orbit (AstroSpectroSB1), nss_masses, rvs_two_body_orbit, ap_rvs, ap_xp; AllWISE and 2MASS via the Gaia archive crossmatch; MAST GALEX catalogue and CAOM observation search; the finding's research folder (xp-test/results.json, tess/results/mass.json) (retrieved 2026-12-11 UTC)"
- label: Joint orbit refit
  value: "nssvet joint_fit of 57 transits + 20 RVS epochs: P = 942.3 +/- 0.9 d, e = 0.103, i = 77.9 deg, a0 = 1.73 mas; chi2 58.3 for 57 transits (jitter 0.076 mas), 11.0 for 20 RVs. Matches DR4 (942.69 +/- 0.77 d, e = 0.104, i = 78.5 deg, a0 = 1.78 mas). f(M) = 0.98 (0.88-1.11) Msun from the photocentre orbit, 1.09 (1.06-1.12) Msun from K and i"
- label: Companion mass vs giant mass
  value: "Dark companion / from K: M1 = 1.50 (FLAME RVS) -> 2.51 / 2.66 Msun; 2.05 (FLAME XP) -> 2.88 / 3.05; 2.55 (TESS numax, the page) -> 3.19 / 3.37; 3.23 (GSP-Spec logg with the authors' L = 888 Lsun, R about 55 Rsun) -> 3.57 / 3.77; 3.29 (nss_masses) -> 3.60 / 3.80. The companion is heavy for any host mass"
- label: "Light hint 1: RV vs photocentre"
  value: "K_proj = 21.97 +/- 0.09 km/s vs K_dark = 21.26 km/s: K/K_dark = 1.034 (0.992-1.076; 95% 0.949-1.121), above 1 in 79% of draws, implying beta_G = 0.018 (-0.004 to 0.039) for M1 = 2.55. The page's own value is 1.042 (1.013-1.072)"
- label: "Light hint 2: DR4 flux ratio"
  value: "nss_masses (ASTROSPECTROSB1_M1): fluxratio = 0.021 (-0.0003 to 0.043), with M1 = 3.29 and M2 = 3.74 Msun. Not independent of hint 1 (same astrometry and RVs)"
- label: "Light hint 3: XP blue excess"
  value: "The authors' xp-test/results.json: 400-450 nm blue index +0.104 against control medians of -0.010 to -0.045 (robust z 2.1-4.2 across their control sets); fitted companion share 0.030 +/- 0.007 (formal) for an F5 pair template. Independent of hints 1-2; the authors note giant-to-giant spectral differences can mimic it"
- label: Hidden-pair predictions
  value: "Approximate main-sequence relation, giant M_G = -2.45 (1034 pc, A_G 0.98). Equal pair -> beta_G, K/K_dark at M1 = 2.55: 2 x 1.31 -> 0.010, 1.019; 2 x 1.50 -> 0.016, 1.031; 2 x 1.55 -> 0.019, 1.036; 2 x 1.70 -> 0.026, 1.047; 2 x 1.87 -> 0.035, 1.063; 2 x 2.00 -> 0.046, 1.081. The authors' table gives 0.010-0.042 for the same pairs"
- label: Inner-pair stability
  value: "Outer orbit a = 3.35 AU, e = 0.10. Mardling & Aarseth (2001): an inner pair is stable for a_in < 0.79 AU, P_in < 147 d, which leaves room for ordinary close binaries"
- label: UV coverage
  value: "The only GALEX image at this position (AIS, 192 s NUV/FUV, observation 6377565622213017600) is centred 0.62 deg away; its catalogue extends only to fov_radius 0.60 deg, and no GALEX source lies within 22 arcsec of the star. No UV measurement exists. Roughly, an F0 pair would outshine the K giant in the near-UV by about 2 mag"
- label: Other checks
  value: "AllWISE W1-W4 = 5.13 / 5.05 / 5.12 / 5.04 with 2MASS Ks = 5.19: photospheric, no infrared excess. vbroad 8.7 km/s; no emission. GSP-Phot places the star at 665 pc against 1034 pc from the parallax (log g prior), which does not affect the orbit"
plot:
  mode: scatter
  x_label: "Mass of each star in a hidden equal pair (Msun)"
  y_label: "Companion share of the G-band light (beta_G)"
  series:
    - label: "Hidden equal pair: predicted share"
      color: "#1d4ed8"
      style: line
      points:
        - [1.31, 0.010]
        - [1.50, 0.016]
        - [1.55, 0.019]
        - [1.70, 0.026]
        - [1.87, 0.035]
        - [2.00, 0.046]
    - label: "From K/K_dark (this refit): 0.018"
      color: "#dc2626"
      style: line
      points:
        - [1.30, 0.018]
        - [2.00, 0.018]
    - label: "DR4 nss_masses flux ratio: 0.021"
      color: "#f59e0b"
      style: line
      points:
        - [1.30, 0.021]
        - [2.00, 0.021]
    - label: "Authors' XP fit: 0.030"
      color: "#7c3aed"
      style: line
      points:
        - [1.30, 0.030]
        - [2.00, 0.030]
    - label: "Dark companion: 0"
      color: "#6b7280"
      style: line
      points:
        - [1.30, 0.0]
        - [2.00, 0.0]
---

## Findings

- **The orbit and the companion mass hold up.** A joint refit of the DR4 epoch astrometry and RVS velocities reproduces the AstroSpectroSB1 orbit. For the page's TESS giant mass of 2.55 Msun the companion is 3.2 Msun if dark (3.4 from the RV amplitude), and 2.5–3.8 Msun across every available giant-mass estimate. The giant's spectroscopic log g agrees with the TESS ν_max.
- **Every hint of companion light points the same way.** The RV amplitude slightly exceeds the dark-companion prediction (K/K_dark = 1.034 here, 1.042 on the page). DR4's own mass solution assigns the companion 2.1% of the light. The authors' XP test, which uses different data, finds a blue excess at 400–450 nm with a fitted companion share of 3.0%. Each is marginal (about 1–2σ for the first two). None needs to be real for the orbit to stand, but they agree with one another.
- **A hidden pair of early-F stars matches them.** Two stars of about 1.55 Msun (F0) would carry the 3.1 Msun, give about 1.9% of the G light and K/K_dark ≈ 1.036, and sit stably inside the outer orbit with any period up to about 150 days. Such a pair would also be coeval with a 2.5 Msun giant. A dark companion requires all three hints to be noise or systematics.
- **The decisive UV test has not been made.** The star lies just beyond the edge of the only GALEX image of the field, so no UV measurement exists. An F0 pair would outshine the K giant in the near-UV by roughly 2 mag.

## Conclusion

HD 241325 has a genuine companion of about 3 Msun on a 942-day orbit. A dark (compact) companion and a hidden inner pair of early-F stars both fit the orbit, but the observed hints of companion light, about 2% of the G band from three measurements, are what the F-star pair predicts and not what a dark object predicts. The page already lists this alternative; on present data it is at least as likely as the mass-gap reading. A near-UV image (e.g. Swift/UVOT UVW2 or UVM2) or a blue high-resolution spectrum, as the page proposes, would decide between them.

## Not checked

The TESS ν_max analysis and the BH1–BH3 recovery were not redone. The XP test was not rerun; its numbers are the authors'. The hidden-pair light shares use an approximate main-sequence relation rather than isochrones.

## Method

Joint Keplerian fit of the DR4 epoch astrometry and RVS epochs with nssvet `joint_fit` (maximum-likelihood jitters, 4000 Monte Carlo draws), parallax corrected by the DR4 `tentative_parallax_bias` (−0.0620 mas). K/K_dark is the RV amplitude on the astrometric branch over the amplitude a dark companion on the photocentre orbit would give, and β_G = B(1 − 1/(K/K_dark)) with B = M2/(M1 + M2). Hidden-pair shares: G flux of an equal main-sequence pair relative to the giant's M_G = −2.45. GALEX coverage from the MAST `Mast.Galex.Catalog` and CAOM services. Gaia DataLink now rejects `DATA_STRUCTURE=INDIVIDUAL`; use `DATAMODEL_STANDARD`.
