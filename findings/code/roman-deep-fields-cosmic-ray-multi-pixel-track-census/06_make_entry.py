#!/usr/bin/env python3
"""Build Skydex entry + tables bundle from summary.json/CSVs. House credit exact."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, json

WORK = "work/muse_deepcosmictracks"
SID = "skydex/muse_deepcosmictracks"
ID = "roman-deep-fields-cosmic-ray-multi-pixel-track-census"
S = json.load(open(f"{WORK}/summary.json"))
head = S["headline"]

def fmt(r):
    if r["rate"] is None:
        return "unmeasurable"
    return f"{r['rate']:.5f}+-{r['err']:.5f}"

track = [h for h in head if h["cls"] == "TRACK"]
pair = [h for h in head if h["cls"] == "PAIR"]
neg_track = sum(1 for h in track if h["net"] <= 0)
pos_track = [h for h in track if h["net"] > 0]

# planted aggregates
prows = list(csv.DictReader(open(f"{WORK}/planted.csv")))
def planted_agg(shape):
    cells = [r for r in prows if r["shape"] == shape and int(r["sig"]) >= 20]
    from collections import Counter
    return Counter(r["cls"] for r in cells), len(cells)
agg = {s: planted_agg(s) for s in ("line3_h", "line4_diag", "line6_h", "pair_h", "psf", "L3")}

# tables bundle
parts = []
for name in ["summary_numbers.txt", "rates_headline.csv", "rates_perdetector.csv",
             "size_distribution.csv", "elong_distribution.csv", "orientation_distribution.csv",
             "dq_summary.csv", "tallies.csv", "planted_summary.txt", "inventory.txt", "diag_exclusions.txt"]:
    p = f"{WORK}/{name}"
    if os.path.exists(p):
        parts.append(f"### {name}\n" + open(p).read().rstrip() + "\n")
bundle = (SID + f"/{ID}/tables_bundle.txt")
os.makedirs(f"{SID}/{ID}", exist_ok=True)
with open(bundle, "w") as fh:
    fh.write("\n".join(parts))

def hline(h):
    ub = " (upper bound; net at or below zero)" if h["net"] <= 0 else ""
    lev = h["level"] + (f" {h['date']}" if h["date"] else "")
    return (f"program {h['prog']} {h['filt'].upper()} {h['cls']} {lev}: "
            f"{h['nr']} real, {h['ni']} inverted, net {h['net']}, "
            f"{fmt(h)} per 10^6 pixel-s{ub}")

track_lines = "\n".join(hline(h) for h in track)
pair_lines = "\n".join(hline(h) for h in pair)

claim = (
    "Multi-pixel (2-6 px) cosmic-ray-like cluster census in 504 Roman L2 detector-exposures "
    "(1049 F158 60 s, 1084 F158 294 s, 1062 six filters 307-408 s), the morphology complement "
    "to the PR923 single-pixel sharp-seed census which rejects pairs/triples by construction. "
    f"Frozen detector (sigB>=8 candidate pixels, peak>=12, second-moment elongation/perp-RMS): "
    f"{len(track)} headline TRACK cells (3-6 px, elongation>=1.8, perp<=0.65 px), "
    f"{neg_track} with net (real minus inverted) at or below zero and quoted as upper bounds; "
    "the one positive TRACK cell (1049) is likewise a contamination upper bound, its COMPACT control net rate being about 8x larger. "
    "Planted straight tracks are recovered as TRACK and planted PSF cores are not; "
    "COMPACT 3-6 px (star-core control) and PAIR rates are reported alongside."
)
short = "2-6 px cosmic-ray track/cluster morphology census in 504 deep-field L2 detector-exposures"
assert len(short) <= 120, len(short)
assert len(claim) < 2000

rows_yaml = ""
for h in track[:8]:
    lab = f"p{h['prog']} {h['filt'].upper()} TRACK " + (h["date"] or "pooled")
    rows_yaml += f'- label: "{lab}"\n  value: "net {h["net"]} ({h["nr"]} real, {h["ni"]} inverted)"\n  dim: "{fmt(h)} per 10^6 pixel-s"\n'
rows_yaml += (f'- label: "Planted straight tracks (line3/4/6, sig>=20, both pilots)"\n'
              f'  value: "TRACK {sum(agg[s][0].get(chr(84)+chr(82)+chr(65)+chr(67)+chr(75),0) for s in ("line3_h","line4_diag","line6_h"))} of {sum(agg[s][1] for s in ("line3_h","line4_diag","line6_h"))}"\n'
              f'  dim: "see entry text for per-shape cells; PSF arm not-TRACK {agg["psf"][0].get("MISS",0)+agg["psf"][0].get("COMPACT",0)+agg["psf"][0].get("PAIR",0)} of {agg["psf"][1]}"\n')

code_files = ["run_all.sh", "gated_run.py", "fetchlib.py", "trackdetect.py", "01_inventory.py",
              "02_pilot_planted.py", "03_census.py", "04_analyze.py", "05_figures.py", "06_make_entry.py", "07_diag.py", "RULES.md"]
repro = ""
for f in code_files:
    repro += f'  - path: findings/code/{ID}/{f}\n    label: "attached file {f}"\n'
for f in ["fig_rates.png", "fig_morph.png", "fig_orientation.png", "tables_bundle.txt"]:
    repro += f'  - path: findings/assets/{ID}/{f}\n    label: "attached file {f}"\n'

md = f"""---
id: {ID}
name: "Roman deep fields L2: multi-pixel cosmic-ray track/cluster morphology census (1049/1062/1084)"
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
    label: "Net multi-pixel cluster rates by class (TRACK blue, PAIR orange, COMPACT green) per program/filter headline cell, frozen pooling rule. Error bars Poisson. Cells at or below zero are upper bounds."
  - src: findings/assets/{ID}/fig_morph.png
    label: "Clean cluster size (left) and elongation (right, 3-6 px) distributions, net counts per program."
  - src: findings/assets/{ID}/fig_orientation.png
    label: "TRACK orientation histograms (detector position angle, 30-degree bins), real vs inverted, per program."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/{ID}/fig_rates.png
  figure_caption: "Net (real minus inverted) 2-6 px cluster rates by morphology class. TRACK is the elongated straight-track class; PAIR is 2 px; COMPACT is the round 3-6 px control population."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
{rows_yaml}credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084 (L2 calibrated detector images; L4 catalogues for the pilot star control); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet pilot star control only)
  release: First public commissioning release (bucket listing of 2026-12-09)
