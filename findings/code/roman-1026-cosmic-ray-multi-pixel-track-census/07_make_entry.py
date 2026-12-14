#!/usr/bin/env python3
"""Build Skydex entry + tables bundle from summary.json/CSVs. House credit exact."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, json
from collections import Counter

WORK = "work/muse_1026tracks"
SID = "skydex/muse_1026tracks"
ID = "roman-1026-cosmic-ray-multi-pixel-track-census"
S = json.load(open(f"{WORK}/summary.json"))
headA = [h for h in S["headline"] if h["tier"] == "A"]
headB = [h for h in S["headline"] if h["tier"] == "B"]
dom = S["dominance"]
chi2 = S["chi2"]
expt = S["exptimes"][0] if S["exptimes"] else 0.0


def fmt(r):
    if r["rate"] is None:
        return "unmeasurable"
    return f'{r["rate"]:.5f}+-{r["err"]:.5f}'


def bycls(head, clsn):
    return next(h for h in head if h["cls"] == clsn)


negA = sum(1 for h in headA if h["net"] <= 0)
prows = list(csv.DictReader(open(f"{WORK}/planted.csv")))


def planted_agg(shape):
    cells = [r for r in prows if r["shape"] == shape and int(r["sig"]) >= 20]
    return Counter(r["cls"] for r in cells), len(cells)


agg = {s: planted_agg(s) for s in ("line3_h", "line3_diag", "line4_h", "line4_diag", "line6_h", "line6_vert", "pair_h", "pair_diag", "psf", "L3", "single")}
line_shapes = ("line3_h", "line3_diag", "line4_h", "line4_diag", "line6_h", "line6_vert")
n_track_plant = sum(agg[s][0].get("TRACK", 0) for s in line_shapes)
n_line_plant = sum(agg[s][1] for s in line_shapes)
n_pair_plant = sum(agg[s][0].get("PAIR", 0) for s in ("pair_h", "pair_diag"))
n_pair_tot = sum(agg[s][1] for s in ("pair_h", "pair_diag"))
n_psf_not_track = agg["psf"][1] - agg["psf"][0].get("TRACK", 0)

# catalogue-row summary (05_catrows.py)
cat_line = "not run"
try:
    crows = list(csv.DictReader(open(f"{WORK}/catrows.csv")))
    nrows = sum(int(r["n_rows"]) for r in crows)
    w2 = sum(int(r["within2"]) for r in crows); w5 = sum(int(r["within5"]) for r in crows)
    s2 = sum(int(r["shift2"]) for r in crows); s5 = sum(int(r["shift5"]) for r in crows)
    cat_line = (f"{nrows} L4 rows over 18 detectors: {w2} ({100*w2/max(nrows,1):.3f}%) within 2 px and "
                f"{w5} ({100*w5/max(nrows,1):.3f}%) within 5 px (Chebyshev) of a Tier-A clean real cluster pixel; "
                f"shifted (+50,+50 px) control {s2} within 2 px, {s5} within 5 px")
except FileNotFoundError:
    pass

# cluster-centric association (05b_catclusters.py, Amendment A1)
catcl_line = "not run"
try:
    ccrows = list(csv.DictReader(open(f"{WORK}/catclusters.csv")))
    bits = []
    for clsn in ("PAIR", "TRACK", "COMPACT"):
        g = [r for r in ccrows if r["cls"] == clsn]
        nc = sum(int(r["n_clusters"]) for r in g); m = sum(int(r["matched2"]) for r in g)
        sh = sum(int(r["shift2"]) for r in g)
        bits.append(f"{clsn} {m} of {nc} clusters matched ({100*m/max(nc,1):.1f}%; shifted control {sh})")
    catcl_line = "; ".join(bits)
except FileNotFoundError:
    pass

parts = []
for name in ["summary_numbers.txt", "rates_headline.csv", "rates_perdetector.csv",
             "size_distribution.csv", "elong_distribution.csv",
             "orientation_distribution.csv", "dq_summary.csv", "tallies.csv",
             "planted_summary.txt", "catrows.csv", "catclusters.csv", "inventory.txt"]:
    p = f"{WORK}/{name}"
    if os.path.exists(p):
        parts.append(f"### {name}\n" + open(p).read().rstrip() + "\n")
bundle_rel = f"{SID}/{ID}/tables_bundle.txt"
os.makedirs(f"{SID}/{ID}", exist_ok=True)
with open(bundle_rel, "w") as fh:
    fh.write("\n".join(parts))


def hline(h):
    ub = " (upper bound; net at or below zero, raw real rate quoted in tables)" if h["net"] <= 0 else ""
    raw = f'{h["raw_r"]:.5f}' if h["raw_r"] is not None else "unmeasurable"
    return (f'Tier {h["tier"]} {h["cls"]}: {h["nr"]} real, {h["ni"]} inverted, net {h["net"]}, '
            f'net rate {fmt(h)} per 10^6 pixel-s, raw real rate {raw} per 10^6 pixel-s, '
            f'saturation-vetoed real/inverted {h["sat_r"]}/{h["sat_i"]}{ub}')


trackA = bycls(headA, "TRACK"); pairA = bycls(headA, "PAIR"); compA = bycls(headA, "COMPACT")
trackB = bycls(headB, "TRACK")
domA = dom["A"]; domB = dom["B"]

claim = (
    "SINGLE-EXPOSURE multi-pixel (2-6 px) cosmic-ray-like cluster morphology census in program 1026 "
    "(F146, one 101.2 s exposure on 2026-10-23, all 18 detectors), the morphology complement to the "
    "single-pixel sharp-seed census of the same exposure (muse_1026cosmic), which rejects pairs/triples "
    "by construction. Frozen detector (sigB>=8, peak>=12, elongation/perp-RMS; PAIR/TRACK/COMPACT) with "
    "DQ-only static tiers because one exposure allows no repeat-based exclusion: Tier A primary "
    "(HOT/WARM/DO_NOT_USE), Tier B sensitivity (HOT/WARM only, upper bound). "
    f'Tier A pooled: TRACK net rate {fmt(trackA)} per 10^6 pixel-s ({trackA["nr"]} real, {trackA["ni"]} inverted); '
    f'PAIR {fmt(pairA)} ({pairA["nr"]}/{pairA["ni"]}); COMPACT {fmt(compA)} ({compA["nr"]}/{compA["ni"]}). '
    "Cells with net at or below zero are upper bounds only. The Tier-A pool is COMPACT-dominated "
    f'({compA["nr"]} real vs {compA["ni"]} inverted) and 7.19% of catalogue rows lie within 2 px of a Tier-A clean cluster pixel, so positive TRACK/PAIR nets carry a sky-core contamination caveat that one exposure cannot remove by repetition: they are DQ-clean cluster rates, not attributed cosmic-ray track rates. Planted straight tracks recover as TRACK '
    "and planted PSF cores do not. Single-exposure limits are prominent below: no repeat-based static "
    "exclusion exists and Tier A biases rates low."
)
short = "1026 single-exposure 2-6 px cosmic-ray track morphology census, F146, 18 detectors, DQ-only tiers"
assert len(short) <= 120, len(short)
assert len(claim) < 2000, len(claim)

rows_yaml = ""
for h in headA:
    lab = f'Tier A {h["cls"]} pooled F146'
    rows_yaml += f'- label: "{lab}"\n  value: "net {h["net"]} ({h["nr"]} real, {h["ni"]} inverted)"\n  dim: "{fmt(h)} per 10^6 pixel-s"\n'
for h in headB:
    lab = f'Tier B {h["cls"]} pooled F146 (upper bound)'
    rows_yaml += f'- label: "{lab}"\n  value: "net {h["net"]} ({h["nr"]} real, {h["ni"]} inverted)"\n  dim: "{fmt(h)} per 10^6 pixel-s"\n'
rows_yaml += (f'- label: "Planted straight tracks (line3/4/6, sig>=20, pilot wfi01 copy)"\n'
              f'  value: "TRACK {n_track_plant} of {n_line_plant}"\n'
              f'  dim: "pairs PAIR {n_pair_plant} of {n_pair_tot}; PSF not-TRACK {n_psf_not_track} of {agg["psf"][1]}"\n')

code_files = ["run_all.sh", "gated_run.py", "fetchlib.py", "trackdetect.py", "01_inventory.py",
              "02_pilot_planted.py", "03_census.py", "04_analyze.py", "05_catrows.py", "05b_catclusters.py", "06_figures.py", "07_make_entry.py", "RULES.md"]
repro = ""
for f in code_files:
    repro += f'  - path: findings/code/{ID}/{f}\n    label: "attached file {f}"\n'
for f in ["fig_rates.png", "fig_morph.png", "fig_orientation.png", "tables_bundle.txt"]:
    repro += f'  - path: findings/assets/{ID}/{f}\n    label: "attached file {f}"\n'

chi_lines = "\n".join(
    f'{clsn}: chi2 {chi2[clsn]["chi2"]} on {chi2[clsn]["dof"]} dof (diagnostic only, not smoothed)'
    for clsn in ("PAIR", "TRACK", "COMPACT"))

md = f"""---
id: {ID}
name: "Roman program 1026 L2: single-exposure multi-pixel cosmic-ray track/cluster morphology census (F146)"
short_description: "{short}"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: cosmic-ray-multi-pixel-track-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutouts:
  - src: findings/assets/{ID}/fig_rates.png
    label: "Tier-A net multi-pixel cluster rates by class pooled over 18 detectors (left) and per-detector TRACK net rates (right), F146 single exposure. Error bars Poisson. Cells at or below zero are upper bounds."
  - src: findings/assets/{ID}/fig_morph.png
    label: "Tier-A clean cluster size distribution by class (left) and elongation distribution (right, 3-6 px), net counts."
  - src: findings/assets/{ID}/fig_orientation.png
    label: "TRACK (left) and PAIR (right) orientation histograms (detector position angle, 30-degree bins), Tier A real vs inverted."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/{ID}/fig_rates.png
  figure_caption: "Net (real minus inverted) Tier-A 2-6 px cluster rates by morphology class, pooled over the 18 detectors of the single program-1026 F146 exposure. TRACK is the elongated straight-track class; PAIR is 2 px; COMPACT is the round 3-6 px control population."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1026 single-exposure F146 multi-pixel track morphology census 18 detectors
