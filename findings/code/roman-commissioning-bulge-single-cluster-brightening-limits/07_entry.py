"""Generate the scoped-limits Skydex draft (RULES sec.8)."""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, glob, shutil
import numpy as np
import pandas as pd
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); W = os.path.join(ROOT, "work/muse_bulgesn")
R = os.path.join(W, "results"); FIG = os.path.join(W, "figs")
ID = "roman-commissioning-bulge-single-cluster-brightening-limits"
S = os.path.join(ROOT, "skydex/muse_bulgesn", ID)
os.makedirs(os.path.join(S, "assets"), exist_ok=True)
os.makedirs(os.path.join(S, "code"), exist_ok=True)

sc = json.load(open(os.path.join(R, "stage_counts.json")))
tot = sc["totals"]
def gi(m, k): return int(tot.get(m, {}).get(k, 0))

def read_csv_safe(p):
    try:
        if os.path.exists(p) and os.path.getsize(p) > 2:
            return pd.read_csv(p)
    except Exception:
        pass
    return pd.DataFrame()
pas = pd.read_csv(os.path.join(R, "passers_dedup.csv")) if os.path.exists(os.path.join(R, "passers_dedup.csv")) else pd.DataFrame()
pix = pd.read_csv(os.path.join(R, "pixel_vet.csv")) if os.path.exists(os.path.join(R, "pixel_vet.csv")) else pd.DataFrame()
chk = pd.read_csv(os.path.join(R, "catalogue_checks.csv")) if os.path.exists(os.path.join(R, "catalogue_checks.csv")) else pd.DataFrame()
inj = pd.read_csv(os.path.join(R, "injection_recovery.csv")) if os.path.exists(os.path.join(R, "injection_recovery.csv")) else pd.DataFrame()
pix_pass = pix[pix["pix_pass"] == 1] if len(pix) and "pix_pass" in pix else pd.DataFrame()
claim_ready = []
if len(pix_pass) and len(chk) and "known_lt2as" in chk:
    kk = chk[chk["known_lt2as"] == 1]
    known_keys = set(zip(kk["unit"].astype(str), kk["sid"].astype(int)))
    for _, r in pix_pass.iterrows():
        if int(r.get("pass_all_cat", 0)) == 1 and (str(r["unit"]), int(r["sid"])) not in known_keys:
            claim_ready.append(r)
nclaim = len(claim_ready)
inj_txt = "; ".join(f"A={float(r.A):.2f}: {int(r.rec_all)}/{int(r.n)} ({float(r.eff_allcat):.3f})" for _, r in inj.iterrows()) if len(inj) else "not run"
searched = gi("real", "n_searched"); usable = gi("real", "n_usable"); nstars = gi("real", "n_stars")
known_n = int(chk["known_lt2as"].sum()) if len(chk) and "known_lt2as" in chk else 0
allr = read_csv_safe(os.path.join(R, "all_C123_rows.csv"))
def cutcount(mode, col):
    return int(allr[(allr["mode"]==mode)][col].sum()) if len(allr) and "mode" in allr else 0


def webp(png, name, maxkb=140):
    p = os.path.join(FIG, png); out = os.path.join(S, "assets", name)
    im = Image.open(p).convert("RGB")
    for q in (80, 65, 50, 35):
        im.save(out, "WEBP", quality=q)
        if os.path.getsize(out) <= maxkb * 1024: break
    return out

cap1 = "Stage counts: C1-C3 triggers, C1-C6 passers and all-catalogue-cut passers for real, inverted and shuffled-epoch data through the identical pipeline."
cap2 = "Catalogue-level injection recovery vs injected single-cluster excess A (identical prep and cuts; pixel stage excluded)."
cap3 = "Cluster light curves of deduped passers (red = event cluster; dashed = 0.30 excess)."
figs = ["stage_counts.webp", "injection_recovery.webp"]
webp("stage_counts.png", "stage_counts.webp")
webp("injection_recovery.png", "injection_recovery.webp")
if len(pas) and os.path.exists(os.path.join(FIG, "passer_lightcurves.png")):
    webp("passer_lightcurves.png", "passer_lightcurves.webp"); figs.append("passer_lightcurves.webp")

parts = []
for nm in ["stage_counts.csv", "passers_dedup.csv", "pixel_vet.csv", "catalogue_checks.csv",
           "injection_recovery.csv", "injection_summary.txt", "summary_collect.txt", "catalogue_notes.txt", "tns_check.txt", "all_C123_rows.csv"]:
    p = os.path.join(R, nm)
    if os.path.exists(p):
        parts.append(f"### {nm}\n" + open(p, errors="replace").read())
for p in glob.glob(os.path.join(ROOT, "code/muse_bulgesn/*.py")) + [os.path.join(ROOT, "code/muse_bulgesn/run_all.sh")]:
    if os.path.exists(p):
        shutil.copy(p, os.path.join(S, "code", os.path.basename(p)))
open(os.path.join(S, "code/tables.txt"), "w").write("\n".join(parts))

