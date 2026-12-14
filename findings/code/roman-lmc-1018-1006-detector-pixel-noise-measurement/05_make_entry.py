import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, shutil

W = "work/muse_lmcreadnoise"
SLUG = "roman-lmc-1018-1006-detector-pixel-noise-measurement"
DEST = f"skydex/muse_lmcreadnoise/{SLUG}"
os.makedirs(f"{DEST}/assets", exist_ok=True)

def fmt(x, nd=3):
    if x is None:
        return "nan"
    try:
        xf = float(x)
    except Exception:
        return "nan"
    if not np.isfinite(xf):
        return "nan"
    return f"{xf:.{nd}g}"

frames = pd.read_csv(f"{W}/frames.csv", dtype={"exp": str, "det": str})
good = frames[(frames["status"]=="OK") & (frames["badq"].fillna("")!="BADQ")].copy()
sample = pd.read_csv(f"{W}/sample.csv", dtype={"exp": str})
by_g = pd.read_csv(f"{W}/summary_by_prog_filter.csv")
controls = pd.read_csv(f"{W}/summary_controls.csv")
det_table = pd.read_csv(f"{W}/summary_per_detector.csv", dtype={"det": str})
det_epoch = pd.read_csv(f"{W}/summary_per_detector_epoch1018.csv", dtype={"det": str})
epoch_table = pd.read_csv(f"{W}/summary_epoch1018.csv")
epoch_ratios = pd.read_csv(f"{W}/summary_epoch1018_ratios.csv")
bands_summ = pd.read_csv(f"{W}/summary_bands.csv")
bands_prog = pd.read_csv(f"{W}/summary_bands_by_prog.csv")
scaling = pd.read_csv(f"{W}/summary_scaling.csv")
planted = pd.read_csv(f"{W}/planted.csv")
pilot = pd.read_csv(f"{W}/pilot_coverage.csv")
trend = pd.read_csv(f"{W}/summary_trend1018.csv")
try:
    anom = pd.read_csv(f"{W}/anomalies_frames_robustz5.csv", dtype={"exp": str, "det": str})
except Exception:
    anom = pd.DataFrame()

def cmap(label):
    r = controls[controls["control"]==label]
    return float(r.iloc[0]["median"]) if len(r) else np.nan

def gmed(col, df=None):
    df = good if df is None else df
    return float(np.median(pd.to_numeric(df[col], errors="coerce").dropna())) if len(df) else np.nan

prog_flt_lines = []
for _, r in by_g.iterrows():
    prog_flt_lines.append(f"- {int(r['prog'])} {r['filt']}: exptime {fmt(r['exptime_med'],4)} s, median level {fmt(r['median_sb_med'])}, sigma_hp {fmt(r['sigma_hp_sb_med'])}, sigma_hp_core {fmt(r['sigma_hp_core_sb_med'])}, rho_row {fmt(r['rho1_row_med'],4)}, rho_col {fmt(r['rho1_col_med'],4)} (nJy/arcsec^2 unless stated)")
prog_flt_block = "\n".join(prog_flt_lines)

cells = []
for name in ("readnoise_fig1.png", "readnoise_fig2.png"):
    src = f"{W}/{name}"; dst = f"{DEST}/assets/{name}"
    shutil.copyfile(src, dst)
    sz = os.path.getsize(dst)
    print(name, sz)
    assert sz <= 150000, f"figure over 150KB: {name} {sz}"

parts = []
parts.append("Detector pixel-noise census in the crowded LMC fields (muse_lmcreadnoise, programs 1018/1006 only; crowded adaptation of the muse_readnoise deep-field measurement, PR1084). Tables rebuilt by run_all.sh; the full per-frame table is frames.csv (selected columns below) and the full bands table is bands.csv (per-axis/band medians below); both are rebuildable by 02_measure.py.\n")
def add_section(title, df):
    parts.append(f"### {title}\n")
    parts.append(df.to_string(index=False))
    parts.append("\n")

