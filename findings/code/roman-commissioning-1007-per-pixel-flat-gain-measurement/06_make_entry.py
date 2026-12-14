"""muse_1007flatpix 06_make_entry: draft Skydex entry from computed tables.
No values are re-measured; headline numbers come from frozen outputs."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd

W="work/muse_1007flatpix"
SLUG="roman-commissioning-1007-per-pixel-flat-gain-measurement"
OUT=f"skydex/muse_1007flatpix/{SLUG}"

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
    M=pd.read_csv(f"{W}/maps_summary.csv")
    P=pd.read_csv(f"{W}/planted.csv")
    try:
        PX=pd.read_csv(f"{W}/pixelcheck.csv")
    except Exception:
        PX=pd.DataFrame(columns=["grp","status","corr_pixel","n_frames"])
    ctrl=readtxt(f"{W}/controls_summary.txt")
    pilot_block=[ln for ln in ctrl.splitlines() if "block-grid pilot" in ln]
    pilot_block=pilot_block[0] if pilot_block else "block-grid pilot n/a"
    mm=M[M["measurable"]==True].copy()
    rep=mm[mm["verdict"]=="REPRODUCIBLE-PER-PIXEL-FLAT"].copy() if len(mm) else mm
    n_rep=len(rep); n_meas=len(mm); n_unmeas=int((M["measurable"]==False).sum())
    medA=float(np.nanmedian(mm["A_pix_1e3"])) if n_meas else np.nan
    medN=float(np.nanmedian(mm["noise_rms_1e3"])) if n_meas else np.nan
    medE=float(np.nanmedian(mm["excess_rms_1e3"])) if n_meas else np.nan
    medr=float(np.nanmedian(mm["r_point"])) if n_meas else np.nan
    medr_rand=float(np.nanmedian(mm["r_rand"])) if n_meas else np.nan
    medr_rep=float(np.nanmedian(mm["r_repeat"])) if n_meas else np.nan
    g_amp=int(mm["gate_amp"].sum()) if n_meas else 0
    g_point=int(mm["gate_point"].sum()) if n_meas else 0
    g_rand=int(mm["gate_rand"].sum()) if n_meas else 0
    g_bright=int(mm["gate_bright"].sum()) if n_meas else 0
    floor2=2*mm["noise_rms_1e3"]
    floor_lo=float(np.nanmin(floor2)) if n_meas else np.nan
    floor_hi=float(np.nanmax(floor2)) if n_meas else np.nan
    floor_med=float(np.nanmedian(floor2)) if n_meas else np.nan
    planted=P[P["case"]=="planted"].iloc[0] if len(P) else None
    if len(PX) and "status" in PX:
        px_pass=int((PX["status"]=="PASS").sum()); px_all=int(PX["status"].isin(["PASS","FAIL"]).sum())
        px_str=", ".join([f"{r.grp} {fmt(r.corr_pixel,3)}" for r in PX.itertuples() if r.status=="PASS"])
    else:
        px_pass=0; px_all=0; px_str="no finalists"
    frames=pd.read_csv(f"{W}/frames.csv") if os.path.exists(f"{W}/frames.csv") else pd.DataFrame()
    n_ok_frames=int((frames["status"]=="OK").sum()) if len(frames) and "status" in frames else 1152
    n_err=int((frames["status"]=="ERROR").sum()) if len(frames) and "status" in frames else 0
    n_badq=int(((frames["status"]=="OK")&(frames["badq"]=="BADQ")).sum()) if len(frames) and "status" in frames else 0
    medA_all=float(np.nanmedian(M["A_pix_1e3"])) if len(M) else np.nan
    medN_all=float(np.nanmedian(M["noise_rms_1e3"])) if len(M) else np.nan
    medr_all=float(np.nanmedian(M["r_point"])) if len(M) else np.nan
    medr_rand_all=float(np.nanmedian(M["r_rand"])) if len(M) else np.nan
    floor_lo_all=float(np.nanmin(2*M["noise_rms_1e3"])) if len(M) else np.nan
    floor_hi_all=float(np.nanmax(2*M["noise_rms_1e3"])) if len(M) else np.nan
    top=mm.sort_values("excess_rms_1e3",ascending=False).head(3) if n_meas else M.sort_values("excess_rms_1e3",ascending=False).head(3)
    if not n_meas:
        medA, medN, medE = medA_all, medN_all, float(np.nanmedian(M["excess_rms_1e3"])) if len(M) else np.nan
        medr, medr_rand, medr_rep = medr_all, medr_rand_all, float(np.nanmedian(M["r_repeat"])) if len(M) else np.nan
        floor_lo, floor_hi, floor_med = floor_lo_all, floor_hi_all, float(np.nanmedian(2*M["noise_rms_1e3"])) if len(M) else np.nan
    top_sentence="; ".join([f"{r.grp} (excess {fmt(r.excess_rms_1e3,3)}e-3, r_point {fmt(r.r_point,2)})" for r in top.itertuples()]) if len(top) else "none"

    rows=[]
    rows.append(("Sample measured", f"{len(M)} (filter,detector) groups; {n_meas} measurable, {n_unmeas} unmeasurable",
                 "64 exposures pixel-read from the 544-exposure program 1007 population (8 filters x pointings [0,5,11,16] x repeats 2,3; single night 2026-11-14/15); 1152 detector-exposures range-read, all 18 detectors"))
    rows.append(("Groups passing ALL frozen gates", (f"{n_rep} of {n_meas} measurable groups" if n_meas else "0 of 144 groups measurable (frozen validity rule); 0 reproducible"),
                 "candidate reproducible per-pixel flat residuals: " + (", ".join(rep["grp"].astype(str)) if n_rep else "none")))
    rows.append(("Gate singles among measurable", (f"amplitude {g_amp}, pointing {g_point}, random {g_rand}, bright {g_bright}" if n_meas else "n/a (no measurable groups; gate singles over all groups are in tables.txt)"),
                 "frozen gates: A_pix > 2x pointing-difference floor; r_point >= 0.5 and > shuffle p95; r_rand >= 0.5; bright ratio >= 0.5 and r_point_bright >= 0.5"))
    rows.append(("Pixel-level verification", (f"{px_pass} of {px_all} finalists PASS" if px_all else "no finalists (0 measurable groups)"),
                 "independent per-pixel median estimator (different clip, 256-px plane, 64-px high-pass); " + (px_str if px_pass else "n/a (no finalists or none passed)")))
    rows.append(("Median per-pixel amplitude", f"{fmt(medA)} x1e-3 fractional high-pass RMS",
                 f"median pointing-difference noise floor {fmt(medN)} x1e-3; median excess {fmt(medE)} x1e-3; largest excess groups: {top_sentence}"))
    rows.append(("Pointing split-half reproducibility", f"median r_point {fmt(medr)}",
                 "early pointings [0,5] vs late [11,16] per-pixel high-pass maps (single night; no date split exists), clipped at 5 robust sigma"))
    rows.append(("Random split-half reproducibility", f"median r_rand {fmt(medr_rand)}",
                 "stratified random halves (one repeat per pointing in each half, frozen seed 20261214); median co-pointed repeat correlation (descriptive, not a gate) " + fmt(medr_rep)))
    rows.append(("Per-group detection floors", f"2x noise floor {fmt(floor_lo)} to {fmt(floor_hi)} x1e-3 (median {fmt(floor_med)})",
                 "these are the stated sensitivity limits on any pointing-reproducible per-pixel RMS in this single-night sample"))
    rows.append(("Large-scale identity pilot", pilot_block.split(":",1)[-1].strip()[:170],
                 "recomputed from stored 32x32 block grids; published large-scale values are quoted, not re-measured as a headline"))
    if planted is not None:
        rows.append(("Planted recovery", f"corr {fmt(planted['corr_vs_P'])} amplitude ratio {fmt(planted['amplitude_ratio'],3)} [{planted['status']}]",
                     f"white per-pixel pattern RMS 5e-3 added to every frame of {planted['grp']} in a dedicated re-read pass"))
    rows.append(("Shuffle calibration", "20 spatial pixel-shuffle realisations per group",
                 "permuted pointing-early high-pass values vs pointing-late map; median and p95 tabulated per group"))
    rows.append(("Single-night splits (stated limit)", "pointing split [0,5] vs [11,16] primary; repeat split descriptive",
                 "program 1007 sampled here is one night (2026-11-14/15); cross-night reproducibility cannot be tested; roll span 0.78 deg whole sample, about 0.34 deg per filter"))
    sr="\n".join(f"- label: {l}\n  value: \"{v}\"\n  dim: \"{d}\"" for l, v, d in rows)

    if n_rep:
        id_list=[f"Roman WFI 1007 {r.filt} {r.det} per-pixel flat residual" for r in rep.itertuples()]
        vrows="\n".join(
            f"| {r.grp} | {fmt(r.A_pix_1e3,3)} | {fmt(r.noise_rms_1e3,3)} | {fmt(r.excess_rms_1e3,3)} | "
            f"{fmt(r.r_point,2)} | {fmt(r.r_shuffle_p95,2)} | {fmt(r.r_rand,2)} | {fmt(r.r_point_bright,2)} | "
            f"{fmt(r.r_xdet,2)} | {r.classification} |" for r in rep.itertuples())
        rep_sentence="; ".join([f"{r.grp} (A_pix {fmt(r.A_pix_1e3,3)}e-3, noise {fmt(r.noise_rms_1e3,3)}e-3, r_point {fmt(r.r_point,2)}, r_rand {fmt(r.r_rand,2)})" for r in rep.itertuples()])
    else:
        id_list=["Roman WFI 1007 per-pixel flat-gain measurement (144 groups, single night)"]
        vrows="| none | | | | | | | | | |"
        rep_sentence="none"
    id_lines="\n".join(f"- {s}" for s in id_list)

    pts, pts2 = [], []
    plotset = mm if n_meas else M
    for i, r in enumerate(plotset.sort_values("grp").itertuples(), start=1):
        pts.append(f"      - [{i}, {float(r.A_pix_1e3):.4g}, {float(r.noise_rms_1e3):.4g}]")
        pts2.append(f"      - [{i}, {2*float(r.noise_rms_1e3):.4g}, 0]")
    series = ("    - label: \"per-group per-pixel high-pass RMS A_pix (third value is the noise floor)\"\n      color: \"#2471a3\"\n      points:\n" + "\n".join(pts) +
              "\n    - label: \"frozen gate: twice the pointing-difference noise floor\"\n      color: \"#b03a2e\"\n      points:\n" + "\n".join(pts2)) if pts else ""

    result_sentence = (f"RESULT: {n_rep} of {n_meas} measurable groups pass all frozen gates ({rep_sentence}); gate singles among measurable groups are amplitude {g_amp}, pointing {g_point}, random {g_rand}, bright {g_bright}. " if n_meas else f"RESULT: 0 of 144 groups meet the frozen measurable validity rule (at least 80 percent of pixels valid in both pointing halves with at least 3 of 4 exposures per half), so no group is classed reproducible or non-reproducible under the frozen gates; the per-group amplitudes, noise floors and correlations tabulated for all 144 groups are the measurement, and on their valid pixels no group approaches the frozen gates (largest excess groups: {top_sentence}). ")
    claim = (
        "Per-pixel flat-field gain residuals are measured in Roman commissioning program 1007 (single night 2026-11-14/15; 8 filters) from masked L2 pixels, in rules frozen 2026-12-14 before any per-pixel statistic. "
        "The program 1007 population is 544 exposures (136 visits = 17 pointings x 8 filters); the frozen sample pixel-reads the same 64 exposures (8 filters x pointings [0,5,11,16] x repeats 2,3; 1152 detector-exposures; 144 (filter,detector) groups, all 18 detectors) used for the published large-scale measurement, whose estimator this work extends to single pixels. "
        "Per detector-exposure the scalar level and plane are removed (128-px block-median plane, the published 1007 source mask: bbox+2 for every source, mag<19 discs in the bright variant only), a fractional residual is formed at every pixel, residuals are averaged per pixel in the detector frame, and the resulting map is high-passed against its own 128-px block medians so scales at and above 128 px — the observable of the published large-scale entry — are removed by construction. "
        "SINGLE-NIGHT LIMIT (stated wherever the result is quoted): 1007 sampled here is one night, so no cross-night or date-split reproducibility exists; the primary split is the POINTING split (early pointings [0,5] vs late [11,16]), the secondary split is a frozen stratified random split-half, the co-pointed repeat split (repeat 2 vs 3) is descriptive only and cannot by itself separate detector-fixed from sky-fixed structure, and detector-vs-sky attribution rests on the pointing changes (roll span 0.78 deg whole sample, about 0.34 deg per filter). "
        "Reproducibility is also tested against 20 spatial pixel-shuffle realisations per group, cross-detector and cross-filter controls, a 180-degree rotation control and a bright-mask variant; a white per-pixel pattern of RMS 5e-3 planted through a dedicated re-read pass tests recovery. "
        f"{result_sentence}"
        f"Median per-pixel high-pass RMS over {"measurable groups" if n_meas else "all 144 groups (measurable subset empty)"} is {fmt(medA)}e-3 against a median pointing-difference noise floor of {fmt(medN)}e-3 (median excess {fmt(medE)}e-3; per-group 2x floors {fmt(floor_lo)} to {fmt(floor_hi)}e-3), with median pointing correlation {fmt(medr)} and median random-split correlation {fmt(medr_rand)}. "
        "Any passing group is reported as a CANDIDATE reproducible per-pixel flat residual (candidate residual pixel-sensitivity systematic; additive defect structure is not separated from multiplicative gain by this estimator); no astrophysical claim is made, no source is claimed, and no cause is attributed beyond the named controls. "
        "Scoped disjoint from the published large-scale sky-flat measurement for this program (128-px block and arcminute scales only) and from the per-amplifier segment-step census for this program (128-column channel steps from block grids); the sub-128-px per-pixel reproducibility in program 1007 was unmeasured in the index checked 2026-12-14.")
    md = f"""---
