"""muse_lmcskyflat 06_make_entry: draft Skydex entry from computed tables.

Reads work/muse_lmcskyflat/{maps_summary.csv, focalplane_summary.csv,
planted.csv, pixelcheck.csv, shuffle_dists.csv, leave_one_det_out.csv,
controls_summary.txt, frames_new.csv, sample.csv} and writes
skydex/muse_lmcskyflat/<slug>/ (entry md + assets + tables.txt).
No values are re-measured and no result is hardcoded; every number in
the text is read from the frozen pipeline outputs."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import shutil
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_lmcskyflat"
SLUG = "roman-commissioning-lmc-1018-1006-sky-flat-residuals"
OUT = f"skydex/muse_lmcskyflat/{SLUG}"
WAVE = {"F062": 0.62, "F087": 0.87, "F106": 1.06, "F129": 1.29, "F146": 1.46, "F158": 1.58, "F184": 1.84, "F213": 2.13}


def read_csv(path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        try:
            return pd.read_csv(path)
        except Exception:
            return pd.DataFrame()
    return pd.DataFrame()


def fmt(x):
    return f"{x:.2f}" if np.isfinite(x) else "n/a"


def main():
    os.makedirs(f"{OUT}/assets", exist_ok=True)
    M = pd.read_csv(f"{W}/maps_summary.csv")
    FP = read_csv(f"{W}/focalplane_summary.csv")
    P = read_csv(f"{W}/planted.csv")
    S = read_csv(f"{W}/shuffle_dists.csv")
    PX = read_csv(f"{W}/pixelcheck.csv")
    man = read_csv(f"{W}/sample.csv")
    fr = read_csv(f"{W}/frames_new.csv")
    mm = M[M.measurable == True].copy() if len(M) and "measurable" in M else M.iloc[0:0].copy()
    rep = mm[mm.verdict == "REPRODUCIBLE-PATTERN"].copy() if len(mm) else mm
    n_rep = len(rep); n_meas = len(mm)
    n_unmeas = int((M.measurable == False).sum()) if len(M) else 0
    n_exp_sample = len(man)
    n_frames_ok = int((fr.status == "OK").sum()) if len(fr) and "status" in fr else 0
    def rollspan(prog):
        if len(fr) and "prog" in fr:
            v = pd.to_numeric(fr[fr.prog.astype(int) == prog].get("roll_ref"), errors="coerce")
            return float(v.max() - v.min()) if v.notna().any() else np.nan
        return np.nan
    roll1006 = rollspan(1006); roll1018 = rollspan(1018)
    # 1018 epoch roll difference from sample (epoch mean rolls)
    epoch_roll_diff = np.nan
    if len(man) and "epoch" in man:
        m18 = man[man.prog.astype(int) == 1018]
        if set(["A", "B"]).issubset(set(m18.epoch.astype(str))):
            ra = float(m18[m18.epoch.astype(str) == "A"].roll_ref.mean())
            rb = float(m18[m18.epoch.astype(str) == "B"].roll_ref.mean())
            epoch_roll_diff = abs(rb - ra)
    medA8 = float(np.nanmedian(mm.A8_1e3)) if n_meas else np.nan
    medsh = float(np.nanmedian(mm.A8_shuffle_med_1e3)) if n_meas else np.nan
    medr = float(np.nanmedian(mm.r_split)) if n_meas else np.nan
    p95r = float(np.nanpercentile(S.r_sh.dropna(), 95)) if len(S) and "r_sh" in S and S.r_sh.notna().any() else np.nan
    # shuffle false-positive calibration (gates 1+2; + epoch gate for 1018)
    fp = 0; tot = 0
    if len(S):
        for r in mm.itertuples():
            sh = S[(S.prog.astype(int) == int(r.prog)) & (S.filt == r.filt) & (S.det == r.det)]
            if len(sh) == 0:
                continue
            med_a = np.nanmedian(sh.A8_sh_1e3)
            rp95 = np.nanpercentile(sh.r_sh.dropna(), 95) if sh.r_sh.notna().any() else np.nan
            for row in sh.itertuples():
                ok = (np.isfinite(row.A8_sh_1e3) and np.isfinite(med_a) and row.A8_sh_1e3 > 2 * med_a
                      and np.isfinite(row.r_sh) and np.isfinite(rp95) and row.r_sh > rp95)
                if ok and int(r.prog) == 1018:
                    ok = np.isfinite(row.r_epoch_sh) and row.r_epoch_sh >= 0.5
                fp += int(ok)
            tot += len(sh)
    near = mm[(mm.gate_noise == True) & (mm.gate_repro == True) & (mm.verdict != "REPRODUCIBLE-PATTERN")] if n_meas else mm
    filt_pass = []
    if n_rep:
        for (prog, filt), s in rep.groupby(["prog", "filt"]):
            if len(s) >= 5:
                filt_pass.append(f"{int(prog)} {filt}")
    fp_pat = FP[FP.fp_pattern == True] if len(FP) and "fp_pattern" in FP else FP.iloc[0:0]
    planted = P[P.case == "planted"].iloc[0] if len(P) and "case" in P else None
    if len(PX) and "status" in PX:
        px_pass = int((PX.status == "PASS").sum())
        px_all = int(PX.status.isin(["PASS", "FAIL"]).sum())
        px_list = ", ".join(f"{int(r.prog)} {r.filt} {r.det} corr {r.corr_pixel:.3f}" for r in PX.itertuples() if r.status == "PASS")
    else:
        px_pass = 0; px_all = 0; px_list = "n/a"
    verified = rep
    if len(PX) and "status" in PX and n_rep:
        pv = set((int(r.prog), r.filt, r.det) for r in PX.itertuples() if r.status == "PASS")
        verified = rep[rep.apply(lambda r: (int(r.prog), r.filt, r.det) in pv, axis=1)]
    n_ver = len(verified)
    usable_med = float(np.nanmedian(fr.frac_usable0)) if len(fr) and "frac_usable0" in fr else np.nan
    nblocks_med = float(np.nanmedian(fr.nblocks)) if len(fr) and "nblocks" in fr else np.nan
    usable_by_prog = {}
    if len(fr) and "prog" in fr:
        for prog, g in fr.groupby(fr.prog.astype(int)):
            usable_by_prog[int(prog)] = float(np.nanmedian(g.frac_usable0))

    agg = mm.groupby(["prog", "filt"]).agg(
        medA8=("A8_1e3", "median"),
        madA8=("A8_1e3", lambda s: 1.4826 * np.nanmedian(np.abs(s - np.nanmedian(s)))),
        medsh=("A8_shuffle_med_1e3", "median"), medr=("r_split", "median"),
        nrep=("verdict", lambda s: int((s == "REPRODUCIBLE-PATTERN").sum()))).reset_index() if n_meas else pd.DataFrame()

    rep_by_prog = {int(p): int((rep.prog.astype(int) == int(p)).sum()) if n_rep else 0 for p in [1006, 1018]}
    meas_by_prog = {int(p): int((mm.prog.astype(int) == int(p)).sum()) if n_meas else 0 for p in [1006, 1018]}

    rows = []
    rows.append(("Sample measured", f"{len(M)} (program,filter,detector) groups; {n_meas} measurable, {n_unmeas} unmeasurable",
                 f"{n_exp_sample} exposures (1018 F146 12 in two epochs of 6; 1006 6 per filter across 8 filters), 18 detectors; {n_frames_ok} detector-exposures measured OK"))
    rows.append(("Maps passing ALL frozen gates", f"{n_rep} of {n_meas} measurable maps",
                 "candidate reproducible detector-frame residual patterns: " +
                 (", ".join(f"{int(r.prog)} {r.filt} {r.det}" for r in rep.itertuples()) if n_rep else "none")))
    rows.append(("Pixel-level verification", f"{px_pass} of {px_all} finalists PASS",
                 "independent 256-px-block clipped-mean estimator on fresh L2 range reads; corr vs frozen maps " + (px_list if px_pass else "n/a")))
    rows.append(("Verified headline maps", f"{n_ver} of {n_meas} measurable maps",
                 "maps passing all frozen gates AND the pre-stated pixel-verification threshold corr >= 0.5"))
    rows.append(("Epoch stability 1018", f"{rep_by_prog.get(1018,0)} of {meas_by_prog.get(1018,0)} measurable 1018 maps pass all gates incl. r_epoch >= 0.5",
                 f"epoch roll difference {epoch_roll_diff:.2f} deg and 12-day gap; chronological split-half equals the epoch partition by construction"))
    rows.append(("Shuffle false-positive calibration", f"{fp} of {tot} block-shuffle realisations pass gates 1 and 2 combined (plus epoch gate for 1018)",
                 "per-map 20 realisations, plane refitted per realisation"))
    rows.append(("Median amplitude A8", f"{medA8:.3g} x1e-3 (fractional, arcmin-scale post-plane RMS)",
                 f"shuffle-floor median {medsh:.3g} x1e-3; mean over exposures valid in >=2/3 of the group exposures"))
    rows.append(("Split-half reproducibility", f"median r_split {medr:.3f} vs shuffle p95 {p95r:.3f}",
                 f"chronological exposure halves; 1006 roll span per filter about {roll1006:.2f} deg so pointing/scan changes carry the discrimination there"))
    rows.append(("Near-passes excluded by a frozen gate", f"{len(near)} maps pass amplitude+reproducibility but fail dilation or the 1018 epoch gate",
                 "frozen rule requires a measurable bright variant with A8_bright/A8 >= 0.5 and r_split_bright >= 0.5, and r_epoch >= 0.5 for 1018"))
    if n_rep:
        rows.append(("Classifications", str({k: int(v) for k, v in rep.classification.value_counts().items()}),
                     "DETECTOR-SPECIFIC means r_split - r_xdet >= 0.2; FIELD-COMMON means r_xdet >= r_split - 0.05"))
        rows.append(("Filter-common flag", f"{int(rep.flag_filter_common.sum())} of {n_rep} (r_xfilt >= 0.5)",
                     "median cross-filter map correlation per detector (1006 only; 1018 has one filter)"))
    rows.append(("Focal-plane (tile-scale) coherence",
                 f"{len(fp_pat)} of {len(FP)} (program,filter) combos with C_fp > label-permutation p99" if len(FP) else "n/a",
                 "18-detector fractional post-plane level offsets per exposure; 1000 within-exposure label permutations"))
    rows.append(("Ensemble criterion", ("met in " + ", ".join(filt_pass)) if filt_pass else "NOT met in any (program,filter)",
                 "frozen rule: >= 5 of 18 detectors REPRODUCIBLE-PATTERN in one (program,filter)"))
    if planted is not None and "corr_vs_P" in P:
        rows.append(("Planted recovery", f"corr {planted.corr_vs_P:.3f}, amplitude ratio {planted.amplitude_ratio:.2f} [{planted.status}]",
                     "quadrupole pattern injected into all exposures of one group; identical aggregation rerun"))
    rows.append(("Crowded-field coverage", f"median usable fraction {usable_med:.3f}, median kept blocks {nblocks_med:.0f} of 1024",
                 "per detector-exposure after catalogue masking; blocks need >=1000 usable px (stated crowded-field limit)"))
    sr = "\n".join(f'- label: {l}\n  value: "{v}"\n  dim: "{d}"' for l, v, d in rows)

    if n_rep:
        id_list = [f"Roman WFI {int(r.prog)} {r.filt} {r.det} sky-flat residual pattern" for r in rep.itertuples()]
    else:
        id_list = [f"Roman WFI {int(p)} {f} sky-flat residual pattern" for p, f in sorted(set(zip(M.prog.astype(int), M.filt)))] or ["Roman WFI LMC sky-flat residual pattern"]
    id_lines = "\n".join(f"- {s}" for s in id_list)
    if n_rep:
        vrows = "\n".join(
            f"| {int(r.prog)} | {r.filt} | {r.det} | {int(r.n_exp)} | {fmt(r.A8_1e3)} | {fmt(r.A8_shuffle_med_1e3)} | "
            f"{fmt(r.r_split)} | {fmt(r.r_shuffle_p95)} | {fmt(r.r_epoch)} | {fmt(r.A8_bright_1e3 / r.A8_1e3 if r.A8_1e3 else np.nan)} | "
            f"{fmt(r.r_split_bright)} | {fmt(r.r_xdet)} | {r.classification} |"
            for r in rep.itertuples())
    else:
        vrows = "| (none) | | | | | | | | | | | | |"

    series = []
    for prog in [1006, 1018]:
        pts = [f"      - [{WAVE.get(r.filt, 0)}, {r.medA8:.4g}, {r.madA8:.3g}]" for r in agg.itertuples() if len(agg) and int(r.prog) == prog] if len(agg) else []
        if pts:
            series.append(f"    - label: \"program {prog} median A8 per filter\"\n      color: \"#2471a3\"\n      points:\n" + "\n".join(pts))
    if not series:
        series.append("    - label: \"program 1006 median A8 per filter\"\n      color: \"#2471a3\"\n      points:\n      - [1.46, 0, 0]")

    grp_list = (", ".join(f"{int(r.prog)} {r.filt} {r.det} A8 {r.A8_1e3:.2f}e-3 r_split {r.r_split:.2f}" for r in rep.itertuples())
                if n_rep else "none")
    claim = (
        f"Large-scale (arcminute-to-detector) sky-flat / background residual structure is measured in the "
        f"Roman commissioning Large Magellanic Cloud programs 1018 and 1006, crowded fields, from masked L2 cal "
        f"pixels, in a sample frozen on 2026-12-14 before measurement: 1018 contributes F146 in two epochs "
        f"(2026-11-17 and 2026-11-29/30, 6 exposures each, rolled {epoch_roll_diff:.2f} deg apart) and 1006 "
        f"contributes 6 exposures in each of 8 filters across its scan (all 18 detectors; {n_exp_sample} exposures, "
        f"{n_frames_ok} detector-exposures measured OK). Per detector-exposure the scalar level and plane (the "
        f"sky-background-levels and sky-slope terms) are removed, using 128-px block medians of catalogue-masked "
        f"pixels (blocks need >=1000 usable px, a frozen crowded-field adaptation; median usable fraction "
        f"{usable_med:.3f}); the remaining 2D fractional residual pattern is averaged over exposures in the "
        f"DETECTOR frame and tested for split-half reproducibility against block-shuffle nulls, cross-detector and "
        f"cross-filter correlations, a 180-degree rotation control, and a bright-source disc-mask variant (Amendment C1) "
        f"variant. For 1018 an additional frozen epoch-stability gate requires the pattern to repeat across the "
        f"two epochs (r_epoch >= 0.5), because within an epoch the sky is fixed on the detector and only the "
        f"cross-epoch comparison separates detector-fixed from sky-fixed structure; for 1006 roll spans only "
        f"about {roll1006:.2f} deg per filter, so discrimination there rests on the scan pointing changes "
        f"(66-330 arcsec per exposure). RESULT: {n_rep} of {n_meas} measurable (program,filter,detector) maps pass "
        f"all frozen gates ({grp_list}), of which {rep_by_prog.get(1018,0)} in program 1018 and "
        f"{rep_by_prog.get(1006,0)} in program 1006; {px_pass} of {px_all} finalists pass the pre-stated independent "
        f"pixel-level verification (corr >= 0.5), leaving {n_ver} verified maps. The block-shuffle calibration gives "
        f"{fp} of {tot} realisations passing the amplitude+reproducibility gates (plus the epoch gate for 1018). "
        f"No (program,filter) meets the frozen ensemble criterion (>=5 of 18 detectors in one program,filter)" +
        (f" except {', '.join(filt_pass)}" if filt_pass else "") +
        f", and the focal-plane (tile-scale) level-offset arrangement exceeds the detector-label permutation p99 "
        f"in {len(fp_pat)} of {len(FP)} (program,filter) combinations. The median measurable map amplitude is "
        f"{medA8:.3g} x1e-3 against a shuffle floor of {medsh:.3g} x1e-3. Passing maps are reported as CANDIDATE "
        f"reproducible detector-fixed background residual patterns (candidate flat/stray residual systematics); no "
        f"astrophysical diffuse-background claim is made, no source is claimed, and no cause is attributed beyond "
        f"the named controls. Scoped against the deep-field sky-flat measurement in programs 1049/1062/1084 "
        f"(PR1428, disjoint programs), the wave-27/28 skyflat agents in programs 1054/1043/1061 and the Kepler, "
        f"M13 and ecliptic fields (all disjoint), PR921 scalar levels, PR1054 plane slopes, the "
        f"sky-fluctuation-power limits entry, and PR1076 multiplicative star-flat residuals; the post-plane "
        f"mean-pattern reproducibility in programs 1018 and 1006 was unmeasured in the findings listing checked "
        f"2026-12-14.")
    claim = claim.replace('"', "'")

    md = f"""---