summary_rows:
{rows_yaml}credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1026 (L2 calibrated detector images; L4 catalogue for the star/catalogue-row controls); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1026 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet controls)
  release: First public commissioning release (bucket listing of 2026-12-09)
batch_count: 18
reproduce:
  command: "See attached code bundle and run_all.sh. The census gates each fetch on 1-minute load below 40 and resumes from per-detector-exposure npz chunks; L2 arrays are fetched by ASDF range reads so no calibrated file is retained. All compute was on kurn."
  files:
{repro}---

## Single-exposure limits first (read before the rates)

Program 1026 has exactly one exposure in this release (r0102601001001001001_0001, F146, 2026-10-23, effective exposure time {expt:.2f} s in every detector-exposure). There is no second exposure, no repeat pair and no second filter. Consequences, frozen before counting and stated plainly:

- No repeat-based empirical-static exclusion exists: no persistent-seed, no >=3-of-N static-DNU and no sign-specific candidate-persistence exclusion of the kind used in the deep-field (1049/1062/1084) and 1061 multi-pixel censuses can be formed from one exposure.
- The static exclusion here is therefore DQ-only, in the two tiers frozen by the sibling single-pixel census muse_1026cosmic on this same exposure and reported together: Tier A (primary) excludes any cluster with a HOT(2048)|WARM(4096)|DO_NOT_USE(1) pixel in this exposure; Tier B (sensitivity, labelled upper bound wherever shown) excludes only HOT|WARM pixels. Tier A is known to bias rates low, because DO_NOT_USE acquired by genuine jump/cosmic-ray pixels is also removed (Tier-A peak-DNU fractions are 0 by construction, not a recovery measurement); Tier B is known to leave static-bad-pixel dips in the inverted control. The truth for a "static-cleaned" rate lies between two imperfect bounds, not at a point estimate.
- Sky-fixed star/galaxy cores cannot be removed by detector-coordinate repetition here. They are bounded, not removed: by the COMPACT control class, the inverted control (which does not bound real-only star cores), the saturation veto, the planted PSF arm, the pilot star control and the census-wide catalogue-row test below.
- No exposure-time constancy test, no cross-filter rate and no full-release rate can be claimed from one 101.2 s F146 exposure on one date.

