---
id: gaia-dr4-5788346533133183744-compact-remnant-binary
name: "Gaia DR4 5788346533133183744 (TYC 9420-878-1): Nearby 454 ly Ultra-Eccentric Compact-Remnant Binary"
short_description: "Bright (G=10.4) 454 ly solar twin on an e=0.847 orbit around an unseen 1.2 Msun compact remnant; MS+MS killed 6–18σ"
claim: "The bright nearby solar twin Gaia DR4 5788346533133183744 (TYC 9420-878-1, G = 10.37, d_ZP = 138.3 pc = 451 ly) orbits an unseen 1.19–1.25 Msun (ZP-consistent; 1.27 raw) companion (under l = 0) on a highly eccentric (e = 0.847, P = 6.91–6.95 yr, i ~ 8°) orbit whose 0.725 AU periastron is 4x–8x smaller than an AGB progenitor envelope. Ten-band Gaia+2MASS+WISE SED modeling (4.4–11.8 sigma) and self-consistent photocenter dilution (12.1–18.0 sigma; max MS+MS a0 = 2.07–2.24 AU vs observed 2.573 AU) exclude every single main-sequence star and every main-sequence inner binary, leaving only compact-remnant configurations (single ultra-massive WD, double CO WD, or WD + M-dwarf) testable immediately by VLT/SPHERE-GRAVITY AO at 56–62 mas apastron, HST FUV, and 2029.2 periastron RVs."
claim_type: new discovery
kind: compact-remnant-binary
uat:
  - White dwarf stars
  - Astrometric binary stars
  - Compact objects
moving: false
discoverer: "River Baig (@AlchemistChaos)"
discovered_date: "2026-12-19"
viewer: figure
images:
  cutout: null
  fov_arcsec: 60
  survey: auto
  figure: findings/assets/gaia-dr4-5788346533133183744-compact-remnant-binary/figure.webp
  figure_caption: "Four-panel diagnostic for Gaia DR4 5788346533133183744: sky-plane orbit showing 5 AGIS-rejected pre-periastron transits matching to 0.03–0.24 mas and 2026–2027 56–62 mas AO apastron, 10-band optical–MIR SED kill of MS+MS triples (6.1–11.8 sigma), global photocenter-dilution kill (12.1–18.0 sigma) with strict-AGIS bootstrap inset, and 28 DR4 RVS epochs locking the 2029.2 +/- 0.1 yr Delta RV ~ 5.8–5.9 km/s plunge."
coords:
  ra_deg: 181.209145
  dec_deg: -78.956297
  epoch_mjd: null
identifiers:
  - "Gaia DR4 5788346533133183744"
  - "TYC 9420-878-1"
  - "TIC 357160039"
  - "2MASS J12045067-7857229"
summary_rows:
  - label: Orbit
    value: "P = 2523–2540 d (6.91–6.95 yr), e = 0.847, i = 8.0°"
    dim: "75 strict-AGIS AL transits (RMS 34.5 uas) + 28 DR4 RVS epochs; 5 AGIS-rejected pre-periastron transits independently match to 0.03–0.21 mas"
  - label: Companion mass
    value: "M2 = 1.19–1.25 Msun (ZP-consistent; 1.27 raw) (under l = 0)"
    dim: "bright ZAMS solar twin host (G = 10.37, d_ZP = 451 ly, P_rot = 3.67 d, R1 = 0.95 Rsun); periastron r_p = 0.725 AU = 156 Rsun"
  - label: MS+MS impostor kill
    value: "ALL single MS & MS+MS triples ruled out (6.1–18.0 sigma)"
    dim: "10-band Gaia+2MASS+WISE SED kills 0.60+0.60 M0V+M0V at 6.4 sigma (4.4 sigma prior-free); photocenter dilution caps MS+MS a0 at 2.07–2.24 vs 2.573 AU (-12.1 to -18.0 sigma)"
  - label: Surviving channels
    value: "Single ~1.25 Msun WD, ~0.6+0.6 DWD, or ~0.8 WD + 0.4 M-dwarf"
    dim: "WD composition (O-Ne vs C-O) unmeasured; r_p = 156 Rsun << R_AGB favors triple-merger recoil, ZLK inner triple, or natal kick"
  - label: Decisive tests
    value: "VLT/SPHERE-GRAVITY AO (NOW, 56–62 mas) + HST FUV + 2029.2 RVs"
    dim: "strictly circumpolar from Chile (delta = -78.96°) & 365 d/yr HST observable; exact 2029.2 periastron plunge Delta RV = 5.8–5.9 km/s"
