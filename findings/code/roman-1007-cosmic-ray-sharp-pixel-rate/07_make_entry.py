#!/usr/bin/env python3
"""Build the Skydex draft entry + tables bundle from measured tables.
House credit exactly as briefed (RULES.md)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np
import pandas as pd

WORK = "work/muse_1007cosmic"
ID = "roman-1007-cosmic-ray-sharp-pixel-rate"
OUT = f"skydex/muse_1007cosmic/{ID}"
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(f"{WORK}/per_detexp.csv")
rates = pd.read_csv(f"{WORK}/rates.csv")
planted = pd.read_csv(f"{WORK}/planted.csv")
catr = pd.read_csv(f"{WORK}/catrows.csv")
unions = pd.read_csv(f"{WORK}/static_unions.csv")
inv = open(f"{WORK}/inventory.txt").read()
pilot_t = open(f"{WORK}/pilot_timing.txt").read().strip()

cells = rates[rates.group == "cell"].sort_values(["pointing", "filt"])
pointings_r = rates[rates.group == "pointing"].sort_values("pointing")
filters_r = rates[rates.group == "filter"].sort_values("filt")
dets_r = rates[rates.group == "detector"].sort_values("det")
pool = rates[rates.group == "pooled"].iloc[0]
pl = {(row.shape, int(row.sig)): (int(row.rec), int(row.n)) for row in planted.itertuples()}


def cellrow(p, f):
    return cells[(cells.pointing == p) & (cells.filt == f)].iloc[0]


def celldf(p, f):
    return df[(df.pointing == p) & (df.filt == f)]


def catline(p, f):
    g = catr[(catr.pointing == p) & (catr.filt == f)]
    n = int(g.n_rows.sum())
    return (f"p{p:02d} {f}: {int(g.within2.sum())} of {n} rows ({100*g.within2.sum()/n:.2f}%) within 2 px, "
            f"{int(g.within5.sum())} ({100*g.within5.sum()/n:.2f}%) within 5 px; "
            f"shifted (+50,+50 px) control {int(g.shift2.sum())} rows ({100*g.shift2.sum()/n:.3f}%) within 2 px")


def sigbins(g):
    rb = np.array([list(map(int, s.split(";"))) for s in g.sig_bins]).sum(axis=0)
    ib = np.array([list(map(int, s.split(";"))) for s in g.inv_sig_bins]).sum(axis=0)
    return rb, ib


worst = dets_r.loc[dets_r.net_rate.idxmax()]
best = dets_r.loc[dets_r.net_rate.idxmin()]
cell_strs = []
for r in cells.itertuples():
    g = celldf(int(r.pointing), r.filt)
    cell_strs.append(
        f"p{int(r.pointing):02d} {r.filt} ({g.exptime.iloc[0]:.2f} s): {int(r.N)} real kept, {int(r.I)} inverted kept, "
        f"net {int(r.net)}, net rate {r.net_rate:.4f} +- {r.err_rate:.4f} per 10^6 pixel-s "
        f"(raw {r.raw_rate:.4f}), JUMP_DET on {100*g.jump_any.sum()/max(g.n_real_clean.sum(),1):.1f}% of real kept")
cell_bullets = "\n".join(f"- **{s}**" for s in cell_strs)

sig_strs = []
for r in cells.itertuples():
    rb, ib = sigbins(celldf(int(r.pointing), r.filt))
    sig_strs.append(f"p{int(r.pointing):02d} {r.filt} nets {(rb-ib).tolist()}")
sig_line = "; ".join(sig_strs) + " in sig bins 12-20, 20-40, 40-100, >100"

claim = (
    f"Sharp single-pixel excess census in 144 Roman L2 detector-exposures of program 1007 (2 pointings x "
    f"filters F062/F146 x 9 odd detectors x 4 subpixel repeats), using the frozen PR923 detector definition "
    f"with static-seed exclusion from the 4 repeats (seed in >=3 of 4 per pointing-filter-detector). "
    f"Net (real minus inverted) rates per (pointing,filter) cell: "
    + "; ".join(f"p{int(r.pointing):02d} {r.filt} {r.net_rate:.4f} +- {r.err_rate:.4f}" for r in cells.itertuples())
    + f" kept events per 10^6 pixel-seconds. Planted single-pixel recovery is "
    f"{pl[('single',12)][0]}/40 at sig 12, {pl[('single',20)][0]}/40 at sig 20 and {pl[('single',40)][0]}/40 "
    f"at sig 40; equal-brightness pairs and triples recover 0/40 at all sig."
)

short = "Sharp single-pixel (cosmic-ray-like) rate census in program 1007 L2 data, by pointing, filter and detector"

cells_value = "; ".join(f"p{int(r.pointing):02d} {r.filt} {int(r.N)}/{int(r.I)}" for r in cells.itertuples())
cat_value = "; ".join(f"p{int(r.pointing):02d}{r.filt} {100*catr[(catr.pointing==r.pointing)&(catr.filt==r.filt)].within2.sum()/max(catr[(catr.pointing==r.pointing)&(catr.filt==r.filt)].n_rows.sum(),1):.2f}%" for r in cells.itertuples())
shift_value = "; ".join(f"p{int(r.pointing):02d}{r.filt} {100*catr[(catr.pointing==r.pointing)&(catr.filt==r.filt)].shift2.sum()/max(catr[(catr.pointing==r.pointing)&(catr.filt==r.filt)].n_rows.sum(),1):.4f}%" for r in cells.itertuples())

entry = f'''---
id: {ID}
name: "Roman program 1007 L2: sharp single-pixel excess (cosmic-ray-like) rate by pointing, filter and detector"
batch_count: 36
short_description: "{short}"
claim: '{claim}'
claim_type: measurement
status: candidate
kind: cosmic-ray-sharp-pixel-rate-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  cutouts:
  - src: findings/assets/{ID}/fig_perdetector.png
    label: "Net (real minus inverted) kept sharp single-pixel events per 10^6 pixel-seconds by WFI detector (the 9 odd detectors searched), program 1007, pooled over the 4 (pointing,filter) cells (16 detector-exposures per detector). Errors are Poisson sqrt(N_real+N_inv)."
  - src: findings/assets/{ID}/fig_percell.png
    label: "Net sharp-event rate per (pointing,filter) cell (36 detector-exposures each): blue F062 (66.41 s), orange F146 (60.09 s). Errors are Poisson sqrt(N_real+N_inv), propagated to the rate."
  - src: findings/assets/{ID}/fig_sigbins.png
    label: "Kept clean clusters by peak significance bin per cell (36 detector-exposures per cell): real vs inverted control, log counts. The sig>=12 census is dominated by the lowest bin in every cell."
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig_perdetector.png
  figure_caption: "Per-detector net sharp-event rates for program 1007 (9 odd detectors, pooled over the searched cells). Per-(pointing,filter) rates are the headline grouping in the text; the pooled per-detector scatter is reported in the table and is not smoothed into a single number."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1007 (WFI bandpass-uniformity strip, 17 pointings, RA 294.06-294.78, Dec 46.29-46.42, 2026-11-14/15); this census searches pointings 0 and 16 (sorted by centre) in F062 and F146
- Companion to roman-commissioning-cosmic-ray-sharp-pixel-rate (PR923; programs 1049 and 1084 only, F158 60 s and 294 s; program 1007 does not occur there)
- Same frozen detector-pixel definition as PR923 (sig>=12 sharp single-pixel cuts, inverted control, DQ read afterwards); static-seed exclusion over this program's 4 subpixel repeats per (pointing,filter,detector), seed in >=3 of 4, as frozen in the attached rules
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1007, public products via STScI MAST; L2 calibrated detector images fetched by this pipeline from the public bucket (ASDF reads with full-file fallback, parsed and deleted; no calibrated file retained)"
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
  - path: findings/code/{ID}/run_all.sh
    label: "Gated pipeline in order (load gate, inventory, pilot/planted, census, analysis, catalogue-row test, figures, entry build)"
  - path: findings/code/{ID}/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/{ID}/fetchlib.py
    label: "Per-detector-exposure load gate and L2 fetch (ASDF read with full-file fallback, deleted after parse)"
  - path: findings/code/{ID}/detect_fast.py
    label: "Frozen PR923 sharp-pixel detector (sig>=12 cuts, inverted control, seed pixels), mirrored verbatim"
  - path: findings/code/{ID}/01_inventory.py
    label: "Public bucket L2 key inventory for program 1007, pointing clustering and the frozen subsample selection"
  - path: findings/code/{ID}/02_pilot_planted.py
    label: "Pilot timing and planted single/pair/triple recovery on the pilot frame at sig 12/20/40"
  - path: findings/code/{ID}/03_census.py
    label: "Census over the 16 frozen exposures x 9 detectors: per-detector-exposure cluster/seed tables (resumable, gated per fetch)"
  - path: findings/code/{ID}/04_analyze.py
    label: "Static unions (HOT/WARM, static-DNU and persistent-seed, >=3 of 4 per pointing-filter-detector), clean counts, net rates by cell/pointing/filter/detector/exposure, DQ recovery"
  - path: findings/code/{ID}/05_catrows.py
    label: "Catalogue-row test on repeat _0001 of each cell (rows within 2/5 px of a kept event, shifted control)"
  - path: findings/code/{ID}/06_figures.py
    label: "Per-detector, per-cell and significance-bin figures"
  - path: findings/code/{ID}/07_make_entry.py
    label: "This entry and the tables bundle, numbers read from the measured tables"
  - path: findings/assets/{ID}/fig_perdetector.png
    label: "Net sharp-event rates per detector (9 odd detectors)"
  - path: findings/assets/{ID}/fig_percell.png
    label: "Net sharp-event rates per (pointing,filter) cell"
  - path: findings/assets/{ID}/fig_sigbins.png
    label: "Kept clusters by peak significance, real vs inverted, per cell"
  - path: findings/assets/{ID}/tables_bundle.txt
    label: "Frozen rules, inventory, pilot timing, static-union sizes, per-detector-exposure counts, rates, DQ recovery, significance bins, planted and catalogue-row tables"
  data_inputs: "Public Level-2 calibrated detector images of Roman program 1007 (F062 66.41188 s and F146 60.08694 s effective exposure times; 4 subpixel repeats per visit) and Level-4 catalogues (x_psf/y_psf columns only, repeat _0001 of each searched cell) via the anonymous public bucket. Frozen rules dated 2026-12-13 in the bundle; detector definition mirrored from PR923."
summary_rows:
- label: "Cells (36 detector-exposures each): kept sharp events"
  value: "{cells_value}"
  dim: "real/inverted kept per cell; net rates in the claim and bundle tables"
- label: "Catalogue rows with a kept event within 2 px (repeat _0001, 9 detectors per cell)"
  value: "{cat_value}"
  dim: "shifted (+50,+50 px) controls: {shift_value}"
- label: "Planted single-pixel recovery (pilot frame)"
  value: "sig 12: {pl[('single',12)][0]}/40; sig 20: {pl[('single',20)][0]}/40; sig 40: {pl[('single',40)][0]}/40"
  dim: "equal-brightness pair and triple plantings: 0/40 at all sig (rejected by the sharpness cuts, see Limitations)"
---

# Cosmic-ray-like sharp-pixel rates in program 1007 (F062/F146 L2 data)

Measurement only. No sky source is claimed. This entry is the program
1007 companion to PR923 (`roman-commissioning-cosmic-ray-sharp-pixel-rate`,
programs 1049 and 1084, F158): the same frozen detector-pixel definition
applied to program 1007 pointings only — rates per pointing, per filter
and per detector, with static-seed exclusion built from this program's
4 subpixel repeats of each visit. Program 1007 does not occur in PR923;
no detector-exposure here appears there or in the sibling 1087/1055
companion censuses.

## What was measured, and on what

Frozen rules were written on 2026-12-13 before any 1007 L2 pixel was
counted for this task (bundle). The detector is PR923's verbatim: in L2
SCI a local-maximum pixel at least 12 sigma above both its 8-neighbour
median and its 128-pixel block median, with neighbour-maximum ratio at
most 0.35, 3x3-sum ratio at most 1.90 and 5x5-sum ratio at most 2.40;
clusters are 8-connected kept pixels of size 1-6. DQ bits play no part in
selecting peaks; they are read afterwards for flag recovery. The inverted
(sign-flipped) control runs the identical mirrored cuts on the same
frames.

Static-seed exclusion uses the 4 repeats: per (pointing, filter,
detector), over the 4 subpixel exposures _0001.._0004 of its visit, a
pixel is removed from searched area if it is HOT/WARM in the cell union,
carries DO_NOT_USE in at least 3 of the 4 exposures, or is a significance
seed (local maximum, excN/ERR >= 10) in at least 3 of the 4 exposures,
in detector coordinates. A cluster is excluded if any of its pixels is
so removed. Per-exposure DO_NOT_USE without static repetition stays
searchable (PR923 amendment A1 rationale). The frozen subsample,
selected procedurally before counting from the bucket key inventory and
visit centres, is: pointings 0 and 16 of the 17 (sorted by centre) x
filters F062 (66.41 s) and F146 (60.09 s) x detectors wfi01, 03, 05, 07,
09, 11, 13, 15, 17 x repeats _0001.._0004 — 16 exposures, 144
detector-exposures, 36 (pointing,filter,detector) cells. Rates are per
10^6 pixel-seconds (searched pixels x effective exposure time); net
rates subtract the inverted counts with Poisson error
sqrt(N_real + N_inv). Rates are quoted per (pointing,filter) cell as
the headline grouping, with per-pointing, per-filter and per-detector
marginals in the bundle; the single pooled number over the 144
detector-exposures ({pool.net_rate:.4f} +- {pool.err_rate:.4f} per 10^6
pixel-s, reference only) averages over two exposure times and is not a
headline. A pilot detector-exposure (pointing 0, F062 _0001, wfi01) was
used for timing and as the planted-test frame; its unplanted census
count enters the census once and its planted counts enter no rate.

## Measured

{cell_bullets}
- **By significance (real minus inverted):** {sig_line}. (Figure; bundle tables.)
- **Per detector (9 odd detectors, pooled over the 4 cells):** net rates range from detector {int(best.det):02d} ({best.net_rate:.4f} +- {best.err_rate:.4f}) to detector {int(worst.det):02d} ({worst.net_rate:.4f} +- {worst.err_rate:.4f}) per 10^6 pixel-s (figure and bundle). No detector-independent single number is claimed; the per-detector table is the primary product for a single-detector number, and only the 9 searched detectors are covered.
- **Catalogue-row test (repeat _0001 of each cell):** {catline(0,'f062')}; {catline(0,'f146')}; {catline(16,'f062')}; {catline(16,'f146')}. Kept events sitting on or beside catalogue rows bound how much of the kept population is associated with faint-star cores rather than isolated hits (see Limitations).
- **Planted recovery (pilot frame):** single-pixel {pl[('single',12)][0]}/40 at sig 12, {pl[('single',20)][0]}/40 at sig 20, {pl[('single',40)][0]}/40 at sig 40; horizontal pairs and L triples 0/40 at every sig, rejected by the neighbour-maximum cut by construction. The headline rate is therefore the rate of single-pixel-dominated sharp events above sig 12, near-complete only above about sig 20, as in PR923.

## Inferred

At the PR923 frozen threshold, the two searched 1007 configurations
(F062 66.41 s and F146 60.09 s, two pointings, nine detectors) carry net
sharp single-pixel residual rates of the order quoted per cell above,
with JUMP_DET flagging only a minority of kept events in most cells
(compare PR923: 70.9% in the 60 s 1049 configuration, 5.8% in the 294 s
1084 configuration; those numbers are measured elsewhere and are quoted
for scale only, not pooled with these). As in PR923 these are residual
slope excesses after ramp fitting in the searched configurations, not
the incident cosmic-ray flux.

## Confidence and limits

- **Not the incident cosmic-ray rate.** The pipeline jump step removes
  most hit charge before L2 slope products exist; this census counts
  sig>=12 sharp residuals only, in the searched configurations.
- **Subsample scope.** Only 2 of 17 pointings, 2 of 8 filters and 9 of
  18 detectors were searched (frozen systematic subsample: sorted-centre
  first/last pointings, F062/F146, odd detectors). No full-release or
  full-program 1007 rate is claimed, and per-detector rates cover the
  searched detectors only.
- **Crowding.** Program 1007 is a Galactic strip field; PR923 rejected
  the crowded 1018 pilot as a headline field because faint PSF-like
  sources dominated its candidate list. Here the static-seed exclusion
  over 4 subpixel repeats removes detector-fixed repeating seeds, and
  the inverted control removes symmetric fluctuations, but a star core
  that seeds in fewer than 3 of 4 repeats, or shifts by more than the
  subpixel dither between repeats, can still enter the kept sample.
  Per-cell rates must therefore be read with the catalogue-row fractions
  beside them, not as a clean incident cosmic-ray flux.
- **Morphology:** equal-brightness multi-pixel tracks recover 0/40 in
  plantings by construction; the rate is a lower bound for all
  cosmic-ray morphologies. No pair-window bound is measured per detector
  here (not done).
- **Per-detector heterogeneity** beyond Poisson errors is reported per
  detector, not smoothed. Static-union sizes per
  (pointing,filter,detector) are in the bundle.
- The two filters have different effective exposure times (F062
  66.41188 s, F146 60.08694 s); rates are per pixel-second within each
  cell and no cross-exposure-time extrapolation is made.
- The latent-image (persistence) test for single-date sky sources does
  not apply: no sky source is claimed and static-seed exclusion was
  applied at detector-pixel level. Known-object and Skydex position
  checks are likewise not applicable to a detector census.
- Catalogue matching uses (x_psf, y_psf) only, Euclidean distance;
  aperture-footprint contamination beyond 5 px is not counted.

## Attachments

run_all.sh lists every step in order. detect_fast.py is PR923's frozen
detector with its inverted control. The census fetches each L2
detector-exposure by ASDF read (full-file fallback where needed, parsed
and deleted), gated per fetch on 1-min load, and saves
per-detector-exposure cluster/seed tables (rebuilt by run_all.sh, not
attached). tables_bundle.txt bundles the frozen rules, inventory,
selected exposures, pilot timing, static-union sizes,
per-detector-exposure counts, per-cell/pointing/filter/detector rates,
DQ recovery, significance bins, planted results and the catalogue-row
test.
'''

with open(f"{OUT}/{ID}.md", "w") as fh:
    fh.write(entry)

parts = []
parts.append("### RULES.md\n" + open(f"{WORK}/RULES.md").read())
parts.append("### inventory.txt\n" + inv)
parts.append("### selected_exposures.txt\n" + open(f"{WORK}/selected_exposures.txt").read())
parts.append("### pilot_timing.txt\n" + pilot_t + "\n")
parts.append("### planted.csv\n" + open(f"{WORK}/planted.csv").read())
parts.append("### static_unions.csv\n" + open(f"{WORK}/static_unions.csv").read())
parts.append("### per_detexp.csv\n" + open(f"{WORK}/per_detexp.csv").read())
parts.append("### rates.csv (cell, pointing, filter, detector, celldet, pooled)\n" + open(f"{WORK}/rates.csv").read())
parts.append("### catrows.csv\n" + open(f"{WORK}/catrows.csv").read())
with open(f"{OUT}/tables_bundle.txt", "w") as fh:
    fh.write("\n".join(parts))
print("entry bytes", os.path.getsize(f"{OUT}/{ID}.md"), "bundle", os.path.getsize(f"{OUT}/tables_bundle.txt"))
print("short_description chars", len(short))
print("MAKE_ENTRY_DONE")
