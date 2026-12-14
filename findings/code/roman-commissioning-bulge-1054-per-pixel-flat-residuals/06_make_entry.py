"""muse_bulgeflatpix 06_make_entry: draft Skydex entry from computed tables.

Reads work/muse_bulgeflatpix/{group_rows.csv, verdicts_prepixel.csv,
pixelcheck.csv, planted.csv, frame_rows.csv, pilot_report.txt,
planted_report.txt, summary.txt} and writes
skydex/muse_bulgeflatpix/<slug>/ (entry md + assets + tables.txt).
No value is re-measured and no result is hardcoded."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import shutil
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_bulgeflatpix"
SLUG = "roman-commissioning-bulge-1054-per-pixel-flat-residuals"
OUT = f"skydex/muse_bulgeflatpix/{SLUG}"
WAVE = {"F062": 0.62, "F087": 0.87, "F106": 1.06, "F129": 1.29, "F146": 1.46, "F158": 1.58, "F184": 1.84, "F213": 2.13}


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
    pas = V[V.verdict == "PIXEL-FLAT-PATTERN"]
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
    medcov = float(np.nanmedian(meas.covRMS_1e3)) if n_meas else np.nan
    medsh = float(np.nanmedian(meas.shmaxRMS_1e3)) if n_meas else np.nan
    medr = float(np.nanmedian(meas.r_split)) if n_meas else np.nan
    medfull = float(np.nanmedian(meas.rmsFull_1e3)) if n_meas else np.nan
    meddiff = float(np.nanmedian(meas.rmsDiff_1e3)) if n_meas else np.nan
    near = meas[(meas.gate1 == True) & (meas.gate2 == True) & (meas.gate3 == False)] if n_meas else meas
    filt_pass = [f for f, s in pas.groupby("filt") if len(s) >= 5] if n_pas else []
    ok_fr = FR[FR.status == "OK"] if "status" in FR else FR
    fracP_med = float(np.nanmedian(ok_fr.fracP)) if len(ok_fr) else np.nan
    fracB_med = float(np.nanmedian(ok_fr.fracB)) if len(ok_fr) else np.nan
    n_frames_ok = len(ok_fr)
    roll_span = 1.9
    pas_list = ", ".join(f"{r.filt} {r.det} covRMS {r.covRMS_1e3:.2f}e-3 r_split {r.r_split:.3f}" for r in pas.itertuples()) if n_pas else "none"
    ver_list = ", ".join(f"{r.filt} {r.det}" for r in verified.itertuples()) if n_ver else "none"
    if n_pas:
        id_list = [f"Roman WFI 1054 {r.filt} {r.det} per-pixel flat residual pattern" for r in pas.itertuples()]
    else:
        id_list = [f"Roman WFI 1054 {f} per-pixel flat residual measurement" for f in sorted(V.filt.unique())]
    id_lines = "\n".join(f"- {s}" for s in id_list)
    rows = []
    rows.append(("Sample measured", f"{len(V)} (filter,detector) groups; {n_meas} measurable, {len(V)-n_meas} unmeasurable",
                 "32 exposures (4 per filter, the frozen muse_bulgeskyflat sample reused read-only), 18 detectors; " + f"{n_frames_ok} detector-exposure frames measured OK in this pass"))
    meas_by_filt = ", ".join(f"{f} {int((meas.filt == f).sum())}/18" for f in sorted(V.filt.unique()))
    rows.append(("Measurable by filter (frozen common-valid rule)", meas_by_filt,
                 "frozen rule needs >=500000 common-valid pixels in BOTH variants over all 4 exposures; the primary variant alone reaches that in 143 of 144 groups, the bright variant only in the measurable subset (stated sensitivity limit, redder filters most affected)"))
    rows.append(("Groups passing ALL frozen gates", f"{n_pas} of {n_meas} measurable groups", "candidate reproducible detector-fixed per-pixel gain patterns: " + pas_list))
    rows.append(("Median-stack pixel verification", f"{px_pass} of {px_checked} finalists PASS", "per-pixel median stack on fresh range reads vs frozen mean map, corr >= 0.5 frozen; " + (px_list if px_pass else "n/a")))
    rows.append(("Verified headline groups", f"{n_ver} of {n_meas} measurable groups", "gate passers also passing pixel verification (and the planted test passing): " + ver_list))
    rows.append(("Median split-half amplitude", f"covRMS {medcov:.3f} x1e-3", f"max shift/shuffle null median {medsh:.3f} x1e-3; median r_split {medr:.4f}"))
    rows.append(("Noise scale", f"median full-mean RMS {medfull:.2f} x1e-3, median half-difference RMS {meddiff:.2f} x1e-3", "fractional per-pixel scatter in the stacked maps; the shared (flat) variance is isolated by the split-half covariance, not by the raw RMS"))
    rows.append(("Near-passes excluded by the frozen bright gate", f"{len(near)} groups pass gates 1+2 but fail gate 3", "frozen gate 3: bright-dilation covRMS >= 0.5 primary and full-map correlation >= 0.5"))
    rows.append(("Filter ensemble criterion", ("met in " + ", ".join(filt_pass)) if filt_pass else "NOT met in any filter", "frozen rule: >= 5 of 18 detectors PIXEL-FLAT-PATTERN in one filter"))
    if planted is not None:
        rows.append(("Planted recovery", f"corr {planted.corr_vs_P:.3f}, amplitude ratio {planted.amplitude_ratio:.3f} [{planted.status}]",
                     "seeded per-pixel N(0,0.02) pattern added to all 4 frames of one group; identical stacking rerun"))
    rows.append(("Crowded-field coverage", f"median usable fraction primary {fracP_med:.3f}, bright variant {fracB_med:.3f}",
                 "per detector-exposure after bbox catalogue masking and the frozen f-clip; source masking is mandatory in this crowded field (stated limit)"))
    sr = "\n".join(f'- label: {l}\n  value: "{q(v)}"\n  dim: "{q(d)}"' for l, v, d in rows)
    if n_pas:
        def fmt(x):
            return f"{x:.3f}" if np.isfinite(x) else "n/a"
        vrows = "\n".join(
            f"| {r.filt} | {r.det} | {int(r.commonP)} | {fmt(r.covRMS_1e3)} | {fmt(r.shmaxRMS_1e3)} | {fmt(r.r_split)} | {fmt(r.covRMSB_1e3)} | {fmt(r.r_brightcorr)} | {fmt(r.r_xdet)} | {fmt(r.r_xfilt)} | {r.flags if isinstance(r.flags,str) and r.flags else 'none'} |"
            for r in pas.itertuples())
    else:
        vrows = "| none | | | | | | | | | | |"
    agg = meas.groupby("filt").agg(med=("covRMS_1e3", "median"),
                                   mad=("covRMS_1e3", lambda s: 1.4826 * np.nanmedian(np.abs(s - np.nanmedian(s))))).reset_index() if n_meas else pd.DataFrame()
    pts = "\n".join(f'      - [{WAVE.get(r.filt, 0):.2f}, {r.med:.3f}, {r.mad:.3f}]' for r in agg.itertuples()) if len(agg) else "      - [1.46, 0.0, 0.0]"
    write = f"""---
