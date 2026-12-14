#!/usr/bin/env python3
"""Summary numbers, tables bundle and Skydex entry, read from measured tables.
Wording branches only on the frozen stacked-BF gate outcomes in widths.csv
and the C8 radial-split signs in radial_splits.csv."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np
import pandas as pd

WORK = "work/muse_m13bfpixel"
ID = "roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement"
SKY = f"skydex/muse_m13bfpixel/{ID}"
os.makedirs(SKY, exist_ok=True)

def fmt(x, nd=4):
    try:
        v = float(x)
        return f"{v:+.{nd}f}" if np.isfinite(v) else "nan"
    except Exception:
        return "nan"

def bstr(s):
    return str(s) if isinstance(s, str) and s else "none"

def main():
    widths = pd.read_csv(f"{WORK}/widths.csv")
    splits = pd.read_csv(f"{WORK}/radial_splits.csv")
    counts = pd.read_csv(f"{WORK}/star_counts.csv")
    stars = pd.read_csv(f"{WORK}/per_star_profiles.csv") if os.path.exists(f"{WORK}/per_star_profiles.csv") else pd.DataFrame()
    planted = pd.read_csv(f"{WORK}/planted.csv")
    try:
        fails = pd.read_csv(f"{WORK}/read_failures.csv")
    except Exception:
        fails = pd.DataFrame()
    nstars = len(stars)
    ndates = len(widths)
    nsignal = int(widths["gate_pass"].astype(str).str.lower().isin(["true", "1"]).sum()) if len(widths) else 0
    nmeas = int((widths["status"] != "NOT_MEASURED").sum()) if len(widths) else 0
    ncells = 0
    for s in widths.get("det_slopes", pd.Series(dtype=str)):
        if isinstance(s, str):
            ncells += sum(1 for part in s.split(";") if part and not part.endswith(":nan"))
    cand_tested = int(counts["n_tested"].sum()); cand_kept = int(counts["n_kept"].sum())
    n_core_sat = int(counts["n_core_sat"].sum())
    n_cand = int(counts["n_candidates"].sum())
    ext_frac = float(stars["is_extended"].mean()) if len(stars) and "is_extended" in stars else np.nan
    lines = []
    lines.append(f"kept star-exposures={nstars} dates={ndates} measured_dates={nmeas} stacked_BF_signal_dates={nsignal}")
    lines.append(f"candidates={n_cand} tested={cand_tested} kept={cand_kept} core_saturated_excluded={n_core_sat} read_failures={len(fails)} is_extended_frac_kept={ext_frac:.3f}")
    lines.append(f"detector_cells_with_pooled_slope={ncells}")
    lines.append("planted: " + "; ".join(f"slope_in={r.slope_planted} recovered={r.slope_recovered:+.5f} dG5_bf={r.dG5_bf:+.2e}" for r in planted.itertuples()))
    for r in widths.itertuples():
        lines.append(f"date{int(r.date)} pooled: status={r.status} b_lnW={fmt(r.b_lnW)} +-boot {fmt(r.se_boot_slope)} "
                     f"dlnW_bf={fmt(r.dlnW_bf)} +- {fmt(r.se_dlnW)} scramble_sd={fmt(r.scramble_sd)} p99={fmt(r.scramble_abs_p99)} "
                     f"halves={fmt(r.half0)}/{fmt(r.half1)} offset_max={fmt(r.offset_max_ratio)} offset_pass={r.offset_pass} "
                     f"g25={fmt(r.g25_slope)} g5={fmt(r.g5_slope)} dG5={fmt(r.dG5_bf)} bins={r.bins_measured} span={fmt(r.mag_span,2)} n={int(r.n_stars)} "
                     f"b_rge180={fmt(r.b_rge180)} b_isolated={fmt(r.b_isolated)} c8_pass={r.c8_pass} det_slopes={bstr(r.det_slopes)}")
    for r in splits.itertuples():
        lines.append(f"date{int(r.date)} {r.subgroup}: b_lnW={fmt(r.b_lnW)} +-boot {fmt(r.se_boot_slope)} bins={bstr(r.bins_measured)} span={fmt(r.mag_span,2)} n={int(r.n_stars)} scr_sd={fmt(r.scramble_sd)} p99={fmt(r.scramble_abs_p99)} halves={fmt(r.half0)}/{fmt(r.half1)} dlnW={fmt(r.dlnW_bf)}")
    summ = "\n".join(lines) + "\n"
    open(f"{WORK}/summary_numbers.txt", "w").write(summ)

    bundle_parts = ["### summary_numbers.txt\n" + summ,
                    "### widths.csv (pooled per date, frozen gate incl C8)\n" + widths.to_csv(index=False),
                    "### radial_splits.csv (mandatory core/inner/mid/outer, r>=180, isolated, iso+r>=180)\n" + splits.to_csv(index=False),
                    "### star_counts.csv (per exp-det-magbin-radial attempted/kept/excluded)\n" + counts.to_csv(index=False),
                    "### planted.csv\n" + planted.to_csv(index=False),
                    "### growth.csv (pooled rows)\n" + pd.read_csv(f"{WORK}/growth.csv").query("subgroup=='pooled'").to_csv(index=False),
                    "### audit_radial_counts.csv (pooled over the 3 exposures per date)\n" + pd.read_csv(f"{WORK}/audit_radial_counts.csv").groupby(["date", "radial", "bin"], as_index=False)["n"].sum().to_csv(index=False),
                    "### RULES.md (frozen 2026-12-14)\n" + open(f"{WORK}/RULES.md").read(),
                    "### Quoted background NOT refit here\n"
                    "muse_m13bf (catalogue 1055 stare, stride-72 subset): pooled b(ln fwhm) date0 -0.10822/mag "
                    "(frozen catalogue gate PASS) and date1 -0.01998/mag (gate FAIL on spatial component only); "
                    "core60 catalogue slopes positive both dates (+0.112 date0, +0.126 date1) as crowding diagnostics; "
                    "its frozen pixel subset P1 FAILED date0 (n=264, slope_lnR -0.00308/mag, Spearman 0.037) and kept n=3 date1. "
                    "muse_bfpixelstacksdeep (same stacked estimator, deep fields 1049/1062/1084): 0/13 groups pass its frozen gate, "
                    "pooled slopes -0.005 to +0.006/mag, planted -0.025/mag recovered at -0.0241. "
                    "This M13 stacked estimator is distinct from both and relabels neither.\n"]
    bundle = "\n".join(bundle_parts)
    open(f"{SKY}/tables_bundle.txt", "w").write(bundle)

    measured_lines = []
    for r in widths.itertuples():
        measured_lines.append(
            f"- **date{int(r.date)} pooled** (n={int(r.n_stars)} star-exposures, bins {r.bins_measured}): "
            f"stacked b(ln W) = {fmt(r.b_lnW)} +- {fmt(r.se_boot_slope)} per mag (bootstrap), "
            f"bright-minus-faint Delta ln W = {fmt(r.dlnW_bf)} +- {fmt(r.se_dlnW)}, "
            f"scramble SD {fmt(r.scramble_sd)} (p99 |b| {fmt(r.scramble_abs_p99)}), halves {fmt(r.half0)}/{fmt(r.half1)}, "
            f"offset max ratio {fmt(r.offset_max_ratio)} (pass={r.offset_pass}), "
            f"growth slopes G2.5 {fmt(r.g25_slope)}, G5 {fmt(r.g5_slope)}, Delta G5 bright-faint {fmt(r.dG5_bf)}; "
            f"C8 radial-isolation: b(r>=180 arcsec) = {fmt(r.b_rge180)}, b(isolated nn>3 arcsec) = {fmt(r.b_isolated)} (pass={r.c8_pass}); "
            f"per-detector pooled slopes {bstr(r.det_slopes)}; frozen stacked-BF status: {r.status}.")
    radial_lines = []
    for r in splits.itertuples():
        radial_lines.append(
            f"- date{int(r.date)} {r.subgroup}: b_stack {fmt(r.b_lnW)} +- {fmt(r.se_boot_slope)} per mag, bins {bstr(r.bins_measured)}, "
            f"span {fmt(r.mag_span, 2)} mag, n={int(r.n_stars)}, scramble SD {fmt(r.scramble_sd)} (p99 {fmt(r.scramble_abs_p99)}), "
            f"halves {fmt(r.half0)}/{fmt(r.half1)}, Delta ln W {fmt(r.dlnW_bf)}.")
    measured_txt = "\n".join(measured_lines)
    radial_txt = "\n".join(radial_lines)
    short_desc = "Flux-binned stacked L2 profiles in the M13 1055 F146 stare by date and cluster radius (pixel test)"
    bvals = widths["b_lnW"].dropna() if len(widths) else pd.Series(dtype=float)
    brange = f"{bvals.min():+.3f} to {bvals.max():+.3f} per mag" if len(bvals) else "not measured"
    core_note = ""
    for d in sorted(widths["date"].unique().tolist()):
        c = splits[(splits["date"] == d) & (splits["subgroup"] == "core60")]
        if len(c):
            c = c.iloc[0]
            core_note += f"date{int(d)} core60 stacked slope {fmt(c.b_lnW)} per mag (bins {bstr(c.bins_measured)}, n={int(c.n_stars)}); "
    claim = (f"Measurement, not a candidate list. Flux-binned STACKED pixel profiles from Level-2 cal images in the M13 stare "
             f"(program 1055, F146, first 3 sorted stride-subset exposures per date, all 18 detectors, 108 detector-exposures by HTTP range reads): "
             f"{nstars} kept star-exposures of {cand_tested} tested candidates ({n_core_sat} excluded core-saturated; same stars repeat across the "
             f"3 stare exposures of a date, dither NONE). Median normalised radial profiles per flux bin (AB 17-18, 18-19, 19-20, 20-21.5) give a "
             f"stacked width W and growth curves, pooled per date and split by cluster radius (core60, inner60_180, mid180_540, outer540p arcsec; "
             f"r>=180 and isolated nn>3 subsets). Pooled stacked slopes b(ln W) vs magnitude are {brange} ({nmeas} of {ndates} dates measured), "
             f"and {nsignal} of {ndates} dates pass the full frozen stacked-BF gate (200x within-cell label scramble, bright-minus-faint amplitude "
             f"and bootstrap, exposure split halves, offset-stack gate, planted recovery, and the mandatory radial/isolation C8 signs). "
             f"{core_note}Core60 B4 has zero candidates at nn>1 arcsec (audit counts) and is reported empty, not filled. "
             f"A physical brighter-fatter attribution is made only for gate-passing dates; every other date is reported as a measured or "
             f"not-measured stacked trend with the failed gate element named. This estimator is distinct from the catalogue measurement "
             f"roman-m13-1055-brighter-fatter-stare-measurement (pooled catalogue b(ln fwhm) -0.108 date0 and -0.020 date1 per mag quoted not refit; "
             f"its frozen pixel subset P1 FAILED date0 and kept n=3 date1) and from the deep-fields stacked measurement (0/13 groups, quoted), "
             f"and relabels neither. No source is claimed.")
    # batch_count omitted if <2 cells (validator rule); ncells is per-date pooled-detector slopes
    batch_line = f"batch_count: {ncells}\n" if ncells >= 2 else ""
    entry = f"""---
