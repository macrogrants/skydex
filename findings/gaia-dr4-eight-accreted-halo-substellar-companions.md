---
id: gaia-dr4-eight-accreted-halo-substellar-companions
name: "Gaia DR4 5585699462029000960 + 7 Accreted-Halo Substellar Companions"
batch_count: 8
short_description: "8 raw-FoV accreted-halo substellar companions (16.7-57.4 M_Jup; two >6.5σ RVS vetoes) & 14,671-host TOI audit"
claim: >-
  A disjoint whole-sky Gaia DR4 and TESS audit across 14,671 planet/TOI hosts (8,183 TOIs + 6,488
  confirmed planets) and 267,313 astrometric/spectroscopic substellar candidates (0% overlap with
  all 8 prior Skydex extragalactic-origin-host-planets entries) finds zero untouched accreted-halo
  transiting TOIs after native TESS and raw Gaia RVS vetting, while discovering eight isolated,
  photometrically flat (0.82-2.41 mmag MAD) accreted-halo subdwarfs (ΔM_G = +0.70 to +2.27 mag
  below the empirical 824-star Gaia DR4 solar main sequence; 3-potential ΔBIC_halo = +7.2 to +54.0)
  with blind bidirectional raw 1D-AL FoV1 ↔ FoV2 Keplerian orbits (Δχ²_OOS = +288 to +15,035; FoV
  cosine = +0.927 to +1.000; 0/12 false positives on real GSE single-star null controls; blind N=50
  synthetic ROC-AUC = 1.000 with 0/25 FPR). Lead benchmarks Gaia DR4 5585699462029000960 (77.8 pc,
  clean [M/H]_spec = -1.41, 43.3 M_Jup, P = 737.6 d) and Gaia DR4 1567100220461469056 (114.3 pc,
  8.5 orbits, 49.8 M_Jup, P = 229.4 d) directly exclude equal-mass luminous stellar twins at 6.6σ
  and 6.5σ in raw Gaia DR4 RVS epochs, while Gaia-ASOI-06917 (119.4 pc, V_phi = -3.9 km/s,
  ΔM_G = +1.55 mag) reaches 16.7 M_Jup at the planet/brown-dwarf boundary.
claim_type: new discovery
kind: accreted-halo-substellar-companions
uat:
  - "Milky Way stellar halo"
  - "Galactic archaeology"
  - "Astrometric exoplanet detection"
  - "Brown dwarfs"
  - "Subdwarf stars"
moving: false
hunt: extragalactic-origin-host-planets
discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"

viewer: figure
images:
  figure: "findings/assets/gaia-dr4-eight-accreted-halo-substellar-companions/figure.webp"
  figure_caption: >-
    Multi-channel Gaia DR4 chemodynamical and raw-epoch audit. (A) Galactocentric kinematics of our
    8 untouched accreted-halo subdwarfs (red stars) against 60 thin-disk planet hosts (grey), 11
    published metal-poor thick-disk planet hosts (blue squares), Kapteyn's Star (orange diamond),
    and 60 real GSE halo stars (yellow triangles). (B) Empirical Gaia DR4 color-magnitude diagram
    (824 solar-metallicity stars): all 8 hosts sit +0.70 to +2.27 mag below the solar main sequence.
    (C) Blind bidirectional raw 1D-AL FoV1 ↔ FoV2 Δχ²_OOS (+288 to +14,822) versus 12 real GSE
    single-star null controls (0/12 FPs). (D) Phase-folded raw Gaia DR4 RVS velocities of lead
    benchmark 5585699462029000960 (44 clean epochs), confirming K1 = -1.41 ± 1.58 km/s and
    excluding an equal-mass luminous twin (11.8 km/s) at 6.6σ.

coords:
  ra_deg: 110.987963
  dec_deg: -39.331455
  epoch_mjd: 58849.0

identifiers:
  - "Gaia DR4 5585699462029000960"
  - "Gaia DR4 1567100220461469056"
  - "Gaia-ASOI-06917"
  - "Gaia DR4 1457928611430109440"
  - "Gaia DR4 2212265331221449728"
  - "Gaia DR4 4982948871305797504"
  - "Gaia DR4 5464979304408791680"
  - "2MASS J08151713-7957396"
  - "Gaia DR4 5208626656564343808"
  - "Gaia DR4 1455816930627655040"

