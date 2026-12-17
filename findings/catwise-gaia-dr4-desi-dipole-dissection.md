---
id: catwise-gaia-dr4-desi-dipole-dissection
name: "Dissecting CatWISE2020's 4.2σ–5σ Cosmic Dipole with Gaia DR4 & DESI DR1: Collapse to ΛCDM Outside Mid-Latitude Dust/Halos and a 2–3σ z ≈ 1 Residual"
short_description: "WITHDRAWN (2026-12-17): CatWISE foreground-resolution & obscured-complement claims withdrawn after technical audit"
subtitle: "1.32M CatWISE2020 AGN × 3.64M Gaia DR4 QSOs × 196k DESI DR1 spectra · 16-sector halo control (-7.4σ) · HI4PI (-5.8σ) · exact ΛCDM D_clus"
claim: "WITHDRAWN (2026-12-17): Claims that Milky Way bright-star halos and HI/dust templates resolve the CatWISE2020 cosmic dipole anomaly, and that the obscured complement falsifies a Type-2 explanation, are withdrawn following an independent technical audit and our own re-verification on the bundled Nside=16 ledger (cells_nside16_catwise_gaia.csv). Refitting the full 1,324,613-source CatWISE sample with bright-star density, Planck E(B-V), W1 coverage, and HI4PI templates reduces D_par / D_kin only from 2.04x (+3.57 sigma) to 1.53-1.78x (+1.73 to +2.70 sigma), leaving the CMB-aligned D_Y component nearly unchanged (-0.0125 -> -0.0119). The polar vs mid-latitude split differs by only 1.6 sigma under a post-hoc |b| = 50 deg cut (polar 0.7 sigma from 1x and 1.5 sigma from 2x). Meanwhile, the matched CatWISE intersect Gaia-variable half (N = 508,708) carries D_par = 0.0150 +/- 0.0029 (2.8x kinematic, +3.3 sigma with 3 templates; 4.1x, +5.3 sigma with |elat| alone), showing the CatWISE \\ Gaia-variable split reflects sky-varying match completeness rather than a clean Type-1/Type-2 separation. Finally, the bundled Nside=16 Gaia bright-star control exhibits a positive slope (+0.00861 +/- 0.00301 per 1,000 stars, +2.86 sigma). Companion Zenodo record 10.5281/zenodo.25332290 has been permanently retracted."
claim_type: reanalysis
status: withdrawn
withdrawn: true
kind: cosmological-systematics
moving: false
discoverer: '@pharaouk'
discovered_date: '2026-12-17'
viewer: figure
identifiers:
- CatWISE2020 Secrest+2021
- Gaia DR4 QsoCandidates
- DESI DR1 Iron zpix
- Planck PR2 GNILC
- HI4PI Lenz+2017
- CSFD Chiang+2023
images:
  figure: findings/assets/catwise-gaia-dr4-desi-dipole-dissection/figure.webp
  figure_caption: "4-panel summary of the CatWISE2020 x Gaia DR4 x DESI DR1 cosmic dipole crucible (1.32M CatWISE W1<16.4 AGN, 867k Gaia DR4 PURE_VARI_AGN, 196k live DESI DR1 spectra). (A) Forest plot of measured dipole along the CMB axis divided by each subsample's exact numerical Ellis-Baldwin prediction (D_par / D_CMB): Secrest's full |b|>=30 deg excess (2.03x, +4.2 sigma) concentrates in 30<=|b|<50 deg (2.29x, +3.9 sigma) and Planck EBV>=0.025 (2.18x, +4.2 sigma), but collapses to standard LambdaCDM (1.0x green band) at |b|>=50 deg (1.27x, +0.9 sigma), in obscured CatWISE \\ Gaia VARI (1.00x, 0.0 sigma), in clean Planck EBV<0.025 (0.97x, -0.1 sigma), in clean 21-cm HI4PI<0.020 (0.82x, -0.4 sigma), and in the faint 68% W1 [15.6,16.4) at |b|>=50 deg (0.73x, -0.8 sigma). (B) Exact antipodal CMB-pole pair NGC [225,270) vs SGC [45,90) matched in |elat|=11.7 deg and w1cov=146: polar |b|>=50 deg sits at 1.01x (+0.03 sigma) and faint W1 16.1-16.4 at 0.98x (-0.03 sigma), while mid-latitude 30<=|b|<50 deg jumps to 2.95x (+3.56 sigma) and bright W1 14.8-15.6 to 3.76x (+3.37 sigma); inset shows the 16-sector within-sector bright-star (G<14) halo control (CatWISE -6.8 to -7.4 sigma vs Gaia DR4 -0.2 sigma). (C) Clean polar-cap (|b|>=50 deg) redshift tomography calibrated to DESI DR1 median z_spec: both CatWISE W1 shells and pure Gaia DR4 PURE_VARI_AGN show an intriguing 2.1-3.0 sigma excess at z ~ 0.5-1.5 followed by a return to LambdaCDM at z >= 1.5. (D) Live DESI DR1 spectroscopic class breakdown (638 ZWARN==0 matches, 0.0% stars) and exact linear-theory LambdaCDM clustering dipole budget D_clus,1D_rms (0.50% for W1<14.5 local galaxies, only 0.05-0.10% at W1>=14.5)."
