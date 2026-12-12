---
id: roman-commissioning-pure-disk-galaxy-census-limits
name: 'Roman deep fields: pure-disk (bulgeless) galaxy census, catalogue proxy and pixel verification'
short_description: 'Pure-disk (bulgeless) fraction in Roman deep fields: catalogue proxy vs magnitude/colour plus blind pixel census'
claim: 'A frozen catalogue concentration-plus-size ranking of resolved extended F158 sources in Roman deep fields 1049, 1062 and 1084 (parents 41304 + 92863 + 233584; AB 19.0-24.5, semimajor at least 0.20 arcsec), followed by blind pixel inspection of the top 12 ranked bulgeless-proxy sources per field (36) and 36 magnitude-and-size-matched concentrated controls in multi-visit L3 F158 and a second filter, finds 0/36 ranked sources pixel-classified bulgeless_disk against 5/36 in controls. The catalogue low-concentration-quartile fraction (25 percent of each parent by construction) varies with magnitude, colour and ellipticity as tabulated; it is a proxy fraction for resolved discs only, biased by inclination and by PSF smearing of small central excesses, and is not a true bulgeless fraction. Per-object verdicts for every highlighted bulgeless_disk system, with SIMBAD and Skydex checks, are tabulated.'
claim_type: measurement
status: candidate
kind: pure-disk-galaxy-census-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-commissioning-pure-disk-galaxy-census-limits/ex-1084-01.webp
    label: 'EX-1084-01 (program 1084, control subset): pixel-classified bulgeless_disk; smooth extended disc with no compact central excess in F158 and the second filter; RA 264.512024 Dec +73.028842, F158 AB 19.50'
  - src: findings/assets/roman-commissioning-pure-disk-galaxy-census-limits/ex-1084-17.webp
    label: 'EX-1084-17 (program 1084, control subset): pixel-classified bulgeless_disk; smooth extended disc with no compact central excess in F158 and the second filter; RA 265.370768 Dec +72.892188, F158 AB 19.56'
  - src: findings/assets/roman-commissioning-pure-disk-galaxy-census-limits/ex-1049-04.webp
    label: 'EX-1049-04 (program 1049, control subset): pixel-classified bulgeless_disk; smooth extended disc with no compact central excess in F158 and the second filter; RA 150.419289 Dec +2.511203, F158 AB 19.73'
  - src: findings/assets/roman-commissioning-pure-disk-galaxy-census-limits/ex-1062-16.webp
    label: 'EX-1062-16 (program 1062, control subset): pixel-classified bulgeless_disk; smooth extended disc with no compact central excess in F158 and the second filter; RA 58.994398 Dec -49.608719, F158 AB 19.84'
  - src: findings/assets/roman-commissioning-pure-disk-galaxy-census-limits/ex-1062-03.webp
    label: 'EX-1062-03 (program 1062, control subset): pixel-classified bulgeless_disk; smooth extended disc with no compact central excess in F158 and the second filter; RA 59.036193 Dec -48.835357, F158 AB 20.06'
  cutout_label: 'L3 sky-cell coadd cutouts, 9.96 arcsec across, north up and east left; red circle marks the catalogue centroid (radius 0.4 arcsec)'
  fov_arcsec: 9.96
  scale_label: '9.96 arcsec across (181 pixels at 0.055 arcsec)'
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
- label: Parent samples searched
  value: '41304 + 92863 + 233584 sources in programs 1049, 1062, 1084'
  dim: 'F158 AB 19.0-24.5, S/N at least 10, extended, semimajor at least 0.20 arcsec and r50 at least 0.15 arcsec, at least 3 rows over at least 2 visits; ranking and cuts frozen in dated rules before any ranking or pixel inspection'
- label: Pixel-inspected
  value: '36 ranked + 36 matched controls rendered of 72 targets'
  dim: 'blind codes, shuffled; L3 F158 plus F062 (1049) or F106 (1062, 1084) where covering coadds exist, up to 3 visits per filter'
