---
id: roman-commissioning-red-extended-galaxy-search-limits
name: 'Roman commissioning fields: extremely red extended galaxy search and its limits'
short_description: 'Extremely red extended galaxies in Roman 1062/1084/1049: no excess over controls; limits stated'
claim: 'A search for extremely red resolved (extended) galaxy candidates in the Roman commissioning fields 1062 (EDFS), 1084 (PFAC) and 1049 (COSMOS, F062-F158 only), using the same extreme-red colour box as the red-compact point-source search (PR 745) but the inverse morphology (r50 above 0.45 arcsec and is_extended at least 0.5, versus point-like there and versus r50 at most 0.30 arcsec in the compact-galaxy search), finds no population in excess of colour-shuffled controls: final frozen-cut counts are 10 in 1062 against 7.6 +- 2.4 shuffled (blue mirror 0, shifted box 0), 18 in 1084 against 12.2 +- 3.8 shuffled (mirror 0, shifted 4), and 3463 in 1049 (single colour, brighter magnitude cap) against 2998 +- 12 shuffled (mirror 1). Pixel verification of the ranked subsets (all passers in 1062/1084, top 40 by colour significance in 1049) leaves 1, 3 and 29 pixel passers respectively; every 1049 pixel passer is a known galaxy (SIMBAD redshifts 0.13-0.52), and one 1084 pixel passer is a known DESI galaxy at z=0.384 caught through the Skydex photo-z validation table. Three pixel-verified sources (one in 1062, two in 1084) have no SIMBAD counterpart within 10 arcsec and no redshift; they are reported as tentative extremely-red extended candidates only, in the tail of the ordinary red-galaxy population, with no new population claimed and no redshift measured.'
claim_type: null-result
status: candidate
kind: red-extended-galaxy-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-red-extended-galaxy-search-limits/passer_59.0315_m49.1997.webp
    label: 'Program 1062 tentative passer RA 59.031507, Dec -49.199719: Roman L3 F158 coadd cutout, 12 arcsec across, red cross at catalogue position, circles at 0.2, 0.4 and 1.0 arcsec aperture radii'
  - src: findings/assets/roman-commissioning-red-extended-galaxy-search-limits/passer_265.5867_p73.1238.webp
    label: 'Program 1084 tentative passer RA 265.586673, Dec +73.123791: Roman L3 F158 coadd cutout, 12 arcsec across, red cross at catalogue position, circles at 0.2, 0.4 and 1.0 arcsec aperture radii'
  - src: findings/assets/roman-commissioning-red-extended-galaxy-search-limits/passer_264.0365_p73.2458.webp
    label: 'Program 1084 tentative passer RA 264.036508, Dec +73.245849: Roman L3 F158 coadd cutout, 12 arcsec across, red cross at catalogue position, circles at 0.2, 0.4 and 1.0 arcsec aperture radii'
  - src: findings/assets/roman-commissioning-red-extended-galaxy-search-limits/colour_colour.webp
    label: 'Programs 1062 and 1084 colour-colour density (sources with S/N at least 5 in F129 and at least 8 in F158/F184): red crosses are the frozen-cut redextended passers; dashed lines are the frozen thresholds F129-F158 = 0.50 and F158-F184 = 0.80 (EE-corrected aper02 colours)'
  - src: findings/assets/roman-commissioning-red-extended-galaxy-search-limits/size_mag.webp
    label: 'Size-magnitude planes per field (r50 in F158 versus aper02 magnitude): blue points are ext<0.1 stars, grey the parent subsample, black crosses the redextended passers; dashed red line is the 0.45 arcsec extendedness floor, dotted green line the 0.30 arcsec compactgal ceiling'
  crosshair: false
  fov_arcsec: 12.1
  survey: auto
  blink_surveys: []
  scale_label: 12 arcsec across (passer cutouts)
  figure: findings/assets/roman-commissioning-red-extended-galaxy-search-limits/colour_colour.webp
  figure_caption: 'Programs 1062 and 1084 colour-colour density with frozen thresholds (dashed) and redextended passers (red crosses)'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Searched (deduplicated master sources)
  value: 698,193 (1062), 2,253,251 (1084), 272,965 (1049)
  dim: Per-visit L3 sky-cell L4 catalogues linked per cell by the highz master recipe, deduped within 1.5 arcsec; 1061 Abell 3128 field used only as a positive-control geometry
