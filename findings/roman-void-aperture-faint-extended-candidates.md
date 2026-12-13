---
id: roman-void-aperture-faint-extended-candidates
name: "18 faint extended apparent dwarf-like candidates inside frozen 2D void apertures (1049/1062/1084), with no void rate excess"
batch_count: 18
short_description: "18 faint extended apparent dwarf-like candidates inside frozen 2D void apertures; no rate excess over field"
claim: "Inside the frozen wave-6 muse_voids 2D projected-underdensity apertures (R=4 arcmin circles, union 3.89 deg2) in Roman programs 1049/1062/1084, a frozen apparent Tier-1 selection (22.0<=m158<=24.0, 0.20<=r50<=1.00 arcsec, semimajor 0.20-1.50 arcsec, ellipticity<=0.75, nn>=2 arcsec, colour-matched sample2 C1 in [-0.5,2.5]) finds 10804 sources in-void against 89519 in an equal-method control area of 12.88 deg2 outside the voids: the in-void rate per deg2 is BELOW the field rate in every field (ratio 0.69+-0.02 in 1049, 0.73+-0.01 in 1062, 0.17+-0.003 in 1084; pooled 0.399+-0.004, Poisson only), while the Tier-1 fraction of parent galaxies is similar in and out of voids. Pixel-checking the frozen Tier-2 subset (3 most diffuse per region, 60 total) gives 38 quantitative+visual passers; all 19 in 1049 are known COSMOS galaxies in SIMBAD, one in 1062 is flagged against the clusters list, and 18 in 1062/1084 pass every frozen gate (second-filter detection, no SIMBAD/Skydex/dedupe match). These 18 are apparent candidates only: no distance, dwarf luminosity or 3D void membership is claimed, and the COSMOS result shows the class is mostly ordinary background galaxies."
claim_type: new discovery
status: candidate
kind: void-dwarf-candidates
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-void-aperture-faint-extended-candidates/pixel_montage_1049.webp
    label: "1049 COSMOS Tier-2 stamps (21 targets, 3 per void region; red circle 0.5 arcsec). All 19 pixel passers here are known COSMOS catalogued galaxies and are NOT candidates."
  - src: findings/assets/roman-void-aperture-faint-extended-candidates/pixel_montage_1062.webp
    label: "1062 EDFS Tier-2 stamps (21 targets). 11 pass every frozen candidate gate (see table); blends, halo wings and streak cases are rejected visually."
  - src: findings/assets/roman-void-aperture-faint-extended-candidates/pixel_montage_1084.webp
    label: "1084 PFAC Tier-2 stamps (18 targets). 7 pass every frozen candidate gate; the R12 pair is one duplicated parent source on a diffraction spike (both fail)."
  - src: findings/assets/roman-void-aperture-faint-extended-candidates/rates_void_vs_control.webp
    label: "Tier-1 rate per deg2 in-void (blue) vs control area outside voids (orange), same cuts, Poisson errors. The in-void rate is lower in all three fields."
  cutout_label: "L3 F158 Tier-2 stamps, 9.96 arcsec, red circle radius 0.5 arcsec"
  fov_arcsec: 600
  scale_label: "Stamps are 9.96 arcsec; rates figure spans the three fields"
  figure: findings/assets/roman-void-aperture-faint-extended-candidates/rates_void_vs_control.webp
  figure_caption: "Tier-1 (faint extended) source rate inside the frozen void union vs the control area outside it. No excess in voids; the deficit tracks the overall galaxy underdensity that defines the voids."
coords:
  ra_deg: 262.467865
  dec_deg: 72.923417
  epoch_mjd: null
identifiers:
- Roman J0353028.9-494048.6
- Roman J0355032.9-494432.4
- Roman J0355001.8-494959.7
- Roman J0358038.1-492917.4
- Roman J0358008.3-493108.0
- Roman J0358018.0-493241.7
- Roman J0352034.2-492058.9
- Roman J0353030.8-490357.9
- Roman J0353052.7-490347.1
- Roman J0356044.3-485016.0
- Roman J0355003.0-485711.4
- Roman J1729052.3+725524.3
- Roman J1744020.0+730100.6
- Roman J1744059.8+730157.9
- Roman J1728052.3+731829.0
- Roman J1747051.1+731959.5
- Roman J1736028.7+733511.1
- Roman J1735045.8+733401.7
summary_rows:
- label: "Tier-1 in-void vs control (pooled)"
  value: "10804 in-void (3.89 deg2) vs 89519 control (12.88 deg2); rate ratio 0.399+-0.004"
  dim: "Frozen cuts in RULES.md; Poisson errors only, depth/cosmic variance not folded in"
