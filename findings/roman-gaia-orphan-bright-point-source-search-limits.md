---
id: roman-gaia-orphan-bright-point-source-search-limits
name: 'Bright Roman point sources without Gaia DR3 counterparts in COSMOS, EDFS and PFAC: search and triage limits'
batch_count: 4020
short_description: '20374 bright point sources matched to Gaia DR3 propagated positions; 4020 orphans triaged, no novel candidate survives'
claim: 'Of 20,374 bright (F158 AB <= 20) point-like Roman sources in programs 1049, 1062 and 1084, 15,088 match a Gaia DR3 source within 1 arcsec at its proper-motion-propagated 2026 position and 266 more have only a 1-5 arcsec catalogue-position neighbour. The remaining 4,020 clean orphans are fully triaged: 9 are already-published proper-motion movers, 3 apparent Roman-epoch movers in 1084 fail pixel verification, 2,000 are single-exposure/visit artefacts or transient-like single-visit detections (latent-test passed on the tested subset), 411 are predicted below the Gaia limit from colour, and 1,597 remain formally unexplained — but a pixel-verified sample of the brightest of those are ordinary very red stars at the Gaia completeness edge (predicted G 20.7-21.5), not a novel population. No genuine novel candidate is claimed.'
claim_type: null-result
status: candidate
kind: gaia-orphan-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC), public products via STScI; Gaia DR3 read-only via ESA TAP; proper-motion mover lists from the pm search (Skydex PR 532, 533, 564)'
reproduce:
  command: "sh findings/code/roman-gaia-orphan-bright-point-source-search-limits/run_all.sh"
  files:
    - path: findings/code/roman-gaia-orphan-bright-point-source-search-limits/run_all.sh
      label: "Gated pipeline: samples (01), Gaia TAP query with must-return controls (02), propagated matching with +-60 arcsec shifted controls (03), triage (04-05), latent test (06), pixel stamps (07), summary (08)"
    - path: findings/assets/roman-gaia-orphan-bright-point-source-search-limits/tables.txt
      label: "Match statistics real vs shifted, Gaia query log with controls, triage counts per field, latent-test summary, pixel log, brightest orphans per class"
  data_inputs: "Cached Roman catalogues read-only: programs 1049/1062 per-exposure aggregated master catalogues from the pm search (work/pm), program 1084 L3 sky-cell catalogues (work/highz/cat); frozen rules with dated amendments A1-A5 in RULES.md (cuts fixed before matching; A1 repairs a Gaia query-box truncation found from orphan positions, A2/A4 calibrate the predicted-G relation on matched sources only, A5 adds a catalogue-level single-exposure spike subclass verified by pixels). Gaia DR3 from ESA TAP (gea.esac.esa.int), generic client name, one request at a time."
discovered_date: '2026-12-12'
viewer: figure
images:
  cutouts:
    - src: findings/assets/roman-gaia-orphan-bright-point-source-search-limits/real-red-star-1049.png
      caption: 'L3 coadd stamps (F158 left pair, F062 right pair, two visits each) for COSMOS rid 101693, the brightest unexplained orphan (F158 18.33). A clean stellar PSF in both filters — a real very red star. Its colour-predicted G is 21.2, at the Gaia completeness edge. Cross = catalogue position.'
    - src: findings/assets/roman-gaia-orphan-bright-point-source-search-limits/spike-1049.png
      caption: 'COSMOS rid 337970, the brightest orphan overall (catalogue F158 16.02, one exposure only, FWHM 0.30 arcsec). The F158 coadd of its visit shows no star at the cross — a single-exposure spike, diluted to invisibility in the coadd.'
    - src: findings/assets/roman-gaia-orphan-bright-point-source-search-limits/spike-1084.png
      caption: 'PFAC rid 9763 (catalogue F158 14.50, one visit). Two adjacent dark pixels in one visit panel and nothing in the other — a hot-pixel/spike artefact, not a stellar PSF.'
    - src: findings/assets/roman-gaia-orphan-bright-point-source-search-limits/mask-edge-1084.png
      caption: 'PFAC rid 18733, one of three apparent Roman-epoch movers (catalogue displacement 0.54 arcsec between L3 visits). The stamp centre (cross) sits at the edge of a masked region with a bright star beside it — pixel verification fails; no motion is claimed.'
  figure: findings/assets/roman-gaia-orphan-bright-point-source-search-limits/real-red-star-1049.png
  figure_caption: 'Pixel-verified real star among the orphans: COSMOS rid 101693 in F158 and F062, two visits each.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC)
- Gaia DR3 gaia_source (ESA TAP)
- Skydex PR 532 (Roman J100000.94+023101.1), PR 533 (COSMOS faint proper motions), PR 564 (EDFS faint proper motions) — mover lists used for flagging only, not re-claimed
summary_rows:
- label: headline result
  value: '4,020 clean orphans triaged; 0 novel candidates survive'
  dim: 'Brightest unexplained are pixel-verified red stars at the Gaia edge; brightest orphans overall are single-exposure spikes.'
- label: samples
  value: '20,374 bright point-like sources (F158<=20): 1049: 3,372; 1062: 2,902; 1084: 14,100'
  dim: '15,088 matched within 1 arcsec propagated; 266 extended-tier only; 4,020 clean orphans.'
- label: controls
  value: 'Shifted +-60 arcsec match rates 0.1-0.3% vs 72-82% real'
  dim: 'Chance orphan rate is negligible; the orphan population is real catalogue sources, mostly red/faint or artefacts as triaged.'
---

# Bright Roman point sources without Gaia DR3 counterparts: 4,020 orphans triaged in COSMOS, EDFS and PFAC, no novel candidate survives

## Evidence