- label: Frozen-cut passers (real / colour-shuffled / blue mirror / shifted)
  value: '1062: 10 / 7.6+-2.4 / 0 / 0; 1084: 18 / 12.2+-3.8 / 0 / 4; 1049: 3463 / 2998+-12 / 1 / 1 (single-colour field)'
  dim: 'Extended morphology (ext>=0.5, r50>0.45 arcsec) plus F158-F184 at least 0.80 with a second red colour (1049: F062-F158 at least 2.0, m158_ap at most 23.5), at least 2 visits, neighbour and bright-star exclusions'
- label: Pixel verdicts (L3 coadd cutouts, ranked subsets)
  value: '1062: 1/10 pass; 1084: 3/18 pass (1 known DESI galaxy); 1049: 29/40 pass (all known galaxies) - top-40 truncation stated'
  dim: Growth and extent above same-cell stars, centred, no close neighbour, no spike alignment, present in second filter, multi-date
- label: Tentative passers with no SIMBAD counterpart
  value: '3 (1062 x1, 1084 x2); two have WISEA NED counterparts at 0.2-0.7 arcsec with no redshift returned'
  dim: SIMBAD Harvard TAP (fallback ULAS control passed after the 3C 273 cone failed) and NED TAP (NGC 1316 control passed) cones at 10 arcsec, 2026-12-12; Skydex index matched none of the three
- label: Epochs
  value: 'Tentative passers span 12.8 d (1062) and 60.9-61.0 d (1084) in F158 catalogue detections'
  dim: Multi-visit sources, so the latent-image predecessor test for single-date sources does not apply (one single-date 1084 passer was withheld from any claim on that ground)
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP), NED (TAP) and the Skydex index (including its DESI-based photo-z validation table).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: 'sh findings/code/roman-commissioning-red-extended-galaxy-search-limits/run_all.sh'
  data_inputs: 'Public Roman bucket L3 sky-cell L4 catalogues (highz/compactgal masters, read-only) and L3 coadd images range-read from the public bucket; SIMBAD Harvard TAP and NED TAP cone searches (read-only); Skydex index via code/skydex/match.py'
---

## What was searched

Programs 1062 (Euclid Deep Field South; F062, F087, F106, F129, F158, F184), 1084 (PFAC deep field; F087, F106, F129, F158, F184) and 1049 (COSMOS; F062 and F158 only), from the per-visit L3 sky-cell L4 master catalogues built by the high-redshift search (1062/1084) and the compact-galaxy search (1049), deduped within 1.5 arcsec: 698,193, 2,253,251 and 272,965 sources. No program has F213 in this release. All counts, thresholds and pass/fail rules were written to a dated rules file before any red-extended count was examined (attached); two dated amendments fix control/pixel implementations and are recorded there with what had been seen.

This search is the morphology inverse of the published extremely-red compact point-source search (PR 745) at a common colour box, and is disjoint from it and from the compact-galaxy search by construction: candidates require `is_extended` at least 0.5 and F158 `fluxfrac_radius_50` above 0.45 arcsec. The point-source search required is_extended below 0.5 with r50 within [0.5, 1.6] times the bright point-source median (~0.13 arcsec here); the compact-galaxy search required r50 at most 0.30 arcsec (its original frozen ceiling was 0.45). No source can pass both morphology definitions. It is likewise disjoint from the high-redshift dropout search (which requires blue non-detection and caps F158-F184 at 0.45 mag) and from the colour-blind size-outlier search (no locus-residual requirement here; overlaps were flagged by position and none of the tentative passers below overlaps a redcompact, compactgal-A3 or size-outlier position within 2 arcsec).

Frozen conditions: stacked aper02 S/N at least 8 in F158 and F184 (1049: F158); aper02 magnitude 19.0-24.5 (1049 cap 23.5, frozen in advance because the single-colour 1049 box is contamination-dominated, as PR 745 found); detections in at least two visits; at least 200 px from cell edges; nearest neighbour at least 1.0 arcsec and no source brighter than AB 17.5 within 5 arcsec (catalogue flags, including OTHER_BAD_PIXEL, were recorded but never used as a rejection; the master flag column is in fact zero for all parent sources here); extended morphology as above, including r50 above the per-magnitude-bin star locus (star median ~0.13 arcsec, p99 ~0.2 arcsec, measured before freezing); and extremely red colours at least 3 sigma: F158-F184 at least 0.80 mag together with F129-F158 at least 0.50 (or F106-F158 at least 0.80), EE-corrected aper02 colours as in PR 745 (1049: F062-F158 at least 2.0). Calibration before freezing: bright-galaxy F158-F184 p99 is 0.46-0.60 mag (aper02) in these fields, so 0.80 sits beyond the ordinary galaxy tail; the stellar locus is far bluer.

