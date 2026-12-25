---
id: gaia-dr4-lyra-centaurus-aquarius-halo-structures
name: "Gaia DR4 Outer-Halo Streams (L, S, Q) & Satellite Candidates (A, plus CCATS I B/C/D)"
batch_count: 7
short_description: "2 new halo streams (L, S), Aquarius RRL filament (Q), Cepheus satellite (A) & 3 CCATS reclassifications"
claim: "Blind Gaia DR4 outer-halo search including |b| < 20° identifies two candidate streams with no prior report found — L (Lyra–Vulpecula RRL stream, 54–84 kpc, p=1.23e-14) and S (thin Centaurus stream, 14–18 kpc, p=3.73e-44) — plus probable ~94–100 kpc Aquarius RRL filament Q (PS1 4/4 RRab), unlisted Cepheus satellite candidate A (~59 kpc), and outer-halo characterizations of CCATS_2923/825/2992 (B/C/D, detected first as type='o' in arXiv:2612.39517). None has follow-up spectra yet."
claim_type: new discovery
kind: halo-streams-and-satellites
uat:
  - "Stellar streams"
  - "RR Lyrae variable stars"
  - "Milky Way stellar halo"
  - "Dwarf galaxies"
moving: false
discoverer: "Piousvir Singh (@Pious1020)"
discovered_date: "2026-12-24"
viewer: figure
images:
  figure: findings/assets/gaia-dr4-lyra-centaurus-aquarius-halo-structures/halo_overview.webp
  figure_caption: "Gaia DR4 outer-halo candidates: sky positions, Stream L distance gradient, Stream S proper motion, and Filament Q vs Aquarius IV."
  crosshair: false
  scale_label: "Gaia DR4 blind halo search incl. |b| < 20° (210 controls)"
coords:
  ra_deg: 285.305
  dec_deg: 27.063
identifiers:
  - "CCATS_2923"
  - "CCATS_825"
  - "CCATS_2992"
  - "Gaia DR4 2037085744203609088"
  - "Gaia DR4 6088416519215934336"
summary_rows:
  - label: Stream L (Lyra–Vul)
    value: "REAL · 54–84 kpc · >20°"
    dim: "Core 13 vs 0.50 (p=1.23e-14), PS1 29/29"
  - label: Stream S (Centaurus)
    value: "REAL · 14–18 kpc · 12°"
    dim: "97 vs 15.39 (p=3.73e-44), OOS 54 vs 16.4"
  - label: Filament Q (Aquarius)
    value: "PROBABLY REAL · 94–100 kpc"
    dim: "10 tight RRL, PS1 4/4 RRab (p=2.0e-6)"
  - label: Satellite A (Cepheus)
    value: "PROBABLY REAL · ~59 kpc"
    dim: "Unlisted; TS=49.1, OOS p=0.002"
  - label: B / C / D (CCATS I)
    value: "B, C REAL · D PROBABLY"
    dim: "CCATS_2923 (47), _825 (95), _2992 (65–69 kpc)"
  - label: Controls
    value: "0 / 210 controls p < 1e-3"
    dim: "Virgo IV recovered blind (TS=24.3)"
reproduce:
  command: "python3 findings/code/gaia-dr4-lyra-centaurus-aquarius-halo-structures/reproduce.py"
  files:
    - path: findings/code/gaia-dr4-lyra-centaurus-aquarius-halo-structures/reproduce.py
      label: "Pure-stdlib verification of member counts, distances, and metallicities"
    - path: findings/code/gaia-dr4-lyra-centaurus-aquarius-halo-structures/L_rrl_members.csv
      label: "Stream L core RR Lyrae (n=19)"
    - path: findings/code/gaia-dr4-lyra-centaurus-aquarius-halo-structures/L_orbit36_members.csv
      label: "Stream L >20° orbit RR Lyrae sample (n=36)"
    - path: findings/code/gaia-dr4-lyra-centaurus-aquarius-halo-structures/L_3giants_dr4.csv
      label: "Stream L 3 DR4 RV giants (test withdrawn pending spectra)"
    - path: findings/code/gaia-dr4-lyra-centaurus-aquarius-halo-structures/Q_rrl_members.csv
      label: "Filament Q tight RR Lyrae (n=10)"
    - path: findings/code/gaia-dr4-lyra-centaurus-aquarius-halo-structures/Q_box_rrl.csv
      label: "Filament Q wider box RR Lyrae (n=18)"
    - path: findings/code/gaia-dr4-lyra-centaurus-aquarius-halo-structures/S_targets.csv
      label: "Stream S Centaurus target list (n=99)"
    - path: findings/code/gaia-dr4-lyra-centaurus-aquarius-halo-structures/A_targets.csv
      label: "Satellite A (Cepheus) target list (n=21)"
    - path: findings/code/gaia-dr4-lyra-centaurus-aquarius-halo-structures/B_targets.csv
      label: "B / CCATS_2923 target list (n=17)"
    - path: findings/code/gaia-dr4-lyra-centaurus-aquarius-halo-structures/C_targets.csv
      label: "C / CCATS_825 target list (n=28)"
    - path: findings/code/gaia-dr4-lyra-centaurus-aquarius-halo-structures/D_rrl_members.csv
      label: "D / CCATS_2992 matching Gaia DR4 RR Lyrae (n=3)"
  repo: "https://github.com/Pious1020/gaia-dr4-halo-structures"
  data_inputs: "Public ESA Gaia DR4 (async FITS TAP), Pan-STARRS1 II/349/ps1 & Sesar+2017 J/AJ/153/204, SkyMapper DR4, AllWISE."
