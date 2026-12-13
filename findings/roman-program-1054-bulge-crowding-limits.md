---
id: roman-program-1054-bulge-crowding-limits
name: "Roman program 1054 bulge survey: crowding limits per subfield and detector"
short_description: "1054 bulge crowding limits per subfield/detector; pixel recovery vs magnitude and N30 quintile"
claim: "Program 1054 catalogue crowding (night-2 LC masters, cut sample mag<=22.5, sharpness 0.35-1.10; 3814848 cut sources over 6 subfields x 18 detectors): cut density per arcmin2 is highest in f0 and falls along the strip to f5 (per-field medians in tables; detector medians span 463-1539/arcmin2), median nearest-neighbour separation 0.87-1.27 arcsec by subfield, and source-weighted N30 quintile edges 379, 420, 469, 851. Pixel injections on real F146 L2 stamps (f0/f3/f5 x wfi01/wfi18, empirical PSF, frozen forced fit; primary SNR>=5 plus centroid<=1.42pix, flux-consistent secondary 0.5<=fitted/true<=2): pooled flux-consistent recovery 20.5: 0.870 (n=300), 21.5: 0.713 (n=300), 22.5: 0.472 (n=303), 23.5: 0.245 (n=302), 24.5: 0.139 (n=302), 25.5: 0.020 (n=299); by subfield the densest subfield f0 recovers best (f0 20.5: 0.972 (n=108), 21.5: 0.926 (n=108), 22.5: 0.811 (n=111), 23.5: 0.600 (n=110), 24.5: 0.373 (n=110), 25.5: 0.056 (n=107); f3 20.5: 0.823 (n=96), 21.5: 0.646 (n=96), 22.5: 0.344 (n=96), 23.5: 0.052 (n=96), 24.5: 0.010 (n=96), 25.5: 0.000 (n=96); f5 20.5: 0.802 (n=96), 21.5: 0.542 (n=96), 22.5: 0.208 (n=96), 23.5: 0.031 (n=96), 24.5: 0.000 (n=96), 25.5: 0.000 (n=96)) because the f3/f5 single-exposure L4 catalogues truncate near F146 20 (donor mag99 f0/f3/f5 in the tables) with higher image backgrounds, so injected faint sources sit among bright neighbours. Pre-declared crowding limits (faintest bin with contiguous flux-consistent recovery >=0.5, >=0.8, at n>=20): f0 {'limit80': 22.5, 'limit50': 23.5}, f3 {'limit80': 20.5, 'limit50': 21.5}, f5 {'limit80': 20.5, 'limit50': 21.5}. Controls at the same positions: blank primary rate 0.513 (n=1806), inverted 0.319, shuffled-position blank 0.520, versus real pooled primary by magnitude in the entry. Catalogue-level injections (donors from the same L4 stamps) are secondary and labelled as such. Full L4 detection/deblending was not rerun."
claim_type: null-result
status: candidate
kind: crowding-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  figure: findings/assets/roman-program-1054-bulge-crowding-limits/fig_density.webp
  figure_caption: "Left: cut-source density per arcmin2 by detector (rows) and subfield (columns) from night-2 LC masters. Centre: per-detector median nearest-neighbour separation. Right: fraction of catalogue sources with another cut source within 5 pixels (0.54 arcsec), by catalogue magnitude bin and subfield."
  cutouts:
  - src: findings/assets/roman-program-1054-bulge-crowding-limits/fig_recovery.webp
    label: "Pixel-injection recovery on real 1054 F146 L2 stamps (f0/f3/f5 x wfi01/wfi18): flux-consistent (solid) and primary SNR>=5 (dashed) recovery vs true magnitude by subfield (left) and by N30 quintile pooled (centre); control primary rates blank/inverted/shuffled-position (right)."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