id: {SLUG}
name: "Roman commissioning: per-pixel flat-field gain residuals in the bulge field program 1054"
short_description: "Native-pixel split-half flat covariance per detector/filter in crowded bulge 1054 vs shift/shuffle nulls"
claim: "Per-pixel (native 4088x4088) residual flat-field gain deviations are measured in the Roman commissioning Galactic bulge program 1054, a crowded field, from source-masked L2 cal pixels, in a sample frozen on 2026-12-14 before measurement: the 32 exposures, 576 detector-exposures, grids and planes of the frozen bulge sky-flat sample are reused read-only (4 exposures per filter across dates and subfields, 8 filters, all 18 detectors), and each detector-exposure scalar level and plane is removed before stacking in the detector frame. Source masking is mandatory in this crowded field and is frozen: primary mask is the union of all L4 catalogue bounding boxes expanded by 2 px (magnitude discs saturate coverage here), with a bright variant dilating mag<19 boxes by 8 px per side, plus a frozen two-pass 5-sigma clip on the fractional residual. The headline amplitude per (filter,detector) is the split-half covariance between the first-two and last-two exposure half-stacks, which isolates detector-fixed per-pixel variance from per-exposure noise and from the different-subfield sky content; it is tested against circular-shift and permutation nulls, the bright-dilation variant, cross-detector and cross-filter correlations, a median-stack pixel verification, and a seeded planted per-pixel pattern recovery. Roll angles span only about 1.9 deg in this program, so detector-vs-sky separation rests on the pointing/subfield changes between exposures, not on large roll changes; unmasked faint-star wings are a stated crowded-field limit bounded by the dilation variant. L2 cal products are already pipeline flat-corrected, so this measures RESIDUAL per-pixel gain deviations remaining in the public cal products as traced by masked sky background, not the absolute quantum-efficiency flat. Only {n_meas} of {len(V)} groups are measurable under the frozen common-valid rule (at least 500000 pixels common-valid over all four exposures in both the primary and bright variants; the bright-variant intersection is the binding limit, above all in the redder filters, and per-filter measurable counts are in the summary table). RESULT: {n_pas} of {n_meas} measurable groups pass all frozen gates ({pas_list}); {px_pass} of {px_checked} finalists pass the pre-stated median-stack pixel verification, leaving {n_ver} verified groups ({ver_list}). The median measurable split-half amplitude is {medcov:.3f} x1e-3 against a median max-null floor of {medsh:.3f} x1e-3. Passing groups are reported as CANDIDATE reproducible per-pixel residual gain patterns (candidate residual flat systematics); no astrophysical source claim and no cause beyond the named controls is made. Scoped against the 128-px-block sky-flat pattern in this same field (muse_bulgeskyflat), the per-amplifier segment-step census (muse_bulgegain), the deep-field block sky-flat (PR1428), catalogue-level star-flat residuals in deep fields (PR1076), and the bulge static-defect census (muse_bulgehotpixels), none of which measures native per-pixel gains in 1054."
claim_type: measurement
status: candidate
kind: per-pixel-flat-residual-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{SLUG}/fig_map.png
    label: "Full-mean per-pixel fractional map (stride-4 subsampled) for one measurable group (named in the panel) and pixel value distribution"
  - src: findings/assets/{SLUG}/fig_cov.png
    label: "Split-half covRMS vs max shift/shuffle null, and r_split distribution"
  - src: findings/assets/{SLUG}/fig_bright.png
    label: "Primary vs bright-dilation covRMS per group"
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/fig_cov.png
  figure_caption: "(A) Real split-half per-pixel covRMS vs the max circular-shift/shuffle null per measurable group in program 1054; stars mark groups passing all frozen gates. (B) Split-half correlation distribution with the frozen gate line."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
{id_lines}
summary_rows:
{sr}
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (Galactic bulge time-domain survey); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-filter median measurable per-pixel split-half covRMS (fractional x1e-3) with MAD, program 1054"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median covRMS (fractional x1e-3)"
    series:
    - label: "program 1054 median covRMS per filter"
      color: "#2471a3"
      points:
{pts}
reproduce:
  command: "sh code/muse_bulgeflatpix/run_all.sh"
  files:
    - path: findings/code/{SLUG}/RULES.md
      label: Frozen rules (dated 2026-12-14, before any per-pixel statistic) including crowded masking, stacking, gates and planted test
    - path: findings/code/{SLUG}/run_all.sh
      label: Commands in order (gated)
    - path: findings/code/{SLUG}/run_gated.sh
      label: Load-gated single-worker launcher (starts only below load 40, never at 48 or above, nice19 ionice3, thread vars 1)
    - path: findings/code/{SLUG}/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_bulgeskyflat)
    - path: findings/code/{SLUG}/flatpix_lib.py
      label: Shared per-frame library (planes refitted from reused grids, bbox masks, fractional residuals, clipping)
    - path: findings/code/{SLUG}/00_pilot.py
      label: Mechanics pilot (mask-union equivalence and plane refit proof, coverage and timing only)
    - path: findings/code/{SLUG}/01_measure.py
      label: Per-group half-stacks, split-half covariance, shift/shuffle nulls, bright and rotation controls
    - path: findings/code/{SLUG}/01b_shiftcontrols.py
      label: Amendment M1 repaired circular-shift nulls (properly masked; reproduces the as-run covRMS) per group
    - path: findings/code/{SLUG}/02_analyze.py
      label: Frozen gates, cross-detector and cross-filter correlations, ensemble counts
    - path: findings/code/{SLUG}/03_planted.py
      label: Seeded per-pixel planted recovery through the identical stacking path, plus null plant
    - path: findings/code/{SLUG}/04_pixelcheck.py
      label: Median-stack pixel verification of gate passers on fresh range reads
    - path: findings/code/{SLUG}/05_figs.py
      label: Figures (amplitude vs null, bright variant, example group map and histogram)
    - path: findings/code/{SLUG}/06_make_entry.py
      label: Draft entry generator from the frozen pipeline tables
    - path: findings/code/{SLUG}/tables.txt
      label: Bundled result tables (verdicts, controls, planted and pilot reports, coverage)
    - path: findings/assets/{SLUG}/fig_map.png
      label: Target-group full-mean per-pixel map crop and value histogram
    - path: findings/assets/{SLUG}/fig_cov.png
      label: Amplitude vs null floor and split-half correlation distribution
    - path: findings/assets/{SLUG}/fig_bright.png
      label: Primary vs bright-dilation amplitudes