- label: Pixel bulgeless_disk rates
  value: 'ranked 0/36 (0.000, 95 percent CI 0.000-0.096); controls 5/36 (0.139, 95 percent CI 0.061-0.287)'
  dim: 'per field ranked: 1049 [artefact_blend 8, bulge_present 2, disc_ambiguous 2]; 1062 [artefact_blend 7, disturbed_merger 5]; 1084 [artefact_blend 12]. Controls: 1049 [bulge_present 10, bulgeless_disk 1, disc_ambiguous 1]; 1062 [artefact_blend 2, bulge_present 1, bulgeless_disk 2, disc_ambiguous 7]; 1084 [artefact_blend 8, bulgeless_disk 2, disc_ambiguous 2]'
- label: Catalogue low-concentration fraction vs magnitude
  value: '1049: 19-21 0.295 (n=9659); 21-22 0.311 (n=12254); 22-23 0.213 (n=15336); 23-24.5 0.099 (n=4055) | 1062: 19-21 0.387 (n=8578); 21-22 0.366 (n=12309); 22-23 0.300 (n=23194); 23-24.5 0.173 (n=48782) | 1084: 19-21 0.482 (n=21793); 21-22 0.392 (n=28289); 22-23 0.295 (n=55226); 23-24.5 0.160 (n=128276)'
  dim: 'fraction in the lowest-concentration quartile of each field parent (25 percent overall by construction); bin variation only is information'
- label: Known-object checks
  value: 'SIMBAD and Skydex cones tabulated for every highlighted bulgeless_disk system; failures recorded as not checked'
  dim: 'SIMBAD Harvard TAP with a must-return control cone through the same code path; Skydex via match.py only, no index rebuild'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Pixel-verified bulgeless fraction in the ranked subset vs matched concentrated controls, per field'
  plot:
    mode: line
    x_label: Roman program (1049 COSMOS, 1062 EDFS/HLTDS, 1084 PFAC)
    y_label: Fraction pixel-classified bulgeless_disk
    y_ref: 0.25
    series:
    - label: "Frozen ranked subset (12 per field)"
      color: "#257de0"
      points:
      - [1049, 0.000, 0.0]
      - [1062, 0.000, 0.0]
      - [1084, 0.000, 0.0]
    - label: "Matched concentrated controls (12 per field)"
      color: "#f47230"
      points:
      - [1049, 0.083, 0.0]
      - [1062, 0.167, 0.0]
      - [1084, 0.167, 0.0]
reproduce:
  command: 'See attached code bundle and run_all.sh; 01_build_parent.py, 02_stamps.py, 04_fractions.py, 07_inject.py, 05_summary.py, 03_checks.py and 06_make_entry.py rebuild the ranking, stamps, fractions, injections, classifications summary, catalogue checks and this entry from the cached L3 catalogues and public L3 coadds.'
  data_inputs: 'Cached L3-cell L4 catalogues in the project cache (read-only) and L3 coadd images by anonymous HTTP range requests; SIMBAD Harvard TAP cones; Skydex index via match.py'
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South / HLTDS) and 1084 (PFAC deep field). The cached catalogues contain no Sersic index and no bulge/disc decomposition, so the frozen bulge proxy (dated rules file, written before any ranking or pixel inspection) combines aperture concentration (aper01/aper08, aper02/aper08, psf_flux/aper08 medians) with disc scale (semimajor, fluxfrac_radius_50) as equal-weight per-field percentile ranks. Parents are resolved extended F158 sources (AB 19.0-24.5, semimajor at least 0.20 arcsec, r50 at least 0.15 arcsec, at least 3 rows over at least 2 visits): 41304 (1049), 92863 (1062) and 233584 (1084). Colour is F062-F158 in 1049 and F106-F158 in the other two fields, so colour-binned fractions are per field only.

## Catalogue proxy fractions

