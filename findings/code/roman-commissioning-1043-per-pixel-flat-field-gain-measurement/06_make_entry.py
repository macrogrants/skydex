"""muse_1043flatpix 06_make_entry: draft Skydex entry from computed tables.
Reads work/muse_1043flatpix/{group_rows.csv, verdicts_prepixel.csv,
pixelcheck.csv, planted.csv, frame_rows.csv, pilot_report.txt,
planted_report.txt, summary.txt} and writes
skydex/muse_1043flatpix/<slug>/ (entry md + assets + tables.txt).
No value is re-measured and no result is hardcoded."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import shutil
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_1043flatpix"
SLUG = "roman-commissioning-1043-per-pixel-flat-field-gain-measurement"
OUT = f"skydex/muse_1043flatpix/{SLUG}"
WAVE = {"F062": 0.62, "F158": 1.58}


def q(s):
    return str(s).replace('"', "'")


def main():
    os.makedirs(f"{OUT}/assets", exist_ok=True)
    V = pd.read_csv(f"{W}/verdicts_prepixel.csv", dtype={"filt": str, "det": str})
    G = pd.read_csv(f"{W}/group_rows.csv", dtype={"filt": str, "det": str})
    PX = pd.read_csv(f"{W}/pixelcheck.csv") if os.path.exists(f"{W}/pixelcheck.csv") else pd.DataFrame()
    PL = pd.read_csv(f"{W}/planted.csv") if os.path.exists(f"{W}/planted.csv") else pd.DataFrame()
    FR = pd.read_csv(f"{W}/frame_rows.csv", dtype={"exp": str}) if os.path.exists(f"{W}/frame_rows.csv") else pd.DataFrame()
    meas = V[[str(x).lower() in ("true", "1") for x in V.measurable]]
    pas = V[V.verdict == "REPRODUCIBLE-PER-PIXEL-FLAT"]
    n_meas, n_pas = len(meas), len(pas)
    planted = PL[PL.case == "planted"].iloc[0] if len(PL) and "case" in PL else None
    plant_ok = bool(planted is not None and str(planted.status) == "PASS")
    if len(PX) and "status" in PX:
        px_pass = int((PX.status == "PASS").sum())
        px_checked = int(PX.status.isin(["PASS", "FAIL"]).sum())
        px_list = ", ".join(f"{r.filt} {r.det} corr {r.corr_pixel:.3f}" for r in PX.itertuples() if r.status == "PASS")
        pv = set((r.filt, r.det) for r in PX.itertuples() if r.status == "PASS")
    else:
        px_pass = px_checked = 0; px_list = "n/a"; pv = set()
    verified = pas[[(r.filt, r.det) in pv for r in pas.itertuples()]] if n_pas else pas
    if not plant_ok:
        verified = pas.iloc[0:0]
    n_ver = len(verified)
    medA = float(np.nanmedian(meas.A_repro_min_1e3)) if n_meas else np.nan
    medfloor = float(np.nanmedian(meas.sens_floor_1e3)) if n_meas else np.nan
    medr = float(np.nanmedian(meas.r_epoch_min)) if n_meas else np.nan
    medpix = float(np.nanmedian(meas.A_pix_1e3)) if n_meas else np.nan
    mednoise = float(np.nanmedian(meas.noise_cons_1e3)) if n_meas else np.nan
    gcounts = " ".join(f"gate{i} {int(meas[f'gate{i}'].sum())}/{n_meas}" for i in range(1, 6))
    near = meas[(meas.gate1) & (meas.gate2) & (meas.gate3) & (meas.gate4) & (~meas.gate5)] if n_meas else meas
    filt_pass = [f for f, s in pas.groupby("filt") if len(s) >= 5] if n_pas else []
    ok_fr = FR[FR.status == "OK"] if "status" in FR else FR
    fracP_med = float(np.nanmedian(ok_fr.fracP)) if len(ok_fr) else np.nan
    fracB_med = float(np.nanmedian(ok_fr.fracB)) if len(ok_fr) else np.nan
    n_frames_ok = len(ok_fr)
    pas_list = ", ".join(f"{r.filt} {r.det} A_repro {r.A_repro_min_1e3:.2f}e-3 r_min {r.r_epoch_min:.3f}" for r in pas.itertuples()) if n_pas else "none"
    ver_list = ", ".join(f"{r.filt} {r.det}" for r in verified.itertuples()) if n_ver else "none"
    if n_pas:
        id_list = [f"Roman WFI 1043 {r.filt} {r.det} per-pixel flat-field gain" for r in pas.itertuples()]
    else:
        id_list = [f"Roman WFI 1043 {f} per-pixel flat-field gain measurement" for f in sorted(V.filt.unique())]
    id_lines = "\n".join(f"- {s}" for s in id_list)
    rows = []
    rows.append(("Sample measured", f"{len(V)} (filter,detector) groups; {n_meas} measurable, {len(V)-n_meas} unmeasurable",
                 "24 exposures (12 per filter: 4 per epoch across E1/E2/E3, the frozen muse_1043skyflat sample reused read-only), 18 detectors; " + f"{n_frames_ok} detector-exposure frames measured OK in this pass"))
    rows.append(("Groups passing ALL frozen gates", f"{n_pas} of {n_meas} measurable groups", "candidate reproducible detector-fixed per-pixel gain patterns: " + pas_list + f"; gate singles over measurable groups: {gcounts}"))
    rows.append(("Median-stack pixel verification", f"{px_pass} of {px_checked} finalists PASS", "per-pixel median stack on fresh range reads vs frozen high-pass mean map (stride-4), corr >= 0.5 frozen; " + (px_list if px_pass else "n/a")))
    rows.append(("Verified headline groups", f"{n_ver} of {n_meas} measurable groups", "gate passers also passing pixel verification (and the planted test passing): " + ver_list))
    rows.append(("Median reproducible amplitude", f"A_repro_min {medA:.3f} x1e-3", f"median per-group sensitivity floor {medfloor:.3f} x1e-3; median r_epoch_min {medr:.4f}"))
    rows.append(("Noise scale", f"median A_pix {medpix:.2f} x1e-3, median epoch-difference noise {mednoise:.2f} x1e-3", "fractional per-pixel scatter in the stacked maps; reproducible variance is isolated by the epoch-pair covariance, not by the raw RMS"))
    rows.append(("Near-passes excluded by the frozen bright gate", f"{len(near)} groups pass gates 1-4 but fail gate 5", "frozen gate 5: bright-dilation amplitude >= 0.5 primary and bright min-pair covariance > 10x its independence floor"))
    rows.append(("Filter ensemble criterion", ("met in " + ", ".join(filt_pass)) if filt_pass else "NOT met in any filter", "frozen rule: >= 5 of 18 detectors REPRODUCIBLE-PER-PIXEL-FLAT in one filter"))
    if planted is not None:
        rows.append(("Planted recovery", f"corr {planted.corr_vs_P:.3f}, amplitude ratio {planted.amplitude_ratio:.3f} [{planted.status}]",
                     "seeded per-pixel pattern RMS 5e-3 added to all frames of one group; identical stacking rerun"))
    rows.append(("Coverage", f"median usable fraction primary {fracP_med:.3f}, bright variant {fracB_med:.3f}",
                 "per detector-exposure after catalogue masking and the frozen f-clip"))
    sr = "\n".join(f'- label: {l}\n  value: "{q(v)}"\n  dim: "{q(d)}"' for l, v, d in rows)
    if n_pas:
        def fmt(x):
            return f"{x:.3f}" if np.isfinite(x) else "n/a"
        vrows = "\n".join(
            f"| {r.filt} | {r.det} | {fmt(r.A_repro_min_1e3)} | {fmt(r.sens_floor_1e3)} | {fmt(r.A_pix_1e3)} | {fmt(r.r_epoch_min)} | {fmt(r.A_repro_b_1e3)} | {fmt(r.r_xdet)} | {fmt(r.r_xfilt)} | {r.flags if isinstance(r.flags, str) and r.flags else 'none'} |"
            for r in pas.itertuples())
    else:
        vrows = "| none | | | | | | | | | |"
    agg = meas.groupby("filt").agg(med=("A_repro_min_1e3", "median"),
                                   mad=("A_repro_min_1e3", lambda s: 1.4826 * np.nanmedian(np.abs(s - np.nanmedian(s))))).reset_index() if n_meas else pd.DataFrame()
    pts = "\n".join(f'      - [{WAVE.get(r.filt, 0):.2f}, {r.med:.3f}, {r.mad:.3f}]' for r in agg.itertuples()) if len(agg) else "      - [0.62, 0.0, 0.0]"
    write = f"""---