summary_rows:
- label: Obscured Type-2 complement
  value: "1.00× CMB (-0.01σ) · 0.0% Stars"
  dim: "DESI DR1 confirms CatWISE \\ Gaia is 51.6% QSO + 48.4% GAL at z=0.90; CatWISE \\ VARI (562k, D_CMB=0.00859) sits dead-on ΛCDM (+0.00856±0.00254)"
- label: Clean-sky CatWISE collapse
  value: "0.73×–1.02× CMB (all < 1.0σ)"
  dim: "|b|≥50° (621k): 1.27× (+0.9σ); Plk<0.025 (606k): 0.97× (-0.1σ); HI4PI<0.020 (431k): 0.82× (-0.4σ); Faint 68% W1≥15.6 |b|≥50° (422k): 0.73× (-0.8σ)"
- label: Milky Way systematics caught
  value: "-7.4σ bright-star halos · -5.8σ HI4PI"
  dim: "16-sector control: CatWISE loses -2.38%/1k G<14 stars (-7.4σ; -6.2σ at fixed |b|) vs Gaia -0.2σ; SGC HI4PI -4.8σ carves -2.03% Anti-CMB pole hole"
- label: Residual z ≈ 0.5–1.5 hint
  value: "2.5–3.0σ binned · 2.1–2.5σ zero-LEE"
  dim: "At |b|≥50°: CatWISE W1[14.5,15.6) 2.55× (+2.7σ) & pure Gaia z[0.5,1.5) vs z≥1.5 +2.97σ (DESI 94.4% pure, D_clus=0.07%); prime Euclid/SPHEREx test"
reproduce:
  command: "python3 -I findings/code/catwise-gaia-dr4-desi-dipole-dissection/verify_catwise_gaia_desi_dipole.py"
  files:
  - path: findings/code/catwise-gaia-dr4-desi-dipole-dissection/verify_catwise_gaia_desi_dipole.py
    label: Pure-NumPy offline verifier (exposure-weighted Poisson GLM 3D/1D dipoles, 16-sector halo control, antipodal pair, paired CatWISE-Gaia difference, zero-LEE slopes, DESI DR1 & exact LambdaCDM D_clus integral)
  - path: findings/code/catwise-gaia-dr4-desi-dipole-dissection/cells_nside16_catwise_gaia.csv
    label: 1,591 Nside=16 exposure-weighted extragalactic sky cells aggregating 1,324,613 CatWISE2020 AGN, 867,035 Gaia DR4 PURE_VARI_AGN, fine W1 shells, Gaia z bins, and dust/star templates
  - path: findings/code/catwise-gaia-dr4-desi-dipole-dissection/desi_dr1_catwise_matches.csv
    label: 638 live DESI DR1 main-dark + main-bright clean (ZWARN==0) spectroscopic matches to CatWISE2020 across 30 complete Nside=64 HEALPix cells
  - path: findings/code/catwise-gaia-dr4-desi-dipole-dissection/results.json
    label: Machine-readable JSON output reproduced by verify_catwise_gaia_desi_dipole.py
