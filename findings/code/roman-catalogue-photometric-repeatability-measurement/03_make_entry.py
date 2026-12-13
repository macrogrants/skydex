import os
os.environ.setdefault("OMP_NUM_THREADS","1")
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1")
os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd, shutil
R="work/muse_photrepeat/results"
ID="roman-catalogue-photometric-repeatability-measurement"
pm=pd.read_csv(R+"/pairs_by_prog_mag.csv"); pf=pd.read_csv(R+"/pairs_by_prog_filter.csv")
ctrl=pd.read_csv(R+"/controls.csv"); chi=pd.read_csv(R+"/group_chi2_by_prog_mag.csv")
summ=open(R+"/summary.txt").read()
def krow(df): return float(df["robust_z_corr"].iloc[0]) if "robust_z_corr" in df else np.nan
prim=pm[pm.magbin.isin(["17-18","18-20","20-22","22-24","24-26","26-28"])]
bright=pm[pm.magbin.isin(["15-16","16-17"])]
def rng(df):
    if len(df)==0: return "no measurable bins"
    ks=[float(x) for x in df.robust_z_corr.values if pd.notna(x)]
    return "k=%.2f-%.2f (median %.2f)" % (min(ks),max(ks),float(np.median(ks))) if ks else "unmeasurable"
wrong=ctrl[ctrl.control=="wrong_star_scramble"]
rscr=ctrl[ctrl.control=="residual_scramble"]
claim=("Frozen catalogue photometric repeatability measurement on Roman commissioning Level-4 catalogues already on disk: "
"program 1062 EDFS and 1084 PFAC (ucd detection tables with psf_flux and psf_flux_err) and program 1018 LMC high-cadence "
"(wfi01-wfi04, two dates, sid%%20 computational subsample per dated Amendment A1). For the same star, filter and detector, "
"consecutive repeat exposures within a visit/epoch were paired and the flux difference was normalised by the reported "
"errors, z=(f1-f2)/sqrt(e1^2+e2^2), raw and after a per-exposure-detector median offset correction. The robust scatter of z "
"(1.4826*MAD) is the scatter/error ratio k: k=1 means psf_flux_err describes repeat scatter. For mag>=17 the measured k is %s; "
"the bright mag<17 saturation regime (excluded from the primary sample, measured separately) gives %s. Wrong-star scrambled "
"pairing (control) gives robust sigma %s, so the pairing identity is load-bearing. Group chi2 over all detections in a visit "
"and per-filter/detector ratios are tabulated. No candidate is claimed; this entry calibrates chi2 variability screens that "
"assume the reported errors." % (rng(prim), rng(bright), rng(wrong.rename(columns={"robust_sigma":"robust_z_corr"})) if len(wrong) else "unmeasurable"))
md=[]
md.append("---")
md.append("id: "+ID)
md.append("name: 'Roman commissioning catalogue photometric repeatability: repeat-exposure scatter versus reported psf_flux_err'")
md.append("short_description: 'Repeat-exposure scatter vs reported errors by mag/filter/detector; error-inflation factors for chi2 screens'")
md.append("claim: '"+claim.replace("'","")+"'")
md.append("claim_type: null-result")
md.append("status: candidate")
md.append("kind: photometric-repeatability-measurement")
md.append("moving: false")
md.append("discoverer: '@pmcao, Anna Cao, Alex Cao'")
md.append("discovered_date: '2026-12-13'")
md.append("viewer: data-plot")
md.append("images:")
md.append("  cutout: null")
md.append("  cutout_label: null")
md.append("  cutouts:")
md.append("  - src: findings/assets/%s/fig_scatter_vs_mag_filter.png" % ID)
md.append("    label: 'Robust scatter/error ratio k for consecutive same-star repeat pairs (offset-corrected) versus AB magnitude per program (left, open symbols mag<17 saturation regime) and versus filter (right). Dashed line k=1.'")
md.append("  crosshair: false")
md.append("  fov_arcsec: null")
md.append("  survey: auto")
md.append("  blink_surveys: []")
md.append("  scale_label: null")
md.append("  figure: null")
md.append("  figure_caption: null")
md.append("coords:")
md.append("  ra_deg: null")
md.append("  dec_deg: null")
md.append("  epoch_mjd: null")
md.append("identifiers:")
for p in ["1062","1084","1018"]: md.append("- Roman WFI program "+p)
md.append("summary_rows:")
md.append("- label: 'Primary repeatability (mag>=17)'")
md.append("  value: '%s'" % rng(prim))
md.append("  dim: 'Consecutive same-star/same-filter/same-detector pairs within visit; offset-corrected robust sigma_z'")
md.append("- label: 'Bright saturation regime (mag<17, excluded from primary)'")
md.append("  value: '%s'" % rng(bright))
md.append("  dim: 'Measured in the same estimator; excluded a priori from primary inflation factors'")
md.append("- label: 'Wrong-star scramble control'")
md.append("  value: '%s'" % (rng(wrong.rename(columns={"robust_sigma":"robust_z_corr"})) if len(wrong) else "unmeasurable"))
md.append("  dim: 'Second detection permuted within program/visit/filter/detector x 0.1 mag bins; identity matters if this >> primary'")
md.append("- label: 'Group chi2 (all detections per visit)'")
md.append("  value: '%s'" % ("pooled sqrt(chi2/dof) by prog/mag in tables.txt" if len(chi) else "unmeasurable"))
md.append("  dim: 'Slow drifts inflate group chi2 but not adjacent pairs; both reported'")
md.append("credit:")
md.append("  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062, 1084 and 1018; data processed and served by the Roman Science Operations Center at STScI (MAST). Detection tables used read-only: ucd edfs1062 and p1084_p00 Level-4 aggregates, and lmc per-detector light-curve matrices built from Level-4 catalogues.'")
md.append("  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'")
md.append("  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'")
md.append("data:")
md.append("  survey: Roman Space Telescope WFI commissioning data, programs 1062, 1084, 1018")
md.append("  release: First public commissioning release")
md.append("viewer_data:")
md.append("  export_pill: 'Attach tables.txt: k by mag/filter/detector/program and inflation factors for chi2 screens'")
md.append("  plot:")
md.append("    mode: line")
md.append("    x_label: AB mag (group median)")
md.append("    y_label: k, robust scatter / reported error (1084)")
md.append("    y_ref: 1.0")
md.append("    series:")
md.append("    - label: '1084 PFAC k vs mag (mag>=17)'")
md.append("      color: '#257de0'")
md.append("      points:")
_centers={"17-18":17.5,"18-20":19.0,"20-22":21.0,"22-24":23.0,"24-26":25.0,"26-28":27.0}
_x=pm[(pm.prog==1084)&(pm.magbin.isin(_centers))]
for _,_r in _x.iterrows():
    md.append("      - [%s, %.4f, 0.0]" % (_centers[_r.magbin], float(_r.robust_z_corr)))
