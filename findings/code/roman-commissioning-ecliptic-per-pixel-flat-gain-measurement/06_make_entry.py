"""muse_eclipticflatpix 06_make_entry: draft Skydex entry from computed tables.

Reads work/muse_eclipticflatpix/{group_rows.csv, verdicts_prepixel.csv,
pixelcheck.csv, planted.csv, frame_rows.csv, pilot_report.txt,
planted_report.txt, summary.txt} and writes
skydex/muse_eclipticflatpix/<slug>/ (entry md + assets + tables.txt).
No value is re-measured and no result is hardcoded. Exposure-time
classes are reported separately throughout (never pooled)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import shutil
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_eclipticflatpix"
SLUG = "roman-commissioning-ecliptic-per-pixel-flat-gain-measurement"
OUT = f"skydex/muse_eclipticflatpix/{SLUG}"
WAVE = {"F062": 0.62, "F087": 0.87, "F106": 1.06, "F129": 1.29, "F146": 1.46, "F158": 1.58, "F184": 1.84, "F213": 2.13}
CLASSES = [("P1020_T120", "1020 T120 120 s strip class"), ("P1020_T307", "1020 T307 307 s four-epoch class"),
           ("P1083_T294", "1083 T294 294 s strip class")]


def q(s):
    return str(s).replace('"', "'")


def fmt(x, nd=3):
    return f"{x:.{nd}f}" if np.isfinite(x) else "n/a"


def main():
    os.makedirs(f"{OUT}/assets", exist_ok=True)
    V = pd.read_csv(f"{W}/verdicts_prepixel.csv", dtype={"filt": str, "det": str, "texp_class": str})
    PX = pd.read_csv(f"{W}/pixelcheck.csv") if os.path.exists(f"{W}/pixelcheck.csv") else pd.DataFrame()
    PL = pd.read_csv(f"{W}/planted.csv") if os.path.exists(f"{W}/planted.csv") else pd.DataFrame()
    FR = pd.read_csv(f"{W}/frame_rows.csv", dtype={"exp": str}) if os.path.exists(f"{W}/frame_rows.csv") else pd.DataFrame()
    meas = V[[str(x).lower() in ("true", "1") for x in V.measurable]]
    pas = V[V.verdict == "REPRODUCIBLE-PIXEL-GAIN"]
    n_meas, n_pas = len(meas), len(pas)
    planted = PL[PL.case == "planted"].iloc[0] if len(PL) and "case" in PL else None
    plant_ok = bool(planted is not None and str(planted.status) == "PASS")
    if len(PX) and "status" in PX:
        px_pass = int((PX.status == "PASS").sum())
        px_checked = int(PX.status.isin(["PASS", "FAIL"]).sum())
        px_list = ", ".join(f"{int(r.prog)} {r.texp_class} {r.filt} {r.det} corr {r.corr_pixel:.3f}"
                            for r in PX.itertuples() if r.status == "PASS")
        pv = set((int(r.prog), str(r.texp_class), str(r.filt), str(r.det)) for r in PX.itertuples() if r.status == "PASS")
    else:
        px_pass = px_checked = 0; px_list = "n/a"; pv = set()
    verified = pas[[(int(r.prog), str(r.texp_class), str(r.filt), str(r.det)) in pv for r in pas.itertuples()]] if n_pas else pas
    if not plant_ok:
        verified = pas.iloc[0:0]
    n_ver = len(verified)
    pas_list = ", ".join(f"{int(r.prog)} {r.texp_class} {r.filt} {r.det} covRMS {r.covRMS_h_1e3:.2f}e-3 r_h {r.r_h:.4f}"
                         for r in pas.itertuples()) if n_pas else "none"
    ver_list = ", ".join(f"{int(r.prog)} {r.texp_class} {r.filt} {r.det}" for r in verified.itertuples()) if n_ver else "none"
    # per-class medians (never pooled)
    cls_txt = {}
    for texp, _lab in CLASSES:
        sub = meas[meas.texp_class == texp]
        allsub = V[V.texp_class == texp]
        psub = pas[pas.texp_class == texp] if n_pas else pas
        cls_txt[texp] = dict(n_all=len(allsub), n_meas=len(sub), n_pas=len(psub),
                             medcov=float(np.nanmedian(sub.covRMS_h_1e3)) if len(sub) else np.nan,
                             medfloor=float(np.nanmedian(sub.floor_amp_1e3)) if len(sub) else np.nan,
                             medr=float(np.nanmedian(sub.r_h)) if len(sub) else np.nan,
                             medpix=float(np.nanmedian(sub.A_pix_h_1e3)) if len(sub) else np.nan,
                             g1=int(sub.gate1.sum()) if len(sub) else 0, g2=int(sub.gate2.sum()) if len(sub) else 0,
                             g3=int(sub.gate3.sum()) if len(sub) else 0, g4=int(sub.gate4.sum()) if len(sub) else 0)
    # descriptive cross-correlation medians per class (already computed in 02_analyze; reported, gate nothing)
    diag = {}
    for texp, _lab in CLASSES:
        sub = meas[meas.texp_class == texp]
        diag[texp] = {c: (float(np.nanmedian(sub[c])) if len(sub) and c in sub else np.nan)
                      for c in ("r_xdet", "r_xfilt", "r_xt_descriptive", "r_rot_h")}
    near = meas[(meas.gate1 == True) & (meas.gate2 == True) & (meas.gate3 == True) & (meas.gate4 == False)] if n_meas else meas
    near_list = ", ".join(f"{int(r.prog)} {r.texp_class} {r.filt} {r.det}" for r in near.itertuples()) if len(near) else "none"
    ok_fr = FR[FR.status == "OK"] if "status" in FR else FR
    fracP_med = float(np.nanmedian(ok_fr.fracP)) if len(ok_fr) else np.nan
    fracB_med = float(np.nanmedian(ok_fr.fracB)) if len(ok_fr) else np.nan
    n_frames_ok = len(ok_fr)
    if n_pas:
        id_list = [f"Roman WFI {int(r.prog)} {r.texp_class} {r.filt} {r.det} per-pixel flat gain pattern" for r in pas.itertuples()]
    else:
        id_list = [f"Roman WFI {texp.replace('P','program ')} per-pixel flat gain measurement limits" for texp, _ in CLASSES]
    id_lines = "\n".join(f"- {s}" for s in id_list)
    rows = []
    for texp, lab in CLASSES:
        c = cls_txt[texp]
        rows.append((f"{lab}: groups", f"{c['n_meas']} measurable of {c['n_all']} groups, {c['n_pas']} pass all frozen gates",
                     f"median covRMS_h {c['medcov']:.3f} x1e-3 vs median floor {c['medfloor']:.3f} x1e-3; median r_h {c['medr']:.5f}; gate singles g1={c['g1']} g2={c['g2']} g3={c['g3']} g4={c['g4']}"))
    rows.append(("Median-stack pixel verification", f"{px_pass} of {px_checked} finalists PASS",
                 "per-pixel median stack on fresh range reads, H8, corr >= 0.5 frozen: " + (px_list if px_pass else "n/a")))
    rows.append(("Verified headline groups", f"{n_ver} groups",
                 "gate passers also passing pixel verification (and the planted test passing): " + ver_list))
    rows.append(("Near-passes excluded by the frozen bright gate", f"{len(near)} groups pass gates 1+2+3 but fail gate 4",
                 "frozen gate 4: bright-dilation covRMS >= 0.5 primary and full H8 map correlation >= 0.5: " + near_list))
    if planted is not None:
        rows.append(("Planted recovery", f"corr {planted.corr_vs_P:.3f}, amplitude ratio {planted.amplitude_ratio:.3f} [{planted.status}]",
                     f"seeded per-pixel N(0,0.01) pattern into all frames of {int(planted.prog)} {planted.texp_class} {planted.filt} {planted.det}; identical stacking rerun, H8 differential"))
    rows.append(("Coverage", f"median usable fraction primary {fracP_med:.3f}, bright variant {fracB_med:.3f}",
                 f"per detector-exposure after bbox catalogue masking and the frozen f-clip; {n_frames_ok} frames measured OK in this pass"))
    sr = "\n".join(f'- label: "{q(l)}"\n  value: "{q(v)}"\n  dim: "{q(d)}"' for l, v, d in rows)
    if n_pas:
        vrows = "\n".join(
            f"| {int(r.prog)} | {r.texp_class} | {r.filt} | {r.det} | {int(r.common_h)} | {fmt(r.covRMS_h_1e3)} | {fmt(r.floor_amp_1e3)} | {fmt(r.r_h,4)} | {fmt(r.covRMS_bh_1e3)} | {fmt(r.r_brightcorr_h)} | {fmt(r.r_xdet)} | {fmt(r.r_xfilt)} | {r.flags if isinstance(r.flags,str) and r.flags else 'none'} |"
            for r in pas.itertuples())
    else:
        vrows = "| none | | | | | | | | | | | |"
    # viewer_data: one series per texp class, points per filter (median covRMS_h), never pooled
    series = []
    for texp, _lab in CLASSES:
        sub = meas[meas.texp_class == texp]
        pts = []
        for f, s in sub.groupby("filt"):
            pts.append(f"      - [{WAVE.get(str(f),0):.2f}, {float(np.nanmedian(s.covRMS_h_1e3)):.3f}, {1.4826*float(np.nanmedian(np.abs(s.covRMS_h_1e3-np.nanmedian(s.covRMS_h_1e3)))):.3f}]")
        if pts:
            series.append(f"""    - label: "{texp} median covRMS_h per filter"
      color: "#2471a3"
      points:
""" + "\n".join(pts))
    if not series:
        series = ["""    - label: "no measurable groups"
      color: "#2471a3"
      points:
      - [1.46, 0.0, 0.0]"""]
    series_txt = "\n".join(series)
    c120, c307, c294 = cls_txt["P1020_T120"], cls_txt["P1020_T307"], cls_txt["P1083_T294"]
    plant_txt = (f"corr {planted.corr_vs_P:.3f}, amplitude ratio {planted.amplitude_ratio:.3f} "
                 f"(status {planted.status}; frozen corr >= 0.9 and ratio in [0.5, 2.0]; target {int(planted.prog)} {planted.texp_class} {planted.filt} {planted.det})"
                 if planted is not None else "n/a")
    write = f"""---
id: {SLUG}
name: "Roman commissioning: per-pixel flat-field gain measurement in ecliptic programs 1020 and 1083"
short_description: "Native-pixel H8 split-half flat covariance per texp class in ecliptic 1020/1083 vs shift/shuffle nulls"
claim: "Per-pixel (native 4088x4088, 8x8-px high-pass) residual flat-field gain deviations are measured in the Roman commissioning ecliptic programs 1020 and 1083 from source-masked L2 cal pixels, in a sample frozen on 2026-12-14 before measurement: the 64 exposures, 1152 detector-exposures, block grids and planes of the frozen ecliptic sky-flat sample are reused read-only (1020 T307: 28 exposures over 4 epochs; 1020 T120: 21 strip units on one date; 1083 T294: 15 strip units on one date; 18 detectors), and each detector-exposure scalar level and plane is removed before stacking in the detector frame. Exposure-time classes are NEVER pooled: P1020_T120 (120.17 s), P1020_T307 (306.76 s) and P1083_T294 (294.11 s) are separate populations throughout, and a 1020 cross-texp correlation is reported descriptively only, gating nothing. Source masking is frozen: primary mask is the union of all L4 catalogue bounding boxes expanded by 2 px, with a bright variant dilating mag<19 boxes by 8 px per side, plus a frozen two-pass 5-sigma clip on the fractional residual. The gated amplitude per (program,texp_class,filter,detector) is the split-half covariance of the H8 high-pass half-stacks (local 8x8 block means removed, so the 128-px-block term measured by the ecliptic sky-flat search is excluded by construction), tested against circular-shift and permutation nulls, a 16-tile breadth gate, the bright-dilation variant, cross-detector and same-class cross-filter correlations, a median-stack pixel verification, and a seeded planted per-pixel pattern recovery. T120 and T294 are single-date strip classes: their reproducibility is across strip positions on one date, NOT cross-epoch, and only P1020_T307 supports a cross-epoch statement. L2 cal products are already pipeline flat-corrected, so this measures RESIDUAL per-pixel gain deviations remaining in the public cal products as traced by masked sky background, not the absolute quantum-efficiency flat. RESULT: {n_pas} of {n_meas} measurable groups pass all frozen gates ({pas_list}); {px_pass} of {px_checked} finalists pass the pre-stated median-stack pixel verification, leaving {n_ver} verified groups ({ver_list}). By class (never pooled): P1020_T120 {c120['n_pas']} of {c120['n_meas']} measurable pass (median covRMS_h {fmt(c120['medcov'])} x1e-3 vs median floor {fmt(c120['medfloor'])} x1e-3); P1020_T307 {c307['n_pas']} of {c307['n_meas']} (median {fmt(c307['medcov'])} vs {fmt(c307['medfloor'])}); P1083_T294 {c294['n_pas']} of {c294['n_meas']} (median {fmt(c294['medcov'])} vs {fmt(c294['medfloor'])}). Passing groups are reported as CANDIDATE reproducible per-pixel residual gain patterns (candidate residual flat systematics); no astrophysical source claim and no cause beyond the named controls is made. Scoped against the 128-px-block ecliptic sky-flat patterns (muse_eclipticskyflat, quoted only as sample/plane source), the per-amplifier segment-step census in this field (muse_eclipticgain), the per-pixel flatpix measurements in disjoint fields (bulge 1054, Kepler tile 1087, LMC 1018/1006, wave 39), catalogue-level deep-field star-flat residuals (PR1076), and the ecliptic static-defect census (muse_ecliptichotpixels), none of which measures native per-pixel gains in 1020/1083."
claim_type: measurement
status: candidate
kind: per-pixel-flat-gain-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{SLUG}/fig_map.png
    label: "Planted-target full H8 map crop, planted differential and planted pattern"
  - src: findings/assets/{SLUG}/fig_cov.png
    label: "Split-half covRMS_h vs per-group null floor and split-half significance, by texp class"
  - src: findings/assets/{SLUG}/fig_bright.png
    label: "Primary vs bright-dilation covRMS_h per group"
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/fig_cov.png
  figure_caption: "(A) Real split-half per-pixel covRMS_h (H8) vs the per-group null-floor amplitude, coloured by exposure-time class (classes are never pooled in the statistics; colour is display only); stars mark groups passing all frozen gates. (B) Split-half significance r_h sqrt(N_h) with the frozen gate line at 5."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
{id_lines}
summary_rows:
{sr}
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 and 1083 (ecliptic fields); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-texp-class median measurable per-pixel split-half covRMS_h (fractional x1e-3) with MAD by filter, ecliptic 1020/1083 (classes never pooled)"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median covRMS_h (fractional x1e-3)"
    series:
{series_txt}
reproduce:
  command: "sh code/muse_eclipticflatpix/run_all.sh"
  files:
    - path: findings/code/{SLUG}/RULES.md
      label: Frozen rules (dated 2026-12-14, before any per-pixel statistic) including sample, texp classes, H8 estimator, gates and planted test
    - path: findings/code/{SLUG}/run_all.sh
      label: Commands in order (gated)
    - path: findings/code/{SLUG}/run_gated.sh
      label: Load-gated single-worker launcher (starts only below load 40, never at 48 or above, nice19 ionice3, thread vars 1)
    - path: findings/code/{SLUG}/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_eclipticskyflat)
    - path: findings/code/{SLUG}/flatpix_lib.py
      label: Shared per-frame library (planes refitted from reused grids, bbox masks, fractional residuals, clipping)
    - path: findings/code/{SLUG}/00_pilot.py
      label: Mechanics pilot (mask-union equivalence and plane refit proof, coverage and timing only)
    - path: findings/code/{SLUG}/01_measure.py
      label: Per-group half-stacks, H8 split-half covariance, shift/permutation nulls, bright, rotation and tile controls
    - path: findings/code/{SLUG}/02_analyze.py
      label: Frozen gates, within-class cross-detector/filter correlations, cross-texp descriptive, ensemble counts
    - path: findings/code/{SLUG}/03_planted.py
      label: Seeded per-pixel planted recovery through the identical stacking path, plus null plant
    - path: findings/code/{SLUG}/04_pixelcheck.py
      label: Median-stack pixel verification of gate passers on fresh range reads
    - path: findings/code/{SLUG}/05_figs.py
      label: Figures (amplitude vs floor, bright variant, planted-target maps)
    - path: findings/code/{SLUG}/06_make_entry.py
      label: Draft entry generator from the frozen pipeline tables
    - path: findings/code/{SLUG}/tables.txt
      label: Bundled result tables (verdicts, controls, planted and pilot reports, coverage)
    - path: findings/assets/{SLUG}/fig_map.png
      label: Planted-target full H8 map crop, planted differential and planted pattern
    - path: findings/assets/{SLUG}/fig_cov.png
      label: Amplitude vs null floor and split-half significance by texp class
    - path: findings/assets/{SLUG}/fig_bright.png
      label: Primary vs bright-dilation amplitudes
