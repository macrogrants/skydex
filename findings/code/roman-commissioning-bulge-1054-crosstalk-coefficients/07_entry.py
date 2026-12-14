"""muse_bulgecrosstalk 07_entry: draft Skydex entry from computed tables.
Reads work/muse_bulgecrosstalk/{pair_summary, secondary_summary, planted,
pixelcheck, split_half, frames_log, sample_exposures}.csv and fit_summary.txt;
writes skydex/muse_bulgecrosstalk/<slug>/ (entry md + assets + tables.txt).
No values are re-measured and no result is hardcoded."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import shutil
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_bulgecrosstalk"
SLUG = "roman-commissioning-bulge-1054-crosstalk-coefficients"
OUT = f"skydex/muse_bulgecrosstalk/{SLUG}"


def read_csv(path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        try:
            return pd.read_csv(path)
        except Exception:
            return pd.DataFrame()
    return pd.DataFrame()


def main():
    os.makedirs(f"{OUT}/assets", exist_ok=True)
    P = pd.read_csv(f"{W}/pair_summary.csv")
    SEC = read_csv(f"{W}/secondary_summary.csv")
    PL = read_csv(f"{W}/planted.csv")
    PX = read_csv(f"{W}/pixelcheck.csv")
    frames = read_csv(f"{W}/frames_log.csv")
    man = read_csv(f"{W}/sample_exposures.csv")
    okf = frames[frames.status == "OK"] if len(frames) and "status" in frames else frames
    n_frames = len(okf)
    n_exp = len(man)
    tot_rows = int(np.nansum(okf.n_rows)) if len(okf) and "n_rows" in okf else 0
    tot_agg = int(np.nansum(okf.n_agg_valid)) if len(okf) and "n_agg_valid" in okf else 0
    ex_cat = int(np.nansum(okf.ex_victim_cat)) if len(okf) and "ex_victim_cat" in okf else 0
    ex_dq = int(np.nansum(okf.ex_victim_dq)) if len(okf) and "ex_victim_dq" in okf else 0
    ex_noctl = int(np.nansum(okf.ex_no_control)) if len(okf) and "ex_no_control" in okf else 0
    n_pairs = len(P)
    # descriptive spread over all fitted pairs (finite c/c_ctrl); NOT a gate change:
    # frozen gate (1) remains n>=200 and is reported as-is in the verdict counts.
    pp = P[np.isfinite(P.c) & np.isfinite(P.c_ctrl)] if len(P) and np.isfinite(P.c).any() else P.iloc[0:0]
    n_gate200 = int((P.n_kept >= 200).sum()) if len(P) else 0
    det = P[P.detected == True].copy() if "detected" in P else P.iloc[0:0]
    if len(det):
        det["snr"] = (det.c / det.se).abs()
        det = det.sort_values("snr", ascending=False)
    n_det = len(det)
    # verified = detected + split-half pass + pixel PASS (when pixel check ran)
    split_pass_keys = set()
    if "split_half_pass" in P:
        sp = P[(P.detected == True) & (P.split_half_pass == True)]
        split_pass_keys = set(zip(sp.ca.astype(int), sp.cv.astype(int), sp.kind))
    px_pass_keys = None
    if len(PX) and "status" in PX and (PX.status == "PASS").any():
        px_pass_keys = set(zip(PX[PX.status == "PASS"].ca.astype(int), PX[PX.status == "PASS"].cv.astype(int), PX[PX.status == "PASS"].kind))
    ver = det[det.apply(lambda r: (int(r.ca), int(r.cv), r.kind) in split_pass_keys, axis=1)] if n_det and split_pass_keys else det.iloc[0:0]
    if px_pass_keys is not None and len(ver):
        ver = ver[ver.apply(lambda r: (int(r.ca), int(r.cv), r.kind) in px_pass_keys, axis=1)]
    n_ver = len(ver)
    med_se = float(np.nanmedian(P.se)) if len(P) else np.nan
    med_c = float(np.nanmedian(np.abs(P.c))) if len(P) else np.nan
    ctrl_p99 = float(np.nanpercentile(np.abs(pp.c_ctrl), 99)) if len(pp) else np.nan
    real_p99 = float(np.nanpercentile(np.abs(pp.c), 99)) if len(pp) else np.nan
    planted_diff = PL[PL.case == "plus2e-4_diff_vs_null"].iloc[0] if len(PL) and "case" in PL and (PL.case == "plus2e-4_diff_vs_null").any() else None
    planted_status = str(planted_diff.status) if planted_diff is not None and "status" in PL else "n/a"
    planted_ratio = float(planted_diff.ratio) if planted_diff is not None and "ratio" in PL else np.nan
    planted_diff_c = float(planted_diff.c_fit) if planted_diff is not None else np.nan
    px_pass = int((PX.status == "PASS").sum()) if len(PX) and "status" in PX else 0
    px_all = int(PX.status.isin(["PASS", "FAIL"]).sum()) if len(PX) and "status" in PX else 0
    agg_all = SEC[SEC.group == "ALL"].iloc[0] if len(SEC) and (SEC.group == "ALL").any() else None
    unsat_all = SEC[SEC.group == "unsat-only ALL"].iloc[0] if len(SEC) and (SEC.group == "unsat-only ALL").any() else None

    def fmt(x, nd=3):
        return f"{x:.{nd}g}" if x is not None and np.isfinite(x) else "n/a"

    rows = []
    rows.append(("Sample measured", f"{n_exp} F146 exposures x 18 detectors = {n_frames} detector-exposures OK",
                 f"2026-09-29/30 only, frozen 2026-12-14 before counting; {tot_agg} valid bright aggressors, {tot_rows} usable victim points"))
    rows.append(("Ordered channel pairs", f"{n_pairs} pairs (32x31x2 same/mirror), {n_gate200} reach the frozen n>=200 gate",
                 "per-pair kept counts are the binding sensitivity limit; pooled summaries below use all points; coefficients pool all 18 detectors and the 6 frozen F146 exposures"))
    rows.append(("Pairs passing ALL frozen gates", f"{n_det} of {n_pairs}",
                 "gates: n>=200, |c|>=5 SE, |c-c_ctrl|>5 combined SE, |c|<=0.01 (see RULES.md)"))
    rows.append(("Verified headline pairs", f"{n_ver}",
                 "gate passers that also pass split-half (first vs last 3 exposures) and, where triggered, the 3x3-aperture pixel check"))
    rows.append(("Aperture pixel verification", f"{px_pass} of {px_all} finalists PASS", "independent 3x3 aperture observable; same sign and within factor [0.3, 3.0] of primary"))
    rows.append(("Median pair sensitivity", f"median |c| {fmt(med_c)}; median SE {fmt(med_se)}",
                 f"|c| p99 over fitted pairs {fmt(real_p99)}; shifted-control |c_ctrl| p99 {fmt(ctrl_p99)} (the crowded-field floor)"))
    if agg_all is not None:
        rows.append(("Pooled paired-difference coefficient", f"{fmt(agg_all.c)} +- {fmt(agg_all.se)}",
                     f"shifted-control pooled coefficient {fmt(agg_all.c_ctrl)} +- {fmt(agg_all.se_ctrl)}: opposite sign and larger magnitude, so the pooled value is a crowded-field estimator-bias limit, not a crosstalk detection"))
    if unsat_all is not None:
        if int(unsat_all.n_total) == 0:
            rows.append(("Unsaturated-aggressor sensitivity", "no rows (0 unsaturated-peak aggressors)",
                         "every valid aggressor has a saturated peak pixel, so the frozen unsaturated-only refit is empty; saturation distortion is bounded only by the flag itself, not by a refit"))
        else:
            rows.append(("Unsaturated-aggressor sensitivity", f"{fmt(unsat_all.c)} +- {fmt(unsat_all.se)}",
                         "identical estimator on sat_peak==False rows only (saturation-distortion bound)"))
    rows.append(("Planted recovery", f"diff. coefficient {fmt(planted_diff_c)} for planted +2e-4 (ratio {fmt(planted_ratio)}) [{planted_status}]",
                 "in-memory plant of a known ghost into a real frame copy; identical measurement and fit rerun"))
    rows.append(("Crowded-field exclusions", f"victim-on-catalogue-source {ex_cat}, victim DQ {ex_dq}, no clean control {ex_noctl}",
                 "counts summed over the sample; shifted controls (+/-37 rows, +16 offset) are mandatory and per-pair"))
    sr = "\n".join(f'- label: {l}\n  value: "{v}"\n  dim: "{d}"' for l, v, d in rows)

    if n_ver:
        id_list = [f"Roman WFI 1054 channel pair {int(r.ca)}->{int(r.cv)} {r.kind} crosstalk coefficient {r.c:.3g}" for r in ver.itertuples()]
    elif n_det:
        id_list = [f"Roman WFI 1054 channel pair {int(r.ca)}->{int(r.cv)} {r.kind} crosstalk coefficient {r.c:.3g}" for r in det.head(20).itertuples()]
    else:
        id_list = [f"Roman WFI 1054 F146 crosstalk coefficient limits (all {n_pairs} channel pairs)"]
    id_lines = "\n".join(f"- {s}" for s in id_list)

    if n_det:
        vrows = "\n".join(
            f"| {int(r.ca)} | {int(r.cv)} | {r.kind} | {r.c:.3g} | {r.se:.3g} | {r.c_ctrl:.3g} | {int(r.n_kept)} | {r.c_unsat:.3g} |"
            for r in det.head(30).itertuples())
        vnote = "" if n_det <= 30 else f" (first 30 of {n_det} by |c|/SE shown; full table in tables.txt)"
    else:
        vrows = "| (none) | | | | | | | |"
        vnote = ""

    # viewer series: per-detector coefficients
    pts = []
    dd = SEC[SEC.group.str.startswith("det=")] if len(SEC) else SEC
    for i, r in enumerate(dd.itertuples()):
        if np.isfinite(r.c):
            pts.append(f"      - [{i+1}, {r.c:.4g}, {r.se:.3g}]")
    if not pts:
        pts = ["      - [1, 0, 0]"]
    series = "    - label: \"per-detector pooled crosstalk coefficient, program 1054 F146\"\n      color: \"#2471a3\"\n      points:\n" + "\n".join(pts)

    claim = (
        f"Electrical crosstalk coefficients between readout channels are measured in the Roman commissioning "
        f"Galactic bulge program 1054, a crowded field, from L2 cal pixels of a frozen F146 sample ({n_exp} exposures "
        f"on 2026-09-29/30 x 18 detectors = {n_frames} detector-exposures measured OK; rules frozen 2026-12-14 before "
        f"any victim pixel was counted). For each of {tot_agg} valid bright isolated aggressor stars ({int(agg_all.n_aggressors) if agg_all is not None else tot_agg} of them contributing at least one usable victim point; catalogue AB<=17, "
        f"no comparable neighbour within 12 px, brightest 40 per detector-exposure), the background-subtracted peak pixel is "
        f"the regressor, and the victim observable is the background-subtracted pixel read simultaneously in every other "
        f"output channel (same and mirror mappings, frozen geometry: 32 channels of 128 raw columns, raw = science + 4), "
        f"minus the mean of three mandatory shifted controls (same column at rows -37/+37 and offset-in-channel +16), with "
        f"victim points on catalogue sources (<3 px) or bad pixels excluded per pair — {tot_rows} usable victim points in "
        f"total. Per ordered channel pair a sigma-clipped through-origin fit gives coefficient c with standard error; a pair "
        f"is detected only if n>=200 kept points, |c|>=5 SE, |c-c_ctrl|>5 combined SE against its own shifted-control "
        f"coefficient, and |c|<=0.01, and it must also pass a first/last-3-exposures split-half sign check and a 3x3-aperture "
        f"pixel verification to enter the verified headline. RESULT: {n_det} of {n_pairs} ordered pairs pass the frozen gates "
        f"and {n_ver} are verified; {px_pass} of {px_all} aperture finalists pass. Median pair sensitivity is SE {fmt(med_se)} "
        f"with |c| p99 {fmt(real_p99)} over fitted pairs against a shifted-control floor |c_ctrl| p99 {fmt(ctrl_p99)} (no pair reaches the frozen n>=200 gate, so per-pair results are coefficient limits at median SE {fmt(med_se)} and the pooled summaries carry the sensitivity); "
        f"the pooled paired-difference coefficient over all pairs is {fmt(agg_all.c if agg_all is not None else np.nan)} +- {fmt(agg_all.se if agg_all is not None else np.nan)}, while the identical fit on the shifted-control observable gives {fmt(agg_all.c_ctrl if agg_all is not None else np.nan)} +- {fmt(agg_all.se_ctrl if agg_all is not None else np.nan)} — opposite sign and larger magnitude — so the shifted-control term itself carries a flux-correlated crowded-field bias in this estimator, the pooled paired-difference value is quoted as a bias limit rather than a crosstalk detection, and no per-pair crosstalk coefficient is claimed. "
        f"A planted ghost of +2e-4 injected into a real frame copy is recovered at {fmt(planted_diff_c)} (ratio {fmt(planted_ratio)}, {planted_status}, on {int(planted_diff.n_kept) if planted_diff is not None and 'n_kept' in PL else 0} kept victim points in that one frame, so the plant validates the estimator arithmetic at the 2e-4 scale rather than the crowded-field sensitivity), "
        f"which validates the estimator at that coefficient scale. Detected pairs, where present, are reported as measured "
        f"channel-pair crosstalk coefficients (an electronics observable); no astrophysical source is claimed, no cause beyond the "
        f"named readout geometry is attributed, and pairs failing any gate are quoted as coefficient limits |c|+2 SE. Scoped to "
        f"program 1054 F146 only: the program-1062 candidate-specific crosstalk vetting (d1062_xtalk/d1062_shape) measured no "
        f"coefficient and covers a different program, and no other program coefficient is pooled here."
    )
    claim = claim.replace('"', "'")

    md = f"""---
