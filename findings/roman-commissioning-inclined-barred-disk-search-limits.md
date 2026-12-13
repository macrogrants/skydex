---
id: roman-commissioning-inclined-barred-disk-search-limits
name: 'Roman deep fields: barred inclined-disk search and its limits'
short_description: 'No clear bar in 60 top-ranked inclined disks or 30 controls; three aligned weak cases only'
claim: 'An ellipticity/size-ranked visual pixel census of moderately inclined disk galaxies (ellipticity 0.30-0.60) in the Roman commissioning deep fields 1049, 1062 and 1084 finds no clear stellar bar. The frozen parent sample (AB 18.5-23.0, S/N at least 20, extended, semimajor 0.60-2.5 arcsec, half-light radius at least 0.35 arcsec, nearest neighbour at least 2.5 arcsec; 981 + 2,623 + 8,876 sources) was ranked by ellipticity, size and brightness with bright-star trail caps, and every one of the top 20 per field (60 galaxies) plus 10 random controls per field (30) was inspected in multi-visit L3 F158 coadds and a second filter (F106 in 1062/1084, F062 in 1049) at sheet and zoom stretches: 0 bar-clear in either sample (95 percent Wilson upper limits 6.0 and 11.4 percent), with 3 aligned bar-weak cases listed separately. Blind synthetic injections in the same stamp format recovered 0 of 12 barred synthetics across two designs (moderate and strong bars; 0 of 12 unbarred false positives), so the visual sheet method is insensitive to the tested bars in inclined disks and this census is a separable-bar lower bound only: it does not exclude aligned, weak, small or strong bars degenerate with an inclined bulge+disk. Apparent bars only; no distance is claimed.'
claim_type: null-result
status: candidate
kind: barred-inclined-disk-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-inclined-barred-disk-search-limits/bg-bg-1049-09.webp
    label: 'BG-1049-09: bar-weak aligned central elongation (see text); not a clear bar'
  - src: findings/assets/roman-commissioning-inclined-barred-disk-search-limits/bg-bg-1049-18.webp
    label: 'BG-1049-18: bar-weak aligned central elongation (see text); not a clear bar'
  - src: findings/assets/roman-commissioning-inclined-barred-disk-search-limits/bg-bg-1084-22.webp
    label: 'BG-1084-22: bar-weak aligned central elongation (see text); not a clear bar'
  - src: findings/assets/roman-commissioning-inclined-barred-disk-search-limits/bg-bg-1084-06.webp
    label: 'BG-1084-06: bright-star spike/trail artefact through the catalogue centre (trail_flag)'
  - src: findings/assets/roman-commissioning-inclined-barred-disk-search-limits/bg-bg-1062-05.webp
    label: 'BG-1062-05: horizontal lens disk with no separable bar (no-bar example)'
  crosshair: false
  fov_arcsec: 9.96
  survey: auto
  blink_surveys: []
  scale_label: '9.96 arcsec across (181 pixels at 0.055 arcsec); F158 left, second filter right'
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
  value: '981 + 2,623 + 8,876 sources in programs 1049, 1062, 1084'
  dim: 'F158 AB 18.5-23.0, S/N at least 20, extended, ellipticity 0.30-0.60 (inclined disks), semimajor 0.60-2.5 arcsec, r50 at least 0.35 arcsec, nn at least 2.5 arcsec, at least 3 rows over at least 2 visits; ranking frozen before any cutout was viewed; semimajor/ellipticity caps are the bright-star trail masking for 1084'
- label: Pixel-inspected
  value: '90 of 90 rendered (60 frozen top-20 + 30 random controls, seed 20261212)'
  dim: 'multi-visit L3 F158 coadds (1-3 visits) plus F106 (1062, 1084) or F062 (1049); blind sheets for all 90, central zooms for 16 prelim clear/weak/ambiguous cases'
- label: Class counts, top-20 per field
  value: '1049: 0 clear, 2 weak, 15 no-bar, 1 disturbed, 2 artefact (n=20); 1062: 0 clear, 0 weak, 15 no-bar, 1 disturbed, 4 artefact (n=20); 1084: 0 clear, 0 weak, 8 no-bar, 4 disturbed, 8 artefact (n=20)'
  dim: 'controls per field: 1049: 0 clear, 0 weak, 9 no-bar, 1 disturbed, 0 artefact (n=10); 1062: 0 clear, 0 weak, 8 no-bar, 2 disturbed, 0 artefact (n=10); 1084: 0 clear, 1 weak, 3 no-bar, 0 disturbed, 6 artefact (n=10)'
