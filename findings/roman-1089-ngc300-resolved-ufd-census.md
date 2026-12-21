---
id: roman-1089-ngc300-resolved-ufd-census
name: "First Space-Resolved NASA Roman WFI Ultra-Faint Dwarf Census Around NGC 300 (M_V ~ -5.4)"
short_description: "First NASA Roman WFI (170 skycells, 526k stars) NGC 300 UFD census: M_V,50=-5.44 to -6.08 & 2 outer-disk GCs"
claim: "Using 170 overlapping dual-band (F062+F158, 0.055 arcsec/px) NASA Nancy Grace Roman Space Telescope WFI Level-4 skycells (PID 1089; 0.3987 deg^2; 837,702 deduplicated sources; 526,315 point-source stars; F158_TRGB=21.80 AB; outer-halo turnover F158=27.10 AB = 5.30 mag below TRGB), I perform the first space-resolved ultra-faint dwarf (UFD) satellite census around NGC 300 (d=2.02 Mpc, mu=26.53 mag). Over the uniform-depth, bright-star-vetoed outer halo (A_halo=0.2408 deg^2; deprojected r_ell=14.5-44.3 arcmin = 8.5-26.0 kpc; projected R_proj=6.0-18.2 kpc; 8,400 metal-poor RGB stars), a five-model gradient-aware Inhomogeneous Poisson Point Process (IPPP) scan on a 3.0 arcsec grid paired with a 500-trial global look-elsewhere Monte Carlo null (Z_99=5.77) and a joint Plummer profile gate (Delta BIC >= +15) yields 0/10 surviving UFD candidates (max real Delta BIC=+13.41 vs +41.7 to +186.6 median for 2D injected UFD benchmarks). From 1,500 live 2D star-level Plummer injections across M_V in [-4.0, -8.5] and r_h in [30, 500] pc evaluated under the full joint gate (conservative RGB frequency eta_RGB,eff=0.85e-3 L_V,sun^-1), Roman WFI achieves 50% completeness down to M_V,50=-5.44 (r_h=30 pc), -5.79 (60 pc), -6.08 (100 pc), -6.42 (180 pc), -7.17 (300 pc), and -8.08 (500 pc) — 2.42 to 3.06 mag fainter than ground-based DECam (M_V~-8.5) — setting 95% CL surface-density upper limits Sigma_95 < 12.4-14.1 deg^-2 at M_V=-7.0 (r_h=30-100 pc). Direct 0.055 arcsec/px Roman L3 pixel vetting resolves a 43-star clump (V01) into a bright M-dwarf PSF with 6-fold spikes and isolates a shallow southwest corner tile, while a companion empirical-PSF-convolved 2D Sersic and DESI Legacy Surveys DR10 color search finds two uncatalogued outer-disk globular cluster candidates (NGC300-ROMAN-GC1, r_e=2.13 pc, g-r=+0.53; NGC300-ROMAN-GC2, r_e=5.85 pc, g-r=+0.82; 0 matches in Olsen+2004/Nantais+2010) requiring spectroscopic radial-velocity confirmation."
claim_type: null-result
kind: local-volume-resolved-dwarf-limits
moving: false
hunt: nearby-ultrafaint-resolved-galaxies

discoverer: "@wilsoncwfung"
discovered_date: "2026-12-20"

uat:
  - "Dwarf galaxies"
  - "Dwarf spheroidal galaxies"
  - "Galaxy stellar halos"
  - "Globular star clusters"
  - "Red giant branch"

viewer: figure

