---
id: roman-lmc-completeness-vs-crowding-limits
name: "Roman commissioning LMC field: completeness versus crowding in program 1018"
short_description: "Completeness vs magnitude x crowding in program 1018 (LMC bar): pixel-subset and catalogue-level injections"
claim: "Pixel injections (1350 realisations on wfi01/wfi07/wfi15, first date-A exposure; frozen empirical-PSF forced fit, SNR>=5) recover 0.987-1.000 at true mag 20.5-23.5, 0.947 at 24.5 and 0.671 at 25.5 pooled over quintiles; the top source-weighted quintile contains only 5 injected positions, so high-quintile cells are largely uninformative. Blank forced fits at the same random positions reach SNR>=5 at 49.8% of positions from neighbour flux in the stamp, so forced-fit recovery is not catalogue-detection completeness in this field. Catalogue-level injections (measured single-exposure errors/sharpness stratified by N30 quintile, 2000 trials per magnitude x quintile) give SNR>=10-plus-sharpness recovery of 0.91-0.96 at true F146 20.25-23.75 with no monotonic trend across N30 quintiles (quintile median densities 833 to 1326 sources within 30 arcsec; differences <=0.02). The ~5-9% loss at bright magnitudes is the sharpness cut, present at all magnitudes and crowding levels. Bins at >=24.25 mag use widened donor windows and are flagged unreliable. Blank catalogue controls recover 0/120000 at SNR>=10; inverted-flux controls recover 0 signed and 0.75-0.82 under an absolute-SNR diagnostic."
claim_type: null-result
status: candidate
kind: completeness-vs-crowding-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  figure: findings/assets/roman-lmc-completeness-vs-crowding-limits/fig_summary.webp
  figure_caption: "Left: d0 cut-source density map (10 arcsec cells). Centre: pixel-injection recovery (SNR>=5, frozen PSF fit on L2 subset) vs true magnitude per N30 quintile (Q3/Q4 cells have <=10 positions per magnitude and are shown with their binomial errors). Right: catalogue-level recovery (SNR>=10 plus sharpness, reliable bins only) per quintile."
  cutouts:
  - src: findings/assets/roman-lmc-completeness-vs-crowding-limits/fig_flux_nn.webp
    label: "Secondary diagnostic (Amendment A4): flux-consistent pixel recovery (SNR>=5 and 0.5<=fitted/true<=2) vs magnitude for Q0-Q2 (left), and fitted/true flux median with 16-84 percentile range vs magnitude (right, symlog scale)."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
summary_rows:
- label: Crowding metric
  value: "N30 = cut sources (SNR>=10, mag<=22.5, sharpness 0.35-1.10) within 30 arcsec; quintile medians 833/1065/1185/1261/1326; nn median 0.81 arcsec; N=1,452,904 (date-A reference catalogues)"
  dim: "source-weighted quintile edges approx 984/1129/1229/1290; the quintile contrast is a factor ~1.6 in median density"
- label: Catalogue-level recovery (reliable range)
  value: "0.91-0.96 at true mag 20.25-23.75 in all quintiles; no monotonic quintile trend (spread <=0.02)"
  dim: "2000 trials per mag x quintile; donors from uncut reference sample (Amendment A1); >=24.25 mag donor windows widened, unreliable"
- label: Pixel-injection recovery (L2 subset)
  value: "SNR>=5 forced-fit recovery pooled: 0.987 (20.5), 1.000 (21.5), 0.996 (22.5), 0.987 (23.5), 0.947 (24.5), 0.671 (25.5), n=225 per magnitude; flux-consistent secondary (0.5<=fitted/true<=2): 0.964/0.969/0.911/0.809/0.542/0.231"
  dim: "3 detectors (wfi07/wfi15/wfi01), first date-A exposure, empirical-PSF injections, frozen PSF-fit SNR>=5 recovery; full L4 pipeline not rerun"
- label: Controls
  value: "Blank: SNR>=5 at 672/1350 (49.8%), SNR>=10 at 44.8%; by nearest cut-source distance 84.7% within 0.5 arcsec (n=339), 35.8% at 0.5-1 arcsec. Inverted: signed SNR>=5 at 16.2%, absolute-SNR>=5 with negative flux at 83.0%"
  dim: "blank and inverted-flux injections at the same positions/magnitudes"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1018 (LMC field)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Completeness vs magnitude x crowding quintile in 1018; pixel subset plus catalogue-level, both labelled
reproduce:
  command: "See attached code bundle and run_all.sh; it rebuilds the crowding metric, the catalogue-level injections, the L2 pixel injections (images downloaded one detector at a time and deleted), the tables and figures from the public products and the cached LMC reference catalogues."
  data_inputs: "Public Roman bucket program 1018 L4 reference catalogues (cached by the earlier LMC work under work/lmc/lc) and L2/L4 products for exposure r0101801003001001001_0001 detectors wfi01/wfi07/wfi15"
