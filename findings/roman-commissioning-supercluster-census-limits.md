---
id: roman-commissioning-supercluster-census-limits
name: "Roman deep fields (1049, 1062, 1084): degree-scale projected-overdensity (supercluster-aperture) census and its limits"
short_description: "Degree-scale projected-overdensity census in three Roman fields vs shuffled controls; caveat central"
claim: "A frozen algorithmic census of degree-scale projected overdensities in Roman commissioning programs 1049 (COSMOS), 1062 (EDFS) and 1084 (PFAC) finds 20-arcmin apertures at or above 140 percent of the field median projected galaxy density covering 0.0%, 0.0% and 0.0% of eligible centres. Against depth-stratified shuffled-position controls (identical pipeline) the corresponding fractions are 0.0%, 0.0% and 0.0%; against uniform shuffles 0.0%, 0.0% and 0.0%. Most sources have no redshift, so these are 2D projected overdensities along the line of sight, NOT 3D superclusters, and no new supercluster is claimed from projected density alone. Any excess region is reported only with a read-only inventory of already-known or already-classified cluster centres inside it (reach-through), below."
claim_type: null-result
status: candidate
kind: supercluster-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutouts:
  - src: findings/assets/roman-commissioning-supercluster-census-limits/density_1049.webp
    label: "1049 COSMOS projected density ratio in 20-arcmin apertures (left) and depth-qualified coverage (right); red contours mark super-threshold apertures (>=1.40x median); gold stars are verified (SIMBAD-matched) cluster centres and white x are unverified pixel-classified centres from the clusters search. 2D only."
  - src: findings/assets/roman-commissioning-supercluster-census-limits/density_1062.webp
    label: "1062 EDFS same cuts and symbols as 1049."
  - src: findings/assets/roman-commissioning-supercluster-census-limits/density_1084.webp
    label: "1084 PFAC same cuts and symbols as 1049."
  - src: findings/assets/roman-commissioning-supercluster-census-limits/controls_superfrac.webp
    label: "Super-threshold fraction of eligible centres: real (blue) vs uniform-position shuffle and depth-stratified shuffle (20 each, error bars shuffle sd), identical pipeline."
  crosshair: false
  fov_arcsec: 600
  scale_label: "Density maps span the full field bounding boxes in tangent-plane arcmin"
  figure: findings/assets/roman-commissioning-supercluster-census-limits/controls_superfrac.webp
  figure_caption: "Real vs shuffled super-threshold fractions. The depth-stratified shuffle preserves mosaic depth steps, so an excess over it is the conservative headline; an excess only over the uniform shuffle is not claimed as structure."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1049, 1062, 1084
summary_rows:
- label: "1049 super-threshold fraction, real vs controls"
  value: "0.0% real vs 0.0% depth-stratified shuffle"
  dim: "R=20 arcmin, 1.40x median (Nmed=30829.0); 0 of 81 eligible centres; 0 regions>=5 cells; 0 excess-union galaxies"
- label: "1062 super-threshold fraction, real vs controls"
  value: "0.0% real vs 0.0% depth-stratified shuffle"
  dim: "R=20 arcmin, 1.40x median (Nmed=46643.0); 0 of 73 eligible centres; 0 regions>=5 cells; 0 excess-union galaxies"
- label: "1084 super-threshold fraction, real vs controls"
  value: "0.0% real vs 0.0% depth-stratified shuffle"
  dim: "R=20 arcmin, 1.40x median (Nmed=113171.0); 0 of 13 eligible centres; 0 regions>=5 cells; 0 excess-union galaxies"
- label: "Member inventory"
  value: "Verified/unverified cluster centres inside reported excess regions are listed in the text and tables; no new supercluster is claimed from projected density alone"
  dim: "Read-only reuse of muse_clusters centres (PR700); latent-image test not applicable (multi-visit coadd census, no single-date source)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084 (L3 sky-cell L4 catalogues)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Degree-scale projected overdensity: real vs depth-stratified super fractions are 0.0% vs 0.0% (1049), 0.0% vs 0.0% (1062), 0.0% vs 0.0% (1084)"
  plot:
    mode: scatter
    x_label: Field (1049, 1062, 1084 as 1, 2, 3)
    y_label: Super-threshold fraction of eligible centres
    series: [{"label":"real","points":[[1,0.0000],[2,0.0000],[3,0.0000]]},{"label":"depth-stratified shuffle mean","points":[[1,0.0000],[2,0.0000],[3,0.0000]]}]