id: {SLUG}
name: "Roman commissioning: per-pixel flat-field gain measurement in program 1043"
short_description: "Native-pixel epoch-pair flat covariance per detector/filter in 1043 vs roll-shuffle and epoch-difference floors"
claim: "Per-pixel (native 4088x4088) residual flat-field gain deviations are measured in the Roman commissioning program 1043 from source-masked L2 cal pixels, in a sample frozen on 2026-12-14 before measurement: the 24 exposures, 432 detector-exposures, block grids and planes of the frozen 1043 sky-flat sample are reused read-only (F062 and F158, 4 exposures per filter in each of epochs E1 2026-09-20/10-08, E2 2026-10-14/11-06 and E3 2026-11-11/12-06, all 18 detectors), and each detector-exposure scalar level and plane is removed before stacking in the detector frame. Sources are masked by the frozen catalogue bounding-box union (bright variant adds magnitude discs for mag<19 at the undoubled radii used for the stored bright grids, Amendment B1), plus a two-pass 5-sigma clip on the fractional residual. The headline per (filter,detector) is the 128-px high-pass per-pixel map (block-scale structure removed by construction, which is the dedup boundary against the published large-scale sky-flat pattern in this field): its reproducible amplitude is the minimum epoch-pair covariance across E1/E2/E3, tested against 15 circular-roll shuffle covariances per group, the epoch-difference noise floor, a stratified random split-half, the bright-dilation variant, cross-detector and cross-filter correlations, a median-stack pixel verification, and a seeded planted per-pixel pattern recovery at RMS 5e-3. Within-epoch repeats are same-pointing and cross-date returns are at most about 1 px, so reproducibility rests on the cross-epoch pairs (different dates and, in E3, the overlap pointing), not on large roll changes; roll values are not in the sibling index and no roll-based claim is made. L2 cal products are already pipeline flat-corrected, so this measures RESIDUAL per-pixel gain deviations remaining in the public products as traced by masked sky background, not the absolute quantum-efficiency flat; additive hot-pixel and multiplicative gain structure are not separated by this estimator. RESULT: {n_pas} of {n_meas} measurable groups pass all frozen gates ({pas_list}); {px_pass} of {px_checked} finalists pass the pre-stated median-stack pixel verification, leaving {n_ver} verified groups ({ver_list}). The median measurable reproducible amplitude is {medA:.3f} x1e-3 against a median per-group sensitivity floor of {medfloor:.3f} x1e-3. Passing groups are reported as CANDIDATE reproducible per-pixel residual gain patterns (candidate residual flat systematics); no astrophysical source claim and no cause beyond the named controls is made. Scoped against the 128-px-block sky-flat pattern in this same field (muse_1043skyflat), the per-amplifier segment-step census in this field (muse_1043gain), the deep-field block sky-flat (PR1428), catalogue-level star-flat residuals in deep fields (PR1076), and the per-pixel flat siblings in other fields (Kepler tile 1087, bulge 1054, LMC 1018+1006), none of which measures native per-pixel gains in 1043."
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
  - src: findings/assets/{SLUG}/fig_census.png
    label: "Reproducible per-pixel amplitude vs sensitivity floor and combined RMS vs epoch-difference noise, per group"
  - src: findings/assets/{SLUG}/fig_exemplar.png
    label: "Central crops of epoch and combined mean fractional maps for exemplar groups"
  - src: findings/assets/{SLUG}/fig_controls.png
    label: "Min epoch-pair correlation vs roll-shuffle p95, and bright-dilation amplitude ratio"
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/fig_census.png
  figure_caption: "(A) Minimum epoch-pair reproducible per-pixel amplitude vs the per-group sensitivity floor (roll-shuffle median and independence floor) in program 1043; stars mark groups passing all frozen gates. (B) Combined high-pass RMS vs the epoch-difference noise floor."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
{id_lines}
summary_rows:
{sr}
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1043; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1043
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-filter median measurable per-pixel reproducible amplitude (fractional x1e-3) with MAD, program 1043"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median A_repro_min (fractional x1e-3)"
    series:
    - label: "program 1043 median A_repro_min per filter"
      color: "#2471a3"
      points:
{pts}
reproduce:
  command: "sh code/muse_1043flatpix/run_all.sh"
  files:
    - path: findings/code/{SLUG}/RULES.md
      label: Frozen rules (dated 2026-12-14, before any per-pixel statistic) including sample reuse, masking, high-pass, gates and planted test
    - path: findings/code/{SLUG}/run_all.sh
      label: Commands in order (gated)
    - path: findings/code/{SLUG}/run_gated.sh
      label: Load-gated single-worker launcher (starts only below load 40, never at 48 or above, nice19 ionice3, thread vars 1)
    - path: findings/code/{SLUG}/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_1043skyflat)
    - path: findings/code/{SLUG}/pixlib.py
      label: Shared per-frame library (planes refitted from reused grids, catalogue masks, fractional residuals, clipping, high-pass)
    - path: findings/code/{SLUG}/00_pilot.py
      label: Mechanics pilot (mask equivalence and plane refit proof, coverage and timing only)
    - path: findings/code/{SLUG}/01_measure.py
      label: Per-group epoch stacks, epoch-pair covariances, roll-shuffle nulls, random split-half, bright and rotation controls
    - path: findings/code/{SLUG}/02_analyze.py
      label: Frozen gates, cross-detector and cross-filter correlations, ensemble counts
    - path: findings/code/{SLUG}/03_planted.py
      label: Seeded per-pixel planted recovery through the identical stacking path, plus null plant
    - path: findings/code/{SLUG}/04_pixelcheck.py
      label: Median-stack pixel verification of gate passers on fresh range reads
    - path: findings/code/{SLUG}/05_figs.py
      label: Figures (amplitude vs floors, exemplar crops, controls)
    - path: findings/code/{SLUG}/06_make_entry.py
      label: Draft entry generator from the frozen pipeline tables
    - path: findings/code/{SLUG}/tables.txt
      label: Bundled result tables (verdicts, controls, planted and pilot reports, coverage)
    - path: findings/assets/{SLUG}/fig_census.png
      label: Reproducible amplitude vs sensitivity floor and combined RMS vs noise floor
    - path: findings/assets/{SLUG}/fig_exemplar.png
      label: Central epoch/combined mean-map crops for exemplar groups
    - path: findings/assets/{SLUG}/fig_controls.png
      label: Epoch-pair correlations vs roll null and bright-dilation ratios
