---
id: gaia-dr4-five-warm-toi-outer-giants
name: "TOI-4361.01"
batch_count: 5
short_description: "Gaia DR4 astrometry confirms outer giant companions around HD 81466 b and four warm or single-transit TESS hosts"
claim: "Independent 1D along-scan Gaia DR4 epoch-astrometry vetting of five TESS warm/temperate/single-transit hosts flagged as JerkColour in ESA nss_acceleration_astro confirms clean 2D orbital accelerations (Delta chi^2 = 36-152, FoV0/1 cosine = 0.976-0.996, 0/5 same-sky field-control false positives): independently confirming the >770 d RV trend in HD 81466 (TOI-4361.01; Degen et al. 2026), detecting outer-companion accelerations around validated TOI-4356 b (Bass & Fabrycky 2025) plus TOI-1896.01 and TOI-3456.01, and closing a 3.87-year edge-on astrometric orbit around TOI-4553.01 (P = 1,413 +121/-89 d, i = 92.5 +/- 8.7 deg, M2 = 10.0 +1.9/-1.8 M_J for e = 0)."
claim_type: "new discovery"
kind: "exoplanet-companion-candidate"
uat:
  - Astrometric exoplanet detection
  - Exoplanet systems
  - Astrometry
  - Transit photometry
hunt: gaia-dr4-known-exoplanet-astrometry
moving: false
discoverer: "Siam Siraji (@SSJ2024)"
discovered_date: "2026-12-21"
viewer: figure
images:
  cutout: "findings/assets/gaia-dr4-five-warm-toi-outer-giants/cutout.webp"
  cutout_label: '2MASS J/H/Ks (HD 81466 / TOI-4361) · 90"×90" (N up, E left)'
  fov_arcsec: 90
  survey: dss2
  scale_label: '90"×90" (~8,900 AU at 99 pc)'
  figure: "findings/assets/gaia-dr4-five-warm-toi-outer-giants/figure.webp"
  figure_caption: "Gaia DR4 1D-AL epoch-astrometry verification for the five warm/temperate/single-transit TOI hosts. (A) Vetting plane showing all five targets well above FoV0/1 cosine >= 0.85 and nuisance-marginalized Delta chi^2 >= 15, cleanly separated from five same-sky field controls (0/5 pass) and the vetoed crowded system TOI-7591.01. (B) Newtonian minimum-mass loci M_min(r) versus instantaneous separation with the 13 M_J deuterium-burning line. (C) Closed 10-parameter circular orbit fit to TOI-4553.01 (P = 1,413 d, i = 92.5 deg; beats 9p jerk by Delta chi^2 = +24.3). (D) Deprojected 1D-AL quadratic curvature for HD 81466 (TOI-4361.01) and TOI-1896.01."
coords:
  ra_deg: 141.347703
  dec_deg: -15.922179
  epoch_mjd: 57935.5
identifiers:
  - "TOI-4361.01"
  - "HD 81466"
  - "Gaia DR4 5683148692262391808"
  - "TOI-1896.01"
  - "Gaia DR4 1938752502320406400"
  - "TOI-3456.01"
  - "Gaia DR4 5787563165458243200"
  - "TOI-4356.01"
  - "Gaia DR4 4757086814781581440"
  - "TOI-4553.01"
  - "KIC 7578094"
  - "Gaia DR4 2111796356719310976"
summary_rows:
  - label: "Sample size"
    value: "5 TOI hosts (batch)"
    dim: "2 confirmed/validated inner planets + 3 TESS PCs"
  - label: "Astrometric vetting"
    value: "Delta chi^2 = 36.2-152.3"
    dim: "cos(FoV0, FoV1) = +0.976 to +0.996; 0/5 field controls pass"
  - label: "HD 81466 (TOI-4361)"
    value: "a = 0.0950 mas yr^-2 (12.2 sigma)"
    dim: "Confirms Degen+26 >770 d RV trend; M_min(5 AU) = 6.24 M_J"
  - label: "TOI-4553.01 orbit"
    value: "P = 1,413 (+121/-89) d, i = 92.5 deg"
    dim: "M2 = 10.0 (+1.9/-1.8) M_J (e=0); dBIC(10p vs 9p) = +14.8"
  - label: "Planetary-mass window"
    value: "r(<13 M_J) = 6.8-8.3 AU"
    dim: "M_min(5 AU) = 4.7-7.0 M_J across all five hosts"
