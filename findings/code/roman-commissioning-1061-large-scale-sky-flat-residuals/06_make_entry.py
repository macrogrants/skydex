"""muse_1061skyflat 06_make_entry: draft Skydex entry from computed tables.

Reads work/muse_1061skyflat/{maps_summary.csv, focalplane_summary.csv,
planted.csv, controls_summary.txt, shuffle_dists.csv,
leave_one_det_out.csv, pixelcheck.csv, sample.csv, manifest_report.txt}
and writes skydex/muse_1061skyflat/<slug>/ (entry md + assets figures +
tables.txt). No sky values are re-measured; descriptive cross-filter
correlations of passing maps are computed from maps_store.npz.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

W = "work/muse_1061skyflat"
SLUG = "roman-commissioning-1061-large-scale-sky-flat-residuals"
OUT = f"skydex/muse_1061skyflat/{SLUG}"
WAVE = {"F062": 0.62, "F106": 1.06, "F146": 1.46, "F158": 1.58, "F213": 2.13}
FILTERS = ["F062", "F106", "F146", "F158", "F213"]


def pear(a, b):
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 8 or a[m].std() <= 0 or b[m].std() <= 0:
        return np.nan
    return float(np.corrcoef(a[m], b[m])[0, 1])


def main():
    os.makedirs(f"{OUT}/assets", exist_ok=True)
    M = pd.read_csv(f"{W}/maps_summary.csv")
    FP = pd.read_csv(f"{W}/focalplane_summary.csv")
    P = pd.read_csv(f"{W}/planted.csv")
    S = pd.read_csv(f"{W}/shuffle_dists.csv")
    LOO = pd.read_csv(f"{W}/leave_one_det_out.csv")
    try:
        PX = pd.read_csv(f"{W}/pixelcheck.csv")
    except Exception:
        PX = pd.DataFrame()
    SAM = pd.read_csv(f"{W}/sample.csv", dtype={"exp": str})
    mm = M[M.measurable == True].copy()
    rep = mm[mm.verdict == "REPRODUCIBLE-PATTERN"]
    n_rep = len(rep)
    n_meas = len(mm)
    n_unmeas = int((M.measurable == False).sum()) if "measurable" in M else 0
    medA8 = float(np.nanmedian(mm.A8_1e3)) if n_meas else np.nan
    medsh = float(np.nanmedian(mm.A8_shuffle_med_1e3)) if n_meas else np.nan
    medr = float(np.nanmedian(mm.r_split)) if n_meas else np.nan
    p95r = float(np.nanpercentile(S.r_sh.dropna(), 95)) if len(S) else np.nan
    fp, tot = 0, 0
    for r in mm.itertuples():
        sh = S[(S.prog == r.prog) & (S.filt == r.filt) & (S.det == r.det)]
        if len(sh) == 0:
            continue
        med_a = np.nanmedian(sh.A8_sh_1e3)
        rp95 = np.nanpercentile(sh.r_sh.dropna(), 95)
        fp += sum(1 for row in sh.itertuples()
                  if np.isfinite(row.A8_sh_1e3) and row.A8_sh_1e3 > 2 * med_a
                  and np.isfinite(row.r_sh) and row.r_sh > rp95)
        tot += len(sh)
    near = mm[(mm.gate_noise == True) & (mm.gate_repro == True) & (mm.verdict != "REPRODUCIBLE-PATTERN")]
    ens_pass = bool(len(rep) and rep.det.nunique() >= 5 and rep.filt.nunique() >= 2)
    fp_pat = FP[FP.fp_pattern == True] if len(FP) else FP.iloc[0:0]
    planted = P[P.case == "planted"].iloc[0]
    if "status" in PX.columns and len(PX):
        px_pass = int((PX.status == "PASS").sum())
        px_all = int((PX.status.isin(["PASS", "FAIL"])).sum())
        px_txt = ", ".join(f"{r.filt}/{r.det} {r.corr_pixel:.3f}" for r in PX.itertuples() if r.status == "PASS")
    else:
        px_pass, px_all, px_txt = 0, 0, ""
    agg = mm.groupby(["prog", "filt"]).agg(
        medA8=("A8_1e3", "median"), madA8=("A8_1e3", lambda s: 1.4826 * np.nanmedian(np.abs(s - np.nanmedian(s)))),
        medsh=("A8_shuffle_med_1e3", "median"), medr=("r_split", "median"),
        nrep=("verdict", lambda s: int((s == "REPRODUCIBLE-PATTERN").sum()))).reset_index()
    # descriptive cross-filter map correlations among passing maps (same detector)
    xf_txt = "none (no detector passes in two filters)"
    if n_rep:
        Z = np.load(f"{W}/maps_store.npz")
        pairs = []
        rl = list(rep.itertuples())
        for i in range(len(rl)):
            for j in range(i + 1, len(rl)):
                if rl[i].det == rl[j].det and rl[i].filt != rl[j].filt:
                    a = Z[f"1061_{rl[i].filt}_{rl[i].det}"]
                    b = Z[f"1061_{rl[j].filt}_{rl[j].det}"]
                    pairs.append(f"{rl[i].det} {rl[i].filt}-{rl[j].filt} corr {pear(a, b):+.3f}")
        if pairs:
            xf_txt = "; ".join(pairs)
    roll_span = float(SAM.roll_ref.max() - SAM.roll_ref.min())
    rep_list = ", ".join(f"{r.filt} {r.det} (A8 {r.A8_1e3:.2f}e-3, r_split {r.r_split:.2f}, "
                         f"shuffle p95 {r.r_shuffle_p95:.2f}, dilation ratio {r.A8_bright_1e3 / r.A8_1e3:.2f})"
                         for r in rep.itertuples()) or "none"
    if planted.status == "PASS":
        planted_sentence = (f"The planted quadrupole is recovered (corr {planted.corr_vs_P:.3f}, "
                            f"amplitude ratio {planted.amplitude_ratio:.2f}), so the estimator is not "
                            f"the limiting factor at the planted amplitude.")
    else:
        planted_sentence = (f"The planted recovery does NOT pass (corr {planted.corr_vs_P:.3f}, ratio "
                            f"{planted.amplitude_ratio:.2f}); per the frozen rules any reproducible-pattern "
                            f"claim is void and the result is reported as an estimator failure at this amplitude.")
    claim = (
        f"Large-scale (arcminute-to-detector) sky-flat / background residual structure is measured in Roman "
        f"commissioning program 1061 from masked L2 cal pixels, in a sample frozen on 2026-12-14 before "
        f"measurement: the single imaging night 2026-10-26/27 (5 filters F062, F106, F146, F158, F213; "
        f"9 pointings stepping 205 arcsec; second exposure of each pointing group; 45 exposures, 810 "
        f"detector-exposures, all 18 detectors; GRISM excluded). Per detector-exposure the scalar level "
        f"and plane (the PR921/PR1054 terms) are removed; the remaining 2D fractional residual pattern is "
        f"averaged over the 9 pointings in the DETECTOR frame and tested for pointing-split reproducibility "
        f"(first 5 vs last 4 pointings) against block-shuffle nulls, cross-detector and cross-filter "
        f"correlations, a 180-degree rotation control, and a doubled bright-source-mask dilation variant. "
        f"LIMITS OF THIS SINGLE-NIGHT DESIGN, stated in every verdict: the roll span is only "
        f"{roll_span:.2f} deg, so discrimination rests on the 205-arcsec pointing steps (sky content shifts "
        f"by about 3.7 arcminute bins per step while the detector does not move), not on roll changes; no "
        f"cross-epoch or cross-night reproducibility is tested, so a night-long detector-frame drift "
        f"common to all pointings cannot be separated from a static flat residual here; and a sky-fixed "
        f"pattern with correlation length much larger than the 205-arcsec step could partially masquerade "
        f"as detector-fixed, bounded by the per-frame plane removal and the named controls. RESULT: "
        f"{n_rep} of {n_meas} measurable (filter,detector) maps pass all frozen gates: {rep_list}. "
        f"{('All passing maps are classified in tables.txt (DETECTOR-SPECIFIC iff r_split - r_xdet >= 0.2). '
            if n_rep else '')}"
        f"The block-shuffle calibration gives {fp} of {tot} realisations passing the "
        f"amplitude+reproducibility gates. The frozen ensemble criterion (>=5 detectors in >=2 filters) is "
        f"{'met' if ens_pass else 'NOT met'}. The focal-plane (tile-scale) level-offset coherence across "
        f"pointings exceeds the 1000-permutation p99 in {len(fp_pat)} of {len(FP)} filters. The median "
        f"measurable map amplitude is {medA8:.3g} x1e-3 against a shuffle floor of {medsh:.3g} x1e-3. "
        f"{planted_sentence} "
    )
    if n_rep and px_all:
        claim += (f" Passing maps are pixel-verified with an independent 256-px-block clipped-mean "
                  f"estimator ({px_pass} of {px_all} PASS, corr >= 0.5 frozen gate; {px_txt}).")
    claim += (
        " Any passing map is reported as a CANDIDATE reproducible detector-frame background residual "
        "pattern of at most the measured amplitude; no astrophysical diffuse-background claim is made, "
        "no source is claimed, and no cause is attributed beyond the named controls. Scoped against "
        "PR1428 (deep fields 1049/1062/1084 post-plane pattern reproducibility, published 2026-12-14), "
        "PR921 (scalar levels), the plane-slope entry (first-order term only) and PR1076 (multiplicative "
        "star-flat residuals); program 1061 was unmeasured for this observable in the index checked "
        "2026-12-14, and the wave-27 sibling sky-flat agents cover 1054 (bulge), 1087 (Kepler), 1055 "
        "(M13) and 1020/1083 (ecliptic) only.")

    rows = []
    rows.append(("Sample measured", f"{len(M)} (filt,det) groups; {n_meas} measurable, {n_unmeas} unmeasurable",
                 "45 exposures (5 filters x 9 pointings, second exposure per pointing group), 18 detectors; "
                 "810 detector-exposures newly range-read; single night 2026-10-26/27 UTC"))
    rows.append(("Maps passing ALL frozen gates", f"{n_rep} of {n_meas} measurable maps",
                 "candidate reproducible detector-frame residual patterns: " +
                 (", ".join(f"1061 {r.filt} {r.det}" for r in rep.itertuples()) if n_rep else "none")))
    rows.append(("Pixel-level verification", f"{px_pass} of {px_all} finalists PASS" if px_all else "no finalists to verify",
                 "independent re-read of finalists' L2 frames, 256-px blocks, 3-pass 4-sigma-clipped means, own plane; frozen gate corr >= 0.5; " + px_txt))
    rows.append(("Shuffle false-positive calibration", f"{fp} of {tot} block-shuffle realisations pass gates 1+2",
                 "per-map 20 realisations, plane refitted per realisation (seed 20261214)"))
    rows.append(("Median amplitude A8", f"{medA8:.3g} x1e-3 (fractional, arcmin-scale post-plane RMS)",
                 f"shuffle-floor median {medsh:.3g} x1e-3; A8 is the pointing-mean map RMS over cross-pointing-valid 55.9-arcsec bins"))
    rows.append(("Pointing-split reproducibility", f"median r_split {medr:.3f} vs pooled shuffle p95 {p95r:.3f}",
                 "first 5 vs last 4 pointings; roll span only " + f"{roll_span:.2f} deg (single night, see claim limits)"))
    rows.append(("Near-passes excluded by the frozen dilation gate", f"{len(near)} maps pass amplitude+reproducibility but fail or are unmeasurable under dilation",
                 "frozen rule requires a measurable x2 bright-mask variant with ratio >= 0.5 and r_split_bright >= 0.5; see maps_summary in tables.txt"))
    if n_rep:
        rows.append(("Classifications", str({k: int(v) for k, v in rep.classification.value_counts().items()}),
                     "DETECTOR-SPECIFIC iff r_split - r_xdet >= 0.2; FIELD-COMMON iff r_xdet >= r_split - 0.05"))
        rows.append(("Filter-common flag", f"{int(rep.flag_filter_common.sum())} of {n_rep} (r_xfilt >= 0.5)",
                     "median cross-filter map correlation per detector within 1061"))
        rows.append(("Cross-filter agreement among passers", xf_txt,
                     "descriptive post-gate correlation over common valid bins of passing same-detector filter pairs"))
    rows.append(("Focal-plane (tile-scale) coherence",
                 f"{len(fp_pat)} of {len(FP)} filters with C_fp > label-permutation p99" if len(FP) else "n/a",
                 "18-detector fractional post-plane level offsets per pointing; 1000 within-pointing label permutations; slot-plane gradient fit not done (no slot geometry assumed)"))
    rows.append(("Ensemble criterion", ("met (>=5 detectors in >=2 filters)" if ens_pass else "NOT met"),
                 "frozen rule: >= 5 of 18 detectors REPRODUCIBLE-PATTERN in >= 2 filters of 1061"))
    rows.append(("Planted recovery", f"corr {planted.corr_vs_P:.3f}, amplitude ratio {planted.amplitude_ratio:.2f} [{planted.status}]",
                 "quadrupole P=1e-3*(u^2-v^2)/2 injected into all 9 pointings of one (filter,detector); whole pipeline rerun"))
    sr = "\n".join(f'- label: {l}\n  value: "{v}"\n  dim: "{d}"' for l, v, d in rows)

    id_list = [f"Roman WFI 1061 {r.filt} {r.det} sky-flat residual pattern" for r in rep.itertuples()]
    if not id_list:
        id_list = ["Roman WFI program 1061 sky-flat residual pattern measurement"]
    id_lines = "\n".join(f"- {s}" for s in id_list)
    vrows = "\n".join(
        f"| 1061 | {r.filt} | {r.det} | {int(r.n_pointings) if hasattr(r, 'n_pointings') else int(r.n_dates)} | {r.A8_1e3:.2f} | "
        f"{r.A8_shuffle_med_1e3:.2f} | {r.r_split:.2f} | {r.r_shuffle_p95:.2f} | "
        f"{r.A8_bright_1e3 / r.A8_1e3:.2f} | {r.r_split_bright:.2f} | {r.r_xdet:.2f} | {r.classification} |"
        for r in rep.itertuples())

    series = []
    for filt in FILTERS:
        sub = agg[agg.filt == filt]
        if len(sub):
            r = sub.iloc[0]
            series.append(f'    - label: "1061 {filt} median A8"\n      color: "#2471a3"\n      points:\n      - [{WAVE[filt]}, {r.medA8:.4g}, {r.madA8:.3g}]')

    md = f"""---
