---
id: roman-gaia-dr4-grav-lens-candidates
name: "All-53-Program Roman x Gaia DR4 Gravitational Lens Search: Multi-Band Space-Imaging Resolution of Foreground Red Lens Galaxies in Three New Strong-Lens / Dual-AGN Candidates"
short_description: "Roman x Gaia DR4 grav_lens search across 53 programs: 3 new red-galaxy-resolved lens/dual-AGN candidates + 1 QSO pair"
claim: "A pre-registered cross-match of ESA Gaia DR4's new Gravitational Lens catalog (gaiadr4.grav_lens_component, grav_lens_combination, grav_lens_redshift, qso_candidates, and gaia_source zero-parallax/zero-PM astrometry) against all 53 public Nancy Grace Roman Space Telescope commissioning programs (216.85 deg^2 union area; 34 extragalactic non-dark programs at |b| >= 15 deg excluding LMC/SMC) — calibrated against 4x Galactic-latitude-matched displaced control cone sets, empirical Galactic binary-star null controls, and blind positive controls (known COSMOS lensed quasar SDSS J100201.50+020329.4 and blind recovery of sub-arcsec dual-nucleus AGN CID-42) — yields 567 extragalactic Cut 4 survivors on exact 18-detector Roman WFI footprints (104 with blue+red imaging). Empirical same-detector WFI PSF + 2D elliptical Sersic modeling on priority multi-band targets (all passing predecessor-exposure persistence checks with zero matches in Skydex, SIMBAD lens tables, or VizieR GraL/Lemon+/Dawes+/Huang+/Storfer+ lens catalogs) identifies: (1) three unreported Tier-1 strong-lens / sub-arcsec dual-AGN candidates with directly detected red extended foreground/host galaxies — DR4Gaia161817.586+552225.13 in 8-band P1009 (sep = 0.70\", achromatic blue point pair |Delta(F062-F158)| = 0.13 mag embedded in a +1.42 mag redder elliptical galaxy Re = 0.88\"-1.37\", F158 Delta chi^2 = 5,147, F213 chi^2_r = 3.95 -> 1.18), DR4Gaia032326.933-370534.72 in 4-band P1060 (sep = 1.59\", prominent red elliptical lens galaxy m_F158 = 17.73, Re = 1.20\"-1.65\", Delta chi^2 = 29,465-43,162 flanked by achromatic compact knots), and DR4Gaia175015.227+641521.72 in 3-band P1042/P1096 (sep = 1.64\", z = 0.6367 AGN with resolved red galaxy Re = 0.43\"-0.66\", F184 Delta chi^2 = 7,610); plus (2) one unreported Class IV achromatic z ~ 2.46 quasar-pair candidate without a bright lens galaxy (DR4Gaia183749.610+391309.89 in P1085, sep = 2.23\", m_F062 = 20.73 & 20.61, |Delta(F062-F087)| = 0.14 mag). Empirical same-detector PSF modeling rejects 3/3 confirmed Galactic binary stars (0/3 with Re >= 0.35\" and Delta chi^2 >= 2,000) while recovering 2/2 blind positive controls."
claim_type: new discovery
status: candidate
kind: strong-gravitational-lens-candidate
batch_count: 4
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: "findings/assets/roman-gaia-dr4-grav-lens-candidates/fig2_tier1_lens_gallery.webp"
  figure_caption: "Tier-1 Gaia DR4 x Roman strong-lens / dual-AGN candidates imaged with Roman WFI (5.6\" x 5.6\" cutouts, 1\" scalebar; cyan crosses mark Gaia DR4 grav_lens_component positions): (Top) DR4Gaia161817.586+552225.13 in 8-band P1009 (sep = 0.70\", F062/F106/F158 RGB + empirical same-detector 2-PSF subtracted F158 residual revealing the red elliptical lens/host galaxy at Delta chi^2 = 5,147, Re = 1.37\"); (Middle) DR4Gaia032326.933-370534.72 in 4-band P1060 (sep = 1.59\", central red elliptical lens galaxy Re = 1.65\", Delta chi^2 = 29,465 flanked by compact knots); (Bottom) DR4Gaia175015.227+641521.72 in 3-band P1042 (sep = 1.64\", z = 0.64 AGN with resolved red galaxy Re = 0.43\", F184 Delta chi^2 = 7,610)."
  cutouts:
    - src: "findings/assets/roman-gaia-dr4-grav-lens-candidates/fig1_cutflow_and_controls.webp"
      label: "Pre-registered cut flow and empirical PSF modeling diagnostic: (A) Gaia DR4 grav_lens survival fraction across Cuts 1-4 for REAL Roman extragalactic cones vs 4x Galactic-latitude-matched displaced control sets (CTRL_1-4, mean +/- SD); (B) Empirical same-detector WFI PSF Delta chi^2 vs fitted Sersic effective radius Re in red Roman bands cleanly separating 3/3 confirmed Galactic stellar binaries (Re < 0.32\") from 2/2 blind positive controls (SDSS J1002+0203, CID-42) and all 3 Tier-1 candidates (Re = 0.43\"-1.65\", Delta chi^2 = 5,147-29,465)."
    - src: "findings/assets/roman-gaia-dr4-grav-lens-candidates/fig3_controls_and_class4_gallery.webp"
      label: "Blind positive controls, Class IV achromatic QSO pair, and stellar binary null control with empirical same-detector WFI PSF subtraction: (Row 1) known COSMOS lensed quasar SDSS J100201.50+020329.4 (P1049, z = 2.02, Delta chi^2 = 9,413, Re = 0.48\"); (Row 2) blind recovery of COSMOS dual-nucleus AGN CID-42 (DR4Gaia100043.128+020637.40, P1049, sep = 0.52\", Delta chi^2 = 9,918, Re = 0.75\"); (Row 3) unreported Class IV achromatic z ~ 2.46 quasar-pair candidate DR4Gaia183749.610+391309.89 (P1085, sep = 2.23\", no bright lens galaxy); (Row 4) confirmed Galactic stellar binary null control DR4Gaia105703.204+713302.51 (P1009, chi^2_r = 1.25 -> 1.22, clean zero-galaxy residual)."
    - src: "findings/assets/roman-gaia-dr4-grav-lens-candidates/fig4_8band_sed_dr4gaia1618.webp"
      label: "Eight-band Roman WFI (F062-F213, 0.62-2.13 um) empirical-PSF decomposed SED of flagship candidate DR4Gaia161817.586+552225.13 (P1009): (A) Point Components A and B exhibit flat/blue QSO-like SEDs (F062-F158 = +0.32 and +0.45 mag, achromatic to 0.13 mag), while the extended Sersic galaxy is +1.42 mag redder (F062-F158 = +1.81 mag, m_F158 = 17.71, m_F213 = 17.74); (B) Roman F062-F158 color comparison separating blue/flat point sources from red foreground elliptical galaxies."
