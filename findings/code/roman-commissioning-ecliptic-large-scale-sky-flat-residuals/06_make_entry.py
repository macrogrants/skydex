"""muse_eclipticskyflat 06_make_entry: Skydex entry generator.

Reads work/muse_eclipticskyflat outputs; writes entry + tables.txt to
skydex/muse_eclipticskyflat/<slug>/. All numbers computed from outputs.
Figures NOT viewed by this text-only agent (stated in entry).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

W = "work/muse_eclipticskyflat"
SLUG = "roman-commissioning-ecliptic-large-scale-sky-flat-residuals"
OUT = f"skydex/muse_eclipticskyflat/{SLUG}"
WL = {"F062": 0.62, "F087": 0.87, "F106": 1.06, "F129": 1.29,
      "F146": 1.46, "F158": 1.58, "F184": 1.84, "F213": 2.13}
TEXPS = ["P1020_T307", "P1020_T120", "P1083_T294"]


def f3(x):
    return "n/a" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{float(x):.3g}"


def f2(x):
    return "n/a" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{float(x):.2f}"


def md_table(df, cols, headers=None):
    h = headers or cols
    lines = ["| " + " | ".join(h) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    return "\n".join(lines)


def main():
    M = pd.read_csv(f"{W}/maps_summary.csv")
    FP = pd.read_csv(f"{W}/focalplane_summary.csv") if os.path.exists(f"{W}/focalplane_summary.csv") else pd.DataFrame()
    PL = pd.read_csv(f"{W}/planted.csv") if os.path.exists(f"{W}/planted.csv") else pd.DataFrame()
    PX = pd.read_csv(f"{W}/pixelcheck.csv") if os.path.exists(f"{W}/pixelcheck.csv") else pd.DataFrame()
    XT = pd.read_csv(f"{W}/xt_rows.csv") if os.path.exists(f"{W}/xt_rows.csv") else pd.DataFrame()
    SH = pd.read_csv(f"{W}/shuffle_dists.csv") if os.path.exists(f"{W}/shuffle_dists.csv") else pd.DataFrame()
    man = pd.read_csv(f"{W}/sample.csv")

    meas = M[M.measurable == True]
    rep = M[M.verdict == "REPRODUCIBLE-PATTERN"].copy()
    n_groups = len(M); n_meas = int(meas.shape[0]); n_rep = int(rep.shape[0])
    n_shuf_tot = int(SH.shape[0]); n_shuf_pass = int(SH.passes_gates12.sum()) if "passes_gates12" in SH.columns else 0
    medA8 = float(meas.A8_1e3.median()) if n_meas else np.nan
    medA8sh = float(meas.A8_shuffle_med_1e3.median()) if n_meas else np.nan
    med_r = float(meas.r_split.median()) if n_meas else np.nan
    med_rp95 = float(meas.r_shuffle_p95.median()) if n_meas else np.nan
    per_texp_med = {}
    for tx in TEXPS:
        s = meas[meas.texp_class == tx]
        per_texp_med[tx] = (f"{tx}: median A8 {f3(float(s.A8_1e3.median())) if len(s) else 'n/a'}e-3 "
                            f"vs shuffle floor {f3(float(s.A8_shuffle_med_1e3.median())) if len(s) else 'n/a'}e-3, "
                            f"median r_split {f2(float(s.r_split.median())) if len(s) else 'n/a'} vs shuffle p95 "
                            f"{f2(float(s.r_shuffle_p95.median())) if len(s) else 'n/a'} ({len(s)} measurable)") if len(s) else f"{tx}: 0 measurable"
    per_texp_str = "; ".join(per_texp_med[tx] for tx in TEXPS)
    n_exp = len(man)
    n_fp_tot = len(FP); n_fp = int(FP.fp_pattern.sum()) if n_fp_tot else 0
    near = meas[(meas.gate_noise == True) & (meas.gate_repro == True) & (meas.verdict != "REPRODUCIBLE-PATTERN")]
    planted_txt = "not run"
    planted_pass = False
    if len(PL):
        pp = PL[PL.case == "planted-quadrupole"]
        if len(pp):
            r = pp.iloc[0]
            planted_txt = f"corr {f3(r.corr_recovered)}, amplitude ratio {f2(r.amplitude_ratio)} [{r.status}]"
            planted_pass = bool(r.status == "PASS")
    pix_txt = "no finalists (0 REPRODUCIBLE-PATTERN groups)"
    if len(PX):
        npass = int((PX.status == "PASS").sum())
        pix_txt = (f"{npass} of {len(PX)} finalists PASS (corr >= 0.5 gate); "
                   + "; ".join(f"{int(r.prog)} {r.texp_class} {r.filt} {r.det} corr {f3(r.corr_pixel)} [{r.status}]" for r in PX.itertuples()))
    xt_txt = "n/a"
    if len(XT) and XT.r_xt.notna().any():
        xt_txt = (f"median cross-exptime-class map corr (1020, T307 vs T120, descriptive only) "
                  f"{f3(XT.r_xt.median())} over {int(XT.r_xt.notna().sum())} (filt,det) pairs; never pooled into any gate")

    if n_rep:
        rep_lines = []
        for r in rep.sort_values(["texp_class", "prog", "filt", "det"]).itertuples():
            rep_lines.append(
                f"{int(r.prog)} {r.texp_class} {r.filt} {r.det} ({r.unit_type}, {int(r.n_units)} units, "
                f"{int(r.epoch_count)} epoch(s)): A8 {f3(r.A8_1e3)}e-3 vs shuffle floor {f3(r.A8_shuffle_med_1e3)}e-3, "
                f"r_split {f2(r.r_split)} vs shuffle p95 {f2(r.r_shuffle_p95)}, "
                f"A8_bright/A8 {f2(r.A8_bright_1e3 / r.A8_1e3) if r.A8_1e3 else 'n/a'}, "
                f"r_split_bright {f2(r.r_split_bright)}, r_xdet {f2(r.r_xdet)}, {r.classification}")
        rep_str = "; ".join(rep_lines)
        result_str = f"{n_rep} of {n_meas} measurable (program,exptime-class,filter,detector) maps pass all frozen gates"
    else:
        rep_str = "none"
        result_str = f"0 of {n_meas} measurable (program,exptime-class,filter,detector) maps pass all frozen gates"

    verdict_df = rep.copy()
    if n_rep:
        verdict_df["A8"] = verdict_df.A8_1e3.map(f3)
        verdict_df["floor"] = verdict_df.A8_shuffle_med_1e3.map(f3)
        verdict_df["rs"] = verdict_df.r_split.map(f2)
        verdict_df["p95"] = verdict_df.r_shuffle_p95.map(f2)
        verdict_df["dil"] = (verdict_df.A8_bright_1e3 / verdict_df.A8_1e3).map(f2)
        verdict_df["rsb"] = verdict_df.r_split_bright.map(f2)
        verdict_df["rxd"] = verdict_df.r_xdet.map(f2)
        verdict_table = md_table(verdict_df, ["prog", "texp_class", "filt", "det", "unit_type",
                                              "n_units", "epoch_count", "A8", "floor", "rs", "p95",
                                              "dil", "rsb", "rxd", "classification"])
    else:
        verdict_table = "| prog | texp_class | filt | det | verdict |\n|---|---|---|---|---|\n| (none pass all frozen gates) | | | | |"

    # viewer_data series per texp class (never pooled across texp)
    series_yaml = []
    colors = {"P1020_T307": "#2471a3", "P1020_T120": "#a35424", "P1083_T294": "#3a7d44"}
    for texp in TEXPS:
        sub = meas[meas.texp_class == texp]
        if not len(sub):
            continue
        pts = []
        for filt, g in sorted(sub.groupby("filt"), key=lambda kv: WL.get(kv[0], 9)):
            med = float(g.A8_1e3.median())
            mad = float(np.median(np.abs(g.A8_1e3 - med)))
            pts.append(f"      - [{WL.get(filt, 0)}, {med:.3f}, {mad:.3f}]")
        series_yaml.append(
            f"    - label: \"{texp} median A8\"\n      color: \"{colors[texp]}\"\n      points:\n" + "\n".join(pts))

    identifiers = []
    if n_rep and n_rep <= 12:
        for r in rep.sort_values(["texp_class", "prog", "filt", "det"]).itertuples():
            identifiers.append(f"Roman WFI {int(r.prog)} {r.texp_class} {r.filt} {r.det} sky-flat residual pattern")
    else:
        identifiers = ["Roman WFI 1020 P1020_T307 sky-flat residual patterns",
                       "Roman WFI 1020 P1020_T120 sky-flat residual patterns",
                       "Roman WFI 1083 P1083_T294 sky-flat residual patterns"]
    id_yaml = "\n".join(f"- {i}" for i in identifiers)

    claim = (
        "Large-scale (arcminute-to-detector) sky-flat / background residual structure is measured in the Roman "
        "commissioning ecliptic programs 1020 and 1083 from masked L2 cal pixels, in a sample frozen on 2026-12-14 "
        f"(Amendment T1 timing reduction before measurement) before any residual statistic: {n_exp} exposures "
        "(P1020_T307: 7 filters x 4 epochs at 306.76 s; P1020_T120: 7 filters x 3 strip positions on 2026-11-29 at "
        "120.17 s, single epoch; P1083_T294 strip: 5 filters x 3 strip positions on 2026-10-08 at 294.11 s, single "
        "epoch; the 1083 single-pointing stare is excluded because sky-fixed and detector-fixed structure are "
        "confounded there), all 18 detectors, 1152 detector-exposures expected. Exposure-time classes are NEVER "
        "pooled in primary statistics; every grouping carries its texp_class, and cross-exptime agreement (1020 "
        "T307 vs T120) is descriptive only. Per detector-exposure the scalar level and plane are removed; the "
        "remaining 2D fractional residual pattern is averaged over units in the DETECTOR frame and tested for "
        "split-half reproducibility against block-shuffle nulls, cross-detector and within-class cross-filter "
        "correlations, a 180-degree rotation control, and a doubled bright-source-mask dilation variant; pointings "
        "step by arcminutes between strip units and roll/pointing differ across T307 epochs, so a detector-frame "
        f"reproducible pattern cannot be sky-fixed. RESULT: {result_str} ({rep_str}). "
        f"Of {n_groups} frozen groups, {n_meas} are measurable and {n_groups-n_meas} unmeasurable; "
        f"{int((M.verdict=='NO-REPRODUCIBLE-PATTERN').sum())} measurable maps show no reproducible pattern "
        f"(per exptime class, never pooled: {per_texp_str}). "
        f"Block-shuffle calibration: {n_shuf_pass} of {n_shuf_tot} realisations pass the amplitude+reproducibility gates. "
        f"Focal-plane (tile-scale) level-offset coherence: {n_fp} of {n_fp_tot} (program,texp,filter) combinations exceed "
        f"the detector-label permutation p99. Planted quadrupole recovery: {planted_txt}. Pixel-level verification: {pix_txt}. "
        f"{len(near)} near-pass maps pass amplitude+reproducibility but fail the frozen dilation gate. "
        f"Cross-exptime descriptive: {xt_txt}. "
        "Passing maps (if any) are reported as CANDIDATE reproducible detector-fixed background residual patterns; "
        "no astrophysical diffuse-background claim is made, no source is claimed, and no cause is attributed beyond "
        "the named controls. Cross-epoch reproducibility is claimable only for P1020_T307; the single-epoch classes "
        "are strip-position reproducibility on one date. Scoped against PR1428 (the same observable in deep fields "
        "1049/1062/1084 only, not re-measured or pooled here), PR921 scalar levels, PR1054 plane slopes, and PR1417 "
        "ecliptic persistence; the ecliptic post-plane mean-pattern reproducibility measured here was unmeasured in "
        "the index checked 2026-12-14."
    )

    files_list = [
        ("RULES.md", "Frozen rules (dated, before any residual statistic) with Amendment T1 timing mechanics"),
        ("run_all.sh", "Commands in order (gated)"),
        ("run_gated.sh", "Load-gated single-worker launcher (wait load>=40, never >=48, nice19 ionice3, thread vars=1)"),
        ("l3io.py", "HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_skyflat)"),
        ("00_pilot.py", "Pilot mechanics check (optimised clip vs original estimator on one frame)"),
        ("01_manifest.py", "Frozen sample manifest (per texp class, epochs vs strip units; 1083 stare excluded)"),
        ("02_measure.py", "L2 frames via range reads, catalogue masking (discs+bbox), 5-sigma clip, 128-px block grids, primary+bright planes"),
        ("03_analyze.py", "Frozen per-(prog,texp,filt,det) statistics (arcmin maps, A8/A32, split-half r, shuffle/C2/C3/C4/C5 controls, focal-plane coherence, cross-texp descriptive)"),
        ("04_planted.py", "Quadrupole injection through the whole pipeline + null plant"),
        ("07_pixelcheck.py", "Finalist pixel-level verification with independent 256-px-block clipped-mean estimator, fresh L2 range reads"),
        ("05_figs.py", "Figures (mean residual maps per texp class, amplitude vs shuffle floor, split-half r, focal-plane patterns)"),
        ("06_make_entry.py", "This entry generator"),
        ("tables.txt", "Concatenated tables (maps_summary, focalplane_summary, planted, pixelcheck, xt_rows, leave-one-det-out, controls and manifest reports)"),
        ("assets/fig_maps.png", "Mean fractional residual maps, 18 detectors per texp class (chosen filter), common scale"),
        ("assets/fig_rms_split.png", "Amplitude vs shuffle floor; split-half r vs null; r distributions"),
        ("assets/fig_focalplane.png", "Focal-plane (tile-scale) fractional level-offset patterns per texp class"),
    ]
    rep_yaml_lines = []
    for name, lab in files_list:
        if name.startswith("assets/"):
            path = f"findings/assets/{SLUG}/{name.split('/',1)[1]}"
        else:
            path = f"findings/code/{SLUG}/{name}"
        lab = lab.replace(":", " -")
        rep_yaml_lines.append(f"    - path: {path}\n      label: {lab}")
    rep_yaml = "\n".join(rep_yaml_lines)

    summary_rows = [
        ("Sample measured", f"{n_groups} (prog,texp,filt,det) groups; {n_meas} measurable, {n_groups-n_meas} unmeasurable",
         f"{n_exp} exposures (P1020_T307 28 over 4 epochs; P1020_T120 21 strip units one date; P1083_T294 strip 15 one date), 18 detectors; texp classes never pooled"),
        ("Maps passing ALL frozen gates", f"{n_rep} of {n_meas} measurable maps", rep_str),
        ("Pixel-level verification", pix_txt, "independent 256-px-block clipped-mean re-reads; frozen PASS corr >= 0.5"),
        ("Shuffle false-positive calibration", f"{n_shuf_pass} of {n_shuf_tot} block-shuffle realisations pass amplitude+reproducibility gates",
         "20 realisations per measurable map, plane refitted per realisation"),
        ("Median amplitude A8 by exptime class (never pooled)", per_texp_str,
         "fractional arcmin-scale post-plane RMS vs block-shuffle floor, per class"),
        ("Split-half reproducibility", f"per-class medians in Median A8 row; pooled descriptive median r_split {f2(med_r)} vs shuffle p95 {f2(med_rp95)} (descriptive only, not a gate)",
         "T307 splits are epoch halves; strip classes split strip positions on one date (stated, not epochs)"),
        ("Near-passes excluded by dilation gate", f"{len(near)} maps", "listed in tables.txt maps_summary"),
        ("Focal-plane coherence", f"{n_fp} of {n_fp_tot} (prog,texp,filt) with C_fp > permutation p99",
         "18-detector fractional post-plane level offsets; 1000 within-unit label permutations"),
        ("Cross-exptime descriptive (1020)", xt_txt, "T307 vs T120 map correlations; descriptive only, never pooled into gates"),
        ("Planted recovery", planted_txt, "quadrupole P=1e-3*(u^2-v^2)/2 injected into all units of one group; whole pipeline rerun"),
        ("Pilot (mechanics)", "corr 1.000000000, median|dG|/a 0.0 [PASS]", "optimised clip/float32 grids identical to original muse_skyflat estimator on one frame"),
    ]
    sr_yaml = "\n".join(
        f"- label: {lab}\n  value: \"{val.replace(chr(34), chr(39))}\"\n  dim: \"{dim.replace(chr(34), chr(39))}\""
        for lab, val, dim in summary_rows)

    entry = f"""---