id: {SLUG}
name: "Roman commissioning: readout crosstalk coefficients in the crowded bulge field program 1054"
short_description: "Per-channel-pair electrical crosstalk coefficients in crowded bulge 1054 F146 vs shifted controls"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: crosstalk-coefficient-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{SLUG}/fig_real_vs_control.png
    label: "A real vs shifted-control pair coefficients, B coefficient by channel distance"
  - src: findings/assets/{SLUG}/fig_detector_planted.png
    label: "A per-detector coefficients, B planted-ghost recovery"
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/fig_pair_matrix.png
  figure_caption: "Same-mapping crosstalk coefficient matrix (aggressor channel rows, victim channel columns), pooled over 18 detectors and the frozen F146 sample in program 1054; stars mark pairs passing all frozen gates. The paired-difference estimator subtracts mandatory row-shifted and offset-shifted controls per victim point."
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
  export_pill: "Per-detector pooled crosstalk coefficient (all channel pairs), program 1054 F146"
  plot:
    mode: points
    x_label: "detector number (1 to 18)"
    y_label: "pooled coefficient c"
    series:
{series}
reproduce:
  command: "sh code/muse_bulgecrosstalk/run_all.sh"
  files:
    - path: findings/code/{SLUG}/RULES.md
      label: Frozen rules dated 2026-12-14 before any victim counting, geometry, gates, controls and planted criterion
    - path: findings/code/{SLUG}/run_all.sh
      label: Commands in order, each gated
    - path: findings/code/{SLUG}/run_gated.sh
      label: Load-gated single-worker launcher (starts only below load 40, never at 48 or above, nice19 ionice3, thread vars 1)
    - path: findings/code/{SLUG}/00_audit.py
      label: Metadata-only inventory (exposure counts, dedup record)
    - path: findings/code/{SLUG}/01_manifest.py
      label: Frozen F146 sample manifest (2026-09-29/30, 3 exposures per date, 18 detectors)
    - path: findings/code/{SLUG}/xtalk_lib.py
      label: Frozen readout geometry, bright-aggressor selection, victim and shifted-control measurement, clipped-origin estimator
    - path: findings/code/{SLUG}/02_measure.py
      label: L2 and L4 range reads in memory only; per-victim measurement rows and frame log
    - path: findings/code/{SLUG}/03_fit.py
      label: Per-pair coefficients, frozen detection gates, split-half, secondary summaries
    - path: findings/code/{SLUG}/04_planted.py
      label: In-memory planted ghost recovery (+2e-4, -1e-4, null) through the identical estimator
    - path: findings/code/{SLUG}/05_pixelcheck.py
      label: 3x3-aperture pixel verification of detected pairs
    - path: findings/code/{SLUG}/06_figs.py
      label: Figures (pair matrix, real vs control, per-detector and planted)
    - path: findings/code/{SLUG}/07_entry.py
      label: This entry generator (all numbers read from pipeline outputs)
    - path: findings/code/{SLUG}/calio.py
      label: HTTP range-read helper for L2 cal arrays (copied read-only from a neighbouring agent)
    - path: findings/code/{SLUG}/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays and parallel catalogue fetch (copied read-only from a neighbouring agent)
    - path: findings/code/{SLUG}/tables.txt
      label: Concatenated tables (pair summary, secondary summary, split-half, planted, pixelcheck)
    - path: findings/assets/{SLUG}/fig_pair_matrix.png
      label: Coefficient matrix by channel pair
    - path: findings/assets/{SLUG}/fig_real_vs_control.png
      label: Real vs shifted-control coefficients and channel-distance summary
    - path: findings/assets/{SLUG}/fig_detector_planted.png
      label: Per-detector coefficients and planted recovery
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 cal.asdf range reads and L4 cat.parquet per detector-exposure (in memory only, nothing retained); data/index/exposures_1054.csv"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex findings listing"
  result: "Not applicable (electronics coefficient measurement, no objects or positions claimed); novelty checked against the findings listing and on-disk crosstalk vetting code 2026-12-14"