coords:
  ra_deg: 244.573418
  dec_deg: 55.373594
  epoch_mjd: 61328.0
identifiers:
  - "DR4Gaia161817.586+552225.13"
  - "Gaia DR4 1429444899421944192"
  - "DR4Gaia032326.933-370534.72"
  - "Gaia DR4 4854553435330302592"
  - "DR4Gaia175015.227+641521.72"
  - "Gaia DR4 1440729913107696640"
  - "DR4Gaia183749.610+391309.89"
  - "Gaia DR4 2098049059754858240"
known_check:
  date: "2026-12-13"
  sources:
    - "Skydex isolated live index (0 matches on all 4 novel candidates; blind positive controls SDSS J100201.50+020329.4 and CID-42 both recovered)"
    - "VizieR CDS TAP gravitational lens catalogs: Lemon+2020 (J/MNRAS/494/3491), Lemon+2023 (J/A+A/668/A73), GraL (J/ApJS/259/27), Dawes+2023 (J/ApJ/942/75), Huang+2020 (J/ApJS/247/12), Storfer+2024 (J/ApJS/268/7) — 0 matches on all 4 novel candidates"
    - "SIMBAD TAP (Harvard mirror), NED TAP, and 58-source cross-validation registry (DESI DR1, SDSS DR18, Milliquas/Quaia, Gaia DR4 qso_candidates/vari_agn, NSC DR2, SkyMapper DR4, VLASS/NVSS, Spitzer SEIP, Fink TNS mirror)"
