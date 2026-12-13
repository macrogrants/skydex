---
id: roman-commissioning-stellar-shell-galaxy-search-limits
name: 'Roman deep fields: stellar-shell galaxy search and its limits'
short_description: 'No stellar-shell galaxy in 60 ranked bright extended hosts + 30 controls in 1049/1062/1084; catalogue-proxy limits'
claim: 'A frozen bright extended parent (F158 AB 18.0-22.5, S/N at least 12, extended, ellipticity at most 0.65, semimajor 0.50-4.0 arcsec, r50 at least 0.35 arcsec; 4805 + 12318 + 33048 parents in programs 1049, 1062 and 1084) ranked by a catalogue proxy for anomalous outer light (aperture growth, half-light radius, semimajor axis, segmentation area, ellipticity; shells have no catalogue flag, so this is enrichment only, not detection) was pixel-inspected in multi-visit L3 coadds for the top 20 per field (60 hosts, including 11 recorded next-ranked replacements for render failures) plus 10 random controls per field (30): 0 shell candidates in either set. Ranked-set classes: program 1049: tidal 2, artefact 3, smooth_no_shell 15, program 1062: tidal 5, merger 9, artefact 1, smooth_no_shell 5, program 1084: tidal 1, merger 7, artefact 6, smooth_no_shell 6. Controls: program 1049: merger 1, artefact 3, smooth_no_shell 6, program 1062: tidal 1, merger 1, artefact 2, smooth_no_shell 6, program 1084: artefact 5, smooth_no_shell 5. The radial-bump statistic fires on 72 of 90 real stamps but 0 of 90 sign-inverted stamps and recovers synthetic concentric arcs in 24 of 30 control stamps, so it is non-specific and the visual classification is the evidence. Sensitive only to bright hosts in the frozen parent whose shells rank in the top 20; faint hosts, faint or low-surface-brightness shells, and shells on normal-sized hosts ranked below the cut are not excluded.'
claim_type: null-result
status: candidate
kind: stellar-shell-galaxy-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-stellar-shell-galaxy-search-limits/failure-modes.webp
    label: 'Failure modes among the 90 inspected 19.9 arcsec stamps (F158): saturated-star spikes at the centre, coverage edges cutting the target, a merger double body whose NE segment is not a detached shell arc, a one-sided tidal streak, a streak through the centre, and a smooth round control core with no arcs at any radius'
  - src: findings/assets/roman-commissioning-stellar-shell-galaxy-search-limits/sg-1062-12.webp
    label: 'SG-1062-12 (program 1062 control): the most elliptical-like stamp inspected - round smooth saturated-looking core and halo in F158 and F106, no sharp-edged concentric arc at any radius from 1 to 9 arcsec'
  crosshair: false
  fov_arcsec: 19.9
  survey: auto
  blink_surveys: []
  scale_label: 'Stamps are 19.9 arcsec (361 px at 0.055 arcsec/pix, shown at native stamps in the montage)'
  figure: null
  figure_caption: null
coords:
  ra_deg: 150.282132
  dec_deg: 2.483049
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Parent samples searched
  value: '4805 + 12318 + 33048 bright extended sources in programs 1049, 1062, 1084'
  dim: 'F158 AB 18.0-22.5, S/N at least 12, extended, ellipticity at most 0.65, semimajor 0.50-4.0 arcsec, r50 at least 0.35 arcsec, at least 3 rows over at least 2 visits; cuts and ranking frozen in a dated rules file before any ranking'
- label: Pixel-inspected
  value: '90 of 90 stamps rendered and classified (60 frozen top-20 incl. 11 replacements + 30 random controls, seed 20261213)'
  dim: 'multi-visit L3 F158 coadds (19.9 arcsec stamps) plus F106 (1062/1084) or F062 (1049) where covering; blind sheets; zooms for every preliminary shell/tidal/bump-flagged smooth case'
- label: Class counts, top-20 per field (shell, tidal, merger, artefact, smooth)
  value: '1049: tidal 2, artefact 3, smooth_no_shell 15; 1062: tidal 5, merger 9, artefact 1, smooth_no_shell 5; 1084: tidal 1, merger 7, artefact 6, smooth_no_shell 6'
  dim: 'controls per field: 1049: merger 1, artefact 3, smooth_no_shell 6; 1062: tidal 1, merger 1, artefact 2, smooth_no_shell 6; 1084: artefact 5, smooth_no_shell 5'
- label: Radial-bump statistic
  value: 'Real bumps 72/90, rotated-180 72/90, inverted 0/90; synthetic-arc recovery 24/30 injected controls'
  dim: 'rotation preserves radii by construction, so the rotated control tests the measurer only; the bump statistic is non-specific (companions, disks and artefacts fire it) and is not used as a shell selector'
