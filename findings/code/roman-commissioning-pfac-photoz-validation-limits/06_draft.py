import os, json, shutil
import numpy as np, pandas as pd
ID="roman-commissioning-pfac-photoz-validation-limits"
SRC=f"skydex/muse_photoz/{ID}"; ATT=os.path.join(SRC,"attach"); os.makedirs(ATT,exist_ok=True)
for f in ["fig_validation.webp","fig_d1mag.webp","montage_top20.webp"]:
    shutil.copy(f"work/muse_photoz/figs/{f}", os.path.join(SRC,f))
M=pd.read_csv("work/muse_photoz/metrics.csv"); js=json.load(open("work/muse_photoz/fit_summary.json"))
te=pd.read_csv("work/muse_photoz/validation_test_photoz.csv"); tr=pd.read_csv("work/muse_photoz/validation_train_photoz.csv")
def row(l): 
    r=M[M.label==l].iloc[0]; return r
t=row("test_heldout"); tra=row("train_apparent"); perm=row("test_permuted_z_control")
corr=float(np.corrcoef(te.z_spec,te.z_phot)[0,1]); slope,intercept=np.polyfit(te.z_spec,te.z_phot,1)
pts=",".join(f"[{r.z_spec:.4f},{r.z_phot:.4f}]" for r in te.itertuples())
# attach tables
for fn in ["metrics.csv","validation_test_photoz.csv","validation_train_photoz.csv","pixel_verdicts.csv","cutflow_sample.csv","cutflow_validation.csv"]:
    shutil.copy(f"work/muse_photoz/{fn}", os.path.join(ATT,fn))
shutil.copy("work/muse_photoz/RULES.md", os.path.join(ATT,"RULES.md"))
shutil.copy("work/muse_photoz/simbad_log.txt", os.path.join(ATT,"simbad_log.txt"))
# minor tables bundle
with open(os.path.join(ATT,"minor_tables.txt"),"w") as fh:
    fh.write("### fit_summary.json\n"+json.dumps(js,indent=1)+"\n")
    fh.write("\n### skydex_top20.csv (match.py 10 arcsec cones)\n")
    try: fh.write(open("work/muse_photoz/skydex_top20.csv").read())
    except Exception: fh.write("(no skydex_top20.csv)\n")
for s in ["01_build.py","02_fit.py","03_pixel.py","04_checks.py","05_figs.py","06_draft.py","30_stage.py","run_all.sh"]:
    p=f"code/muse_photoz/{s}"
    if os.path.exists(p): shutil.copy(p, os.path.join(ATT,s))