add_section("coverage pilot (catalogue mask fractions only, no pixel values; run before RULES freeze)", pilot)
add_section("sample (exposure groups)", sample.groupby(["prog","filt","tier","exp","exptime"]).size().reset_index(name="ndet"))
fcols = ["prog","filt","tier","exp","det","exptime","median_sb","sigma_global_sb","sigma_hp_sb","sigma_hp_core_sb","sigma_blockmed_sb","rho1_row","rho1_col","rho1_row_core","rho2_row","sigma_diff1_row_sb","sigma_diff1_col_sb","sigma_diff1_row_core_sb","err_med_sb","varpois_sig_sb","implied_excess_sigma_sb","frac_base","frac_base_core","nblocks_kept","badq","status"]
fcols = [c for c in fcols if c in frames.columns]
add_section("frames (selected columns; full rebuild by 02_measure.py)", frames[fcols])
add_section("by program/filter", by_g)
add_section("tier split (1006 earliest/latest; 1018 epochA/epochB)", pd.read_csv(f"{W}/summary_tier_split.csv"))
add_section("1018 epoch stability pooled (E1)", epoch_table)
add_section("1018 epoch ratios epochB/epochA of pooled medians (E1)", epoch_ratios)
add_section("1018 per-detector epoch stability (E2 paired normalised; D1 epoch-label permutation)", det_epoch)
add_section("1018 within-epoch trend vs sampled-exposure order (D2, descriptive)", trend)
add_section("per detector pooled (within-exposure normalised, permutation null, coverage)", det_table)
add_section("bands summary pooled (row/col bands, ratio to frame sigma_hp)", bands_summ)
add_section("bands summary by program", bands_prog)
add_section("controls pooled (incl core rung)", controls)
add_section("scaling correlations over program/filter medians", scaling)
add_section("planted", planted)
add_section("frame anomalies robust-z>5", anom if len(anom) else pd.DataFrame({"note": ["none"]}))

tables_txt = "\n".join(parts)
open(f"{DEST}/tables.txt", "w").write(tables_txt)
print("tables bytes", len(tables_txt.encode()))
assert len(tables_txt.encode()) < 450000

def prow(case):
    s = planted[planted["case"]==case]
    return s.iloc[0] if len(s) else None
pw = prow("white300"); pc = prow("smoothed"); cw = prow("crowded_white300"); cs = prow("crowded_smoothed")
crit_i = bool(pw is not None and abs(pw["rho1_row"]) <= 0.05 and abs(pw["rho1_col"]) <= 0.05 and 0.9 <= pw["ratio_diff_row"] <= 1.1 and 0.9 <= pw["ratio_diff_col"] <= 1.1)
crit_ii = bool(pc is not None and pc["rho1_row"] > 0.25 and pc["rho1_col"] > 0.25 and pc["ratio_diff_row"] < 0.9 and pc["ratio_diff_col"] < 0.9 and abs(pc["shuf_rho1_row"]) <= 0.05 and abs(pc["shuf_rho1_col"]) <= 0.05)
crit_iii = bool(cw is not None and 0.8 <= cw["sigma_hp"]/300.0 <= 1.25 and abs(cw["rho1_row"]) <= 0.15 and abs(cw["rho1_col"]) <= 0.15 and cw["ratio_diff_row"] <= 1.1 and cw["ratio_diff_col"] <= 1.1)
crit_iv = bool(cs is not None and cs["rho1_row"] > 0.25 and cs["rho1_col"] > 0.25)
planted_all = crit_i and crit_ii and crit_iii and crit_iv
if planted_all:
    planted_sentence = "The planted test passes all four frozen criteria (white: rho near zero and pair ratio near 1; smoothed: rho above 0.25; crowded-white with 1500 injected stars: sigma recovered within the frozen 0.8-1.25 band and rho within 0.15; crowded-smoothed: rho above 0.25; planted section in tables.txt)."
