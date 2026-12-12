---
id: roman-commissioning-pfac-photoz-validation-limits
name: 'Roman PFAC (program 1084): colour photometric redshifts validated on DESI, and their limits'
short_description: 'kNN colour photo-z in PFAC: held-out NMAD 0.086 at z<0.5 only; no credible SED outlier survives pixel checks'
claim: 'A frozen k-nearest-neighbour colour estimator trained on 61 DESI galaxies in the PFAC field (program 1084, z=0.06-0.49) and tested on 61 held-out DESI galaxies gives bias +0.033, NMAD scatter 0.086 and a 1.6% catastrophic-outlier fraction, with strong regression to the mean (slope 0.24, correlation 0.50); it is a weak prior inside the training range and unvalidated outside it. Applied to 54,088 extended multi-filter field sources, 31% lie farther than the frozen colour-distance threshold from the DESI locus, but the 20 most extreme such objects are all saturated bright stars in L3 pixel stamps, so no credible SED-outlier candidate survives.'
claim_type: null-result
status: candidate
kind: photometric-redshift-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutouts:
  - src: findings/assets/roman-commissioning-pfac-photoz-validation-limits/montage_top20.webp
    label: 'L3 F158 stamps (61x61 px, 3.4 arcsec) of the 20 largest colour-distance outliers, red cross = catalogue position: every stamp is centred on a saturated bright star with diffraction spikes (one on a bright streak); none is a credible galaxy SED outlier'
  - src: findings/assets/roman-commissioning-pfac-photoz-validation-limits/fig_d1mag.webp
    label: 'Nearest-training-neighbour colour distance d1 versus F158 magnitude for the 54,088-source sample, with the frozen outlier threshold D_out and the bright training magnitude limit'
  crosshair: false
  fov_arcsec: 3.4
  scale_label: 'Montage stamps 61 px (3.4 arcsec) across'
  figure: findings/assets/roman-commissioning-pfac-photoz-validation-limits/fig_validation.webp
  figure_caption: 'kNN colour photo-z versus DESI spectroscopic z: grey train-apparent points hug the line, red held-out test points regress strongly to the mean (slope 0.24).'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1084
- DESI DR1
summary_rows:
- label: Sample
  value: 54,088 extended multi-filter sources
  dim: 'from 3,285,788 master linked sources in program 1084; F158 aper magnitude 17-24, S/N(F158)>=8, >=4 of 5 filters at S/N>=5, ext>=0.5, >=2 colours'
- label: Validation set
  value: 122 DESI galaxies (61 train / 61 test)
  dim: 'zwarn=0, GALAXY, 0.05<z<0.5, deltachi2>100 (wave-1 cuts), matched within 2 arcsec in the sample; split by alternating targetid order, test never fitted'
- label: Held-out performance (test)
  value: 'bias +0.033, NMAD 0.086, catastrophic 1.6%'
  dim: 'catastrophic = |dz|/(1+z)>0.15 (1 of 61); correlation 0.50, slope 0.24 - strong regression to the mean, valid only inside the z~0.06-0.49 training range'
- label: Train-apparent (overfit contrast)
  value: 'bias +0.002, NMAD 0.018'
  dim: 'includes each train object as its own neighbour; not a performance estimate'