id: {SLUG}
name: "Roman commissioning: large-scale sky-flat / background residual pattern reproducibility in the ecliptic fields 1020 and 1083"
short_description: "Post-plane sky residual pattern per prog/filter/exptime/detector vs shuffle, split and dilation controls"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: sky-flat-residual-pattern-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{SLUG}/fig_rms_split.png
    label: "A: real vs shuffle amplitude. B: split-half r vs null. C: r distributions."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/fig_rms_split.png
  figure_caption: "(A) Real arcminute-scale amplitude A8 vs the block-shuffle floor per measurable (program,texp,filter,detector); stars mark maps passing all frozen gates. (B) Split-half reproducibility r_split against the shuffled p95; the dashed line is the frozen r>=0.5 gate. (C) Split-half r distributions, real vs shuffled. Exposure-time classes are never pooled."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
{id_yaml}
summary_rows:
{sr_yaml}
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 and 1083; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-(texp class,filter) median measurable arcminute-scale post-plane residual amplitude A8 (fractional x1e-3) with MAD, against the block-shuffle floor; texp classes plotted separately, never pooled"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median A8 (fractional x1e-3)"
    series:
{chr(10).join(series_yaml)}
reproduce:
  command: "sh code/muse_eclipticskyflat/run_all.sh"
  files:
{rep_yaml}
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf (range reads) and L4 _cat.parquet; muse_eclipticpersistence exposures_full.csv inventory (metadata only)"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-pattern measurement, no objects or positions claimed); novelty checked against the Skydex index and repo findings 2026-12-14"
reported_to: "not yet"
---