- label: Clear-bar rates
  value: 'top-20 0/60 (95% CI 0.0-6.0%); controls 0/30 (95% CI 0.0-11.4%)'
  dim: 'Wilson intervals; bar-weak cases are not counted as clear (see tables)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'No clear separable bar in the ranked inclined-disk sample; aligned cases are degenerate with bulge+disk'
  plot:
    mode: line
    x_label: Inspected sample
    y_label: bar_clear fraction
    y_ref: 0.5
    series:
    - label: "Top-20 (60)"
      color: "#257de0"
      points:
      - [0.0, 0.000, 0.0]
    - label: "Controls (30)"
      color: "#d62728"
      points:
      - [1.0, 0.000, 0.0]
reproduce:
  command: 'See attached code bundle and run_all.sh; 01_build.py, 02_stamps.py, 04_zoom.py, 05_summary.py and 03_checks.py rebuild the ranking, stamps, zooms, classifications and catalogue checks from the cached L3 catalogues and public L3 coadds.'
  data_inputs: 'Cached L3-cell L4 catalogues (read-only consolidated parents from the mergers search) and L3 coadd images by anonymous range requests; SIMBAD Harvard TAP cones; Skydex index via match.py'
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South / HLTDS) and 1084 (PFAC deep field), reusing read-only the consolidated F158 parent tables of the mergers search. The frozen parent cuts (rules file dated 2026-12-12, before ranking or any pixel inspection) are AB 18.5-23.0, aperture S/N at least 20, pipeline-extended, ellipticity 0.30-0.60 (moderately inclined disks; this excludes the face-on spiral domain and the edge-on dust-lane domain at ellipticity at least 0.60), semimajor 0.60-2.5 arcsec, half-light radius at least 0.35 arcsec, nearest neighbour at least 2.5 arcsec, PSF-flag clean, and at least 3 rows over at least 2 visits: 981 + 2,623 + 8,876 parents from 64,073 + 90,041 + 217,586. Ranking score per field is 0.40 x percentile(ellipticity) + 0.35 x percentile(log semimajor) + 0.25 x percentile(-magnitude), taken greedily at 3 arcsec separation. The semimajor and ellipticity caps are the frozen bright-star trail masking: the mergers and dust-lane searches found 1084 rankings dominated by long bright-star segmentation trails. The committed subset - top 20 per field, all inspected - plus 10 random controls per field (seed 20261212) makes 90 stamps, all rendered (181 px, 9.96 arcsec; up to 3 visit coadds per filter; F158 plus F106 in 1062/1084 and F062 in 1049).

This search makes no spiral-arm claim (the face-on grand-design domain is a separate search) and disturbed stamps are reported as their own class, never as bars (the merging-system domain of the mergers search). No inspected position lies within 10 arcsec of a mergers clear position or a dust-lane target position (checked in the tables); two positions overlap the earlier barred-galaxy census targets and are flagged there.

## Visual classes and counts

Classes, frozen in the rules file: bar_clear (a linear central elongation centred on the nucleus, distinct from a round bulge and separable from the outer disk, in F158 and not contradicted by the second filter), bar_weak (a plausible aligned central elongation failing the separability condition), disk_nobar, disturbed, artefact_blend (including bright-star trails/spikes, recorded with a trail flag). Sheets were blind to rank; 16 prelim clear/weak/ambiguous cases were re-inspected in central zooms (bright and faint stretches, both filters).

