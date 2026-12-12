---
id: roman-kepler-wd-candidate-forced-photometry-follow-up
name: "Roman commissioning images: forced pixel photometry follow-up of the seven Kepler white-dwarf-candidate pair passers"
short_description: "Forced pixels: no visit-1 repeat for the Kepler pair passers; one downgraded to artefact, two remain unresolved"
claim: "A frozen forced-photometry follow-up was applied to the seven Kepler program 1087 white-dwarf-candidate targets that passed the secondary pair screen of the earlier muse_wdvar search (PR842 limits entry): the three pixel-ratio-passing but single-visit unresolved objects J192059.92+511523.9, J192245.93+504553.4 and J193346.32+411037.1, plus the four pixel-ratio-failing passers as negative controls. Level-2 pixels were measured at catalogue positions in the exact paired exposures of both visit clusters (visit 0 on 2026-10-09/10 and visit 1 on 2026-11-03), using a 4-pixel aperture with border-median background, formal pixel errors plus the inherited 3.44 per cent Kepler jitter, and thresholds identical to the wdvar secondary screen. A frozen set of 24 disc-dwarf controls from the wdvar outputs was measured identically for the false rate. No object is variable-consistent under the frozen rules, which require a forced pass in both visits. J192059.92+511523.9 and J192245.93+504553.4 pass in visit 0 only and are flat in visit 1, so they remain indeterminate. J193346.32+411037.1 fails the forced thresholds in visit 0 itself (frac_range 0.101, chi-square p 6.9e-5, largest deviation 3.1 sigma) and is downgraded to artefact. The negative controls split two artefact and two single-visit indeterminate, and the disc controls pass the forced screen in 3 of 12 testable visit-0 groups and 0 of 15 visit-1 groups, so a visit-0 forced pass carries no excess over controls (Fisher exact p 0.24 for the three unresolved objects against disc visit-0 controls). Latent-predecessor checks are negligible for every surviving group. Forced photometry therefore does not upgrade any of the three unresolved objects; it downgrades one and leaves two unresolved with quantified pair differences."
claim_type: null-result
status: candidate
kind: wd-forced-photometry-follow-up
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-kepler-wd-candidate-forced-photometry-follow-up/forced_vs_catalogue_7.png
    label: "Panels: forced 4-pixel aperture flux (blue, normalised per visit) and catalogue flux (orange dashed) for the seven Kepler passers in visit 0 (left) and visit 1 (right). The two still-unresolved objects show a visit-0 step that is absent in visit 1; J193346.32+411037.1 shows a smaller forced step that fails the frozen thresholds."
  - src: findings/assets/roman-kepler-wd-candidate-forced-photometry-follow-up/disc_control_passrate.png
    label: "Forced-pass rate among the 24 frozen disc-dwarf controls by visit: 3 of 12 testable visit-0 groups (0.250) and 0 of 15 testable visit-1 groups."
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
- Roman WFI program 1087
- roman-wd-candidate-within-visit-variability-search-limits
summary_rows:
- label: Sample (frozen)
  value: "7 passers (3 unresolved + 4 pixel-failing controls) + 24 disc controls; 86 forced measurements in the exact paired exposures of both visits"
  dim: "Disc set drawn by seeded RNG 20261212 from wdvar outputs before any pixel read, stratified 12 visit-0-testable + 12 visit-1-testable"
- label: Unresolved three, verdicts
  value: "J192059.92+511523.9 indeterminate; J192245.93+504553.4 indeterminate; J193346.32+411037.1 artefact"
  dim: "Variable-consistent requires a forced pass in BOTH visits; none repeats in visit 1"
- label: Negative controls (4)
  value: "2 artefact (J185701.25+455614.0, J192540.53+415105.1); 2 indeterminate single-visit (J185834.14+460552.2, J192734.48+411755.2)"
  dim: "The two indeterminate controls have low forced-over-catalogue ratios (0.17 and 0.21) as diagnostics; verdicts follow the frozen pass rules"