## Real against controls

| Field | Deduped | Q+E+A parent | Final (real) | Colour-shuffled x5 (among Q, then E+A+R) | Blue mirror | Shifted box |
|---|---|---|---|---|---|---|
| 1062 | 698,193 | 10,338 | 10 | 7.6 +- 2.4 | 0 | 0 |
| 1084 | 2,253,251 | 11,860 | 18 | 12.2 +- 3.8 | 0 | 4 |
| 1049 | 272,965 | 6,633 | 3463 | 2998 +- 12 | 1 | 1 |

No field shows a significant excess over its colour-shuffled control (1062 and 1084 are within ~1.5 sigma of the shuffle mean; 1049 has a single colour, so its large count is the ordinary red-galaxy population, recovered as known galaxies below, and no population claim rests on it). The blue-mirror and shifted-box controls (second colour blue) give near-zero counts in 1062/1084, so the asymmetry is in the data colours, but shuffling colours among quality-passing sources reproduces most of the real count: the frozen box selects the red tail of ordinary galaxies (and, at catalogue level, some blends and mismatches), not a distinct population. Morphology reservoirs in the same colour box (among Q sources): point-like stars (ext<0.1) 3/1/2157, compact boxes (r50<=0.30, ext>=0.5) 7/10/3631, and point boxes (ext<0.5, r50<=0.25) 5/2/2225 in 1062/1084/1049 — in the multi-colour fields the extended box is the largest of the three but still only tens of sources parent-wide.

Catalogue-level injections (colour-noise only, stated limits): synthetic sources resampling real parent morphology/errors with imposed true colours are recovered at 0.54-0.55 exactly at the frozen thresholds and at 1.00 for colours 0.2 mag redder (1062/1084, both second-colour branches pooled in the F129 pool), and 0.98 at threshold / 1.00 above it in 1049. This measures colour-measurement completeness for already-measurable parents only; no pixel-to-catalogue detection completeness is claimed.

Positive-control geometry (1061, Abell 3128): within 600 arcsec of the cluster centre the fraction of extended sources passing a moderate-red box available there (F106-F158 at least 0.40 aper02 and r50>0.45) is 0.170, against 0.163 in the 600-1200 arcsec annulus and 0.160 within 180 arcsec — no excess. The 600-arcsec geometry does not isolate cluster members at catalogue level (the field dominates), so this test is reported as a failed control geometry, not as a recovery; the effective positive control is 1049, where every pixel passer is a known galaxy (below).

## Pixel verification

Ranked subsets were frozen in advance: all passers in 1062 (10) and 1084 (18), and the top 40 by colour significance in 1049 (of 3463; truncation stated everywhere). Each target was measured in range-read L3 F158 and second-filter (F184, or F062 in 1049) coadds against same-cell bright stars: aperture growth (0.4/0.2 arcsec) and extent (1.0/0.4 arcsec) must exceed the star median by 3 sigma, the centroid must lie within 0.55 arcsec, no master neighbour within 1.0 arcsec, no diffraction-spike alignment toward a brighter source within 30 arcsec, not on an edge, second-filter r50 within a factor 2.5 and second-filter aperture detection present. A dated amendment (attached rules) demotes the second-moment size to a diagnostic after measuring that same-cell star moment scatter is neighbour-contaminated in 1049/1062; growth+extent are the resolved tests.

Verdicts (amended): 1062 — 1 pass, 6 blend, 3 spike/edge artefact. The catalogue-extreme passers (F158-F184 up to 4.0 mag, concentration q up to 50) are exactly the blends/mismatches. 1084 — 3 pass, 7 blend, 4 not detected at the catalogue position in the F158 coadd, 2 spike/edge, 1 centroid offset, 1 single-date (passes the other pixel tests but is withheld from any claim; the latent-image predecessor test was not run on it). 1049 ranked subset — 29 pass, 6 not detected, 2 spike/edge, 2 blend, 1 inconsistent second filter. Stamps for the three tentative passers below are attached (F158 coadds); quantitative passers are listed for coordinator visual review and no visual override by the agent is claimed.

## The three tentative passers

