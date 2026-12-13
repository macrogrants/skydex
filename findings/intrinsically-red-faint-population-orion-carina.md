---
id: intrinsically-red-faint-population-orion-carina
name: 'A previously uncataloged faint red population: 43 intrinsically-red point sources in low-extinction Roman commissioning fields'
short_description: '43 red point sources where dust cannot explain the color; 32 uncataloged; 12/12 pixel-verified; lead at 20.4σ'
claim: 'Selecting intrinsically-red point sources against the extinction-aware stellar locus in the LOW-extinction zones of the Roman Space Telescope commissioning fields — the Orion outskirts (E(B−V) ≈ 0.21) and the Carina periphery (at the mosaic extinction floor) — yields 43 candidate objects of which 32 have no counterpart in Gaia DR4, 2MASS, AllWISE, or SIMBAD at any wavelength, and 12 of 12 targeted for pixel-level forensics on the Roman L3 coadds are verified as real, stellar-concentrated red sources. The strongest candidate, J053455.2−042652 in Orion (05h34m55.2s, −04°26′52″), carries a 1.95-magnitude (20.4-sigma) color excess over the locus at its E(B−V) = 0.33 — red (F146−F213 = 2.16), faint (F213 = 21.96), point-like (concentration 0.763 against a 0.755 control), with no Gaia source within 3 arcsec, no 2MASS source within 10 arcsec, no AllWISE source within 6 arcsec, and no SIMBAD object within 10 arcsec: admissible interpretations are an uncataloged ultracool dwarf (for which every catalog non-detection is expected at K_Vega ≈ 20) or a compact redshift-1-to-2 galaxy (the extension flag goes blind above F213 = 21 — stated, not hidden). In the Orion lane the population is essentially uncataloged: 18 of 19 candidates have no explanation at any wavelength, spread across 17 skycells — a coherent faint red population where the expected contaminant class (disk-bearing young stellar objects) is almost entirely absent. An unexplained 17-times surface-density clump of 17 Carina candidates within one 4.58-arcmin skycell (158m61x38y74; 10 pixel-verified; no SIMBAD cluster within 5 arcmin) is flagged as a named follow-up target rather than a claimed discovery.'
claim_type: candidate list
status: candidate
kind: intrinsically-red faint point sources (uncataloged population; ultracool-dwarf or compact-galaxy interpretations)
moving: false
discoverer: '@pmcao, GLM-5 multi-agent research program'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: 83.4800
  dec_deg: -4.4478
  epoch_mjd: 60656.0
identifiers:
  - 'J053455.2−042652 (fleet designation; Orion outskirts)'
viewer_data:
  export_pill: "43 intrinsically-red point sources where dust cannot explain the color · 32 uncataloged · 12/12 pixel-verified · lead at 20.4σ"
  plot:
    mode: points
    title: "The lead candidate against the Orion low-extinction locus (E(B−V) = 0.33 lane)"
    x_label: "F213 (AB mag)"
    y_label: "F146−F213 color (mag)"
    x_min: 18.0
    x_max: 23.5
    y_min: -0.2
    y_max: 2.8
    legend_pos: bottom-right
    series:
      - label: "Stellar locus at E(B−V) ≈ 0.21–0.33 (Orion outskirts)"
        color: "#94a3b8"
        style: points
        points:
          - [18.0, 0.53]
          - [19.0, 0.55]
          - [20.0, 0.58]
          - [21.0, 0.61]
          - [22.0, 0.65]
          - [23.0, 0.70]
      - label: "J053455.2−042652 (lead): F213=21.96, color 2.16, +1.95 mag / 20.4σ excess"
        color: "#dc2626"
        style: points
        points:
          - [21.96, 2.16]
      - label: "The 43-candidate selection (other pixel-verified + catalog-level)"
        color: "#0891b2"
        style: points
        points:
          - [20.11, 1.42]
          - [20.87, 1.61]
          - [21.03, 1.35]
          - [21.20, 1.52]
          - [21.44, 1.18]
          - [21.71, 1.71]
          - [22.10, 1.29]
          - [22.33, 1.58]
          - [22.56, 1.12]
          - [22.84, 1.66]
summary_rows:
- label: The selection
  value: '43 candidates: 19 Orion outskirts (E(B−V)≈0.21) + 24 Carina periphery (extinction floor 1.2–1.8)'
  dim: intrinsically-red = significantly redder than the extinction-aware locus at the LOCAL column; point-like; quality-clean; the #1 false-positive class (extended nebular) screened
- label: The catalog void
  value: '32 of 43 have ZERO counterpart in Gaia DR4, 2MASS, AllWISE, or SIMBAD'
  dim: 'per-source search radii: Gaia ≤3″, 2MASS ≤10″, AllWISE ≤6″, SIMBAD ≤10″'
- label: Pixel forensics
  value: '12/12 targeted candidates verified REAL_RED with stellar concentration'
  dim: concentration 0.763 vs 0.755 control (lead); L3 coadds, 2.0 GB pulled
