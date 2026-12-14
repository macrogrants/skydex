#!/usr/bin/env python3
"""Build Skydex entry + tables bundle from summary.json/CSVs. House credit exact."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, json
from collections import Counter

WORK = "work/muse_1007tracks"
SID = "skydex/muse_1007tracks"
ID = "roman-1007-cosmic-ray-multi-pixel-track-census"
S = json.load(open(f"{WORK}/summary.json"))
head = S["headline"]

def fmt(r):
    if r["rate"] is None:
        return "unmeasurable"
    return f"{r['rate']:.6f}+-{r['err']:.6f}"

def hline(h):
    ub = " upper bound (net at or below zero)" if h["net"] <= 0 else ""
    return (f"cell {h['cell']} (pointing {h['pointing']}, program {h['prog']} {h['filt'].upper()}) {h['cls']}: "
            f"{h['nr']} real, {h['ni']} inverted, net {h['net']}, {fmt(h)} per 10^6 pixel-s"
            f" (saturation-vetoed real {h['sat_r']} / inverted {h['sat_i']}){ub}")

track_h = [h for h in head if h["cls"] == "TRACK"]
pair_h = [h for h in head if h["cls"] == "PAIR"]
compact_h = [h for h in head if h["cls"] == "COMPACT"]
track_lines = "\n".join(hline(h) for h in track_h)
pair_lines = "\n".join(hline(h) for h in pair_h)
compact_lines = "\n".join(hline(h) for h in compact_h)
neg_track = sum(1 for h in track_h if h["net"] <= 0)

prows = list(csv.DictReader(open(f"{WORK}/planted.csv")))
def pagg(arm, shapes, sigmin=20):
    cells = [r for r in prows if r["arm"] == arm and r["shape"] in shapes and int(r["sig"]) >= sigmin]
    return Counter(r["cls"] for r in cells), len(cells)
plant_lines = []
for arm in ("add", "bgadj"):
    for shapes, lab in [(("line3_h", "line3_diag", "line4_h", "line4_diag", "line6_h", "line6_vert"), "straight lines sig>=20"),
                        (("pair_h", "pair_diag"), "pairs sig>=20"),
                        (("psf",), "PSF sig>=20"),
                        (("L3",), "L3 sig>=20"),
                        (("single",), "single sig>=20")]:
        c, n = pagg(arm, shapes)
        plant_lines.append(f"{arm} {lab}: {dict(c)} of {n}")
planted_block = "\n".join(plant_lines)
add_track, add_track_n = pagg("add", ("line3_h", "line3_diag", "line4_h", "line4_diag", "line6_h", "line6_vert"))
add_psf, add_psf_n = pagg("add", ("psf",))

def cellrates(hs):
    return "; ".join("cell {} {}".format(h["cell"], fmt(h)) for h in hs)

claim = (
    "Multi-pixel (2-6 px) cosmic-ray-like cluster/track morphology census in 144 Roman program 1007 "
    "L2 detector-exposures (frozen subsample: sorted pointings 0 and 16, filters F062 and F146, odd "
    "detectors, 4 repeats each; 4 cells), the morphology complement to the single-pixel sharp-seed "
    "census on this subsample which rejects pairs/triples by construction. Frozen detector (sigB>=8 "
    "candidate pixels, peak>=12, second-moment elongation classes PAIR/TRACK/COMPACT, saturation veto, "
    "static exclusion over the 4 repeats, inverted control subtracted). Headline net TRACK apparent "
    f"rates per 10^6 pixel-s (upper bounds on any cosmic-ray track rate) are {cellrates(track_h)}; "
    f"{neg_track} of 4 TRACK cells have net at or below zero. Planted straight tracks (sig>=20, SCI-add "
    f"arm, two pilots) recover as TRACK {add_track.get('TRACK', 0)} of {add_track_n}; planted PSF cores "
    f"are not TRACK {add_psf_n - add_psf.get('TRACK', 0)} of {add_psf_n}."
)
short = "2-6 px cosmic-ray track morphology census in 144 program 1007 L2 detector-exposures"
assert len(short) <= 120, len(short)
assert len(claim) < 2000, len(claim)

rows_yaml = ""
for h in track_h:
    lab = f"cell {h['cell']} pointing {h['pointing']} {h['filt'].upper()} TRACK apparent net upper bound"
    rows_yaml += f'- label: "{lab}"\n  value: "net {h["net"]} ({h["nr"]} real, {h["ni"]} inverted)"\n  dim: "{fmt(h)} per 10^6 pixel-s"\n'
c0 = compact_h[0]
rows_yaml += (f'- label: "Cell {c0["cell"]} COMPACT control (3-6 px round)"\n'
              f'  value: "net {c0["net"]} ({c0["nr"]} real, {c0["ni"]} inverted)"\n'
              f'  dim: "{fmt(c0)} per 10^6 pixel-s"\n')
rows_yaml += (f'- label: "Planted straight tracks (sig>=20, SCI-add arm, two pilots)"\n'
              f'  value: "TRACK {add_track.get("TRACK", 0)} of {add_track_n}"\n'
              f'  dim: "PSF arm not-TRACK {add_psf_n - add_psf.get("TRACK", 0)} of {add_psf_n}"\n')

parts = []
for name in ["summary_numbers.txt", "rates_headline.csv", "rates_perdetector.csv", "per_exposure_counts.csv",
             "per_detexp.csv", "size_distribution.csv", "elongation_distribution.csv",
             "orientation_distribution.csv", "dq_summary.csv", "tallies.csv", "static_unions.csv",
             "planted_summary.txt", "pilot_timing.txt", "inventory.txt"]:
    p = f"{WORK}/{name}"
    if os.path.exists(p):
        parts.append(f"### {name}\n" + open(p).read().rstrip() + "\n")
bundle = (SID + f"/{ID}/tables_bundle.txt")
os.makedirs(f"{SID}/{ID}", exist_ok=True)
with open(bundle, "w") as fh:
    fh.write("\n".join(parts))

code_files = ["run_all.sh", "gated_run.py", "fetchlib.py", "trackdetect.py", "01_inventory.py",
              "02_pilot_planted.py", "03_census.py", "04_analyze.py", "05_figures.py", "06_make_entry.py", "RULES.md"]
labels_code = {
    "run_all.sh": "Gated pipeline in order (inventory, pilot/planted, census, analysis, figures, entry)",
    "gated_run.py": "Load-gated launcher (wait while 1-minute load >= 40, never start at >= 48, one worker)",
    "fetchlib.py": "Per-detector-exposure load gate and L2/L4 fetch (ASDF range reads, fallback parsed and deleted)",
    "trackdetect.py": "Frozen multi-pixel track/cluster detector (sig>=8 candidates, peak>=12, second-moment morphology, inverted control)",
    "01_inventory.py": "Frozen 4-cell sample verification against the bucket key index (144 detector-exposures)",
    "02_pilot_planted.py": "Pilot timing, two-arm planted track/pair/PSF recovery and bright-star control, one pilot per filter",
    "03_census.py": "Census over 144 frozen detector-exposures (resumable npz chunks, gated per fetch, exposure-time assert)",
    "04_analyze.py": "Static unions per cell-detector, clean rates per cell by class (cells and filters never pooled), distributions, DQ recovery",
    "05_figures.py": "Per-cell rates, size/elongation and orientation figures (nothing pooled across cells)",
    "06_make_entry.py": "This entry and the tables bundle, numbers read from the measured tables",
    "RULES.md": "Frozen rules dated 2026-12-14 (detector, frozen subsample, never-pooled cells, controls, limits)",
}
repro = ""
for f in code_files:
    repro += f'  - path: findings/code/{ID}/{f}\n    label: "{labels_code[f]}"\n'
for f, lab in [("fig_rates.png", "Apparent net multi-pixel cluster rates by class per cell (TRACK/PAIR upper bounds on cosmic-ray rates in this crowded field; COMPACT control)"),
               ("fig_morph.png", "Clean cluster size and elongation net-count distributions by cell"),
               ("fig_orientation.png", "TRACK orientation histograms (detector position angle, 30-degree bins), real vs inverted, per cell")]:
    repro += f'  - path: findings/assets/{ID}/{f}\n    label: "{lab}"\n'
repro += f'  - path: findings/assets/{ID}/tables_bundle.txt\n    label: "Headline and per-detector rates, per-exposure counts, per-detector-exposure areas, size/elongation/orientation distributions, DQ, tallies, static unions, planted and inventory tables"\n'

md = f"""---
id: {ID}
name: "Roman program 1007 L2: multi-pixel cosmic-ray track/cluster morphology census by cell"
short_description: "{short}"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: cosmic-ray-multi-pixel-track-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
batch_count: 144
viewer: figure
images:
  cutout: null
  cutouts:
  - src: findings/assets/{ID}/fig_rates.png
    label: "Apparent net (real minus inverted) 2-6 px cluster rates by morphology class (TRACK blue, PAIR orange, COMPACT green) per cell (A p00 F062 66 s, B p00 F146 60 s, C p16 F062 66 s, D p16 F146 60 s). Error bars Poisson. In this crowded Galactic-strip field TRACK/PAIR apparent rates are upper bounds on cosmic-ray rates under the frozen rule; COMPACT is the star-core control. Cells/filters never pooled."
  - src: findings/assets/{ID}/fig_morph.png
    label: "Clean cluster size (left) and elongation (right, 3-6 px) net-count distributions by cell."
  - src: findings/assets/{ID}/fig_orientation.png
    label: "TRACK orientation histograms (detector position angle, 30-degree bins), real vs inverted, per cell."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/{ID}/fig_rates.png
  figure_caption: "Apparent net (real minus inverted) 2-6 px cluster rates by morphology class per cell. TRACK is the elongated straight-track class; PAIR is 2 px; COMPACT is the round 3-6 px star/galaxy-core control population. TRACK/PAIR apparent rates are upper bounds on cosmic-ray rates in this crowded field."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1007 frozen subsample cells A-D (sorted pointings 0 and 16, F062 66.41188 s and F146 60.08694 s, odd detectors, repeats 1-4; morphology complement to the 1007 single-pixel sharp-pixel census on the same subsample)
