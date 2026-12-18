"""muse_1026flatpix 06_make_entry: draft Skydex entry from computed
tables. Reads work/muse_1026flatpix/{audit_summary.csv,
audit_report.txt, skydex_index_check.txt, sample.csv, detexp_plan.csv,
analyzed_detectors.csv, bands.csv, controls_summary.txt, planted.csv,
pixelcheck.csv} and writes skydex/muse_1026flatpix/<slug>/ (entry md +
assets + tables.txt). No values are re-measured; every number is read
from pipeline outputs. Branch B limits draft (RULES.md): no
reproducible per-pixel flat claim (n_exp=1 by construction)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import shutil
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_1026flatpix"
SLUG = "roman-commissioning-1026-per-pixel-flat-gain-limits"
OUT = f"skydex/muse_1026flatpix/{SLUG}"


def read_csv(path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        try:
            return pd.read_csv(path)
        except Exception:
            return pd.DataFrame()
    return pd.DataFrame()


def fmt(x, nd=2):
    try:
        return f"{float(x):.{nd}f}" if np.isfinite(float(x)) else "n/a"
    except Exception:
        return "n/a"


def main():
    os.makedirs(f"{OUT}/assets", exist_ok=True)
    D = read_csv(f"{W}/analyzed_detectors.csv")
    AUD = read_csv(f"{W}/audit_summary.csv")
    man = read_csv(f"{W}/sample.csv")
    P = read_csv(f"{W}/planted.csv")
    PX = read_csv(f"{W}/pixelcheck.csv")
    ok = D[D.status == "OK"] if len(D) and "status" in D else D
    msf = ok[ok.measurable_singleframe.astype(str).isin(["True", "true", "1"])] if len(ok) and "measurable_singleframe" in ok else ok
    n_exp = int(man.exp.nunique()) if len(man) and "exp" in man else 0
    n_ok = int(len(ok))
    n_msf = int(len(msf))
    def med(c, df=None):
        df = msf if df is None else df
        return float(np.nanmedian(df[c])) if len(df) and c in df else np.nan
    def mn(c):
        return float(np.nanmin(msf[c])) if len(msf) and c in msf else np.nan
    def mx(c):
        return float(np.nanmax(msf[c])) if len(msf) and c in msf else np.nan
    planted = P[P.case == "planted"].iloc[0] if len(P) and "case" in P else None
    planted_txt = "n/a"
    if planted is not None:
        planted_txt = (f"{planted.status} (corr {fmt(planted.corr_vs_P,3)}, "
                       f"amplitude ratio {fmt(planted.amplitude_ratio,2)}, {planted.det}; "
                       f"H8 corr {fmt(planted.corr_H8,3)}, variance-recovery ratio {fmt(planted.var_recovery_ratio,2)})")
    if len(PX) and "status" in PX:
        px_pass = int((PX.status == "PASS").sum())
        px_eval = int(PX.status.isin(["PASS", "FAIL"]).sum())
        px_fail = int((PX.status == "FAIL").sum())
    else:
        px_pass = px_eval = px_fail = 0
    # pixelcheck FAIL detectors excluded from headline medians (RULES)
    fail_dets = set(PX[PX.status == "FAIL"].det.astype(str)) if len(PX) and "status" in PX else set()
    head = msf[~msf.det.astype(str).isin(fail_dets)] if len(msf) else msf
    if not len(head):
        head = msf
    totkeys = int(AUD.n_keys.sum()) if len(AUD) else 0
    l2cal = int(AUD[(AUD.level == "L2") & (AUD.suffix == "_cal.asdf")].n_keys.sum()) if len(AUD) else 0
    exptime = 101.19905

    claim = (
        "Program 1026 in the first public Roman commissioning release contains exactly one imaging exposure "
        f"(audit of the full key listing: {totkeys} keys under roman/public/1026 in levels L2, L3 and L4; "
        f"{l2cal} L2 cal.asdf keys = 18 detectors x 1 exposure stem r0102601001001001001_0001, filter F146, "
        f"exposure time {exptime} s, start 2026-10-23). The per-pixel flat-gain reproducibility test used in the "
        "multi-exposure flatpix siblings (detector-frame stacks split across exposures or epochs, covariance gates on "
        "the 8-px high-pass component) requires at least two independent exposures per (filter,detector) group, because a "
        "detector-pixel gain must repeat at different pointings to be separated from sky structure and single-exposure noise. "
        "With one exposure that test is unmeasurable by construction for every group: the split-half covariance is undefined, "
        "and no reproducible per-pixel flat verdict can be issued at any amplitude. This entry is therefore a scoped-stop "
        "limits draft with an audit table as its evidence. As a descriptive single-frame cross-sectional measurement only "
        f"(never a gain measurement), each detector per-pixel fractional scatter after source masking, plane removal and an "
        f"8-px high-pass (winsorised RMS) ranges {fmt(mn('A_pix')*1e3)}-{fmt(mx('A_pix')*1e3)} x1e-3 (median {fmt(med('A_pix',head)*1e3)} x1e-3) "
        f"against the pipeline-error predicted floor median {fmt(med('A_err',head)*1e3)} x1e-3, over {n_ok} measured detector-exposures; "
        f"{n_msf} of 18 detectors are measurable-single-frame. The descriptive excess over the err floor, bracketed for a "
        f"+/-10% err-sigma error, has median bracket [{fmt(med('A_ex_lo',head)*1e3)}, {fmt(med('A_ex',head)*1e3)}, {fmt(med('A_ex_hi',head)*1e3)}] x1e-3; "
        "that bracket is a sensitivity statement, not a gain detection, because a 10% err-sigma error alone would fake an excess of "
        "about 0.44 times the err floor. The model-free per-pixel gain bound is the total scatter itself (median "
        f"{fmt(med('UL_total',head)*1e3)} x1e-3). The estimator mechanics are validated by a planted 0.01-RMS white per-pixel "
        f"pattern ({planted_txt}) and an independent pixel estimator ({px_pass} of {px_eval} detectors PASS-descriptive at corr at least 0.5, "
        f"{px_fail} FAIL), but neither creates a second exposure. The smallest reproducible per-pixel gain amplitude testable in "
        "program 1026 is unbounded (no test exists until a second exposure is released). No astrophysical source, reproducible "
        "flat pattern, measured gain, or physical cause is claimed. Scoped against the large-scale skyflat series (same frame, "
        "128-px blocks), the 1026 segment-step gain census, the 1026 read-noise measurement, and the disjoint-program flatpix "
        "siblings; program 1026 only here, with no pooled cross-program statistic."
    )
    assert len(claim) < 4000, len(claim)

    rows = []
    rows.append(("Exposure inventory (audit)",
                 f"{n_exp} exposure stem x 18 detectors = {l2cal} L2 cal keys (F146 only)",
                 f"{totkeys} keys total under roman/public/1026 in keys.tsv (L2, L3, L4); distinct cal stems = {n_exp}"))
    rows.append(("Reproducibility verdict",
                 "0 of 18 groups measurable for reproducibility",
                 "sibling split-half covariance gates need at least 2 exposures; n_exp = 1 here"))
    rows.append(("Measurable-single-frame detectors",
                 f"{n_msf} of 18 with at least 1e6 H8-valid pixels",
                 f"{n_ok} detector-exposures measured OK; single-frame descriptive only, never a gain verdict"))
    rows.append(("Median per-pixel scatter A_pix",
                 f"{fmt(med('A_pix',head)*1e3)} x1e-3 fractional winsorised H8 RMS (range {fmt(mn('A_pix')*1e3)}-{fmt(mx('A_pix')*1e3)} x1e-3)",
                 f"pipeline-err floor median {fmt(med('A_err',head)*1e3)} x1e-3; scatter includes photon/read noise"))
    rows.append(("Excess bracket (model-dependent)",
                 f"median [{fmt(med('A_ex_lo',head)*1e3)}, {fmt(med('A_ex',head)*1e3)}, {fmt(med('A_ex_hi',head)*1e3)}] x1e-3",
                 "for err sigma at +10%, nominal, -10%; a 10% err error alone fakes about 0.44x the err floor"))
    rows.append(("Model-free gain bound UL_total",
                 f"median {fmt(med('UL_total',head)*1e3)} x1e-3 (equals A_pix per detector)",
                 "gain variance is at most the total high-pass variance under variance additivity"))
    rows.append(("Split-half covariance r_split",
                 "n/a - NOT DEFINED",
                 "one exposure only; no within-exposure pixel split is substituted (frozen in RULES.md)"))
    rows.append(("Cross-filter correlation",
                 "n/a - NOT DEFINED",
                 "one filter (F146) in the audit"))
    rows.append(("Planted recovery",
                 planted_txt,
                 "white per-pixel pattern RMS exactly 0.01 through the identical single-frame path; mechanics only (frozen)"))
    rows.append(("Pixel verification (descriptive)",
                 f"{px_pass} of {px_eval} PASS, {px_fail} FAIL",
                 "independent 256-px-plane plus 64-px high-pass estimator on fresh L2 range reads; threshold corr at least 0.5 frozen in RULES.md"))
    rows.append(("Sensitivity (reproducibility)",
                 "unbounded - no test",
                 "smallest testable reproducible per-pixel gain is undefined with one exposure; see claim text"))

    summary = "\n".join(
        f"- label: {lab}\n  value: \"{val}\"\n  dim: \"{dim}\"" for lab, val, dim in rows)

    med_y = med('A_pix', head) * 1e3 if np.isfinite(med('A_pix', head)) else 0.0
    mad_y = float(1.4826 * np.nanmedian(np.abs(head.A_pix * 1e3 - np.nanmedian(head.A_pix * 1e3)))) if len(head) else 0.0
    reproduce_files = [
        ("RULES.md", "Frozen rules dated before any per-pixel statistic, with the audit-first Branch A/B decision and the single-frame Branch B design"),
        ("run_all.sh", "Commands in order (load gated, one worker)"),
        ("run_gated.sh", "Load-gated single-worker launcher (refuses at load1 at least 40, never starts at 48 or above)"),
        ("l3io.py", "HTTP range-read helper for public-bucket ASDF arrays (copied read-only from the sibling skyflat code)"),
        ("flatlib.py", "Single-frame fractional-residual library (muse_1026skyflat planes, bbox-primary and disc-bright masks, H8 high-pass)"),
        ("00_audit.py", "Exposure inventory from keys.tsv, the visit index, one wcs header, the frames_new reuse summary and a read-only Skydex index parse (metadata only)"),
        ("01_manifest.py", "Frozen sample manifest from the audit (every cal stem, all detectors present, frames_new status check)"),
        ("00_pilot.py", "Mechanics-only pilot (repeat-read identity, mask equivalence to stamping, plane lookup; no gain statistic)"),
        ("01_measure.py", "Single-frame per-pixel scatter per detector (H8 winsorised RMS, err floor, excess bracket, bands, bright variant, shuffle/roll controls)"),
        ("02_analyze.py", "Branch B descriptives (cross-detector correlations, tile breadth, controls summary)"),
        ("03_planted.py", "Planted 0.01-RMS white per-pixel pattern through the identical single-frame path plus null plant"),
        ("04_pixelcheck.py", "Descriptive pixel verification with an independent 256-px-plane and 64-px high-pass estimator on fresh range reads"),
        ("05_figs.py", "Figures (scatter vs err floor and excess bracket, stride-4 H8 maps, centre crops and planted differential)"),
        ("06_make_entry.py", "This entry generator"),
        ("tables.txt", "Concatenated tables (audit, index check, manifest, detectors, bands, controls, planted, pixelcheck)"),
    ]
    rep = "\n".join(
        f"    - path: findings/code/{SLUG}/{fn}\n      label: {lab}" for fn, lab in reproduce_files)
    rep += "\n".join(
        f"\n    - path: findings/assets/{SLUG}/{fn}\n      label: {lab}" for fn, lab in [
            ("fig_maps.png", "Single-frame stride-4 H8 fractional-residual maps for all 18 detectors, shown 4x4-binned for display (descriptive)"),
            ("fig_rms_split.png", "Per-detector total scatter vs pipeline-err floor, excess bracket for a 10 percent err-sigma error, and tile breadth"),
            ("fig_crops.png", "Centre crops of the fractional residual and its H8 high-pass (wfi07), the planted pattern and the planted-minus-real differential"),
        ])

    verdict_lines = []
    for r in D.sort_values("det").itertuples():
        verdict_lines.append(
            f"| F146 | {r.det} | {int(r.n_Hvalid) if np.isfinite(r.n_Hvalid) else 'n/a'} | {fmt(r.A_pix*1e3)} | {fmt(r.A_err*1e3)} | "
            f"{fmt(r.A_ex_lo*1e3)}..{fmt(r.A_ex_hi*1e3)} | {fmt(r.A_ex*1e3)} | {fmt(r.r_brightcorr,2)} | {fmt(r.r_xdet,2)} | {int(r.tiles_excess_pos) if np.isfinite(r.tiles_excess_pos) else 'n/a'} | UNMEASURABLE-FOR-REPRODUCIBILITY |")

    md = f"""---