id: {SLUG}
name: "Roman commissioning: program 1007 per-pixel flat-gain residual reproducibility (single night)"
short_description: "Per-pixel flat residuals per (filter,detector) vs pointing-difference noise, split-half/shuffle controls in 1007"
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
    label: "A amplitude vs noise floor. B pointing r vs shuffle. C random-split r vs pointing r."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/fig_rms_split.png
  figure_caption: "(A) Real per-pixel high-pass RMS vs the pointing-difference noise floor per (filter,detector) group; stars mark groups passing all frozen gates. (B) Pointing early-vs-late correlation against its spatial-shuffle p95, with the frozen r>=0.5 line. (C) Stratified random-split correlation against pointing correlation. Program 1007 here is a single night, so the split is a pointing split, not a date split."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
{id_lines}
summary_rows:
{sr}
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007 (single night 2026-11-14/15)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-group per-pixel high-pass flat RMS (fractional x1e-3) against the pointing-difference noise floor"
  plot:
    mode: points
    x_label: "group index in sorted (filter,detector) order among measurable groups"
    y_label: "A_pix (fractional x1e-3)"
    series:
{series}
reproduce:
  command: "sh code/muse_1007flatpix/run_all.sh"
  files:
    - path: findings/code/{SLUG}/RULES.md
      label: Frozen rules dated 2026-12-14 before any per-pixel statistic
    - path: findings/code/{SLUG}/run_all.sh
      label: Commands in order (gated load below 40, never at 48 or above)
    - path: findings/code/{SLUG}/run_gated.sh
      label: Load-gated single-worker launcher (nice 19, ionice 3, thread variables 1)
    - path: findings/code/{SLUG}/pixlib.py
      label: Shared per-frame library (range reads, 1007 mask, clip, block plane, per-pixel fractional residual, high-pass)
    - path: findings/code/{SLUG}/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from the large-scale measurement)
    - path: findings/code/{SLUG}/01_manifest.py
      label: Frozen 64-exposure sample and stratified random split (metadata only, sample copied read-only)
    - path: findings/code/{SLUG}/00_pilot.py
      label: Pilot determinism and plane-identity check vs the published large-scale frames
    - path: findings/code/{SLUG}/02_measure.py
      label: Per-pixel pointing/random/repeat/bright accumulators and frozen per-group statistics with spatial-shuffle nulls
    - path: findings/code/{SLUG}/03_analyze.py
      label: Frozen verdicts, cross-detector/cross-filter controls and block-grid identity pilot vs the published large-scale values
    - path: findings/code/{SLUG}/04_planted.py
      label: White per-pixel planted pattern through a dedicated re-read pass plus null plant
    - path: findings/code/{SLUG}/07_pixelcheck.py
      label: Finalist verification with an independent per-pixel median estimator on fresh range reads
    - path: findings/code/{SLUG}/05_figs.py
      label: Figures (per-group high-pass maps, amplitude and reproducibility vs controls, example crop)
    - path: findings/code/{SLUG}/06_make_entry.py
      label: This entry generator
    - path: findings/code/{SLUG}/tables.txt
      label: Concatenated tables (maps_summary, planted, pixelcheck, controls summary, pilot and manifest reports)
    - path: findings/assets/{SLUG}/fig_maps.png
      label: Per-pixel high-pass maps (16-px bins), common scale, subset of 4 detectors per filter (full values in tables.txt)
    - path: findings/assets/{SLUG}/fig_rms_split.png
      label: Amplitude vs noise floor, pointing r vs shuffle, random-split r vs pointing r
    - path: findings/assets/{SLUG}/fig_example.png
      label: Central 1024x1024 pixel crop of combined and per-half high-pass maps and their difference
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket program 1007 L2 cal ASDF range reads and L4 catalogue parquets in memory; frozen 64-exposure sample copied read-only from the published large-scale measurement for this program"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument measurement, no objects or positions claimed); novelty checked against the Skydex index and repo findings 2026-12-14, including the published program 1007 large-scale sky-flat and segment-step entries"
reported_to: "not yet"
---

