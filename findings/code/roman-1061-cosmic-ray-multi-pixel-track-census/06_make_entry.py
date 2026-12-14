#!/usr/bin/env python3
"""Build Skydex entry + tables bundle from summary.json/CSVs. House credit exact."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, json
from collections import Counter

WORK = "work/muse_1061tracks"
SID = "skydex/muse_1061tracks"
ID = "roman-1061-cosmic-ray-multi-pixel-track-census"
S = json.load(open(f"{WORK}/summary.json"))
head = S["headline"]
dom = S["dominance"]
FILTS = ["f062", "f106", "f146", "f158", "f213"]


def fmt(r):
    if r["rate"] is None:
        return "unmeasurable"
    return f"{r['rate']:.5f}+-{r['err']:.5f}"


track = [h for h in head if h["cls"] == "TRACK"]
pair = [h for h in head if h["cls"] == "PAIR"]
compact = [h for h in head if h["cls"] == "COMPACT"]
neg_cells = sum(1 for h in head if h["net"] <= 0)
alldom = dom["ALL"]
inv_dom_overall = alldom["ni"] >= alldom["nr"]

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

parts = []
for name in ["summary_numbers.txt", "rates_headline.csv", "rates_perdetector.csv",
             "rates_perfilterdetector.csv", "size_distribution.csv", "elong_distribution.csv",
             "orientation_distribution.csv", "dq_summary.csv", "tallies.csv",
             "planted_summary.txt", "inventory.txt"]:
    p = f"{WORK}/{name}"
    if os.path.exists(p):
        parts.append(f"### {name}\n" + open(p).read().rstrip() + "\n")
bundle_rel = f"{SID}/{ID}/tables_bundle.txt"
os.makedirs(f"{SID}/{ID}", exist_ok=True)
with open(bundle_rel, "w") as fh:
    fh.write("\n".join(parts))


def hline(h):
    ub = " (upper bound; net at or below zero, raw real rate quoted in tables)" if h["net"] <= 0 else ""
    raw = f"{h['raw_r']:.5f}" if h["raw_r"] is not None else "unmeasurable"
    return (f"{h['filt'].upper()} {h['cls']}: {h['nr']} real, {h['ni']} inverted, net {h['net']}, "
            f"net rate {fmt(h)} per 10^6 pixel-s, raw real rate {raw} per 10^6 pixel-s, "
            f"saturation-vetoed real/inverted {h['sat_r']}/{h['sat_i']}{ub}")


track_lines = "\n".join(hline(h) for h in track)
pair_lines = "\n".join(hline(h) for h in pair)
compact_lines = "\n".join(hline(h) for h in compact)

dom_lines = "\n".join(
    f"{f.upper()}: clean real {dom[f]['nr']}, clean inverted {dom[f]['ni']}, net {dom[f]['nr']-dom[f]['ni']}"
    for f in FILTS)
dom_lines += (f"\nALL FILTERS: clean real {alldom['nr']}, clean inverted {alldom['ni']}, "
              f"net {alldom['nr']-alldom['ni']}")

if inv_dom_overall:
    dom_sentence = (
        f"The inverted control dominates the clean headline pool overall ({alldom['ni']} inverted "
        f"against {alldom['nr']} real), and {neg_cells} of the 15 per-filter/class cells have net at or "
        f"below zero. Those cells are upper bounds only (raw real rates in the tables), and every "
        f"positive net below carries the same contamination caveat: an unidentified sharp "
        f"negative-excess population in these L2 products, already seen by the single-pixel "
        f"sibling census, can also feed the multi-pixel pool. No cause is claimed.")
else:
    dom_sentence = (
        f"Overall the clean headline pool is not inverted-dominated ({alldom['nr']} real against "
        f"{alldom['ni']} inverted), but {neg_cells} of the 15 per-filter/class cells still have net at "
        f"or below zero and are quoted as upper bounds (raw real rates in the tables).")

claim = (
    "Multi-pixel (2-6 px) cosmic-ray-like cluster morphology census in program 1061 "
    "(Abell 3128), 180 L2 detector-exposures in five filters on the frozen mid-block "
    "repeat-pair subsample, the morphology complement to the single-pixel sharp-seed "
    "census of the same frames (muse_1061cosmic), which rejects pairs/triples by "
    "construction and is inverted-dominated. Frozen detector (sigB>=8, peak>=12, "
    "second-moment elongation/perp-RMS; PAIR/TRACK/COMPACT classes): headline per-filter "
    f"TRACK/PAIR/COMPACT net rates (real minus inverted) per 10^6 pixel-s in the tables. "
    + dom_sentence +
    " Planted straight tracks recover as TRACK and planted PSF cores do not."
)
short = "1061 2-6 px cosmic-ray track/cluster morphology census, 180 L2 detector-exposures, five filters"
assert len(short) <= 120, len(short)
assert len(claim) < 2000, len(claim)

rows_yaml = ""
for h in track:
    lab = f"{h['filt'].upper()} TRACK"
    rows_yaml += f'- label: "{lab}"\n  value: "net {h["net"]} ({h["nr"]} real, {h["ni"]} inverted)"\n  dim: "{fmt(h)} per 10^6 pixel-s"\n'
for h in pair:
    lab = f"{h['filt'].upper()} PAIR"
    rows_yaml += f'- label: "{lab}"\n  value: "net {h["net"]} ({h["nr"]} real, {h["ni"]} inverted)"\n  dim: "{fmt(h)} per 10^6 pixel-s"\n'
rows_yaml += (f'- label: "Planted straight tracks (line3/4/6, sig>=20, pilot frame)"\n'
              f'  value: "TRACK {n_track_plant} of {n_line_plant}"\n'
              f'  dim: "pairs PAIR {n_pair_plant} of {n_pair_tot}; PSF not-TRACK {n_psf_not_track} of {agg["psf"][1]}"\n')

code_files = ["run_all.sh", "gated_run.py", "fetchlib.py", "trackdetect.py", "01_inventory.py",
              "02_pilot_planted.py", "03_census.py", "04_analyze.py", "05_figures.py", "06_make_entry.py", "RULES.md"]
repro = ""
for f in code_files:
    repro += f'  - path: findings/code/{ID}/{f}\n    label: "attached file {f}"\n'
for f in ["fig_rates.png", "fig_morph.png", "fig_orientation.png", "tables_bundle.txt"]:
    repro += f'  - path: findings/assets/{ID}/{f}\n    label: "attached file {f}"\n'

md = f"""---
id: {ID}
name: "Roman program 1061 L2: multi-pixel cosmic-ray track/cluster morphology census (Abell 3128)"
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
    label: "Net multi-pixel cluster rates by class (TRACK blue, PAIR orange, COMPACT green) per filter, frozen detector. Error bars Poisson. Cells at or below zero are upper bounds."
  - src: findings/assets/{ID}/fig_morph.png
    label: "Clean cluster size distribution by filter (left) and elongation distribution pooled over filters (right, 3-6 px), net counts."
  - src: findings/assets/{ID}/fig_orientation.png
    label: "TRACK (left) and PAIR (right) orientation histograms pooled over filters (detector position angle, 30-degree bins), real vs inverted."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/{ID}/fig_rates.png
  figure_caption: "Net (real minus inverted) 2-6 px cluster rates by morphology class and filter. TRACK is the elongated straight-track class; PAIR is 2 px; COMPACT is the round 3-6 px control population."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1061 Abell 3128 multi-pixel track census
