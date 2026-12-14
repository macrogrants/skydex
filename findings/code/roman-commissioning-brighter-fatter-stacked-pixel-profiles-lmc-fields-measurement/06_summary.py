#!/usr/bin/env python3
"""Summary numbers, tables bundle and Skydex entry, read from measured tables.
Wording branches only on the frozen stacked-BF gate outcomes in widths.csv.
Catalogue background (muse_lmcbf) is quoted, never refit."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np
import pandas as pd

WORK = "work/muse_lmcbfpixel"
ID = "roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement"
SKY = f"skydex/muse_lmcbfpixel/{ID}"
os.makedirs(SKY, exist_ok=True)

CAT_BG = ("muse_lmcbf (LMC catalogue entry roman-commissioning-brighter-fatter-lmc-fields-measurement) "
          "measured pooled exposure-demeaned b(ln fwhm) = -0.096 to -0.080 per mag in 1018 F146 epochs E1/E2 "
          "and 1006 F062-F213 (10/10 groups passing its frozen catalogue gate; bright-minus-faint amplitude "
          "0.235 to 0.317 in ln fwhm), quoted here and NOT refit. Its frozen per-star pixel subset P1 "
          "(first selected exposure of 1018 E1, 1018 E2 and 1006 F158 seg1, detectors 1/9/18, any-DQ!=0 "
          "central-5x5 exclusion) kept 0, 1 and 0 stars (101 of 102 catalogue-selected stars excluded) and "
          "therefore did not pass its frozen pixel agreement rule in any program-epoch. This stacked "
          "estimator is distinct and does not relabel P1.\n")
DEEP_BG = ("muse_bfpixelstacksdeep (deep fields 1049/1062/1084, identical stacked estimator) found pooled "
           "stacked b(ln W) = -0.005 to +0.006 per mag with 0/13 groups passing the same frozen stacked gate; "
           "quoted as estimator precedent and sensitivity context only, not refit here.\n")

def fmt(x, nd=4):
    try:
        v = float(x)
        return f"{v:+.{nd}f}" if np.isfinite(v) else "nan"
    except Exception:
        return "nan"

def glab(prog, filt):
    f = str(filt)
    return f"{prog} {f if f.startswith('F') else 'F' + f}"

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
    ngroups = len(widths)
    nsignal = int(widths["gate_pass"].astype(str).str.lower().isin(["true", "1"]).sum()) if len(widths) else 0
    nmeas = int((widths["status"] != "NOT_MEASURED").sum()) if len(widths) else 0
    ncells = 0
    for s in widths.get("det_slopes", pd.Series(dtype=str)):
        if isinstance(s, str):
            ncells += sum(1 for part in s.split(";") if part and not part.endswith(":nan"))
    cand_tested = int(counts["n_tested"].sum()); cand_kept = int(counts["n_kept"].sum())
    n_core_sat = int(counts["n_core_sat"].sum())
    ndetexp = int(counts[["prog", "filt", "exp", "det"]].drop_duplicates().shape[0]) if len(counts) else 0
    lines = []
    lines.append(f"kept stars={nstars} groups={ngroups} measured_groups={nmeas} stacked_BF_signal_groups={nsignal}")
    lines.append(f"candidates tested={cand_tested} kept={cand_kept} core_saturated_excluded={n_core_sat} read_failures={len(fails)} det_exposures={ndetexp}")
    lines.append(f"detector_cells_with_slope={ncells}")
    lines.append("planted: " + "; ".join(f"slope_in={r.slope_planted} recovered={r.slope_recovered:+.5f} dG5_bf={r.dG5_bf:+.2e}" for r in planted.itertuples()))
    for r in widths.itertuples():
        lines.append(f"{glab(r.prog, r.filt)}: status={r.status} b_lnW={fmt(r.b_lnW)} +-boot {fmt(r.se_boot_slope)} "
                     f"dlnW_bf={fmt(r.dlnW_bf)} +- {fmt(r.se_dlnW)} scramble_sd={fmt(r.scramble_sd)} p99={fmt(r.scramble_abs_p99)} "
                     f"halves={fmt(r.half0)}/{fmt(r.half1)} seg={fmt(getattr(r, 'seg1_slope', np.nan))}/{fmt(getattr(r, 'seg2_slope', np.nan))} "
                     f"offset_max={fmt(r.offset_max_ratio)} offset_pass={r.offset_pass} "
                     f"g25_slope={fmt(r.g25_slope)} g5_slope={fmt(r.g5_slope)} dG5_bf={fmt(r.dG5_bf)} bins={r.bins_measured} span={fmt(r.mag_span,2)} n={int(r.n_stars)}")
    summ = "\n".join(lines) + "\n"
    open(f"{WORK}/summary_numbers.txt", "w").write(summ)

    bundle_parts = ["### summary_numbers.txt\n" + summ,
                    "### widths.csv\n" + widths.to_csv(index=False),
                    "### controls.csv\n" + pd.read_csv(f"{WORK}/controls.csv").to_csv(index=False),
                    "### star_counts.csv (per exp-det-bin attempted/kept/excluded)\n" + counts.to_csv(index=False),
                    "### planted.csv\n" + planted.to_csv(index=False),
                    "### growth.csv (pooled rows)\n" + pd.read_csv(f"{WORK}/growth.csv").query("det=='pooled'").to_csv(index=False),
                    "### RULES.md (frozen 2026-12-14)\n" + open(f"{WORK}/RULES.md").read(),
                    "### muse_lmcbf quoted background (NOT refit here)\n" + CAT_BG,
                    "### muse_bfpixelstacksdeep quoted precedent (NOT refit here)\n" + DEEP_BG]
    bundle = "\n".join(bundle_parts)
    open(f"{SKY}/tables_bundle.txt", "w").write(bundle)

    measured_lines = []
    for r in widths.itertuples():
        measured_lines.append(
            f"- **{glab(r.prog, r.filt)}** (n={int(r.n_stars)} kept stars, bins {r.bins_measured}): "
            f"stacked b(ln W) = {fmt(r.b_lnW)} +- {fmt(r.se_boot_slope)} per mag (bootstrap), "
            f"bright-minus-faint Delta ln W = {fmt(r.dlnW_bf)} +- {fmt(r.se_dlnW)}, "
            f"scramble SD {fmt(r.scramble_sd)} (p99 |b| {fmt(r.scramble_abs_p99)}), halves {fmt(r.half0)}/{fmt(r.half1)}, "
            f"segment slopes {fmt(getattr(r, 'seg1_slope', np.nan))}/{fmt(getattr(r, 'seg2_slope', np.nan))}, "
            f"offset max ratio {fmt(r.offset_max_ratio)} (pass={r.offset_pass}), "
            f"growth slopes G2.5 {fmt(r.g25_slope)}, G5 {fmt(r.g5_slope)}, Delta G5 bright-faint {fmt(r.dG5_bf)}; "
            f"per-detector slopes {r.det_slopes}; frozen stacked-BF status: {r.status}.")
    measured_txt = "\n".join(measured_lines)
    short_desc = "Flux-binned stacked L2 radial profiles and widths in LMC fields 1018 and 1006 (stacked pixel test)"
    bvals = widths["b_lnW"].dropna() if len(widths) else pd.Series(dtype=float)
    brange = f"{bvals.min():+.3f} to {bvals.max():+.3f} per mag" if len(bvals) else "not measured"
    claim = (f"Measurement, not a candidate list. Flux-binned STACKED pixel profiles from Level-2 cal images in the LMC commissioning fields "
             f"1018 (F146 epochs E1 and E2) and 1006 (F062 to F213): {nstars} kept stars in {ngroups} program-filter/epoch groups (the frozen 40-exposure "
             f"muse_lmcbf subsets, detectors 1/9/18, {ndetexp} detector-exposures by HTTP range reads; {cand_tested} catalogue candidates tested, "
             f"{n_core_sat} excluded as core-saturated). Median normalised radial profiles per flux bin (AB 17-18, 18-19, 19-20, 20-21.5) give a stacked "
             f"width W (second moment within 10 pix) and growth curves G(r). Pooled stacked slopes b(ln W) vs magnitude are {brange} "
             f"({nmeas} of {ngroups} groups measured), and {nsignal} of {ngroups} groups pass the full frozen stacked-BF gate "
             f"(200x within-cell label scramble, bright-minus-faint amplitude and bootstrap, exposure split halves, offset-stack gate, planted recovery). "
             f"A physical brighter-fatter attribution is made only for gate-passing groups; every other group is reported as a measured or "
             f"not-measured stacked trend with the failed gate element named. This estimator is distinct from the LMC catalogue measurement "
             f"(pooled ln-fwhm slopes -0.096 to -0.080 per mag in 10/10 groups, quoted not refit; its frozen per-star pixel subset P1 kept 0/1/0 stars "
             f"and did not pass there) and does not relabel that result. No source is claimed.")
    entry = f"""---
