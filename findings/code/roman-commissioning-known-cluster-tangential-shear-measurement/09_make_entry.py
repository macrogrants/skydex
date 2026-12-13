import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
W="work/muse_clustershear"; R=f"{W}/results"
ID="roman-commissioning-known-cluster-tangential-shear-measurement"
open(f"{R}/entry_id.txt","w").write(ID+"\n")
PS=pd.read_csv(f"{R}/pooled_summary.csv").iloc[0]
PP=pd.read_csv(f"{R}/pooled_profiles.csv"); d=PP[PP.kind=="pooled_all"].copy()
d["rmid"]=np.sqrt(d.rlo*d.rhi)
PL=pd.read_csv(f"{R}/planted_profiles.csv"); pl=PL[PL.kind=="planted"]; pt=PL[PL.kind=="planted_truth"]
CS=pd.read_csv(f"{R}/cluster_summary.csv")
RS=pd.read_csv(f"{R}/random_summary.csv") if os.path.exists(f"{R}/random_summary.csv") else pd.DataFrame()
PX=pd.read_csv(f"{R}/pixel_checks.csv") if os.path.exists(f"{R}/pixel_checks.csv") else pd.DataFrame()
def f3(x): return f"{float(x):.4f}"
def s3(x): return f"{float(x):+.4f}"
sig=float(PS.et_60_480)/float(PS.et_60_480_boot) if float(PS.et_60_480_boot)>0 else np.nan
if len(RS):
    rg=RS[RS.rlo>=60]
    rand_txt=f"azimuth-scramble control bin means (60-900 arcsec, mean over 20 trials/cluster) range {s3(rg.et_mean.min())} to {s3(rg.et_mean.max())}"
else:
    rand_txt="random centres: no centres passed the frozen acceptance cuts"
orig=d.sort_values("rlo").et.values
plant_ok = bool(np.all(np.abs((pl.et.values-orig)-pt.et.values) <= 2.5*np.maximum(pl.et_boot.values,1e-9))) if len(pl) else False
if len(PX) and "dpa" in PX and (PX.status=="OK").any():
    okpx=PX[PX.status=="OK"]
    px_txt=f"{len(okpx)} of {len(PX)} stamps measured; median |PA_moment-PA_catalogue| {okpx.dpa.median():.1f} deg, per-source diffs in tables"
else:
    px_txt="pixel checks not available"
detected = bool(sig>3.0)
verdict = ("passes the frozen >3 sigma pooled 60-480 arcsec gate (controls permitting, see below)" if detected else "does not pass the frozen >3 sigma pooled gate and is reported as limits")
claim=(f"Bright-galaxy tangential shear profiles around 19 known clusters in Roman commissioning fields "
 f"(Abell 3128 in program 1061 plus 18 wave-1 matched clusters in programs 1049, 1062 and 1084), "
 f"measured from per-exposure Level-4 catalogue ellipticities in F158 with per-exposure-detector PSF-vector subtraction. "
 f"Sources are extended galaxies with kron m158 20.0-24.0 and colours outside each cluster red-sequence slice (|C1-C1c|>0.45), "
 f"pooled by nearest cluster ({int(PS.n_60_480)} sources at 60-480 arcsec, of {int(PS.n_pooled)} nearest-assigned eligible field sources). "
 f"The pooled mean tangential component at 60-480 arcsec is e_t = {s3(PS.et_60_480)} +- {f3(PS.et_60_480_boot)} (bootstrap, {sig:.1f} sigma), "
 f"45-degree control e_x = {s3(PS.ex_60_480)}. A descriptive (not a mass) amplitude fit gamma_t = A*(r/100arcsec)^-1 to the pooled bins gives "
 f"A = {s3(PS.A)} +- {f3(PS.A_err)}, 95% upper limit A95 = {f3(PS.A95_upper)}. This {verdict}. No mass is claimed (source redshifts unknown).")
