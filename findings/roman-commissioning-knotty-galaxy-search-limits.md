---
id: roman-commissioning-knotty-galaxy-search-limits
name: Knotty-galaxy search limits in Roman deep fields
short_description: 'Clumpy-galaxy census in Roman deep fields: 0 clear multi-knot galaxies in frozen top-20 vs 1/30 controls'
claim: 'No clear multi-knot galaxy is found in the frozen top-20 (0/60); the single clear case (1 total) is in the 30 control galaxies and is a known COSMOS2015 galaxy at 0.26 arcsec (SIMBAD). Visual pixel inspection (decisive) of 9.96-arcsec L3 F158 (and F106 where present) stamps for the frozen top-20 bright extended galaxies per field in programs 1049, 1062 and 1084 (60 total) plus 10 random parent controls per field (30), selected by a frozen catalogue rank (brightness, size, segment fill, intermediate aperture growth) written before any stamp was viewed. Clear clumpy = at least two off-centre knots inside one envelope; double nuclei in common envelopes are classed merger_like (the PR741 morphology) and are not counted clumpy; resolved point-source overdensities between galaxies (the satclumps signal) are out of scope. Clumpy fractions by magnitude and colour are reported with Wilson intervals; colour is a redshift/age/dust proxy only and no redshift is claimed.'
claim_type: null-result
status: candidate
kind: knotty-galaxy-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-commissioning-knotty-galaxy-search-limits/kc-1049-03.webp
    label: 'Roman J095921.4+021324.6 (KC-1049-03): F158 and F106 where present/F106 (top bright stretch, bottom faint), 9.96 arcsec; red circle catalogue centroid'
  cutout_label: 'L3 sky-cell coadd cutouts, 9.96 arcsec across, north up and east left; red circle marks the catalogue centroid (radius 0.4 arcsec)'
  fov_arcsec: 9.96
  scale_label: '9.96 arcsec across (181 pixels at 0.055 arcsec)'
  figure: null
  figure_caption: null
coords:
  ra_deg: 149.839193
  dec_deg: 2.223512
  epoch_mjd: null
identifiers:
- Roman J095921.4+021324.6
- Roman WFI programs 1049, 1062 and 1084
summary_rows:
- label: Parent samples searched
  value: '14614 + 29643 + 81867 sources in programs 1049, 1062, 1084'
  dim: 'F158 AB 19-23, extended and resolved (semimajor >=0.35 arcsec), S/N>=15, at least 3 rows over at least 2 visits; frozen rank written before pixels'
- label: Pixel-inspected
  value: '90 targets (60 frozen top-20 + 30 controls); classes in tables.txt'
  dim: 'top-20 clumpy 0/60 (0.0%, Wilson 0.0-6.0%) against controls 1/30 (3.3%, 0.6-16.7%)'
- label: Per-field top-20 classes
  value: '1049 top ambiguous_knot=1, merger_like=1, smooth=15, artefact=3; 1062 top ambiguous_knot=2, merger_like=2, smooth=14, artefact=2; 1084 top smooth=1, artefact=19'
  dim: 'controls per field in tables.txt; ambiguous_knot reported separately and not in headline clumpy'
- label: Known-object checks
  value: 'SIMBAD and Skydex cones for every clear case (see tables.txt)'
  dim: 'SIMBAD Harvard TAP with must-return control; Skydex via match.py only; PR741/satclumps overlap checked at 10 arcsec'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Clumpy-galaxy census in Roman deep fields: 0 clear multi-knot galaxies in frozen top-20 vs 1/30 controls'
  plot:
    mode: line
    x_label: Roman program (1049 COSMOS, 1062 EDFS/HLTDS, 1084 PFAC)
    y_label: Fraction clear clumpy among inspected stamps
    y_ref: 0.1
    series:
    - label: "Frozen top-20"
      color: "#257de0"
      points:
      - [1049, 0.000, 0.0]
      - [1062, 0.000, 0.0]
      - [1084, 0.000, 0.0]
    - label: "Random bulk controls (10 per field)"
      color: "#f47230"
      points:
      - [1049, 0.100, 0.0]
      - [1062, 0.000, 0.0]
      - [1084, 0.000, 0.0]
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; 01_build_parent.py, 02_stamps.py, 04_inject_sheets.py and 05_summary.py rebuild the ranking, stamps, injections and classifications table from the public bucket catalogues.'
  data_inputs: 'Public Roman bucket L3 sky-cell L4 catalogues (cached read-only in the source repository) and L3 coadd images by anonymous range requests; SIMBAD Harvard TAP cones; Skydex index via match.py'
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South / HLTDS) and 1084 (PFAC deep field). Parent per field: consolidated F158 sources (0.5-arcsec grid) with AB 19.0-23.0, aperture S/N at least 15, pipeline-extended, semimajor at least 0.35 arcsec and half-light radius at least 0.20 arcsec, ellipticity at most 0.90, PSF-flag clean, at least 3 rows over at least 2 visits: 14614 (1049), 29643 (1062) and 81867 (1084) galaxies. Image flags were not used as a cut.

