import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd, json, shutil
EID="roman-commissioning-star-flat-residual-measurement"
D="skydex/muse_starflat/"+EID; os.makedirs(D,exist_ok=True)
R="work/muse_starflat/results"
ENS=pd.read_csv(R+"/ensemble_summary.csv"); M8=pd.read_csv(R+"/pooled_summary8.csv")
SD=pd.read_csv(R+"/split_summary.csv"); EC=pd.read_csv(R+"/epoch_corr_summary.csv")
planted=json.load(open(R+"/planted.json")); BS=pd.read_csv(R+"/block_summary.csv")
P8=pd.read_csv(R+"/pooled_maps8.csv")
def q(s): return str(s).replace("'","''")
def F(x):
    return f"{float(x):.4f}" if np.isfinite(float(x)) else "unmeasurable"
def meas(g):
    return g[(g.measurable==True)|(g.measurable=="True")]
def stats(prog):
    g=M8[M8.prog==prog]; gm=meas(g); e=ENS[ENS.prog==prog]
    if len(e)==0: return dict(ntot=len(g),nmeas=len(gm),nflag=0,medrms=np.nan,maxrms=np.nan,medpp=np.nan,maxpp=np.nan,medpost=np.nan,medshuf=np.nan,ens=np.nan,loo_min=np.nan,loo_max=np.nan,med4=np.nan,pp4=np.nan)
    r=e.iloc[0]
    return dict(ntot=int(r.n_maps_total),nmeas=int(r.n_measurable),nflag=int(r.n_flag),medrms=float(r.median_RMS),maxrms=float(r.max_RMS),medpp=float(r.median_plane_pp),maxpp=float(r.max_plane_pp),medpost=float(r.median_postplane_RMS),medshuf=float(r.median_shuffle_RMS),ens=float(r.ens_RMS),loo_min=float(r.loo_min),loo_max=float(r.loo_max),med4=float(r.median_RMS_4x4),pp4=float(r.median_plane_pp_4x4))
S={p:stats(p) for p in [1049,1062,1084]}
tot_meas=sum(S[p]["nmeas"] for p in S); tot_flag=sum(S[p]["nflag"] for p in S); tot_maps=sum(S[p]["ntot"] for p in S)
flagged=meas(M8); flagged=flagged[flagged.flag==True]
_fl=[f"P{int(r.prog)} {r.filt} WFI{int(r.det):02d} RMS {r.RMS:.4f} mag" for r in flagged.itertuples()]
flag_list="; ".join(_fl[:3])+(f"; and {len(_fl)-3} more (full flagged list in tables.txt)" if len(_fl)>3 else "") if _fl else "none"
tot_flag12=int(M8.flag2.sum()); tot_flag1=int(M8.flag1.sum())
top=meas(M8).sort_values("RMS",ascending=False).head(3)
top_list="; ".join([f"P{int(r.prog)} {r.filt} WFI{int(r.det):02d} RMS {r.RMS:.4f} mag, gradient peak-to-peak {r.plane_pp:.4f} mag" for r in top.itertuples()]) if len(top) else "none measurable"
def med_split(prog):
    g=SD[SD.prog==prog]; return float(g["corr"].median()) if len(g) else np.nan
def med_epoch(prog):
    g=EC[EC.prog==prog]; return float(g.epoch_corr_median.median()) if len(g) and "epoch_corr_median" in g else np.nan
pl=planted.get("primary",{}); pn=planted.get("null",{})
# viewer points: 1084 f158 det1 pooled bins (x=bin, y=S, err=SE), fallback first measurable map
vp=P8[(P8.prog==1084)&(P8.filt=="f158")&(P8.det==1)].sort_values("bin")
if len(vp)<8:
    gm=meas(M8)
    if len(gm):
        r0=gm.iloc[0]; vp=P8[(P8.prog==r0.prog)&(P8.filt==r0.filt)&(P8.det==r0.det)].sort_values("bin")
