---
id: roman-wfi-saturation-bleed-trail-measurement
name: 'Roman WFI saturation bleed trails: measured length and luminosity vs brightness in 1049, 1062 and 1084'
short_description: 'L2 bleed trails vs AB in 1049/1062/1084: median length/luminosity by direction, onset AB per filter, controls'
claim: 'Measurement only; no new source is claimed. For isolated bright catalogue stars in Roman WFI commissioning programs 1049 (60 s), 1062 (307 s) and 1084 (F184/F106 294 s, F158 601 s), Level-2 column profiles (3-pixel-wide, sky-subtracted, other sources masked) were measured in the saturating exposure itself. The bleed axis, defined before looking at per-detector splits as the direction with the largest median length_beyond8 at 20 sigma among pooled catalogue-saturated AB<17 targets, is +x row. Pooled catalogue-saturated median xp lengths beyond 8 px from the core at 20 sigma: AB <15: median xp-length 17 px, corridor sum 5.34e+04 nJy (n=485); AB 15-16: median xp-length 10 px, corridor sum 1.41e+04 nJy (n=803); AB 16-17: median xp-length 5 px, corridor sum 5.26e+03 nJy (n=967); AB 17-18: median xp-length 3 px, corridor sum 1.97e+03 nJy (n=793); AB 18-19: median xp-length 0 px, corridor sum 566 nJy (n=619); AB 19-20: median xp-length 0 px, corridor sum 477 nJy (n=154). By programme (saturated, xp length): 1049 AB15-16 2 px (n=193) AB16-17 0 px (n=277) AB17-18 0 px (n=37); 1062 AB15-16 11 px (n=226) AB16-17 5 px (n=269) AB17-18 2 px (n=333); 1084 AB15-16 11 px (n=384) AB16-17 7 px (n=421) AB17-18 3 px (n=423). The opposite column direction and both row directions at the same brightness, unsaturated stars in the same AB bins, and a column shifted by 41 px are reported in the tables as controls; the headline trail exists only along xp for saturated stars. Saturation/bleed onset by programme/filter (faintest AB bin with saturated fraction >0.5 or median xp length >10 px): 1049 f062: onset bin 16-17 (satfrac 0.95, median len 0 px); len>25 px bin <15; 1049 f158: onset bin 16-17 (satfrac 0.52, median len 0 px); len>25 px bin none; 1062 f062: onset bin 18-19 (satfrac 0.56, median len 0 px); len>25 px bin <15; 1062 f158: onset bin 17-18 (satfrac 0.57, median len 3 px); len>25 px bin none; 1084 f106: onset bin 17-18 (satfrac 0.55, median len 4 px); len>25 px bin none; 1084 f158: onset bin 18-19 (satfrac 0.50, median len 1 px); len>25 px bin none; 1084 f184: onset bin 16-17 (satfrac 0.69, median len 6 px); len>25 px bin none. Per-detector saturated AB<18 median xp lengths span 5-7 px across 18 detectors with saturated AB<18 targets (per-detector medians in tables; n per detector in tables.txt). Synthetic trails planted into a real Level-2 image are recovered by the same estimator (planted exact-recovery fraction: 1.000 (24/24)). Catalogue AB is from kron_flux and is itself biased for saturated stars; no true-flux correction is claimed.'
claim_type: measurement
status: candidate
kind: saturation-bleed-trail-measurement
batch_count: 7828
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-wfi-saturation-bleed-trail-measurement/fig_lengths.png
    label: 'Pooled saturated median bleed length by direction (left), saturated axis length vs catalogue AB by programme (centre), and saturated axis corridor luminosity vs AB (right). Lengths are beyond-8-px lengths at 20 sigma.'
  - src: findings/assets/roman-wfi-saturation-bleed-trail-measurement/fig_montage.png
    label: 'Level-2 stamp montage (81 x 521 px, asinh scale) for the brightest saturated targets per programme plus unsaturated controls; red line is the catalogue row. Axis lengths are printed per panel.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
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
- label: Searched
  value: 12 exposures, 7828 isolated bright targets selected, 7821 quality measurements (corridor mask <=30%)
  dim: '1049 (60 s), 1062 (307 s), 1084 (294 s, F158 601 s); catalogue AB bins <15 to 19-20; all 18 detectors of selected exposures'