Top-20 counts: 1049 - 0 clear, 2 weak, 15 no-bar, 1 disturbed, 2 artefact (n=20); 1062 - 0 clear, 0 weak, 15 no-bar, 1 disturbed, 4 artefact (n=20); 1084 - 0 clear, 0 weak, 8 no-bar, 4 disturbed, 8 artefact (n=20). Controls: 1049 - 0 clear, 0 weak, 9 no-bar, 1 disturbed, 0 artefact (n=10); 1062 - 0 clear, 0 weak, 8 no-bar, 2 disturbed, 0 artefact (n=10); 1084 - 0 clear, 1 weak, 3 no-bar, 0 disturbed, 6 artefact (n=10). Clear-bar rates are 0/60 in the top-20s and 0/30 in controls. No position angle or bar length is recorded for any clear case because there is none; the three bar-weak cases are:

      code  prog    kind         ra       dec      m158  pa_bar_deg  bar_length_arcsec
BG-1049-09  1049     top 149.990173  2.620027 18.719164        90.0                1.0
BG-1049-18  1049     top 150.384388  2.391278 18.744339        90.0                1.2
BG-1084-22  1084 control 264.517547 72.821894 20.437401        55.0                1.4

(PA in degrees east of north and full length in arcsec, estimated from the zoom; disk-major-axis PA from image moments is in the tables.) The 1084 sample remains artefact-heavy despite the trail caps - 0 of its 30 stamps are artefacts/blends including 6 bright-star trails through the centre - so the effective inclined-disk test is chiefly 1049+1062.

## Controls, injections and sensitivity

Mirrored-stamp sanity: the 180-degree asymmetry statistic recomputed on left-right flipped F158 stamps agrees to at most 2.4e-07 (pass). Inner/outer image moments per stamp are tabulated as characterisation only; visual classification is the evidence (an aligned bar in an inclined disk is degenerate with the bulge+disk elongation, which is why aligned cases above are weak, not clear). Blind synthetic injections in the same stamp format (classified before either truth key was opened): version 1 (moderate bars, contrast 0.35-0.70 on a strong bulge, lengths 1.35-1.66 arcsec) recovered 0/6 bar-clear with 0/6 false positives, and version 2 (Amendment A2: stronger bars, contrast 0.5-0.85 at amplitude factor 3, smaller bulge, lengths 1.64-2.15 arcsec) also recovered 0/6 with 0/6 false positives (full scores in the tables). The honest sensitivity statement is therefore weak: at sheet stretch in this format, an inclined-disk bar is not separable by eye from the bulge+disk elongation even when strong, so the 0-clear count above is a separable-bar lower bound for the ranked sample and does NOT exclude aligned, weak, short or strong bars. Both injection versions are retained in the bundle, not hidden.

## Known-object checks

There is no clear case to check as a candidate. SIMBAD (Harvard TAP) cones with a must-return control cone on the known barred galaxy NGC 1300 were run for the bar-weak cases (2026-12-12; full output in the tables): any counterpart is a known-catalogue galaxy, not a new barred system, and SIMBAD types do not by themselves encode a bar. The Skydex index was queried per weak case via match.py (10 arcsec; output in the tables). The earlier barred-galaxy census entry (muse_barfrac, ellipticity 0.05-0.55, moment classifier) is the neighbouring measurement; this search differs in its inclined-disk parent, ellipticity-weighted ranking, visual-primary evidence and trail masking, and overlaps it at the flagged positions only. NED and VizieR were not queried. Apparent bars only: no distance or redshift is claimed for any object.

## Latent-image statement

Every stamp combines L3 coadds from 1-3 visits (visit counts per stamp are tabulated). A morphology claim on a multi-visit coadd does not rest on a single exposure, so the latent/persistence test for single-visit sources is inapplicable here; no candidate is claimed.

## What was not checked

- Sources below the frozen top-20 per field (other than controls), fainter than AB 23.0, outside ellipticity 0.30-0.60 or semimajor 0.60-2.5 arcsec, and fields other than 1049/1062/1084.
- Aligned, weak or short bars degenerate with an inclined bulge+disk: the injection scores in the tables bound the separable-bar sensitivity only.
- Program 1084 clean-disk completeness: despite the frozen trail caps, about half its inspected stamps are artefacts/blends.
- Redshifts (none in the catalogues used), NED, VizieR, and any bar visible only in a filter not covering these cells.

## Reproduce

The attached bundle has the builder/ranker, stamp and zoom renderers, the classification summary, the check script, the injection generators and scored trials, the rules file with amendments A1-A2, and the output tables (all 90 classifications with moment characterisation, catalogue checks and injection scores). `run_all.sh` lists the commands in order.