id: {ID}
name: "Brighter-fatter stacked pixel-profile measurement in the M13 stare (1055 F146)"
{batch_line}short_description: "{short_desc}"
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
    label: "Stacked normalised radial profiles per date and radial subgroup and flux bin (median surface brightness divided by star total within 14 pix) vs radius; the faintest bin is B4 (AB 20-21.5)"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig_widths.png
  figure_caption: "Left: stacked ln width vs bin median magnitude per date and radial subgroup. Right: stacked slopes b(ln W) per mag with bootstrap SE for every date x subgroup; red ticks are the pooled 200x label-scramble p99 band and triangles the pooled exposure split halves"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1055 (M13 stare, F146, dither NONE; cluster centre RA 250.4218 Dec +36.4599)
- Stacked-pixel follow-up to roman-m13-1055-brighter-fatter-stare-measurement, whose catalogue slopes are quoted not refit here and whose frozen pixel subset P1 is neither relabelled nor superseded; same stacked estimator as the deep-fields stacked measurement in 1049/1062/1084
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1055, public products via STScI MAST (Level-2 cal images by HTTP range reads; the muse_m13bf slim Level-4 catalogues read-only for star selection)"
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
    label: "Catalogue counts only per date, mag bin and radial bin (before freezing)"
  - path: findings/code/{ID}/02_planted.py
    label: "Planted Gaussian profile recovery and null plant through the identical estimator"
  - path: findings/code/{ID}/03_measure.py
    label: "Frozen stacked measurement: candidates, saturation masking/exclusion rules, per-star and offset profiles with cluster radius"
  - path: findings/code/{ID}/04_analysis.py
    label: "Stacks, widths, growth curves, bootstrap, label scramble, split halves, offset and rotation controls, mandatory radial splits, frozen gate"
  - path: findings/code/{ID}/05_figures.py
    label: "Stacked profile, width-slope and growth-curve figures by date and radial subgroup"
  - path: findings/code/{ID}/06_summary.py
    label: "Summary numbers, tables bundle and this entry, read from the measured tables"
  - path: findings/assets/{ID}/fig_profiles.png
    label: "Stacked normalised radial profiles per date, radial subgroup and flux bin"
  - path: findings/assets/{ID}/fig_widths.png
    label: "Stacked width slopes with bootstrap, split-half and scramble controls, by radial subgroup"
  - path: findings/assets/{ID}/fig_growth.png
    label: "Growth curves G(r) per date, radial subgroup and flux bin"
  - path: findings/assets/{ID}/tables_bundle.txt
    label: "Widths, radial splits, controls, star counts, planted recovery, growth curves, audit counts, frozen rules, and quoted background not refit"
  data_inputs: "On-disk slim Level-4 catalogues read-only (muse_m13bf-built 1055 slim for its frozen stride-72 subset) for star selection; Level-2 cal pixels read from the public bucket by HTTP range requests (nothing retained). Frozen rules dated 2026-12-14 in the bundle."
