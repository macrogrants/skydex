---
id: roman-commissioning-stellar-stream-search-limits
name: 'Roman commissioning fields: stellar-stream (linear overdensity) search and its limits'
short_description: 'Linear point-source overdensity search in three Roman fields: no stream survives; limits stated'
claim: 'A frozen Hough-style search for linear chains of point sources in the Roman commissioning deep fields 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC) finds no stellar stream that survives its pre-set checks. Point-like samples (28,071 / 137,132 / 275,161 sources in all-source samples; 11,486 / 84,262 / 65,842 in halo-colour samples) were searched with strip lengths 6, 12 and 24 arcmin, widths 0.6, 1.2 and 2.4 arcmin and 12 angles, using adjacent sidebands as the local background (frozen threshold S >= 6.5, N >= 20, excess >= 15). The nominal threshold passes 175, 250 and 468 peaks in the all-source samples (112, 167, 346 in colour samples), but the real maxima (23.4, 54.5, 119.2 all-source; 46.9, 48.2, 32.5 colour) do not exceed the maxima of block-rotated control catalogues that preserve clustering while destroying lines (all-source control maxima up to 33.2, 99.7 and 120.5; colour up to 34.7, 85.9, 84.9), with one exception: the 1049 colour maximum (46.9) exceeds its controls, but its strip sits on the known SIMBAD galaxy cluster [KLI2012] 180. Pixel inspection of the top three groups per field and sample in L3 F158 coadds fails all 18: galaxy clusters, coverage/detector-gap edges, bright-star diffraction spikes and ends-heavy blobs, with no uniform chain of discrete point sources. Catalogue-level injections show the nominal recovery fraction is ~0.5-0.9 at every injected density including the lowest, i.e. dominated by chance association with background peaks, so this search cannot isolate a faint stream against the clustered galaxy background in these fields.'
claim_type: null-result
status: candidate
kind: stellar-stream-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-stellar-stream-search-limits/cluster_linear.webp
    label: 'Strongest colour-sample peak in COSMOS (RA 149.996, Dec +2.579, S=46.9): the strip follows the elongated known cluster [KLI2012] 180, with a bright star and its spikes at the south-west end and a coverage edge in the east panel; L3 F158 coadd cells, strip members circled'
  - src: findings/assets/roman-commissioning-stellar-stream-search-limits/coverage_edge.webp
    label: 'Second COSMOS colour group (RA 150.274, Dec +2.857): members hug the diagonal visit-footprint edge (white = no coverage in this coadd); a coverage-edge artefact, not a chain of stars'
  - src: findings/assets/roman-commissioning-stellar-stream-search-limits/dense_spikes.webp
    label: 'Strongest 1084 all-source peak (RA 264.436, Dec +73.708, S=119.2): a dense faint-galaxy concentration with bright-star spikes; most members are single-visit detections'
  - src: findings/assets/roman-commissioning-stellar-stream-search-limits/webp_maxima.webp
    label: 'Maximum strip score per field and sample: real (black) against block-rotated (red), locally jittered (blue) and colour-shuffled (green) controls; dashed line is the frozen nominal threshold S=6.5, which the clustered background exceeds in controls as well'
  crosshair: false
  fov_arcsec: 240
  survey: auto
  blink_surveys: []
  scale_label: panels are sky-cell-sized L3 coadd crops; see attached tables for strip parameters
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Searched samples (point-like, linked across filters/visits)
  value: '1049: 353,742 linked, 28,071 all / 11,486 colour; 1062: 1,338,573 linked, 137,132 / 84,262; 1084: 3,285,788 linked, 275,161 / 65,842'
  dim: 'point-like cuts (extended fraction, r50, fwhm, sharpness, S/N, magnitude) and colours frozen in the attached rules; colour = F062-F158 in 1049/1062 (-0.2 to 1.2), F106-F158 in 1084 (-0.2 to 0.8)'