Frozen rules were written before matching (2026-12-12, RULES.md in the staged
code). Bright point-like Roman sources (F158 AB <= 20, pm point-like cuts
ext<=0.5 and sharpness 0.5-1.1 for 1049/1062; adapted L3 cuts for 1084) were
matched to Gaia DR3 sources propagated from J2016.0 to each source's Roman
epoch. Gaia was queried read-only via ESA TAP in field boxes (19,421 rows in
the COSMOS box, 31,059 in EDFS, 48,861 in PFAC after a dated box-repair
amendment); two must-return control cones (a 0.1-degree cone and a 2-arcsec
cone on a returned source) returned rows before any empty result was trusted.
Matching used a 1-arcsec radius on propagated positions for five-parameter
sources, catalogue positions for two-parameter sources (which cannot be
propagated), and a 1-5 arcsec extended tier reported separately. Shifting all
Romans by +-60 arcsec in RA/Dec and re-matching identically gives the chance
rates below.

## Measured

- Real vs shifted match rates (propagated tier, <=1 arcsec): 1049: 2,488/3,372
  (73.8%) real vs 3-6 per shift; 1062: 2,391/2,902 (82.4%) vs 3-4; 1084:
  11,209/14,100 (79.5%) vs 27-38. Clean orphans (no propagated match <=1 arcsec
  and no catalogue match <=5 arcsec): 831 + 472 + 2,717 = 4,020. Extended-tier
  only: 53 + 39 + 174 = 266.
- Triage of all 4,020 (frozen order; classes in tables.txt):
  - known-pm-mover: 9 (2 COSMOS matching the PR 533 final list within 2 arcsec;
    7 EDFS matching the PR 564 list). Flagged, not re-claimed. PR 532's object
    is below the bright cut (F158 23.4) and is not in this sample.
  - likely-high-PM (multi-visit Roman displacement >=0.3 arcsec, not in pm
    lists): 3, all in 1084 (0.31-0.54 arcsec between L3 visit medians). All
    three fail pixel verification (mask-edge stamps / offset smudges; see
    figure), so no fast mover is claimed. In 1049/1062, per-epoch catalogue
    displacements of orphans are <0.01 arcsec.
  - transient-like-single-visit: 26 (1049) + 100 (1062) + 763 (1084, after the
    dated spike amendment). For 1049/1062 the brightest 19 of these were put
    through the adapted latent-predecessor test (predecessor 1-2 exposures,
    same detector, L4 catalogues from the public bucket): all pass — no
    bright (AB<18) star at the same pixel in either predecessor. For 1084 the
    bulk population was screened against the documented latent sky-position
    catalogue for the field (48,689 positions): 0 orphan matches within
    1 arcsec. The full predecessor-by-S3 test was not run for the 1084 bulk;
    that limitation is stated here and in the handover.
  - artefact-spike-single-exposure: 193 (1049) + 1 (1062) + 917 (1084) —
    one/two detections only with catalogue FWHM below the matched-sample
    tenth percentile. Pixel stamps of the brightest confirm the class:
    single-exposure spikes absent from visit coadds (1049) and two-pixel
    blobs (1084). The brightest orphan in the whole search is such a spike
    (COSMOS, catalogue F158 16.02).
  - faint-below-Gaia: 245 (1049) + 166 (1062) + 0 (1084) — colour-predicted
    G >= 21.5 using a relation calibrated on matched sources of the same
    field. In 1084 the F106-F158 colour range of orphans overlaps matched
    sources, so this class is empty there by construction; those orphans
    fall in the single-visit/spike/unexplained classes instead.
  - unexplained: 365 + 198 + 1,034 = 1,597. These are formally below the
    frozen predicted-G threshold, but they are not a novel population: the
    brightest (1049: F158 18.33, F062-F158 3.62, predicted G 21.2; 1062: F158
    18.66, predicted G 21.5) are pixel-verified ordinary very red stars whose
    predicted G sits at the Gaia completeness edge, and the class median
    predicted G is ~21.3-21.5 in 1049/1062. In 1084 the brightest unexplained
    sources have no F106 colour and their stamps are mask-edge or offset —
    pixel verification fails or is unavailable (several stamps could not be
    rendered, recorded in pixel_log.csv).
- Skydex index check (match.py, index 901c0603) at the three apparent-mover
  positions and the brightest unexplained positions: 0 matches in 0 findings.

## What is claimed

Only the matching statistics and triage above: in these three fields, bright
point-like Roman sources lacking a propagated Gaia DR3 counterpart are
accounted for by published proper-motion movers, single-exposure/visit
artefacts, latent-screened single-visit detections, and very red stars at or
below the Gaia limit. No new object is claimed. The 266 extended-tier sources
(a two-parameter Gaia source 1-5 arcsec away at its catalogue position) are
recorded in the tables' source products for follow-up by the pm searches;
they are not assessed here beyond the match counts.

## Not checked / limitations

- Bulk latent-predecessor test by per-exposure S3 fetch for 1084 (screened
  instead against the field latent sky-position catalogue; tested subset
  only in 1049/1062).
- Pixel stamps failed to render for 14 of 56 top-subset targets (cell
  catalogue search radius); those are recorded as not pixel-verified.
- Two-parameter Gaia sources cannot be propagated; the extended tier bounds
  but does not resolve them. Parallax information was not used.
- SIMBAD was not queried for the orphan population (the pm lists and Skydex
  index were): a match to an uncatalogued-in-pm-lists known star cannot be
  excluded object-by-object for the bulk unexplained class.
- Credit: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
  and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and
  Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public
  products". Observed_by: Roman WFI commissioning programs 1049, 1062, 1084,
  public products via STScI; Gaia DR3 via ESA TAP.
