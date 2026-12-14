#!/usr/bin/env python3
"""Build Skydex entry + tables bundle from summary.json/CSVs. House credit exact."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, json
from collections import Counter

WORK = "work/muse_keptracks"
SID = "skydex/muse_keptracks"
ID = "roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census"
S = json.load(open(f"{WORK}/summary.json"))
head = S["headline"]


def fmt(r):
    if r["rate"] is None:
        return "unmeasurable"
    return f"{r['rate']:.5f}+-{r['err']:.5f}"


def hline(h):
    ub = " (upper bound; net at or below zero)" if h["net"] <= 0 else ""
    lev = h["level"] + (f" {h['date']}" if h["date"] else "")
    ref = ""
    if h.get("pooled_reference"):
        pr = h["pooled_reference"]
        ref = f"; pooled reference net {pr['net']}, {pr['rate']:.5f}+-{pr['err']:.5f}"
    return (f"{h['cls']} {lev}: {h['nr']} real, {h['ni']} inverted, net {h['net']}, "
            f"{fmt(h)} per 10^6 pixel-s{ub}{ref}")


track = [h for h in head if h["cls"] == "TRACK"]
pair = [h for h in head if h["cls"] == "PAIR"]
compact = [h for h in head if h["cls"] == "COMPACT"]
all_lines = "\n".join(hline(h) for h in head)
neg_track = sum(1 for h in track if h["net"] <= 0)

prows = list(csv.DictReader(open(f"{WORK}/planted.csv")))


def planted_agg(shape, sigmin=20):
    cells = [r for r in prows if r["shape"] == shape and int(r["sig"]) >= sigmin]
    return Counter(r["cls"] for r in cells), len(cells)


agg = {s: planted_agg(s) for s in ("line3_h", "line3_diag", "line4_h", "line4_diag", "line6_h", "line6_vert", "pair_h", "pair_diag", "psf", "L3", "single")}
straight_shapes = ("line3_h", "line3_diag", "line4_h", "line4_diag", "line6_h", "line6_vert")
straight_track = sum(agg[s][0].get("TRACK", 0) for s in straight_shapes)
straight_n = sum(agg[s][1] for s in straight_shapes)
psf_not_track = agg["psf"][1] - agg["psf"][0].get("TRACK", 0)

planted_txt = open(f"{WORK}/planted_summary.txt").read() if os.path.exists(f"{WORK}/planted_summary.txt") else ""

parts = []
for name in ["summary_numbers.txt", "rates_headline.csv", "rates_perdate.csv", "rates_perdetector.csv",
             "rates_perdetector_date.csv", "size_distribution.csv", "elong_distribution.csv",
             "orientation_distribution.csv", "dq_summary.csv", "tallies.csv", "planted_summary.txt", "inventory.txt"]:
    p = f"{WORK}/{name}"
    if os.path.exists(p):
        parts.append(f"### {name}\n" + open(p).read().rstrip() + "\n")
bundle = (SID + f"/{ID}/tables_bundle.txt")
os.makedirs(f"{SID}/{ID}", exist_ok=True)
import shutil
for _f in ["fig_rates.png", "fig_perdetector.png", "fig_morph.png", "fig_orientation.png"]:
    shutil.copy(f"{WORK}/figs/{_f}", f"{SID}/{ID}/{_f}")
with open(bundle, "w") as fh:
    fh.write("\n".join(parts))

claim = (
    "Multi-pixel (2-6 px) cosmic-ray-like cluster census in 72 Roman L2 detector-exposures of "
    "program 1087 (Kepler tile, F146, 28.46223 s): the morphology complement to PR1411 "
    "(roman-1087-kepler-f146-cosmic-ray-sharp-pixel-rate), whose sharp single-pixel detector "
    "rejects equal-brightness pairs/triples by construction (planted pairs/triples 0/40). "
    f"Frozen detector copied from the muse_deepcosmictracks method (sigB>=8 candidate pixels, "
    f"peak>=12, second-moment elongation/perp-RMS classes PAIR/TRACK/COMPACT), inverted control "
    f"subtracted, static >=3-of-4 seed/DNU and saturation vetoes applied. "
    f"{len(track)} headline TRACK cell(s) under the frozen per-class pooling rule, "
    f"{neg_track} at or below zero net and quoted as upper bounds; per-date, per-detector by "
    f"morphology, size/elongation/orientation distributions and DQ fractions in the bundle. "
    f"Planted straight tracks (line3/4/6, sig>=20) recover as TRACK {straight_track}/{straight_n}; "
    f"planted Moffat PSF cores are not TRACK in {psf_not_track}/{agg['psf'][1]}."
)
short = "2-6 px cosmic-ray track/cluster morphology census in 72 Kepler-tile F146 L2 det-exp"
assert len(short) <= 120, len(short)
assert len(claim) < 2000, len(claim)

rows_yaml = ""
for h in head:
    lab = f"1087 F146 {h['cls']} " + (h["date"] or "pooled")
    rows_yaml += f'- label: "{lab}"\n  value: "net {h["net"]} ({h["nr"]} real, {h["ni"]} inverted)"\n  dim: "{fmt(h)} per 10^6 pixel-s"\n'
rows_yaml += (f'- label: "Planted straight tracks (sig>=20)"\n'
              f'  value: "TRACK {straight_track} of {straight_n}"\n'
              f'  dim: "PSF arm not-TRACK {psf_not_track} of {agg["psf"][1]}; see text"\n')

code_files = ["run_all.sh", "gated_run.py", "fetchlib.py", "trackdetect.py", "01_inventory.py",
              "02_pilot_planted.py", "03_census.py", "04_analyze.py", "05_figures.py", "06_make_entry.py", "RULES.md"]
repro = ""
for f in code_files:
    repro += f'  - path: findings/code/{ID}/{f}\n    label: "attached file {f}"\n'
for f in ["fig_rates.png", "fig_perdetector.png", "fig_morph.png", "fig_orientation.png", "tables_bundle.txt"]:
    repro += f'  - path: findings/assets/{ID}/{f}\n    label: "attached file {f}"\n'

md = f"""---
id: {ID}
name: "Roman program 1087 (Kepler tile) L2: multi-pixel cosmic-ray track/cluster morphology census (F146)"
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
    label: "Net multi-pixel cluster rates by morphology class (TRACK blue, PAIR orange, COMPACT green) for each headline cell under the frozen pooling rule. Error bars Poisson. Cells at or below zero net are upper bounds."
  - src: findings/assets/{ID}/fig_perdetector.png
    label: "Per-detector pooled net rates by morphology class (18 WFI detectors). Error bars Poisson sqrt(N_real+N_inv)."
  - src: findings/assets/{ID}/fig_morph.png
    label: "Clean cluster size (left) and elongation (right, 3-6 px) distributions, net counts."
  - src: findings/assets/{ID}/fig_orientation.png
    label: "Orientation histograms for TRACK (left) and PAIR (right), detector position angle in 30-degree bins, real vs inverted."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/{ID}/fig_rates.png
  figure_caption: "Net (real minus inverted) 2-6 px cluster rates by morphology class in program 1087 F146. TRACK is the elongated straight-track class; PAIR is 2 px; COMPACT is the round 3-6 px control population."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1087