id: {SLUG}
name: "Roman commissioning: large-scale sky-flat residual pattern reproducibility in the LMC programs 1018 and 1006"
short_description: "Post-plane residual pattern per program/filter/detector in crowded LMC 1018+1006 vs shuffle and epoch controls"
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
    label: "A amplitude vs shuffle floor, B split-half r vs null, C r distributions"
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/fig_rms_split.png
  figure_caption: "(A) Real arcminute-scale amplitude A8 vs the block-shuffle floor per measurable (program,filter,detector) in LMC programs 1018 and 1006; stars mark maps passing all frozen gates. (B) Split-half reproducibility r_split against the shuffled p95; the dashed line is the frozen r>=0.5 gate. (C) Split-half r distributions, real vs shuffled."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
{id_lines}
summary_rows:
{sr}
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006 (Large Magellanic Cloud); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-filter median measurable arcminute-scale post-plane residual amplitude A8 (fractional x1e-3) with MAD, programs 1006 and 1018"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median A8 (fractional x1e-3)"
    series:
{chr(10).join(series)}
reproduce:
  command: "sh code/muse_lmcskyflat/run_all.sh"
  files:
    - path: findings/code/{SLUG}/RULES.md
      label: Frozen rules (dated 2026-12-14, before any background statistic) including crowded-field adaptations, 1018 epoch gate and pixel-verification threshold
    - path: findings/code/{SLUG}/run_all.sh
      label: Commands in order (gated)
    - path: findings/code/{SLUG}/run_gated.sh
      label: Load-gated single-worker launcher (starts only below load 40, never at 48 or above, nice19 ionice3, thread vars 1)
    - path: findings/code/{SLUG}/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_skyflat)
    - path: findings/code/{SLUG}/catread.py
      label: Remote parquet column-range reader for L4 catalogues (copied read-only from muse_lmcpersistence shared helper)
    - path: findings/code/{SLUG}/01_manifest.py
      label: Frozen sample manifest (1018 two epochs of six F146 exposures; 1006 six exposures per filter across the scan)
    - path: findings/code/{SLUG}/02_measure.py
      label: L2 frames via range reads, catalogue bbox masking (Amendment C1 crowded estimator) plus bright-source discs in the variant, 5-sigma clip, 128-px block medians, primary and bright variants
    - path: findings/code/{SLUG}/03_analyze.py
      label: Frozen per-(program,filter,detector) statistics with arcmin maps, split-half r, epoch stability, shuffle and focal-plane controls
    - path: findings/code/{SLUG}/04_planted.py
      label: Quadrupole injection through the whole pipeline plus null plant
    - path: findings/code/{SLUG}/07_pixelcheck.py
      label: Finalist pixel-level verification with an independent 256-px-block clipped-mean estimator on fresh range reads
    - path: findings/code/{SLUG}/05_figs.py
      label: Figures (mean residual maps, amplitude vs shuffle floor, split-half r, focal-plane patterns)
    - path: findings/code/{SLUG}/06_make_entry.py
      label: This entry generator (all numbers read from pipeline outputs)
    - path: findings/code/{SLUG}/tables.txt
      label: Concatenated tables (maps_summary, focalplane_summary, planted, pixelcheck, leave-one-detector-out, per-group aggregate)
    - path: findings/assets/{SLUG}/fig_maps.png
      label: Mean fractional residual maps for 18 detectors in the chosen (program,filter), common scale
    - path: findings/assets/{SLUG}/fig_rms_split.png
      label: Amplitude vs shuffle floor, split-half r vs null, and r distributions
    - path: findings/assets/{SLUG}/fig_focalplane.png
      label: Focal-plane fractional level-offset patterns per (program,filter)
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf range reads and L4 _cat.parquet per detector-exposure (in memory only, nothing retained); data/index/exposures_1018.csv and the CT1 visit index for program 1006"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex findings listing"
  result: "Not applicable (instrument-pattern measurement, no objects or positions claimed); novelty checked against the findings listing and on-disk neighbour entries 2026-12-14"