---

## What was measured

This is a measurement entry, not a candidate claim. Program 1018 is the Roman LMC-bar field (865 exposures, all F146, single filter), the densest field in the commissioning release. The question is how complete a point-source catalogue is as a function of magnitude and local crowding. The crowding metric, frozen on 2026-12-12 before any injection (dated rules file in the code bundle), is N30: the number of other cut sources within a 30-arcsec radius, where the cut sample is the one used by the wave-5/6 LMC cluster searches (SNR >= 10, F146 <= 22.5, 0.35 <= sharpness <= 1.10) in the date-A reference catalogues (1,452,904 sources, 18 detectors). Source-weighted N30 quintile edges are approximately 984/1129/1229/1290, with quintile medians 833/1065/1185/1261/1326 sources within 30 arcsec, a median nearest-neighbour distance of 0.81 arcsec, and a median of 8 cut sources within 2 arcsec of a cut source. The quintile contrast is therefore only a factor ~1.6 in median 30-arcsec density: this field is crowded everywhere, and the 30-arcsec metric mostly tracks the large-scale bar gradient. Nearest-neighbour distance is reported as a secondary, blend-scale diagnostic.

Two injection measurements were made. (1) Pixel injections into a frozen L2 subset: the first date-A exposure (r0101801003001001001_0001) on detectors wfi07 (lowest per-detector median N30), wfi15 (mid) and wfi01 (highest), 450 positions per detector at true magnitudes 20.5-25.5 stratified by crowding quintile, using an empirical PSF stamp per detector built from bright isolated catalogue stars and the per-image counts-per-nJy conversion from the same stars. Recovery is a frozen PSF-fit measurement (15x15-pixel stamp, empirical PSF on a centroid grid, weighted by the L2 error array, constant background; recovered if SNR >= 5 and the fitted centroid is within 1.42 pixels of the injected position; SNR >= 10 also tabulated). This replicates a catalogue S/N cut; it does not rerun L4 detection, deblending, sharpness or flags, and neighbours inside the stamp are retained, not masked, because that confusion is the effect being measured. (2) Catalogue-level injections: 2000 trials per (true magnitude 20.25-25.75 x quintile), observed flux = true flux + Gaussian noise with the donor single-exposure psf_flux_err, sharpness taken from the same donor row (donors from the uncut reference sample, assigned to quintiles by the same N30 grid; see Amendment A1 in the rules file). Primary catalogue recovery is the cluster-search sample cut (SNR >= 10 and 0.35 <= sharpness <= 1.10). This measures recovery through the catalogue cuts given the measured error distribution in each crowding bin; it does not measure pixel detection or blending, and is labelled catalogue-level throughout.

## Results

Catalogue level (reliable range, true mag <= 23.75): SNR>=10-plus-sharpness recovery is 0.91-0.96 in every N30 quintile with no monotonic trend (quintile spread <=0.02 at fixed magnitude; e.g. at 22.25 mag: Q0 0.934, Q1 0.938, Q2 0.945, Q3 0.943, Q4 0.935, binomial errors ~0.005). The 4-9% loss is present at bright magnitudes where the S/N cut is not binding, i.e. it is the sharpness cut acting on donor sharpness values. Splitting donors by nearest-neighbour distance (<1.1 arcsec vs >=1.1) changes recovery by at most ~0.03 at representative magnitudes (21.75-23.75), with ~75% of donors in the <1.1 arcsec group. At >=24.25 mag the donor windows widen (to +-1.5/+-3.0 mag) because the reference catalogue thins rapidly, and the tabulated values there (including an apparent quintile divergence at 24.75 driven by different donor widths per quintile) are flagged unreliable and no claim rests on them. Blank catalogue controls recover 0/120000 trials at SNR>=10 plus sharpness (1 trial at SNR>=5); inverted-flux controls recover 0 signed, and 0.75-0.82 under the absolute-SNR diagnostic, i.e. the negative injections are detected as negative excursions at the rate expected from their own flux, and the signed pipeline does not turn them into sources.

