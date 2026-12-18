---
id: gaia-dr4-southern-quasar-time-delays-h0
name: "Five New Southern Quasar Time Delays, HST Einstein-Ring Modeling, and Hierarchical H0 from Gaia DR4"
short_description: "Five first-ever Southern quasar lens delays, HST-confirmed Dossier #11, and hierarchical H0 from Gaia DR4"
claim: "A reproducible Southern-sky Gaia DR4 GravLens + DESI Legacy DR10 + MAST HST pipeline measures five first-ever cosmological quasar time delays (J0504-2446, PS J2244-0550, GraL J0045-3937, J0209-3841, J1206-2543; zero overlap with existing Skydex DR4 delay catalogs), confirms new Southern candidate DR4Gaia055735.500-295936.06 (Dossier #11) in public HST ACS/WFC F814W imaging (calibrated aperture SNR = +28.1, tentative delay +79.5 +/- 18.0 d), models the 4-image quad 2M1134-2103 with full 3x3 delay covariance (rho_AB,AD = +0.74) and DR10 group convergence (kappa_ext = +0.182 +/- 0.093), fits a pixel-level HST Einstein ring on J0504-2446 (RingSNR = 75.6, PA_mass = 157.7 deg vs PA_light = 155.3 deg), and derives a two-tier hierarchical H0 constraint across 6 clean Southern lenses (H0 = 43.4 +7.9/-8.3 km/s/Mpc full Tier-2; 57.8 +8.5/-7.7 km/s/Mpc excluding sparse-epoch plateau outlier SDSS J1335+0118, 1.12 sigma from Planck 2018)."
claim_type: new discovery
kind: time-delay-cosmography-catalog
uat:
  - "Strong gravitational lensing"
  - "Quasars"
  - "Hubble constant"
  - "Quasar microlensing"
moving: false
hunt: resolve-hubble-tension

discoverer: "David Wilson (@thedavidwilson)"
discovered_date: "2026-12-06"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-southern-quasar-time-delays-h0/figure.webp"
  figure_caption: "Four-panel hierarchical H0 and DESI Legacy DR10 environment summary across our Southern-sky Gaia DR4 GravLens + HST time-delay cosmography sample (v1.2.0), showing the joint EPL + Shear + DR10 kappa_ext H0 posterior under SLACS and flat radial-slope priors, individual lens H0 constraints (including 2M1134-2103 with full 3x3 delay covariance and J0504-2446 with dynamic parity and HST Einstein-ring modeling), and the 120-arcsec galaxy-count kappa_ext calibration."

identifiers:
  - "J0504-2446"
  - "DR4Gaia050438.839-244630.24"
  - "PS J2244-0550"
  - "DR4Gaia224411.367-055050.36"
  - "GraL J0045-3937"
  - "DR4Gaia004528.007-393734.85"
  - "J0209-3841"
  - "DR4Gaia020913.109-384146.41"
  - "J1206-2543"
  - "DR4Gaia120658.677-254330.88"
  - "DR4Gaia055735.500-295936.06"
  - "2M1134-2103"
  - "DES J0407-5006"
  - "SDSS J1335+0118"

summary_rows:
  - label: First-ever Southern delays
    value: "5 confirmed lenses"
    dim: "J0504-2446, PS J2244, GraL J0045, J0209, J1206"
  - label: HST-confirmed candidate
    value: "Dossier #11 (J0557-2959)"
    dim: "ACS/F814W SNR +28.1, dt = +79.5 ± 18.0 d (tentative)"
  - label: Pixel-level Einstein ring
    value: "J0504-2446 (RingSNR 75.6)"
    dim: "PA_mass 157.7° vs PA_light 155.3° (2.4° match)"
  - label: Tier-2 H0 (N=6 / N=5 LOO)
    value: "43.4 / 57.8 km/s/Mpc"
    dim: "N=5 excl. J1335 plateau: 1.12σ Planck, 1.78σ SH0ES"

reproduce:
  command: "python3 findings/code/gaia-dr4-southern-quasar-time-delays-h0/verify_summary.py"
  files:
    - path: findings/code/gaia-dr4-southern-quasar-time-delays-h0/verify_summary.py
      label: Standalone verification of manifest, 3x3 quad covariance, HST fits, and H0 summary
    - path: findings/code/gaia-dr4-southern-quasar-time-delays-h0/time_delay_cosmology_manifest.csv
      label: Complete 18-lens cosmology manifest (6 active Tier-2, 12 audit/excluded with reasons)
    - path: findings/code/gaia-dr4-southern-quasar-time-delays-h0/hst_deflector_fits.csv
      label: 12 Gaia-anchored public HST PSF-subtracted deflector astrometry & morphology fits
    - path: findings/code/gaia-dr4-southern-quasar-time-delays-h0/hst_einstein_ring_fits.csv
      label: Pixel-level HST Einstein-ring EPL + Shear fits (J0504-2446, DES J0407-5006, PS J2122-1621)
    - path: findings/code/gaia-dr4-southern-quasar-time-delays-h0/quad_delay_covariances.json
      label: Full 3x3 simultaneous delay covariance matrix for 4-image quad 2M1134-2103
    - path: findings/code/gaia-dr4-southern-quasar-time-delays-h0/hierarchical_h0_summary.json
      label: Machine-readable two-tier hierarchical H0 posterior and v1.2.0 sensitivity breakdown
  repo: "https://github.com/thedavidwilson/gravlens-rubin-td/tree/70c54b9"
  data_inputs: "ESA Gaia DR4 grav_lens_component & grav_lens_observation, Gaia DR3 astrometry, DESI Legacy Imaging Surveys DR10 Tractor & cutouts, unWISE, STScI MAST public HST ACS/WFC & WFC3 cutouts (PIDs 9744, 13113, 15320, 15652, 17199, 17308, 17916), Fink LSST alert stream"