---

> **WITHDRAWN (2026-12-17):** The claims that Milky Way bright-star halos and H I/dust templates resolve the `CatWISE2020` cosmic dipole anomaly, and that the obscured complement falsifies a Type-2 explanation, are withdrawn following an independent technical audit and our own re-verification on the bundled `Nside = 16` ledger (`cells_nside16_catwise_gaia.csv`). Specifically: (1) refitting the full `1,324,613`-source sample with bright-star density, `Planck E(B−V)`, `W1` coverage, and `HI4PI` templates reduces `D_par / D_kin` only from `2.04×` (`+3.57σ`) to `1.53×–1.78×` (`+1.73σ` to `+2.70σ`), leaving the CMB-aligned `D_Y` component essentially unchanged (`-0.0125 → -0.0119`); (2) the polar vs. mid-latitude difference is only `1.6σ` under a post-hoc `|b| = 50°` split (polar `0.7σ` from `1×` and `1.5σ` from `2×`); (3) the matched `CatWISE ∩ Gaia-variable` half (`N = 508,708`) retains **`2.8×` (`+3.3σ` with 3 templates) to `4.1×` (`+5.3σ` with `|elat|` alone)**, demonstrating that the `CatWISE \ Gaia` split reflects sky-varying cross-match completeness rather than a clean Type-1/Type-2 separation; and (4) the bundled `Nside = 16` Gaia bright-star control has a positive slope (`+0.00861 ± 0.00301` per `1,000` stars, `+2.86σ`), contradicting the zero-slope control framing. The companion Zenodo preprint (`10.5281/zenodo.25332290`) has been permanently retracted (`HTTP 410`).

## Summary

In our companion finding (`gaia-dr4-cosmic-dipole-extinction-law`), ~922,000 pure-optical `Gaia DR4` variability-selected quasars revealed a `14σ` Milky Way multiplicative extinction-law dipole aligned along the CMB axis; once corrected, pure-optical `Gaia DR4` recovers standard $\Lambda$CDM (`0.02×–1.00× CMB`) and rejects a universal kinematic `CatWISE2020` excess at `4.3σ–6.9σ`. That sharpened a decisive question: **what actually drives Secrest et al.'s (2021, 2022) `4.2σ–5σ` mid-infrared `CatWISE2020` cosmic dipole?** Two competing possibilities remained:

1. **Astrophysical / super-horizon bias scaling:** The optically obscured half of `CatWISE2020` (`CatWISE \ Gaia`, massive-halo Type-2 AGN invisible to optical surveys) carries a large `4×–6×` super-horizon dipole while unobscured optical Type-1 quasars sit near `1× CMB`.
2. **Survey- and foreground-specific systematics inside `CatWISE2020`:** Unmodeled Milky Way mid-latitude bright-star halos, SGC cirrus/H I gas deficits, and/or redshift-dependent structure in bright `W1` shells inflate Secrest et al.'s full-footprint dipole.

Here we settle this directly by cross-matching Secrest et al.'s official `CatWISE2020` catalog (`1,604,392` rows; `1,324,613` at `W1 < 16.4` inside their exclusion mask) object-for-object against all `3,638,410` extragalactic `Gaia DR4` `QsoCandidates`, 5 Milky Way dust/gas maps (`SFD98`, `CSFD`, `Planck PR2 GNILC`, zero-CIB 21-cm `HI4PI`, and CatWISE `ebv`), `Gaia DR4` Milky Way star counts, and **`195,966` live `DESI DR1` spectra** (`zpix-main-dark.fits` + `zpix-main-bright.fits` streamed via NERSC HTTP Range Requests, yielding `638` clean `ZWARN == 0` CatWISE matches across `30` complete `Nside=64` cells).