summary_rows:
{rows_yaml}credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061 (L2 calibrated detector images; L4 catalogue for the pilot star control); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet pilot star control only)
  release: First public commissioning release (bucket listing of 2026-12-09)
batch_count: 180
reproduce:
  command: "See attached code bundle and run_all.sh. The census gates each fetch on 1-minute load below 40 and resumes from per-detector-exposure npz chunks; L2 arrays are fetched by ASDF range reads so no calibrated file is retained. All compute was on kurn."
  files:
{repro}---

## What was measured

This is a detector-pixel morphology census, not a sky-source claim, on program 1061 only (Abell 3128, single visit 2026-10-26/27). It is the complement of the sibling single-pixel census muse_1061cosmic on the identical frozen subsample. That census counts sharp SINGLE pixels (sig>=12, neighbour-max ratio<=0.35, sum3<=1.90, sum5<=2.40); every kept cluster there is 1 px, planted equal-brightness pairs/triples recover 0/40 by construction, and its clean inverted counts exceed its real counts in every filter (all five net rates negative; quoted there as upper bounds on the clean real rates, cause not identified). Here the observable is different: connected multi-pixel clusters (sigB>=8 pixels against the 128 px block median, same maps; headline pool 2-6 px with peak sigB>=12), classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise, the star/galaxy-core control population), under the detector frozen by muse_deepcosmictracks for programs 1049/1062/1084. The inverted-image control (sign-flipped sigB from the same maps) is subtracted per cell, with an explicit inverted-dominance check (below). Static HOT/WARM, static-DNU (>=3/10) and sign-specific candidate-persistence exclusions (per-filter pair and pooled >=3/10 windows) plus a saturation (DQ bit 2) veto define the clean pool; searched area is per-sign. Rates are per 10^6 pixel-seconds, errors Poisson from both arms. No muse_1061cosmic or muse_deepcosmictracks number is pooled into any headline here; the 1061cosmic result above is quoted context only.