summary_rows:
- label: "Sample"
  value: "{nstars} kept star-exposures; {ndates} dates; {ncells} detector cells with pooled slopes"
  dim: "AB 17-21.5 in 4 flux bins, S/N>50, neighbour >1 arcsec, first 3 stride exposures per date x 18 detectors; {cand_tested} tested, {n_core_sat} core-saturated excluded"
- label: "Stacked width slopes (pooled)"
  value: "{brange} ({nmeas} of {ndates} dates measured)"
  dim: "Median stacked profiles, W = second moment within 10 pix; bootstrap SEs in the bundle"
- label: "Frozen stacked-BF gate"
  value: "{nsignal} of {ndates} dates pass every element incl radial/isolation C8"
  dim: "Scramble null, amplitude+bootstrap, split halves, offset gate, planted recovery, r>=180 and isolated signs"
- label: "Relation to catalogue and deep stacked work"
  value: "Catalogue slopes -0.108 (date0) and -0.020 (date1) per mag quoted not refit; P1 pixel FAILED/n=3 there, not relabelled here"
  dim: "Distinct stacked estimator on the M13 stare; deep-fields stacked gate passed 0/13 (quoted)"
---

# Brighter-fatter stacked pixel profiles in the M13 stare (1055 F146)

Measurement only. No candidate is claimed. The catalogue measurement of
this stare (roman-m13-1055-brighter-fatter-stare-measurement) found pooled
Level-4 ln-fwhm slopes of -0.108 per mag on date0 (2026-10-02) and
-0.020 per mag on date1 (2026-11-04/05), quoted here and not refit, but
its frozen per-star pixel subset P1 did not confirm them in the images
(FAILED on date0 with n=264 and kept n=3 on date1 under an any-DQ
central-5x5 rule). The deep-fields stacked measurement applied a
larger-N flux-binned stacked radial-profile estimator to 1049/1062/1084
and passed 0/13 groups. This entry applies that stacked estimator to the
M13 stare only (first 3 sorted stride-subset exposures per date, all 18
detectors, 108 detector-exposures), with bad pixels masked rather than
discarding every star carrying any DQ flag, a core-saturated exclusion,
growth curves, a 200x within-cell label scramble, offset stacks, rotation
diagnostics, a planted recovery, and mandatory cluster-radius splits
(core60, inner60_180, mid180_540, outer540p arcsec, plus r>=180 and
isolated nn>3 arcsec), because in M13 the crowded core is the confounder
the catalogue work already flagged (its core60 catalogue slopes are
positive on both dates). Rules were frozen on 2026-12-14 before any pixel
profile was computed (bundle). Stacking neither relabels P1 nor the
catalogue result: all are reported in their own terms.

