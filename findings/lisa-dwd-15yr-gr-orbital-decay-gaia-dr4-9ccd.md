---
id: lisa-dwd-15yr-gr-orbital-decay-gaia-dr4-9ccd
name: "15-Year Multi-Observatory GR Orbital-Decay Timing of Detached LISA Double White Dwarfs with 9-CCD Gaia DR4 AF->G Integration"
short_description: "15-yr GR orbital decay dP/dt in 4 novel LISA DWDs (led by ZTF J0722 A·E2) + ZTF J0538 9-CCD Gaia DR4 AF->G refinement"
subtitle: "ZTF DR24 + Gaia DR4 9-CCD + PS1 DR2 · J0722 / J0538 / 9-CCD Standard / Gaia22ayj A · E2 | J2029 / J1901 A · E1 | J1749 / GR Pop / J0643 B"
claim: "Using 15,018 reconciled archival photometric measurements across 10 ultracompact binaries (13,996 ZTF DR24 + 699 ESA Gaia DR4 EPOCH_PHOTOMETRY/EPOCH_PHOTOMETRY_CCD + 323 Pan-STARRS1 DR2 spanning 14.44-16.21 yr), we establish an exact 9-CCD Gaia DR4 AF->G exposure-integration and multi-observatory relativistic clock standard (reproducing Gaia g_flux to <= 9.902e-8 across 699/699 transits, documenting a +583.85 5-binary TCB->TDB fixed-ephemeris penalty, PS1 TAI midpoints, and astropy/pyERFA validation <= 3.210e-15 s/s; A · E2 · [INFRA]). On ZTF J0538+1953, replacing legacy 4.4 s FoV integration with real 9-CCD AF->G improves the raw archive fit (chi^2 = 1324.56 vs 1339.23) and shifts dP/dt from -9.548 to -8.607 (-0.249/+0.164) x 10^-12 s/s (M_c,eq = 0.3624 Msun; retrospective 8-minima CMO 2025 chi^2(7) = 5.25 vs 71.57 for the 4.4 s global mode, while the legacy 4.4 s secondary mode at -8.530 gives chi^2(7) = 3.85; A · E2 · [PHYS]). We deliver four novel archival dP/dt measurements with zero prior dP/dt overlaps on macrogrants/skydex through 2026-12-20 16:11 UTC (provisional pending ADS): ZTF J0722-1839 (-2.917 [-0.203/+0.202] x 10^-12 s/s, sqrt(Delta) = 11.67, Z+G = 9.90, 0/300 matched local multi-start block nulls, unimodal; A · E2 · [PHYS]), ZTF J2029+1534 (-2.898 [-0.153/+0.150], rival mode -3.85 at Delta = 1.93, 0/300 nulls; A · E1 · [PHYS]), ZTF J1901+5309 (+84 recovered Gaia DR4 transits, -1.203 [-0.150/+0.144], sqrt(Delta) = 9.24, Z+G = 2.64, 0/300 nulls; A · E1 · [PHYS]), and ZTF J1749+0924 (-2.382 [-0.324/+0.329], sqrt(Delta) = 4.53, 0/300 nulls; B · E1 · [PHYS]). Four literature benchmarks pass (ZTF J1539+5027 +1.07s, SDSS J0651+2844 +1.01s vs Brown, Parmar & Kilic Dec 2026 arXiv:2612.25616, PTF J0533+0209 +0.26s, and Gaia22ayj extended 3.94 yr pre-outburst at +2.722 +/- 0.253 x 10^-12 s/s, A · E2 · [OBJ]), accreting He-sdO+WD control ZTF J0643+0318 yields a calibrated Z+G null (sqrt(Delta) = 0.33, continuous injection power 96.0% / 92.0% at +/-3e-12; B · E2 · [NULL]), and non-circular population GR scaling gives alpha_5 = -1.832 +/- 0.209 (-0.79s from -5/3; alpha_8 = -1.696 +/- 0.080; B · E1 · [POP]). All nine classifications confirmed across GPT-6.3 Astra (max) R2-R3 independent audits (55/55 byte-exact cold replay, 13/13 counterfactuals; full R3 technical notes transparently disclosed)."
claim_type: characterization
status: candidate
known_host: true
kind: gravitational-wave-dwd-timing
uat:
  - "Binary stars"
  - "Compact objects"
  - "White dwarf stars"
  - "Time-domain astronomy"