def passer_lines(df):
    if not len(df): return "- none\n"
    out = []
    for _, r in df.iterrows():
        out.append(f"- {r['unit']} star {int(r['sid'])} cluster {int(r['cluster'])} at RA {float(r['ra']):.5f} Dec {float(r['dec']):.5f}: mag {float(r['mag']):.2f}, cluster excess {float(r['m_c']):.2f}, S {float(r['S_c']):.1f}, prev/next {float(r['m_prev']):.3f}/{float(r['m_next']):.3f}, other-max {float(r['other_max']):.3f}, aperture {float(r['aper_m_c']):.3f}.")
    return "\n".join(out) + "\n"

short = f"Single-cluster brightening search in 1054 bulge night 2; {nclaim} claim-ready candidate(s), limits stated"
claim = (
 f"A frozen single-cluster brightening search was run on Roman program 1054 night-2 F146 light curves "
 f"({sc['n_units']} units, {searched} searched star-units with sigma_frac<=0.025 of {usable} usable of {nstars} catalogue stars; "
 f"35 exposures per unit in 10 clusters, event clusters are the five 5-exposure clusters). "
 f"Rules were frozen on 2026-12-13 before any single-cluster statistic was computed (Amendment A1 correcting the cluster inventory only). "
 f"An event requires a cluster-median excess of at least 30% at significance at least 8, at least three points at least 15% elevated, "
 f"neighbouring clusters below 35% of the excess (fast decline), no other cluster at least half the excess, aperture confirmation, "
 f"and a catalogue centroid cut; inverted and shuffled-epoch controls went through the identical pipeline. "
 f"C1-C6 passers: real {gi('real','n_pass_C1C6')}, inverted {gi('inverted','n_pass_C1C6')}, shuffled {gi('shuffled','n_pass_C1C6')}; "
 f"all-catalogue-cut passers: real {gi('real','n_pass_allcat')}, inverted {gi('inverted','n_pass_allcat')}, shuffled {gi('shuffled','n_pass_allcat')}. "
 f"Pixel vetting on Level-2 stamps (cap 20) and on-disk known-variable checks leave {nclaim} claim-ready single-cluster brightening candidate(s); "
 f"no supernova type or rate is claimed for an hour-scale event. Catalogue-level injections give: {inj_txt}.")

files_list = ["tables.txt", "run_all.sh", "run_queue.py", "01_search.py", "prep_lib.py", "02_collect.py",
              "03_inject.py", "04_pixelvet.py", "05_catalogue.py", "06_figures.py", "07_entry.py", "calcut.py", "common.py"]
rep_files = "\n".join(f"  - path: findings/code/{ID}/{fn}\n    label: '{fn}'" for fn in files_list)
fig_block = "".join(f"- findings/assets/{ID}/{fn}\n" for fn in figs)
summary_rows = (
"summary_rows:\n"
f"- label: 'searched star-units (real)'\n  value: '{searched}'\n  dim: 'of {usable} usable of {nstars} catalogue stars; 108 units x 5 multi-exposure clusters'\n"
f"- label: 'C1-C6 passers real / inverted / shuffled'\n  value: '{gi('real','n_pass_C1C6')} / {gi('inverted','n_pass_C1C6')} / {gi('shuffled','n_pass_C1C6')}'\n  dim: 'deduped real passers in tables; pixel-pass {len(pix_pass)}; claim-ready {nclaim}'\n"
"- label: 'cuts frozen'\n  value: '2026-12-13 05:11 UTC'\n  dim: 'before any single-cluster statistic; A1 05:20 UTC inventory correction only'\n"
f"- label: 'injection recovery (all catalogue cuts)'\n  value: '{inj_txt[:110]}'\n  dim: 'catalogue-level, pixel stage excluded; full cells in tables'\n")

