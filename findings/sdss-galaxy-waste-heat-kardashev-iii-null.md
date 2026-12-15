---
id: sdss-galaxy-waste-heat-kardashev-iii-null
name: No galaxy-scale waste heat in 438,000 SDSS galaxies
batch_count: null
short_description: No SDSS galaxy at z < 0.15 hides 75% of its power as 300 K waste heat; 8 twin-test outliers all natural
claim: 'Among 438,265 SDSS DR17 spectroscopic galaxies at 0.01 < z < 0.15 that have clean AllWISE and SDSS photometry,
  none could be re-radiating 75 % or more of its power as 300 K waste heat, even if every W3/W4 photon is counted as
  waste heat. 40 could be re-radiating 50-75 %, and the 10 highest are AGN or starbursts. A second test compares each
  galaxy with its 50 nearest look-alikes ("twins") in stellar mass, star formation rate, redshift, colour and bulge
  fraction, and in velocity dispersion and size. It finds 8 clean, non-AGN galaxies with a W3 excess above 3 sigma
  that are also too faint in the optical for their dynamics. All 8 have natural explanations: 4 are blends, 1 is an
  edge-on dusty disk, 1 is a known IRAS starburst, and in 2 the extra infrared is only 6-15 % of the missing starlight.'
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
  - label: galaxies (clean WISE + SDSS photometry)
    value: "438,265 of 568,757"
    dim: "0.01 < z < 0.15, SDSS DR17 + MPA-JHU + AllWISE"
  - label: could hide ≥ 75 % / 50-75 % of their power at 300 K
    value: "0 / 40"
    dim: "all W3/W4 treated as waste heat; top 10 are AGN or starbursts"
  - label: median galaxy, worst case 150-600 K
    value: "f_max = 9 %"
    dim: "99 % of galaxies: f_max < 42 %"
  - label: excess over twins + optical deficit / surviving vetting
    value: "8 / 0"

viewer_data:
  export_pill: "No galaxy-scale waste heat in 438k SDSS galaxies"
  plot:
    mode: scatter
    title: "Galaxies by the most power their W3/W4 light could hide as waste heat (worst case 150-600 K; all matched galaxies, before the shredding cut)"
    x_label: "Upper edge of f_max bin"
    y_label: "Galaxies"
    y_log: true
    series:
      - label: "All AllWISE-matched galaxies (557,369)"
        points: [[0.001, 494], [0.003, 1257], [0.01, 14387], [0.03, 40279], [0.1, 246105], [0.25, 201594], [0.5, 49480], [0.75, 2810], [0.85, 266], [1.0, 697]]

reproduce:
  command: "Dispatch the galaxy-heat workflow (python -m pipeline.track_g.run, then python -m pipeline.track_g.followup)"
  files:
    - path: findings/code/sdss-galaxy-waste-heat-kardashev-iii-null/summary.json
      label: Pipeline summary (counts, limits, histogram)
    - path: findings/code/sdss-galaxy-waste-heat-kardashev-iii-null/vetting.json
      label: Vetting of the 8 candidates
  repo: "https://github.com/troymessinger/technosignature-search/tree/c25970aa95c5317cc7885a195630a4e3c91ab13d"
  data_inputs: "SDSS DR17 SkyServer SQL (SpecObj, PhotoObj, MPA-JHU galSpecExtra and galSpecLine) in 72 slices of 5 deg RA; AllWISE (IRSA TAP upload cross-match, 3 arcsec). Follow-up: Legacy Survey DR10 Tractor forced unWISE photometry (NOIRLab Data Lab), AllWISE, Milliquas, Assef+2018 AGN, NVSS, FIRST, SIMBAD, NED, SPHEREx. Method: docs/track_g.md; results: results/track_g/."

credit:
  observed_by: "SDSS, WISE (NASA/JPL/IPAC), DESI Legacy Imaging Surveys DR10, SPHEREx (NASA/IPAC)"
  measured_by: "technosignature-search pipeline (pipeline/track_g/), run in GitHub Actions by AI agents (Claude) for @troymessinger"
  found_by: "Troy (@troymessinger), technosignature-search Track G"

data:
  survey: "SDSS DR17, MPA-JHU, AllWISE, Legacy Survey DR10, SPHEREx"
  release: "SDSS DR17; AllWISE (allwise_p3as_psd); Legacy Survey DR10"
  usage_rules: "Public archive data."

