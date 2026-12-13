import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, shutil; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
OUT="work/muse_galellip"; ID="roman-commissioning-galaxy-ellipticity-distribution-measurement"
S=f"skydex/muse_galellip/{ID}"; os.makedirs(S,exist_ok=True)
for f in ("fig_mag_size.png","fig_field_colour.png"): shutil.copy(f"{OUT}/{f}",f"{S}/{f}")
pool=pd.read_csv(f"{OUT}/bins_pooled.csv"); pf=pd.read_csv(f"{OUT}/bins_perfield.csv")
star=pd.read_csv(f"{OUT}/star_locus.csv"); sh=pd.read_csv(f"{OUT}/split_half.csv")
sec=pd.read_csv(f"{OUT}/bins_secondfilter.csv"); mat=pd.read_csv(f"{OUT}/matched_secondfilter.csv")
plant=pd.read_csv(f"{OUT}/planted.csv").iloc[0]
mag=pool[pool.dim=="mag"]; size=pool[pool.dim=="size"]
def fmtbins(df,label):
    return "; ".join(f"{r['bin']} {label} {r.e_rms_int:.3f} (n={int(r.n_gal)})" for _,r in df.iterrows())
def obsbins(df):
    return "; ".join(f"{r['bin']} med {r.median_e:.3f} rms {r.rms_e:.3f} frac>=0.6 {r.frac_e_ge_0p6:.3f} (n={int(r.n_gal)})" for _,r in df.iterrows())
# tables.txt bundle
parts=[]
for name in ("bins_pooled.csv","bins_perfield.csv","star_locus.csv","split_half.csv","bins_secondfilter.csv","matched_secondfilter.csv","planted.csv","counts.txt"):
    parts.append(f"### {name}\n"+open(f"{OUT}/{name}").read())
open(f"{S}/tables.txt","w").write("\n".join(parts))
centres={"19-21":20.0,"21-22":21.5,"22-23":22.5,"23-24":23.5,"24-25":24.5}
pts="\n".join(f"      - [{centres[r['bin']]}, {r.e_rms_int:.4f}, 0.0]" for _,r in mag.iterrows() if r["bin"] in centres)
halfdiff=[]
for b,g in sh.groupby("bin"):
    if len(g)==2: halfdiff.append(f"{b}: {g.e_rms_int.iloc[0]:.3f} vs {g.e_rms_int.iloc[1]:.3f}")
sh_txt="; ".join(halfdiff)
mat_txt="; ".join(f"{r.prog}/{r.magbin} n={int(r.n_matched)} med_d_e={r.median_delta_e:+.3f} med|d_e|={r.median_abs_delta_e:.3f} rho={r.spearman_e:.2f}" for _,r in mat.iterrows())
pf_mag=" | ".join(f"{p}: "+fmtbins(g,"int_rms") for p,g in pf[pf.dim=="mag"].groupby("prog"))
col_txt=" | ".join(f"{p}: "+"; ".join(f"{r['bin']} {r.e_rms_int:.3f} (n={int(r.n_gal)})" for _,r in g.iterrows()) for p,g in pf[pf.dim=="colour"].groupby("prog"))
ngal=int(mag.n_gal.sum())
claim=(f"Catalogue ellipticity distributions of resolved galaxies in Roman deep fields 1049, 1062 and 1084 "
 f"(consolidated L3-cell L4 catalogues, primary F158, AB 19-25, S/N at least 10, semimajor at least 0.20 arcsec; pooled n={ngal} in the five magnitude bins), "
 f"tabulated versus magnitude, per-field colour terciles and size bins, with a deconvolution-lite intrinsic rms per bin: "
 f"e_rms_intrinsic = sqrt(max(0, <e^2>_galaxies - <e^2>_stars)) using a magnitude-matched star locus from the same catalogues "
 f"(scalar e=1-b/a; no position angle exists in these catalogues, so no vector PSF subtraction is possible and the correction is stated to be "
 f"conservative for large galaxies). Pooled intrinsic rms by magnitude: {fmtbins(mag,'int_rms')}. By size: {fmtbins(size,'int_rms')}. "
 f"No individual galaxy intrinsic ellipticity is claimed; this is a sample-distribution measurement.")
