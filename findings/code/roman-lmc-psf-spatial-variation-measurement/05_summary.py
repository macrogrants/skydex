#!/usr/bin/env python3
"""Build tables bundle + Skydex draft entry for muse_lmcpsfspatial from the
measured tables in the work folder. Numbers are read from the tables, not
transcribed (interpretive wording is templated from the computed scramble
ratios and control medians; read the generated entry before staging).
Run from the project root after 03_measure.py and 04_figures.py."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import shutil

import numpy as np
import pandas as pd

WORK = "work/muse_lmcpsfspatial"
ID = "roman-lmc-psf-spatial-variation-measurement"
DEST = f"skydex/muse_lmcpsfspatial/{ID}"

amps = pd.read_csv(f"{WORK}/amplitudes.csv", dtype={"prog": str, "filt": str})
scales = pd.read_csv(f"{WORK}/structure_scales.csv", dtype={"prog": str, "filt": str})
controls = pd.read_csv(f"{WORK}/controls.csv", dtype={"prog": str, "filt": str})
pooled = pd.read_csv(f"{WORK}/controls_pooled.csv", dtype={"control": str, "stat": str})
outliers = pd.read_csv(f"{WORK}/outliers.csv")
ref = pd.read_csv(f"{WORK}/detector_reference.csv", dtype={"prog": str, "filt": str})
epoch_compare = pd.read_csv(f"{WORK}/epoch_compare.csv", dtype={"prog": str, "filt": str, "control": str})
with open(f"{WORK}/summary_numbers.txt") as fh:
    summary_txt = fh.read()
with open(f"{WORK}/load_log.txt") as fh:
    load_log = fh.read()
with open(f"{WORK}/RULES.md") as fh:
    rules_txt = fh.read()
with open(f"{WORK}/inventory.txt") as fh:
    inventory_txt = fh.read()
with open(f"{WORK}/slim_log.txt") as fh:
    slim_log_txt = fh.read()
try:
    with open(f"{WORK}/selected_wcs.txt") as fh:
        wcs_txt = fh.read()
except FileNotFoundError:
    wcs_txt = "(selected_wcs.txt not found)\n"

# date ranges per group from selected_wcs.txt (metadata logged by 01_inventory)
group_dates = {}
for line in wcs_txt.splitlines():
    parts = line.split("\t")
    if len(parts) >= 5 and "WCS_FAIL" not in line:
        grp = f"{parts[1]} {parts[2]}"
        group_dates.setdefault(grp, []).append(parts[4][:10])
date_strs = []
for grp in sorted(group_dates):
    ds = sorted(set(group_dates[grp]))
    date_strs.append(f"{grp} {ds[0]}" + (f" to {ds[-1]}" if len(ds) > 1 else ""))
dates_summary = "; ".join(date_strs) if date_strs else "see selected_wcs.txt in the bundle"


def pooled_val(control, stat):
    r = pooled[(pooled.control == control) & (pooled.stat == stat)]
    return float(r["value"].iloc[0]) if len(r) else np.nan


def control_med(name, prog=None, filt=None, col="r_df"):
    c = controls[controls.control == name]
    if prog is not None:
        c = c[c.prog == prog]
    if filt is not None:
        c = c[c.filt == filt]
    return float(c[col].median()) if len(c) else np.nan


c1g = controls[controls.control == "C1_exposure_halves"].groupby(["prog", "filt"]).agg(
    r_df=("r_df", "median"), r_de=("r_de", "median"), nd=("r_df", "size"))
c2g = controls[controls.control == "C2_bright_faint"].groupby(["prog", "filt"]).agg(
    r_df=("r_df", "median"), r_de=("r_de", "median"), nd=("r_df", "size"))
c1_med = {col: float(controls[controls.control == "C1_exposure_halves"][col].median())
          for col in ("r_df", "r_de", "madiff_df", "madiff_de")}
c2_med = {col: float(controls[controls.control == "C2_bright_faint"][col].median())
          for col in ("r_df", "r_de", "madiff_df", "madiff_de")}

# C5/C6 medians
def epoch_meds(cname):
    m = epoch_compare[(epoch_compare.control == cname) & (epoch_compare.kind == "mapcorr")]
    r = epoch_compare[(epoch_compare.control == cname) & (epoch_compare.kind == "refdiff")]
    out = dict(n_map=int(len(m)), n_ref=int(len(r)))
    for col in ("r_df", "r_de", "madiff_df", "madiff_de"):
        out[col] = float(m[col].median()) if len(m) else np.nan
    for col in ("rel_fwhm_det_diff", "rel_semi_det_diff", "e_det_diff"):
        out[col] = float(r[col].median()) if len(r) else np.nan
        out[col + "_medabs"] = float(r[col].abs().median()) if len(r) else np.nan
    return out


c5 = epoch_meds("C5_epoch_1018")
c6 = epoch_meds("C6_segment_1006")
c6_byfilt = epoch_compare[(epoch_compare.control == "C6_segment_1006") &
                          (epoch_compare.kind == "mapcorr")].groupby("filt").agg(
    r_df=("r_df", "median"), r_de=("r_de", "median"), nd=("r_df", "size"))
c1_1018_rdf = np.nanmean([control_med("C1_exposure_halves", "1018", "F146E1"),
                          control_med("C1_exposure_halves", "1018", "F146E2")])
c1_1018_rde = np.nanmean([control_med("C1_exposure_halves", "1018", "F146E1", "r_de"),
                          control_med("C1_exposure_halves", "1018", "F146E2", "r_de")])

parts = []
parts.append("### inventory.txt (01_inventory.py; public-bucket listing counts + frozen selection)\n" + inventory_txt)
parts.append("### selected_wcs.txt (wcs metadata for the 72 selected exposures only)\n" + wcs_txt)
parts.append("### slim_log.txt (02_build_slim.py; range-read slim build)\n" + slim_log_txt)
parts.append("### load_log.txt\n" + load_log)
parts.append("### summary_numbers.txt\n" + summary_txt)
parts.append("### amplitudes.csv (per prog/group/detector, 4x4 bins n>=20)\n" + amps.to_csv(index=False))
parts.append("### structure_scales.csv\n" + scales.to_csv(index=False))
parts.append("### variogram.csv\n" + pd.read_csv(f"{WORK}/variogram.csv").to_csv(index=False))
parts.append("### controls.csv (C1 exposure halves, C2 bright/faint, per detector)\n" + controls.to_csv(index=False))
parts.append("### controls_pooled.csv (C1-C4 pooled medians, scramble, planted slopes)\n" + pooled.to_csv(index=False))
parts.append("### epoch_compare.csv (C5 1018 epoch map correlations + reference diffs; C6 1006 segment)\n" +
             epoch_compare.to_csv(index=False))
parts.append("### detector_reference.csv\n" + ref.to_csv(index=False))
parts.append(f"### outliers.csv\nexcluded from staging: {len(outliers)} bins pass the frozen gate "
             "(see RULES.md); the full 4x4 bin table is rebuilt by run_all.sh (bins4.csv in the work folder)")
parts.append("### RULES.md (frozen 2026-12-14 before any LMC shape statistic for this task)\n" + rules_txt)
os.makedirs(DEST, exist_ok=True)
with open(f"{DEST}/tables_bundle.txt", "w") as fh:
    fh.write("\n\n".join(parts) + "\n")
for f in ("fig_amplitudes.png", "fig_maps.png"):
    shutil.copy(f"{WORK}/{f}", f"{DEST}/{f}")
os.makedirs(f"{DEST}/code", exist_ok=True)


def q(s):
    return json.dumps(str(s), ensure_ascii=True)


groups = sorted(amps[["prog", "filt"]].drop_duplicates().itertuples(index=False, name=None))
n_cells = int(ref.groupby(["prog", "filt", "det"]).ngroups) if len(ref) else 0
n_prim = int(ref["n_det_total"].sum()) if len(ref) else 0

filter_lines = []
scr_lines = []
for prog, filt in groups:
    g = amps[(amps.prog == prog) & (amps.filt == filt)]
    sf = pooled_val(f"C3_scramble_{prog}_{filt}", "median_A_fwhm_scramble")
    se = pooled_val(f"C3_scramble_{prog}_{filt}", "median_A_e_scramble")
    filter_lines.append(
        f"- **{prog} {filt}** ({len(g)} of 18 detectors reach >=4 bins with n>=20): "
        f"A_fwhm median {g['A_fwhm'].median():.4f} (noise {g['A_fwhm_noise'].median():.4f}, "
        f"signal diagnostic {g['A_fwhm_sig'].median():.4f}, position-scramble median {sf:.4f}); "
        f"A_e median {g['A_e'].median():.4f} (noise {g['A_e_noise'].median():.4f}, "
        f"signal diagnostic {g['A_e_sig'].median():.4f}, scramble median {se:.4f}); "
        f"df range median {g['df_range'].median():.4f}.")
    scr_lines.append(f"{prog} {filt} FWHM real/scramble {g['A_fwhm'].median()/sf if sf and np.isfinite(sf) else float('nan'):.2f}x, "
                     f"ellipticity real/scramble {g['A_e'].median()/se if se and np.isfinite(se) else float('nan'):.2f}x")

scale_lines = []
for _, r in scales.iterrows():
    scale_lines.append(f"{r['prog']} {r['filt']} {r['quantity']}: {r['structure_scale']}"
                       f" (grid {r['grid'] if pd.notna(r['grid']) else '-'}, "
                       f"{int(r['n_dets_qual'])} qualifying detectors)")

c1_lines = "; ".join(f"{p} {f}: r_df={r.r_df:.2f}, r_de={r.r_de:.2f} (n={int(r.nd)})"
                     for (p, f), r in c1g.iterrows()) or "none"
c2_lines = "; ".join(f"{p} {f}: r_df={r.r_df:.2f}, r_de={r.r_de:.2f} (n={int(r.nd)})"
                     for (p, f), r in c2g.iterrows()) or "none"
c6_lines = "; ".join(f"{f}: r_df={r.r_df:.2f}, r_de={r.r_de:.2f} (n={int(r.nd)})"
                     for f, r in c6_byfilt.iterrows()) or "none"

planted = []
for prog, filt in groups:
    planted.append(f"{prog} {filt} df slope {pooled_val('C4_planted', f'slope_df_{prog}_{filt}'):.2f}, "
                   f"de1 {pooled_val('C4_planted', f'slope_de1_{prog}_{filt}'):.2f}, "
                   f"de2 {pooled_val('C4_planted', f'slope_de2_{prog}_{filt}'):.2f}")

med_f_sig = float(amps["A_fwhm_sig"].median()) if len(amps) else float("nan")
med_e_sig = float(amps["A_e_sig"].median()) if len(amps) else float("nan")
med_f_obs = float(amps["A_fwhm"].median()) if len(amps) else float("nan")
med_e_obs = float(amps["A_e"].median()) if len(amps) else float("nan")

claim = (
    "Measurement, not a candidate list. Per-detector spatial maps of the Roman WFI PSF from "
    "Level-4 catalogue shapes (fwhm, semimajor, detector-frame ellipticity vector) for bright "
    "isolated stars (AB 17.5-21.0, S/N>50, neighbour beyond 1 arcsec) in the LMC programs "
    f"1018 and 1006: {n_prim} primary rows from 72 frozen-selected exposures (1018 F146: "
    "12 evenly spaced exposures in each of two epochs, 2026-11-17 and 2026-11-29/30, "
    "12 d apart at rolls about 153.5 and 166 deg; 1006: 3 evenly spaced exposures per "
    "filter-segment for 8 filters x 2 segments = 48 exposures), 18 detectors per group. "
    f"On the frozen 4x4 (1024 px) grid the median relative FWHM variation amplitude across "
    f"detectors is {med_f_obs:.4f} observed ({med_f_sig:.4f} noise-debiased diagnostic) and the "
    f"detector-frame ellipticity-vector variation is {med_e_obs:.4f} observed "
    f"({med_e_sig:.4f} diagnostic), with per-group values and position-scramble comparisons in "
    "the Measured section; the scramble comparison is the binding test where it disagrees with "
    "the analytic noise floor. For 1018 the deviation maps are built separately per epoch and "
    "correlated between epochs (C5), beside within-epoch exposure split-half replication (C1); "
    "for 1006 the two exp-id segments are likewise compared (C6). A planted smooth field is "
    f"recovered through the same binning pipeline. {len(outliers)} bins pass the frozen outlier "
    "gate, so " + ("an outlier table is staged." if len(outliers) else "no outlier table is staged.") +
    " This is the LMC spatial counterpart to the deep-field PSF spatial measurement (PR1368), "
    "which used 1018 only as a 4-exposure pooled testbed with no epoch split; the other "
    "psfspatial entries cover other programs (1061 PR1385, 1007 PR1387, 1043 PR1388, "
    "bulge PR1389, ecliptic PR1390, 1026 PR1381, Kepler PR1377, M13 PR1376); no source is claimed."
)

short_desc = "Per-detector PSF variation maps for LMC programs 1018 (two epochs) and 1006"

front = f"""---
id: {ID}
name: {q('Roman PSF spatial variation in the LMC (programs 1018 and 1006): per-detector FWHM and ellipticity maps, with 1018 epoch stability')}
batch_count: {n_cells}
short_description: {q(short_desc)}
claim: {q(claim)}
claim_type: measurement
status: candidate
kind: psf-spatial-variation-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutouts:
  - src: findings/assets/{ID}/fig_maps.png
    label: {q('Example per-detector variation maps (LMC programs 1018 and 1006). Left: relative FWHM deviation df from the detector median. Right: detector-frame ellipticity-vector deviation magnitude |de|. Rows are 1018 F146 epoch E1, 1018 F146 epoch E2, 1006 F146 and 1006 F213 at 4x4 bins; display detector is the largest-A_fwhm_sig detector in each group (a display choice, not a detection claim). The adjacent E1/E2 rows are the visual epoch comparison.')}
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig_amplitudes.png
  figure_caption: {q('Observed per-detector variation amplitudes (4x4 bins) against the analytic noise-only floor (Monte Carlo, 2000 draws), LMC programs 1018 (F146E1/F146E2) and 1006 (8 filters). Left: relative FWHM amplitude. Right: detector-frame ellipticity-vector amplitude. Colours are filters/groups; X marks are group medians. Detector-groups below the frozen bin-count threshold are absent by design.')}
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018 (LMC stare, F146) two epochs 2026-11-17 and 2026-11-29/30, and program 1006 (LMC, 8 imaging filters); 72 frozen-selected exposures
- Distinct from PR922 roman-commissioning-psf-shape-census-ellipticity (per-star ellipticity census and per-detector locus; no FWHM maps, no smoothness scale, no spatial replication controls)
- Distinct from PR1368 deep-field PSF spatial measurement (1049/1062, with 1018 as a 4-exposure pooled testbed and no epoch split); this entry adds the 1018 epoch-to-epoch comparison and program 1006
- Distinct from the PSF spatial variation measurements on other programs (1061 PR1385, 1007 PR1387, 1043 PR1388, bulge 1054 PR1389, ecliptic 1020/1083 PR1390, 1026 PR1381, Kepler 1087 PR1377, M13 1055 PR1376); this entry is 1018+1006 only
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1018 and 1006 (LMC fields), public products via STScI MAST; Level-4 catalogue products read through the public bucket (range reads, slimmed locally)"
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
  - path: findings/code/{ID}/run_all.sh
    label: "Gated pipeline in order (load gate, inventory and frozen selection, slim build, measurement, figures, entry build)"
  - path: findings/code/{ID}/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/{ID}/01_inventory.py
    label: "Public-bucket L4 catalogue inventory for 1018+1006, frozen evenly-spaced selection, wcs metadata for selected exposures only"
  - path: findings/code/{ID}/02_build_slim.py
    label: "HTTP-range slim build of the frozen columns for the selected exposures (AB 17.0-21.5 keep)"
  - path: findings/code/{ID}/03_measure.py
    label: "Frozen spatial measurement: bin maps, amplitudes with noise Monte Carlo, variograms, controls C1-C6 (incl. 1018 epoch and 1006 segment comparisons), outlier gate"
  - path: findings/code/{ID}/04_figures.py
    label: "Amplitude-vs-noise figure and example detector variation maps (1018 E1/E2 adjacent rows)"
  - path: findings/code/{ID}/05_summary.py
    label: "Tables bundle and this entry, numbers read from the measured tables"
  - path: findings/assets/{ID}/fig_amplitudes.png
    label: "Observed amplitudes vs analytic noise floor, per detector"
  - path: findings/assets/{ID}/fig_maps.png
    label: "Example per-detector FWHM and ellipticity variation maps, incl. 1018 epochs E1/E2"
  - path: findings/assets/{ID}/tables_bundle.txt
    label: "Inventory, selected wcs metadata, slim log, load log, summary numbers, amplitudes, structure scales, variograms, controls, epoch/segment comparisons, detector reference, frozen rules"
  data_inputs: "Public Level-4 direct catalogue products (excluding _p_ pixel tables) for programs 1018 (F146) and 1006 (F062 F087 F106 F129 F146 F158 F184 F213), frozen-selected exposures only, read through the anonymous public bucket by HTTP range (frozen slim columns only); wfi01 _wcs headers for selected exposures for dates/pointings. Frozen rules dated 2026-12-14 in the bundle, written before any LMC shape statistic for this task was computed; estimators copied unchanged from the deep-field PSF spatial measurement."
