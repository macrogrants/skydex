---
id: gaia-dr4-imaged-and-circumbinary-exoplanet-astrometry
name: "KOINTREAU-4 + 3"
claim_type: new discovery
batch_count: 4
kind: exoplanet
hunt: gaia-dr4-known-exoplanet-astrometry
status: candidate
short_description: "Gaia DR4 astrometry of imaged & binary hosts: circumbinary KOINTREAU-4 b, coplanar BEBOP-4, Kepler-453 & Kepler-517"
claim: "Five-model continuous raw 66-month Gaia DR4 1D-AL epoch astrometry across 502 matched directly imaged, circumbinary, and S-type exoplanet hosts (calibrated against 4,940 10:1 matched field controls, 93 real benchmarks, 60 quiet controls, and a pre-committed N=30 blind challenge with AUC=0.982) uncovers a 2.67x NssAccelerationAstro excess around directly imaged planet hosts (17/84 vs 63/830, p=7.46e-4) and delivers four zero-overlap, independently verified companion architectures: (1) KOINTREAU-4's 3.85-yr eccentric inner companion (dBIC=+166.0, M2>=35.0 M_Jup dark limit with luminous M-dwarf dilution mapped), identifying KOINTREAU-4 b (180 AU) as a young circumbinary imaged companion; (2) BEBOP-4 (AB) b independently verified via two-orbit 1D-AL modeling (dBIC=+54.0 over the 71.97-d inner binary), confirming Gaia DR4 RvCombinedOrbitalSolutions 3D prograde coplanarity (Delta_i_3D=7.1 deg) and true mass 20.9 M_Jup; (3) Kepler-453 AB's Welsh+15-locked outer third-body acceleration (dBIC_outer=+16.7, g=0.0455 mas/yr^2, M_min>=13.2 M_Jup at 5 AU); and (4) Kepler-517 A's Furlan+17 AO-vetted (Nc=0) outer acceleration (dBIC=+90.5, g=0.0471 mas/yr^2, M_min>=6.2 M_Jup at 4.1 AU), alongside four secondary/benchmark audits including refutation of Gaia DR4 NssTwoBodyOrbitSupp's 31.73-d alias on psi1 Dra B."
discovered_date: "2026-12-19"
discoverer: "@SinatrasC, with Paradigma Discovery Well"
moving: false
coords:
  ra_deg: 246.616043
  dec_deg: -26.421010
identifiers:
  - "2MASS J16262785-2625152"
  - "KOINTREAU-4"
  - "Gaia DR4 6045818685674325760"
  - "BEBOP-4 A"
  - "TIC 229059574"
  - "Gaia DR4 3961485079994112896"
  - "Kepler-453"
  - "KIC 9632895"
  - "Gaia DR4 2107434834610481920"
  - "Kepler-517"
  - "KOI-303"
  - "Gaia DR4 2077409645964537472"
uat:
  - "Astrometry"
  - "Exoplanet dynamics"
  - "Direct imaging"
  - "Astrometric binary stars"
reported_to: "not yet"
viewer: figure
images:
  figure: "findings/assets/gaia-dr4-imaged-and-circumbinary-exoplanet-astrometry/figure.webp"
  figure_caption: "A: Raw Gaia DR4 1D-AL observed vs. model residuals split by FoV1 (blue) and FoV2 (orange) for all four confirmed primaries (KOINTREAU-4 3.85-yr orbit, BEBOP-4 A outer 1821-d circumbinary BD residual after subtracting the 71.97-d inner binary, Kepler-453 outer acceleration after subtracting the Welsh+15 27.32-d binary, and Kepler-517 10.8-sigma acceleration). B: Model-independent dynamical mass vs. orbital separation showing KOINTREAU-4's dark lower bound (35.0 M_Jup) and luminous M-dwarf dilution bar linked to imaged KOINTREAU-4 b (180 AU), BEBOP-4 (AB) b's true mass (20.9 M_Jup), Kepler-453 and Kepler-517 outer loci, and Kepler-16/BEBOP-3 3-sigma outer limits (<1.24/1.44 M_Jup at 5 AU). C: 10:1 matched Gaia DR4 population rates (Pop A 2.67x NssAccelerationAstro excess, p=7.46e-4), BEBOP-4 3D coplanarity (Delta_i_3D=7.1 deg), and psi1 Dra B 31.73-d Supp-alias refutation. D: Pre-committed N=30 blind challenge mass recovery (full-orbit median 1.000 vs. curved M1 median 0.206) and sim-vs-real calibration (+39.6 pp benchmark TPR gap; 0/60 quiet real FP; 24/41 active binary pass rate)."