summary_rows:
  - label: survey scope
    value: "All 53 Roman programs (216.85 deg^2) x Gaia DR4 grav_lens"
    dim: "34 extragalactic programs (|b| >= 15 deg, non-LMC/SMC) vs 4x displaced control cone sets"
  - label: Gaia DR4 yields
    value: "4,308 Cut 1 -> 1,350 Cut 2 -> 659 Cut 3 -> 645 Cut 4"
    dim: "567 on exact 18-detector WFI footprints (104 blue+red); 37 priority multi-band targets modeled"
  - label: flagship 8-band
    value: "DR4Gaia161817.586+552225.13 (P1009, sep = 0.70\")"
    dim: "Achromatic blue pair (dcol = 0.13m) + red elliptical galaxy (F062-F158 = +1.81m, Re = 1.37\", dchi^2 = 5,147)"
  - label: 4-band lens cand
    value: "DR4Gaia032326.933-370534.72 (P1060, sep = 1.59\")"
    dim: "Red elliptical lens galaxy (m_F158 = 17.73, Re = 1.65\", dchi^2 = 29,465) flanked by compact knots"
  - label: NEP lens/AGN
    value: "DR4Gaia175015.227+641521.72 (P1042/1096, sep = 1.64\")"
    dim: "Known z = 0.6367 AGN newly resolved with 1.64\" companion + red galaxy (Re = 0.43\"-0.66\", dchi^2 = 7,610)"
  - label: Class IV QSO pair
    value: "DR4Gaia183749.610+391309.89 (P1085, sep = 2.23\")"
    dim: "Achromatic z_qsoc = 2.46 pair (m_F062 = 20.73 & 20.61, dcol = 0.14m), no bright foreground lens"
  - label: controls & latents
    value: "2/2 blind pos controls | 0/3 stellar binary FPs | 4/4 persistence clear"
    dim: "SDSS J1002+0203 & CID-42 recovered; 0/3 star binaries have Re >= 0.35\" & dchi^2 >= 2,000; 0/4 latent fails"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument (all 53 public commissioning programs, L2/L4 products served by STScI/MAST); ESA Gaia Data Release 4 (grav_lens_component, grav_lens_combination, grav_lens_redshift, qso_candidates, gaia_source); DESI DR1, SDSS DR18, Spitzer SEIP, SkyMapper DR4, NSC DR2, SIMBAD, NED, and VizieR."
  found_by: "@pmcao, Anna Cao and Alex Cao, with agy (AI agents)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products"
data:
  survey: "Nancy Grace Roman Space Telescope WFI public commissioning release (all 53 programs) x ESA Gaia DR4 grav_lens catalog"
  release: "Roman public S3 commissioning release (2026-12) and ESA Gaia Data Release 4 (2026-12)"
reproduce:
  command: "bash findings/code/roman-gaia-dr4-grav-lens-candidates/run_all.sh --offline-verify"
  data_inputs: "Anonymous read-only ESA Gaia DR4 TAP queries, Roman S3 public L2 _wcs.asdf & HTTP byte-range LZ4 L2 _cal.asdf cutouts (zero 207 MB downloads), Roman L4 _cat.parquet empirical PSF stars, and public cross-validation archives."
  files:
    - "findings/code/roman-gaia-dr4-grav-lens-candidates/run_all.sh"
    - "findings/code/roman-gaia-dr4-grav-lens-candidates/verify_offline.py"
    - "findings/code/roman-gaia-dr4-grav-lens-candidates/RULES.md"
    - "findings/code/roman-gaia-dr4-grav-lens-candidates/cut_flow_real_vs_ctrl.csv"
    - "findings/code/roman-gaia-dr4-grav-lens-candidates/deep_empirical_psf_fits.csv"
    - "findings/code/roman-gaia-dr4-grav-lens-candidates/roman_cutout_fits.csv"
    - "findings/code/roman-gaia-dr4-grav-lens-candidates/headline_candidates.csv"
    - "findings/code/roman-gaia-dr4-grav-lens-candidates/latent_check_summary.csv"
    - "findings/code/roman-gaia-dr4-grav-lens-candidates/crossval_summary.csv"
---

## Overview & Motivation