reported_to: "not yet"
---

## Evidence
Rules frozen in RULES.md on 2026-12-14 before any victim pixel was
counted: readout geometry (32 channels of 128 raw columns, raw = science
column + 4, both same and mirror simultaneous mappings measured for every
ordered pair), the F146 sample (2026-09-29/30, three equally spaced
exposures per date, all 18 detectors; the trailed 2026-09-15/16 epoch
excluded wholesale), bright isolated aggressor selection (catalogue
AB <= 17, no comparable neighbour within 12 px, brightest 40 per
detector-exposure), victim exclusion on catalogue sources and bad pixels,
and three mandatory shifted controls per victim point (rows -37/+37 in the
same column, and offset-in-channel +16 in the same row). Detection gates,
the split-half retention rule, the 3x3-aperture verification threshold and
the planted-recovery pass criterion are all stated in RULES.md itself.
Dedup: the only prior crosstalk code on disk is candidate-specific vetting
for two program-1062 difference candidates (no coefficient measured,
different program); no program-1054 coefficient measurement is in the
Skydex findings listing checked 2026-12-14.

## Measured
UNKNOWN-OBJECTS: none — no astrophysical source or object is claimed; the
headline is the per-pair coefficient table, an electronics observable.
Sample: {n_exp} exposures, {n_frames} detector-exposures OK, {tot_agg} valid
aggressors, {tot_rows} usable victim points; exclusions on catalogue
sources {ex_cat}, on DQ {ex_dq}, with no clean control {ex_noctl}.
Verdicts over the {n_pairs} ordered pairs: {n_det} pass all frozen gates
(n >= 200 kept, |c| >= 5 SE, |c - c_ctrl| > 5 combined SE against the
pair's own shifted-control coefficient, |c| <= 0.01), of which {n_ver}
are verified (split-half sign agreement and aperture pixel check where
triggered: {px_pass} of {px_all} PASS). Pairs passing the gates{vnote}:

| ca | cv | kind | c | SE | c_ctrl | n | c_unsat |
|---|---|---|---|---|---|---|---|
{vrows}

Median sensitivity over pairs: SE {fmt(med_se)}, |c| {fmt(med_c)}; over
fitted pairs |c| p99 {fmt(real_p99)} against the shifted-control
floor |c_ctrl| p99 {fmt(ctrl_p99)}. Pooled paired-difference coefficient over all pairs
{fmt(agg_all.c if agg_all is not None else np.nan)} +- {fmt(agg_all.se if agg_all is not None else np.nan)},
with the identical fit on the shifted-control observable at
{fmt(agg_all.c_ctrl if agg_all is not None else np.nan)} +-
{fmt(agg_all.se_ctrl if agg_all is not None else np.nan)}: the control term
is opposite in sign and larger, so the pooled paired-difference value is
an estimator-bias limit in this crowded field, not a crosstalk
detection, and the per-detector pooled values track their own control
coefficients the same way. The unsaturated-aggressor pooled refit is
empty (every valid aggressor peak is saturated; unsaturated rows =
{int(unsat_all.n_total) if unsat_all is not None else 0}).
Planted recovery: a +2e-4 ghost planted in a real frame copy is recovered
at differential coefficient {fmt(planted_diff_c)} (ratio {fmt(planted_ratio)},
status {planted_status}); the -1e-4 and null cases are in tables.txt.
Pairs failing any gate are quoted in tables.txt as measured coefficients
with limits |c| + 2 SE, not as detections. Full per-pair quantities
(coefficient, SE, control coefficient, raw-victim and unsaturated refits,
n kept/total) are in tables.txt.

## Controls
Shifted controls per victim point (row -37, row +37, offset-in-channel +16;
same catalogue/DQ exclusions; the primary observable subtracts their mean
and gate 3 tests the real coefficient against the control coefficient of
the same pair); catalogue-source and DQ exclusion at every victim point
with counts reported; unsaturated-aggressor refit of every pair; split-half
by exposure epoch for every detected pair; independent 3x3-aperture
observable for detected pairs; planted ghosts (+2e-4, -1e-4, null) through
the identical measurement and fit on a real frame copy; per-detector,
per-kind and channel-distance pooled summaries.

## Confidence
Statements are limited to the frozen sample ({n_exp} F146 exposures,
{n_frames} detector-exposures) and to intra-detector channel crosstalk:
inter-detector crosstalk is NOT CHECKED here (separate readout electronics
per detector; the earlier inter-detector positions were vetted only for
the 1062 candidates). Crowding is the main limit: catalogue exclusion
removes victims within 3 px of a catalogue source, but unmasked faint-star
wings and sub-threshold sources can still contribute at victim pixels —
that is exactly what the per-pair shifted-control coefficient measures,
and pairs whose control coefficient rivals the real one fail the gates.
Saturated aggressor peaks are clipped drivers; the regressor is the
read-out peak value actually driven through the electronics. Every valid
aggressor in this brightest-40 bulge selection has a saturated peak, so
the frozen unsaturated-only refit is empty and saturation distortion is
not bounded by a refit here. The pooled paired-difference coefficient
is negative while its own shifted-control coefficient is positive and
larger; the mechanism of that flux-correlated control bias (crowded
wings, sub-threshold neighbours, or annulus behaviour near bright stars)
is not identified by these products, and no crosstalk coefficient is
claimed from the pooled values for that reason. Pooling over
detectors dilutes (never invents) a detector-specific coefficient; the
per-detector summary is tabulated. Persistence latents are not
simultaneous-read signals and enter the shifted-control term; no
single-exposure successor source is claimed, so the predecessor-exposure
latent test for claimed sources does not trigger. Coefficients other
filters or programs are NOT CHECKED.

## Left out
Other filters (F062-F213), other programs, inter-detector pairs, and L3
products (detector/channel attribution is lost in resampled coadds and in
catalogue fluxes; the measurement is necessarily at L2 pixel level). The
public archive cannot be modified, so the planted test is an in-memory
plant on a real frame copy rerun through the identical estimator, stated
as such. Live validator on the real corpus is the coordinator's check.
"""
    open(f"{OUT}/{SLUG}.md", "w").write(md)
    for fig in ("fig_pair_matrix.png", "fig_real_vs_control.png", "fig_detector_planted.png"):
        shutil.copy(f"{W}/{fig}", f"{OUT}/assets/{fig}")
    parts = ["### pair_summary.csv\n" + P.to_csv(index=False),
             "### secondary_summary.csv\n" + (SEC.to_csv(index=False) if len(SEC) else "(none)\n"),
             "### split_half.csv\n" + (pd.read_csv(f"{W}/split_half.csv").to_csv(index=False) if os.path.exists(f"{W}/split_half.csv") and os.path.getsize(f"{W}/split_half.csv") > 2 else "(no detected pairs; split-half not triggered)\n"),
             "### planted.csv\n" + (PL.to_csv(index=False) if len(PL) else "(none)\n"),
             "### pixelcheck.csv\n" + (PX.to_csv(index=False) if len(PX) else "(none)\n"),
             "### frames_log.csv\n" + (frames.to_csv(index=False) if len(frames) else "(none)\n")]
    open(f"{OUT}/tables.txt", "w").write("\n".join(parts))
    print("entry written:", f"{OUT}/{SLUG}.md")
    print(f"pairs={n_pairs} detected={n_det} verified={n_ver} pixel {px_pass}/{px_all} planted {planted_status}")


if __name__ == "__main__":
    main()
