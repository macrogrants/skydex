---
id: roman-m13-gaia-dr4-spectroscopic-search
name: "Gaia DR4 spectroscopic (galaxy/QSO redshift) search in the M13 cone"
short_description: "DR4 qsoc/ugc spec entries in M13 cone vs Roman 1055: counts, controls, claimed cross-ids"
claim: 'Catalogue cross-identification only; no new redshift is measured here. Gaia DR4 spectroscopic entries in the M13 cone (r<=0.75deg at 250.4218,+36.4599; Roman program 1055 footprint) were matched at 1 arcsec to Roman date-1 sources. Tables used with per-table provenance: qso_candidates=cache_m13apclass_20261213; galaxy_candidates=cache_m13apclass_20261213; ap_class=cache_m13apclass_20261213; gum_qso=NOT_CHECKED (live canary FAIL / ESA outage; waiter reruns); gum_galaxy=NOT_CHECKED (live canary FAIL / ESA outage; waiter reruns); grav_lens_redshift=NOT_CHECKED (live canary FAIL / ESA outage; waiter reruns). Live ESA TAP canary at run time: FAIL (ESA outage or endpoint failure; live tables NOT CHECKED, cached tables only under RULES provenance); cached qso/galaxy/ap_class cone tables from muse_m13apclass (canaries passed there 2026-12-13) are reused read-only while live TAP is down, and gum/grav_lens tables are NOT CHECKED if the canary failed. Cone catalogue: 3185 entries (GALAXY 1975; QSO 1179; BOTH/AMBIG 31); Roman counterpart <=1arcsec: 2427 (1-2arcsec ring: 24). Frozen spectroscopic-novelty criterion (finite redshift_qsoc with qsoc_prob>=0.5, quasar prob>=0.5, Roman F146 15-25 counterpart <=1arcsec, no Skydex <=5arcsec, no <2arcsec overlap with prior M13 lists): pre-Skydex/pre-dedupe 68 real vs 43 (+60arcsec RA) and 45 (+60arcsec Dec shifted controls); claimed non-overlap 15; pixel-pass 0 of 5 attempted (cap 5 brightest). Galaxies with finite ugc redshift and a Roman counterpart are catalogue cross-ids only, not claimed novel. SIMBAD status: checked via Harvard TAP (sibling query form, canary PASS on on-disk field row SDSS J164227.89+362045.3) 2026-12-14: 0/15 claimed rows with a <2arcsec hit; NED status: NOT_CHECKED (status 502 <!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML 2.0//EN">\n<html><head>\n<title>502 Proxy). Frozen rules in the attached RULES.md were written 2026-12-14 before any M13 spec count by this agent (prior DSC-agent aggregates disclosed there).'
claim_type: measurement
status: candidate
kind: gaia-dr4-spec-m13
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: "Nancy Grace Roman Space Telescope WFI program 1055 (M13); ESA Gaia DR4 TAP (gaiadr4.*) and read-only cached cone tables from muse_m13apclass"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman commissioning program 1055 + Gaia DR4
  release: First public Roman commissioning release; Gaia DR4 (2026-12)
images:
  cutouts: []
  figure: findings/assets/roman-m13-gaia-dr4-spectroscopic-search/fig_sky_funnel.png
  figure_caption: "Left: DR4 spectroscopic cone catalogue (r<=0.75deg) by frozen class, gold stars = claimed non-overlap novelty entries. Right: frozen novelty funnel, real vs +60arcsec shifted controls, through pixel pass."