summary_rows:
- label: Catalogue crowding (all 6 subfields)
  value: "3814848 cut sources; per-field cut-density medians, NN medians and N30 medians in the first table; detector density range 463-1539/arcmin2"
  dim: "Night-2 LC masters, cut mag<=22.5 and sharpness 0.35-1.10; scale 0.1079 arcsec/pix; N30 quintile edges 379, 420, 469, 851"
- label: Pixel flux-consistent recovery (pooled)
  value: "20.5: 0.870 (n=300), 21.5: 0.713 (n=300), 22.5: 0.472 (n=303), 23.5: 0.245 (n=302), 24.5: 0.139 (n=302), 25.5: 0.020 (n=299)"
  dim: "Empirical-PSF forced fit on real L2; primary SNR>=5 pooled: 20.5: 0.990 (n=300), 21.5: 0.973 (n=300), 22.5: 0.861 (n=303), 23.5: 0.752 (n=302), 24.5: 0.672 (n=302), 25.5: 0.548 (n=299)"
- label: Crowding limits by subfield (flux-consistent, contiguous, n>=20)
  value: "f0 limit80=22.5, limit50=23.5; f3 limit80=20.5, limit50=21.5; f5 limit80=20.5, limit50=21.5"
  dim: "Faintest true F146 magnitude bin before recovery drops below threshold; null means no bin reached it"
- label: Controls
  value: "Blank 0.513 (n=1806), inverted 0.319, shuffled-position blank 0.520 primary rate"
  dim: "Same positions/magnitudes; blank/shuffled rates measure neighbour flux absorbed by the forced fit"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054 (Galactic bulge survey)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Bulge 1054 crowding limits by subfield/detector; pixel injections on real stamps
reproduce:
  command: "See attached code bundle and run_all.sh; it rebuilds the LC-master density/NN tables, the per-(subfield,detector) L2 pixel injections (images downloaded one at a time and deleted), the catalogue-level injections, tables and figures from the public products and the cached bulge LC masters."
  data_inputs: "Public Roman bucket program 1054 L2/L4 products (F146; pixel exposures in crowding_meta.json) and cached night-2 LC masters under work/bulge/lc built by code/bulge/02 from the public L4 catalogues."
---

## What was measured

This is a measurement entry, not a candidate claim. Program 1054 is the Roman Galactic bulge survey: six subfields (f0..f5) along a strip, 18 WFI detectors per pointing, F146 primary. It is distinct from the LMC completeness-versus-crowding entry in program 1018 (roman-lmc-completeness-vs-crowding-limits): that entry measures one field (the LMC bar) at one epoch, whereas this entry measures crowding limits per bulge subfield and detector, the nearest-neighbour separation distribution, and injected-source recovery on real bulge stamps in three subfields.

Rules were frozen in a dated file (work RULES.md, 2026-12-12) before any bulge density or injection number for this task was computed: subfield/stamp selection by strip position (catalogue: all f0..f5; pixel: f0, f3, f5 x wfi01/wfi18, night-2 wfi01 LC reference exposures), the magnitude grid (20.5-25.5), the forced-fit measurement, the flux-consistent secondary (pre-declared here because the LMC entry showed forced-fit SNR alone is neighbour-dominated), and the controls (blank, inverted, shuffled/mirrored positions, and the f5 sparse-end versus f0 near-end comparison). The source-weighted N30 quintile edges are the output of step 01, recorded in crowding_meta.json before any injection ran.

Catalogue crowding uses the cached night-2 LC master catalogues (all 6 subfields x 18 detectors; code/bulge/02 built them from the public L4 catalogues). The cut sample is median-over-night-2 psf_flux with mag <= 22.5 and median sharpness 0.35-1.10 (the LC masters do not store psf_flux_err, so this is a master-catalogue cut sample, labelled as such). Pixel scale per detector is derived from the LC ra/dec versus x/y fit (median reported in the summary). N30 is the number of other cut sources within 30 arcsec (grid convolution); nearest-neighbour distances are KDTree distances in pixels converted with that scale. Seeing/PSF is reported plainly as a secondary axis: per-subfield night-2 median exposure roundness/sharpness and per-detector median cut-sample sharpness are in the tables; no seeing cut is applied.

