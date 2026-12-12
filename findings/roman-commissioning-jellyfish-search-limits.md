---
id: roman-commissioning-jellyfish-search-limits
name: 'Roman commissioning fields: jellyfish (ram-pressure) galaxy search in known clusters and its limits'
short_description: 'Tails away from cluster centres searched in 19 known Roman-field clusters: no clear candidate survives pixel inspection'
claim: 'A frozen pixel statistic (F158 wedge asymmetry plus centroid shift, tail required to point away from the cluster centre) was applied to 25,504 magnitude-limited (F158 19-23) member candidates of 19 known clusters in Roman programs 1061, 1049, 1062 and 1084 (Abell 3128 primary, plus the distinct SIMBAD-known clusters from the wave-1 cluster search), of which 16,540 could be measured in the chosen per-cell visit. 800 members pass the statistic in the away-from-centre direction against 818 with the direction rotated 180 degrees, and 67 field-control galaxies pass at a comparable rate. Every one of the 867 passers (800 members, 67 field) was inspected in F158 pixel cutouts: 680 are artefacts (bright star, streak or blank/mis-centred stamp), 133 are tidal (a companion galaxy in the tail direction), 54 are undisturbed, and none shows a clear one-sided tail away from the cluster centre with no companion. No jellyfish candidate is claimed. Injections of 15%-flux exponential tails into field-galaxy stamps recover only 3 of 121 (2.5%), so the search is sensitive only to strong tails (anti-wedge flux at least 8% of the inner flux, roughly a 30% total tail flux); fainter stripping is not excluded.'
claim_type: null-result
status: candidate
kind: jellyfish-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-jellyfish-search-limits/tidal_pair.webp
    label: 'Strongest away-direction member passer rechecked at large scale (passer 15, Abell 3128 field, RA 52.90159 Dec -52.58617, F158): the centre galaxy has a second galaxy SW along the away (cyan) direction; classified tidal, not a jellyfish candidate. Red arrow points toward the cluster centre'
  - src: findings/assets/roman-commissioning-jellyfish-search-limits/companion_east.webp
    label: 'Passer 380 (Abell 3128 field, RA 52.78254 Dec -52.45846, F158): a companion galaxy lies ~6 arcsec east along the away (cyan) direction; classified tidal. Red arrow points toward the cluster centre'
  crosshair: false
  fov_arcsec: 24
  survey: auto
  blink_surveys: []
  scale_label: 24 arcsec across
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1061
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Clusters searched
  value: 19 known clusters (Abell 3128 in 1061; 14 in COSMOS 1049, 1 in 1062, 3 in 1084 from the wave-1 matched list)
  dim: Abell 3128 centre from SIMBAD (ACT-CL J0330.9-5228); others are wave-1 red-sequence peaks with a SIMBAD cluster within 180 arcsec
- label: Member candidates measured
  value: 16,540 of 25,504 in-radius candidates (F158 mag 19-23)
  dim: the rest fail the centre-validity guard (source absent from the chosen per-cell visit) or stamp coverage; see the rules file
- label: Statistic passers, real against controls
  value: members 800 away, 818 rotated 180 degrees; field controls 67 of 2082 measured field galaxies pass
  dim: mirror control is identical to the rotated control for the wedge statistic (sector-level equivalence, stated in the rules)
- label: Pixel inspection of all passers
  value: '867 inspected: 680 artefact, 133 tidal, 54 undisturbed, 0 clear'
  dim: F158 cutouts with away (cyan) and toward-centre (red) arrows; strongest centred cases re-rendered at large scale
- label: Injection recovery (15% tail flux)
  value: 3 of 121 (2.5%)
  dim: only strong tails are recoverable; see Sensitivity
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Cluster centres and known-galaxy checks: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1061, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No clear away-pointing tail survives; most passers are artefacts or tidal pairs
  plot:
    mode: line
    x_label: Pixel-inspection class index (0 artefact, 1 tidal, 2 undisturbed, 3 clear)
    y_label: Statistic passers
    y_ref: 0.5
    series:
    - label: "Members"
      color: "#257de0"
      points:
      - [0, 627, 0]
      - [1, 122, 0]
      - [2, 51, 0]
      - [3, 0, 0]
    - label: "Field controls"
      color: "#f47230"
      points:
      - [0, 53, 0]
      - [1, 11, 0]
      - [2, 3, 0]
      - [3, 0, 0]
reproduce:
  command: 'See attached code bundle and run_all.sh; outputs are rebuilt from the public bucket catalogues and L3 coadds (per-cell data fetched by range requests and deleted after measurement).'
  data_inputs: 'Public Roman bucket L4 catalogues (via cached sample2) and L3 F158 coadds; SIMBAD Harvard TAP'
---

## What was searched

Nineteen known clusters inside Roman footprints: Abell 3128 (program 1061; centre ACT-CL J0330.9-5228 at RA 52.7347, Dec -52.4720 from SIMBAD) and the 18 distinct SIMBAD-known clusters matched by the earlier wave-1 red-sequence cluster search (14 in the COSMOS program 1049 field, 1 in program 1062, 3 in program 1084; centres are the wave-1 peaks, each with a SIMBAD galaxy cluster within 180 arcsec). Member candidates are de-duplicated catalogue sources with F158 magnitude 19.0-23.0 within 60-600 arcsec of the Abell 3128 centre and 30-180 arcsec of the other centres (25,504 candidates; no colour membership cut, so projected field galaxies are included and are quantified by the field controls). This is a morphology search of cluster members, distinct from the cluster-finding search that located the clusters and from field-merger searches.

## Frozen statistic and controls (rules written before inspection)