summary_rows:
- label: "Sample"
  value: {q(f"{n_prim} primary rows; 72 selected exposures (1018 F146 12 per epoch x2; 1006 48 = 8 filters x 2 segments x 3), 18 detectors per group; selected dates: {dates_summary}")}
  dim: "AB 17.5-21.0, S/N>50, neighbour >1 arcsec, not extended, 20 px edge margin; no flag cuts (flag-bit fractions in summary_numbers.txt)"
- label: "Variation amplitudes (4x4, all groups pooled median)"
  value: {q(f"A_fwhm {med_f_obs:.4f} obs, {med_f_sig:.4f} signal diagnostic; A_e {med_e_obs:.4f} obs, {med_e_sig:.4f} signal")}
  dim: "Per-group medians, noise floors and scramble levels are in the Measured section and bundle"
- label: "1018 epoch stability (C5 vs C1)"
  value: {q(f"C5 epoch mapcorr median r_df {c5['r_df']:.2f}, r_de {c5['r_de']:.2f} (n={c5['n_map']}); within-epoch C1 r_df {c1_1018_rdf:.2f}, r_de {c1_1018_rde:.2f}; reference medians: |rel fwhm diff| {c5['rel_fwhm_det_diff_medabs']:.4f}, e_det diff {c5['e_det_diff']:.4f}")}
  dim: "Each epoch map is vs its own detector reference; scramble (C3) is run per epoch group"