summary_rows:
{rows_yaml}credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087 (Kepler-field mega-tile, F146; L2 calibrated detector images; L4 catalogue for the pilot star control); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1087 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet pilot star control only)
  release: First public commissioning release (bucket listing of 2026-12-09)
batch_count: 72
reproduce:
  command: "See attached code bundle and run_all.sh. The census gates each fetch on 1-minute load below 40 and resumes from per-detector-exposure npz chunks; L2 arrays are fetched by ASDF range reads so no calibrated file is retained."
  files:
{repro}---

## What was measured

This is a detector-pixel morphology census on Kepler tile program 1087, not a sky-source claim, and it is the complement of PR1411 (`roman-1087-kepler-f146-cosmic-ray-sharp-pixel-rate`, identical 72 detector-exposures). PR1411 counts sharp SINGLE pixels (sig>=12, neighbour-max ratio<=0.35, sum3<=1.90, sum5<=2.40); every kept PR1411 cluster is 1 px and its planted equal-brightness pairs/triples recover 0/40 by construction. The deep-fields single-pixel census PR923 has the same property on other programs. Here the observable is instead connected multi-pixel clusters, using the frozen detector of muse_deepcosmictracks (deep fields 1049/1062/1084, disjoint sample) copied verbatim: sigB>=8 pixels (excB/ERR against the 128 px block median), 8-connected, headline pool 2-6 px with peak sigB>=12, classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise, the star/galaxy-core control population). Orientation (detector position angle) is recorded per cluster. The inverted-image control (sign-flipped sigB from the same maps) is subtracted per cell. Static exclusions (HOT/WARM any-of-4, static-DNU >=3-of-4 shared; sign-specific candidate-seed persistence >=3-of-4) and a saturation (DQ bit 2) veto remove detector-fixed and saturated-core clusters; searched area is per-sign. Rates are per 10^6 pixel-seconds, errors Poisson from both arms. No PR1411/PR923 rate is pooled into any headline here.