summary_rows:
  - label: "KOINTREAU-4 (Imaged)"
    value: "P = 3.85 yr, e = 0.67, M2 >= 35.0 M_Jup (dark limit)"
    dim: "dBIC = +166.0, cos_FoV = 0.996; 14 mas inner pair inside Keck/NIRC2 limit makes KOINTREAU-4 b (180 AU) circumbinary"
  - label: "BEBOP-4 (AB) b (CB 3D)"
    value: "Delta_i_3D = 7.1 deg (prograde), M_true = 20.9 M_Jup"
    dim: "2-orbit raw 1D-AL dBIC = +54.0 over 71.97-d binary; confirms Gaia DR4 RvCombinedOrbitalSolutions & Triaud+25 prediction"
  - label: "Kepler-453 & Kepler-517"
    value: "g = 0.0455 & 0.0471 mas/yr^2 (dBIC = +16.7 & +90.5)"
    dim: "Kepler-453 Welsh+15-locked outer third body (>=13.2 M_Jup @ 5 AU); Kepler-517 Furlan+17 Nc=0 AO-vetted (>=6.2 M_Jup @ 4.1 AU)"
  - label: "Pop A Imaging Excess"
    value: "20.24% vs. 7.59% NssAccelerationAstro (2.67x, p = 7.46e-4)"
    dim: "17/84 hosts vs. 63/830 10:1 matched field controls despite 0.124x NssResolvedPair visual-binary screening"
  - label: "Blind & Real Calibration"
    value: "N=30 Blind AUC = 0.982 (14/15 TP, 14/15 TN); 0/60 quiet FP"
    dim: "Zero leakage (0.0 across 14 targets); 50/93 real benchmark TPR (+39.6 pp gap); 6/14 candidates adversarially vetoed"
credit:
  observed_by: "ESA Gaia (DR4 TAP, NSS tables, RvCombinedOrbitalSolutions & EPOCH_ASTROMETRY); NASA Exoplanet Archive; VizieR (WDS, Furlan+2017 AO, Brandt+2021 HGCA, Kervella+2022)"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent adversarial vetting; not human peer-reviewed)"
data:
  survey: "ESA Gaia DR4; NASA Exoplanet Archive"
  release: "Gaia DR4 (Dec 2026); NASA Exoplanet Archive pscomppars (Dec 2026)"
  usage_rules: "Public archival data only; no proprietary observations used"
known_check:
  date: "2026-12-19"
  sources:
    - "All live Skydex exoplanet submissions as of 2026-12-19"
    - "ESA Gaia DR4 NssTwoBodyOrbit(_Supp), NssAccelerationAstro(_Supp), NssMultipleOrbits, NssMasses, RvCombinedOrbitalSolutions, GaiaExoplanetCandidates"
    - "VizieR WDS, Furlan+2017 Kepler AO, Mugrauer+2019, Weiss+2024 KGPS, Brandt+2021 HGCA, Kervella+2022, Gaia DR3 NSS (I/357)"
    - "arXiv & SIMBAD targeted checks (Couture+26, Triaud+25, Welsh+15, Maxted+25, Desrochers+18, Endl+16, Van Zandt+26, Blakely+26)"
  result: "Zero overlap with prior Skydex submissions or published Gaia DR4 analyses across all four primary targets. Gaia DR4 NSS and RvCombinedOrbitalSolutions catalog orbits are credited upfront on every system; six initial pipeline leads (Kepler-1130, HD 180902, HIP 81991, HD 190360, HD 170469, MWC 758) were adversarially vetoed and excluded from claims."
reproduce:
  command: "python3 -I findings/code/gaia-dr4-imaged-and-circumbinary-exoplanet-astrometry/reproduce.py"
  files:
    - path: "findings/code/gaia-dr4-imaged-and-circumbinary-exoplanet-astrometry/reproduce.py"
      label: "Pure-stdlib offline verifier recomputing 1D-AL fits, dynamical masses, 3D mutual inclination, Fisher p-values, blind metrics, and digests"
    - path: "findings/code/gaia-dr4-imaged-and-circumbinary-exoplanet-astrometry/targets_summary.csv"
      label: "Parameters, model metrics, FoV cosines, mass limits, and Gaia DR4 NSS credits for 4 primary and 4 secondary/benchmark hosts"
    - path: "findings/code/gaia-dr4-imaged-and-circumbinary-exoplanet-astrometry/vetting_audit.csv"
      label: "Complete 14-target adversarial vetting ledger (4 confirmed, 4 secondary/benchmark, 6 rejected) with zero-leakage checks"
    - path: "findings/code/gaia-dr4-imaged-and-circumbinary-exoplanet-astrometry/blind_calibration.json"
      label: "Pre-committed N=30 blind challenge predictions, truth labels, mass-bias audit, and real-sky control calibration"
    - path: "findings/code/gaia-dr4-imaged-and-circumbinary-exoplanet-astrometry/population_rates.json"
      label: "10:1 matched Gaia DR4 population census tables and dynamical-physics verification inputs"
    - path: "findings/code/gaia-dr4-imaged-and-circumbinary-exoplanet-astrometry/epoch_fits_compact.json"
      label: "Frozen clean Gaia DR4 1D-AL transit data and best-fit curves for all 4 primaries plus psi1 Dra B"
  data_inputs: "ESA Gaia DR4 TAP & DataLink (EPOCH_ASTROMETRY, NSS tables, RvCombinedOrbitalSolutions); NASA Exoplanet Archive pscomppars"