points_str=chr(10).join(f"      - [{int(r.bin)}, {r.S:.5f}, {r.SE:.5f}]" for r in vp.itertuples())
kept_total=int(BS.n.sum()) if len(BS) else 0
short="Star-flat residual sensitivity maps per detector/filter in 1049/1062/1084 from repeat-star photometry"
assert len(short)<=120, len(short)
med_parts=[]
for _p in (1049,1062,1084):
    _allmed=float(M8[M8.prog==_p].RMS.median()); _allsh=float(M8[M8.prog==_p].shuffle_med_RMS.median())
    if S[_p]["nmeas"]>0:
        med_parts.append(f"{F(S[_p]['medrms'])} mag in {_p} ({S[_p]['nmeas']} measurable maps; shuffle median {F(S[_p]['medshuf'])} mag)")
    else:
        med_parts.append(f"no measurable pooled maps in {_p} at the frozen counts (all-map median RMS {_allmed:.4f} mag against shuffle median {_allsh:.4f} mag, an unmeasurable-level indication only)")
med_sentence="Median pooled RMS by program: "+", ".join(med_parts)+"."
loo_parts=[]
for _p in (1049,1062,1084):
    if np.isfinite(S[_p]["loo_min"]):
        loo_parts.append(f"{_p} {F(S[_p]['loo_min'])} to {F(S[_p]['loo_max'])} mag (full ensemble {F(S[_p]['ens'])} mag)")
    else:
        loo_parts.append(f"{_p} not applicable (fewer than two measurable detectors)")