reproduce:
  command: "See attached scripts and run_all.sh in the attached code bundle; they rebuild every table from the cached L3 sky-cell metadata and the muse_mergers parent sample (read-only), plus the read-only muse_clusters centre lists for the inventory."
  files:
  - path: findings/code/roman-commissioning-supercluster-census-limits/01_census.py
    label: attached file 01_census.py
  - path: findings/code/roman-commissioning-supercluster-census-limits/02_controls.py
    label: attached file 02_controls.py
  - path: findings/code/roman-commissioning-supercluster-census-limits/03_figs.py
    label: attached file 03_figs.py
  - path: findings/code/roman-commissioning-supercluster-census-limits/04_planted.py
    label: attached file 04_planted.py
  - path: findings/code/roman-commissioning-supercluster-census-limits/05_inventory.py
    label: attached file 05_inventory.py
  - path: findings/code/roman-commissioning-supercluster-census-limits/06_summary.py
    label: attached file 06_summary.py
  - path: findings/code/roman-commissioning-supercluster-census-limits/07_draft.py
    label: attached file 07_draft.py
  - path: findings/code/roman-commissioning-supercluster-census-limits/sclib.py
    label: attached file sclib.py
  - path: findings/code/roman-commissioning-supercluster-census-limits/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/roman-commissioning-supercluster-census-limits/run_all_gated.sh
    label: attached file run_all_gated.sh
  - path: findings/code/roman-commissioning-supercluster-census-limits/run_R10_gated.sh
    label: attached file run_R10_gated.sh
  - path: findings/code/roman-commissioning-supercluster-census-limits/RULES.md
    label: attached file RULES.md
  - path: findings/code/roman-commissioning-supercluster-census-limits/tables.txt
    label: attached file tables.txt
  - path: findings/code/roman-commissioning-supercluster-census-limits/summary.txt
    label: attached file summary.txt
  - path: findings/code/roman-commissioning-supercluster-census-limits/centres_summary.csv
    label: attached file centres_summary.csv
  - path: findings/code/roman-commissioning-supercluster-census-limits/regions_all.csv
    label: attached file regions_all.csv
  - path: findings/code/roman-commissioning-supercluster-census-limits/region_inventory.csv
    label: attached file region_inventory.csv
  - path: findings/code/roman-commissioning-supercluster-census-limits/cluster_inventory.csv
    label: attached file cluster_inventory.csv
  - path: findings/code/roman-commissioning-supercluster-census-limits/planted_summary.csv
    label: attached file planted_summary.csv
---
## What was searched

This is a degree-scale projected-overdensity census in Roman commissioning programs 1049 (COSMOS), 1062 (EDFS/HLTDS demo) and 1084 (PFAC deep field). It is distinct in scale and sign from its neighbours: the wave-1 red-sequence cluster search (PR700) tested 90-arcsec apertures for single systems, and the wave-6 void census (PR851) tested 4-arcmin apertures for underdensities. Here the question is the inverse of the void census at ten times its diameter: where are the large sky areas with at least 40 percent more catalogued galaxies than the field median projected density at 20-arcmin radius, and do those areas survive controls for coverage and depth? No supercluster entry existed in the Skydex index checked before the rules were frozen (2026-12-12; index commit bc40040bc20dd6038abe8e65b5ea01042d4f53dc, 657 findings, not rebuilt).

## The projection caveat (central, not a footnote)

Most sources in these catalogues have NO redshift. A "supercluster" here is therefore defined purely algorithmically on the sky: a 20-arcmin aperture whose projected galaxy count is at least 1.40 times the field median. Such an aperture is a line-of-sight overdensity integrated over all redshifts. It is NOT a 3D supercluster, it has no distance, and it must not be read as one. A real large-scale complex, a chance stack of unrelated clusters and filaments along the line of sight, and a depth step in the mosaic can all produce the same 2D signature; the controls below separate the third of these from the first two only partly, and do not separate the first from the second at all. For that reason NO new supercluster is claimed anywhere in this entry, whatever the density maps show. Where an excess region contains already-known clusters, the wording is only that the projected excess region reaches those known systems; the galaxies and clusters in these apertures are catalogued objects in dense projected sky, not new objects. The measurement is the census itself (counts, areas and density ratios versus controls, plus the member inventory).