entry = f"""---
id: {ID}
name: 'Roman program 1054 bulge single-cluster brightening search: limits'
short_description: '{short}'
claim: '{claim}'
claim_type: null-result
status: candidate
kind: bulge-single-cluster-brightening-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/stage_counts.webp
  figure_caption: '{cap1}'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1054 night 2 (2026-09-29/30), F146, 108 units x 35 exposures
{summary_rows}reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
{rep_files}
  data_inputs: 'Existing bulge night-2 light-curve products (read only) and public Level-2 cal images for pixel vetting; on-disk bycatch and passF tables for known checks; no new external catalogue queries except the Fink TNS mirror for pixel passers'
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, program 1054 (public commissioning release)'
reported_to: not yet
---

# Roman program 1054 bulge single-cluster brightening search: limits

## What was searched

Program 1054 night 2 (2026-09-29/30), F146: 108 field-detector units, 35 exposures each in 10 clusters (five clusters of five exposures at 1.37-minute cadence, then five pairs about 20 minutes apart). Night 1 is excluded (trailed first exposures; stated limit). Existing light-curve products were reused read-only with the occulters/eclipse detrending: PSF flux primary (OTHER_BAD_PIXEL not rejected), per-exposure common mode subtracted, per-star MAD sigma; aperture02 as confirmation. Of {nstars} catalogue stars {usable} are usable and {searched} meet sigma_frac<=0.025 (searched).

This observable is distinct from the earlier bulge searches, which is why it was run: the bulge within-night Paczynski search required at least two significant clusters and vetoed flare-better curves (F4/F6), the bulge2 and two-epoch searches are day-scale matched epoch pairs, PR908 bulgecross is a recovery census of catalogued variables, PR850 microlens is PFAC symmetric bumps, PR903 and the bulge transit search are periodic dips, and the PR636 flare entry states program 1054 was not searched. A single-cluster event here is therefore not a re-run of any of those; it is also not evidence of a supernova by itself (a supernova does not decline within the hour), and no type or rate is claimed.

## Frozen definition (2026-12-13 05:11 UTC, before any single-cluster statistic)

Event cluster excess at least 30% (cluster median), significance at least 8, at least three points at least 15% elevated and at least half the cluster points elevated, previous and next cluster medians below 35% of the excess (fast decline), no other cluster at least half the excess, aperture02 cluster median at least 15% and at least 40% of the PSF excess, and (claim stage) centroid shift below 3 sigma and 0.25 px on both axes, plus pixel vetting. Event clusters are only the five-exposure clusters; cluster 0 (no predecessor) is diagnostic only. Amendment A1 (05:20 UTC, pilot aggregate counts only) corrected the cluster inventory (five pairs, not singles) with no threshold change.

## Real versus controls

- C1-C3 triggers: real {gi('real','n_C123')}, inverted {gi('inverted','n_C123')}, shuffled {gi('shuffled','n_C123')}.
- C1-C6 passers: real {gi('real','n_pass_C1C6')}, inverted {gi('inverted','n_pass_C1C6')}, shuffled {gi('shuffled','n_pass_C1C6')}.
- All catalogue cuts: real {gi('real','n_pass_allcat')}, inverted {gi('inverted','n_pass_allcat')}, shuffled {gi('shuffled','n_pass_allcat')}.

Controls are identical code on sign-flipped residuals (inverted) and per-star exposure permutations (shuffled, seed 20261213+crc32(unit)). Full per-unit counts are in tables.txt (stage_counts.csv). Among real C1-C3 triggers the later-cut pass counts are C4 {cutcount(chr(114)+chr(101)+chr(97)+chr(108), chr(67)+chr(52))}/125, C5 {cutcount(chr(114)+chr(101)+chr(97)+chr(108), chr(67)+chr(53))}/125 and C6 {cutcount(chr(114)+chr(101)+chr(97)+chr(108), chr(67)+chr(54))}/125 (aperture confirmation is the binding cut for real triggers; inverted C6 count is {cutcount("inverted", "C6")}); per-row cut values for every C1-C3 trigger are in tables.txt (all_C123_rows.csv).

## Deduped passers

{passer_lines(pas)}
## Pixel vetting

Cap 20 by cluster significance. Pass requires whole-PSF excess at least half the catalogue excess with 2.5px/6px ratio in [0.4,2.5], largest single pixel below 60% of the 6-px excess, centroid within 1 px, both orthogonal ~10-arcsec shifted apertures below 35% of the on-source excess, and the latent test passed (no saturated pixel within 3 px in the preceding exposure and estimated latent 1.2e-4 x predecessor peak below 20% of the in-event excess flux). Pixel-pass rows: {len(pix_pass)}. Per-row verdicts (P1-P5, predecessor saturation, latent estimate, shifted excesses) are in tables.txt (pixel_vet.csv); rows above the cap are listed not_vetted_cap and are not claimed.

## Injections (catalogue level)

Single-cluster multiplications (1+A) in one multi-exposure cluster of sampled searched stars, identical prep (common mode fixed from real data) and cuts, pixel stage excluded: {inj_txt}. Full cells by amplitude, magnitude and sigma are in tables.txt. These efficiencies bound only this exact single-cluster shape at these amplitudes; they are not a supernova rate.

## Known-object checks

Skydex index (10 arcsec, AT 2026amvp control in tables), on-disk bycatch A/B/C, bulge passF_real and muse_eclipse passers within 2 arcsec flag KNOWN (see catalogue_checks.csv in tables.txt; known<2as rows: {known_n}). TNS was checked through the Fink mirror with the AT 2026amvp control for pixel passers only (tns_check.txt in tables.txt). SIMBAD/VSX direct were not attempted beyond the on-disk tables: not checked.

## Limits and not checked

- Night 1, the five 2-exposure clusters as event clusters, cluster 0 as a claim, stars with sigma_frac>0.025, and pixel-level injections are out of scope (stated limits).
- A stellar flare or a fast-rising variable on a catalogue star produces the same catalogue shape; pixel pass alone does not establish a supernova, and no type/rate claim is made.
- Crowding (nn_distance) and median sharpness are recorded per passer in tables.txt; no host-association claim is made beyond those recorded values and the stamp measurements.
- SIMBAD/VSX direct: not checked. TNS: mirror only, pixel passers only. Live (online) validator: not run by this agent; offline validator is run at staging.

## Artefacts in this folder

{fig_block}"""
open(os.path.join(S, ID + ".md"), "w").write(entry)
print(f"entry written: {len(pas)} dedup passers, {len(pix_pass)} pixel pass, {nclaim} claim-ready")