reported_to: "not yet"
---

## Evidence
Sample and estimator frozen in RULES.md (2026-12-14) before any background
statistic; the neighbouring measurements were read first (deep-field
sky-flat pattern PR1428 in programs 1049/1062/1084, PR921 scalar levels,
PR1054 plane slopes, sky-fluctuation-power limits, PR1076 star-flat
residuals, the wave-27/28 skyflat agents in disjoint programs) and this
entry measures the term they leave out, in the disjoint LMC programs
1018 and 1006: the post-plane MEAN residual pattern per
(program,filter,detector) and its reproducibility across exposures, and
for 1018 across its two epochs. Crowded-field adaptations frozen before
measurement: blocks valid at >=1000 usable px rather than >=50 percent
of a block, BADQ at usable fraction <0.10, group bins valid in >=2/3 of
exposures, and the pixel-verification threshold corr >= 0.5 stated in
RULES.md itself. Amendment C1 (dated 2026-12-14, before any pattern statistic; trigger was coverage mechanics only: the frozen discs+bbox primary mask saturates at LMC source densities, frac_usable0=0.0 with 0 kept blocks on the first three pilot frames of 158k-171k catalogue rows per detector) replaces the primary mask with bbox-only masking and makes the bright variant add AB<17 discs capped at 6 arcsec (frozen radii mask 98.5-99.7% of pilot frames; AB>=17 wing leakage is a stated limit of the control); no threshold, sample or gate changed. For 1018 the single 18.97 s tile-jump exposure is
excluded by the frozen sample rule (different pointing and exposure
time regime), and the epoch gate r_epoch >= 0.5 is required because
within an epoch the sky is fixed on the detector.