- label: Known-object and dedupe checks
  value: 'No candidate to check; novelty gate found no prior stellar-shell search in these fields; 4 inspected objects overlap prior searches within 10 arcsec, none a shell in either search'
  dim: 'Skydex index by program (match.py) and text search before freezing; dedupe within 10 arcsec against arcs, mergers, mergers2, ringgal and ringgalaxies inspected lists (read-only)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'No stellar-shell galaxy in the ranked or control samples; catalogue-proxy and bright-host limits only'
  plot:
    mode: line
    x_label: Roman program (1049 COSMOS, 1062 EDFS/HLTDS, 1084 PFAC)
    y_label: Fraction artefact among inspected stamps
    y_ref: 0.1
    series:
    - label: "Frozen top-20"
      color: "#257de0"
      points:
      - [1049, 0.15, 0.0]
      - [1062, 0.05, 0.0]
      - [1084, 0.30, 0.0]
    - label: "Random bulk controls (10 per field)"
      color: "#f47230"
      points:
      - [1049, 0.30, 0.0]
      - [1062, 0.20, 0.0]
      - [1084, 0.50, 0.0]
reproduce:
  command: 'See attached code bundle and run_all.sh; 01_build.py, 02_stamps.py, 08_classify.py and 03_stats.py rebuild the sample, stamps, classes and bump statistic from the public bucket catalogues.'
  data_inputs: 'Public Roman bucket L3 sky-cell L4 catalogues (cached read-only via the muse_mergers parents) and L3 coadds by anonymous range requests; Skydex index via match.py'
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South / HLTDS) and 1084 (PFAC). The parent per field is every consolidated F158 source (repeat detections grouped by the mergers pipeline, at least 3 rows over at least 2 visits) with AB 18.0-22.5, median aperture S/N at least 12, pipeline-extended, ellipticity at most 0.65, semimajor 0.50-4.0 arcsec, half-light radius at least 0.35 arcsec, PSF-flag clean: 4805 (1049), 12318 (1062) and 33048 (1084) parents. The frozen catalogue ranking is the equal-weight sum of per-field percentile ranks of log aperture growth (aper08/aper02, clipped), log half-light radius, log semimajor axis, log segmentation area and ellipticity.

**Catalogue-proxy limitation (stated plainly).** Shells have no catalogue flag: the L4 catalogue contains no shell, arc-segment or outer-edge quantity, and aperture growth saturates at the 0.8 arcsec aperture, so shells lying entirely beyond about 1 arcsec enter this ranking only through r50, semimajor axis and segmentation area. The ranking is therefore an enrichment for large bright galaxies with anomalous outer light, not a shell detector, and no completeness follows from it. The ellipticity term was weighted positively (one-sided arcs can elongate a segmentation footprint); in practice the ranked sample is dominated by inclined disks and disturbed systems, which the visual classification rejects. A shell on an otherwise normal-sized bright elliptical can rank below the top-20 cut and be missed entirely.

Novelty gate (before freezing, 2026-12-13): the Skydex index queried by program contains no stellar-shell entry in these fields, and a text search of the index and of all muse_* search folders found no prior stellar-shell morphology search. The neighbouring searches are distinct: gravitational arcs (lensed cluster arcs), ring-galaxy censuses (closed annuli in disk planes), jellyfish galaxies (one-sided cluster tails), and the merging-galaxy searches (whose frozen clear class mentions shells only as one possible merger sign inside a general disturbance ranking). Every inspected position was nevertheless deduped within 10 arcsec against those lists (below).

## Visual classes and counts

Stamps (19.9 arcsec, F158 primary, F106/F062 second filter, 2-3 visit coadds; 361 px at 0.055 arcsec/pix) were classified blind to rank. `shell_candidate` requires all of: a centred smooth elliptical/lenticular core with no second nucleus, bar or dominant disk pattern; at least two arc features (or one arc plus a concentric profile shoulder at a second radius), each sharp-edged outside, at roughly constant radius (within about 25 percent) about the nucleus, concave toward it, curvature centre within about 0.5 arcsec of the nucleus, detached from the core, at 1-9 arcsec; no bridge to a companion; present in F158 and not contradicted in a covering second filter (a strongly blue lone arc is lens, not shell). Other classes: `tidal` (one-sided tail/stream or bridging light to a companion, or arms whose radius winds), `merger` (double nucleus or two comparable bodies in a common distorted envelope), `lens` (single thin tangential, usually blue, arc), `disk_ring` (closed annulus in a disk plane), `artefact` (spikes, trails, ghosts, coverage edges, empty centres, superpositions mimicking arcs), and `smooth_no_shell` (no arc or shoulder meeting the criteria).

Counts in the frozen top-20 (shell, tidal, merger, artefact, smooth): 1049 - tidal 2, artefact 3, smooth_no_shell 15; 1062 - tidal 5, merger 9, artefact 1, smooth_no_shell 5; 1084 - tidal 1, merger 7, artefact 6, smooth_no_shell 6. Controls: 1049 - merger 1, artefact 3, smooth_no_shell 6; 1062 - tidal 1, merger 1, artefact 2, smooth_no_shell 6; 1084 - artefact 5, smooth_no_shell 5. **No shell candidate was found in any of the 90 stamps.** Preliminary shell-like or bump-flagged smooth cases were re-examined in native-resolution zooms with radial profiles (SG-1049-05, SG-1049-09, SG-1049-10, SG-1062-12, SG-1062-14, SG-1062-22, SG-1084-04, SG-1084-07, SG-1084-14, SG-1084-23, SG-1084-26); in every case the bump or arc-like feature resolved into a companion body, a disk end, a tidal streak, a neighbour entering the annulus, or an empty stamp centre - never into detached concentric sharp-edged arcs around a smooth centred elliptical. The ranked sample is enriched in disturbed systems relative to controls (merger+tidal in 24 of 60 ranked vs 3 of 30 controls), so the proxy does select outer-light anomalies; it selects mergers and disks, not shells.