reproduce:
  command: null
  files:
    - path: findings/code/gaia-dr4-5788346533133183744-compact-remnant-binary/ephemeris_2026_2029.csv
      label: 78-epoch 2026–2029 separation, PA, RV & Paranal/La Silla/HST ephemeris
    - path: findings/code/gaia-dr4-5788346533133183744-compact-remnant-binary/packet02_metrics.json
      label: Converged orbit, SED kill, photocenter-dilution & RV orientation metrics
  repo: "https://github.com/AlchemistChaos/gaia-dr4-dark-companions/tree/v1.0.1"
  data_inputs: "Public ESA Gaia DR4 (nss_two_body_orbit_supp, nss_masses_supp, epoch_astrometry, rvs_epoch_parameters_single), Gaia DR3 nss_two_body_orbit (prior Class III solution credited), 2MASS, AllWISE, SkyMapper DR4, NASA TESS (7 sectors), eRASS1. Full offline verification pack: doi:10.5281/zenodo.25403308."
credit:
  observed_by: "ESA Gaia (DPAC); 2MASS; AllWISE; SkyMapper; NASA TESS; eROSITA/eRASS1"
  measured_by: "River Baig (with Google Antigravity / Gemini 4 Neon)"
  found_by: "Prior Gaia DR3 Class III and DR4 supplemental astrometric orbits catalogued by ESA DPAC; joint raw-epoch AL+RVS fit, pre-periastron transit audit, 6.1–18.0 sigma MS+MS triple elimination, and compact-remnant follow-up characterization by River Baig."
data:
  survey: "Gaia DR4"
  release: "Gaia DR4 (Dec 2026)"
  usage_rules: "Public archival data; standard mission acknowledgements in the Zenodo release."
known_check:
  date: "2026-12-19"
  sources:
    - "ESA Gaia DR3 nss_two_body_orbit (prior Class III orbit SolID 4338096422163308546, credited) & DR4 nss_two_body_orbit_supp"
    - "Shahaf et al. (2026) GAMS DR4 (arXiv:2612.15890; no _supp coverage)"
    - "Zenodo REST API, Skydex, Askully, arXiv, SIMBAD/SB9/ESO archive"
  result: "Zero prior papers, Zenodo preprints, Skydex records, or ground-based RV observations found; prior Gaia DR3/DR4 catalog entries explicitly credited."
reported_to: "Zenodo archive doi:10.5281/zenodo.25403308 (2026-12-19); prepared for southern AO, HST FUV, and HARPS/ESPRESSO follow-up"
---

## Plain-language summary
Just 454 light-years away, a bright Sun-like star (`TYC 9420-878-1`, `Gaia DR4 5788346533133183744`) is whipped around every 6.9 years on an extreme `e = 0.847` slingshot orbit by an unseen `1.2` solar-mass companion. Combining Gaia's astrometric wobble with 10-band infrared photometry rules out every normal single star and every pair of normal stars at `6–18` sigma, leaving only true compact stellar remnants — and the companion sits near its widest `56–62 mas` separation right now in 2026–2027 for direct imaging with the Very Large Telescope.

## Introduction
Gaia DR4 moved `5788346533133183744` (`TYC 9420-878-1`, previously a preliminary Class III orbit in Gaia DR3) into the supplemental table `nss_two_body_orbit_supp`, placing it outside main-table surveys such as Shahaf et al. (2026). Because the primary is bright (`G = 10.37`), close (`451–454 ly`), and has zero archival ground radial velocities, its raw DR4 epoch astrometry and 28 RVS velocities offer a clean laboratory for testing extreme-eccentricity compact-remnant formation.

