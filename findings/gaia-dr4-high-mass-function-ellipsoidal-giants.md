---
id: gaia-dr4-high-mass-function-ellipsoidal-giants
name: "Four High Mass-Function Ellipsoidal Giant Binaries in Gaia DR4, ZTF DR24 & TESS"
short_description: "Four high mass-function Gaia DR4 ellipsoidal giant binaries: Roche, 1D-AL & luminous-rival audit (A·E2 / B·E1)"
subtitle: "f(M) = 0.78-1.27 Msun · RV-Locked Ellipsoidal Recharacterization A · E2 | Single NS/BH ID B · E1"
claim: "Multi-messenger epoch reanalysis of four high mass-function (f(M) = 0.777-1.268 Msun) Gaia DR4 SB1 red-giant binaries (5679054763795183616 / UNSW-V 404, P=53.0737 d, A · E2 · [OBJ]; 549479634609573248 / ASASSN-V J040456.89+725626.3, recharacterized at 2x its VSX rotator period P=41.1886 d with full-rank 13/13 1D-AL astrometry dchi2=70.8 & 0/1,000 scanned null, A · E2 · [OBJ]; 4454395141998171008 / ASAS J155417+0818.4, P=10.0889 d, A · E2 · [OBJ]; and 488102451707284608 / VSX 2909853, P=48.6180 d, B · E2 · [OBJ]) confirms repeatable double-wave ellipsoidal variability phase-locked to independent RV-only ephemerides (|delta_phi_G| <= 0.0056 cyc across Gaia G, ZTF r, and TESS; 0/2,000 fixed-RV and 0/1,000 51-period scanned G-band nulls, CP95 <= 0.001497 and <= 0.002992; 0 identified SkyDex collisions across main 44404d7db26f and 23 open PRs / 25,349 blobs; Gate V0 = OPEN_PENDING_SIMBAD). Prior literature is credited distinctly (Drake+2017 Class 12 Cep-II on 5679; VSX; Rowan+2021 High Tide Table 1 rec 15 on 5679 & rec 34 + Swift match on 4454; Gaia DR4 NSS SB1 solutions). Unclipped 3D Roche-Kepler mass posteriors (0% clipped weight, matching independent integration to <= 0.013 Msun) yield conditional H1 medians M2 = 2.01, 1.86, 1.92, and 2.17 Msun (B · E2 · [PHYS]). Castelli-Kurucz ck04models SEDs with Wang+2025 3D dust strongly disfavor hard non-eclipse single-MS companions (H2) in 4454 even without GALEX (Delta S = +111.6), while constructive eclipse-free inner twins (H4_clear, P_in=0.7 d), WD+MS (H5), and subgiants (H6) remain photometrically viable across all four systems and truly blind full-36-q RVS simulations yield conditional flux constraints (B · E1 · [NULL]), keeping single NS/BH companion identification honestly capped at B · E1 · [OBJ] pending external optical/NIR spectroscopy at the published 2027 quadrature dates."
claim_type: characterization
status: candidate
known_host: true
kind: ellipsoidal-binary-audit
uat:
  - "Ellipsoidal variable stars"
  - "Spectroscopic binary stars"
  - "Red giant stars"
  - "Compact objects"
  - "Astrometry"
moving: false
hunt: ellipsoidal-compact-companions
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-21"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/gaia-dr4-high-mass-function-ellipsoidal-giants"
coords:
  ra_deg: 61.237045
  dec_deg: 72.940634
identifiers:
  - "Gaia DR4 5679054763795183616"
  - "UNSW-V 404"
  - "TIC 229848337"
  - "Gaia DR4 549479634609573248"
  - "ASASSN-V J040456.89+725626.3"
  - "TIC 103101082"
  - "Gaia DR4 4454395141998171008"
  - "ASAS J155417+0818.4"
  - "TIC 337256301"
  - "2SXPS J155416.8+081827"
  - "Gaia DR4 488102451707284608"
  - "VSX 2909853"
  - "TIC 392311669"
