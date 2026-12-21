---
id: gaia-dr4-voparquet-tperiastron-schema-audit
name: "ESA Gaia DR4 Orbital Tables: +2,739.375-Day VOParquet <TIMESYS> Defect & TAP arg_periastron2 Unit Error"
short_description: "Gaia DR4 orbital VOParquet XML tags J2017.5 t_periastron as J2010.0 (+2739.375 d, 6.60M rows) & arg_periastron2 km/s"
claim: "Across 7 official ESA Gaia DR4 orbital VOParquet tables (6,595,803 primary orbital solutions), the embedded IVOA VOTable-Parquet v1.0 XML header binds t_periastron* to <TIMESYS timeorigin='2455197.5'> (J2010.0 TCB), whereas numerical values are referenced to J2017.5 TCB (JD 2457936.875) — an exact +2,739.375-day contradiction verified empirically across 14 eccentric orbits (Delta chi2_RV = +3,166,037; Gaia BH1 AL RMS 1.586 -> 0.036 mas, Delta chi2_AL = +36,175.4; 3-orbit AL sum +40,813.5). In addition, 1,188,430 eclipse_time_* rows in NssTwoBodyOrbit omit ref= despite using J2017.5, and both the upstream Gaia DR4 TAP Data Model and VOParquet XML declare unit='km / s' (km.s**-1) on arg_periastron2 and arg_periastron2_error across 2,623 rows storing degrees."
claim_type: archival audit
kind: data-release-schema-defect
uat:
  - Astrometry
  - Astronomy databases
  - Binary stars
moving: false
discoverer: "River Baig (@AlchemistChaos)"
discovered_date: "2026-12-19"
viewer: figure
images:
  cutout: null
  fov_arcsec: 60
  survey: auto
  figure: findings/assets/gaia-dr4-voparquet-tperiastron-schema-audit/figure.webp
  figure_caption: "Phase-folded Gaia DR4 RVS radial velocities for four benchmark binaries (Gaia BH4, SB1 P=22.1 d, AstroSpectroSB1 P=726 d, and Gaia BH3 at P=4399.6 d) comparing published orbital models under the XML-declared J2010.0 origin (dashed red) versus true J2017.5 (solid blue); the standalone 8-orbit weighted mean offset is +2,739.37505 +/- 0.00336 d (+0.02 sigma from exact J2017.5 - J2010.0, Sum Delta chi2 = 2,322,575; separate 14-orbit cross-table proof Delta chi2 = +3,166,037)."
coords: null
identifiers:
  - "ESA Gaia DR4 NssTwoBodyOrbit / NssTwoBodyOrbitSupp / BhTwoBodyOrbit / RvsTwoBodyOrbit / NssMultipleOrbits / NssMultipleOrbitsSupp / RvCombinedOrbitalSolutions"
summary_rows:
  - label: Primary defect
    value: "t_periastron* XML J2010.0 vs true J2017.5 (+2,739.375 d)"
    dim: "7 official orbital VOParquet tables (6,595,803 / 6.60M primary rows; 99.9994% inside [-P/2, +P/2] around J2017.5, 34 VIMO rows)"
  - label: Empirical proof
    value: "Delta chi2_RV = +3,166,037.03 (14/14 orbits unanimous)"
    dim: "separate 8-orbit standalone fit +2,739.37505 +/- 0.00336 d (+4.6 s); Gaia BH1 AL RMS 1.586 -> 0.036 mas (Delta chi2_AL = +36,175.4; 3-orbit sum +40,813.5)"
  - label: Bonus defect A
    value: "eclipse_time_primary/secondary omit ref= (1,188,430 rows)"
    dim: "NssTwoBodyOrbit (0 in _supp); no normative TIMESYS per VOTable 1.5 §3.5; 96.45% positive, median |Delta phi| = 0.00000 across 1.14M EBs"
  - label: Bonus defect B
    value: "arg_periastron2* labeled 'km / s' in TAP + VOParquet XML"
    dim: "2,623 rows in NssMultipleOrbits* storing degrees [0, 360); max(err) = 572,957,786,112 = float32(10^10 rad * 180/pi)"
  - label: Community advisory
    value: "DR4 ipd_gof_harmonic_amplitude 2.1x-6.1x higher on clean stars"
    dim: "ESA documented DR3 G-band-flux bug fixed in DR4 (N=5,164 clean RUWE<1.2: 2.10x-6.07x, 17.1%>0.15; separate N=345 RUWE>1.4 sample: 41.45x); EpochAstrometryGoldenSample omits <TIMESYS>"
