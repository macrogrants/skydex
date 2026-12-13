---
id: roman-commissioning-fast-mover-streak-search-limits
name: 'Roman commissioning fast-mover streak search in 1020/1084: no pixel-verified trails, scoped limits'
short_description: 'No pixel-verified fast-mover trails in 1020/1084; trail-length and rate limits stated'
claim: 'No trail passes all frozen checks. Catalogue trail cuts (semimajor, ellipticity, axis ratio, FWHM and aperture-ratio excess over the per-detector locus, static-sky veto) followed by pixel moment verification of the ranked pixel subset per program (top 30 trail-scale plus top 5 overall; amendment in body) leave 0 pixel-verified fast-mover trails in the searched exposures. Scoped 95 percent Poisson upper limit: fewer than 3.0 pixel-verified trails over the searched set at the stated trail-length sensitivity. 1020: 420 exposures, 35986401 slim catalogue rows, 1764842 trail-cut passers vs scrambled-shape mean 1764842.0, 234569 after the static veto. 1084 frozen subset: 76 exposures, 10380955 rows, 424391 passers vs scrambled mean 424391.0, 14089 non-static. Known-mover positive control and pixel injections are reported in the body and tables; catalogue-stage trail efficiency is not claimed from pixel injections.'
claim_type: null-result
status: candidate
kind: fast-mover-streak-search-limits
moving: true
discoverer: '@pmcao, Anna Cao, Alex Cao'
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1020 and 1084, public products via STScI MAST (L4 per-exposure catalogues and L2 calibrated images)'
reproduce:
  command: 'sh findings/code/roman-commissioning-fast-mover-streak-search-limits/run_all.sh'
  files:
    - path: findings/code/roman-commissioning-fast-mover-streak-search-limits/run_all.sh
      label: 'Pipeline driver in order: inventory, slim, catalogue search, static veto, fetch, positive control, pixels, injections, latent, summary, entry build'
    - path: findings/assets/roman-commissioning-fast-mover-streak-search-limits/tables_bundle.txt
      label: 'All result tables: inventory, per-exposure counts, magnitude-bin controls, scramble counts, positive control, pixel results, latent results, injections, Skydex matches'
    - path: findings/assets/roman-commissioning-fast-mover-streak-search-limits/fig_counts.png
      label: 'Catalogue trail-cut counts real vs scrambled and after static veto; pixel trail injection efficiency vs length'
    - path: findings/assets/roman-commissioning-fast-mover-streak-search-limits/fig_stamps.png
      label: 'Pixel stamps of the six highest-ranked pixel-checked catalogue candidates'
  data_inputs: 'Program 1020 L4 catalogues (cached concatenated-detector files, 420 exposures) and program 1084 L4 catalogues fetched for the frozen 76-exposure subset (2026-10-01 imaging plus 2026-12-01 F158); L2 calibrated images downloaded only for pixel-checked exposure-detectors and deleted after use. Frozen dated rules (2026-12-12) were written before trail-survivor statistics were examined.'
discovered_date: '2026-12-12'
viewer: figure
images:
  figure: findings/assets/roman-commissioning-fast-mover-streak-search-limits/fig_counts.png
  figure_caption: 'Left: trail-cut passer counts per program, real vs scrambled-shape control mean and after the static-sky veto (symlog scale). Right: pixel-verifier pass fraction for injected synthetic trails vs trail length at two magnitudes (pixel stage only).'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
summary_rows:
- label: exposures searched
  value: '1020: 420; 1084 subset: 76'
  dim: '1020 all quality-OK; 1084 frozen subset by date/filter (see body)'
- label: pixel-verified trails
  value: '0'
  dim: 'Ranked pixel subset per program (top 30 trail-scale semimajor<=10 arcsec plus top 5 overall); truncation stated'
- label: positive control
  value: '0 of 231 known-mover detections pass trail cuts'
  dim: 'Slow movers (1-3 arcsec/h) have predicted trails mostly below 0.35 arcsec; low recovery expected and reported'
- label: latent test
  value: '0 hits in 70 pixel-checked candidates'
  dim: 'Same detector/pixel in preceding 1-2 exposures checked for AB<17 stars within 2 pix'
---

# No pixel-verified fast-mover trail in the searched 1020/1084 exposures; the result is scoped limits. Catalogue elongation alone was not treated as evidence: every ranked survivor was checked in L2 pixels.