known_check:
  date: "2026-12-15"
  sources:
    - "G-HAT: Wright et al. 2014; Griffith et al. 2015 (ApJS 217, 25): ~1e5 WISE galaxies, none above ~85 % reprocessed, ~50 above 50 %, all natural"
    - "Garrett 2015 (A&A 581, L5): far-infrared/radio correlation test of the G-HAT sample"
    - "Skydex: spherex-ghat-k3-galaxies (SPHEREx 3.3 um follow-up of the 93 G-HAT grade A+B candidates, all natural); no entry covers SDSS spectroscopic galaxies"
  result: "Same idea as G-HAT. New here: a hard per-galaxy bound on 4.4e5 spectroscopic galaxies, an empirical twin model of natural mid-IR emission, an optical deficit from stellar dynamics, an energy-balance test, and deblended Legacy Survey unWISE photometry against beam blends."

reported_to: "not yet"
---

## Evidence
- **Sample:** SDSS DR17 class GALAXY, zWarning = 0, 0.01 < z < 0.15, with MPA-JHU mass, SFR and BPT class; one spectrum per photometric object; nearest AllWISE source within 3 arcsec (98 % matched). Limit sample: clean WISE (cc_flags 0000, nb = 1), SDSS r < 18, r − W1 within 4 MAD of the median at its redshift (removes "shredded" galaxies, where the spectrum sits on a piece of a big galaxy with a far-too-faint r magnitude). AllWISE elliptical-aperture magnitudes are used for galaxies in the 2MASS extended source catalogue.
- **Hard limit:** for T = 150, 200, 300, 450, 600 K, the most blackbody power that both W3 and W4 allow, divided by that power plus the starlight (L_star ≈ 2.5 νLν(r)). Non-detections use the AllWISE upper-limit magnitudes.
- **Twin test:** the median W3 and W4 of each galaxy's 50 nearest neighbours in (log M*, log SFR, z, (g−r)₀, fracDeV) is its expected infrared, and their scatter its error; its expected r luminosity comes from neighbours in (log σ, log R50 in kpc, z, fracDeV). Candidates: not AGN by BPT (classes 3-5) or W1 − W2 > 0.5, W3 S/N ≥ 5, W3 excess > 3σ with W4 not below its twins, optical deficit > 2σ (σ 70-420 km/s).
- **Vetting** (results/track_g/vetting.json): Legacy Survey DR10 forced unWISE W3 for the galaxy alone shows 4 of the 8 are blends (own W3 S/N below 2); 2MFGC 09294 is an edge-on flat galaxy; MCG-01-54-001 is IRAS 21058-0601; the other 2 have extra infrared equal to only 6 % and 15 % of the missing starlight. The 10 highest-f_max galaxies are Seyferts, LINERs, IRAS galaxies or radio sources with W1 − W2 > 0.7.
- **Injection test:** an offline test injects 60 % starlight capture into a synthetic population; it is recovered, flagged and energy-balanced, while an AGN with the same excess and a shredded galaxy are not.

## Measured
- Galaxies 568,757; AllWISE-matched 557,369; limit sample 438,265; W3 S/N ≥ 5 ~303,000 (all matched).
- Limit sample: f_max at 300 K above 50 % for 40, above 75 % for 0; worst case over 150-600 K: median 0.091, 99th percentile 0.42.
- Twin test: 623 clean, non-AGN W3 excesses; 8 with optical deficit; 1 energy-balanced; 0 survive vetting.

## Inferred
- No galaxy in this sample has a civilisation re-radiating three quarters or more of its starlight as ~300 K waste heat. That is tighter than G-HAT's 85 % for a 4x larger, spectroscopic sample. Partial capture (tens of per cent) is not excluded for dusty star-forming galaxies, where natural dust can hide it. But no galaxy shows the paired signature (extra infrared plus missing starlight at fixed dynamics) that capture would leave.

## Confidence
The counts and the hard limits are computed. They scale with the bolometric factor (±50 %), so "75 %" could be 65-80 %. The twin test is only as good as SDSS fibre velocity dispersions (mostly bulge-dominated galaxies) and MPA-JHU SFRs for weak-line galaxies (±0.5 dex). There is no injection through the real archive data, only into a synthetic population.

## Left out
- Galaxies without SDSS spectra, z > 0.15, and very extended nearby galaxies where AllWISE photometry is unreliable.
- Waste heat colder than ~150 K (W4 misses most of it; no AKARI/IRAS/Herschel here).
- Disk galaxies get no optical-deficit test (no reliable dispersion).

## Open questions
- Repeat with DESI DR1 spectra (millions of galaxies, z < 0.4) and unWISE/Legacy W3/W4 for every galaxy, not only the candidates.
- Use rotation-curve (Tully-Fisher) dynamics so disk galaxies get the optical-deficit test.
- Radio deficit: waste heat makes no synchrotron, so an IR excess without the radio that star formation produces (Garrett 2015) would be a third, independent test.

## Reproduce
Code: github.com/troymessinger/technosignature-search at commit c25970a (pipeline/track_g/, workflow galaxy-heat.yml; PR #30). The run of 2026-12-15 queries the archives live from GitHub Actions in about 2 hours, including follow-up.

## Corrections
None yet.