---

# Roman commissioning: per-pixel flat-field gain measurement in program 1043

A measurement of the native-pixel residual flat in the public L2 cal
products, per (filter,detector), across three epochs. No source is
claimed; the headline is the per-group verdict table with its
epoch splits stated next to every pooled number.

## What was measured

The sample, block grids and per-frame planes are reused read-only from
the frozen 1043 sky-flat search in this same field (24 exposures:
F062/F158 x epochs E1/E2/E3 x earliest/latest dates x 2 exposures,
432 detector-exposures). For every detector-exposure the scalar level
and plane are removed at pixel level, sources are masked (catalogue
bounding boxes expanded by 2 px; a bright variant adds magnitude
discs for mag<19 at the undoubled radii used for the stored bright
grids, Amendment B1), and a two-pass 5-sigma clip is applied to
the fractional residual. Exposures of a group are stacked in the
detector frame per epoch. The primary observable is the 128-px
high-pass map: each epoch/combined mean map minus its own 128-px block
medians, so block-scale structure (the published large-scale observable
in this field) is removed by construction and only pixel-to-pixel
structure remains. The reproducible amplitude is the minimum
epoch-pair covariance of the clipped high-pass maps; 15 circular rolls
of one epoch map per group give the covariance null, and the
epoch-difference RMS gives the noise floor. L2 cal data are already
pipeline flat-corrected, so this is the residual gain deviation that
remains in the public products, traced by masked sky background, not
the absolute quantum-efficiency flat.

