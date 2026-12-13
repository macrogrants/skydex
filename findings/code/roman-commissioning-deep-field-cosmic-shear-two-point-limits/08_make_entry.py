import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
R="work/muse_shear2pt/results"
verdict=open(f"{R}/verdict.txt").read().strip()
detected=(verdict=="DETECTED")
ID="roman-commissioning-deep-field-cosmic-shear-two-point-measurement" if detected else "roman-commissioning-deep-field-cosmic-shear-two-point-limits"
open(f"{R}/entry_id.txt","w").write(ID+"\n")
XI=pd.read_csv(f"{R}/xi_profiles.csv"); SM=pd.read_csv(f"{R}/summary_stats.csv"); GT=pd.read_csv(f"{R}/gate_results.csv")
B=pd.read_csv(f"{R}/systematics_budget.csv"); PL=pd.read_csv(f"{R}/planted_profiles.csv"); SC=pd.read_csv(f"{R}/source_counts_measure.csv")
def srow(scope,kind,stat):
    r=SM[(SM.scope.astype(str)==str(scope))&(SM.kind==kind)&(SM.stat==stat)]
    return r.iloc[0] if len(r) else None
def fmt(r):
    return f"{float(r.wmean_diag):+.3e} +- {float(r.wmean_diag_err):.3e}"
pool=srow("pooled","primary","plus"); poolm=srow("pooled","primary","minus")
ul95=float(pool.wmean_diag+1.96*pool.wmean_diag_err)
p1062=srow("1062","primary","plus"); p1084=srow("1084","primary","plus")
def brow(item):
    r=B[B.item==item]; return r.iloc[0] if len(r) else None
ss=brow("star_star_xi_plus_combined"); sg=brow("star_galaxy_xi_plus_combined")
gates_txt="; ".join(str(r.gate)+" "+("PASS" if bool(r.pass_) else "FAIL") for r in GT.itertuples())
plp=PL[PL.scope=="pooled"].sort_values("bin")
plant_max=float(np.max(np.abs((plp.diff_plus-plp.planted_truth_plus).values/np.abs(plp.jk_plus.values)))) if len(plp) else np.nan
nsub="; ".join(f"{r.prog} eligible {int(r.n_eligible)}, subsample {int(r.n_sub)}, stars {int(r.n_star_sub)}" for r in SC.itertuples())
points="\n      ".join(f"- [{np.sqrt(r.rlo*r.rhi):.1f}, {r.xi_plus:.3e}, {r.xi_plus_jk:.3e}]" for r in XI[XI.prog=="pooled"].sort_values("rlo").itertuples())
# centre coords: median of primary eligible in 1062 (entry coords convention: a field centre)
cen=np.nan; cdec=np.nan
try:
    M=pd.read_parquet(f"{R}/sources_1062.parquet")
    m=(M.m158.values>=20)&(M.m158.values<=24)&(M.frac_ext.values>=0.5)
    cen=float(np.median(M.ra.values[m])); cdec=float(np.median(M.dec.values[m]))
except Exception: pass
if detected:
    claim=(f"Field cosmic-shear two-point correlations xi_plus and xi_minus were measured from bright extended galaxies (kron m158 20.0-24.0) in Roman commissioning programs 1062 and 1084, using per-exposure Level-4 catalogue ellipticities in F158 with per-exposure-detector PSF-vector subtraction. The pooled (pair-weighted, both fields) inverse-variance weighted mean xi_plus over 60-480 arcsec is {fmt(pool)}, and xi_minus is {fmt(poolm)}. All frozen a-priori gates G1-G6 pass ({gates_txt}), including parity cross components, star-star and star-galaxy PSF-leakage nulls, random rotations, per-field sign, jackknife robustness and planted-signal recovery. The 95% upper-limit scale from the same statistic is {ul95:.3e}. No cosmological parameters are fitted and no shear calibration/response correction is applied, so amplitudes are catalogue-frame as stated in the entry.")
