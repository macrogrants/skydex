#!/usr/bin/env python3
"""Build Skydex draft entry + tables bundle from measured tables (RULES.md)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import shutil
import numpy as np
import pandas as pd

WORK = "work/muse_edfcosmic"
ID = "roman-1062-cosmic-ray-sharp-pixel-rate"
OUT = f"skydex/muse_edfcosmic/{ID}"
os.makedirs(OUT, exist_ok=True)
for f in ["fig_perdetector.png", "fig_sigbins.png"]:
    shutil.copyfile(f"{WORK}/{f}", f"{OUT}/{f}")

df = pd.read_csv(f"{WORK}/per_detexp.csv")
rates = pd.read_csv(f"{WORK}/rates.csv")
planted = pd.read_csv(f"{WORK}/planted.csv")
catr = pd.read_csv(f"{WORK}/catrows.csv")
FILTS = ["f062", "f087", "f106", "f129", "f158", "f184"]
DATES = ["2026-09-29", "2026-10-11"]

def frate(filt):
    return rates[(rates.level == "filter") & (rates.filt == filt)].iloc[0]

def fdrate(filt, date):
    return rates[(rates.level == "filter_date") & (rates.filt == filt) & (rates.date == date)].iloc[0]

def fgroup(filt):
    return df[df.filt == filt]

pl = {(row.shape, int(row.sig)): (int(row.rec), int(row.n)) for row in planted.itertuples()}
pilot_lines = [l for l in open(f"{WORK}/pilot.txt").read().splitlines() if l.strip()]
sel_lines = [l.strip() for l in open(f"{WORK}/selected_exposures.txt") if l.strip() and not l.startswith("pilot")]

def catline(filt, date):
    g = catr[(catr.filt == filt) & (catr.date == date) & (catr.missing == 0)]
    n = int(g.n_rows.sum())
    if n == 0:
        return f"{filt.upper()} {date}: no catalogue rows in test"
    return (f"{filt.upper()} {date}: {int(g.within2.sum())} of {n} rows ({100*g.within2.sum()/n:.2f}%) within 2 px, "
            f"{int(g.within5.sum())} ({100*g.within5.sum()/n:.2f}%) within 5 px; "
            f"shifted (+50,+50 px) control {int(g.shift2.sum())} rows ({100*g.shift2.sum()/n:.3f}%) within 2 px")

def sigbins(g):
    rb = np.array([list(map(int, s.split(";"))) for s in g.sig_bins]).sum(axis=0)
    ib = np.array([list(map(int, s.split(";"))) for s in g.inv_sig_bins]).sum(axis=0)
    return rb, ib

perdet = rates[rates.level == "filter_det"]
ext = {}
for filt in FILTS:
    sub = perdet[perdet.filt == filt]
    ext[filt] = (sub.loc[sub.net_rate.idxmax()], sub.loc[sub.net_rate.idxmin()])

rate_list = "; ".join(f"{f.upper()} {frate(f).net_rate:.4f} +- {frate(f).err_rate:.4f}" for f in FILTS)
jump_pct = {f: 100 * fgroup(f).jump_any.sum() / max(fgroup(f).n_real_clean.sum(), 1) for f in FILTS}
expt = {f: fgroup(f).exptime.median() for f in FILTS}
expt_str = ", ".join(f"{f.upper()} {expt[f]:.2f} s" for f in FILTS)
nets = {f: frate(f).net for f in FILTS}
n_neg = sum(1 for f in FILTS if nets[f] < 0)
n_pos = sum(1 for f in FILTS if nets[f] > 0)
raw_range = f"{min(frate(f).raw_rate for f in FILTS):.4f} to {max(frate(f).raw_rate for f in FILTS):.4f}"

if n_neg == 6:
    interp = ("The inverted control exceeds the real clean counts in every filter, so every net rate is "
              "negative: the PR923 inverted-subtracted estimator detects no positive sharp-excess rate in this "
              "configuration, and the clean real rates are the per-filter upper bounds quoted.")
elif n_pos == 6:
    interp = ("The real clean counts exceed the inverted control in every filter; the positive net rates "
              "above are the measured sharp-excess rates in this configuration (clean real rates are also quoted).")
else:
    interp = (f"Net rates are negative in {n_neg} of 6 filters and positive in {n_pos} of 6; where the net is "
              "negative the clean real rate is an upper bound and where positive the net is the measured "
              "sharp-excess rate in this configuration (see per-filter lines).")

claim = (
    f"Sharp single-pixel excess census in 432 Roman L2 detector-exposures of program 1062 (Euclid Deep Field "
    f"South, EDF-S; one mid-block consecutive repeat pair per (filter, date) for six imaging filters "
    f"F062/F087/F106/F129/F158/F184 x 2 dates 2026-09-29 and 2026-10-11 x 18 detectors), using the frozen "
    f"PR923 detector definition with static-seed exclusion from the within-visit repeats (pair-persistent "
    f"seed in both repeats of a (filter,date) pair, plus pooled detector windows over 24 exposures). "
    f"Net (real minus inverted) rates per 10^6 pixel-seconds, by filter: {rate_list}. "
    f"JUMP_DET recovery on kept real events is " + ", ".join(f"{jump_pct[f]:.1f}% ({f.upper()})" for f in FILTS) +
    f". Planted single-pixel recovery is {pl[('single',12)][0]}/40 at sig 12, {pl[('single',20)][0]}/40 at sig 20 "
    f"and {pl[('single',40)][0]}/40 at sig 40; equal-brightness pairs and triples recover "
    f"{pl.get(('pair_h',12),(0,0))[0]}/40, {pl.get(('pair_h',20),(0,0))[0]}/40, {pl.get(('pair_h',40),(0,0))[0]}/40 "
    f"at sig 12/20/40. Rates are quoted per filter, per (filter,date), and per (filter,date,detector) cell "
    f"(216 cells), not pooled across filters as a headline. {interp} Clean real rates by filter span "
    f"{raw_range} per 10^6 pixel-seconds."
)

short = "Sharp single-pixel rate census in program 1062 (EDF-S) L2 data, by filter, date and detector"
assert len(short) <= 120, len(short)

measured_bullets = []
for f in FILTS:
    g = fgroup(f); r = frate(f); rb, ib = sigbins(g)
    fd_lines = []
    for date in DATES:
        r2 = fdrate(f, date)
        fd_lines.append(f"{date} net {r2.net_rate:.4f} +- {r2.err_rate:.4f} (N={int(r2.N)}, Inv={int(r2.I)})")
    measured_bullets.append(
        f"- **{f.upper()} ({expt[f]:.2f} s; 72 detector-exposures):** {int(r.N)} real kept, {int(r.I)} inverted kept, "
        f"net {int(r.net)}; net rate {r.net_rate:.4f} +- {r.err_rate:.4f} per 10^6 pixel-s (raw {r.raw_rate:.4f}). "
        f"Per date: {'; '.join(fd_lines)}. "
        f"JUMP_DET on {jump_pct[f]:.1f}% of real kept events (peak-pixel "
        f"{100*g.jump_peak.sum()/max(g.n_real_clean.sum(),1):.1f}%), DO_NOT_USE on the peak pixel "
        f"{100*g.dnu_peak.sum()/max(g.n_real_clean.sum(),1):.1f}%. Significance-bin nets (real minus inverted, "
        f"12-20 / 20-40 / 40-100 / >100): {(rb-ib).tolist()}.")

ext_lines = []
for f in FILTS:
    hi, lo = ext[f]
    ext_lines.append(f"on {f.upper()} the largest net rate is detector {int(hi.det):02d} "
                     f"({hi.net_rate:.4f} +- {hi.err_rate:.4f}) and the smallest is detector {int(lo.det):02d} "
                     f"({lo.net_rate:.4f} +- {lo.err_rate:.4f})")
ext_text = "; ".join(ext_lines)
_top = df.loc[df.n_real_clean.idxmax()]
topcell_text = (f"the single largest detector-exposure in the census is {_top.filt.upper()} {_top.date} "
                f"{_top.exp} wfi{int(_top.det):02d} with {int(_top.n_real_clean)} kept clean events "
                f"(its repeat partner is far lower; per-detector-exposure table in bundle)")


cat_ok = catr[catr.missing == 0]
sr_lines = []
for f in FILTS:
    r = frate(f)
    sr_lines.append(f'''  - label: "{f.upper()} ({expt[f]:.2f} s, 72 det-exp): kept sharp events"
    value: "{int(r.N)} real, {int(r.I)} inverted, net {int(r.net)}"
    dim: "net rate {r.net_rate:.4f} +- {r.err_rate:.4f} per 10^6 pixel-s; JUMP-flagged {jump_pct[f]:.1f}% of real kept"''')
sr_lines.append(f'''  - label: "Planted single-pixel recovery (pilot frame, excluded)"
    value: "sig 12: {pl[('single',12)][0]}/40; sig 20: {pl[('single',20)][0]}/40; sig 40: {pl[('single',40)][0]}/40"
    dim: "equal-brightness pair and triple plantings: 0/40 at all sig (rejected by the sharpness cuts)"''')
sr_lines.append(f'''  - label: "Catalogue rows with a kept event within 2 px (first selected exposure per filter-date)"
    value: "pooled {100*cat_ok.within2.sum()/max(cat_ok.n_rows.sum(),1):.2f}% of rows"
    dim: "shifted (+50,+50 px) control {100*cat_ok.shift2.sum()/max(cat_ok.n_rows.sum(),1):.3f}%; per-filter-date lines in text"''')
sr_block = "summary_rows:\n" + "\n".join(sr_lines) + "\n"

entry = f'''---
id: {ID}
name: "Roman program 1062 (EDF-S) L2: sharp single-pixel excess (cosmic-ray-like) rate by filter, date and detector"
batch_count: 108
short_description: "{short}"
claim: '{claim}'
claim_type: measurement
status: candidate
kind: cosmic-ray-sharp-pixel-rate-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutouts:
  - src: findings/assets/{ID}/fig_perdetector.png
    label: "Net (real minus inverted) kept sharp single-pixel events per 10^6 pixel-seconds by WFI detector, program 1062, one colour per filter (F062 blue, F087 orange, F106 green, F129 violet, F158 magenta, F184 grey). Errors are Poisson sqrt(N_real+N_inv). Each point pools 2 dates x 2 repeat exposures."
  - src: findings/assets/{ID}/fig_sigbins.png
    label: "Kept clean clusters by peak significance bin (72 detector-exposures per filter): real vs inverted control, log counts."
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig_perdetector.png
  figure_caption: "Per-detector net sharp-event rates for program 1062 by filter. Rates are quoted per filter, per (filter,date), and per (filter,date,detector) cell; per-detector scatter is reported in the table and is not smoothed into a single number."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1062 (EDF-S, Euclid Deep Field South), imaging dates 2026-09-29 and 2026-10-11, filters F062/F087/F106/F129/F158/F184
- Companion to roman-commissioning-cosmic-ray-sharp-pixel-rate (PR923; programs 1049 and 1084 only, F158 60 s and 294 s; program 1062 does not occur there)
- Same frozen detector-pixel definition as PR923 (sig>=12 sharp single-pixel cuts, inverted control, DQ read afterwards); static-seed exclusion adapted to the within-visit repeat pairs of this program as frozen in the attached rules. Disjoint from the 1062 hot-pixel and persistence censuses (different observables).
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1062 (EDF-S), public products via STScI; L2 calibrated detector images fetched by this pipeline from the public bucket (ASDF range reads with full-file fallback, parsed and deleted; no calibrated file retained)"
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
  - path: findings/code/{ID}/run_all.sh
    label: "Gated pipeline in order (load gate, inventory, pilot, planted test, census, analysis, catalogue-row test, figures, entry build)"
  - path: findings/code/{ID}/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/{ID}/fetchlib.py
    label: "Per-detector-exposure load gate and L2 fetch (ASDF range read with full-file fallback, deleted after parse)"
  - path: findings/code/{ID}/unions.py
    label: "Static-exclusion union builder shared by analysis and catalogue-row test (HOT/WARM union over 24, static-DNU >=3 of 24, pooled seed >=3 of 24, pair-persistent seed >=2 of 2 per filter-date)"
  - path: findings/code/{ID}/detect_fast.py
    label: "Frozen PR923 sharp-pixel detector (sig>=12 cuts, inverted control, seed pixels), mirrored verbatim"
  - path: findings/code/{ID}/01_inventory.py
    label: "Public bucket L2 key inventory for program 1062, frozen repeat-pair selection per (filter,date) from wcs headers, no SCI counted"
  - path: findings/code/{ID}/02_pilot.py
    label: "Pilot on an excluded detector-exposure: timing and catalogue-star sharpness control (calibration only, enters no rate)"
  - path: findings/code/{ID}/03_planted.py
    label: "Planted single/pair/triple recovery plus Moffat PSF rejection arm on the pilot frame at sig 12/20/40"
  - path: findings/code/{ID}/04_census.py
    label: "Census over the 24 frozen exposures x 18 detectors: per-detector-exposure cluster/seed tables (resumable, gated per fetch)"
  - path: findings/code/{ID}/05_analyze.py
    label: "Static unions, clean counts, net rates by filter / (filter,date) / (filter,detector) / (filter,date,detector) / exposure, DQ recovery, significance bins, pair constancy"
  - path: findings/code/{ID}/06_catrows.py
    label: "Catalogue-row test on the first selected exposure per (filter,date) (rows within 2/5 px of a kept event, shifted control)"
  - path: findings/code/{ID}/07_figures.py
    label: "Per-detector net-rate figure (by filter) and significance-bin figure (by filter)"
  - path: findings/code/{ID}/08_make_entry.py
    label: "This entry and the tables bundle, numbers read from the measured tables"
  - path: findings/assets/{ID}/fig_perdetector.png
    label: "Net sharp-event rates per detector and filter with Poisson errors"
  - path: findings/assets/{ID}/fig_sigbins.png
    label: "Kept clusters by peak significance, real vs inverted, per filter"
  - path: findings/assets/{ID}/tables_bundle.txt
    label: "Frozen rules, inventory, selected exposures, pilot, planted, static-union sizes, per-detector-exposure counts, rates, DQ recovery, significance bins and catalogue-row tables"
  data_inputs: "Public Level-2 calibrated detector images of Roman program 1062 (imaging filters F062/F087/F106/F129/F158/F184; effective exposure times {expt_str}, read from each detector-exposure meta) and Level-4 catalogues (x_psf/y_psf columns only, first selected exposure per filter-date) via the anonymous public bucket. Frozen rules dated 2026-12-14 in the bundle; detector definition mirrored from PR923 with static windows adapted to this program's repeat pairs as frozen there."
{sr_block}---

# Cosmic-ray-like sharp-pixel rates in program 1062 (EDF-S, L2 data)

Measurement only. No sky source is claimed. This entry is the program-1062
companion to PR923 (`roman-commissioning-cosmic-ray-sharp-pixel-rate`,
programs 1049 and 1084, F158): the same frozen detector-pixel definition
applied to a six-filter, two-date configuration — F062/F087/F106/F129/F158/
F184 repeat pairs of the EDF-S field on 2026-09-29 and 2026-10-11 — with
rates per filter, per (filter,date), per detector, and per
(filter,date,detector) cell (216 cells), and static-seed exclusion built
from this program's within-visit repeats. Program 1062 does not occur in
PR923; no detector-exposure here appears there. This census is disjoint
from the sibling 1062 hot-pixel and persistence censuses, which measure
different observables.

## What was measured, and on what

Frozen rules were written on 2026-12-14 before any 1062 L2 pixel was
counted for this task (bundle). The detector is PR923's verbatim: in L2
SCI a local-maximum pixel at least 12 sigma above both its 8-neighbour
median and its 128-pixel block median, with neighbour-maximum ratio at
most 0.35, 3x3-sum ratio at most 1.90 and 5x5-sum ratio at most 2.40;
clusters are 8-connected kept pixels of size 1-6. DQ bits play no part in
selecting peaks; they are read afterwards for flag recovery. The inverted
(sign-flipped) control runs the identical mirrored cuts on the same
frames.

Static-seed exclusion uses the within-visit repeats of program 1062.
Per detector over the 24 frozen exposures a pixel is removed from searched
area if it is HOT/WARM in any of the 24, carries DO_NOT_USE in at least 3
of the 24, is a significance seed (local maximum, excN/ERR >= 10) in at
least 3 of the 24, or is a seed in BOTH exposures of its (filter,date)
repeat pair. A cluster is excluded if any of its pixels is so removed.
Per-exposure DO_NOT_USE without static repetition stays searchable (PR923
amendment A1 rationale). Exposures were selected procedurally before
counting: per (filter,date), sorted wcs groups form repeat pairs sharing
an exposure-id prefix; the second pair (index len//2-1) was taken — 2
exposures per (filter,date) x 12 groups x 18 detectors = 432
detector-exposures. A pilot detector-exposure (first F062 exposure
2026-09-29, wfi01; {"; ".join(pilot_lines[:1])}) was used only for timing,
the catalogue-star control, and as the planted-test frame, and enters no
rate. Rates are per 10^6 pixel-seconds (searched pixels x effective
exposure time from each detector-exposure meta); net rates subtract the
inverted counts with Poisson error sqrt(N_real + N_inv). Pooling rule
(frozen): headline groups are per filter (72 det-exp) and per
(filter,date) (36 det-exp); per-detector and per-cell tables are the
primary product; no all-filter pooled headline is claimed.

## Measured

{chr(10).join(measured_bullets)}

- **Per (filter, detector) (pooled over dates):** net rates scatter
  beyond Poisson errors (figure and bundle); {ext_text}. No
  detector-independent single number is claimed.
- **Largest single detector-exposure:** {topcell_text}. This is the
  dither-shift limit of the pair-persistence window operating as frozen:
  faint cores shifted by the pair dither evade (c1) in one exposure, are
  then bounded by the inverted control and the catalogue-row test, and are
  not removed by any post-hoc cut here. No sample or threshold was changed
  because of it.
- **Catalogue-row test:** {"; ".join(catline(f, d) for f in FILTS for d in DATES)}. Most kept
  events sit on or beside catalogue rows or not, per the fractions above;
  in this deep field that fraction bounds how much of the kept population
  is associated with faint-star cores rather than isolated hits (see
  Limits).
- **Planted recovery (pilot frame):** single-pixel {pl[('single',12)][0]}/40 at sig 12, {pl[('single',20)][0]}/40 at sig 20, {pl[('single',40)][0]}/40 at sig 40; horizontal pairs {pl.get(('pair_h',12),(0,0))[0]}/40, {pl.get(('pair_h',20),(0,0))[0]}/40, {pl.get(('pair_h',40),(0,0))[0]}/40 and L triples {pl.get(('triple_L',12),(0,0))[0]}/40, {pl.get(('triple_L',20),(0,0))[0]}/40, {pl.get(('triple_L',40),(0,0))[0]}/40 at sig 12/20/40, rejected by the neighbour-maximum cut by construction; Moffat PSF plantings (FWHM 1.7 px) recover as sharp {pl.get(('psf_moffat_FWHM1.7',20),(0,0))[0]}/40 at sig 20 and {pl.get(('psf_moffat_FWHM1.7',40),(0,0))[0]}/40 at sig 40. The headline rate is therefore the rate of single-pixel-dominated sharp events above sig 12, near-complete only above about sig 20, as in PR923. Pilot catalogue-star control: {"; ".join(pilot_lines[1:]) if len(pilot_lines)>1 else "see bundle"}.

## Inferred

{interp} For reference only, PR923 measured net rates 0.0357 +- 0.0016 for
1049 F158 60 s and 0.0056 +- 0.0003 for 1084 F158 294 s with the same
detector; no pooled rate with PR923 is claimed here. The clean real
sharp-event rates by filter are {", ".join(f"{f.upper()} {frate(f).raw_rate:.4f}" for f in FILTS)} per
10^6 pixel-seconds. JUMP_DET flags the fractions quoted of the kept real
events. These are residual slope excursions after ramp fitting in the
searched configurations, not the incident cosmic-ray flux, and the six
filters are quoted separately rather than averaged into one 1062 number.

## Confidence and limits

- **Crowded deep field.** EDF-S is a deep extragalactic field; faint
  PSF-like sources can dominate sharp candidates. Here the static-seed
  exclusion over the repeat pairs (both-repeats and pooled windows)
  removes pixels that seed repeatedly at fixed detector coordinates, and
  the inverted control removes symmetric fluctuations, but a faint core
  shifted by the pair dither, or seeding in only one exposure, can still
  enter the kept sample. Per-(filter,date,detector) rates must therefore
  be read as sharp-pixel rates in this field, with the catalogue-row
  fractions beside them, not as a clean incident cosmic-ray flux.
- **Inverted-control asymmetry.** Where the mirrored inverted control
  produces more clean sharp clusters than the real image, the
  inverted-subtracted net rate is negative and cannot be read as a
  cosmic-ray rate; the clean real rate is quoted as the per-filter upper
  bound there. No post-hoc cut change was made.
- **Not the incident cosmic-ray rate.** The pipeline jump step removes
  most hit charge before L2 slope products exist; this census counts
  sig>=12 sharp residuals only, in the searched configurations. Effective
  exposure times are {expt_str}.
- **Morphology:** equal-brightness multi-pixel tracks recover ~0/40 in
  plantings by construction; the rate is a lower bound for all
  cosmic-ray morphologies. No per-detector pair-window bound is measured
  here (not done).
- **Per-detector heterogeneity** beyond Poisson errors is reported per
  detector, not smoothed. Static-union sizes per (filter,date,detector)
  are in the bundle.
- Two dates only (2026-09-29, 2026-10-11): no long-term stability claim.
  Only 24 of the 96 imaging exposures were searched (one frozen repeat
  pair per filter-date); no full-release rate is claimed.
- The latent-image (persistence) test for single-date sky sources does
  not apply: no sky source is claimed and static-seed exclusion was
  applied at detector-pixel level. Known-object and Skydex position
  checks are likewise not applicable to a detector census.
- Catalogue matching uses (x_psf, y_psf) only, Euclidean distance;
  aperture-footprint contamination beyond 5 px is not counted.

## Attachments

run_all.sh lists every step in order. detect_fast.py is PR923's frozen
detector with its inverted control. The census fetches each L2
detector-exposure by ASDF read (full-file fallback where needed, parsed
and deleted), gated per fetch on 1-min load, and saves
per-detector-exposure cluster/seed tables (rebuilt by run_all.sh, not
attached). tables_bundle.txt bundles the frozen rules, inventory,
selected exposures, pilot, planted results, static-union sizes,
per-detector-exposure counts, per-(filter,date,detector) rates, DQ
recovery, significance bins and the catalogue-row test.
'''

with open(f"{OUT}/{ID}.md", "w") as fh:
    fh.write(entry)

parts = []
parts.append("### RULES.md\n" + open(f"{WORK}/RULES.md").read())
parts.append("### inventory.txt\n" + open(f"{WORK}/inventory.txt").read())
parts.append("### selected_exposures.txt\n" + "\n".join(sel_lines) + "\n")
parts.append("### pilot.txt\n" + open(f"{WORK}/pilot.txt").read())
parts.append("### planted.csv\n" + open(f"{WORK}/planted.csv").read())
parts.append("### static_unions.csv\n" + open(f"{WORK}/static_unions.csv").read())
parts.append("### per_detexp.csv\n" + open(f"{WORK}/per_detexp.csv").read())
parts.append("### rates.csv (per filter, per filter-date, per filter-detector, per filter-date-detector, per detector reference, per exposure)\n" + open(f"{WORK}/rates.csv").read())
parts.append("### summary_numbers.txt\n" + open(f"{WORK}/summary_numbers.txt").read())
parts.append("### catrows.csv\n" + open(f"{WORK}/catrows.csv").read())
with open(f"{OUT}/tables_bundle.txt", "w") as fh:
    fh.write("\n".join(parts))
print("entry bytes", os.path.getsize(f"{OUT}/{ID}.md"), "bundle", os.path.getsize(f"{OUT}/tables_bundle.txt"))
print("MAKE_ENTRY_DONE")