## Sample and frozen definition

Galaxies are the consolidated extended-source parent sample of muse_mergers (read-only reuse, exactly the void-census sample): F158 magnitude 18.0 to 24.0, median aperture S/N at least 8, median extended fraction above 0.5, semimajor and half-light radius at least 0.12 arcsec, psf_flags equal to 0, at least 3 catalogue rows in at least 2 visits. Counts per field: 64073, 90041 and 217586. The rules were frozen in the attached RULES.md before any density map was computed (R=20 arcmin top-hat on a 1-arcmin grid, threshold 1.40x median, coverage and bright-star rules below).

On a 1-arcmin tangent-plane grid, each galaxy is assigned to its nearest grid cell and the density estimator is the top-hat count in a circle of radius 20 arcmin (area 1256.6 arcmin2; 40 arcmin = 0.67 deg diameter), evaluated by convolution with the identical binning for every control. A centre is eligible only if at least 90 percent of its aperture cells are covered by depth-qualified sky cells (within 2.5 arcmin of a cell centre with at least 2 distinct F158 visits, matching the parent nvis requirement) and it lies more than 2 arcmin from any m158<18.5 source (bright-star exclusion, the void-census rule verbatim; at this radius it is a conservative local cut, recorded per centre in the tables). Eligible centres: 81 of 5329 grid centres in 1049, 73 of 4356 in 1062, 13 of 7752 in 1084. A super-threshold aperture is an eligible centre with count at least 1.40 times the field median count (30829.0, 46643.0 and 113171.0 respectively). Contiguous super-threshold apertures (8-connectivity) with at least 5 cells form a reported region; 1 cell = 1 arcmin2. Excess galaxies are parent sources in the union of super-threshold apertures. The identical procedure on the m158<=22 subset is the bright-limit sensitivity test (super fractions 0.0%, 0.0% and 0.0%, 0, 0 and 0 regions).

## Real against controls (the headline result)

| field | real super frac (cells) | uniform shuffle x20 | depth-stratified shuffle x20 |
|---|---|---|---|
| 1049 | 0.0% (0) | 0.0% +- 0.0% (0.0 cells) | 0.0% +- 0.0% (0.0 cells) |
| 1062 | 0.0% (0) | 0.0% +- 0.0% (0.0 cells) | 0.0% +- 0.0% (0.0 cells) |
| 1084 | 0.0% (0) | 0.0% +- 0.0% (0.0 cells) | 0.0% +- 0.0% (0.0 cells) |

Areas equal the cell counts in arcmin2 (1x1 arcmin cells); region counts are in the tables. The uniform shuffle (positions redrawn over the covered footprint) destroys all clustering including depth steps; the depth-stratified shuffle redraws within strata of the nearest sky cell visit count, preserving coverage/depth steps. Only an excess over the stratified control is beyond depth steps, and even then it is a projected excess, not a 3D supercluster (see caveat). Errors are shuffle/bootstrap/Poisson only; cosmic variance is not folded in.

Reported regions (full sample, >=5 cells):

| field | region | centre ra | centre dec | cells=area arcmin2 | mean ratio | max ratio | union galaxies |
|---|---|---|---|---|---|---|---|
| (none) | | | | | | | |

## Planted-signal test (catalogue level)