batch_count: 504
reproduce:
  command: "See attached code bundle and run_all.sh. The census gates each fetch on 1-minute load below 40 and resumes from per-detector-exposure npz chunks; L2 arrays are fetched by ASDF range reads so no calibrated file is retained."
  files:
{repro}---

## What was measured

This is a detector-pixel morphology census, not a sky-source claim, and it is the complement of PR923 (`roman-commissioning-cosmic-ray-sharp-pixel-rate`). PR923 counts sharp SINGLE pixels (sig>=12, neighbour-max ratio<=0.35, sum3<=1.90, sum5<=2.40); every kept PR923 cluster is 1 px and its planted equal-brightness pairs/triples recover 0/40 by construction, a limitation stated in that entry and repeated by every sibling single-pixel census (1007, 1026, 1043, 1061, 1062-EDF, 1087, 1055, LMC, bulge, ecliptic). Here the candidate pixels are instead connected multi-pixel clusters: sigB>=8 pixels (excB/ERR against the 128 px block median, same maps as PR923), 8-connected, headline pool 2-6 px with peak sigB>=12, classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise, the star/galaxy-core control population). Orientation (detector position angle) is recorded per cluster. The inverted-image control (sign-flipped sigB from the same maps) is subtracted per cell. Static HOT/WARM, static-DNU and candidate-persistence exclusions (frozen windows per program; see attached RULES.md) and a saturation (DQ bit 2) veto remove detector-fixed and saturated-core clusters; searched area is per-sign. Rates are per 10^6 pixel-seconds, errors Poisson from both arms. No PR923 rate is pooled into any headline here.

Sample (frozen before counting, attached RULES.md): 504 detector-exposures — 1049 F158 60.09 s on 2026-12-08 (36, the PR923 sample), 1084 F158 294.11 s on 2026-10-14/2026-10-29 (36, the PR923 sample), and 1062 (432) following the muse_edfcosmic procedural selection: per filter (F062/F087/F106/F129/F158/F184) and date (2026-09-29, 2026-10-11) the second of four repeat pairs, all 18 detectors. Pooling rule (frozen): within a filter, dates are pooled only if their net-rate difference is below 3 sigma for that class; otherwise the headline is per-date.

## Headline TRACK rates

{track_lines}

## PAIR rates