- label: "Tier-2 pixel stage"
  value: "60 checked (3/region x 20 regions); 48 quantitative pass, 38 visual+quantitative pass"
  dim: "F158 L3 stamps plus second filter; classes S=6 G=32 A=15 B=5 U=2"
- label: "Candidates passing all frozen gates"
  value: "18 (11 in 1062 EDFS, 7 in 1084 PFAC); 0 in 1049 (all known COSMOS galaxies)"
  dim: "No SIMBAD (<10as), Skydex (<10as) or smoothdwarfs/satclumps/clusters dedupe match; second-filter SNR>=3"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084 (L3 sky-cell catalogues and coadds)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Tier-1 rate ratio void/field: 0.69 (1049), 0.73 (1062), 0.17 (1084); 18 apparent candidates, no distance claimed"
  plot:
    mode: scatter
    x_label: Field (1049, 1062, 1084 as 1, 2, 3)
    y_label: Tier-1 rate ratio void/control per deg2
    series: [{"label":"rate ratio","points":[[1,0.691],[2,0.726],[3,0.172]]}]
reproduce:
  command: "See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table from the muse_mergers parent sample and the read-only muse_voids centres (frozen void union), plus range-read L3 stamps."
  files:
  - path: findings/code/roman-void-aperture-faint-extended-candidates/01_catalogue.py
    label: attached file 01_catalogue.py
  - path: findings/code/roman-void-aperture-faint-extended-candidates/02_pixel.py
    label: attached file 02_pixel.py
  - path: findings/code/roman-void-aperture-faint-extended-candidates/03_checks.py
    label: attached file 03_checks.py
  - path: findings/code/roman-void-aperture-faint-extended-candidates/04_classify.py
    label: attached file 04_classify.py
  - path: findings/code/roman-void-aperture-faint-extended-candidates/04_summary.py
    label: attached file 04_summary.py
  - path: findings/code/roman-void-aperture-faint-extended-candidates/05_draft.py
    label: attached file 05_draft.py
  - path: findings/code/roman-void-aperture-faint-extended-candidates/photlib.py
    label: attached file photlib.py
  - path: findings/code/roman-void-aperture-faint-extended-candidates/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/roman-void-aperture-faint-extended-candidates/run_gated.sh
    label: attached file run_gated.sh
  - path: findings/code/roman-void-aperture-faint-extended-candidates/RULES.md
    label: attached file RULES.md
  - path: findings/code/roman-void-aperture-faint-extended-candidates/tables.txt
    label: attached file tables.txt
---

## What was searched

Small/faint extended apparent sources inside the frozen muse_voids projected-underdensity apertures in programs 1049 (COSMOS), 1062 (EDFS) and 1084 (PFAC), against an equal-method control area outside the voids under identical cuts. The void definition is read-only from that wave: eligible 1-arcmin grid centres (depth-qualified coverage >=0.90) with top-hat count in R=4 arcmin at or below 0.60x the field median; the union in this entry is the set of R=4 arcmin circles about those void centres (109/86/87 centres), covering all 20 reported regions (>=5 cells each). Rules were frozen in the attached RULES.md on 2026-12-13 before any in-void Tier-1 count was computed; two dated amendments record a SIMBAD query-formatting fix and a duplicated parent row.

## The projection caveat (central)

Most sources have no redshift. "Void" here is purely 2D projected: an underdensity along the line of sight, NOT a 3D void, with no distance. A candidate inside a void aperture is therefore only an apparent faint extended source in underdense sky. No dwarf luminosity, physical size, membership or distance is claimed for any object in this entry. In 1084 only, Tier-1 sources matched to the wave-3 photo-z table have median z_phot 0.229 in-void vs 0.239 in control (282 vs 3238 matched; descriptive only, wave-3 limits NMAD 0.086 valid z<0.5, slope 0.24 inherited); most Tier-1 sources (including most candidates) have no photo-z match, and 1049/1062 photo-z was not checked.

