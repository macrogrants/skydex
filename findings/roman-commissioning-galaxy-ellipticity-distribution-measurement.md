---
id: roman-commissioning-galaxy-ellipticity-distribution-measurement
name: 'Roman deep fields: galaxy ellipticity distribution vs magnitude, colour and size, with stellar-locus quadrature correction'
short_description: 'Galaxy ellipticity distributions vs mag/colour/size in Roman deep fields, star-locus corrected per mag bin'
claim: 'Catalogue ellipticity distributions of resolved galaxies in Roman deep fields 1049, 1062 and 1084 (consolidated L3-cell L4 catalogues, primary F158, AB 19-25, S/N at least 10, semimajor at least 0.20 arcsec; pooled n=401517 in the five magnitude bins), tabulated versus magnitude, per-field colour terciles and size bins, with a deconvolution-lite intrinsic rms per bin: e_rms_intrinsic = sqrt(max(0, <e^2>_galaxies - <e^2>_stars)) using a magnitude-matched star locus from the same catalogues (scalar e=1-b/a; no position angle exists in these catalogues, so no vector PSF subtraction is possible and the correction is stated to be conservative for large galaxies). Pooled intrinsic rms by magnitude: 19-21 int_rms 0.436 (n=40030); 21-22 int_rms 0.423 (n=52852); 22-23 int_rms 0.439 (n=93756); 23-24 int_rms 0.456 (n=124585); 24-25 int_rms 0.443 (n=90294). By size: 0.20-0.35 int_rms 0.354 (n=210797); 0.35-0.60 int_rms 0.462 (n=126951); 0.60-1.00 int_rms 0.589 (n=50328); >=1.00 int_rms 0.757 (n=13441). No individual galaxy intrinsic ellipticity is claimed; this is a sample-distribution measurement.'
claim_type: measurement
status: candidate
kind: galaxy-ellipticity-distribution-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-galaxy-ellipticity-distribution-measurement/fig_mag_size.png
    label: 'Left: pooled F158 intrinsic rms (quadrature-lite), observed galaxy rms and magnitude-matched star-locus rms vs magnitude bin. Right: intrinsic rms vs semimajor size bin.'
  - src: findings/assets/roman-commissioning-galaxy-ellipticity-distribution-measurement/fig_field_colour.png
    label: 'Left: intrinsic rms vs F158 magnitude bin per field. Right: intrinsic rms vs per-field colour tercile (F062-F158 in 1049, F106-F158 in 1062/1084; baselines not pooled).'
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
- label: Sample
  value: 'pooled F158 mag-bin total n=401517; per-field tables in attached tables'
  dim: 'consolidated 0.5 arcsec grid medians, AB 19-25, S/N at least 10, extended, semimajor at least 0.20 arcsec, r50 at least 0.15 arcsec, at least 3 rows over at least 2 visits; star locus from the same catalogues (is_extended mean at most 0.2, semimajor below 0.25 arcsec)'
- label: Intrinsic rms vs magnitude (pooled)
  value: '19-21 int_rms 0.436 (n=40030); 21-22 int_rms 0.423 (n=52852); 22-23 int_rms 0.439 (n=93756); 23-24 int_rms 0.456 (n=124585); 24-25 int_rms 0.443 (n=90294)'
  dim: 'sqrt(max(0,<e^2>_gal-<e^2>_star)) per mag bin, delta-method 1-sigma in tables; scalar e only, no PA available'
- label: Observed vs magnitude (pooled)
  value: '19-21 med 0.350 rms 0.441 frac>=0.6 0.180 (n=40030); 21-22 med 0.345 rms 0.432 frac>=0.6 0.168 (n=52852); 22-23 med 0.369 rms 0.450 frac>=0.6 0.196 (n=93756); 23-24 med 0.396 rms 0.466 frac>=0.6 0.209 (n=124585); 24-25 med 0.420 rms 0.456 frac>=0.6 0.158 (n=90294)'
  dim: 'observed median/rms and frac e>=0.6; frac>=0.6 is a distribution statistic, not the dustlane edge-on sample'
- label: Intrinsic rms vs size (pooled)
  value: '0.20-0.35 int_rms 0.354 (n=210797); 0.35-0.60 int_rms 0.462 (n=126951); 0.60-1.00 int_rms 0.589 (n=50328); >=1.00 int_rms 0.757 (n=13441)'
  dim: 'semimajor bins 0.20-0.35/0.35-0.60/0.60-1.00/>=1.00 arcsec; stellar correction is conservative (biased low) for large galaxies, see assumptions'