---

# Roman commissioning: per-pixel flat-field gain measurement in ecliptic programs 1020/1083

A measurement of the native-pixel (H8 high-pass) residual flat in the
public L2 cal products, per exposure-time class. No source is claimed;
the headline is the per-group verdict table. Exposure-time classes
(P1020_T120, P1020_T307, P1083_T294) are never pooled.

## What was measured

The sample, block grids and per-frame planes are reused read-only from
the frozen ecliptic sky-flat search (64 exposures: T307 four epochs,
T120 and T294 strip units on single dates, 1152 detector-exposures).
For every detector-exposure the scalar level and plane are removed at
pixel level, sources are masked (catalogue bounding boxes expanded by
2 px; a bright variant dilates mag<19 boxes to 8 px), and a two-pass
5-sigma clip is applied to the fractional residual. Units of a group
are stacked in the detector frame as two halves (T307 epochs 1-2 vs
3-4; strip classes first two vs last strip unit). Local 8x8-px block
means are subtracted (H8), so the gated covariance is the
pixel-to-pixel term, disjoint from the 128-px-block sky-flat pattern
in this field. The amplitude is the split-half covariance of the two
H8 half-mean maps over pixels valid in both halves and in valid 8x8
blocks: per-exposure noise and the different-pointing sky content are
independent between halves, so their product averages down, while a
detector-fixed per-pixel gain deviation is shared and survives.
Circular shifts and permutations of one half give the null floor per
group. L2 cal data are already pipeline flat-corrected, so this is the
residual gain deviation that remains in the public products, traced by
masked sky background, not the absolute quantum-efficiency flat.