---

## 1. Killing the Obscured Type-2 Super-Horizon Hypothesis (`CatWISE \ Gaia = 1.00× CMB`)

Matching `CatWISE2020` (`W1 < 16.4`) against `Gaia DR4` `QsoCandidates` via exact HEALPix level-12 cells (`hp12 = source_id >> 35`, `51.5″` cells) inside our antipodal Joint Mask (`f_sky = 0.386`, `N = 1,070,679`) matches **`566,002` (`52.86%`)** to any `Gaia DR4` QSO (`508,708`, `47.51%` to `PURE_VARI_AGN`; shifted `+1° RA` random false-match rate is only `1.50%` for `PURE_VARI_AGN` and `2.45%` for all QSOs). We compute the **exact numerical Ellis–Baldwin kinematic prediction $D_{\rm CMB}$** for every subsample and magnitude shell via $\pm 5\beta$ Doppler flux perturbation on `W1` (and `G` where applicable) plus $+2\beta$ aberration (`D_CMB = 0.00704` for `ALL CatWISE W1 < 16.4`, `0.00859` for `CatWISE \ VARI`, `0.00532` for `CatWISE ∩ VARI`).

- **Live `DESI DR1` spectroscopy** (`638` `ZWARN == 0` matches; **`0.0%` stars**) confirms that the optically obscured complement `CatWISE \ Gaia` is genuinely extragalactic at cosmological redshift: **`51.6%` QSO + `48.4%` GALAXY** at **`med_z = 0.896`** (`69.8%` in `z ∈ [0.5, 1.5)`, only `5.0%` at `z < 0.3`).
- **Yet `CatWISE \ Gaia PURE_VARI_AGN` (`N = 561,971`, `52.5%` of the sample) shows ZERO anomalous excess:**
  - `Nside=64` (`+|elat| + Planck + nobs`): `3D D_par = +0.00856 ± 0.00254` (**`1.00× CMB`, `z = -0.01σ`**; `+log_star + w1cov`: `+0.00819 ± 0.00256`, `0.95× CMB`, `13.0°` from CMB).
  - `Nside=16` offline verifier: `3D D_par = +0.00876 ± 0.00282` (**`1.02× CMB`, `+0.06σ`**) | `1D = +0.00751 ± 0.00236` (**`0.87× CMB`, `-0.46σ`**).
  - In the clean polar caps (`|b| ≥ 50°`), faint obscured `W1 ∈ [15.6, 16.4) NO_Gaia` (`N = 220,806`) drops to `1D = -0.00245 ± 0.00321` (`Nside=16`: `-0.00221 ± 0.00333`).
  - Furthermore, when optical extinction leakage across `Gaia`'s faint detection edge (`G ~ 20.7`) is controlled with an extinction-fixed split (`G0_fixed < 20.5`), `CatWISE ∩ Gaia` (`+0.01130 ± 0.00275`) and `CatWISE \ (Gaia & G0_fixed < 20.5)` (`+0.01299 ± 0.00250`) are statistically identical (`0.45σ`). **The obscured Type-2 super-horizon dipole hypothesis is cleanly falsified.**

---

## 2. Collapse of Secrest's `4.2σ` Anomaly to $\Lambda$CDM Across Four Independent Clean Slices

Reproducing Secrest et al. on their full mask (`|b| ≥ 30°` + `292` circular exclusions, `N = 1,324,613`, `+|elat|`) gives `D = 0.01604 ± 0.00201`, `D_par = +0.01431 ± 0.00173` (**`2.03× CMB`, `+4.20σ`** at `Nside=64`; `Nside=16` quasi-Poisson `+0.01437 ± 0.00205`, `+3.57σ`). Slicing the **exact same official CatWISE2020 catalog** by Galactic latitude, dust, 21-cm neutral hydrogen, and `W1` magnitude collapses the anomaly to standard $\Lambda$CDM everywhere outside the mid-latitude/dusty belt:

