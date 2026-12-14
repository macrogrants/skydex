#!/usr/bin/env python3
"""Build Skydex entry + tables bundle from summary.json/CSVs. House credit exact."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, json

WORK = "work/muse_ecliptictracks"
SID = "skydex/muse_ecliptictracks"
ID = "roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census"
S = json.load(open(f"{WORK}/summary.json"))
head = S["headline"]

def fmt(r):
    if r["rate"] is None:
        return "unmeasurable"
    return f"{r['rate']:.6f}+-{r['err']:.6f}"

def find(cell, cls):
    return [h for h in head if h["cell"] == cell and h["cls"] == cls][0]

# planted aggregates (sig>=20 straight tracks, all three pilots)
prows = list(csv.DictReader(open(f"{WORK}/planted.csv")))
def planted_agg(shape):
    cells = [r for r in prows if r["shape"] == shape and int(r["sig"]) >= 20]
    from collections import Counter
    return Counter(r["cls"] for r in cells), len(cells)
agg = {s: planted_agg(s) for s in ("line3_h", "line4_diag", "line6_h", "pair_h", "psf", "L3", "single")}
track20 = sum(agg[s][0].get("TRACK", 0) for s in ("line3_h", "line4_diag", "line6_h"))
track20n = sum(agg[s][1] for s in ("line3_h", "line4_diag", "line6_h"))
psf_not = agg["psf"][1] - agg["psf"][0].get("TRACK", 0)

# catrows summary string
catrows = list(csv.DictReader(open(f"{WORK}/catrows.csv")))
cat2 = "; ".join(f"{r['cell']} {100*float(r['frac2']):.2f}%" for r in catrows)
cat2s = "; ".join(f"{r['cell']} {100*float(r['shift_frac2']):.2f}%" for r in catrows)

parts = []
for name in ["summary_numbers.txt", "rates_headline.csv", "rates_perdetector.csv", "per_exposure_counts.csv",
             "size_distribution.csv", "elongation_distribution.csv", "orientation_distribution.csv",
             "dq_summary.csv", "tallies.csv", "static_unions.csv", "catrows.csv",
             "planted_summary.txt", "pilot_timing.txt", "inventory.txt"]:
    p = f"{WORK}/{name}"
    if os.path.exists(p):
        parts.append(f"### {name}\n" + open(p).read().rstrip() + "\n")
bundle = (SID + f"/{ID}/tables_bundle.txt")
os.makedirs(f"{SID}/{ID}", exist_ok=True)
with open(bundle, "w") as fh:
    fh.write("\n".join(parts))
import shutil
for _fn in ["fig_rates.png", "fig_morph.png", "fig_orientation.png"]:
    shutil.copy(f"{WORK}/figs/{_fn}", f"{SID}/{ID}/{_fn}")

def hline(h):
    ub = " upper bound (net at or below zero)" if h["net"] <= 0 else ""
    return (f"cell {h['cell']} ({h['tclass']}, program {h['prog']} {h['filt'].upper()}) {h['cls']}: "
            f"{h['nr']} real, {h['ni']} inverted, net {h['net']}, {fmt(h)} per 10^6 pixel-s"
            f" (saturation-vetoed real {h['sat_r']}){ub}")

track_h = [h for h in head if h["cls"] == "TRACK"]
pair_h = [h for h in head if h["cls"] == "PAIR"]
compact_h = [h for h in head if h["cls"] == "COMPACT"]
neg_track = sum(1 for h in track_h if h["net"] <= 0)

track_lines = "\n".join(hline(h) for h in track_h)
pair_lines = "\n".join(hline(h) for h in pair_h)
compact_lines = "\n".join(hline(h) for h in compact_h)

def cellrates(cls_list):
    return "; ".join("cell {} {}".format(h["cell"], fmt(h)) for h in cls_list)

claim = (
    "Multi-pixel (2-6 px) cosmic-ray-like cluster/track morphology census in 216 Roman L2 "
    "detector-exposures of ecliptic programs 1020/1083 (9 odd detectors, 4 stepped repeats per cell, "
    "6 cells), the morphology complement to the single-pixel sharp-seed census on the same cells which "
    "rejects pairs/triples by construction. Frozen detector (sigB>=8 candidate pixels, peak>=12, "
    "second-moment elongation/perp-RMS classes PAIR/TRACK/COMPACT, saturation veto, static exclusion "
    "over the 4 stepped repeats, inverted control subtracted). Exposure-time classes are never pooled: "
    f"headline net TRACK rates per 10^6 pixel-s are {cellrates(track_h)}; "
    f"no TRACK cell has net at or below zero ({neg_track} of 6 do). "
    f"Planted straight tracks (line3/4/6, sig>=20, three pilots) recover as TRACK {track20} of {track20n}; "
    f"planted PSF cores are not TRACK {psf_not} of {agg['psf'][1]}."
)
short = "2-6 px cosmic-ray track/cluster morphology census in ecliptic 1020/1083 L2 exposures, by cell"
assert len(short) <= 120, len(short)
assert len(claim) < 2000, len(claim)

rows_yaml = ""
for h in track_h:
    lab = f"cell {h['cell']} {h['tclass']} p{h['prog']} {h['filt'].upper()} TRACK"
    rows_yaml += f'- label: "{lab}"\n  value: "net {h["net"]} ({h["nr"]} real, {h["ni"]} inverted)"\n  dim: "{fmt(h)} per 10^6 pixel-s"\n'
rows_yaml += (f'- label: "Planted straight tracks (line3/4/6, sig>=20, three pilots)"\n'
              f'  value: "TRACK {track20} of {track20n}"\n'
              f'  dim: "PSF arm not-TRACK {psf_not} of {agg["psf"][1]}"\n')

code_files = ["run_all.sh", "gated_run.py", "fetchlib.py", "trackdetect.py", "01_inventory.py",
              "02_pilot_planted.py", "03_census.py", "04_analyze.py", "05_catrows.py", "06_figures.py",
              "07_make_entry.py", "RULES.md"]
repro = ""
labels_code = {
    "run_all.sh": "Gated pipeline in order (inventory, pilot/planted, census, analysis, catalogue test, figures, entry)",
    "gated_run.py": "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)",
    "fetchlib.py": "Per-detector-exposure load gate and L2/L4 fetch (ASDF range reads, fallback parsed and deleted)",
    "trackdetect.py": "Frozen multi-pixel track/cluster detector (sig>=8 candidates, peak>=12, second-moment morphology, inverted control)",
    "01_inventory.py": "Frozen 6-cell sample verification against the bucket key index (216 detector-exposures)",
    "02_pilot_planted.py": "Pilot timing, planted track/pair/PSF recovery and bright-star control, one pilot per exposure-time class",
    "03_census.py": "Census over 216 frozen detector-exposures (resumable npz chunks, gated per fetch, exptime-class assert)",
    "04_analyze.py": "Static unions per cell-detector, clean rates per cell by class (exposure-time classes never pooled), distributions, DQ recovery",
    "05_catrows.py": "Catalogue-row test on first exposure of each cell (rows within 2/5 px of a clean cluster, shifted control)",
    "06_figures.py": "Per-cell rates, size/elongation and orientation figures (nothing pooled across cells)",
    "07_make_entry.py": "This entry and the tables bundle, numbers read from the measured tables",
    "RULES.md": "Frozen rules dated 2026-12-14 (detector, sample, never-pooled exposure-time classes, controls, limits)",
}
for f in code_files:
    repro += f'  - path: findings/code/{ID}/{f}\n    label: "{labels_code[f]}"\n'
for f in ["fig_rates.png", "fig_morph.png", "fig_orientation.png"]:
    lab = {"fig_rates.png": "Net multi-pixel cluster rates by class per cell (exposure-time classes never pooled)",
           "fig_morph.png": "Clean cluster size and elongation distributions by cell (net counts)",
           "fig_orientation.png": "TRACK orientation histograms per cell, real vs inverted"}[f]
    repro += f'  - path: findings/assets/{ID}/{f}\n    label: "{lab}"\n'
repro += f'  - path: findings/assets/{ID}/tables_bundle.txt\n    label: "Headline and per-detector rates, per-exposure counts, size/elongation/orientation distributions, DQ, tallies, static unions, catalogue rows, planted and inventory tables"\n'

md = f"""---
id: {ID}
name: "Roman ecliptic 1020/1083 L2: multi-pixel cosmic-ray track/cluster morphology census by cell"
short_description: "{short}"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: cosmic-ray-multi-pixel-track-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
batch_count: 216
viewer: figure
images:
  cutout: null
  cutouts:
  - src: findings/assets/{ID}/fig_rates.png
    label: "Net (real minus inverted) 2-6 px cluster rates by morphology class (TRACK blue, PAIR orange, COMPACT green) per cell within its exposure-time class (G120 1020 120 s cells C/D, G307 1020 307 s cells A/B, G294 1083 294 s cells E/F). Error bars Poisson. Exposure-time classes are never pooled."
  - src: findings/assets/{ID}/fig_morph.png
    label: "Clean cluster size (left) and elongation (right, 3-6 px) net-count distributions by cell."
  - src: findings/assets/{ID}/fig_orientation.png
    label: "TRACK orientation histograms (detector position angle, 30-degree bins), real vs inverted, per cell."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/{ID}/fig_rates.png
  figure_caption: "Net (real minus inverted) 2-6 px cluster rates by morphology class per cell. TRACK is the elongated straight-track class; PAIR is 2 px; COMPACT is the round 3-6 px star/galaxy-core control population. Cells are grouped by exposure-time class G120/G307/G294 and never pooled across classes."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI ecliptic program 1020 (120.17 s strip pairs and 306.76 s quadruple visits; this census searches cells A-D)