- label: Colour outliers
  value: '16,758 of 54,088 (31%) beyond D_out; 0 credible in top-20 pixel checks'
  dim: 'D_out = 3 x median train leave-one-out distance = 0.92; 10/61 (16%) of held-out DESI also exceed it, so the flag mostly marks normal galaxies outside the bright low-z locus'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed by the Roman Science Operations Center at STScI (MAST). Spectroscopic redshifts: DESI DR1 (NOIRLab Data Lab).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084; DESI DR1 field redshifts
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Held-out NMAD 0.086 at z<0.5 only; no credible colour outlier survives pixel checks
  plot:
    mode: scatter
    x_label: DESI spectroscopic z
    y_label: kNN colour photo-z
    series: [{"label":"held-out test (n=61)","points":[[0.3304,0.2852],[0.1870,0.2773],[0.2183,0.2241],[0.2173,0.3208],[0.2161,0.3428],[0.2412,0.2653],[0.2172,0.3085],[0.0993,0.2613],[0.3837,0.2296],[0.1828,0.2875],[0.0966,0.1468],[0.3831,0.2605],[0.2263,0.2845],[0.0718,0.2593],[0.2189,0.2698],[0.2924,0.2687],[0.2189,0.2816],[0.3323,0.2806],[0.2714,0.2645],[0.2692,0.2580],[0.2912,0.3114],[0.4311,0.3339],[0.3317,0.2890],[0.3314,0.2865],[0.3092,0.2413],[0.3110,0.3620],[0.3298,0.3159],[0.1455,0.2656],[0.1159,0.2314],[0.0945,0.2055],[0.2014,0.2935],[0.2908,0.2354],[0.1442,0.2062],[0.4931,0.3086],[0.2651,0.2043],[0.3307,0.3466],[0.2845,0.2944],[0.1569,0.2762],[0.2909,0.3260],[0.1615,0.2621],[0.2174,0.2731],[0.2240,0.2942],[0.0949,0.1988],[0.2175,0.2883],[0.1853,0.2384],[0.2257,0.1958],[0.1732,0.2164],[0.2773,0.2756],[0.0966,0.1541],[0.1477,0.2994],[0.3673,0.2592],[0.2653,0.2986],[0.3291,0.3078],[0.3322,0.3045],[0.3257,0.3009],[0.2891,0.2871],[0.2906,0.3014],[0.1528,0.2154],[0.3825,0.2671],[0.3375,0.3491],[0.1521,0.3027]]}]
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the cached master catalogues and the DESI field list.'
  files:
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/01_build.py
    label: attached file 01_build.py
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/02_fit.py
    label: attached file 02_fit.py
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/03_pixel.py
    label: attached file 03_pixel.py
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/04_checks.py
    label: attached file 04_checks.py
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/05_figs.py
    label: attached file 05_figs.py
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/06_draft.py
    label: attached file 06_draft.py
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/30_stage.py
    label: attached file 30_stage.py
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/RULES.md
    label: attached file RULES.md
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/cutflow_sample.csv
    label: attached file cutflow_sample.csv
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/cutflow_validation.csv
    label: attached file cutflow_validation.csv
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/metrics.csv
    label: attached file metrics.csv
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/minor_tables.txt
    label: attached file minor_tables.txt
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/pixel_verdicts.csv
    label: attached file pixel_verdicts.csv
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/simbad_log.txt
    label: attached file simbad_log.txt
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/validation_test_photoz.csv
    label: attached file validation_test_photoz.csv
  - path: findings/code/roman-commissioning-pfac-photoz-validation-limits/validation_train_photoz.csv
    label: attached file validation_train_photoz.csv
---

## What was searched

Program 1084 (the PFAC deep field) multi-filter linked sources from the cached L3/L4 master catalogues (3,285,788 sources), with aperture (aper02) magnitudes in F087, F106, F129, F158 and F184 and colours F087-F106, F106-F129, F129-F158, F158-F184. The frozen sample (rules written before any estimator was fit) requires F158 magnitude 17-24, S/N(F158)>=8, at least 4 of the 5 filters at S/N>=5, an extended flag (ext_F158>=0.5), and at least 2 colours present: 54,088 sources. Of these, 15,592 have all 4 colours, 38,377 have 3 (mostly missing F087, which is S/N>=5 for only 62 of 151 inventoried DESI matches) and 119 have 2. A total of 24,216 sample sources rest on a single F158 visit coadd (flagged per row in the rebuilt table).

## Estimator and validation design

The estimator is deliberately simple and frozen in advance: k-nearest neighbours (k=10, inverse-square weights) in standardised colour space, trained only on DESI galaxies with secure redshifts in the same field. The validation set uses the wave-1 grism cuts (zwarn=0, spectype GALAXY, 0.05<z<0.5, deltachi2>100; 133 DESI objects), matched within 2 arcsec to the sample photometry (122 survive). It is split by alternating targetid order into 61 train and 61 test objects; colour scales, the distance metric and the outlier threshold come from the train half only, and the test half was never used for fitting or tuning. There are no other DESI galaxies in this field at higher redshift to train on (one galaxy at z=1.68 fails the wave-1 deltachi2 cut), so **the training range is z=0.06-0.49 and this entry makes no claim beyond it**: the field-wide photo-z values in the rebuilt table are interpolations inside that range for objects whose colours resemble bright low-z DESI galaxies, and extrapolations (flagged) for the rest.

## Held-out validation (the headline numbers)

