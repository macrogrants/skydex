---
id: roman-commissioning-collisional-ring-galaxy-search-limits
name: 'Roman deep fields: collisional (offset-nucleus) ring-galaxy search and its limits'
short_description: 'No clear collisional ring in 60 ranked + 30 control face-on galaxies in 1049/1062/1084; 2 centred resonance rings'
claim: 'A frozen bright face-on parent (F158 AB 18.0-22.5, S/N at least 12, extended, ellipticity at most 0.40, semimajor 0.50-3.5 arcsec, r50 at least 0.35 arcsec; 2,413 + 6,794 + 14,526 parents in programs 1049, 1062 and 1084) ranked by catalogue ring-like anomalies (aperture growth, segmentation area, half-light radius, semimajor axis, low ellipticity) was pixel-inspected in multi-visit L3 coadds for every one of the top 20 per field (60 galaxies) plus 10 random controls per field (30): 0 clear collisional rings and 0 probable collisional rings in both sets (0/60, 95 percent Wilson CI 0.0-6.0 percent; 0/30 controls, 0.0-11.4 percent), and 2 centred resonance rings in the ranked set (one of them the same object already reported as a resonance ring by the published ring-galaxy census). Artefacts dominate program 1084 (10 of its top 20 and 7 of its 10 controls: bright-star trails and spikes). This search is sensitive only to bright, large, face-on collisional rings in the frozen parent and ranked subset; fainter, smaller or lower-surface-brightness rings are not excluded.'
claim_type: null-result
status: candidate
kind: collisional-ring-galaxy-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-collisional-ring-galaxy-search-limits/cr-1049-21.webp
    label: 'CR-1049-21 (program 1049, top-20 rank 8): faint outer annulus in F158 and F062 about a centred nucleus - resonance ring, not collisional; the same object as RG-1049-17 in the published ring-galaxy census'
  - src: findings/assets/roman-commissioning-collisional-ring-galaxy-search-limits/cr-1062-18.webp
    label: 'CR-1062-18 (program 1062, top-20 rank 16): bar-like core inside a faint outer annulus in F158 and F106, core centred - resonance ring, not collisional; no SIMBAD match within 10 arcsec'
  - src: findings/assets/roman-commissioning-collisional-ring-galaxy-search-limits/failure-modes.webp
    label: 'Failure modes among the 90 inspected stamps (F158): a three-galaxy pseudo-ring around an empty centre, a trail ending at the catalogue centre, saturated-star spikes, an F158-only circular feature, winding spiral arms, and a spiral crossed by an unrelated trail'
  crosshair: false
  fov_arcsec: 9.96
  survey: auto
  blink_surveys: []
  scale_label: 'Zoom cutouts are 7.2 arcsec crops (asinh left, faint-linear centre, second filter right); montage panels are 9.96 arcsec stamps'
  figure: null
  figure_caption: null
coords:
  ra_deg: 59.358347
  dec_deg: -49.353455
  epoch_mjd: null
identifiers:
- Roman J035726.0-492112.4 (CR-1062-18, resonance ring, no SIMBAD match)
- CR-1049-21 = RG-1049-17 in roman-commissioning-ring-galaxy-search-limits
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Parent samples searched
  value: '2,413 + 6,794 + 14,526 bright face-on sources in programs 1049, 1062, 1084'
  dim: 'F158 AB 18.0-22.5, S/N at least 12, extended, ellipticity at most 0.40, semimajor 0.50-3.5 arcsec, r50 at least 0.35 arcsec, at least 3 rows over at least 2 visits; cuts and ranking frozen in a dated rules file before any cutout was viewed'
- label: Pixel-inspected
  value: '90 of 90 stamps rendered (60 frozen top-20 + 30 random controls, seed 20261212)'
  dim: 'multi-visit L3 F158 coadds (2-3 visits) plus F106 (1062/1084) or F062 (1049) where covering; blind sheets, zooms for every ring-like preliminary'
