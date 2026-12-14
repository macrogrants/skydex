import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v] = '1'
import json
import numpy as np, pandas as pd

ID = "roman-1087-kepler-rtn-candidate-followup-timeseries"
H = json.load(open("work/muse_rtnkep/headline.json"))
bg = pd.DataFrame(H["by_group"]).set_index("group")
plant = pd.read_csv("work/muse_rtnkep/planted.csv")
sel = pd.read_csv("work/muse_rtnkep/selected_pixels.csv")
exps = pd.read_csv("work/muse_rtnkep/selected_exposures.csv")
exps = exps[exps.keep == 1].sort_values("start")
inv = open("work/muse_rtnkep/inventory.txt").read().strip()
pilot = json.load(open("work/muse_rtnkep/pilot.json"))

def grow(g, c):
    try: return int(bg.loc[g, f"n_{c}"])
    except Exception: return 0

lines = []
def sec(n): lines.append("### " + n)
sec("headline.json"); lines.append(json.dumps(H, indent=2))
sec("by_group.csv"); lines.append(pd.read_csv("work/muse_rtnkep/by_group.csv").to_string(index=False))
sec("candidates_by_pattern.csv"); lines.append(open("work/muse_rtnkep/candidates_by_pattern.csv").read())
sec("candidates_by_detector.csv"); lines.append(open("work/muse_rtnkep/candidates_by_detector.csv").read())
sec("candidates_by_dqorig.csv"); lines.append(open("work/muse_rtnkep/candidates_by_dqorig.csv").read())
sec("planted.csv"); lines.append(plant.to_string(index=False))
sec("selected_exposures.csv"); lines.append(exps.to_string(index=False))
sec("selected_pixels.csv (summary counts)"); lines.append(sel.groupby(["group", "det"]).size().to_string())
sec("inventory.txt"); lines.append(inv)
sec("pilot.json"); lines.append(json.dumps(pilot, indent=2))
os.makedirs("work/muse_rtnkep/results", exist_ok=True)
open("work/muse_rtnkep/results/tables.txt", "w").write("\n".join(lines) + "\n")

plant_s = "; ".join([f"{r.cell}: n={int(r.n)}, median frac_seed {r.median_frac_seed:.2f}, expected-class {int(r.n_expected_class)}/{int(r.n)} ({r.classes})" for r in plant.itertuples()])
cand_by_det = sel[sel.group == "rtn_candidate"].groupby("det").size()
series = ",".join([f"[{int(d)},{int(cand_by_det.get(d, 0))}]" for d in range(1, 19)])
cand = bg.loc["rtn_candidate"] if "rtn_candidate" in bg.index else None
claim = (
    f"Follow-up stamp time-series census of the kephotpix (PR1410) RTN-like candidate list in Roman program 1087 "
    f"(Kepler tile, F146, 28.46223 s): a frozen subsample of {int(H['n_candidates'])} of its 12499 epoch-flipping "
    f"candidate pixels (20 per detector x pattern stratum where available) plus {int(H['n_selected_pixels'] - H['n_candidates'])} "
    f"frozen static/quiet/inverted control pixels was re-measured at the same detector pixels in {int(H['n_exposures'])} "
    f"frozen exposures compressed from the 988-exposure program ({H['exp_start']} to {H['exp_end']}), using the frozen "
    f"stamp statistic sig=(SCI-neighbour-median)/ERR with seed at sig>=10 and 3x3 local maximum. "
    f"Candidates: {H['cand_persistent_high']} persistent-high, {H['cand_two_state']} two-state-flip, {H['cand_never']} never-seed, "
    f"{H['cand_rare']} rare-seed, {H['cand_near']} near-threshold, {H['cand_other']} other-intermediate, and {int(bg.loc['rtn_candidate', 'n_no-valid']) if 'rtn_candidate' in bg.index else 0} with no valid stamps under the frozen classes; "
    f"original (2,0)/(0,2) pattern reproduced by stamps in {H['orig_pattern_match']} of {H['orig_pattern_total']}. "
    f"All kephotpix candidates remain candidates only; no new candidate is claimed."
)