| Subsample of Secrest `CatWISE2020` (`W1 < 16.4`, `+|elat|`) | $N$ | Exact $D_{\rm CMB}$ | `Nside=64` $D_\parallel$ (3D / 1D) | `Nside=16` Verifier $D_\parallel$ (3D / 1D) | Ratio / $z$ vs $\Lambda$CDM (`Nside=64`) |
|---|---:|---:|---:|---:|---|
| **Full Secrest `|b| ≥ 30°`** | 1,324,613 | `0.00704` | `+0.01431±0.00173` / `+0.01219±0.00151` | `+0.01437±0.00205` / `+0.01222±0.00180` | `2.03×` (`+4.20σ` 3D) |
| **Mid-Lat Belt `30° ≤ |b| < 50°` (anti)** | 646,068 | `0.00704` | `+0.01614±0.00234` / `+0.01570±0.00231` | `+0.01636±0.00295` / `+0.01593±0.00291` | `2.29×` (`+3.88σ` 3D) |
| **Polar Caps `|b| ≥ 50°` (anti)** | 621,271 | `0.00704` | `+0.00970±0.00311` / `+0.00893±0.00203` | `+0.00928±0.00336` / `+0.00881±0.00220` | **`1.27×` (`+0.93σ` 1D) / `1.38×` (`+0.86σ` 3D)** |
| **Clean `Planck EBV < 0.025`** | 605,874 | `0.00704` | `+0.00715±0.00349` / `+0.00684±0.00236` | `+0.00746±0.00371` / `+0.00695±0.00252` | **`0.97×` (`-0.08σ` 1D) / `1.02×` (`+0.03σ` 3D)** |
| **Dusty `Planck EBV ≥ 0.025`** | 718,739 | `0.00704` | `+0.01534±0.00198` (1D) | `+0.01616±0.00244` / `+0.01531±0.00235` | `2.18×` (`+4.20σ` 1D; `+2.76σ` > clean) |
| **Clean 21-cm `HI4PI < 0.020`** | 431,182 | `0.00704` | `+0.00575±0.00308` (1D) | `+0.00768±0.00513` / `+0.00592±0.00322` | **`0.82×` (`-0.42σ` 1D)** |
| **Obscured `CatWISE \ Gaia VARI`** | 561,971 | `0.00859` | `+0.00856±0.00254` (3D) | `+0.00876±0.00282` / `+0.00751±0.00236` | **`1.00×` (`-0.01σ` 3D)** |
| **Faint `68%` `W1 ∈ [15.6, 16.4)` `|b| ≥ 50°`** | 421,795 | `0.00718` | `+0.00640±0.00367` / `+0.00523±0.00240` | `+0.00667±0.00374` / `+0.00532±0.00245` | **`0.73×` (`-0.82σ` 1D) / `0.89×` (`-0.22σ` 3D)** |
| **Bright `26%` `W1 ∈ [14.5, 15.6)` `|b| ≥ 50°`** | 160,995 | `0.00660` | `+0.01599±0.00569` / `+0.01682±0.00373` | `+0.01501±0.00598` / `+0.01656±0.00392` | `2.55×` (`+2.74σ` 1D; 3D `5.6°` from CMB) |

### Exact CMB-Pole Antipodal Pair (`NGC [225°, 270°)` vs `SGC [45°, 90°)`)
Focusing directly on exact antipodal pixels along the CMB axis (`⟨cos θ_CMB⟩ = +0.940`, **identically matched `|elat| = 11.69°` and `w1cov = 146`**) isolates the mid-latitude systematic cleanly (`Nside=64` / `Nside=16`):
- **Polar half (`|b| ≥ 50°`, `677` pairs):** `N_NGC = 39,259` vs `N_SGC = 38,738` → **`D_est = +0.00711 ± 0.00381` (`1.01× CMB`, `+0.03σ`)** (`Nside=16`: `+0.00927 ± 0.00385`, `+0.58σ`).
- **Mid-latitude half (`30° ≤ |b| < 50°`, `677` pairs):** `N_NGC = 38,385` vs `N_SGC = 36,914` (`SGC` drops `-4.71%` below polar!) → **`D_est = +0.02078 ± 0.00388` (`2.95× CMB`, `+3.56σ`)** (`Nside=16`: `+0.01973 ± 0.00385`, `+3.30σ`).
- **Faint `W1 ∈ [16.1, 16.4)` across the full pair:** `D_est = +0.00686 ± 0.00448` (**`0.98× CMB`, `-0.03σ`**), while bright `W1 ∈ [14.8, 15.6)` hits `+0.02650 ± 0.00579` (`+3.37σ`).