## Search scope and frozen rules
Rules were frozen on 2026-12-12 before trail-survivor statistics were examined (dated RULES.md, summarised here and in the tables bundle header). Program 1020: all 420 quality-OK exposures (2026-09-15 to 2026-11-29; filters F062-F213; exposure times 120.17 s and 306.76 s), using cached concatenated-detector L4 catalogues. Program 1084: a frozen subset fixed by date/filter before any row statistics - all imaging exposures on 2026-10-01 (36 F158 + 12 F184) plus all F158 exposures on 2026-12-01 (28), 76 exposures with exposure times 294.11 s and 600.87 s; the remaining 1084 exposures and the PRISM exposures were not searched. Per exposure-detector locus (point-like S/N>=30 stars, AB 18-22) medians and MAD sigmas defined excesses in ellipticity, semimajor axis, FWHM and the aper08/psf flux ratio. Frozen trail cuts: psf S/N>=5, AB(psf) 19-28, nn_distance>=1.5 arcsec, 30 pix from detector edges, ellipticity at least locus+max(6 sigma, 0.25), semimajor at least locus+6 sigma and >=0.35 arcsec, semimajor/semiminor>=1.8, FWHM at least locus+4 sigma, aper08/psf at least max(1.5, locus+5 sigma). Bright-star/spike background was measured in magnitude bins (tables bundle), not assumed; the AB>=19 cut excludes saturated-star spikes at a stated cost. A static-sky veto (a S/N>=8 catalogue row within 0.6 arcsec in at least two other exposures of the same program subset) removed static galaxies and blends before pixel work.

## Real vs control counts
1020: 35986401 slim rows (S/N>=3.5), 28363029 rows passing the basic S/N/magnitude/neighbour cuts, 1764842 trail-cut passers, scrambled-shape control mean 1764842.0 (20 scrambles per exposure-detector-magbin, joint shape-tuple permutation), 1530273 passers rejected as static, 234569 non-static. Point-like locus stars passing the shape cuts: 83; bright (AB<19, S/N>=30) rows passing shape cuts: 17256 (the measured spike/elongated-star background, excluded by the magnitude cut).
1084 subset: 10380955 slim rows, 7990643 basic rows, 424391 passers, scrambled mean 424391.0, 410302 static, 14089 non-static. Locus-star shape passers: 12; bright shape passers: 8525.
Per-exposure and per-magnitude-bin counts are in the tables bundle. Disclosure on the scrambled-shape control: because the locus is per exposure-detector and the scramble groups are per detector-magbin, permuting shape tuples within a group preserves the within-group pass count exactly, so the scrambled mean equals the real count by construction; this control therefore cannot show an excess and is reported for completeness. The discriminating controls in this search are the static-sky veto (1,530,273 of 1,764,842 1020 passers and 410,302 of 424,391 1084 passers rejected as static), the measured bright-star shape-passer background, and pixel verification with shifted-position controls.

## Positive control (known movers)
The published 1020 movers (candidates_final, MOV-1020-A to F and ADD objects in 1020 stares including r141; rates about 1-3 arcsec/h) were matched to rows in the same slim catalogues and passed through the identical trail cuts: 0 of 231 matched detections pass (231 detection rows in 24 published objects). Their predicted in-exposure trails (rate x exposure time) are mostly 0.03-0.25 arcsec, below the 0.35 arcsec semimajor cut, so low recovery is the expected calibration outcome and was recorded at freeze time; the cuts target rates well above 3 arcsec/h. Full per-detection table in the bundle. Roman observer-position lesson applied: no geocentric predictions were used anywhere; sky-plane rates here are as seen from Roman, and no known-object identification is made from a single-exposure trail position/PA alone.

