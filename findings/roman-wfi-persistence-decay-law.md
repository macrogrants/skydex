---
id: roman-wfi-persistence-decay-law
name: 'Roman WFI persistence (latent images): measured decay law in programs 1084 and 1049'
short_description: 'Forced L2 photometry: saturated latents are 30-100 nJy at lag 1, 0.2x at lag 2; fraction varies with brightness'
claim: 'Measurement only; no new source is claimed. Forced aperture photometry on Level-2 pixels at the exact predecessor detector pixel, in the next one to three exposures, for 8,205 predecessor targets in 12 exposure triples (program 1084, 297 s exposures, and program 1049, 60 s exposures), gives the operational persistence law for same-filter, equal-exposure-time pairs. For saturated predecessors (catalogue saturation flag) the lag-1 latent is an absolute flux, not a constant fraction of the star: median 97 nJy at AB<15, 100 nJy at AB 15-16, 82 nJy at AB 16-17, 48 nJy at AB 17-18 and 30 nJy at AB 18-19 (kron AB), i.e. fractions of kron flux of 1.7e-5, 4.4e-5, 9.3e-5, 1.35e-4 and 1.56e-4. The often-quoted 1.2e-4 fraction is therefore only appropriate near AB 17-18 for saturated stars; it overestimates the fraction for AB<16 saturated stars by a factor of about 3 to 7. Unsaturated predecessors give median lag-1 fluxes of at most about 8 nJy at AB 16-20 (0.2 nJy at AB<15, 4-8 nJy at AB 15-20), against shifted-pixel controls with median about 0 nJy. The lag-2 latent is about 0.20 of lag-1 for saturated AB 16-18 predecessors (paired median, F1>30 nJy), and lag-3 about 0.13 of lag-1 by ratio of medians. The 60 s program 1049 saturated AB 16-18 lag-1 median is 39 nJy (fraction 4.7e-5), about 0.4 of the fraction in the 297 s program 1084 at the same brightness and filter (F158), so the fraction also depends on predecessor fluence/exposure time, not on catalogue flux alone. Per-detector medians for saturated AB 16-18 span a factor of about 3 (5.8e-5 to 2.0e-4 in fraction), but detector is confounded with the sampled date/filter blocks in this design, so no per-detector correction is recommended from these data. Positive controls (12 known latent positions from the program-1084 population study) are recovered 12/12 above 3 sigma with median measured/catalogue aperture flux 1.05, and planted stamps are recovered with median ratio 1.00.'
claim_type: measurement
status: candidate
kind: persistence-decay-law-measurement
batch_count: 8205
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-wfi-persistence-decay-law/persistence_law.png
    label: 'Left: median lag-1 latent flux (ap02 equivalent, nJy) versus predecessor AB, saturated and unsaturated. Centre: median latent flux by lag for saturated AB 16-18 predecessors in programs 1084 (297 s) and 1049 (60 s). Right: per-detector median lag-1 fraction for saturated AB 16-18, with the 1.2e-4 reference line; detector blocks are confounded with date/filter (see text).'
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
- Roman WFI program 1084
- Roman WFI program 1049
summary_rows:
- label: Searched
  value: 12 exposure triples, 8,205 predecessor targets, 17 detectors sampled (wfi06 not in sample)
  dim: '1084 x8 triples (2026-10-01 to 2026-12-01; F158/F106/F129, 297 s); 1049 x4 triples (2026-10-24; F062/F158, 60 s); lags 1, 2, 3 plus two shifted controls per target'
- label: Lag-1 law, saturated (median flux, fraction of kron)
  value: 'AB<15: 97 nJy, 1.7e-5; 15-16: 100 nJy, 4.4e-5; 16-17: 82 nJy, 9.3e-5; 17-18: 48 nJy, 1.35e-4; 18-19: 30 nJy, 1.56e-4'
  dim: 'Per-target scatter (16-84%) is a factor of about 2-3 in fraction within a bin; unsaturated medians are at most about 8 nJy'
- label: Decay
  value: 'lag2/lag1 = 0.20 (paired median, saturated AB 16-18, F1>30 nJy, n=851); lag3/lag1 = 0.13 (ratio of medians)'
  dim: 'Ratio-of-medians lag2/lag1 = 0.22-0.23 for saturated AB<=19; weighted-mean ratios are larger and are not quoted as the headline (see tables)'
- label: Exposure-time dependence
  value: '1049 (60 s) saturated AB 16-18 lag-1: 39 nJy, 4.7e-5 vs 1084 (297 s): 60 nJy, 1.15e-4'
  dim: 'Same F158 filter in both programs: 1049 fraction about 0.4 of 1084'
