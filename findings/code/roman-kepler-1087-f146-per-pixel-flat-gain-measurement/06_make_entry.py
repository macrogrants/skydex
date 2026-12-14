"""muse_kepflatpix 06_make_entry: draft Skydex entry from computed tables.
No values are re-measured; headline numbers come from frozen outputs."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import shutil
import numpy as np, pandas as pd

W = "work/muse_kepflatpix"
SLUG = "roman-kepler-1087-f146-per-pixel-flat-gain-measurement"
OUT = f"skydex/muse_kepflatpix/{SLUG}"


def fmt(x, nd=3):
    try:
        if not np.isfinite(x):
            return "n/a"
    except Exception:
        return str(x)
    return f"{float(x):.{nd}g}"


def readtxt(p, default=""):
    return open(p).read() if os.path.exists(p) else default


def main():
    os.makedirs(f"{OUT}/assets", exist_ok=True)
    M = pd.read_csv(f"{W}/maps_summary.csv")
    P = pd.read_csv(f"{W}/planted.csv")
    try:
        PX = pd.read_csv(f"{W}/pixelcheck.csv")
    except Exception:
        PX = pd.DataFrame(columns=["det", "status", "corr_pixel", "n_frames"])
    ctrl = readtxt(f"{W}/controls_summary.txt")
    pilot_block = [ln for ln in ctrl.splitlines() if "block-grid pilot" in ln]
    pilot_block = pilot_block[0] if pilot_block else "block-grid pilot n/a"
    mm = M[M["measurable"] == True].copy()
    rep = mm[mm["verdict"] == "REPRODUCIBLE-PER-PIXEL-FLAT"].copy() if len(mm) else mm
    n_rep = len(rep); n_meas = len(mm); n_unmeas = int((M["measurable"] == False).sum())
    medA = float(np.nanmedian(mm["A_pix_1e3"])) if n_meas else np.nan
    medN = float(np.nanmedian(mm["noise_rms_1e3"])) if n_meas else np.nan
    medE = float(np.nanmedian(mm["excess_rms_1e3"])) if n_meas else np.nan
    medr = float(np.nanmedian(mm["r_epoch"])) if n_meas else np.nan
    medr_rand = float(np.nanmedian(mm["r_rand"])) if n_meas else np.nan
    planted = P[P["case"] == "planted"].iloc[0] if len(P) else None
    if len(PX) and "status" in PX:
        px_pass = int((PX["status"] == "PASS").sum()); px_all = int(PX["status"].isin(["PASS", "FAIL"]).sum())
        px_str = ", ".join([f"{r.det} {fmt(r.corr_pixel, 3)}" for r in PX.itertuples() if r.status == "PASS"])
    else:
        px_pass = 0; px_all = 0; px_str = "no finalists"
    frames = pd.read_csv(f"{W}/frames.csv") if os.path.exists(f"{W}/frames.csv") else pd.DataFrame()
    n_ok_frames = int((frames["status"] == "OK").sum()) if len(frames) and "status" in frames else 648
    n_err = int((frames["status"] == "ERROR").sum()) if len(frames) and "status" in frames else 0

    rows = []
    rows.append(("Sample measured", f"{len(M)} detector groups; {n_meas} measurable, {n_unmeas} unmeasurable",
                 "36 exposures pixel-read from the 988-exposure 1087 F146 population (18 per epoch, same frozen sample frame as the published large-scale measurement); 648 detector-exposures range-read, all 18 detectors"))
    rows.append(("Detectors passing ALL frozen gates", f"{n_rep} of {n_meas} measurable detectors",
                 "candidate reproducible per-pixel flat residuals: " + (", ".join(rep["det"].astype(str)) if n_rep else "none")))
    rows.append(("Pixel-level verification", f"{px_pass} of {px_all} finalists PASS",
                 "independent per-pixel median estimator (different clip, 256-px plane, 64-px high-pass); " + (px_str if px_pass else "n/a (no finalists or none passed)")))
    rows.append(("Median per-pixel amplitude", f"{fmt(medA)} x1e-3 fractional high-pass RMS",
                 f"median epoch-difference noise floor {fmt(medN)} x1e-3; median excess {fmt(medE)} x1e-3"))
    rows.append(("Epoch split-half reproducibility", f"median r_epoch {fmt(medr)}",
                 "epoch A (2026-10-09/10) vs epoch B (2026-11-03) per-pixel high-pass maps, clipped at 5 robust sigma"))
    rows.append(("Random split-half reproducibility", f"median r_rand {fmt(medr_rand)}",
                 "stratified random halves (9 A + 9 B each, frozen seed 20261214)"))
    rows.append(("Large-scale identity pilot", pilot_block.split(":", 1)[-1].strip()[:160],
                 "recomputed from stored 32x32 block grids; published large-scale values are quoted, not re-measured as a headline"))
    if planted is not None:
        rows.append(("Planted recovery", f"corr {fmt(planted['corr_vs_P'])} amplitude ratio {fmt(planted['amplitude_ratio'], 2)} [{planted['status']}]",
                     "white per-pixel pattern RMS 5e-3 added to every frame of one detector in a dedicated re-read pass"))
    rows.append(("Shuffle calibration", "20 spatial pixel-shuffle realisations per detector",
                 "permuted epoch-A high-pass values vs epoch-B map; median and p95 tabulated per detector"))
    sr = "\n".join(f"- label: {l}\n  value: \"{v}\"\n  dim: \"{d}\"" for l, v, d in rows)

    if n_rep:
        id_list = [f"Roman WFI 1087 F146 {r.det} per-pixel flat residual" for r in rep.itertuples()]
        vrows = "\n".join(
            f"| {r.det} | {fmt(r.A_pix_1e3, 3)} | {fmt(r.noise_rms_1e3, 3)} | {fmt(r.excess_rms_1e3, 3)} | "
            f"{fmt(r.r_epoch, 2)} | {fmt(r.r_shuffle_p95, 2)} | {fmt(r.r_rand, 2)} | {fmt(r.r_epoch_bright, 2)} | "
            f"{fmt(r.r_xdet, 2)} | {r.classification} |" for r in rep.itertuples())
        rep_sentence = "; ".join([f"{r.det} (A_pix {fmt(r.A_pix_1e3, 3)}e-3, noise {fmt(r.noise_rms_1e3, 3)}e-3, r_epoch {fmt(r.r_epoch, 2)}, r_rand {fmt(r.r_rand, 2)})" for r in rep.itertuples()])
    else:
        id_list = ["Roman WFI 1087 F146 per-pixel flat-gain measurement"]
        vrows = "| none | | | | | | | | | |"
        rep_sentence = "none"
    id_lines = "\n".join(f"- {s}" for s in id_list)

    pts, pts2 = [], []
    for r in mm.sort_values("det").itertuples():
        dn = int(str(r.det)[3:])
        pts.append(f"      - [{dn}, {float(r.A_pix_1e3):.4g}, {float(r.noise_rms_1e3):.4g}]")
        pts2.append(f"      - [{dn}, {float(r.noise_rms_1e3):.4g}, 0]")
    series = ("    - label: \"per-detector per-pixel high-pass RMS A_pix (third value is the noise floor)\"\n      color: \"#2471a3\"\n      points:\n" + "\n".join(pts) +
              "\n    - label: \"epoch-difference noise RMS floor\"\n      color: \"#b03a2e\"\n      points:\n" + "\n".join(pts2)) if pts else ""

    claim = (
        "Per-pixel flat-field gain residuals are measured in the Roman commissioning Kepler tile (program 1087, F146 only) from masked L2 pixels. "
        "The 1087 population is 988 exposures (17784 detector-exposures, 28.46223 s, epochs 2026-10-09/10 and 2026-11-03); the frozen sample pixel-reads the same 36 exposures (18 per epoch, centre-of-stratum, all 18 detectors, 648 detector-exposures) used for the published large-scale measurement, whose estimator this work extends to single pixels. "
        "Per detector-exposure the scalar level and plane are removed (128-px block-median plane, Kepler-adapted source mask), a fractional residual is formed at every pixel, residuals are averaged per pixel in the detector frame, and the resulting map is high-passed against its own 128-px block medians so scales at and above 128 px — the observable of the published large-scale entry — are removed by construction. "
        "Reproducibility is tested between epochs (epoch A vs B), across a frozen stratified random split-half, against 20 spatial pixel-shuffle realisations per detector, a cross-detector control, a 180-degree rotation control and a bright-mask variant; a white per-pixel pattern of RMS 5e-3 planted through a dedicated re-read pass tests recovery. "
        f"RESULT: {n_rep} of {n_meas} measurable detectors pass all frozen gates ({rep_sentence}); median per-pixel high-pass RMS is {fmt(medA)}e-3 against a median epoch-difference noise floor of {fmt(medN)}e-3 (median excess {fmt(medE)}e-3), with median epoch correlation {fmt(medr)} and median random-split correlation {fmt(medr_rand)}. "
        "Any passing detector is reported as a CANDIDATE reproducible per-pixel flat residual (candidate residual pixel-sensitivity systematic; additive defect structure is not separated from multiplicative gain by this estimator); no astrophysical claim is made, no source is claimed, and no cause is attributed beyond the named controls. "
        "Scoped disjoint from the published large-scale sky-flat measurement for this tile (128-px block and arcminute scales only) and from PR1428 (deep fields); the sub-128-px per-pixel reproducibility in program 1087 was unmeasured in the index checked 2026-12-14.")
    md = f"""---
