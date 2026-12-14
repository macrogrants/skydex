#!/usr/bin/env python3
"""Build Skydex entry + tables bundle from summary.json/CSVs. House credit exact."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, json
from collections import Counter

WORK = "work/muse_lmctracks"
SID = "skydex/muse_lmctracks"
ID = "roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census"
S = json.load(open(f"{WORK}/summary.json"))
head = S["headline"]

def fmt(r):
    if r["rate"] is None:
        return "unmeasurable"
    return f"{r['rate']:.5f}+-{r['err']:.5f}"

def fmt_dil(h):
    if h["dilated_rate"] is None:
        return "unmeasurable"
    return f"{h['dilated_rate']:.5f}"

track = [h for h in head if h["cls"] == "TRACK"]
pair = [h for h in head if h["cls"] == "PAIR"]
compact = [h for h in head if h["cls"] == "COMPACT"]
pos_track = [h for h in track if h["positive_both"]]
ub_track = [h for h in track if not h["positive_both"]]

prows = list(csv.DictReader(open(f"{WORK}/planted.csv")))
def planted_agg(shape):
    cells = [r for r in prows if r["shape"] == shape and int(r["sig"]) >= 20]
    return Counter(r["cls"] for r in cells), len(cells)
agg = {s: planted_agg(s) for s in ("line3_h", "line4_diag", "line6_h", "pair_h", "psf", "L3")}
line_shapes = ("line3_h", "line4_diag", "line6_h")
line_track = sum(agg[s][0].get("TRACK", 0) for s in line_shapes)
line_n = sum(agg[s][1] for s in line_shapes)
psf_not = agg["psf"][1] - agg["psf"][0].get("TRACK", 0)

star_txt = open(f"{WORK}/planted_summary.txt").read()
star_lines = [ln for ln in star_txt.splitlines() if ln.startswith("p1")]

parts = []
for name in ["summary_numbers.txt", "rates_headline.csv", "rates_perdetector.csv",
             "size_distribution.csv", "elong_distribution.csv", "orientation_distribution.csv",
             "dq_summary.csv", "tallies.csv", "planted_summary.txt", "inventory.txt"]:
    p = f"{WORK}/{name}"
    if os.path.exists(p):
        parts.append(f"### {name}\n" + open(p).read().rstrip() + "\n")
bundle = (SID + f"/{ID}/tables_bundle.txt")
os.makedirs(f"{SID}/{ID}", exist_ok=True)
with open(bundle, "w") as fh:
    fh.write("\n".join(parts))

def hline(h):
    return (f"{h['group']} {h['cls']} EXACT: {h['nr']} real, {h['ni']} inverted, net {h['net']}, "
            f"{fmt(h)} per 10^6 pixel-s; DILATED net {h['dilated_net']} ({h['dilated_nr']}/{h['dilated_ni']}), "
            f"{fmt_dil(h)} per 10^6 pixel-s; verdict {h['verdict']}")

track_lines = "\n".join(hline(h) for h in track)
pair_lines = "\n".join(hline(h) for h in pair)
compact_lines = "\n".join(hline(h) for h in compact)

claim = (
    "Multi-pixel (2-6 px) cosmic-ray-like track morphology census in 216 Roman L2 "
    "detector-exposures in the crowded LMC programs 1018 (two F146 epochs) and 1006 "
    "(four filters). Frozen deep-fields detector (sigB>=8 candidate pixels, peak>=12, "
    "second-moment elongation/perp-RMS; PAIR/TRACK/COMPACT) with inverted control, "
    "saturation veto, exact and dilated repeat-persistence exclusions, and a pilot "
    f"catalogue-star control. Of 6 headline TRACK cells, {len(pos_track)} have net "
    f"counts positive under both exclusion variants; the other {len(ub_track)} are "
    "quoted as contamination-dominated upper bounds, because the inverted control "
    "does not bound star cores in this crowded field. Planted straight tracks are "
    "recovered as TRACK and planted PSF cores are not."
)
short = "2-6 px cosmic-ray track morphology census in crowded LMC 1018/1006 L2 frames"
assert len(short) <= 120, len(short)
assert len(claim) < 2000, len(claim)

rows_yaml = ""
for h in track:
    rows_yaml += (f'- label: "{h["group"]} TRACK exact"\n'
                  f'  value: "net {h["net"]} ({h["nr"]} real, {h["ni"]} inverted); dilated net {h["dilated_net"]}"\n'
                  f'  dim: "{fmt(h)} per 10^6 pixel-s; {h["verdict"]}"\n')
rows_yaml += (f'- label: "Planted straight tracks (line3/4/6, sig>=20, both pilots)"\n'
              f'  value: "TRACK {line_track} of {line_n}"\n'
              f'  dim: "PSF arm not-TRACK {psf_not} of {agg["psf"][1]}; see entry text"\n')

code_files = ["run_all.sh", "gated_run.py", "fetchlib.py", "trackdetect.py", "01_inventory.py",
              "02_pilot_planted.py", "03_census.py", "04_analyze.py", "05_figures.py", "06_make_entry.py", "RULES.md"]
repro = ""
for f in code_files:
    repro += f'  - path: findings/code/{ID}/{f}\n    label: "attached file {f}"\n'
for f in ["fig_rates.png", "fig_morph.png", "fig_orientation.png", "tables_bundle.txt"]:
    repro += f'  - path: findings/assets/{ID}/{f}\n    label: "attached file {f}"\n'

star_block = "\n".join(star_lines)
md = f"""---
id: {ID}
name: "Roman LMC 1018/1006 L2: cosmic-ray multi-pixel track morphology census"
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
    label: "Net multi-pixel cluster rates by class per LMC group (bars exact exclusion, black ticks dilated sensitivity). TRACK blue, PAIR orange, COMPACT green (star-core control)."
  - src: findings/assets/{ID}/fig_morph.png
    label: "Clean cluster size and elongation distributions, net counts per group (exact exclusion)."
  - src: findings/assets/{ID}/fig_orientation.png
    label: "TRACK orientation histograms (detector position angle, 30-degree bins), real vs inverted, per group."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/{ID}/fig_rates.png
  figure_caption: "Net (real minus inverted) 2-6 px cluster rates by morphology class in the crowded LMC. A cell is a positive rate only if positive under both the exact and dilated repeat exclusions; otherwise it is an upper bound."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018 LMC multi-pixel track census