---

## Evidence

- **10:1 matched Gaia DR4 census:** Cross-matching `508` directly imaged (`Pop A`), circumbinary (`Pop B CB`), and S-type binary (`Pop B S-type`) exoplanet hosts yields `502` Gaia DR4 matches (`98.8%`) paired against `4,940` `(G, BP-RP, parallax, |b|)`-matched field controls. Directly imaged hosts (`N=84`) show a **`2.67x` `NssAccelerationAstro` excess** (`17/84 = 20.24%` vs. `63/830 = 7.59%`, Fisher `p=7.46e-4`) despite `0.124x` `NssResolvedPair` visual-binary screening (`1/84` vs. `80/830`, `p=4.36e-3`). S-type hosts (`N=392`) show `RUWE > 1.4` (`5.10%` vs. `12.50%`, `0.41x`, `p=3.47e-6`) and astrometric two-body depletion (`0.46x`, `p=1.37e-4`). Circumbinary hosts (`N=44`) yield `4/44` (`9.09%`) `NssMultipleOrbits` entries (`7.46x` vs. field controls, `p=6.78e-3`), reported strictly as an empirical DR4 catalog yield because close-binary pre-selection naturally elevates multiplicity over single field stars.
- **Five-model raw 1D-AL verification:** Across `524` epoch-astrometry targets, we fit five continuous models (`M0` 5p; `M1` 7p/9p accel/jerk; `M2` Keplerian or 2-orbit CB; `M3` known-binary accel; `M4` `2psi` scan harmonics + FoV offset + 2018 refocus + Student-t) with bidirectional `FoV1 <-> FoV2` transfer, five perturbation sweeps (`OBMT/5sigma`, `3.5sigma`, `1.5x` errors, tighter/wider bounds), two-window concealment (`1.0`/`1.5 yr`), and zero-leakage sentinel checks (`max_diff = 0.0` across all `14` audited targets).
- **Upfront ESA Gaia DR4 credits:** Gaia DR4 NSS and `RvCombinedOrbitalSolutions` publish catalog solutions for `KOINTREAU-4` (`NssTwoBodyOrbit`, `28sigma`), `BEBOP-4 A` (`RvCombinedOrbitalSolutions`), `Kepler-453` (`NssMultipleOrbits`, `NssAccelerationAstro`), and `Kepler-517` (`NssAccelerationAstro`, `10.8sigma`). Our contribution is independent raw 1D-AL multi-model/FoV/concealment validation, quantitative `M3`/AO/photocenter-dilution vetting, and first synthesis of their planetary-system architectures.

## Measured

| System (`Gaia DR4`) | Role (`Model`) | `dBIC` (`vs M4`) | `cos_FoV12` | Key Dynamical Measurement & Prior Credit |
|---|---|---:|---:|---|
| **KOINTREAU-4** (`6045818685674325760`) | Primary 1 (`M2_ecc`) | `+166.0` (`+132.8`) | `0.996` | `P=3.85 yr`, `e=0.67`, `a0=1.04 mas`, `i=73.9 deg`, `M2>=35.0 M_J` dark limit (DR4 `NssTwoBodyOrbit`; Couture+26) |
| **BEBOP-4 A** (`3961485079994112896`) | Primary 2 (`2-orbit`) | `+54.0` (outer) | `0.905` | `71.97 d + 1821 d`, `sigma_jit 0.048->0.013 mas`, `Delta_i_3D=7.1 deg`, `M=20.9 M_J` (DR4 `RvCombined`; Triaud+25) |
| **Kepler-453** (`2107434834610481920`) | Primary 3 (`CB+g`) | `+16.7` (`+40.1` `M0`) | `0.942` | Welsh+15-locked (`27.32 d`) + outer `g=0.0455 mas/yr^2` (`PA=113 deg`), `M_min>=13.2 M_J` @ `5 AU` (DR4 `NssMultiple`) |
| **Kepler-517** (`2077409645964537472`) | Primary 4 (`M1_7p`) | `+90.5` (`+68.4`) | `0.984` | `g=0.0471 mas/yr^2` (`PA=118 deg`), `M_min>=6.2 M_J` @ `4.1 AU`; `6.5"` star B `4,168x` too weak; Furlan+17 `Nc=0` |