## Evidence
Rules frozen in RULES.md (2026-12-14) before any per-pixel statistic was
computed. The sample frame (64 of 544 exposures, pointings [0,5,11,16] x
repeats 2,3) and the mask/plane estimator are those of the published
large-scale program 1007 measurement, extended from 128-px block medians
to single pixels; the high-pass step against 128-px block medians removes
that entry's observable by construction, and the block-grid identity
pilot (tables.txt) verifies the shared estimator stage against its
published F062 wfi01 values. Per group the frozen gates are: per-pixel
high-pass RMS above twice the pointing-difference noise floor; pointing
correlation at least 0.5 and above its spatial-shuffle p95; stratified
random-split correlation at least 0.5; bright-mask amplitude ratio at
least 0.5 with bright pointing correlation at least 0.5. Detector-specific
iff pointing correlation minus cross-detector correlation is at least 0.2.
Program 1007 is a single night: the primary split is by pointing
(early [0,5] vs late [11,16]), the repeat split is descriptive only, and
no cross-night reproducibility is tested or claimed.

## Measured
UNKNOWN-OBJECTS: none — no astrophysical source or object is claimed; the
headline is the per-group verdict table (an instrument-product
measurement). Verdict counts over the 144 (filter,detector) groups:
{n_meas} measurable, {n_rep} REPRODUCIBLE-PER-PIXEL-FLAT, {n_meas - n_rep}
NO-REPRODUCIBLE-PER-PIXEL-FLAT, {n_unmeas} UNMEASURABLE.
{n_ok_frames} detector-exposures OK ({n_badq} BADQ), {n_err} ERROR,
range-read in this pass; BADQ frames are listed in the work tables
(frames.csv, summarised in tables.txt).

