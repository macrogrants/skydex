---
id: harvard-plates-four-bh-outbursts
name: "Four Unreported Black-Hole Outbursts on Harvard Plates (DASCH DR7) & Recurrence Rate"
batch_count: 4
short_description: "QZ Vul (1925), MAXI J0637-430 (1940), GU Mus (1923), MM Vel (1902) + 1/38.6 yr rate"
claim: "Forced photometry of 34 black-hole transients across 25,860 Harvard DASCH DR7 plates (1890–1990) identifies four outbursts with no prior report found — QZ Vul (Sep 1925, 6 nights, equiv B=16.67), MAXI J0637-430 (Feb 1940, 3 nights, B=16.37), GU Mus (Mar–Apr 1923, 8 plates, B=14.58), and single-plate MM Vel (May 1902, weakest, p=0.12) — and yields a colour-corrected recurrence rate of 1 per 38.57 yr (95%: 19.58–89.34 yr; β=+0.490, p=0.054 with Swift/BAT)."
claim_type: new discovery
kind: historical-plate-outbursts
uat:
  - "X-ray transient sources"
  - "Low-mass x-ray binary stars"
  - "X-ray binary stars"
  - "Time domain astronomy"
moving: false
discoverer: "Piousvir Singh (@Pious1020)"
discovered_date: "2026-12-21"
viewer: figure
images:
  figure: findings/assets/harvard-plates-four-bh-outbursts/lightcurves.webp
  figure_caption: "DASCH DR7 light curves: QZ Vul (1925), MAXI J0637-430 (1940), GU Mus (1923), MM Vel (1902), and control A0620-00 (1917)."
  crosshair: false
  scale_label: "DASCH DR7 forced photometry, 1890–1990 (25,860 plates)"
coords:
  ra_deg: 300.706
  dec_deg: 25.236
identifiers:
  - "QZ Vul"
  - "GS 2000+251"
  - "MAXI J0637-430"
  - "GU Mus"
  - "GRS 1124-684"
  - "MM Vel"
  - "GRS 1009-45"
summary_rows:
  - label: QZ Vul (1925)
    value: "6 nights · B = 16.67"
    dim: "W=12.73, 0/1300 controls (1.13 mag bright)"
  - label: MAXI J0637-430 (1940)
    value: "3 nights · B = 16.37"
    dim: "S/N 10.8/11.1/8.4, 0/1440 controls"
  - label: GU Mus (1923)
    value: "8 plates · B = 14.58"
    dim: "W=13.34, 1/816; 2 plates in DASCH pipe"
  - label: MM Vel (1902)
    value: "1 plate · g ≈ 13.6–13.93"
    dim: "b29873_0, S/N 26.8; weakest (p=0.12)"
  - label: Astra rate (9 BHs)
    value: "1 / 38.57 yr (19.6–89.3)"
    dim: "8 / 308.57 eff. yr (multi-night: 45.0 yr)"
  - label: Period fit (+ BAT)
    value: "β = +0.490 (p = 0.054)"
    dim: "√P tail 0.000176 (0.152 w/o V404 & GRO)"
reproduce:
  command: "python3 findings/code/harvard-plates-four-bh-outbursts/reproduce.py"
  files:
    - path: findings/code/harvard-plates-four-bh-outbursts/reproduce.py
      label: "Pure-stdlib verification of Garwood rates, exact ratio/slope tests, and event photometry"
    - path: findings/code/harvard-plates-four-bh-outbursts/inclusive_sample.csv
      label: "9 optical + 7 Swift/BAT effective exposures and event counts"
    - path: findings/code/harvard-plates-four-bh-outbursts/inclusive_rates.csv
      label: "Inclusive recurrence-rate sensitivity table"
    - path: findings/code/harvard-plates-four-bh-outbursts/rates.csv
      label: "Multiple-night recurrence-rate table"
    - path: findings/code/harvard-plates-four-bh-outbursts/inclusive_comparisons.csv
      label: "Exact conditional ratio (R) and slope (β) test outputs"
    - path: findings/code/harvard-plates-four-bh-outbursts/power_tests.csv
      label: "Exact √P upper-tail probability tests"
    - path: findings/code/harvard-plates-four-bh-outbursts/event_photometry.csv
      label: "Natural-band equivalent B magnitudes and residual percentiles"
    - path: findings/code/harvard-plates-four-bh-outbursts/events.csv
      label: "Window W scores and matched-control counts"
  repo: "https://github.com/Pious1020/harvard-plates-bh-outbursts"
  data_inputs: "Public Harvard DASCH DR7 cutouts, APASS standards, AAVSO VSX, and NASA Swift/BAT daily light curves."
credit:
  observed_by: "Harvard College Observatory (DASCH DR7), APASS, NASA Swift/BAT"
  measured_by: "Piousvir Singh (@Pious1020), with independent Astra AI-assisted reanalysis (Claude, Anthropic; Astra/Codex; Gemini, Google Antigravity)"
  found_by: "Piousvir Singh (@Pious1020), with AI assistance"
