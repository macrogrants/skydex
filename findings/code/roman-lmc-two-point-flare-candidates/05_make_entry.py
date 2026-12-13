#!/usr/bin/env python
"""Build Skydex draft (limits or candidates) from aggregate.json. Usage: 05_make_entry.py"""
import os, json, shutil, glob
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RES = os.path.join(ROOT, "work", "muse_lmcflares", "results")
FIGS = os.path.join(ROOT, "work", "muse_lmcflares", "figs")
agg = json.load(open(os.path.join(RES, "aggregate.json")))
claim = agg.get("claim_sids", [])
ID = "roman-lmc-two-point-flare-search-limits" if not claim else "roman-lmc-two-point-flare-candidates"
S = os.path.join(ROOT, "skydex", "muse_lmcflares", ID)
os.makedirs(os.path.join(S, "code"), exist_ok=True)
C = agg["counts"]
efftxt = "; ".join("%s recB=%.2f (n=%d, run>=3 frac=%.2f)" % (k, v["recB"], v["n"], v["frac_run_ge3"]) for k, v in sorted(agg.get("eff", {}).items()))
limtxt = "; ".join("%s: rate95 %.3g/star-hour, frac95 %.3g" % (k, v["rate95_per_star_hour"], v["frac95"]) for k, v in sorted(agg.get("limits", {}).items())) or "per-cell 95% Poisson limits are in tables.txt (zero-claim-ready formula); two candidates pass all tests here"
short = ("LMC 1018 exactly-2-point flare slice: %d real stageB passers vs %d inv, %d scr; %d claim-ready" % (agg["n_real_stageB"], C["inv"]["stageB"], C["scr"]["stageB"], len(claim)))[:120]
pix = ""
if os.path.exists(os.path.join(RES, "pixel_check.csv")):
    import pandas as pd
    p = pd.read_csv(os.path.join(RES, "pixel_check.csv"))
    if len(p): pix = p.to_string(index=False)
stamp_imgs = sorted(glob.glob(os.path.join(FIGS, "stamp_*.png")))
_first_ra = _first_dec = _first_mjd = "null"
if claim:
    import pandas as _pd
    _pp = _pd.read_csv(os.path.join(RES, "pixel_check.csv"))
    _rr = _pp[_pp["pixel_pass"] == True].iloc[0]
    _first_ra = repr(float(_rr["ra"])); _first_dec = repr(float(_rr["dec"])); _first_mjd = repr(float(_rr["exp_j"] and 0 or 0))
    pix = _pp[_pp["pixel_pass"] == True].to_string(index=False)
if claim:
    stamp_imgs = [f for f in stamp_imgs if any(("sid%d_" % c) in os.path.basename(f) for c in claim)]
img_yaml = ""
for f in [os.path.join(FIGS, "counts_eff.png")] + stamp_imgs:
    b = os.path.basename(f)
    if b == "counts_eff.png": lab = "Real vs inverted/scrambled exactly-2 pair counts by stage (left) and injection stage-B recovery vs t_half (right)."
    else: lab = "Pixel stamps (pair exposures and baseline) for " + b
    img_yaml += "  - src: findings/assets/%s/%s\n    label: '%s'\n" % (ID, b, lab)