entry=f"""---
id: {ID}
name: 'Roman deep fields: galaxy ellipticity distribution vs magnitude, colour and size, with stellar-locus quadrature correction'
short_description: 'Galaxy ellipticity distributions vs mag/colour/size in Roman deep fields, star-locus corrected per mag bin'
claim: '{claim}'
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
  - src: findings/assets/{ID}/fig_mag_size.png
    label: 'Left: pooled F158 intrinsic rms (quadrature-lite), observed galaxy rms and magnitude-matched star-locus rms vs magnitude bin. Right: intrinsic rms vs semimajor size bin.'
  - src: findings/assets/{ID}/fig_field_colour.png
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
  value: 'pooled F158 mag-bin total n={ngal}; per-field tables in attached tables'
  dim: 'consolidated 0.5 arcsec grid medians, AB 19-25, S/N at least 10, extended, semimajor at least 0.20 arcsec, r50 at least 0.15 arcsec, at least 3 rows over at least 2 visits; star locus from the same catalogues (is_extended mean at most 0.2, semimajor below 0.25 arcsec)'
- label: Intrinsic rms vs magnitude (pooled)
  value: '{fmtbins(mag,"int_rms")}'
  dim: 'sqrt(max(0,<e^2>_gal-<e^2>_star)) per mag bin, delta-method 1-sigma in tables; scalar e only, no PA available'
- label: Observed vs magnitude (pooled)
  value: '{obsbins(mag)}'
  dim: 'observed median/rms and frac e>=0.6; frac>=0.6 is a distribution statistic, not the dustlane edge-on sample'
- label: Intrinsic rms vs size (pooled)
  value: '{fmtbins(size,"int_rms")}'
  dim: 'semimajor bins 0.20-0.35/0.35-0.60/0.60-1.00/>=1.00 arcsec; stellar correction is conservative (biased low) for large galaxies, see assumptions'
- label: Per-field intrinsic rms (mag)
  value: '{pf_mag}'
  dim: 'split-half fields check; colour terciles per field: {col_txt}'
- label: Split-half (gx parity, pooled mag)
  value: '{sh_txt}'
  dim: 'even vs odd grid-column halves; full table in attached tables'
- label: Second-filter consistency
  value: '{mat_txt}'
  dim: 'matched sources passing galaxy cuts in both filters (1049 F062, 1062/1084 F106 vs F158), per primary mag bin; own-filter intrinsic rms in tables'
- label: Planted recovery
  value: 'true rms {plant.true_rms_int:.4f}, recovered {plant.recovered_rms_int:.4f}, diff {plant["diff"]:+.4f}'
  dim: 'catalogue-level quadrature arithmetic test only (seed 20261212, {int(plant.n)} synthetic), not a pixel completeness claim'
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
{pts}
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
below 0.20 arcsec. Pooled intrinsic rms by magnitude: {fmtbins(mag,"int_rms")}.
Observed by magnitude: {obsbins(mag)}. By size: {fmtbins(size,"int_rms")}.
Per field (mag): {pf_mag}. Colour terciles (per-field baselines, not pooled):
{col_txt}. Full per-bin tables (mean/median/rms/percentiles/fractions at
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
split-half of the pooled sample ({sh_txt}). Second filter: sources passing
galaxy cuts in both filters per field (1049 F062, 1062/1084 F106), with
own-filter intrinsic rms tabulated ({mat_txt}). Planted catalogue-level
recovery: true rms {plant.true_rms_int:.4f}, recovered {plant.recovered_rms_int:.4f}
(diff {plant["diff"]:+.4f}, {int(plant.n)} synthetic, seed 20261212) — this tests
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
"""
open(f"{S}/{ID}.md","w").write(entry)
sd=claim[:0]
print(f"wrote {S}/{ID}.md; short_description len check in staging; ngal={ngal}")
print("mag bins:\n",mag[["bin","n_gal","median_e","rms_e","e_rms_int","n_star_eff"]].to_string(index=False))