images:
  figure: "findings/assets/roman-1089-ngc300-resolved-ufd-census/figure.webp"
  figure_caption: "Four-panel synthesis of the NASA Roman WFI (PID 1089) resolved-star UFD census around NGC 300 (d=2.02 Mpc): (a) 170-skycell mosaic (0.3987 deg^2, 526,315 point sources) with r_ell=14.5 arcmin (8.5 kpc) outer-halo cut, top 10 real peaks P01-P10 (0/10 pass joint gate), H3 M-dwarf veto V01, and two outer-disk GC candidates; (b) space-resolved CMD reaching F158=27.10 AB (+5.30 mag below the TRGB at 21.80 AB) and the 8,400-star outer-halo metal-poor RGB box; (c) measured multi-scale Z_local vs strict outer-halo Plummer IPPP Delta BIC separating all 10 real peaks (max Delta BIC=+13.41) from 2D injected UFD benchmarks (+41.7 to +186.6) and the 500-trial MC null (Z_99=5.77); (d) 1,500-trial 2D star-level joint-gate completeness matrix across uniform 0.5 mag M_V steps and six r_h scales, probing 2.42-3.06 mag fainter than ground-based DECam (red dashed line)."

coords:
  ra_deg: 13.72283
  dec_deg: -37.68439
  epoch_mjd: 60600.0

identifiers:
  - "NGC 300"
  - "NGC300-ROMAN-GC1"
  - "NGC300-ROMAN-GC2"
  - "WISEA J005501.10-375121.1"

summary_rows:
  - label: Roman WFI mosaic
    value: "170 skycells · 0.3987 deg²"
    dim: "F062+F158 (0.055 arcsec/px) · 837,702 sources · 526,315 stars · +5.30 mag below TRGB"
  - label: Clean outer halo
    value: "0.2408 deg² · 8,400 MP-RGB"
    dim: "r_ell = 14.5'-44.3' (8.5-26.0 kpc) · R_proj = 6.0-18.2 kpc · bright-star + corner-tile masked"
  - label: Five-model IPPP audit
    value: "0/10 joint-gate survivors"
    dim: "500-trial MC Z_99=5.77 · max real dBIC=+13.41 vs +41.7 to +186.6 injected UFDs"
  - label: 2D joint-gate limits
    value: "M_V,50 = -5.44 to -6.08"
    dim: "1,500 2D star-level injections (r_h=30-100 pc) · 2.42-3.06 mag deeper than DECam"
  - label: 95% CL surface density
    value: "< 12.4 - 14.1 deg^-2"
    dim: "At M_V = -7.0 (r_h = 30-100 pc) · Sigma_95 < 13.0 deg^-2 at M_V = -8.0 (30 pc)"
  - label: Outer-disk GC cands
    value: "N = 2 (r_e = 2.13, 5.85 pc)"
    dim: "PSF-deconvolved Sersic + LS-DR10 colors (g-r = +0.53, +0.82) · 0 matches Olsen+04/Nantais+10"
  - label: Archival preprint DOI
    value: "10.5281/zenodo.25450092"

links:
  - label: "Zenodo Preprint, Full Manuscript & Reproduction Code (DOI: 10.5281/zenodo.25450092)"
    url: "https://doi.org/10.5281/zenodo.25450092"
  - label: "STScI NASA Roman PID 1089 Public Archive"
    url: "https://stpubdata.s3.amazonaws.com/roman/public/1089/"
  - label: "DESI Legacy Imaging Surveys DR10"
    url: "https://www.legacysurvey.org/dr10/"

reproduce:
  command: "python3 findings/code/roman-1089-ngc300-resolved-ufd-census/reproduce.py"
  files:
    - path: "findings/code/roman-1089-ngc300-resolved-ufd-census/reproduce.py"
      label: "Pure-stdlib offline verification script auditing all 10 peaks, 500-trial MC null, 1,500-trial completeness limits, 95% CL bounds, and 2 outer-disk GC candidates"
    - path: "findings/code/roman-1089-ngc300-resolved-ufd-census/results_summary.json"
      label: "Frozen v2 census ledger: mosaic geometry, H0 halo profile, top 10 peaks, 6 2D UFD benchmarks, 1,500-trial 2D completeness matrix, and PSF-deconvolved GC parameters"
  data_inputs: "NASA Roman Space Telescope commissioning PID 1089 Level-4 dual-band F062+F158 drizzled catalogs (170 skycells) and Level-3 0.055 arcsec/px ASDF coadd cutouts, ESA Gaia DR3 astrometry, DESI Legacy Surveys DR10 optical photometry, NED, Olsen+2004 (J/AJ/127/2674), and Nantais+2010 (J/AJ/139/1178)."