- label: Bleed axis
  value: '+x row (pooled saturated AB<17 median length_beyond8@20 is largest in this direction)'
  dim: 'Opposite column, row directions, shifted column (+41 px) and unsaturated stars are controls in the tables'
- label: Length vs AB (pooled saturated)
  value: 'AB <15: median xp-length 17 px, corridor sum 5.34e+04 nJy (n=485); AB 15-16: median xp-length 10 px, corridor sum 1.41e+04 nJy (n=803); AB 16-17: median xp-length 5 px, corridor sum 5.26e+03 nJy (n=967); AB 17-18: median xp-length 3 px, corridor sum 1.97e+03 nJy (n=793); AB 18-19: median xp-length 0 px, corridor sum 566 nJy (n=619); AB 19-20: median xp-length 0 px, corridor sum 477 nJy (n=154)'
  dim: 'length_beyond8 at 20 sigma_3col, beyond 8 px from core; see tables for 5 and 100 sigma'
- label: Onset (photometry truncation)
  value: '1049 f062: onset bin 16-17 (satfrac 0.95, median len 0 px); len>25 px bin <15; 1049 f158: onset bin 16-17 (satfrac 0.52, median len 0 px); len>25 px bin none; 1062 f062: onset bin 18-19 (satfrac 0.56, median len 0 px); len>25 px bin <15; 1062 f158: onset bin 17-18 (satfrac 0.57, median len 3 px); len>25 px bin none; 1084 f106: onset bin 17-18 (satfrac 0.55, median len 4 px); len>25 px bin none; 1084 f158: onset bin 18-19 (satfrac 0.50, median len 1 px); len>25 px bin none; 1084 f184: onset bin 16-17 (satfrac 0.69, median len 6 px); len>25 px bin none'
  dim: 'Faintest AB bin with saturated fraction >0.5 or median axis length >10 px, per programme/filter'