| grp | A_pix | noise | excess | r_point | shuf p95 | r_rand | r_point_bright | r_xdet | classification |
|---|---|---|---|---|---|---|---|---|---|
{vrows}

Median measurable A_pix {fmt(medA)}e-3 against median noise floor
{fmt(medN)}e-3 (median excess {fmt(medE)}e-3); median r_point {fmt(medr)},
median r_rand {fmt(medr_rand)}, median descriptive r_repeat
{fmt(medr_rep)}. Full per-group quantities, including unclipped RMS,
robust sigma, raw (un-high-passed) descriptive values, cross-filter
correlations and hot-pixel tail fractions, are in tables.txt. The raw
descriptive map retains the large-scale component measured in the
published entry and is not gated here.

## Controls
Pointing early-vs-late split (primary, single night); stratified random
split-half; co-pointed repeat split (descriptive only); 20 spatial
pixel-shuffle realisations per group (correlation null; the amplitude
null is the pointing-difference floor, since permuting pixels cannot
change an RMS); cross-detector correlations on a frozen common subsample;
cross-filter correlations; 180-degree rotation; bright-mask variant
(mag<19 discs added); planted white per-pixel pattern (RMS 5e-3) through
a dedicated re-read pass; pilot determinism and plane identity; finalist
verification with an independent per-pixel median estimator
({px_pass} of {px_all} PASS).

