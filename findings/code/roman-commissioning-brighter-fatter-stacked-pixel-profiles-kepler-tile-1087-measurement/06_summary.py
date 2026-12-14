#!/usr/bin/env python3
"""Summary numbers, tables bundle and Skydex entry, read from measured tables.
Wording branches only on the frozen stacked-BF gate outcome in widths.csv."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np
import pandas as pd

WORK = "work/muse_kepbfpixel"
ID = "roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement"
SKY = f"skydex/muse_kepbfpixel/{ID}"
os.makedirs(SKY, exist_ok=True)

def fmt(x, nd=4):
    try:
        v = float(x)
        return f"{v:+.{nd}f}" if np.isfinite(v) else "nan"
    except Exception:
        return "nan"

def main():
    widths = pd.read_csv(f"{WORK}/widths.csv")
    counts = pd.read_csv(f"{WORK}/star_counts.csv")
    stars = pd.read_csv(f"{WORK}/per_star_profiles.csv")
    planted = pd.read_csv(f"{WORK}/planted.csv")
    try:
        fails = pd.read_csv(f"{WORK}/read_failures.csv")
    except Exception:
        fails = pd.DataFrame()
    nstars = len(stars)
    ngroups = len(widths) or 1
    gate_pass_col = widths["gate_pass"].astype(str).str.lower().isin(["true", "1"]) if len(widths) else pd.Series(dtype=bool)
    nsignal = int(gate_pass_col.sum()) if len(widths) else 0
    nmeas = int((widths["status"] != "NOT_MEASURED").sum()) if len(widths) else 0
    ncells = 0
    for s in widths.get("det_slopes", pd.Series(dtype=str)):
        if isinstance(s, str):
            ncells += sum(1 for part in s.split(";") if part and not part.endswith(":nan"))
    cand_tested = int(counts["n_tested"].sum()); cand_kept = int(counts["n_kept"].sum())
    n_core_sat = int(counts["n_core_sat"].sum())
    nexp = int(counts["exp"].nunique()) if len(counts) else 0
    ndetexp = int(counts.groupby(["exp", "det"]).ngroups) if len(counts) else 0
    lines = []
    lines.append(f"kept stars={nstars} groups={ngroups} measured_groups={nmeas} stacked_BF_signal_groups={nsignal}")
    lines.append(f"candidates tested={cand_tested} kept={cand_kept} core_saturated_excluded={n_core_sat} read_failures={len(fails)}")
    lines.append(f"exposures_in_counts={nexp} detector_exposures={ndetexp} detector_cells_with_slope={ncells}")
    if len(planted):
        lines.append("planted: " + "; ".join(f"slope_in={r.slope_planted} recovered={r.slope_recovered:+.5f} dG5_bf={r.dG5_bf:+.2e}" for r in planted.itertuples()))
    for r in widths.itertuples():
        lines.append(f"{r.prog} F{r.filt}: status={r.status} b_lnW={fmt(r.b_lnW)} +-boot {fmt(r.se_boot_slope)} "
                     f"dlnW_bf={fmt(r.dlnW_bf)} +- {fmt(r.se_dlnW)} scramble_sd={fmt(r.scramble_sd)} p99={fmt(r.scramble_abs_p99)} "
                     f"halves={fmt(r.half0)}/{fmt(r.half1)} offset_max={fmt(r.offset_max_ratio)} offset_pass={r.offset_pass} "
                     f"g25_slope={fmt(r.g25_slope)} g5_slope={fmt(r.g5_slope)} dG5_bf={fmt(r.dG5_bf)} bins={r.bins_measured} span={fmt(r.mag_span,2)} n={int(r.n_stars)}")
    summ = "\n".join(lines) + "\n"
    open(f"{WORK}/summary_numbers.txt", "w").write(summ)

    bundle_parts = ["### summary_numbers.txt\n" + summ,
                    "### widths.csv\n" + widths.to_csv(index=False),
                    "### controls.csv\n" + pd.read_csv(f"{WORK}/controls.csv").to_csv(index=False),
                    "### star_counts.csv (per exp-det-bin attempted/kept/excluded)\n" + counts.to_csv(index=False),
                    "### planted.csv\n" + planted.to_csv(index=False),
                    "### growth.csv (pooled rows)\n" + pd.read_csv(f"{WORK}/growth.csv").query("det=='pooled'").to_csv(index=False),
                    "### audit_bin_counts.csv\n" + pd.read_csv(f"{WORK}/audit_bin_counts.csv").to_csv(index=False),
                    "### RULES.md (frozen 2026-12-14)\n" + open(f"{WORK}/RULES.md").read(),
                    "### kepbf PR1479 quoted background (NOT refit here)\n"
                    "muse_kepbf (PR1479) catalogue pooled b(ln fwhm) = -0.12877 +- 0.00017 per mag on 1087 F146 "
                    "(18/18 detectors negative, amplitude A = +0.3941 in ln fwhm, frozen catalogue gate PASS). "
                    "Its per-star pixel subset P1 (any-DQ central-5x5 rule) was NOT_MEASURED: 0 of 665 stars kept "
                    "(JUMP_DET in the central 5x5 of 210/210 det-1 P1 stars). This stacked estimator is distinct "
                    "and does not relabel P1. Deep-fields stacked slopes (muse_bfpixelstacksdeep, -0.005..+0.006 per mag, "
                    "0/13 gate) are method lineage only; 1087 is disjoint from that entry.\n"]
    bundle = "\n".join(bundle_parts)
    open(f"{SKY}/tables_bundle.txt", "w").write(bundle)

    measured_lines = []
    for r in widths.itertuples():
        measured_lines.append(
            f"- **{r.prog} F{r.filt}** (n={int(r.n_stars)} kept stars, bins {r.bins_measured}): "
            f"stacked b(ln W) = {fmt(r.b_lnW)} +- {fmt(r.se_boot_slope)} per mag (bootstrap), "
            f"bright-minus-faint Delta ln W = {fmt(r.dlnW_bf)} +- {fmt(r.se_dlnW)}, "
            f"scramble SD {fmt(r.scramble_sd)} (p99 |b| {fmt(r.scramble_abs_p99)}, n_scramble {int(r.n_scramble)}), halves {fmt(r.half0)}/{fmt(r.half1)}, "
            f"offset max ratio {fmt(r.offset_max_ratio)} (pass={r.offset_pass}), "
            f"growth slopes G2.5 {fmt(r.g25_slope)}, G5 {fmt(r.g5_slope)}, Delta G5 bright-faint {fmt(r.dG5_bf)}; "
            f"per-detector slopes {r.det_slopes}; frozen stacked-BF status: {r.status}.")
    measured_txt = "\n".join(measured_lines) if measured_lines else "- NOT_MEASURED (no kept-star group in widths.csv)."
    short_desc = "Flux-binned stacked L2 radial profiles and widths for Kepler tile 1087 F146 (stacked pixel test)"
    bvals = widths["b_lnW"].dropna() if len(widths) else pd.Series(dtype=float)
    brange = f"{bvals.iloc[0]:+.4f} per mag" if len(bvals) == 1 else (f"{bvals.min():+.3f} to {bvals.max():+.3f} per mag" if len(bvals) else "not measured")
    claim = (f"Measurement, not a candidate list. Flux-binned STACKED pixel profiles from Level-2 cal images in the Kepler-tile "
             f"commissioning field 1087 F146: {nstars} kept stars in {ngroups} program-filter group (first 12 sorted stride-subset exposures, "
             f"detectors 1/9/18, {ndetexp} detector-exposures by HTTP range reads; {cand_tested} catalogue candidates tested, {n_core_sat} excluded as core-saturated). "
             f"Median normalised radial profiles per flux bin (AB 17-18, 18-19, 19-20, 20-21.5) give a stacked width W (second moment within 10 pix) "
             f"and growth curves G(r). The pooled stacked slope b(ln W) vs magnitude is {brange} "
             f"({nmeas} of {ngroups} groups measured), and {nsignal} of {ngroups} groups pass the full frozen stacked-BF gate "
             f"(200x within-cell label scramble, bright-minus-faint amplitude and bootstrap, exposure split halves, offset-stack gate, planted recovery). "
             f"A physical brighter-fatter attribution is made only if every gate element passes; otherwise the group is reported as a measured or "
             f"not-measured stacked trend with the failed gate element named. This estimator is distinct from muse_kepbf PR1479 (catalogue ln-fwhm slope "
             f"-0.12877 per mag quoted not refit; its frozen per-star pixel subset P1 was NOT_MEASURED with 0 of 665 stars kept under its any-DQ central-5x5 rule) "
             f"and does not relabel that result. No source is claimed.")
    # batch_count line omitted if <2 (validator forbids 1)
    bc_line = f"batch_count: {ncells}\n" if ncells >= 2 else ""
    planted0 = planted["slope_recovered"].iloc[0] if len(planted) >= 1 else np.nan
    planted1 = planted["slope_recovered"].iloc[1] if len(planted) >= 2 else np.nan
    entry = f"""---