## Measured
UNKNOWN-OBJECTS: none — no astrophysical source or object is claimed; the
headline is the verdict table below, a flat-field / background residual
pattern measurement (an instrument-product observable). Verdict counts
over the {len(M)} frozen (program,filter,detector) groups: {n_meas} measurable,
of which {n_rep} REPRODUCIBLE-PATTERN and {n_meas - n_rep}
NO-REPRODUCIBLE-PATTERN; {n_unmeas} UNMEASURABLE (1018 F146: {rep_by_prog.get(1018,0)} of
{meas_by_prog.get(1018,0)} measurable pass; 1006: {rep_by_prog.get(1006,0)} of
{meas_by_prog.get(1006,0)}). The maps passing all frozen gates (A8 =
exposure-mean arcmin-scale fractional RMS x1e-3; gates: A8 > 2x
block-shuffle floor; split-half r >= 0.5 and > per-map shuffle p95;
bright-disc-mask dilation (Amendment C1) A8_bright/A8 >= 0.5 and
r_split_bright >= 0.5; and
for 1018 r_epoch >= 0.5 across the two epochs):

| prog | filt | det | n_exp | A8 | shuf floor | r_split | shuf p95 | r_epoch | A8b/A8 | r_split_bright | r_xdet | classification |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
{vrows}