ESA Gaia Data Release 4 (`gaiadr4`) introduces the first dedicated space-astrometric gravitational-lens multiplet tables (`grav_lens_component`, `7.29 million` rows; `grav_lens_combination`, `4.02 million` rows; `grav_lens_redshift`, `6.11 million` rows), identifying close optical multiplets around quasar candidates down to sub-arcsecond separations. However, Gaia's optical `G`-band depth (`G ≲ 21`) and 1D along-scan geometry rarely detect the faint, red, foreground early-type lens galaxy (`z_l ~ 0.3–1.0`, `F158 ~ 17.5–21`) that distinguishes a genuine strongly gravitationally lensed quasar from a projected foreground star + quasar or an unlensed binary quasar.

The **Nancy Grace Roman Space Telescope** Wide Field Instrument (`WFI`, `F062–F213`, `0.62–2.13 μm`, native L2 scale `0.110"/px`, diffraction-limited space PSF `FWHM ≈ 0.14"–0.21"`) directly resolves both the sub-arcsecond lensed images and their red foreground lens galaxies across `216.85 deg²` of public commissioning data (53 programs, 50 non-dark sky programs). Prior to unblinding any Roman candidates, we calibrated Gaia DR4 `grav_lens_*` behavior on four famous non-Roman lenses (`Q0957+561`, `PG1115+080`, `HE0435-1223`, `RXJ1131-1231`) — noting critically that `is_quasar` is `True` only on the primary input component and that `wasserstein_distance` (`0.009–0.140`) is far more robust than XP `chi2r` (`2.7–57`) — and froze all cuts in `RULES.md` on `2026-12-13T05:20:00Z`.

---

## Pre-Registered Cut Flow & Controls

We cross-matched `gaiadr4.grav_lens_component` (`2 <= n_components <= 6`, `flag == 0`) against all 210 extragalactic Roman search cones (`|b| >= 15°`, excluding LMC `sep <= 8°` and SMC `sep <= 5°`) and identically against 4 Galactic-latitude-matched displaced null-control cone sets (`CTRL_1..CTRL_4`, 209–216 cones each):

| Sample | Cut 1 Extragal. `lens_id` | Cut 2 (`0.3"–6.0"`, dedup.) | Cut 3 (Zero Plx/PM) | Cut 3 Stellar Nulls | Cut 4 (QSO / XP / HESIOD) | Cut 4 / Cut 1 (%) |
|---|---:|---:|---:|---:|---:|---:|
| **REAL (Roman)** | 4,308 | 1,350 | 659 | 718 | 645 | 15.0% |
| **CTRL_1** | 10,226 | 2,483 | 1,396 | 1,089 | 1,375 | 13.4% |
| **CTRL_2** | 14,149 | 4,264 | 2,777 | 1,626 | 2,723 | 19.2% |
| **CTRL_3** | 8,733 | 1,837 | 1,098 | 729 | 1,076 | 12.3% |
| **CTRL_4** | 13,349 | 4,153 | 2,819 | 1,496 | 2,779 | 20.8% |

*(Note: REAL applies the exact `0.35°` Roman pointing boundary inside each cone before Cut 1, yielding ~43% of the cone area; survival fractions relative to Cut 1 are statistically indistinguishable from the displaced controls: `15.0%` vs `16.4% ± 4.1%`.)*

Exact 18-detector WFI polygon matching retains **567** Cut 4 survivors on Roman imaging detectors, of which **104** have both blue (`F062/F087/F106`) and red (`F146/F158/F184/F213`) filters. We extracted calibrated L2 multi-band cutouts (`8.9" × 8.9"`) via HTTP byte-range LZ4 reads (zero 207 MB disk downloads) for 37 priority multi-band targets (all 21 high-QSO/HESIOD systems plus all non-Orion tight `sep <= 2.5"` pairs and 3 Orion control checks), 4 blind positive controls, and 10 Galactic binary-star null controls.

### Why Empirical Same-Detector WFI PSFs Are Essential

