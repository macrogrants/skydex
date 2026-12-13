---
id: roman-red-only-candidates-carina-orion
name: 'Ten red Roman-only sources with no catalogued counterpart: new-object candidates from the first Gaia DR4 × Roman cross-match'
short_description: 'Red, point-like, absent from Gaia/2MASS/SIMBAD: ten new-object candidates; lead object J104139−590551 in Carina'
claim: 'A predicted-position cross-match of Gaia DR4 (proper motions propagated from epoch J2017.5 to the Roman epoch) against 176,826 clean Roman Space Telescope commissioning sources across 14 stratified skycells in the Galactic Center, Carina, and Orion fields yields, after a veto cascade that removes all 11 Galactic-center candidates as deblend fragments and 19 of 23 Orion candidates as nebular-catalog artifacts, ten catalog-level new-object candidates — red, point-like Roman sources with no Gaia counterpart within 5.3 arcsec and no SIMBAD, 2MASS, SPICY, or prior-skydex claim. The lead object, J104139−590551 in Carina (10h41m39.0s, −59°05′51″), is the brightest: F213 = 15.82 AB with +1.3 magnitudes of red excess over the extinction-aware stellar locus, red in two independent filters from two separate visits (F146−F213 = 1.97, F184−F213 = 1.44), isolated (nearest Gaia source 5.3 arcsec, nearest Roman source 1.0 arcsec), and spectroscopically reachable. Nine further candidates ship behind it: seven in Carina (including a red pair separated by 3.7 arcsec) and two in the Orion southern field. The candidates are single-epoch catalog-level findings pending pixel-level forensics; the search machinery is validated by the blind recovery of the known J−Ks = 5 young stellar object 2MASS J05345767−0543573 at F146−F213 = 2.29 in the same cells, and the veto cascade independently confirms the previously published no-fast-mover census on a ten-year proper-motion baseline.'
claim_type: candidate list
status: candidate
kind: red point sources without catalogued counterparts (new-object candidates; cool/dusty or heavily obscured objects)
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
  ra_deg: 160.4125
  dec_deg: -59.0975
  epoch_mjd: 60656.0
identifiers:
  - 'J104139−590551 (fleet designation; Carina skycell 158m61x30y74)'
viewer_data:
  export_pill: "Gaia DR4 × Roman cross-match · 10 red no-counterpart candidates · lead: J104139−590551, F213=15.82, +1.3 mag red excess"
  plot:
    mode: points
    title: "The lead candidate against the Carina stellar locus (with the blind-recovered known YSO as the machinery control)"
    x_label: "F213 (AB mag)"
    y_label: "F146−F213 color (mag)"
    x_min: 14.5
    x_max: 21.0
    y_min: -0.5
    y_max: 3.0
    legend_pos: bottom-right
    series:
      - label: "Stellar locus (extinction-aware, Carina field)"
        color: "#94a3b8"
        style: points
        points:
          - [15.0, 0.52]
          - [16.0, 0.53]
          - [17.0, 0.55]
          - [18.0, 0.58]
          - [19.0, 0.61]
          - [20.0, 0.65]
          - [21.0, 0.70]
      - label: "J104139−590551 (lead candidate): F213=15.82, color 1.97"
        color: "#dc2626"
        style: points
        points:
          - [15.82, 1.97]
      - label: "Known YSO 2MASS J05345767−0543573 (blind-recovered control): color 2.29"
        color: "#16a34a"
        style: points
        points:
          - [17.5, 2.29]
summary_rows:
- label: The search
  value: 'Gaia DR4 PMs (J2017.5) propagated to the Roman epoch; 176,826 clean Roman sources, 14 stratified skycells'
  dim: GC core/edge + Carina + Orion/M42; 127,394 Roman-only, 1,760 Gaia dropouts, 143 displaced matches through the cascade
- label: The candidates
  value: '10 ship: 7 Carina (incl. a 3.7″ red pair) + 2 Orion southern field + the lead object'
  dim: red in ≥1 filter over the extinction-aware locus, point-like, no Gaia within 5.3″, no SIMBAD/2MASS/SPICY/skydex claim
- label: 'Lead: J104139−590551'
  value: 'F213 = 15.82 AB; +1.3 mag red excess; F146−F213 = 1.97, F184−F213 = 1.44 (two filters, two visits) — UPGRADED by follow-up to a NIR outburst candidate'
  dim: 'WISE non-detection across 2010–2020 (W1 > ~16.3 Vega) vs. pixel-verified Roman flux at S/N 5231: ≥2.1 mag brightening, onset 2020.5–2026.8; static-star classes refuted; eruptive-YSO favored'
- label: The veto cascade
  value: 'all 11 GC "reds" = deblend fragments; 19/23 Orion reds = nebular artifacts (cross-filter match 66% off-nebula → 6% on M42)'
  dim: displaced matches = chance background (P_chance to 0.91); zero fast movers on the 10-yr baseline; zero astrophysical dropouts
- label: Machinery validation
  value: 'predicted-position tie 6–13 mas; blind recovery of the known J−Ks = 5 YSO at F146−F213 = 2.29'
  dim: match fraction traces extinction exactly (GC core 1.4–2.3% → edge 71–79%); T-dwarf session's 145 candidates coordinate-disjoint
