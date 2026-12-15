---
id: gaia-dr4-unbound-halo-runaway-stars
name: "Gaia DR4 Full-Sky Unbound Runaway Star Sweep: 3 Unreported Metal-Poor Halo Giants"
batch_count: 3
short_description: "Full-sky Gaia DR4 sweep shows 99.84% parallax-bias collapse and finds 3 unreported unbound halo-giant candidates"
claim: >-
  A full-sky 6D kinematic sweep of ESA Gaia DR4 (gaiadr4.gaia_source) across 32,330 high-velocity
  pre-selected stars (26,706 passing strict DR4 photometric, astrometric, and RVS quality cuts;
  13/13 positive HVS/runaway controls recovered) demonstrates that applying Gaia DR4's per-source
  tentative_parallax_bias (median -0.059 mas, sign empirically verified on 1,000 Gaia DR4 AGNs)
  collapses 99.84% of apparent unbound stars (7,534 -> 12 with P_zp >= 0.80). Forensic DR3/DR4,
  all_source_rvs epoch-consistency, and ap_rvs vetting rejects 10/12 ZP survivors (including a
  combined-CCF A-star alias, Gaia DR4 2004993542424302464, caught by blind clean-room refereeing),
  leaving two unreported Tier-1 unbound metal-poor halo giants (Gaia DR4 5702846138134737152,
  v_gc = 556.4 +/- 45.4 km/s, P_zp = 0.814, [M/H] = -1.68, [alpha/Fe] = +0.43, unbound across all
  four distance estimators; and Gaia DR4 6319177312362752384, v_gc = 645.4 +/- 48.7 km/s, P_zp = 0.918,
  [M/H] = -1.84, with a 14.5-sigma DR3-to-DR4 proper-motion shift requiring binary follow-up) plus one
  Tier-2 Galactic-Center-passing halo giant (Gaia DR4 6036514244636913408, v_gc = 636.6 +/- 56.8 km/s,
  P_zp = 0.547, d_min_GC = 1.33 kpc at t = -4.0 Myr, clean RUWE = 0.997). All three are bound in a
  heavy Milky Way halo (P_heavy = 0.21-0.47) and require ground-based spectroscopic confirmation.
claim_type: new discovery
kind: hypervelocity-star-candidate
moving: false
known_host: false
hunt: galactic-centre-cluster-hvs
discoverer: "Ricardo Pinho (@rpinho)"
discovered_date: "2026-12-15"
viewer: figure
images:
  cutout: null
  fov_arcsec: 60
  survey: auto
  blink_surveys: []
  figure: "findings/assets/gaia-dr4-unbound-halo-runaway-stars/figure.webp"
  figure_caption: >-
    Top: Galactocentric speed vs. radius for 25,471 clean ZP-corrected Gaia DR4 6D stars, 13 positive
    controls (12/12 unbound HVS recall + bound PG 1610+062), and the three surviving unreported
    metal-poor halo-giant candidates against default, 200 kpc truncated, and heavy Milky Way escape
    velocity curves. Bottom: Face-on (X, Y) and edge-on (X, Z) 3D DOP853 backward orbits (0 to -35 Myr)
    comparing S5-HVS1 (control tracing to 0.06 kpc of Sgr A*) with the three unreported candidates.
coords:
  ra_deg: 128.384398
  dec_deg: -22.377608
  epoch_mjd: null
identifiers:
  - "Gaia DR4 5702846138134737152"
  - "Gaia DR4 6319177312362752384"
  - "Gaia DR4 6036514244636913408"
  - "doi:10.5281/zenodo.25243620"