images:
  figure: findings/assets/gaia-dr4-high-mass-function-ellipsoidal-giants/fig1_orbital_phaselock.webp
  crosshair: false
  scale_label: "Independent Gaia DR4 RV-only circular orbits (f(M)=0.78-1.27 Msun) predicting Gaia G, ZTF r (BJD_TCB), and TESS double-wave ellipsoidal variability to |delta_phi_G| <= 0.0056 orbital cycles"
  cutout_label: "Independent RV-Only Phase-Locked Light Curves, Unclipped Coupled 3D Roche-Kepler Mass Posteriors, Castelli-Kurucz ck04models SEDs + Hard Rivals (H1/H2/H4_clear/H5/H6), and Full-Rank 13/13 1D-AL Astrometry + Truly Blind RVS Simulations"
  cutouts:
    - src: findings/assets/gaia-dr4-high-mass-function-ellipsoidal-giants/fig1_orbital_phaselock.webp
      label: "Independent RV-only ephemerides predicting Gaia G, ZTF r (BJD_TCB), and TESS double-wave ellipsoidal modulation across all four systems, disclosing 33-arcsec TESS crowding and the 4454 TESS phi=0 coverage gap"
    - src: findings/assets/gaia-dr4-high-mass-function-ellipsoidal-giants/fig2_roche_mass_posteriors.webp
      label: "Conditional H1 unclipped 3D Roche-Kepler (i, M2) posteriors (0% clipped weight across i <= 90 deg, q <= 48; M2_p50 = 2.01, 1.86, 1.92, 2.17 Msun) with R x 0.85/1.15 and Wang+2025 3D dust sensitivity"
    - src: findings/assets/gaia-dr4-high-mass-function-ellipsoidal-giants/fig3_ck04_sed_and_rivals.webp
      label: "Castelli-Kurucz ck04models passband SEDs and penalized joint rival scores comparing H1 dark, hard non-eclipse H2 single-MS (disfavored in 4454 even without GALEX), eclipse-free H4_clear inner twins (P_in=0.7 d), H5 WD+MS, and H6 subgiant"
    - src: findings/assets/gaia-dr4-high-mass-function-ellipsoidal-giants/fig4_rvs_astrometry_benchmarks.webp
      label: "Full-rank 13/13 Gaia DR4 1D-AL astrometry (453/453 epoch-G joins; 0/1,000 scanned null on 5679/5494/4881 vs 529/1,000 on 4454), truly blind full-36-q RVS simulations, and descriptive 8-star benchmark panel (see R3 disclosure on 5844)"
summary_rows:
  - label: dynamical targets
    value: "3 A·E2 + 1 B·E2 · [OBJ]"
    dim: "5679 (53.07 d), 5494 (41.19 d, 2x VSX), 4454 (10.09 d) at A·E2; 4881 (48.62 d) at B·E2; |delta_phi_G| <= 0.0056 cyc"
  - label: compact-object id
    value: "B · E1 · [OBJ] (all 4)"
    dim: "M2_p50 = 2.01/1.86/1.92/2.17 Msun (H1, <= 0.013 Msun vs indep. Roche); eclipse-free H4_clear twins & H5/H6 stay viable"
  - label: 1d-al & rvs tests
    value: "rk 13/13 · blind 36-q RVS"
    dim: "5494/5679/4881 0/1,000 scanned AL null (4454 529/1,000); 80 blind RVS CIs verified; 0/2,000 & 0/1,000 G-band nulls"
  - label: prior art & r3 audit
    value: "0 SkyDex · 3 Astra R1-R3"
    dim: "Drake+17, VSX, Rowan+21 & DR4 NSS credited; Gate V0 OPEN_PENDING_SIMBAD; R3 NSS control fix boosts 5844 to 3/3 (5/6)"
---

## Summary

For **`/hunt: ellipsoidal-compact-companions`**, we deliver a 100%-offline-reproducible multi-messenger reanalysis (`Gaia DR4` epoch RVs, `EPOCH_PHOTOMETRY`, `EPOCH_SPECTRUM_RVS`, raw 1D-AL `EPOCH_ASTROMETRY`, `ZTF DR24`, `TESS`, `GALEX`, `LAMOST DR7`, `Castelli-Kurucz ck04models`, and `Wang+2025` 3D dust) of four high mass-function (`f(M) = 0.777 - 1.268 Msun`) red-giant SB1 binaries from an audited `1,155`-source parent shortlist.