Pixel injections follow the frozen LMC method re-pointed at 1054: per (subfield,detector), an empirical PSF from bright isolated L4 stars, positions stratified by cut-equivalent N30 quintile in that exposure/detector, 15x15 weighted PSF+constant fits over a centroid grid. Primary recovery is SNR>=5 with centroid within 1.42 pixels; the flux-consistent secondary additionally requires 0.5<=fitted/true<=2. Neighbours inside the stamp are retained — that confusion is the effect being measured. This replicates a catalogue S/N cut; it does not rerun L4 detection, deblending, sharpness or flags.

## Results

Per-subfield catalogue crowding (cut density, NN and N30 quantiles, fractions with a neighbour within 1/2/5/10 pixels) and the per-detector table are in the attached tables. Density falls along the strip from f0 to f5 and varies by detector within a subfield (the tables give the per-detector range); the magnitude-binned table shows the fraction of sources in each catalogue magnitude bin that already have a cut source within 2 pixels, i.e. where catalogue entries are blends rather than isolated sources, before any injection is considered.

Pixel recovery: pooled flux-consistent recovery is 20.5: 0.870 (n=300), 21.5: 0.713 (n=300), 22.5: 0.472 (n=303), 23.5: 0.245 (n=302), 24.5: 0.139 (n=302), 25.5: 0.020 (n=299) across true magnitudes 20.5-25.5, against pooled primary (SNR>=5) recovery 20.5: 0.990 (n=300), 21.5: 0.973 (n=300), 22.5: 0.861 (n=303), 23.5: 0.752 (n=302), 24.5: 0.672 (n=302), 25.5: 0.548 (n=299). By subfield the order is the reverse of cut-source density: f0 20.5: 0.972 (n=108), 21.5: 0.926 (n=108), 22.5: 0.811 (n=111), 23.5: 0.600 (n=110), 24.5: 0.373 (n=110), 25.5: 0.056 (n=107) recovers best, f3 20.5: 0.823 (n=96), 21.5: 0.646 (n=96), 22.5: 0.344 (n=96), 23.5: 0.052 (n=96), 24.5: 0.010 (n=96), 25.5: 0.000 (n=96) and f5 20.5: 0.802 (n=96), 21.5: 0.542 (n=96), 22.5: 0.208 (n=96), 23.5: 0.031 (n=96), 24.5: 0.000 (n=96), 25.5: 0.000 (n=96) worst. The reason is measured in the same stamps, not assumed: the single-exposure L4 catalogues of the f3 and f5 reference exposures contain essentially no sources fainter than F146 ~20 (donor-sample magnitude quantiles in the tables: median and 99th percentile per field; f5 donor maximum is ~20.4), their image median backgrounds are roughly twice f0's, and a 22.5-mag injected source therefore sits among bright neighbours whose flux the single-PSF fit absorbs (fitted/true scatter at 22.5 mag is far wider in f3/f5 than f0; tables). Cut-source density (N30) alone does not predict the photometric completeness order in this program — catalogue depth/background does, and the two must not be conflated. The pre-declared crowding limit per subfield (faintest contiguous magnitude bin, n>=20, with flux-consistent recovery at least 0.8 / at least 0.5) is f0 22.5/23.5, f3 20.5/21.5, f5 20.5/21.5. Quintile-resolved flux-consistent recovery at 23.5 mag pooled over subfields is 0: 0.215 (n=65), 1: 0.290 (n=69), 2: 0.264 (n=72), 3: 0.181 (n=72), 4: 0.333 (n=24) — no monotonic N30-quintile trend once subfield is pooled over, because quintile and subfield are entangled (Q4 positions exist only in f0); the per-subfield limits above are the primary result, the pooled quintile numbers are reported as measured and not interpreted as a causal density effect. The controls quantify neighbour-flux contamination of the forced fit itself: blank positions reach the primary cut at 0.513 overall ({'0': 0.379, '3': 0.58, '5': 0.597} by subfield), inverted at 0.319, and shuffled (mirrored-position) blanks at 0.520; where the blank rate is high, primary forced-fit recovery is an upper bound on detection completeness and only the flux-consistent numbers should be read as photometric completeness.