- label: Real maxima vs block-rotated controls (10 per sample)
  value: 'all-source real 23.4 / 54.5 / 119.2 vs control maxima up to 33.2 / 99.7 / 120.5; colour real 46.9 / 48.2 / 32.5 vs up to 34.7 / 85.9 / 84.9'
  dim: 'only the 1049 colour maximum exceeds its controls, and it is the known cluster [KLI2012] 180; jitter controls (x5) reach at most 11.4 / 34.6 / 61.8 (all) and colour-shuffle controls (x5, colour sample) at most 28.7 / 50.8 / 44.0'
- label: Above-threshold peaks and pixel checks
  value: '1,518 candidate peaks (175+112, 250+167, 468+346) in 1,355 groups; top 3 groups per field/sample pixel-checked (18), all fail; catalogue diagnostics computed for every group'
  dim: 'failures are galaxy clusters, coverage/detector-gap edges, bright-star spikes and ends-heavy blobs; no detector column/row alignment in cell pixel coordinates for any top group'
- label: Injection recovery (catalogue level, into rotated controls)
  value: '1062 (L=12 arcmin): 0.50, 0.50, 0.50, 0.61 at 25/50/100/200 injected members; 1049 (L=24): 0.89, 0.56, 0.83, 0.94'
  dim: 'flat with injected density = chance association with background peaks; injected strips produce local S~9-42 at the true location, below the clustered-background maxima (~23-120), so faint streams cannot be isolated here'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP) and the Skydex index.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No stellar stream survives; sensitivity is chance-dominated against the clustered background
  plot:
    mode: line
    x_label: Injected members along the synthetic stream
    y_label: Fraction recovered at the frozen threshold (catalogue level)
    y_ref: 0.5
    series:
    - label: "EDFS 1062 (L=12 arcmin)"
      color: "#f47230"
      points:
      - [25, 0.500, 0.118]
      - [50, 0.500, 0.118]
      - [100, 0.500, 0.118]
      - [200, 0.611, 0.115]
    - label: "COSMOS 1049 (L=24 arcmin)"
      color: "#257de0"
      points:
      - [25, 0.889, 0.074]
      - [50, 0.556, 0.117]
      - [100, 0.833, 0.088]
      - [200, 0.944, 0.054]
reproduce:
  command: 'See attached code bundle and run_all.sh; it rebuilds the linked catalogues from the cached public L3 catalogues, then the samples, search, controls, injections, pixel panels and checks. Rules were frozen in the attached RULES.md before any line maxima were computed (dated amendments inside).'
  data_inputs: 'Public Roman bucket L3 sky-cell L4 catalogues and L3 coadd images (anonymous read-only, range requests; deleted after rendering); SIMBAD Harvard TAP cones; Skydex index via match.py'
---

## What was searched

Programs 1049 (COSMOS; F062/F158), 1062 (Euclid Deep Field South; F062-F184) and 1084 (PFAC; F087-F184 plus F158, no F062), using the cached public L3 sky-cell catalogues: detections linked across visits and filters within each sky cell (family-L cells only), then a point-like sample defined in advance by extended fraction (< 0.5), half-light radius (0.03-0.30 arcsec), FWHM (0.08-0.45 arcsec), sharpness (0.0-1.2), combined and single-visit S/N (>= 8) and magnitude (18.0 to 26.5, or 25.5 in the shallower 1049). A second, halo-colour sample keeps sources with -0.2 <= F062-F158 <= 1.2 (1049/1062) or -0.2 <= F106-F158 <= 0.8 (1084), both filters at S/N >= 5: the expected locus of blue-horizontal-branch through turnoff stars. The search statistic is a Hough-style strip count: lengths 6/12/24 arcmin, widths 0.6/1.2/2.4 arcmin, 12 angles, two strip-grid offsets, counts in 0.2-arcmin bins against a background from the two adjacent sideband slabs scaled by a footprint occupancy mask. The frozen candidate threshold is S >= 6.5 with N >= 20 and excess >= 15. The nominal number of correlated windows is of order 10^7 across the grid, so significance is calibrated by controls, not by the nominal Poisson tail: ten block-rotated catalogues per sample (4-arcmin blocks rotated independently, preserving clustering below block scale while destroying longer lines), five locally jittered catalogues (positions jittered by up to 1.5 arcmin), and, for the colour sample, five colour-shuffled catalogues.

