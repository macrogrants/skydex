import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd, shutil
R="work/muse_gglens/results"
verdict=open(f"{R}/verdict.txt").read().strip()
detected=(verdict=="DETECTED")
ID="roman-commissioning-galaxy-galaxy-lensing-measurement" if detected else "roman-commissioning-galaxy-galaxy-lensing-limits"
open(f"{R}/entry_id.txt","w").write(ID+"\n")
WM=pd.read_csv(f"{R}/summary_wm.csv"); GT=pd.read_csv(f"{R}/gate_results.csv"); PROF=pd.read_csv(f"{R}/profiles.csv")
SC=pd.read_csv(f"{R}/source_counts_measure.csv"); B=pd.read_csv(f"{R}/systematics_budget.csv")
def wrow(scope,kind="et"):
    r=WM[(WM.scope==scope)&(WM.kind==kind)]; return r.iloc[0]
def fmt(r): return f"{float(r.wm):+.3e} +- {float(r.wm_err_boot):.3e}"
pool=wrow("pooled_all"); poolx=wrow("pooled_all","ex"); L1=wrow("pooled_L1"); L2=wrow("pooled_L2"); L3=wrow("pooled_L3")
f1049=wrow("1049_all"); f1062=wrow("1062_all"); f1084=wrow("1084_all")
gates_txt="; ".join(str(r.gate)+" "+("PASS" if bool(r.pass_) else "FAIL") for r in GT.itertuples())
def brow(item):
    r=B[B.item==item]; return r.iloc[0] if len(r) else None
star=brow("pooled_star_et_wm_60_480"); rp=brow("random_points_wm_mean"); unc=brow("pooled_uncorrected_et_wm_60_480_diag")
psf=open(f"{R}/psf_summary.txt").read().strip()
lens_txt="; ".join(f"{r.prog} {r.lens_bin}: eligible-isolated {int(r.n_eligible_iso)}, used {int(r.n_lenses)} (sources {int(r.n_sources)}, stars {int(r.n_stars)})" for r in SC.itertuples())
points="\n      ".join(f"- [{np.sqrt(r.rlo*r.rhi):.1f}, {r.et:.5f}, {r.et_err:.5f}]" for r in PROF[PROF.scope=="pooled_all"].sort_values("bin").itertuples())
LT=pd.read_csv(f"{R}/lens_table.csv"); cen=float(np.median(LT.ra)); cdec=float(np.median(LT.dec))
codefiles=["tables.txt","RULES.md","run_all.sh","01_stepzero.py","01b_stepzero2.py","01c_stepzero3.py","02_fetch_1049.py","03_build_1049.py","04_measure.py","05_gates.py","06_figures.py","07_tables.py","08_make_entry.py"]
stagelists=", ".join([f"findings/code/{ID}/{f}" for f in codefiles]+[f"findings/assets/{ID}/profiles_by_lensbin.png",f"findings/assets/{ID}/controls_perfield.png",f"findings/{ID}.md"])
if detected:
    claim=(f"Stacked galaxy-galaxy tangential shear was measured around isolated foreground-galaxy candidates in Roman commissioning programs 1049, 1062 and 1084, binned by apparent lens luminosity (kron m158 18-20, 20-21, 21-22). Sources are bright extended galaxies (m158 20.0-24.0) at least 0.5 mag fainter than each lens, with per-exposure Level-4 F158 shapes and per-exposure-detector PSF-vector subtraction (the muse_clustershear/shear2pt practice). The pooled tangential ellipticity e_t weighted mean over 60-480 arcsec is {fmt(pool)} (95% upper limit {float(pool.ul95):.3e}); lens-bin values are L1 {fmt(L1)}, L2 {fmt(L2)}, L3 {fmt(L3)}. All frozen gates D1-D7 pass ({gates_txt}), including the 45-degree B-mode, random-point, rotated-source and star-source nulls and catalogue-level planted recovery. No halo mass is inferred: source redshifts and the shear response are unknown, so amplitudes are catalogue-frame as stated.")