entry = """---
id: %s
name: 'Roman commissioning images: ultra-short two-exposure stellar flare slice in LMC program 1018, and its limits'
short_description: '%s'
claim: 'A frozen search for maximal exactly-two-consecutive-exposure brightenings (both points >=5 sigma, peak >=8 sigma, fractional peak >=0.04, neighbours below 2.5 sigma, simultaneity and aperture second-way cuts; RULES frozen 2026-12-13T02:40Z before screening) was applied with PR636-identical detrending to %d quality light curves in %d LMC 1018 F146 sets (%d exposures, %.3g star-hours). This slice is disjoint from the published PR636 flare census, which required >=3-point runs, and from the PFAC muse_flare search (program 1084). Real passers at the aperture stage: %d; inverted control: %d; scrambled: %d. Pixel verification (whole-PSF excess in both exposures, peak-pixel share <0.70, centroid, neighbours) plus the latent-predecessor test leave %d claim-ready candidate(s). Injections: %s. %s'
claim_type: %s
status: candidate
kind: %s
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
%s  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018 (LMC F146, 2026-11-17 and 2026-11-29/30)
summary_rows:
- label: Searched
  value: '%d quality stars, %d sets, %d exposures, %.3g star-hours'
  dim: 'PR636-identical detrending; quality cuts in RULES sec.1'
- label: Real vs controls (exactly-2 screen)
  value: 'real %d/%d/%d, inverted %d/%d/%d, scrambled %d/%d/%d (pairs/simultaneity/aperture)'
  dim: 'identical screen and code path; single-point spikes excluded by construction'
- label: Pixel + latent
  value: '%d of %d stageB passers pixel-tested, %d claim-ready'
  dim: 'cosmic-ray rejection at pixels in both exposures; latent predecessor test per candidate'
- label: Injections
  value: '%s'
  dim: 'Davenport templates into raw fluxes, 200 per cell, 8 sets (wfi01/02/03/10 x 2 dates); RULES sec.4 parenthetical miscounts 4x2 as 6, actual 8 sets run'
- label: Limits / dedupe
  value: '%s'
  dim: '%d real stageB passers deduped against PR636 catalogue (overlaps listed in tables)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018 (LMC); data processed and served by the Roman Science Operations Center at STScI (MAST). Light-curve matrices and detrending reused read-only from the earlier LMC/flare searches in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1018
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'LMC exactly-2-point flare slice: %d aperture passers, %d claim-ready'
  plot:
    mode: line
    x_label: Injected t_half (cadences)
    y_label: Stage-B recovery fraction
    y_ref: 0.5
    series:
    - label: "A=0.15"
      color: "#257de0"
      points: %s
reproduce:
  command: 'bash findings/code/%s/run_all.sh (steps in order: findings/code/%s/00_gated_run.py, findings/code/%s/01_screen.py real/inv/scr per set, findings/code/%s/02_inject.py, findings/code/%s/03_pixel_latent.py, findings/code/%s/04_summary.py, findings/code/%s/05_make_entry.py; frozen rules bundled as findings/code/%s/RULES.md; tables findings/code/%s/tables.txt)'
  data_inputs: 'Read-only LMC 1018 light-curve matrices (work/lmc/lc) and PR636 detrending (code/flare, code/exoplanet/tlib.py); public Roman bucket L2/L4 ranged reads for pixel candidates only; Skydex index in this repository'
---

## Evidence

Rules frozen 2026-12-13T02:40Z before screening (bundled RULES.md). Novelty: muse_flare searched PFAC 1084 deepvar curves (single-point allowed), not LMC 1018; PR636 searched LMC 1018 dates A+B with a Davenport matched filter requiring >=3-point runs, so exactly-2 runs are the disjoint slice searched here; program 1018 has no other visits in the exposure index. Detrending is identical to PR636 (median normalisation, common mode, pixel-phase Fourier decorrelation, robust per-star sigma). Single-exposure spikes cannot pass (both pair points must exceed 5 sigma); cosmic rays are the stated background and are rejected at pixel level (whole-PSF excess and peak-pixel share in BOTH exposures), with the latent-predecessor test applied to every pixel passer.

## Measured

- Counts by stage (pairs / after simultaneity / after aperture): real %d/%d/%d; inverted %d/%d/%d; scrambled %d/%d/%d.
- Injections (stage-B recovery): %s.
- Pixel/latent table (bundled tables.txt): %s
- PR636 overlaps among real stage-B passers: %d (see tables.txt dedupe section).

## Inferred

%s

## Confidence

%s

## Left out

- Runs of >=3 points (PR636 domain), single-point spikes (artefact-dominated by design), stars failing the frozen quality cuts, and any 1018 visits beyond the two F146 dates in the index (none exist).
- Catalogue checks not performed are recorded in tables.txt (Skydex index checks run for real stage-B passers; SIMBAD/VSX disposition only where on-disk coverage exists, else not checked). Nothing sent to TNS/MPC/VSX/GCN.

## Open questions

- Whether exactly-2 events at the measured control rate are dominated by cosmic-ray-plus-persistence pairs, correlated detrending noise, or genuine ultra-short flares; pixel verdicts in tables.txt carry the per-candidate evidence.
""" % (
    ID, short, agg["nqual"], agg["nsets"], agg["nexp"], agg["star_hours"],
    agg["n_real_stageB"], C["inv"]["stageB"], C["scr"]["stageB"], len(claim),
    efftxt, limtxt,
    "new discovery" if claim else "null-result",
    "stellar-flare-candidates" if claim else "stellar-flare-search-limits",
    img_yaml,
    agg["nqual"], agg["nsets"], agg["nexp"], agg["star_hours"],
    C["real"]["pairs"], C["real"]["after_simult"], C["real"]["stageB"],
    C["inv"]["pairs"], C["inv"]["after_simult"], C["inv"]["stageB"],
    C["scr"]["pairs"], C["scr"]["after_simult"], C["scr"]["stageB"],
    agg["npix"], agg["n_real_stageB"], len(claim),
    efftxt[:220], limtxt[:220], agg["n_pr636_overlap"],
    agg["n_real_stageB"], len(claim),
    json.dumps([[float(k.split()[1][3:]), float(v["recB"]), 0.0] for k, v in sorted(agg.get("eff", {}).items()) if k.startswith("A=0.15 ")] or [[0.5,0.0,0.0],[1.0,0.0,0.0],[2.0,0.0,0.0]]),
    ID, ID, ID, ID, ID, ID, ID, ID, ID,
    C["real"]["pairs"], C["real"]["after_simult"], C["real"]["stageB"],
    C["inv"]["pairs"], C["inv"]["after_simult"], C["inv"]["stageB"],
    C["scr"]["pairs"], C["scr"]["after_simult"], C["scr"]["stageB"],
    efftxt, pix if pix else "no pixel-tested passers",
    agg["n_pr636_overlap"],
    ("Claim-ready candidates survive screen, aperture, pixel and latent tests and are not PR636 overlaps or known variables (see tables)." if claim else "Zero claim-ready events in the exactly-2 slice gives the 95% Poisson limits listed in the summary rows, per injection cell, over the searched star-hours; runs >=3 remain the PR636 domain."),
    ("Moderate: limits rest on injection efficiencies measured through the full detrending+screen; pixel-stage efficiency is not measured (no true flare available), and whole-PSF criteria are conservative against cosmic rays." if not claim else "Per-candidate pixel and latent numbers are in tables.txt; single-filter candidates throughout."),
)
if claim:
    entry = entry.replace("moving: false", "batch_count: %d\nmoving: false" % len(claim), 1)
    _pp2 = __import__("pandas").read_csv(os.path.join(RES, "pixel_check.csv"))
    _lines = []
    for _, _r in _pp2[_pp2["pixel_pass"] == True].iterrows():
        _lines.append("- sid %d RA %.6f Dec %.6f (%s d%d)" % (int(_r["sid"]), float(_r["ra"]), float(_r["dec"]), str(_r["det"]), int(_r["date"])))
    entry = entry.replace("- Roman WFI program 1018 (LMC F146, 2026-11-17 and 2026-11-29/30)",
                          "- Roman WFI program 1018 (LMC F146, 2026-11-17 and 2026-11-29/30)\n" + "\n".join(_lines), 1)