- label: "Controls"
  value: {q(f"split-half by exposure and bright/faint correlations per group in Measured; 1006 segment C6 median r_df {c6['r_df']:.2f}, r_de {c6['r_de']:.2f}; planted slopes: {'; '.join(planted)}")}
  dim: "Position scramble (x10) is the binding spatial test; planted field goes through the whole binning pipeline"
- label: "Outlier bins"
  value: {q(f"{len(outliers)} bins pass the frozen outlier gate" + ("; outlier table staged in the bundle" if len(outliers) else "; no outlier table staged"))}
  dim: "Gate combines 5-sigma (analytic) deviations, exposure split-half agreement and bright/faint sign agreement, plus 1018 epoch df-sign agreement"
---

# Roman PSF spatial variation in the LMC (programs 1018 and 1006)

Measurement only. No candidate is claimed. Two LMC programs are measured
with the frozen estimators of the deep-field PSF spatial measurement:
program 1018 (F146 stare; two epochs 12 d apart) and program 1006 (eight
imaging filters in two exp-id segments). For 1018 the headline question is
epoch stability: deviation maps are built separately for epoch E1
(2026-11-17, roll about 153.5 deg) and E2 (2026-11-29/30, roll about
166 deg), in DETECTOR coordinates, and correlated detector by detector
against the within-epoch exposure split-half replication. The deep-field
entry (PR1368) used 1018 only as a 4-exposure pooled testbed with no epoch
split; this entry is the systematic 1018 epoch comparison plus the first
1006 PSF spatial measurement. Only 72 of the 1609 direct exposures in the
two programs are used, by the frozen evenly-spaced selection in the rules
(bundle): this is a sampled measurement with quantified replication, not
a full-census claim.