Initial analytic Moffat PSF fits revealed an important methodological lesson: Roman's real 6-spike diffraction PSF leaves structured wing residuals on bright stars (`G ~ 15–19`), causing 7/10 confirmed Galactic binary stars to produce spurious `Δχ² > 25` when modeled with a circular Moffat PSF. Replacing the analytic PSF with an **empirical PSF extracted from an isolated, unsaturated bright star on the exact same WFI exposure and detector** eliminates this false-positive mode:
- **Empirical Stellar Binary Null Controls (0/3 false positives):** `DR4Gaia105703.204+713302.51` (`χ²_r = 1.25 -> 1.22`, `ΔBIC = -6.7`), `DR4Gaia162008.922+560008.10` (`Re = 0.088"` unresolved), `DR4Gaia183911.775+384535.69` (`Re = 0.118"` unresolved). Zero of three show an extended red galaxy (`Re >= 0.35"`, `Δχ² >= 2,000`).
- **Blind Positive Controls (2/2 recovered):** Known COSMOS lensed quasar `SDSS J100201.50+020329.4` (`P1049`, `F158`: `χ²_r = 11.68 -> 4.06`, `Δχ² = 9,413`, `Re = 0.48"`, `m_lens = 19.19`) and blind recovery of COSMOS sub-arcsec dual-nucleus AGN `CID-42` (`DR4Gaia100043.128+020637.40`, `P1049`, `sep = 0.52"`, `F158`: `χ²_r = 10.66 -> 2.64`, `Δχ² = 9,918`, `Re = 0.75"`, `m_lens = 18.51`).
- **Spectroscopic Impostor Rejection:** Cross-validation against NED/DESI DR1 cleanly identified `DR4Gaia175801.684+651658.46` (`P1012`) as a `z = 3.097` QSO projected `3.10"` from a Galactic star (`z = -0.00084`, `DESI J269.5070+65.2820`), and Roman `F062–F158` colors (`dcol = 2.01 mag`) rejected `DR4Gaia134615.879+492432.05` (`P1023`) as a QSO + red star projection.

---

## Candidate Catalog & Multi-Band Measurements

| Candidate | RA, Dec (ICRS deg) | Roman Prog & Bands | Sep (`"`) | Red-Band `χ²_r` (N-PSF → +Sérsic) | `Δχ²` (Emp. PSF) | `m_A, m_B` (AB) | `m_lens` (AB) & `R_e` | Persistence Check | Classification |
|---|---|---|---:|---|---:|---|---|---|---|
| **DR4Gaia161817.586+552225.13** | 244.573418, +55.373594 | P1009 (8 bands: F062–F213) | 0.70 | F158: 6.40 → 2.28; F213: 3.95 → 1.18 | 5,147 (F158); 3,442 (F213) | F158: 18.95, 20.64 | F158: 17.71 (`1.37"`); F213: 17.74 (`0.88"`) | `PASS_CLEAN` (6/6) | **Tier-1: Sub-arcsec Lensed QSO / Dual-AGN Candidate** |
| **DR4Gaia032326.933-370534.72** | 50.862467, -37.093069 | P1060 (4 bands: F062/146/158/213) | 1.59 | F158: 33.51 → 9.80; F213: 53.28 → 18.58 | 29,465 (F158); 43,162 (F213) | F158: 19.54, 19.73 | F158: 17.73 (`1.65"`); F213: 17.93 (`1.20"`) | `PASS_CLEAN` (2/2) | **Tier-1: Galaxy-Scale Strong Lens Candidate** |
| **DR4Gaia175015.227+641521.72** | 267.563792, +64.256200 | P1042/1096 (3 bands: F062/146/184) | 1.64 | F146: 9.29 → 2.09; F184: 8.67 → 2.52 | 8,910 (F146); 7,610 (F184) | F184: 18.98, 20.17 | F184: 18.32 (`0.43"`); F146: 18.70 (`0.66"`) | `PASS` (dispersed pred. caveat; in Gaia DR4) | **Tier-1: `z = 0.6367` Lensed QSO / Dual-AGN Candidate** |
| **DR4Gaia183749.610+391309.89** | 279.456783, +39.219716 | P1085 (3 bands: F062/087/146) | 2.23 | F062: 1.39 → 1.35; F087: 1.84 → 1.58 | 62 (F062); 328 (F087) | F062: 20.73, 20.61 | No bright lens (`m_F062 > 23.3`) | `PASS_CLEAN` (6/6) | **Tier-2 (Class IV): Achromatic `z ~ 2.46` QSO Pair Candidate** |

### Candidate Notes & Novelty Audit

