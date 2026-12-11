---
parent: 2010-lu108-dark-comet-candidate
id: joint-refit-and-coma-limits
title: "Joint A1/A2/A3 refit: A2 survives, sunward A1 caveat not closed; ZTF/WISE coma limits"
kind: follow-up
author: Angad Gill (@gillasg)
date: 2026-12-11
summary: "Mathur primary follow-up (doi:10.5281/zenodo.25078567): joint refit, A2 +19.0/+22.6 σ (Marsden/(1/r)^2); A1 sunward -5.6σ, 13x conv.-dependent (systematic). Asymmetric g(r) fails pre-stated dBIC rule (-0.7/-1.2; need <=-10). Coma Af(rho) 2σ: ZTF <0.020/0.024 cm, WISE <0.058 cm."
evidence:
  - label: "Transverse A2 (joint)"
    value: "Marsden +5.41 +/- 0.28 e-13 au/d^2 (z = +19.0); (1/r)^2 +6.31 +/- 0.28 e-13 (z = +22.6); SBDB +5.556 +/- 0.057 e-13 (z = +9.7)"
  - label: "Radial A1 (joint)"
    value: "Marsden -3.62 +/- 0.64 e-11 (z = -5.6, sunward); (1/r)^2 -4.66 +/- 1.24 e-10 (z = -3.8). 13x at 1 au: profile systematic, not a force."
  - label: "Asymmetric g(r) test"
    value: "lag tau = +5.3 +/- 6.6 d, dBIC = -0.7; exponent eta = -0.31 +/- 0.25, dBIC = -1.2. Pre-stated support needs dBIC <= -10: NOT SUPPORTED."
  - label: "Coma limits (2 sigma)"
    value: "ZTF r 2020-07-02 Af(rho) < 0.020 cm; 2020-07-04 < 0.024 cm (5-12 arcsec); WISE W1 2010-06-16 < 0.058 cm (8-18 arcsec)"
  - label: "Yarkovsky excess (unchanged)"
    value: "6.1x (D=272 m), 13.7x (608 m), 18.6x (0.825 km) the Farnocchia-calibrated ceiling"
images:
  cutouts:
    - src: findings/followups/2010-lu108-dark-comet-candidate/assets/joint-refit-and-coma-limits/lu108_ztf_20200702.webp
      label: "ZTF r 2020-07-02 (r = 0.97 au) · cross = predicted position, circle = 12 arcsec"
    - src: findings/followups/2010-lu108-dark-comet-candidate/assets/joint-refit-and-coma-limits/lu108_ztf_20200704.webp
      label: "ZTF r 2020-07-04 (r = 1.00 au) · cross = predicted position, circle = 12 arcsec"
    - src: findings/followups/2010-lu108-dark-comet-candidate/assets/joint-refit-and-coma-limits/lu108_wise_20100616.webp
      label: "WISE W1 2010-06-16 (r = 0.59 au) · cross = predicted position, circle = 12 arcsec"
reproduce:
  command: null
  files:
    - path: findings/followups/2010-lu108-dark-comet-candidate/code/joint-refit-and-coma-limits/lu108-summary.json
      label: "Derived joint A1/A2/A3 fit summary and ZTF/WISE coma limits"
  data_inputs: "MPC astrometry for 2010 LU108; JPL SBDB orbit; ZTF and WISE W1 images (IRSA); Horizons predicted positions"
---

## Findings
- Priority: the primary entry (Mathur, 2026-12-10) reports the dark-comet candidate classification, an 8.9-sigma A2 refit, and the HI-1 dust limit. This follow-up does not re-claim the object.
- Joint A1/A2/A3 refit (140 kept obs; gravity-only BIC 1279.6, A2-only 377.7, joint 351.8): A2 survives at +19.0 sigma (Marsden) and +22.6 sigma ((1/r)^2) with the SBDB sign, and A2_joint/A2_only = 0.87-0.97. The transverse detection is not absorbed by the radial channel.
- The closure rule stated before fitting (|A1| <= 2 sigma, A2 >= 5 sigma) fails: A1 = -3.62 +/- 0.64e-11 au/d^2 (z = -5.6) in the Marsden joint fit, sunward. Radiation pressure (anti-sunward) is excluded by sign. The (1/r)^2 value at 1 au is 13x larger, so A1 is treated as a radial-profile systematic. A3 is convention-dependent and not interpreted.
- Asymmetric outgassing does not explain A1: thermal-lag and exponent-split laws gain dBIC = -0.7 / -1.2 (threshold <= -10) with ~1-sigma asymmetry parameters; A1 is unchanged in both; forcing A1 = 0 costs dChi2 = 32-34. With a free lag, rho(A2, tau) = 0.987 and A2 falls to z ~ 1.1-1.5 at indistinguishable BIC, so the A2/asymmetry split is not quoted as physical.
- Coma: no excess above 1.5 sigma at >= 5 arcsec in ZTF (2020-07-02, r = 0.97 au; 2020-07-04, r = 1.00 au) or WISE W1 (2010-06-16, r = 0.59 au) cutouts at the Horizons predicted positions. Limits: Af(rho) < 0.020 / 0.024 / 0.058 cm (2 sigma). These epochs are outbound; inbound perihelion windows (2020-05, 2017-01, 2013-09) had no retrievable ZTF/PS1/DECam coverage in this pass, so perihelion-peaked or gas-only activity is not excluded.

## Method and limits
N-body refit (Sun + planets to Pluto, Earth/Moon separate, Ceres/Pallas/Vesta/Hygiea, PPN term) starting from the SBDB solution; empirical per-station weights; one 3.5-sigma clip defines the common 140-observation set; uncertainties scaled by the joint variance factor (1.111). Validation: A2-only (1/r)^2 control recovers SBDB A2 at 1.54 sigma pull; Horizons propagation agrees to 16 km median over +/-8 yr. WISE C51 astrometry (16 rows) is excluded (no spacecraft ephemeris in scope); the primary entry includes it. Coma photometry conventions were verified in-cutout against field stars (ZTF MAGZP per integrated counts; WISE magzp per counts/s). Candidate only: the radial channel is unresolved, and "dark comet" remains an interpretation, not a confirmation.

Full numbers: reports/skydex-w3-dark-comets/refit-lu108-cl50.md, refit-asym.md, raw_asym/coma-final.json (source repository). Assets: ZTF/WISE cutouts in this follow-up's assets/ folder (cross = predicted position, circle = 12 arcsec).
