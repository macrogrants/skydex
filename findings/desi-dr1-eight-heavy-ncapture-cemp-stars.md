---
id: desi-dr1-eight-heavy-ncapture-cemp-stars
name: 2MASS J07435503-0256490 + 7
batch_count: 8
short_description: Eight uncataloged DESI DR1 heavy neutron-capture CEMP-s dwarfs and halo giants with five Gaia DR4 binary proofs
claim: Five-model bidirectional cross-arm (B-arm <-> R-arm) forward modeling of 1,469,724 DESI DR1 Milky Way Survey spectra uncovers eight uncataloged very metal-poor ([Fe/H] = -1.83 to -2.57) heavy neutron-capture CEMP-s/Ba candidates—five nearby (0.51-1.65 kpc) CEMP-s/Ba dwarfs-subgiants with four Gaia DR4 two-body orbits (P = 764-1,484 d, dark 0.50-1.57 M_sun WD-mass companions) plus one 78.7-sigma astrometric jerk, and three distant (4.7-9.4 kpc, v_tan = 202-411 km/s) halo CEMP-s giants—all missed by standard DESI FERRE SUCCESS == 1 cuts.
claim_type: new discovery
status: candidate
kind: chemically-peculiar-star
moving: false
hunt: atypical-chemical-abundances
uat:
- CEMP stars
- Chemically peculiar stars
- S-process
- Stellar abundances
- Spectroscopy
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-18'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/desi-dr1-eight-heavy-ncapture-cemp-stars/figure.webp
  figure_caption: 'A: Raw 1D DESI DR1 B-arm (Sr II 4077, Ba II 4554/4934) and R-arm (Ba II 6141/6496, La II 6262) spectra of the top three uncataloged stars vs. continuously optimized H1 normal baselines (dashed) and out-of-sample cross-arm H5 predictions (red). B: Bidirectional out-of-sample Delta chi2_OOS (B->R vs. R->B) separating all 8 vetted stars and known CEMP-s/RPA controls from 0/6 real CEMP-no impostors and 0/25 normal VMP stars. C: Blinded 50-star independent Voigt synthetic challenge (24/25 TPR, 0/25 FPR, frozen pre-unblind) alongside real-sky controls. D: Direct feature concealment (observed vs. out-of-fit predicted Ba II 4554 and Ba II 6496 dEW) and two-night lead exposure split.'
coords:
  ra_deg: 115.979247
  dec_deg: -2.946992
identifiers:
- 2MASS J07435503-0256490
- Gaia DR4 3081869867902665856
- DESI 2305843032173314285
- 2MASS J16263245+2353449
- Gaia DR4 1302148154738872832
- 2MASS J15133822+1555022
- Gaia DR4 1184136472217096192
- 2MASS J15562083+2252116
- Gaia DR4 1218336025485182720
- 2MASS J15372222+2746139
- Gaia DR4 1224351556681585280
- 2MASS J10464794+7218370
- Gaia DR4 1077152925682244352
- 2MASS J12032417+6939077
- Gaia DR4 1683613784029727104
- 2MASS J11584320+5623330
- Gaia DR4 841884615891220608
summary_rows:
- label: sample
  value: 8 uncataloged DESI DR1 stars (5 CEMP-s/Ba dwarfs-subgiants + 3 halo giants)
- label: bidir transfer
  value: Delta chi2_OOS = +79 to +1,425 (B->R) & +237 to +2,572 (R->B)
- label: gaia dr4 proof
  value: 4 two-body orbits (P = 764-1,484 d, dark WD masses) + 1 Jerk (78.7 sigma)
- label: controls
  value: 0/31 real-sky FP (0/6 CEMP-no, 0/25 norm); 24/25 synth TPR, 0/25 FPR
- label: pipeline blind spot
  value: 8/8 & 6/7 known heavy-n stars flagged FERRE SUCCESS == 0
reproduce:
  command: python3 reproduce.py
  files:
  - path: findings/code/desi-dr1-eight-heavy-ncapture-cemp-stars/reproduce.py
    label: Pure-stdlib offline verification script
  - path: findings/code/desi-dr1-eight-heavy-ncapture-cemp-stars/candidates_v2.csv
    label: Derived summary and verification table (candidates_v2.csv)
  - path: findings/code/desi-dr1-eight-heavy-ncapture-cemp-stars/controls_and_benchmark.json
    label: Frozen verification artifact (controls_and_benchmark.json)