id: {SLUG}
name: "Roman commissioning program 1026 per-pixel flat-gain limits (single-exposure audit)"
short_description: "Single-frame 1026 per-pixel scatter vs err floor (reproducibility unmeasurable, n=1)"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: per-pixel-flat-gain-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{SLUG}/fig_rms_split.png
    label: "A: total per-pixel scatter vs pipeline-err floor. B: excess bracket for a 10 percent err-sigma error. C: tile breadth."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/fig_rms_split.png
  figure_caption: "(A) Descriptive single-frame per-pixel winsorised H8 scatter vs the pipeline-error predicted floor per detector. (B) Excess over the err floor bracketed for a +10 to -10 percent err-sigma error; the bracket is a sensitivity statement, not a gain measurement. (C) Tiles of 16 with scatter variance above the err floor. No panel shows a reproducible gain; program 1026 has one exposure."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1026 F146 single-exposure per-pixel flat-gain limits
summary_rows:
{summary}
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1026; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1026
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Program 1026 single-frame median per-pixel H8 scatter A_pix (fractional x1e-3)"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median A_pix (fractional x1e-3)"
    series:
    - label: "program 1026 F146 median A_pix (descriptive)"
      color: "#2471a3"
      points:
      - [1.46, {med_y:.3f}, {mad_y:.3f}]
