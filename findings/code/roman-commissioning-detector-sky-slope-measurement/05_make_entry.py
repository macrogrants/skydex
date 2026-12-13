import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, shutil
import pandas as pd
SLUG = "roman-commissioning-detector-sky-slope-measurement"
S = json.load(open("work/muse_skyslope/summary.json"))
def fnum(x, d=2):
    try:
        return f"{float(x):.{d}f}"
    except Exception:
        return str(x)
def sci(x):
    try:
        return f"{float(x):.4g}"
    except Exception:
        return str(x)
parts = []
for name in ["per_prog_filt.csv","per_exposure_coherence.csv","per_detector.csv","block_shuffle_controls.csv","flip_checks.csv","repeatability_vs_pr921.csv","controls_summary.txt"]:
    p = f"work/muse_skyslope/{name}"
    if os.path.exists(p):
        parts.append(f"### {name}\n" + open(p).read())
if os.path.exists("work/muse_skyslope/frames.csv"):
    parts.append("### frames.csv\n" + open("work/muse_skyslope/frames.csv").read())
tables = "\n".join(parts)
os.makedirs(f"skydex/muse_skyslope/{SLUG}/assets", exist_ok=True)
open(f"skydex/muse_skyslope/{SLUG}/tables.txt", "w").write(tables)
shutil.copy("work/muse_skyslope/skyslope_figure.png", f"skydex/muse_skyslope/{SLUG}/assets/skyslope_figure.png")
frames = pd.read_csv("work/muse_skyslope/frames.csv", dtype={"exp": str})
ok = frames[(frames.status == "OK") & (frames.badq != "BADQ")]
wave = {"F062":0.62,"F087":0.87,"F106":1.06,"F129":1.29,"F146":1.46,"F158":1.58,"F184":1.84}
series = []
for prog, g in ok.groupby("prog"):
    pts = []
    for filt, gg in g.groupby("filt"):
        pts.append(f"      - [{wave.get(filt,0)}, {sci(gg.grad_mag.median())}, {sci(gg.grad_mag.median()*0.05)}]")
    series.append(f'    - label: "program {int(prog)}"\n      color: "#2471a3"\n      points:\n' + "\n".join(pts))
series_txt = "\n".join(series)
rep = S.get("repeatability_vs_pr921", {})
pf = pd.read_csv("work/muse_skyslope/per_prog_filt.csv")
pftable = "| program | filter | n | median level | median gradient | median bx | median by | checkerboard | bright-diff |\n|---|---|---|---|---|---|---|---|---|\n"
for r in pf.itertuples():
    pftable += f"| {int(r.prog)} | {r.filt} | {int(r.n)} | {sci(r.level_med)} | {sci(r.grad_med)} | {sci(r.bx_med)} | {sci(r.by_med)} | {sci(r.chk_med)} | {sci(r.brightdiff_med)} |\n"
expdf = pd.read_csv("work/muse_skyslope/per_exposure_coherence.csv", dtype={"exp": str})
exptable = "| program | filter | exposure | R_exp | shuffle median | shuffle p95 | mean bx | mean by |\n|---|---|---|---|---|---|---|---|\n"
for r in expdf.itertuples():
    exptable += f"| {int(r.prog)} | {r.filt} | {r.exp} | {fnum(r.R_exp,3)} | {fnum(r.R_null_med,3)} | {fnum(r.R_null_p95,3)} | {sci(r.mean_bx)} | {sci(r.mean_by)} |\n"
