---
id: roman-j100021p023004-transient
name: Roman J100021.84+023004.0
short_description: Off-nuclear COSMOS supernova candidate 0.30" from a z=0.515 galaxy in Roman F062/F158 and Rubin alerts
claim: 'Candidate off-nuclear supernova in the COSMOS field: a stationary point source appearing on 2026-12-08 across two Roman WFI detectors (WFI06 and WFI09) at 0.30 arcsec W-NW (1.9 kpc projected) from the centre of galaxy COSMOS2020 1141946 (z_phot = 0.515 across Classic, Farmer, and COSMOS2015). Gained flux relative to the flat 2026-10-24 and 2026-11-12 host baseline is 446.6 +/- 41.2 nJy (10.8 sigma, AB 24.78) in F062 and 337.9 +/- 62.4 nJy (5.4 sigma, AB 25.08) in F158. Independently detected by Vera C. Rubin Observatory as ANTARES locus ANT2026p64rknh2uphj (12 alerts from 2026-12-06 to 12-09 in g and r; g = 24.19, r = 24.07; stationary < 0.0074 arcsec/hr). Not on TNS (Fink mirror) or Skydex; 18/18 predecessor latent checks PASS_CLEAN. At z = 0.515 its rest-frame absolute magnitude is M_B ~ -17.6 to -18.3 (inferred), consistent with a normal core-collapse or rising Type Ia supernova.'
claim_type: joint Rubin/ANTARES and Roman WFI discovery of an unreported supernova candidate
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  figure: findings/assets/roman-j100021p023004-transient/summary_figure.webp
  cutouts:
  - src: findings/assets/roman-j100021p023004-transient/f062_2026-10-24.webp
    label: 2026-10-24 · F062, median of 4 exposures (N up, E left)
  - src: findings/assets/roman-j100021p023004-transient/f062_2026-11-12.webp
    label: 2026-11-12 · F062, 1 exposure (WFI06)
  - src: findings/assets/roman-j100021p023004-transient/f062_2026-12-08.webp
    label: 2026-12-08 · F062, median of 3 exposures on WFI06 & WFI09
  - src: findings/assets/roman-j100021p023004-transient/f062_diff.webp
    label: F062 · 2026-12-08 minus earlier dates (10.2σ point source)
  - src: findings/assets/roman-j100021p023004-transient/f158_2026-10-24.webp
    label: 2026-10-24 · F158, median of 4 exposures
  - src: findings/assets/roman-j100021p023004-transient/f158_2026-11-12.webp
    label: 2026-11-12 · F158, 1 exposure (WFI06)
  - src: findings/assets/roman-j100021p023004-transient/f158_2026-12-08.webp
    label: 2026-12-08 · F158, median of 3 exposures on WFI06 & WFI09
  - src: findings/assets/roman-j100021p023004-transient/f158_diff.webp
    label: F158 · 2026-12-08 minus earlier dates (5.4σ NIR detection)
  cutout_label: Roman WFI (WFI06 & WFI09) · north up, east left · linear stretch per filter · host galaxy COSMOS2020 1141946 (z_phot = 0.515) lies 0.30" east
  fov_arcsec: 6.7
  scale_label: 1" (9 Roman pixels)
coords:
  ra_deg: 150.091007
  dec_deg: 2.501109
  epoch_mjd: 61382.12
identifiers:
- ANTARES ANT2026p64rknh2uphj
- ICRS 150.091007 +2.501109
summary_rows:
- label: gained flux
  value: AB 24.78 ± 0.10 (F062), 25.08 ± 0.20 (F158)
  dim: 447 ± 41 nJy (10.8σ) and 338 ± 62 nJy (5.4σ) vs combined Oct+Nov host baseline
- label: before
  value: flat host baseline (Oct 24 & Nov 12)
  dim: 'F062: 387 ± 34 vs 423 ± 52 nJy (0.6σ); F158: 1092 ± 54 vs 1084 ± 84 nJy (0.1σ)'
- label: detections
  value: 2 filters, 2 detectors (WFI06, WFI09), 6 exposures
  dim: '18/18 predecessor latent checks PASS_CLEAN (brightest within 8 px: AB 24.39)'
- label: Rubin alerts
  value: ANT2026p64rknh2uphj (12 alerts, 3.03 d)
  dim: '2026-12-06 to 12-09: g = 24.19 ± 0.10, r = 24.07 ± 0.09; drift < 0.0074"/hr (2σ)'