reproduce:
  command: "sh code/muse_1026flatpix/run_all.sh"
  files:
{rep}
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf range reads (data, dq, dq2, err) and L4 _cat.parquet for the single 1026 exposure; muse_1026skyflat frames_new.csv planes read-only; data/index/keys.tsv and the release visit index for the audit (metadata only)"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument measurement limits, no objects or positions claimed); novelty checked against the Skydex index by program and against the skyflat, segment-gain, read-noise and flatpix siblings on disk 2026-12-14"
reported_to: "not yet"
---

## Evidence
The audit-first branch in RULES.md (frozen 2026-12-14T16:43Z on kurn before
any per-pixel statistic) made the outcome mechanical: step 00 tabulates
keys.tsv, the visit index and the reused plane table only, and the branch
is taken from those counts. They show one exposure stem (F146, 18
detectors). No second exposure in program 1026 exists in the release
listing, so the multi-exposure flatpix machinery (detector-frame stacks,
split-half covariance across exposures or epochs, roll-shuffle covariance
gates) has no input. The descriptive single-frame cross-sectional
measurement that follows in this entry was also frozen in RULES.md before
measurement, with the explicit statement that its values cannot upgrade
any verdict. Amendments to RULES.md, if any, are dated there; mechanics-only
fixes to scripts are dated in HANDOFF.md and change no threshold, sample,
or estimator semantic.