moving: false
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-20"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/lisa-dwd-15yr-gr-orbital-decay-gaia-dr4-9ccd"
coords:
  ra_deg: 110.589496
  dec_deg: -18.658472
identifiers:
  - "ZTF J0722-1839"
  - "Gaia DR4 2931430078489330944"
  - "ZTF J0538+1953"
  - "Gaia DR4 3402486457838073728"
  - "ZTF J2029+1534"
  - "Gaia DR4 1805551543400732544"
  - "ZTF J1901+5309"
  - "Gaia DR4 2134541781964072320"
  - "ZTF J1749+0924"
  - "Gaia DR4 4488756396492138880"
  - "Gaia22ayj"
  - "ZTF J0643+0318"
images:
  figure: findings/assets/lisa-dwd-15yr-gr-orbital-decay-gaia-dr4-9ccd/fig2_15yr_oc_parabolas.webp
  crosshair: false
  scale_label: "15-year multi-observatory O-C orbital-decay parabolas with unit-invariant local 2-sigma predictive bands and retrospective CMO 2024-25 eclipse minima on ZTF J0538+1953"
  cutout_label: "Multi-Observatory Phase-Folded Eclipses, 15-Year O-C Parabolas, Profile Likelihoods & Clock/Null Controls, and Population GR Scaling & LISA Detectability"
  cutouts:
    - src: findings/assets/lisa-dwd-15yr-gr-orbital-decay-gaia-dr4-9ccd/fig1_multifacility_eclipses.webp
      label: "Phase-folded ZTF DR24 + Gaia DR4 9-CCD + PS1 DR2 eclipse light curves across the 5 primary detached LISA DWDs"
    - src: findings/assets/lisa-dwd-15yr-gr-orbital-decay-gaia-dr4-9ccd/fig2_15yr_oc_parabolas.webp
      label: "15-year multi-observatory O-C orbital-decay parabolas with unit-invariant local 2-sigma bands and retrospective CMO 2024-25 minima on ZTF J0538+1953"
    - src: findings/assets/lisa-dwd-15yr-gr-orbital-decay-gaia-dr4-9ccd/fig3_profile_clock_nulls.webp
      label: "Profile-likelihood dP/dt curves, TCB->TDB & 9-CCD AF->G clock/exposure ablations, and exact-parity 0/300 local multi-start block nulls"
    - src: findings/assets/lisa-dwd-15yr-gr-orbital-decay-gaia-dr4-9ccd/fig4_gr_population_and_lisa.webp
      label: "Non-circular GR P^(-5/3) scaling, 4/4 literature benchmarks, Gaia22ayj 3.94-yr pre-outburst DR4 extension, ZTF J0643+0318 null control, and 4-yr LISA 2-channel detectability"
summary_rows:
  - label: ztf-j0722-1839 (novel)
    value: "-2.917 (-0.203/+0.202) x 10^-12 s/s · A · E2 · [PHYS]"
    dim: "sqrt(Delta)=11.67 (Z+G=9.90), unimodal, 0/300 matched local multi-start block nulls, 14.74 yr span"
  - label: ztf-j0538+1953 (9-ccd)
    value: "-8.607 (-0.249/+0.164) x 10^-12 s/s · A · E2 · [PHYS]"
    dim: "Real 9-CCD AF->G chi^2 1324.56 vs 1339.23 (4.4 s); retro CMO 2025 chi^2(7)=5.25 vs 71.57 (4.4 s global)"
  - label: 9-ccd af->g standard
    value: "<= 9.902e-8 g_flux · A · E2 · [INFRA]"
    dim: "699/699 Gaia DR4 transits; +583.85 5-binary TCB->TDB penalty; ERFA validation <= 3.210e-15 s/s"
  - label: ztf-j2029 & j1901 & j1749
    value: "-2.898 (A·E1) / -1.203 (A·E1) / -2.382 (B·E1)"
    dim: "All 0/300 block nulls; J2029 rival -3.85 (Delta=1.93); J1901 +84 recovered Gaia DR4 transits"
  - label: benchmarks & controls
    value: "Gaia22ayj (A·E2) / GR Pop (B·E1) / J0643 (B·E2)"
    dim: "4/4 lit benchmarks PASS (incl. Dec 2026 J0651 +1.01s); alpha_5 = -1.832 +/- 0.209 (-0.79s vs GR)"
---

## Summary

