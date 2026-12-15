---
id: wise-swarm-excess-limits-206k-nearby-stars
name: AllWISE waste-heat limits on partial Dyson swarms around 206,000 stars within 300 pc
batch_count: null
short_description: Mid-infrared excess search of 206,420 nearby Gaia stars; at most ~1 in 460 hosts a swarm covering 10 % of the star
claim: 'A search of 206,420 Gaia DR3 stars within 300 pc (144 of 768 sky units, about 7,700 deg², mostly the northern sky)
  for AllWISE W3/W4 excess matching warm (300-380 K) radiators around the star finds 1,079 stars with a >= 5 sigma excess.
  Automated checks for blends, crowding, galaxies in the beam and known objects explain 708; the other 371 are not detections
  but are counted as possible hosts. Calibrating vetting losses with 858 random control stars put through the same checks
  gives 95 % upper limits on the fraction of these stars hosting a swarm of covering fraction f of about 2.2e-3 for f >= 0.1,
  3.5e-3 for f >= 0.03 and 4.6e-3 for f >= 0.01.'
claim_type: null-result
kind: technosignature-null-result
moving: false

discoverer: "Troy (@troymessinger), technosignature-search project"
github: [troymessinger]
discovered_date: "2026-12-15"

viewer: data-plot

images:
  cutout: null
  cutout_label: null
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null

identifiers: []

summary_rows:
  - label: stars searched
    value: "206,420 within 300 pc"
    dim: "144 / 768 HEALPix level-3 units, ~7,700 deg²"
  - label: ">= 5 sigma W3/W4 excess / explained by vetting / left"
    value: "1,079 / 708 / 371"
    dim: "the 371 are counted as possible hosts"
  - label: control stars passing vetting
    value: "422 / 858 (49 %)"
    dim: "95 % lower bound 46 % used"
  - label: 95 % limit, f >= 0.1, T_rad 300-380 K
    value: "p < 2.2e-3"
    dim: "k = 173 possible hosts"
  - label: 95 % limit, f >= 0.01
    value: "p < 4.6e-3"
    dim: "k = 301 possible hosts"

viewer_data:
  export_pill: "No detection; 371 unexplained excesses counted as possible hosts"
  plot:
    mode: scatter
    title: "95 % upper limit on the fraction of stars within 300 pc hosting a swarm of covering fraction >= f"
    x_label: "Covering fraction f"
    y_label: "Upper limit on hosting fraction"
    x_log: true
    y_log: true
    series:
      - label: "T_rad = 300 K"
        points: [[0.001, 0.0132], [0.003, 0.0076], [0.01, 0.0046], [0.03, 0.0035], [0.1, 0.0022]]
      - label: "T_rad = 380 K"
        points: [[0.001, 0.0140], [0.003, 0.0076], [0.01, 0.0047], [0.03, 0.0035], [0.1, 0.0022]]

reproduce:
  command: "Dispatch the vet workflow with bulk_chunks=12 (python -m pipeline.track_a.autovet), then python -m pipeline.aggregate"
  files:
    - path: findings/code/wise-swarm-excess-limits-206k-nearby-stars/summary.json
      label: Pipeline summary (limits_vetted block has every number in this entry)
  repo: "https://github.com/troymessinger/technosignature-search/tree/c31a74f2b04500d5d9efe86d757b4e952c14a8e1"
  data_inputs: "Gaia DR3 gaia_source with the archive's AllWISE and 2MASS best-neighbour cross-matches (one TAP query per unit); vetting against IRSA (gaia_dr3_source, allwise_p3as_psd, catwise_2020, fp_xsc), ESA Gaia DR3 galaxy/quasar/variability classes, MAST Pan-STARRS1 DR2 and HEASARC Milliquas."

credit:
  observed_by: "WISE (NASA/JPL/IPAC), Gaia (ESA/DPAC), 2MASS, Pan-STARRS1"
  measured_by: "technosignature-search pipeline (pipeline/track_a/), run in GitHub Actions by AI agents (Claude) for @troymessinger"
  found_by: "Troy (@troymessinger), technosignature-search Track A"

data:
  survey: "Gaia DR3, AllWISE, CatWISE2020, 2MASS, Pan-STARRS1 DR2, Milliquas"
  release: "Gaia DR3; AllWISE (allwise_p3as_psd); CatWISE2020; 2MASS PSC/XSC; PS1 DR2 MeanObjectView"
  usage_rules: "Public archive data."

known_check:
  date: "2026-12-15"
  sources:
    - "Skydex findings: hz-hosts-300k-hephaistos-f, spherex-hephaistos, roman-wise-infrared-excess-dimming-null"
    - "Literature known to us: Project Hephaistos (Suazo et al. 2022, 2024), Gaia+2MASS+WISE search of ~5 million stars, 7 M-dwarf candidates later attributed to background galaxies"
  result: "Same kind of search as Hephaistos on a smaller, nearer sample. What is new is that the limit treats every unexplained excess as a possible host and calibrates the losses from vetting with control stars, so it stays valid without a person checking every candidate. Quick check, not a full literature review."

reported_to: "not yet"
---