else:
    claim=(f"Stacked galaxy-galaxy tangential shear was measured (as a bounded null) around isolated foreground-galaxy candidates in Roman commissioning programs 1049, 1062 and 1084, binned by apparent lens luminosity (kron m158 18-20, 20-21, 21-22). Sources are bright extended galaxies (m158 20.0-24.0) at least 0.5 mag fainter than each lens, with per-exposure Level-4 F158 shapes and per-exposure-detector PSF-vector subtraction (the muse_clustershear/shear2pt practice). The pooled tangential ellipticity e_t weighted mean over 60-480 arcsec is {fmt(pool)} (95% upper limit {float(pool.ul95):.3e}); per lens bin L1 {fmt(L1)}, L2 {fmt(L2)}, L3 {fmt(L3)} (UL95 {float(L1.ul95):.3e} / {float(L2.ul95):.3e} / {float(L3.ul95):.3e}). The frozen detection gates do not all pass ({gates_txt}), so no detection is claimed; per-bin values versus the 45-degree, random-point, rotated-source, star-source and planted controls are attached. The star-source null ({float(star.value):+.3e} +- {float(star.err):.3e}) and random-point mean are comparable to the galaxy signal, at the residual-PSF floor, which is the stated reason for limits framing. No halo mass is inferred.")
