import os, json, numpy as np, pandas as pd
OUT="work/muse_crowdbulge"; SK="skydex/muse_crowdbulge"
S=json.load(open(OUT+"/analysis_summary.json")); meta=json.load(open(OUT+"/crowding_meta.json"))
dens=pd.read_csv(OUT+"/per_detector_density.csv")
fs=pd.read_csv(OUT+"/per_field_summary.csv")
ID="roman-program-1054-bulge-crowding-limits"
def fmt(d): return ", ".join(f"{k}: {v[0]:.3f} (n={v[1]})" for k,v in sorted(d.items(),key=lambda kv: float(kv[0])))
lim=S["limits"]; ctrl=S["ctrl_prim"]
claim=(f"Program 1054 catalogue crowding (night-2 LC masters, cut sample mag<=22.5, sharpness 0.35-1.10; {meta['n_cut_total']} cut sources over 6 subfields x 18 detectors): "
 f"cut density per arcmin2 is highest in f0 and falls along the strip to f5 (per-field medians in tables; detector medians span "
 f"{dens.density_per_arcmin2.min():.0f}-{dens.density_per_arcmin2.max():.0f}/arcmin2), median nearest-neighbour separation "
 f"{fs.nn_med.min():.2f}-{fs.nn_med.max():.2f} arcsec by subfield, and source-weighted N30 quintile edges {', '.join('%.0f'%e for e in meta['N30_edges_sourceweighted'][1:-1])}. "
 f"Pixel injections on real F146 L2 stamps (f0/f3/f5 x wfi01/wfi18, empirical PSF, frozen forced fit; primary SNR>=5 plus centroid<=1.42pix, flux-consistent secondary 0.5<=fitted/true<=2): "
 f"pooled flux-consistent recovery {fmt(S['pooled_fluxcons'])}; by subfield the densest subfield f0 recovers best (f0 {fmt(S['f0_fc'])}; f3 {fmt(S['f3_fc'])}; f5 {fmt(S['f5_fc'])}) because the f3/f5 single-exposure L4 catalogues truncate near F146 20 (donor mag99 f0/f3/f5 in the tables) with higher image backgrounds, so injected faint sources sit among bright neighbours. "
 f"Pre-declared crowding limits (faintest bin with contiguous flux-consistent recovery >=0.5, >=0.8, at n>=20): f0 {lim['0']}, f3 {lim['3']}, f5 {lim['5']}. "
 f"Controls at the same positions: blank primary rate {ctrl['blank']['mean']:.3f} (n={ctrl['blank']['n']}), inverted {ctrl['inv']['mean']:.3f}, shuffled-position blank {ctrl['shuf']['mean']:.3f}, versus real pooled primary by magnitude in the entry. "
 f"Catalogue-level injections (donors from the same L4 stamps) are secondary and labelled as such. Full L4 detection/deblending was not rerun.")