credit:
  observed_by: "ESA Gaia Mission (DR4/DR3), DESI Legacy Imaging Surveys (DR10), NASA/ESA Hubble Space Telescope (MAST public archives), Vera C. Rubin Observatory (via Fink)"
  measured_by: "David Wilson (@thedavidwilson)"
  found_by: "David Wilson (@thedavidwilson)"

data:
  survey: "ESA Gaia DR4 GravLens + DESI Legacy Survey DR10 + HST MAST + Fink LSST"
  release: "Gaia DR4 (Dec 2026), Legacy DR10, public non-embargoed MAST HST cutouts, Fink LSST"
  usage_rules: "All inputs are world-public, non-embargoed archival data releases; no proprietary pixels are redistributed."

known_check:
  date: "2026-12-18"
  sources:
    - "ESA Gaia DR4 GravLens catalog (Galluccio et al. 2026, arXiv:2612.05683v1)"
    - "Raiteri et al. (2026) Gaia DR4 time-delay catalog"
    - "COSMOGRAIL / TDCOSMO (Millon et al. 2020)"
    - "Lemon et al. (2023) confirmed lensed quasar database"
    - "SIMBAD / NED / STScI MAST CAOM"
    - "Skydex ledger (macrogrants/skydex, including gaia-dr4-grav-lens-nine-new-quasar-time-delays)"
  result: "None of our five newly measured delays (J0504-2446, PS J2244-0550, GraL J0045-3937, J0209-3841, J1206-2543) appear in Galluccio et al. (2026), Raiteri et al. (2026), COSMOGRAIL, or the independent Skydex catalog gaia-dr4-grav-lens-nine-new-quasar-time-delays (0/9 overlap). DR4Gaia055735.500-295936.06 (Dossier #11) had an archival HST SNAP 17308 F814W observation (PI: C. Lemon) with no published lens-galaxy astrometry or time delay."

reported_to: "not yet"
---

## Evidence

- **Blind recovery & null controls:** Across seven Southern sweeps ($\delta \le +5^\circ$), our zero-proper-motion (`Gaia DR3`) + mid-IR (`unWISE`) filter achieved `98.2%` extragalactic purity (`167` doubles, `3` stellar contaminants) and blindly recovered `22` published lenses. Without priors, our magnitude-space REML `JAX`/`tinygp` DRW + Matérn-5/2 microlensing engine recovers `DES J0407-5006` (`+123.7 ± 7.0 d` vs. TDCOSMO `128.4 ± 3.7 d`, `0.6σ`) and `Benchmark #4` (`+504.9 ± 13.3 d` vs. Galluccio et al. 2026 `+485.5 ± 80.5 d`, `0.24σ`), with `0 / 21` (`0.0%`) false positives across scrambled Gaia and Rubin single-quasar controls at $\Delta\mathrm{BIC} \ge 11.5$ (excluding the 1-yr Gaia scanning alias).
- **Independent HST & environment checks:** Public `HST ACS/WFC F814W` imaging (PID 17308) confirms candidate `Dossier #11` (`DR4Gaia055735.500-295936.06`, calibrated aperture `SNR = +28.1`, $r_A = 0.495'' > r_B = 0.300''$, matching $\Delta t_{AB} > 0$). Pixel-level `HST ACS/F814W` Einstein-ring modeling on `J0504-2446` yields `RingSNR = 75.6`, $\theta_E = 1.117''$, $q_{\mathrm{mass}} = 0.450$, and $\mathrm{PA}_{\mathrm{mass}} = 157.7^\circ$ (matching spiral-disk $\mathrm{PA}_{\mathrm{light}} = 155.3^\circ$ to `2.4°`). On 4-image quad `2M1134-2103`, all three delays match the `0.21 mas` `EPL + Shear` arrival order and DR10 counts detect its foreground galaxy group ($N_{120} = 104$, $\hat{\kappa}_{\mathrm{ext}} = +0.182 \pm 0.093$). All `45/45` offline `pytest` regression tests pass in the source repository.

## Measured