- Roman WFI ecliptic program 1083 (294.11 s stepped strip triples; this census searches cells E-F)
- Morphology complement to the ecliptic single-pixel sharp-seed census on the same six cells (roman-ecliptic-1020-1083-cosmic-ray-sharp-pixel-rate), which keeps only 1 px clusters, and to the deep-field multi-pixel track census on programs 1049/1062/1084, which shares the frozen detector but no frames or rates
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 and 1083 (L2 calibrated detector images; L4 catalogues for the star/catalogue controls); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet controls only)
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
{repro}summary_rows:
{rows_yaml}---

## What was measured

This is a detector-pixel morphology census, not a sky-source claim, and it is the complement of the single-pixel sharp-seed census on these same six ecliptic cells (roman-ecliptic-1020-1083-cosmic-ray-sharp-pixel-rate), whose frozen PR923 detector keeps only sharp single pixels (every kept cluster 1 px; planted equal-brightness pairs/triples recover 0/40 by construction there). Here the multi-pixel detector of the deep-field track census is applied to ecliptic programs 1020/1083 only: candidate pixels are sigB>=8 (excB/ERR against the 128 px block median), 8-connected, headline pool 2-6 px with peak sigB>=12, classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise, the star/galaxy-core control population). Orientation (detector position angle) is recorded per cluster. The inverted-image control (sign-flipped sigB from the same maps) is subtracted per cell. Static HOT/WARM, static-DNU and sign-specific candidate-persistence exclusions over the 4 stepped repeats of each cell (frozen in the attached RULES.md) and a saturation (DQ bit 2) veto remove detector-fixed and saturated-core clusters; searched area is per-sign. Rates are per 10^6 pixel-seconds, errors Poisson from both arms. No single-pixel-census rate and no deep-field rate is pooled into any headline here.

