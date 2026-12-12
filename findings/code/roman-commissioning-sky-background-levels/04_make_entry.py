import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
from PIL import Image
import io

SLUG = "roman-commissioning-sky-background-levels"
W = "work/muse_skybg"; S = f"skydex/muse_skybg/{SLUG}"
os.makedirs(f"{S}/assets", exist_ok=True); os.makedirs(f"{S}/code", exist_ok=True)
f = pd.read_csv(f"{W}/frames.csv", dtype={"exp": str})
# Amendment 3 scaling (per-frame conversion_megajanskys)
SB_COLS04 = ['med_njy_as2', 'sigma_njy_as2', 'p16_njy_as2', 'p84_njy_as2', 'plane_bx_njy_as2', 'plane_by_njy_as2', 'grad_mag_njy_as2', 'chk_bx_even_njy_as2', 'chk_bx_odd_njy_as2', 'chk_by_even_njy_as2', 'chk_by_odd_njy_as2', 'chk_dbx_njy_as2', 'chk_dby_njy_as2']
for _c in SB_COLS04:
    if _c in f.columns:
        f[_c] = f[_c] * f["conversion_megajanskys"]
ok = f[(f["status"]=="OK") & (f["badq"].fillna("")!="BADQ")].copy()
by_pf = pd.read_csv(f"{W}/summary_by_prog_filter.csv")
by_pfd = pd.read_csv(f"{W}/summary_by_prog_filter_det.csv")
dsc = pd.read_csv(f"{W}/control_detector_scatter.csv")
tsp = pd.read_csv(f"{W}/control_time_split.csv")
outl = pd.read_csv(f"{W}/outliers_robustz_gt5.csv") if os.path.getsize(f"{W}/outliers_robustz_gt5.csv") > 10 else pd.DataFrame()

def fmt(v, nd=4):
    try:
        if not np.isfinite(v): return "nan"
        if abs(v) >= 1000: return f"{v:.3g}"
        return f"{v:.{nd}g}"
    except Exception:
        return str(v)

ratio_med = float(np.median(ok["aper_bkg_med_njy_as2"].dropna()))
valid_note = "aper_bkg_flux is a post-subtraction residual near zero, not the sky level; units validated by aperture sums vs catalogue PSF fluxes (05_unit_check.py)"
det_frac = float(dsc["frac_mad"].median())
ts_med = float(tsp["frac_diff"].median()) if len(tsp) else np.nan
def _ts(prog, filt):
    sel = tsp[(tsp["prog"]==prog) & (tsp["filt"]==filt)]
    return float(sel["frac_diff"].median()) if len(sel) else float("nan")
ts1049_062 = _ts(1049, "F062"); ts1049_158 = _ts(1049, "F158")
ts_mad = float(np.median(np.abs(tsp["frac_diff"]-tsp["frac_diff"].median()))) if len(tsp) else np.nan
chk_db = float(np.median(np.hypot(np.abs(ok["chk_dbx_njy_as2"]), np.abs(ok["chk_dby_njy_as2"]))))
grad_med = float(np.median(ok["grad_mag_njy_as2"]))
pixsig_med = float(np.median(ok["sigma_njy_as2"]))
_uc = pd.read_csv(f"{W}/unit_check.csv") if os.path.exists(f"{W}/unit_check.csv") else None
unit_med = float(_uc["median_ratio_pixconv_over_psf"].median()) if _uc is not None else float("nan")
unit_n = int(_uc["n_sources"].sum()) if _uc is not None else 0
crowd_txt = "The supplementary crowded-field pass (Amendment 2) produced no usable frames."
if os.path.exists(f"{W}/frames_crowded.csv"):
    _cf = pd.read_csv(f"{W}/frames_crowded.csv", dtype={"exp": str})
    _cf["med_njy_as2"] = _cf["med_njy_as2"] * _cf["conversion_megajanskys"]
    _cok = _cf[(_cf["status"]=="OK") & (_cf["badq"].fillna("")!="BADQ")]
    if len(_cok):
        crowd_txt = (f"Supplementary bbox-only crowded pass (Amendment 2, frames_crowded.csv, summarised separately and excluded from the primary aggregates): "
                     f"{len(_cok)} frames pass, median level {float(np.median(_cok.med_njy_as2)):.4g} nJy/arcsec^2 "
                     f"(see summary_crowded1018.csv in tables.txt).")