reproduce:
  command: "bash findings/code/roman-m13-gaia-dr4-spectroscopic-search/run_all.sh (run from the project root on kurn; steps load-gated wait>=40 never>=48, 1 worker, nice/ionice, single-threaded)"
  files:
    - path: findings/code/roman-m13-gaia-dr4-spectroscopic-search/run_all.sh
      label: "Gated pipeline in order (00 audit, 01 canary, 02 build/match, 03 novelty/known, 04 pixel, 05 planted, 06 entry)"
    - path: findings/code/roman-m13-gaia-dr4-spectroscopic-search/tables.txt
      label: "Run summaries, canary, planted test, claimed table, pixel table, galaxy cross-ids"
    - path: findings/code/roman-m13-gaia-dr4-spectroscopic-search/RULES.md
      label: "Frozen rules (2026-12-14, before any M13 spec count by this agent)"
    - path: findings/code/roman-m13-gaia-dr4-spectroscopic-search/00_audit.py
      label: "Disk dedup audit (own folders, prior gaia4spec/m13xp/m13/m13apclass, cache provenance)"
    - path: findings/code/roman-m13-gaia-dr4-spectroscopic-search/01_canary.py
      label: "Own live ESA TAP canaries C1-C4; outage recorded as NOT CHECKED for live tables"
    - path: findings/code/roman-m13-gaia-dr4-spectroscopic-search/02_build.py
      label: "Cone catalogue from cached/live spec tables, gaia4spec verdicts, Roman matching, shifted controls"
    - path: findings/code/roman-m13-gaia-dr4-spectroscopic-search/03_novelty_known.py
      label: "Skydex 5arcsec screen, on-disk known-list dedupe <2arcsec, NED canary-gated cone attempt"
    - path: findings/code/roman-m13-gaia-dr4-spectroscopic-search/03b_simbad.py
      label: "SIMBAD Harvard TAP cones for claimed rows (sibling query form, field-row canary; Amendment A3)"
    - path: findings/code/roman-m13-gaia-dr4-spectroscopic-search/04_pixel.py
      label: "L2 pixel check of up to 5 brightest claimed entries (sibling calcut, read-only import)"
    - path: findings/code/roman-m13-gaia-dr4-spectroscopic-search/05_planted.py
      label: "Synthetic planted verdict/novelty cases through classify_lib"
    - path: findings/code/roman-m13-gaia-dr4-spectroscopic-search/06_figs_entry.py
      label: "This entry, figure and tables bundle builder"
    - path: findings/code/roman-m13-gaia-dr4-spectroscopic-search/classify_lib.py
      label: "Frozen gaia4spec verdict order and novelty criteria (1)(2)"
    - path: findings/code/roman-m13-gaia-dr4-spectroscopic-search/taplib.py
      label: "Sequential ESA TAP client rejecting HTML outage pages, generic UA, backoff"
  data_inputs: "Read-only: startable date1 parent (work/m13), cached DR4 cone tables (work/muse_m13apclass/raw, canaries there 2026-12-13), known lists (work/m13/ext), prior headline/finalist tables, Skydex index via match.py, L2 cal stamps via public bucket"
viewer: figure
---

## What this is

A Gaia DR4 spectroscopic-classification search in the M13 cone only (r<=0.75 deg at
250.4218,+36.4599; Roman program 1055 footprint), adapted from muse_gaia4spec
(deep fields) as frozen in the attached RULES.md on 2026-12-14 before any M13
specification match count by this agent. No new redshift is measured: every
redshift quoted is a DR4 catalogue value (redshift_qsoc for QSO entries,
redshift_ugc for galaxy entries) with table provenance in tables.txt.

Distinctness on disk (audit_log.txt in tables.txt): muse_gaia4spec covers
1049/1062/1084 only; muse_gaiadr4m13xp is AP-XP stellar parameters;
muse_gaiadr4m13 is PM membership/variables; muse_m13apclass is DSC
probability tiers (its 11 headline associations are deduped here at <2 arcsec,
never re-claimed). This search is the finite-redshift spectroscopic slice.

## Tables, outage handling, and controls

{"qso_candidates": "cache_m13apclass_20261213", "galaxy_candidates": "cache_m13apclass_20261213", "ap_class": "cache_m13apclass_20261213", "gum_qso": "NOT_CHECKED (live canary FAIL / ESA outage; waiter reruns)", "gum_galaxy": "NOT_CHECKED (live canary FAIL / ESA outage; waiter reruns)", "grav_lens_redshift": "NOT_CHECKED (live canary FAIL / ESA outage; waiter reruns)"}

Live ESA TAP canary (own queries, sequential): FAIL (ESA outage or endpoint failure; live tables NOT CHECKED, cached tables only under RULES provenance).
The ESA archive outage precedent (HTTP 200 HTML maintenance page, also logged by
muse_gaiadr41043xp and muse_gaiadr4m13xp on 2026-12-14) is handled by rejecting
HTML bodies in taplib and recording live tables NOT CHECKED; the cached
qso_candidates/galaxy_candidates/ap_class cone tables fetched by muse_m13apclass
with passing canaries on 2026-12-13 are reused read-only where audit-verified.
gum_galaxy/gum_qso/grav_lens_redshift are NOT CHECKED unless the live canary
passed (see provenance above); a waiter reruns the live fetch unchanged when
ESA recovers. No empty live result is trusted.

Matching: nearest Roman date-1 source within 1.0 arcsec primary (1-2 arcsec ring
separate), Gaia PM propagation only where |PM|>10 mas/yr (flagged). Shifted
controls (+60 arcsec RA and Dec) give novelty-pre counts
43 and 45 against
68 real (pre-Skydex/pre-dedupe funnel, right panel of figure).

## Claimed spectroscopic cross-identifications (all claimed non-overlap rows)