The rules file (attached) was dated and frozen before any member pixel morphology was examined. For each candidate, the F158 L3 stamp was measured with 8 wedge sectors in the 2.5-7 arcsec annulus (45-degree sectors centred on the away-from-centre direction), an inner-aperture flux within 2 arcsec, an outer-centroid shift projected on the away direction, and a background from the 8-10 arcsec annulus. A passer needs all of: coverage at least 0.95, tail significance at least 6, anti-wedge surface brightness at least 6 sigma, outer (4-7 arcsec) anti-wedge at least 4 sigma, anti-wedge flux at least 8% of the inner flux, centroid shift at least 0.30 arcsec outward, and the anti wedge the maximum of the eight. A catalogue companion within 3.5 arcsec at flux above 25% of the target caps the class at tidal. Controls at the same criteria: direction rotated 180 degrees and mirrored (sector-equivalent) on the same stamps; field galaxies in the same cells beyond the cluster radii; and synthetic exponential tails (15% of the inner flux, 2 arcsec scale length) injected into field stamps. Two dated amendments (centre-validity guard; injection-target selection) are recorded in the rules file with what had been seen; the tail thresholds were not changed after unblinding.

## Real against controls

Of the 25,504 member candidates, 16,540 are measurable in the chosen per-cell F158 visit (the remainder are absent from that visit or lack stamp coverage; a sensitivity loss stated in the rules). 800 pass in the away direction and 818 pass rotated, i.e. close to the rotated rate in every field except COSMOS, where the small COSMOS excess (229 away against 186 rotated over 14 clusters) is within the per-cluster scatter tabulated in the bundle. Field controls pass at 67 of 2082 measured galaxies, comparable to the member rate, so most statistic passers are expected from generic galaxy asymmetry, neighbours and image artefacts rather than ram pressure. The mirror control gives identical counts to the rotated control for this wedge statistic, as stated in the rules.

## Pixel inspection of every passer

All 867 passers (800 members: 627 artefact, 122 tidal, 51 undisturbed; 67 field: 53 artefact, 11 tidal, 3 undisturbed) were inspected in F158 cutouts with away (cyan) and toward-centre (red) arrows. Classes: clear (one-sided tail visibly away, no companion, no artefact), tidal (companion galaxy in the tail direction), undisturbed (no visible one-sided tail), artefact (bright star or spikes, streak, coverage edge, blend, or a blank/mis-centred stamp whose wedge is dominated by a neighbour or star). The dominant modes are a saturated star or neighbour galaxy sitting in the away wedge with little or nothing at the catalogue centre, and genuine galaxy pairs. The twelve strongest centred, companion-free member passers were re-rendered at large scale with a tail-optimised stretch; five changed from undisturbed to tidal on that look (a companion along the away direction) and one to artefact (star at the away tip), and none showed a connected one-sided tail away from the centre. The two attached panels show the two tidal rechecks with the highest away-direction significance. No candidate reaches the clear class, so no second-filter or latent-image claim rests on any single visit: all measurements are on multi-exposure L3 coadds, and bright-star proximity was part of the artefact classification (the latent test required for single-date sources is therefore stated as not applicable, with that mitigation, in the rules file).

## Known-object checks

SIMBAD (Harvard TAP; the Abell 3128 control cone returns 300 rows) 60-arcsec cones for the twelve rechecked passers return ordinary catalogue galaxies as the nearest galaxy-like object (for example [AMA2011] a3128 members in the Abell field and COSMOS2015 galaxies in COSMOS; full table in the bundle); none is identified as a known jellyfish/ram-pressure object. The Skydex index (commit aa978173) matched only table rows inside other entries (a dwarf-galaxy cluster table near two Abell passers and a quasar-pair control sample near one COSMOS passer), with no primary-position jellyfish entry. These checks are recorded per object in the attached tables.

## Sensitivity

Injected 15%-flux tails are recovered at only 2.5% (3 of 121): the median injected anti-wedge flux fraction is about 0.04, below the frozen 0.08 threshold, which corresponds to a total tail flux of roughly 30% of the inner flux. The non-detection therefore excludes, at 95% confidence (0 clear among 16,540 measured members), clear strong tails in at most about 1.8e-04 of measured members before efficiency correction, or about 0.7% of members hosting a 15%-flux tail of the injected form after correcting by the measured recovery. Fainter or shorter stripping, any tail in the ~40% of candidates not measurable in the chosen visit, and blue low-surface-brightness tails invisible in F158 are not excluded. Membership is by projection (radius and magnitude only, no redshift), so the member sample is diluted by field galaxies; the field-control pass rate bounds that contamination at the statistic stage.

## What was not checked

- Second-filter pixel confirmation, mirrored pixel panels and predecessor-exposure latent tests were prepared in the rules for clear candidates; none arose, so none was run. The mirror *statistic* control was run (identical to rotated by construction).
- SIMBAD cones were run for the twelve rechecked passers, not for all 867 passers (none of which is classified clear); NED and other cluster/galaxy catalogues were not queried.
- Per-galaxy redshifts are not used; cluster membership is positional only.
- Programs beyond 1049, 1061, 1062 and 1084, and clusters beyond the frozen list of 19, were not searched.

## Reproduce

The attached bundle contains the sample builder, cell assignment, the stamp measurement with controls and injections, the inspection renderer and triage sheets, the recheck and SIMBAD/Skydex check scripts, this generator, the rules file with dated amendments, and the bundled tables (per-program and per-cluster counts, injection summary, shortlist checks and classification counts). `run_all.sh` lists the commands in order. L3 coadds are not bundled; the measurement script fetches only the header and data block of each needed sky cell by range requests and discards them after measurement.