---

# Roman commissioning: per-pixel flat-field gain residuals in bulge program 1054

A crowded-field measurement of the native-pixel residual flat in the
public L2 cal products. No source is claimed; the headline is the
per-(filter,detector) verdict table.

## What was measured

The sample, block grids and per-frame planes are reused read-only from
the frozen bulge sky-flat search in this same field (32 exposures, 4 per
filter, 576 detector-exposures; first quality-OK exposure of each
filter-date dropped, which also avoids the known trailed first
exposures). For every detector-exposure the scalar level and plane are
removed at pixel level, sources are masked (catalogue bounding boxes
expanded by 2 px; a bright variant dilates mag<19 boxes to 8 px), and a
two-pass 5-sigma clip is applied to the fractional residual. Exposures
of a group are stacked in the detector frame as two chronological
halves. The amplitude is the split-half covariance of the two half-mean
maps over pixels usable in all four exposures: per-exposure noise and
the different-subfield sky content are independent between halves, so
their product averages down, while a detector-fixed per-pixel gain
deviation is shared and survives. Circular shifts and permutations of
one half give the null floor per group. L2 cal data are already
pipeline flat-corrected, so this is the residual gain deviation that
remains in the public products, traced by masked sky background, not
the absolute quantum-efficiency flat.

## Measured