- label: Controls
  value: 'Positive (known latents): 12/12 >3 sigma, median measured/catalogue = 1.05; planted stamps: median recovered/expected = 1.00 (n=12)'
  dim: 'Shifted pixels (+37,-29) and (-29,+41): median flux about 0 nJy in every brightness bin; lag-3 is a control only in the qualified triples'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1084 and 1049; data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor fluxes and known latent control positions are from the public Level-4 catalogues and the published program-1084 population study in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1084, 1049
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Saturated lag-1 latents are ~30-100 nJy (not a constant fraction above AB 16); lag 2 is ~0.2 of lag 1
  plot:
    mode: line
    x_label: Predecessor AB (kron) bin centre, saturated lag-1
    y_label: Median latent flux (nJy) / fraction of kron flux
    y_ref: 1.2
    series:
    - label: "Median lag-1 latent flux, saturated (nJy)"
      color: "#257de0"
      points:
      - [14.5, 97.0, 0.0]
      - [15.5, 100.0, 0.0]
      - [16.5, 82.0, 0.0]
      - [17.5, 48.0, 0.0]
      - [18.5, 30.0, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the public bucket catalogues and Level-2 images.'
  data_inputs: 'Public Roman bucket Level-4 per-exposure catalogues and Level-2 calibrated images read by HTTP range requests (anonymous, read-only; images are not written to disk); the existing program-1084/1049 catalogue caches and exposure tables in the project repository (read-only); the published pop_latent.csv population list for positive controls only'
---

## Evidence

Latent (persistence) images were already established in this release by the program-1084 population study (a catalogue-level, lag-1, detection-selected count) and by eleven per-source latent-image checks (PR 659-668 and 709) and the M13 tier-B check (PR 652), all summarised in the project README. Those works state a single lag-1 fraction of about 1.2e-4 of the predecessor star flux (kron), and about 0.19 of that again at lag 2, and require a predecessor-pixel check for any single-date claim. They do not measure the fraction as a function of predecessor brightness, saturation, exposure time or detector with unbiased (forced) photometry, and the lag-1 population was restricted to latents already detected in the successor catalogue. This entry measures that missing law; it does not re-adjudicate any named source.

The attached figure shows the median lag-1 latent flux by predecessor brightness for saturated and unsaturated predecessors, the lag decay in the two programs, and the per-detector medians.

## Measured

- **Sample (frozen before measuring, dated rules in the bundle).** Exposure triples are three consecutive exposures with the same filter, exposure times within 2%, gaps under 15 min and pointing-centre shifts over 60 arcsec between successive exposures (same-pointing repeats, where a latent is inseparable from its star, are excluded by design). Eight non-overlapping triples were taken from program 1084 (six dates, 2026-10-01 to 2026-12-01; F158 six triples, F106 and F129 one each; 297 s) and four from program 1049 (2026-10-24; F062 and F158; 60 s). Detector subsets rotate per triple in the implemented blocks wfi01-05, wfi07-12 and wfi13-18 (wfi06 is in no sampled block and is therefore not measured; this gap in the implemented rotation, versus the wfi01-06 block named in the frozen rules, is stated here and in the tables). Predecessor targets are catalogue sources on the sampled detectors, isolated from brighter neighbours, in seven AB(kron) bins from <15 to 21, at most 25 per bin/detector/triple by seeded shuffle: 8,205 targets in total. Rows with a real sky source at the latent pixel in the successor catalogue (aperture flux over 0.5% of the predecessor kron flux, a threshold 50x above the expected latent), rows with any DQ-flagged pixel inside the aperture, and (for lag 2/3) rows where a bright source sat on the pixel in the intervening exposure, are excluded from fits and kept flagged in the working tables.
- **Measurement.** Level-2 data and DQ are read by HTTP range requests (about 9 s per detector-exposure); nothing is written to disk. The primary flux is an aperture sum of radius 1.818 px (the 0.2 arcsec aper02 equivalent) at the exact predecessor catalogue pixel, sky-subtracted with a clipped 10-16 px annulus median (catalogue sources masked in the annulus), converted with the file nJy-per-pixel scale. A 0.4 arcsec aperture is also recorded (median growth flux04/flux02 = 1.47 for detected saturated lag-1 latents, so latents are broader than a point source at this scale and the ap02-equivalent numbers here should not be read as total latent flux). Every target is also measured at two shifted pixels in the same successor image and, where available, at lag 3: 73,857 measurements in total, no failed image reads.
- **Lag-1 law.** Saturated predecessors: median fluxes 97, 100, 82, 48 and 30 nJy in the AB bins <15, 15-16, 16-17, 17-18 and 18-19, with median fractions of kron flux 1.7e-5, 4.4e-5, 9.3e-5, 1.35e-4 and 1.56e-4. Unsaturated predecessors in the same bins give 0.2, 4.2, 7.8, 7.9 and 8.7 nJy (and 4.2 and 1.5 nJy at AB 19-20 and 20-21), against shifted-pixel medians of about -0.4 to +3 nJy in every bin. Within-bin scatter for saturated stars is large: e.g. AB 16-17 fractions run 1.8e-5 to 1.6e-4 (16-84%). Using psf_flux or aper04 predecessor fluxes instead of kron changes the saturated medians by at most about 25% (kron/psf is 1.0-1.3 for the saturated bins; it rises to about 3-5 only for the faint unsaturated bins, where kron is not a good denominator and absolute nJy is the meaningful quantity). A power-law fit to the binned weighted means, as predeclared, gives slope -0.79 for log fraction versus log kron flux at lag 1 (i.e. latent flux grows only as about kron^0.2), but that weighted fit is dominated by the brightest targets; the bin medians in the table are the recommended operational form.
- **Decay.** For saturated AB 16-18 predecessors the paired per-target lag-2/lag-1 median (restricted to lag-1 flux >30 nJy, n=851) is 0.20, and the ratio of medians over all paired saturated AB<=19 targets is 0.23 (lag-1 median 64.6 nJy, lag-2 median 15.1 nJy, n=1,916). Lag-3/lag-1 by ratio of medians is 0.13. Per-bin lag-2/lag-1 ratios of medians for saturated stars run from 0.12 (AB 18-19) to 0.30 (AB<15). In program 1049 the lag-2 and lag-3 medians are nearly equal (18.9 and 17.4 nJy for saturated AB 16-18), so the simple geometric decay is at best approximate there; lag-3 is also the least clean lag (two intervening exposures can contribute).
- **Program/filter/exposure-time dependence.** Saturated AB 16-18 lag-1 medians: program 1084 F158 55 nJy (fraction 1.07e-4, n=803), F106 70 nJy (1.35e-4, n=125), F129 73 nJy (1.37e-4, n=139); program 1049 F158 40 nJy (4.4e-5, n=37), F062 37 nJy (4.9e-5, n=74). At fixed filter F158 and fixed AB 16-18, the 60 s program gives about 0.4 of the fraction of the 297 s program. Within program 1084 the three filters agree within about 30% in fraction at fixed AB bin. Start-to-start gaps are about 5.5 min in program 1084 and about 2 min in program 1049, so elapsed time and predecessor fluence (exposure time) are confounded between programs; within a program the lag step and the elapsed time step are the same thing. No separation of "per-exposure decay" from "per-minute decay" is possible in this sample, and none is claimed.
- **Detector dependence.** Per-detector median fractions for saturated AB 16-18 at lag 1 range from 5.8e-5 (wfi07) to 2.0e-4 (wfi04), with most detectors between 8.5e-5 and 1.7e-4. Detectors were sampled in rotating blocks tied to triples, so detector is confounded with date, filter and program mix; a formal chi-square against a pooled value is huge with formal errors and is not interpretable as a pure hardware effect. No per-detector correction is recommended from these data; the spread is reported as an additional factor-of-about-2 uncertainty on any single-detector prediction.
- **Positive controls and planted proof.** Twelve known latent positions (P1084_T61, T63, T66, T67 on 2026-12-01, from the published population list, saturation flag set, catalogue S/N at least 5, at most three earliest rows per position) are measured at their catalogue pixels in the successor exposures: 12/12 above 3 sigma, median measured/catalogue ap02 flux 1.05 (range 0.85-1.19). These controls are detection-selected and are not used in the law fits. Twelve synthetic stamps (real isolated-star cutouts scaled to known aperture fluxes, added to empty pixels of a real Level-2 image) are recovered with median measured/expected 1.00 (16-84%: 0.95-1.07). An earlier in-run planted test failed because its stamp contained NaN pixels; it is kept in the tables as a record and superseded by the standalone test.

## Inferred

The predecessor-pixel check required by AGENTS_COMMON (saturated or AB < about 17 star at the same pixel one or two exposures earlier) is supported and quantified: at lag 1 a saturated AB 17-18 predecessor leaves about 48 nJy (ap02 equivalent, AB about 27.2), i.e. 1.35e-4 of its kron flux, and at lag 2 about 0.2 of that again. Three refinements matter for other agents. First, the fraction is not constant: for saturated predecessors brighter than AB 16 the expected latent flux saturates near 80-100 nJy while the fraction falls to 1.7-4.4e-5, so a constant 1.2e-4 fraction applied to an AB 14 star would overpredict its latent by about a factor of 7 (in flux, roughly 1.2e-4 x 5.5e6 nJy = 660 nJy predicted versus about 97 nJy measured median). Second, unsaturated predecessors, even at AB 16-17, leave at most about 8 nJy median, so the saturation flag (or peak-pixel fluence) is a much better predictor than total flux alone; the AB < about 17 rule of thumb in AGENTS_COMMON is conservative for unsaturated stars and should be read together with the flag. Third, exposure time matters: a 60 s predecessor at the same catalogue flux leaves about 0.4 of the fraction of a 297 s predecessor, at least for saturated AB 16-18 in F158. Cross-filter latents (predecessor and successor in different filters) were not measured here: in program 1084 the filter-change pairs repeat the same pointing (shift about 0) and are excluded by the shift cut, so no statement about cross-filter fractions is made. Nothing in this measurement re-adjudicates the eleven published latent-check follow-ups (PR 659-668, 709) or any other named source; it supplies the decay parameters those checks can use.

A practical recipe for a claimed faint source: if a saturated predecessor with kron AB in [15,19] sat within about 2 px of the detection pixel in the previous exposure, expect a latent of roughly 30-100 nJy (ap02 equivalent) at lag 1 and about one fifth of that at lag 2, with a factor of about 2-3 target-to-target scatter, and up to a factor of about 3 between detectors; if the predecessor was unsaturated, expect at most about 8 nJy median at lag 1 whatever its total flux in AB 16-20; shift the pixel by tens of pixels as a control, as done here.

## Confidence

Confidence in the lag-1 saturated medians and in the lag-2/lag-1 ratio of about 0.2 is moderate to good: the sample is large (thousands of targets per bin at AB 16-19), shifted controls are centred on zero in every bin, planted stamps recover to 5%, and known latents recover to 5% in median flux. Confidence in the exact form at the extremes is lower: AB<15 saturated medians rest on 262 targets whose kron fluxes (and catalogue centroids, for bleeding saturated stars) are themselves uncertain, which can mimic part of the falling fraction; the 1049 F158 saturated AB 16-18 subset has only 37 targets; and lag-3 is contaminated by construction at some level. Weighted-mean fractions are systematically larger than medians because weights favour the brightest targets and positive outliers (real sources at the pixel below the contamination threshold); they are tabulated in the bundle but the medians are the headline. Detector-to-detector differences cannot be separated from date/filter/program in this rotation design.

## Left out

- Cross-filter predecessor/successor pairs (excluded by the >60 arcsec shift cut in program 1084; not measured in program 1049 beyond its within-filter triples). A latent from an F184 predecessor seen in an F158 successor exposure at a repeated pointing is outside this measurement.
- Predecessor peak-pixel fluence was not measured (that would require downloading every predecessor image); saturation is proxied by the catalogue flag and kron flux. A fluence-based law may be tighter than the flux-based bins here.
- Same-pointing repeats (shift under 60 arcsec), where the latent sits on its own star, are excluded by design; nothing is said about the resulting photometric bias on the star itself.
- wfi06 is not measured: the implemented first block was wfi01-05 (range(1,6)) rather than the wfi01-06 named in the frozen rules, a selection-code deviation found when writing this entry; 17 detectors are sampled and the gap is not filled. Detectors other than the sampled block in a given triple are not measured for that triple.
- Elapsed-time versus exposure-count decay cannot be separated (gaps are near-constant within a program), and exposure times other than 60 s and 297 s are not sampled.
- The 0.4 arcsec aperture growth (median flux04/flux02 = 1.47 for detected saturated latents) is reported as a diagnostic only; the law quoted is for the ap02-equivalent aperture, matching the catalogue quantity used in the earlier population study.
- No individual named source is checked here; the eleven published latent-image follow-ups stand on their own per-source tests.

## Open questions

- A predecessor peak-pixel (or full-well) fluence law, using predecessor Level-2 images for a subset, would test whether the AB<15 saturation of latent flux is a trap-filling cap at fixed fluence rather than a catalogue-flux artefact.
- Cross-filter pairs at shifted pointings (e.g. the program-1049 filter-change exposures, or program-1084 visits where the filter changes between dither steps) would give the fraction when predecessor and successor zeropoints differ; the operational catalogue ratio there needs the exposure-time and zeropoint bookkeeping stated in the rules.
- A detector-block design orthogonal to date/filter would be needed to turn the apparent factor-of-about-3 per-detector spread into a hardware correction.

## Reproduce

The attached code bundle contains the dated frozen rules (with one pre-measurement amendment on aperture weights), the exposure-triple and target selection, the Level-2 range-read measurement (with its own copy of the range reader), the standalone planted-stamp proof, the primary fits, the supplementary median breakdowns, and the figure script, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are not bundled; the measurement script reads only the needed detector-exposures from the public bucket and writes nothing to disk for them. The working row-level measurement table (73,857 rows) is not bundled (about 23 MB); the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