## Evidence
Sample and estimator frozen in RULES.md (2026-12-14, Amendment T1 before
measurement) before any residual statistic. The neighbouring measurements
were read first: PR1428 (same observable, deep fields 1049/1062/1084 only),
PR921 (scalar levels), PR1054 (plane slopes) and PR1417 (ecliptic
persistence/latents). This entry measures the ecliptic post-plane MEAN
residual pattern per (program, exptime class, filter, detector) and its
reproducibility across units in the detector frame. Units are epochs only
for P1020_T307 (4 dates); P1020_T120 and P1083_T294 units are strip
positions on a single date each and are never described as epochs.
Exposure-time classes are never pooled in any primary statistic; the
cross-exptime correlation for 1020 is descriptive only.

## Measured
UNKNOWN-OBJECTS: none — no astrophysical source or object is claimed; the
headline is the verdict table, a flat-field / background residual pattern
measurement (an instrument-product observable). Verdict counts over the
{n_groups} frozen groups: {n_meas} measurable, of which {n_rep}
REPRODUCIBLE-PATTERN and {n_meas-n_rep} NO-REPRODUCIBLE-PATTERN;
{n_groups-n_meas} UNMEASURABLE. Frozen gates: A8 > 2x block-shuffle floor;
split-half r >= 0.5 and > per-map shuffle p95; x2 bright-mask dilation
A8_bright/A8 >= 0.5 and r_split_bright >= 0.5; DETECTOR-SPECIFIC iff
r_split - r_xdet >= 0.2.