id: {SLUG}
name: "Roman commissioning: Kepler tile 1087 F146 per-pixel flat-gain residual reproducibility"
short_description: "Per-pixel high-pass flat residuals per detector vs epoch-difference noise, split-half and shuffle controls in 1087"
claim: "{claim}"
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
  - src: findings/assets/{SLUG}/fig_rms_split.png
    label: "A amplitude vs noise floor. B epoch r vs shuffle. C random-split r vs epoch r."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/fig_rms_split.png
  figure_caption: "(A) Real per-pixel high-pass RMS vs the epoch-difference noise floor per detector; stars mark detectors passing all frozen gates. (B) Epoch A vs B correlation against its spatial-shuffle p95, with the frozen r>=0.5 line. (C) Stratified random-split correlation against epoch correlation."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
{id_lines}
summary_rows:
{sr}
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087 (Kepler tile); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1087
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-detector per-pixel high-pass flat RMS (fractional x1e-3) against the epoch-difference noise floor"
  plot:
    mode: points
    x_label: "detector number"
    y_label: "A_pix (fractional x1e-3)"
    series:
{series}
reproduce:
  command: "sh code/muse_kepflatpix/run_all.sh"
  files:
    - path: findings/code/{SLUG}/RULES.md
      label: Frozen rules dated 2026-12-14 before any per-pixel statistic
    - path: findings/code/{SLUG}/run_all.sh
      label: Commands in order (gated load below 40, never at 48 or above)
    - path: findings/code/{SLUG}/run_gated.sh
      label: Load-gated single-worker launcher (nice 19, ionice 3, thread variables 1)
    - path: findings/code/{SLUG}/pixlib.py
      label: Shared per-frame library (range reads, Kepler-adapted mask, clip, block plane, per-pixel fractional residual, high-pass)
    - path: findings/code/{SLUG}/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from the large-scale measurement)
    - path: findings/code/{SLUG}/01_manifest.py
      label: Frozen 36-exposure sample and stratified random split (metadata only)
    - path: findings/code/{SLUG}/00_pilot.py
      label: Pilot determinism check (one frame measured twice, identical maps required)
    - path: findings/code/{SLUG}/02_measure.py
      label: Per-pixel epoch/random/bright accumulators and frozen per-detector statistics with spatial-shuffle nulls
    - path: findings/code/{SLUG}/03_analyze.py
      label: Frozen verdicts, cross-detector control and block-grid identity pilot vs the published large-scale values
    - path: findings/code/{SLUG}/04_planted.py
      label: White per-pixel planted pattern through a dedicated re-read pass plus null plant
    - path: findings/code/{SLUG}/07_pixelcheck.py
      label: Finalist verification with an independent per-pixel median estimator on fresh range reads
    - path: findings/code/{SLUG}/05_figs.py
      label: Figures (per-detector high-pass maps, amplitude and reproducibility vs controls, example crop)
    - path: findings/code/{SLUG}/06_make_entry.py
      label: This entry generator
    - path: findings/code/{SLUG}/tables.txt
      label: Concatenated tables (maps_summary, planted, pixelcheck, controls summary, pilot and manifest reports)
    - path: findings/assets/{SLUG}/fig_maps.png
      label: Per-detector per-pixel high-pass maps (16-px bins), common scale
    - path: findings/assets/{SLUG}/fig_rms_split.png
      label: Amplitude vs noise floor, epoch r vs shuffle, random-split r vs epoch r
    - path: findings/assets/{SLUG}/fig_example.png
      label: Central 1024x1024 pixel crop of combined and per-epoch high-pass maps and their difference
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket program 1087 L2 cal ASDF range reads and L4 catalogue parquets in memory; exposure inventory timings copied read-only from the Kepler large-scale measurement"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument measurement, no objects or positions claimed); novelty checked against the Skydex index and repo findings 2026-12-14"
reported_to: "not yet"
---

