---
id: spherex-hephaistos
name: Project Hephaistos A-J (SPHEREx + Multi-Archive)
batch_count: 10
short_description: "SPHEREx <5 μm & 293 archival queries resolve Candidate B as an AGN (+8.9σ); Candidate F stays unresolved at 12–22 μm"
subtitle: "SPHEREx DR1/QR3 · B: +8.9σ D6 / 514 mas E AGN · F: 15.7 mas null, Atlas W3 p=0.309 · 293 archive checks"
claim: "NASA SPHEREx DR1/QR3 (0.75-5.0 um) forced-ePSF spectrophotometry, sub-pixel differential astrometry, and 293 multi-archive queries across all 10 Project Hephaistos M-dwarf Dyson-sphere candidates (A-J) detect <5 um contamination in A, B, D, E, and G (led by Candidate B at +8.9 sigma D6 excess and 514.0 mas eastward shift toward RACS radio AGN J0356), show C is photospheric below 5 um, and establish that Candidate F (with H, I, and J) remains genuinely unresolved at 12-22 um after forward ePSF injection, coupled Tractor W3/W4 coefficients, and AllWISE Atlas rotation controls."
claim_type: multi-archive vetting
status: candidate
kind: technosignature-vetting
moving: false
discoverer: Ricardo Pinho (@rpinho)
discovered_date: '2026-12-10'
viewer: data-plot
identifiers:
- Gaia DR4 3496509309189181184
- Gaia DR4 4843191593270342656
- Gaia DR4 4649396037451459712
- Gaia DR4 2660349163149053824
- Gaia DR4 3190232820489766656
- Gaia DR4 2956570141274256512
- Gaia DR4 2644370304260053376
- Gaia DR4 2437221214075471744
- Gaia DR4 3854090071297359616
- Gaia DR4 651765552072217216
images:
  cutouts:
  - src: findings/assets/spherex-hephaistos/B_lsdr10.webp
    label: 'Candidate B (Gaia DR4 4843191593270342656) · Legacy DR10 · +8.9σ D6 / 514 mas E AGN'
  - src: findings/assets/spherex-hephaistos/F_lsdr10.webp
    label: 'Candidate F (Gaia DR4 2956570141274256512) · Legacy DR10 · Photospheric <5 μm, W3/W4 unresolved'
  fov_arcsec: 25.2
  scale_label: '5" (25.2" Legacy DR10 FOV, N up, E left)'
summary_rows:
- label: sample
  value: 10 Hephaistos (A-J) + 13 controls
  dim: 10 Gaia DR4 M-dwarf nulls · 1 debris + 2 PAH ctrls
- label: candidate B
  value: '+187.3 uJy (+8.9σ) D6 · 514.0 mas E'
  dim: 6.45σ w/ 50 mas floor · toward RACS AGN (2.01-3.94 mJy)
- label: candidate F
  value: '15.7 mas null · Atlas W3 p=0.309'
  dim: injection predicts 104.7-178.5 mas · W4 p=0.210
- label: A, D, E, G
  value: <5 μm contamination (varying strength)
  dim: A 108.4 mas (2.07σ floor) · D/E JWST · G VLBI AGN
- label: archive sweep
  value: 293 queries (276 ok, 17 errors)
  dim: MAST JWST 10" counts = 0 for F/H/I/J vs 27 for D