## What was measured, and on what

Frozen rules were written on 2026-12-14 before any LMC shape statistic
for this task was computed (bundle). The primary star sample is identical
to the sibling psfspatial entries for comparability: AB 17.5-21.0 from
psf_flux, S/N>50, nearest neighbour beyond 1 arcsec, not extended, at
least 20 pixels from a detector edge; no catalogue flag is a cut
(flag-bit fractions for primary rows are in summary_numbers.txt in the
bundle). Inputs are the direct Level-4 catalogues (pixel-table _p_ keys
excluded) for the selected exposures, read by HTTP range and slimmed to
the frozen columns keeping AB 17.0-21.5 rows (inventory, selected-exposure
wcs metadata and slim logs in the bundle). Selected exposures: 1018 F146,
12 evenly spaced per epoch (E1 segment r0101801003, E2 segment
r0101802001; the singleton r0101801004 exposure at a different target is
excluded by the frozen rule); 1006, 3 evenly spaced exposures per
(filter, segment) for F062, F087, F106, F129, F146, F158, F184, F213 in
both exp-id segments. Primary rows: {n_prim}. Selected-exposure dates
(from wcs headers): {dates_summary}.

Per (program, group, detector) a reference is formed from the pooled
primary rows of that group (median fwhm, semimajor, detector-frame
ellipticity median vector; for 1018 the references are per epoch). Maps
are per-bin deviations from that reference on frozen grids: primary 4x4
(1024 px bins), secondary 2x2 and 8x8 (512 px). The headline variation
amplitudes are n-weighted rms map deviations over bins with n>=20:
A_fwhm for relative FWHM deviation df=(fwhm_bin-fwhm_det)/fwhm_det, and A_e
for the detector-frame ellipticity deviation vector de. Noise floors come
from a 2000-draw Monte Carlo of bin medians using analytic MAD-based bin
sigmas; headline amplitudes are not noise-subtracted, and a labelled
diagnostic signal amplitude sqrt(max(A_obs^2-A_noise^2,0)) is reported
beside them. Smoothness uses the semivariogram of each map within a
detector (pooled over detectors of a group), with the structure scale
defined as the lag where rho(h)=1-gamma(h)/gamma(largest) first falls
below 0.5.