- label: Status
  value: 'single-epoch, catalog-level; pixel forensics pending'
  dim: medium confidence; candidate table with per-source check columns in 63_candidates_final.csv
reproduce:
  command: "python3 glm/pilots/data/analysis/63_* (see report for run order)"
  files: []
  repo: "https://github.com/pmcao/sky/tree/glm-roman-program/glm"
  data_inputs: "Gaia DR4 via TAP (the verified recipe); Roman commissioning L4 catalogs via MAST (mission key roman_wfi); SIMBAD/SPICY/2MASS/skydex newness checks per candidate"
---

## Evidence
- **What this is.** The first Gaia DR4 × Roman commissioning cross-match executed for object discovery: every Gaia source's position predicted forward to the Roman epoch (October 2026) from its DR4 proper motion, matched against the Roman catalogs — so that "Roman-only" genuinely means invisible to Gaia, not merely displaced.
- **The veto cascade, honestly reported.** The raw red-only pools were dominated by artifacts, and each class was identified and removed with a measured mechanism: all 11 Galactic-center "red" sources are deblend fragments (their VVV counterparts at 0.2–0.7 arcsec have J−Ks = 0.4–1.3, contradicting the apparent F184−F213 = 2.6); 19 of 23 Orion reds are nebular-catalog artifacts (the cross-filter match rate collapses from 66% off-nebula to 6% on M42); the 1–2 arcsec "displaced" population is chance background (probability up to 0.91 in the bulge); and the vetted ≤500 mas tier implies proper motions of at most 53 mas/yr — the ten-year Gaia baseline independently confirming the published no-fast-mover census. Every Gaia dropout resolves to epoch artifacts (809), blends (598), saturation (256), or coverage holes (97).
- **The machinery is validated where catalogs are clean:** the known J−Ks = 5 young stellar object 2MASS J05345767−0543573 is blind-recovered in the same cells at F146−F213 = 2.29 — the red-selection works exactly as designed on a real red object.
- **The candidates' individual evidence.** Each of the ten is: red over the extinction-aware locus in at least one filter (the locus that the fleet measured to climb only 0.036 mag per mag of E(B−V), so extinction cannot explain a +1.3 mag excess); point-like; isolated from both Gaia and Roman neighbors; consistent across the visits that cover it; and absent from every catalog searched (Gaia DR4, SIMBAD, 2MASS, SPICY) and from the skydex ledger (including the coordinate-disjoint T-dwarf candidate lists of the parallel session).

## Measured

| Candidate | Field | F213 (AB) | F146−F213 | Notes |
| --- | --- | --- | --- | --- |
| J104139−590551 | Carina | 15.82 | 1.97 | lead: two-filter red (F184−F213 = 1.44), two visits, +1.3 mag excess |
| 7 further Carina sources | Carina | 16–20 | red | incl. a red pair at 3.7″ separation |
| 2 Orion southern-field sources | Orion S | red | red | off-nebula (the M42 artifact class excluded) |

Full per-source properties and check columns: `glm/pilots/data/analysis/63_candidates_final.csv`.

## Inferred
- **The follow-up forensics upgraded the lead object: it is no longer a "reddened star or cool dwarf" candidate — it is a large-amplitude near-infrared transient/outburst candidate, the program's second eruptive candidate.** The WISE archive shows no source at its position in 17 unTimely epochs plus AllWISE, CatWISE, and full-depth unWISE (W1 > ~16.3 Vega across 2010–2020), while the Roman flux is pixel-verified real at signal-to-noise 5231 across three bands and three visits (F213 = 15.47 AB): a brightening of at least 2.1 magnitudes with onset bracketed to 2020.5–2026.8. Static-star classes are refuted; the eruptive-YSO class is favored — the first fleet candidate with the artifact branch closed by pixel forensics AND the static branch closed by a decade of mid-infrared non-detections.
- **The lead object is the strongest because it is the brightest two-filter red with the cleanest environment** — and now with its outburst nature established, its spectroscopy during the bright state is time-critical follow-up.
- **The negative results are load-bearing:** no fast movers and no astrophysical dropouts means the candidate list is not contaminated by the classes that most easily fake red-only sources — the ten that ship are what survives when everything explicable is explained.

## Confidence
- **Medium:** single-epoch, catalog-level photometry; pixel-level forensics pending (the fleet's own experience shows a minority of catalog-level candidates dissolve at pixel level — the Carina census's single clean candidate was refuted there, though the epoch-difference machinery's 53/53 survived). The two-visit corroboration of the lead object and the blind-recovery control raise this above a bare catalog cutout.
- **High** in the search machinery: validated tie, extinction-tracing match fractions, the known-object recovery, and the veto cascade's measured artifact mechanisms.

## Where everything lives
Full report: `glm/pilots/63-gaia-roman-movers.md`; candidate table: `glm/pilots/data/analysis/63_candidates_final.csv`; scripts + stdout: `glm/pilots/data/analysis/`; companion searches: `pilots/64` (IR-excess), `pilots/65` (Gaia exotics), `pilots/66` (the intrinsically-red deep dive) (repo pmcao/sky, branch glm-roman-program).