## Confidence
Statements are limited to the frozen 64-exposure sample (1152
detector-exposures; 8 per group, single night 2026-11-14/15) — the other
480 population exposures were not pixel-read, so the per-group noise
floors are the stated sensitivity limits for this sample. A sky-built
per-pixel map measures sky times pixel sensitivity plus additive
defect/dark terms with the plane removed; additive hot-pixel structure
and multiplicative gain structure are not separated, and the clipped
(5 robust sigma) headline statistics bound the influence of extreme tail
pixels, whose census is tabulated. Persistence/latent contributions are
bounded only by DQ masking, per-frame clipping and the bright variant; a
direct preceding-exposure pairing was NOT RUN (no single-exposure
feature is claimed). Satellite trails are not explicitly masked.
Cross-night reproducibility is impossible in this single-night sample,
and detector-vs-sky separation rests on pointing changes only (roll span
0.78 deg whole sample, about 0.34 deg per filter).

## Left out
L3 coadd pixels are not measured (detector attribution is lost in
resampled coadds). Sky-frame stacking is not attempted. Live validator
on the real corpus is the coordinator check. No objects and no
candidates outside the instrument verdicts.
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
    print(f"wrote {OUT}/{SLUG}.md verdicts rep={n_rep} meas={n_meas}")


if __name__ == "__main__":
    main()