On the 61 held-out DESI galaxies: bias (median dz) +0.033, NMAD scatter 0.086, standard deviation 0.080, catastrophic fraction 1.6% (1 of 61 at |dz|/(1+z)>0.15), correlation with spectroscopic z 0.50 and regression slope 0.24. By frozen bins: at z<0.25 (n=31) bias +0.090, NMAD 0.044; at z>=0.25 (n=30) bias -0.024, NMAD 0.051; at F158<=21 (n=49) NMAD 0.093; at F158>21 (n=12, low-n) NMAD 0.044. The estimator compresses the true range (slope 0.24): it emits z_phot between 0.07 and 0.46 for the whole sample whatever the object. Controls: the train-apparent NMAD is 0.018 (each train object is its own nearest neighbour, so this measures overfitting, not performance), and a permuted-redshift control (RandomState 42) on the same test set gives NMAD 0.094 and catastrophic fraction 9.8% — i.e. the colour information beats chance, but only modestly, because the redshift range is narrow and the four red colours evolve weakly over z=0.06-0.49. **In short: at bright magnitudes and z<0.5 the estimator is a weak prior (scatter ~0.09 in z), not a measurement; outside the training range it is unvalidated.**

## Colour outliers and pixel checks

The frozen outlier rule flags sample objects whose nearest training neighbour in colour space is farther than D_out = 0.92 (= 3 x the median train leave-one-out distance) and which have at least 3 colours: 16,758 of 54,088 (31%), plus 97 far-but-sparse. This flag is **not** a clean exotic-SED selection: 10 of 61 held-out normal DESI galaxies (16%) also exceed D_out, and the typical flagged object is simply a fainter and/or higher-redshift galaxy far from the bright low-z locus (18% of the sample, and 24% of outliers, are fainter than every training object). For the extreme tail, the 20 largest-distance outliers (d1 up to 102, colours off by 5-9 mag) were pixel-checked in L3 F158 coadd cutouts (61x61 px stamps; fetched per sky cell, deleted after rendering). **All 20 are centred on saturated bright stars with diffraction spikes (one lies on a bright streak): the catalogue colours are mismatched photometry of bright stars, not galaxy SEDs. Zero of 20 is credible.** Five of the 20 match SIMBAD stars within 10 arcsec (Harvard TAP, control NGC 6543 returned; e.g. the TOI-1302 host star); the rest have no SIMBAD counterpart within 10 arcsec, consistent with unnamed bright field stars. None matches a PR 627 high-redshift candidate or a PR 745 red-compact candidate within 5 arcsec (read-only local tables); Skydex 10-arcsec cones return only incidental table rows (lens-candidate and dropout-control tables), not centred entries. Because nothing survives, no outlier candidate is claimed, and the latent-image test is inapplicable to every claim here: sample fluxes are multi-visit linked catalogue values, and the pixel-checked objects are rejected on their stamps (4 of the 20 are single-visit in F158 and are flagged as such in the table; no claim rests on them).

## What was not checked / limits

- Colour degeneracies are the main failure: with only F087-F184 and a z<0.5 bright training set, the estimator cannot distinguish redshift from galaxy type, dust or age over the full field population, and it must not be read as a z<3 photo-z catalogue. No template-fitting photo-z (the highz search's method for dropouts) was run here.
- Pixel verification covers only the 20 most extreme outliers; the remaining ~16.7k flagged objects were not individually imaged and are mostly expected normal galaxies — they are a distance-from-locus list, not candidates.
- SIMBAD coverage is incomplete for unnamed bright stars (14 of 20 top outliers have no counterpart within 10 arcsec despite a saturated star on the stamp); "no SIMBAD match" is not evidence of novelty here.
- No injection test was run: the estimator is a deterministic kNN rule whose held-out behaviour is measured directly on DESI; there is no detection threshold to calibrate.
- F087 is shallow in this field (S/N>=5 for only ~40% of inventoried DESI matches), so 4-colour objects are a minority; distances for 3-colour objects rest on F106/F129/F158/F184 only.

## Reproduce

The attached bundle contains the frozen rules, the sample builder, the estimator/validation script, the pixel checker, the catalogue-check script, the figure script and this draft generator, plus reduced output tables (metrics, held-out and train photo-z rows, pixel verdicts for the top 20, cutflows, SIMBAD log) and a concatenated minor-tables file. The full 54,088-row photo-z table and the 16,758-row outlier list are **not** bundled; `run_all.sh` in the bundle rebuilds them from the cached master catalogues (`work/highz/master/1084_*.parquet`, read-only) and the DESI field list (`work/highz/spec/field_redshifts_desi.csv`) with the project interpreter. L3 coadd images are not bundled; the pixel script range-reads only the needed sky cells from the public bucket and deletes them after rendering stamps.