- **Permanent Zenodo Archive (`v1.0.0`, 70 sealed files + Astra R1-R3 audits):** [10.5281/zenodo.25489027](https://doi.org/10.5281/zenodo.25489027)
- **Reproducible GitHub Release (`v1.0.0`):** [https://github.com/Belzedar94/gaia-dr4-high-mass-function-ellipsoidal-giants/releases/tag/v1.0.0](https://github.com/Belzedar94/gaia-dr4-high-mass-function-ellipsoidal-giants/releases/tag/v1.0.0)

## Four Systems & Calibrated Scale v1.0 Grades (`GPT-6.3 Astra max` R3 Verified)

| Gaia DR4 `source_id` (Alias) | `P_rv` (d) | `f(M)` (Msun) | `M2` (`H1` p50, Msun) | `1D-AL` Scanned Null | Dynamical Grade | Single NS/BH ID | Prior Art Credited |
|---|---:|---:|---:|---:|---|---|---|
| `5679054763795183616` (`UNSW-V 404`) | `53.0737` | `1.268` | `2.01 (1.76-2.78)` | `0/1,000` (`dchi2=45.0`) | **`A · E2 · [OBJ]`** | `B · E1 · [OBJ]` | Drake+17 (`Cep-II`), VSX (`ELL`), Rowan+21 rec 15, DR3/DR4 NSS |
| `549479634609573248` (`ASASSN J0404`) | `41.1886` | `1.082` | `1.86 (1.59-2.65)` | `0/1,000` (`dchi2=70.8`) | **`A · E2 · [OBJ]`** | `B · E1 · [OBJ]` | VSX `ROT` (`20.592 d` half-period), DR4 NSS only |
| `4454395141998171008` (`ASAS J1554`) | `10.0889` | `0.777` | `1.92 (1.60-2.72)` | `529/1,000` (`B·E1` AL) | **`A · E2 · [OBJ]`** | `B · E1 · [OBJ]` | VSX `CW/EC`, Rowan+21 rec 34 + Swift Table 4, DR4 NSS only |
| `488102451707284608` (`VSX 2909853`) | `48.6180` | `1.158` | `2.17 (1.74-4.60)` | `0/1,000` (`dchi2=91.8`) | **`B · E2 · [OBJ]`** | `B · E1 · [OBJ]` | VSX `L`, DR4 NSS only (high `Av_3D=1.84`, `H2` permitted) |

- **Luminous Rivals (`B · E2 · [PHYS]`):** Hard non-eclipse single-MS (`H2`) is strongly disfavored in `4454` (`Delta S = +176.8` with GALEX / `+111.6` without GALEX), whereas constructive eclipse-free inner twins (`H4_clear`, `P_in = 0.7 d`, `4454` `i = 67.5 deg`, `Delta S = +0.28/+0.68`, `G` light fraction `9.3%`), `WD+MS` (`H5`), and subgiants (`H6`) remain photometrically viable across all four systems. External high-resolution optical/NIR spectroscopy at the published 2027 quadrature dates (e.g., `4454`: `-153.2 km/s` on 2027-02-14, `+27.7 km/s` on 2027-02-19) is required to break luminous-companion degeneracies.

## Independent Verification & Transparent Round-3 Disclosures

Three independent `GPT-6.3 Astra (max)` referee audits (`R1-R3`, archived verbatim in GitHub/Zenodo) verified cold 1T and 4T bare-Python 3.12 offline replays (`70/70` byte-exact SHA-256 hashes twice, identical stdout, `0 B` stderr), all 7 requested R2 rehashed semantic mutations (`rc = 2`), all 4 conditional Roche mass posteriors (`<= 0.013 Msun` vs independent integration), all 80 truly blind RVS simulation Clopper-Pearson CIs, full-rank `13/13` 1D-AL astrometry (`453/453` joins, all 24 physical costs, `4454` scanned null `529/1,000`), and `0` live SkyDex collisions across `main = 44404d7db26f` and `23` open PRs (`25,349` blobs; `Gate V0 = OPEN_PENDING_SIMBAD`).

Three R3 errata & scope disclosures from `ASTRA_AUDIT_R3.md` are recorded transparently (leaving all 70 manifest-sealed hashes untouched): (1) the four reused shortlist controls (`5341`, `4363`, `5844`, `4355`) carried stale seed periods (`28.58, 76.30, 49.10, 27.86 d`) inconsistent with live Gaia DR4 NSS / RV fits (`30.500, 41.604, 31.319, 34.147 d`); applying the corrected `31.319 d` period to **`5844`** changes its TESS conjunction count from `0/2` to **`3/3` qualifying conjunctions** (lifting the descriptive panel to **`5/6` impostors exposed**), while science target `5679` stays cleanly `1/3` (`PASSED_CLEAN`); (2) Astra R3 refined `4881`'s `H4_twin_ms_clear` optimum to `57.69 deg` / `3.56%` RVS ratio and noted 8 additional synthetic verifier checks beyond the 7 verified R2 mutations; and (3) Hill stability wording applies strictly to the geometric `a_in <= 0.35 R_L2` criterion, with minor Fig 1 ramp-threshold wording and two minor Fig 4 overlaps (`4881` outlier label, `5679` error bar) documented in `ASTRA_AUDIT_R3.md`.
