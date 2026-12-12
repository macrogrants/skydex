---
id: roman-commissioning-blue-compact-source-followup-limits
name: 'Roman commissioning fields: blue-compact follow-up - point-tier pixels, forced photometry, BCD catalogue'
short_description: 'Blue-compact follow-up: point-tier pixels, forced photometry, BCD catalogue attempts; tentative 1062 downgraded'
claim: 'Follow-up closing the three not-checked items of PR845 (roman-commissioning-blue-compact-source-search-limits) in Roman programs 1062, 1084 and 1049. (a) Pixel checks of all 111 unique point-like-tier positions (parent rows 2/99/74 deduplicated at 1 arcsec) in L3 coadds: 84 pointlike-confirmed, 4 extended anomalies (all in 1084, not promoted), 8 artefact-or-mismatch (7 of 8 are an F158 close-neighbour flag only), and 15 inconclusive. (b) Forced fixed-position aperture photometry on L3 per-visit coadds: the parent tentative suspect at RA 58.988976, Dec -48.994842 is detected at S/N 137-224 in every covered visit and filter with broader-than-stellar growth (median ratio 1.35), but its fixed-position forced colours F062-F158 = -0.07 and F106-F158 = -0.03 mag do not reproduce the catalogue colours -0.92 and -0.57 mag (differences 0.85 and 0.54 mag, beyond the frozen 0.30 mag tolerance): FORCED_INCONSISTENT under the frozen rules, so the suspect is downgraded to unconfirmed. Parent passers in missing visit/filter combinations are mostly in coadds that do not cover the target pixel (52 of 88 forced combinations are no-coverage) or undetected where covered. Random-position controls give a false-detection rate of 5/1760 at S/N at least 5. (c) A dedicated blue-compact-dwarf catalogue check was attempted via SIMBAD TAP (canary on I Zw 18 passed in a corrected run; SIMBAD has no BCD object type - the TAP service returns Unknown object type BCDG - and EmG-restricted cones match none of the targets) and via VizieR (TAP host timed out from the machine; classic mirrors failed with a backend error even for a Gaia control): recorded NOT ACCESSIBLE with attempts logged. No new source, population, class, or redshift is claimed; the latent-image test does not apply because every claim here rests on multi-date data.'
claim_type: null-result
status: candidate
kind: blue-compact-followup-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-blue-compact-source-followup-limits/tentative_forced_1062.webp
    label: 'Tentative program 1062 source RA 58.988976 Dec -48.994842, best-visit L3 cutouts in all six filters (F062 to F184): red cross is the stacked catalogue position and the white circle is the per-filter catalogue centroid. The centroid shifts with filter, which the forced photometry shows drives the catalogue colours.'
  - src: findings/assets/roman-commissioning-blue-compact-source-followup-limits/tentative_forced_fluxes.webp
    label: 'Forced fixed-position EE-corrected r=0.2 arcsec fluxes by visit and filter for the tentative 1062 source. Fluxes are broadly flat with wavelength at fixed position, unlike the catalogue stacked fluxes (F062 8894, F158 2943, F184 1847 nJy) that give the blue colours.'
  - src: findings/assets/roman-commissioning-blue-compact-source-followup-limits/point_tier_pixels.webp
    label: 'Point-like tier pixel verdicts for all 111 unique positions: counts by program and class (left) and median growth ratio to the stellar control (right, dashed line at the frozen 1.15 extended threshold).'
  crosshair: false
  fov_arcsec: 4.2
  survey: auto
  blink_surveys: []
  scale_label: 4.2 arcsec across (cutouts)
  figure: findings/assets/roman-commissioning-blue-compact-source-followup-limits/point_tier_pixels.webp
  figure_caption: 'Point-like tier pixel classes for 111 unique positions and median growth ratios to the stellar control'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Point-like tier pixel checks (all unique positions)
  value: '1062: 2 pointlike; 1084: 43 pointlike, 4 extended anomalies, 7 artefact/mismatch (neighbour flag), 9 inconclusive; 1049: 39 pointlike, 1 absent-in-filter, 6 inconclusive; total 84/4/8/15 of 111'
  dim: Point-tier rows 2/99/74 deduplicated at 1 arcsec to 111 unique positions; present in every checked filter, centroid within 0.30 arcsec, median growth ratio to a same-coadd star, spike-wedge and neighbour flags; rules frozen 2026-12-12 before measurements