- label: Class counts, top-20 per field (clear, probable, resonance, disk/spiral, artefact)
  value: '1049: 0 clear, 0 probable, 1 resonance, 18 disk/spiral, 1 artefact; 1062: 0 clear, 0 probable, 1 resonance, 16 disk/spiral, 3 artefact; 1084: 0 clear, 0 probable, 0 resonance, 10 disk/spiral, 10 artefact'
  dim: 'controls per field: 1049: 0 clear, 0 probable, 0 resonance, 7 disk/spiral, 3 artefact; 1062: 0 clear, 0 probable, 0 resonance, 8 disk/spiral, 2 artefact; 1084: 0 clear, 0 probable, 0 resonance, 3 disk/spiral, 7 artefact'
- label: Collisional rates
  value: 'clear+probable 0/60 ranked (95% CI 0.0-6.0%), 0/30 controls (0.0-11.4%); resonance 2/60 ranked, 0/30 controls'
  dim: 'no population claim; the two resonance rings have centred nuclei by construction of the class definition'
- label: Known-object checks
  value: 'No known collisional ring recovered; CR-1049-21 is a 0.0 arcsec overlap with the published ring-galaxy census; 0 overlaps within 10 arcsec with polar-ring or merger-clear positions'
  dim: 'SIMBAD Harvard TAP validated on the Cartwheel cone (59 rows); the Hoag control failed and is recorded as not checked; Skydex via match.py'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'No offset-nucleus collisional ring in the ranked or control samples; 1084 dominated by trails/spikes; scoped limits only'
  plot:
    mode: line
    x_label: Roman program (1049 COSMOS, 1062 EDFS/HLTDS, 1084 PFAC)
    y_label: Fraction artefact among inspected stamps
    y_ref: 0.1
    series:
    - label: "Frozen top-20"
      color: "#257de0"
      points:
      - [1049, 0.05, 0.0]
      - [1062, 0.15, 0.0]
      - [1084, 0.50, 0.0]
    - label: "Random bulk controls (10 per field)"
      color: "#f47230"
      points:
      - [1049, 0.3, 0.0]
      - [1062, 0.2, 0.0]
      - [1084, 0.7, 0.0]
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; 01_build.py, 02_stamps.py, build_classifications.py and 05_measure.py rebuild the sample, stamps, classes and measurements from the public bucket catalogues.'
  data_inputs: 'Public Roman bucket L3 sky-cell L4 catalogues (cached read-only via the muse_mergers parents) and L3 coadds by anonymous range requests; SIMBAD Harvard TAP cones; Skydex index via match.py'
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South / HLTDS) and 1084 (PFAC). The parent per field is every consolidated F158 source (repeat detections grouped by the mergers pipeline, at least 3 rows over at least 2 visits) with AB 18.0-22.5, median aperture S/N at least 12, pipeline-extended, **face-on (median ellipticity at most 0.40)**, semimajor 0.50-3.5 arcsec, half-light radius at least 0.35 arcsec, PSF-flag clean. That leaves 2,413 (1049), 6,794 (1062) and 14,526 (1084) parents. The frozen ranking is the equal-weight sum of per-field percentile ranks of log aperture growth, log segmentation area, log half-light radius, log semimajor axis and negative ellipticity - the catalogue anomalies a bright annulus at 0.5-3 arcsec should produce. The top 20 per field (2 arcsec greedy separation) and 10 random controls per field (seed 20261212, at least 5 arcsec from any top-20 source) were committed in the dated rules file before ranking, and all 90 were rendered and classified blind.

