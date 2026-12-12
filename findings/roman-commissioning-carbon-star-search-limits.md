---
id: roman-commissioning-carbon-star-search-limits
name: "Roman commissioning fields: carbon-star colour search and its limits"
short_description: "Very red point sources in Roman 1062/1084/1049: no excess over controls; limits stated"
claim: "A search for foreground carbon-star candidates (very red point sources with F087-F158 at least 1.30 mag and F106-F158 at least 0.70 mag, F158-F184 between -0.50 and 0.65 mag; 1049 single-colour F062-F158 at least 3.0 mag) in Roman commissioning fields 1062, 1084 and 1049 finds no population in excess of magnitude-matched colour-shuffled controls (1062: 23 real vs 3424+-61 shuffled; 1084: 134 vs 699+-22; 1049: 598 vs 1561+-29). No SIMBAD carbon star lies inside any footprint, so in-field known-object recovery is 0/0 and not measurable; synthetic blackbody injections recover cool (T at most 2200 K) carbon-star colours in 1062/1084 and fail for warm 3500 K sources by design. Pixel-passed sources, where any, are listed in the attached tables with their catalogue checks and are not claimed as a new population. Carbon-star and late-M/L dwarf broad-band colours are not separated by these bands alone."
claim_type: null-result
status: candidate
kind: carbon-star-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-carbon-star-search-limits/example_1062_057m50x48y62_250.webp
    label: "Program 1062 example cutout 1062_057m50x48y62_250 in the colour filters, cross at catalogue position; verdict in tables"
  - src: findings/assets/roman-commissioning-carbon-star-search-limits/example_1084_261p72x32y67_273.webp
    label: "Program 1084 example cutout 1084_261p72x32y67_273 in the colour filters, cross at catalogue position; verdict in tables"
  - src: findings/assets/roman-commissioning-carbon-star-search-limits/example_1049_149p03x27y40_93.webp
    label: "Program 1049 example cutout 1049_149p03x27y40_93 in the colour filters, cross at catalogue position; verdict in tables"
  - src: findings/assets/roman-commissioning-carbon-star-search-limits/funnel_controls.webp
    label: "Attached figure funnel_controls.webp"
  - src: findings/assets/roman-commissioning-carbon-star-search-limits/colour_colour.webp
    label: "Attached figure colour_colour.webp"
  - src: findings/assets/roman-commissioning-carbon-star-search-limits/injection_recovery.webp
    label: "Attached figure injection_recovery.webp"
  - src: findings/assets/roman-commissioning-carbon-star-search-limits/colours_hist.webp
    label: "Attached figure colours_hist.webp"
  crosshair: false
  fov_arcsec: 6.1
  survey: auto
  figure: findings/assets/roman-commissioning-carbon-star-search-limits/funnel_controls.webp
  figure_caption: "Frozen-cut counts per field: real against magnitude-matched colour-shuffled (x20) and blue-mirror controls (log scale)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Searched (stacked sources)
  value: "2,503,208 (1062), 5,054,785 (1084), 589,695 (1049)"
  dim: "L3 sky-cell L4 catalogues stacked over visits, at least 100 px from cell edges"
- label: Frozen-cut passers (real / shuffled / mirror)
  value: "1062: 23 / 3424+-61 / 1; 1084: 134 / 699+-22 / 0; 1049: 598 / 1561+-29 / 22"
  dim: "Very red point-like colours with F158-F184 window; 1049 single colour, reported separately"
- label: Positive control
  value: "In-field SIMBAD carbon stars: 0 (0/0, not measurable); synthetic T<=2200 K recovered in 1062/1084, 3500 K not recovered"
  dim: "SIMBAD cones with IRC+10216 and 3C 273 controls; injections through colour cuts only"
- label: Pixel verification
  value: "1062: 18/23; 1084: 6/134; 1049: 95/250"
  dim: "L3 cutouts in all colour filters; 1049 on frozen top-250 ranked subset (598 passers)"
- label: Known-object checks
  value: "SIMBAD/NED cones run on pixel passers; see known_matches table (rows=115)"
  dim: "SIMBAD/NED TAP with controls, Gaia DR3 cached boxes with fresh control, Skydex index without rebuild; failures are not checked in tables"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP), NED (TAP), Gaia DR3 (ESA TAP)."
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release
reproduce:
  command: "See attached code bundle and run_all.sh (load-gated, one worker)."
  data_inputs: "Public Roman bucket L3 sky-cell L4 catalogues and L3 coadd images (anonymous read-only); SIMBAD, NED and Gaia TAP read-only; Skydex index read-only"
---

## What was searched