- Multi-pixel track/cluster morphology census sharing the frozen deep-fields detector (programs 1049/1062/1084) and the bulge/ecliptic track siblings, with no frames or rates pooled from them
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007 (L2 calibrated detector images; L4 catalogues for the pilot star control only); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet pilot star control only)
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
{repro}summary_rows:
{rows_yaml}---

## What was measured

This is a detector-pixel morphology census, not a sky-source claim, and it is the morphology complement of the single-pixel sharp-seed census on this same frozen program-1007 subsample (roman-1007-cosmic-ray-sharp-pixel-rate), whose PR923 detector keeps only sharp single pixels (every kept cluster 1 px; planted equal-brightness pairs/triples recover 0/40 by construction there). Here the multi-pixel detector of the deep-field track census is applied to program 1007 only: candidate pixels are sigB>=8 (excB/ERR against the 128 px block median), 8-connected, headline pool 2-6 px with peak sigB>=12, classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise, the star/galaxy-core control population). Orientation (detector position angle) is recorded per cluster. The inverted-image control (sign-flipped sigB from the same maps) is subtracted per cell. Static HOT/WARM, static-DNU (>=3 of 4 repeats) and sign-specific candidate-persistence (>=3 of 4 repeats) exclusions per (cell,detector), plus a saturation (DQ bit 2) veto, remove detector-fixed and saturated-core clusters; searched area is per-sign. Rates are per 10^6 pixel-seconds, errors Poisson from both arms. No single-pixel-census rate and no other-field rate is pooled into any headline here.