data:
  survey: "Harvard DASCH DR7, Swift/BAT"
  release: "DASCH DR7 (1890–1990), Swift/BAT through 20 Oct 2026"
  usage_rules: "Public archival data; compact derived CSV tables, scripts, and light-curve figure only."
known_check:
  date: "2026-12-24"
  sources:
    - "NASA ADS full text (API, 24 Dec 2026): 0 hits for QZ Vul 1925, MAXI J0637-430 1940, and GU Mus 1923 plates"
    - "Grindlay+ (2018AAS...23142306G) abstract: lists only A0620-00, V404 Cyg, V4641 Sgr (poster PDF absent from ADS)"
    - "Schaefer (2025ApJ...988...35S / arXiv:2507.13515 PDF): GU Mus cited only for orbital Pdot (1992-2013)"
    - "Skydex llms.txt (re-checked 25 Dec 2026, 2,568 lines): 0 hits; AAVSO VSX: only the BH within 30\""
    - "SIMBAD: NOT checked — CDS outage active and CfA mirror timed out on 24 Dec 2026"
  result: "No prior report found for any of the four outbursts (Grindlay 2014 lists four different systems)."
reported_to: "not yet (repo: github.com/Pious1020/harvard-plates-bh-outbursts)"
---

## Plain-language summary
Forced photometry across 25,860 archival Harvard photographic plates (1890–1990) finds four previously unreported outbursts of known black-hole binaries—**QZ Vul (1925)**, **MAXI J0637-430 (1940)**, **GU Mus (1923)**, and single-plate **MM Vel (1902)**. Correcting for blue-band extinction across nine well-covered binaries yields a bright-outburst rate of roughly **one every 39 years per system**.

## Introduction
Historical photographic archives uniquely probe multi-decade recurrence times of black-hole X-ray novae, yet catalogue-based searches miss quiescent binaries fainter than the APASS limit (~mag 17). Forced photometry at known black-hole coordinates removes that selection floor.

## Methods
Cutouts from 25,860 DASCH DR7 plates covering 34 binaries were analysed using forced PSF photometry, matched-control grids (0–1 false positives in 816–1,440 controls; 0 in 31,084–31,564 empty positions for the two cleanest), and full-century window permutation tests; known outbursts (`A0620-00` 1917, `V404 Cyg` 1938, `GRO J1655-40` 1945, `V4641 Sgr` 1901, `XTE J1118+480` 1928) were recovered blind. An independent Astra reanalysis calibrated effective blue-band exposure using local APASS standards (`QZ Vul` and `MAXI J0637-430` excluded from the denominator) and applied exact Garwood Poisson and conditional multinomial period tests alongside Swift/BAT (`128.27` eff. yr).

## Results
| System | Outburst date | Evidence | Equiv B (Astra) | Controls / Window p |
|---|---|---|---:|---|
| **QZ Vul** (`GS 2000+251`) | 8–13 Sep 1925 | 6 nights (5 blind + `mf9749` S/N 3.9) | `16.67` | `W=12.73`, `0/1300`, `p<0.002` |
| **MAXI J0637-430** | 11–14 Feb 1940 | 3 nights (S/N 10.8, 11.1, 8.4) | `16.37` | `W=12.36`, `0/1440`, `p<0.002` |
| **GU Mus** (`GRS 1124-684`) | Mar–Apr 1923 | 8 plates (best S/N 7.8) | `14.58` | `W=13.34`, `1/816`, `p<0.002` |
| **MM Vel** (`GRS 1009-45`) | 29 May 1902 | 1 plate (`b29873_0`, S/N 26.8) | `g≈13.6–13.93` | Weakest, `p=0.12` |

Inclusive rate: **8 / 308.57 eff. yr = 1 / 38.57 yr** (95%: `19.58–89.34 yr`; multi-night `6 / 270.00 = 45.00 yr`). Combined with Swift/BAT (`2` events), `rate ∝ P^β` gives **`β = +0.4897`** (`-0.0099 to +0.9644`, two-sided `p = 0.0543`); long/short ratio `R = 3.4598` (`p = 0.0983`); `√P` upper tail `0.000176` (`0.00786` plates alone).

## Discussion
**QZ Vul** measures `1.13 mag` brighter than its adopted `B = 17.80` peak (a faint-edge completeness/variance warning), **GU Mus** plates `b53572`/`b53658` also appear in DASCH's own pipeline output (same plates, different software), and **MM Vel** rests on one plate alone (`7 / 308.57 = 44.08 yr` without it). The `√P` rejection rises to `p = 0.1518` if `V404 Cyg` and `GRO J1655-40` are dropped. The `2018AAS...23142306G` poster PDF (absent from ADS), DASCH ATLAS catalog, and SIMBAD (outage 24 Dec 2026) were not checked; independently selected long-period (`P > 1 d`) systems are the decisive rate test.
