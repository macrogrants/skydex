#!/usr/bin/env python3
"""Build Skydex entry + tables bundle from summary.json/CSVs. House credit exact."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, json
from collections import Counter

WORK = "work/muse_bulgetracks"
SID = "skydex/muse_bulgetracks"
ID = "roman-bulge-1054-cosmic-ray-multi-pixel-track-census"
S = json.load(open(f"{WORK}/summary.json"))
head = S["headline"]

def fmt(r):
    if r["rate"] is None:
        return "unmeasurable"
    return f"{r['rate']:.5f}+-{r['err']:.5f}"

def hline(h):
    ub = " (upper bound; net rate at or below zero)" if (h["rate"] is not None and h["rate"] <= 0) else ""
    return (f"{h['filt'].upper()} {h['cls']}: {h['nr']} real, {h['ni']} inverted, net {h['net']}, "
            f"{fmt(h)} per 10^6 pixel-s, raw real {h['raw_r']:.5f}, "
            f"sat-vetoed real {h['sat_r']} / inverted {h['sat_i']}{ub}")

track = [h for h in head if h["cls"] == "TRACK"]
pair = [h for h in head if h["cls"] == "PAIR"]
compact = [h for h in head if h["cls"] == "COMPACT"]
f146t = next(h for h in track if h["filt"] == "f146")
f146c = next(h for h in compact if h["filt"] == "f146")

prows = list(csv.DictReader(open(f"{WORK}/planted.csv")))
def agg(arm, shape, sigmin=20):
    cells = [r for r in prows if r["arm"] == arm and r["shape"] == shape and int(r["sig"]) >= sigmin]
    return Counter(r["cls"] for r in cells), len(cells)
plant_txt_lines = []
for arm in ("add", "bgadj"):
    for shape in ("line3_h", "line4_diag", "line6_h", "pair_h", "psf", "L3"):
        c, n = agg(arm, shape)
        plant_txt_lines.append(f"{arm} {shape} sig>=20: {dict(c)} of {n}")
planted_block = "\n".join(plant_txt_lines)
# detected-vs-classified aggregates for straight lines, bg-adjusted arm, sig>=20
lcells = [r for r in prows if r["arm"] == "bgadj" and r["shape"].startswith("line") and int(r["sig"]) >= 20]
l_track = sum(1 for r in lcells if r["cls"] == "TRACK")
l_det = sum(1 for r in lcells if r["cls"] != "MISS")
acells = [r for r in prows if r["arm"] == "add" and int(r["sig"]) >= 20]
a_det = sum(1 for r in acells if r["cls"] != "MISS")
planted_interp = (
    f"In the bg-adjusted arm at sig>=20, straight-line plants (both pilots, line3/4/6 all orientations) "
    f"form a headline cluster in {l_det} of {len(lcells)} cases and {l_track} of those {l_det} detected "
    f"cases classify as TRACK: the second-moment classifier works on isolated clusters, but in the crowded "
    f"bulge most plants merge into extended (>6 px, not headline) neighbour structure and are missed. "
    f"In the SCI-add arm at sig>=20 only {a_det} of {len(acells)} planted cells (1-2 quiet positions per cell) "
    f"form a headline cluster at all. Planted recovery therefore bounds sensitivity from above in this field; "
    f"it does not support a completeness-corrected cosmic-ray track rate, and none is quoted."
)

parts = []
for name in ["summary_numbers.txt", "rates_headline.csv", "rates_f146_subfield.csv",
             "rates_f146_detector.csv", "rates_perexp.csv", "size_distribution.csv",
             "elong_distribution.csv", "orientation_distribution.csv",
             "dq_summary.csv", "tallies.csv", "planted_summary.txt", "inventory.txt"]:
    p = f"{WORK}/{name}"
    if os.path.exists(p):
        parts.append(f"### {name}\n" + open(p).read().rstrip() + "\n")
bundle = (SID + f"/{ID}/tables_bundle.txt")
os.makedirs(f"{SID}/{ID}", exist_ok=True)
with open(bundle, "w") as fh:
    fh.write("\n".join(parts))

track_lines = "\n".join(hline(h) for h in track)
pair_lines = "\n".join(hline(h) for h in pair)
compact_lines = "\n".join(hline(h) for h in compact)

claim = (
    "Multi-pixel (2-6 px) cosmic-ray-like track/cluster morphology census in 279 Roman program 1054 "
    "(bulge) L2 detector-exposures, the bulge complement to the PR923/muse_bulgecosmic single-pixel "
    "sharp-seed census (which rejects pairs/triples by construction) and the 1054 instance of the "
    "deep-fields multi-pixel track detector. Frozen detector (sigB>=8 candidate pixels, peak>=12, "
    "second-moment elongation>=1.8/perp<=0.65 px TRACK class): F146 TRACK apparent net rate "
    f"{fmt(f146t)} per 10^6 pixel-s ({f146t['nr']} real, {f146t['ni']} inverted) against a COMPACT "
    f"control rate of {fmt(f146c)}. The bulge field is crowded and the inverted control cannot remove "
    "positive star-core light, so every TRACK/PAIR rate is quoted as an apparent rate and as an upper "
    "bound on the cosmic-ray track rate; planted tracks that form headline clusters classify as TRACK, "
    "but in-situ planted detection is low in the crowded field (see planted aggregates)."
)
short = "2-6 px cosmic-ray track morphology census in 279 bulge 1054 L2 detector-exposures"
assert len(short) <= 120, len(short)
assert len(claim) < 2000, len(claim)

rows_yaml = ""
for h in track:
    lab = f"{h['filt'].upper()} TRACK apparent net"
    rows_yaml += f'- label: "{lab}"\n  value: "net {h["net"]} ({h["nr"]} real, {h["ni"]} inverted)"\n  dim: "{fmt(h)} per 10^6 pixel-s (upper bound on CR track rate)"\n'
rows_yaml += (f'- label: "F146 COMPACT control (3-6 px round)"\n'
              f'  value: "net {f146c["net"]} ({f146c["nr"]} real, {f146c["ni"]} inverted)"\n'
              f'  dim: "{fmt(f146c)} per 10^6 pixel-s"\n')

code_files = ["run_all.sh", "gated_run.py", "fetchlib.py", "trackdetect.py", "01_inventory.py",
              "02_pilot_planted.py", "03_census.py", "04_analyze.py", "05_figures.py", "06_make_entry.py", "RULES.md"]
repro = ""
for f in code_files:
    repro += f'  - path: findings/code/{ID}/{f}\n    label: "attached file {f}"\n'
for f in ["fig_rates.png", "fig_morph.png", "fig_orientation.png", "tables_bundle.txt"]:
    repro += f'  - path: findings/assets/{ID}/{f}\n    label: "attached file {f}"\n'

md = f"""---
id: {ID}
name: "Roman bulge 1054 L2: multi-pixel cosmic-ray track/cluster morphology census"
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
    label: "Apparent net (real minus inverted) 2-6 px cluster rates per filter: TRACK and PAIR (top, upper bounds on cosmic-ray rates in this crowded field) and COMPACT control (bottom). Error bars Poisson. F146 is samples A+B (216 det-exp); other filters are sample C odd detectors (9 each). No pooling across filters."
  - src: findings/assets/{ID}/fig_morph.png
    label: "F146 A+B clean size distribution (left, net counts by npix) and elongation distribution for 3-6 px clusters (right, net counts by second-moment elongation bin)."
  - src: findings/assets/{ID}/fig_orientation.png
    label: "F146 A+B clean orientation histograms (detector position angle, 30-degree bins), real vs inverted, for TRACK (left) and PAIR (right)."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/{ID}/fig_rates.png
  figure_caption: "Apparent net 2-6 px rates by morphology class and filter. In this crowded bulge field TRACK/PAIR apparent rates are upper bounds on any cosmic-ray track rate; COMPACT (round 3-6 px) is the star-core contamination control."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054 bulge multi-pixel track morphology census