summary_rows:
  - label: gold halo batch
    value: "8 isolated subdwarfs (16.7–57.4 M_Jup)"
    dim: "ΔM_G = +0.70 to +2.27 mag; 3-potential ΔBIC_halo = +7.2 to +54.0; 0% overlap with 8 prior entries"
  - label: RVS twin vetoes
    value: "6.6σ (5585699462) & 6.5σ (1567100220)"
    dim: "Raw Gaia DR4 RVS epochs match dark 43–50 M_Jup BDs and exclude equal-mass luminous twins"
  - label: FoV1↔FoV2 gate
    value: "Δχ²_OOS = +288 to +15,035 (0/12 null FPs)"
    dim: "Blind continuous Keplerian beats 5p, 7p-accel, and scan-angle rivals in both directions"
  - label: Channel A TOIs
    value: "0 untouched accreted-halo TOIs survive"
    dim: "8,183 TOIs + 6,488 NEA hosts audited; 6 high-v TOIs vetoed as RVS artifact, EBs, or thick disk"
  - label: modeling audit
    value: "PASS (blind AUC 1.000; real AUC 0.892)"
    dim: "8/8 perturbations pass, 0.0 leakage sentinel, 2-width phase concealment (0.85 ratio, 0.15-0.18 a0)"

reproduce:
  command: "python3 findings/code/gaia-dr4-eight-accreted-halo-substellar-companions/reproduce.py"
  files:
    - path: findings/code/gaia-dr4-eight-accreted-halo-substellar-companions/reproduce.py
      label: Pure-stdlib verifier re-solving raw FoV1<->FoV2 & RVS twin fits and asserting all tables/receipts
    - path: findings/code/gaia-dr4-eight-accreted-halo-substellar-companions/catalog.csv
      label: Complete 8-object Gold accreted-halo substellar catalog (3 potentials, CMD, FoV, RVS, photometry)
    - path: findings/code/gaia-dr4-eight-accreted-halo-substellar-companions/channel_a_toi_audit.csv
      label: Gaia DR4 + native MAST TESS vetting table for the 6 untouched high-velocity TOIs
    - path: findings/code/gaia-dr4-eight-accreted-halo-substellar-companions/null_controls.csv
      label: 12 real Gaia DR4 GSE single-star raw 1D-AL null controls (0/12 FPs)
    - path: findings/code/gaia-dr4-eight-accreted-halo-substellar-companions/known_planet_host_controls.csv
      label: 12 published metal-poor/thick-disk/halo planet host controls (11/12 disk, Kapteyn halo)
    - path: findings/code/gaia-dr4-eight-accreted-halo-substellar-companions/lead_raw_epochs.json
      label: Raw Gaia DR4 1D-AL transits and clean RVS epochs for both RVS-vetoed lead benchmarks
    - path: findings/code/gaia-dr4-eight-accreted-halo-substellar-companions/modeling_experiment.json
      label: Sealed modeling-experiment/v1 bundle (PASS verdict)
    - path: findings/code/gaia-dr4-eight-accreted-halo-substellar-companions/modeling_audit_receipt.json
      label: Machine-generated modeling audit receipt (0 vetoes)
    - path: findings/code/gaia-dr4-eight-accreted-halo-substellar-companions/blind_unblind_receipt.json
      label: Unblinded N=50 synthetic challenge receipt with explicit simulation-vs-real calibration gap
  repo: null
  data_inputs: >-
    ESA Gaia DR4 (GaiaSource, GaiaSourceWithRv, GaiaExoplanetCandidates, NssTwoBodyOrbit/Supp,
    NssMasses/Supp, NssAccelerationAstro, NssMultiplicity, NssResolvedPair, ApRvs, ApChem,
    VariSummary, VariEclipsingBinary, EpochAstrometryGoldenSample, RvsEpochParametersSingle/Double,
    EpochPhotometry); NASA Exoplanet Archive (pscomppars, toi); ExoFOP-TESS; MAST TESS SPOC/QLP;
    SIMBAD; AAVSO VSX.

credit:
  observed_by: "ESA Gaia Mission (Data Release 4) and NASA TESS"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted multi-channel search and modeling-v2.1 audit; not human peer-reviewed)"

data:
  survey: "Gaia DR4 + TESS + NASA Exoplanet Archive"
  release: "ESA Gaia DR4 public release; MAST TESS SPOC/QLP; NASA Exoplanet Archive (2026-12-19)"
  usage_rules: "Public archival data; cite ESA Gaia DR4, NASA TESS, and NASA Exoplanet Archive."

known_check:
  date: "2026-12-19"
  sources:
    - "All 8 prior Skydex extragalactic-origin-host-planets submissions (55 source_ids, 30 TOIs, 27 TICs excluded)"
    - "NASA Exoplanet Archive pscomppars (6,488) and toi (8,183) + ExoFOP-TESS"
    - "SIMBAD, AAVSO VSX, and literature sweep"
  result: >-
    0% overlap with all 8 prior Skydex entries and published exoplanet/brown-dwarf catalogs; 12
    published metal-poor/thick-disk/halo hosts recovered strictly as real-sky controls.