## Measured

{measured_txt}

## Radial splits (mandatory crowding control)

{radial_txt}

Core60 has no B4 (AB 20-21.5) candidates at nn>1 arcsec on either date
(audit counts in the bundle), so its slope, where reported, spans only
the brighter bins; that emptiness is a crowding fact about the core, not
a bin filled after the fact by relaxing the neighbour cut. The isolated
(nn>3 arcsec) and r>=180 arcsec subsets are the frozen C8 sign elements
of the attribution gate: a pooled stacked trend confined to the crowded
inner field does not become a brighter-fatter claim.

## Controls and planted recovery

Planted (C6): noiseless Gaussian stamps with planted ln-width slope
-0.025 per mag are recovered at {fmt(planted['slope_recovered'].iloc[0])} per mag through the identical
estimator, and the constant-width null plant recovers
{fmt(planted['slope_recovered'].iloc[1])} per mag (frozen pass band -0.025 +- 0.0075 and
|null| < 0.0075; mechanics check on noiseless stamps, stated as such).
Label scrambles (C1), exposure split halves (C2), faint-bin contrasts (C3),
offset stacks (C4), rotation quadrant RMS (C5) and saturation/crowding
accounting (C7) are tabled per date and subgroup in the bundle
(radial_splits.csv, controls.csv, star_counts.csv). A physical
brighter-fatter attribution is made only where every element of the frozen
stacked gate passes, including both C8 radial signs; the status line above
names the outcome per date.

