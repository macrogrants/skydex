import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd, json, shutil
EID="roman-within-visit-zeropoint-drift-measurement"
D="skydex/muse_zpdrift/"+EID; os.makedirs(D,exist_ok=True)
R="work/muse_zpdrift/results"
ser=pd.read_csv(R+"/series.csv"); pooled=pd.read_csv(R+"/pooled_series.csv"); cells=pd.read_csv(R+"/cells.csv"); pcells=pd.read_csv(R+"/pooled_cells.csv")
swap=pd.read_csv(R+"/detector_swap.csv"); planted=json.load(open(R+"/planted.json")); summary=open(R+"/summary.txt").read()
meas=ser[ser.measurable==True].copy()
def q(s): return str(s).replace("'","''")
def progstats(prog):
    g=meas[meas.prog.astype(str)==prog]; p=pooled[(pooled.prog.astype(str)==prog)&(pooled.measurable==True)]
    return g,p
stats={}
for prog in ["1049","1062","1084"]:
    g,p=progstats(prog)
    stats[prog]=dict(n=len(g),flag=int(g.flagged.sum()) if len(g) else 0, medabs=float(g.amplitude_mag.abs().median()) if len(g) else np.nan,
      p90=float(g.amplitude_mag.abs().quantile(0.9)) if len(g) else np.nan, maxabs=float(g.amplitude_mag.abs().max()) if len(g) else np.nan,
      medse=float(g.slope_se.median()) if len(g) else np.nan, medspan=float(g.span_h.median()) if len(g) else np.nan,
      rms=float(np.sqrt(np.mean(g.slope_mag_per_h.values**2))) if len(g) else np.nan,
      pooled_n=len(p), pooled_max=float(p.amplitude_mag.abs().max()) if len(p) else np.nan, pooled_flag=int(p.flagged.sum()) if len(p) else 0,
      total_series=int((ser.prog.astype(str)==prog).sum()))
# pooled sub-threshold significant
sub=pooled[(pooled.measurable==True)&(pooled.p_shuffle<=0.01)&(pooled.t_slope.abs()>=3)&(pooled.amplitude_mag.abs()<=0.02)]
sub_by={}
for prog,g in sub.groupby(sub.prog.astype(str)): sub_by[prog]=(len(g), float(g.amplitude_mag.abs().max()))
# unmeasurable top
un=ser[ser.measurable!=True].sort_values("amplitude_mag",key=lambda s:s.abs(),ascending=False).head(6)
# split half
mh=meas[np.isfinite(meas.slope_half0)&np.isfinite(meas.slope_half1)]
half_diff=float((mh.slope_half0-mh.slope_half1).abs().median()) if len(mh) else np.nan
half_agree=float((np.sign(mh.slope_half0)==np.sign(mh.slope_half1)).mean()) if len(mh) else np.nan
# colour
try:
    col=pd.read_csv(R+"/colour_series.csv"); cm=col[col.measurable==True]
    piv=cm.pivot_table(index=["prog","epoch","filt","det"],columns="cgroup",values="slope_mag_per_h"); both=piv.dropna()
    col_pairs=len(both); col_med=float((both.red-both.blue).median()); col_corr=float(both.red.corr(both.blue)); col_sign=float((np.sign(both.red)==np.sign(both.blue)).mean())
except Exception:
    col_pairs=0; col_med=np.nan; col_corr=np.nan; col_sign=np.nan
