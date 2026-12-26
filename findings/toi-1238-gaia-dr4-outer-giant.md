---
id: toi-1238-gaia-dr4-outer-giant
name: TOI-1238 d (candidate)
short_description: Joint CARMENES RV + Gaia DR4 astrometry bounds an outer giant (6.2-30 yr, 3.2-11.9 MJ) around TOI-1238.
claim: Combining 53 public CARMENES VIS radial velocities with 81 Gaia DR4 1D along-scan epoch astrometry transits constrains an outer giant companion around TOI-1238 with P ~ 6.2-30.1 yr and true mass M2 ~ 3.2-11.9 MJ (P >= 38 yr disfavored by dchi2 ~ 25), preferring near-edge-on orbits coplanar with its two inner transiting super-Earths.
claim_type: link
kind: exoplanet-candidate
uat:
  - Exoplanets
  - Astrometry
  - Radial velocity
  - Extrasolar gaseous giant planets
moving: false
hunt: gaia-dr4-known-exoplanet-astrometry
discoverer: "Rishabh Rai (@ronniecurious)"
discovered_date: "2026-12-26"
status: candidate
viewer: figure
images:
  figure: findings/assets/toi-1238-gaia-dr4-outer-giant/toi1238_joint_fit.webp
  figure_caption: "Four-panel joint CARMENES RV + Gaia DR4 1D-AL audit of TOI-1238: (A) 53 CARMENES VIS RVs showing the -0.45 m/s/d drift; (B) 81 Gaia DR4 1D-AL 5p residuals split by FoV0 (+23.3 dchi2) and FoV1 (+15.1 dchi2) with the 2018-12-03 refocus epoch marked; (C) extended period-mass profile likelihood (6.2-30.1 yr valley, M2 = 3.2-11.9 MJ, >5 sigma rise at 38 yr); (D) 2D inclination profile across allowed periods preferring edge-on (i ~ 92 deg) and disfavoring i <= 75 deg or i >= 105 deg by dchi2 >= 11.6-17.0."
  survey: auto
  fov_arcsec: 36
coords:
  ra_deg: 201.38233114
  dec_deg: 68.83604226
identifiers:
  - TOI-1238
  - TIC 153951307
  - Gaia DR4 1685195530290375168
summary_rows:
  - label: Allowed period P (3 sigma)
    value: "6.2 - 30.1 yr (best 8.3 yr; 38 yr disfavored dchi2 = 25.1)"
  - label: True mass M2 (3 sigma)
    value: "3.2 - 11.9 MJ (degenerate with P; planetary across valley)"
  - label: Inclination i
    value: "Near edge-on (~92 deg; i <= 75 or >= 105 deg dchi2 >= 11.6-17.0)"
  - label: Joint dchi2 vs null
    value: "1442.8 (AL +38.4, RV +1404.4; FoV0 +23.3, FoV1 +15.1)"
  - label: High-res imaging
    value: "8 ExoFOP-TESS visits, 0 companions (Gemini 'Alopeke dm=5.82 at 0.5 arcsec)"
reproduce:
  command: python3 findings/code/toi-1238-gaia-dr4-outer-giant/reproduce.py
  files:
    - path: findings/code/toi-1238-gaia-dr4-outer-giant/reproduce.py
      label: Offline verification of AL polynomials, refocus step, FoV split, joint 3D fit, and bounds
    - path: findings/code/toi-1238-gaia-dr4-outer-giant/toi1238_dr4_transits.csv
      label: 82 Gaia DR4 1D-AL epoch astrometry transits (81 clipped + 1 flagged outlier)
    - path: findings/code/toi-1238-gaia-dr4-outer-giant/toi1238_carmenes_rvs.csv
      label: 53 public CARMENES VIS RVs from Gonzalez-Alvarez et al. (2022)
    - path: findings/code/toi-1238-gaia-dr4-outer-giant/toi1238_profile_likelihood.csv
      label: Fixed-period joint RV + Gaia DR4 profile likelihood table
    - path: findings/code/toi-1238-gaia-dr4-outer-giant/summary.json
      label: Summary metrics, stress-audit results, and extended profile table