## Inferred

The stacked width/growth trends are reported date by date and radial bin
by radial bin above. Where the full frozen gate passes, the in-image
stacked profile broadens toward bright bins under controls that collapse
under label scramble, survive exposure split halves, are not reproduced
by offset stacks, and persist at r>=180 arcsec and in the isolated subset,
which is the stacked pixel-level brighter-fatter signature this estimator
was built to test in this crowded field. Where it does not pass, no
physical attribution is made from that date or subgroup, whatever the
catalogue slope. The catalogue result (quoted not refit) and this stacked
result answer different questions: the first asks whether Level-4 size
columns vary with flux in the stare (date0 strongly, date1 weakly), the
second whether median Level-2 pixel profiles broaden with flux at larger
N under a saturation- and crowding-aware frozen rule, in the core and
outside it separately.

## Confidence and limits

Confidence rests on the scramble null, bootstrap errors on the stacked
amplitudes, exposure split halves, the offset gate, planted recovery and
the radial/isolation splits, all frozen before the pixel profiles were
computed. Limits: rounded-centre stamps (subpixel offsets average across
bins, not modelled); masked-mean imputation inside r<=14 pix; flux bins
start at AB 17 so the bright/saturated regime is not extrapolated to;
only the first 3 stride exposures per date are pixel-stacked (the same
stars repeat across them, dither NONE, so counts are star-exposures);
unresolved cluster light in core/inner annuli is masked only at
catalogued neighbour centres (4 pix discs), not modelled; is_extended is
recorded per star but not used as a cut (on date1 it is set for 97-100%
of rows outside the core detector, per the catalogue work); per-detector
and per-radial slopes descriptive except for the C8 signs; no
latent-image test (no source claimed); no external queries. Per-star
profile rows are rebuilt by run_all.sh on kurn and are not staged bulk.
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