summary_rows:
  - label: "Full-sky Gaia DR4 sweep"
    value: "32,330 -> 26,706 clean -> 12 ZP survivors"
    dim: "99.84% collapse (7,534 -> 12) after subtracting tentative_parallax_bias (median -0.059 mas)"
  - label: "Positive controls"
    value: "13/13 recovered (12/12 unbound HVS)"
    dim: "S5-HVS1 to 0.06 kpc of Sgr A*; HVS3 to LMC; PG 1610+062 bound"
  - label: "Lead Tier-1 (5702846138134737152)"
    value: "556.4 +/- 45.4 km/s · P_zp = 0.814"
    dim: "P_200 = 0.996 · P_hvy = 0.315 · [M/H] = -1.68, [a/Fe] = +0.43 · DR3/DR4 agree <1.1s · ipd_harm = 1.051"
  - label: "Tier-1 binary-suspect (6319177312362752384)"
    value: "645.4 +/- 48.7 km/s · P_zp = 0.918"
    dim: "P_200 = 0.997 · P_hvy = 0.474 · [M/H] = -1.84, [a/Fe] = +0.65 · 14.5s DR3->DR4 pm shift (bound in DR3)"
  - label: "Tier-2 GC-passing (6036514244636913408)"
    value: "636.6 +/- 56.8 km/s · P_zp = 0.547"
    dim: "d_min_GC = 1.33 kpc at -4.0 Myr · RUWE = 0.997, excess_noise = 0 · [M/H] = -1.41, [a/Fe] = +0.56"
  - label: "Blind referee rejection"
    value: "DR4 2004993542424302464 dropped"
    dim: "Caught as combined-CCF RVS alias (rv_median_robust = -18.3 km/s, rv_mad = 360.1 km/s)"
reproduce:
  command: "pytest -v && python src/make_plots.py"
  files: []
  repo: "https://github.com/rpinho/gaia-dr4-runaway-stars-2026"
  data_inputs: "ESA Gaia DR4 TAP (gaiadr4.gaia_source, all_source_rvs, ap_xp, ap_rvs, nss_*, vari_*), Gaia DR3, Harvard SIMBAD/VizieR mirrors"
credit:
  observed_by: "ESA Gaia Mission (DR4 and DR3)"
  discovered_by: "Ricardo Pinho (@rpinho)"
  measured_by: "Ricardo Pinho (@rpinho), with AI agents (Antigravity / Gemini)"
data:
  survey: "ESA Gaia DR4"
  release: "Gaia DR4 (2026-12-02) + Gaia DR3 cross-check"
  usage_rules: "Public archive data (ESA Gaia Archive, Harvard SIMBAD/VizieR)"
known_check:
  date: "2026-12-15"
  sources:
    - "Harvard SIMBAD TAP (10 arcsec cone; CDS Strasbourg returned HTTP 404)"
    - "Harvard VizieR (14 published HVS/runaway catalogs at 10 arcsec + all J/* catalogs at 2 arcsec)"
    - "arXiv API (exact 19-digit source_id)"
    - "macrogrants/skydex (findings/ and PRs)"
  result: "Zero matches for all three surviving candidates (5702846138134737152, 6319177312362752384, 6036514244636913408) across all checked catalogs on 2026-12-15."
reported_to: "Zenodo, DOI 10.5281/zenodo.25243620"
---

## Evidence

- **Full-Sky Gaia DR4 Sweep & Parallax-Bias Collapse:** We sharded 100% of `gaiadr4.gaia_source` across all 12 base HEALPix `source_id` ranges (`32,330` pre-selected high-velocity stars; `26,706` surviving strict photometric, astrometric, and RVS quality cuts; `25,471` entering 2,000-draw full-covariance Monte Carlo). Empirically verifying the sign of `tentative_parallax_bias` on 1,000 Gaia DR4 AGNs (`median(plx - bias) = -0.0054 mas` vs `-0.1167 mas` for `+`), subtracting `tentative_parallax_bias` collapses `7,534` apparent raw-parallax HVSs (`P >= 0.80`) down to **12** ZP-corrected survivors (`99.84%` collapse) plus **5** borderline stars (`0.50 <= P_zp < 0.80`).
- **Positive Controls (13/13 recovered):** All 13 benchmark HVS/runaway stars are recovered in `gaiadr4.gaia_source` with 12/12 unbound HVS recall (`S5-HVS1` traced to `0.06 kpc` of Sgr A*, `HVS3` to the LMC, `PG 1610+062` correctly recovered as bound at `312.5 km/s`). Independent `astropy.coordinates.Galactocentric` verification agrees to `0.0000 kpc` and `0.000 km/s`.
- **Forensic Artifact Rejection (10/12 ZP survivors eliminated):** Cross-checking `gaiadr3.gaia_source`, `gaiadr4.all_source_rvs`, `gaiadr4.ap_xp`, `gaiadr4.ap_rvs`, `gaiadr4.nss_*`, and SIMBAD eliminated 10 of the 12 `P_zp >= 0.80` stars — including an A-star combined-CCF RVS alias (`Gaia DR4 2004993542424302464`, `rv_median_robust = -18.3 km/s`, `rv_mad = 360.1 km/s`, 27/33 transits rejected) caught during our independent blind clean-room referee audit and now automatically gated by `is_rvs_epoch_artifact` in `src/vet_survivors.py`.