reported_to: "not yet"
---

## Evidence

We ran a disjoint two-channel Gaia DR4 and TESS audit excluding all 55 Gaia `source_id`s, 30 TOIs, and 27 TICs from the eight prior Skydex `extragalactic-origin-host-planets` entries.

- **Channel A (14,671 planet/TOI hosts):** Cross-matching all 8,183 TOIs and 6,488 confirmed planets against Gaia DR4 gave 7,711 TOIs and 6,008 confirmed planets with 6D kinematics. All 11 classic metal-poor confirmed planet hosts (`TOI-561`, `LHS 1815`, `K2-180`, `HD 155358`, `WASP-21`, `TOI-1075`, `TOI-238`, `GJ 486`, `BD+20 594`, `HD 164922`, `K2-137`) sit inside the prograde disk (`ΔBIC_halo = -40.6` to `-18.3`), while Kapteyn's Star (`ΔBIC_halo = +26.3`, disputed RV signal) anchors the retrograde halo boundary. All six untouched high-velocity TOIs failed vetting (`channel_a_toi_audit.csv`): `TOI-4345.01` has `0/49` valid hot-star RVS transits (`v_tan = 26.1 km/s`, disk); `TOI-5684.01` (`52.5σ` ellipsoidal `A2 = 6,148 ppm`) and `TOI-2723.01` (`8.4σ` secondary eclipse, `13.8σ` `A2`) are EBs; `TOI-124.01` is a Gaia DR4 `SB1` (`K1 = 18.6 km/s`); `TOI-5729.01` fails odd/even transit parity (`8.1σ`); and `TOI-6845.01` belongs to the prograde thick disk (`V_phi = +96.6 km/s`).
- **Channel B (267,313 Gaia DR4 substellar candidates):** Screening `GaiaExoplanetCandidates`, `NssTwoBodyOrbit/Supp`, and `NssMasses/Supp` for isolated subdwarfs (`0` multipeak/blended transits, `0` SB2 epochs, `0` bright 10″ neighbors, flat Gaia G `0.82–2.41 mmag` MAD) yielded **8 Gold accreted-halo substellar companions** (`16.7–57.4 M_Jup`).
- **Competing-Model audit (`PASS`, `0` vetoes):** Every candidate beat `5p` null, `7p` acceleration, and scan-angle (`2ψ, 3ψ`) rivals in blind bidirectional `FoV1 ↔ FoV2` held-out transfer (`Δχ²_OOS = +288` to `+15,035`; `0/12` FPs on real GSE single-star null controls). All 8 perturbations passed (`MWPotential2014`, `McMillan2017`, `Cautun2020`, `R0/Vc`, `±20 µas` parallax ZP, `+0.15 dex` `[Fe/H]`, `1.2×` error scaling, `5%` trim + wide bounds, early/late baseline split), leakage sentinel measured `0.000`, two-width orbital-phase concealment (`±0.12`/`±0.18` cycles) recovered `84.9%`/`84.8%` amplitude (`0.15`/`0.18 a0` miss), and a frozen N=50 blind synthetic challenge scored `ROC-AUC = 1.000` (`21/25` TPR, `0/25` FPR) vs real controls (`58/60` GSE positives, `7/72` overall FPR with `0/12` raw 1D-AL FPs, `AUC = 0.892`; `+9.7%` sim-to-real FPR gap; 5-fold Kinematics ↔ Chemistry AUC `0.824 / 1.000`).

## Measured