id: {ID}
name: "Brighter-fatter stacked pixel-profile measurement in LMC fields 1018 and 1006"
batch_count: {ncells}
short_description: "{short_desc}"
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
    label: "Stacked normalised radial profiles per program-filter/epoch and flux bin (median surface brightness divided by star total within 14 pix) vs radius; the faintest bin is B4 (AB 20-21.5)"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig_widths.png
  figure_caption: "Left: stacked ln width vs bin median magnitude per program-filter/epoch. Right: pooled stacked slopes b(ln W) per mag with bootstrap SE, exposure split halves (triangles), and the 200x label-scramble p99 band (red ticks)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI LMC commissioning programs 1018 (F146 time series, epochs E1 and E2) and 1006 (8 imaging filters, segments 1 and 2 pooled)
- Stacked-estimator counterpart for the LMC fields to the catalogue measurement roman-commissioning-brighter-fatter-lmc-fields-measurement, whose catalogue slopes are quoted not refit here and whose frozen pixel subset P1 is neither relabelled nor superseded
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1018 and 1006, public products via STScI MAST (Level-2 cal images by HTTP range reads; on-disk muse_lmcbf slim Level-4 catalogues read-only for star selection)"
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
    label: "Slim inventory and catalogue bin counts only (before freezing the pixel measurement)"
  - path: findings/code/{ID}/02_planted.py
    label: "Planted Gaussian profile recovery and null plant through the identical estimator"
  - path: findings/code/{ID}/03_measure.py
    label: "Frozen stacked measurement: candidates, saturation masking/exclusion rules, per-star and offset profiles"
  - path: findings/code/{ID}/04_analysis.py
    label: "Stacks, widths, growth curves, bootstrap, label scramble, split halves, segment diagnostic, offset and rotation controls, frozen gate"
  - path: findings/code/{ID}/05_figures.py
    label: "Stacked profile, width-slope and growth-curve figures"
  - path: findings/code/{ID}/06_summary.py
    label: "Summary numbers, tables bundle and this entry, read from the measured tables"
  - path: findings/assets/{ID}/fig_profiles.png
    label: "Stacked normalised radial profiles per group and flux bin"
  - path: findings/assets/{ID}/fig_widths.png
    label: "Stacked width slopes with bootstrap, split-half and scramble controls"
  - path: findings/assets/{ID}/fig_growth.png
    label: "Growth curves G(r) per group and flux bin"
  - path: findings/assets/{ID}/tables_bundle.txt
    label: "Widths, controls, star counts, planted recovery, growth curves, frozen rules, and the quoted muse_lmcbf background"
  data_inputs: "On-disk slim Level-4 catalogues read-only (work/muse_lmcbf/cat_slim, frozen 40-exposure subsets in work/muse_lmcbf/exposures_subset.csv) for star selection; Level-2 cal pixels read from the public bucket by HTTP range requests (nothing retained). Frozen rules dated 2026-12-14 in the bundle."
