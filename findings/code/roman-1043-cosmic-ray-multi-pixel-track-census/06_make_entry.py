#!/usr/bin/env python3
"""Build Skydex entry + tables bundle from summary.json/CSVs. House credit exact."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, json
from collections import Counter

WORK = "work/muse_1043tracks"
SID = "skydex/muse_1043tracks"
ID = "roman-1043-cosmic-ray-multi-pixel-track-census"
S = json.load(open(f"{WORK}/summary.json"))
head = S["headline"]
dom = S["dominance"]
EFKEYS = [f"e{e}_{f}" for e in (0, 1, 2) for f in ("f062", "f158")]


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
             "rates_perepochfilterdetector.csv", "rates_reference_pooled.csv",
             "size_distribution.csv", "elong_distribution.csv",
             "orientation_distribution.csv", "dq_summary.csv", "tallies.csv",
             "planted_summary.txt", "inventory.txt", "diag_chunks.txt",
             "diag_pa_raw.txt", "diag_wcs2.txt"]:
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
    lab = f"E{h['epoch']} {h['filt'].upper()}"
    return (f"{lab} {h['cls']}: {h['nr']} real, {h['ni']} inverted, net {h['net']}, "
            f"net rate {fmt(h)} per 10^6 pixel-s, raw real rate {raw} per 10^6 pixel-s, "
            f"saturation-vetoed real/inverted {h['sat_r']}/{h['sat_i']}{ub}")


track_lines = "\n".join(hline(h) for h in track)
pair_lines = "\n".join(hline(h) for h in pair)
compact_lines = "\n".join(hline(h) for h in compact)

dom_lines = "\n".join(
    f"{ef.upper()}: clean real {dom[ef]['nr']}, clean inverted {dom[ef]['ni']}, net {dom[ef]['nr']-dom[ef]['ni']}"
    for ef in EFKEYS)
dom_lines += (f"\nALL EPOCHS/FILTERS: clean real {alldom['nr']}, clean inverted {alldom['ni']}, "
              f"net {alldom['nr']-alldom['ni']}")

if inv_dom_overall:
    dom_sentence = (
        f"The inverted control dominates the clean headline pool overall ({alldom['ni']} inverted "
        f"against {alldom['nr']} real), and {neg_cells} of the 18 per-(epoch,filter)/class cells have net at or "
        f"below zero. Those cells are upper bounds only (raw real rates in the tables), and every "
        f"positive net below carries the same contamination caveat: an unidentified sharp "
        f"negative-excess population in these L2 products can also feed the multi-pixel pool. "
        f"No cause is claimed.")
else:
    if neg_cells == 0:
        dom_sentence = (
            f"Overall the clean headline pool is not inverted-dominated ({alldom['nr']} real against "
            f"{alldom['ni']} inverted), and none of the 18 per-(epoch,filter)/class cells has net at "
            f"or below zero.")
    else:
        dom_sentence = (
            f"Overall the clean headline pool is not inverted-dominated ({alldom['nr']} real against "
            f"{alldom['ni']} inverted), but {neg_cells} of the 18 per-(epoch,filter)/class cells still have net at "
            f"or below zero and are quoted as upper bounds (raw real rates in the tables).")

claim = (
    "Multi-pixel (2-6 px) cosmic-ray-like cluster morphology census in program 1043 "
    "(Kepler-field main pointing), 216 L2 detector-exposures (3 epochs x F062/F158 x "
    "9 odd detectors x 4 repeats) on the frozen muse_1043cosmic subsample, the "
    "morphology complement to its single-pixel sharp-seed census of the same frames, "
    "which rejects pairs/triples by construction. Frozen detector (sigB>=8, peak>=12, "
    "second-moment elongation/perp-RMS; PAIR/TRACK/COMPACT classes): headline "
    "per-(epoch,filter) TRACK/PAIR/COMPACT net rates (real minus inverted) per "
    "10^6 pixel-s in the tables. " + dom_sentence +
    " Planted straight tracks recover as TRACK and planted PSF cores do not. "
    "The E0 F062 cell is anomalous and reported as measured, not as a clean cosmic-ray rate: "
    "its TRACK excess is orientation-concentrated (60-120 deg) and survives the within-epoch "
    "persistence exclusion that removes the corresponding E0 F158 population (repeat pointings "
    "are identical to <0.1 arcsec in both), consistent with early-epoch elongated star cores "
    "escaping detector-coordinate persistence; no cause is claimed."
)
short = "1043 2-6 px cosmic-ray track/cluster morphology census, 216 L2 detector-exposures, 3 epochs x F062/F158"
assert len(short) <= 120, len(short)
assert len(claim) < 2000, (len(claim), claim)

rows_yaml = ""
for h in track:
    lab = f"E{h['epoch']} {h['filt'].upper()} TRACK"
    rows_yaml += f'- label: "{lab}"\n  value: "net {h["net"]} ({h["nr"]} real, {h["ni"]} inverted)"\n  dim: "{fmt(h)} per 10^6 pixel-s"\n'
for h in pair:
    lab = f"E{h['epoch']} {h['filt'].upper()} PAIR"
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
name: "Roman program 1043 L2: multi-pixel cosmic-ray track/cluster morphology census (3 epochs, F062/F158)"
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
    label: "Net multi-pixel cluster rates by class (TRACK blue, PAIR orange, COMPACT green) per epoch/filter, frozen detector. Error bars Poisson. Cells at or below zero are upper bounds."
  - src: findings/assets/{ID}/fig_morph.png
    label: "Clean cluster size distribution by epoch/filter (left) and elongation distribution pooled over epochs/filters (right, 3-6 px), net counts."
  - src: findings/assets/{ID}/fig_orientation.png
    label: "TRACK (left) and PAIR (right) orientation histograms pooled over epochs/filters (detector position angle, 30-degree bins), real vs inverted."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/{ID}/fig_rates.png
  figure_caption: "Net (real minus inverted) 2-6 px cluster rates by morphology class and epoch/filter. TRACK is the elongated straight-track class; PAIR is 2 px; COMPACT is the round 3-6 px control population."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1043 main pointing multi-pixel track census
summary_rows:
{rows_yaml}credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1043 (L2 calibrated detector images; L4 catalogue for the pilot star control); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1043 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet pilot star control only)
  release: First public commissioning release (bucket listing of 2026-12-09)
batch_count: 216
reproduce:
  command: "See attached code bundle and run_all.sh. The census gates each fetch on 1-minute load below 40 and resumes from per-detector-exposure npz chunks; L2 arrays are fetched by ASDF range reads so no calibrated file is retained. All compute was on kurn."
  files:
{repro}---

## What was measured

This is a detector-pixel morphology census, not a sky-source claim, on program 1043 only (Kepler-field main pointing, centre RA 294.32 Dec +46.39, epochs E0 2026-09-20, E1 2026-10-23 and E2 2026-11-15, rolls 277/251/228 deg). It is the complement of the sibling single-pixel census muse_1043cosmic on the identical frozen subsample. That census counts sharp SINGLE pixels (sig>=12, neighbour-max ratio<=0.35, sum3<=1.90, sum5<=2.40); every kept cluster there is 1 px, planted equal-brightness pairs/triples recover 0/40 by construction, and its per-(date,filter) net rates are all positive (E0 F062 0.0691, E0 F158 0.0546, E1 F062 0.0437, E1 F158 0.0344, E2 F062 0.0505, E2 F158 0.0372 per 10^6 pixel-s; pooled reference 0.0483; quoted context only, not pooled here). Here the observable is different: connected multi-pixel clusters (sigB>=8 pixels against the 128 px block median, same maps; headline pool 2-6 px with peak sigB>=12), classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise, the star/galaxy-core control population), under the detector frozen by muse_deepcosmictracks for programs 1049/1062/1084 and mirrored for 1061. The inverted-image control (sign-flipped sigB from the same maps) is subtracted per cell, with an explicit inverted-dominance check (below). Per (epoch,filter,detector) HOT/WARM, static-DNU (>=3/4 repeats) and sign-specific candidate-persistence exclusions (>=3/4 within cell, >=8/24 pooled per detector) plus a saturation (DQ bit 2) veto define the clean pool; searched area is per-sign. Rates are per 10^6 pixel-seconds, errors Poisson from both arms. No muse_1043cosmic, muse_deepcosmictracks or muse_1061tracks number is pooled into any headline here.

Sample (frozen before counting, attached RULES.md): the muse_1043cosmic subsample — 3 epochs x 2 filters (F062/F158, both 66.41188 s effective) x repeats _0001.._0004 x odd detectors wfi01,03,05,07,09,11,13,15,17: 24 exposures, 216 detector-exposures, 54 (epoch,filter,detector) cells. Headline rates are per (epoch,filter) and class (18 cells); neither filters nor epochs are pooled in the headline, and pooled lines appear only as labelled reference in the tables.

## Headline TRACK rates

{track_lines}

## PAIR rates

{pair_lines}

## COMPACT rates (control population)

{compact_lines}

Any cell with net at or below zero is an upper bound on that class, not a detection (frozen contamination rule; no post-hoc cut was applied), and its raw real rate is in the tables. COMPACT is expected to be dominated by star/galaxy cores in this Kepler field and is the morphology control: a TRACK excess that merely tracked the COMPACT excess would not be a track signal. Per-detector, per-(epoch,filter,detector) and reference pooled rates, size/elongation/orientation distributions and DQ fractions are in the attached tables bundle and figures.

## Inverted-dominance check (frozen)

{dom_lines}

{dom_sentence} This is reported for the multi-pixel observable on its own terms; agreement or disagreement with the single-pixel sibling on the same frames is as measured in each census, and no sharp negative-excess cause is identified in either.

## Controls: planted recovery, PSF arm, star pilot, inverted

Planted on the pilot frame (E0 F062 r0104301001001001001_0001 wfi01, excluded from rates; 40 positions per shape/sigma cell, equal per-pixel sigma 12/20/40): straight lines of length 3, 4 and 6 (horizontal, vertical and diagonal) at sigma>=20 recover as TRACK {n_track_plant} of {n_line_plant}, 2 px pairs as PAIR {n_pair_plant} of {n_pair_tot}, and the Moffat PSF arm (FWHM 1.7 px, peak sig 20/40) is not-TRACK {n_psf_not_track} of {agg['psf'][1]} (per-shape cells in tables bundle, planted_summary.txt). Single-pixel plants lie outside the 2-6 px headline pool by construction. The L-triple class is reported as measured. On the unplanted pilot frame, bright L4 catalogue stars (psf_flux>2e4 nJy) were matched to headline-pool clusters within 2 px; the matched class mix is reported in planted_summary.txt and bounds star-core leakage into TRACK in this field; it does not remove census clusters.

## The E0 F062 anomaly (diagnostic after the frozen census; no cut changed)

One headline cell behaves unlike the other five, on every diagnostic that does not use the frozen cuts to define it. E0 F062 TRACK has 3905 clean real clusters (net rate 0.09897 per 10^6 pixel-s), about ten times the other five TRACK cells (391-542 each, rates 0.0096-0.0136), and it is uniform across all nine detectors (per-detector rates in the bundle). Raw (pre-cleaning) TRACK pools are already about three times larger in epoch 0 in both filters (E0 F062 9864, E0 F158 11832, against 3389-4934 in E1/E2; diag_pa_raw.txt in the bundle), and the epoch-0 raw TRACK orientation is concentrated at detector PA 60-120 deg (fraction 0.573 in E0 F062, 0.409 in E0 F158, against 0.39-0.41 in E1/E2); after cleaning the E0 F062 fraction rises to 0.674 while the other clean cells are roughly uniform. The within-epoch persistence exclusion removes the E0 F158 population almost entirely (wfi03 clean survival 72/1220 raw TRACK, 6%) but not the E0 F062 one (465/998, 47%), because far fewer E0 F062 candidate pixels recur in >=3 of 4 repeats (wfi03: 84912 pixels against 188314 in E0 F158; wfi01: 130312 against 236225; diag_chunks.txt). Repeat pointings cannot explain this: _wcs.asdf reference positions of the four repeats differ by <0.1 arcsec within every visit, dither pattern NONE (diag_wcs2.txt), so the F062 candidate footprints themselves vary from repeat to repeat in epoch 0. The E0 F062 clean TRACK jump-any fraction is also higher (1924/3905 = 49%, against 24-40% in the other TRACK cells; dq_summary.csv). One further epoch-0 peculiarity: the wfi01 E0 F062 _0001 WCS fit has 561 matches against 721-742 for the other epoch-0 repeats. The pattern is consistent with early-epoch elongated star cores whose repeat footprints defeat detector-coordinate persistence in F062, and the E0 F062 TRACK (and, to a lesser extent, PAIR/COMPACT) rates must be read with that caveat; they are reported as measured under the frozen cuts, not interpreted as a cosmic-ray rate change, and no cause is claimed. No cut was changed after seeing this: the anomaly is disclosed, not cut away.

## Limitations and what was not checked

- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving multi-pixel slope clusters at sig>=8/peak>=12 in this one frozen configuration only (216 detector-exposures of the full program, 2 of 8 filters, 9 of 18 detectors). No full-program rate is claimed, and per-second rates must not be pooled across configurations.
- Inverted excess: where the inverted control meets or exceeds the real count the cell is an upper bound, and positive nets inherit the contamination caveat stated in the claim. Any sharp negative-excess population in these products is not identified here.
- Star/galaxy cores that move in detector coordinates between epochs (rolls 277/251/228 deg) escape cross-epoch detector-coordinate persistence; they are bounded by within-epoch persistence, the COMPACT class, the inverted control (which does not bound stars), the saturation veto, the planted PSF arm and the pilot star control, not removed cluster-by-cluster in the census.
- Two-pixel PAIR elongation is undefined (a pair is trivially linear); pairs are reported by orientation only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes; a track population living mostly there would be missed.
- The latent-image test for single-date sky sources does not apply (no sky source claimed). Known-object position checks are likewise not applicable to a detector census; novelty was checked against the Skydex index at staging.
- L4 catalogue matching was pilot-only (one detector-exposure); a census-wide catalogue-row association fraction was not measured. The single-pixel sibling measured that test census-wide at single-pixel level; the multi-pixel association is not measured here.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector (copied verbatim from muse_deepcosmictracks, apart from its docstring). 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the planted/star pilot, 03_census.py the gated resumable census, 04_analyze.py the unions and rates, 05_figures.py the three figures and this file's generator is 06_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
"""
out = f"{SID}/{ID}/{ID}.md"
with open(out, "w") as fh:
    fh.write(md)
print("wrote", out, len(md), "claim chars", len(claim), "short", len(short), flush=True)
print("ENTRY_DONE", flush=True)