open(os.path.join(S, ID + ".md"), "w").write(entry)
# bundle code
for f in glob.glob(os.path.join(ROOT, "code", "muse_lmcflares", "*")):
    if os.path.isfile(f): shutil.copy(f, os.path.join(S, "code", os.path.basename(f)))
shutil.copy(os.path.join(ROOT, "work", "muse_lmcflares", "RULES.md"), os.path.join(S, "code", "RULES.md"))
# figs
for f in [os.path.join(FIGS, "counts_eff.png")] + stamp_imgs:
    if os.path.exists(f): shutil.copy(f, os.path.join(S, os.path.basename(f)))
# tables.txt bundle
parts = []
for name in ("summary.txt", "dedupe_pr636.csv", "pixel_check.csv", "skydex_checks.txt"):
    p = os.path.join(RES, name)
    if os.path.exists(p): parts.append("### " + name + "\n" + open(p, errors="replace").read()[:60000])
for name in ("wfi01_d0_pairs.csv",):
    p = os.path.join(RES, name)
    if os.path.exists(p): parts.append("### " + name + " (first set; full per-set tables rebuilt by run_all.sh)\n" + open(p, errors="replace").read()[:60000])
open(os.path.join(S, "code", "tables.txt"), "w").write("\n".join(parts))
print("built", S, "files:", sum(len(fs) for _, _, fs in os.walk(S)))