else:
    planted_sentence = (f"The planted test does NOT pass all frozen criteria (white pass={crit_i}, smoothed pass={crit_ii}, crowded-white pass={crit_iii}, crowded-smoothed pass={crit_iv}; "
                        f"crowded-white planted sigma_hp={fmt(cw['sigma_hp'] if cw is not None else np.nan)} against input 300, rho_row={fmt(cw['rho1_row'] if cw is not None else np.nan,4)}, rho_col={fmt(cw['rho1_col'] if cw is not None else np.nan,4)}). "
                        "The LMC sigma and rho values are therefore reported as crowding-contaminated envelopes with the planted bias stated, and no crowding-clean correlation claim is made (planted section in tables.txt).")

anom_dets = det_table[det_table["anomalous"]==True]["det"].tolist() if "anomalous" in det_table.columns else []
anom_txt = (", ".join(anom_dets)) if anom_dets else "none under the frozen rule"
e2_dets = det_epoch[det_epoch["epoch_unstable_E2"]==True]["det"].tolist() if "epoch_unstable_E2" in det_epoch.columns else []
d1_dets = det_epoch[det_epoch["date_unstable_D1"]==True]["det"].tolist() if "date_unstable_D1" in det_epoch.columns else []
e2_txt = (", ".join(e2_dets)) if e2_dets else "none"
d1_txt = (", ".join(d1_dets)) if d1_dets else "none"
err_ratio = cmap("err_over_sigma_global")
err_verdict = "consistent with a common unit (ratio inside the frozen 0.8-1.25 band)" if np.isfinite(err_ratio) and 0.8 <= err_ratio <= 1.25 else "outside the frozen 0.8-1.25 band, so the err/var_poisson comparison is reported as unit-inconsistent and no read-noise decomposition is claimed from it"
scale_r = np.nan
sel = scaling[(scaling["y"]=="sigma_hp") & (scaling["x"]=="sqrt_level_over_exptime")]
if len(sel): scale_r = float(sel.iloc[0]["pearson_r"])
nbadq = int((frames["badq"].fillna("")=="BADQ").sum())
nerr = int((frames["status"]!="OK").sum())
nsample = len(sample)
nexp = sample.drop_duplicates(["prog","exp"]).shape[0]
core_ratio = cmap("sigma_hp_core_over_primary")
eratio_hp = float(epoch_ratios.iloc[0]["epochB_over_epochA_sigma_hp_sb_med"]) if len(epoch_ratios) and "epochB_over_epochA_sigma_hp_sb_med" in epoch_ratios.columns else np.nan
med_diff = float(np.median(det_epoch["norm_epochB_minus_epochA"])) if len(det_epoch) else np.nan
n_pos = int((det_epoch["norm_epochB_minus_epochA"]>0).sum()) if len(det_epoch) else 0
pilot_halo_lo = float(pilot["frac_masked_halo"].min()); pilot_halo_hi = float(pilot["frac_masked_halo"].max())
pilot_ncat_lo = int(pilot["ncat"].min()); pilot_ncat_hi = int(pilot["ncat"].max())

series_lines = []
fcolors = {"F062":"#d1495b","F087":"#e08214","F106":"#2ca25f","F129":"#257de0","F146":"#6a3d9a","F158":"#1b9e77","F184":"#b2182b","F213":"#386cb0"}
for _, r in by_g.iterrows():
    filt = str(r["filt"]); prog_i = int(r["prog"])
    series_lines.append(f"    - label: \"program {prog_i} filter {filt}\"")
    series_lines.append(f"      color: \"{fcolors.get(filt, '#333333')}\"")
    series_lines.append("      points:")
    series_lines.append(f"      - [{fmt(r['exptime_med'],6)}, {fmt(r['sigma_hp_sb_med'],6)}, {fmt(r['sigma_hp_sb_mad'],6)}]")
series_block = "\n".join(series_lines)