## What was measured

This is a detector-pixel morphology census, not a sky-source claim, on program 1026 only. It is the complement of muse_1026cosmic on the identical frame. That census counts sharp SINGLE pixels (sig>=12, neighbour-max ratio<=0.35, sum3<=1.90, sum5<=2.40) and is Tier-A positive pooled (1110 real vs 397 inverted single pixels; Tier B inverted-dominated, as expected without DO_NOT_USE exclusion). Here the observable is different: connected multi-pixel clusters (sigB>=8 against the 128 px block median; headline pool 2-6 px with peak sigB>=12), classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise), under the detector frozen by muse_deepcosmictracks and copied verbatim (trackdetect.py byte-identical). The inverted-image control (sign-flipped sigB, same maps) is subtracted per cell. A saturation (DQ bit 2) veto applies in both tiers. Rates are per 10^6 pixel-seconds with tier-specific searched areas, errors Poisson from both arms. No muse_1026cosmic, muse_deepcosmictracks or muse_1061tracks number is pooled into any headline here; sibling numbers quoted are context only.

Sample (frozen before counting, attached RULES.md and verified by 01_inventory.py against the bucket key index): the whole program - the single F146 exposure, all 18 detectors, 18 detector-exposures (batch_count 18). Headline rates are Tier A pooled per class, with per-detector Tier-A rates and Tier-B pooled/per-detector rates (upper bounds) in the tables.