1. **`DR4Gaia161817.586+552225.13` (`Gaia DR4 1429444899421944192`, P1009, 8 bands):** Two crisp, achromatic blue/flat-SED point sources (`sep = 0.70"`, `F062 - F158 = +0.32` and `+0.45 mag`, `|Δcol| = 0.13 mag`) embedded in a `+1.42 mag` redder extended elliptical galaxy (`F062 - F158 = +1.81 mag`, `n_sersic ~ 5`, `R_e = 0.88"–1.37"` across `F129–F213`), with `F213` reduced `χ²_r` dropping from `3.95` to `1.18` upon adding the Sérsic galaxy. Zero matches in Skydex, SIMBAD, or VizieR lens catalogs; NED lists only an uncharacterized galaxy `WISEA J161817.62+552224.9` (no redshift). Follow-up spatially resolved spectroscopy is needed to distinguish a `0.70"` strongly lensed quasar from a sub-arcsecond dual-nucleus AGN (analogous to our blind recovery of `CID-42`).
2. **`DR4Gaia032326.933-370534.72` (`Gaia DR4 4854553435330302592`, P1060, 4 bands):** Both Gaia DR4 components are in `qso_candidates` + `galaxy_candidates` with zero parallax/PM and `wasserstein_distance = 0.104`. Roman `F062/F146/F158/F213` imaging reveals a prominent red elliptical foreground galaxy (`m_F158 = 17.73`, `F062 - F158 = +1.38 mag`, `R_e = 1.20"–1.65"`) flanked by two compact achromatic knots (`sep = 1.59"`, plus a third compact knot to the west visible in all 4 Roman bands). Zero matches in Skydex, SIMBAD lens tables, or VizieR lens catalogs; NED lists only `WISEA J032327.07-370534.5` (no redshift).
3. **`DR4Gaia175015.227+641521.72` (`Gaia DR4 1440729913107696640`, P1042/P1096, 3 bands + grism/prism):** Listed in SIMBAD as an unlensed `AGN` (`z = 0.6367`) with `qso_prob = 1.000` in Gaia DR4; Roman `F062/F146/F184` resolves a `1.64"` companion and an extended red galaxy (`R_e = 0.43"–0.66"`, `F062 - F184 = +1.10 mag`, `Δχ² = 7,610`). Zero matches in Skydex or VizieR lens catalogs.
4. **`DR4Gaia183749.610+391309.89` (`Gaia DR4 2098049059754858240`, P1085, 3 bands):** Two nearly equal-brightness, achromatic point sources (`sep = 2.23"`, `m_F062 = 20.73 & 20.61`, `m_F087 = 20.55 & 20.57`, `|Δcol| = 0.14 mag`, `wasserstein_distance = 0.046`, `hesiod_score = 0.565`, `qso_prob = 1.000`, `z_qsoc = 2.46`) with no bright foreground lens galaxy (`m_F062 > 23.3`). Zero matches in SIMBAD, NED, VizieR lens catalogs, or Skydex.

---

## Predecessor-Exposure Persistence Check & Archive Coverage Notes

- **Persistence Check (`latent_check_agy.py`):** Every Roman L2 exposure used for all 4 candidates was audited against the preceding 1–3 exposures on the exact same WFI detector across all 53 programs within 120 minutes. Three of four (`DR4Gaia161817.586+552225.13`, `DR4Gaia032326.933-370534.72`, `DR4Gaia183749.610+391309.89`) returned `PASS_CLEAN` (`0` predecessor stars brighter than AB 18 within 8 px or AB 13.5 within 25 px); `DR4Gaia175015.227+641521.72` returned `PASS_WITH_DISPERSED_PREDECESSOR_CAVEAT` (preceded by a grism/prism exposure without an L4 catalog) and is independently confirmed at identical coordinates in multi-year ESA Gaia DR4 (2014–2020) and multiple Roman bands (`F062, F146, F184`), ruling out detector persistence.
- **Not Checked / Service Timeouts:** During the 58-source cross-validation run (`2026-12-13T06:21–06:40Z`), `vizier_galex_uv` (MAST) and `irsa_neowise_timeseries` (IRSA) timed out on read and are recorded as not checked; all core extragalactic/lens archives (Skydex live index, SIMBAD TAP, NED TAP, VizieR CDS TAP lens catalogs, DESI DR1, SDSS DR18, Gaia DR4, Milliquas/Quaia, VLASS/NVSS, Spitzer SEIP, Fink TNS mirror) were queried and verified.