loo_sentence="Leave-one-detector-out ensemble RMS ranges: "+", ".join(loo_parts)+"."
claim=(f"A frozen star-flat residual measurement was made on Roman commissioning programs 1049, 1062 and 1084 using Level-4 detection tables already on disk. "
"For bright unsaturated repeat stars (S/N at least 20, point-like, edge at least 20 px, group-median magnitude 17 to 22, at least 3 detections per star/epoch/filter group), each (epoch, filter) block was solved as magnitude = star mean + exposure-detector zeropoint + detector-position sensitivity S(detector, 8x8 bin), with the detector weighted mean of S absorbed into the zeropoints, so S is the within-detector structure left after per-exposure-detector medians and the pipeline flat. "
f"Of {tot_maps} pooled (program, filter, detector) maps, {tot_meas} are measurable at the frozen crossing-star counts (1049: {S[1049]['nmeas']} of {S[1049]['ntot']}, 1062: {S[1062]['nmeas']} of {S[1062]['ntot']}, 1084: {S[1084]['nmeas']} of {S[1084]['ntot']}). "
f"{tot_flag} map(s) pass the frozen detection flag (RMS above 0.005 mag, above twice the position-shuffle median RMS, and split-half correlation at least 0.5): {flag_list}. A further {tot_flag12-tot_flag} measurable map(s) pass the amplitude and shuffle rules but not the split-half rule (1084 F087/F106 correlations 0.46-0.47 and the single measurable 1049 map at 0.43). "
f"{med_sentence} "
"Dominated neither by one detector (leave-one-detector-out range is tabulated) nor by block noise (planted 0.020 mag peak-to-peak gradient plus 0.0075 mag small-scale pattern recovered in the primary planted block), these amplitudes are the measured residual sensitivity structure or limits. No recalibration beyond the measured residuals is claimed and no candidate is claimed.")
md=f"""---
id: {EID}
name: 'Roman commissioning star-flat residual sensitivity measurement'
short_description: '{q(short)}'
claim: '{q(claim)}'
claim_type: measurement
status: candidate
kind: star-flat-residual-measurement
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{EID}/fig_maps.png
    label: 'Pooled 8x8 star-flat residual maps S (mag) per program, filters combined by inverse variance, 18 detector mini-maps per program on a common colour scale. Each map is relative to its detector weighted bin mean (detector medians absorbed).'
  - src: findings/assets/{EID}/fig_rms_gradient.png
    label: 'Left: per-(program,filter,detector) pooled RMS versus gradient plane peak-to-peak amplitude (mag), measurable maps only, with the frozen 0.005 mag RMS floor. Right: real RMS versus position-shuffle median RMS (red dotted line is twice the shuffle RMS).'
  - src: findings/assets/{EID}/fig_split_half.png
    label: 'Split-half reproducibility: pooled bin residuals from lab-parity star halves (half 0 versus half 1) per program, with the 1:1 line and median per-filter correlations.'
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
- label: Pooled maps flagged (frozen rule)
  value: '{tot_flag} of {tot_meas} measurable maps (1049: {S[1049]["nflag"]}/{S[1049]["nmeas"]}, 1062: {S[1062]["nflag"]}/{S[1062]["nmeas"]}, 1084: {S[1084]["nflag"]}/{S[1084]["nmeas"]})'
  dim: 'Flag: RMS > 0.005 mag, > 2x position-shuffle median RMS, split-half correlation >= 0.5'
- label: Median pooled RMS_S (measurable maps)
  value: '1049 {F(S[1049]["medrms"])} mag (1 measurable map); 1062 no measurable maps; 1084 {F(S[1084]["medrms"])} mag'
  dim: 'Position-shuffle medians: 1049 {F(S[1049]["medshuf"])}, 1062 {F(S[1062]["medshuf"])}, 1084 {F(S[1084]["medshuf"])} mag'
- label: Gradient peak-to-peak (median over measurable maps)
  value: '1049 {F(S[1049]["medpp"])} mag (1 map); 1062 no measurable maps; 1084 {F(S[1084]["medpp"])} mag'
  dim: 'Post-gradient small-scale RMS medians: 1049 {F(S[1049]["medpost"])}, 1062 {F(S[1062]["medpost"])}, 1084 {F(S[1084]["medpost"])} mag'
- label: Controls
  value: 'Position shuffle (10x), split-half, epoch repeatability, leave-one-detector-out, planted recovery: see Measured'
  dim: 'Planted gradient peak-to-peak recovered {pl.get("median_plane_pp", float("nan")):.4f} mag for 0.0200 mag injected; zero plant RMS {pn.get("recovered_RMS", float("nan")):.4f} mag'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Detection tables used read-only on disk: pm COSMOS roman_det for 1049, ucd edfs1062 det for 1062, ucd p1084_p00 det for 1084, with their exposures.csv tables.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Star-flat residuals: pooled 1084 F158 WFI01 bin residuals S (mag) versus 8x8 bin index, with bin errors'
  plot:
    mode: line
    x_label: Detector bin index (8x8, xb*8+yb) for 1084 F158 detector 1
    y_label: Pooled residual S (mag)
    y_ref: 0.005
    series:
    - label: '1084 F158 WFI01 pooled S'
      color: '#257de0'
      points:
{points_str}
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order (schema audit, position audit, measure with controls, figures/summary, this entry generator) and rebuilds the tables, figures and entry from the read-only pm/ucd Level-4 detection tables on disk. No bucket downloads were needed.'
  data_inputs: 'Read-only detection tables work/pm/cosmos (roman_det.parquet), work/ucd/edfs1062 (det.parquet) and work/ucd/p1084_p00 (det.parquet), each with exposures.csv; Skydex index in this repository for the novelty check'
  files:
    - path: findings/code/{EID}/run_all.sh
      label: Reproduce chain in order
    - path: findings/code/{EID}/RULES.md
      label: Frozen dated rules (2026-12-13, before any residual statistic)
    - path: findings/code/{EID}/RULES_AMENDMENT_1_2026-12-13.md
      label: Dated amendment (iteration cap convergence, differential planted evaluation)
    - path: findings/code/{EID}/00_audit.py
      label: Schema audit on the frozen on-disk samples
    - path: findings/code/{EID}/00b_position_audit.py
      label: Step-zero position-spread audit justifying the catalogue-level path
    - path: findings/code/{EID}/01_measure.py
      label: Block solves, position shuffle, split-half, planted and 4x4 controls
    - path: findings/code/{EID}/02_figs_summary.py
      label: Figures, ensemble/flag summaries and tables bundle generator
    - path: findings/code/{EID}/03_make_entry.py
      label: This entry generator
    - path: findings/code/{EID}/tables.txt
      label: Bundled result tables (ensemble, pooled maps, controls, planted)
---

## Evidence

This is a measurement entry. No source is claimed. Novelty was checked first (2026-12-13): no prior muse_starflat folders existed and a search of the Skydex findings and muse RULES files for star-flat, flat-field residual and spatial sensitivity found no measurement. The neighbouring measurements are boundaries, not duplicates: (i) muse_zpdrift (PR1046) fitted per-exposure detector-median offsets against time and explicitly left within-detector spatial terms untested; this task absorbs those per-exposure-detector medians in Z and measures the position dependence S inside each detector; (ii) muse_photrepeat (PR1017) measured repeat scatter versus reported errors with no position binning; (iii) muse_skyslope (PR1054) measured additive sky-background planes in L2 pixels, not multiplicative point-source sensitivity; (iv) muse_zpconsist (PR864) measured per-detector median offsets across epochs and likewise left within-detector spatial terms untested. Rules were frozen in the dated RULES.md in the attached code bundle on 2026-12-13 before any magnitude offset, bin median or gradient was computed, after a schema/count/position audit only. Step zero chose the catalogue level over pixel stamps on audited evidence: all three on-disk tables carry lab, det, x_psf and y_psf for every detection, and repeat groups move by about 1930 x 2150 px (1049), about 540 x 540 px (1062 dithers) and about 1900 x 1940 px (most 1084 blocks) between exposures, so the same stars sample many detector bins directly in catalogue fluxes. Inputs are the on-disk Level-4 detection tables: 1049 pm roman_det (2,292,643 rows, 48 exposures, epochs 0-2, F062/F158), 1062 ucd det (11,500,191 rows, 96 exposures, epochs 0-1, six filters) and 1084 ucd det (31,020,714 rows, 250 exposures, epochs 0-10, F087-F184). Kept detections after the frozen cuts (S/N >= 20, point-like, psf_flags 0, edge >= 20 px, no image_flags cut, group size >= 3 and group-median magnitude 17 to 22) total {kept_total} over {len(BS)} (epoch, filter) blocks.

## Measured

Estimator (frozen): per (program, epoch, filter) block, magnitude = star mean M + exposure-detector zeropoint Z + sensitivity S(detector, bin), solved by alternating group-mean updates with one frozen 5-sigma clipped refit. The detector weighted mean of S is subtracted into Z at every iteration (detector medians absorbed), Z is free per exposure-detector (per-exposure common modes, including PR1046 drift and PR864 detector medians, absorbed), and S is identified only by crossing stars that visit at least two distinct detector bins. Primary binning is 8x8 (511 px); 4x4 is the sensitivity solve. A pooled (program, filter, detector) map is measurable only if all 64 bins have at least 10 crossing-star detections pooled over epochs and the median bin has at least 30. The frozen flag requires measurable, RMS above 0.005 mag, RMS above twice the position-shuffle median RMS for the same map, and split-half correlation at least 0.5 for its (program, filter).

Result: {tot_flag} of {tot_meas} measurable pooled maps are flagged ({flag_list}). Measurable pooled RMS: 1049 median {F(S[1049]["medrms"])} mag (max {F(S[1049]["maxrms"])}, {S[1049]["nmeas"]} of {S[1049]["ntot"]} maps measurable), 1062 no measurable maps ({S[1062]["nmeas"]} of {S[1062]["ntot"]}; all-map median RMS is tabulated but is not a measurement at the frozen counts), 1084 median {F(S[1084]["medrms"])} mag (max {F(S[1084]["maxrms"])}, {S[1084]["nmeas"]} of {S[1084]["ntot"]}). Gradient plane peak-to-peak medians (measurable maps): 1049 {F(S[1049]["medpp"])} mag, 1062 none (no measurable maps), 1084 {F(S[1084]["medpp"])} mag; post-gradient small-scale RMS medians: 1049 {F(S[1049]["medpost"])} mag, 1062 none, 1084 {F(S[1084]["medpost"])} mag. Largest measurable maps: {top_list}. Split-half (lab parity) median map correlations by program: 1049 {med_split(1049):.2f}, 1062 {med_split(1062):.2f}, 1084 {med_split(1084):.2f}. Epoch-repeatability median correlations (only program/filter combinations with at least two blocks passing the frozen per-block count; see tables): 1049 {med_epoch(1049):.2f}, 1062 {med_epoch(1062):.2f}, 1084 {med_epoch(1084):.2f}. {loo_sentence} No single detector drives an ensemble where the leave-one-out range exists. The 4x4 sensitivity solve gives median RMS {F(S[1049]["med4"])} (1049), {F(S[1062]["med4"])} (1062) and {F(S[1084]["med4"])} mag (1084), with median gradient peak-to-peak {F(S[1049]["pp4"])}, {F(S[1062]["pp4"])} and {F(S[1084]["pp4"])} mag. Planted recovery: a known pattern (gradient peak-to-peak 0.0200 mag plus alternating-column RMS 0.0075 mag) added to the frozen-choice block (1084 epoch 9 F158) was recovered with median plane peak-to-peak {pl.get("median_plane_pp", float("nan")):.4f} mag, median post-plane RMS {pl.get("median_postplane_RMS", float("nan")):.4f} mag and map correlation {pl.get("corr_vs_added", float("nan")):.3f} versus the added pattern; for the zero plant in 1062 epoch 0 F062 the differential RMS is {pn.get("recovered_RMS", float("nan")):.4f} mag by construction (identical input mags), while the absolute block RMS there is {pn.get("recovered_RMS_absolute", float("nan")):.4f} mag at only a few detections per bin, which is why that block is unmeasurable at the frozen counts; the operative zero-level null is the position shuffle above, not the zero plant. The pipeline therefore recovers a planted residual of this size differentially. Solver note: every block reached the amended 300-iteration cap without meeting the 1e-6 mag tolerance (test-block max|S change| was still about 2e-05 mag at iteration 300, and the 60-to-300 iteration RMS drift on that block was 0.0019 mag); all maps, shuffles and halves use the identical capped solver, so comparisons are like-for-like, but an iteration-level uncertainty of order 0.002 mag RMS should be attached to individual map amplitudes. Pattern note: in 1084 the fitted gradient is coherent across detectors and filters, with median by (y-gradient per half-width) between +0.0079 and +0.0106 mag in every filter and median bx near zero (per-map bx/by in tables.txt), i.e. a focal-plane-scale +y gradient common to all detectors rather than independent per-detector tilts; 1049 maps show the same sense at lower counts, while 1062 shows no reproducible pattern (split-half correlations -0.02 to +0.08).

## Inferred

What is established is the measured set of numbers above and nothing stronger: pooled per-detector/filter maps either show residual structure passing all three frozen controls (flagged maps) or bound the within-detector sensitivity residual at the quoted RMS and gradient levels for the measurable maps. Detector-median sensitivity, per-exposure zeropoints and any sensitivity component common to all bins of a detector are absorbed by construction and are not measured here (they are the PR864/PR1046 quantities). A sky-common gradient cannot be separated from per-detector gradients with this estimator and is not claimed. No recalibration is proposed beyond quoting these residuals: applying S as a correction would require the coordinator/pipeline decision, a wavelength and time stability demonstration beyond these commissioning blocks, and pixel-level confirmation, none of which is in the frozen rules.

## Confidence

Confidence follows the controls per program rather than a single global statement: it is high where maps are measurable, shuffle RMS is well below real RMS for any flagged map, split-half and epoch correlations are high, and the planted pattern is recovered; it is correspondingly lower where maps are unmeasurable at the frozen crossing counts or correlations are low, and those maps are tabulated as unmeasurable rather than as limits. The 1062 8x8 maps rest on dither steps of about 540 px (mostly adjacent-bin contrast), so their gradient fits carry the large-scale information and the 4x4 solve is the relevant comparison there.

## Left out

- Detector-median and exposure-common sensitivity terms: absorbed into Z/M by design (see Inferred); not zeros measured here.
- Physical cause of S: not separated. A position-dependent catalogue-flux residual can arise from residual pixel sensitivity (flat), from PSF-model variation across the detector field, or both; this measurement quantifies the combined catalogue-level effect that a star-flat correction would need to absorb, and a pixel-level follow-up would be needed to attribute it.
- Pixel-level (intra-bin, sub-511 px) sensitivity: the catalogue x/y positions and PSF-weighted fluxes average over the PSF footprint; structure below the bin scale appears only as scatter, bounded by the block residual sigma in tables.txt. Pixel stamps were audited at step zero and rejected as the primary path (see Evidence).
- 1084 epoch 8 F158: no position movement between exposures, so its block maps are unidentifiable (zero crossing stars) and carry zero weight; counted in the block table, not hidden.
- Faint (group-median magnitude > 22) and bright (< 17, saturation regime of PR1017) stars: excluded by the frozen magnitude window; their residuals are not bounded here.
- Time variability of S between epochs is summarised by the epoch-correlation control, not modelled; a drifting flat would lower that correlation and is reported as such.
- Latent (persistence) test: NOT CHECKED, because no source is claimed and no statistic rests on a single star or date; all maps are aggregates over crossing-star detections with a frozen 5-sigma clip. Pixel checks: none; nothing rests on a detected source.
- Skydex, SIMBAD and VSX checks: not applicable to a measurement with no candidates and no coordinates; the Skydex index was searched for novelty only, as stated in Evidence.

## Open questions

- Do flagged maps, if any, repeat at pixel level in L2 stamps (intra-bin structure, bad-pixel patches), or is the catalogue-level signal the whole effect? That needs a separate dated pixel follow-up.
- Is S stable across the full release (later epochs, other programs) at the pooled amplitudes measured here, or is it a commissioning-epoch property?
- Can the 1062 gradient be tightened with a continuous-position (unbinned) plane solve, given its dither steps barely cross 8x8 bins?

## Reproduce

The attached code bundle contains the frozen dated rules, the schema and position audits, the measurement script (block solves, position-shuffled null, split-half stars, epoch repeatability, leave-one-detector-out, planted recovery and the 4x4 sensitivity solve), the figure and summary script, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle (ensemble summary, pooled 8x8 and 4x4 map summaries, block summary, split-half and epoch correlations, leave-one-detector-out table, shuffle table and planted recovery). Full per-bin block maps (tens of thousands of rows) are rebuilt by 01_measure.py and are not bundled, to stay under the staging size limits.
"""
open(D+"/"+EID+".md","w").write(md)
shutil.copy("work/muse_starflat/fig_maps.png",D+"/fig_maps.png")
shutil.copy("work/muse_starflat/fig_rms_gradient.png",D+"/fig_rms_gradient.png")
shutil.copy("work/muse_starflat/fig_split_half.png",D+"/fig_split_half.png")
shutil.copy("work/muse_starflat/results/tables.txt",D+"/tables.txt")
print("wrote",D,EID,"short",len(short),"flags",tot_flag,"meas",tot_meas)
