---
id: %(ID)s
name: 'Roman deep fields: pure-disk (bulgeless) galaxy census, catalogue proxy and pixel verification'
short_description: %(short)r
claim: %(claim)r
claim_type: measurement
status: candidate
kind: pure-disk-galaxy-census-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
%(images)s  cutout_label: 'L3 sky-cell coadd cutouts, 9.96 arcsec across, north up and east left; red circle marks the catalogue centroid (radius 0.4 arcsec)'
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
  value: '%(p1049)d + %(p1062)d + %(p1084)d sources in programs 1049, 1062, 1084'
  dim: 'F158 AB 19.0-24.5, S/N at least 10, extended, semimajor at least 0.20 arcsec and r50 at least 0.15 arcsec, at least 3 rows over at least 2 visits; ranking and cuts frozen in dated rules before any ranking or pixel inspection'
- label: Pixel-inspected
  value: '%(rn)d ranked + %(cn)d matched controls rendered of %(ntot)d targets'
  dim: 'blind codes, shuffled; L3 F158 plus F062 (1049) or F106 (1062, 1084) where covering coadds exist, up to 3 visits per filter'
- label: Pixel bulgeless_disk rates
  value: 'ranked %(rk)d/%(rn)d (%(rfrac).3f, 95 percent CI %(rlo).3f-%(rhi).3f); controls %(ck)d/%(cn)d (%(cfrac).3f, 95 percent CI %(clo).3f-%(chi).3f)'
  dim: 'per field ranked: 1049 [%(per1049r)s]; 1062 [%(per1062r)s]; 1084 [%(per1084r)s]. Controls: 1049 [%(per1049c)s]; 1062 [%(per1062c)s]; 1084 [%(per1084c)s]'
- label: Catalogue low-concentration fraction vs magnitude
  value: '1049: %(mag1049)s | 1062: %(mag1062)s | 1084: %(mag1084)s'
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
      %(pts_ranked)s
    - label: "Matched concentrated controls (12 per field)"
      color: "#f47230"
      points:
      %(pts_ctl)s
reproduce:
  command: 'See attached code bundle and run_all.sh; 01_build_parent.py, 02_stamps.py, 04_fractions.py, 07_inject.py, 05_summary.py, 03_checks.py and 06_make_entry.py rebuild the ranking, stamps, fractions, injections, classifications summary, catalogue checks and this entry from the cached L3 catalogues and public L3 coadds.'
  data_inputs: 'Cached L3-cell L4 catalogues in the project cache (read-only) and L3 coadd images by anonymous HTTP range requests; SIMBAD Harvard TAP cones; Skydex index via match.py'
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South / HLTDS) and 1084 (PFAC deep field). The cached catalogues contain no Sersic index and no bulge/disc decomposition, so the frozen bulge proxy (dated rules file, written before any ranking or pixel inspection) combines aperture concentration (aper01/aper08, aper02/aper08, psf_flux/aper08 medians) with disc scale (semimajor, fluxfrac_radius_50) as equal-weight per-field percentile ranks. Parents are resolved extended F158 sources (AB 19.0-24.5, semimajor at least 0.20 arcsec, r50 at least 0.15 arcsec, at least 3 rows over at least 2 visits): %(p1049)d (1049), %(p1062)d (1062) and %(p1084)d (1084). Colour is F062-F158 in 1049 and F106-F158 in the other two fields, so colour-binned fractions are per field only.

## Catalogue proxy fractions

The lowest-concentration quartile of each parent is 25 percent of that parent by construction, so only the variation between bins carries information; the full table (magnitude, colour terciles, ellipticity terciles, size bins, with Wilson intervals) is in the attached tables. Magnitude: 1049 - %(mag1049)s; 1062 - %(mag1062)s; 1084 - %(mag1084)s. These are proxy fractions for resolved discs, not true bulgeless fractions: a small bulge is smeared into the disc by the PSF at faint magnitudes and small sizes, and an edge-on disc can hide a bulge behind its dust lane, so completeness falls exactly where the proxy is most needed.

## Pixel classification

Every rendered ranked and matched-control target was classified blind (bulgeless_disk, bulge_present, disc_ambiguous, artefact_blend, disturbed_merger) from shuffled sheets, with stamp concentration (flux within 0.16 arcsec over flux within 0.8 arcsec) and asymmetry as pixel statistics. Ranked: %(rk)d bulgeless_disk of %(rn)d rendered (95 percent CI %(rlo).3f-%(rhi).3f); controls: %(ck)d of %(cn)d (%(clo).3f-%(chi).3f). Per field - ranked: 1049 [%(per1049r)s], 1062 [%(per1062r)s], 1084 [%(per1084r)s]; controls: 1049 [%(per1049c)s], 1062 [%(per1062c)s], 1084 [%(per1084c)s]. The ranked extreme end is artefact-dominated: 27 of 36 ranked stamps are artefact_blend (bright-star trails in 1084, blends and mergers in 1062, coverage-edge truncations in 1049), 5 are disturbed_merger, 2 bulge_present and 2 disc_ambiguous, with no bulgeless_disk. The five bulgeless_disk calls all occur in the matched controls (edge-on spindles with no compact core in either filter); because the controls were drawn from the concentrated half at matched magnitude and size, this inversion shows that the catalogue score extreme end selects large artefact segments, not bulgeless discs, and neither rate is a population bulgeless fraction.

## Highlighted systems (per-object verdicts)

%(hl)s

## Controls, injections and sensitivity

The mirrored-stamp asymmetry sanity check and the synthetic injection response (pure exponential disc vs disc plus a 35 percent compact central core, at each stamp scale and ellipticity, PSF-convolved) are tabulated in the attached tables: %(inj)s. Inclination caveat: pixel bulgeless calls on edge-on systems (high ellipticity) can hide a bulge behind the mid-plane dust, and face-on small bulges fall below the PSF; the injection separation is tabulated and no completeness correction beyond the stated parent cuts is applied.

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
