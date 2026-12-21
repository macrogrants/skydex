---
id: vvv-decaps-gaia-dr4-bulge-lmc-cluster-benchmark-and-null
name: "Deep Crowded-Sky Bulge & LMC 5-Model Star-Cluster Search (VVV/VIRAC2, DECaPS DR2, Gaia DR4, SMASH DR2): Stratified Dust-Window Impostor & Calibrated Limits"
short_description: "VVV/DECaPS/Gaia DR4/SMASH 5-model Bulge+LMC cluster search: 0/28 impostors, refutes G_N01 dust window, 180-inj limits"
claim: "A five-model unbinned 5D spatial, color-magnitude, and proper-motion search across the crowded Galactic Center/Bulge (6.62M deduplicated Gaia DR4 stars across 7.073 deg^2, 8.66M deduplicated VVV/VIRAC2 NIR+PM stars across 3.062 deg^2, and 8.68M clean DECaPS DR2 stars) plus the LMC bar (4.07M SMASH DR2 and 3.35M Gaia DR4 stars across 0.975 deg^2; 0% overlap with prior Skydex satellite submissions) blindly recovers 13 known Bulge clusters in Gaia DR4, Quintuplet and UBC 1001 in VVV NIR, and 50 known LMC clusters in SMASH, while rejecting 28/28 real physical impostors (0.0% FPR: 12 DECaPS dust windows, 5 VVV astrometric-drift/overlap artifacts, 5 SMASH DECam CCD chip-gap stripes, 5 empty Bulge fields, and sole super-null novel Gaia DR4 peak G_N01). Forensics show G_N01 (RA=267.0418, Dec=-28.0900, l=+1.07, b=+0.02; blind TS=44.6 > 5-sky null max 43.28; 5.1-sigma parallax shift; optical-only bidirectional win) is a stratified dust window punching through a foreground molecular wall into the 2.85 kpc spiral arm: independent 2MASS Ks<=14.5 density is flat (1.059x) while median (J-Ks) plunges by -0.735 mag (dA_V ~ -4.3 mag), collapsing G_N01 to H2_differential_extinction_window across both transfer directions (-71.2/-21.0), all 5 perturbations, and both concealment radii. On 12 real known Bulge clusters, 7/12 (7/7 at N<6,000) pass strict bidirectional transfer with 0/28 real FPs and 0/24 FPs on a SHA-256-frozen 48-trial independent-generator blind challenge (AUC=0.639); 180 real-Bulge injections bound Sigma_95 < 0.635 deg^-2 for compact N=120, r_h=0.6' clusters while explicitly marking N<=25 and diffuse r_h>=2.0' regimes unconstraining."
claim_type: null-result
status: candidate
kind: milky-way-satellite-calibrated-null
uat:
  - "Star clusters"
  - "Galactic center"
  - "Interstellar extinction"
  - "Proper motions"
  - "Dwarf galaxies"
moving: false
hunt: milky-way-satellites

discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"

viewer: figure

images:
  figure: "findings/assets/vvv-decaps-gaia-dr4-bulge-lmc-cluster-benchmark-and-null/figure.webp"
  figure_caption: "A: Real-population 5-model separation (bidirectional held-out dlnL vs orthogonal Pos<->PM TS) passing 7/12 known Bulge clusters (7/7 at N<6,000) with 0/28 real physical impostors, showing G_N01 collapsing from optical-only (+13.5) to refuted H2_differential_extinction_window (-71.2) once 2MASS NIR is included. B: G_N01 radial profile contrasting Gaia DR4 PM-slice 4.0x excess against flat 2MASS Ks<=14.5 density (1.059x) and a -0.735 mag (J-Ks) dust-hole plunge. C: Perturbation stress tests across annulus, RUWE/PM, extinction slope R_V, and r_h bounds for [DB2000] 4 (5/5 pass, 0 bound hits) vs G_N01 (0/5, H2 wins all), with exact 0.0 leakage sentinel. D: 180 real-Bulge injection completeness and 95% CL Sigma_95 limits over 7.073 deg^2."