viewer_data:
  export_pill: 'Hephaistos B: +8.9σ / 514 mas AGN · F: 15.7 mas null, 12-22 μm unresolved'
  plot:
    mode: scatter
    title: 'Project Hephaistos A-J vs 10 Gaia DR4 Negative Controls (SPHEREx D6 S/N vs Chromatic Shift)'
    x_label: 'SPHEREx D6 (4.42-5.02 um) Excess S/N (BT-Settl Av-fitted)'
    y_label: 'SPHEREx Chromatic Shift D56 - D23 (mas)'
    x_min: -1.3
    x_max: 10.2
    y_min: -20.0
    y_max: 565.0
    x_ref: 0.0
    y_ref: 0.0
    legend_pos: top-left
    annotations:
    - x: 8.7
      y: 478.0
      text: 'B: AGN (+8.9σ, 514 mas E)'
      align: right
      color: '#dc2626'
    - x: 3.4
      y: 245.0
      text: 'G: VLBI AGN (+3.4σ, 219 mas)'
      align: center
      color: '#2563eb'
    - x: 6.4
      y: 55.0
      text: 'D (JWST gal.)'
      align: center
      color: '#2563eb'
    - x: 5.4
      y: 96.0
      text: 'E (JWST gal.)'
      align: center
      color: '#2563eb'
    - x: 0.4
      y: 132.0
      text: 'A (108 mas)'
      align: left
      color: '#2563eb'
    - x: 1.5
      y: -6.0
      text: 'F: unresolved 12-22 μm (+1.5σ, 15.7 mas)'
      align: left
      color: '#d97706'
    - x: 1.3
      y: 304.0
      text: 'NegCtrl_07 max (283 mas)'
      align: left
      color: '#64748b'
    series:
    - label: 'Candidate B (AGN resolved: +8.9σ D6, 514 mas E)'
      color: '#dc2626'
      style: points
      points:
      - [8.9, 514.0]
    - label: 'Candidate F (photospheric <5 μm, W3/W4 unresolved)'
      color: '#d97706'
      style: points
      points:
      - [1.5, 15.7]
    - label: 'Other Hephaistos (A, C, D, E, G, H, I, J)'
      color: '#2563eb'
      style: points
      points:
      - [0.4, 108.4]
      - [1.8, 17.7]
      - [6.4, 28.8]
      - [5.4, 68.4]
      - [3.4, 218.8]
      - [-0.1, 48.1]
      - [1.8, 37.6]
      - [-0.4, 43.8]
    - label: '10 Gaia DR4 M-dwarf Negative Controls'
      color: '#64748b'
      style: points
      points:
      - [0.6, 131.0]
      - [1.0, 24.7]
      - [-0.5, 92.2]
      - [-0.2, 63.1]
      - [1.3, 60.4]
      - [0.0, 166.6]
      - [1.3, 283.0]
      - [2.7, 131.6]
      - [2.0, 119.2]
      - [-0.5, 57.1]
reproduce:
  command: python3 findings/code/spherex-hephaistos/verify_hephaistos.py
  files:
  - path: findings/code/spherex-hephaistos/verify_hephaistos.py
    label: Offline stdlib verification of all A-J measurements, injection, Atlas rotation, and 293-query inventory
  - path: findings/code/spherex-hephaistos/master_summary_table.csv
    label: Master SPHEREx spectrophotometry, differential astrometry, and empirical ranks (23 targets/controls)
  - path: findings/code/spherex-hephaistos/hephaistos_gaia_dr4.csv
    label: Exact Gaia DR4 J2017.5 astrometry and photometry for Hephaistos A-J
  - path: findings/code/spherex-hephaistos/B_btfit.csv
    label: 102-channel SPHEREx DR1/QR3 binned spectrum and BT-Settl 3400 K fit for Candidate B
  - path: findings/code/spherex-hephaistos/F_btfit.csv
    label: 102-channel SPHEREx DR1/QR3 binned spectrum and BT-Settl 3500 K fit for Candidate F
  - path: findings/code/spherex-hephaistos/F_psf_summary.csv
    label: AllWISE Atlas empirical elliptical PSF rotation and 80-blank-sky control results for Candidate F
  - path: findings/code/spherex-hephaistos/F_injection_test.csv
    label: Forward ePSF injection predictions for eastern priors in Candidate F
  - path: findings/code/spherex-hephaistos/F_w3_moments.csv
    label: Aperture-dependent AllWISE W3 flux-weighted centroid moments for Candidate F
  - path: findings/code/spherex-hephaistos/A_epoch_offsets.csv
    label: Proper-motion epoch propagation for Candidate A across Gaia, ASKAP RACS, and SPHEREx
  - path: findings/code/spherex-hephaistos/field_forced_photometry.csv
    label: Signed Legacy DR10 Tractor forced W1-W4 coefficients and CatWISE associations around F, H, I, J
  - path: findings/code/spherex-hephaistos/companion_bands.csv
    label: Multi-source forced SPHEREx companion band fluxes and errors across B-J
  - path: findings/code/spherex-hephaistos/inventory.csv
    label: Complete 293-query multi-archive audit log (endpoints, queries, status, row counts)
  repo: https://github.com/rpinho/spherex-hephaistos
  data_inputs: Public NASA SPHEREx DR1/QR3 Level-2 cutouts and calibrations (IRSA), Gaia DR4/DR3, AllWISE/NEOWISE/unWISE, Legacy Surveys DR10 Tractor bricks, CASDA RACS, VizieR radio catalogs, MAST JWST, ALMA, Spitzer, Herschel, AKARI, IRIS/Planck.