entry=f"""---
id: {ID}
name: "Roman program 1054 bulge survey: crowding limits per subfield and detector"
short_description: "1054 bulge crowding limits per subfield/detector; pixel recovery vs magnitude and N30 quintile"
claim: "{claim}"
claim_type: null-result
status: candidate
kind: crowding-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  figure: findings/assets/{ID}/fig_density.webp
  figure_caption: "Left: cut-source density per arcmin2 by detector (rows) and subfield (columns) from night-2 LC masters. Centre: per-detector median nearest-neighbour separation. Right: fraction of catalogue sources with another cut source within 5 pixels (0.54 arcsec), by catalogue magnitude bin and subfield."
  cutouts:
  - src: findings/assets/{ID}/fig_recovery.webp
    label: "Pixel-injection recovery on real 1054 F146 L2 stamps (f0/f3/f5 x wfi01/wfi18): flux-consistent (solid) and primary SNR>=5 (dashed) recovery vs true magnitude by subfield (left) and by N30 quintile pooled (centre); control primary rates blank/inverted/shuffled-position (right)."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
summary_rows:
- label: Catalogue crowding (all 6 subfields)
  value: "{meta['n_cut_total']} cut sources; per-field cut-density medians, NN medians and N30 medians in the first table; detector density range {dens.density_per_arcmin2.min():.0f}-{dens.density_per_arcmin2.max():.0f}/arcmin2"
  dim: "Night-2 LC masters, cut mag<=22.5 and sharpness 0.35-1.10; scale {meta['scale_median']:.4f} arcsec/pix; N30 quintile edges {', '.join('%.0f'%e for e in meta['N30_edges_sourceweighted'][1:-1])}"
- label: Pixel flux-consistent recovery (pooled)
  value: "{fmt(S['pooled_fluxcons'])}"
  dim: "Empirical-PSF forced fit on real L2; primary SNR>=5 pooled: {fmt(S['pooled_prim'])}"
- label: Crowding limits by subfield (flux-consistent, contiguous, n>=20)
  value: "f0 limit80={lim['0']['limit80']}, limit50={lim['0']['limit50']}; f3 limit80={lim['3']['limit80']}, limit50={lim['3']['limit50']}; f5 limit80={lim['5']['limit80']}, limit50={lim['5']['limit50']}"
  dim: "Faintest true F146 magnitude bin before recovery drops below threshold; null means no bin reached it"
- label: Controls
  value: "Blank {ctrl['blank']['mean']:.3f} (n={ctrl['blank']['n']}), inverted {ctrl['inv']['mean']:.3f}, shuffled-position blank {ctrl['shuf']['mean']:.3f} primary rate"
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

Pixel recovery: pooled flux-consistent recovery is {fmt(S['pooled_fluxcons'])} across true magnitudes 20.5-25.5, against pooled primary (SNR>=5) recovery {fmt(S['pooled_prim'])}. By subfield the order is the reverse of cut-source density: f0 {fmt(S['f0_fc'])} recovers best, f3 {fmt(S['f3_fc'])} and f5 {fmt(S['f5_fc'])} worst. The reason is measured in the same stamps, not assumed: the single-exposure L4 catalogues of the f3 and f5 reference exposures contain essentially no sources fainter than F146 ~20 (donor-sample magnitude quantiles in the tables: median and 99th percentile per field; f5 donor maximum is ~20.4), their image median backgrounds are roughly twice f0's, and a 22.5-mag injected source therefore sits among bright neighbours whose flux the single-PSF fit absorbs (fitted/true scatter at 22.5 mag is far wider in f3/f5 than f0; tables). Cut-source density (N30) alone does not predict the photometric completeness order in this program — catalogue depth/background does, and the two must not be conflated. The pre-declared crowding limit per subfield (faintest contiguous magnitude bin, n>=20, with flux-consistent recovery at least 0.8 / at least 0.5) is f0 {lim['0']['limit80']}/{lim['0']['limit50']}, f3 {lim['3']['limit80']}/{lim['3']['limit50']}, f5 {lim['5']['limit80']}/{lim['5']['limit50']}. Quintile-resolved flux-consistent recovery at 23.5 mag pooled over subfields is {fmt(S['q_fluxcons_23p5'])} — no monotonic N30-quintile trend once subfield is pooled over, because quintile and subfield are entangled (Q4 positions exist only in f0); the per-subfield limits above are the primary result, the pooled quintile numbers are reported as measured and not interpreted as a causal density effect. The controls quantify neighbour-flux contamination of the forced fit itself: blank positions reach the primary cut at {ctrl['blank']['mean']:.3f} overall ({S['blank_by_field']} by subfield), inverted at {ctrl['inv']['mean']:.3f}, and shuffled (mirrored-position) blanks at {ctrl['shuf']['mean']:.3f}; where the blank rate is high, primary forced-fit recovery is an upper bound on detection completeness and only the flux-consistent numbers should be read as photometric completeness.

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
"""
os.makedirs(SK,exist_ok=True)
open(f"{SK}/{ID}.md","w").write(entry)
print("wrote",ID,"claim chars",len(claim))