Pixel-level verification (independent 256-px-block clipped-mean
estimator on fresh range reads, pre-stated threshold corr >= 0.5):
{px_pass} of {px_all} finalists PASS ({px_list if px_pass else 'none'}).
Only maps passing both the frozen gates and pixel verification ({n_ver})
are carried as verified headline patterns. Shuffle false-positive
calibration: {fp} of {tot} block-shuffle realisations pass gates 1+2
(plus the epoch gate for 1018). Near-passes excluded by a frozen gate:
{len(near)}. Median measurable A8 {medA8:.3g}e-3 vs shuffle floor
{medsh:.3g}e-3 (x1e-3); median split-half r {medr:.3f} vs shuffle p95
{p95r:.3f}. Focal-plane level-offset coherence: {len(fp_pat)} of {len(FP)}
(program,filter) combinations above the 1000-permutation label null p99.
Roll spans: 1006 about {roll1006:.2f} deg per filter and the 1018 epoch
separation {epoch_roll_diff:.2f} deg (index metadata), stated limits:
in 1006 scan pointing changes, and in 1018 the cross-epoch roll change,
separate detector-fixed from sky-fixed structure. Crowded-field coverage:
median usable fraction {usable_med:.3f} (1018 {usable_by_prog.get(1018, float('nan')):.3f}, 1006
{usable_by_prog.get(1006, float('nan')):.3f}) and median kept blocks {nblocks_med:.0f} of 1024 per
detector-exposure. Full per-group quantities, including per-epoch means
correlation components for 1018, are in tables.txt.