- Roman WFI program 1006 LMC multi-pixel track census
summary_rows:
{rows_yaml}credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006 (L2 calibrated detector images; L4 catalogues for the pilot star control); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet pilot star control only)
  release: First public commissioning release (bucket listing of 2026-12-09)
batch_count: 216
reproduce:
  command: "See attached code bundle and run_all.sh. The census gates each fetch on 1-minute load below 40 and resumes from per-detector-exposure npz chunks; L2 arrays are fetched by ASDF range reads so no calibrated file is retained."
  files:
{repro}---

## What was measured

This is a detector-pixel morphology census, not a sky-source claim, and it is the LMC member of the multi-pixel track family whose sparse-field version is muse_deepcosmictracks (1049/1062/1084). It is the morphology complement to PR923 (`roman-commissioning-cosmic-ray-sharp-pixel-rate`) and to the LMC single-pixel census on these same 216 frames (muse_lmccosmic), whose sharp-seed detector keeps only 1 px clusters and whose net there was contamination-dominated by faint star cores. Here the candidate pixels are connected multi-pixel clusters: sigB>=8 pixels (excB/ERR against the 128 px block median, same maps as PR923), 8-connected, headline pool 2-6 px with peak sigB>=12, classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise). Orientation (detector position angle) is recorded per cluster. The inverted-image control (sign-flipped sigB from the same maps) is subtracted per cell. No single-pixel rate from any sibling census is pooled into any headline here.

Sample (frozen before counting, attached RULES.md): 216 detector-exposures, the same frames as muse_lmccosmic — stratum A: 1018 epoch 2026-11-17 F146 (four consecutive repeats); stratum B: 1018 epoch 2026-11-29 F146 (four repeats); stratum C: 1006 mosaic step 1 on 2026-11-09 in F062/F106/F146/F213 (the four filters are the repeats, same pointing to <0.3 px); each x18 detectors. Headline groups are per stratum/filter and are never pooled across strata, filters or epochs.

## Star-core contamination controls (crowded field; read before the rates)