Sample (frozen before counting, attached RULES.md; identical frames to PR1411): 72 detector-exposures, program 1087 F146 28.46223 s, all 18 detectors in 4 exposures — 2026-10-09 r0108701001001001001_0001/_0002 (target 283.88, 43.28) and 2026-11-03 r0108702029001001012_0001/_0002 (target 282.74, 46.04, closest other-date tile ~3 deg; no same-tile revisit exists). Pooling rule (frozen, per class): the two dates are pooled only if their net-rate difference is below 3 sigma for that class; otherwise the headline is per-date and the pooled value is shown as reference only.

## Headline rates (per 10^6 pixel-seconds, net = real - inverted)

{all_lines}

Any cell with net at or below zero is an upper bound on that class, not a detection (frozen contamination rule; no post-hoc cut was applied). Per-detector rates by morphology (pooled and per-date), size/elongation/orientation distributions, DQ fractions, static-vetoed and saturation-vetoed counts, and SINGLE/EXTENDED/low-peak tallies are in the attached tables bundle and figures. The COMPACT class is expected to be dominated by star/galaxy cores and is reported as the morphology control: a TRACK excess that merely tracked the COMPACT excess would not be a track signal.

## Controls: planted recovery, PSF arm, star pilot, inverted, static

Planted on the pilot frame copy (r0108701001001001001_0001 wfi01; 40 positions per shape/sigma cell, equal per-pixel sigma 12/20/40; the unplanted det-exp remains in the census because planting is in-memory only): straight lines of length 3, 4 and 6 (horizontal, vertical and diagonal) recover as TRACK in {straight_track}/{straight_n} instances at sig>=20 (per-shape cells in tables bundle, planted_summary.txt), 2 px pairs as PAIR, and the Moffat PSF arm (FWHM 1.7 px, peak sig 20/40) is not classified TRACK in {psf_not_track}/{agg['psf'][1]}. The L-triple class is reported as measured ({agg['L3'][0].get('TRACK',0)} TRACK, {agg['L3'][0].get('COMPACT',0)} COMPACT, {agg['L3'][0].get('MISS',0)} MISS of {agg['L3'][1]} at sig>=20). The inverted control is subtracted in every rate above; where it meets or exceeds the real count the cell is an upper bound. Static-vetoed counts (signature of the >=3-of-4 exclusions) are tabulated per headline cell in rates_headline.csv. On the unplanted pilot frame, bright L4 catalogue stars (psf_flux>2e4 nJy) were matched to headline-pool clusters within 2 px (see planted_summary.txt in the bundle): this bounds star-core leakage into TRACK in this field; it does not remove census clusters.

Pilot catalogue-star control (from planted_summary.txt): {planted_txt.strip().splitlines()[-1] if planted_txt.strip() else 'see bundle'}.

## Limitations and what was not checked

- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving multi-pixel slope clusters at sig>=8/peak>=12 in this one configuration (1087 F146, 28.46 s). No other program, filter or exposure time is covered, and per-second rates must not be pooled across configurations.
- Star/galaxy cores that move in detector coordinates between the two non-co-pointed dates escape the detector-coordinate persistence exclusion; they are bounded by the COMPACT class, the inverted control (which does not bound stars), the saturation veto, the planted PSF arm and the pilot star control, not removed cluster-by-cluster in the census.
- Two-pixel PAIR elongation is undefined (a pair is trivially linear); pairs are reported by orientation and class only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes; a track population living mostly there would be missed.
- The latent-image test for single-date sky sources does not apply (no sky source claimed). Known-object position checks are likewise not applicable to a detector census; novelty was checked against the Skydex index at staging.
- L4 catalogue matching was pilot-only (one detector-exposure); a census-wide catalogue-row association fraction was not measured. The two dates are different tiles (~3 deg apart), so per-date differences conflate detector state with sky/crowd differences, as in PR1411.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector (verbatim from muse_deepcosmictracks). 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the planted/star pilot, 03_census.py the gated resumable census, 04_analyze.py the unions and rates, 05_figures.py the four figures and this file's generator is 06_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
"""
out = f"{SID}/{ID}/{ID}.md"
with open(out, "w") as fh:
    fh.write(md)
print("wrote", out, len(md), "claim chars", len(claim), "short", len(short), flush=True)
print("ENTRY_DONE", flush=True)