Frozen rank (written 2026-12-12 before any cutout was viewed; the catalogue schema has no direct substructure column): equal-weight per-field percentile sum of brightness (-m158), log semimajor, log segment fill area/(pi*a*b) clipped to 0.3-30 (amendment A1 in the rules file), and log intermediate aperture growth (aper04/aper02) clipped to -0.3..1.0 dex. Top 20 per field (2-arcsec greedy separation) plus 10 random parent controls per field (seed 20261212, excluding top-20 neighbourhoods), all inspected identically. Colours m062-m158 (or m106-m158 where F062 is absent) and m106-m158 come from the same cached catalogues on the same grid; no redshift exists in these catalogues and none is claimed — colour bins are a descriptive redshift/age/dust proxy only (summary in tables.txt).

## Visual classes and counts

Stamps are blind to rank/magnitude/colour (codes only, shuffled). `clumpy`: at least two distinct off-centre knots inside one envelope, in F158 and not contradicted by F106. `ambiguous_knot`: one off-centre knot or lumpy light without two separable knots. `merger_like`: two comparable nuclei in a common envelope or tidal bridge — the merging-galaxy morphology published for these fields (PR741) — counted separately, never as clumpy. `smooth`, and `artefact` (spikes/trails/edges/superpositions). An overdensity of separate catalogued point sources with no central galaxy (the satclumps signal) is out of scope here.

Top-20: 1049 ambiguous_knot=1, merger_like=1, smooth=15, artefact=3; 1062 ambiguous_knot=2, merger_like=2, smooth=14, artefact=2; 1084 smooth=1, artefact=19. Controls: 1049 clumpy=1, ambiguous_knot=2, smooth=7; 1062 ambiguous_knot=3, smooth=6, artefact=1; 1084 ambiguous_knot=1, merger_like=1, smooth=3, artefact=5. Headline clear-clumpy: top-20 0/60 (0.0%, 95% Wilson CI 0.0-6.0%) against controls 1/30 (3.3%, CI 0.6-16.7%). Clumpy-plus-ambiguous rates and the magnitude/colour-bin tables are in tables.txt (summary.txt); with 60+30 stamps these bins are indicative only, and the top-20 is brightness/size selected by construction, so a magnitude trend inside the inspected sample is not a population trend.

## The clear cases

- **Roman J095921.4+021324.6** (KC-1049-03, control sample, rank 11614; RA 149.839193, Dec +2.223512): F158 AB 21.56, C_blue missing (none), semimajor 0.47 arcsec, fill 5.82, growth04 2.50; 2 F158 + 0 F106 visit coadds, A=0.65 S=0.20. centre plus W and E off-centre knots at bright stretch (zoom)

The single clear case (KC-1049-03) is the known COSMOS2015 galaxy 608667 at 0.26 arcsec in SIMBAD (12 COSMOS2015 galaxies lie within 10 arcsec); the knotty morphology in the Roman stamp is the measurement reported here, not a new galaxy. For each case the stamp visit counts are tabulated; every highlighted case rests on multi-visit coadds or is downgraded per the frozen latent rule (any single-visit highlight would need the predecessor-exposure latent test — stated in tables.txt where applicable). SIMBAD (Harvard TAP, must-return control first) and Skydex (match.py, no rebuild) 10-arcsec cones, plus PR741/satclumps overlap, are in tables.txt; matches are reported as known, non-matches mean no match in those catalogues only.

## Controls, injections and pixel statistics

The 30 controls are the false/field rate under identical inspection. Asymmetry A and clumpiness S (characterisation only; pixels/visual class decisive) are tabulated per stamp, with the mirrored-stamp sanity check. Two synthetic knots (0.35x peak, FWHM 0.18 arcsec, offsets +0.6/+0.3 and -0.5/-0.4 arcsec) were injected into every control stamp: the A/S response and a blind visual recovery rate on the shuffled injected sheets are in tables.txt. This measures detectability of bright knots in these stamps, not a population completeness.

## What was not checked

- No redshifts; colour is not a redshift. No environment or star-formation-rate measurement.
- Fainter/smaller galaxies below the parent cuts, and fields other than 1049/1062/1084, were not inspected beyond the 30 controls.
- External catalogues beyond SIMBAD + Skydex index (e.g. VizieR/NED) were not queried by the measurement agent.
- Knots below the stamp contrast/visual thresholds, and single-knot (ambiguous) systems, are not counted in the headline fraction.

## Reproduce

Attached code bundle: parent builder and frozen ranking, stamp renderer (range-request L3 coadds, nothing bulky retained), knot-injection sheets, summary, SIMBAD/Skydex checks, entry generator, the frozen rules file, and output tables (all classifications with pixel statistics, colours, injections and known-object checks). `run_all.sh` lists the commands in order.