## Methods
We performed independent blind joint MCMC fits to 75 strict-AGIS AL astrometric transits (`RMS = 34.5 uas`) and 28 clean DR4 RVS epochs, audited the 5 AGIS-rejected finite-AF pre-periastron transits (`-244` to `-111 d`) against the strict-AGIS orbit, and tested K35 orbital leakage (`sp_sig35 9.94 -> 3.53`, `Delta BIC = +230,260`), 7-sector TESS SPOC photometry, and eRASS1 X-rays. To test non-compact inner binaries, we fit a 10-band Gaia+2MASS+WISE+SkyMapper SED (`0.015 mag` floor, freeing host `Teff, R1, A_V`) and evaluated self-consistent photocenter dilution `a0(m, m)` across equal-mass main-sequence inner pairs from `0.40` to `1.05 Msun`.

## Results
| Parameter / Test | Value | Audit / Significance |
| :--- | :--- | :--- |
| Period $P$, Eccentricity $e$, Inclination $i$ | `2523–2540 d`, `0.847`, `8.0° +/- 2.2°` | `5` AGIS-rejected pre-peri transits match orbit to `0.03–0.21 mas` |
| Photocenter $a_0$, RV $K_1$ | `18.61 mas` (`2.573 AU`), `2.88–2.94 km/s` | RVS rules out inverted `omega + 180°` at `Delta chi2 = 49.6` (`44.3` w/o 1st RV) |
| Companion Mass $M_2$ (under `l = 0`) | `1.19–1.25 Msun (ZP-consistent; 1.27 raw)` (`P(>1.38 | l=0) = 0%`) | ZAMS host `R1 = 0.95 Rsun`, `P_rot = 3.67 d`, `0` eRASS1 X-ray |
| MS+MS Inner-Triple Elimination | SED: `6.1–11.8 sigma` (`4.4 sigma` prior-free) | Photocenter cap `a0_max = 2.07–2.24 AU` vs `2.573 AU` (`-12.1` to `-17.8 sigma`) |

Every surviving physical model contains at least one degenerate remnant: (A) a single `1.19–1.25 Msun (ZP-consistent; 1.27 raw)` ultra-massive white dwarf (composition O-Ne vs C-O unmeasured), (B) a `~0.60+0.60 Msun` double CO white dwarf, or (C) a mixed `~0.78–0.85 Msun` WD + `0.35–0.45 Msun` M-dwarf (`Delta chi2 <= 0.5 sigma`). The tight periastron (`r_p = 0.725 AU = 156 Rsun << R_AGB ~ 600–1200 Rsun`) strongly favors triple-induced double-WD merger recoil, Kozai-Lidov pumping in a surviving triple, or an asymmetric AGB superwind kick.

## Discussion
We explicitly note two caveats: `P(M2 > 1.38 Msun) = 0%` is strictly conditional on `l = 0` (at face-on `i ~ 8°`, free-`l` astrometry+RV is prior-sensitive, though all MS+MS models in that corridor are independently killed above), and a 500x strict-AGIS paired-transit bootstrap retains a `23%` high-mass tail mitigated by the 5 AGIS-rejected pre-periastron transits. Because the target is bright (`G = 10.37`), southern circumpolar (`dec = -78.96°`), and 365 d/yr HST-observable, immediate VLT/SPHERE or GRAVITY NIR AO near `56–62 mas` apastron (`2026–2027`) directly tests the WD+M channel, one HST/COS-STIS FUV orbit tests a young cooling WD (`FUV ~ 17–18.4 AB` if aged `150–400 Myr`), and HARPS/ESPRESSO monitoring across `2029.2 +/- 0.1 yr` captures the exact `5.8–5.9 km/s` periastron plunge.

## Corrections
- **2026-12-19 (`v1.0.1`):** Harmonized the ZP-consistent `l = 0` companion mass bracket (`1.19–1.25 Msun`, clarifying that `1.27 Msun` came from raw parallax), harmonized the photocenter-dilution ceiling range (`12.1–18.0 sigma` across linear/PCHIP grids) with the updated Panel (c) figure, noted the `P_rot = 3.67 d` youth-vs-spin-up evolutionary fork (if young `< 400 Myr`, MS lifetimes disfavor the `0.6+0.6` double CO WD channel while favoring a UV-bright cooling WD; wind-accretion spin-up of an older host leaves all three channels open), and updated `repo` link to `v1.0.1`.