id: {ID}
name: "Brighter-fatter stacked pixel-profile measurement in Kepler tile 1087 F146"
{bc_line}short_description: "{short_desc}"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: brighter-fatter-stacked-pixel-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutouts:
  - src: findings/assets/{ID}/fig_profiles.png
    label: "Stacked normalised radial profiles for Kepler tile 1087 F146 per flux bin, pooled (left) and per detector descriptive (right); median surface brightness divided by star total within 14 pix vs radius; faintest bin B4 AB 20-21.5"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig_widths.png
  figure_caption: "Left: pooled stacked ln width vs bin median magnitude for 1087 F146. Right: pooled stacked slope with bootstrap SE, exposure split halves, per-detector descriptive slopes, and the 200x label-scramble p99 band (shaded)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI Kepler tile program 1087, F146 only
- Stacked-estimator follow-up to roman-commissioning-brighter-fatter-kepler-tile-1087-measurement (muse_kepbf PR1479), whose catalogue slope is quoted not refit here and whose frozen pixel subset P1 (NOT_MEASURED, 0 kept) is neither relabelled nor superseded
- Kepler tile stacked analogue of roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement (deep fields 1049/1062/1084, disjoint programs)
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1087 (Kepler tile, F146), public products via STScI MAST (Level-2 cal images by HTTP range reads; on-disk slim Level-4 catalogues read-only for star selection)"
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
  - path: findings/code/{ID}/run_all.sh
    label: "Gated pipeline in order (load gate, audit, planted, stacked measurement, analysis, figures, entry)"
  - path: findings/code/{ID}/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/{ID}/calio.py
    label: "HTTP range reads of L2 cal arrays from the public bucket"
  - path: findings/code/{ID}/stacklib.py
    label: "Radial binning, quadrant profiles and stacked width/growth estimator"
  - path: findings/code/{ID}/01_audit.py
    label: "Slim inventory and catalogue bin counts only (before freezing)"
  - path: findings/code/{ID}/02_planted.py
    label: "Planted Gaussian profile recovery and null plant through the identical estimator"
  - path: findings/code/{ID}/03_measure.py
    label: "Frozen stacked measurement: candidates, saturation masking/exclusion rules, per-star and offset profiles"
  - path: findings/code/{ID}/04_analysis.py
    label: "Stacks, widths, growth curves, bootstrap, label scramble, split halves, offset and rotation controls, frozen gate"
  - path: findings/code/{ID}/05_figures.py
    label: "Stacked profile, width-slope and growth-curve figures"
  - path: findings/code/{ID}/06_summary.py
    label: "Summary numbers, tables bundle and this entry, read from the measured tables"
  - path: findings/assets/{ID}/fig_profiles.png
    label: "Stacked normalised radial profiles pooled and per detector"
  - path: findings/assets/{ID}/fig_widths.png
    label: "Stacked width vs flux bin and slope forest with controls"
  - path: findings/assets/{ID}/fig_growth.png
    label: "Growth curves G(r) per flux bin, pooled"
  - path: findings/assets/{ID}/tables_bundle.txt
    label: "Widths, controls, star counts, planted recovery, growth curves, audit counts, frozen rules, and the quoted kepbf PR1479 background"
  data_inputs: "On-disk slim Level-4 catalogue read-only (muse_kepbf-built 1087 stride slim, work/muse_kepbf/cat_slim1087) for star selection; Level-2 cal pixels read from the public bucket by HTTP range requests (nothing retained). Frozen rules dated 2026-12-14 in the bundle."