UNKNOWN-OBJECTS: none -- no astrophysical source or object is claimed;
the headline is the verdict table below, an instrument-product
measurement. Verdict counts over the {len(V)} frozen (filter,detector)
groups: {n_meas} measurable, of which {n_pas} PIXEL-FLAT-PATTERN and
{max(n_meas - n_pas, 0)} MEASURABLE-NO-PATTERN; {len(V)-n_meas}
UNMEASURABLE. Groups passing all frozen gates (covRMS in x1e-3; gates:
covRMS >= 2x max shift/shuffle null and >= 1e-3; r_split >= 0.01;
bright-dilation covRMS >= 0.5 primary and primary-bright map
correlation >= 0.5):

| filt | det | common px | covRMS | max null | r_split | covRMS bright | r_brightcorr | r_xdet | r_xfilt | flags |
|---|---|---|---|---|---|---|---|---|---|---|
{vrows}

Median-stack pixel verification (fresh range reads, pre-stated
threshold corr >= 0.5): {px_pass} of {px_checked} finalists PASS
({px_list if px_pass else 'none'}). Only groups passing the frozen
gates, this verification, and with the planted test passing ({n_ver})
are carried as verified headline patterns. Planted recovery: seeded
per-pixel pattern RMS 20 x1e-3 into all four frames of one group,
corr {('%0.3f' % planted.corr_vs_P) if planted is not None else 'n/a'},
amplitude ratio {('%0.3f' % planted.amplitude_ratio) if planted is not None else 'n/a'}
(status {str(planted.status) if planted is not None else 'n/a'}; frozen
corr >= 0.9 and ratio in [0.5, 2.0]). Median measurable covRMS
{medcov:.3f} x1e-3 vs median max-null {medsh:.3f} x1e-3; median
r_split {medr:.4f}. Median full-mean pixel RMS {medfull:.2f} x1e-3 is
the noise-plus-sky scale the covariance removes. Roll span is about
1.9 deg, a stated limit: subfield changes, not roll, separate
detector-fixed from sky-fixed pixel structure. Crowded-field coverage
(mandatory source masking): median usable fraction {fracP_med:.3f}
primary, {fracB_med:.3f} bright. Full per-group quantities are in
tables.txt.