att=sorted(os.listdir(ATT))
repro="".join(f"  - path: findings/code/{ID}/{f}\n    label: attached file {f}\n" for f in att)
md=f"""---
id: {ID}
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
  - src: findings/assets/{ID}/montage_top20.webp
    label: 'L3 F158 stamps (61x61 px, 3.4 arcsec) of the 20 largest colour-distance outliers, red cross = catalogue position: every stamp is centred on a saturated bright star with diffraction spikes (one on a bright streak); none is a credible galaxy SED outlier'
  - src: findings/assets/{ID}/fig_d1mag.webp
    label: 'Nearest-training-neighbour colour distance d1 versus F158 magnitude for the 54,088-source sample, with the frozen outlier threshold D_out and the bright training magnitude limit'
  crosshair: false
  fov_arcsec: 3.4
  scale_label: 'Montage stamps 61 px (3.4 arcsec) across'
  figure: findings/assets/{ID}/fig_validation.webp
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
  value: 'bias {t.bias:+.3f}, NMAD {t.nmad:.3f}, catastrophic {t.catfrac:.1%}'
  dim: 'catastrophic = |dz|/(1+z)>0.15 (1 of 61); correlation 0.50, slope 0.24 - strong regression to the mean, valid only inside the z~0.06-0.49 training range'
- label: Train-apparent (overfit contrast)
  value: 'bias {tra.bias:+.3f}, NMAD {tra.nmad:.3f}'
  dim: 'includes each train object as its own neighbour; not a performance estimate'
- label: Colour outliers
  value: '16,758 of 54,088 (31%) beyond D_out; 0 credible in top-20 pixel checks'
  dim: 'D_out = 3 x median train leave-one-out distance = {js["D_out"]:.2f}; 10/61 (16%) of held-out DESI also exceed it, so the flag mostly marks normal galaxies outside the bright low-z locus'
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
    series: [{{"label":"held-out test (n=61)","points":[{pts}]}}]
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the cached master catalogues and the DESI field list.'
  files:
{repro}---

## What was searched

Program 1084 (the PFAC deep field) multi-filter linked sources from the cached L3/L4 master catalogues (3,285,788 sources), with aperture (aper02) magnitudes in F087, F106, F129, F158 and F184 and colours F087-F106, F106-F129, F129-F158, F158-F184. The frozen sample (rules written before any estimator was fit) requires F158 magnitude 17-24, S/N(F158)>=8, at least 4 of the 5 filters at S/N>=5, an extended flag (ext_F158>=0.5), and at least 2 colours present: 54,088 sources. Of these, 15,592 have all 4 colours, 38,377 have 3 (mostly missing F087, which is S/N>=5 for only 62 of 151 inventoried DESI matches) and 119 have 2. A total of 24,216 sample sources rest on a single F158 visit coadd (flagged per row in the rebuilt table).

## Estimator and validation design

The estimator is deliberately simple and frozen in advance: k-nearest neighbours (k=10, inverse-square weights) in standardised colour space, trained only on DESI galaxies with secure redshifts in the same field. The validation set uses the wave-1 grism cuts (zwarn=0, spectype GALAXY, 0.05<z<0.5, deltachi2>100; 133 DESI objects), matched within 2 arcsec to the sample photometry (122 survive). It is split by alternating targetid order into 61 train and 61 test objects; colour scales, the distance metric and the outlier threshold come from the train half only, and the test half was never used for fitting or tuning. There are no other DESI galaxies in this field at higher redshift to train on (one galaxy at z=1.68 fails the wave-1 deltachi2 cut), so **the training range is z=0.06-0.49 and this entry makes no claim beyond it**: the field-wide photo-z values in the rebuilt table are interpolations inside that range for objects whose colours resemble bright low-z DESI galaxies, and extrapolations (flagged) for the rest.

## Held-out validation (the headline numbers)

On the 61 held-out DESI galaxies: bias (median dz) {t.bias:+.3f}, NMAD scatter {t.nmad:.3f}, standard deviation {t['std']:.3f}, catastrophic fraction {t.catfrac:.1%} (1 of 61 at |dz|/(1+z)>0.15), correlation with spectroscopic z 0.50 and regression slope 0.24. By frozen bins: at z<0.25 (n=31) bias +0.090, NMAD 0.044; at z>=0.25 (n=30) bias -0.024, NMAD 0.051; at F158<=21 (n=49) NMAD 0.093; at F158>21 (n=12, low-n) NMAD 0.044. The estimator compresses the true range (slope 0.24): it emits z_phot between 0.07 and 0.46 for the whole sample whatever the object. Controls: the train-apparent NMAD is {tra.nmad:.3f} (each train object is its own nearest neighbour, so this measures overfitting, not performance), and a permuted-redshift control (RandomState 42) on the same test set gives NMAD {perm.nmad:.3f} and catastrophic fraction {perm.catfrac:.1%} — i.e. the colour information beats chance, but only modestly, because the redshift range is narrow and the four red colours evolve weakly over z=0.06-0.49. **In short: at bright magnitudes and z<0.5 the estimator is a weak prior (scatter ~0.09 in z), not a measurement; outside the training range it is unvalidated.**

## Colour outliers and pixel checks

The frozen outlier rule flags sample objects whose nearest training neighbour in colour space is farther than D_out = {js["D_out"]:.2f} (= 3 x the median train leave-one-out distance) and which have at least 3 colours: 16,758 of 54,088 (31%), plus 97 far-but-sparse. This flag is **not** a clean exotic-SED selection: 10 of 61 held-out normal DESI galaxies (16%) also exceed D_out, and the typical flagged object is simply a fainter and/or higher-redshift galaxy far from the bright low-z locus (18% of the sample, and 24% of outliers, are fainter than every training object). For the extreme tail, the 20 largest-distance outliers (d1 up to 102, colours off by 5-9 mag) were pixel-checked in L3 F158 coadd cutouts (61x61 px stamps; fetched per sky cell, deleted after rendering). **All 20 are centred on saturated bright stars with diffraction spikes (one lies on a bright streak): the catalogue colours are mismatched photometry of bright stars, not galaxy SEDs. Zero of 20 is credible.** Five of the 20 match SIMBAD stars within 10 arcsec (Harvard TAP, control NGC 6543 returned; e.g. the TOI-1302 host star); the rest have no SIMBAD counterpart within 10 arcsec, consistent with unnamed bright field stars. None matches a PR 627 high-redshift candidate or a PR 745 red-compact candidate within 5 arcsec (read-only local tables); Skydex 10-arcsec cones return only incidental table rows (lens-candidate and dropout-control tables), not centred entries. Because nothing survives, no outlier candidate is claimed, and the latent-image test is inapplicable to every claim here: sample fluxes are multi-visit linked catalogue values, and the pixel-checked objects are rejected on their stamps (4 of the 20 are single-visit in F158 and are flagged as such in the table; no claim rests on them).

## What was not checked / limits

- Colour degeneracies are the main failure: with only F087-F184 and a z<0.5 bright training set, the estimator cannot distinguish redshift from galaxy type, dust or age over the full field population, and it must not be read as a z<3 photo-z catalogue. No template-fitting photo-z (the highz search's method for dropouts) was run here.
- Pixel verification covers only the 20 most extreme outliers; the remaining ~16.7k flagged objects were not individually imaged and are mostly expected normal galaxies — they are a distance-from-locus list, not candidates.
- SIMBAD coverage is incomplete for unnamed bright stars (14 of 20 top outliers have no counterpart within 10 arcsec despite a saturated star on the stamp); "no SIMBAD match" is not evidence of novelty here.
- No injection test was run: the estimator is a deterministic kNN rule whose held-out behaviour is measured directly on DESI; there is no detection threshold to calibrate.
- F087 is shallow in this field (S/N>=5 for only ~40% of inventoried DESI matches), so 4-colour objects are a minority; distances for 3-colour objects rest on F106/F129/F158/F184 only.

## Reproduce

The attached bundle contains the frozen rules, the sample builder, the estimator/validation script, the pixel checker, the catalogue-check script, the figure script and this draft generator, plus reduced output tables (metrics, held-out and train photo-z rows, pixel verdicts for the top 20, cutflows, SIMBAD log) and a concatenated minor-tables file. The full 54,088-row photo-z table and the 16,758-row outlier list are **not** bundled; `run_all.sh` in the bundle rebuilds them from the cached master catalogues (`work/highz/master/1084_*.parquet`, read-only) and the DESI field list (`work/highz/spec/field_redshifts_desi.csv`) with the project interpreter. L3 coadd images are not bundled; the pixel script range-reads only the needed sky cells from the public bucket and deletes them after rendering stamps.
"""
open(os.path.join(SRC,ID+".md"),"w").write(md)
print("wrote entry", len(md), "attach files", att)