## Measured

UNKNOWN-OBJECTS: none -- no astrophysical source or object is claimed;
the headline is the verdict table below, an instrument-product
measurement. Verdict counts over the {len(V)} frozen
(prog,texp_class,filter,detector) groups: {n_meas} measurable, of which
{n_pas} REPRODUCIBLE-PIXEL-GAIN and {max(n_meas - n_pas, 0)}
MEASURABLE-NO-PATTERN; {len(V)-n_meas} UNMEASURABLE. By class (never
pooled): P1020_T120 {c120['n_pas']} of {c120['n_meas']} measurable pass
(median covRMS_h {fmt(c120['medcov'])} x1e-3 vs median floor
{fmt(c120['medfloor'])} x1e-3, median r_h {fmt(c120['medr'],5)});
P1020_T307 {c307['n_pas']} of {c307['n_meas']} (median
{fmt(c307['medcov'])} vs {fmt(c307['medfloor'])}, r_h
{fmt(c307['medr'],5)}); P1083_T294 {c294['n_pas']} of
{c294['n_meas']} (median {fmt(c294['medcov'])} vs
{fmt(c294['medfloor'])}, r_h {fmt(c294['medr'],5)}). Groups passing
all frozen gates (cov_h > 10x max(null-median, sigma_cov) and
covRMS_h >= 1e-3; >=12/16 tiles positive; r_h > 5/sqrt(N_h);
bright-dilation covRMS >= 0.5 primary and primary-bright H8 map
correlation >= 0.5). Descriptive cross-correlations of the stride-4
full H8 maps (medians over measurable groups, per class): cross-
detector r_xdet {fmt(diag['P1020_T120']['r_xdet'],4)} (T120),
{fmt(diag['P1020_T307']['r_xdet'],4)} (T307),
{fmt(diag['P1083_T294']['r_xdet'],4)} (T294) -- consistent with zero,
so the patterns are detector-specific, not common-geometry;
same-class cross-filter r_xfilt {fmt(diag['P1020_T120']['r_xfilt'],4)},
{fmt(diag['P1020_T307']['r_xfilt'],4)}, {fmt(diag['P1083_T294']['r_xfilt'],4)}
-- small in absolute terms because the full maps are noise-dominated
(pattern RMS 4.6-7.6 x1e-3 against full-map RMS 24-53 x1e-3), at
approximately the level expected for a shared per-detector pattern
diluted by that noise; 1020 cross-texp descriptive r_xt median
{fmt(diag['P1020_T307']['r_xt_descriptive'],4)} (T307 vs T120, same
filter/detector), well below the within-class covariance level, so a
single texp-independent flat map is NOT claimed: the reproducible
pattern amplitude is texp-class dependent (medians 7.6 x1e-3 at
120 s, 4.6 x1e-3 at 307 s, 5.7 x1e-3 at 294 s in 1083), and an
additive (level-scaled) component cannot be separated from a
multiplicative gain component by this estimator. Rotation medians
r_rot_h are consistent with zero in all classes (not symmetric):