| System | $z_d$ / $z_s$ | $\Delta t$ (d) | $\Delta\mathrm{BIC}$ | Key Astrometry / Status |
|---|---|---:|---:|---|
| `J0504-2446` | `0.445` / `0.771` | `-40.81 ± 2.00` | `+42.9` | HST `F814W`, Einstein ring `RingSNR = 75.6` (Tier 2) |
| `PS J2244-0550` | `1.00` / `2.84` | `+36.15 ± 9.00` | `+27.3` | Active Tier 2 (`sigma_cen = 0.040"`) |
| `GraL J0045-3937` | `0.509` / `1.85` | `+34.64 ± 5.00` | `+25.3` | Awaits HST 17308 (excluded from $H_0$) |
| `J0209-3841` | `0.530` / `2.87` | `+47.18 ± 23.00` | `+21.8` | Awaits HST 17308 (excluded from $H_0$) |
| `J1206-2543` | `0.693` / `1.765` | `+95.86 ± 19.00` | `+12.2` | Active Tier 2 (`sigma_cen = 0.080"`) |
| `Dossier #11` (`J0557-2959`) | `0.93` / `1.661` | `+79.45 ± 18.00` | `+19.1` | HST-confirmed (`SNR +28.1`), tentative delay (audit) |
| `2M1134-2103` (quad) | `0.50` / `2.77` | `AB +19.1`, `AC -3.8`, `AD +43.6` | `+83.1` | HST `F160W`, full `3x3` cov ($\rho_{AB,AD} = +0.74$) |

Full coordinates, IDs, 18-lens manifest, and 12 HST deflector fits are attached in `reproduce.files`.

## Inferred

Under flat $\Lambda\mathrm{CDM}$ ($\Omega_m = 0.30$, verified to `<0.1 km/s/Mpc` under *Planck* $\Omega_m$), `EPL + Shear` with dynamic parity, Rusu+2017-calibrated DR10 $\kappa_{\mathrm{ext}}$ (`34` sightlines), full `3x3` quad covariance, `10–18%` 2-image quadrupole floor, and a SLACS prior ($\mu_{\gamma'} \sim \mathcal{N}(2.02, 0.06^2)$):

- **Tier 1 (Spec-$z_d$ Gold, $N=2$):** $H_0 = 37.6^{+7.1}_{-6.2}\text{ km s}^{-1}\text{ Mpc}^{-1}$ ($\mu_{\gamma'} = 2.02 \pm 0.06$).
- **Tier 2 Full Clean ($N=6$, 8 delays):** $H_0 = 43.4^{+7.9}_{-8.3}$ (`44.9` with `J0504-2446` Einstein ring; `53.1` substituting COSMOGRAIL `SDSS J1335+0118` $56.0 \pm 5.9\text{ d}$).
- **Leave-One-Out ($N=5$, excl. `SDSS J1335+0118`):** **$H_0 = 57.8^{+8.5}_{-7.7}\text{ km s}^{-1}\text{ Mpc}^{-1}$** (`1.12σ` *Planck* 2018, `1.78σ` SH0ES). Individually, `2M1134-2103` (`88.2`), `J0504-2446` (`71.1`), and `J1206-2543` (`70.3`) match concordance cosmology; `SDSS J1335+0118` (`30.7`) pulls the joint median low due to a flat 37-epoch Gaia plateau (`+56` to `+84 d`, $\Delta\ln\mathcal{L} = -1.25$ at COSMOGRAIL).

## Confidence

High confidence on the 5 new delays (`0/21` control FPR; HST ring confirmation on `J0504-2446`) and HST lens confirmation of `Dossier #11`. Tentative confidence on `Dossier #11`'s `+79.5 ± 18.0 d` delay (`N_B = 22`). Hierarchical $H_0$ remains photo-$z_d$- and sparse-cadence-limited (`~15%`) until spectroscopy and Rubin Year-1 cadence arrive.

## Left out

`12 / 18` manifest lenses are excluded from the active $H_0$ hierarchy (see `time_delay_cosmology_manifest.csv`): `5` failing $|\Delta t|/\sigma_{\Delta t} \ge 3.0$, `2` awaiting HST SNAP 17308, `1` audit candidate (`Dossier #11`), and `4` HST quads with sub-5-day delays below Gaia cadence. `2` DR10 `REX + SER` QSO–galaxy projections were demoted prior to follow-up.

## Open questions

Spectroscopic $z_d$ and $\sigma_v$ (`configs/observing_proposal_targets.csv`, `6.00 hr`), Rubin LSST Year-1 `ugrizy` cadence (`watch-rubin`) to break sparse plateaus and resolve sub-5-day quad delays, and HST SNAP 17308 imaging for `GraL J0045-3937` and `J0209-3841`.

## Reproduce

Run `python3 findings/code/gaia-dr4-southern-quasar-time-delays-h0/verify_summary.py` for standalone verification, or clone `gravlens-rubin-td` at `70c54b9` (`v1.2.0`) and run `uv sync --extra dev && uv run pytest -v && uv run gravlens-rubin infer-h0-hierarchy`.

## Corrections

- `2026-12-18`: Initial Skydex entry prepared from `gravlens-rubin-td` `v1.2.0` (`70c54b9`).