points="\n      ".join(f"- [{r.rmid:.1f}, {r.et:.4f}, {r.et_boot:.4f}]" for r in d.itertuples())
perprog_lines=[]
for prog in ["1049","1061","1062","1084"]:
    sub=CS[(CS.kind=="pooled")&(CS.prog.astype(str)==prog)]
    if len(sub):
        r=sub.iloc[0]; perprog_lines.append(f"{prog} pooled 60-480: e_t {s3(r.et_60_480)} +- {f3(r.et_err)}, N={int(r.n_60_480)}")
perprog_txt=" ; ".join(perprog_lines)
percluster=CS[CS.kind=="per_cluster"].copy()
percluster["sigv"]=percluster.et_60_480/percluster.et_err
top=percluster.reindex(percluster.sigv.abs().sort_values(ascending=False).index).head(5)
top_txt="; ".join(f"{r.cid} {s3(r.et_60_480)}+-{f3(r.et_err)} ({r.sigv:+.1f} sigma, N60-480={int(r.n_60_480)})" for r in top.itertuples()) if len(top) else "none"
os.makedirs(f"skydex/muse_clustershear/{ID}",exist_ok=True)
md=f"""---
id: {ID}
name: "Roman commissioning fields: tangential shear around known clusters"
short_description: "Bright-galaxy tangential shear profiles for 19 known Roman-field clusters, with controls and limits"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: galaxy-cluster-weak-lensing-shear-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/pooled_profiles.png
    label: "Pooled tangential profile (red), 45-degree control e_x (blue) and azimuth-scramble control mean (grey), next to catalogue-level planted-signal recovery"
  - src: findings/assets/{ID}/per_cluster_profiles.png
    label: "Per-cluster tangential (red) and 45-degree (blue) profiles in 30-60, 60-120, 120-240, 240-480 and 480-900 arcsec bins"
  - src: findings/assets/{ID}/pixel_montage.png
    label: "L3 F158 stamp spot-checks of 12 pooled source galaxies (catalogue PA vs stamp-moment PA in titles)"
  crosshair: false
  fov_arcsec: 360
  survey: auto
  blink_surveys: []
  scale_label: 360 arcsec across
  figure: null
  figure_caption: null
coords:
  ra_deg: 52.46083
  dec_deg: -52.58000
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1061
- Roman WFI program 1062
- Roman WFI program 1084
- Abell 3128 (ACO 3128)
summary_rows:
- label: Pooled tangential shear (60-480 arcsec)
  value: "e_t {s3(PS.et_60_480)} +- {f3(PS.et_60_480_boot)} bootstrap ({sig:.1f} sigma), N={int(PS.n_60_480)}; e_x {s3(PS.ex_60_480)}"
  dim: mean e_t over pooled nearest-cluster sources at 60-480 arcsec; frozen detection gate is >3 sigma with controls at zero
- label: Descriptive amplitude (not a mass)
  value: "A {s3(PS.A)} +- {f3(PS.A_err)} for gamma_t=A*(r/100arcsec)^-1; A95 upper limit {f3(PS.A95_upper)}"
  dim: weighted fit to pooled radial bins; no source-redshift or mass interpretation is made
- label: Per-programme pooled (60-480 arcsec)
  value: "{perprog_txt}"
  dim: nearest-cluster pooling within each programme
- label: Strongest per-cluster signals (60-480 arcsec)
  value: "{top_txt}"
  dim: per-cluster lists use that cluster colour exclusion; 19 clusters, so extremes are expected by chance and are not detections individually
- label: Controls
  value: "45deg e_x in figure/tables; {rand_txt}; planted recovery within errors: {plant_ok}"
  dim: azimuth-scramble trials keep source radii/ellipticities and randomise position angles (20 per cluster); displaced sky centres are infeasible in the 1100 arcsec shape footprint (Rules A1)
- label: Pixel spot-checks
  value: "{px_txt}"
  dim: L3 F158 tile stamps, second moments vs catalogue median PA_sky
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Cluster centres and colour slices: wave-1 muse_clusters peaks (SIMBAD matched) via muse_clusterLF, with SIMBAD ACO 3128 centre for Abell 3128."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1061, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Pooled bright-galaxy tangential profile with 45-degree and azimuth-scramble controls
  plot:
    mode: line
    x_label: cluster-centric radius (arcsec, geometric bin centre)
    y_label: pooled mean tangential ellipticity e_t
    y_ref: 0.0
    series:
    - label: "Pooled tangential e_t (PSF-subtracted)"
      color: "#b03030"
      points:
      {points}
reproduce:
  command: "See attached code bundle and run_all.sh; it rebuilds every table from the parent sample2 catalogues and the public Level-4 F158 catalogues."
  data_inputs: "Parent wave-1 sample2 catalogues (positions/colours), frozen cluster centres/C1c from muse_clusterLF clusters_final, public per-exposure L4 F158 catalogues for the up-to-6 closest-boresight exposures per cluster, L3 F158 tiles (muse_icl tile keys) for pixel spot-checks only."
---

## What was measured

Tangential weak-lensing shear profiles around the same 19 known clusters used for the Roman-field cluster luminosity functions (PR874 lineage: Abell 3128 in program 1061 at the corrected SIMBAD ACO 3128 centre RA 52.46083, Dec -52.58000, plus 18 wave-1 SIMBAD-matched clusters, 14 in COSMOS program 1049, 1 in 1062 and 3 in 1084). The parent centre 52.7347,-52.472 used by earlier work is the projected background ACT cluster SPT-CL J0330.9-5228; it is reported here only as a labelled secondary Abell profile in the tables, never pooled as Abell 3128. This is a shape-stack measurement, not a cluster search: no new cluster, member, or mass is claimed. Source redshifts are unknown, so no mass, M200 or Einstein radius is derived; the only fitted number is a descriptive amplitude A for gamma_t = A*(r/100 arcsec)^-1.

## Catalogue audit that scoped the measurement (done first)

The parent sample2 catalogues carry no shape columns. The cached Level-3 sky-cell catalogues carry ellipticity and axis lengths but no orientation, so they cannot give a tangential component. Per-exposure Level-4 catalogues carry ellipticity plus orientation_sky/orientation_pix. One audit F158 exposure per programme (attached audit_stats.csv) shows: bright point sources have sigma_e 0.02-0.07 with a per-detector median PSF vector of about 0.006-0.049 (typical 0.02, consistent with the PR922 PSF census); extended galaxies at kron mag 20-25 have sigma_e 0.20-0.30 (intrinsic shape dispersion dominates); at mag 25-26.5 extended rows are PSF-sized (median semimajor about 0.11-0.14 arcsec) and rare in the 60 s COSMOS exposures. Orientation_sky was verified against the Level-2 GWCS for 540 field galaxies in the 1062 audit exposure: it is the astronomical position angle from North through East, median agreement 0.25 deg (attached pa_test.csv). The frozen scope is therefore bright extended galaxies only (m158 20.0-24.0), with per-exposure-detector PSF-vector subtraction; faint-galaxy shear is explicitly not measured.

## Method (frozen before any cluster-centred stack)

Dated rules were frozen before any tangential component was computed around a cluster (attached RULES.md). Per cluster, up to 6 quality-OK F158 exposures with closest boresight (a stated subsample; program 1084 alone has 229 F158 exposures) were fetched from the public Level-4 catalogues and slimmed to bright point sources (for the PSF vector) plus detections within 1100 arcsec of a frozen centre. Each detection was matched within 0.6 arcsec to a parent sample2 source; the PSF vector per exposure-detector (median ellipticity of bright isolated point sources in that detector) was subtracted, and the corrected ellipticities were median-pooled per source. Primary sources: sample2 m158 20.0-24.0, at least half their detections extended, median semimajor at least 0.20 arcsec, median nearest-neighbour distance at least 1.0 arcsec, |e| below 0.9, and colours outside the relevant cluster red-sequence slice by more than 0.45 mag (member/foreground exclusion by colour at all radii; this also removes background galaxies of similar colour, a stated cost). Radial bins are 30-60, 60-120, 120-240, 240-480 and 480-900 arcsec; the estimator is the mean tangential component e_t = -Re[e exp(-2i phi)] in the (East,North) frame, with 1000-resample bootstrap errors. Per-cluster profiles use each cluster colour exclusion; the pooled profile assigns each source to its nearest cluster in the same programme.

## Results

Pooled (all programmes): e_t at 60-480 arcsec is {s3(PS.et_60_480)} +- {f3(PS.et_60_480_boot)} (bootstrap; {sig:.1f} sigma) from {int(PS.n_60_480)} sources, with 45-degree control e_x = {s3(PS.ex_60_480)}. The descriptive amplitude is A = {s3(PS.A)} +- {f3(PS.A_err)} (A95 upper limit {f3(PS.A95_upper)} under the limits framing). Per-programme pooled values and the five largest per-cluster 60-480 arcsec signals are in the summary rows; per-cluster extremes among 19 clusters are not individual detections. The full bin-by-bin profiles, including the uncorrected-PSF and point-source diagnostics and the n_det sensitivity subsets, are in the attached tables.

## Controls

The 45-degree rotated component e_x uses identical sources and bins and should vanish for a tangential signal. Azimuth-scrambled controls (20 trials per cluster; source radii and ellipticities kept, position angles randomised; {rand_txt}) test chance alignment within the shape footprint. Displaced sky-centre controls at the originally frozen >1200 arcsec are infeasible because catalogue shapes were slimmed to within 1100 arcsec of the real centres, so no eligible sources exist there (Rules amendment A1). A catalogue-level planted signal gamma_t = 0.03*(r/100 arcsec)^-1 (clipped at 0.10) added to the pooled sources is recovered (planted minus original, compared with the planted truth) within bootstrap errors in every bin: {plant_ok} (attached planted_profiles.csv; this tests sign, scale and binning, not the PSF). Pixel spot-checks: {px_txt}; the montage is attached and stamps are Level-3 F158 tiles used only for morphology/PA sanity, with no source dropped on pixel grounds.

## Limits and systematics (read before quoting any number)

- Catalogue ellipticities are taken as given. They are not PSF-deconvolved galaxy shapes: subtracting the per-detector stellar median vector removes the mean PSF anisotropy, but a galaxy ellipticity is diluted by the PSF in a size-dependent way that this measurement does not model. The recovered e_t is therefore a diluted, catalogue-frame shear estimate, biased low by an unmeasured factor (plausibly tens of percent for the bright, well-resolved subset, worse near the mag-24 edge). No response correction is applied and none is claimed.
- Bright-end scope only: m158 20-24 extended galaxies. Faint sources (PSF-sized at m>25 in the audit) would dominate a putative shear catalogue by number but are excluded; sensitivity is set by the smaller bright sample, as the bootstrap errors show.
- Member rejection is colour-plus-radius only (slice exclusion and r<30 arcsec core excluded). No photo-z background selection exists for these fields, so foreground galaxies with colours outside the slice and cluster members outside the slice dilute the signal toward zero. The measurement is a lower-bound-style stack, not a calibrated shear catalogue.
- Exposure subsample: up to 6 closest-boresight F158 exposures per cluster. Sources have variable detection counts (n_det sensitivity table attached); median pooling over few exposures does not average roll-dependent PSF residuals as completely as a full-stack shape catalogue would.
- Pooled clusters span z about 0.06-1.4 with unknown source redshifts; pooling in angular bins mixes physical scales. Per-cluster profiles are the primary deliverable for any follow-up with redshifts.
- Latent-image test: not applicable (shapes pooled over many exposures and visits; no single-date source is claimed).
- Not checked: pixel-level shape re-measurement, PSF spatial variation within a detector beyond the median vector, blending beyond the neighbour-distance cut, and any external shear catalogue comparison.
"""
open(f"skydex/muse_clustershear/{ID}/{ID}.md","w").write(md)
import shutil
for fn in ["pooled_profiles.png","per_cluster_profiles.png","pixel_montage.png"]:
    src=f"{W}/figs/{fn}"
    if os.path.exists(src): shutil.copy(src,f"skydex/muse_clustershear/{ID}/{fn}")
print("entry written",ID,"detected_gate",detected,"sig",sig,"plant_ok",plant_ok)
