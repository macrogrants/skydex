---
id: desi-dr1-gaia-dr4-four-faint-hvs-and-disk-ejecta
name: 'Gaia DR4 4444095982221534720 + 3: Four Faint DESI DR1 × Gaia DR4 Hypervelocity and Disk-to-Halo Ejecta'
batch_count: 4
short_description: Four novel faint (G=16.8–19.2) DESI DR1 × Gaia DR4 hypervelocity, Sgr A*-aligned, and disk-ejected stars
claim: Four previously unreported faint (G = 16.8–19.2) DESI DR1 MWS × Gaia DR4 stars—an unbound F-subgiant HVS (v_GSR = +591 km/s, P_ub = 0.97–1.00), a two-tile solar-metallicity disk runaway (ΔRV = 1.3 km/s over 58 d), a super-solar outer-halo giant ejecta, and a bound Sgr A*-aligned A/F star (r_min = 0.30 kpc)—pass five continuously optimized competing models, bidirectional B ↔ R+Z spectral transfer, 7/7 perturbations, and 0/20 real-sky false-positive calibration.
claim_type: new discovery
status: candidate
kind: hypervelocity-star
moving: false
hunt: galactic-centre-cluster-hvs
uat:
- Hypervelocity stars
- High-velocity stars
- Galactic center
- Halo stars
- Galaxy kinematics
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/desi-dr1-gaia-dr4-four-faint-hvs-and-disk-ejecta/figure.webp
  figure_caption: 'Four-panel Competing-Model verification of four faint (G = 16.8–19.2) DESI DR1 × Gaia DR4 ejecta candidates: (A) McMillan17+LMC 6D backward orbits in (R, Z), (B) raw DESI B-arm vs R-arm transfer separating real stars from caught TiO alias Gaia DR4 3252216100582813440, (C) competing-model ΔNLL margins over four rivals, and (D) frozen blinded N=40 mock calibration (20/20 TP, 0/20 FP) versus real-sky controls (4/6 TP, 0/20 FP).'
summary_rows:
- label: Lead unbound HVS (D1)
  value: Gaia DR4 4444095982221534720 (G=19.17, v_GSR=+590.8 km/s)
  dim: v_GC = 664 km/s; P_unbound = 1.00 / 1.00 / 0.97 across 3 potentials; dNLL = +14.6
- label: 3 Disk/halo ejecta
  value: D2 (3669779216306168320), D3 (998251485942068864), D4 (1156425343222696832)
  dim: Faint DESI DR1 B/R+Z verified (G=16.8–19.0); v_GC = 402–434 km/s
reproduce:
  command: python3 reproduce.py
  files:
  - path: findings/code/desi-dr1-gaia-dr4-four-faint-hvs-and-disk-ejecta/reproduce.py
    label: Pure-stdlib offline verification script
  - path: findings/code/desi-dr1-gaia-dr4-four-faint-hvs-and-disk-ejecta/blind_predictions_frozen.json
    label: Frozen blinded challenge artifact (blind_predictions_frozen.json)
  - path: findings/code/desi-dr1-gaia-dr4-four-faint-hvs-and-disk-ejecta/blind_truth_key.json
    label: Frozen blinded challenge artifact (blind_truth_key.json)
  - path: findings/code/desi-dr1-gaia-dr4-four-faint-hvs-and-disk-ejecta/candidates_4_summary.csv
    label: Derived summary and verification table (candidates_4_summary.csv)
  - path: findings/code/desi-dr1-gaia-dr4-four-faint-hvs-and-disk-ejecta/modelling_v2_frozen.json
    label: Frozen verification artifact (modelling_v2_frozen.json)
credit:
  observed_by: DESI Collaboration (DR1 MWS / SPARCL) and ESA Gaia DR4
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: DESI DR1 Milky Way Survey (rvpix-main-bright & rvpix-main-dark + SPARCL 1D B/R/Z spectra); ESA Gaia DR4 TAP (gaiadr4.gaia_source, ap_xp, nss_two_body_orbit, all_source_rvs); Vasiliev & Baumgardt (2021) Globular Clusters & Hunt & Reffert (2024) Open Clusters
  release: Public archival releases (see reproduce.data_inputs)
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  checked_date: 2026-12-19
  sources:
  - All 13 existing Skydex galactic-centre-cluster-hvs submissions (110 Gaia IDs, 5 DESI IDs excluded)
  - SIMBAD (10 arcsec ICRS cone + bibcodes)
  - VizieR (Brown+14, Li+21, Marchetti+19/21, Geier+19, Culpan+22)
  - arXiv full-text search by Gaia source_id
  - SDSS DR17 specobj cross-match (Astro Data Lab TAP)
  result: Zero matches for all four stars in SIMBAD, VizieR HVS/sdB catalogs, arXiv, SDSS DR17, or prior Skydex submissions.