credit:
  observed_by: "ESA Gaia (DR4), Pan-STARRS1, SkyMapper DR4, NASA AllWISE"
  measured_by: "Piousvir Singh (@Pious1020), with two independent AI-assisted audit pipelines (Claude, Anthropic; Gemini, Google Antigravity)"
  found_by: "L, S, Q, A: Piousvir Singh (@Pious1020) with AI assistance. B/C/D (CCATS_2923/825/2992): initial detection by Hunt et al. (CCATS I, arXiv:2612.39517, 23 Dec 2026); outer-halo characterization here."
data:
  survey: "ESA Gaia DR4, Pan-STARRS1, SkyMapper DR4, AllWISE"
  release: "Gaia DR4 (async FITS TAP), PS1 DR2 / Sesar+17"
  usage_rules: "Public archival data; compact derived member/target CSVs, scripts, and overview figure only."
known_check:
  date: "2026-12-24"
  sources:
    - "NASA ADS full text (API, 24 Dec 2026): 0 hits on L/S/Q/A/B/C/D IDs and CCATS_2923/825/2992"
    - "Skydex llms.txt (re-checked 25 Dec 2026, 2,568 lines) & rubin.community (24 Dec 2026): 0 hits"
    - "Dec 2026 astro-ph.GA (801 titles), LVDB, galstreams 1.2.1, CCATS I (arXiv:2612.39517), VizieR CfA 10' cones"
    - "SIMBAD: NOT checked — CDS outage active and CfA mirror timed out on 24 Dec 2026"
  result: "No prior report found for L, S, Q, A, or for B/C/D as outer-halo satellites. B/C/D appear first as preliminary type='o' candidates in arXiv:2612.39517; Q sits at the western edge of the Pisces Plume (arXiv:1904.07909)."
reported_to: "not yet (repo: github.com/Pious1020/gaia-dr4-halo-structures)"
---

## Plain-language summary
Searching ESA's Gaia DR4 catalog down to low Galactic latitudes (`|b| < 20°`) uncovers two strong outer-halo stellar stream candidates (**L** and **S**), a distant RR Lyrae filament (**Q**), an unlisted faint satellite candidate (**A**), and outer-halo characterizations of three objects just flagged as preliminary cluster candidates in CCATS I (**B**, **C**, **D**). None has follow-up spectra yet, so all remain candidates pending radial velocities.

## Introduction
Several recent Gaia DR4 halo sweeps mask out `|b| < 20°`, leaving distant low-latitude streams and ultra-faint satellites poorly explored. Extending a blind RR Lyrae and matched-filter search into the Galactic margin reveals seven coherent structures between `~14` and `~100 kpc`.

## Methods
Queries used Gaia DR4 `/tap/async` FITS tables (avoiding the silent 8,193-row `/tap/sync` CSV cap) with pre-registered dust, CMD, and proper-motion cuts, cross-checked independently in two audit runs (`killA`, `killB`) against Pan-STARRS1 (`II/349/ps1`, Sesar+17) and SkyMapper DR4. Virgo IV served as a positive control (`TS = 24.3`), and 210 matched-`|b|` apertures yielded `0/210` false alarms below `p = 1e-3` (`min p = 3.11e-3`).

## Results
All seven candidate tables and `reproduce.py` checks are attached in `findings/code/gaia-dr4-lyra-centaurus-aquarius-halo-structures/`.

| ID | Type | Distance | Key evidence | Verdict | Prior listing |
|---|---|---:|---|---|---|
| **L** | RRL stream (Lyra–Vul) | 54–84 kpc | 19 core / 36 orbit RRL; core `13 vs 0.50` (`p=1.23e-14`), `[Fe/H]≈-2.04`, PS1 `29/29` | REAL | None found |
| **S** | Cold stream (Centaurus) | ~14–18 kpc | `97 vs 15.39` (`p=3.73e-44`), OOS `54 vs 16.4`, 9–11 BHB | REAL | None found |
| **Q** | RRL filament (Aquarius) | ~94–100 kpc | 10 tight RRL (7 core + 2 flank in summary), PS1 `4/4` RRab (`p=2.0e-6`) | PROBABLY | W edge of Pisces Plume |
| **A** | Satellite (Cepheus) | ~59 kpc | `TS=49.1`, `12 vs 0.52`, `r_h=3.7'–5.3'`, OOS `p=0.002` | PROBABLY | None found |
| **B** | Satellite (Vela) | ~47 kpc | `TS=82.1`, `16 vs 0.58`, `E(B-V)=0.76` | REAL | `CCATS_2923` (`2612.39517`) |
| **C** | Dwarf cand. (Vulpecula) | ~90–95 kpc | `TS=64.8`, `12 vs 0.68`, 3 DR4 RRL | REAL | `CCATS_825` (`2612.39517`) |
| **D** | Satellite (Vela) | ~62–69 kpc | `TS=41.7`, `17 vs 2.55`, 3 DR4 RRL within `11.7'` | PROBABLY | `CCATS_2992` (`2612.39517`) |

## Discussion
**L's 3-giant RV match is withdrawn** pending spectroscopy because `Huson+2025` gives `[Fe/H] ≈ -1.2` (`log g = 1.8–2.8`), inconsistent with L's `[Fe/H] ≈ -2.04` RRL population. **B, C, and D were detected first** as `type='o'` candidates in CCATS I (`arXiv:2612.39517`, Hunt et al.); C and D are the only two of 4,156 new CCATS rows with ≥2 matching RR Lyrae. No confirming radial velocities exist for S (two bright stars disagree: `+53` vs `-11 km/s`), Q, A, B, C, or D, and **SIMBAD** was down on 24 Dec 2026; multi-object spectroscopy (Keck/DEIMOS, AAT/2dF, VLT/FLAMES) and deep `g, r` imaging are the decisive tests.