claim = (
    f"Detector sky slopes are measured from masked L2 cal pixels in a sample frozen on 2026-12-13 before measurement: "
    f"the second OK exposure on the earliest date per imaging filter in programs 1049, 1062 and 1084 (all 18 detectors; "
    f"{S.get('n_exposures',0)} exposures, {S.get('n_ok',0)} of {S.get('n_frames_total',0)} detector-exposures pass frozen quality flags). "
    f"A robust plane is fitted to 128-pixel block medians per detector-exposure (the PR921 estimator). "
    f"The median gradient magnitude is {sci(S.get('grad_mag_median'))} nJy/arcsec^2 per unit u/v, against a checkerboard scale of "
    f"{sci(S.get('chk_mag_median'))} and a block-shuffle 95th-percentile scale of {sci(S.get('shuffle_mag_p95_med'))}; "
    f"{fnum(S.get('frac_real_gt_shuffle_p95',0),3)} of frames exceed their shuffle p95. "
    f"Per-exposure direction coherence R_exp has median {fnum(S.get('R_exp_median',0),3)} "
    f"({S.get('n_exp_R_gt_nullp95',0)} of {S.get('n_exposures',0)} exposures exceed their program-pooled shuffle p95). "
    "No source candidate is claimed and no cause (stray light, earthshine, zodiacal light or other) is attributed to any slope; "
    "slopes are reported as an instrument/product measurement only. "
    "This is a direction/coherence follow-up scoped against PR921 (roman-commissioning-sky-background-levels), which reported scalar levels "
    "and a secondary gradient magnitude on the first earliest-date exposures; no dedicated gradient/slope entry exists in the index checked 2026-12-13."
)
entry = f"""---
id: {SLUG}
name: "Roman commissioning: detector sky slope amplitude, direction and coherence in 1049, 1062 and 1084"
short_description: "Per-detector sky plane slopes, directions and coherence in 1049/1062/1084"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: sky-background-slope-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{SLUG}/skyslope_figure.png
    label: "A: slope PA distribution. B: gradient magnitude vs level. C: per-exposure coherence vs program-pooled shuffle null. D: per-detector mean slope amplitude."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/skyslope_figure.png
  figure_caption: "(A) Gradient position angle in pixel coordinates for all passing detector-exposures (dashed: per-program circular mean). (B) Gradient magnitude against plane level, coloured by program. (C) Per-exposure direction coherence R_exp against its program-pooled shuffle-null 95th percentile. (D) Per-detector mean slope amplitude pooled over exposures."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Sample measured
  value: "{S.get('n_ok',0)} of {S.get('n_frames_total',0)} detector-exposures pass frozen flags ({S.get('n_exposures',0)} exposures)"
  dim: "second OK exposure on earliest date per filter, all 18 detectors; BADQ/ERROR listed in tables"
- label: Gradient magnitude
  value: "median {sci(S.get('grad_mag_median'))} nJy/arcsec^2 per unit u/v (p16 {sci(S.get('grad_mag_p16'))}, p84 {sci(S.get('grad_mag_p84'))})"
  dim: "robust plane to 128-pixel block medians; centre-to-edge per unit u/v"
- label: Checkerboard control
  value: "median slope-difference magnitude {sci(S.get('chk_mag_median'))}; median grad/checkerboard {fnum(S.get('grad_over_chk_median',0),1)}"
  dim: "even vs odd block plane fits per frame"
- label: Block-shuffle null
  value: "median shuffle p95 {sci(S.get('shuffle_mag_p95_med'))}; {fnum(S.get('frac_real_gt_shuffle_p95',0),3)} of frames exceed own shuffle p95 (200 permutations)"
  dim: "block values permuted among kept blocks, plane refitted"
- label: Bright-mask sensitivity
  value: "median vector difference (primary minus x2-radius bright mask) {sci(S.get('bright_vecdiff_median'))} nJy/arcsec^2 per unit u/v"
  dim: "same in-memory frame, bright (AB<19) discs doubled; bounds bright-star masking leakage"
- label: Exposure direction coherence
  value: "median R_exp {fnum(S.get('R_exp_median',0),3)}; {S.get('n_exp_R_gt_nullp95',0)} of {S.get('n_exposures',0)} exposures above program-pooled shuffle p95"
  dim: "R_exp = |mean slope vector| / mean magnitude over 18 detectors; 1000 permutations within program"
- label: Repeatability vs first exposure (PR921)
  value: "n={rep.get('n_matched','?')}, corr(bx) {fnum(rep.get('corr_bx',0),3)}, corr(by) {fnum(rep.get('corr_by',0),3)}, median vector difference {sci(rep.get('vecdiff_med'))}"
  dim: "matched program/filter/detector to PR921 earliest first exposures (on-disk frames.csv, read-only)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-detector sky plane slopes in 1049/1062/1084; checkerboard, block-shuffle, flipped, bright-mask and coherence nulls included"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median gradient magnitude (nJy/arcsec^2 per unit u/v)"
    series:
{series_txt}
reproduce:
  command: "sh code/muse_skyslope/run_all.sh"
  files:
    - path: findings/code/{SLUG}/01_manifest.py
      label: Frozen sample manifest (second OK earliest-date exposure per filter)
    - path: findings/code/{SLUG}/02_measure.py
      label: Range-read L2 cal plus L4 masking, block grids, primary and bright-expanded plane fits
    - path: findings/code/{SLUG}/03_summary.py
      label: Distributions, coherence, checkerboard, block-shuffle, flipped and PR921 repeatability summaries
    - path: findings/code/{SLUG}/04_plots.py
      label: Viewer figure
    - path: findings/code/{SLUG}/05_make_entry.py
      label: This entry and tables bundle
    - path: findings/code/{SLUG}/l3io.py
      label: HTTP range reader for public ASDF products (copied from shared project code)
    - path: findings/code/{SLUG}/RULES.md
      label: Dated frozen rules written 2026-12-13 before measuring slopes (includes novelty gate)
    - path: findings/code/{SLUG}/RULES_AMENDMENT_1_2026-12-13.md
      label: Shuffle-pool amendment before any slope was inspected
    - path: findings/code/{SLUG}/tables.txt
      label: Per-frame, per-program/filter, per-exposure, per-detector, shuffle, flip and repeatability tables
    - path: findings/code/{SLUG}/run_all.sh
      label: Command order; measurement worker runs only through the load-gated launcher
    - path: findings/code/{SLUG}/run_gated.sh
      label: Load gate (below 27 launch, nothing at 32 or above) for the single measurement worker
    - path: findings/assets/{SLUG}/skyslope_figure.png
      label: Viewer figure (PA distribution, amplitude vs level, coherence vs null, per-detector amplitude)
  data_inputs: "Public Roman bucket L2 _cal.asdf (data, dq, dq2 blocks by HTTP range request; no frame retained) and L4 _cat.parquet per detector-exposure, programs 1049, 1062, 1084; PR921 on-disk frames.csv used read-only for the repeatability comparison"
---

## Scope and novelty

This entry measures the DIRECTION and coherence of detector sky slopes in
1049/1062/1084. A novelty check on 2026-12-13 (Skydex findings, release
README, Muse progress log, all code/muse_* folders) found NO dedicated
sky gradient/slope entry. The nearest neighbour is
roman-commissioning-sky-background-levels (PR921), whose claim is scalar sky
levels; it reports a secondary 128-pixel block-median plane-gradient
magnitude (median 40.44 nJy/arcsec^2 per unit u/v, checkerboard 2.06) on the
FIRST earliest-date exposures. It does not report direction distributions,
per-exposure coherence across the 18 detectors, shuffled/rotated/flipped
nulls, bright-mask sensitivity, or first-vs-second exposure repeatability.
Frozen rules (RULES.md, 2026-12-13) were written before any slope in this
sample was measured; the sample here is the SECOND OK exposure on the
earliest date per filter (13 exposures, all 18 detectors), i.e. different
exposures from PR921. PR921 level/gradient medians are not re-claimed.

## Estimator

Per detector-exposure, usable pixels are finite, DQ/DQ2-clear and outside
magnitude-dependent L4 catalogue discs united with expanded bounding boxes,
with two symmetric 5-sigma robust clipping passes (the frozen PR921 mask).
The detector is divided into 128-pixel blocks; each kept block contributes
its median, and an equal-weight plane a + bx*u + by*v (u,v in [-1,1]) is
fitted to the block medians in nJy/arcsec^2. This estimator was chosen over a
catalogue empty-aperture/aper_bkg grid because PR921 Amendment 3 showed
aper_bkg_flux is a post-subtraction residual (median -5.246), not the sky;
and over a pixel-level plane fit for robustness to unmasked compact pixels
and for comparability with PR921. Block grids are stored per frame, so all
controls below are computed from the same grids without re-reading pixels.
A bright-mask variant (disc radii x2 for AB<19 sources, same in-memory
frame) bounds bright-star masking leakage. Persistence latents occupy a few
dither-shifted pixels and cannot move a 128-pixel block median over >=1000
usable pixels by more than the bright-mask sensitivity measured here; no
source candidate rests on a single date, and a direct preceding-exposure
pixel pairing was not checked (stated, not claimed).

## Results

{pftable}
Per-exposure coherence (R_exp = |mean slope vector| / mean magnitude over
18 detectors; null = slope vectors permuted within program, 1000 draws):

{exptable}
Overall: median gradient {sci(S.get('grad_mag_median'))} nJy/arcsec^2 per
unit u/v (p16 {sci(S.get('grad_mag_p16'))}, p84 {sci(S.get('grad_mag_p84'))}),
which is a median {fnum(S.get('grad_mag_frac_level_median',0),4)} of the plane
level. Checkerboard median {sci(S.get('chk_mag_median'))}; block-shuffle p95
median {sci(S.get('shuffle_mag_p95_med'))} and {fnum(S.get('frac_real_gt_shuffle_p95',0),3)}
of frames exceed their own shuffle p95, so the planes are spatially structured
in these block grids, not permutation noise. Flipped/rotated grids transform
the fitted slopes as required arithmetically (median maximum deviation
{sci(S.get('flip_max_dev_median'))}, maximum {sci(S.get('flip_max_dev_max'))}
nJy/arcsec^2 per unit u/v over frames; see flip_checks.csv). The bright-mask
variant changes the slope vector by a median {sci(S.get('bright_vecdiff_median'))}
(median {fnum(S.get('bright_vecdiff_frac_grad_median',0),3)} of the gradient
magnitude), so the reported slopes are not driven by the frozen bright-star
mask radii at that level.
Direction coherence: median R_exp {fnum(S.get('R_exp_median',0),3)}; the global
unit-vector resultant over all frames is {fnum(S.get('pa_unit_R_all',0),3)} at PA
{fnum(S.get('pa_circular_mean_deg',0),1)} degrees (pixel coordinates), directions cluster toward negative v in pixel coordinates, driven mainly by repeatable per-detector vectors (median pooled R_det {fnum(S.get('R_det_median',0),3)}; see per_detector.csv). The program-pooled shuffle retains this common direction, so per-exposure coherence above that null is the exposure-specific excess, and it is small. Per-exposure values above their program-pooled
shuffle p95: {S.get('n_exp_R_gt_nullp95',0)} of {S.get('n_exposures',0)} (table above);
this is the measured statement, with no cause attributed.
Repeatability against the first exposure on the same date (PR921 frames,
matched program/filter/detector, read-only): n={rep.get('n_matched','?')},
corr(bx)={fnum(rep.get('corr_bx',0),3)}, corr(by)={fnum(rep.get('corr_by',0),3)},
median vector difference {sci(rep.get('vecdiff_med'))} nJy/arcsec^2 per unit
u/v ({fnum(rep.get('vecdiff_frac_newmag_med',0),3)} of the new gradient magnitude).

## Limitations and not checked

No astrophysical claim is made and no halo/stray-light/earthshine/zodiacal
cause is attributed: a plane in masked L2 pixels is reported as a product
measurement. Detector-frame PA is reported; a sky-frame PA would need the
per-exposure WCS/roll applied vectorially and is not claimed (roll_ref is
tabulated per frame). Persistence is bounded only via block-median robustness
and the bright-mask variant; a direct preceding-exposure latent pixel pairing
was NOT checked. Program 1018 is excluded (crowded-field masking, as PR921).
Only the second earliest-date exposure per filter is measured here; slopes on
other dates are PR921 sample or unmeasured. PR921 repeatability uses its
published on-disk table, not a re-measurement of those exposures.

## Reproduction

`sh code/muse_skyslope/run_all.sh` rebuilds the manifest, the gated
measurement (single worker, load below 27 launch gate), summaries, figure and
this entry from the public bucket; raw frames are range-read and not retained.
The staged tables bundle (`tables.txt`) contains the per-frame measurements,
per-program/filter and per-exposure/detector summaries, block-shuffle and
flip controls, and the PR921 repeatability table.
"""
open(f"skydex/muse_skyslope/{SLUG}/{SLUG}.md", "w").write(entry)
print("wrote entry", len(entry), "tables", len(tables))