id: {SLUG}
name: "Roman commissioning: large-scale sky-flat / background residual pattern reproducibility in program 1061 (9 pointings by 5 filters, single night)"
short_description: "Post-plane masked-sky residual pattern per detector/filter in 1061 vs pointing-split, shuffle and mask-dilation controls"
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
    label: "A: real vs shuffle amplitude. B: pointing-split r vs null. C: r distributions."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/fig_rms_split.png
  figure_caption: "(A) Real arcminute-scale amplitude A8 vs the block-shuffle floor per measurable (filter,detector) map in 1061; stars mark maps passing all frozen gates. (B) Pointing-split reproducibility r_split against the shuffled p95; the dashed line is the frozen r>=0.5 gate. (C) Split-half r distributions, real vs shuffled. Single night, roll span about 0.18 deg; see claim limits."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
{id_lines}
summary_rows:
{sr}
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-filter median measurable arcminute-scale post-plane residual amplitude A8 (fractional x1e-3) with MAD, against the block-shuffle floor"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median A8 (fractional x1e-3)"
    series:
{chr(10).join(series)}
reproduce:
  command: "sh code/muse_1061skyflat/run_all.sh"
  files:
    - path: findings/code/{SLUG}/RULES.md
      label: Frozen rules dated 2026-12-14 before any 1061 background statistic, with single-night limits
    - path: findings/code/{SLUG}/run_all.sh
      label: Commands in order (gated)
    - path: findings/code/{SLUG}/run_gated.sh
      label: Load-gated single-worker launcher (wait while load>=40, never>=48, nice19 ionice3, thread vars=1)
    - path: findings/code/{SLUG}/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_skyflat)
    - path: findings/code/{SLUG}/01_manifest.py
      label: Frozen sample manifest (9 pointings x 5 filters, second exposure per pointing group, metadata only)
    - path: findings/code/{SLUG}/02_measure.py
      label: L2 range reads, catalogue masking (discs plus bbox), 5-sigma clip, 128-px block grids, primary and bright planes
    - path: findings/code/{SLUG}/03_analyze.py
      label: Frozen per-(filter,detector) statistics (arcmin maps, A8/A32, pointing-split r, shuffle and C2 to C6 controls, focal-plane coherence)
    - path: findings/code/{SLUG}/04_planted.py
      label: Quadrupole injection through the whole pipeline plus null plant
    - path: findings/code/{SLUG}/07_pixelcheck.py
      label: Finalist pixel-level verification with an independent 256-px-block clipped-mean estimator on fresh L2 range reads
    - path: findings/code/{SLUG}/05_figs.py
      label: Figures (mean residual maps per filter, amplitude vs shuffle floor, pointing-split r, focal-plane offsets)
    - path: findings/code/{SLUG}/06_make_entry.py
      label: This entry generator
    - path: findings/code/{SLUG}/tables.txt
      label: Concatenated tables (maps_summary, focalplane_summary, planted, pixelcheck, leave-one-detector-out, per-filter aggregate)
    - path: findings/assets/{SLUG}/fig_maps.png
      label: Mean fractional residual maps, 18 detectors per filter, common scale
    - path: findings/assets/{SLUG}/fig_rms_split.png
      label: Amplitude vs shuffle floor; pointing-split r vs null; r distributions
    - path: findings/assets/{SLUG}/fig_focalplane.png
      label: Focal-plane (tile-scale) fractional level-offset patterns per filter and pointing
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf range reads and L4 _cat.parquet; data/index/exposures_1061.csv for the frozen sample"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-pattern measurement, no objects or positions claimed); novelty checked against the Skydex index, PR1428 and the wave-27 sibling agents on 2026-12-14"
reported_to: "not yet"
---