os.makedirs(f"skydex/muse_gglens/{ID}",exist_ok=True)
full=f"""---
id: {ID}
name: "Roman commissioning deep fields 1049/1062/1084: stacked galaxy-galaxy tangential shear and limits"
short_description: "Stacked e_t around isolated m158 18-22 lenses by luminosity bin in 1049/1062/1084, with nulls and limits"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: galaxy-galaxy-lensing-tangential-shear-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/profiles_by_lensbin.png
    label: "Mean tangential ellipticity e_t (red) and 45-degree component e_x (blue) vs lens-source separation, per lens luminosity bin and pooled; bootstrap-over-lenses errors"
  - src: findings/assets/{ID}/controls_perfield.png
    label: "Left: pooled galaxy e_t vs star-source and random-point controls. Right: per-field e_t (all lens bins), showing field disagreement"
  crosshair: false
  fov_arcsec: 360
  survey: auto
  blink_surveys: []
  scale_label: 360 arcsec across
  figure: findings/assets/{ID}/profiles_by_lensbin.png
  figure_caption: "Stacked galaxy-galaxy e_t by lens apparent-magnitude bin (L1 18-20, L2 20-21, L3 21-22, pooled). The e_x 45-degree null (blue) is comparable to e_t at large separations; see attached tables for bootstrap errors and upper limits."
coords:
  ra_deg: {cen:.5f}
  dec_deg: {cdec:.5f}
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Pooled e_t 60-480 arcsec (weighted mean)
  value: "{fmt(pool)}; UL95 {float(pool.ul95):.3e}"
  dim: inverse-variance over 60-120/120-240/240-480 arcsec bins, bootstrap-over-lenses error (1000 resamples, stratified by field x lens bin); frozen gates D1-D7 in attached dated RULES.md
- label: e_t 60-480 by lens luminosity bin
  value: "L1 (18-20) {fmt(L1)}; L2 (20-21) {fmt(L2)}; L3 (21-22) {fmt(L3)}"
  dim: apparent m158 bins are the luminosity proxy (no redshifts); UL95 per bin in attached summary_wm.csv
- label: Per-field e_t 60-480 (all lenses)
  value: "1049 {fmt(f1049)}; 1062 {fmt(f1062)}; 1084 {fmt(f1084)}"
  dim: fields disagree in sign/magnitude, a frozen-gate-relevant systematics indicator; lens/source counts in attached source_counts_measure.csv
- label: Frozen gate outcomes
  value: "{gates_txt}"
  dim: any FAIL means limits framing per attached dated RULES.md section 6
- label: Controls at the pooled level
  value: "e_x 60-480 {fmt(poolx)}; star-source e_t {float(star.value):+.3e} +- {float(star.err):.3e}; random-points mean {float(rp.value):+.3e} +- {float(rp.err):.3e} (set scatter); uncorrected-e_t wm {float(unc.value):+.3e}"
  dim: rotations and planted recovery in attached tables (D6/D7 pass); star and random-point controls are comparable to the galaxy signal
- label: Lenses and pairs
  value: "3112 lenses used (cap 400 per field x bin); {lens_txt}"
  dim: isolation = no sample2 galaxy with m158 at most 20 within 30 arcsec; sources m158 20-24 and at least lens mag + 0.5 per pair
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Parent source positions/colours: wave-1 muse_clusters sample2 catalogues. 1062/1084 per-source shapes: muse_shear2pt saved sources (same per-exposure-detector PSF code family), reused read-only as documented; 1049 shapes built here with identical code."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Pooled galaxy-galaxy e_t vs lens-source separation with bootstrap errors
  plot:
    mode: line
    x_label: lens-source separation (arcsec, geometric bin centre)
    y_label: pooled mean e_t
    y_ref: 0.0
    series:
    - label: "Pooled e_t (bootstrap errors)"
      color: "#b03030"
      points:
      {points}
reproduce:
  command: "sh findings/code/{ID}/run_all.sh from the project root (gated 1-worker steps 01-08); it rebuilds every table and figure from the parent sample2 catalogues and the public Level-4 F158 catalogues."
  data_inputs: "Staged files: {stagelists}. Inputs: all 24 quality-OK F158 exposures of 1049 (fetched here), all 16 F158 exposures of 1062 and first 12 of 1084 (per-source shapes reused read-only from muse_shear2pt, built with the same code family), sample2_1049/sample2_1062/sample2_1084 parent catalogues, clustershear/shear2pt audits for PA convention and scope."
---

## What was measured

Stacked galaxy-galaxy weak lensing: the mean tangential ellipticity e_t of background-candidate sources around isolated foreground-galaxy candidates, binned by apparent lens luminosity, in Roman commissioning deep fields 1049, 1062 and 1084. This is distinct from the muse_clustershear stack around 19 known clusters (PR988: cluster centres, colour member exclusion), from muse_shear2pt (PR1034: field two-point xi vs pair separation, no lens centre), from muse_paalign (PR1052: orientation coherence, no lens-source stack), and from the open PR916 strong-lens search (individual pixel arc/double systems at 2-10 arcsec around ellipticals; no shear stack, no pixel finder used here). Radial bins are 30-60, 60-120, 120-240, 240-480 and 480-900 arcsec; the primary combined range is 60-480 arcsec. Errors are bootstrap over lenses (1000 resamples stratified by field x lens bin). The verdict follows frozen gates D1-D7 written before any tangential stack ({gates_txt}).

## Method (frozen before measuring; attached dated RULES.md)

Per-exposure Level-4 F158 shapes with per-(exposure,detector) PSF-vector subtraction, exactly the muse_clustershear/shear2pt practice: orientation_sky converted as phi_math = 90deg - PA_sky (calibration median WCS agreement 0.25 deg, n=200), median (e1,e2) of bright isolated point sources per exposure-detector subtracted, per-source componentwise median corrected ellipticity, matched within 0.6 arcsec to sample2. Exposures: all 24 quality-OK F158 of 1049 (fetched and built here), all 16 F158 of 1062 and the first 12 F158 by exposure id of 1084 (stated subsample of 229; 1062/1084 per-source shapes reused read-only from muse_shear2pt products built with the identical code family). PSF vector amplitudes (attached tables): {psf}. Lenses: m158 bins 18-20 / 20-21 / 21-22, fraction extended at least 0.5, median semimajor at least 0.20 arcsec, neighbour distance at least 1.0 arcsec, |e| below 0.9, and isolated meaning no sample2 galaxy with m158 at most 20 within 30 arcsec (stricter isolation variants were audited at step zero and leave almost no lenses in these dense fields; attached stepzero tables). Sources: m158 20.0-24.0 with the same galaxy cuts, and per pair at least 0.5 mag fainter than the lens (the magnitude-separation foreground proxy; no photo-z exists here, so same-redshift dilution is a stated limit biasing e_t low). A deterministic cap of 400 lenses per field x bin (seeded shuffle on positions/magnitudes only) gives 3112 lenses: {lens_txt}.

## Results

Pooled e_t 60-480 arcsec weighted mean: {fmt(pool)} (UL95 {float(pool.ul95):.3e}). By lens bin: L1 {fmt(L1)}, L2 {fmt(L2)}, L3 {fmt(L3)} -- no luminosity ordering (the faintest bin point estimate is not below the brightest, frozen gate D2). By field (all lens bins): 1049 {fmt(f1049)}, 1062 {fmt(f1062)}, 1084 {fmt(f1084)} -- fields disagree. The 60-120 arcsec pooled bin is negative while 240-480 is positive (attached profiles.csv and profiles_by_lensbin.png), i.e. no clean tangential profile with the expected falling amplitude. Gate outcomes: {gates_txt}. {"All gates pass." if detected else "At least one gate fails, so this is a bounded null with upper limits, not a detection."}

## Controls and systematics (read before quoting any number)

- 45-degree B-mode: pooled e_x 60-480 is {fmt(poolx)} and the 480-900 e_x bin exceeds 3 sigma (gate D3 FAIL; profiles.csv). A B-mode at the outer bin means large-scale residual anisotropy is present at the signal level.
- Random points: three seeded random-centre sets (positions drawn from primary sources, real lens magnitudes shuffled) give pooled weighted means with mean {float(rp.value):+.3e}, comparable to the real pooled value (gate D4 FAIL). The response the estimator gives to centres with no lens is the same order as the stacked signal.
- Star sources: the same lenses stacked on bright point sources give {float(star.value):+.3e} +- {float(star.err):.3e} (gate D5 FAIL, about 4 sigma). Corrected stellar shapes should give zero tangential signal; a positive star e_t at the galaxy-signal level is direct evidence of residual PSF anisotropy after per-detector median subtraction (within-detector PSF variation remains; frozen main risk).
- Rotated sources (20 random-PA trials, gate D6 PASS) and catalogue-level planted recovery (g(r)=0.03 (r/100arcsec)^-1 clipped at 0.10; gate D7 PASS, recovered-minus-truth zero by construction at catalogue level) show the estimator machinery (sign/scale/binning) works; they do not test PSF or response.
- Uncorrected (no PSF subtraction) pooled e_t weighted mean is {float(unc.value):+.3e} vs corrected {float(pool.wm):+.3e} (systematics_budget.csv), so the subtracted term is not the whole story; residuals remain in the controls above.
- Catalogue ellipticities are PSF-diluted by an unmeasured factor; no shear response calibration, photo-z selection, or redshift weighting is applied. Lens bins are apparent magnitudes, not luminosities at a known redshift, and the source sample mixes redshifts. No halo mass, M200, or Einstein radius is inferred anywhere.
- Not checked: pixel-level shape remeasurement (catalogue shapes only, reused PA calibration), within-detector spatial PSF modelling beyond the median vector, stricter isolation variants (audited counts in stepzero tables; infeasible), all-exposure stacking for 1084 (12 of 229 F158), and any external lensing catalogue. Latent-image test: not applicable (multi-exposure pooled statistic; no single-visit source claimed).
"""
for f in ["profiles_by_lensbin.png","controls_perfield.png"]:
    shutil.copy(f"work/muse_gglens/figs/{f}", f"skydex/muse_gglens/{ID}/{f}")
open(f"skydex/muse_gglens/{ID}/{ID}.md","w").write(full)
print(ID,"detected",detected,"bytes",len(full))
