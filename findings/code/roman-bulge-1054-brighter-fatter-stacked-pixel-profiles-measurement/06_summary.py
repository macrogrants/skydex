#!/usr/bin/env python3
"""Summary numbers, tables bundle and Skydex entry, read from measured tables.
Wording branches only on the frozen stacked-BF gate outcomes in widths.csv."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import shutil
import numpy as np
import pandas as pd

WORK = "work/muse_bulgebfpixel"
ID = "roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement"
SKY = f"skydex/muse_bulgebfpixel/{ID}"
os.makedirs(SKY, exist_ok=True)

def fmt(x, nd=4):
    try:
        v = float(x)
        return f"{v:+.{nd}f}" if np.isfinite(v) else "nan"
    except Exception:
        return "nan"

def truthy(v):
    return str(v).lower() in ("true", "1")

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
    gated = widths[widths["gate_eligible"].astype(str).str.lower().isin(["true", "1"])] if len(widths) else widths
    desc = widths[~widths.index.isin(gated.index)] if len(widths) else widths
    ngated = len(gated); ndesc = len(desc)
    nsignal = int(gated["gate_pass"].map(truthy).sum()) if len(gated) else 0
    passing = [r.group for r in gated.itertuples() if truthy(r.gate_pass)] if len(gated) else []
    nmeas_gated = int((gated["status"] != "NOT_MEASURED").sum()) if len(gated) else 0
    # batch_count: (sf,filt,det) cells with a slope, ALL_F146 not double-counted
    ncells = 0
    for r in widths.itertuples():
        if r.group == "ALL_F146":
            continue
        if isinstance(r.det_slopes, str):
            ncells += sum(1 for part in r.det_slopes.split(";") if part and not part.endswith(":nan"))
    cand_tested = int(counts["n_tested"].sum()); cand_kept = int(counts["n_kept"].sum())
    cand_all = int(counts["n_candidates"].sum())
    n_core_sat = int(counts["n_core_sat"].sum())
    ndetexp = int(counts.groupby(["exp", "det"]).ngroups) if len(counts) else 0
    lines = []
    lines.append(f"kept stars={nstars} gated_groups={ngated} descriptive_groups={ndesc} measured_gated={nmeas_gated} stacked_BF_signal_gated={nsignal} passing={','.join(passing) if passing else 'none'}")
    lines.append(f"candidates tested={cand_tested} kept={cand_kept} candidates_total={cand_all} core_saturated_excluded={n_core_sat} read_failures={len(fails)} detexp_plan={ndetexp}")
    lines.append(f"detector_cells_with_slope_excl_ALL={ncells}")
    lines.append("planted: " + "; ".join(f"slope_in={r.slope_planted} recovered={r.slope_recovered:+.5f} dG5_bf={r.dG5_bf:+.2e}" for r in planted.itertuples()))
    for r in widths.itertuples():
        extra = f" c8_nn3_b={fmt(r.c8_nn3_b)} n={int(r.c8_nn3_n)} bins={r.c8_nn3_bins}" if r.group == "ALL_F146" else ""
        gnote = r.gate_note if isinstance(r.gate_note, str) and r.gate_note not in ("", "nan") else "-"
        lines.append(f"{r.group}: status={r.status} gate_note={gnote} b_lnW={fmt(r.b_lnW)} +-boot {fmt(r.se_boot_slope)} "
                     f"dlnW_bf={fmt(r.dlnW_bf)} +- {fmt(r.se_dlnW)} scramble_sd={fmt(r.scramble_sd)} p99={fmt(r.scramble_abs_p99)} "
                     f"halves={fmt(r.half0)}/{fmt(r.half1)} offset_max={fmt(r.offset_max_ratio)} offset_pass={r.offset_pass} "
                     f"g25_slope={fmt(r.g25_slope)} g5_slope={fmt(r.g5_slope)} dG5_bf={fmt(r.dG5_bf)} bins={r.bins_measured} span={fmt(r.mag_span,2)} n={int(r.n_stars)}{extra}")
    summ = "\n".join(lines) + "\n"
    open(f"{WORK}/summary_numbers.txt", "w").write(summ)

    bundle_parts = ["### summary_numbers.txt\n" + summ,
                    "### widths.csv\n" + widths.to_csv(index=False),
                    "### controls.csv\n" + pd.read_csv(f"{WORK}/controls.csv").to_csv(index=False),
                    "### star_counts.csv (per exp-det-bin attempted/kept/excluded)\n" + counts.to_csv(index=False),
                    "### planted.csv\n" + planted.to_csv(index=False),
                    "### growth.csv (pooled rows)\n" + pd.read_csv(f"{WORK}/growth.csv").query("det=='pooled'").to_csv(index=False),
                    "### RULES.md (frozen 2026-12-14)\n" + open(f"{WORK}/RULES.md").read(),
                    "### Quoted background (NOT refit here)\n"
                    "muse_bulgebf catalogue measurement for 1054 (entry roman-bulge-1054-brighter-fatter-measurement): "
                    "pooled b(ln fwhm) vs mag -0.154..-0.125 per mag in F146 subfields sf0-sf5, -0.141 pooled ALL_F146, "
                    "7/7 gated groups pass its frozen catalogue gate; isolation ladder nn>1/>2/>3 arcsec -0.142/-0.141/-0.138. "
                    "Its frozen pixel subset P1 retained zero stars under the any-DQ central-5x5 rule (NOT_MEASURED, not failed). "
                    "muse_bfpixelstacksdeep (deep fields 1049/1062/1084, disjoint programs): pooled stacked b(ln W) -0.005..+0.006 per mag, "
                    "0/13 groups pass the same frozen stacked gate; its catalogue comparison slopes are quoted there not refit here. "
                    "This bulge stacked entry does not relabel the catalogue measurement or P1.\n"]
    bundle = "\n".join(bundle_parts)
    open(f"{SKY}/tables_bundle.txt", "w").write(bundle)

    sf_gated = gated[gated["kind"] == "gated_sf"] if len(gated) else gated
    bvals = sf_gated["b_lnW"].dropna() if len(sf_gated) else pd.Series(dtype=float)
    sf_nm = [r.group for r in sf_gated.itertuples() if r.status == "NOT_MEASURED"] if len(sf_gated) else []
    if len(bvals) == 1:
        brange = (f"{float(bvals.iloc[0]):+.3f} per mag in sf0, the only subfield with a reported slope; "
                  f"{', '.join(sf_nm) if sf_nm else 'the other subfields'} NOT_MEASURED under the frozen "
                  f">=3 measured bins and >=1.5 mag bin-median span rule (3 measured bins, B1-B3; B4 unmeasured there)")
    elif len(bvals) > 1:
        brange = f"{bvals.min():+.3f} to {bvals.max():+.3f} per mag in the subfields with reported slopes"
    else:
        brange = "not measured in any subfield under the frozen span rule"
    all_row = gated[gated["group"] == "ALL_F146"]
    all_b = fmt(float(all_row["b_lnW"].iloc[0])) if len(all_row) else "nan"
    c8_txt = "not measured"
    if len(all_row):
        if np.isfinite(all_row["c8_nn3_b"].iloc[0]):
            c8_txt = f"{fmt(float(all_row['c8_nn3_b'].iloc[0]))} per mag on {int(all_row['c8_nn3_n'].iloc[0])} kept nn>3 stars (bins {all_row['c8_nn3_bins'].iloc[0]})"
        else:
            c8_txt = (f"NOT_MEASURED under the frozen measured-bin and span rule on {int(all_row['c8_nn3_n'].iloc[0])} kept nn>3 stars "
                      f"(bins {all_row['c8_nn3_bins'].iloc[0]}); no C8 slope is quoted")
    measured_lines = []
    for r in widths.itertuples():
        kind_txt = "gated" if truthy(r.gate_eligible) else "descriptive single-exposure"
        measured_lines.append(
            f"- **{r.group}** ({kind_txt}, n={int(r.n_stars)} kept stars, bins {r.bins_measured}): "
            f"stacked b(ln W) = {fmt(r.b_lnW)} +- {fmt(r.se_boot_slope)} per mag (bootstrap), "
            f"bright-minus-faint Delta ln W = {fmt(r.dlnW_bf)} +- {fmt(r.se_dlnW)}, "
            f"scramble SD {fmt(r.scramble_sd)} (p99 |b| {fmt(r.scramble_abs_p99)}, n_scramble {int(r.n_scramble)}), halves {fmt(r.half0)}/{fmt(r.half1)}, "
            f"offset max ratio {fmt(r.offset_max_ratio)} (pass={r.offset_pass}), "
            f"growth slopes G2.5 {fmt(r.g25_slope)}, G5 {fmt(r.g5_slope)}, Delta G5 bright-faint {fmt(r.dG5_bf)}; "
            f"per-detector slopes {r.det_slopes}; frozen stacked-BF status: {r.status}"
            + (f" gate_note: {r.gate_note}." if isinstance(r.gate_note, str) and r.gate_note not in ("", "nan") else "."))
    measured_txt = "\n".join(measured_lines)
    pass_txt = (f"The gate-passing groups are {', '.join(passing)}." if passing else
                "No gate group passes every element of the frozen gate, so no physical brighter-fatter attribution is made from these stacks.")
    short_desc = "Stacked L2 pixel profiles vs flux in crowded bulge 1054 with mandatory nn>2 arcsec isolation"
    assert len(short_desc) <= 120, len(short_desc)
    claim = (f"Measurement, not a candidate list. Flux-binned STACKED pixel profiles from Level-2 cal images in Roman bulge program 1054: {nstars} kept stars "
             f"(mandatory crowded-field isolation neighbour beyond 2 arcsec, S/N>50, AB 17-21.5; {cand_tested} candidates tested of {cand_all} catalogue candidates, {n_core_sat} excluded as core-saturated) "
             f"in 7 gated groups (F146 subfields sf0-sf5 plus pooled ALL_F146, which overlaps them) and {ndesc} descriptive single-exposure other-filter groups, "
             f"detectors 1/9/18 over the frozen muse_bulgebf exposure subset ({ndetexp} detector-exposures by HTTP range reads). "
             f"Median normalised radial profiles per flux bin (AB 17-18, 18-19, 19-20, 20-21.5) give a stacked width W (second moment within 10 pix) and growth curves G(r). "
             f"Pooled stacked slopes b(ln W) vs magnitude: {brange}; pooled ALL_F146 {all_b} per mag "
             f"({nmeas_gated} of {ngated} gate groups measured), and {nsignal} of {ngated} gate groups pass the full frozen stacked-BF gate "
             f"(200x within-(subfield,detector,exposure) label scramble, bright-minus-faint amplitude and bootstrap, exposure split halves, offset-stack gate, planted recovery). "
             f"A physical brighter-fatter attribution is made only for gate-passing groups; every other group is reported as a measured or not-measured stacked trend with the failed gate element named. "
             f"This pixel stacking is distinct from the 1054 catalogue measurement roman-bulge-1054-brighter-fatter-measurement (pooled catalogue b(ln fwhm) -0.154 to -0.125 per mag in sf0-sf5 and -0.141 pooled, quoted not refit; "
             f"its frozen per-star pixel subset P1 retained zero stars under its any-DQ central-5x5 rule and is NOT_MEASURED there, not relabelled here) and from the deep-field stacked measurement in 1049/1062/1084 (disjoint programs). No source is claimed.")
    batch_line = f"batch_count: {ncells}\n" if ncells >= 2 else ""
    entry = f"""---