claim = (
    f"Pixel-scale noise covariance is measured in source-masked regions of Roman L2 cal exposures in the crowded LMC fields (programs 1018/1006 only; frozen sample of {nsample} detector-exposures in {nexp} exposures, {len(good)} pass frozen quality flags, {nbadq} BADQ, {nerr} errors; rules frozen 2026-12-14 in RULES.md before measurement). "
    f"Median 128-pixel block-detrended robust pixel sigma sigma_hp (primary pixel-halo mask) is {fmt(gmed('sigma_hp_sb'))} nJy/arcsec^2 over good frames, against a median core-only-mask sigma_hp of {fmt(gmed('sigma_hp_core_sb'))} (median core/primary ratio {fmt(core_ratio,4)}); median lag-1 Pearson correlation of block-detrended residuals is {fmt(gmed('rho1_row'),4)} along rows and {fmt(gmed('rho1_col'),4)} along columns, while the shuffled-pixel null median is {fmt(cmap('shuffle_rho'),4)} and the synthetic white null median is {fmt(cmap('synth_rho'),4)}. "
    f"For program 1018 (F146, 66.41188 s stare) the pooled epochB/epochA median sigma_hp ratio is {fmt(eratio_hp,4)}; per-detector within-exposure-normalised epoch medians differ by a median of {fmt(med_diff,4)} ({n_pos} of 18 positive), with detectors flagged epoch-unstable under the frozen 10% rule: {e2_txt}; date-unstable under the frozen epoch-permutation rule: {d1_txt}. "
    f"Per-detector within-exposure-normalised sigma_hp medians with mask coverage, row/column-band medians, per-program/filter scaling (group-median correlation of sigma_hp with sqrt(level/exptime) r={fmt(scale_r,4)} over {len(by_g)} program/filter groups), and a pipeline err/var_poisson comparison (median err / measured global sigma = {fmt(err_ratio,4)}; {err_verdict}) are tabulated. "
    f"Detectors flagged anomalous under the frozen pooled permutation rule: {anom_txt}. This is the crowded-field adaptation of the deep-field measurement in PR1084 (programs 1049/1062/1084, not re-measured here); the total pixel sigma is not equated with electronic read noise, no amplifier mapping is claimed (none is documented in the on-disk headers), per-detector differences are confounded by LMC crowding structure, and no astrophysical population claim is made."
)