- label: Disc-control forced-pass rate
  value: "Visit 0: 3/12 (0.250); visit 1: 0/15 (0.000); pooled 3/27 (0.111)"
  dim: "All three visit-0 disc passers were also wdvar catalogue secondary passers; no control passes in both visits"
- label: Latent and planted checks
  value: "Latent fraction 0.0 for all 7 surviving groups; planted pixel recovery ratio 1.0000"
  dim: "Latent test required for any surviving pair; planted 40 per cent Gaussian recovered within the frozen 0.5-1.5 bound"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087; data processed and served by the Roman Science Operations Center at STScI (MAST). Target lists and catalogue fluxes: the read-only pm and muse_wdvar products."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1087
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No variable-consistent object; one downgraded to artefact, two still unresolved, visit-0 false rate 3/12 in disc controls
  plot:
    mode: line
    x_label: Visit cluster (0 = 2026-10-09/10, 1 = 2026-11-03)
    y_label: Fraction of disc-control groups passing the forced screen
    y_ref: 0.5
    series:
    - label: "Disc controls, forced pass rate"
      color: "#257de0"
      points:
      - [0, 0.25, 0.0]
      - [1, 0.0, 0.0]
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the frozen sample, forced measurements, group statistics, latent checks and verdicts from the read-only wdvar products and the public bucket."
  data_inputs: "Read-only wdvar targets and light curves in the project repository; Level-2 pixel range reads and predecessor Level-4 catalogues from the public bucket (nothing kept); Skydex index in this repository"
---

## Evidence

This entry is a follow-up to the muse_wdvar limits entry (roman-wd-candidate-within-visit-variability-search-limits, PR842). That search found seven Kepler targets passing a secondary pair screen in visit 0 only, four failing a pixel aperture ratio test and three passing pixels (ratios 0.52 to 0.89) but left unresolved as a single visit without repetition. Its stated open question asked whether the three pixel-passing objects J192059.92+511523.9, J192245.93+504553.4 and J193346.32+411037.1 are genuinely variable, to be tested by a third visit cluster or by forced photometry. This follow-up does the forced-photometry test in the existing exposures of both visit clusters; it does not re-run the catalogue screen as the main result. Catalogue fluxes are used only for positions, exposure lists and comparison columns.

Novelty was checked first: the Skydex index was rebuilt on 2026-12-12 (commit bc40040bc20dd6038abe8e65b5ea01042d4f53dc, 657 findings) and a 5 arcsec cone search for each of the seven objects returned 0 matches. No forced-photometry entry for these objects exists; the method and scope here are distinct from the parent catalogue search. Inherited caveats are unchanged: the Kepler pm list is preliminary (second pass, 91.7 per cent of the tile), the Kepler white-dwarf classes are derived from velocities so members are candidates only, and the magnitude window is blind to white dwarfs hotter than about 10,000 K. White-dwarf candidacy itself is not re-claimed or re-tested.

Rules were frozen in a dated file on 2026-12-12 at 20:34 UTC, before any forced flux was read. One amendment at 20:37 UTC, based on point counts only and before any pixel read, stratified the disc-control draw so that visit 0 (the triggering visit) has a testable false rate. A second amendment at 21:04 UTC, before verdicts, corrected two implementation definitions: centroid shift is the difference of per-exposure centroid-minus-catalogue offsets (absolute pixels across detectors are incomparable), and one edge exposure is measured with the background box clipped to the detector. No threshold, sample item or verdict definition changed in either amendment.