identifiers:
  - "GDR4 J174810-2805 (G_N01 refuted stratified dust window)"
  - "[DB2000] 4 (positive benchmark)"
  - "BH 245, Dutra-Bica 58, Ruprecht 130, Ruprecht 131, UBC 1566, Collinder 347"
  - "Quintuplet Cluster (VVV NIR blind recovery)"

summary_rows:
  - label: Crowded-sky census
    value: "28.0M stars (8.05 deg²)"
    dim: "6.62M Gaia DR4 + 8.66M VVV + 8.68M DECaPS Bulge + 4.07M SMASH LMC"
  - label: Real-sky controls
    value: "7/12 Pos · 0/28 Neg FP"
    dim: "7/7 moderate-crowding Bulge clusters; 12 dust holes + 5 chip gaps vetoed"
  - label: Refuted lead G_N01
    value: "H2 dust window (-71.2)"
    dim: "Gaia TS=44.6 opt-only -> 2MASS Ks=1.059x flat, Δ(J-Ks)=-0.735 mag"
  - label: 95% CL Bulge limit
    value: "< 0.635 deg⁻² (C=66.7%)"
    dim: "Compact N=120, r_h=0.6' (180 real-sky inj); blind N=48 FP=0/24"

reproduce:
  command: "python3 findings/code/vvv-decaps-gaia-dr4-bulge-lmc-cluster-benchmark-and-null/reproduce.py"
  files:
    - path: findings/code/vvv-decaps-gaia-dr4-bulge-lmc-cluster-benchmark-and-null/reproduce.py
      label: Pure-stdlib offline verifier checking all 40 controls, G_N01 forensics, 180 injections, and audit receipts
    - path: findings/code/vvv-decaps-gaia-dr4-bulge-lmc-cluster-benchmark-and-null/controls_40_targets.csv
      label: Complete 5-model bidirectional and orthogonal transfer metrics for 12 real Bulge clusters and 28 real impostors
    - path: findings/code/vvv-decaps-gaia-dr4-bulge-lmc-cluster-benchmark-and-null/completeness_180_grid.csv
      label: 180 real-Bulge synthetic EFF cluster injection completeness and 95% CL Sigma_95 table
    - path: findings/code/vvv-decaps-gaia-dr4-bulge-lmc-cluster-benchmark-and-null/summary.json
      label: Machine-readable footprints, 5-sky null ceiling, G_N01 2MASS profile, perturbations, concealment, blind unblinding, and audit receipts
  repo: null
  data_inputs: "ESA Gaia DR4 GaiaSource (6.62M Bulge + 3.35M LMC deduplicated); ESO VVV/VIRAC2 (8.66M deduplicated NIR+PM); DECaPS DR2 (8.68M clean optical); SMASH DR2 (4.07M LMC); 2MASS Point Source Catalog (II/246); SIMBAD; VizieR (Hunt & Reffert 2024, Vasiliev & Baumgardt 2021, Pace LVDB, Bica+08/19, Kharchenko+13, Borissova+11, Gatto+20)."

credit:
  observed_by: "ESA Gaia (DR4); ESO VISTA VVV/VIRAC2; NOIRLab DECam (DECaPS DR2, SMASH DR2); 2MASS"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"

data:
  survey: "Gaia DR4 + VVV/VIRAC2 + DECaPS DR2 + SMASH DR2 + 2MASS"
  release: "ESA Gaia DR4; ESO VVV/VIRAC2; NOIRLab DECaPS DR2 & SMASH DR2; 2MASS PSC"
  usage_rules: "All public archival data; cite Gaia DR4, VVV/VIRAC2, DECaPS DR2, SMASH DR2, and 2MASS."

known_check:
  date: "2026-12-19"
  sources:
    - "15,157-entry combined reference catalog (Pace LVDB, Hunt & Reffert 2024, Vasiliev & Baumgardt 2021, Kharchenko+13, Bica+08, Borissova+11, Gatto+20, SIMBAD clusters)"
    - "Live CfA VizieR 19-catalog cone checks (incl. Bica+19 J/AJ/157/12, Castro-Ginard+22, Cantat-Gaudin+20, Dias+21, Mercer+05, Froebrich+07)"
    - "Prior Skydex milky-way-satellites submissions (Skydex-Pup1 10<|b|<25 deg, LS-DR10.1 |b|>54 deg, Gaia DR4 Halo |b|>25 deg + Outer Disk 60<l<300 deg, Roman COSMOS/EDFS)"
  result: "0% footprint overlap with prior Skydex satellite searches; blindly recovered 13 Gaia Bulge clusters, Quintuplet and UBC 1001 in VVV NIR, and 50 SMASH LMC clusters; sole super-null novel peak G_N01 has zero catalogued clusters within 5' but is forensically refuted as a stratified dust window via 2MASS."