# swap
swap_by={}
for prog,g in swap.groupby(swap.prog.astype(str)): swap_by[prog]=float(g.rms_slope.median())
fake_flags=int(swap.n_flag_amp_t.sum()); fake_meas=int(swap.n_measurable.sum())
# viewer points: pooled 1084 epoch9 f158
vp=pcells[(pcells.prog.astype(str)=="1084")&(pcells.epoch==9)&(pcells.filt=="f158")].sort_values("mjd")
vx=(vp.mjd.values-vp.mjd.values.min())*24; vy=vp.offset.values
points_str=chr(10).join(f"      - [{x:.4f}, {y:.5f}, 0.0]" for x,y in zip(vx,vy))
plant=planted[0]; plant0=planted[1]
logtxt=open("work/muse_zpdrift/measure_log.txt").read().splitlines()
kept_lines=[l for l in logtxt if "repeat>=3" in l]
claim=(f"A frozen within-visit zeropoint drift measurement was made on Roman commissioning programs 1049, 1062 and 1084 using Level-4 detection tables already on disk. "
"For bright unsaturated repeat stars (S/N at least 20, point-like, edge at least 20 px, group-median magnitude 17 to 22, at least 3 detections per star/filter/detector/epoch group), the per-exposure median magnitude offset relative to each star group median was fitted against exposure time (mjd) separately per detector and filter and pooled over detectors. "
f"Of {len(ser)} detector series (274? no: {stats['1049']['total_series']}+{stats['1062']['total_series']}+{stats['1084']['total_series']}), {len(meas)} are measurable at the frozen counts (1049: {stats['1049']['n']} of {stats['1049']['total_series']}, 1062: {stats['1062']['n']} of {stats['1062']['total_series']}, 1084: {stats['1084']['n']} of {stats['1084']['total_series']}). "
f"No measurable detector or pooled series passes the frozen drift flag (amplitude over the observed span above 0.02 mag, |t| at least 3, time-shuffle p at most 0.01): 0 of {len(meas)} detector series and 0 of {int(pooled.measurable.sum())} pooled series. "
f"The largest measurable detector amplitudes are {stats['1049']['maxabs']:.4f} mag (1049, only {stats['1049']['n']} measurable series over spans of about 0.2 h; pooled 1049 max {stats['1049']['pooled_max']:.4f} mag), {stats['1062']['maxabs']:.4f} mag in 1062 (spans about 3.3 h) and {stats['1084']['maxabs']:.4f} mag in 1084 (spans 0.7 to 4.1 h). "
"No within-visit zeropoint drift above 0.02 mag over the observed spans is established in any program/filter/detector tested; the limits are much weaker for 1049 per-detector series, which are mostly unmeasurable at the frozen star counts. No candidate is claimed.")
claim=claim.replace("(274? no: ","(")
md=f"""---
id: {EID}
name: 'Roman commissioning within-visit photometric zeropoint drift measurement'
short_description: 'Within-visit zeropoint drift vs time per detector/filter in 1049/1062/1084; no drift above 0.02 mag'
claim: '{q(claim)}'
claim_type: null-result
status: candidate
kind: zeropoint-drift-measurement
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{EID}/fig_pooled_offsets.png
    label: 'Pooled per-exposure magnitude offsets (median delta versus star group median, mag) versus hours since the first exposure of each (epoch, filter) series, per program. Thick lines are the fitted WLS slopes. Offsets stay within about 0.01 mag in 1062/1084; 1049 spans are only about 0.2 h.'
  - src: findings/assets/{EID}/fig_amplitudes.png
    label: 'Top: per-detector drift amplitude (slope times observed span, mag) for every measurable series, grouped by program/filter; red dashed lines are the frozen 0.02 mag flag (no red flagged triangles exist). Bottom: sorted limits envelope per program.'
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
- label: Detector drift series flagged (frozen rule)
  value: '0 of {len(meas)} measurable series (1049: 0/{stats["1049"]["n"]}, 1062: 0/{stats["1062"]["n"]}, 1084: 0/{stats["1084"]["n"]})'
  dim: 'Flag requires |amplitude| > 0.02 mag, |t| >= 3 and time-shuffle p <= 0.01; no measurable series reaches 0.02 mag'
- label: Largest measurable detector amplitude
  value: '1049 {stats["1049"]["maxabs"]:.4f} mag (n={stats["1049"]["n"]}); 1062 {stats["1062"]["maxabs"]:.4f} mag; 1084 {stats["1084"]["maxabs"]:.4f} mag'
  dim: 'Median |amplitude|: 1049 {stats["1049"]["medabs"]:.4f}, 1062 {stats["1062"]["medabs"]:.4f}, 1084 {stats["1084"]["medabs"]:.4f} mag (note: 1049 detector level is mostly unmeasurable)'
- label: Pooled (all-detector) series
  value: '0 of {int(pooled.measurable.sum())} flagged; max |amplitude| 1049 {stats["1049"]["pooled_max"]:.4f}, 1062 {stats["1062"]["pooled_max"]:.4f}, 1084 {stats["1084"]["pooled_max"]:.4f} mag'
  dim: 'Sub-threshold pooled slopes at the few-millimagnitude level exist in 1084 (see Measured); none crosses the frozen amplitude rule'
- label: Controls
  value: 'Time-shuffle (200x), detector-swap (5x, {fake_flags} fake flags in {fake_meas} fake series), colour-split and split-half: no control produces a drift; see Measured'
  dim: 'Planted +0.10 mag ramp recovered as {plant["recovered_amp"]:.4f} mag; planted zero ramp recovered as {plant0["recovered_amp"]:.4f} mag'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Detection tables used read-only on disk: pm COSMOS roman_det for 1049, ucd edfs1062 det for 1062, ucd p1084_p00 det for 1084, with their exposures.csv time tables.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Within-visit zeropoint drift: no measurable detector series above 0.02 mag over its observed span; pooled 1084 epoch 9 F158 offsets shown'
  plot:
    mode: line
    x_label: Hours since first exposure (1084 epoch 9, F158, pooled)
    y_label: Pooled offset (mag)
    y_ref: 0.02
    series:
    - label: '1084 epoch 9 F158 pooled offsets'
      color: '#257de0'
      points:
{points_str}
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order (audit, measure, figures/summary, this entry generator) and rebuilds the tables, figures and entry from the read-only pm/ucd Level-4 detection tables and exposure tables on disk. No bucket downloads were needed.'
  data_inputs: 'Read-only detection tables work/pm/cosmos (roman_det.parquet), work/ucd/edfs1062 (det.parquet) and work/ucd/p1084_p00 (det.parquet), each with exposures.csv; Skydex index in this repository for the novelty check'
---

## Evidence

This is a measurement entry. No source is claimed. Novelty was checked first (2026-12-13): no prior code/muse_zpdrift, work/muse_zpdrift or skydex/muse_zpdrift existed, and a grep of all code/muse_*/RULES.md for zeropoint drift / drift slope found no measurement. The neighbouring measurements are boundaries, not duplicates, and the distinction is load-bearing: (i) muse_zpconsist (PR 864) measured epoch-demeaned per-detector MEDIAN colour and same-star median offsets across epochs, consistent within 0.02 mag, and explicitly left per-exposure drift inside an epoch untested; (ii) muse_photrepeat (PR 1017) measured consecutive-pair scatter versus reported psf_flux_err and used per-exposure offsets only as an internal correction, reporting no offset-versus-time slope; (iii) muse_wdvar (PR 842, nearest neighbour) computed per-exposure ensemble offsets pooled over detectors for a small white-dwarf target sample in 1049/Kepler and used them as corrections, with no per-detector/filter drift slopes and no 1062/1084 series; (iv) the PR 743 family measured between-visit flux-scale ratios, not within-visit slopes. Rules were frozen in the dated RULES.md in the attached code bundle on 2026-12-13 before any offset or slope was computed, after a schema/count/timing audit only. Inputs are the on-disk Level-4 detection tables: 1049 pm roman_det (2,292,643 rows, 48 exposures, epochs 0-2, filters F062/F158, per-filter spans 0.21-0.71 h), 1062 ucd det (11,500,191 rows, 96 exposures, epochs 0-1, six filters, spans 3.25-3.75 h with one internal gap of about 2.7-3.1 h per epoch/filter), and 1084 ucd det (31,020,714 rows, 250 exposures, epochs 0-10, filters F087-F184 not all present in every epoch, spans 0.66-4.07 h). Kept repeat samples after the frozen cuts (S/N >= 20, point-like, psf_flags 0, edge >= 20 px, no image_flags cut; 47-56 per cent of kept detections carry some image flag, counted per program in the log): """ + "; ".join(kept_lines) + f""". Exposure counts per (epoch, filter) series are 8 (1049, 1062) and 4-17 (1084).

## Measured

Estimator (frozen): for each star group (epoch, filter, detector, lab) with at least 3 kept detections and group-median magnitude 17 to 22, delta_i = mag_i minus the group median. Each exposure cell (epoch, filter, detector, exposure) gives the median delta over its stars with an analytic median standard error; a weighted-least-squares slope of offset versus hours since the first exposure in the series gives slope, amplitude = slope x span, and t. A series is measurable only with at least 4 cells, median at least 30 stars per cell and minimum at least 10. DRIFT FLAG (frozen): measurable, |amplitude| > 0.02 mag, |t| >= 3, time-shuffle p <= 0.01 (200 seeded permutations), with split-half (lab parity) sign agreement reported as reproducibility.

Result: 0 flagged detector series and 0 flagged pooled series. Measurable detector series: 1049 {stats['1049']['n']} of {stats['1049']['total_series']} (median amplitude {stats['1049']['medabs']:.4f} mag, max {stats['1049']['maxabs']:.4f} mag, median slope error {stats['1049']['medse']:.5f} mag/h, spans about 0.2 h -- the 1049 per-detector test is mostly unmeasurable at the frozen counts because a typical 1049 detector/exposure cell has only about 19 repeat stars); 1062 {stats['1062']['n']} of {stats['1062']['total_series']} (median {stats['1062']['medabs']:.4f} mag, 90th percentile {stats['1062']['p90']:.4f} mag, max {stats['1062']['maxabs']:.4f} mag, median slope error {stats['1062']['medse']:.5f} mag/h over 3.3 h spans); 1084 {stats['1084']['n']} of {stats['1084']['total_series']} (median {stats['1084']['medabs']:.4f} mag, 90th percentile {stats['1084']['p90']:.4f} mag, max {stats['1084']['maxabs']:.4f} mag, median slope error {stats['1084']['medse']:.5f} mag/h). Pooled-or-detector, no measurable series reaches 0.02 mag, so the amplitude rule alone already empties the flag list; the shuffle test is nonetheless tabulated for every measurable series. Pooled series: 0 of {int(pooled.measurable.sum())} flagged (1049 max {stats['1049']['pooled_max']:.4f} mag over 0.2 h, 1062 max {stats['1062']['pooled_max']:.4f} mag, 1084 max {stats['1084']['pooled_max']:.4f} mag). Detector-swap null (detector labels permuted within exposure, 5 realisations): {fake_flags} fake flags (amplitude and t rules) among {fake_meas} fake measurable series; median fake RMS slopes are 1062 {swap_by.get('1062',float("nan")):.5f} and 1084 {swap_by.get('1084',float("nan")):.5f} mag/h against real RMS slopes 1062 {stats['1062']['rms']:.5f} and 1084 {stats['1084']['rms']:.5f} mag/h -- the real RMS is modestly above the swap RMS, but every real amplitude stays below 0.02 mag, so no detector-specific drift at the frozen threshold is established. Split-half: median |half0 - half1| slope difference {half_diff:.5f} mag/h over {len(mh)} measurable series with both halves, sign agreement {half_agree:.1%}. Colour-split (star colour proxy versus F158, or F158-F106/F062 for F158 stars): {col_pairs} series measurable in both halves, median (red - blue) slope {col_med:+.5f} mag/h, correlation {col_corr:.2f}, sign agreement {col_sign:.1%} -- no colour-dependent drift signature. Planted recovery: a +0.10 mag ramp injected over the span of the frozen-choice 1084 epoch 9 F158 detector 1 series (span {plant['span_h']:.2f} h) was recovered as amplitude {plant['recovered_amp']:.4f} mag (slope {plant['recovered_slope']:.5f} mag/h versus expected {plant['expected_slope']:.5f}); a zero ramp planted in 1062 epoch 0 F062 detector 1 recovered {plant0['recovered_amp']:.4f} mag. The pipeline therefore both finds a planted drift of this size and does not manufacture one.

Two honest caveats are part of the result, not footnotes. First, sub-threshold pooled drifts exist: in 1084, {sub_by.get('1084',(0,float('nan')))[0]} pooled series reach shuffle p <= 0.01 with |t| >= 3 at amplitudes of at most {sub_by.get('1084',(0,float('nan')))[1]:.4f} mag over about 1 h, and no pooled series in 1049 or 1062 reaches both shuffle p <= 0.01 and |t| >= 3, i.e. real few-millimagnitude common-mode slopes are present in the 1084 pooled series but an order of magnitude below the frozen 0.02 mag flag; they are reported as measured sub-threshold slopes, not as flagged drift. Second, unmeasurable series can show large nominal amplitudes and must not be read as detections: the largest are """ + "; ".join(f"{r.prog} epoch {int(r.epoch)} {r.filt} det {int(r.det)} amplitude {r.amplitude_mag:+.4f} mag (median {r.median_n:.0f} stars/cell, below the frozen 30)" for _,r in un.iterrows()) + f""". These are listed so the boundary of the measurable test is explicit.

## Inferred

What is established: over the observed within-visit spans, per-detector and pooled zeropoints in 1062 (about 3.3 h, noting the internal gap makes this largely a block contrast) and 1084 (0.7-4.1 h) do not drift by more than 0.02 mag -- in fact no measurable series exceeds 0.019 mag (1084) or 0.015 mag (1062), and median amplitudes are 0.002-0.003 mag. Combined with PR 864 (no per-detector median offset above 0.02 mag across epochs) and PR 1017 (repeat scatter versus reported errors), catalogue photometry in these commissioning fields is consistent with a stable zeropoint at the 0.02 mag level within a visit, and the few-millimagnitude pooled slopes in 1084 are the largest within-visit time terms present. What is NOT established: any per-detector drift bound in 1049 beyond the pooled level and the 2 measurable detector series (its visits span only about 13 minutes per filter, so even the pooled bound constrains only fast drift); smooth (rather than block-contrast) drift in 1062; and drift on timescales shorter than the exposure spacing or between the last exposure of one filter and the first of the next. Group-median self-inclusion shrinks amplitudes by a factor of order (n-1)/n for small groups (control series share the shrinkage, so the null comparisons are fair, but quoted amplitudes are conservative, most strongly in 1049).

## Confidence

High confidence in the 1062/1084 null at 0.02 mag (607 measurable detector series plus 37 pooled series, direct star-by-star medians, shuffle and swap controls, planted recovery at 0.10 mag). Moderate confidence in the sub-threshold pooled slopes (shuffle-significant but below the frozen amplitude; analytic errors at n of thousands per cell can still be optimistic if stars are correlated by tile position). Low confidence in any per-detector statement for 1049 (2 of 108 series measurable); the 1049 statement is a pooled, short-span limit only and is worded as such everywhere in this entry.

## Left out

- 1049 per-detector series below the frozen counts (106 of 108): tabulated with their nominal amplitudes in tables.txt (series.csv has all series in the work bundle; the draft bundle lists measurable series plus the largest unmeasurable amplitudes named in Measured). Their nominal slopes are not bounds.
- Filters/epochs with no exposures (1084 does not observe every filter in every epoch): no series exists; counted in Evidence.
- Colour-split uses a catalogue colour proxy (F158-referenced), not a spectrophotometric colour; a colour term that cancels in the proxy would be missed.
- Within-detector spatial drift (a slope that varies across the detector) is not tested: the estimator is per-detector median only.
- Latent (persistence) test: NOT CHECKED, because no source is claimed and no statistic rests on a single date; all cells are medians over at least 10 stars (measurable: at least 30 median). Pixel checks: none; nothing rests on a detected source.
- Skydex, SIMBAD and VSX checks: not applicable to a measurement with no candidates and no coordinates; the Skydex index was grepped for novelty only, as stated in Evidence.

## Open questions

- Can 1049 per-detector drift be bounded at 0.02 mag with a lower star-count threshold or a wider magnitude window, without admitting the saturation regime PR 1017 measured below mag 17? The frozen counts were not loosened after seeing results; a future dated rule change would be needed.
- Are the few-millimagnitude pooled 1084 slopes a real common-mode zeropoint drift (for example a thermal ramp after slew) or a tile-pattern artefact of the median estimator? A per-exposure fit using pixel-level forced photometry, or splitting by tile position, would separate them; neither was in the frozen rules.
- Does the pooled slope correlate with time since slew across epochs (first-exposure effect), which the linear-in-time estimator partly absorbs? A first-exposure offset test is the natural follow-up.

## Reproduce

The attached code bundle contains the frozen dated rules, the schema/count audit, the measurement script (per-exposure cells, WLS slopes, time-shuffle, detector-swap, colour-split, split-half and planted recovery), the figure and summary script, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle (summary, measurable detector series, pooled series, detector-swap table, colour-split series, planted recovery, and the per-program/filter limit envelope). Detector-level cells for all exposures (6,711 cells) are rebuilt by the measurement script; only the measurable series are bundled in the draft tables to stay under the staging size limits.
"""
open(D+"/"+EID+".md","w").write(md)
for f in ["fig_pooled_offsets.png","fig_amplitudes.png"]: shutil.copy("work/muse_zpdrift/figs/"+f,D+"/"+f)
shutil.copy("work/muse_zpdrift/tables.txt",D+"/tables.txt")
print("wrote",D+"/"+EID+".md",len(md))
print("sub_by",sub_by); print("unmeas top"); print(un[["prog","epoch","filt","det","amplitude_mag","median_n"]].to_string(index=False))