summary_rows:
- label: "Sample"
  value: "{nstars} kept stars; {ngroups} program-filter/epoch groups; {ncells} detector cells with slopes"
  dim: "AB 17-21.5 in 4 flux bins, S/N>50, neighbour >1 arcsec (Amendment A2); {cand_tested} candidates tested, {n_core_sat} core-saturated excluded"
- label: "Stacked width slopes"
  value: "{brange} ({nmeas} of {ngroups} groups measured)"
  dim: "Median stacked profiles, W = second moment within 10 pix; bootstrap SEs in the bundle"
- label: "Frozen stacked-BF gate"
  value: "{nsignal} of {ngroups} groups pass every element"
  dim: "Scramble null, amplitude+bootstrap, split halves, offset gate, planted recovery"
- label: "Relation to the LMC catalogue entry"
  value: "Catalogue slopes -0.096 to -0.080 per mag quoted not refit; P1 pixel subset kept 0/1/0 stars there, not relabelled here"
  dim: "Distinct stacked estimator over the frozen 40-exposure subsets vs the P1 per-star subset"
---

# Brighter-fatter stacked pixel profiles in LMC fields 1018 and 1006

Measurement only. No candidate is claimed. The LMC catalogue measurement
(roman-commissioning-brighter-fatter-lmc-fields-measurement) found a strong
flux dependence in the Level-4 catalogue size columns (pooled ln-fwhm slopes
-0.096 to -0.080 per mag, 10/10 groups, quoted here and not refit), but its
frozen per-star pixel subset P1 did not confirm it in the images: under an
any-DQ central-5x5 rule it kept 0 stars (1018 E1), 1 star (1018 E2) and
0 stars (1006 F158 seg1), so no pixel agreement test was possible there.
This entry is the distinct stacked estimator already applied to the deep
fields (identical rules, disjoint fields): larger-N flux-binned stacked
radial profiles from Level-2 pixels over the frozen 40-exposure lmcbf
subsets (1018 F146 epochs E1/E2; 1006 eight filters pooled over segments),
detectors 1/9/18, with bad pixels (DO_NOT_USE/SATURATED) masked rather than
discarding every star carrying any DQ flag, a core-saturated (r<=2.5 pix)
star exclusion, growth curves, a 200x within-cell label scramble, exposure
split halves, a segment diagnostic, offset stacks, rotation diagnostics
and a planted-profile recovery. Rules were frozen on 2026-12-14 before any
LMC pixel profile was computed (bundle). Stacking does not relabel P1:
both results are reported in their own terms.