---

## 3. Two Physical Milky Way Systematics Driving `CatWISE`'s `30° ≤ |b| < 50°` Excess

1. **Unmasked `WISE` Bright-Star Diffraction Halos (`-7.4σ` vs `-0.2σ` Gaia Control):**
   Secrest et al. filtered `ab_flags == '00'` and `cc_flags == '0000'` at the source level without masking the resulting sub-pixel artifact halos around bright Milky Way stars out of the HEALPix area. In a **within-sector fixed-effects quasi-Poisson regression** (`16` Galactic sector intercepts, completely orthogonal to any all-sky dipole, controlling for `|elat|` and `Planck EBV`):
   - `CatWISE ALL` (`Nside=64`): **`-1.84% ± 0.27%` per `1,000` `G < 14` stars (`-6.8σ`)** (`Nside=16`: `-1.59% ± 0.33%`, `-4.9σ`).
   - `CatWISE FAINT` (`W1 ∈ [15.6, 16.4)`): **`-2.38% ± 0.32%` per `1,000` `G < 14` stars (`-7.4σ`)** (`Nside=16`: `-2.05% ± 0.36%`, `-5.7σ`). Even after adding explicit Galactic latitude `|b|` inside the 16 fixed sectors, `|b|` vanishes (`-0.8σ` to `-1.2σ`) while `bright_cnt` survives at **`-5.5σ` (ALL) and `-6.2σ` (FAINT)**.
   - **`Gaia DR4 PURE_VARI_AGN` control (`0.1″` PSF, identical pixels):** **`-0.06% ± 0.28%` (`-0.2σ`, exact zero)** at `Nside=64` (`Nside=16` contrast `CatWISE_FAINT − Gaia = -2.91% ± 0.47%`, **`-6.2σ`**). Because `SGC [45°, 90°)` lies toward the inner Galactic disk (`4,983` stars/pix vs `3,595` in antipodal `NGC [225°, 270°)`), bright-star halo losses systematically suppress Anti-CMB counts at `30° ≤ |b| < 50°`.
2. **Unmodeled 21-cm `HI4PI` / SGC Cirrus Deficit (`-5.8σ` All-Sky, `-4.8σ` Anti-CMB Hemisphere):**
   Despite Secrest et al.'s `W1/W2` extinction correction, `CatWISE` density still falls sharply with zero-CIB 21-cm `HI4PI` gas (`Nside=64`: `d ln N / d EBV_HI4PI = -0.692 ± 0.119`, **`-5.8σ`**; Anti-CMB hemisphere `-0.833 ± 0.173`, **`-4.8σ`**; `Nside=16`: `-0.849 ± 0.124`, **`-6.8σ`**, Anti-CMB `-0.983 ± 0.177`, **`-5.6σ`**; CIB-free `CSFD`: `-0.294 ± 0.040`, **`-7.4σ`**). In our 16-sector face-off against `Gaia DR4`, this carves a localized **`-2.03% ± 0.40%` (`-3.8σ` vs Gaia)** deficit in `SGC [45°, 90°)` (`⟨HI4PI⟩ = 0.0312`) right on the Anti-CMB pole, where `Gaia DR4` sits cleanly on $\Lambda$CDM (`-0.36% ± 0.42%`).