The LMC is crowded, and this is stated plainly because it decides what the numbers mean. Star and galaxy cores are positive sources present only in the real arm, so the inverted control bounds symmetric noise/DQ populations and does NOT bound star-core leakage. Five frozen controls bound that leakage instead, and none was tuned after seeing counts: (1) a saturation (DQ bit 2) veto removes saturated-star bleed cores; (2) per-stratum repeat-persistence exclusions in detector coordinates (HOT/WARM union, static-DNU in >=3 of 4 repeats, sign-specific candidate pixels in >=3 of 4), in two variants — EXACT (primary) and DILATED by Chebyshev 2 px, the latter covering the few-pixel pointing drift between repeats that muse_lmccosmic showed defeats exact-pixel rules for faint cores; (3) the COMPACT class is reported beside every TRACK cell as the round star-core control population; (4) the planted Moffat PSF arm must not classify TRACK; (5) a pilot catalogue-star control (bright L4 rows matched to headline clusters within 2 px on two pilot detector-exposures). CONTAMINATION RULE (frozen): a headline cell is a positive net rate only if its net is positive under BOTH variants; otherwise it is an upper bound / contamination-dominated cell, with both variant counts printed below. Per-detector rates, distributions, DQ fractions and tallies are in the attached tables bundle.

## Headline TRACK rates

{track_lines}

## PAIR rates

{pair_lines}

## COMPACT rates (star-core control population)

{compact_lines}

## Controls: planted recovery, PSF arm, star pilot, inverted

Planted on the two pilot frames (1018 epoch A wfi01 F146; 1006 F146 wfi01; 40 positions per shape/sigma cell sought in quiet pixels, equal per-pixel sigma 12/20/40; pilot frames excluded from rates; if the quiet pool in this crowded field ran out, per-cell denominators are the planted counts, as frozen): straight lines of length 3, 4 and 6 (horizontal, vertical, diagonal) at sigma>=20 recover as TRACK {line_track} of {line_n} planted; 2 px pairs recover as PAIR and the Moffat PSF arm (FWHM 1.7 px, peak sig 20/40) is not-TRACK in {psf_not} of {agg["psf"][1]} cases (per-shape/per-cell counts in the tables bundle, planted_summary.txt section). The inverted control is subtracted in every rate above. Pilot catalogue-star control (bright rows psf_flux>2e4 nJy, match within 2 px):

{star_block}

The matched class mix and the TRACK fraction among matched 3-6 px clusters bound star-core -> TRACK leakage on those two frames; they do not remove census clusters.

## Limitations and what was not checked

- Crowding is the headline limitation, stated above: exact-pixel repeat exclusion is known (muse_lmccosmic, same frames) to leave most faint star cores because they drift >1 px between repeats; the dilated variant is therefore co-required for any positive cell, and cells failing it are upper bounds, not cosmic-ray rates. Even both-variant-positive cells can retain star-core contributions the pilot control only bounds on two frames. In the realized counts every TRACK cell is positive under both variants, yet the 1018 epoch A/B and 1006 F146 nets are millions to tens of thousands of clusters with COMPACT nets larger in every group, so those large nets are contamination-dominated upper bounds in practice and must not be read as clean cosmic-ray rates; only the 1006 F062/F106/F213 TRACK cells (hundreds of clusters) are at a scale where a track population could be separated, and even there the COMPACT control exceeds TRACK. The pilot bright-star control binds bright cores only: bright L4 rows (psf_flux>2e4 nJy) match the headline pool in only 3 of 21573 (1018A pilot) and 2 of 18077 (1006 pilot) cases because bright cores form EXTENDED >6 px clusters outside the pool, so it does not bound the faint cores that dominate the pool.
- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving multi-pixel slope clusters at sig>=8/peak>=12 in the frozen configurations only (1018 F146 at 66.4 s; 1006 filters at 60.1-66.4 s). Per-second rates must not be pooled across configurations.
- Two-pixel PAIR elongation is undefined (a pair is trivially linear); pairs are reported by orientation only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes.
- Census-wide catalogue-row association was not measured (pilot-only, two detector-exposures); the L4 fraction test of PR923 was not repeated for the multi-pixel pool.
- The latent-image test for single-date sky sources does not apply (no sky source claimed). Known-object position checks are likewise not applicable to a detector census; novelty was checked against the Skydex index at staging.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector (copied from muse_deepcosmictracks). 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the planted/star pilot, 03_census.py the gated resumable census, 04_analyze.py the unions and rates, 05_figures.py the three figures, and this file's generator is 06_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
"""
out = f"{SID}/{ID}/{ID}.md"
with open(out, "w") as fh:
    fh.write(md)
print("wrote", out, len(md), "claim chars", len(claim), "short", len(short), flush=True)
print("ENTRY_DONE", flush=True)