## Real against controls

At the frozen threshold the searches return 175 (1049 all) / 112 (colour), 250 / 167 (1062) and 468 / 346 (1084) candidate peaks. Those counts mean little on their own, because the controls pass similar counts: block-rotated controls return 274-314 (1049 all), about 310-350 (1062) and about 465-500 (1084) candidates each. The maxima tell the same story. Real maxima are 23.4, 54.5 and 119.2 (all-source) against block-rotated maxima reaching 33.2, 99.7 and 120.5; colour-sample real maxima are 46.9, 48.2 and 32.5 against block-rotated maxima reaching 34.7, 85.9 and 84.9, jitter maxima at most 13.7, 34.6 and 17.0, and colour-shuffle maxima at most 28.7, 50.8 and 44.0. Only one real maximum, the 1049 colour peak at RA 149.996, Dec +2.579 (S = 46.9, N = 120 against a sideband expectation of 5.9), exceeds all of its controls. That strip follows the elongated known galaxy cluster [KLI2012] 180 (SIMBAD ClG at RA 150.032, Dec +2.561, with [GFT2019] Group 20332 nearby), so the one excess over controls is a known cluster, not a stream. In short, the point-like samples in these deep extragalactic fields are dominated by clustered faint galaxies, and the strip statistic responds to that clustering.

## Pixel verification

Above-threshold peaks group into 125 + 84 (1049), 218 + 166 (1062) and 423 + 339 (1084) distinct lines. Catalogue diagnostics (along-track uniformity, largest gap, multi-visit/multi-filter fractions, per-cell pixel-coordinate spreads, brightest member) were computed for every group; L3 F158 coadd panels were rendered and inspected for the top three groups per field and sample (18 groups, defined in a dated amendment to the rules after the searches and before any pixel work: the nominal threshold is far below the clustered-background maxima, so inspecting all 1,355 groups individually was not feasible within the stated scope, and no group is claimed on catalogue diagnostics alone). All 18 fail the pre-set pixel criteria, for these reasons:

- **Galaxy cluster / dense galaxy field (majority):** the strip passes through a cluster core or a filled overdense swath of faint galaxies (e.g. the 1062 colour groups, where members fill a solid rectangle of red circles, and the 1084 all-source groups at RA 264.44, Dec +73.71). No discrete chain of stars is visible.
- **Coverage / detector-gap edge:** in several groups the members hug a diagonal visit-footprint or detector-gap boundary (white, uncovered pixels in the coadd), e.g. the second 1049 colour group. The all-visit occupancy mask does not fully remove single-visit footprint edges.
- **Bright-star spikes:** saturated stars sit at strip ends or inside the strip, with catalogue members along diffraction-spike directions (1049 colour group 0 south-west end; 1084 colour groups, where the members are scattered around bright stars).
- **Ends-heavy blob:** along-track member fractions in the middle third are 0.0-0.36 for most top groups (a uniform stream would be near 1/3 in each third with counts concentrated nowhere), e.g. 1084 colour groups 0/1, where all 48 members lie in one end third.

No top group shows members at constant sky-cell pixel x or y (per-cell coordinate spreads are hundreds to thousands of pixels), so a detector column/row alignment is not seen in cell coordinates; the coverage-edge failures are visit-footprint geometry projected on the sky. The 1084 all-source top groups are mostly single-visit detections (multi-visit/multi-filter fraction 0.14-0.20), so a visit artefact cannot be excluded for them by persistence; they fail on the cluster/spike evidence regardless. Because no candidate is claimed, the latent-image test for single-visit sources is not applicable to any claim here; it is noted for the record that the members of the failing 1084 groups are dominated by single-visit detections.