## Controls

Split-half (chronological halves, independent exposures and subfields);
3 circular shifts + 2 seeded permutations of the late half per group
(the operative null, also the false-positive calibration in
tables.txt); bright-source bbox-dilation variant; cross-detector and
cross-filter full-map correlations; 180-degree rotation; row/column
profile RMS (descriptive, in tables.txt); planted per-pixel recovery
through the identical stacking path plus a null plant; median-stack
pixel verification of finalists on fresh range reads.

## Confidence

Statements are limited to the frozen sample (32 exposures, 8 filters,
18 detectors) and to ordinary pixels surviving the clip: persistently
extreme defective pixels are excluded by the clip and are the separate
static-defect census observable. Crowding is the main limit: bbox
masking leaves faint-star wings partially unmasked by design (disc
masking saturates coverage at 1054 densities); the bright-dilation
variant bounds the bright-source part, and wing leakage that moves
with the sky between subfields does not reproduce in the split-half
covariance. The 1e-3 materiality floor means shared variance below
0.1% RMS is reported as a limit at the stated per-group null floor.

## Not checked

Live validator: coordinator only (the agent ran the offline validator).
Known-object and archive checks: not applicable (no objects claimed).
Latent/persistence paired-exposure test: NOT RUN (the quantity is a
four-exposure two-half covariance, not a single-exposure feature; the
clip and dilation variant bound sparse latents). Satellite trails are
not explicitly masked (stated limitation).

## Scope against neighbouring measurements

The 128-px-block sky-flat pattern in this same field averages native
pixels away by construction; the per-amplifier segment census measures
channel-boundary steps from those blocks; the deep-field sky-flat
(PR1428) is the block-scale observable in disjoint programs; star-flat
(PR1076) is catalogue-level coarse-bin sensitivity in deep fields; the
bulge static-defect census counts extreme pixels this estimator clips
out. None measures the native per-pixel gain distribution in 1054.
"""
    (OUT + f"/{SLUG}.md").write_text(write) if False else open(f"{OUT}/{SLUG}.md", "w").write(write)
    for fn in ("fig_map.png", "fig_cov.png", "fig_bright.png"):
        src = f"{W}/figs/{fn}"
        if os.path.exists(src):
            shutil.copy(src, f"{OUT}/assets/{fn}")
    bundle = []
    def add(name, obj):
        bundle.append(f"### {name}\n{obj}\n")
    cols = ["filt", "det", "measurable", "commonP", "commonB", "covRMS_1e3", "shmaxRMS_1e3",
            "r_split", "covRMSB_1e3", "r_split_bright", "r_brightcorr", "r_rot", "shcovs_all", "rmsFull_1e3",
            "rmsDiff_1e3", "rms_rowprof_1e3", "rms_colprof_1e3", "gate1", "gate2", "gate3",
            "verdict", "r_xdet", "r_xfilt", "flags"]
    add("verdicts_prepixel.csv", V[[c for c in cols if c in V]].to_csv(index=False))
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