id: {ID}
name: "Brighter-fatter stacked pixel-profile measurement in the crowded Roman bulge (program 1054)"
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
    label: "Stacked normalised radial profiles per 1054 group and flux bin, median surface brightness divided by star total within 14 pix, vs radius (pix); faintest bin is B4 AB 20-21.5 where measured"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig_widths.png
  figure_caption: "Left: stacked ln width vs bin median magnitude per 1054 group. Right: pooled stacked slopes b(ln W) per mag with bootstrap SE, exposure split halves (triangles), 200x label-scramble p99 band (red ticks), and the quoted muse_bulgebf catalogue ALL_F146 slope -0.141 per mag (dashed, not refit)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI bulge program 1054 stacked pixel estimator, subfields sf0-sf5 F146 gated plus pooled ALL_F146, mandatory neighbour beyond 2 arcsec isolation
- Pixel counterpart (distinct estimator) to the 1054 catalogue measurement roman-bulge-1054-brighter-fatter-measurement, whose catalogue slopes are quoted not refit and whose frozen pixel subset P1 (0 stars retained, NOT_MEASURED) is neither relabelled nor superseded
- Disjoint programs from the deep-field stacked measurement roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement (1049, 1062, 1084)
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument bulge program 1054, public products via STScI MAST; on-disk muse_bulgebf slim Level-4 catalogues read-only for star selection, Level-2 cal pixels by HTTP range reads"
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
  - path: findings/code/{ID}/run_all.sh
    label: "Gated pipeline in order (load gate, audit, planted, stacked measurement, analysis, figures, entry)"
  - path: findings/code/{ID}/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/{ID}/calio.py
    label: "HTTP range reads of L2 cal arrays from the public bucket (copied helper, see header)"
  - path: findings/code/{ID}/stacklib.py
    label: "Radial binning, quadrant profiles and stacked width/growth estimator (copied helper, see header)"
  - path: findings/code/{ID}/01_audit.py
    label: "Slim inventory and candidate bin counts only under the frozen cuts (no pixel profile, no shape statistic)"
  - path: findings/code/{ID}/02_planted.py
    label: "Planted Gaussian profile recovery and null plant through the identical estimator"
  - path: findings/code/{ID}/03_measure.py
    label: "Frozen stacked measurement: mandatory-isolation candidates, saturation masking/exclusion rules, per-star and offset profiles"
  - path: findings/code/{ID}/04_analysis.py
    label: "Stacks, widths, growth curves, bootstrap, label scramble, split halves, offset and rotation controls, C8 isolation sensitivity, frozen gate"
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
    label: "Widths, controls, star counts, planted recovery, growth curves, frozen rules, and quoted catalogue background"
  data_inputs: "On-disk muse_bulgebf slim Level-4 catalogues for program 1054 read-only (selection columns only) and its frozen exposure subset list; Level-2 cal pixels read from the public bucket by HTTP range requests (nothing retained). Frozen rules dated 2026-12-14 in the bundle."