The lowest-concentration quartile of each parent is 25 percent of that parent by construction, so only the variation between bins carries information; the full table (magnitude, colour terciles, ellipticity terciles, size bins, with Wilson intervals) is in the attached tables. Magnitude: 1049 - 19-21 0.295 (n=9659); 21-22 0.311 (n=12254); 22-23 0.213 (n=15336); 23-24.5 0.099 (n=4055); 1062 - 19-21 0.387 (n=8578); 21-22 0.366 (n=12309); 22-23 0.300 (n=23194); 23-24.5 0.173 (n=48782); 1084 - 19-21 0.482 (n=21793); 21-22 0.392 (n=28289); 22-23 0.295 (n=55226); 23-24.5 0.160 (n=128276). These are proxy fractions for resolved discs, not true bulgeless fractions: a small bulge is smeared into the disc by the PSF at faint magnitudes and small sizes, and an edge-on disc can hide a bulge behind its dust lane, so completeness falls exactly where the proxy is most needed.

## Pixel classification

Every rendered ranked and matched-control target was classified blind (bulgeless_disk, bulge_present, disc_ambiguous, artefact_blend, disturbed_merger) from shuffled sheets, with stamp concentration (flux within 0.16 arcsec over flux within 0.8 arcsec) and asymmetry as pixel statistics. Ranked: 0 bulgeless_disk of 36 rendered (95 percent CI 0.000-0.096); controls: 5 of 36 (0.061-0.287). Per field - ranked: 1049 [artefact_blend 8, bulge_present 2, disc_ambiguous 2], 1062 [artefact_blend 7, disturbed_merger 5], 1084 [artefact_blend 12]; controls: 1049 [bulge_present 10, bulgeless_disk 1, disc_ambiguous 1], 1062 [artefact_blend 2, bulge_present 1, bulgeless_disk 2, disc_ambiguous 7], 1084 [artefact_blend 8, bulgeless_disk 2, disc_ambiguous 2]. The ranked extreme end is artefact-dominated: 27 of 36 ranked stamps are artefact_blend (bright-star trails in 1084, blends and mergers in 1062, coverage-edge truncations in 1049), 5 are disturbed_merger, 2 bulge_present and 2 disc_ambiguous, with no bulgeless_disk. The five bulgeless_disk calls all occur in the matched controls (edge-on spindles with no compact core in either filter); because the controls were drawn from the concentrated half at matched magnitude and size, this inversion shows that the catalogue score extreme end selects large artefact segments, not bulgeless discs, and neither rate is a population bulgeless fraction.

## Highlighted systems (per-object verdicts)