## Evidence
Sample and estimator frozen in RULES.md (2026-12-14) before any 1061
background statistic. The estimator is the PR1428 one (muse_skyflat,
deep fields 1049/1062/1084) with the frozen adaptations listed in
RULES.md: the reproducibility unit is the pointing (9 pointings, one
night) instead of the date, no grids are reused, and the focal-plane
test is the coherence-plus-permutation form without a slot-plane
gradient fit. This entry therefore measures the same post-plane term
PR1428 measured, in the one remaining commissioning program in the
wave-27 sky-flat set, with single-night limits stated in the claim.

## Measured
UNKNOWN-OBJECTS: none — no astrophysical source or object is claimed;
the headline is the verdict table below, a flat-field / background
residual pattern measurement (an instrument-product observable).
Verdict counts over the {len(M)} frozen (filter,detector) groups:
{n_meas} measurable, of which {n_rep} REPRODUCIBLE-PATTERN and
{n_meas - n_rep} NO-REPRODUCIBLE-PATTERN; {n_unmeas} UNMEASURABLE.
Frozen gates: A8 > 2x block-shuffle floor; pointing-split
r_split >= 0.5 and > per-map shuffle p95; x2 bright-mask dilation
A8_bright/A8 >= 0.5 and r_split_bright >= 0.5. DETECTOR-SPECIFIC iff
r_split - r_xdet >= 0.2. Reproducibility here means across the 9
pointings within one night at fixed roll (span {roll_span:.2f} deg);
it does not establish cross-night stability.