summary_rows:
- label: "Sample"
  value: "{nstars} kept stars; {ngated} gated groups plus {ndesc} descriptive groups"
  dim: "AB 17-21.5 in 4 flux bins, S/N>50, neighbour beyond 2 arcsec mandatory; {cand_tested} candidates tested, {n_core_sat} core-saturated excluded"
- label: "Stacked width slopes F146 subfields"
  value: "{brange}; pooled ALL_F146 {all_b} per mag (overlapping group)"
  dim: "Median stacked profiles, W second moment within 10 pix; bootstrap SEs in the bundle"
- label: "Frozen stacked-BF gate"
  value: "{nsignal} of {ngated} gate groups pass every element"
  dim: "Scramble null, amplitude and bootstrap, split halves, offset gate, planted recovery"
- label: "Relation to catalogue measurement"
  value: "Catalogue slopes -0.154 to -0.125 per mag in sf0-sf5 quoted not refit here"
  dim: "Frozen pixel subset P1 there retained 0 stars (NOT_MEASURED), not relabelled; C8 nn>3 sensitivity {c8_txt}"
---

# Brighter-fatter stacked pixel profiles in the crowded bulge (program 1054)

Measurement only. No candidate is claimed. The earlier 1054 catalogue
measurement (roman-bulge-1054-brighter-fatter-measurement) found a strong
flux dependence in the Level-4 catalogue size columns (pooled ln-fwhm
slopes -0.154 to -0.125 per mag across F146 subfields sf0-sf5 and -0.141
pooled, quoted here and not refit), stable under its neighbour-distance
isolation ladder, but its frozen per-star pixel subset P1 retained zero
stars under an any-DQ central-5x5 rule, so pixel agreement there is
NOT_MEASURED. This entry is the distinct stacked estimator of the
deep-field stacked measurement applied to the crowded bulge: flux-binned
stacked radial profiles from Level-2 pixels over the frozen muse_bulgebf
exposure subset (F146 stride-6 core exposures per subfield plus single
sf2-nearest exposures in other filters, detectors 1/9/18), with crowded
isolation mandatory (neighbour beyond 2 arcsec), bad pixels masked rather
than discarding every star carrying any DQ flag, a core-saturated
(r<=2.5 pix) star exclusion, growth curves, a 200x within-cell label
scramble, exposure split halves, offset stacks, rotation diagnostics, an
nn>3 arcsec sensitivity and a planted-profile recovery. Rules were frozen
on 2026-12-14 before any 1054 pixel profile was computed (bundle).
Stacking neither relabels the catalogue measurement nor P1.