Sample (frozen before counting, attached RULES.md): the muse_1007cosmic frozen subsample verbatim — sorted pointings 0 (RA 294.061, Dec 46.415) and 16 (RA 294.777, Dec 46.404) of 17, filters F062 (66.41188 s) and F146 (60.08694 s), odd detectors wfi01,03,05,07,09,11,13,15,17, repeats _0001.._0004: cells A (p00 F062), B (p00 F146), C (p16 F062), D (p16 F146), 144 detector-exposures, 36 (pointing,filter,detector) units. Cells/filters/exposure times are never pooled: every headline rate, distribution and figure panel is per cell.

## Crowded-field contamination, stated plainly

Program 1007 is a Galactic strip field. In the single-pixel census on this subsample, catalogue rows had a kept sharp cluster within 2 px at 0.49-1.25% against 0.003-0.009% for shifted controls (measured there, quoted here), so star-core association is real but small for sharp singles; for 2-6 px morphology, star cores are exactly the COMPACT/TRACK-sized objects. Contamination is positive-only: the inverted control cannot subtract star light, and detector-coordinate persistence over 4 subpixel repeats only catches cores repeating at the same detector pixel. Accordingly, under a rule frozen before counting, every TRACK and PAIR apparent net rate below is quoted as an upper bound on the cosmic-ray track/pair rate, and COMPACT (round 3-6 px, the expected star-core class) is reported beside TRACK in every headline table as the contamination control. No cluster-by-cluster star veto was applied and no post-hoc cut was taken.