- **Secondary & benchmark systems:** **2MASS J22501512+2325342** (`dBIC=+167.2`, `P=5.50 yr`, `cos_FoV=1.000`, prior DR3 `Acceleration9`) makes directly imaged `2MASS J2250+2325 b` (`518 AU`) circumbinary, but `RUWE=2.65` and `ipd_gof_harmonic_amplitude=0.107` favor a luminous M+M inner binary (`42-73 mas`), not a dark brown dwarf. On **psi1 Dra B**, `M1_7p` (`dBIC=+28.7`, `g=0.0663 mas/yr^2`, conceal `+26.1/+41.1`, HGCA `SNR=3.5`) matches cold Jupiter `psi1 Dra B b` (`~1.5-2.2 M_J`) and **refutes Gaia DR4 `NssTwoBodyOrbitSupp`'s `31.73 d` alias** (`dBIC=+5.8` better; `>1000sigma` RV-excluded). On benchmarks **Kepler-16** (DR3 NSS 3D orbit) and **BEBOP-3** (DR4 `AstroSpectroSB1`), binary subtraction yields `3sigma` outer limits **`< 1.24 M_J`** and **`< 1.44 M_J`** at `5 AU`.

## Inferred

`KOINTREAU-4`'s `14 mas` (`~1.9 AU`) orbit lies inside Keck/NIRC2's `40 mas` diffraction limit, explaining its AO non-detection and establishing `KOINTREAU-4 b` (`11.5-15.3 M_J`, `180 AU`) as a young circumbinary imaged companion. Photocenter dilution permits a luminous M-dwarf pair (`Delta G=1-3`, `65-226 M_J`) above the `35.0 M_J` dark bound. On `BEBOP-4`, combining our two-orbit raw verification with Gaia DR4 `RvCombinedOrbitalSolutions` breaks the `180 deg` node degeneracy and confirms prograde coplanarity (`Delta_i_3D=7.1 deg < 15 deg`), fulfilling Triaud+25's prediction. On `Kepler-453` and `Kepler-517`, known visual stars are `4,168x-10,000x` too weak, pointing to unseen outer giant, brown-dwarf, or faint stellar companions.

## Confidence

- **Pre-committed blind challenge (`N=30`):** Frozen before unblinding: **`14/15` TP (`93.3%`)**, **`14/15` TN (`93.3%`)**, `Precision=93.3%`, **`ROC-AUC=0.9822`**. Full-orbit mass recovery is unbiased (median `0.9996`, IQR `0.012`), whereas curved-accel `M1` fiducial masses underestimate true mass by `~5x` (median `0.2056`). The lone FP (`BLIND_006`) exposed a permanent OBMT `2227-2242` step missed by fixed-epoch `M4`; the lone FN (`BLIND_028`, `P=56.5 yr`) missed `cos_FoV12` (`0.736` vs. `0.75`).
- **Real controls & sim-real gap:** Excluded benchmarks pass at **`50/93` (`53.8%`, `+39.6 pp` gap** from long-period HGCA-only arcs), quiet controls give **`0/60` (`0.0%`) FP**, and active NSS/high-RUWE controls pass strict 1D-AL gates at `24/41` (`58.5%`; `12/41` blend-free), proving AO/RV/WDS vetting is mandatory. `Kepler-517` passes both `1.0`/`1.5 yr` concealments (`+25.3/+80.2`); `KOINTREAU-4` passes `1.0 yr` (`+37.4`), while `1.5 yr` (`-18.1`, `r=0.990`) removes periastron.

## Left out

Six initial leads failed adversarial vetting and are excluded (`vetting_audit.csv`): **Kepler-1130** (known Weiss+24 `0.21 M_sun` M-dwarf at `~12 AU`), **HD 180902** (known Luhn+19 `44.5 M_J` companion at `~7 AU`, `g_max/g_obs=1.01`), **HIP 81991** (published in Van Zandt+26), **HD 190360** (prior 3D masses in Feng+21, Xiao+23, Giovinazzi+25, DR4), **HD 170469** (DR4 `RvCombined`, `-51.2` concealment collapse, `2.9x` RV mass-function conflict, HGCA null), and **MWC 758** (Blakely+26 detection, Skydex overlap, failed strict gates).

## Open questions

Radial velocities or VLTI/Keck interferometry on `KOINTREAU-4` will break the `35 M_J` dark vs. luminous M-dwarf degeneracy. Long-baseline RV, AO, and Gaia DR5 astrometry are needed to close the `M propto a^2` orbits of `Kepler-453` and `Kepler-517` and constrain `psi1 Dra B b`'s 3D inclination.

## Reproduce

```bash
python3 -I findings/code/gaia-dr4-imaged-and-circumbinary-exoplanet-astrometry/reproduce.py
```

## Corrections

None yet (initial 2026-12-19 submission).