- label: Forced photometry, tentative 1062 suspect
  value: 'Detected S/N 137-224 in all 18 covered visit/filter combinations (6 more are no-coverage); growth ratio to stellar control median 1.35; forced colours F062-F158 -0.07, F106-F158 -0.03, F158-F184 -0.15 mag versus catalogue -0.92, -0.57, -0.31 mag: FORCED_INCONSISTENT, downgraded to unconfirmed'
  dim: Fixed-position r=0.2 arcsec aperture photometry on L3 per-visit coadds at the stacked catalogue position, EE-corrected colours, frozen 0.30 mag colour tolerance; latent test not applicable (3 covered visits per filter, 2 dates)
- label: Forced photometry, other parent passers and controls
  value: '88 combinations measured in total (24 tentative, 64 missing-combination); 52 are no-coverage at the target pixel; of 18 covered missing combinations for other passers (17 with a calibrated measurement), 4 reach S/N at least 5; random controls false rate 5/1760 at S/N at least 5 (12 at S/N at least 3); offset controls 0/352 at S/N at least 5'
  dim: 20 random positions per coadd (seed 20261212, more than 2 arcsec from catalogue sources) plus 4 cardinal offsets at plus/minus 3 arcsec; per-coadd calibration from bright catalogue sources verified at ratios 0.97-1.00 in a six-coadd diagnostic
- label: Dedicated BCD catalogue check
  value: 'Not accessible as a separate service: VizieR TAP timed out from this machine and classic VizieR mirrors failed with a backend error even for a Gaia control; SIMBAD TAP has no BCD object type (Unknown object type BCDG) and the corrected I Zw 18 canary passes positionally; EmG-restricted SIMBAD cones match none of the tentative or anomaly positions within 10 arcsec'
  dim: SIMBAD Harvard TAP canary at I Zw 18 (143.510, +55.241) returned 85 rows including I Zw 18 sub-objects on 2026-12-12; all VizieR attempts and failures logged in the attached bundle
- label: Epochs and latent test
  value: 'No claim rests on a single date: tentative 1062 catalogued on 2 dates, point-tier sources are multi-visit catalogue stacks, forced measurements span visits in every filter'
  dim: latent-image (persistence) test not applicable to any result here, stated per the standing rule for multi-date sources
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP); VizieR attempts via CDS TAP and mirrors (not accessible, logged). Skydex index via match.py (no rebuild).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: 'See attached scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the public bucket catalogues and L3 coadds.'
  data_inputs: 'Public Roman bucket L3 sky-cell L4 catalogues and L3 coadd images (anonymous read-only, range-read in memory); parent cached L4 catalogues (read-only); SIMBAD Harvard TAP (read-only); VizieR TAP and mirrors (attempted, not accessible, logged); Skydex index via match.py'
---

## What was searched

This is a standalone follow-up scoped to exactly the three items recorded as not checked in the parent entry roman-commissioning-blue-compact-source-search-limits (PR845): (a) individual pixel checks of the point-like tier, counted there by frozen rule without pixel checks; (b) forced photometry, not done there; and (c) a dedicated blue-compact-dwarf catalogue check as a separate service, not queried there. Everything else from the parent (funnel, shuffled and red-mirror controls, primary pixel verification, SIMBAD/NED/DESI known checks) is taken as published input and is not redone. Rules for this follow-up were written to a dated file before any new pixel, forced, or catalogue measurement (attached); two dated amendments record a no-coverage clarification after a six-coadd diagnostic and a corrected I Zw 18 canary coordinate before any target BCD query, with no threshold changed to suit an outcome. Programs and filters are as in the parent: 1062 (F062, F087, F106, F129, F158, F184), 1084 (F087, F106, F129, F158, F184) and 1049 (F062, F158 only).

## (a) Point-like tier: individual pixel checks

The parent point-like tier has 175 rows (1062: 2, 1084: 99, 1049: 74). Deduplicated at 1 arcsec (overlapping COSMOS cells repeat sources) there are 111 unique positions: 2 in 1062, 63 in 1084 and 46 in 1049. That full unique set is the frozen cap, and every position was attempted in L3 coadds (best catalogue visit per filter; F062/F158/F184 for 1062, F087/F158/F184 for 1084, F062/F158 for 1049; coadds range-read once per group and not retained). Frozen classes, in precedence order: artefact-or-mismatch (absent in a checked filter, centroid off, spike-wedge failure, or an F158 close bright neighbour), extended anomaly (present and centred everywhere with median growth ratio to a same-coadd star at least 1.15 in at least two filters), pointlike-confirmed (present and centred everywhere, no spike or F158 neighbour flag, median ratio 0.80 to 1.15), else inconclusive. Results: 1062, 2 pointlike-confirmed; 1084, 43 pointlike-confirmed, 4 extended anomalies, 7 artefact-or-mismatch and 9 inconclusive; 1049, 39 pointlike-confirmed, 1 artefact-or-mismatch (absent in both filters at the catalogue position, presence S/N 1.4 and 2.7 despite bright catalogue fluxes) and 6 inconclusive. Totals: 84 pointlike-confirmed, 4 extended anomalies, 8 artefact-or-mismatch, 15 inconclusive. Seven of the eight artefact-or-mismatch cases are the F158 neighbour flag only, with median growth ratios near 1.0, so they are point-like sources with a close neighbour in the catalogue sense, not absent sources. The inconclusive cases are mostly median ratios below 0.80 driven by anomalous stellar controls (growth 2.55 and 4.24 for the brightest source in two coadds) or a ratio above 1.15 in only one filter; no threshold was adjusted after seeing them. The tier therefore behaves as the parent assumed for most positions, overwhelmingly point-like, with four exceptions in 1084:

| RA (deg) | Dec (deg) | Median growth ratio R | Presence S/N by checked filter |
|---|---|---|---|
| 263.887369 | +73.389596 | 1.28 | f184:3770.9;f158:7863.2;f087:11620.1 |
| 262.999909 | +72.857502 | 1.16 | f087:546.5;f184:168.0;f158:236.1 |
| 264.241960 | +73.002601 | 1.20 | f184:749.8;f158:1997.9;f087:2174.7 |
| 265.435693 | +73.291441 | 1.20 | f087:106.2;f184:33.3;f158:76.2 |

These four extended anomalies contradict their catalogue point-like classification in pixels (median ratio 1.16 to 1.28, present and centred in every checked filter, no spike flag). Per the frozen rules they are flagged, not promoted: this entry does not claim them as galaxies or blue compact dwarfs. For novelty, the Skydex index (match.py, no rebuild, 10 arcsec) matches RA 263.887369 inside a white-dwarf infrared-excess search table (row 145 of its objects_searched list) and RA 264.241960 inside a grism emission-line candidate list (row 1350, separation 0.01 arcsec); the other two anomalies have no Skydex match. No SIMBAD EmG-type match lies within 10 arcsec of any of the four (section c). Per-object pixel verdicts for all 111 positions are in the attached tables.

## (b) Forced photometry

Forced photometry here is fixed-position aperture photometry (r = 0.2 and 0.4 arcsec, 1.4-2.2 arcsec sky annulus, errors from the L3 err arrays) on L3 per-visit coadds at the stacked catalogue position, whether or not the L4 catalogue has a row there. It is not L2 per-exposure photometry. Per-coadd flux calibration uses up to 20 bright catalogue sources measured identically; a six-coadd diagnostic at per-filter catalogue centroids reproduced catalogue aper02 fluxes with ratios 0.97-1.00, and the per-coadd factors are the geometric pixel-area factor (about 70 nJy per raw unit) in every filter. Colours use the parent point-source encircled-energy corrections as a stated convention for this extended, blended source.

### Tentative 1062 suspect: RA 58.988976, Dec -48.994842

All 24 covering visit/filter combinations were measured (4 visits listed per filter in the cell metadata; one visit per filter does not cover the target pixel and is recorded as no-coverage, leaving 3 covered visits per filter, exactly the catalogued visits). The source is detected in every covered combination at S/N 139 to 224, with median growth ratio to the same-coadd stellar control 1.35 (broader than stellar in every filter, consistent with the parent pixel growth test). At the fixed stacked position, however, the median forced EE-corrected fluxes are nearly flat with wavelength (F062 9072, F087 8846, F106 8700, F129 8618, F158 8502, F184 7431 nJy), giving forced colours F062-F158 = -0.07, F106-F158 = -0.03 and F158-F184 = -0.15 mag. The parent catalogue colours are -0.92, -0.57 and -0.31 mag. The first two differ by 0.85 and 0.54 mag, beyond the frozen 0.30 mag tolerance, so the frozen verdict is FORCED_INCONSISTENT and the suspect is downgraded to unconfirmed. The diagnostic shows why: per-filter catalogue centroids shift systematically (about 1.8 px between F062 and F184) across a blended, two-component profile, and aperture sums at the per-filter centroids reproduce the catalogue fluxes while sums at the fixed stacked position capture up to twice as much red flux. The blue catalogue colours are therefore driven by per-filter aperture placement on a blend, not by a blue spectral energy distribution at a fixed sky position. This does not prove the object is a star, because the growth test still says broader than a point source and a blend of a blue core with a redder extended component remains possible, but under the rules frozen before these measurements it no longer qualifies even as a tentative very blue compact suspect, and no class or redshift is asserted. The latent-image test does not apply: the source is catalogued on 2 dates in 3 visits per filter.

### Other parent passers, missing combinations, and controls