Catalogue-level injections (secondary, donors from the same six L4 stamps; SNR>=10 plus sharpness) are tabulated by magnitude x subfield/quintile with blank/inverted/shuffled-quintile controls and per-bin donor counts. Amendment A1 (dated in the rules file) applies: bins whose donor pool after widening is below 500, and all f3/f5 bins faintward of ~21 where the donor catalogues truncate, are flagged unreliable/not estimable and no claim rests on them — for f3/f5 the catalogue-level measurement can only speak to bright magnitudes, which is itself the depth result above. This measures recovery through the catalogue cuts given the measured error distribution, not pixel detection.

## Where catalogues become incomplete/confused (stated limits)

Read inside the stated cells only: in f0 flux-consistent recovery stays >=0.5 to the f0 limit above and drops below it at 24.5 mag, so fainter than that the f0 catalogue is flux-confused at the >50% level in this frozen measurement, even where the primary SNR>=5 rate stays high (neighbour light keeps the forced fit significant). In f3 and f5 the same 50% flux-consistent limit is reached two magnitudes brighter (21.5), and their single-exposure L4 catalogues in fact truncate near 20 mag — fainter injected sources are not merely flux-biased, they are absent from those catalogues. The catalogue-side counterpart is the magnitude-binned neighbour fraction (fraction of sources in each bin with another cut source within 5 pixels = 0.54 arcsec, self-matches excluded; tables): bins where that fraction is large are predominantly blends. (Within 2 pixels the fraction is essentially zero at all magnitudes — distinct catalogue sources are simply not deblended that close.) No extrapolation beyond the injected magnitude grid, the three pixel subfields, detectors wfi01/wfi18, or the single reference exposure per pixel subfield is made; in particular the f3/f5 truncation is measured for their night-2 reference exposures and is not claimed for every 1054 exposure.

Latent-image (persistence) applicability: not applicable. No faint source is claimed from pixels; injected sources have known positions and fluxes.

## What was not checked

- The full L4 detection/deblending pipeline was not rerun on the injected images; pixel recovery uses the frozen empirical-PSF forced fit described above.
- Pixel injections cover subfields f0/f3/f5, detectors wfi01/wfi18, one night-2 reference exposure per subfield, F146 only — not all 108 (subfield,detector) combinations, other filters, night 1, or L3 coadds. Catalogue densities cover all subfields/detectors but from LC masters, not a single exposure.
- The empirical PSF is a per-(subfield,detector) median stamp aligned to integer pixels; spatial PSF variation and sub-pixel phase are averaged (centroid grid), not modelled per position.
- Crowding is summarised by N30 quintiles (primary, cut-equivalent for pixels) and NN distances; no other definition (e.g. neighbour flux brighter than the injected source within the PSF footprint) is claimed as the primary axis beyond the reported NN/flux-consistent diagnostics.
- Extinction across the bulge strip is not removed; magnitudes are observed F146 catalogue magnitudes, so subfield differences mix crowding with extinction/depth differences. This is stated plainly and not corrected.

## Reproduce

The attached code bundle contains the dated frozen rules, the density/NN builder (01), the per-(subfield,detector) L2 pixel-injection script (03; L2/L4 files downloaded one detector at a time and deleted), the catalogue-level injection script (04), the analysis/figure script (05) and the entry generator (06), plus the concatenated output tables. run_all.sh lists the commands in order; every step is single-threaded under nice/ionice. The density step reads the cached night-2 LC masters built by code/bulge/02 from the public bucket; if absent they must be rebuilt first.