| filt | det | pointings | A8 | shuf floor | r_split | shuf p95 | A8b/A8 | r_split_bright | r_xdet | classification |
|---|---|---|---|---|---|---|---|---|---|---|
{vrows}

Pixel verification of finalists with the independent 256-px-block
clipped-mean estimator: {px_pass} of {px_all} PASS at the frozen
corr >= 0.5 gate ({px_txt}). Cross-filter agreement among passing
same-detector maps: {xf_txt}. {n_meas - n_rep} measurable maps show
no reproducible pattern (median A8 {medA8:.3g}e-3 vs shuffle floor
{medsh:.3g}e-3; {fp} of {tot} shuffle realisations pass the
amplitude+reproducibility gates). Focal-plane (tile-scale)
level-offset coherence across pointings: {len(fp_pat)} of {len(FP)}
filters above the label-permutation p99. Full per-map quantities in
tables.txt.

## Controls
Block-shuffle (20 realisations per map, plane refitted per
realisation; also the false-positive calibration); pointing-split
halves (first 5 vs last 4 pointings, 205-arcsec steps, roll span
{roll_span:.2f} deg); cross-detector and cross-filter map
correlations; 180-degree rotation; doubled bright-source-mask
dilation; leave-one-detector-out; focal-plane detector-label
permutation (1000 per filter); planted quadrupole through the whole
pipeline (corr {planted.corr_vs_P:.3f}, amplitude ratio
{planted.amplitude_ratio:.2f}, status {planted.status}); finalist
pixel-level re-measurement with fresh range reads.