Boundary with the sibling polar-ring search: polar rings sit in a near-polar plane around a host at large position-angle offset; this search only admits rings in the disk plane of a face-on disk (parent ellipticity window above), with the nucleus inside the ring but offset from its centre. Positions were deduped within 10 arcsec against the polar-ring search's inspected targets present at check time (0 overlaps among the 90). Boundary with the already-published ring-galaxy census in the same fields (`roman-commissioning-ring-galaxy-search-limits`): that census admitted centred resonance rings and ranked by size-for-magnitude; this search requires the collisional signature (offset nucleus) and ranks by aperture/segmentation anomalies. 21 of the 60 ranked galaxies here were also inspected there; in every overlap the two searches agree the object is not collisional (18 spiral/disk in both, 2 artefact in both or disk/artefact, and 1 resonance ring in both - the same object, CR-1049-21 = RG-1049-17, at 0.0 arcsec). One non-ring disagreement: CR-1049-20 is artefact here (spikes at the stamp edge) and spiral/disk there.

## Visual classes and counts

Stamps (9.96 arcsec, F158 primary, F106/F062 second filter, 2-3 visit coadds) were classified blind to rank: `clear_collisional` (closed/near-closed annulus, azimuth coverage at least 270 degrees at roughly constant radius, nucleus displaced from the ring centre by at least 0.15 of the ring radius and at least 0.20 arcsec but inside the ring, face-on), `probable_collisional` (180-270 degrees or ambiguous offset), `resonance_or_spiral_ring` (closed annulus but centred nucleus and/or bar-fed, or a crest whose radius winds with azimuth), `faceon_disk_spiral` (no constant-radius annulus; includes open spiral arms, whose radius grows with azimuth - the stated spiral-versus-ring distinction), and `artefact_blend` (trails, spikes, coverage edges, blends, empty centres).

Counts in the frozen top-20 (clear, probable, resonance, disk/spiral, artefact): 1049 - 0, 0, 1, 18, 1; 1062 - 0, 0, 1, 16, 3; 1084 - 0, 0, 0, 10, 10. Controls: 1049 - 0, 0, 0, 7, 3; 1062 - 0, 0, 0, 8, 2; 1084 - 0, 0, 0, 3, 7. **No clear or probable collisional ring was found in any of the 90 stamps.** The measurer run on the two resonance rings and three near-miss disks finds no annulus crest above the interior surface brightness (crest/interior 0.41-0.46, azimuth coverage 0.0 at the measured crest radius, nucleus offset 0.01-0.08 arcsec - centred), consistent with the visual classes; its synthetic check recovers centred rings (radius within 0.03-0.08 arcsec, offset 0.00) and a small-offset ring at R=0.8 arcsec, but fails the radius for larger-offset synthetics (R=1.2, offset 0.36 arcsec recovered as R=0.52 arcsec), so no measurer-based sensitivity is claimed - the visual classification is the evidence, stated plainly.

## The two resonance rings (not collisional candidates)

- **CR-1049-21** (RA 150.114568, Dec +2.284850, program 1049 top-20 rank 8, F158 AB 18.38, semimajor 0.95 arcsec, ellipticity 0.10): a faint outer annulus in both F158 (3 visits) and F062 (3 visits) around a centred nucleus. This is the same object as RG-1049-17 in the published ring-galaxy census (Skydex table match at 0.0 arcsec) and is reported here only as an overlap/agreement, not as a new object. SIMBAD returns 25 COSMOS catalogue galaxies within 10 arcsec (types G/EmG; no ring classification among the returned rows).
- **CR-1062-18** (RA 59.358347, Dec -49.353455, program 1062 top-20 rank 16, F158 AB 19.92, semimajor 1.07 arcsec, ellipticity 0.10): a bar-like elongated core inside a faint outer annulus in F158 and F106 (3 visits each), core centred on the annulus. Not collisional under the frozen offset criterion. SIMBAD (Harvard TAP) returns 0 rows within 10 arcsec; no Skydex match within 10 arcsec; nearest inspected polar-ring target 326 arcsec away, nearest ringgal-census target 118 arcsec, nearest merger-clear position about 2,016 arcsec.