## Tier-1 definition and rates (the headline number)

Tier-1 (frozen, apparent only): parent-sample rows (muse_mergers, read-only) with 22.0<=m158<=24.0, 0.20<=r50<=1.00 arcsec, 0.20<=semimajor<=1.50 arcsec, ellipticity<=0.75, nn_distance>=2 arcsec, and a sample2 C1 colour match within 0.6 arcsec with -0.5<=C1<=2.5. Areas are the eligible-centre union area (0.25-arcmin grid), split into in-void and control parts the same way.

| Prog | Tier-1 void | Tier-1 ctrl | Area void deg2 | Area ctrl deg2 | Rate void /deg2 | Rate ctrl /deg2 | Ratio | Tier-1 frac of parent void vs ctrl |
|---|---|---|---|---|---|---|---|---|
| 1049 | 1993 | 10668 | 1.504 | 5.562 | 1325±30 | 1918±19 | 0.691±0.017 | 0.178 vs 0.202 |
| 1062 | 5482 | 25533 | 1.187 | 4.016 | 4617±62 | 6357±40 | 0.726±0.011 | 0.365 vs 0.340 |
| 1084 | 3329 | 53318 | 1.201 | 3.299 | 2773±48 | 16163±70 | 0.172±0.003 | 0.289 vs 0.259 |

Pooled ratio 0.399+-0.004 (Poisson only). The per-area deficit is expected: the voids are defined by an overall galaxy underdensity, and Tier-1 sources follow it. The fairer population comparison is the last column: Tier-1 sources make up a similar share of parent galaxies in and out of the voids (1049: 0.178 vs 0.202; 1062: 0.365 vs 0.340; 1084: 0.289 vs 0.259), so there is no excess of faint extended sources in voids per galaxy either. The very low 1084 per-area ratio reflects its depth-heterogeneous control area (deep cells outside the shallow void strata, the same effect documented by muse_voids); it is stated, not corrected away. Errors are Poisson only; cosmic variance and depth systematics are caveats, not folded in. No pixel injection was run; sensitivity is bounded by the parent cuts (m158<=24, aper08 S/N>=8, nvis>=2).

## Tier-2 pixel verification (frozen subset, stated truncation)

Pixel-checking all 10804 in-void Tier-1 sources is not feasible, so a subset was frozen before the Tier-1 list was inspected: up to 3 per region ranked by most diffuse mean surface brightness within r50 (mu_r50 = m158 + 2.5log10(pi r50^2)), requiring nn>=3 arcsec and no m158<20 parent source within 20 arcsec. That gives 60 targets (3 x 20 regions; one duplicated parent pair counts as two stamps of one source). Quantitative PASS on L3 F158 stamps (finite>=0.80, r=0.5 arcsec SNR>=5 vs empty apertures, flux(r<=0.11)/flux(r<=0.5)<0.70): 48/60. Visual classes on the montages: S smooth extended 6, G compact-galaxy-like 32, A artefact 15 (spikes, streaks, halo wings, coverage edges), B blend 5, U unclear 2. Pixel PASS = quantitative + S/G: 38/60 (19/21 in 1049, 12/21 in 1062, 7/18 in 1084). The latent-image test is not applicable (multi-visit L3 coadds, parent nvis>=2; no single-date source is claimed), stated here as required.

## Catalogue checks and the 18 candidates

For the 38 pixel passers: Skydex index (match.py, 10 arcsec) 0 matches; dedupe against muse_smoothdwarfs survivors (10 arcsec), muse_satclumps candidates and muse_clusters candidates (60 arcsec) flags one object (VD-1062-R01-2, 27.8 arcsec from a clusters candidate) which is excluded; SIMBAD Harvard TAP cones (10 arcsec, control NGC 6543 verified through the same path, queried 2026-12-13) match all 19 COSMOS passers to catalogued COSMOS2015/COSMOS2020 galaxies (several at <1 arcsec), so no 1049 object is a candidate. The remaining 18 (11 in 1062, 7 in 1084) have no SIMBAD match within 10 arcsec, no dedupe flag, and a second-filter detection (F062 in 1062, F106/F087-class visits in 1084) at SNR>=3 in r=0.5 arcsec. NED was not checked; DESI was not checked for finalists.