The frozen sample is the 3 unresolved objects, the 4 pixel-failing passers as negative controls, and 24 disc-dwarf controls drawn by seeded RNG (20261212) from the read-only wdvar outputs: targets testable in the wdvar catalogue screen with median flux within a factor 2.5 of the passer range, stratified 12 with at least 2 visit-0 points and 12 with fewer than 2 visit-0 points but at least 2 visit-1 points. Forced photometry measures Level-2 pixels at the nearest catalogue position within 1.0 arcsec (maximum matched separation in the sample 0.18 arcsec) in the exact wdvar paired exposures: 86 measurements, all successful after the edge correction, no retained images. The primary aperture is 4 pixels with border-median background, identical to the wdvar pixel check for comparability; 2-pixel and 6-pixel radii are diagnostics only. Formal errors combine the pixel error array, the background-median error and the inherited Kepler jitter of 3.44 per cent in quadrature; the median total fractional error for the seven passers is 3.6 per cent per point. A planted test added a Gaussian of 40 per cent of the measured flux to one disc-control stamp in memory and recovered it with ratio 1.0000, inside the frozen 0.5 to 1.5 acceptance bound. The per-visit forced-pass criteria mirror the wdvar secondary screen exactly: at least 2 points, constant-flux chi-square p below 1e-5, frac_range at least 0.15, and largest deviation above 4 sigma. Verdicts are frozen as follows: artefact if the forced pass fails in the triggering visit 0, or a latent or centroid test fails on a surviving pair; variable-consistent only if the forced pass repeats in both visits with latent and centroid checks passing; otherwise indeterminate. A single-visit pass therefore cannot upgrade an object under these rules.

## Measured

- **J192059.92+511523.9 (unresolved, remained indeterminate).** Visit 0 (n=2, span 1.9 min): forced fluxes 16,564 and 22,447 nJy, pair fraction +0.302 +/- 0.052 (5.8 sigma in pair terms), frac_range 0.151, chi-square p 5.2e-9, largest deviation 4.7 sigma, forced pass; forced-over-catalogue max-min ratio 0.89, centroid shift 0.001 arcsec. Visit 1 (n=2): forced fluxes 21,489 and 22,363 nJy, pair fraction +0.040 +/- 0.051, frac_range 0.020, p 0.43, no pass. The visit-0 step is present in pixels at the catalogue size, but there is no repeat in visit 1, so under the frozen rules the object stays unresolved, not variable-consistent.
- **J192245.93+504553.4 (unresolved, remained indeterminate).** Visit 0 (n=2, span 2.0 min): forced fluxes 18,000 and 26,828 nJy, pair fraction +0.394 +/- 0.052, frac_range 0.197, p 5.9e-14, largest deviation 6.2 sigma, forced pass; ratio 0.54, centroid shift 0.024 arcsec. Visit 1 (n=3): forced fluxes 31,248, 30,320 and 32,373 nJy, frac_range 0.033, p 0.42, no pass. Single-visit forced pass only; indeterminate.
- **J193346.32+411037.1 (unresolved, downgraded to artefact).** Visit 0 (n=2, span 1.8 min): forced fluxes 27,158 and 22,160 nJy, pair fraction -0.203 +/- 0.051, frac_range 0.101, p 6.9e-5, largest deviation 3.1 sigma. All three frozen thresholds fail (frac_range below 0.15, p above 1e-5, deviation below 4 sigma), even though the forced-over-catalogue ratio is 0.57, similar to the wdvar pixel ratio. Visit 1 is flat (frac_range 0.006, p 0.82). Under the frozen rules a failed forced pass in the triggering visit is an artefact verdict for the pair excursion; this downgrades the object from the wdvar unresolved class.
- **Negative controls.** J185701.25+455614.0: visit 0 forced fluxes 32,541 and 37,132 nJy against catalogue 13,212 and 32,002 nJy, frac_range 0.066, p 0.009, no pass, artefact (ratio 0.10). J192540.53+415105.1: visit 0 forced 17,906 and 14,196 nJy against catalogue 19,819 and 4,957 nJy, frac_range 0.116, p 1.2e-5, largest deviation 3.4 sigma, no pass, artefact (ratio 0.09); visit 1 flat. J185834.14+460552.2: visit 0 (n=3 over 47.9 min) forced pass with frac_range 0.153 and p 3.6e-11 but forced-over-catalogue ratio only 0.17, and no visit-1 coverage, so indeterminate under the frozen pass rules. J192734.48+411755.2: visit 0 forced pass (frac_range 0.249, p 2.0e-21, ratio 0.21) with a flat visit 1 (frac_range 0.016), so indeterminate. The two indeterminate controls show that a 4-pixel aperture at a catalogue position can still register a visit-0 excursion for catalogue artefacts, at much reduced size; the diagnostic ratios and the radius dependence (for J185834.14+460552.2, frac_range 0.38 at 2 pixels, 0.15 at 4 pixels and 0.10 at 6 pixels) are reported in the tables and are not used to change frozen verdicts.
- **Disc-dwarf controls (false rate).** Of 12 testable visit-0 groups, 3 pass the forced screen (0.250): J191025.89+422246.7 (frac_range 0.282, n=3), J191808.57+501345.0 (0.256) and J192649.33+412814.9 (0.190), each of which was also a wdvar catalogue secondary passer. Of 15 testable visit-1 groups, 0 pass. Pooled rate 3 of 27 groups (0.111). No control passes in both visits. A Fisher exact test comparing the unresolved three (2 of 3 passing in visit 0) with disc visit-0 controls (3 of 12) gives p 0.24, so the visit-0 forced passes carry no statistically significant excess over the control false rate. Centroid shifts in passing groups span 0.001 to 0.16 arcsec, all below the frozen 0.3 arcsec limit.
- **Latent-predecessor test.** For every exposure in the 7 forced-passing groups (3 disc, 2 negative-control and 2 unresolved), no catalogue source brighter than the candidate was found within 6 pixels in either of the two preceding exposures on the same detector; the estimated latent fraction of each deviation is 0.0, PASS and negligible in every case. Latents therefore do not explain any surviving pair difference, following the AGENTS_COMMON latent test and the wdvar method in sec.7 of its rules.
- **Catalogue checks (2026-12-12).** Skydex index cones at 5 arcsec for the seven objects: 0 matches each, as recorded before the rules were frozen. No live SIMBAD, VSX or TNS query was made for this follow-up, and no claim rests on such a check; the parent wdvar entry records the same bycatch-only status for these objects.