We combine **15,018 reconciled photometric measurements** (`13,996` ZTF DR24 + `699` ESA Gaia DR4 `EPOCH_PHOTOMETRY` / `EPOCH_PHOTOMETRY_CCD` + `323` Pan-STARRS1 DR2 spanning `14.44-16.21 yr`) across **10 ultracompact binaries** to establish an exact **9-CCD Gaia DR4 `AF -> G` exposure-integration and relativistic clock standard**, measure archival general-relativistic orbital decay (`dP/dt`) in **four novel detached LISA double white dwarfs**, refine **`ZTF J0538+1953`**, extend **`Gaia22ayj`** `3.94 yr` pre-outburst, and validate **`4/4`** literature benchmarks plus an accreting null control.

- **Permanent Zenodo Archive (`v1.0.0`, 55 sealed files + Astra R1-R3 audits):** [10.5281/zenodo.25457162](https://doi.org/10.5281/zenodo.25457162)
- **Reproducible GitHub Release (`v1.0.0`):** [https://github.com/Belzedar94/lisa-dwd-15yr-gr-orbital-decay-gaia-dr4-9ccd/releases/tag/v1.0.0](https://github.com/Belzedar94/lisa-dwd-15yr-gr-orbital-decay-gaia-dr4-9ccd/releases/tag/v1.0.0)

## Key Measurements & Audited Grades (`GPT-6.3 Astra max` R2 & R3 Confirmed)

| Target / Deliverable | Role | Span (yr) | Primary `dP/dt` (`10^-12 s/s`) | `sqrt(Delta)` Full / `Z+G` | `0/300` Block Nulls / Cov | Audited Grade |
|---|---|---:|---|---:|---:|---|
| **`ZTF J0722-1839`** | Novel primary | 14.74 | **`-2.917 (-0.203/+0.202)`** | `11.67 / 9.90` | `0/300` (`74%`) | **`A · E2 · [PHYS]`** |
| **`ZTF J0538+1953`** | 9-CCD `AF->G` refinement | 15.83 | **`-8.607 (-0.249/+0.164)`** | `18.18 / 15.84` | `0/300` (`86%`) | **`A · E2 · [PHYS]`** |
| **`ZTF J2029+1534`** | Novel primary (dual-mode) | 16.21 | **`-2.898 (-0.153/+0.150)`** (rival `-3.85`, `Delta=1.93`) | `5.40 / 4.94` | `0/300` (`84%`) | **`A · E1 · [PHYS]`** |
| **`ZTF J1901+5309`** | Novel (`+84` DR4 transits) | 15.34 | **`-1.203 (-0.150/+0.144)`** | `9.24 / 2.64` | `0/300` (`62%`) | **`A · E1 · [PHYS]`** |
| **`ZTF J1749+0924`** | Novel candidate | 15.38 | **`-2.382 (-0.324/+0.329)`** | `4.53 / 4.10` | `0/300` (`66%`) | **`B · E1 · [PHYS]`** |
| **9-CCD `AF->G` & Clock Standard** | Infrastructure | 10 targets | `AF->G` `<= 9.902e-8`; TCB `+583.85`; ERFA `<= 3.21e-15` | `10/10` pass | `0/699` OBMT | **`A · E2 · [INFRA]`** |
| **`Gaia22ayj`** | Pre-outburst extension | 10.38 | **`+2.722 (+/- 0.253)`** (`3.94 yr` pre-outburst DR4) | `9.87 / 9.87` | `Delta=8.04` vs jump | **`A · E2 · [OBJ]`** |
| **Population GR Scaling** | Non-circular `P^(-5/3)` | 8 / 5 DWDs | `alpha_8 = -1.696 +/- 0.080`; `alpha_5 = -1.832 +/- 0.209` | `-0.79 sigma` vs GR | `chi^2/dof = 0.33/3` | **`B · E1 · [POP]`** |
| **`ZTF J0643+0318`** | Accreting He-sdO+WD control | 14.79 | `Z+G`: `+0.223 +/- 0.673` | `Z+G: 0.33` | `96.0% / 92.0%` at `+/-3` | **`B · E2 · [NULL]`** |

**Literature Benchmarks (`4/4` PASS):** `ZTF J1539+5027` (`-23.669 +/- 0.028` vs `-23.73 +/- 0.05`, `+1.07 sigma`), `SDSS J0651+2844` (`-9.040 +/- 0.146` vs Brown, Parmar & Kilic Dec 2026 `arXiv:2612.25616` `-9.20 +/- 0.06`, `+1.01 sigma`), `PTF J0533+0209` (`-3.573 +/- 1.155` vs `-3.94 +/- 0.80`, `+0.26 sigma`), and `Gaia22ayj` (`-0.60 sigma`).

## Why 9-CCD Gaia DR4 `AF -> G` Integration Matters

Each Gaia DR4 `g_transit_flux` point is an inverse-variance weighted average across up to **9 AF CCDs spanning ~44 s**, not a single `4.4 s` snapshot. For ultracompact binaries with eclipse durations of `1-2 min`, modeling `g_transit_flux` as a `4.4 s` point biases fast-eclipse shapes and `dP/dt`. Integrating the template across the real `EPOCH_PHOTOMETRY_CCD` timestamps and weights reproduces ESA's `g_flux` to **`<= 9.902e-8`** across all `699` transits, improves the raw archive fit on `ZTF J0538+1953` (`chi^2 = 1324.56` vs `1339.23`), and resolves the retrospective 2024-25 CMO eclipse discrepancy (`Antipin et al. 2025, arXiv:2511.01651 Table 3`: `chi^2(7) = 5.25` for `AF -> G` vs `71.57` for the legacy `4.4 s` global mode at `-9.548`, while the legacy `4.4 s` secondary mode at `-8.530`, `Delta = 2.44` above the `4.4 s` global minimum, gives `chi^2(7) = 3.85`).

## Independent Referee Verification & Transparent R3 Disclosures

Three rounds of independent astrophysics referee audits (`GPT-6.3 Astra max` R1-R3, all archived verbatim in GitHub/Zenodo) verified `55/55` manifest integrity checks in bare Python 3.12 cold replay (`rc = 0`, `0` warnings, `0 B` stderr), `13/13` semantic counterfactuals, `10/10` primary predictive covariances (`< 0.925%` step-halving; e.g. `J0538` 2028/2030 `1-sigma = 4.46 / 7.48 s`), `0/300` exact-parity local multi-start block nulls across all 5 primaries (`0.000 dchi2` data parity), and `0` prior `dP/dt` overlaps on `macrogrants/skydex` (`main 69d881bb0a02` + 14 open PRs through `2026-12-20 16:11 UTC`, provisional pending full NASA ADS audit).

Four transparent R3 technical/editorial notes are disclosed verbatim:
1. **Disfavored Secondary `AF -> G` Branch (`ZTF J0538+1953`):** While all 10 primary predictive covariances pass `< 0.925%` step-halving, the strongly disfavored `AF -> G` secondary branch (`p = -6.718`, `Delta = 81.04`) has an ill-conditioned PS1 matrix (`cond ~ 448`) and `82.08%` step-halving variance; its `rival_separation_forecasts` error bars should be ignored.
2. **CMO 2025 Figure Inset & Minor Plot Limits:** All 4 `ZTF J0538` CMO modes are tabulated in `REPORT.md` Table 3b; the `fig2` inset plots 2 modes (`AF -> G` primary and `4.4 s` global) and clips the lower error bar of CMO cycle `-25227` (`-7.57 s` vs `-5.5 s`). `fig1` (`y <= 1.38`) omits 1 `ZTF` point on `J0722` and 15 on `J2029` (retained in fits); `fig3` injection markers for `J0722` and `J2029` overlap near `-2.9`; `fig4d` clips extrapolated pre-2015 `Gaia22ayj` model curve above `102 s`.
3. **Exact Precision & Auxiliary Provenance:** Exact max `AF -> G` flux error is `9.9019e-8` (`699/699 <= 9.902e-8`; 1 `Gaia22ayj` transit exceeds rounded `9.90e-8`). Independent `astropy/pyERFA` validation confirms `|delta(dP/dt)| <= 3.210e-15 s/s` (`~1.06-1.09%` of `sigma` on `J0538`; standalone ERFA generator script kept outside the bare-Python offline bundle). For `J1749`, legacy daytime CHIMERA cycle `22367` in `data/external_timings.json` is superseded by audited nocturnal cycles `22378-22390` (`-6.12 +/- 10.00 s`).
4. **Prospective `ZTF J2029+1534` Palomar Test (`2028-08-04` & `2030-08-04`):** The two branches separate by `-13.40 s` (2028) and `-24.63 s` (2030) at exact same-cycle solution with `0.995` inter-epoch correlation; a pre-registered joint-covariance likelihood-ratio criterion should be fixed before observing.