## Surviving Unreported Candidates

| Gaia DR4 `source_id` | RA, Dec (deg) | `G` | `[M/H]` / `[a/Fe]` (`ap_rvs`) | `d_zp` / `d_gsp` (kpc) | `RV_DR4` / `RV_rob` (km/s) | `v_gc,zp` (km/s) | `P_zp` (`P_200` / `P_hvy`) | Caveats & Orbit |
|---|---|---:|---|---:|---:|---:|---:|---|
| **`5702846138134737152`** *(Tier-1, strongest)* | 128.3844, -22.3776 | 13.98 | -1.68 / +0.43 | 6.53 / 6.82 | +16.5 +/- 1.8 / +16.6 | **556.4 +/- 45.4** | **0.814** (0.996 / 0.315) | DR3/DR4 agree `<1.1s`; unbound across all 4 distance estimators; `ipd_gof_harmonic_amplitude = 1.051`, `ruwe = 1.26` |
| **`6319177312362752384`** *(Tier-1, binary-suspect)* | 229.6502, -10.0835 | 13.89 | -1.84 / +0.65 | 3.83 / 4.20 | +137.2 +/- 2.6 / +140.6 | **645.4 +/- 48.7** | **0.918** (0.997 / 0.474) | `14.5s` DR3->DR4 pm shift & `3.2s` plx drop (bound in DR3 at `525 km/s`); needs binary/RV follow-up |
| **`6036514244636913408`** *(Tier-2, GC-passing)* | 241.8930, -32.6588 | 14.04 | -1.41 / +0.56 | 7.26 / 7.60 | -290.0 +/- 2.2 / -288.6 | **636.6 +/- 56.8** | **0.547** (0.893 / 0.205) | Clean astrometry (`ruwe = 0.997`, `excess_noise = 0`); passes within **`1.33 kpc` of Sgr A\*** at `t = -4.0 Myr` |

## Limitations & Follow-Up

- **Halo-mass sensitivity:** All three candidates are unbound in our default Milky Way potential (`v_esc(R_sun, inf) = 559.2 km/s`) and 200 kpc truncated potential (`P_200 = 0.89–1.00`), but fall below `P = 0.50` in our Heavy Halo potential (`v_esc(R_sun, inf) = 623.6 km/s`; `P_heavy = 0.205–0.474`).
- **Halo chemistry:** All three are metal-poor, alpha-enhanced giants (`[M/H] = -1.84` to `-1.41`, `[alpha/Fe] = +0.43` to `+0.65`), pointing to an old Galactic halo, accreted-stream, or globular-cluster / Galactic-Center origin rather than young Galactic-disk ejections.
- **Required follow-up:** Multi-epoch ground-based spectroscopy (for spectrophotometric distances and binary RV monitoring, especially for `6319177312362752384` and `5702846138134737152`) to confirm true unbound status.
- Full code, data, 10/10 passing pytest suite, and blind clean-room referee report (`REFEREE.md`): [rpinho/gaia-dr4-runaway-stars-2026](https://github.com/rpinho/gaia-dr4-runaway-stars-2026) · Zenodo DOI [10.5281/zenodo.25243620](https://doi.org/10.5281/zenodo.25243620).