Render failures: 11 of the original frozen top-20 targets could not be rendered (no covering family-L coadd cell interior, or a catalogue pixel at a cell corner); each was replaced by the next ranked parent source under the frozen rule, recorded in replacements.csv in the attached tables, and all 60 ranked slots were then rendered and classified. Several rendered stamps are coverage-truncated (a white/NaN band at one edge); where the target galaxy itself is cut, the stamp is classed artefact and counted as a sensitivity loss, not as a clean non-detection.

## Radial-bump statistic and controls

For every stamp the azimuthally averaged F158 radial profile (0.15 arcsec bins, background from 8-9.9 arcsec) was searched for a shoulder: a local maximum beyond 1.2 arcsec rising at least 30 percent above the minimum profile value between 0.8 arcsec and that radius. Real stamps: bumps in 72 of 90 real stamps (49 of 60 ranked, 23 of 30 controls). The 180-degree rotated stamps give the same count (72 of 90), as they must - rotation preserves radii, so this control tests azimuthal measurers, not radial bumps; it is reported for completeness and is not evidence for or against shells. Sign-inverted stamps: 0 of 90 bumps, as required. Synthetic concentric arc segments (radii 2.5 and 4.0 arcsec, 120 degrees each, 3 and 1.5 percent of host flux) injected into the 30 control stamps are recovered by the same bump finder in 24 of 30 trials. The statistic is therefore sensitive to injected arcs but wholly non-specific in real stamps (companions, disk ends, trails and neighbours all fire it); the visual classification, not the bump count, is the evidence, and no population claim is made from bump rates.

## Known-object checks and dedupe

There is no shell candidate to name or check individually. The novelty gate above (Skydex index by program via match.py, plus index/folder text search, 2026-12-13) found no prior stellar-shell search in programs 1049/1062/1084. Dedupe within 10 arcsec against the read-only inspected lists of the arc, merger, merger2, ringgal and ringgalaxies searches found 4 distinct overlaps among the 90 targets, none of them a shell candidate here or there: SG-1049-10 is MM-1049-20 in the mergers search (disturbed there, tidal here - the SE streak); SG-1084-07 is MM-1084-15 / MM2-1084-19 (artefact in all three searches - here an empty stamp centre with neighbour bodies); SG-1084-15 lies 3.0 arcsec from RG-1084-23 in the ring-galaxy census (spiral/disk there, a compact clump here); SG-1049-26 is 0.8 arcsec from CR-1049-27 in the collisional-ring search (face-on disk/spiral there, coverage-truncated here). SIMBAD cones were not run because there is no candidate to check; this is recorded as not checked rather than as a pass. NED and VizieR were not queried.

## Latent-image test

Claims rest on multi-visit L3 coadds (visit counts tabulated per stamp in the attached tables via the stamp metadata recorded during rendering), so the single-visit predecessor-exposure test does not apply to the classification as a whole. Three stamps rest on a single F158 visit (SG-1062-14, SG-1084-07, SG-1084-10); none is a candidate, and no latent test is claimed for them.

## What was not checked / limits of this search

- No shell candidate exists to claim; this entry is a scoped search/limits record (coordinator decides publication).
- Sensitivity is limited to the frozen bright extended parent (AB at most 22.5) and its top-20 catalogue-proxy ranking per field. Shells on fainter hosts, shells whose hosts rank below the top-20 cut (in particular shells beyond the 0.8 arcsec growth aperture on normal-sized ellipticals, which enter the ranking only weakly), shells fainter than the stamp stretches used, and shells outside the 19.9 arcsec stamp radius are not excluded.
- The parent is a bright extended sample, not a spectroscopically or morphologically confirmed elliptical sample (no such flag exists in the catalogue used); elliptical character was judged visually per stamp.
- Coverage-truncated stamps (target cut by a cell edge) and single-visit stamps are counted above as sensitivity losses, not clean non-detections.
- No redshifts are available in the catalogues used, so shell radii in kiloparsecs and any accretion origin beyond morphology are not claimed. SIMBAD/NED/VizieR candidate checks: not checked (no candidate).

## Reproduce

The attached code bundle contains the parent/ranking builder, the stamp renderer (range-request L3 coadds, nothing retained beyond the small stamp arrays), the classification table builder, the bump statistic with its synthetic-arc check, the dedupe script, the candidate-check script (unused, no candidate), this entry generator, and the dated rules file. `run_all.sh` lists the commands in order.