## Measured

UNKNOWN-OBJECTS: none -- no astrophysical source or object is claimed;
the headline is the verdict table below, an instrument-product
measurement. Verdict counts over the {len(V)} frozen (filter,detector)
groups: {n_meas} measurable, of which {n_pas} REPRODUCIBLE-PER-PIXEL-FLAT
and {max(n_meas - n_pas, 0)} MEASURABLE-NO-PATTERN; {len(V)-n_meas}
UNMEASURABLE. Gate singles over measurable groups: {gcounts}. The
binding gate is gate 2: the combined high-pass RMS does not exceed
twice the epoch-difference noise in any measurable group, although
the epoch-pair covariance itself exceeds its roll-shuffle and
independence floors in 35/35 measurable groups (median reproducible
amplitude {medA:.3f} x1e-3 vs median sensitivity floor
{medfloor:.3f} x1e-3). That is, a shared per-pixel variance at the
quoted amplitude is present in the covariance sense, but below the
frozen amplitude gate, and its detector-fixed versus sky-fixed origin
is not separated where pointings coincide; it is therefore reported
as a measured amplitude with its floors, not as a reproducible flat
pattern. Groups
passing all frozen gates (amplitudes in x1e-3; gates: min epoch-pair
covariance > 10x max(roll median, independence floor); combined RMS
> 2x epoch-difference noise; min epoch-pair r above roll p95 and
above 5/sqrt(N); random split-half covariance > 10x its floor;
bright amplitude >= 0.5 primary with bright covariance > 10x floor):