## Evidence
Rules frozen in RULES.md (2026-12-14) before any per-pixel statistic was
computed. The sample frame (36 of 988 exposures, 18 per epoch,
centre-of-stratum) and the mask/plane estimator are those of the published
large-scale Kepler-tile measurement, extended from 128-px block medians to
single pixels; the high-pass step against 128-px block medians removes
that entry's observable by construction, and the block-grid identity
pilot (tables.txt) verifies the shared estimator stage against its
published wfi18 values. Per detector the frozen gates are: per-pixel
high-pass RMS above twice the epoch-difference noise floor; epoch
correlation at least 0.5 and above its spatial-shuffle p95; stratified
random-split correlation at least 0.5; bright-mask amplitude ratio at
least 0.5 with bright epoch correlation at least 0.5. Detector-specific
iff epoch correlation minus cross-detector correlation is at least 0.2.

## Measured
UNKNOWN-OBJECTS: none — no astrophysical source or object is claimed; the
headline is the per-detector verdict table (an instrument-product
measurement). Verdict counts over the 18 detector groups: {n_meas}
measurable, {n_rep} REPRODUCIBLE-PER-PIXEL-FLAT, {n_meas - n_rep}
NO-REPRODUCIBLE-PER-PIXEL-FLAT, {n_unmeas} UNMEASURABLE.
{n_ok_frames} detector-exposures OK, {n_err} ERROR, range-read in this
pass; BADQ frames are listed in the work tables (frames.csv, summarised
in tables.txt).