Programs 1062 (EDFS; F062 to F184), 1084 (PFAC; F087 to F184) and 1049 (COSMOS; F062 and F158 only) from the public L3 sky-cell L4 catalogues stacked over visits (2,503,208 + 5,054,785 + 589,695 sources). Rules were frozen in a dated file before any carbon selection was run, including an audit of the pre-existing stellar-locus calibration (bright point-like parent sample with no colour cut; aggregate tail percentiles were seen, no individual candidate was listed). The frozen conditions are: stacked S/N at least 10 in F158 (and at least 5 in F087, F106 and F184 for 1062/1084); F158 AB 17.5 to 24.0; point-like F158 shapes; neighbour and bright-star artefact cuts; and the carbon redness window F087-F158 at least 1.30 mag together with F106-F158 at least 0.70 mag (capped at 2.0), each at least 3 sigma, with F158-F184 between -0.50 and 0.65 mag. The F158-F184 upper bound is the boundary with the red-compact search, which requires F158-F184 at least 0.80 mag; in 1062/1084 there is no overlap with that search within 2 arcsec (verified), while 1049 overlaps it as expected for a single-colour field and is reported separately. Candidates must be detected in the blue-side filters, unlike high-redshift dropouts.

## Real against controls

Frozen-cut counts are below the magnitude-matched colour-shuffled controls in every field (see summary rows and funnel figure). The selection does not isolate a foreground carbon-star population above the red tail of ordinary sources (compact galaxies, cool dwarfs, catalogue mismatches). Looser near-miss counts do not create candidates.

## Positive control

No SIMBAD carbon star lies inside any footprint, so known-object recovery in-field is 0/0 and not measurable. Synthetic blackbody injections through the colour cuts recover T at most 2200 K colours in 1062/1084 at all tested reddenings, 2500 K only with Av at least 1, 2800 to 3000 K only at Av=3, and 3500 K not at all; in 1049 recovery is high at F158=20 mag for most cool colours and falls at 22 mag. Completeness beyond this test is not claimed.

## Pixel verification, latent test, and known checks

Pixel verdicts: 1062 18/23 pass, 1084 6/134 pass, 1049 subset 95/250 pass (majority of failures are P1 compactness/centring/growth). Epochs: 1062 passers rest on a single date each (MJD 61312 or 61324, one visit set in six filters) and pass the adapted predecessor-visit latent test (no bright AB<=17.5 predecessor within 6 cell px; sky-cell products carry no detector id, so the full same-detector test is not applicable to L3 stacks). 1084 passers are seen on 6 to 10 distinct dates and 1049 passers on 2 dates (19 d apart, except 3 single-date rows), so the latent test is not applicable to them. Known-object checks on the 115 merged pixel-pass rows: in 1049 every passer matches a SIMBAD COSMOS2015 galaxy within 10 arcsec (85 within 2 arcsec, redshifts mostly 0.6 to 1.6; NED agrees for 89 within 2 arcsec) and none is a carbon candidate. In 1062 (18 passers) and 1084 (6 passers) there is no SIMBAD or NED match within 2 arcsec (NED WISEA counterparts at 5 to 10 arcsec for 7 in 1062 and 1 in 1084, no redshift), no Gaia DR3 match within 5 arcsec for any passer in any field (median nearest Gaia separation 18 to 32 arcsec, similar for +60 arcsec shifted positions), and no Skydex index match within 2 arcsec (nearest 2.8 arcsec). Shifted SIMBAD cones (+60 arcsec) return zero rows for the 1062/1084 passers, as expected in sparse fields. Pixel verdict counts by field: 1062: 18/23; 1084: 6/134; 1049: 95/250. Full per-candidate verdicts, epoch counts, latent outcomes, SIMBAD/NED/Gaia matches and Skydex matches are in the attached tables. No pixel-passed source is claimed as a new carbon star in this entry: the population counts are below shuffled controls in all fields, and any clean red point source in the tables is a tentative colour candidate at most, consistent also with a late-M/L dwarf or a compact galaxy.

## What was not checked

- In-field known carbon-star recovery: none exist in SIMBAD inside the footprints (0/0).
- No F213 data exist for these programs in this release; F184 is the reddest lever in 1062/1084.
- No forced photometry: sources never catalogued in F158 cannot enter.
- No spectroscopy: carbon stars and late-M/L dwarfs are not separated by these broad bands.
- The sky-cell products carry no detector id, so the full same-detector latent test is not applicable to L3 stacks; an adapted predecessor-visit test is reported per candidate in the tables.

## Reproduce

The attached code bundle contains the SIMBAD probe, the frozen selection with controls, the injection test, the pixel verifier, epoch, latent, Gaia and known-object scripts, figures, this generator, the dated rules file with its dated amendment, and the output tables. run_all.sh lists the commands in order. L3 coadd images are not bundled; pixel scripts range-read only the needed coadds.