| RA (deg) | Dec (deg) | Field | m158_ap | r50 (arcsec) | F158-F184 | F129-F158 | Date span (d) | NED counterpart |
|---|---|---|---|---|---|---|---|---|
| 59.031507 | -49.199719 | 1062 | 21.89 | 0.51 | 0.81 | 1.09 | 12.8 | WISEA J035607.55-491158.7 at 0.2 arcsec, no redshift returned |
| 265.586673 | +73.123791 | 1084 | 23.80 | 0.83 | 0.98 | 0.51 | 60.9 | WISEA J174220.64+730725.7 at 0.7 arcsec, no redshift returned |
| 264.036508 | +73.245849 | 1084 | 24.42 | 0.61 | 0.87 | 1.21 | 61.0 | none within 10 arcsec |

All three are multi-date catalogue sources (F158 spans above; at least two visits by Q), so the latent-image test for single-date sources does not apply to them and their epochs are as tabulated. None matches a SIMBAD object within 10 arcsec, none matches the Skydex index within 10 arcsec, and none overlaps a redcompact, compactgal-A3 or size-outlier position within 2 arcsec. Two have WISEA counterparts in NED essentially at the Roman position (WISE beam scale); those are known infrared catalogue sources with no redshift or class returned by the NED TAP query used here, so "no counterpart" is claimed only for SIMBAD and the Skydex index. Colours are extended-source aper02 colours (point-source EE correction applied for comparability with PR 745, a stated approximation); no redshift is measured and classes (dusty star-forming galaxy, quiescent galaxy, or other red extended source) are tentative. Given the control counts above, these three are best read as the clean unmatched tail of the ordinary red-galaxy population, worth follow-up rather than a claimed new class.

One further 1084 pixel passer (RA 263.657983, Dec +72.943502, m158_ap 20.93, r50 0.78 arcsec) is a known galaxy: it is DESI target 39633513271529189 at z_spec = 0.384, present at 0.00 arcsec in the DESI-based photo-z validation table indexed by Skydex (its F129-F158 is in fact blue, -0.63 in that table; it entered here through the F106 branch). It is excluded from the tentative list on that desk check. All 29 pixel-passing 1049 ranked targets are likewise known galaxies (SIMBAD types G/rG/QSO/ClG/Sy2, redshifts 0.127-0.515), which is the recovered-known-red-galaxy test for the single-colour field.

## Known-object checks

SIMBAD (Harvard TAP) and NED (TAP) cone searches at 10 arcsec radius on 2026-12-12 for all 33 amended pixel passers. Controls: the NED cone on NGC 1316 returned 661 rows (pass); for SIMBAD the 3C 273 cone failed, and the fallback must-return control (ULAS J1120+0641 region, z>6.3) returned 4 rows, so SIMBAD empty results are used only through that validated fallback path (stated plainly). The Skydex index (match.py, no rebuild; index of 2026-12-12) was queried for all 33: the three tentative passers above match nothing within 10 arcsec; matches for other passers are rows in other searches' control/graded tables (close-quasar-pair galaxy control sample, lens graded tables) and, decisively, the photo-z validation table row that identifies the known DESI galaxy above. Direct DESI Legacy Surveys TAP queries were not run and are recorded as not checked (2026-12-12); DESI information enters only through that Skydex-indexed DESI-based table. Milliquas-style lists were not queried (not checked). TNS/Fink checks are not applicable: no transient is claimed.

## What was not checked

- No injection through pixels (catalogue extraction from L2) was done; completeness is limited to the stated colour-noise catalogue-level test on measurable parents. Sources never catalogued in F158/F184 cannot enter (no forced photometry).
- Pixel checks in 1049 cover only the frozen ranked top 40 of 3463 passers; the population statement for 1049 rests on the control counts and on all 29 subset passers being known galaxies, not on the subset alone.
- Visual override of quantitative pixel verdicts by the agent was not done; stamps are attached for review. One single-date 1084 source passed the other pixel tests and is withheld without a latent-image test.
- No F213 data exist for these programs in this release; F184 is the reddest lever in 1062/1084. No spectroscopic confirmation exists for the three tentative passers, and their WISEA counterparts (two of three) have no redshift in the queries used.
- The 1061 Abell 3128 aggregate control does not isolate cluster members (above); no known-red-galaxy recovery rate is claimed from it.

## Reproduce

The attached code bundle contains the calibration, frozen selection with its controls and catalogue-level injections, the pixel verifier and reclassifier, the known-object cone searches, the figure and bundle makers, plus `run_all.sh`, the dated rules file (with amendments A1-A2) and the output tables (selection summary, counts by magnitude bin, injections, calibration loci, all passers in the multi-colour fields, the ranked 1049 subset, all pixel verdicts, known matches and the Skydex match list). L3 coadd images are not bundled; the pixel script range-reads only the needed coadds from the public bucket and retains nothing but the small cutout figures.