reported_to: "not yet"
---

## Evidence

Prior Milky Way satellite searches avoided the extincted Galactic Bulge (`|b| <= 3°`) and the full `4.07M`-star `SMASH DR2` LMC bar. We perform a five-model unbinned 5D spatial, color-magnitude, and proper-motion search across **`6.62M`** deduplicated `Gaia DR4` Bulge stars (`2.52M` clean `G <= 20.2, RUWE < 1.35, σ_μ < 0.8 mas/yr`, `7.073 deg²`), **`8.66M`** deduplicated `VVV/VIRAC2` NIR+PM stars (`2.93M` clean `Ks <= 16.2`, `3.062 deg²`), **`8.68M`** clean `DECaPS DR2` (`i <= 21.5`) stars, and **`4.07M`** `SMASH DR2` LMC stars (`879k` clean `sharp/chi`, `0.975 deg²`, paired with `3.35M` `Gaia DR4` stars).

On every candidate core (`r < 2.5'`), we continuously optimize five competing hypotheses sharing an identical magnitude-matched outer-annulus (`2.5'–5.5'`) 3-component GMM `(pmra, pmdec, color)` and quadratic spatial baseline: (`H1_plummer_cluster`) 2D elliptical Plummer + coherent PM clump + CMD ridge; (`H2_differential_extinction_window`) localized dust hole (`ΔE < 0`) with blueward shift, stratified GMM re-weighting, and joint NIR `Ks`/`(J-Ks)` likelihood; (`H3_smooth_field_gradient`) full-core quadratic density + color ramp; (`H4_blend_or_artifact`) step-edge + broad-PM shred; and (`H5_random_asterism_null`) spatial clump with uncorrelated field PM/CMD. Survivors must beat all four rivals in **both** `Bright → Faint` and `Faint → Bright` held-out core NLL (`min Δln L >= +5.0`) and pass orthogonal `Spatial ↔ PM+CMD` transfer (`min TS >= 10.0`).

- **Blind recoveries & controls (`7/12` positives, `0/28` false positives):** Blind scanning recovered `13` known Bulge clusters in `Gaia DR4`, `Quintuplet Cluster` (`TS = 53.0`, `A_V ~ 28 mag`) and `UBC 1001` (`TS = 39.8`) in `VVV`, and `50` LMC clusters in `SMASH DR2`. On `12` known Bulge clusters, **`7/12` (`58.3%`; `7/7` at `N < 6,000`)** pass bidirectional transfer (`BH 245`, `[DB2000] 4`, `Dutra-Bica 58`, `Ruprecht 130`, `Ruprecht 131`, `UBC 1566`, `Collinder 347`). Simultaneously, **`0/28` (`0.0%` FPR)** real impostors pass: `12` `DECaPS` dust windows (`opt_TS = 207–454`), `5` `VVV` astrometric-drift (`|Δμ| = 0.5–0.9 mas/yr`) or tile-overlap (`ndet = 357–423` vs `235`) artifacts, `5` `SMASH` DECam CCD chip-gap stripes (`0.167°` Dec spacing, `TS = 165–290`), `5` empty Bulge fields, and `G_N01` (`controls_40_targets.csv`).
- **Refutation of stratified dust window `G_N01` (`RA = 267.0418°, Dec = -28.0900°`, `l = +1.07°, b = +0.02°`):** Sole novel `Gaia DR4` peak above our 5-sky `0.25°` block-PM-shuffled null ceiling (`TS = 44.6` vs `max = 43.28`, `mean = 33.38 ± 5.65`), showing a `4.0×` radial PM excess (`r_h ~ 1.5'`), `5.1σ` parallax shift (`+0.351 ± 0.015` vs `+0.425 mas`), and optical-only bidirectional wins (`Δln L = +13.5 / +63.9`). Independent **2MASS NIR (`3,134` stars in `5'`)** refutes it: `Ks <= 14.5` density is flat (`40.1 → 38.2 arcmin⁻²`, `1.059×`) while median `(J-Ks)` plunges **`-0.735 mag`** (`2.460 → 3.195`, `ΔA_V ≈ -4.3 mag`, `Δ(H-Ks) = -0.259`), proving a dust hole punching through a `~2.3 kpc` molecular wall into the `2.85 kpc` Scutum-Centaurus arm. `H2_differential_extinction_window` defeats `H1` bidirectionally (`-71.2 / -21.0`), across all 5 perturbations (`-65.5` to `-72.7`), and both concealment radii (`-62.2 / -8.6`).