summary_rows:
- label: "Sample"
  value: "{nstars} kept stars; {ngroups} group (1087 F146); {ncells} detector cells with slopes"
  dim: "AB 17-21.5 in 4 flux bins, S/N>50, neighbour >2 arcsec; {cand_tested} candidates tested, {n_core_sat} core-saturated excluded"
- label: "Stacked width slope"
  value: "{brange} ({nmeas} of {ngroups} groups measured)"
  dim: "Median stacked profiles, W = second moment within 10 pix; bootstrap SEs in the bundle"
- label: "Frozen stacked-BF gate"
  value: "{nsignal} of {ngroups} groups pass every element"
  dim: "Scramble null, amplitude+bootstrap, split halves, offset gate, planted recovery"
- label: "Relation to kepbf PR1479"
  value: "Catalogue slope -0.12877 per mag quoted not refit; P1 pixel subset NOT_MEASURED (0 of 665 kept) there, not relabelled here"
  dim: "Distinct stacked estimator over {ndetexp} detector-exposures vs the P1 per-star subset"
---

# Brighter-fatter stacked pixel profiles in Kepler tile 1087 F146

Measurement only. No candidate is claimed. muse_kepbf PR1479
(roman-commissioning-brighter-fatter-kepler-tile-1087-measurement) found a
strong flux dependence in the Level-4 catalogue size columns on 1087 F146
(pooled ln-fwhm slope -0.12877 per mag, quoted here and not refit), but its
frozen per-star pixel subset P1 did not measure it in the images: under an
any-DQ central-5x5 rule it kept 0 of 665 stars (JUMP_DET in the central 5x5
of 210/210 det-1 P1 stars) and was NOT_MEASURED. This entry is the distinct
stacked estimator specified in the brief: larger-N flux-binned stacked
radial profiles from Level-2 pixels (first 12 sorted stride-subset exposures,
detectors 1/9/18), with bad pixels (DO_NOT_USE/SATURATED) masked rather than
discarding every star carrying any DQ flag, a core-saturated (r<=2.5 pix)
star exclusion, growth curves, a 200x within-cell label scramble, offset
stacks, rotation diagnostics and a planted-profile recovery. Rules were
frozen on 2026-12-14 before any pixel profile was computed (bundle).
Stacking does not relabel P1: both results are reported in their own terms.
The deep-fields stacked analogue (1049/1062/1084) is a disjoint program set
and is method lineage only.