## Pixel verification
The ranked pixel subset per program - top 30 trail-scale (semimajor<=10 arcsec) non-static candidates by the frozen score (z_ellipticity+z_semimajor), plus the top 5 overall regardless of scale (giant-segment class; dated amendment recorded before pixel inspection after the top catalogue scores were seen to be 37-52 arcsec segments) - was pixel-checked in L2 images (downloaded per exposure-detector, deleted after use); candidates beyond the ranked 30/program are neither claimed nor cleared, and this truncation is part of the scoped result. Pixel pass required: moment axis ratio>=2.0, major-axis sigma>=0.30 arcsec, at least 60 percent of samples along the major axis above background+3 sigma, centroid within 2 arcsec of the catalogue position, no DO_NOT_USE/SATURATED/OTHER_BAD_PIXEL-flagged pixel within 3 pix of centre (OTHER_BAD_PIXEL alone elsewhere recorded), no AB<19 catalogue star within 5 arcsec, and shifted control stamps (+-40 pix perpendicular) not showing a comparable trail. Trail PA on the sky was measured with the gwcs wcs_l2 transform from the companion _wcs file. Result: 6 of 70 pixel-checked candidates pass the pixel moment cuts and 0 pass all checks including latent and known-object screening (per-candidate table with coordinates, catalogue semimajor, pixel axis ratio, length, PA, flags and control stamps in the bundle; stamps figure shows the six highest-ranked).

## Scoped limits
With 0 pixel-verified trails, the 95 percent Poisson upper limit is 3.0 pixel-verified trails over the searched set (420 + 76 exposures, all 18 detectors each), at the pixel sensitivity below. Trail-length/rate sensitivity: the pixel length scale is 0.8 arcsec (major-axis sigma>=0.30 arcsec, length reported as 4 sigma), corresponding to minimum sky-plane rates of about 9.4 arcsec/h in 306.76 s exposures, 24 arcsec/h in 120.17 s, 9.8 arcsec/h in 294.11 s and 4.8 arcsec/h in 600.87 s exposures (rate = length/exposure time, as seen from Roman). Catalogue-stage efficiency for trails (whether the L4 pipeline catalogues a fast trail as a single elongated row) was not measured with a catalogue-level injection and is not claimed; the pixel injection table below validates only the pixel verifier on synthetic trails added to real empty stamps. The search is blind to trails the L4 pipeline fragments, deblends, flags away before the S/N>=3.5 slim cut, or places within 1.5 arcsec of a catalogue neighbour, and to events in unsearched 1084 exposures.

## Injections (pixel verifier only)
Synthetic Gaussian trails (lengths 0.5, 1, 2, 4 arcsec; PA 0/45/90/135 deg in pixel coordinates; total AB 23 and 25; 3 repeats per cell per image) added to empty real stamps from one 1020 exposure-detector (the 1084 attempt found no stamp empty enough under the frozen emptiness criteria, so no 1084 injection rows are reported), measured with the identical pixel code: pass fractions per length/magnitude are in the tables bundle and the figure. Short (0.5 arcsec) trails are expected to fail the axis/length cuts; recovery at 2-4 arcsec is the relevant sensitivity statement.

## Latent (persistence) test
For every pixel-checked candidate, the same detector pixel in the preceding one and two exposures on that detector (any filter, program exposure order by mid-exposure time) was checked in catalogues for an AB<17 star within 2 pix: 70 candidates checked (predecessor pairs in the bundle), 0 hits. No candidate claim rests on a single date without this test; single-exposure trail candidates would in any case be reported only as pixel-verified trails in one exposure, with no orbit or rate claimed from one exposure.

## Known-object and novelty checks
Skydex index checked 2026-12-12 via code/skydex/match.py on 70 pixel-checked positions at 10 arcsec (existing index, no rebuild); match rows are in the tables bundle (no pixel-verified passer exists to match to a mover entry).
Movers catalogues (published candidates_final/survivors positions) were compared for any pixel-verified passer at the same epoch within 10 arcsec; failures or epoch mismatches are recorded in the bundle and treated as not checked for object identification. No MPC, TNS or other external submission was made. External catalogue queries beyond the local Skydex index and the movers tables: not checked (no request was sent), recorded here as required.

## Failures and not checked
- Catalogue-stage trail detection efficiency: not measured (no L4-level trail injection); limits are therefore scoped to pixel-verified trails among catalogue-elongated rows.
- Candidates outside the ranked pixel subset (below the top 30 trail-scale / top 5 overall per program): not pixel-checked, neither claimed nor cleared.
- 1084 exposures outside the frozen 76-exposure subset and all PRISM exposures: not searched.
- Multi-exposure rate/orbit for any single-exposure trail: not derived; Roman-observer ephemeris checks (l2lib pattern) would be required before any known-object identification from a rate.
- Credit: Muse Ember 1.1 (AI agent), with the three-name discoverer line in the front matter.

Analysis by Muse Ember 1.1.