## Headline TRACK rates (apparent; upper bounds on cosmic-ray track rate)

{track_lines}

## PAIR rates (apparent; upper bounds on cosmic-ray pair rate)

{pair_lines}

## COMPACT control rates (star-core contamination gauge)

{compact_lines}

Any cell/class with net at or below zero is an upper bound a fortiori, not a detection. Per-detector rates (per cell and detector, never pooled), per-exposure clean counts, per-detector-exposure searched areas, raw rates, size/elongation/orientation distributions, DQ fractions, SINGLE/EXTENDED/low-peak tallies and saturation-vetoed counts are in the attached tables bundle and figures.

## Controls: planted recovery, PSF arm, star pilot, inverted

Planted on two pilot frames, one per filter (P1 cell A wfi01 F062, P2 cell D wfi01 F146; census members whose unplanted counts enter once via the census, planted copies excluded from rates), in two frozen arms — SCI-add (sig x ERR added at quiet positions; found count is the denominator) and bg-adjusted (pixels set to block median + sig x ERR at plain positions, detector logic only, labelled). Shapes: single, pairs, straight lines length 3/4/6 (horizontal/vertical/diagonal), L-triple, and a Moffat PSF arm (FWHM 1.7 px), at per-pixel sig 12/20/40 (PSF 20/40). Aggregates at sig>=20, pooled over the two pilots:

{planted_block}

Per-cell detail is in planted_summary.txt in the bundle. Expected: lines recover as TRACK, pairs as PAIR, PSF cores are NOT TRACK; the L-triple class is reported as measured. On the unplanted pilot frames, bright L4 catalogue stars (psf_flux>2e4 nJy) matched to headline-pool clusters within 2 px give the matched class mix and TRACK fraction among 3-6 px matches (planted_summary.txt); this bounds star-core leakage into TRACK and is why TRACK rates carry the upper-bound framing above. The inverted control is subtracted in every rate. A census-wide catalogue-row association fraction was not measured (pilot control only; stated as not checked).

## Limitations and what was not checked

- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving 2-6 px slope clusters at sig>=8/peak>=12 in program 1007 frozen subsample cells only. Rates must not be pooled across filters/exposure times or extrapolated to other pointings, filters or detectors.
- Subsample only: 2 of 17 pointings, 2 of 8 filters (F062/F146), 9 of 18 detectors. No full-program or full-release 1007 rate is measured, and the two exposure times (66.41 s, 60.09 s) are never pooled.
- Crowding: apparent TRACK/PAIR rates are upper bounds on cosmic-ray rates (frozen rule). Sky-fixed cores seen at different detector pixels between subpixel repeats or pointings escape the detector-coordinate exclusions and are bounded only by COMPACT, the inverted control, the saturation veto, the PSF arm and the pilot star control.
- Two-pixel PAIR elongation is undefined; pairs are reported by orientation only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes.
- Latent-image test: not applicable (no sky source claimed; events are detector clusters, static exclusion applied at pixel level). Known-object position checks likewise not applicable to a detector census; novelty was checked against the Skydex index at staging. The live validator at publish time is a coordinator step.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector (identical to the deep-fields sibling). 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the two-arm planted/star pilot (one pilot per filter), 03_census.py the gated resumable census with the exposure-time assert, 04_analyze.py the unions and per-cell rates, 05_figures.py the three figures and this file's generator is 06_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, static-union, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
"""
out = f"{SID}/{ID}/{ID}.md"
with open(out, "w") as fh:
    fh.write(md)
print("wrote", out, len(md), "claim chars", len(claim), "short", len(short), flush=True)
print("ENTRY_DONE", flush=True)