credit:
  observed_by: "NASA Nancy Grace Roman Space Telescope (STScI PID 1089), ESA Gaia DR3, and DESI Legacy Imaging Surveys DR10"
  measured_by: "@wilsoncwfung"
  found_by: "@wilsoncwfung"

data:
  survey: "NASA Roman Space Telescope WFI (PID 1089; F062, F158, F184), ESA Gaia DR3 & DESI Legacy Surveys DR10"
  release: "Public STScI Roman Commissioning PID 1089 (Dec 2026), Gaia DR3 & LS-DR10"
  usage_rules: "STScI NASA Roman public commissioning data policy; ESA Gaia and NOIRLab LS-DR10 open data policies"

known_check:
  date: "2026-12-20"
  sources:
    - "Zero overlap with prior DECam Sculptor outer-halo Skydex census (which explicitly excluded Dec = -40 to -35 around NGC 300) and all other nearby-ultrafaint-resolved-galaxies submissions"
    - "NASA/IPAC Extragalactic Database (NED), SIMBAD, Pace Local Volume Database, and Sand et al. (2024) Sculptor A/B/C dwarfs"
    - "NGC 300 globular cluster catalogs of Olsen et al. (2004, J/AJ/127/2674) and Nantais et al. (2010, J/AJ/139/1178) plus direct 0.055 arcsec/px Roman L3 pixel cutouts"
  result: "0/10 surviving outer-halo UFD candidates under the joint gate (Z_local >= 5.77 and IPPP Delta BIC >= +15); V01 resolved as a bright M-dwarf PSF halo; 2 uncatalogued outer-disk globular cluster candidates (0 matches in Olsen+2004/Nantais+2010) isolated for spectroscopic RV follow-up."

reported_to: "Zenodo archival preprint (10.5281/zenodo.25450092); flagship manuscript prepared for peer-reviewed journal submission"
---

## Summary

Ground-based optical resolved-star searches in the Sculptor Group (d ≈ 2.0 Mpc) are seeing-limited to M_V ≲ −8.5, leaving the ultra-faint dwarf (UFD; M_V ≳ −7.5) regime largely unexplored beyond the Local Group. Directly addressing the space-resolution open question of the prior DECam Sculptor outer-halo audit (`sculptor-outer-halo-five-model-ippp-dwarf-limits`, which excluded Dec = −40° to −35° around NGC 300), I present the **first space-resolved NASA Roman Space Telescope WFI ultra-faint dwarf satellite census** around **NGC 300** (PID 1089; d = 2.02 Mpc, μ = 26.53 mag, E(B−V) = 0.011 mag).

Across **170 dual-band (`F062` + `F158`, `0.055"/px`) Level-4 skycells** (`0.3987 deg²`), I assemble **837,702 unique sources** (**526,315 point-source stars**, **167,559 galaxies**), reaching `F158 = 27.10 AB` (**5.30 mag below the empirical TRGB at `21.80 AB`**).

## Five-Model Gradient-Aware IPPP Audit & 1,500-Trial 2D Limits