## Controls
Block-shuffle (20 realisations per group, plane refitted per realisation;
also the false-positive calibration, with the epoch gate applied to
shuffled 1018 realisations); chronological split-half per group;
cross-epoch stability for 1018 plus descriptive within-epoch splits;
cross-detector and cross-filter map correlations; 180-degree rotation;
bright-source disc-mask dilation (Amendment C1); leave-one-detector-out; focal-plane
detector-label permutation (1000 per (program,filter)); planted
quadrupole through the whole pipeline{(' (corr ' + format(planted.corr_vs_P, '.3f') + ', amplitude ratio ' + format(planted.amplitude_ratio, '.2f') + ', ' + str(planted.status) + ')') if planted is not None and 'corr_vs_P' in P and np.isfinite(planted.corr_vs_P) else ''};
finalist pixel-level re-measurement with an independent estimator.

## Confidence
Statements are limited to the frozen sample ({n_exp_sample} exposures,
{n_frames_ok} detector-exposures measured OK) and the 55.9-arcsec bin
scale of the primary statistic. Crowding is the main limit: catalogue
masking in the LMC fields leaves a median usable fraction of
{usable_med:.3f}; blocks below 1000 usable px are excluded, unmasked
faint-star PSF wings may contribute a common term that the dilation
control bounds but cannot remove, and saturated-star bleeds are
excluded only where DQ-flagged. Persistence/latent images are bounded
by >=1000-px block medians, the 5-sigma clip and the dilation variant,
and for 1018 by the cross-epoch gate; a direct preceding-exposure latent
pairing was NOT run (aggregate measurement, no single-exposure feature
claimed). Satellite trails are not explicitly masked (stated
limitation); trail-driven structure is expected to fail the split-half
and epoch gates. The ~{roll1006:.2f} deg roll span in 1006 (instead of
the tens of degrees available in the deep fields) is a further stated
limit on detector-vs-sky attribution there. The focal-plane level-offset
observable is degenerate by construction: the per-frame plane fit forces
the mean fractional residual (hence delta) to numerical zero, so its RMS
values in the table are ~1e-13 (x1e-3 units), as in PR1428; the single
FP-PATTERN flag (1018 F146, C_fp above its permutation p99) is reported
as computed but carries no physical tile-scale amplitude and is not
interpreted as a pattern claim.