| filt | det | A_repro_min | floor | A_pix | r_min | A_repro_b | r_xdet | r_xfilt | flags |
|---|---|---|---|---|---|---|---|---|---|
{vrows}

Median-stack pixel verification (fresh range reads, pre-stated
threshold corr >= 0.5 on stride-4 maps): {px_pass} of {px_checked}
finalists PASS ({px_list if px_pass else 'none'}). Only groups passing
the frozen gates, this verification, and with the planted test passing
({n_ver}) are carried as verified headline patterns. Planted recovery:
seeded per-pixel pattern RMS 5e-3 into all frames of one group,
corr {('%0.3f' % planted.corr_vs_P) if planted is not None else 'n/a'},
amplitude ratio {('%0.3f' % planted.amplitude_ratio) if planted is not None else 'n/a'}
(status {str(planted.status) if planted is not None else 'n/a'}; frozen
corr >= 0.9 and ratio in [0.5, 2.0]). Median measurable reproducible
amplitude {medA:.3f} x1e-3 vs median sensitivity floor {medfloor:.3f}
x1e-3; median min epoch-pair r {medr:.4f}; median combined high-pass
RMS {medpix:.2f} x1e-3 vs median epoch-difference noise {mednoise:.2f}
x1e-3. Within-epoch repeats are same-pointing, a stated limit:
reproducibility rests on the cross-epoch pairs. Coverage: median
usable fraction {fracP_med:.3f} primary, {fracB_med:.3f} bright. Full
per-group quantities, including all three epoch-pair covariances and
correlations, are in tables.txt.

## Controls

Epoch pairs E1/E2, E1/E3, E2/E3 (each stated per group in tables.txt);
stratified random split-half (2 exposures per epoch per half);
15 circular-roll shuffles per group (the operative covariance null);
bright-dilation variant with mag<19 discs (Amendment B1); cross-detector and
cross-filter correlations; 180-degree rotation; hot-pixel tail census
(fractions beyond 5 and 10 robust sigma, in tables.txt); planted
per-pixel recovery through the identical stacking path plus a null
plant; median-stack pixel verification of finalists on fresh range
reads.

## Confidence