| ID | Field/region | RA | Dec | m158 | Class | SNR r0.5 | 2nd filter SNR |
|---|---|---|---|---|---|---|---|
| VD-1062-R01-1 | 1062 R1 | 58.370555 | -49.680173 | 23.85 | G | 18.6 | f062 16.7 |
| VD-1062-R02-2 | 1062 R2 | 58.886991 | -49.742335 | 23.87 | G | 7.0 | f062 18.0 |
| VD-1062-R02-3 | 1062 R2 | 58.757308 | -49.833244 | 23.28 | G | 23.3 | f062 21.4 |
| VD-1062-R06-1 | 1062 R6 | 59.658919 | -49.488166 | 22.86 | G | 9.5 | f062 8.7 |
| VD-1062-R06-2 | 1062 R6 | 59.534457 | -49.518897 | 23.90 | G | 15.8 | f062 20.3 |
| VD-1062-R06-3 | 1062 R6 | 59.574858 | -49.544909 | 23.96 | G | 24.7 | f062 16.0 |
| VD-1062-R08-1 | 1062 R8 | 58.142352 | -49.349704 | 23.98 | G | 27.3 | f062 17.2 |
| VD-1062-R09-1 | 1062 R9 | 58.378295 | -49.066070 | 23.96 | G | 9.5 | f062 8.6 |
| VD-1062-R09-2 | 1062 R9 | 58.469402 | -49.063089 | 24.00 | G | 18.9 | f062 29.3 |
| VD-1062-R15-2 | 1062 R15 | 59.184489 | -48.837784 | 23.79 | G | 6.1 | f062 6.9 |
| VD-1062-R15-3 | 1062 R15 | 58.762551 | -48.953165 | 23.73 | G | 35.2 | f062 14.6 |
| VD-1084-R05-3 | 1084 R5 | 262.467865 | 72.923417 | 22.53 | G | 26.2 | f106 20.7 |
| VD-1084-R08-2 | 1084 R8 | 266.083489 | 73.016820 | 23.99 | G | 12.8 | f106 6.7 |
| VD-1084-R08-3 | 1084 R8 | 266.249021 | 73.032741 | 23.49 | G | 22.0 | f106 12.1 |
| VD-1084-R11-2 | 1084 R11 | 262.218031 | 73.308043 | 22.83 | G | 7.7 | f106 5.8 |
| VD-1084-R12-3 | 1084 R12 | 266.963068 | 73.333203 | 23.21 | S | 19.0 | f106 14.5 |
| VD-1084-R15-1 | 1084 R15 | 264.119559 | 73.586414 | 23.59 | S | 10.5 | f106 10.8 |
| VD-1084-R15-2 | 1084 R15 | 263.941021 | 73.567136 | 23.87 | G | 24.9 | f106 4.7 |

Reading: these are apparent faint extended sources with no external catalogue counterpart in the shallower EDFS/PFAC reference catalogues. The 1049 control is the warning label: the same frozen selection there recovers known ordinary galaxies, so most or all of the 18 are expected to be background galaxies rather than nearby dwarfs. No distance claim is made for any of them.

## Limitations

2D projection only (no 3D voids, no distances beyond the descriptive 1084 photo-z median comparison); eligible-centre union is a footprint proxy with inherited <=10% aperture coverage holes; Tier-1 requires a sample2 colour match (completeness cost stated in counts); Tier-2 is a frozen ranked subset (60 of 10804 in-void Tier-1), so candidate completeness is by construction limited to the most diffuse isolated sources per region; visual classification is single-reviewer; no injection test was run (sensitivity is the parent catalogue limit); NED and DESI finalist checks not done; per-area rates carry depth/cosmic-variance systematics beyond Poisson errors (1084 especially).