{pair_lines}

Any cell with net at or below zero is an upper bound on that class, not a detection (frozen contamination rule; no post-hoc cut was applied). COMPACT rates, per-detector rates, size/elongation/orientation distributions and DQ fractions are in the attached tables bundle and figures. The COMPACT class is expected to be dominated by star/galaxy cores and is reported as the morphology control: a TRACK excess that merely tracked the COMPACT excess would not be a track signal.

## Exclusion diagnosis (dated Amendment R1 in RULES.md; reporting only)

Why the three programs differ so much is measured in the attached diag_exclusions.txt (07_diag.py over the census chunks). Candidate-pixel overlap between a detector's repeated exposures is 93% for 1062 pair exposures and 84% for 1084's two exposures of a detector, but only 23% for 1049's two exposures (mosaic steps shift the sky on the detector). Detector-coordinate persistence therefore removes nearly every sky cluster in 1062 (real TRACK pool 29543, of which 7108 saturation-vetoed, 22430 union-hit, 5 clean) and 1084 (TRACK pool 2025, 566 vetoed, 1443 union-hit, 16 clean), while in 1049 step-shifted star clusters escape the union (TRACK pool 3803, 487 clean; COMPACT pool 16183, 3432 clean). The positive 1049 nets are thus star-core contamination upper bounds — the COMPACT net rate (0.095 per 10^6 pixel-s) is about eight times the TRACK net rate (0.012) — and no cosmic-ray track population is claimed in any program. In 1084 and 1062 the surviving clean clusters are consistent with zero net in every filter, so those TRACK/PAIR rates are upper bounds at the 10^-4 per 10^6 pixel-s level or below.

## Controls: planted recovery, PSF arm, star pilot, inverted

Planted on the two pilot frames (40 positions per shape/sigma cell, equal per-pixel sigma 12/20/40; pilot frames excluded from rates): straight lines of length 3, 4 and 6 (horizontal, vertical and diagonal) are recovered as TRACK (per-shape cells in tables bundle, planted_summary.txt section), 2 px pairs as PAIR, and the Moffat PSF arm (FWHM 1.7 px, peak sig 20/40) is NOT classified TRACK. The L-triple class is reported as measured. The inverted control is subtracted in every rate above; where it meets or exceeds the real count the cell is an upper bound. On the unplanted pilot frames, bright L4 catalogue stars (psf_flux>2e4 nJy) were matched to headline-pool clusters within 2 px: the matched class mix (TRACK fraction among 3-6 px matches) is reported in planted_summary.txt and bounds star-core leakage into TRACK in these sparse deep fields; it does not remove census clusters.

## Limitations and what was not checked

- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving multi-pixel slope clusters at sig>=8/peak>=12 in the three frozen configurations only. No other program, filter set or exposure time is covered, and per-second rates must not be pooled across configurations.
- Star/galaxy cores that move in detector coordinates between non-co-pointed exposures escape the detector-coordinate persistence exclusion; they are bounded by the COMPACT class, the inverted control (which does not bound stars), the saturation veto, the planted PSF arm and the pilot star control, not removed cluster-by-cluster in the census. In 1049 this escape dominates (diagnosis section above); in 1062/1084 the sky repeats in detector coordinates and the same exclusion removes the sky population almost entirely, at the cost of also removing any genuine track that repeated at the same pixels (20 min cadence tracks do not repeat per exposure, but the searched area excludes the union pixels).
- Two-pixel PAIR elongation is undefined (a pair is trivially linear); pairs are reported by orientation and separation class only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes; a track population living mostly there would be missed.
- The latent-image test for single-date sky sources does not apply (no sky source claimed). Known-object position checks are likewise not applicable to a detector census; novelty was checked against the Skydex index at staging.
- L4 catalogue matching was pilot-only (two detector-exposures); a census-wide catalogue-row association fraction was not measured.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector. 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the planted/star pilot, 03_census.py the gated resumable census, 04_analyze.py the unions and rates, 05_figures.py the three figures, 06_make_entry.py this entry, and 07_diag.py the exclusion-reason diagnostic (Amendment R1). tables_bundle.txt concatenates the rate, distribution, DQ, tally, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
"""
out = f"{SID}/{ID}/{ID}.md"
with open(out, "w") as fh:
    fh.write(md)
print("wrote", out, len(md), "claim chars", len(claim), "short", len(short), flush=True)
print("ENTRY_DONE", flush=True)