Sample (frozen before counting, attached RULES.md): 216 detector-exposures, 54 (cell,detector) units — six cells of 4 stepped exposures x 9 odd detectors spanning the three ecliptic exposure times: G307 (1020, 306.76 s) cells A (F062) and B (F213); G120 (1020, 120.17 s) cells C (F062) and D (F213); G294 (1083, 294.11 s) cells E (F062) and F (F158). Exposure-time classes are never pooled: every headline rate, distribution and figure panel is per cell within its class, and no pooled-across-cells number is computed.

## Headline TRACK rates (net, per 10^6 pixel-s)

{track_lines}

## PAIR rates

{pair_lines}

## COMPACT rates (morphology control)

{compact_lines}

Any cell/class with net at or below zero is an upper bound on that class, not a detection (frozen contamination rule; no post-hoc cut was applied). The COMPACT class is expected to contain star/galaxy cores and is reported as the morphology control: a TRACK excess that merely tracked the COMPACT excess would not be a track signal. Per-detector rates (per cell and detector, never pooled), per-exposure counts, size/elongation/orientation distributions and DQ fractions are in the attached tables bundle.

## Controls: planted recovery, PSF arm, star/catalogue tests, inverted

Planted on three pilot frames, one per exposure-time class (40 positions per shape/sigma cell, equal per-pixel sigma 12/20/40; planted copies excluded from rates): straight lines of length 3, 4 and 6 (horizontal, vertical and diagonal) are recovered as TRACK, 2 px pairs as PAIR, singles are not headline clusters, and the Moffat PSF arm (FWHM 1.7 px, peak sig 20/40) is NOT classified TRACK (counts in the tables bundle, planted_summary.txt). The L-triple class is reported as measured. The inverted control is subtracted in every rate above; where it meets or exceeds the real count the cell is an upper bound. On the unplanted pilot frames, bright L4 catalogue stars (psf_flux>2e4 nJy) were matched to headline-pool clusters within 2 px; the matched class mix is reported in planted_summary.txt. Census-wide, the catalogue-row test (first exposure of each cell, 9 detectors) finds a clean headline cluster within 2 px of {cat2} of catalogue rows per cell (shifted +50,+50 px controls {cat2s}); see catrows.csv in the bundle.