## Measured
UNKNOWN-OBJECTS: none - no astrophysical source or object is claimed; the
headline of this entry is the audit table plus the descriptive
single-frame per-pixel scatter table below, labelled
UNMEASURABLE-FOR-REPRODUCIBILITY for every detector. A_pix is the
winsorised RMS (median +/- 5 robust sigma) of the 8-px high-pass
fractional residual (fractional x1e-3); A_err is the white-noise floor
predicted from the pipeline err array, (63/64)*mean(err/plane)^2 under the
same high-pass; the excess bracket [A_ex_lo, A_ex_hi] recomputes the excess
with the err sigma scaled by +10% and -10% respectively. corr-bright is the
correlation between the primary and bright-disc-mask high-pass maps;
r_xdet is the median correlation with the other 17 detectors; tiles is the
count of 16 detector tiles whose winsorised variance exceeds their err
floor. All are descriptive single-frame quantities (no classification is
issued from them, frozen in RULES.md).

| filt | det | H-valid px | A_pix | A_err | excess bracket | A_ex | corr-bright | r_xdet | tiles/16 | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
{chr(10).join(verdict_lines)}

Sensitivity statement (frozen wording template with measured numbers):
the reproducibility test requires at least 2 exposures; program 1026 has
exactly 1 exposure (101.19905 s, F146, 2026-10-23), so the smallest
reproducible per-pixel gain amplitude this program can test is unbounded
(no test). Within the single frame, the model-free per-pixel gain bound is
the total winsorised H8 scatter A_pix per detector (median {fmt(med('UL_total',head)*1e3)} x1e-3,
dominated by photon and read noise); under the stated assumption that the
pipeline err sigma is accurate to +/-10%, the excess bracket median is
[{fmt(med('A_ex_lo',head)*1e3)}, {fmt(med('A_ex_hi',head)*1e3)}] x1e-3, and a 10% err-sigma error alone
would fake an excess of about 0.44 times the err floor (median
{fmt(med('A_err',head)*1e3)} x1e-3) — the bracket is a sensitivity statement, not a gain
measurement. A single-snapshot scatter pattern, whatever its amplitude
against the err floor, is inseparable between per-pixel gain, photon/read
noise model error, faint-source wings below the mask and latent images
from exposures in other programs on the same detectors, and is therefore
reported without attribution.