summary_rows:
{rows_yaml}credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (L2 calibrated detector images; L4 catalogues for the pilot star control only); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet pilot star control only)
  release: First public commissioning release (bucket listing of 2026-12-09)
batch_count: 279
reproduce:
  command: "See attached code bundle and run_all.sh. The census gates each fetch on 1-minute load below 40 (never started at 48 or above) with 1 worker and resumes from per-detector-exposure npz chunks; L2 arrays are fetched by ASDF range reads so no calibrated file is retained."
  files:
{repro}---

## What was measured

This is a detector-pixel morphology census, not a sky-source claim. It is the bulge (program 1054) instance of the multi-pixel track detector built for the deep fields, and the morphology complement of two single-pixel censuses: PR923 (`roman-commissioning-cosmic-ray-sharp-pixel-rate`, programs 1049/1084) and the bulge single-pixel census on these same 279 detector-exposures (`roman-bulge-1054-cosmic-ray-sharp-pixel-rate`). Those count sharp SINGLE pixels (sig>=12, neighbour-max ratio<=0.35, sum3<=1.90, sum5<=2.40); every kept cluster there is 1 px and planted equal-brightness pairs/triples recover 0/40 by construction. Here candidate pixels are instead connected multi-pixel clusters: sigB>=8 (excB/ERR against the 128 px block median, same maps), 8-connected, headline pool 2-6 px with peak sigB>=12, classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise). Orientation is recorded per cluster. The inverted-image control (sign-flipped sigB) is subtracted per cell. Static HOT/WARM, static-DNU (>=3 exposures), pooled candidate-persistence (>=3 exposures) and, for the aligned F146 A-B pairs, pair-persistence exclusions, plus a saturation (DQ bit 2) veto, remove detector-fixed and saturated-core clusters; searched area is per-sign. Rates are per 10^6 pixel-seconds with Poisson errors from both arms. No single-pixel rate is pooled into any headline here.