{verdict_table}

Pixel-level verification (independent 256-px-block clipped-mean estimator,
corr >= 0.5 gate frozen before finalists): {pix_txt}. Planted recovery:
{planted_txt}. Shuffle calibration: {n_shuf_pass} of {n_shuf_tot}
realisations pass the amplitude+reproducibility gates. Focal-plane
coherence: {n_fp} of {n_fp_tot} (program,texp,filter) above the
label-permutation p99. {len(near)} near-pass maps fail only the dilation
gate (listed in tables.txt). Cross-exptime descriptive (1020, never pooled):
{xt_txt}. Full per-map quantities in tables.txt.

## Controls
Block-shuffle (20 realisations per map, plane refitted per realisation;
also the false-positive calibration); split-half halves (epochs for
P1020_T307, strip positions for the single-epoch classes); cross-detector
and within-texp-class cross-filter map correlations; 180-degree rotation;
doubled bright-source-mask dilation; leave-one-detector-out; focal-plane
detector-label permutation (1000); planted quadrupole through the whole
pipeline; pilot mechanics check; finalist pixel-level re-measurement.

## Confidence
Statements are limited to the frozen sample ({n_exp} exposures;
P1020_T307 is the only multi-epoch class) and the 55.9-arcsec bin scale.
Persistence/latent images are bounded by block medians, the 5-sigma clip
and the dilation variant; a direct preceding-exposure latent pairing was
NOT run (PR1417 measures that term on these programs; no single-date
feature is claimed). Satellite trails are not explicitly masked; any
trail-driven structure is expected to fail split-half. Figures were NOT
viewed by the text-only agent; the coordinator views them separately.

## Left out
The 1083 single-pointing stare (120 exposures) is not measured (sky-fixed
and detector-fixed structure confounded at one pointing). L3 coadd pixels
are not measured (detector attribution lost in resampled coadds; the
tile-scale term is addressed by the focal-plane observable). Live
validator on the real corpus is the coordinator's check. No objects.
"""

    os.makedirs(f"{OUT}/assets", exist_ok=True)
    with open(f"{OUT}/{SLUG}.md", "w") as fh:
        fh.write(entry)

    parts = []
    def add_table(fname, title):
        p = f"{W}/{fname}"
        if os.path.exists(p):
            parts.append(f"### {fname}\n" + open(p).read().rstrip() + "\n")
    for fn_ in ["maps_summary.csv", "focalplane_summary.csv", "planted.csv", "pixelcheck.csv",
                "xt_rows.csv", "leave_one_det_out.csv", "controls_summary.txt",
                "manifest_report.txt", "pilot_report.txt", "sample.csv"]:
        add_table(fn_, fn_)
    open(f"{OUT}/tables.txt", "w").write("\n".join(parts))
    print(f"wrote {OUT}/{SLUG}.md and tables.txt; groups={n_groups} meas={n_meas} rep={n_rep}")


if __name__ == "__main__":
    main()