For the 22 other unique parent primary positions, only visit/filter combinations lacking a catalogue row within 0.30 arcsec were measured: 64 combinations. Of the 88 forced combinations in total (including the tentative suspect), 52 are no-coverage at the target pixel (the cell coadd exists but the target stamp is all-NaN, typically for visits whose footprint does not cover that pixel), which is itself a limit on what the parent catalogue absence means. Of the 18 covered missing combinations for other passers (17 with a calibrated measurement), 4 reach S/N at least 5 (two F106 visits for the 1084 blend passer RA 265.019189 at S/N 6.0 and 9.3, where the parent already judged the source a blend; one F062 visit each for two known 1049 passers at S/N 5.7 and 6.0); the rest are consistent with non-detections (median S/N about 1.9). No parent verdict is re-ranked on this basis. Controls in the same coadds: 1760 random positions (seed 20261212, more than 2 arcsec from every catalogue source) give 5 false detections at S/N at least 5 (0.28 percent) and 12 at S/N at least 3; 352 cardinal offset positions at plus/minus 3 arcsec give 0 at S/N at least 5 (24 are flagged contaminated by a nearby catalogue source). The tentative suspect detections (S/N above 130) are far above this false-detection regime; the forced colour failure is a measurement at high significance, not a threshold fluctuation.

## (c) Dedicated blue-compact-dwarf catalogue check: not accessible

A dedicated BCD catalogue as a separate service was not accessible from this machine on 2026-12-12, and this is recorded with attempts rather than as a negative result. SIMBAD path: a first canary used a wrong I Zw 18 coordinate and returned no I Zw 18 row (no target query was made); the corrected canary at RA 143.510, Dec +55.241 returned 85 rows including I Zw 18 sub-objects, so the path itself works. However SIMBAD basic has no BCD-specific object type: the canary main-complex types are EmG and HII sub-objects, an EmG census query returns 96948 rows, and TAP queries for a BCDG type fail with Unknown object type BCDG (LIKE on otype is also unsupported, and there is no otype_txt column in the Harvard TAP basic table). EmG-restricted SIMBAD cones at 10 arcsec match none of the tentative suspect or the four extended-anomaly positions; the parent unrestricted SIMBAD cone already found no counterpart within 10 arcsec of the tentative suspect. VizieR path: the TAP host tapvizier.cds.unistra.fr timed out from this machine on every attempt (https and http, with and without IPv4, five discovery queries); the main CDS VizieR interface returned HTTP 404; and the classic mirrors listed on the CDS homepage (Harvard CFA and IDIA, both reachable) failed with a backend database error (No Catalog Selected, syntax error in the mirror catalogue lookup) for a blue-compact catalogue cone at I Zw 18 and, identically, for a Gaia I/355 control cone, so the mirror query path is broken regardless of source. No dedicated BCD catalogue table was therefore queried, and no BCD match or non-match is claimed for any position. The full attempt log is attached.

## What was not checked

- A dedicated blue-compact-dwarf catalogue: not accessible as a separate service from this machine on 2026-12-12 by the paths above (VizieR TAP timeout, mirror backend failure including a Gaia control, main interface 404; SIMBAD has no BCD object type). Recorded as not checked with attempts logged, not as a null match.
- Forced photometry is at L3 per-visit coadd level, not L2 per-exposure level, and 52 of 88 forced combinations have no coverage of the target pixel in that coadd; absence in a parent catalogue therefore often means no coverage rather than a measured non-detection.
- The four extended-anomaly point-tier sources are flagged only: no promotion rule to galaxy or BCD candidate was frozen, no redshift exists, and two of the four already appear in other Skydex search tables (section a).
- Completeness and injection recovery remain unmeasured, as in the parent; the parent sensitivity framing (shuffled controls and near-miss counts) is unchanged.
- No spectroscopic confirmation exists for the tentative 1062 source or for any anomaly; no class or redshift is asserted for any object in this follow-up.

## Reproduce

The attached code bundle contains the grouped point-tier pixel checker, the forced-photometry measurer with random and offset controls, the six-coadd calibration diagnostic, the SIMBAD canary/census/cone scripts (both the flawed-coordinate first run and the corrected run), the figure maker and this generator, plus the dated rules file with two amendments and the output tables (per-source point-tier verdicts for all 111 unique positions, per-combination forced measurements for all 88 combinations, control summary inputs, the tentative verdict file, BCD logs and attempts, and Skydex match output). run_all.sh lists the commands in order. L3 coadd images are not bundled; the pixel, forced, and figure scripts range-read only the needed coadds from the public bucket and retain nothing but small cutout figures. The full random-control table (2112 control measurements) is rebuilt by the forced script and summarised in the text; the per-object tables are bundled in full.