Sample (frozen before counting, attached RULES.md): the muse_1061cosmic subsample — per filter (F062 224.54 s, F106/F158/F213 192.91 s, F146 151.80 s) the mid-block consecutive repeat pair, all 18 detectors: 10 exposures, 180 detector-exposures. Headline rates are per filter and class (15 cells); filters are not pooled (different exposure times/blocks), and a pooled-all-filters line appears only in the dominance check.

## Headline TRACK rates

{track_lines}

## PAIR rates

{pair_lines}

## COMPACT rates (control population)

{compact_lines}

Any cell with net at or below zero is an upper bound on that class, not a detection (frozen contamination rule; no post-hoc cut was applied), and its raw real rate is in the tables. COMPACT is expected to be dominated by star/galaxy cores in this crowded cluster field and is the morphology control: a TRACK excess that merely tracked the COMPACT excess would not be a track signal. Per-detector and per-(filter,detector) rates, size/elongation/orientation distributions and DQ fractions are in the attached tables bundle and figures.

## Inverted-dominance check (frozen)

{dom_lines}

{dom_sentence} This mirrors, as a check on a distinct observable, the inverted dominance reported by muse_1061cosmic for the single-pixel detector on these same frames; agreement or disagreement between the two detectors is reported here as measured, and no sharp negative-excess cause is identified in either census.

## Controls: planted recovery, PSF arm, star pilot, inverted

Planted on the pilot frame (F213 r0106101001001003001_0001 wfi01, excluded from rates; 40 positions per shape/sigma cell, equal per-pixel sigma 12/20/40): straight lines of length 3, 4 and 6 (horizontal, vertical and diagonal) at sigma>=20 recover as TRACK {n_track_plant} of {n_line_plant}, 2 px pairs as PAIR {n_pair_plant} of {n_pair_tot}, and the Moffat PSF arm (FWHM 1.7 px, peak sig 20/40) is not-TRACK {n_psf_not_track} of {agg['psf'][1]} (per-shape cells in tables bundle, planted_summary.txt). Single-pixel plants lie outside the 2-6 px headline pool by construction. The L-triple class is reported as measured. On the unplanted pilot frame, bright L4 catalogue stars (psf_flux>2e4 nJy) were matched to headline-pool clusters within 2 px; the matched class mix is reported in planted_summary.txt and bounds star-core leakage into TRACK in this crowded field; it does not remove census clusters.

## Limitations and what was not checked

- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving multi-pixel slope clusters at sig>=8/peak>=12 in this one frozen configuration only (10 of 108 imaging exposures, single 0.282 d visit). No full-release rate is claimed, and per-second rates must not be pooled across configurations.
- Inverted excess: where the inverted control meets or exceeds the real count the cell is an upper bound, and positive nets inherit the contamination caveat stated in the claim. The sharp negative-excess population seen at single-pixel level in these products is not identified here.
- Star/galaxy cores that move in detector coordinates between the pair exposures escape the detector-coordinate persistence exclusion; they are bounded by the COMPACT class, the inverted control (which does not bound stars), the saturation veto, the planted PSF arm and the pilot star control, not removed cluster-by-cluster in the census.
- Two-pixel PAIR elongation is undefined (a pair is trivially linear); pairs are reported by orientation only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes; a track population living mostly there would be missed.
- The latent-image test for single-date sky sources does not apply (no sky source claimed). Known-object position checks are likewise not applicable to a detector census; novelty was checked against the Skydex index at staging.
- L4 catalogue matching was pilot-only (one detector-exposure); a census-wide catalogue-row association fraction was not measured. This differs from muse_1061cosmic, which ran that test on five exposures at single-pixel level.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector (copied verbatim from muse_deepcosmictracks). 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the planted/star pilot, 03_census.py the gated resumable census, 04_analyze.py the unions and rates, 05_figures.py the three figures and this file's generator is 06_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
"""
out = f"{SID}/{ID}/{ID}.md"
with open(out, "w") as fh:
    fh.write(md)
print("wrote", out, len(md), "claim chars", len(claim), "short", len(short), flush=True)
print("ENTRY_DONE", flush=True)