## Inferred

Forced photometry answers the parent open question in the negative for upgrades and partially for downgrades. One of the three unresolved objects, J193346.32+411037.1, does not reproduce its catalogue excursion at the frozen size and significance in pixels and is reclassified as an artefact pair. The other two, J192059.92+511523.9 and J192245.93+504553.4, do reproduce a visit-0 pair step in 4-pixel aperture pixels at 0.54 to 0.89 of the catalogue size, with negligible latents and small centroid shifts, but show no step in visit 1 (pair fractions +0.040 +/- 0.051 and visit-1 frac_range 0.033 respectively). Because visit-0 forced passes also occur in 25 per cent of disc-control groups and in 2 of the 4 negative controls, a single-visit forced pass is not evidence of variability in this field geometry at these amplitudes. The defensible statement is narrow: in both visits combined, no object shows a repeating pixel pair excursion at or above the frozen 15 per cent semi-range, and the visit-0 systematics floor for a 2-exposure pair in Kepler is a forced-pass rate of roughly one in four testable disc groups in visit 0 and zero of 15 in visit 1 in this frozen sample.

The visit asymmetry itself is a measured result, not an assumption: every forced pass in the full frozen sample (7 of 7 groups: 2 unresolved, 2 negative controls, 3 disc) falls in visit 0, and every testable visit-1 group (22 groups across roles) is flat. That pattern matches the parent finding that catalogue pair excursions concentrate in visit 0 and points to a visit-0-specific cause, such as detector-pair blending differences between the two overlapping tile exposures, rather than to variability that would repeat a month later. Aperture-radius diagnostics support a blend contribution for the negative controls, whose 2-pixel excursions exceed their 6-pixel excursions, while the two unresolved visit-0 passes are more radius-stable (J192059.92+511523.9: 0.21, 0.15, 0.15 at 2, 4 and 6 pixels; J192245.93+504553.4: 0.22, 0.20, 0.18). Radius stability alone does not override the frozen both-visits rule or the control rate.