3. **Paired Pixel-Level `δ_CatWISE − δ_Gaia` Difference (Shared Cosmic Variance Cancels):**
   Comparing `CatWISE` and `Gaia DR4` on identical pixels against the expected kinematic difference (`0.00704 - 0.00490 = +0.00214`) yields `+0.01379 ± 0.00273` (`+4.27σ` at `Nside=64`; `+3.86σ` at `Nside=16`) in `30° ≤ |b| < 50°`, collapsing to **`+1.27σ`** (`Nside=16`: `+0.87σ`) at `|b| ≥ 50°`, **`+1.43σ`** (`+0.49σ`) at `Planck < 0.025`, and **`+0.67σ`** (`+0.02σ`) at `HI4PI < 0.020`.

---

## 4. Live `DESI DR1` Spectroscopic Audit & Honest Zero-LEE Assessment of the `2–3σ` `z ≈ 0.5–1.5` Residual

Streaming `93,998` `DESI DR1` main-dark and `101,968` main-bright spectra (`195,966` total) via NERSC HTTP Range Requests and matching `30` complete dark+bright `Nside=64` cells (`25.2 deg²`, `1,351` CatWISE sources) yields **`638` clean (`ZWARN == 0`) spectra (`47.2%` matched, `0.0%` stars)**:

- **Local foregrounds live in `W1 < 14.5`, NOT `W1 ≥ 14.5`:** `W1 < 14.5` (`N_sp = 36`) is `36.1%` galaxies (`36.1%` at `z < 0.3`, `55.6%` at `z < 0.5`, `med_z = 0.419`), giving an exact linear-theory $\Lambda$CDM (`Planck 2018` + Eisenstein & Hu 1998 + Laurent+2017 QSO bias) clustering dipole RMS of **`D_clus,1D_rms = 0.0050`**. In contrast, `W1 ∈ [14.5, 15.6)` (`N_sp = 193`) has `med_z = 0.909` (`4.7%` at `z < 0.3`, **`D_clus,1D_rms = 0.00074`**), and `W1 ∈ [15.6, 16.4)` (`N_sp = 409`) has `med_z = 1.31` (`0.7%` at `z < 0.3`, **`D_clus,1D_rms = 0.00046–0.00100`**).
- **`Gaia DR4 XP z_qsoc` calibration:** Against `215` clean `DESI DR1` spectra, `Gaia z_qsoc ∈ [0.5, 1.5)` is **`94.4%` true `z_spec ∈ [0.5, 1.5)`** (`med_z_spec = 1.105`, only **`0.5%`** at `z < 0.5`, `D_clus,1D_rms = 0.00071`).
- **Residual `2.1–3.0σ` intermediate-$z$ hint in BOTH telescopes:** Even inside the clean polar caps (`|b| ≥ 50°`) after removing `W1 < 14.5`, `CatWISE W1 ∈ [14.5, 15.6)` retains `1D = +0.01682 ± 0.00373` (`2.55× CMB`, `+2.74σ`; `W1 ∈ [14.8, 15.6)`: `2.95×`, `+3.15σ`), whereas faint `W1 ∈ [15.6, 16.4)` sits at `+0.00523 ± 0.00240` (`0.73×`, `-0.82σ`). Independently, pure `Gaia DR4 PURE_VARI_AGN` (`|b| ≥ 50°`) drops from `1D = +0.01326 ± 0.00336` at `z ∈ [0.5, 1.5)` (`2.88×`) to `-0.00022 ± 0.00306` at `z ∈ [1.5, 4.5)` (`+2.97σ` binned difference; replicated across `G0_const`, `G0_HI4PI`, `Planck < 0.025`, and `G0 < 19.5`, and persisting at `+0.010` in disjoint `Cell 1` Gaia-only quasars at `|b| ≥ 50°`).
- **Strict Zero-Look-Elsewhere (Zero-LEE) Calibration:** Fine `0.2`-mag binning reveals a localized `3.4σ` bump in `W1 ∈ [15.2, 15.4)` (`+0.0323 ± 0.0076` at `|b| ≥ 50°`), and parameter-free unbinned continuous slopes across `[14.5, 16.4)` / `z ∈ [0.4, 3.5)` yield **`-2.15σ` (`|b| ≥ 30°`) / `-1.70σ` (`|b| ≥ 50°`) / `-0.81σ` (`Plk < 0.025`)** for `CatWISE` `d⟨W1⟩/d cos(CMB)` (`-2.34σ` / `-1.88σ` binned linear trend) and **`-2.13σ` to `-2.52σ`** for `Gaia DR4` `d⟨z_qsoc⟩/d cos(CMB)`. At `2.1–2.5σ` zero-LEE, this intermediate-$z$ residual is **not** a detection of new physics — it is a clean, falsifiable `z ≈ 0.5–1.5` target for Euclid, SPHEREx, and full-sky DESI.