else:
    claim=(f"Field cosmic-shear two-point correlations xi_plus and xi_minus were measured (as a bounded null) from bright extended galaxies (kron m158 20.0-24.0) in Roman commissioning programs 1062 and 1084, using per-exposure Level-4 catalogue ellipticities in F158 with per-exposure-detector PSF-vector subtraction. The pooled (pair-weighted, both fields) inverse-variance weighted mean xi_plus over 60-480 arcsec is {fmt(pool)}, xi_minus is {fmt(poolm)}, and the 95% upper limit on the xi_plus weighted mean is {ul95:.3e} (estimate + 1.96 sigma, diagonal jackknife). The frozen a-priori detection gates do not all pass ({gates_txt}), so no detection is claimed; per-bin values, the systematics budget (star-star, star-galaxy, uncorrected-minus-corrected, parity and rotation nulls) and the PSF-residual floor are attached. Expected cosmic signal (order 1e-4 to 1e-3 at small separations) is comparable to or below the measured PSF-residual systematics, which is the stated reason this is a limits entry.")
os.makedirs(f"skydex/muse_shear2pt/{ID}",exist_ok=True)
md=f"""---
id: {ID}
name: "Roman deep fields 1062/1084: field cosmic-shear two-point xi measurements and limits"
short_description: "Field xi_plus/xi_minus from bright L4 galaxy shapes in 1062/1084, jackknife errors and PSF systematics budget"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: field-cosmic-shear-two-point-measurement
---
"""
# replace placeholder block below with full entry built by the template in this script
full=f'''---
id: {ID}
name: "Roman deep fields 1062/1084: field cosmic-shear two-point xi measurement"
short_description: "Field xi_plus/xi_minus for bright extended galaxies in 1062 and 1084, with jackknife errors, nulls and limits"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: field-cosmic-shear-two-point-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/xi_profiles.png
    label: "xi_plus (left) and xi_minus (right) vs pair separation for 1062, 1084 and pooled pairs, jackknife error bars"
  - src: findings/assets/{ID}/systematics_planted.png
    label: "Left: parity cross components, star-star xi, star-galaxy xi and uncorrected galaxy xi_plus systematics by field. Right: catalogue-level planted recovery (pooled)"
  crosshair: false
  fov_arcsec: 360
  survey: auto
  blink_surveys: []
  scale_label: 360 arcsec across
  figure: null
  figure_caption: null
coords:
  ra_deg: {cen:.5f}
  dec_deg: {cdec:.5f}
  epoch_mjd: null
identifiers:
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Pooled xi_plus 60-480 arcsec (weighted mean)
  value: "{fmt(pool)}; UL95 {ul95:.3e}"
  dim: pair-weighted pooled fields; inverse-variance over the 60-120, 120-240 and 240-480 arcsec bins using diagonal jackknife errors; frozen detection gates in RULES section 5
- label: Pooled xi_minus 60-480 arcsec
  value: "{fmt(poolm)}"
  dim: same pairs/bins/weights prescription as xi_plus
- label: Per-field xi_plus 60-480
  value: "1062: {fmt(p1062)}; 1084: {fmt(p1084)}"
  dim: jackknife over subfield cells within each field; {nsub}
- label: Frozen gate outcomes
  value: "{gates_txt}"
  dim: G1 pooled significance and bin signs, G2 per-field, G3 parity B-mode nulls, G4 PSF-leakage nulls, G5 rotations, G6 jackknife robustness and planted recovery; any FAIL means limits framing
- label: Planted recovery
  value: "pooled max |planted-minus-original minus truth| / jackknife sigma = {plant_max:.3f} over 4 bins"
  dim: catalogue-level E-mode plant, rms gamma 0.03, wavelength 600 arcsec; tests estimator sign/scale/binning only, not the PSF
- label: PSF systematics (own measurements)
  value: "star-star xi_plus combined {float(ss.value):+.3e} +- {float(ss.err):.3e}; star-galaxy {float(sg.value):+.3e} +- {float(sg.err):.3e}"
  dim: corrected point-source shapes; uncorrected-minus-corrected bin differences and PSF-vector amplitudes are in the attached systematics budget
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Parent source positions/colours: wave-1 muse_clusters sample2 catalogues. Shape audit and PA calibration: muse_clustershear (PR988 lineage), reused read-only as documented."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Pooled field xi_plus vs pair separation with jackknife errors
  plot:
    mode: line
    x_label: pair separation theta (arcsec, geometric bin centre)
    y_label: pooled xi_plus
    y_ref: 0.0
    series:
    - label: "Pooled xi_plus (jackknife errors)"
      color: "#b03030"
      points:
      {points}
reproduce:
  command: "See attached code bundle and run_all.sh; it rebuilds every table from the parent sample2 catalogues and the public Level-4 F158 catalogues."
  data_inputs: "All 16 quality-OK F158 exposures of program 1062 and the first 12 quality-OK F158 exposures (by exposure id) of program 1084 in the local exposure indexes; public per-exposure L4 F158 catalogues; sample2_1062/sample2_1084 parent catalogues; clustershear audit_stats/pa_test/psf_vectors reused read-only for the step-zero scope decision."
---

## What was measured

Field (not cluster-centred) two-point shear correlations xi_plus(theta) and xi_minus(theta) for bright extended galaxies in Roman commissioning programs 1062 and 1084. This is distinct from the muse_clustershear tangential stack around 19 known clusters (PR988 lineage): no cluster centre, member colour cut, or cluster-centric radius enters this estimator. Pair separations are binned at 30-60, 60-120, 120-240 and 240-480 arcsec. Covariance is by delete-one jackknife over subfield cells (4x4 grid per field, with the frozen 3x3 fallback rule), not by pair bootstrap. The entry is a measurement/limits entry: the verdict (detection vs bounded null) follows the frozen gates G1-G6 in the attached dated RULES.md, written before any pair statistic was computed ({gates_txt}).

## Step-zero audit that scoped the measurement (done first, reused read-only)

Catalogue shapes exist only in per-exposure Level-4 catalogues as cached here: the parent sample2 catalogues carry no shape columns and the cached Level-3 cats carry ellipticity without orientation, so no rotated ellipticity component can be formed from them. The muse_clustershear audit (same L4 product, same columns) gives, for its 1062 audit exposure r0106202002001005001_0002 and 1084 audit exposure r0108410002001001004_0002 (attached audit_reuse.csv): extended sources at kron mag 20-23.5 have sigma_e 0.25-0.26 and median semimajor 0.54 (20-22) / 0.37 arcsec (22-23.5), while at mag 25-26.5 extended rows shrink to semimajor 0.14 arcsec, the PSF size, with unreliable extended classification. Bright point sources have sigma_e 0.04-0.05. Orientation_sky is the astronomical PA from North through East (median agreement with the Level-2 GWCS 0.25 deg over the 200 saved calibration sources in pa_test.csv; the clustershear text saying 540 sources is corrected in attached RULES amendment A1). Per-exposure-detector median PSF vector amplitudes in that audit have median 0.018 over the 378 1062/1084 exp-detectors. Frozen scope therefore: bright extended galaxies only, kron m158 20.0-24.0, with per-(exposure,detector) PSF-vector subtraction, exactly as in the attached dated rules. Faint-galaxy shear is not measured.

## Method (frozen before measuring)

Exposures: all 16 quality-OK F158 exposures of 1062, and the first 12 quality-OK F158 exposures by exposure id of 1084 (a stated subsample of its 229; all-data stacking is out of scope). Per-exposure-detector L4 F158 catalogues were fetched from the public bucket (slim rows only kept; no image frames were downloaded). Detections were matched within 0.6 arcsec to sample2 parents and the per-(exposure,detector) median ellipticity vector of bright isolated point sources (psf mag 17.5-21.5, S/N greater than 30, neighbour distance greater than 1 arcsec) was subtracted; per-source corrected ellipticities are componentwise medians over detections. Primary sources: m158 20.0-24.0, fraction extended at least 0.5, median semimajor at least 0.20 arcsec, median neighbour distance at least 1.0 arcsec, |e| below 0.9, no colour cut (a field statistic; bright foreground dilution is a stated limit). For pair tractability a seeded random subsample of at most 10000 sources per field (RNG chosen before any pair was formed, positions only) is used for pairs; full eligible counts are in the attached tables ({nsub}). Estimators per bin: xi_plus = mean(et_i et_j + ex_i ex_j) and xi_minus = mean(et_i et_j - ex_i ex_j) in the (East,North) frame with phi_math = 90deg - PA_sky. Parity cross components Im parts, star-star xi_plus, star-galaxy xi_plus, uncorrected-shape xi, 50 random-PA-rotation trials on identical pairs, an n_det>=2 sensitivity, a labelled m20-25 diagnostic, and a catalogue-level planted E-mode recovery (rms gamma 0.03, 600 arcsec wavelength) are all attached. A global 45-degree rotation is not used as a B-mode null because it leaves xi_plus unchanged by construction; the attached RULES state this explicitly.

## Results

Pooled xi_plus weighted mean (60-480 arcsec): {fmt(pool)}; pooled xi_minus: {fmt(poolm)}; 95% upper limit on the xi_plus weighted mean: {ul95:.3e}. Per-field xi_plus and every bin (4 bins, both fields and pooled, xi_plus/xi_minus and both parity components, with jackknife errors and pair counts) are in the attached xi_profiles.csv and plotted in xi_profiles.png. Gate outcomes: {gates_txt}. The verdict in this entry follows those frozen gates: {'all gates pass, so a detection in the catalogue-frame estimator is claimed subject to the calibration limits below' if detected else 'at least one gate fails, so this is reported as a bounded null with upper limits and a systematics budget, not a detection'}.

## Controls and systematics (read before quoting any number)

- Main risk, frozen in advance: the PSF subtraction removes only the per-detector median PSF anisotropy (amplitude about 0.018 before subtraction in the reused audit). PSF ellipticity varies within a detector, so residuals of order 0.005-0.02 correlated between nearby pairs can produce a spurious xi of order 1e-4, comparable to or larger than the expected cosmic signal for this bright, lower-redshift-biased sample. Star-star xi_plus and star-galaxy xi_plus (attached) measure exactly this leakage on corrected shapes; the uncorrected-minus-corrected difference (systematics_budget.csv) shows the size of the subtracted term per bin.
- Parity/B-mode nulls: Im(xi_plus) and Im(xi_minus) cross components (attached xi_profiles.png systematics panel and tables) should vanish for a parity-conserving isotropic field. A formal E/B power decomposition by Hankel transform was not attempted and is stated as not checked; the operational nulls above plus the stellar cross-correlations are the B-mode/systematics tests used, per the frozen rules.
- Random rotations: 50 trials with per-galaxy random PA rotations on identical pairs (random_rotations.csv) centre the estimator at zero as required; their scatter is a shape-noise diagnostic, not the headline error (jackknife errors are).
- Planted recovery: maximum pooled |recovered-minus-truth| is {plant_max:.3f} jackknife sigma over the four bins (planted_profiles.csv); this validates sign, scale and binning of xi_plus/xi_minus only. It does not validate PSF deconvolution, shear response, or blending, none of which is modelled.
- Catalogue ellipticities are PSF-diluted by an unmeasured, size-dependent factor borrowed as-is from Level-4; no response correction is applied or claimed. Amplitudes are therefore catalogue-frame lower-bound-style estimates, not calibrated cosmic shear. No photo-z selection exists here: foreground bright galaxies dilute any signal toward zero.
- Subsample cost: pairs use at most 10000 seeded sources per field; sensitivity is set by shape noise on that subsample plus the PSF floor above, both quantified in systematics_budget.csv. The m24-25 rows are a labelled diagnostic only (audit: semimajor approaching the PSF at 23.5-25) and are never the headline.
- Latent-image test: not applicable (field statistic pooled over many exposures; no single-date source is claimed). Pixel-level shape remeasurement was not done; the reused Level-4 PA calibration (200 sources, median 0.25 deg) is the orientation check.
- Not checked: pixel shapes, within-detector PSF spatial modelling beyond the median vector, formal E/B decomposition, all-exposure stacking for 1084 (12 of 229 F158 exposures), redshift-weighted theory comparison, and any external shear catalogue.
'''
import shutil
for _f in ["xi_profiles.png","systematics_planted.png"]:
    shutil.copy(f"work/muse_shear2pt/figs/{_f}", f"skydex/muse_shear2pt/{ID}/{_f}")
open(f"skydex/muse_shear2pt/{ID}/{ID}.md","w").write(full)
print(ID, "detected", detected, "cen", cen, cdec, "bytes", len(full))
