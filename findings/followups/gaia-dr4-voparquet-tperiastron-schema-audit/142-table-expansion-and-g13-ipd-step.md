---
parent: gaia-dr4-voparquet-tperiastron-schema-audit
id: 142-table-expansion-and-g13-ipd-step
title: 142-Table Archive Expansion (10/10 Orbital Tables, 14 New Defective Tables) & All-Sky G=13 IPD Calibration Step
kind: follow-up
author: River Baig (@AlchemistChaos)
date: 2026-12-19
summary: 142/142 DR4 table audit expands t_periastron to 10/10 orbital tables (+6,722 yr full-JD bug, 3 XML crashes, 32.7M ApEmission mm, 38.7M RVS km/s) and refines IPD via 5,691 all-sky RUWE<1.2 stars (46.3% > 0.15 for G<13 vs 15.2% for 13<=G<14).
repo: https://github.com/AlchemistChaos/gaia-dr4-dark-companions/tree/v1.0.1
evidence:
  - label: 10/10 orbital tables & +6,722 yr bug
    value: "ResolvedPairOrbit (20.25 vs 159.49 mas), RvConstrainedSingle/Multiple (+2,739.375 d & full-JD double-offset), GbotObservation ('?ISOTime')"
  - label: Archive-wide 142-table audit
    value: "14 new defective tables (NEW-01..07): 3 XML crashes (7.96M), ApEmission mm (32.71M), AllSourceRvs km/s (38.69M), VariMicrolensing +5,197.5 d"
  - label: Refined all-sky IPD G=13 step
    value: "N = 5,691 clean RUWE < 1.2 (12/12 HEALPix-0): G<13 2D-window 46.3% > 0.15 (6.99x) -> G in [13,14) 1D-window 15.2% (3.33x)"
---

## Findings
- **Full 142-Table Archive Expansion (`gaia-dr4-142-table-archive-schema-audit`):** Extending this audit across all `142 / 142` public ESA Gaia DR4 VOParquet tables (`6,076` columns) expands the `+2,739.375 d` `t_periastron` `<TIMESYS>` defect from `7` to **`10 / 10` orbital tables** (`6,596,994` primary orbits, adding Performance Verification tables `ResolvedPairOrbit`, `RvConstrainedSingleSystems`, and `RvConstrainedMultipleSystems`) and identifies `14` newly discovered defective tables across `NEW-01` through `NEW-07` — including `3` tables crashing `astropy.io.votable` (`7,956,211` rows), `ApEmission` `mm`-vs-`nm` (`32,708,467` values), `AllSourceRvs` `km/s` on SNR (`38,692,178` rows), `VariMicrolensing` `+5,197.500 d` (`1,360` rows), a `+6,722 yr` full-JD double-offset (`6,725` rows), `VariAgn` `mag` slopes (`1,966,371` rows), and `GumSn`/`SsoObservation`/`CommandedScanLaw` `<TIMESYS>` mismatches.
- **Refined All-Sky `ipd_gof_harmonic_amplitude` Clarification (`N = 5,691` Unique Clean Stars, `12/12` HEALPix-0):** While our initial advisory noted a `~41.5x` median jump on an earlier `N = 345` `RUWE > 1.4` / unstratified comparison (reflecting ESA's documented DR3 G-band-flux IPD bug fix), a newly completed uniformly sampled `12/12`-HEALPix all-sky audit of `5,691` strictly clean (`RUWE < 1.2` in both DR3 and DR4, `0` duplicates) stars reveals the exact magnitude structure: bright 2D-window stars (`G in [7, 13)`, `N = 1,282`) show a `6.99x` median increase with **`46.3%` exceeding `0.15`** (vs `0.23%` in DR3), dropping sharply by `3.1x` right at Gaia's `G = 13.0` 2D-to-1D CCD window boundary to **`15.2%` (`3.33x`)** at `G in [13, 14)` (`N = 745`). Binary searches applying the legacy DR3 `< 0.15` blend cut to bright `G < 13` Gaia DR4 stars therefore discard nearly half of clean single targets.