- label: Planted / controls
  value: 'planted exact-recovery fraction: 1.000 (24/24)'
  dim: 'Synthetic constant trails (30-250 px) planted in a real L2 image, estimator rerun; unsaturated/row/shifted controls in tables'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Brightnesses, positions and saturation flags are from the public Level-4 catalogues.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Bleed length/luminosity vs catalogue AB measured on L2; onset AB per programme/filter in the tables'
  plot:
    mode: line
    x_label: Catalogue AB (kron) bin median, saturated
    y_label: 'Median xp length_beyond8 at 20 sigma (px)'
    y_ref: 10.0
    series:
    - label: "Pooled saturated median xp length"
      color: "#257de0"
      points:
      - [14.6, 17.0, 0.0]
      - [15.5, 10.0, 0.0]
      - [16.5, 5.0, 0.0]
      - [17.5, 3.0, 0.0]
      - [18.3, 0.0, 0.0]
      - [19.2, 0.0, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the public Level-4 catalogues and Level-2 images.'
  data_inputs: 'Public Roman bucket Level-2 calibrated images read by HTTP range requests (anonymous, read-only; images are not written to disk) and the existing per-exposure Level-4 catalogue caches in the project repository (read-only)'
---

## Evidence

Saturation in this release was previously quantified only as (a) catalogue-level saturated fractions in the LMC colour-magnitude censuses (programs 1018/1006, where the CMD truncates where stars saturate) and (b) next-exposure latent (persistence) images at the predecessor pixel. Neither entry measures the same-exposure bleed trail: how far charge blooms along the detector column from a saturated star, how much flux it carries, and at what catalogue brightness photometry becomes trail-contaminated. The Skydex index contains no bleed-trail entry (novelty check recorded in the frozen rules). This entry measures that missing instrumental law; it claims no new source, so known-object and Transient Name Server checks are not applicable, and the latent-image test for single-date sources is likewise not applicable to a same-exposure trail measurement (predecessor-pixel latents are a separate, already published observable).

## Measured

- **Sample (frozen before pixel inspection, dated rules in the bundle).** Exposures were taken earliest-first per programme/filter from the exposure indexes with a local Level-4 catalogue: 1049 F062 x2 + F158 x2 (60 s), 1062 F062 x2 + F158 x2 (307 s), 1084 F158 x2 (601 s each) + F184 x1 + F106 x1 (294 s each), all 18 detectors each (12 exposures; any catalogue-only expansion triggered by the predeclared rule is recorded in select_summary.txt in the bundle). Targets are isolated catalogue sources (no neighbour over 10% of target kron flux within 15 px), 270-3818 px from every detector edge, in AB(kron) bins <15 to 19-20, capped at 6 per exposure/detector/bin/saturation-flag: 7828 targets. Catalogue-saturated means image_flags bit 2 set (the persistence entry's definition); psf_flags and the pixel peak are also recorded.
- **Estimator.** Level-2 data+DQ are read by HTTP range requests (nothing written to disk). Per detector-exposure, sky and sigma_pix are whole-image median/MAD in the L2 nJy-per-pixel scale. For each target a 521x521 px stamp is cut; pixels within 4 px of other catalogue sources are masked (core 8 px never masked). The primary profile sums 3 pixels across the trail at offsets 9-260 px; length_beyond8 at 5/20/100 x sigma_3col allows gaps of at most 3 sub-threshold steps and is reported per direction (+y/-y column, +x/-x row). Trail luminosity is the unmasked 5-pixel-wide corridor sum per direction; masked fractions and DQ fractions are recorded per corridor. Headline medians use targets with at most 30% masked in any corridor (7821 of 7828 measured rows).
- **Bleed axis and length law.** Pooled catalogue-saturated AB<17 targets give the largest median length along +x row; the opposite column direction, both row directions, a column shifted 41 px, and unsaturated stars in the same bins are the controls (all in headline.csv). Pooled saturated medians: AB <15: median xp-length 17 px, corridor sum 5.34e+04 nJy (n=485); AB 15-16: median xp-length 10 px, corridor sum 1.41e+04 nJy (n=803); AB 16-17: median xp-length 5 px, corridor sum 5.26e+03 nJy (n=967); AB 17-18: median xp-length 3 px, corridor sum 1.97e+03 nJy (n=793); AB 18-19: median xp-length 0 px, corridor sum 566 nJy (n=619); AB 19-20: median xp-length 0 px, corridor sum 477 nJy (n=154). By programme: 1049 AB15-16 2 px (n=193) AB16-17 0 px (n=277) AB17-18 0 px (n=37); 1062 AB15-16 11 px (n=226) AB16-17 5 px (n=269) AB17-18 2 px (n=333); 1084 AB15-16 11 px (n=384) AB16-17 7 px (n=421) AB17-18 3 px (n=423). Lengths at 5 and 100 sigma are tabulated alongside the 20-sigma headline so the threshold dependence is visible; the 20-sigma length is the operational number recommended here.
- **Luminosity.** Median axis corridor sums (5 px wide, offsets 9-260 px, unmasked pixels) are in headline.csv/pooled_prog.csv per bin and programme, with the opposite-direction and row sums as controls. Because saturated catalogue fluxes (kron, psf) are themselves biased by charge loss, sums are reported in absolute L2 nJy and as medians per catalogue-AB bin, not as a fraction of a trusted total flux.
- **Onset / where photometry truncates.** Per programme/filter, the faintest AB bin with saturated fraction over 0.5 or median axis length over 10 px (and the over-25-px bin) is: 1049 f062: onset bin 16-17 (satfrac 0.95, median len 0 px); len>25 px bin <15; 1049 f158: onset bin 16-17 (satfrac 0.52, median len 0 px); len>25 px bin none; 1062 f062: onset bin 18-19 (satfrac 0.56, median len 0 px); len>25 px bin <15; 1062 f158: onset bin 17-18 (satfrac 0.57, median len 3 px); len>25 px bin none; 1084 f106: onset bin 17-18 (satfrac 0.55, median len 4 px); len>25 px bin none; 1084 f158: onset bin 18-19 (satfrac 0.50, median len 1 px); len>25 px bin none; 1084 f184: onset bin 16-17 (satfrac 0.69, median len 6 px); len>25 px bin none. Photometry of sources inside a saturated star's axis corridor at separations under the tabulated length is trail-contaminated at the 20-sigma level; the onset bins are the practical truncation limits for catalogue work in these programmes/filters (exposure time is confounded with programme: 60 s in 1049 vs 307 s in 1062 and 294-601 s in 1084, filter by filter, so the 1049 onset is expected brighter by roughly the exposure-time ratio in fluence terms; no fluence law is claimed).
- **Detector/filter splits.** Per-detector saturated AB<18 axis medians: 5-7 px across 18 detectors with saturated AB<18 targets (per-detector medians in tables; n per detector in tables.txt) (full table with n in the bundle). Per-filter medians are the programme x filter headline table; filter differences at fixed programme are stated there and are not interpreted beyond zeropoint/exposure differences.
- **Controls and planted proof.** Unsaturated same-bin stars, opposite-direction, row-direction and shifted-column lengths/sums are tabulated per bin (headline.csv) and summarised in summary.txt in the bundle. Synthetic constant-amplitude trails (30/80/150/250 px at 50 and 200 x sigma_pix) planted in empty pixels of a real selected Level-2 image and rerun through the identical estimator: planted exact-recovery fraction: 1.000 (24/24) (planted.csv in the bundle).

## Inferred

A user with a catalogue AB for a bright star can now predict, per programme/filter, the median same-exposure trail length and corridor flux along +x row and the brightness below which trails at the 20-sigma level cease to be the median behaviour. Two cautions are load-bearing. First, catalogue AB for saturated stars is biased faintward (charge is lost to the trail and beyond), so the law is an operational catalogue-to-trail mapping, not a true-flux relation; the psf-flux AB column in the working tables shows the same medians shift by the kron/psf offset. Second, medians hide the target-to-target scatter (segmentation, sub-pixel position and neighbour masking all matter at the few-pixel level); individual trails should be checked in pixels, as the montage illustrates. Nothing here re-adjudicates any named source that sits near a saturated star; it supplies the trail length/luminosity such checks should use.

## Confidence

Confidence in the axis identification and in the pooled median lengths is moderate to good where bin counts are large and the row/shifted/unsaturated controls are near zero (see tables): the estimator is planted-tested on a real image, the controls are built into every measurement row, and 7821 quality targets span three programmes, nine programme/filter combinations in the plan and all 18 detectors. Confidence is lower for the brightest bin (<15), where counts are small per programme/filter and catalogue AB is most biased, for any single detector (counts per detector are printed in per_detector.csv), and for the exact onset bin, which moves by one bin if the 10-px criterion is replaced by a saturated-fraction-only criterion (both are tabulated so the reader can recompute it).

## Left out

- True-flux calibration: no attempt is made to recover the unsaturated flux of saturated stars from trail luminosity; catalogue AB bias is stated, not corrected.
- Programs other than 1049/1062/1084 (including the LMC fields 1018/1006, where crowding defeats the isolation cut) and filters outside the selected plan are not measured.
- Trail width beyond the frozen 3-pixel profile / 5-pixel corridor, and trails longer than 260 px (the margin limit), are not measured; lengths are censored at 252 px beyond the 8-px core by construction.
- Persistence/latent images in successor exposures are the separate published measurement and are not re-measured here; cross-exposure trail+latent combinations are left out.
- No detector hardware correction is recommended: per-detector medians are reported with counts, confounded as they are with the sampled exposures.

## Open questions

- A fluence-based law (trail length vs measured peak-pixel fluence, using the recorded peak_njy) could be tighter than the catalogue-AB law and would separate exposure-time from zeropoint effects; the working tables carry the peak column needed for it.
- Whether the trail luminosity plus catalogue flux recovers the true flux for moderately saturated stars (AB 17-19) is testable against unsaturated stars of known flux in shorter exposures of the same field; not attempted here.

## Reproduce

The attached code bundle contains the dated frozen rules, the catalogue-only selection, the Level-2 range-read measurement with the trail estimator, the planted-trail proof, the analysis tables, the figure script and this entry's builder, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are not bundled; the measurement reads only the needed detector-exposures from the public bucket. The working row-level measurement table is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