## Confidence

Confidence in the artefact downgrade of J193346.32+411037.1 is moderate to high: it fails all three frozen forced thresholds in visit 0, not a marginal single criterion, and visit 1 is independently flat. Confidence that neither remaining unresolved object can be upgraded is high under the frozen rules, because the verdict requires a both-visits repeat that is absent by large margins in visit 1 (frac_range 0.020 and 0.033 against a 0.15 threshold). Confidence in the disc false-rate point values is limited by sample size: 3 of 12 visit-0 groups has a wide binomial interval (roughly 0.05 to 0.57 at 95 per cent), and the stratified draw over-represents visit-0-testable discs relative to the wdvar disc population, so 0.250 should be read as the visit-0-testable stratum rate, not a tile-wide rate. The latent conclusion is strong within the stated method: zero predecessor sources within 6 pixels in all 32 checks. The planted recovery test verifies the aperture code on a synthetic Gaussian in a real stamp; it does not measure efficiency for blended real sources, which is instead bounded empirically by the negative and disc controls.

## Left out

- A third visit cluster. Only two clusters exist in the release for these targets; a future cluster with the same geometry is the cleanest remaining test for the two indeterminate objects.
- Photometry beyond the exact paired exposures: no new exposures were searched, and exposures where a target has no catalogue detection within 1.0 arcsec are unmatched by construction and excluded (none occurred in the 86-row sample after the edge correction).
- PSF-fitting forced photometry and comparison-star zero points: the frozen method is the wdvar-comparable 4-pixel aperture without per-exposure scale corrections, so detector-pair aperture systematics remain in the control rates by design. A PSF deblend could in principle separate neighbour flux that the aperture includes; that test is not in the frozen rules.
- Groups with fewer than 2 forced points in a visit (for example J185701.25+455614.0 and J185834.14+460552.2 in visit 1) cannot repeat a pair and are verdict-limited accordingly.
- Hot white dwarfs and the 8.3 per cent of the tile outside the preliminary second pass remain out of scope, inherited from the parent search.
- Live catalogue checks (SIMBAD, VSX, TNS) were not made; Skydex index cones only, as stated in Measured.
- The parent COSMOS tiers are untouched: this follow-up covers only the seven Kepler passers and their disc controls.

## Open questions

- What drives the visit-0-only pair excursions that survive even in 4-pixel aperture pixels? They occur in 2 of 3 unresolved objects, 2 of 4 negative controls and 3 of 12 disc controls, always in visit 0 and never in visit 1. A per-detector-pair PSF-versus-aperture comparison on the full Kepler catalogue, suggested by the parent entry, remains the direct way to settle the mechanism.
- Are J192059.92+511523.9 and J192245.93+504553.4 variable with a duty cycle or period that the visit-1 pair (about 2 minutes, one month later) would usually miss? The present data bound any repeating 15 per cent pair step in visit 1 but cannot exclude episodic or short-duty-cycle variability, and a third cluster or a denser cadence would be needed.
- Would PSF-fitting forced photometry at the same positions remove the negative-control visit-0 passes (ratios 0.17 and 0.21) while preserving the unresolved passes (ratios 0.89 and 0.54)? That separation, if achieved blind on controls, would sharpen the aperture test; it is not attempted here because the frozen verdicts had to stay comparable to the parent pixel check.

## Reproduce

The attached code bundle contains the frozen dated rules with dated amendments, the frozen-sample builder, the forced pixel measurement script with the planted recovery test, the per-visit group statistics, the latent-predecessor check and the verdict and figure script. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle: the frozen disc list, all 86 forced measurements, per-visit group statistics with catalogue comparisons, latent rows, verdicts and the planted and summary records. Level-2 images were read by HTTP range requests and predecessor Level-4 catalogues were deleted after use; nothing from the bucket is retained.