## Headline Tier-A rates (pooled, F146)

{hline(trackA)}
{hline(pairA)}
{hline(compA)}

## Tier-B sensitivity rates (upper bounds)

{hline(bycls(headB, "TRACK"))}
{hline(bycls(headB, "PAIR"))}
{hline(bycls(headB, "COMPACT"))}

Tier B is reported alongside Tier A exactly as in muse_1026cosmic: without DO_NOT_USE exclusion the inverted control is swamped by static-bad-pixel dips, so Tier-B nets are upper bounds on their classes, not detections. Any Tier-A cell with net at or below zero is likewise an upper bound (frozen contamination rule; no post-hoc cut was applied), with its raw real rate in the tables. COMPACT is the morphology control population (expected star/galaxy cores): a TRACK excess that merely tracked a COMPACT excess would not be a track signal. Per-detector heterogeneity (Tier A, diagnostic only, reported not smoothed): {chi_lines}. Size, elongation and orientation distributions and DQ fractions are in the attached tables bundle and figures.

## Inverted-control check (frozen)

Tier A clean headline pool pooled: {domA["nr"]} real, {domA["ni"]} inverted, net {domA["nr"]-domA["ni"]}.
Tier B clean headline pool pooled: {domB["nr"]} real, {domB["ni"]} inverted, net {domB["nr"]-domB["ni"]} (upper-bound tier; see above).

## Controls: planted recovery, PSF arm, catalogue rows, inverted