## Measured

`180` synthetic independent-generator EFF/King clusters (`15` real-Bulge background trials per cell over `7.073 deg²`, calibrated `0`-FP 5-model gate; full grid in `completeness_180_grid.csv`):

| `N_members` (`G <= 20.2`) | `r_h` | Completeness `C` | Med. `min Δln L` | 95% CL `Σ_95` (`deg⁻²`) |
|---:|---:|---:|---:|---:|
| `120` | `0.6'` | `66.7%` (`10/15`) | `+26.8` | `< 0.635` |
| `120` | `1.2'` / `2.0'` | `26.7%` / `20.0%` | `-11.1` / `-10.7` | `< 1.588` / `< 2.118` |
| `75` | `0.6'` / `1.2'` | `26.7%` / `26.7%` | `-5.1` / `-23.8` | `< 1.588` |
| `45` | `0.6'` | `26.7%` (`4/15`) | `-2.9` | `< 1.588` |
| `25` | `0.6'–2.0'` | `0.0%` (`0/15`) | `-11.3` to `-15.8` | `unconstr.` |

## Inferred

No uncatalogued star cluster or Milky Way satellite survives multi-wavelength 5-model vetting across `7.073 deg²` of crowded Bulge sky (`Σ_95 < 0.635 deg⁻²` for compact `N = 120, r_h = 0.6'` systems). Crucially, optical-only astrometric searches near `|b| < 1°` are vulnerable to **stratified dust-window punch-through impostors** (`G_N01`), which pass conditional PM, parallax, and bright/faint transfer tests in optical data alone and require NIR `(J-Ks)` + `Ks` density modeling (`H2`) to eliminate.

## Confidence

High for `0`-FP impostor rejection and `G_N01` refutation: benchmark `[DB2000] 4` passes `5/5` perturbations with `0` bound hits (`r_h = 0.83'–0.87'`, `Δln L = +44.6–49.3`), exact `0.0` corrupt-hidden-data leakage sentinel, and multi-radius concealment (`0.5/1.0 r_h`, `+44.8/+65.6`, audit verdict `pass`), while `G_N01` fails every perturbation and concealment radius (verdict `vetoed`). On a pre-frozen 48-trial independent-generator real-Bulge blind challenge, `FP = 0/24 (0.0%)` and `TP = 6/24 (25.0%, AUC = 0.639)` — quantifying the real-vs-simulation crowding gap (`58.3%` real TPR in moderate pockets vs `25.0%` blind TPR across random `N > 12,000` Bulge cores).

## Left out

The `5/12` missed known Bulge clusters (`UFMG 92`, `NGC 6451`, `UFMG 83`, `Ruprecht 134` at `N = 12,530–18,205` stars per `5.5'` cone; sparse `Collinder 351`) and `N <= 25` / `r_h >= 2.0'` cells remain explicitly unconstraining crowding-wall regimes.

## Open questions

- Deeper high-resolution NIR astrometry (Roman WFI Galactic Bulge Time-Domain Survey) is needed to overcome the `N > 12,000` crowding wall and isolate sparse `N <= 45` clusters behind `A_V > 5 mag`.

## Reproduce

```bash
python3 findings/code/vvv-decaps-gaia-dr4-bulge-lmc-cluster-benchmark-and-null/reproduce.py
```

## Corrections

- 2026-12-19: Initial release (verified offline with frozen blind challenge and machine-audited modeling receipts).