## Known-object checks

SIMBAD cones (Harvard mirror TAP, query path confirmed on an M31 control cone, 2026-12-12) were run at the centre and both endpoints of the top three groups per field/sample, as was the Skydex index (`match.py`). The 1049 colour top strip matches the known cluster [KLI2012] 180 and [GFT2019] Group 20332 within its central cone; the second 1049 colour group is near [KLI2009] groups. No other top group has a SIMBAD stellar-stream, globular-cluster or dwarf-galaxy match in its cones (the 1062/1084 cones return only field galaxies/stars). Skydex matches within the search radii are unrelated point-source findings in the same fields (the index contains no stellar-stream entry; its proper-motion entries claim movers, not streams). Searches of other SIMBAD object types beyond the cone listings were not run.

## Sensitivity (injections)

Synthetic streams (uniform along-track, Gaussian across-track with sigma 0.15/0.35/0.8 arcmin, 25/50/100/200 members, six trials per configuration) were injected into block-rotated control catalogues and searched with the identical code: 144 trials in 1062 at length 12 arcmin and 144 in 1049 at length 24 arcmin (catalogue level only; injected positions carry no magnitudes or colours). Recovery at the frozen threshold is flat with injected density (1062: 0.50, 0.50, 0.50, 0.61 at 25/50/100/200 members; 1049: 0.89, 0.56, 0.83, 0.94): even the sparsest injections are "recovered" half the time, because with hundreds of background peaks above threshold, a random injected line often lies near one. The recovered peaks near true injected lines have S ~ 9-15 (1049) and ~17-42 (1062), below the clustered-background maxima of 23-120. The honest sensitivity statement is therefore negative in a specific way: this catalogue-level strip search, on these galaxy-dominated point-like samples, cannot isolate a stellar stream whose members do not dominate the local clustered background. No surface-density limit below that dominance level is claimed.

## What was not checked

- Pixel panels were inspected for the top three groups per field/sample only (see the dated scope amendment); the remaining 1,337 groups have catalogue diagnostics but no individual L3 inspection. Given that their scores lie within the control maxima distributions, they are not claimed either way beyond the calibrated non-detection.
- Injections are catalogue-level positions only (no pixel-level injection, no magnitude/colour model of stream stars); a stream of stars brighter than the sample limits, or a stream whose stars fail the point-like cuts (e.g. heavily blended), is outside this search's scope.
- A detector-space (L2) coordinate check was not run for any group; alignment was checked in sky-cell pixel coordinates and by coverage geometry in the L3 panels.
- SIMBAD checks are cone listings from one catalogue (Harvard TAP mirror); other stream catalogues (e.g. published Gaia stream lists) were not queried directly, beyond the SIMBAD types returned in the cones.
- Program 1084 colour coverage (F106+F158) covers only part of the field; the colour sample there is not whole-field.
- Reading of the trial factor: nominal windows number ~10^7 correlated trials; the control maxima are the calibration, and with 10-20 control realisations per sample the calibrated statement is only that no real maximum is an outlier beyond the 1049 colour case discussed above.

## Reproduce

The attached code bundle contains the linked-catalogue builder (from the cached public L3 catalogues), the frozen sample definitions, the strip search with its three control types, the injection script, the pixel-panel renderer and diagnostics, the SIMBAD/Skydex checks, the summary tables (all control maxima, all group diagnostics, the 18 pixel verdicts, injection recovery), the frozen rules file with dated amendments, and `run_all.sh` listing the commands in order. L3 coadd images were fetched by range request for the needed cells only and are not bundled; the pixel script re-fetches them the same way.