- label: Per-field intrinsic rms (mag)
  value: '1049: 19-21 int_rms 0.363 (n=9659); 21-22 int_rms 0.370 (n=12254); 22-23 int_rms 0.376 (n=15336); 23-24 int_rms 0.376 (n=4054); 24-25 int_rms 0.357 (n=1) | 1062: 19-21 int_rms 0.357 (n=8578); 21-22 int_rms 0.345 (n=12309); 22-23 int_rms 0.353 (n=23194); 23-24 int_rms 0.375 (n=33884); 24-25 int_rms 0.395 (n=23027) | 1084: 19-21 int_rms 0.491 (n=21793); 21-22 int_rms 0.472 (n=28289); 22-23 int_rms 0.485 (n=55226); 23-24 int_rms 0.487 (n=86647); 24-25 int_rms 0.458 (n=67266)'
  dim: 'split-half fields check; colour terciles per field: 1049: T1 [-4.499,1.163] 0.370 (n=9834); T2 [1.163,1.892] 0.355 (n=9833); T3 [1.892,5.406] 0.336 (n=9833) | 1062: T1 [-3.862,0.238] 0.369 (n=32051); T2 [0.238,0.554] 0.368 (n=32050); T3 [0.554,4.796] 0.360 (n=32050) | 1084: T1 [-4.950,0.256] 0.372 (n=46906); T2 [0.256,0.599] 0.368 (n=46906); T3 [0.599,6.334] 0.397 (n=46906)'
- label: Split-half (gx parity, pooled mag)
  value: '19-21: 0.436 vs 0.436; 21-22: 0.422 vs 0.423; 22-23: 0.439 vs 0.438; 23-24: 0.456 vs 0.455; 24-25: 0.443 vs 0.442'
  dim: 'even vs odd grid-column halves; full table in attached tables'
- label: Second-filter consistency
  value: '1049/19-21 n=4668 med_d_e=+0.030 med|d_e|=0.046 rho=0.89; 1049/21-22 n=3259 med_d_e=+0.040 med|d_e|=0.055 rho=0.87; 1049/22-23 n=1986 med_d_e=+0.041 med|d_e|=0.059 rho=0.84; 1049/23-24 n=115 med_d_e=+0.051 med|d_e|=0.063 rho=0.75; 1062/19-21 n=7495 med_d_e=+0.019 med|d_e|=0.024 rho=0.97; 1062/21-22 n=10613 med_d_e=+0.021 med|d_e|=0.027 rho=0.96; 1062/22-23 n=18422 med_d_e=+0.024 med|d_e|=0.032 rho=0.95; 1062/23-24 n=23656 med_d_e=+0.030 med|d_e|=0.039 rho=0.92; 1062/24-25 n=10671 med_d_e=+0.028 med|d_e|=0.044 rho=0.89; 1084/19-21 n=5793 med_d_e=+0.022 med|d_e|=0.032 rho=0.93; 1084/21-22 n=7726 med_d_e=+0.021 med|d_e|=0.032 rho=0.92; 1084/22-23 n=13000 med_d_e=+0.019 med|d_e|=0.034 rho=0.92; 1084/23-24 n=14720 med_d_e=+0.016 med|d_e|=0.036 rho=0.91; 1084/24-25 n=7193 med_d_e=+0.013 med|d_e|=0.037 rho=0.89'
  dim: 'matched sources passing galaxy cuts in both filters (1049 F062, 1062/1084 F106 vs F158), per primary mag bin; own-filter intrinsic rms in tables'