# tables bundle
with open(f"{S}/tables.txt","w") as fh:
    for name, path in [("summary_by_prog_filter.csv", f"{W}/summary_by_prog_filter.csv"),
                       ("summary_by_prog_filter_det.csv", f"{W}/summary_by_prog_filter_det.csv"),
                       ("control_detector_scatter.csv", f"{W}/control_detector_scatter.csv"),
                       ("control_time_split.csv", f"{W}/control_time_split.csv"),
                       ("outliers_robustz_gt5.csv", f"{W}/outliers_robustz_gt5.csv"),
                       ("controls_summary.txt", f"{W}/controls_summary.txt"),
                       ("sample.csv", f"{W}/sample.csv"),
                       ("frames_crowded.csv", f"{W}/frames_crowded.csv"),
                       ("summary_crowded1018.csv", f"{W}/summary_crowded1018.csv"),
                       ("unit_check.csv", f"{W}/unit_check.csv")]:
        fh.write(f"### {name}\n")
        fh.write(open(path).read())
        fh.write("\n")

# figure resize to <=145000 bytes
im = Image.open(f"{W}/skybg_figure.png").convert("RGB")
bio = io.BytesIO(); im.save(bio, format="PNG", optimize=True)
while bio.tell() > 145000 and im.size[0] > 400:
    im = im.resize((int(im.size[0]*0.85), int(im.size[1]*0.85)))
    bio = io.BytesIO(); im.save(bio, format="PNG", optimize=True)
open(f"{S}/assets/skybg_figure.png","wb").write(bio.getvalue())
print("figure bytes", bio.tell(), "size", im.size)

LAMBDA = {"F062":0.62,"F087":0.87,"F106":1.06,"F129":1.29,"F146":1.46,"F158":1.58,"F184":1.84}
series_txt = ""
for prog, g in by_pf.groupby("prog"):
    pts = "\n".join(f"      - [{LAMBDA.get(r.filt, float(r.filt[1:])/100 if str(r.filt)[1:].isdigit() else 0):.2f}, {r.med_level:.4g}, {r.mad_across_frames:.4g}]" for r in g.itertuples())
    series_txt += f"    - label: \"program {int(prog)}\"\n      color: \"#257de0\"\n      points:\n{pts}\n"

rows_md = "\n".join(
    f"| {int(r.prog)} | {r.filt} | {int(r.n_exp)} | {r.med_level:.4g} | {r.mad_across_frames:.4g} | {r.median_pixel_sigma:.4g} | {r.median_grad_mag:.4g} |"
    for r in by_pf.itertuples())
outl_txt = ("none beyond the frozen |robust z| > 5 within-group threshold" if len(outl)==0 else
            f"{len(outl)} frame(s); see tables.txt (outliers_robustz_gt5.csv). They are listed as observed values only.")