md = f"""---
id: {SLUG}
name: "Roman commissioning: WFI detector pixel noise and lag-1 correlation in the crowded LMC fields 1018 and 1006"
short_description: "Crowded-field block-detrended pixel sigma, lag-1 correlation per detector in LMC 1018/1006, with 1018 epoch stability"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: detector-noise-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{SLUG}/readnoise_fig1.png
    label: "A: per-detector sigma_hp normalised within exposure, pooled over programs (median and MAD over frames; annotated points are flagged anomalous under the frozen rule). B: per-frame lag-1 rho along rows vs columns, coloured by filter and marked by program (squares 1018, circles 1006). C: median pipeline err vs measured global robust sigma (dashed grey is equality)."
  - src: findings/assets/{SLUG}/readnoise_fig2.png
    label: "A: 1018 epoch stability per detector (within-exposure-normalised sigma_hp median, epochA vs epochB; annotated points are flagged unstable under the frozen rules; grey line is equality). B-C: per-program/filter medians of sigma_hp and lag-1 rho_row (one point per program/filter group)."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/readnoise_fig1.png
  figure_caption: "A: per-detector within-exposure-normalised block-detrended pixel sigma. B: lag-1 correlation along rows vs columns per frame. C: pipeline err median against the measured whole-detector robust sigma. See tables.txt for numbers."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: Sample measured
  value: "{len(good)} detector-exposures used of {nsample} in the frozen sample ({nexp} exposures, programs 1018 and 1006)"
  dim: BADQ/ERROR frames excluded by frozen flags only; see tables.txt frames section
- label: Median block-detrended pixel sigma
  value: "{fmt(gmed('sigma_hp_sb'))} nJy/arcsec^2 primary halo mask ({fmt(gmed('sigma_hp_core_sb'))} core-only mask)"
  dim: median over good frames; 128-px block median subtracted per block; crowded adaptation in RULES.md
- label: Median lag-1 correlation
  value: "row {fmt(gmed('rho1_row'),4)}, col {fmt(gmed('rho1_col'),4)}; shuffle median {fmt(cmap('shuffle_rho'),4)}, synthetic-white median {fmt(cmap('synth_rho'),4)}"
  dim: Pearson on block-detrended neighbouring pairs, same block only
- label: 1018 epoch stability
  value: "pooled sigma_hp epochB/epochA ratio {fmt(eratio_hp,4)}; epoch-unstable detectors {e2_txt}; date-unstable {d1_txt}"
  dim: epochA 2026-11-17 vs epochB 2026-11-29/30, F146 66.41188 s; frozen E2/D1 rules in RULES.md
- label: Pipeline err check
  value: "median err / measured global sigma = {fmt(err_ratio,4)}"
  dim: err_med_sb and var_poisson medians over usable pixels; see limitations for the units verdict
- label: Anomalous detectors (frozen rule)
  value: "{anom_txt}"
  dim: deviation over 10% (within-exposure-normalised) and observed spread above the 99th percentile of the detector-label permutation null; crowding confounding stated
- label: Scaling with exposure time
  value: "group-median r(sigma_hp, sqrt(level/exptime)) = {fmt(scale_r,4)} over {len(by_g)} program/filter groups"
  dim: descriptive correlation only; no read+photon decomposition claimed from scaling alone
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Block-detrended pixel sigma per program/filter vs exposure time; per-detector, epoch, band and null tables in tables.txt"
  plot:
    mode: points
    x_label: "exposure time (s)"
    y_label: "median sigma_hp (nJy/arcsec^2)"
    series:
{series_block}
reproduce:
  command: "sh code/muse_lmcreadnoise/run_all.sh"
  files:
    - path: findings/code/{SLUG}/00_audit.py
      label: Schema-only audit of on-disk L2 arrays and headers for programs 1018 and 1006 (no pixel values read)
    - path: findings/code/{SLUG}/00_pilot_coverage.py
      label: Catalogue-only coverage pilot sizing the crowded-field mask before the rules freeze (no pixel values read, no noise statistic)
    - path: findings/code/{SLUG}/01_manifest.py
      label: Frozen sample manifest from the 1018 exposure index and the 1006 visit list
    - path: findings/code/{SLUG}/02_measure.py
      label: Range-read L2 cal (data, dq, dq2, err, var_poisson), crowded pixel-halo and core masks plus persistence discs, residual-clipping block-detrended and pair-difference estimators in both mask tiers, shuffle and synthetic controls, row/col bands (single gated worker)
    - path: findings/code/{SLUG}/03_planted.py
      label: Planted white, smoothed and crowded synthetic fields through the identical estimator
    - path: findings/code/{SLUG}/04_summary.py
      label: Per-detector, per-program/filter, band, 1018 epoch-stability and permutation summaries, scaling correlations, anomalies and figures
    - path: findings/code/{SLUG}/05_make_entry.py
      label: This entry, tables bundle and figure sizing checks
    - path: findings/code/{SLUG}/l3io.py
      label: HTTP range reader for public ASDF products (copied from the shared project code)
    - path: findings/code/{SLUG}/RULES.md
      label: Dated frozen rules written before any noise value was computed, including the crowded-field mask adaptation, pilot outcome, epoch-stability rules and planted criteria
    - path: findings/code/{SLUG}/RULES_AMENDMENT_1_2026-12-14.md
      label: Dated timing-mechanics amendment (1018 sampled exposures 5 to 3 per epoch) written from elapsed-time log lines only, before any aggregate, with the first 3 frames discarded
    - path: findings/code/{SLUG}/run_all.sh
      label: Command order; the measurement worker runs only through the load-gated launcher
    - path: findings/code/{SLUG}/run_gated.sh
      label: Load-gated launcher for the single measurement worker (wait at load 40 or above, never start at 48 or above)
    - path: findings/code/{SLUG}/tables.txt
      label: Pilot, sample, per-frame selected columns, per-program/filter, tier, 1018 epoch, per-detector, band, control, scaling, planted and anomaly tables
  data_inputs: "Public Roman bucket L2 _cal.asdf (data, dq, dq2, err, var_poisson blocks by HTTP range request; no frame retained on disk) and L4 _cat.parquet per detector-exposure, programs 1018 and 1006, including the preceding-exposure catalogue used only for the persistence mask"
---

# Roman commissioning: WFI detector pixel noise and lag-1 correlation in the crowded LMC fields 1018 and 1006

## What is measured

The noise covariance at pixel scales in source-masked regions of the
crowded LMC fields, per detector and per program: the 128-pixel
block-detrended robust pixel sigma, neighbouring-pixel (pair-difference)
sigma, and lag-1 (and lag-2, diagnostic) row and column correlations,
tabulated per detector, per row/column band, and per program/filter/
exposure-time group. Two mask tiers are reported on the same frames: a
primary pixel-halo mask adapted to crowding and a core-only sensitivity
mask. For program 1018 the per-detector estimators are compared between
its two F146 stare epochs 12 days apart (epoch stability). This is
distinct from muse_readnoise (PR1084, programs 1049/1062/1084 deep
fields, blank-sky masks; not re-measured here), from muse_skybg (scalar
sky levels), from muse_diffusebg (large-scale fluctuation power), and
from muse_lmcskyflat (large-scale post-plane sky-flat residual patterns
in the same programs; a mean-pattern observable, not pixel-scale
covariance). No novelty duplicate was found (novelty gate in RULES.md:
Skydex index, skydex_repo findings, gh PR titles searched 2026-12-14;
only PR1084 matches read-noise).

## Audit outcome and estimator choice (frozen in RULES.md)

On-disk L2 cal products retain data, dq, dq2, err and var_poisson at
4088x4088 per detector-exposure, plus amp33/border-reference arrays with
no documented amplifier mapping to the cal grid (schema audit in
00_audit.py, no pixel values read). The deep-field arcsec disc radii mask
100% of pixels on pilot LMC catalogues ({pilot_ncat_lo}-{pilot_ncat_hi}
source rows per detector in the pilot), so blank-sky masking is
impossible in these fields: the frozen adaptation masks catalogue cores
and pixel-scale halos (primary tier by magnitude; the pilot halo mask
masked {fmt(pilot_halo_lo,3)}-{fmt(pilot_halo_hi,3)} of pixels with about
100% of 128-px blocks at >=25% coverage, core sensitivity tier beside
it), plus the preceding-exposure persistence discs at pixel radii, and
replaces global raw clipping with clipping on 128-pixel block residuals
so crowding gradients are not clipped as if they were sources. Within
each exposure, block-median detrending and 1-pixel differencing cancel
large-scale structure without cross-exposure alignment; cross-exposure
same-sky differences are not used (1006 pointings differ between
exposures, and the 1018 epochs differ by a 12.8 deg roll change). Row and
column bands are spatial bands only; no per-amplifier statement is made.

## Method in brief (frozen 2026-12-14 in RULES.md)

- Sample: program 1018 F146 stare (66.41188 s, quality OK), epochs
  2026-11-17 and 2026-11-29/30, 3 sampled exposures per epoch (first,
  middle and last after dropping each epoch's first exposure; reduced
  from 5 by the dated timing-mechanics Amendment 1, before any
  aggregate), all 18 detectors;
  program 1006, 8 imaging filters, first exposure after dropping the
  first of each filter-date on the earliest (2026-11-09) and latest
  (2026-11-10) dates, 18 detectors earliest tier and a frozen
  6-detector subset latest tier ({nsample} detector-exposures in total).
  The 1006 visit list carries no quality flag (stated limitation).
- Masking (primary): finite, dq=dq2=0, catalogue bbox+1 and pixel-halo
  discs (40/25/15/9/5/3 px by magnitude), persistence discs (9 px for
  preceding m<17, 5 px for 17<=m<19), then two 5-sigma robust clipping
  passes on 128-px block residuals with block medians recomputed. Core
  tier: bbox+1 and 3-px discs for every catalogue source, same clipping
  path. Blocks kept at >=25% usable coverage and >=1000 usable pixels.
  Trails are not explicitly masked.
- Units: per-frame conversion_megajanskys to nJy/arcsec^2. err converted
  by the same factor, var_poisson by its square.
- Estimators: on the 3968x3968 trimmed grid, 128-px block medians are
  subtracted; sigma_hp is the robust sigma of the residuals; lag-1/2
  Pearson correlations and robust pair-difference sigmas use same-block
  neighbouring pairs; 8 row bands and 8 column bands repeat the lag-1
  estimators (primary tier). Pipeline comparison: median err, median
  var_poisson and the paired median (err^2 - var_poisson) over usable
  pixels.
- Controls in the same pass: shuffled-pixel null, synthetic white
  Gaussian field at the measured sigma_hp, detector-label permutation
  null (999 shuffles, summary stage), 1018 epoch-label permutation null
  per detector, tier/epoch splits, core-vs-primary mask rung, and the
  planted test (03_planted.py) run before the measurement worker.

## Results

Per-program/filter medians (full tables in tables.txt):

{prog_flt_block}

Pooled over good frames, the median lag-1 correlation is
{fmt(gmed('rho1_row'),4)} (rows) and
{fmt(gmed('rho1_col'),4)} (columns), against a
shuffled-pixel median of {fmt(cmap('shuffle_rho'),4)} and a synthetic-white median of
{fmt(cmap('synth_rho'),4)}; the synthetic-white pair-difference ratio recovers the input
sigma (see controls in tables.txt). The median core-only sigma_hp is
{fmt(gmed('sigma_hp_core_sb'))} nJy/arcsec^2 against {fmt(gmed('sigma_hp_sb'))} for the
primary halo mask (median ratio {fmt(core_ratio,4)}), so the mask rung is
tabulated per frame and per group rather than assumed negligible.
{planted_sentence} The measured lag-1 correlations (per-group medians
0.40-0.66) are far above the deep-field PR1084 values (0.04) at the same
estimator and above the planted crowded-white case (rho near zero), so
they are reported as crowding-contaminated envelopes: residual PSF-wing
flux beyond the halo radii and uncatalogued faint-star flux in nominally
masked pixels are correlated at lag 1 and dominate over any
pipeline-introduced correlation. The planted pass does not certify the
real field crowding-clean, because the planted stars are Gaussians of
sigma 0.9 px masked at radii keyed to their injected peaks, whereas the
real PSF wings and the uncatalogued faint population extend further.

Program 1018 epoch stability: the pooled median sigma_hp ratio
epochB/epochA is {fmt(eratio_hp,4)} (full pooled epoch table in
tables.txt). Per-detector within-exposure-normalised epoch medians differ
by a median of {fmt(med_diff,4)} across the 18 detectors ({n_pos}
positive): detectors flagged epoch-unstable under the frozen 10% paired
rule (E2): {e2_txt}; flagged date-unstable under the frozen epoch-label
permutation rule (D1): {d1_txt}. Within-epoch trends of the per-exposure
sigma_hp median against sampled-exposure order are tabulated descriptively
(D2 in tables.txt). The two epochs are the same pointing regime at a
12.8 deg different roll, so a detector-fixed noise property repeats in
detector coordinates while sky-fixed crowding structure rotates; the
normalised per-detector comparison is the frozen diagnostic, and the
absolute pooled ratio also carries any epoch change in sky level, which
is tabulated beside it.

Detectors flagged anomalous under the frozen pooled rule
(within-exposure normalised median deviating >10% and spread above the
permutation-null 99th percentile): {anom_txt}. These flags are
descriptive only: in the LMC each detector tile sits at a different
crowding level and each 1006 pointing places different sky on a detector,
so a flagged detector is not attributed to hardware. Frame-level
robust-z>5 anomalies within program/filter/tier groups are listed as
observed values in tables.txt, with per-detector mask coverage in the
per-detector table.

The pipeline comparison (median err / measured global sigma =
{fmt(err_ratio,4)}) is {err_verdict}. In these crowded fields the
measured global sigma is inflated by the residual source flux discussed
above, while the pipeline err model does not include uncatalogued-star
flux, so a ratio well below unity is expected under crowding and is not
interpreted as a unit error on its own; under the frozen verdict no
read-noise decomposition is claimed from it regardless. Implied excess
sigmas from err^2 - var_poisson are tabulated per frame regardless; they
are a pipeline-model comparison, not a direct electronic read-noise
measurement from pixels, and are reported only under the units verdict
above.

Scaling is reported descriptively: the group-median correlation of
sigma_hp with sqrt(level/exptime) is r = {fmt(scale_r,4)} over the
{len(by_g)} program/filter groups (exposure times here take only the
values 60.08694 s and 66.41188 s, so the leverage is mostly filter and
program contrast, not exposure time). Photon noise and unresolved-star
flux raise the masked-pixel sigma in surface-brightness units with the
same estimator, and LMC crowding varies by filter, pointing and tile, so
this correlation alone does not separate photon noise from read noise;
no decomposition is claimed from scaling alone.

## Limitations and not checked

- The total pixel sigma contains sky photon noise (and dark), flux from
  unresolved or uncatalogued faint stars and PSF wings beyond the frozen
  masks, and any read noise and pipeline-introduced correlation. It is
  not equated with electronic read noise anywhere in this entry.
- Blank sky does not exist in these fields at deep-field mask radii
  (pilot coverage in RULES.md and tables.txt: the PR1084 mask masks
  100% of pilot pixels): the primary mask leaves the least-crowded
  pixels and blocks at >=25% coverage, which selects against the densest
  tiles. Per-frame mask fractions, kept-block counts and per-detector
  coverage are tabulated so the selection can be audited, and the
  core-only tier bounds the mask choice on the same frames.
- Per-detector differences are confounded by LMC crowding structure and,
  in 1006, by different pointings per filter; no hardware attribution is
  made from them. The 1018 epoch comparison is within-detector paired,
  but the absolute pooled epoch ratio also reflects any sky-level change
  between epochs. With 3 sampled frames per detector per epoch (Amendment
  1), the D1 epoch-label permutation null is coarse (the observed
  labelling is frequently itself the most extreme of the 3-vs-3 labelings,
  so its 99th percentile equals the observed statistic for most
  detectors); the E2 paired normalised differences and the pooled E1
  medians are the primary epoch readouts, and D1 is reported for
  completeness with that resolution stated.
- No amplifier geometry is documented in the on-disk headers, so row and
  column bands are spatial diagnostics only. The amp33 and border
  reference-pixel arrays are inventoried in the audit but not measured.
- Cross-exposure difference imaging of the same sky at the same detector
  pixels was not used (1006 pointings differ; 1018 epochs differ in roll).
  The 1006 visit list has no quality flag, so no quality screen was
  applied there (the dropped-first guard of the frozen sample is the
  mechanical mitigation for first-exposure effects).
- Satellite trails are mitigated only by clipping and coverage cuts.
  The persistence mask covers preceding bright sources at pixel radii;
  in the 1018 stare the preceding exposure is the previous stare frame
  at essentially the same pointing.
- err and var_poisson are float16; quantization at the median level is
  small compared with the frame-to-frame spread but is not modelled.
- L3 coadd pixels were not re-measured; implications for coadd noise
  floors are limited to the L2 per-exposure covariance measured here.
- Programs beyond 1018/1006 were not measured (PR1084 and the wave-27/28
  sibling read-noise entries cover their own programs).
- No candidate source, and no astrophysical population, is claimed.

## Reproduction

`sh code/muse_lmcreadnoise/run_all.sh` rebuilds the manifest, planted test,
gated measurement, summaries, figures and this entry from the public
bucket; raw frames are read by range request and not retained. The
staged tables bundle contains the pilot, sample, per-frame selected
columns, and all summary tables; the full frames/bands tables are rebuilt
by 02_measure.py.
"""
open(f"{DEST}/{SLUG}.md", "w").write(md)
print("entry bytes", len(md.encode()))
print("short_description chars", len("Crowded-field block-detrended pixel sigma, lag-1 correlation per detector in LMC 1018/1006, with 1018 epoch stability"))
print("ENTRY_DONE")