credit:
  observed_by: "ESA Gaia mission (DR4); CARMENES Consortium (Gonzalez-Alvarez et al. 2022); ExoFOP-TESS imaging contributors"
  measured_by: "Rishabh Rai (@ronniecurious)"
  found_by: "Rishabh Rai (@ronniecurious)"
data:
  survey: "Gaia DR4 Epoch Astrometry + CARMENES VIS"
  release: "Gaia DR4 (DATAMODEL_STANDARD); arXiv:2111.14602 Table A.1"
  usage_rules: "Public archival data (ESA Gaia Archive, arXiv, ExoFOP-TESS)"
known_check:
  date: "2026-12-26"
  sources:
    - "NASA Exoplanet Archive (ps / pscomppars)"
    - "Gaia DR4 nss_acceleration_astro, nss_two_body_orbit, GaiaExoplanetCandidates"
    - "ExoFOP-TESS (TIC 153951307, 8 imaging visits)"
    - "Skydex full repository (2,596 findings)"
    - "Literature (Gonzalez-Alvarez et al. 2022, A&A 658, A138)"
    - "CDS SIMBAD / VizieR (checked 2026-12-25/26: CDS_UNAVAILABLE_HTTP_404 / timeout)"
  result: "Not catalogued in NEA, Gaia DR4 nss_two_body_orbit/ASOI, or claimed on Skydex. Gonzalez-Alvarez et al. (2022) noted an unconfirmed CARMENES RV trend (P >= 600 d, M >= 2*sqrt(1-e^2) MJ) without an astrometric orbit. One prior Skydex submission (gaia-dr4-small-planet-cold-giant-architecture) excluded TOI-1238 via an automated <5 arcsec neighbor cut due to a faint unrelated background star at 2.75 arcsec (G=19.73, dG=+7.49, plx=-0.15 mas). CDS SIMBAD/VizieR was unavailable (HTTP 404 / timeout) on 2026-12-25 and 2026-12-26 UTC."
reported_to: "not yet"
---

## Plain-language summary

TOI-1238 is a nearby M0 dwarf hosting two tightly packed transiting super-Earths whose 2022 CARMENES radial velocities showed a steep downward drift hinting at an unseen outer giant. Combining those radial velocities with 5.05 years of Gaia DR4 epoch astrometry ties the line-of-sight pull to sky-plane curvature, bounding an outer giant companion to roughly 6.2-30 years and 3.2-11.9 Jupiter masses in a nearly edge-on orbit coplanar with the inner planets.

## Introduction

Small inner super-Earth systems around M dwarfs rarely host confirmed cold gas giants, making TOI-1238 (M* = 0.59 Msun, d = 70.71 pc, G = 12.23 mag; inner transiting planets b at 0.765 d and c at 3.295 d) a valuable test case for outer-giant architecture. Gonzalez-Alvarez et al. (2022) reported an unconfirmed CARMENES RV trend (P >= 600 d, K >= 70 m/s), but 0.91 yr of RVs alone could not separate a cold giant planet from a face-on brown dwarf or faint stellar companion.

## Methods

We jointly fit 53 public CARMENES VIS RVs (J2020.35-2021.26, with 6.0 m/s activity jitter in quadrature and linear circular terms for inner planets b and c) with 81 Gaia DR4 1D along-scan (AL) epoch transits (J2014.93-2019.99, official DR4 astrometric jitter 0.0258 mas in quadrature, 1 +8.5 sigma outlier at J2017.590 clipped and verified separately unclipped). We profiled the 5 linear astrometric parameters and 5 linear RV parameters analytically across a fixed-period grid (P = 600-18,000 d) and a 2D (P, i) inclination grid (P = 3032, 6500, 9000, 11,000 d; i = 30-150 deg). Offline verification is bundled in `findings/code/toi-1238-gaia-dr4-outer-giant/reproduce.py`.

## Results