Pixel level, primary frozen measurement: pooled forced-fit recovery (SNR>=5, centroid within 1.42 pixels) is 0.987, 1.000, 0.996, 0.987, 0.947 and 0.671 at true magnitudes 20.5, 21.5, 22.5, 23.5, 24.5, 25.5 (n=225 each, all three detectors); at SNR>=10 the corresponding values are 0.987, 1.000, 0.996, 0.982, 0.929, 0.578. By cut-equivalent N30 quintile pooled over magnitudes, recovery is Q0 0.946 (n=840), Q1 0.913 (n=299), Q2 0.895 (n=171), Q3 0.886 (n=35) and Q4 1.000 (n=5, uninformative): the area-weighted random positions almost never reach the top source-weighted quintiles (only 17 of 1350 positions have no cut source within 2 arcsec), so per-(magnitude x quintile) cells with n>=15 exist only for Q0-Q2, and within those the only clear quintile decline is at the faintest magnitude (25.5: Q0 0.750 n=140, Q1 0.596 n=52, Q2 0.444 n=27). The controls expose what the forced fit measures in this field: at blank positions (no injection) the same fit reaches SNR>=5 at 49.8% of positions (44.8% at SNR>=10), rising to 84.7% where a cut source lies within 0.5 arcsec of the position (n=339) and 35.8% at 0.5-1 arcsec (n=597); inverted injections still produce signed SNR>=5 fits at 16.2% of positions. In other words, a 15x15-pixel stamp at a random position in program 1018 usually contains neighbour flux that a single-PSF-plus-constant fit absorbs, so this frozen recovery is an upper bound on detection completeness, not a catalogue-detection efficiency. The secondary flux-consistent diagnostic (Amendment A4, added after the primary results: primary criteria plus 0.5<=fitted/true flux<=2) degrades much earlier: pooled 0.964, 0.969, 0.911, 0.809, 0.542, 0.231 across the same magnitudes, and at 25.5 falls from Q0 0.286 (n=140) to Q2 0.074 (n=27). The fitted/true flux scatter itself grows faintward (16-84 percentile ranges: 0.947-1.026 at 20.5; 0.657-4.301 at 24.5; median 1.58 with 31% negative at 25.5), which is the direct crowding signature in the pixel data: neighbour light inside the stamp biases the flux long before it drops the forced S/N below 5.

## What this does and does not imply for LMC searches

In the pixel subset, the measured limits are: forced-fit detection-level recovery is essentially complete to F146 23.5 and 0.95 at 24.5 in the sampled (mostly Q0-Q2) positions, but flux-accurate recovery is already 0.81 at 23.5 and 0.54 at 24.5, and at 25.5 even the detection-level recovery falls to 0.67 pooled (0.44 in Q2, n=27). The catalogue-level result alone bounds one part of the problem: in the reliable range (true mag <= 23.75), the single-exposure catalogue cuts lose about 4-9% of sources at every crowding quintile, dominated by the sharpness cut rather than by the S/N cut, and the measured errors do not grow enough across N30 quintiles to move the SNR >= 10 recovery by more than about 0.02. That is a statement about the donor error/sharpness distributions, not about sources merged with neighbours in the image; the pixel subset is the measurement that bears on blending, within its stated limits (three detectors, one exposure, empirical PSF, forced-fit recovery at known positions after a small centroid grid). No conclusion is drawn here about any specific published variable or cluster search beyond the (magnitude, quintile) completeness cells tabulated in the attached tables.

Latent-image (persistence) applicability: not applicable. No faint source is claimed from pixels; injected sources have known positions and fluxes, and the predecessor-exposure test for single-date detections does not bear on a completeness measurement.

## What was not checked

- The full L4 detection/deblending pipeline was not rerun on the injected images; pixel recovery uses the frozen PSF-fit measurement described above.
- Pixel injections cover three detectors of one exposure (wfi01/wfi07/wfi15, first date-A exposure), not the full 18-detector mosaic, other dates, or L3 coadds.
- Catalogue-level injections inherit the donor-pool truncation at faint magnitudes: bins at true mag >= 24.25 sample donors from widened observed-magnitude windows (the reference catalogue thins rapidly there) and are flagged unreliable; no completeness claim is made from them beyond the tabulated values.
- The empirical PSF is a per-detector median stamp aligned to integer pixels; spatial PSF variation across a detector and sub-pixel phase effects are averaged, not modelled per position.
- Crowding is summarised by the 30-arcsec density quintiles (primary) and nearest-neighbour/2-arcsec counts (secondary); no other crowding definition (e.g. flux within the PSF footprint from neighbours brighter than the injected source) is claimed as the primary axis.

## Reproduce

The attached code bundle contains the dated frozen rules (with Amendments A1-A3), the crowding-metric builder, the catalogue-level injection script, the per-detector L2 pixel-injection script (L2/L4 files downloaded one detector at a time and deleted after use), the pixel analysis (cut-equivalent quintiles per Amendment A3) and the table/figure script, plus the concatenated output tables. run_all.sh lists the commands in order; every step is single-threaded under nice/ionice. The metric and catalogue injections read the cached LMC reference catalogues built by the earlier LMC work from the public bucket; if absent they must be rebuilt first.