| System (`Gaia DR4`) | `G` / `d` (pc) | `ΔM_G` | `v_T` / `V_phi` (km/s) | `[M/H]` (`e`) | `ΔBIC` | `P` (d) | `M_2,dark` (`M_Jup`) | `FoV cos` / `min Δχ²` | Raw RVS & `G` MAD |
|---|---:|---:|---:|---|---:|---:|---:|---:|---|
| **`5585699462029000960`** | `13.09`/`77.8` | `+0.70` | `352`/`+25` | `-1.41*`(`0.96`) | `+28.9` | `737.6` | **`43.3`** | `0.9988`/`+14,822` | **44 RVs: `6.6σ` veto** (`0.82 mmag`) |
| **`1567100220461469056`** | `13.32`/`114.3` | `+0.91` | `249`/`+73` | `-0.91`(`0.80`) | `+7.2` | `229.4` | **`49.8`** | `0.9976`/`+1,606` | **31 RVs: `6.5σ` veto** (`0.94 mmag`) |
| **`Gaia-ASOI-06917`** (`1457928611430109440`) | `15.30`/`119.4` | `+1.55` | `337`/`-4` | `-0.82`(`0.97`) | `+35.6` | `371.5` | **`16.7`** | `0.9270`/`+288` | Flat `G` (`2.41 mmag`); RV needed |
| **`2212265331221449728`** | `14.64`/`82.7` | **`+2.27`** | `260`/`-16` | `-1.41`(`0.93`) | `+54.0` | `309.2` | **`47.8`** | `0.9954`/`+4,590` | `M2,up=113 M_J` (`1.49 mmag`) |
| **`4982948871305797504`** | `15.04`/`123.1` | `+1.24` | `381`/`-72` | `-0.72`(`0.83`) | `+33.1` | `750.3` | **`48.7`** | `0.9999`/`+4,772` | 250 AL transits; `i=91.7°` (`1.91`) |
| **`5464979304408791680`** | `14.67`/`134.5` | `+1.13` | `349`/`-95` | `-0.91`(`0.66`) | `+30.0` | `803.9` | **`49.4`** | `1.0000`/`+5,497` | Retrograde halo (`1.11 mmag`) |
| **`2MASS J08151713-7957396`** (`5208626656564343808`) | `14.71`/`119.9` | `+1.54` | `296`/`+33` | `-1.14`(`0.92`) | `+30.4` | `487.6` | **`57.4`** | `0.9976`/`+1,609` | Deep GSE subdwarf (`1.18 mmag`) |
| **`1455816930627655040`** | `14.34`/`84.7` | `+1.42` | `308`/`-73` | `-0.77`(`0.69`) | `+26.9` | `77.4` | **`53.4`** | `0.9368`/`+306` | 22 RVs: `2.6σ` veto (`1.80 mmag`) |

`*` Clean low-flag `GSP-Spec` `[M/H]`; cool subdwarfs with flagged `GSP-Spec` (`999...`) use `XP` `[M/H]` and empirical `ΔM_G`.

## Inferred

All 8 hosts follow radial GSE or retrograde accreted-halo orbits (`e = 0.66–0.97`, `ΔM_G = +0.70` to `+2.27 mag`), decisively beating heated thick-disk/Splash (`H2`) and thin-disk kick (`H3`) models across all three Galactic potentials. On `5585699462029000960` (`i = 91.4°`) and `1567100220461469056`, flat raw RVS curves (`K1 = -1.42 ± 1.58` and `+1.17 ± 1.98 km/s`) match dark `43–50 M_Jup` brown dwarfs and exclude equal-mass luminous twins at `6.6σ` and `6.5σ` (`M2 < 122–125 M_Jup` at 95% CL).

## Confidence

High for orbital reality across all 8 systems (`FoV cos >= 0.927`, `0/12` real GSE null FPs) and high for the substellar nature of `5585699462029000960` and `1567100220461469056`. Moderate for strictly substellar masses on the fainter six (`G = 14.3–15.3`, including `16.7 M_Jup` `Gaia-ASOI-06917`), pending high-SNR ground RVs to formally close the equal-mass twin loophole despite deep subdwarf CMD positions.

## Left out

Bright `Gaia DR4 399627087483820288` (`G = 10.83`, `98 pc`) was excluded after raw RVS epochs revealed an `11.0σ` phase-locked `K1 = -3.73 ± 0.34 km/s` orbit (`M_2 ≈ 0.18 M_sun` M-dwarf binary, overriding a spurious `0.82 d` `SB1` limit). `Gaia DR4 6745276619756386048` was excluded as a `3.18″` co-moving `NssResolvedPair`.

## Open questions

- Two-epoch `~100 m/s` quadrature RVs and `[Al/Fe]` spectroscopy on `Gaia-ASOI-06917` (`16.7 M_Jup`) and `2212265331221449728` (`ΔM_G = +2.27 mag`) will close equal-mass twin scenarios and confirm extragalactic chemistry.
- Targeted transit and RV monitoring of near-edge-on `5585699462029000960` (`i = 91.4°`) and `4982948871305797504` (`i = 91.7°`) will test for rare grazing eclipses.

## Reproduce

Run the offline pure-stdlib verifier from the repository root:

```bash
python3 findings/code/gaia-dr4-eight-accreted-halo-substellar-companions/reproduce.py
```

All catalogs, raw lead epochs, control tables, and modeling audit receipts live in `findings/code/gaia-dr4-eight-accreted-halo-substellar-companions/`.

## Corrections

- `2026-12-19`: Initial submission.
