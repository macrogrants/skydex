# Gaia-BDASOI-00278 (HD 31560) and Gaia-BDASOI-00101 (HIP 108930) against archival RVs

## Inputs (all public)

- HARPS RVs: Perdelwitz et al. 2024, VizieR `J/A+A/683/A125/table4`, rows with `Target = GJ2037` (HD 31560) and `Target = HIP108930`. Columns used: `BJD`, `DRVmlcnzp`, `e_DRVmlcnzp`. The null control uses `Target = GJ275` (HD 59468) from the same table.
- HIRES RVs: Teklu et al. 2025, VizieR `J/A+A/702/A68/tablea1`, rows with `Simbad = HD31560`. Columns used: `BJD`, `RVcor`, `e_RVcor`.
- Gaia DR4: `gaiadr4.nss_two_body_orbit` (P, e, Thiele-Innes elements), `gaiadr4.nss_orbital_alternative_validation_criteria_k1_a0` (candidate IDs, m2_dark, diagnostics; rows in `gaia_dr4_validation_criteria.csv`) and `gaiadr4.nss_masses` (host masses), for source_id 4879850208590379904 and 6395797879656439936.

## Predicted K

For a dark companion, the primary's semi-amplitude is K = 2 pi a1 sin i / (P sqrt(1 - e^2)), with a1 = a0 / parallax and a0, i from the Thiele-Innes elements. The ranges come from 20,000 Monte Carlo draws of the Gaia elements with independent errors. The 99.85% lower bound is the refutation threshold. A luminous companion only makes the true K larger.

## Commands

Run from this folder with numpy installed (for example `uv run --with numpy python ...`).

```
python3 rvtest7.py rv_HD31560_harps.csv GJ2037 1.577 0.0 0.231 5504 51313 2379
python3 rvtest7.py rv_HIP108930_harps.csv HIP108930 1.583 0.0 0.274 6015 45443 3060
UPGRADE=2453237.5 RVCOL=RVcor python3 rvtest7.py rv_HD31560_hires.csv GJ2037-HIRES-posthoc 1.5771 0.00013 0.231 5504 51313 2379
python3 rvtest7.py rv_HD59468_harps_null_control.csv CONTROL-flat-1.583d 1.583 0.0 0.274 6015 45443 3060
python3 analyze.py
```

Each `rvtest7.py` call prints the JSON saved here as `results_*.json`. `analyze.py` reads those files and writes `summary.json` (plot points, rms, mass limits).

Arguments of `rvtest7.py`: RV file, name, Gaia P, sigma P, Gaia e, 2.5% and 97.5% K bounds, 99.85% lower K bound. `UPGRADE` sets the BJD that splits the two instrument offsets (HARPS fibre change 2457174.5 by default; HIRES detector change 2453237.5). `RVCOL` picks the RV column.

## Rule (fixed before any RV value was read)

- Supported: K >= 5 sigma_K, K at or above the 2.5% bound, and the best period of a scan from P/2 to 2P lies within max(3 sigma_P, 1% of P) of the Gaia period.
- Refuted: over that period window, with e at the Gaia value and at 0, the largest K + 3 sigma_K is below the 99.85% lower bound.
- Otherwise inconclusive; fewer than 5 nights is inconclusive.

The HIRES run was added after the HARPS verdicts as an independent check and is labelled post hoc.