## Evidence
- **Sample:** Gaia DR3 stars with parallax > 3.33 mas (within 300 pc), parallax/error > 10, RUWE < 1.4, matched to AllWISE and 2MASS with the Gaia archive's best-neighbour tables. Clean W3/W4 artefact flags, point sources, W3 ph_qual A or B, S/N > 5 in W3 or W4: 206,420 stars in 144 units (HEALPix level-3 pixels by Gaia source_id). The sky covered is mostly north of the equator (dec 0° to +90°); 14 % of the stars are at |b| < 10°.
- **Excess:** the photosphere is predicted from the star's colour and Ks with a running median over the unit's own stars. A swarm model (covering fraction f, radiator temperature 300-380 K, efficiency 0.25) and a dust blackbody are both fitted to the excess. Candidates are stars with chi >= 5 in W3 or W4.
- **Injection-recovery:** swarm excesses are injected into 10 % of each unit's stars at f = 0.001-0.1 and T_arr = 250 K, then the whole photosphere and selection step is re-run. Recovery is about 30 % at f = 0.001 and about 95 % at f = 0.1.
- **Automated vetting,** the same for every candidate and control star. A star is rejected if any of these applies:
  - 3 or more other Gaia sources within 12″ (the W4 beam).
  - Any Gaia source within 6.5″ (the W3 beam).
  - Another AllWISE source within 12″, or nb > 1.
  - A galaxy in the beam: an extended Pan-STARRS1 source (iPSF − iKron > 0.05, i < 21.5), a 2MASS extended source, or a Gaia DR3 galaxy or quasar label within 12″.
  - A known object: Gaia DR3 YSO class, or a Milliquas match within 6″.
  - W1 − W2 ≥ 0.8.
  - W3 or W4 profile-fit χ²ᵣ > 3.
  - A CatWISE2020 source that is off the star or more stationary than it.
- **Controls:** 6 random clean stars per unit (858 in all), drawn with the unit's own query and cuts using Gaia random_index, and put through the same rules. 49 % pass.
- **Agreement with earlier reviews by people:**
  - 41 candidates had already been looked at by people. All 6 that a person rejected are also rejected by the automated rules.
  - Of the 35 that people marked "needs follow-up", the rules reject 26 and pass 9.
  - One of the rejected ones, Gaia DR3 589125481283408000, was separately shown to be blended with a Legacy Survey DR10 extended source 4″ away that carries about 94 % of the W3 flux.

## Measured
- Candidates: 1,079. Rejected automatically: 708. Reasons, where one star can have several: galaxy in beam 652, Gaia neighbour 374, AllWISE neighbour 369, crowded 128, known object 76, AGN colour 10, IR position 10. Not rejected: 371, none of which is a confirmed signal.
- Controls: 858 checked, 422 pass (49.2 %; Wilson 95 % lower bound 46.4 %).
- Stars that would have been flagged before vetting, sum of n·R: about 62,000 at f = 0.001 and 200,000 at f = 0.1. After vetting losses, N_eff is 28,000 and 91,000.

## Inferred
- **Limit:** p95 = μ95(k) / Σᵤ nᵤ Rᵤ(f) Pᵤ, where:
  - μ95(k) is the classical Poisson upper limit for k events.
  - k counts the unrejected candidates whose fitted f is at least f/3.
  - nᵤ is the number of clean stars in unit u.
  - Rᵤ is that unit's injection recovery at f.
  - Pᵤ is that unit's control pass fraction, scaled to the pooled 95 % lower bound.
- **Results:**

| f ≥ | 0.001 | 0.003 | 0.01 | 0.03 | 0.1 |
|---|---|---|---|---|---|
| k | 343 | 327 | 301 | 267 | 173 |
| p95, 300 K | 1.3e-2 | 7.6e-3 | 4.6e-3 | 3.5e-3 | 2.2e-3 |
| p95, 380 K | 1.4e-2 | 7.6e-3 | 4.7e-3 | 3.5e-3 | 2.2e-3 |

- Rejecting more strictly can only weaken these limits, never make them too strong, because the control stars carry the same losses. The limits are dominated by the 371 unexplained excesses. Most of those are probably faint background galaxies or other natural sources that Pan-STARRS can't resolve.

## Confidence
The counts and the limit arithmetic are computed and covered by tests (tests/test_autovet.py). The limits assume three things:
- A real host would fail the vetting rules as often as a random star does.
- Recovery at T_arr = 250 K is representative.
- Hosts are spread across units in proportion to the clean-star counts.

None of the 371 remaining candidates has been checked with SPHEREx, the literature or NEOWISE light curves.

## Left out
- 624 of the 768 sky units, including most of the southern sky, are not processed yet.
- The Legacy Survey DR10 deblended photometry was not used, because its catalogue services were unreachable from GitHub Actions on 2026-12-15. SIMBAD was also unreachable and is not a rule. South of dec −30 there is no optical catalogue check, though only 1 candidate falls there.
- Swarms colder than ~300 K and radiators outside the 300-380 K grid are not covered.

## Open questions
- A deblended W3/W4 test with Legacy DR10 forced photometry, plus a per-band WISE centroid shift, should explain many of the 371 and tighten the limits by up to ~2x.
- SPHEREx spectra of the swarm-preferring survivors: PAH and silicate features point to natural dust.
- The remaining 624 units.

## Reproduce
Code: github.com/troymessinger/technosignature-search at commit c31a74f.
- Units: `python -m pipeline.run_unit A-xxxx` (workflow run-units or run-batch).
- Vetting: `python -m pipeline.track_a.autovet` (workflow vet with input bulk_chunks).
- Limits: `python -m pipeline.aggregate`. The numbers are in results/summary.json under limits_vetted.
- Per-target evidence and reasons are in results/vetting_auto/bulk_checks.jsonl, and the control stars are in results/vetting_auto/controls.csv.

## Corrections
None yet.