## Confidence
Statements are limited to the frozen sample (45 exposures, 810
detector-exposures, one night) and the 55.9-arcsec bin scale; the
128-px block medians, masking rule and plane removal follow PR1428
exactly. Persistence/latent images are bounded by block medians, the
5-sigma clip and the bright-mask dilation variant; a direct
preceding-exposure latent pairing was NOT run (no single-pointing
feature is claimed). Satellite trails are not explicitly masked; any
trail-driven structure is expected to fail the pointing-split gate.
A sky-fixed pattern smooth on scales much larger than the 205-arcsec
pointing step is only partly separated by this design (see claim).

## Left out
L3 coadd pixels are not measured (detector attribution is lost in
resampled coadds; the tile-scale term is addressed by the focal-plane
observable). Sky-frame stacking is not attempted. The focal-plane
slot-plane gradient fit of PR1428 is not done (no slot geometry was
assumed). Live validator on the real corpus is the coordinator's
check. No objects, no candidates outside the instrument-pattern
verdicts. Figures were written by script and size-checked; the agent
did not view them (coordinator views via scp).
"""
    open(f"{OUT}/{SLUG}.md", "w").write(md)
    import shutil
    for fig in ("fig_maps.png", "fig_rms_split.png", "fig_focalplane.png"):
        shutil.copy(f"{W}/{fig}", f"{OUT}/assets/{fig}")
    parts = [f"### maps_summary.csv\n" + M.to_csv(index=False),
             f"### focalplane_summary.csv\n" + FP.to_csv(index=False),
             f"### planted.csv\n" + P.to_csv(index=False),
             f"### pixelcheck.csv\n" + (PX.to_csv(index=False) if len(PX) else "(no finalists)\n"),
             f"### leave_one_det_out.csv\n" + LOO.to_csv(index=False),
             f"### per_filter_aggregate.csv\n" + agg.to_csv(index=False),
             f"### shuffle_p95_by_map.csv\n" +
             S.groupby(["prog", "filt", "det"])["r_sh"].quantile(0.95).reset_index().rename(columns={"r_sh": "r_sh_p95"}).to_csv(index=False),
             f"### manifest_report.txt\n" + open(f"{W}/manifest_report.txt").read(),
             f"### controls_summary.txt\n" + open(f"{W}/controls_summary.txt").read()]
    open(f"{OUT}/tables.txt", "w").write("\n".join(parts))
    print("entry written:", f"{OUT}/{SLUG}.md")
    print("measurable", n_meas, "reproducible", n_rep, "ensemble", ens_pass, "fp_patterns", len(fp_pat))


if __name__ == "__main__":
    main()