Extra points uniform in a 20-arcmin disc (0.2, 0.4, 0.8 times the real field median count) were injected into uniform-shuffle catalogues at 5 eligible centres per field per level; recovery means the injected centre is super-threshold under the identical pipeline and lies in a >=5-cell region. This bounds finder sensitivity on catalogue synthetics only, not pixel completeness. At the primary R=20 arcmin scale this test is degenerate by construction in these fields: the 13-81 eligible centres are clustered in the well-covered interior of fields only 66-102 arcmin wide, so a 20-arcmin injected disc covers essentially all of them and raises the planted catalogue own median together with the centre count (centre ratios 1.02-1.25 even at the 0.8x injection level; see planted.csv in the tables). The R=10 arcmin planted test in the sensitivity section is the non-degenerate sensitivity measure (recovery 0.0 at 0.2x, 0.8 at 0.4x, 0.8-1.0 at 0.8x). Primary-scale sensitivity is therefore stated as the observed maximum eligible density ratio (1.04, 1.02 and 1.09 in 1049, 1062, 1084 at R=20; 1.20, 1.11, 1.33 at R=10) against the frozen 1.40 threshold, not as the degenerate primary planted recovery.

| field | injected excess (x median) | recovery fraction (of 5) |
|---|---|---|
| 1049 | 0.2 | 0.00 |
| 1049 | 0.4 | 0.00 |
| 1049 | 0.8 | 0.00 |
| 1062 | 0.2 | 0.00 |
| 1062 | 0.4 | 0.00 |
| 1062 | 0.8 | 0.00 |
| 1084 | 0.2 | 0.00 |
| 1084 | 0.4 | 0.00 |
| 1084 | 0.8 | 0.00 |

## Member-cluster inventory (reach-through, read-only)

Centres are taken read-only from the clusters search (PR700): verified centres are its candidates matched to a SIMBAD galaxy cluster within 180 arcsec (22 of 130); unverified centres are its 73 unmatched unique positions, pixel-classified there as coverage-edge, bright-star or projection (0 credible). A centre counts as inside a reported region here if it lies within 20 arcmin of any super-threshold cell of a >=5-cell region in the same field. Unverified centres inside a region are artefact/projection neighbours, NOT member clusters.

(no verified or unverified cluster centre inside any reported region)

## Sensitivity scale R=10 arcmin (Amendment A1)

The primary 20-arcmin census above is unchanged. Because the fields are only 66-102 arcmin wide, a 40-arcmin-diameter disc with >=90% coverage leaves very few eligible centres (81/73/13 in 1049/1062/1084 at R=20). The identical pipeline at R=10 arcmin (20 arcmin diameter; threshold, eligibility, controls x20, planted test and inventory unchanged) gives:

| field | eligible | real super frac (cells) | uniform x20 | depth-stratified x20 | regions>=5 |
|---|---|---|---|---|---|
| 1049 | 294 | 0.0% (0) | 0.0% +/-0.0% | 0.0% +/-0.0% | 0 |
| 1062 | 201 | 0.0% (0) | 0.0% +/-0.0% | 0.0% +/-0.0% | 0 |
| 1084 | 79 | 0.0% (0) | 0.0% +/-0.0% | 0.0% +/-0.0% | 0 |
R10 planted recovery: 1049 x0.2=0.00, 1049 x0.4=0.80, 1049 x0.8=0.80, 1062 x0.2=0.00, 1062 x0.4=0.80, 1062 x0.8=1.00, 1084 x0.2=0.00, 1084 x0.4=0.80, 1084 x0.8=0.80


## Verification, limitations and what was not checked

Second-way verification is the density maps in the figures (verified gold stars and unverified white crosses overplotted on the ratio and coverage panels) plus this catalogue inventory; no individual source is claimed, so the latent-image test is not applicable (the parent sample requires at least 2 visits on multi-visit L3 coadds, and nothing here rests on a single date). Shot-noise/binning note: galaxies are binned to the nearest 1-arcmin cell before counting (shift <0.71 arcmin, negligible at R=20 arcmin; identical for controls). Limitations: eligible centres are a minority of grid centres (coverage>=0.90 at 20 arcmin is a strict interior cut, so the census covers only well-covered interiors); the depth proxy is the nearest sky-cell visit count, a coarse step model; with the 20-arcmin smoothing neighbouring apertures are strongly correlated, so cell counts overstate independent trials (region counts and the shuffle distributions are the honest comparisons); no redshift information is used anywhere. Not checked: NED cluster catalogues and any spectroscopic confirmation (reach-through names are the clusters search SIMBAD results, reused read-only, not a new query); fields other than 1049/1062/1084; the photo-z slice used in the void entry (no wave-3 table is inherited here). A 3D supercluster claim would need redshifts for the member systems and is explicitly not made.