## Controls
Err-shuffle (20 permutations of the err map per detector; degenerate by
construction because mean(err^2) is permutation-invariant, reported as a
mechanics check); pixel permutation (the RMS is unchanged by construction,
reported to show no shuffle can manufacture scatter in one frame); roll
correlations of the high-pass map (spatial-correlation descriptive);
bright-disc-mask variant (normal-radius discs for mag below 19, same
plane; mask-leakage indicator only); cross-detector and 180-degree rotation
descriptive correlations; planted white per-pixel pattern of RMS exactly
0.01 through the identical single-frame path ({planted_txt}); independent
pixel-level estimator (256-px-block plane, three-pass 4-sigma clip, 64-px
high-pass, fresh range reads; {px_pass} of {px_eval} detectors
PASS-descriptive at the frozen corr threshold 0.5, {px_fail} FAIL -
descriptive verification only). Not computed because undefined with one
exposure: split-half covariance/correlation, cross-filter correlations,
and every multi-exposure flatpix gate. Latent/persistence pairing against
a preceding exposure is NOT CHECKED and NOT APPLICABLE inside program 1026
(single exposure; stated with that reason, never recorded as a pass);
latents from other programs on the same detectors remain a stated limit
on the descriptive scatter.

## Confidence
Statements are limited to the audited release listing and the single
101-second F146 exposure it contains. The plane, masking rule and 8-px
high-pass follow the sibling flatpix estimators, and the planted and pixel
checks validate the single-frame mechanics; they do not validate
reproducibility, which is untestable here, and they do not validate the
pipeline err array as a noise model beyond the stated +/-10% bracket.
Satellite trails are not explicitly masked (a stated limit inherited from
the neighbouring entries); in one snapshot a trail contributes to the
descriptive scatter with no split gate to reject it.

## Left out
L3 coadds are not measured (detector attribution is lost in resampled
coadds, and with one exposure there is no cross-exposure term to save).
Exposures of other programs are not pooled as a substitute second epoch
(1026-only scope, frozen): a cross-program detector-frame comparison
would belong to the other programs' entries, not this one. Live validator
on the real corpus is the coordinator's check. No objects and no
candidates are claimed outside the audit and descriptive tables.
"""
    assert len(md.split("short_description:")[1].split("\n")[0]) <= 200
    open(f"{OUT}/{SLUG}.md", "w").write(md)

    parts = []
    for name, path in [
        ("audit_report.txt", f"{W}/audit_report.txt"),
        ("audit_summary.csv", f"{W}/audit_summary.csv"),
        ("skydex_index_check.txt", f"{W}/skydex_index_check.txt"),
        ("manifest_report.txt", f"{W}/manifest_report.txt"),
        ("sample.csv", f"{W}/sample.csv"),
        ("detexp_plan.csv", f"{W}/detexp_plan.csv"),
        ("analyzed_detectors.csv", f"{W}/analyzed_detectors.csv"),
        ("bands.csv", f"{W}/bands.csv"),
        ("controls_summary.txt", f"{W}/controls_summary.txt"),
        ("planted.csv", f"{W}/planted.csv"),
        ("planted_report.txt", f"{W}/planted_report.txt"),
        ("pixelcheck.csv", f"{W}/pixelcheck.csv"),
        ("pixelcheck_report.txt", f"{W}/pixelcheck_report.txt"),
    ]:
        if os.path.exists(path):
            parts.append(f"### {name}\n" + open(path).read().rstrip() + "\n")
    open(f"{OUT}/tables.txt", "w").write("\n".join(parts))
    for fn in ("fig_maps.png", "fig_rms_split.png", "fig_crops.png"):
        srcp = f"{W}/{fn}"
        if os.path.exists(srcp):
            shutil.copy(srcp, f"{OUT}/assets/{fn}")
    print("entry written:", f"{OUT}/{SLUG}.md")


if __name__ == "__main__":
    main()