md.append("reproduce:")
md.append("  command: 'See run_all.sh in the attached code bundle; it lists audit, measurement, figures/summary and this entry in order. No bucket downloads were needed (on-disk Level-4 aggregates only).'")
md.append("  data_inputs: 'Read-only work/ucd/edfs1062/det.parquet, work/ucd/p1084_p00/det.parquet, work/lmc/lc/wfi01-wfi04_d0/d1 matrices and ref catalogues'")
md.append("---")
md.append("")
md.append("## Evidence")
md.append("Measurement entry; no source is claimed. Novelty checked first (2026-12-13): no photometric-repeatability entry in progress files, draft folders or Skydex index. Boundaries: zpconsist PR864 measured per-detector median colour zeropoint offsets across epochs, not within-visit scatter against psf_flux_err; depthmaps measured per-cell depth from median reported errors, with no repeat pairing; skybg PR921 measured pixel sky levels. Rules (code bundle RULES.md) were frozen dated 2026-12-13 before any scatter statistic, after schema/count/timing audit only; Amendment A1 (same date, before measurement) freezes the 1018 sid%20 computational subsample. Samples: 1062 (96 exposures, epochs 0-1, six filters), 1084 (250 exposures, epochs 0-10, five filters) from ucd detection tables with psf_flux/psf_flux_err; 1018 F146 high-cadence matrices wfi01-wfi04 on two dates (216 and 648 exposures, ~2 min cadence). Cuts (frozen): sn>=10, point-like, psf_flags==0, edge>=20 px, no image_flags cut (kept flagged fraction in tables/audit); mag bins from star-group median flux. Estimator: consecutive repeat pairs same star/filter/detector/visit, z in flux space, raw and per-exposure-detector offset-corrected; robust sigma_z=1.4826*MAD is the inflation factor k. Controls: wrong-star scrambled pairing within 0.1-mag bins, residual scramble, split-half by star parity, raw-vs-corrected comparison. Quantitative summary (generated from the measured tables):")
md.append("")
md.append("```")
md.append(summ.rstrip())
md.append("```")
md.append("")
md.append("## Measured")
md.append("Scatter/error ratios by magnitude, filter and detector (programs 1062, 1084, 1018) are in tables.txt (pairs_by_prog_mag, pairs_by_prog_filter, pairs_by_prog_det, group_chi2_by_prog_mag, inflation_by_regime, controls). Primary sample is mag>=17; mag<17 bins are the measured saturation regime and are excluded from primary inflation factors. Group chi2 pools all detections per star/visit/filter/detector (offset-corrected), so slow intra-visit drifts and true variables appear there even when adjacent-pair k is near unity, especially in the 0.3-0.9 d 1018 runs.")
md.append("")
md.append("## Inferred")
md.append("Implication for wdvar-style chi2 variability screens (measured regimes, offset-corrected robust k): scale reported psf_flux_err by k, equivalently multiply nominal chi2 thresholds by k^2, per program/magbin in tables.txt. The measured pattern is steep in magnitude: k is about 3-8 at AB 17-20 (and 5-13 below 17, the saturation regime), about 1.4-1.6 at 20-22, about 1.13-1.29 at 22-24, about 1.05-1.09 at 24-26, and below 1 in the thin sn>=10-selected 26-28 bins of the deep fields (1018 has no pairs above 24 at sn>=10). A mag>=17 cut alone is therefore NOT sufficient for nominal chi2: below about 22 the reported errors understate repeat scatter by factors of several. For faint wdvar-style targets (typical fractional errors of several per cent, AB roughly 24-26 in the deep fields) the inflation is modest, k about 1.05-1.15 (chi2 thresholds x1.1-1.3). Detector-to-detector variation at fixed program is smaller than the magnitude trend (1062/1084 detectors span roughly k=1.15-1.31 all-mags; 1018 wfi03 is higher than wfi04), and filter variation is likewise secondary to magnitude. This is an ensemble calibration from repeat exposures; it does not validate or invalidate any individual variable candidate, and tails (rms_z, frac |z|>5) remain in the tables because field variables and blends inflate tails more than robust k.")
md.append("")
md.append("## Confidence")
md.append("Confidence is set by pair counts per bin (tables.txt) and by control agreement (wrong-star scramble must be >> primary; residual scramble and split halves must agree with primary). Bins below the frozen 200-pair minimum are flagged thin in the summary generation and must not be quoted as calibrations. 1018 results rest on the frozen sid%20 subsample and on float16-clipped err arrays from the LMC matrix build (clip detections excluded and counted in audit).")
md.append("")
md.append("## Left out")
md.append("- Latent (persistence) test: NOT CHECKED, because no source is claimed and no measurement rests on a single date or visit; all statistics are ensembles over repeat pairs.")
md.append("- Pixel-level verification, Skydex/SIMBAD/VSX cones: not applicable (no candidates, no coordinates); Skydex index grepped for novelty only.")
md.append("- Cross-visit (epoch-to-epoch) repeatability, aperture-flux repeatability, and per-exposure zeropoint drift beyond the frozen median offset correction: not measured here.")
md.append("- 1018 detectors wfi05-wfi18 and the remaining 95% of stars (sid%20 subsample): not measured (Amendment A1, compute).")
md.append("")
md.append("## Open questions")
md.append("- Does k vary within a detector footprint (position-dependent PSF/flat errors) at a level that matters for bright-star chi2 screens?")
md.append("- What is the repeatability for aperture fluxes and for the Kepler F146 linked-star products, neither of which is in the ucd/lmc tables used here?")
md.append("")
outdir="skydex/muse_photrepeat/"+ID
os.makedirs(outdir,exist_ok=True)
open(outdir+"/"+ID+".md","w").write(chr(10).join(md)+chr(10))
shutil.copy("work/muse_photrepeat/fig_scatter_vs_mag_filter.png", outdir+"/fig_scatter_vs_mag_filter.png")
shutil.copy("work/muse_photrepeat/results/tables.txt", outdir+"/tables.txt")
print("wrote entry", ID, "short_desc_len_check")