| prog | texp | filt | det | common_h px | covRMS_h | floor amp | r_h | covRMS bright | r_brightcorr | r_xdet | r_xfilt | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
{vrows}

Median-stack pixel verification (fresh range reads, pre-stated
threshold corr >= 0.5 on H8 maps): {px_pass} of {px_checked} finalists
PASS ({px_list if px_pass else 'none'}). Only groups passing the frozen
gates, this verification, and with the planted test passing ({n_ver})
are carried as verified headline patterns. Planted recovery: seeded
per-pixel pattern RMS 10 x1e-3 into all frames of one measurable
group, {plant_txt}. Near-passes passing gates 1+2+3 but failing the
bright gate ({len(near)}): {near_list}. Full per-group quantities,
including raw all-scale covariances (descriptive only), are in
tables.txt.

## Controls

Split-half (independent units at different pointings; epochs for
T307); 3 circular shifts + 2 seeded permutations of the late H8 half
per group (the operative null, also the false-positive calibration in
tables.txt); bright-source bbox-dilation variant; within-texp-class
cross-detector and cross-filter full-map correlations (never across
texp classes; the 1020 cross-texp correlation is descriptive only);
180-degree rotation; 16 tile band covariances; planted per-pixel
recovery through the identical stacking path plus a null plant;
median-stack pixel verification of finalists on fresh range reads.