Ring-radius/offset measurements for these two (measurer v1, characterisation only): CR-1049-21 - crest radius 0.53 arcsec at the inner edge of the search window (no crest above the interior), nucleus offset 0.08 arcsec (0.14 of that radius); CR-1062-18 - crest 0.53 arcsec, offset 0.06 arcsec (0.11). Both fail the frozen offset criterion (>= 0.15 R and >= 0.20 arcsec) on the measurer as well as visually. The published census's one clear ring (RG-1084-04, a centred core inside a faint outer ring) was not in this search's top-20 and was not re-inspected here; by its published description (centred core) it would not meet this search's collisional offset criterion either.

## Failure modes, especially 1084

Half of the 1084 top-20 and 7 of its 10 controls are artefacts: bright-star trails ending at or crossing the catalogue centre (e.g. CR-1084-12), saturated-star spike fields (CR-1084-06, CR-1084-18, CR-1084-26), coverage edges, empty centres, and one F158-only circular mottled disc with no F106 counterpart (CR-1084-21). The catalogue ranker (large segmentation area and aperture growth at low ellipticity) is captured by these in 1084, so the 1084 ranked sample says little about collisional rings beyond that failure mode; the controls show the same artefact rate, so this is a field property, not a ranking excess. In 1049/1062 the ranker mostly returns genuine face-on disks and spirals. A three-galaxy projection around an empty centre (CR-1062-12) is the clearest pseudo-ring blend.

## Known-object checks

SIMBAD cones (Harvard mirror TAP, 10 arcsec) were run through a validated path: the must-return control cone on the Cartwheel Galaxy returns 59 rows. The second control (Hoag's Object) failed - 404 on the first attempt and 0 rows on a 200 retry, by cone and by name - and is recorded as not checked; the Cartwheel pass is what validates the empty answer for CR-1062-18. No known ring galaxy (Cartwheel-class or otherwise) appears among the inspected stamps: there is no clear/probable case to match, and the two resonance cases are handled above. Skydex was queried with match.py only (no index rebuild): the only match within 10 arcsec among the ring-like cases is the published ring-galaxy census table at CR-1049-21 (0.0 arcsec). Dedupes within 10 arcsec: polar-ring inspected targets 0/90 overlaps, merger-clear positions 0/90, ringgal-census inspected targets 21/90 (all in the ranked set, all non-collisional in both searches).

## Latent-image test

Every stamp rests on 2-3 visit coadds per filter (visit counts tabulated in the attached classifications table), so the single-visit latent-image test does not apply to any claim here; no candidate rests on one visit. This is stated as inapplicability, not as a pass.

## What was not checked / limits of this search

- No clear or probable collisional ring candidate exists to claim; this entry is a scoped limits record (coordinator decides publication).
- Sensitivity is limited to the frozen bright face-on parent (AB <= 22.5, ellipticity <= 0.40, semimajor 0.50-3.5 arcsec) and its top-20 catalogue ranking per field. Collisional rings that are fainter, smaller, more inclined, lower surface brightness, or ranked below the top-20 cut were not inspected (apart from the 30 controls). The ring measurer's synthetic check fails for large-offset rings, so no quantitative completeness in radius/offset is claimed; the visual sheets are the evidence.
- Hoag's Object SIMBAD control: not checked (failed query path for that object; Cartwheel control passed). NED and VizieR were not queried. No redshifts are available in the catalogues used, so distances, physical ring radii and any collisional (versus resonance) origin beyond morphology are not claimed.
- The polar-ring sibling search was still running at check time; the dedupe uses its inspected-target positions present on 2026-12-12 (90 targets). Its final classes were not checked.

## Reproduce

The attached code bundle contains the parent/ranking builder, the stamp renderer (range-request L3 coadds, nothing retained beyond the small stamp arrays), the classification table builder, the ring measurer with its synthetic check, the catalogue-check script, the summary builder, this entry's generator, and the dated rules file. `run_all.sh` lists the commands in order.