| Gaia DR4 source_id | RA deg | Dec deg | redshift_qsoc | Roman F146 | sep arcsec | Roman sid |
|---|---|---|---|---|---|---|
| 1328057802662690688 | 250.415285 | +36.449491 | 0.9966 | 16.44 | 0.04 | 63576 |
| 1328057149827175936 | 250.431635 | +36.454450 | 0.9729 | 16.70 | 0.11 | 70120 |
| 1328057149814958208 | 250.439410 | +36.441932 | 0.4631 | 18.27 | 0.03 | 63273 |
| 1328057184174899072 | 250.451963 | +36.459375 | 0.5077 | 18.39 | 0.10 | 45190 |
| 1328058386764596608 | 250.476508 | +36.439133 | 0.5198 | 19.19 | 0.03 | 8125 |
| 1328057665213049728 | 250.371763 | +36.444653 | 1.3732 | 19.59 | 0.07 | 17153 |
| 1328057424698212224 | 250.372500 | +36.424980 | 1.0082 | 19.76 | 0.10 | 13487 |
| 1328058627297670272 | 250.474875 | +36.470966 | 0.9087 | 19.92 | 0.03 | 19276 |
| 1328058318050276224 | 250.481549 | +36.434017 | 1.6016 | 20.42 | 0.05 | 11825 |
| 1328056359546817664 | 250.424526 | +36.392893 | 1.6273 | 20.49 | 0.04 | 3669 |
| 1328059555003084544 | 250.462083 | +36.504342 | 1.3280 | 20.50 | 0.06 | 11633 |
| 1328055397466857344 | 250.509421 | +36.440527 | 0.9994 | 20.52 | 0.05 | 4574 |
| 1328054366674216960 | 250.583126 | +36.407420 | 1.5985 | 20.67 | 0.03 | 659 |
| 1328105012934169856 | 250.311796 | +36.496130 | 1.6611 | 20.81 | 0.03 | 2632 |
| 1328080995479205888 | 250.291135 | +36.420892 | 1.6773 | 20.86 | 0.03 | 2057 |

Pixel check (cap 5 brightest claimed, L2 stamps; PASS criteria in RULES.md):
- 1328057802662690688: status=ok pixel_pass=False centroid_off=0.1648203563579964 peak_off=0.0 growth_ratio=n/a latent_frac=0.0
- 1328057149827175936: status=ok pixel_pass=False centroid_off=0.546321779816811 peak_off=1.0 growth_ratio=n/a latent_frac=0.0
- 1328057149814958208: status=ok pixel_pass=False centroid_off=0.3764523533994905 peak_off=0.0 growth_ratio=n/a latent_frac=0.0
- 1328057184174899072: status=ok pixel_pass=False centroid_off=0.3413173664916515 peak_off=0.0 growth_ratio=n/a latent_frac=0.0
- 1328058386764596608: status=ok pixel_pass=False centroid_off=0.2569408499738999 peak_off=0.0 growth_ratio=n/a latent_frac=4.8667396349666114e-05

Pixel-pass source_ids: none. Only pixel-pass
claimed rows are described as pixel-verified; all other rows are catalogue-level only.
Latent-image fractions are reported per row in tables.txt; the claim rests on the
multi-exposure date-1 parent catalogue, not a single pixel detection.

Known-object checks: Skydex 5 arcsec screen applied in the novelty funnel;
on-disk known_all/simbad_field/prior-list <2 arcsec overlaps excluded from claimed.
SIMBAD: checked via Harvard TAP (sibling query form, canary PASS on on-disk field row SDSS J164227.89+362045.3) 2026-12-14: 0/15 claimed rows with a <2arcsec hit. NED: NOT_CHECKED (status 502 <!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML 2.0//EN">\n<html><head>\n<title>502 Proxy). Per-row results in tables.txt
scripts' outputs (work summaries staged in tables.txt).

## Counts

Cone catalogue 3185 entries; classes GALAXY 1975; QSO 1179; BOTH/AMBIG 31.
Roman counterpart <=1 arcsec for 2427 entries; 1-2 arcsec ring
24. Galaxy entries with finite ugc redshift and a Roman
counterpart: 1202 catalogue cross-ids (not claimed novel).
Planted test: see tables.txt (planted_summary.txt).

## Not checked

Live gum_galaxy/gum_qso/grav_lens_redshift and any live cone refresh if the ESA
canary failed (NOT CHECKED, waiter armed); per-source XP spectra (not this search);
Roman spectra/redshifts (none measured); NED/SIMBAD where their canaries failed
(stated above, never a pass); pixel checks beyond the frozen cap of 5.