---

## Evidence

We scanned 4,427,829 DESI DR1 Milky Way Survey spectra (2,364,864 clean `G = 14.0–19.5` stars below Gaia RVS's brightness cutoff) and cross-matched 271 6D orbit finalists against official 66-month ESA Gaia DR4 (`gaia_source`, `ap_xp`, `nss_two_body_orbit`, `all_source_rvs`). All 110 Gaia IDs and 5 DESI IDs from the 13 prior Skydex `galactic-centre-cluster-hvs` submissions and classic HVS/D6/S5-HVS1 catalogs were excluded upfront.

Each finalist was tested with five continuously optimized competing models (`H1` ejection origin, `H2` bound halo/GSE, `H3` Lutz-Kelker distance inflation, `H4` RV alias or binary kick, `H5` symmetric forward-time `+t` null), bidirectional DESI `B`-arm $\leftrightarrow$ `R+Z`-arm held-out transfer, `5D` astrometry $\leftrightarrow$ concealed `RV` transfer, 4-potential $\times$ 1,000 Monte Carlo draws (`MWPotential2014`, `McMillan17`, `Cautun20`, `Cautun20+LMC`), `±0.025 mas` zero-point shifts, corrupt-hidden-data (`+1e5`) leakage checks (`max_delta = 0.0`), and two-radius (`±15 Å` vs `±35 Å`) `Hα` + Ca II concealment.

Four novel stars pass every modeling gate (`verdict = pass`, `7/7` perturbations, zero vetoes):

1. **D1 — Gaia DR4 4444095982221534720** (`G = 19.17`, F-subgiant, `[Fe/H] = -1.42`): Unbound in all four potentials (`v_GSR = +590.8 km/s`, `v_GC = 664 km/s`, `P_ub = 1.00/1.00/0.97/0.97`). Even compressed to `d_gspphot = 5.22 kpc`, `v_GC = 618 km/s` stays unbound, neutralizing `H3`. Its backward orbit passes `1.82 kpc` from Sgr A* (`R_disk = 2.6 kpc`, `15.4 Myr` ago, `v_ej = 711 km/s`).
2. **D2 — Gaia DR4 3669779216306168320** (`G = 16.77`, `[Fe/H] = +0.01`, `[α/Fe] = +0.05` G-dwarf): Two DESI tiles 58 days apart give `+270.30 ± 0.55` and `+271.58 ± 0.63 km/s` (`ΔRV = +1.28 ± 0.84 km/s`), ruling out a close-binary spike (`H4`). Parallax (`3.39`), `d_gspphot` (`3.41`), and `d_spec` (`3.59 kpc`) match within 6%; it is outbound at `Z = +2.95 kpc`, `v_GC = 434 km/s` from `R_disk = 6.1 kpc` (`8.1 Myr` ago, `v_ej = 386 km/s`).
3. **D3 — Gaia DR4 998251485942068864** (`G = 18.08`, `[Fe/H] = +0.17`, `[α/Fe] = -0.17` giant): Outbound outer-halo ejecta (`Z = +9.6–13.3 kpc`, `v_GSR = +413.2`, `v_GC = 434 km/s`), unbound in `MWPotential2014` (`1.00`) and `McMillan17` (`0.95`), bound in heavier `Cautun20` (`0.07`).
4. **D4 — Gaia DR4 1156425343222696832** (`G = 19.01`, 2 exposures, A/F star, `[Fe/H] = -1.50`): Traces directly through Sgr A* (`r_min = 0.26–0.30 kpc` at `d = 12.5–13.2 kpc`, `+0.54σ` from DR4 parallax; `t = 21.6 Myr`, `v_ej = 665 km/s`), winning both spectral (`B ↔ R+Z`) and kinematic (`5D → RV` error `94.7 km/s`, `RV → PA_pm` error `5.1°`) transfers.

## Measured

| ID | Gaia DR4 `source_id` | `G` | `RV` (`B`/`R+Z`) km/s | `v_GSR` | `[Fe/H]` | `d` (`d_GSP`) kpc | `v_GC` | `P_ub` (14/M/C) | `ΔNLL` |
|---|---|---|---|---|---|---|---|---|---|
| D1 | `4444095982221534720` | 19.17 | `+473.5` (`+459`/`+490`) | `+590.8` | `-1.42` | `19.0` (`5.2`) | `664` | `1.00/1.00/0.97` | `+14.6` |
| D2 | `3669779216306168320` | 16.77 | `+271.1` (`+271`/`+274`) | `+266.6` | `+0.01` | `3.64` (`3.41`) | `434` | `0.03/0.00/0.00` | `+15.0` |
| D3 | `998251485942068864` | 18.08 | `+337.1` (`+314`/`+334`) | `+413.2` | `+0.17` | `41.1` (`28.2`) | `434` | `1.00/0.95/0.07` | `+9.8` |
| D4 | `1156425343222696832` | 19.01 | `+275.3` (`+270`/`+280`) | `+299.2` | `-1.50` | `14.1` (`19.8`) | `402` | `0.18/0.06/0.02` | `+6.7` |

## Inferred

D1 is a distance-robust unbound hypervelocity candidate consistent with an inner-Galaxy ejection `~15 Myr` ago. D2 and D3 exhibit thin-disk solar/super-solar metallicities incompatible with metal-poor halo accretion (`H2`), favoring disk dynamical or supernova-binary ejections. D4 is a bound (`P_ub = 0.06` in `McMillan17`) Sgr A*-aligned trajectory candidate.

## Confidence

High for radial velocities, Gaia DR4 astrometry, and novelty; moderate for single-epoch origin assignment. On an independent-generator `N = 40` blinded synthetic challenge cryptographically frozen before unblinding, the 5-model classifier scored `20/20` TPR, `0/20` FPR, and `ROC-AUC = 1.000`. On 26 real-sky DESI controls, it achieved `4/6` TPR (`66.7%`, an explicit `33.3%` sim-vs-real gap) and `0/20` FPR (`0%`), rejecting caught `R+Z` TiO alias `Gaia DR4 3252216100582813440` (`+896.6` vs `B = +6.0 km/s`), two Gaia `AGN` false `+1,000 km/s` stars, three `RVS_WARN` artifacts, seven Lutz-Kelker impostors, and seven bound halo stars (including radial GSE `953616746987664384`).

## Left out

- **Vetoed fifth candidate:** `Gaia DR4 4604797066981354752` (`[Fe/H] = +0.26`) was excluded after failing our modeling gate (`B`-arm `180.0` vs `R+Z`-arm `223.8 km/s`).
- **Cluster sweeps:** Symmetric `+t` controls matched or exceeded `-t` globular-cluster encounters (`20` vs `38`) and showed large open-cluster chance background (`44` vs `33`), so no cluster-ejection claims are made.
- **Hot B-type stars (`Teff > 11,000 K`):** Omitted because Grundahl-jump radiative levitation mimics super-solar `[Fe/H]` in halo BHB stars.

## Open questions

1. Multi-epoch spectroscopy for D1, D3, and D4 is needed to rule out long-period binary motion below `5 km/s`.
2. Detailed abundances (`[Mg/Fe]`, `[Eu/Fe]`) for D4 will separate a bound Sgr A* ejection from a radial halo star.
3. Gaia DR5 parallaxes will sharpen D1's inner-Galaxy impact parameter and D3's escape status in `Cautun20`.

## Reproduce

Run `python3 reproduce.py` inside `code/desi-dr1-gaia-dr4-four-faint-hvs-and-disk-ejecta/` (pure Python 3 stdlib, offline) to verify all four rows in `candidates_4_summary.csv`, bidirectional `B ↔ R+Z` transfer wins, `7/7` perturbations, `0.0` leakage, `0/20` real-sky FPR, and the frozen `N = 40` blind challenge (`20/20`, `AUC = 1.000`).

## Corrections

None yet (initial staged submission, 2026-12-19).