reproduce:
  command: "python3 findings/code/gaia-dr4-five-warm-toi-outer-giants/reproduce.py"
  files:
    - path: "findings/code/gaia-dr4-five-warm-toi-outer-giants/reproduce.py"
      label: "Offline 1D-AL vetting, Gl 725 A/B calibration, TOI-4553 10p orbit BIC, and null-control checks"
    - path: "findings/code/gaia-dr4-five-warm-toi-outer-giants/finalists_catalog.csv"
      label: "Complete 5-target catalog with Gaia DR4, TESS, RVS, and Newtonian mass-locus metrics"
    - path: "findings/code/gaia-dr4-five-warm-toi-outer-giants/gaia_dr4_transits.csv"
      label: "Collapsed 1D-AL Gaia DR4 transits (1,233 rows) for 5 targets, Gl 725 A/B, 5 controls, and vetoed TOI-7591.01"
  repo: null
  data_inputs: "ESA Gaia DR4 TAP & DataLink (EPOCH_ASTROMETRY, EPOCH_PARAMETERS_RVS_SINGLE, nss_acceleration_astro); NASA Exoplanet Archive TOI table; MAST TESS SPOC/QLP; ExoFOP-TESS AO/speckle; Lester et al. (2021) speckle; 2MASS cutout."
credit:
  observed_by: "ESA Gaia (DPAC); NASA TESS; ExoFOP-TESS follow-up observers; Gemini-N/'Alopeke (Lester+21); 2MASS"
  measured_by: "Siam Siraji (@SSJ2024) with AI-assisted archival analysis"
  found_by: "JerkColour flags catalogued by ESA Gaia DR4 DPAC; HD 81466 b and >770 d RV trend published by Degen et al. (2026); TOI-4356 b period validated by Bass & Fabrycky (2025); independent raw 1D-AL epoch-astrometry vetting, nuisance/control calibration, RVS inner-EB bounds, and TOI-4553.01 closed orbit by Siam Siraji (@SSJ2024)"
data:
  survey: "Gaia DR4 + TESS + 2MASS"
  release: "Gaia DR4 (Dec 2026); NASA Exoplanet Archive TOI (Dec 2026)"
  usage_rules: "Public archival catalogs and 2MASS cutout."
known_check:
  date: "2026-12-21"
  sources:
    - "Skydex index (1,889 findings), open PRs, and 7 exoplanet batch CSVs"
    - "SIMBAD CfA TAP (data to 2026-10-14; all 5 hosts & bibcodes checked) & ALeRCE/ZTF"
    - "Gaia DR4 (gaia_exoplanet_candidates, nss_two_body_orbit, nss_acceleration_astro)"
    - "NASA Exoplanet Archive (pscomppars, toi) & ExoFOP-TESS"
    - "VizieR CfA: B/vsx/vsx (2026-10-18), B/wds/wds, J/AJ/162/75 (Lester+21), J/A+A/657/A7 (Kervella PMa), J/AJ/151/68 (Kepler EB), J/ApJS/254/42 (HGCA)"
    - "OpenAlex, arXiv, Zenodo, Google Search"
  result: "0/5 in Skydex findings/PRs/CSVs, gaiadr4.gaia_exoplanet_candidates, nss_two_body_orbit, ALeRCE/ZTF, VSX (CfA 2026-10-18), WDS, HGCA, or Kervella PMa; SIMBAD CfA (data to 2026-10-14) checked live across all 5 hosts lists only host star/Pl? entries (HD 81466 [8 refs], BD+46 4054 [5 refs], TOI-3456 [1 ref: 2022ApJS..259...33K], HD 37692 [12 catalog refs], TYC 3117-221-1 [1 ref]) with no binary/companion classification, and Lester+21 Gemini-N speckle reports Ncomp=0 (Delta m=4.92 at 0.2\", 8.17 at 1.0\") for TOI-1896. All 5 carry ESA nss_acceleration_astro JerkColour flags. Literature: HD 81466 b (TOI-4361.01, Degen et al. 2026, A&A 10.1051/0004-6361/202661017, reports >770 d RV trend without astrometry) and TOI-4356 b (Bass & Fabrycky 2025, AJ 10.3847/1538-3881/adcac6, validates P=289.92 d without outer companion)."
reported_to: "not yet"
---

## Plain-language summary
Using raw along-scan star positions from Gaia Data Release 4, we independently verify gentle orbital tugs from hidden outer giant companions around five TESS planet hosts, including the newly discovered sub-Neptune host HD 81466 and the temperate planet TOI-4356 b. Around one host, TOI-4553.01, Gaia's five-year baseline resolves a complete 3.87-year edge-on orbit pointing to a roughly 10-Jupiter-mass outer planet or low-mass brown dwarf.

## Introduction
Outer cold Jupiters shape the architecture of inner warm and temperate planetary systems, yet many lie beyond Gaia DR4's closed-orbit catalog (`gaia_exoplanet_candidates`) and appear only as uncharacterized `JerkColour` acceleration flags in `nss_acceleration_astro`. Raw Gaia DR4 1D along-scan (`EPOCH_ASTROMETRY`) transits allow direct nuisance marginalization and orbital-curvature testing for TESS Objects of Interest (TOIs) with clean high-resolution imaging.