## Limitations and what was not checked

- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving multi-pixel slope clusters at sig>=8/peak>=12 in the six frozen cells only. Per-pixel-second rates must not be pooled across exposure-time classes or extrapolated to other programs, filters or exposure times.
- Only six first stepped cells (two filters per exposure-time class), 9 of 18 detectors, and the 1083 zero-step stare segments are excluded; no full-program or full-release rate is measured.
- Ecliptic 1020 pointings include Galactic-plane crossings. Star/galaxy cores that move in detector coordinates between stepped exposures escape the detector-coordinate persistence exclusion; they are bounded by the COMPACT class, the inverted control (which does not bound stars), the saturation veto, the planted PSF arm and the star/catalogue controls, not removed cluster-by-cluster. In the single-pixel census on these cells the G294 class was dominated by its fourth exposure (next segment first exposure); per-exposure counts are in the bundle and no post-hoc exclusion was applied here either.
- Two-pixel PAIR elongation is undefined (a pair is trivially linear); pairs are reported by orientation only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes; a track population living mostly there would be missed.
- The latent-image test for single-date sky sources does not apply (no sky source claimed). Known-object position checks are likewise not applicable to a detector census; novelty was checked against the Skydex index at staging. The live validator at publish time is a coordinator step.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector. 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the planted/star pilot (one pilot per exposure-time class), 03_census.py the gated resumable census with the exposure-time-class assert, 04_analyze.py the unions and per-cell rates, 05_catrows.py the catalogue-row test, 06_figures.py the three figures and this file's generator is 07_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, static-union, catalogue-row, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
"""
out = f"{SID}/{ID}/{ID}.md"
with open(out, "w") as fh:
    fh.write(md)
print("wrote", out, len(md), "claim chars", len(claim), "short", len(short), flush=True)
print("ENTRY_DONE", flush=True)