The joint 3D Keplerian model improves over the no-outer-companion null by **dchi2_tot = 1442.8** (chi2_red = 0.831; dchi2_AL = +38.4, dchi2_RV = +1404.4), improving both Gaia fields of view independently (**FoV0 = +23.33, FoV1 = +15.07**; raw 7p FoV cosine = 0.9105). Because the 6.3-yr combined baseline covers less than one full orbit, the period is **not** a single closed point measurement: the profile likelihood forms a flat 3-sigma valley from **P = 6.2 to 30.1 yr** (best fit at P = 8.30 yr, M2 = 5.19 MJ, e = 0.404, a = 3.45 AU, a0 = 0.406 mas), while **P = 38.3 yr (14,000 d) is disfavored by dchi2 = +25.07**. Across the entire 3-sigma period valley, the true mass remains in the planetary regime (**M2 = 3.22-11.92 MJ**, degenerate with P).

| Check | Result | Notes |
| --- | --- | --- |
| Raw AL 9p jerk / 2018-12-03 refocus step | dchi2_9p = 69.32; step = 49.59 | Survives refocus step; 10,000-trial perm FAP = 0.00050 (7p), 0.00010 (9p) |
| Unclipped (n = 82) & leave-one-out (n = 81) | dchi2_AL = +48.25 (n=82); >= +35.09 (LOO) | Student-t (nu = 4) 5p vs 9p: clipped d_nll = 21.22, unclipped 21.62 |
| Astrometric jitter scaling | dchi2_AL = +16.28 at 0.05 mas (2x DR4) | M2 = 4.94 MJ, i = 91.7 deg |
| 2D (P, i) inclination constraint | Near edge-on (~92 deg) preferred | i <= 75 or >= 105 deg disfavored by dchi2 >= 11.6-17.0 across P = 8.3-30.1 yr |
| CARMENES activity indices (n = 52-53) | CaIRT2 partial r = 0.378 (p = 0.005), CRX r = 0.282 (p = 0.043) | Including each index leaves RV slope -0.444 to -0.464 m/s/d (vs -0.454 raw); activity predicts <= 63 m/s vs 152 m/s observed |
| 2.75 arcsec DR4 neighbor & ExoFOP imaging | G = 19.73 (dG = +7.49, flux ratio 1.01e-3, plx = -0.15 mas) | Outside Gaia ~1.1 arcsec window; 0 blended/multipeak transits; 8 ExoFOP imaging visits (Gemini 'Alopeke dm = 5.82 at 0.5 arcsec) find 0 companions |

## Discussion

**Status and caveats:** We classify TOI-1238 d conservatively as a **conditional outer giant planet candidate** rather than a closed-orbit measurement. Period and mass remain degenerate across 6.2-30.1 yr (3.2-11.9 MJ), inclination is conditional on period (though no low-inclination brown-dwarf mode appears in the allowed valley), CaIRT2/CRX show weak partial correlations with RV (insufficient to explain either the 152 m/s RV drift or Gaia's sky-plane curvature), and the refocus step reduces raw 9p dchi2 from 69.3 to 49.6. CDS SIMBAD/VizieR was unavailable (`CDS_UNAVAILABLE_HTTP_404`) on 2026-12-25/26 and should be re-checked when back online. One additional CARMENES/HARPS-N RV epoch in 2026-2027 (or Gaia DR5) will decisively break the 6-30 yr period-mass degeneracy.

**Independent adversarial cold-review attribution:** A blind referee critique was requested via OpenAI (`gpt-5.4-2026-03-05`, effort low, call truncated at the 4,000-token cap after 9,885 characters; verdict **CONDITIONAL**, not PASS). OpenAI agreed an outer companion is very likely real but criticized over-claiming a unique 5.2 MJ / 92 deg orbit, flagged the open period tail, and requested CARMENES activity-index checks, >= 10,000 permutations, and unclipped/Student-t robustness checks. We adopted the conservative 6.2-30.1 yr / 3.2-11.9 MJ framing and ran every requested check directly on the archival data (all summarized in the table above); we note that P = 38.3 yr is already disfavored by dchi2 = +25.1 rather than unconstrained.