## Measured

""" + "\n".join(filter_lines) + f"""

- **Position scramble vs real (C3, x10; binding test).** {"; ".join(scr_lines)}.
  Where a real median amplitude is at its scramble level, no spatial
  detection is claimed for that group/quantity regardless of the analytic
  noise diagnostic; where it is well above scramble, the spatial pattern
  is position-tied rather than a sampling artefact. Per-group scramble
  medians and spreads are in controls_pooled.csv in the bundle. For 1018
  the scramble is run separately per epoch group, so each epoch map must
  separately beat its own scramble before any epoch comparison is read.
- **Structure scales.** {"; ".join(scale_lines) if scale_lines else "none measured"}.
  NOT_MEASURED means fewer than 9 detectors reached 16 usable bins at the
  frozen rule; no coarser grid was substituted after seeing the counts.
- **Split-half by exposure (C1).** Median correlations between odd/even
  exposure-half maps, per group (df / de): {c1_lines}. This is the
  within-group replication baseline: odd/even halves of the same selected
  exposures.
- **Bright/faint split (C2).** Per group (df / de): {c2_lines}. Pooled
  over all detector-groups the bright/faint medians are r_df {c2_med['r_df']:.2f},
  r_de {c2_med['r_de']:.2f} (median |df| bright/faint difference
  {c2_med['madiff_df']:.3f}, against {c1_med['madiff_df']:.3f} for the exposure
  split-half; |de| difference {c2_med['madiff_de']:.3f} against
  {c1_med['madiff_de']:.3f}). Whether the maps transfer across magnitude
  mixes is read from these numbers per group; no magnitude-independent
  correction is claimed beyond what C2 shows.