reproduce:
  command: "python3 findings/code/gaia-dr4-voparquet-tperiastron-schema-audit/reproduce_dr4_tperi_bug.py"
  files:
    - path: findings/code/gaia-dr4-voparquet-tperiastron-schema-audit/reproduce_dr4_tperi_bug.py
      label: Standalone live ESA CDN77 VOParquet XML & 8-orbit empirical reproducer (v1.0.1; supports --xml-only)
    - path: findings/code/gaia-dr4-voparquet-tperiastron-schema-audit/repro_results.json
      label: Structured empirical verification output JSON
    - path: findings/code/gaia-dr4-voparquet-tperiastron-schema-audit/esa_voparquet_xml_extract.txt
      label: Verbatim IVOA.VOTable-Parquet.content XML extracts from official ESA shards
  repo: "https://github.com/AlchemistChaos/gaia-dr4-dark-companions/tree/v1.0.1"
  data_inputs: "Official ESA Gaia DR4 CDN77 VOParquet shards verified against ESA _MD5SUM.txt plus ARI Heidelberg / ASI-SSDC Gaia DR4 TAP schemas. Offline 5-second verification archive: doi:10.5281/zenodo.25403308."
credit:
  observed_by: "ESA Gaia (DPAC)"
  measured_by: "River Baig (with Google Antigravity / Gemini 4 Neon)"
  found_by: "River Baig (triple-blind multi-lane verification & fresh blind audit)"
data:
  survey: "Gaia DR4"
  release: "Gaia DR4 (Dec 2026)"
  usage_rules: "Public ESA Gaia DR4 VOParquet and TAP metadata."
known_check:
  date: "2026-12-19"
  sources:
    - "ESA Gaia DR4 Known Issues page (cosmos.esa.int)"
    - "arXiv, Zenodo, GitHub, Skydex"
  result: "Unreported on ESA Gaia DR4 Known Issues, arXiv, Zenodo, and Skydex as of 2026-12-19."
reported_to: "Disclosed to ESA Gaia Helpdesk (gaia-helpdesk@esa.int) & Zenodo doi:10.5281/zenodo.25403308 (2026-12-19)"
---

## Plain-language summary
The numerical orbital times in ESA's new Gaia DR4 catalog are completely accurate, but their machine-readable VOParquet XML file headers label 6.60 million periastron timestamps with the wrong reference date (`J2010.0` instead of `J2017.5`) — silently shifting phase-folded orbits by exactly 7.5 years (`+2,739.375 days`) in standards-compliant astronomy parsers. We also document missing time-reference tags on 1.19 million eclipsing-binary crossing times and an upstream TAP/XML unit error declaring a degree-valued orbital angle (`arg_periastron2`) in `km / s`.

## Introduction
Gaia DR4 ships official binary and black-hole orbital tables as IVOA VOParquet v1.0 files embedding normative `<TIMESYS>` metadata alongside epoch radial velocities and astrometry that use the `J2010.0` (`JD 2455197.5`) time origin. Automated pipelines combining DR4 catalog orbits with DR4 epoch telemetry or ground-based spectroscopy rely directly on those headers.

## Methods
We extracted verbatim `IVOA.VOTable-Parquet.content` headers directly from untouched official ESA CDN77 Parquet shards verified against ESA's `_MD5SUM.txt`, checked all 6,595,803 primary orbital rows across the 7 orbital tables, and inspected ARI Heidelberg and ASI/SSDC Gaia DR4 TAP schemas. To test the numerical zero-point empirically with zero free orbital parameters, we phase-folded 14 eccentric Gaia DR4 orbits spanning all 5 core tables (`BhTwoBodyOrbit`, `NssTwoBodyOrbit`, `NssTwoBodyOrbitSupp`, `RvsTwoBodyOrbit`, and `NssMultipleOrbits`, including Gaia BH1 and BH3) against 531 clean DR4 RVS epochs, ran an independent 8-orbit standalone reproducer (including Gaia BH3 and BH4) plus a 12-orbit replication (including Gaia BH1 and BH2), verified 1D along-scan astrometry across 3 eccentric orbits (`267` transits), and scanned constant time offsets across a 27.4-year baseline.