Over the uniform-depth, bright-star-vetoed outer halo (`A_halo = 0.2408 deg²`; deprojected `r_ell = 14.5'–44.3' = 8.5–26.0 kpc`; projected `R_proj = 6.0–18.2 kpc`; **8,400 metal-poor RGB stars** in `21.90 <= F158 <= 25.40 AB`), I mask `12"` halos around 270 bright stars (`F158 < 18.2 AB`) and a single-exposure southwest corner tile (`0.0223 deg²`, median `S/N_F158 = 34.7` vs `~46`). NGC 300's smooth outer halo follows an exponential profile (`h_r = 8.77' = 5.2 kpc`) plus a `0.18 stars/arcmin²` floor.

A gradient-aware `3.0"` Poisson matched-filter scan (`r_h = 30–500 pc`) paired with a **500-trial global Monte Carlo null** (`Z_99 = 5.77`) and a continuous **strict outer-halo Plummer IPPP gate** (`Delta BIC >= +15`, `1.0"` integration) finds **`0/10` surviving UFD candidates**: diffuse `500 pc` disk asymmetries (`P01–P03`) collapse to `Delta BIC = -12.93 to -12.42`, and the highest real peak (`P04`) reaches `Delta BIC = +13.41` (`Z = 5.39 < 5.77`), vs `+41.7` to `+186.6` median for 2D injected UFD benchmarks. Direct `0.055"/px` Roman L3 cutouts resolve a 43-star clump (`V01`, `8.7 kpc`) into a bright M dwarf with 6-fold diffraction spikes (`H3` veto) and confirm blank sky at `P05` (`8.3 kpc`).

From **1,500 live 2D star-level Plummer injections** evaluated under the full joint gate (`eta_RGB,eff = 0.85e-3 L_V,sun^-1`, `+0.29/-0.33 mag` systematic), Roman WFI reaches **2.42–3.06 mag fainter** than ground-based DECam (`M_V,50 = -8.5`):

| `r_h` (pc) | `M_V,50` | `M_V,90` | `C(-6.0)` | `C(-7.0)` | `C(-8.0)` | `Sigma_95(-7.0)` (`deg^-2`) |
|---:|---:|---:|---:|---:|---:|---:|
| 30 | -5.44 | -6.62 | 80% | 96% | 92% | < 13.0 |
| 60 | -5.79 | -6.45 | 72% | 100% | 96% | < 12.4 |
| 100 | -6.08 | -7.25 | 44% | 88% | 92% | < 14.1 |
| 180 | -6.42 | -7.35 | 16% | 76% | 88% | < 16.4 |
| 300 | -7.17 | — | 12% | 36% | 76% | < 34.6 |
| 500 | -8.08 | — | 0% | 4% | 48% | — |

## Two Uncatalogued Outer-Disk Globular Cluster Candidates

A companion Roman + Gaia DR3 + LS-DR10 morphological/color search (`r_ell >= 8.0'`, `0.35 <= g-r <= 0.90`) with direct `0.055"/px` L3 vetting isolates two spike-free, empirical-PSF-deconvolved spheroids with **0 matches within `18"`** in Olsen et al. (2004) or Nantais et al. (2010):

- **`NGC300-ROMAN-GC1`** (`13.68550, -37.85100`, `R_proj = 6.0 kpc`, `r_ell = 14.4'`): `F158 = 19.64 AB`, `g-r = +0.53`, `r-z = +0.69`, PSF-deconv `r_e = 2.13 pc` (`q = 0.93`), `NED = None`.
- **`NGC300-ROMAN-GC2`** (`13.75468, -37.85588`, `R_proj = 6.1 kpc`, `r_ell = 13.9'`): `F158 = 18.33 AB`, `g-r = +0.82`, `r-z = +0.61`, PSF-deconv `r_e = 5.85 pc` (`n = 3.97, q = 0.86`), `NED = WISEA J005501.10-375121.1`.

Both await optical radial-velocity spectroscopy to confirm NGC 300 membership (`v_helio ~ +144 km/s`). Run `python3 findings/code/roman-1089-ngc300-resolved-ufd-census/reproduce.py` to verify all frozen tables and bounds; full 9-page manuscript and data archive are on Zenodo ([DOI: 10.5281/zenodo.25450092](https://doi.org/10.5281/zenodo.25450092)).