## Measured

{measured_txt}

{pass_txt} The C8 isolation sensitivity for pooled ALL_F146 is {c8_txt}.
Other-filter groups are single-exposure descriptive stacks: their gate is
recorded NOT_MEASURED by construction and no attribution is made from
them. Saturation accounting (candidates tested, core-saturated and other
exclusions, kept, masked fraction per bin) is in star_counts.csv in the
bundle; the B4 faint bin is sparse in several 1054 subfields and its
counts are stated there and in the per-group bin lists above.

## Controls and planted recovery

Planted (C6): noiseless Gaussian stamps with planted ln-width slope
-0.025 per mag are recovered at {fmt(planted['slope_recovered'].iloc[0])} per mag through the identical
estimator, and the constant-width null plant recovers
{fmt(planted['slope_recovered'].iloc[1])} per mag (frozen pass band -0.025 +- 0.0075 and
|null| < 0.0075; mechanics check on noiseless stamps, stated as such).
Label scrambles (C1), exposure split halves (C2), faint-bin contrasts
(C3), offset stacks (C4), rotation quadrant RMS (C5), saturation
accounting (C7) and the C8 nn>3 sensitivity are tabled per group in the
bundle (controls.csv, star_counts.csv). A physical brighter-fatter
attribution is made only where every element of the frozen stacked gate
passes; the status line above names the outcome per group.