credit:
  observed_by: NASA SPHEREx, ESA Gaia, NASA WISE/AllWISE/NEOWISE, Legacy Surveys DR10, ASKAP/RACS, JWST GO 7199
  measured_by: Ricardo Pinho (@rpinho)
  found_by: Suazo et al. (2024, A-G) and Korn et al. (2026, H-J); SPHEREx + 293-query archival vetting by Ricardo Pinho (@rpinho), inspired by @noemascope's G-HAT SPHEREx check
data:
  survey: NASA SPHEREx DR1/QR3 + Gaia DR4 + Legacy DR10 + AllWISE/NEOWISE + CASDA RACS
  release: SPHEREx DR1/QR3 (2025-2026) / Gaia DR4 / Legacy DR10 / AllWISE
  usage_rules: Public archival data from IRSA, ESA Gaia, NOIRLab/NERSC Legacy Surveys, CASDA, MAST, and VizieR; release repo public on GitHub.
known_check:
  date: '2026-12-10'
  sources:
  - Suazo et al. 2024 (arXiv:2405.02927, MNRAS 531, 695)
  - Korn et al. 2026 (arXiv:2607.25701, Paper III)
  - Ren, Garrett & Siemion 2024, 2025 (arXiv:2405.14921, arXiv:2501.05152)
  - Ren et al. 2026 (arXiv:2607.03619)
  - Zackrisson et al. 2026 (arXiv:2607.09460, JWST GO 7199)
  - Contardo & Hogg 2024 (arXiv:2403.18941)
  - Skydex finding hz-hosts-300k-hephaistos-f (@RhysSullivan, 2026-12-09)
  - '@noemascope G-HAT SPHEREx check (method inspiration)'
  result: Prior literature identified radio/optical/JWST contaminants in B, C, D, E, G, and a concurrent Skydex entry (hz-hosts-300k-hephaistos-f) attributed Candidate F's W3 excess to Legacy DR10 SER galaxy LS 10995315274417954. Here we present the first full A-J SPHEREx 0.75-5.0 um forced-ePSF + chromatic astrometry vetting and show why Candidate F's Legacy DR10 attribution fails injection, rotation, and coupled-Tractor tests, leaving F (with H, I, J) unresolved at 12-22 um.
reported_to: Public release repository at https://github.com/rpinho/spherex-hephaistos (2026-12-10)
---