- **1018 epoch stability (C5).** Between-epoch map correlations (E1 vs E2,
  each epoch vs its own detector reference, bins n>=10 in both): median
  r_df {c5['r_df']:.2f}, r_de {c5['r_de']:.2f} over {c5['n_map']} detectors
  (median |E1-E2| differences: df {c5['madiff_df']:.4f}, de {c5['madiff_de']:.4f}).
  The within-epoch exposure split-half baseline for 1018 is r_df
  {c1_1018_rdf:.2f}, r_de {c1_1018_rde:.2f}: the epoch comparison is to be
  read against that baseline (at the C1 level the deviation patterns
  replicate across the 12 d epoch gap and the ~12 deg roll change in
  detector coordinates; well below it, the maps are epoch-specific).
  Detector reference levels between epochs: median relative fwhm
  difference {c5['rel_fwhm_det_diff']:.4f} (median absolute
  {c5['rel_fwhm_det_diff_medabs']:.4f}), semimajor relative difference
  {c5['rel_semi_det_diff']:.4f} (median absolute
  {c5['rel_semi_det_diff_medabs']:.4f}), ellipticity-vector difference
  {c5['e_det_diff']:.4f}, over {c5['n_ref']} detectors (per-detector table
  in epoch_compare.csv in the bundle).