credit:
  observed_by: DESI Collaboration (DR1 Milky Way Survey); ESA Gaia Collaboration (DR4)
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: DESI DR1 Milky Way Survey (3600-9824 A) + ESA Gaia DR4
  release: DESI DR1 iron MWS VAC v1.0 (sppix) & SPARCL 1D spectra; Gaia DR4 public release
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  checked_date: '2026-12-18'
  sources: 'Harvard CfA VizieR (20 catalogs: III/260, J/A+A/640/A40, Yoon+16 J/ApJ/833/20, JINAbase J/ApJS/238/36, RPA Hansen+18/Sakari+18/Ezzeddine+20/Holmbeck+20, Li+18/22 LAMOST CEMP/VMP, Aoki+22, Ji+16, Green+13, Christlieb+01, Norfolk+19, Roulston+20, Whitehouse+18, B/mk, B/vsx), arXiv API & OpenAlex across Gaia DR3/DR4 and 2MASS J-aliases (mirror control BS 17436-058 returned 3 OpenAlex hits), ESA Gaia DR4 (gaia_source, nss_two_body_orbit, nss_acceleration_astro, rvs_two_body_orbit, nss_masses, ap_xp, ap_chem; 0 optical blends <10 arcsec), and all 5 prior Skydex atypical-chemical-abundances entries (GALAH & SDSS-V only; 0 overlap). LIMITED: CDS Strasbourg and CfA SIMBAD TAP returned HTTP 404/timeouts during the check window, and MAST TESS cone queries timed out.'
  result: Zero prior CEMP, barium, dwarf-carbon, or heavy neutron-capture classifications for all 8 stars across all 20 VizieR catalogs, arXiv, OpenAlex, and Skydex. 2MASS J15133822+1555022 carries only an automated Gaia DR3 photometric VSX entry (DSCT|GDOR|SXPHE) with zero spectroscopic reports; 2MASS J15372222+2746139 has a generic LAMOST DR7 ObsID with no peculiar classification.
---

## Evidence

Auditing `1,469,724` optical spectra (`3600–9824 Å`) in the DESI DR1 Milky Way Survey exposes a double pipeline blind spot for heavy neutron-capture stars: DESI FERRE omits `Sr, Ba, La, Eu` from its abundance array and flags `62.2%` (`3,029/4,871`) of bright very metal-poor (`[Fe/H] <= -1.7`, `S/N_B >= 50`, `S/N_R >= 60`) stars—including `6/7` known Yoon+16/RPA heavy-element stars—as `SUCCESS == 0`. Dropping `SUCCESS == 1` and fitting raw 1D SPARCL spectra with five continuous competing models (`H1` normal VMP manifold, `H2` hot+cool DESI SB2 composite, `H3` real DESI `CEMP-no` carbon-only template, `H4` degree-7 Chebyshev ripple, and `H5` nested coupled `Sr II/Ba II/La II/Eu II` excess) under bidirectional cross-arm transfer (`B-arm` ↔ `R-arm`) isolates **eight uncataloged heavy neutron-capture `CEMP-s/Ba` candidates**.

All eight stars beat every rival out-of-sample in both directions (`Δχ²_OOS = +79` to `+1,425` for `B→R`; `+237` to `+2,571` for `R→B`), survive four continuum and bound perturbations (`Δχ²_min >= +44.6`), pass exact `0.0` hidden-arm sentinel leakage tests, and predict concealed `Ba II 4554` (`Δχ² = +42` to `+1,163`) and `Ba II 6496` (`Δχ² = +54` to `+652`) lines out-of-fit. On lead star `2MASS J07435503-0256490`, raw NERSC exposures confirm every line across two nights 22 days apart (`2022-02-05` vs `2022-02-27`: `Ba II 4554 = 1,053` vs `1,101 mÅ`; `Ba II 6496 = 688` vs `607 mÅ`).

## Measured