Sample (frozen before counting, attached RULES.md): the 279-detector-exposure bulge sample of the single-pixel bulge census — F146 sample A (2026-09-29, one exposure per subfield sf0-5, all 18 detectors, 108) plus aligned mates B (108), and sample C (one exposure per filter F062/F087/F106/F129/F158/F184/F213 closest to the sf2 target, odd detectors, 63; C has no aligned mate). The trailed first-exposure dates 2026-09-15/16 are excluded. Rates are never pooled across filters or exposure times (F146/F087/F213 are 66.41 s; the other C filters 60.09 s).

## Crowded-field contamination, stated plainly

The bulge field is crowded: per detector-exposure the candidate-pixel count at sigB>=8 is a few percent of all pixels, dominated by star light and fluctuations on the dense faint-source background (the single-pixel bulge census found the same, and quoted its rates as upper bounds). For this morphology census the contamination is positive-only: star cores are real bright 3-6 px clusters, the inverted control cannot subtract them, and detector-coordinate persistence exclusions only catch cores that repeat at the same detector pixel. Accordingly, under a rule frozen before counting, every TRACK and PAIR apparent net rate below is quoted as an upper bound on the cosmic-ray track/pair rate, and COMPACT (round 3-6 px, the expected star-core class) is reported beside TRACK in every table as the contamination control. A TRACK excess that merely tracked the COMPACT excess would be contamination, not a track signal; no cluster-by-cluster star veto was applied, and no post-hoc cut was taken.

## Headline TRACK rates (apparent; upper bounds on cosmic-ray track rate)

{track_lines}

## PAIR rates (apparent; upper bounds on cosmic-ray pair rate)

{pair_lines}

## COMPACT control rates (star-core contamination gauge)

{compact_lines}

Per-subfield (F146), per-detector (F146), per-exposure tables, raw rates, size/elongation/orientation distributions, DQ fractions, SINGLE/EXTENDED/low-peak tallies and saturation-vetoed counts are in the attached tables bundle and figures.

## Controls: planted recovery, PSF arm, star pilot, inverted

Planted on the two pilot frames P1/P2 (wfi09 F146, excluded from rates), 40 quiet positions sought per shape/sigma cell (found number is the denominator if fewer exist in the bulge; see tables bundle): straight lines length 3/4/6 (horizontal/vertical/diagonal), pairs, L-triple and a Moffat PSF arm (FWHM 1.7 px), at per-pixel sig 12/20/40, in two frozen arms — SCI-add (sig x ERR added) and bg-adjusted (pixels set to block median + sig x ERR, detector logic only, labelled). Aggregates at sig>=20:

{planted_block}

{planted_interp}

Per-cell detail is in planted_summary.txt in the bundle. On the unplanted pilot frames, bright L4 catalogue stars (psf_flux>2e4 nJy) matched to headline-pool clusters within 2 px give the matched class mix and TRACK fraction among 3-6 px matches (planted_summary.txt); this bounds star-core leakage into TRACK in the bulge and is why TRACK rates carry the upper-bound framing above. The inverted control is subtracted in every rate; cells with net at or below zero are upper bounds a fortiori.

## Limitations and what was not checked

- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving 2-6 px slope clusters at sig>=8/peak>=12 in program 1054 only. No other program is covered and per-second rates must not be pooled across filters/exposure times.
- Crowding dominates: apparent TRACK/PAIR rates are upper bounds on cosmic-ray rates (frozen rule). C-filter exposures have no aligned mate, so pair-persistence does not apply there; sky-fixed cores at differing detector pixels escape all detector-coordinate exclusions and are bounded only by COMPACT, the inverted control, the saturation veto, the PSF arm and the pilot star control.
- Two-pixel PAIR elongation is undefined; pairs are reported by orientation only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes.
- Latent-image test: not applicable (no sky source claimed). Known-object position checks likewise not applicable to a detector census; novelty was checked against the Skydex index at staging.
- L4 catalogue matching was pilot-only (two detector-exposures); a census-wide catalogue-row association fraction was not measured.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector (identical to the deep-fields sibling). 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the two-arm planted/star pilot, 03_census.py the gated resumable census, 04_analyze.py the unions and rates, 05_figures.py the three figures and this file generator is 06_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
"""
out = f"{SID}/{ID}/{ID}.md"
with open(out, "w") as fh:
    fh.write(md)
print("wrote", out, len(md), "claim chars", len(claim), "short", len(short), flush=True)
print("ENTRY_DONE", flush=True)