- label: host galaxy
  value: COSMOS2020 1141946 (0.30" E-SE, z_phot = 0.515)
  dim: projected offset 1.9 kpc; log(M*/Msun) = 9.14; r = 23.05, i = 22.65; no X-ray/radio
- label: class
  value: supernova candidate (inferred)
  dim: M_B ~ -17.6 to -18.3 at z = 0.515; off-nuclear by 0.30" (clean zero-residual diff)
viewer_data:
  export_pill: Off-nuclear COSMOS transient 0.30" from z=0.515 galaxy · 10.8σ F062 & 5.4σ F158 · 12 Rubin alerts
  plot:
    mode: spectrum
    x_label: Filter pivot wavelength (micron)
    y_label: Transient gained / difference flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: Roman F062, F158 gained (Dec 8 - Oct/Nov)
      color: '#dc2626'
      style: points
      points:
      - - 0.62
        - 446.6
        - 41.2
      - - 1.577
        - 337.9
        - 62.4
    - label: Rubin g, r difference (ANTARES), 2026-12-08
      color: '#2563eb'
      style: points
      points:
      - - 0.483
        - 764.4
        - 70.8
      - - 0.622
        - 856.5
        - 78.4
reproduce:
  command: sh findings/code/roman-j100021p023004-transient/run_all.sh
  files:
  - path: findings/code/roman-j100021p023004-transient/forced_summary.csv
    label: Per-epoch calibrated 0.2" forced photometry in F062 and F158
  - path: findings/code/roman-j100021p023004-transient/forced_exposures.csv
    label: Per-exposure measurements across all 18 exposures (WFI05, WFI06, WFI09)
  - path: findings/code/roman-j100021p023004-transient/rubin_nightly.csv
    label: Nightly weighted Rubin g and r difference fluxes from ANTARES
  - path: findings/code/roman-j100021p023004-transient/sncosmo_fits.json
    label: Joint Rubin+Roman sncosmo supernova template fit grid
  - path: findings/code/roman-j100021p023004-transient/vetting_controls_bundle.txt
    label: Frozen RULES.md, R1 cutflow, 18-pair latent check, injections & IRSA host catalogs
  - path: findings/code/roman-j100021p023004-transient/run_all.sh
    label: End-to-end command sequence
  - path: findings/code/roman-j100021p023004-transient/roman_wfi_lib.py
    label: Exact WCS coverage and HTTP range-read library for Roman L2 _cal.asdf
  - path: findings/code/roman-j100021p023004-transient/02b_antares_young2026_complete.py
    label: Untruncated young-2026 NOIRLab ANTARES cone sweep over COSMOS & EDFS
  - path: findings/code/roman-j100021p023004-transient/03_roman_l2_photometry.py
    label: Forced L2 photometry, ±30" displaced sky controls & PSF injections
  - path: findings/code/roman-j100021p023004-transient/04_fit_sn_and_vet.py
    label: Rubin+Roman light-curve extraction, sncosmo fitting & cross-validation
  repo: null
  data_inputs: Roman WFI commissioning program 1049 (COSMOS; 2026-10-24, 2026-11-12, 2026-12-08; F062 & F158 L2 _cal.asdf, _wcs.asdf, L4 _cat.parquet from anonymous public bucket s3://stpubdata/roman/public/1049/). Rubin/LSST alerts from NOIRLab ANTARES public API. Host catalogs from NASA/IPAC IRSA TAP.
credit:
  observed_by: Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1049 'RAPID CAR-198 Implementation' (PI Jacob Jencson; STScI/MAST public release); Vera C. Rubin Observatory alert stream served by NOIRLab ANTARES.
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with agy (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning program 1049 (COSMOS) + Vera C. Rubin Observatory (ANTARES)
  release: First public commissioning release (December 2026)
  usage_rules: Public non-proprietary Roman L2/L4 products and public NOIRLab ANTARES alert records.
known_check:
  date: '2026-12-13'
  sources:
  - 'NOIRLab ANTARES broker (2026-12-13): locus ANT2026p64rknh2uphj at (150.091007, +2.501109), 12 alert detections in g and r from 2026-12-06 07:08 UT to 2026-12-09 07:57 UT (brightest r=23.99, g=24.19). Tagged in_LSSTDDF, lsst_scimma_quality_transient, young_rubin_transients.'
  - 'Transient Name Server via Fink public mirror (2026-12-13; 82,443 objects; control AT 2026amvp at 0.0"): 0 matches within 60". Direct TNS API refuses scripted requests.'
  - 'Skydex live position index (commit 214c31f, 2026-12-12): 0 entries within 15".'
  - 'IRSA COSMOS2020 Classic (1141946), Farmer (383835), COSMOS2015 (791375), NED (COSMOS 2345629), Chandra COSMOS-Legacy, VLA 3 GHz (6" cones, 2026-12-13): host galaxy at 0.303" E-SE (PA 100.3°), z_phot = 0.5158 (Classic LePhare), 0.5144 (Classic EAZY), 0.5040 (Farmer LePhare), 0.523 (COSMOS2015), log(M*/Msun) = 9.14, HSC r = 23.05, i = 22.65, H = 22.16; 0 Chandra X-ray and 0 VLA 3 GHz sources.'
  - '58-source multi-archive cross-validation & 12-archive coverage check (2026-12-13, all positive controls passed): 0 Milliquas/Quaia/BZCAT QSOs, 0 AAVSO VSX variables, 0 Gaia DR3/DR4 stars, 0 ALERCE ZTF alerts, 0 Fink LSST rows, 0 eROSITA DR1 X-ray sources; 1 matching ALERCE LSST alert object from 2026-12-06.'
  - 'JPL Small-Body Identification from Roman L2 (Horizons -211 at 1,178,613 km, 2026-12-08 03:00 UT, ±0.25 deg box, control passed): 29 known asteroids in box, nearest 186.50" away. Stationary over 3.03 days in 12 Rubin alerts (< 0.0074"/hr, 2σ).'
  - 'Release-wide predecessor persistence (latent) check (2026-12-13): 18/18 predecessor exposure pairs checked across WFI06 & WFI09 (including all intra-visit exposures): 0 fails, 0 missing L4 files, brightest source within 8 px is AB 24.39 -> PASS_CLEAN.'
  result: Not on TNS (Fink mirror) and no Skydex entry. Public in the Rubin/ANTARES stream from 2026-12-06; Roman WFI 0.11"/px imaging uniquely resolves its 0.30" off-nuclear offset from the host galaxy core and adds pre-event baselines plus F158 NIR flux.
reported_to: not yet
---

## Evidence
- **How it was found.** Found in our pre-registered untruncated young-2026 NOIRLab ANTARES × Roman WFI COSMOS search (`RULES.md` frozen `2026-12-12T14:42Z` with pre-unblinding amendments AM1–AM3), which recovered **4/4 (100%)** blind positive controls (`AT 2026amau`, `AT 2026akgk`, `PR 544`, `PR 551`) with **0/456 (0.0%)** false detections at `>= 5σ` in `±30"` displaced sky controls. Because the transient sits only `0.30"` W-NW of its host galaxy core, Roman's catalogue-only search missed it as a blend; joint ANTARES + Roman L2 forced pixel photometry recovers it cleanly.
- **Two filters, two detectors, flat pre-event host baseline.** Across `2026-10-24` (`4` exposures on `WFI05/06/09`) and `2026-11-12` (`1` exposure on `WFI06`), the `0.20"` aperture flux at `(150.091007, +2.501109)` (sampling the western wing of host galaxy `COSMOS2020 1141946`) is completely steady: `387.3 ± 34.2` vs `423.1 ± 52.3 nJy` (`0.57σ`) in `F062`, and `1091.5 ± 54.2` vs `1083.8 ± 83.9 nJy` (`0.08σ`) in `F158`. On `2026-12-08` (`3` exposures per filter across **two detectors**, `WFI06` and `WFI09`), it brightens to `844.8 ± 29.1 nJy` in `F062` (gained **`+446.6 ± 41.2 nJy`, `10.8σ`**, `AB 24.78 ± 0.10` vs combined Oct+Nov baseline; `+457.5 ± 44.9 nJy`, `10.2σ` vs Oct 24 alone) and `1427.1 ± 42.8 nJy` in `F158` (gained **`+337.9 ± 62.4 nJy`, `5.4σ`**, `AB 25.08 ± 0.20`).
- **Clean off-nuclear point source, zero host residual, zero latents.** North-up difference cutouts (`2026-12-08` minus earlier epochs) reveal a single razor-sharp point source centered at the Rubin position (`diff_peak_sn = 13.8` in `F062`, `5.7` in `F158`, centroid offset `0.11"`), cleanly displaced `0.30–0.35"` W-NW of the host galaxy core (`PA = 280°`) with zero dipole residual. All **18/18** predecessor-exposure persistence pairs across `WFI06` & `WFI09` pass `PASS_CLEAN` (`0` fails; brightest predecessor within 8 px is `AB 24.39`).
- **Independent Rubin/LSST confirmation.** ANTARES locus `ANT2026p64rknh2uphj` records 12 alerts over `3.03 d` (`2026-12-06` to `12-09`) in `g` and `r` (`g = 24.19 ± 0.10`, `r = 24.07 ± 0.09` on Dec 8), stationary to `< 0.0074"/hr` (`2σ`), ruling out a Solar System mover.

## Measured
Calibrated `0.20"` aperture forced photometry across all three Roman program 1049 epochs (nJy; aperture includes western wing of host `COSMOS2020 1141946` 0.30" east):

| Filter | 2026-10-24 (4 exp) | 2026-11-12 (1 exp) | Combined Pre-Event | 2026-12-08 (3 exp, WFI06/09) | Gained (nJy) | Gained (AB) |
|---|---|---|---|---|---|---|
| F062 | 387.3 ± 34.2 | 423.1 ± 52.3 | 398.2 ± 28.6 | 844.8 ± 29.1 | **446.6 ± 41.2 (10.8σ)** | 24.78 ± 0.10 |
| F158 | 1091.5 ± 54.2 | 1083.8 ± 83.9 | 1089.2 ± 45.5 | 1427.1 ± 42.8 | **337.9 ± 62.4 (5.4σ)** | 25.08 ± 0.20 |

- **Color of gained Roman flux:** `F062 − F158 = −0.30 ± 0.22 AB`.
- **Rubin/LSST nightly difference photometry (`ANT2026p64rknh2uphj`, ANTARES):** `2026-12-06`: `r = 23.99 ± 0.19` (1 pt); `2026-12-07`: `g = 24.35 ± 0.13` (2 pts); `2026-12-08`: `g = 24.19 ± 0.10` (3 pts), `r = 24.07 ± 0.09` (4 pts); `2026-12-09`: `g = 24.47 ± 0.13` (2 pts). Note the ~0.7 mag offset between Rubin `r` (`24.07`) and Roman gained `F062` (`24.78`) likely reflects small aperture wing loss near the steep host gradient (`0.30"` offset) or Rubin template subtraction differences; the Roman `0.40"` gained `F062` flux is `+593 ± 81 nJy` (`AB 24.47`), closer to Rubin `r`.
- **Host galaxy (`COSMOS2020 Classic 1141946` / `Farmer 383835` / `COSMOS2015 791375`):** `0.303"` E-SE (`PA = 100.3°`), `HSC r = 23.05`, `i = 22.65`, `UVISTA J = 22.27`, `H = 22.16`, `Ks = 22.07`, `HST ACS F814W = 22.81`; photometric redshift `0.5158` (`0.503–0.529`, Classic LePhare), `0.5144` (Classic EAZY), `0.5040` (Farmer LePhare), `0.523` (COSMOS2015); `log(M*/Msun) = 9.14`; no Chandra X-ray or VLA 3 GHz radio source. Galactic reddening `E(B-V) = 0.015`.

## Inferred
- **Host-associated off-nuclear supernova:** At `0.303"` from an `i = 22.65` galaxy, chance alignment probability is `< 0.1%`, strongly associating the transient with `COSMOS2020 1141946` at `z_phot ≈ 0.515` (`1.9 kpc` projected offset, ruling out nuclear AGN variability).
- **Luminosity & class:** At `z = 0.515` (distance modulus `μ = 42.34`), the gained `F062` (`AB 24.47–24.78`) and Rubin `r` (`AB 24.07`, rest-frame ~`4100 Å`) fluxes correspond to rest-frame `M_B ≈ −17.6 to −18.3`, typical of a normal core-collapse (Type II/Ibc) supernova or a young rising/dust-reddened Type Ia supernova. Joint `sncosmo` fitting with only `g, r, F062, F158` on one Roman date does not uniquely distinguish SN subtypes (`Type IIn/Ia/Ibc/IIP` all yield `chi2/dof ~ 3.0–4.6`).

## Confidence
- Real, stationary, newly appearing off-nuclear point source on `2026-12-08`: **high** (`10.8σ` in `F062` and `5.4σ` in `F158` across `WFI06` and `WFI09`, flat 2-epoch pre-event baseline, `18/18` clean latent checks, independent 12-alert Rubin detection over 3.03 d).
- Host association (`z_phot = 0.515`): **high** (`0.30"` offset, `< 0.1%` chance alignment).
- Supernova subtype: **unknown** (one Roman epoch, no spectrum).

## Left out
- Single Roman detection date (`2026-12-08`) and no spectrum; photometric host redshift only (`z_phot = 0.515`).
- The `0.4–0.7 mag` difference between Rubin `r` (`24.07`) and Roman `0.20"` gained `F062` (`24.78`; `0.40"` gained `24.47`) was not re-measured on the raw Rubin difference pixels.
- Direct TNS API refuses scripted requests (checked via Fink mirror with `AT 2026amvp` control).

## Open questions
- How does the light curve evolve in later Roman and Rubin visits (peak brightness and decline rate)?
- Can spectroscopy confirm the host redshift (`z ≈ 0.515`) and supernova subtype?

## Reproduce
All scripts, per-exposure tables, and bundled logs live in `findings/code/roman-j100021p023004-transient/`. Run `sh findings/code/roman-j100021p023004-transient/run_all.sh` with Python 3.12 (`numpy`, `scipy`, `pandas`, `pyarrow`, `asdf`, `gwcs`, `astropy`, `sncosmo`, `antares-client`, `matplotlib`, `pillow`).