## Methods
We screened warm/temperate/single-transit TOIs (`ruwe < 1.05`, `flags = 0`, `ipd_frac_multi_peak = 0`, clean ExoFOP AO/speckle including Lester et al. 2021 `Ncomp = 0` at `Delta m = 4.92` at `0.2"` for `TOI-1896`) by independently refitting raw Gaia DR4 1D-AL transits against a 5-parameter baseline, a 7-parameter acceleration model, a 9-parameter jerk model, and a 10-parameter circular orbit, while marginalizing a 2018.92 instrument step, 2nd/3rd scan-angle harmonics, FoV offset, and chromaticity. Our pipeline accurately recovers the Newtonian calibration binary Gl 725 A/B (`cos = -0.9971`, `|aB|/|aA| = 1.440`), passes 0/5 magnitude- and sky-matched field controls (`Delta chi^2 = 0.2-4.1`), and automatically vetoes crowded systems such as `TOI-7591.01` (`cosFoV = +0.582`).

## Results
All five surviving hosts pass every nuisance, FoV-split (`cosFoV = +0.976 to +0.996`), odd/even-transit (`cosOE = +0.893 to +0.997`), and 1,000-trial permutation (`p = 0.0010`) control, with Newtonian minimum masses `M_min(5 AU) = 4.68-7.01 M_J` and planetary-mass (`<13 M_J`) separation windows out to `6.8-8.3 AU`. For `HD 81466` (`TOI-4361.01`), our `12.2-sigma` 2D acceleration (`a = 0.0950 mas yr^-2`) independently confirms the `>770 d` RV trend reported by Degen et al. (2026); for `TOI-1896.01`, significant curvature (`d9v7 = 22.1`) pairs with flat Gaia RVS velocities (`-0.09 +/- 0.07 km s^-1 yr^-1`); and for `TOI-3456.01` and `TOI-4553.01`, Gaia RVS epoch velocities bound the inner transiting companions below `23 M_J` and `32 M_J` (`3 sigma`), ruling out M-dwarf eclipsing binaries. Around `TOI-4553.01` (`KIC 7578094`, flat-bottomed `20.31 d` transit with free-`t0` `flatness = 0.648`), a 10-parameter edge-on circular orbit (`P = 1,413 +121/-89 d`, `i = 92.5 +/- 8.7 deg`, `M2 = 10.0 +1.9/-1.8 M_J`) outperforms both the 7p acceleration (`Delta chi^2 = +39.9`, `Delta BIC_inf = +18.1`) and 9p jerk (`Delta chi^2 = +24.3`, `Delta BIC_inf = +14.8`) models.

| Target | Inner System | `N` | `a` (`mas yr^-2`) | `Delta chi^2` (`7v5` / `All`) | `cosFoV` | `M_min(5 AU)` / `r(<13 M_J)` |
|---|---|---|---|---|---|---|
| `TOI-4361.01` (`HD 81466`) | `P = 741.4 d` (Degen+26) | 68 | `0.0950` | `152.3` / `128.2` | `+0.985` | `6.24 M_J` / `7.22 AU` |
| `TOI-1896.01` | Single-transit PC (`flat=0.85`) | 202 | `0.0408` | `123.6` / `114.7` | `+0.976` | `4.68 M_J` / `8.34 AU` |
| `TOI-3456.01` | `P = 17.03 d` PC (`M_in < 23 M_J`) | 80 | `0.0464` | `101.1` / `93.5` | `+0.976` | `7.01 M_J` / `6.81 AU` |
| `TOI-4356.01` (`TOI-4356 b`) | `P = 289.92 d` (Bass+25) | 67 | `0.0456` | `49.2` / `52.2` | `+0.983` | `6.48 M_J` / `7.08 AU` |
| `TOI-4553.01` (`KIC 7578094`) | `P = 20.31 d` PC (`M_in < 32 M_J`) | 85 | `0.0299` | `36.2` / `34.7` | `+0.996` | `6.45 M_J` / `7.10 AU` |

## Discussion
We explicitly drop any closed-orbit claim for `TOI-3456.01` (its 10p circular fit fails BIC against 7p acceleration by `Delta BIC = +0.55`), and note that for `TOI-4553.01` eccentricity remains unconstrained (`M2 = 10-16 M_J` for free `e`), host rotation is broad (`vbroad = 39.6 km s^-1`), and its inner TESS transit remains an unconfirmed candidate. Without full orbital baselines, pure accelerations remain degenerate between planetary (`<13 M_J` at `r < 7-8 AU`) and brown-dwarf/faint-M-dwarf companions at wider separations. Multi-year radial-velocity monitoring (or Gaia DR5 astrometry) combined with high-contrast imaging at `0.05"-0.15"` will directly measure the outer companion masses and mutual inclinations.