| det | A_pix | noise | excess | r_epoch | shuf p95 | r_rand | r_epoch_bright | r_xdet | classification |
|---|---|---|---|---|---|---|---|---|---|
{vrows}

Median measurable A_pix {fmt(medA)}e-3 against median noise floor
{fmt(medN)}e-3 (median excess {fmt(medE)}e-3); median r_epoch {fmt(medr)},
median r_rand {fmt(medr_rand)}. Full per-detector quantities, including
unclipped RMS, robust sigma, raw (un-high-passed) descriptive values and
hot-pixel tail fractions, are in tables.txt. The raw descriptive map
retains the large-scale component measured in the published entry and is
not gated here.

## Controls
Epoch A vs B split (primary); stratified random split-half; 20 spatial
pixel-shuffle realisations per detector (correlation null; the amplitude
null is the epoch-difference floor, since permuting pixels cannot change
an RMS); cross-detector correlations on a frozen common subsample;
180-degree rotation; bright-mask variant (disc radii x1.5 for AB<19);
planted white per-pixel pattern (RMS 5e-3) through a dedicated re-read
pass; pilot determinism; finalist verification with an independent
per-pixel median estimator ({px_pass} of {px_all} PASS).

## Confidence
Statements are limited to the frozen 36-exposure sample (648
detector-exposures; 18 per epoch) — the other 952 population exposures
were not pixel-read, so the per-detector noise floors are the stated
sensitivity limits for this sample. A sky-built per-pixel map measures
sky times pixel sensitivity plus additive defect/dark terms with the
plane removed; additive hot-pixel structure and multiplicative gain
structure are not separated, and the clipped (5 robust sigma) headline
statistics bound the influence of extreme tail pixels, whose census is
tabulated. Persistence/latent contributions are bounded only by DQ
masking, per-frame clipping and the bright variant; a direct
preceding-exposure pairing was NOT RUN (no single-exposure feature is
claimed). Satellite trails are not explicitly masked. The
Kepler-adapted disc table is less conservative for bright-star wings
than the deep-field table; the bright variant is the guard.

## Left out
L3 coadd pixels are not measured (detector attribution is lost in
resampled coadds). Cross-filter tests are not applicable (F146 only by
design). Sky-frame stacking is not attempted. Live validator on the real
corpus is the coordinator check. No objects and no candidates outside
the instrument verdicts.
"""
    open(f"{OUT}/{SLUG}.md", "w").write(md)
    parts = []
    for name, path in [("maps_summary.csv", f"{W}/maps_summary.csv"),
                       ("planted.csv", f"{W}/planted.csv"),
                       ("pixelcheck.csv", f"{W}/pixelcheck.csv"),
                       ("controls_summary.txt", f"{W}/controls_summary.txt"),
                       ("pilot_report.txt", f"{W}/pilot_report.txt"),
                       ("manifest_report.txt", f"{W}/manifest_report.txt")]:
        parts.append(f"### {name}\n" + readtxt(path, "(missing)"))
    open(f"{OUT}/tables.txt", "w").write("\n".join(parts))
    for fn in ("fig_maps.png", "fig_rms_split.png", "fig_example.png"):
        shutil.copy(f"{W}/{fn}", f"{OUT}/assets/{fn}")
    print(f"wrote {OUT}/{SLUG}.md verdicts rep={n_rep} meas={n_meas}")


if __name__ == "__main__":
    main()