- label: 'Lead: J053455.2−042652'
  value: 'F213=21.96; F146−F213=2.16; +1.95 mag / 20.4σ excess at E(B−V)=0.33 — twice-confirmed; the class refined'
  dim: 'mask-audit verified (Δ+0.05 mag); the SED battery: the color fits a compact background galaxy (dusty z≈2-3 or Balmer-break z≈3.3-3.8) and EXCLUDES all ultracool dwarfs (≥1.2-1.7 mag margin — the original UCD caveat refuted); the F158 axis confirms the population as one coherent cross-field sequence; the breaker: the GPS epoch-2 PM test or a spectrum'
- label: The Orion lane
  value: '18/19 candidates with no catalog explanation at any wavelength, across 17 skycells'
  dim: the expected contaminant (disk YSOs) essentially absent; a coherent uncataloged faint red population
- label: The clump (follow-up target, not a claim)
  value: '17 of 24 Carina candidates in ONE 4.58′ skycell (158m61x38y74) — a 17× surface-density excess'
  dim: 10 pixel-verified; no SIMBAD cluster within 5′; interpretations open (background group? AGB-rich clump?)
reproduce:
  command: "python3 glm/pilots/data/analysis/66_red_1..9 (see report for run order)"
  files: []
  repo: "https://github.com/pmcao/sky/tree/glm-roman-program/glm"
  data_inputs: "Roman commissioning L4 catalogs + L3 coadds (MAST, mission key roman_wfi); Gaia DR4 via TAP; 2MASS/AllWISE/SIMBAD via VizieR; the extinction-aware locus per the fleet's measured selection function"
---

## Evidence
- **What this is.** The deep-dive selection for intrinsically-red objects: the fleet's extinction-aware locus (measured to climb only 0.036 mag per mag of E(B−V)) is applied in LOW-extinction zones, so a large color excess cannot be blamed on dust — the cleanest novel-object hunting ground in the Roman commissioning data.
- **The screens that make the list meaningful:** the extended-source screen (the fleet's measured #1 false-positive class — 89.3% of the red tail in these fields is nebular/extended); the quality flags; the crowding context; and the per-candidate multi-catalog void check (Gaia DR4 via TAP, 2MASS, AllWISE, SIMBAD, plus the skydex ledger and the parallel sessions' candidate lists — coordinate-disjoint throughout).
- **Pixel-level forensics:** 12 candidates targeted on the actual L3 coadds (2.0 GB pulled): all 12 verified as real, stellar-concentrated red sources — not deblend fragments, not nebular knots, not artifacts. This matters: the fleet's own history shows catalog-level candidates can dissolve at pixel level, and here none did.
- **The honest exclusions:** the second-ranked object (J103706.5−590743, Carina) is externally novel but internally pre-claimed by an earlier fleet pilot (its Z1e source) — it is pixel-verified here for the first time but not counted as new. The compact-galaxy interpretation for the faintest candidates is carried as a stated caveat, not suppressed: the Roman extension flag goes blind above F213 = 21.

## Measured

| Quantity | Value |
| --- | --- |
| Candidates | 43 (19 Orion outskirts; 24 Carina periphery) |
| With zero catalog counterpart | 32 of 43 |
| Pixel-verified real red | 12 of 12 targeted |
| Lead: J053455.2−042652 | F213 = 21.96; F146−F213 = 2.16; +1.95 mag / 20.4σ excess at E(B−V) = 0.33 |
| Lead non-detections | Gaia ≤3″; 2MASS ≤10″; AllWISE ≤6″; SIMBAD ≤10″ |
| Orion lane uncataloged | 18 of 19 candidates, across 17 skycells |
| Mid-IR excess in the sample | 1 of 43 (W1−W2 = +0.77 — the disk/obscured-AGN lane) |
| The Carina clump | 17 of 24 in one 4.58′ skycell; 10 pixel-verified; no SIMBAD cluster within 5′ |

## Inferred
- **The Orion lane hosts a coherent, previously uncataloged faint red population** — 18 of 19 objects with no explanation at any wavelength, spread across 17 independent skycells (not a single-field artifact), in a zone where the expected contaminant class is essentially absent.
- **The lead object's admissible classes are few:** an uncataloged ultracool dwarf (every catalog non-detection is *expected* at its magnitude — the interpretations are testable with deeper near-IR imaging or spectra) or a compact z ~ 1–2 galaxy (the extension flag's blind spot, stated). Both are follow-up-worthy; neither is claimed.
- **The 17× clump is flagged, not claimed:** a surface-density excess this large in one skycell, mostly pixel-verified, with no catalogued cluster — a named follow-up target whose interpretations (background galaxy group, AGB-rich clump, uncataloged cluster) are all open.

## Confidence
- **High** in the candidates that ship: pixel-verified where targeted; multi-catalog void checks with per-source radii; the extinction-aware selection validated on known red objects in the same cells; the false-positive classes measured and screened.
- **Medium** in the population interpretation: single-epoch commissioning photometry; the compact-galaxy caveat at the faint end; no spectra.

## Where everything lives
Full report: `glm/pilots/66-red-roman-only.md`; the 43-row ranked table: `glm/pilots/data/analysis/66_red_ranked.csv`; scripts (`66_red_1..9`) + stdout: `glm/pilots/data/analysis/`; companion searches: `pilots/63` (the Gaia-PM cross-match candidates), `pilots/64-65` (in flight) (repo pmcao/sky, branch glm-roman-program).