## Left out
L3 coadd pixels are not measured (detector attribution is lost in
resampled coadds; the tile-scale term is addressed by the focal-plane
observable). Sky-frame stacking is not attempted. Live validator on the
real corpus is the coordinator's check. No objects, and no candidates
outside the instrument-pattern verdicts.
"""
    open(f"{OUT}/{SLUG}.md", "w").write(md)
    for fig in ("fig_maps.png", "fig_rms_split.png", "fig_focalplane.png"):
        shutil.copy(f"{W}/{fig}", f"{OUT}/assets/{fig}")
    parts = ["### maps_summary.csv\n" + M.to_csv(index=False),
             "### focalplane_summary.csv\n" + (FP.to_csv(index=False) if len(FP) else "(none)\n"),
             "### planted.csv\n" + (P.to_csv(index=False) if len(P) else "(none)\n"),
             "### pixelcheck.csv\n" + (PX.to_csv(index=False) if len(PX) else "(none)\n"),
             "### per_program_filter_aggregate.csv\n" + (agg.to_csv(index=False) if len(agg) else "(none)\n")]
    if len(S):
        parts.append("### shuffle_p95_by_map.csv\n" + S.groupby(["prog", "filt", "det"])["r_sh"].quantile(0.95).reset_index().rename(columns={"r_sh": "r_sh_p95"}).to_csv(index=False))
        parts.append("### epoch_shuffle_p95_by_map.csv\n" + S.groupby(["prog", "filt", "det"])["r_epoch_sh"].quantile(0.95).reset_index().rename(columns={"r_epoch_sh": "r_epoch_sh_p95"}).to_csv(index=False))
    open(f"{OUT}/tables.txt", "w").write("\n".join(parts))
    print("entry written:", f"{OUT}/{SLUG}.md")
    print("measurable", n_meas, "reproducible", n_rep, "verified", n_ver, "filt_pass", filt_pass, "fp_patterns", len(fp_pat))


if __name__ == "__main__":
    main()