## Measured

{measured_txt}

## Controls and planted recovery

Planted (C6): noiseless Gaussian stamps with planted ln-width slope
-0.025 per mag are recovered at {fmt(planted['slope_recovered'].iloc[0])} per mag through the identical
estimator, and the constant-width null plant recovers
{fmt(planted['slope_recovered'].iloc[1])} per mag (frozen pass band -0.025 +- 0.0075 and
|null| < 0.0075; mechanics check on noiseless stamps, stated as such).
Label scrambles (C1), exposure split halves (C2), faint-bin contrasts (C3),
offset stacks (C4), rotation quadrant RMS (C5), saturation accounting (C7)
and segment consistency (C8) are tabled per group in the bundle
(controls.csv, star_counts.csv). A physical brighter-fatter attribution
is made only where every element of the frozen stacked gate passes; the
status line above names the outcome per group.

## Inferred

The stacked width/growth trends are reported group by group above. Where
the full frozen gate passes, the in-image stacked profile broadens toward
bright bins under controls that collapse under label scramble, survive
exposure split halves, and are not reproduced by offset stacks, which is
the stacked pixel-level brighter-fatter signature this estimator was
built to test. Where it does not pass, no physical attribution is made
from that group, whatever the catalogue slope in the LMC catalogue entry.
The catalogue result (quoted not refit) and this stacked result answer
different questions: the first asks whether Level-4 size columns vary with
flux (they do, strongly), the second whether median Level-2 pixel profiles
broaden with flux at larger N under a saturation-aware frozen rule in
these crowded fields.

## Confidence and limits

Confidence rests on the scramble null, bootstrap errors on the stacked
amplitudes, exposure split halves, the offset gate and planted recovery,
all frozen before the pixel profiles were computed. Limits: rounded-centre
stamps (subpixel offsets average across bins, not modelled); masked-mean
imputation inside r<=14 pix; neighbour masking uses slim rows only
(AB<=21.5) so fainter neighbours are unmasked; crowded-field background
annuli; slim catalogues truncate at AB 17.0 so the bright/saturated regime
is not extrapolated to; detectors 1/9/18 and the frozen 40-exposure subsets
only (not a full census); 1006 segments pooled in headline groups with the
C8 segment diagnostic tabled; per-detector slopes descriptive; no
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