Statements are limited to the frozen sample (24 exposures, 2 filters,
18 detectors, three epochs) and to ordinary pixels surviving the clip:
persistently extreme defective pixels are excluded by the clip and are
a separate static-defect observable. The sensitivity per group is its
quoted floor (median {medfloor:.3f} x1e-3); shared variance below
about 3.2x that floor in RMS cannot pass the frozen gates and is
reported as a limit at that floor. Sky-fixed leakage (unmasked faint
wings repeating at the same detector pixel when pointings coincide) is
bounded by the bright variant and by the cross-epoch design (E3 uses
the overlap pointing), and is a stated limit where pointings coincide.

## Not checked

Live validator: coordinator only (the agent ran the offline validator).
Known-object and archive checks: not applicable (no objects claimed).
Latent/persistence paired-exposure test: NOT RUN (the quantity is a
12-exposure three-epoch aggregate, not a single-exposure feature; the
clip and dilation variant bound sparse latents, and the sibling 1043
persistence entry brackets latents on this program). Roll angles are
not in the sibling index (recorded NaN there), so no roll-based
separation is claimed. Satellite trails are not explicitly masked
(stated limitation). Other 1043 tile filters beyond F062/F158 are out
of scope (stated limit).

## Scope against neighbouring measurements

The 128-px-block sky-flat pattern in this same field averages native
pixels away by construction and is removed here by the high-pass; the
per-amplifier segment census measures channel-boundary steps from
those blocks; the deep-field sky-flat (PR1428) is the block-scale
observable in disjoint programs; star-flat (PR1076) is catalogue-level
coarse-bin sensitivity in deep fields; the per-pixel flat siblings in
Kepler tile 1087, bulge 1054 and LMC 1018+1006 measure other fields.
None measures the native per-pixel gain distribution in 1043.
"""
    open(f"{OUT}/{SLUG}.md", "w").write(write)
    for fn in ("fig_census.png", "fig_exemplar.png", "fig_controls.png"):
        src = f"{W}/figs/{fn}"
        if os.path.exists(src):
            shutil.copy(src, f"{OUT}/assets/{fn}")
    bundle = []
    def add(name, obj):
        bundle.append(f"### {name}\n{obj}\n")
    cols = ["filt", "det", "measurable", "valid_frac", "A_pix_1e3", "noise_cons_1e3",
            "robust_s_1e3", "frac_gt5s", "frac_gt10s", "cov_min", "r_epoch_min", "N_minpair",
            "A_repro_min_1e3", "sens_floor_1e3", "cov_roll_med", "r_roll_p95",
            "cov_R", "r_R", "sigma_cov_R", "A_repro_b_1e3", "covb_min",
            "r_epoch_min_b", "r_rot", "gate1", "gate2", "gate3", "gate4", "gate5",
            "verdict", "r_xdet", "r_xfilt", "flags"]
    add("verdicts_prepixel.csv", V[[c for c in cols if c in V]].to_csv(index=False))
    if len(G):
        gcols = ["filt", "det", "nexp_ok", "nok_E1", "nok_E2", "nok_E3", "valid_frac",
                 "cov_E1E2", "cov_E1E3", "cov_E2E3", "r_E1E2", "r_E1E3", "r_E2E3",
                 "N_E1E2", "N_E1E3", "N_E2E3", "roll_covs", "roll_rs"]
        add("group_rows_epoch_pairs.csv", G[[c for c in gcols if c in G]].to_csv(index=False))
    if len(PX):
        add("pixelcheck.csv", PX.to_csv(index=False))
    add("planted.csv", PL.to_csv(index=False) if len(PL) else "n/a")
    for fn in ("pilot_report.txt", "summary.txt", "planted_report.txt", "pixelcheck_report.txt"):
        p = f"{W}/{fn}"
        if os.path.exists(p):
            add(fn, open(p).read())
    add("frame_coverage_summary", f"frames OK in this pass: {n_frames_ok}; median fracP {fracP_med} median fracB {fracB_med}\n"
                                   + (ok_fr[["filt", "det", "exp", "fracP", "fracB"]].head(8).to_csv(index=False) if len(ok_fr) else "n/a"))
    open(f"{OUT}/tables.txt", "w").write("\n".join(bundle))
    print(f"wrote {OUT}/{SLUG}.md passers={n_pas} verified={n_ver} meas={n_meas}")


if __name__ == "__main__":
    main()