- **1006 segment reproducibility (C6).** Segment-1 vs segment-2 map
  correlations per filter (df / de): {c6_lines}; pooled median r_df
  {c6['r_df']:.2f}, r_de {c6['r_de']:.2f}. Reference differences between
  segments: median absolute relative fwhm difference
  {c6['rel_fwhm_det_diff_medabs']:.4f}, ellipticity-vector difference
  {c6['e_det_diff']:.4f}.
- **Planted field (C4).** A known field (3% sinusoidal relative FWHM
  pattern; 0.02 ellipticity vector pattern) injected before binning is
  recovered, per group, as: {"; ".join(planted)}. Slopes near 1 with small
  rms mean the binning pipeline does not materially attenuate smooth
  planted fields; slopes far from 1 bound, rather than validate, the maps
  for that group.
- **Outlier bins.** {len(outliers)} 4x4 bins pass the frozen gate (5-sigma
  analytic deviation in both df and de, exposure-half sign/vector agreement,
  bright/faint df sign agreement, and for 1018 epoch df-sign agreement). """ + ("The passing bins are listed in the bundle." if len(outliers) else "No outlier table is staged; the full bin tables are rebuilt by run_all.sh from the public products.") + f"""

## Inferred

Within a detector, the PSF shape deviates from its detector median by the
amplitudes above (per group, in the Measured section). Analyses that model
the PSF per detector for these LMC programs should therefore budget a
position-dependent term of the measured size (or fit it per detector from
the same catalogue shapes, at matched magnitude mix where C2 requires it),
rather than assuming one PSF number per detector. For 1018, whether a
single pooled-epoch correction is defensible is exactly the C5-vs-C1
comparison above; the per-epoch amplitudes and reference levels are
tabled separately so either choice can be costed. For 1006 the pooled
maps are the product, with C6 bounding segment-to-segment transfer.

## Confidence and limits

Confidence rests on the controls reported beside each number: exposure
split-half replication (C1), position-scramble collapse (the binding
test, C3, per epoch for 1018), planted-field recovery through the whole
pipeline (C4), and the epoch/segment comparisons (C5/C6). Catalogue shape
columns only (no pixel re-measurement); bright isolated sample only;
72 selected exposures of 1609 direct exposures in the two programs by the
frozen evenly-spaced rule; 1018 epochs differ in roll by about 12 deg and
are 12 d apart (detector-frame comparison); 1006 mosaic pointings pooled
in detector coordinates; GRISM and _p_ pixel tables excluded;
detector-frame ellipticity is the headline observable (sky-frame medians
are in the rebuilt bin tables); no latent-image test applies because no
source is claimed; known-object checks are not applicable.
"""

with open(f"{DEST}/{ID}.md", "w") as fh:
    fh.write(front)
print("ENTRY_BUILT", os.path.getsize(f"{DEST}/{ID}.md"), "bundle:", os.path.getsize(f"{DEST}/tables_bundle.txt"))
print("batch_count:", n_cells, "short_desc chars:", len(short_desc), "primary rows:", n_prim)
print("dates:", dates_summary)