## Inferred

The stacked width and growth trends are reported group by group above,
beside the quoted catalogue slopes. Where the full frozen gate passes,
the in-image stacked profile broadens toward bright bins under controls
that collapse under label scramble, survive exposure split halves, are
not reproduced by offset stacks, and persist in the stricter-isolation
sensitivity where measured, which is the stacked pixel-level
brighter-fatter signature this estimator was built to test in the crowded
bulge. Where it does not pass, no physical attribution is made from that
group, whatever the catalogue slope. The catalogue result and this
stacked result answer different questions: the first asks whether
Level-4 size columns vary with flux under mandatory nn>2 arcsec isolation
(catalogue measurement, quoted not refit), the second whether median
Level-2 pixel profiles broaden with flux at larger N under a
saturation-aware frozen rule in the same crowded field.

## Confidence and limits

Confidence rests on the scramble null, bootstrap errors on the stacked
amplitudes, exposure split halves, the offset gate, the isolation
sensitivity and planted recovery, all frozen before the pixel profiles
were computed. Limits: rounded-centre stamps (subpixel offsets average
across bins, not modelled) and candidates tested in (x,y) order as in the
deep stacked estimator; masked-mean imputation inside r<=14 pix; slim
catalogues truncate at AB 17.0 so the bright/saturated regime is not
extrapolated to, and neighbours outside the slim mag range are not
pixel-masked; detectors 1/9/18 and the frozen bulgebf exposure subsets
only (2026-09-15/16 excluded as trailed); per-detector slopes descriptive;
ALL_F146 overlaps the six subfield groups; no latent-image test (no source
claimed); no external queries; catalogue slopes and P1 quoted not refit.
Per-star profile rows are rebuilt by run_all.sh on kurn and are not staged bulk.
"""
    open(f"{SKY}/{ID}.md", "w").write(entry)
    for fn in ("fig_profiles.png", "fig_widths.png", "fig_growth.png"):
        src = f"{WORK}/{fn}"
        if os.path.exists(src):
            shutil.copyfile(src, f"{SKY}/{fn}")
    print(summ)
    print("SUMMARY_DONE")

if __name__ == "__main__":
    main()