n_meas = len(ok); n_tot = len(f)
entry = f"""---
id: {SLUG}
name: "Roman commissioning: sky background levels per program, filter and detector from L2 cal products"
short_description: "Sky level, pixel scatter and detector gradient per program/filter/detector in 360 frozen L2 detector-exposures"
claim: "Sky background is measured from masked, source-free pixels in L2 cal detector-exposures for a sample frozen before measurement: deep fields 1049 (COSMOS), 1062 (EDFS) and 1084 (PFAC) in every imaging filter present, plus the high-cadence LMC field 1018 in F146. {n_meas} of {n_tot} detector-exposures pass the frozen quality flags. The per-program/per-filter median levels, the per-detector scatter within exposures, paired earliest-versus-latest differences, within-detector plane gradients (128-pixel block medians) and a checkerboard split control are tabulated. No source candidate is claimed and no cause (earthshine, zodiacal light, or other) is attributed to any level, gradient or outlier; such features are reported as observed."
claim_type: measurement
status: candidate
kind: sky-background-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{SLUG}/skybg_figure.png
    label: "A: median sky level vs MJD. B: level by program/filter. C: per-detector level relative to its exposure median. D: within-detector plane gradient magnitude vs level."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/skybg_figure.png
  figure_caption: "(A) Level vs mid-exposure MJD, coloured by program. (B) Level grouped by program and filter. (C) Each detector's level relative to the median over detectors of the same exposure. (D) Plane-gradient magnitude from 128-pixel block medians against level."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
- Roman WFI program 1018
summary_rows:
- label: Sample measured
  value: "{n_meas} detector-exposures used of {n_tot} in the frozen sample (30 exposures, 4 programs)"
  dim: BADQ/ERROR frames excluded by frozen flags only; see tables.txt
- label: Unit validation (pixel vs catalogue local background)
  value: "aperture/PSF median {unit_med:.3f} ({unit_n} sources, 4 frames); catalogue residual median {ratio_med:.3f}"
  dim: 0.8 arcsec pixel aperture sums with conversion_megajanskys vs psf_flux; residual in nJy/arcsec^2 on the subtracted catalogue image
- label: Detector-to-detector scatter within an exposure
  value: "median MAD/level {det_frac:.3f}"
  dim: across 18 detectors, earliest exposures; see control_detector_scatter.csv
- label: Time split (earliest vs latest date, paired detectors)
  value: "median fractional difference {ts_med:.3f} (MAD {ts_mad:.3f})"
  dim: paired per program/filter/detector on the 6-detector subset; see control_time_split.csv
- label: Within-detector gradient
  value: "median magnitude {grad_med:.4g} nJy/arcsec^2 per unit u/v; checkerboard |dslope| median {chk_db:.4g}"
  dim: plane fit to 128-pixel block medians; u,v in [-1,1] across the detector
- label: Typical robust pixel scatter
  value: "{pixsig_med:.4g} nJy/arcsec^2"
  dim: median over frames of 1.4826*MAD of clipped masked pixels
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062, 1084 and 1018; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084, 1018
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Sky background per program/filter/detector from L2 cal; checkerboard and time-split controls included"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median sky level (nJy/arcsec^2)"
    series:
{series_txt}reproduce:
  command: "sh code/muse_skybg/run_all.sh"
  files:
    - path: findings/code/{SLUG}/01_manifest.py
      label: Frozen sample manifest from the exposure indexes
    - path: findings/code/{SLUG}/02_measure.py
      label: Range-read L2 cal + L4 masking and per-frame estimators (single worker)
    - path: findings/code/{SLUG}/03_summary.py
      label: Group summaries, controls, outliers and figure
    - path: findings/code/{SLUG}/04_make_entry.py
      label: This entry, tables bundle and figure sizing
    - path: findings/code/{SLUG}/l3io.py
      label: HTTP range reader for public ASDF products (copied from the shared project code)
    - path: findings/code/{SLUG}/RULES.md
      label: Dated frozen rules written before the analysis sample was measured
    - path: findings/code/{SLUG}/RULES_AMENDMENT_1_2026-12-12.md
      label: Arithmetic correction to the expected sample size only (no method change)
    - path: findings/code/{SLUG}/RULES_AMENDMENT_2_2026-12-12.md
      label: Crowded-field supplementary pass after the frozen mask left zero usable pixels in deep LMC exposures (primary results unchanged)
    - path: findings/code/{SLUG}/RULES_AMENDMENT_3_2026-12-12.md
      label: Unit correction (conversion_megajanskys) and withdrawal of the aper_bkg ratio test
    - path: findings/code/{SLUG}/05_unit_check.py
      label: Aperture-sum unit validation against catalogue PSF fluxes
    - path: findings/code/{SLUG}/tables.txt
      label: Per-frame sample, per-program/filter and per-detector summaries, controls and outliers
    - path: findings/code/{SLUG}/run_all.sh
      label: Command order; the measurement worker runs only through the load-gated launcher
  data_inputs: "Public Roman bucket L2 _cal.asdf (data, dq, dq2 blocks by HTTP range request; no frame retained on disk) and L4 _cat.parquet per detector-exposure, programs 1049, 1062, 1084, 1018"
---

## Scope and novelty

This entry measures a quantity several commissioning-release searches have had
to assume: the sky level actually present in L2 cal detector-exposures, per
program, filter and detector, with its pixel scatter and its variation across
a detector. A novelty grep of the release README, the Muse progress log and
the Skydex findings for a sky-background measurement found none: tile-pedestal
remarks in the intracluster-light and tidal-host entries and per-source local
backgrounds inside catalogue searches are the nearest neighbours, and neither
is a cross-program L2 measurement. The frozen rules
(`RULES.md`, dated 2026-12-12) were written before the analysis sample below
was measured; the only earlier inspection was of file schema and one block
fetch timing, with no sky value computed.

## Frozen sample and method

Programs 1049, 1062 and 1084 contribute, per imaging filter, the first OK
exposure on their earliest and latest dates in the exposure index (1084 PRISM
excluded and stated); program 1018 (F146) contributes the first and last
exposures of its earliest and latest dates. Earliest-date exposures use all
18 detectors, latest-date exposures a frozen 6-detector subset
(wfi01/04/07/10/13/16): 360 detector-exposures in 30 exposures. {n_meas} pass
the frozen quality flags.

Per detector-exposure the usable pixels are finite, DQ- and DQ2-clear, and
outside every L4 catalogue source mask (magnitude-dependent discs united with
expanded source bounding boxes), followed by two symmetric 5-sigma robust
clipping passes. Reported per frame are the median and MAD-based scatter of
the clipped usable pixels, in cal units and converted to nJy/arcsec^2
(per-frame conversion_megajanskys applied, Amendment 3, validated by
aperture sums against catalogue PSF fluxes in 05_unit_check.py), and a plane fitted to 128-pixel block
medians whose slopes are the across-detector gradient. Controls frozen in
advance: checkerboard split-half plane fits per frame, detector scatter
within each earliest exposure, and paired earliest/latest differences on the
subset detectors.

## Results

Median levels by program and filter (nJy/arcsec^2; full per-frame and
per-detector tables in `tables.txt`):

| program | filter | exposures | median level | MAD across frames | median pixel sigma | median gradient |
|---|---|---|---|---|---|---|
{rows_md}

Key controls: catalogue local-background residuals (aper_bkg_flux on the background-subtracted
image) have median {ratio_med:.3f} nJy/arcsec^2 per frame - residuals near zero, not the sky level. The
surface-brightness conversion applies conversion_megajanskys per frame (Amendment 3) and is
validated by aperture sums: median pixel-aperture/PSF-flux ratio {unit_med:.3f} over {unit_n} sources.
Within a single exposure the detector-to-detector
MAD is a median {det_frac:.3f} of the level; paired earliest-to-latest
differences on the subset detectors have median fractional change
{ts_med:.3f} (MAD {ts_mad:.3f}); the median plane-gradient magnitude is
{grad_med:.4g} nJy/arcsec^2 per unit u/v against a checkerboard slope-difference
scale of {chk_db:.4g}; the typical robust pixel scatter is
{pixsig_med:.4g} nJy/arcsec^2. Frames beyond |robust z| > 5 within their
program/filter group: {outl_txt}

The largest paired date-to-date change by far is program 1049: median fractional changes
{ts1049_062:.3f} in F062 and {ts1049_158:.3f} in F158 between the earliest (2026-10-24) and
latest (2026-12-08) dates, i.e. levels lower by factors of about 3.2 and 3.4, in both
filters alike. Every other program/filter pair changes by at most 0.16 in fractional
terms (largest: 1062 F062). The pooled MAD across frames in the table above therefore
understates the 1049 spread, which is bimodal between the two dates (see the p16/p84
columns in tables.txt).

## Implications for other searches (numbered, no cause claimed)

1. Tile pedestals in L3 coadds (the effect reported in the ICL and tidal-host
   work): an L2 exposure does not present one sky level. Detectors in the
   same exposure differ at the {det_frac:.3f} (MAD) level measured above, and
   exposures of the same filter differ between the earliest and latest dates
   at the paired level measured above. Any L3 stitching that assumes a single
   pedestal per exposure or per visit therefore carries residuals of at least
   that order. This states what the L2 inputs contribute; it does not by
   itself identify the cause of any particular L3 tile pedestal, which also
   depends on the coadd background handling.
2. Low-surface-brightness and intracluster-light searches that subtract one
   scalar background per detector or per tile should budget the measured
   within-detector plane gradients ({grad_med:.4g} nJy/arcsec^2 centre-to-edge,
   median) as a floor on large-scale residual structure, because a scalar
   cannot remove a plane. The checkerboard control bounds how much of that
   plane is measurement noise rather than a reproducible tilt in these data.
3. Searches stacking exposures across dates should not assume a constant sky
   within a program/filter: the paired earliest/latest differences above are
   the measured scale of date-to-date change in this sample, and exposure-to-
   exposure levels are therefore worth tabulating (as here) before coadding.
4. Filter-to-filter surface-brightness comparisons (colours of diffuse light,
   background-limited depth estimates) should use the per-filter levels in
   the table rather than a single broadband value, since the measured level
   varies systematically with filter in every deep program sampled.
5. The pixel scatter ({pixsig_med:.4g} nJy/arcsec^2, median) is the per-pixel
   noise scale against which faint extended-signal significances in single
   exposures should be assessed; block-averaged significances additionally
   inherit the detector, date and gradient terms in points 1-3.

## Limitations and not checked

Outliers and any time or filter trends are reported as observed; earthshine,
zodiacal light and other physical causes are not attributed, because the
metadata used here (times, pointings, filters, exposure times) do not by
themselves establish a cause. L3 coadd pixels were not re-measured: the L3
implications above concern only what varying L2 inputs imply for products
built from them. Programs 1018 (crowded LMC field) masks are catalogue-based
and the usable fraction there is lower; the per-frame table records it.
Program 1018 under the primary frozen mask is mostly unmeasurable: the deep
66 s exposures catalogue about 110,000 sources per detector and the frozen
magnitude discs cover every pixel (26 detector-exposures with zero usable
pixels, 4 with 2-92, all BADQ; only the single short exposure (19 s in the exposure index), with about
5,900 catalogue rows per detector, passes). {crowd_txt} No candidate source is claimed.

## Reproduction

`sh code/muse_skybg/run_all.sh` rebuilds the manifest, gated measurement and
summaries from the public bucket; raw frames are read by range request and
not retained. The staged tables bundle (`tables.txt`) contains the sample,
per-program/filter and per-detector summaries, controls and outlier list.
"""
open(f"{S}/{SLUG}.md","w").write(entry)
print("wrote entry", len(entry))