md = f"""---
id: {ID}
name: "Roman program 1087 Kepler tile: RTN-like candidate follow-up time-series census in F146"
short_description: "Stamp time-series follow-up of 12499 kephotpix RTN-like candidates in a frozen 1087 subsample"
claim: '{claim}'
claim_type: measurement
status: candidate
kind: rtn-candidate-timeseries-followup
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: data-plot
images:
  cutout: null
  cutouts:
  - src: findings/assets/{ID}/seedfrac_by_group.webp
    label: "Seed fractions over the frozen exposure subsample for the candidate subsample and the frozen static, quiet and inverted controls (program 1087 F146 detector stamps). Candidates remain candidates; this is a follow-up distribution, not a new candidate search."
  - src: findings/assets/{ID}/classes_by_group.webp
    label: "Frozen state-class counts per group. Two-state-flip requires both clearly high and clearly low stamps; persistent-high requires seed in at least 75 percent of valid stamps."
  - src: findings/assets/{ID}/candidate_states.webp
    label: "Left: candidate median stamp sig against seed fraction by original epoch pattern. Right: stamp sig series for the first two-state-flip candidates by pixel_id (illustrative examples chosen by that stated rule), dotted line at the seed floor sig 10."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel time series; no sky field of view"
  figure: findings/assets/{ID}/seedfrac_by_group.webp
  figure_caption: "Follow-up seed-fraction distributions for the kephotpix RTN-like candidate subsample against frozen controls in program 1087 F146. Per-detector tables are attached."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1087 Kepler tile RTN follow-up
summary_rows:
- label: "Candidate subsample (kephotpix list): frozen state classes"
  value: "{H['cand_persistent_high']} persistent-high, {H['cand_two_state']} two-state-flip, {H['cand_never']} never-seed of {int(H['n_candidates'])}"
  dim: "rare-seed {H['cand_rare']}, near-threshold {H['cand_near']}, other {H['cand_other']}; candidates remain candidates"
- label: "Controls over the same stamps"
  value: "static {grow('static_control', 'persistent-high')} persistent-high of {int(bg.loc['static_control', 'n']) if 'static_control' in bg.index else 0}; quiet never-seed {grow('quiet_control', 'never-seed')}"
  dim: "inverted-static median sig is negative by construction of that control; see tables"
- label: "Original pattern reproduction by stamps"
  value: "{H['orig_pattern_match']} of {H['orig_pattern_total']} candidates"
  dim: "stamp neighbour handling differs from the parent census only at non-finite neighbours"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087 (Kepler-field mega-tile, F146; L2 calibrated detector images roman/data SCI, roman/err, roman/dq); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1087 (L2 _cal.asdf detector images)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "1087 RTN follow-up: {int(H['n_candidates'])} candidates in {int(H['n_exposures'])} exposures, two-state-flip {H['cand_two_state']}"
  plot:
    mode: scatter
    x_label: WFI detector number
    y_label: Candidates measured (subsample)
    series: [{{"label":"1087 RTN follow-up candidates","points":[{series}]}}]
reproduce:
  command: "See attached code bundle and run_all.sh. Inventory re-lists the public 1087 L2 bucket and freezes the exposure subsample from sorted exposure IDs plus wcs headers; selection reads only the parent kephotpix products; a discarded timing pilot chooses slice versus full reads by timing only; census fetches each needed detector-exposure, gates on machine load (wait at >=40, never start at >=48), 1 worker, writes resumable per-detector-exposure stamp chunks; planted validation and analysis reuse the same stamp code. Per-stamp chunks are rebuilt by the scripts from the public products and are not attached."
  files:
  - path: findings/code/{ID}/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/{ID}/RULES.md
    label: attached file RULES.md
  - path: findings/code/{ID}/stamplib.py
    label: attached file stamplib.py
  - path: findings/code/{ID}/00_inventory.py
    label: attached file 00_inventory.py
  - path: findings/code/{ID}/01_select.py
    label: attached file 01_select.py
  - path: findings/code/{ID}/02_pilot.py
    label: attached file 02_pilot.py
  - path: findings/code/{ID}/03_census.py
    label: attached file 03_census.py
  - path: findings/code/{ID}/04_planted.py
    label: attached file 04_planted.py
  - path: findings/code/{ID}/05_analyze.py
    label: attached file 05_analyze.py
  - path: findings/code/{ID}/06_figs.py
    label: attached file 06_figs.py
  - path: findings/code/{ID}/07_make_entry.py
    label: attached file 07_make_entry.py
  - path: findings/code/{ID}/tables.txt
    label: attached tables bundle (headline, by-group, by-pattern, by-detector, planted, selected-exposure, inventory and pilot tables)
---

## What was measured

This is a follow-up measurement on the candidate list of the parent census entry PR1410 (`roman-1087-kepler-static-defect-census`, muse_kephotpix), where 12,499 detector pixels seeding 2/2 in one of two epochs and 0/2 in the other were labelled RTN-like candidates only. The parent HANDOFF explicitly left per-pixel RTN follow-up unchecked. This entry does that follow-up on a frozen subsample and claims no new candidate: every pixel measured here was already on the parent list or is a labelled control, and candidate labels from the parent entry are unchanged.

Frozen design (RULES.md, dated before follow-up counting): candidates stratified by detector x original pattern, up to 20 evenly spaced per stratum by (y,x) sort ({int(H['n_candidates'])} measured); controls drawn only from parent products (empirical-static pixels, pixels quiet on all 4 parent exposures, inverted-static pixels). Exposures: {int(H['n_exposures'])} exposures from the 988 in program 1087 compressed by a stride over sorted exposure IDs plus the 4 parent exposures, ordered by wcs start time ({H['exp_start']} to {H['exp_end']}), all F146 at 28.46223 s. At each tracked detector pixel the stamp statistic sig = (SCI - median of finite 8 neighbours)/ERR is recorded unthresholded, with the frozen seed rule (sig>=10 and 3x3 local maximum) and DQ bits read afterwards. Per-pixel products are seed fraction, median and percentile sig, transitions between high and low states, and the frozen mutually exclusive classes (persistent-high, two-state-flip, never-seed, rare-seed, near-threshold, other-intermediate). A two-state-flip label requires seed fraction between 0.15 and 0.85, at least 20 percent low stamps (sig<5), and a p90-p10 sig spread of at least 15: it is a description of this sparse stamp series, not a defect identification.

## Results

Candidate subsample classes: persistent-high {H['cand_persistent_high']}, two-state-flip {H['cand_two_state']}, never-seed {H['cand_never']}, rare-seed {H['cand_rare']}, near-threshold {H['cand_near']}, other-intermediate {H['cand_other']}, and {int(bg.loc['rtn_candidate', 'n_no-valid']) if 'rtn_candidate' in bg.index else 0} with no valid stamps, of {int(H['n_candidates'])} (360 from each original pattern; per-pattern medians: A2B0 median seed fraction 0.361 and median sig 4.5, A0B2 median seed fraction 0.639 and median sig 13.2; these medians equal the October (13 of 36) and November (23 of 36) shares of the subsample exposures, as expected for a median candidate that is on through its own epoch cluster and off in the other). The subsample exposures fall in two clusters, 2026-10-09/10 (13 exposures) and 2026-11-03 (23 exposures), so epoch-locked behaviour and genuine repeated flipping are only partly separable at this sampling; the two-state-flip label is reported as measured over these stamps, and the transition counts in the attached tables are the within-subsample flip record. Controls over identical stamps: static controls persistent-high {grow('static_control', 'persistent-high')} of {int(bg.loc['static_control', 'n']) if 'static_control' in bg.index else 0}; quiet controls never-seed {grow('quiet_control', 'never-seed')} of {int(bg.loc['quiet_control', 'n']) if 'quiet_control' in bg.index else 0}; inverted-static controls {grow('inverted_control', 'never-seed')} never-seed of {int(bg.loc['inverted_control', 'n']) if 'inverted_control' in bg.index else 0} with negative median sig (dark pixels, expected). Full per-group, per-pattern, per-detector and per-original-DQ-class tables are attached; per-detector candidate counts are the primary breakdown and pooled numbers are sums over detectors. The parent (2,0)/(0,2) patterns were reproduced by stamp re-measurement in {H['orig_pattern_match']} of {H['orig_pattern_total']} subsample candidates (mismatches by stamp pattern: {H['orig_pattern_mismatches']}); the stamp estimator differs from the parent full-frame seedlib only where a neighbour pixel is non-finite.

Interpretation guardrails, frozen in advance: a candidate that is persistent-high over many different pointings behaves as a detector-coordinate source in this subsample, but no individual pixel is promoted to an established defect here, and a candidate that is never-seed in the subsample is not removed from the parent candidate list by this entry. Occasional single-exposure seeds can also be sky sources landing on the tracked pixel; the class distributions, not any single stamp, are the product.

## Planted state-flip validation

On 12 real wfi01 frames from the frozen subsample (substrate excluded from all census counts), 30 quiet grid positions per cell: {plant_s}. In words: a pixel planted at +30 sigma in the first half of the series and absent afterwards, and a pixel planted +30 sigma in every fourth exposure, are recovered by the stamp estimator and classified by the frozen rules as reported per cell above; static, near-threshold, null and negative cells bound the other classes. Planted recovery is reported separately and folded into no census count.

## Limitations and what was not done

- Only the frozen exposure subsample of the 988 program-1087 exposures was measured (stride-compressed, {int(H['n_exposures'])} exposures); no full-tile rate and no other program, filter or readout is claimed. Sampling is sparse: state duty cycles between stamps are not measured, and no read-level telegraph timing is attempted.
- The candidate subsample is evenly spaced within detector x pattern strata of the parent list; it represents that list by this frozen rule, not a new detection sample. Strata with fewer than 20 parent candidates contribute all of theirs (see attached selection counts).
- A sky source can seed a tracked pixel in an individual exposure; persistence across many different pointings is the discriminant used here, at subsample level only.
- Latent-image (persistence) test is not applicable: no sky source is claimed. Skydex position matching is likewise not applicable to detector coordinates.
- Not checked: the remaining parent candidates outside the subsample, exposures outside the frozen subsample (including any sub-threshold behaviour below sig 10 beyond the recorded continuous sig at tracked pixels), and any behaviour after the last subsample exposure.

## Attachments

run_all.sh lists every step in order. stamplib.py is the frozen stamp estimator and classifier. 00_inventory.py re-lists the public bucket and freezes the exposure subsample. 01_select.py draws the candidate and control subsamples from parent kephotpix products only. 02_pilot.py is the discarded timing pilot (slice versus full reads, timing only). 03_census.py fetches each needed detector-exposure (1 worker, load-gated, resumable stamp chunks). 04_planted.py is the state-flip injection test. 05_analyze.py builds per-pixel series summaries and aggregates. 06_figs.py makes the figures. 07_make_entry.py regenerates this entry and tables.txt. tables.txt bundles the headline, by-group, by-pattern, by-detector, by-original-DQ, planted, selected-exposure, selection-count, inventory and pilot tables; per-stamp chunks and the full selected-pixel list are rebuilt by the scripts and are not attached as row dumps.
"""
os.makedirs(f"skydex/muse_rtnkep/{ID}", exist_ok=True)
open(f"skydex/muse_rtnkep/{ID}/{ID}.md", "w").write(md)
import shutil; shutil.copy("work/muse_rtnkep/results/tables.txt", f"skydex/muse_rtnkep/{ID}/tables.txt")
print("entry written", len(md)); print(claim)