---

## Reproducibility

Running the self-contained pure-NumPy verifier offline reproduces all tables, quasi-Poisson 3D/1D dipole fits, 16-sector bright-star halo controls, exact CMB antipodes, paired `CatWISE − Gaia` differences, zero-LEE slopes, `DESI DR1` spectroscopic statistics, and exact Eisenstein & Hu (1998) $\Lambda$CDM clustering dipole integrals in `< 0.5 s`:

```bash
python3 -I findings/code/catwise-gaia-dr4-desi-dipole-dissection/verify_catwise_gaia_desi_dipole.py
```

---

## References

- Chiang, Y.-K. 2023, *ApJ*, 958, 118 (CSFD CIB-corrected dust map)
- DESI Collaboration et al. 2025, *DESI Data Release 1* (`zpix-main-dark`, `zpix-main-bright`)
- Eisenstein, D. J. & Hu, W. 1998, *ApJ*, 496, 605
- Ellis, G. F. R. & Baldwin, J. E. 1984, *MNRAS*, 206, 377
- Gaia Collaboration et al. 2026, *Gaia Data Release 4* (`QsoCandidates`, `VariAgn`)
- Laurent, P. et al. 2017, *JCAP*, 07, 017
- Lenz, D., Hensley, B. S., & Doré, O. 2017, *ApJ*, 846, 38 (HI4PI 21-cm dust map)
- Planck Collaboration 2016, *A&A*, 596, A109 (GNILC dust map); 2020, *A&A*, 641, A1 (CMB dipole)
- Secrest, N. J. et al. 2021, *ApJL*, 908, L51; 2022, *ApJL*, 937, L31 (CatWISE2020 AGN dipole)

---

## Corrections
- **2026-12-17 (Withdrawn):** Following an independent technical audit and our own re-verification on `cells_nside16_catwise_gaia.csv` and `results.json`, we withdraw the claims that Milky Way bright-star halos and H I/dust templates resolve the `CatWISE2020` cosmic dipole anomaly or falsify a Type-2 explanation. Specifically: (i) full-sample template refits (`+bright stars`, `+Planck E(B−V)`, `+W1 coverage`, and `+HI4PI`) remove only `15–25%` of the amplitude (`2.04× → 1.53–1.78×`, `+1.73σ` to `+2.70σ`), shifting `D_X` while leaving the CMB-parallel `D_Y` nearly unchanged (`-0.0125 → -0.0119`); (ii) the polar (`|b| ≥ 50°`) vs. mid-latitude (`30° ≤ |b| < 50°`) difference is `0.0071 ± 0.0045` (`1.6σ`), with the polar value unable to discriminate `1×` from `2×`; (iii) the matched `CatWISE ∩ Gaia-variable` half (`N = 508,708`) yields `D_par = 0.0150 ± 0.0029` (`2.8×`, `+3.3σ` with 3 templates; `4.1×`, `+5.3σ` with `|elat|` alone), proving the `CatWISE \ Gaia` split is driven by sky-varying Gaia match completeness rather than intrinsic Type-1/Type-2 differences; and (iv) the bundled `Nside = 16` `gaia_control` bright-star slope is `+0.00861 ± 0.00301` per `1,000` stars (`+2.86σ`), indicating residual stellar contamination in the `Nside = 16` control. Companion Zenodo record `10.5281/zenodo.25332290` has been permanently retracted. Entry marked `status: withdrawn` and `withdrawn: true`.