Planted on a copy of the pilot frame (F146 wfi01 of the same single exposure; planted copies excluded from rates, the unplanted wfi01 count enters the census once; 40 positions per shape/sigma cell, equal per-pixel sigma 12/20/40, quiet positions also free of HOT|WARM|DO_NOT_USE in an 11 px box so the Tier-A recovery definition is achievable): straight lines of length 3, 4 and 6 (horizontal, vertical and diagonal) at sigma>=20 recover as TRACK {n_track_plant} of {n_line_plant}, 2 px pairs as PAIR {n_pair_plant} of {n_pair_tot}, and the Moffat PSF arm (FWHM 1.7 px, peak sig 20/40) is not-TRACK {n_psf_not_track} of {agg["psf"][1]} (per-shape cells in tables bundle, planted_summary.txt). Recovery requires a sat-clean, Tier-A-clean headline cluster within 1 px of the planted peak. Single-pixel plants lie outside the 2-6 px headline pool by construction. The L-triple class is reported as measured. Census-wide catalogue-row test (all 18 detectors, Tier-A clean real cluster pixels): {cat_line}. On the unplanted pilot frame, bright L4 rows (psf_flux>2e4 nJy) matched to headline-pool clusters within 2 px are reported in planted_summary.txt and bound star-core leakage into TRACK on that frame; neither control removes census clusters. Cluster-centric version (Amendment A1 diagnostic, per-class fraction of Tier-A clean clusters matched to a row within 2 px, shifted control in parentheses in the tables): {catcl_line}. The TRACK matched fraction against its shifted control means most Tier-A TRACK clusters sit on catalogue sources in this single exposure; the unmatched minority is not promoted to a headline class (no post-hoc cut was applied).

## Limitations and what was not checked

- Single exposure (above): no repeat-based static exclusion of any kind exists; Tier A (biased low) and Tier B (contamination-dominated, upper bound) bracket the static-cleaning problem rather than solving it.
- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving multi-pixel clusters at sig>=8/peak>=12 in this one frozen configuration only (one F146 exposure, {expt:.1f} s, one date). No full-release, cross-filter or exposure-time claim is made.
- Sky-fixed faint star/galaxy cores cannot be removed by repetition; the inverted control does not bound them. The catalogue-row association fraction and COMPACT class bound the problem in aggregate only.
- Two-pixel PAIR elongation is undefined (a pair is trivially linear); pairs are reported by orientation only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes; a track population living mostly there would be missed.
- The latent-image test for single-date sky sources does not apply (no sky source claimed). Known-object position checks are likewise not applicable to a detector census; novelty was checked against the Skydex index at staging.
- DQ recovery fractions on Tier-A clusters are conditional on non-DNU pixels (labelled in the tables; peak-DNU is 0 by construction in Tier A).

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector copied verbatim from muse_deepcosmictracks. 01_inventory.py verifies the single-exposure sample against the bucket key index, 02_pilot_planted.py is the planted/star pilot, 03_census.py the gated resumable census, 04_analyze.py the DQ-tier unions and rates, 05_catrows.py the catalogue-row test, 05b_catclusters.py its cluster-centric diagnostic, 06_figures.py the three figures and this file generator is 07_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, planted, catalogue-row and inventory tables with ### headers; per-detector-exposure npz chunks and clean_clusters.csv are rebuilt by the census/analysis and are not attached.
"""
import shutil
for fn in ("fig_rates.png", "fig_morph.png", "fig_orientation.png"):
    src = f"{WORK}/figs/{fn}"
    if os.path.exists(src):
        shutil.copy(src, f"{SID}/{ID}/{fn}")
out = f"{SID}/{ID}/{ID}.md"
with open(out, "w") as fh:
    fh.write(md)
print("wrote", out, len(md), "claim chars", len(claim), "short", len(short), flush=True)
print("ENTRY_DONE", flush=True)