## Evidence
- **Candidate B (`Gaia DR4 4843191593270342656`) resolved toward background AGN:** Across `0.75-5.02 um` (`401` raw / `102` binned SPHEREx channels), Candidate B matches a `3400 K` BT-Settl photosphere at `<= 2.40 um` (`chi2_r = 1.13`) and then rises cleanly to **`+187.3 uJy` (`+8.9 sigma` total-error S/N; `+6.1 sigma` vs empirical M-dwarf template)** in D6 (`4.42-5.02 um`), with every per-bin D6 residual positive (`+1.14` to `+3.83 sigma`). Joint sub-pixel centroiding measures an eastward chromatic shift **`D56 - D23 = 514.0 mas`** (`8.3 sigma` statistical, **`6.45 sigma`** with a `50 mas` astrometric floor at PA `81 deg`), pointing directly toward the eastern radio AGN (`RACS_high` `2.01 mJy`, `RACS_mid` `2.22 mJy`, `RACS_low2` `3.94 mJy`).
- **Candidate F (`Gaia DR4 2956570141274256512`) remains genuinely unresolved at 12-22 um:** Below `5 um`, Candidate F is photospheric (`3700 K, Av=0.25`, `chi2_r = 0.95`: `D4 = +0.6 sigma`, `D6 = +1.5 sigma`; empirical `-0.9 / -1.6 sigma`) with negligible chromatic shift (`D56 - D23 = 15.7 mas`, `0.28 sigma` with `50 mas` floor). Three independent tests refute attributing its `W3/W4` excess (`0.64 / 3.34 mJy`) to proposed eastern Legacy DR10 / CatWISE neighbors (`LS 10995315274417954` at `8.13"`, `CatWISE J051346.94-251119.2` at `9.72"`, `LS 10995315274417942` at `7.17"`):
  1. **Forward ePSF injection (`F_injection_test.csv`):** Injecting the three eastern forced SPHEREx companion fluxes into synthetic Star F frames predicts `D56 - D23 = 104.7 mas` (`+103.3 mas` E) to `178.5 mas` (`+53.4 mas` E), inconsistent with the observed `15.7 mas`.
  2. **Coupled Tractor coefficients (`field_forced_photometry.csv`):** Legacy DR10's `+1547.3 uJy` W3 (`+14.0 sigma`) and `-20,540.9 uJy` W4 (`-10.8 sigma`) on `LS 10995315274417954` is coupled to `-471.1 uJy` W3 (`-5.1 sigma`) and `+17,759.3 uJy` W4 (`+10.2 sigma`) on `LS 10995315274417955` only `1.8"` away (and `+19,648 uJy` W4 at Star F itself), whereas Ren et al.'s W3 centroid is `0.70 +/- 0.34"` from the star and Atlas W3 moments vary from `+0.10"` to `-0.21"` E across `6"-10"` (`F_w3_moments.csv`).
  3. **Empirical Atlas PSF rotation & blank-sky test (`F_psf_summary.csv`):** Fitting `40` (`W1-W3`) and `5` (`W4`) field stars on F's Atlas tile and testing star + 3 eastern companions at `0/90/180/270 deg` rotations and `62-80` non-overlapping blank positions fails in `W3` (`p = 0.309`, `beats_rotations = False`, `all_positive = False`) and `W4` (`p = 0.210`, `beats_rotations = False`, `all_positive = False`).
- **Remaining targets (A, C, D, E, G, H, I, J) and 13 controls:**
  - **A (`Gaia DR4 3496509309189181184`):** `D56 - D23 = 108.4 mas` (`6.9 sigma` stat; `2.28 / 2.07 / 1.75 sigma` with `45 / 50 / 60 mas` floors) and blind D46 residual `(+1.12, +1.06)"` (`7.6` position score); exceeds all 10 negative controls only before applying the astrometric floor. Propagating DR4 `pmDec = -88.89 mas/yr` to ASKAP midpoints and SPHEREx J2025.95 leaves `1.546"` (`low2`), `2.083"` (`mid`), and `1.843"` (`high`) separations from the NE residual (`A_epoch_offsets.csv`).
  - **D (`2660349163149053824`) & E (`3190232820489766656`):** D4/D6 excess (`D`: `+5.5 / +6.4 sigma`; `E`: `+3.5 / +5.4 sigma` BT-Settl, `+2.3 / +1.6 sigma` empirical) and blind residuals match the known JWST GO 7199 galaxies (`z ~ 0.92` and `0.4104`); `D` shows an unseeded `4.162 um` peak (score `4.6`, near rest-frame Br-gamma at `z = 0.922`).
  - **G (`2644370304260053376`):** `+128.2 uJy` (`+3.4 sigma` BT-Settl, `-0.2 sigma` empirical) D6 excess and `D56 - D23 = 218.8 mas` (`5.4 sigma` stat, `3.40 sigma` floored) eastward, consistent with the confirmed VLBI AGN.
  - **C (`4649396037451459712`), H (`2437221214075471744`), I (`3854090071297359616`), J (`651765552072217216`):** Photospheric below `5 um`. H, I, and J remain unresolved at `12-22 um`; C's mid-IR attribution comes from the VMC source (`~3.5"` N) and WISE shift.
  - **Full negative-control calibration:** All 10 Gaia DR4 M-dwarf controls (`NegCtrl_01`..`NegCtrl_10`) span `d56_23_sig = 0.5-4.5` (`24.7-283.0 mas`), `av_d6_sig = -0.5 to +2.7`, and `df2_sig = 1.2-17.8` (boundary-clipped `NegCtrl_04` hits `17.8` vs `12.7` for F and `8.4` for I).