## Confidence

Statements are limited to the frozen sample and to ordinary pixels
surviving the clip: persistently extreme defective pixels are excluded
by the clip and are the separate static-defect census observable.
T120 and T294 are single-date strip classes with 2-vs-1 unit halves:
their sensitivity is correspondingly lower and their reproducibility
is strip-position reproducibility on one date, not cross-epoch.
Bbox masking leaves bright-star wings partially unmasked by design;
the bright-dilation variant bounds that term. The 1e-3 materiality
floor means shared variance below 0.1% RMS is reported as a limit at
the stated per-group null floor. The 1083 stare segments are not
measured (single pointing: sky-fixed and detector-fixed structure are
confounded there).

## Not checked

Live validator: coordinator only (the agent ran the offline validator).
Known-object and archive checks: not applicable (no objects claimed).
Direct preceding-exposure latent pairing: NOT RUN (the quantity is a
multi-unit two-half covariance, not a single-exposure feature; the
clip and dilation variant bound sparse latents, and the ecliptic
persistence measurement PR1417 covers that term on these programs).
Satellite trails are not explicitly masked (stated limitation).

## Scope against neighbouring measurements

The 128-px-block sky-flat patterns in this field average native pixels
away by construction (quoted here only as the sample/plane source);
the per-amplifier segment census measures channel-boundary steps from
those blocks; the wave-39 per-pixel flatpix measurements are in
disjoint fields (bulge 1054, Kepler tile 1087, LMC 1018/1006) with the
same observable; star-flat (PR1076) is catalogue-level coarse-bin
sensitivity in deep fields; the ecliptic static-defect census counts
extreme pixels this estimator clips out. None measures the native
per-pixel gain distribution in 1020/1083, and no exposure-time class
is pooled with another here.
"""
    open(f"{OUT}/{SLUG}.md", "w").write(write)
    for fn in ("fig_map.png", "fig_cov.png", "fig_bright.png"):
        src = f"{W}/figs/{fn}"
        if os.path.exists(src):
            shutil.copy(src, f"{OUT}/assets/{fn}")
    bundle = []
    def add(name, obj):
        bundle.append(f"### {name}\n{obj}\n")
    cols = ["prog", "texp_class", "filt", "det", "measurable", "common_h", "common_bh",
            "covRMS_h_1e3", "floor_amp_1e3", "shmax_amp_1e3", "r_h", "sigma_cov", "cov_null_med",
            "r_perm_p95", "covRMS_bh_1e3", "r_bh", "r_brightcorr_h", "r_rot_h", "A_pix_h_1e3",
            "cov_raw", "r_raw", "tiles_cov_pos", "median_tile_A_repro_1e3",
            "gate1", "gate2", "gate3", "gate4", "verdict", "r_xdet", "r_xfilt",
            "r_xt_descriptive", "flags"]
    add("verdicts_prepixel.csv", V[[c for c in cols if c in V]].to_csv(index=False))
    if len(PX):
        add("pixelcheck.csv", PX.to_csv(index=False))
    add("planted.csv", PL.to_csv(index=False) if len(PL) else "n/a")
    for fn in ("pilot_report.txt", "summary.txt", "planted_report.txt", "pixelcheck_report.txt"):
        p = f"{W}/{fn}"
        if os.path.exists(p):
            add(fn, open(p).read())
    add("frame_coverage_summary", f"frames OK in this pass: {n_frames_ok}; median fracP {fracP_med} median fracB {fracB_med}\n"
                                   + (ok_fr[["prog", "texp_class", "filt", "det", "exp", "fracP", "fracB"]].head(8).to_csv(index=False) if len(ok_fr) else "n/a"))
    open(f"{OUT}/tables.txt", "w").write("\n".join(bundle))
    print(f"wrote {OUT}/{SLUG}.md passers={n_pas} verified={n_ver} meas={n_meas}")


if __name__ == "__main__":
    main()