- label: Planted recovery
  value: 'true rms 0.4248, recovered 0.4249, diff +0.0000'
  dim: 'catalogue-level quadrature arithmetic test only (seed 20261212, 200000 synthetic), not a pixel completeness claim'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Pooled intrinsic ellipticity rms by F158 magnitude bin'
  plot:
    mode: line
    x_label: F158 AB magnitude (bin centre)
    y_label: Intrinsic rms ellipticity (quadrature-lite)
    y_ref: 0.3
    series:
    - label: 'Pooled intrinsic rms vs mag'
      color: "#257de0"
      points:
      - [20.0, 0.4360, 0.0]
      - [21.5, 0.4225, 0.0]
      - [22.5, 0.4386, 0.0]
      - [23.5, 0.4555, 0.0]
      - [24.5, 0.4427, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; 01_build.py, 02_measure.py, 03_figures.py, 04_planted.py and 05_make_entry.py rebuild the consolidation, tables, figures, planted check and this entry from the cached L3-cell catalogues in the project cache.'
  data_inputs: 'Cached L3-cell L4 catalogues (read-only) for programs 1049, 1062, 1084, filters F158 and F062 (1049) / F106 (1062, 1084)'
---

## What was measured

Catalogue ellipticity distributions of resolved galaxies in Roman deep
fields 1049 (COSMOS), 1062 (EDFS/HLTDS) and 1084 (PFAC), from the cached
L3-cell L4 catalogues consolidated on a 0.5 arcsec grid exactly as in the
muse_expdisk/muse_mergers parents (per-filter medians, at least 3 rows over
at least 2 visits). Galaxy cuts (frozen 2026-12-12 in the dated rules file
before any distribution statistic): AB 19-25 in the filter being measured,
median aper08 S/N at least 10, median psf_flags 0, mean is_extended fraction
above 0.5, semimajor at least 0.20 arcsec, r50 at least 0.15 arcsec.
image_flags is not a cut. The star locus uses the same catalogues and cuts
except mean is_extended at most 0.2, semimajor below 0.25 arcsec and r50
below 0.20 arcsec. Pooled intrinsic rms by magnitude: 19-21 int_rms 0.436 (n=40030); 21-22 int_rms 0.423 (n=52852); 22-23 int_rms 0.439 (n=93756); 23-24 int_rms 0.456 (n=124585); 24-25 int_rms 0.443 (n=90294).
Observed by magnitude: 19-21 med 0.350 rms 0.441 frac>=0.6 0.180 (n=40030); 21-22 med 0.345 rms 0.432 frac>=0.6 0.168 (n=52852); 22-23 med 0.369 rms 0.450 frac>=0.6 0.196 (n=93756); 23-24 med 0.396 rms 0.466 frac>=0.6 0.209 (n=124585); 24-25 med 0.420 rms 0.456 frac>=0.6 0.158 (n=90294). By size: 0.20-0.35 int_rms 0.354 (n=210797); 0.35-0.60 int_rms 0.462 (n=126951); 0.60-1.00 int_rms 0.589 (n=50328); >=1.00 int_rms 0.757 (n=13441).
Per field (mag): 1049: 19-21 int_rms 0.363 (n=9659); 21-22 int_rms 0.370 (n=12254); 22-23 int_rms 0.376 (n=15336); 23-24 int_rms 0.376 (n=4054); 24-25 int_rms 0.357 (n=1) | 1062: 19-21 int_rms 0.357 (n=8578); 21-22 int_rms 0.345 (n=12309); 22-23 int_rms 0.353 (n=23194); 23-24 int_rms 0.375 (n=33884); 24-25 int_rms 0.395 (n=23027) | 1084: 19-21 int_rms 0.491 (n=21793); 21-22 int_rms 0.472 (n=28289); 22-23 int_rms 0.485 (n=55226); 23-24 int_rms 0.487 (n=86647); 24-25 int_rms 0.458 (n=67266). Colour terciles (per-field baselines, not pooled):
1049: T1 [-4.499,1.163] 0.370 (n=9834); T2 [1.163,1.892] 0.355 (n=9833); T3 [1.892,5.406] 0.336 (n=9833) | 1062: T1 [-3.862,0.238] 0.369 (n=32051); T2 [0.238,0.554] 0.368 (n=32050); T3 [0.554,4.796] 0.360 (n=32050) | 1084: T1 [-4.950,0.256] 0.372 (n=46906); T2 [0.256,0.599] 0.368 (n=46906); T3 [0.599,6.334] 0.397 (n=46906). Full per-bin tables (mean/median/rms/percentiles/fractions at
e>=0.3/0.5/0.6/0.8, star second moment, D, intrinsic rms with delta-method
interval, star counts) are in the attached tables file.

## Estimator and stated assumptions

The cached catalogues carry scalar ellipticity e=1-b/a with no position
angle, so a vector PSF subtraction is impossible. The frozen
deconvolution-lite estimator is quadrature on the second moment per bin:
e_rms_intrinsic = sqrt(max(0, <e^2>_galaxies - <e^2>_star)), with the star
term magnitude-matched (for non-mag bins, weighted by the galaxy mag-bin
counts; same field/filter). Assumptions, stated plainly: (1) the PSF+noise
contribution to <e^2> for a galaxy equals that of a same-magnitude star;
PSF anisotropy is diluted in larger galaxies, so subtracting the full
stellar term biases intrinsic rms low (conservative), increasingly in the
largest size bins; (2) shape-noise at fixed magnitude differs between point
and extended sources and is not modelled; (3) is_extended misclassification
contaminates both samples, worst at faint magnitudes where the star locus is
sparsest (per-bin star counts are tabulated; low-count bins are flagged, not
dropped); (4) no completeness correction — these are distributions of
catalogue-detected resolved S/N>=10 sources, not a population-complete
sample; (5) no individual-galaxy intrinsic ellipticity is claimed. (6) The
estimator subtracts the stellar second moment only; it does not undo PSF
circularization (convolution reduces galaxy e by a size-dependent factor),
so the residual rms remains filter- and size-dependent — the second-filter
check shows matched sources with systematically higher e at the shorter
wavelength. The size trend therefore mixes intrinsic shape, the semimajor
segment definition, and blends/trails among the largest segments, and is
not interpreted as a pure physical size trend. 1049 contributes essentially
no sources at AB 24-25 (n=1 galaxy, star locus n=2), so the pooled 24-25
bin is effectively 1062+1084, and per-field intrinsic rms differs by field
(1084 higher); the pooled value is a sample mix, not a universal constant.

## Cross-checks

Split-half fields: per-field tables above vs pooled, plus a gx-parity
split-half of the pooled sample (19-21: 0.436 vs 0.436; 21-22: 0.422 vs 0.423; 22-23: 0.439 vs 0.438; 23-24: 0.456 vs 0.455; 24-25: 0.443 vs 0.442). Second filter: sources passing
galaxy cuts in both filters per field (1049 F062, 1062/1084 F106), with
own-filter intrinsic rms tabulated (1049/19-21 n=4668 med_d_e=+0.030 med|d_e|=0.046 rho=0.89; 1049/21-22 n=3259 med_d_e=+0.040 med|d_e|=0.055 rho=0.87; 1049/22-23 n=1986 med_d_e=+0.041 med|d_e|=0.059 rho=0.84; 1049/23-24 n=115 med_d_e=+0.051 med|d_e|=0.063 rho=0.75; 1062/19-21 n=7495 med_d_e=+0.019 med|d_e|=0.024 rho=0.97; 1062/21-22 n=10613 med_d_e=+0.021 med|d_e|=0.027 rho=0.96; 1062/22-23 n=18422 med_d_e=+0.024 med|d_e|=0.032 rho=0.95; 1062/23-24 n=23656 med_d_e=+0.030 med|d_e|=0.039 rho=0.92; 1062/24-25 n=10671 med_d_e=+0.028 med|d_e|=0.044 rho=0.89; 1084/19-21 n=5793 med_d_e=+0.022 med|d_e|=0.032 rho=0.93; 1084/21-22 n=7726 med_d_e=+0.021 med|d_e|=0.032 rho=0.92; 1084/22-23 n=13000 med_d_e=+0.019 med|d_e|=0.034 rho=0.92; 1084/23-24 n=14720 med_d_e=+0.016 med|d_e|=0.036 rho=0.91; 1084/24-25 n=7193 med_d_e=+0.013 med|d_e|=0.037 rho=0.89). Planted catalogue-level
recovery: true rms 0.4248, recovered 0.4249
(diff +0.0000, 200000 synthetic, seed 20261212) — this tests
the quadrature arithmetic and binning only, not pixel completeness.

## Boundaries with neighbouring measurements

frac e>=0.6 here is a distribution statistic of the resolved parent; it is
not the muse_dustlane (PR823) edge-on sample (which adds semimajor
0.35-3 arcsec, nn>=2 arcsec, S/N>=15 and pixel inspection, 0 clear). The
e<=0.55 muse_barfrac (PR905) parent truncation is not used here; the full
observed distribution including e>0.55 is tabulated. muse_expdisk (PR924)
ellipticity terciles describe its concentration proxy, not this
distribution. muse_psfshape (PR922) measures the PSF/star shapes per
detector from per-exposure catalogues; here the star locus is recomputed
from the same consolidated catalogues as the galaxies, per magnitude bin.

## What was not checked

No redshifts, no NED/VizieR/SIMBAD queries (no candidate is claimed, so no
known-object check applies), no pixel re-measurement of shapes, no
position-angle/vector correction (unavailable in these catalogues), no
completeness or population correction, and no fields/filters beyond
1049/1062/1084 F158 plus F062/F106. Latent-image test: inapplicable — the
measurement rests on consolidated multi-visit catalogues, not any single
exposure or date.