## Measured
- **All 10 Hephaistos targets (Gaia DR4 J2017.5 IDs, distances, AllWISE W3/W4, SPHEREx Av-fit D4/D6 excess S/N, and D56-D23 shift):**
  - `A` (`3496509309189181184`, `146.3 pc`): `W3=3.10 mJy (22.5)`, `W4=15.77 mJy (16.6)`, `D4=-0.3σ`, `D6=+0.4σ`, `D56-D23=108.4 mas` (`6.9σ` stat / `2.07σ` floor50).
  - `B` (`4843191593270342656`, `213.3 pc`): `W3=1.11 mJy (13.9)`, `W4=2.04 mJy (3.8)`, `D4=+1.1σ`, `D6=+8.9σ` (`+187.3 uJy`), `D56-D23=514.0 mas` (`8.3σ` / `6.45σ` floor50).
  - `C` (`4649396037451459712`, `218.6 pc`): `W3=0.99 mJy (10.5)`, `W4=3.46 mJy (5.0)`, `D4=+0.7σ`, `D6=+1.8σ`, `D56-D23=17.7 mas` (`0.3σ` / `0.24σ`).
  - `D` (`2660349163149053824`, `220.1 pc`): `W3=1.72 mJy (10.4)`, `W4=6.22 mJy (4.8)`, `D4=+5.5σ`, `D6=+6.4σ`, `D56-D23=28.8 mas` (`0.4σ` / `0.35σ`), `D4-D23=84.1 mas` (`3.2σ`).
  - `E` (`3190232820489766656`, `275.8 pc`): `W3=1.39 mJy (10.3)`, `W4=3.67 mJy (3.6)`, `D4=+3.5σ`, `D6=+5.4σ`, `D56-D23=68.4 mas` (`1.3σ` / `0.95σ`), `D4-D23=82.4 mas` (`4.2σ`).
  - `F` (`2956570141274256512`, `270.8 pc`): `W3=0.64 mJy (5.7)`, `W4=3.34 mJy (4.5)`, `D4=+0.6σ` (`Av=0.25`), `D6=+1.5σ` (`Av=0.25`), `D56-D23=15.7 mas` (`0.6σ` / `0.28σ`).
  - `G` (`2644370304260053376`, `260.5 pc`): `W3=0.79 mJy (5.0)`, `W4=4.10 mJy (3.5)`, `D4=+2.3σ`, `D6=+3.4σ`, `D56-D23=218.8 mas` (`5.4σ` / `3.40σ`).
  - `H` (`2437221214075471744`, `287.5 pc`): `W3=0.43 mJy (2.4)`, `W4=3.34 mJy (3.3)`, `D4=-0.0σ`, `D6=-0.1σ`, `D56-D23=48.1 mas` (`0.7σ` / `0.56σ`).
  - `I` (`3854090071297359616`, `170.5 pc`): `W3=0.38 mJy (2.4)`, `W4=3.36 mJy (3.3)`, `D4=+0.4σ`, `D6=+1.8σ`, `D56-D23=37.6 mas` (`0.7σ` / `0.53σ`).
  - `J` (`651765552072217216`, `300.6 pc`): `W3=0.53 mJy (2.2)`, `W4=4.10 mJy (2.8)`, `D4=+0.4σ`, `D6=-0.4σ`, `D56-D23=43.8 mas` (`1.4σ` / `0.75σ`).