- **EX-1049-04** (1049, control subset; RA 150.419289, Dec +2.511203): F158 AB 19.73, colour 1.70, semimajor 0.84 arcsec, r50 0.56 arcsec, ellipticity 0.76, catalogue C01 0.087, stamp Cpix16 0.180, asymmetry 0.27, from 2 F158 and 2 second-filter visit coadds. Thin vertical edge-on spindle uniform in F158; F062 knot is elongated along the disc with no round compact core; edge-on bulge hiding not excluded Catalogue check: 14 SIMBAD galaxies within 10 arcsec (COSMOS2015/COSMOS2020; see tables) - a catalogued galaxy; not new.
- **EX-1062-03** (1062, control subset; RA 59.036193, Dec -48.835357): F158 AB 20.06, colour 0.82, semimajor 1.05 arcsec, r50 0.55 arcsec, ellipticity 0.73, catalogue C01 0.100, stamp Cpix16 0.203, asymmetry 0.22, from 2 F158 and 2 second-filter visit coadds. Thin edge-on spindle uniform in F158 and F106 with no round compact central core in either filter; edge-on bulge hiding not excluded
- **EX-1062-16** (1062, control subset; RA 58.994398, Dec -49.608719): F158 AB 19.84, colour 0.77, semimajor 1.09 arcsec, r50 0.67 arcsec, ellipticity 0.63, catalogue C01 0.100, stamp Cpix16 0.202, asymmetry 0.23, from 3 F158 and 3 second-filter visit coadds. Horizontal edge-on spindle uniform in F158 and F106 with no round compact central core; edge-on bulge hiding not excluded
- **EX-1084-01** (1084, control subset; RA 264.512024, Dec +73.028842): F158 AB 19.50, colour 0.82, semimajor 1.37 arcsec, r50 0.90 arcsec, ellipticity 0.71, catalogue C01 0.081, stamp Cpix16 0.164, asymmetry 0.19, from 3 F158 and 3 second-filter visit coadds. Inclined edge-on spindle uniform in F158 and F106 with no round compact central core in either filter; inclined/edge-on bulge hiding not excluded
- **EX-1084-17** (1084, control subset; RA 265.370768, Dec +72.892188): F158 AB 19.56, colour 0.74, semimajor 1.40 arcsec, r50 0.87 arcsec, ellipticity 0.73, catalogue C01 0.064, stamp Cpix16 0.136, asymmetry 0.15, from 3 F158 and 2 second-filter visit coadds. Large edge-on spindle uniform in F158 and F106 with no distinct round compact core; a separate oval sits above; edge-on bulge hiding not excluded Catalogue check: no SIMBAD match within 10 arcsec but a Skydex table match at 0.06 arcsec to roman-j173416p731800-lens-candidate graded_1084.csv row 9 - already in a published lens-candidate table; not new.

## Controls, injections and sensitivity

The mirrored-stamp asymmetry sanity check and the synthetic injection response (pure exponential disc vs disc plus a 35 percent compact central core, at each stamp scale and ellipticity, PSF-convolved) are tabulated in the attached tables: disc_plus_core n=72 Cpix16 med=0.316 q16-q84=0.029-0.377 Cpix40 med=0.721; pure_disc n=72 Cpix16 med=0.087 q16-q84=0.047-0.131 Cpix40 med=0.434; pure_disc on control stamps: Cpix16 med=0.119 real med=0.178; pure_disc on ranked stamps: Cpix16 med=0.073 real med=0.018; pure below core-median Cpix16: 1.00 ; core above pure-median: 0.68. Inclination caveat: pixel bulgeless calls on edge-on systems (high ellipticity) can hide a bulge behind the mid-plane dust, and face-on small bulges fall below the PSF; the injection separation is tabulated and no completeness correction beyond the stated parent cuts is applied.

## Known-object checks

SIMBAD (Harvard TAP, must-return control cone through the same code path first) and Skydex index cones via match.py at 10 arcsec were run for every highlighted bulgeless_disk system; the full log is attached and any failure is recorded there as not checked. A highlighted system matching a known galaxy or Skydex entry within 10 arcsec is reported as known in the table, not as a new system. No new-object claim is made for any system in this census.

## Latent-image statement

Stamps rest on multi-visit L3 coadds (visit counts per stamp are tabulated). Where a highlighted system rests on a single visit, the latent-image test is required and its outcome is stated in the check log; multi-visit coadd morphology does not rest on a single exposure.

## What was not checked

- Sources outside the parent cuts (fainter than AB 24.5, semimajor below 0.20 arcsec or r50 below 0.15 arcsec): a bulge cannot be separated from the disc at that resolution, so no bulgeless fraction is quoted there.
- True bulge/disc decompositions (no Sersic or two-component fit is in the catalogues, and none was fitted here); NED and VizieR (SIMBAD and Skydex only); redshifts (none in the catalogues used).
- Any system whose stamp, second filter, SIMBAD cone or Skydex cone failed: recorded as not checked in the attached tables, with the reason.

## Reproduce

The attached bundle has the parent builder/ranker, stamp renderer, fraction and injection scripts, the classification summary, the catalogue-check script, this entry generator, the dated frozen rules, and the output tables (all classifications with pixel statistics, proxy fractions, injections and catalogue checks). `run_all.sh` lists the commands in order.