## Measured

{measured_txt}

## Controls and planted recovery

Planted (C6): noiseless Gaussian stamps with planted ln-width slope
-0.025 per mag are recovered at {fmt(planted0)} per mag through the identical
estimator, and the constant-width null plant recovers
{fmt(planted1)} per mag (frozen pass band -0.025 +- 0.0075 and
|null| < 0.0075; mechanics check on noiseless stamps, stated as such).
Label scrambles (C1), exposure split halves (C2), faint-bin contrasts (C3),
offset stacks (C4), rotation quadrant RMS (C5) and saturation accounting
(C7) are tabled in the bundle (controls.csv, star_counts.csv).
A physical brighter-fatter attribution is made only where every element of
the frozen stacked gate passes; the status line above names the outcome.

## Inferred

The stacked width/growth trend is reported above. Where the full frozen
gate passes, the in-image stacked profile broadens toward bright bins under
controls that collapse under label scramble, survive exposure split halves,
and are not reproduced by offset stacks, which is the stacked pixel-level
brighter-fatter signature this estimator was built to test. Where it does
not pass, no physical attribution is made from this measurement, whatever
the catalogue slope in PR1479. The catalogue result (quoted not refit) and
this stacked result answer different questions: the first asks whether
Level-4 size columns vary with flux (they do, strongly), the second whether
median Level-2 pixel profiles broaden with flux at larger N under a
saturation-aware frozen rule.

## Confidence and limits

Confidence rests on the scramble null, bootstrap errors on the stacked
amplitudes, exposure split halves, the offset gate and planted recovery,
all frozen before the pixel profiles were computed. Limits: rounded-centre
stamps (subpixel offsets average across bins, not modelled); masked-mean
imputation inside r<=14 pix; slim catalogues truncate at AB 17.0 so the
bright/saturated regime is not extrapolated to; detectors 1/9/18 and the
first-12 stride-subset exposures only (not the full tile); known
defocus-like subset exposures contribute near-zero primary candidates by
the frozen is_extended cut and are counted, not special-cased;
per-detector slopes descriptive; no latent-image test (no source claimed);
no external queries. Per-star profile rows are rebuilt by run_all.sh on
kurn and are not staged bulk.
"""
    open(f"{SKY}/{ID}.md", "w").write(entry)
    import shutil
    for fn in ("fig_profiles.png", "fig_widths.png", "fig_growth.png"):
        src = f"{WORK}/{fn}"
        if os.path.exists(src):
            shutil.copyfile(src, f"{SKY}/{fn}")
    print(summ)
    print("SUMMARY_DONE")

if __name__ == "__main__":
    main()