- **293-query archival audit (`inventory.csv`):** 276 successful queries across AllWISE/MEP/cryo, NEOWISE, unWISE, CatWISE2020, Legacy DR10 Tractor bricks, MAST JWST (`D: 27` records; `F, H, I, J: 0`), ALMA, Spitzer, Herschel, AKARI, 6dF, SDSS, DESI, VHS, VMC, VIKING, eRASS1, VLASS, FIRST, NVSS, TGSS, GLEAM, CASDA RACS, SIMBAD, NED, IRIS, and Planck; 17 queries returned HTTP/TAP service errors (explicitly retained, not treated as non-detections).

## Inferred
- SPHEREx (`0.75-5.0 um`) resolves hot/warm contamination in A, B, D, E, and G, but does not exclude cold (`99-275 K`) blackbodies peaking at `12-22 um` (`F_nu(5 um)/F_nu(16 um) ~ 0.00055` at `180 K`; normalizing a `137 K` blackbody to F's `3.34 mJy` at `22 um` gives `0.008 uJy` at `4.7 um` and `0.025 uJy` at `5.0 um`).
- Consequently, the `12-22 um` origins of **F, H, I, and J** remain unresolved by existing public archives and cannot be claimed as localized to eastern Legacy DR10 neighbors without sub-arcsecond mid-IR imaging.

## Confidence
High (computed). Every spectral, astrometric, injection, rotation, and archival metric is verified against 10 Gaia DR4 M-dwarf negative controls and 3 positive controls (`PosCtrl_Debris_CH` from Contardo & Hogg 2024 and `PosCtrl_PAH_W0735`), and rebuilt deterministically from archived tables.

## Left out
- `PosCtrl_PAH_IRAS16329` is retained in `master_summary_table.csv` but explicitly flagged as **not a validated PAH control**: both `D1-D56` channels clip at `(-5.5, +5.5)"`, expanded `+/-20"` fits show strong prior dependence, and the `3.369 um` bin rests on only 2 exposures (`1134 +/- 142 uJy`).
- Raw SPHEREx Level-2 FITS cutouts (`846 MB`), static FITS calibrations (`664 MB`), WISE FITS (`258 MB`), and Legacy DR10 brick FITS (`107 MB`) are excluded from git; URL manifests and scripts to re-fetch them are in `https://github.com/rpinho/spherex-hephaistos`.

## Open questions
- Sub-arcsecond mid-IR (`10-24 um`) imaging and spectroscopy (e.g., JWST/MIRI or VLT/VISIR) of **Candidates F, H, I, and J** is still required to localize their `W3/W4` emission.
- Sub-arcsecond radio or mid-IR imaging of **Candidate A** is needed to test whether its chromatic NE residual (`108.4 mas` D56-D23) corresponds to a specific offset background emitter.

## Reproduce
- Full public release repository (complete pipeline `01*.py`-`09_verify_stage1.py`, `REPORT_SPHEREX_HEPHAISTOS.md`, all 23 target/control spectra, centroid summaries, and SPHEREx cutout URI manifests): https://github.com/rpinho/spherex-hephaistos
- Offline verification of all numbers cited here directly from bundled Skydex CSV tables (Python 3 stdlib only):
  ```bash
  python3 findings/code/spherex-hephaistos/verify_hephaistos.py
  ```

## Corrections
- `2026-12-10`: Initial Skydex submission (Fable 5.2 accepted study; incorporates 14 referee-audit dispositions including `45-60 mas` astrometric floor calibration, ASKAP epoch proper-motion audit on A, withdrawal of preliminary F and I attributions, Atlas rotation control on F, and explicit reporting of 17 archival query errors out of 293).