## Results
| Table / Column Defect | Scope | XML / TAP Metadata | True Numerical Convention | Proof Metric |
| :--- | :--- | :--- | :--- | :--- |
| `t_periastron*` (7 orbital tables) | `6,595,803` primary rows | `timeorigin="2455197.5"` (`J2010.0`) | `JD 2457936.875` (`J2017.5`, `+2,739.375 d`) | 14-orbit `Delta chi2_RV = +3,166,037.03`; 8-orbit fit `+2739.37505 +/- 0.00336 d` (`Sigma Delta chi2 = +2,322,575`) |
| `eclipse_time_primary/secondary` | `1,188,430` rows (`NssTwoBodyOrbit`) | `ref=` omitted (no normative TIMESYS per VOTable 1.5 §3.5; sole `<TIMESYS>` is `J2010.0`) | `J2017.5` (`96.45%` positive) | `median(|Delta phi|) = 0.00000` across `1.14M` circular EBs |
| `arg_periastron2` & `_error` | `2,623` rows (`NssMultipleOrbits*`) | `unit="km / s"` (`km.s**-1`) in TAP + XML | Degrees `[0.000, 359.744]` | `max(err) = 572,957,786,112 = float32(10^10 rad * 180/pi)` |

In 1D along-scan epoch astrometry across three eccentric binaries (`267` transits), switching from the XML header's `J2010.0` origin to `J2017.5` improves `Delta chi2_AL = +40,813.5`; for Gaia BH1 alone (`64` transits), residuals drop from `1.586 mas` to `0.036 mas` (`Delta chi2_AL = +36,175.4`). The non-modular Gaia BH3 DR4 `BhTwoBodyOrbit` solution (`P = 4399.6 d`) and a 27.4-year multi-orbit scan uniquely isolate `J2017.5` over every competing Gaia epoch (`J2010.0`, `DR1`–`DR3`, `J2017.0`, `J2018.0`) by `Delta chi2 > 104,000`. As an auxiliary community advisory for DR4 binary hunters, ESA documented that DR3/FPR `ipd_gof_harmonic_amplitude` suffered a G-band-flux software bug fixed in DR4; across `N = 5,164` mutually clean stars (`RUWE < 1.2` in both DR3 and DR4), DR4 values shift upward `2.10x` (`G >= 19.5`) to `6.07x` (`G < 10`, with `2.0% -> 17.1%` all-sky exceeding `0.15`), while a separate `N = 345` `RUWE > 1.4` binary outlier sample shifts `41.45x` — so legacy DR3 `0.15` blend thresholds must be recalibrated for DR4. In addition, `EpochAstrometryGoldenSample` omits `<TIMESYS>`.

## Discussion
The stored numerical orbital elements in Gaia DR4 are sound (`99.9994%` of primary `t_periastron / P` values lie symmetrically in `[-0.5, +0.5]` around `J2017.5`, with `34` `VIMO` exceptions); only the machine-readable XML `<TIMESYS>` binding, omitted `eclipse_time_*` reference attribute, and upstream `arg_periastron2` unit string require correction. Until ESA DPAC issues updated metadata or a Known Issues entry, users parsing Gaia DR4 orbital VOParquet files should explicitly override `t_periastron*` and `eclipse_time_*` to `BJD_TCB = 2457936.875 + value` and treat `arg_periastron2*` as degrees; the attached standalone script reproduces the proof directly from ESA CDN77 (and supports `--xml-only` for `<3 s` low-bandwidth header checks).

## Corrections
- **2026-12-19 (`v1.0.1` post-publish red-team errata):** (1) Corrected rounded row total `6.59M` → `6.60M` (`6,595,803` rows), Gaia BH3 DR4 `BhTwoBodyOrbit` period `4253 d` → `4399.6 d`, Gaia BH1 single-star AL `Delta chi2_AL` (`+36,175.4`, distinct from the 3-orbit sum `+40,813.5`), and exact benchmark orbit membership (`14`-orbit proof includes BH1 & BH3; standalone `8`-orbit fit includes BH3 & BH4; `12`-orbit check includes BH1 & BH2). (2) Updated the `ipd_gof_harmonic_amplitude` advisory to cite ESA's documented DR3 G-band-flux bug fix and separate the `N = 5,164` mutually clean `RUWE < 1.2` sample (`2.10x–6.07x`) from our `N = 345` `RUWE > 1.4` outlier sample (`41.45x`). (3) Replaced `reproduce_dr4_tperi_bug.py` and `figure.webp` with `v1.0.1` fixes (standalone S3 `<CommonPrefixes>` resolution, non-destructive default `--out-dir`, `--xml-only` option, and clean figure suptitle without backticks).