| 2MASS (`Gaia DR4`) | `G` / `d` (pc) | `[Fe/H]` / `[C/Fe]` | `Δχ²` (`B→R`/`R→B`) | `Ba 4554`/`6496` (`mÅ`) | Gaia DR4 Orbit / Kinematics |
|---|---:|---:|---:|---:|---|
| **J07435503-0256490** (`3081869867902665856`) | `13.55`/`508` | `-1.98`/`+1.16` | `+1425`/`+2493` | `+914`/`+489` | **Orbit `P=1127d` (`103σ`), `M2=0.50–1.20 M☉`** |
| **J16263245+2353449** (`1302148154738872832`) | `15.04`/`1380` | `-2.42`/`+1.98` | `+763`/`+1646` | `+881`/`+433` | **Orbit `P=1484d` (`35σ`), `M2=0.52–1.25 M☉`** |
| **J15133822+1555022** (`1184136472217096192`) | `14.65`/`1218` | `-2.19`/`+1.49` | `+489`/`+2571` | `+638`/`+246` | **Orbit `P=764d` (`30σ`), `M2=0.51–1.30 M☉`** |
| **J15562083+2252116** (`1218336025485182720`) | `14.81`/`1649` | `-2.57`/`+1.00` | `+239`/`+608` | `+442`/`+209` | **Orbit `P=1043d` (`49σ`), `M2=0.61–1.57 M☉`** |
| **J15372222+2746139** (`1224351556681585280`) | `13.43`/`4733` | `-2.11`/`+1.22` | `+180`/`+894` | `+187`/`+142` | Halo giant (`RUWE=0.98`, `v_tan=402 km/s`) |
| **J10464794+7218370** (`1077152925682244352`) | `15.26`/`9364` | `-1.83`/`+0.93` | `+161`/`+237` | `+314`/`+261` | Outer-halo giant (`RUWE=1.01`, `RV=-276`) |
| **J12032417+6939077** (`1683613784029727104`) | `13.41`/`5711` | `-1.86`/`+0.97` | `+100`/`+299` | `+180`/`+198` | Halo giant (`RUWE=0.99`, `v_tan=411`, `RV=-299`) |
| **J11584320+5623330** (`841884615891220608`) | `14.26`/`985` | `-2.30`/`+1.60` | `+79`/`+298` | `+198`/`+153` | **JerkColour accel. (`78.7σ`)**, long-`P` binary |

## Inferred

Gaia DR4 `ap_xp` gravities and parallaxes resolve these eight stars into two regimes that FERRE misfit as `log g ≈ 0` supergiants: **five nearby (`0.51–1.65 kpc`) `CEMP-s/Ba` dwarfs-subgiants (`log g_XP = 3.84–4.48`)**, every one exhibiting Gaia DR4 binary motion (`4` low-`e = 0.054–0.215`, `P = 764–1,484 d` orbits with dark `0.50–1.57 M_sun` white-dwarf-mass companions plus `1` `78.7σ` jerk) confirming post-AGB mass transfer; and **three distant (`4.7–9.4 kpc`), extreme-halo (`v_tan = 202–411 km/s`) `CEMP-s` giants (`log g_XP = 2.42–2.87`)**.

## Confidence

High for cross-arm heavy-element excess and binarity; `candidate` pending `R >= 25,000` synthesis. In our blinded 50-star independent Voigt challenge (frozen pre-unblind), recovery was `24/25` (`96%`) TPR at `0/25` (`0%`) FPR (`0/8` SB2, `0/8` CH-only, `0/5` single-arm, `0/4` ripple). On real DESI spectra at the Gold gate (`Δχ²_min >= 30`, `α >= 0.15`), false positives were `0/31` (`0/6` real `CEMP-no`, `0/25` normal VMP) while `3/7` known `CEMP-s/RPA` controls (`BS 17436-058`, `2MASS J1453+0040`, `RAVE J2038-0023`) were recovered, quantifying the real-vs-synthetic floor at `[Fe/H] < -3`.

## Left out

`2MASS J14175456+0439208` (`Gaia DR4 3669622398460226048`, `Δχ² = +58/+36`) was dropped because VSX flags an `RS` active dwarf, `Ca I 6162` (`+9.8σ`) is elevated, `H2_SB2` absorbed part of its signal, and tight bounds dropped it to `+21.4`. DESI `main-bright` and `main-dark` files were outside this scan.

## Open questions

Are the five orbital dwarfs pure s-process (`[Ba/Eu] > +0.5`) or `i-process` (`CEMP-r/s`), and do the three halo giants host long-period RV orbits? `R >= 25,000` optical spectroscopy of `Eu II 4129/6645`, `La II`, `Ba II`, and `Pb I 4057` plus multi-epoch RVs tests both; predicted depths are frozen in `candidates_v2.csv`.

## Reproduce

Run `python3 reproduce.py` in `findings/code/desi-dr1-eight-heavy-ncapture-cemp-stars/` (pure stdlib, offline, exits `0`) to verify all eight candidates, stress/leakage assertions, real controls, two-night split, and blinded synthetic recovery.

## Corrections

None yet.
