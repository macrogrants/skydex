import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd

with open("work/muse_490/results/summary.json") as f:
    S = json.load(f)
def F(x):
    try:
        return float(x)
    except Exception:
        return np.nan
def fmt(x, nd=3):
    v = F(x)
    return "nan" if not np.isfinite(v) else ("%.*g" % (nd, v))
verdict = S["verdict"]
vt = pd.read_csv("work/muse_490/results/variant_table.csv")
def vrow(lab):
    r = vt[vt.label == lab]
    return r.iloc[0] if len(r) else None
def vline(lab, label=None):
    r = vrow(lab)
    if r is None:
        return f"- {label or lab}: not measured"
    return (f"- {label or lab}: integrated excess {float(r.Fexc):.4g} nJy "
            f"({float(r.sig):.2f} sigma, sigma={float(r.sigma_Fexc):.3g}), Rvalid {float(r.Rvalid):.0f} arcsec, "
            f"bg {float(r.bg):.0f} nJy/arcsec2")
pr = S["profile"]
t1 = S["t1"]
det = S["detector"]
visits = S["visits"]
if verdict == "SYSTEMATIC":
    vtitle_word = "systematic, not diffuse intracluster light"
    vsum_word = "fails the frozen confirmation criteria and meets the frozen SYSTEMATIC branch; it is not claimed as diffuse intracluster light and no ICL fraction is claimed."
elif verdict == "CONFIRMED":
    vtitle_word = "confirmed diffuse excess"
    vsum_word = "meets every frozen confirmation criterion; it is a confirmed diffuse excess, and the measured fraction is reported only within the validated radius and masks."
else:
    vtitle_word = "indeterminate diffuse excess"
    vsum_word = "meets no frozen SYSTEMATIC failure but also fails at least one confirmation requirement; the verdict is INDETERMINATE and no ICL fraction is claimed."
title = f"[KLI2012] 490 excess retested: {vtitle_word} (follow-up to PR 784)"
summary = (f"[KLI2012] 490 (COSMOS, z=0.6785) remeasured in all covering visits/filters under frozen "
           f"mask/background/visit/colour/profile tests: verdict {verdict}. Baseline {fmt(S['base_sig'],3)} sigma; "
           f"colour F062-F158 {fmt(S['colour_base'],3)}+-{fmt(S['colour_base_err'],3)} mag; see tables.")
if len(summary) > 280:
    summary = summary[:277].rstrip() + "..."

os.makedirs("skydex/muse_490/kli2012-490-excess-assessment", exist_ok=True)
# tables bundle
parts = []
for name in ["variant_table.csv", "profiles.csv", "offsets.csv", "quadrants.csv", "per_tile.csv", "bright_sources.csv", "detector.csv"]:
    parts.append(f"### {name}\n")
    parts.append(open(f"work/muse_490/results/{name}").read())
    parts.append("\n")
with open("work/muse_490/results/tables.txt", "w") as f:
    f.write("".join(parts))
with open("work/muse_490/results/summary.json") as f:
    sj = f.read()
with open("work/muse_490/results/tables.txt", "a") as f:
    f.write("\n### summary.json\n" + sj + "\n")

major_lines = "\n".join(vline(l) for l in
    ["f158_primary_base", "f158_mask_small0.6", "f158_mask_large1.5", "f158_mask_bright2x",
     "f158_bright_excl60", "f158_bg320-600", "f158_bg400-600", "f158_bg450-650",
     "f062_primary_base", "f062_mask_large1.5"])
visit_lines = "\n".join(
    f"- {v['label']}: Fexc {fmt(v['Fexc'],4)} nJy ({fmt(v['sig'],2)} sigma), Rvalid {fmt(v['Rvalid'],3)} arcsec, "
    f"valid-disk area {fmt(v['disk_cov06'],2)}, adequate={v['adequate']}, tiles {v['ntile']}" for v in visits)
q4 = S["quadrants"]
qlines = "\n".join(f"- quadrant {i} ({lab}): flux {fmt(q['flux'],3)} nJy, valid area fraction {fmt(q['valid_frac'],2)}, "
                   f"share of positive flux {fmt(q['share_positive'],2)}"
                   for i, (lab, q) in enumerate(zip(["NE", "SE", "SW", "NW"], q4)))
epoch_lines = "\n".join(f"- {e['filt']} epoch {e['epoch']}: mean of {e['n_tokens']} token Fexc = {fmt(e['mean_Fexc'],4)} nJy (tokens: {e['Fs']})" for e in S["epoch"])
_pt = pd.read_csv("work/muse_490/results/per_tile.csv")
def _ptstats(filt):
    f = _pt[(_pt.filt == filt) & (_pt.n_inner > 1000)]
    return f.med_inner.min(), f.med_inner.max(), f.excess_mean.min(), f.excess_mean.max()
pt158_min, pt158_max, pt158_exmin, pt158_exmax = _ptstats("f158")
pt62_min, pt62_max, pt62_exmin, pt62_exmax = _ptstats("f062")
_v002 = vrow("f158_visit_02002001002002")
visit002_F = float(_v002.Fexc) if _v002 is not None else np.nan

md = f"""---
parent: roman-commissioning-icl-search-limits
id: kli2012-490-excess-assessment
title: "{title}"
kind: follow-up
author: "@pmcao, Anna Cao, Alex Cao"
date: "2026-12-12"
summary: "{summary}"
coords:
  ra_deg: 149.9705
  dec_deg: 2.4658
evidence:
  - label: Verdict (frozen criteria)
    value: "{verdict} - {vsum_word}"
  - label: Baseline reproduction (F158, <290 arcsec)
    value: "Fexc {fmt(S['base_Fexc'],4)} +- {fmt(S['base_sigma'],3)} nJy = {fmt(S['base_sig'],3)} sigma; Rvalid {fmt(S['base_Rvalid'],3)} arcsec; bg {fmt(S['base_bg'],4)} nJy/arcsec2"
  - label: Excess colour F062-F158
    value: "{fmt(S['colour_base'],3)} +- {fmt(S['colour_base_err'],3)} mag (base masks); {fmt(S['colour_large'],3)} +- {fmt(S['colour_large_err'],3)} mag (large masks); frozen old-stellar lower bound +0.7 mag, pass threshold +0.2 mag"
  - label: Profile shape
    value: "exp-vs-flat dBIC {fmt(pr['dBIC'],3)} (dChi2 {fmt(pr['dChi2'],3)}), best h {fmt(pr['h_best'],3)} arcsec, inner/outer ratio {fmt(pr['ratio_io'],3)}"
  - label: Many-offset tail
    value: "{t1['n_ge_F490']} of {t1['n_far_valid']} valid far offsets reach the 490 Fexc (fraction {fmt(S['t1_frac_ge_F490'],3)}); {t1['n_ge_6sig']} reach 6 sigma_490"
  - label: Per-visit (F158 adequate visits)
    value: "{S['n_adequate_f158']} adequate F158 visit mosaics; visit_ok={S['visit_ok']}, any adequate visit Fexc<=0: {S['visit_le0']}"
images:
  figure: findings/followups/roman-commissioning-icl-search-limits/assets/kli2012-490-excess-assessment/kli2012-490-tests.png
  figure_caption: "(a) F158 and F062 excess profiles with ring-control errors, best exponential and flat mean. (b) F158 quadrant fluxes within 290 arcsec. (c) Tile-pixel (detector-coordinate) stack: per-tile median-subtracted surface brightness binned 5x5 over tile pixels, averaged over primary F158 tiles."
  fov_arcsec: 580
  scale_label: 290 arcsec radius
reproduce:
  command: "sh code/muse_490/run_all.sh"
  files:
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/01_inventory.py
      label: Tile/visit inventory for program 1049 around 490 (headers only for geometry)
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/02_build.py
      label: Range-fetched L3 superpixel builder (4 mask variants per tile, cached by key)
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/03_analyse.py
      label: Frozen tests T1-T9 and verdict evaluation
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/04_figs.py
      label: Figure builder
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/05_make_entry.py
      label: This entry and the tables bundle
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/a490_lib.py
      label: WCS, masking, pooled-mosaic and profile machinery (adapted from muse_icl)
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/l3io.py
      label: HTTP range reader for public L3 coadds
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/RULES.md
      label: Dated frozen rules written before any new pixel measurement, with disclosure of the wave-3 result
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/tables.txt
      label: Variant table, profiles, offsets, quadrants, per-tile, bright-source and detector tables plus summary.json
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/run_all.sh
      label: Command order to rebuild every table from the public bucket products
  data_inputs: "Public Roman bucket L3 coadds (program 1049, F062+F158, range-fetched, caches deleted after use); wave-1 merged/sample2 L4 catalogues (work/muse_clusters, read-only); SIMBAD Harvard mirror (name+cone, control Abell 3128); Skydex index aa978173"
---

## Parent and scope

This note follows up the single passing cluster in
`roman-commissioning-icl-search-limits` (PR 784): [KLI2012] 490 in COSMOS
(program 1049), RA 149.9705, Dec +2.4658, which passed all four wave-3
frozen criteria (6.06 sigma integrated, fraction 0.53 within 290 arcsec,
3/4 quadrants positive, F062 positive) but was not claimed because its
profile was flat, two quadrants carried most flux, and its excess colour
was blue (about -0.7 mag). The rules for this follow-up (tests T1-T9 and
the CONFIRMED / SYSTEMATIC / INDETERMINATE verdict criteria) were written
to a dated file before any new pixel was measured; the wave-3 numbers
above are disclosed there. This entry reports only the verdict those
frozen criteria select on the new measurements. No ICL fraction is
claimed unless the CONFIRMED branch is reached, and it is not reached in
the verdict below unless stated otherwise.

## Identity, redshift, index

SIMBAD (Harvard mirror, 2026-12-12, generic client; name path validated
by the Abell 3128 control, which returns ACO 3128 at z=0.0594): [KLI2012]
490 is a galaxy cluster (ClG) at ICRS 09 59 55.8 +02 28 00 with
z = 0.6785 (2012ApJ...753..121K). At that redshift F062 probes rest
~0.37 um and F158 rest ~0.94 um, so an old population should be red
between them (frozen expectation +1.0 to +2.2 mag, conservative lower
bound +0.7 mag; pass threshold +0.2 mag). NED was not checked (the TAP
endpoint tried returned HTTP 404 on 2026-12-12; recorded as not checked,
no NED fact used). Skydex index aa978173: match.py at this centre within
120 arcsec returns only unrelated table rows (lens-candidate and
quasar-pair tables); no prior entry at this centre other than PR 784.
Program 1049 L3 contains only F062 and F158 coadds (no F106), in four
visit tokens per filter; all covering visits were inventoried from
headers and rebuilt (153 unique tiles built, caches deleted after use).

## Variant table (integrated excess within 290 arcsec unless Rvalid differs)

{major_lines}

The bright_excl60 row is the all-bin (0-290 arcsec) integral defined in
RULES amendment A1 (the contiguous-valid-bin integral truncates at
15 arcsec under this exclusion because per-bin coverage falls below 0.6;
per-bin excesses and coverages are in the attached profiles table).
Per-visit profiles are likewise in the attached profiles table.

Per-visit mosaics (each visit token separately, base mask/background):

{visit_lines}

Epoch-pooled means (mean of token integrated excesses within each epoch prefix):

{epoch_lines}

## Frozen tests

### T1 Many-offset null tail
48 far offset centres (rings at 650 and 800 arcsec every 30 degrees, plus
720 arcsec every 15 degrees; 8 ring controls at 360 arcsec reported in
the tables) were measured with the identical estimator in the primary
F158 mosaic. Valid far offsets (disk coverage >=0.6): {t1['n_far_valid']}
of {t1['n_far_total']}. Offsets reaching the 490 integrated excess:
{t1['n_ge_F490']} (fraction {fmt(S['t1_frac_ge_F490'],3)}); reaching
6 x sigma_490: {t1['n_ge_6sig']}; reaching 3 x sigma_490: {t1['n_ge_3sig']}.
Offset distribution median {fmt(t1['median_F'],4)} nJy, 95th percentile
{fmt(t1['p95_F'],4)} nJy, maximum {fmt(t1['max_F'],4)} nJy, against the
490 value {fmt(S['base_Fexc'],4)} nJy. Full per-centre values are in the
attached offsets table.

### T2 Quadrants and sectors, and T9 bright stars
{qlines}

The nearest merged-catalogue m158<17 source to 490 is {fmt(S['nearest_m17_arcsec'],3)} arcsec
away (recomputed; wave-3 value 64.2 arcsec). All m158<19 sources within
600 arcsec, with distances and position angles, are in the attached
bright-source table; compare their position angles with the dominant
quadrant/sector above and with the bright_excl60 variant in the table
(excluding 60 arcsec around every m<17 source). Diffraction spikes are
not modelled beyond these mask/exclusion variants (stated limitation).

### T5 Per-tile decomposition
Per-tile inner-vs-annulus surface brightnesses for every primary tile
contributing within 290 arcsec (filter, visit token, counts, medians and
means) are in the attached per-tile table. A detector/tile background
offset would appear as the excess carried by one or two tiles; a sky
signal should appear in the tiles of every covering visit (see the
per-visit table above). Tile pedestal levels are the diagnostic here:
the F158 primary tiles contributing >1000 inner superpixels have median
inner surface brightnesses spanning {fmt(pt158_min,4)} to
{fmt(pt158_max,4)} nJy/arcsec2, while their own inner-minus-annulus
excesses (each tile against its own 320-450 arcsec portion) span only
{fmt(pt158_exmin,3)} to {fmt(pt158_exmax,3)} nJy/arcsec2; the F062
contributing tiles span {fmt(pt62_min,4)} to {fmt(pt62_max,4)} in median
level with internal excesses {fmt(pt62_exmin,3)} to
{fmt(pt62_exmax,3)} nJy/arcsec2. A mosaic-wide annulus background
therefore compares inner-disk superpixels drawn disproportionately from
high-pedestal tiles against an annulus drawn from the full pedestal
mixture, producing a flat apparent excess present in neither tile
individually. The single adequate F158 visit mosaic
(02002001002002) shows the same structure internally: inner bins
positive and falling to negative at 180-290 arcsec, integrated
{fmt(visit002_F,3)} nJy, because its centre tiles are its
high-pedestal tiles.

### T6 Colour
F062 integrated excess {fmt(S['F062_base'],4)} nJy ({fmt(S['F062_sig'],2)} sigma) and
F158 {fmt(S['F158_base'],4)} nJy ({fmt(S['F158_sig'],2)} sigma), giving
F062-F158 = {fmt(S['colour_base'],3)} +- {fmt(S['colour_base_err'],3)} mag (base masks) and
{fmt(S['colour_large'],3)} +- {fmt(S['colour_large_err'],3)} mag (large masks).
Frozen pass threshold: colour >= +0.2 mag (no more than 0.5 mag bluer
than the conservative +0.7 mag old-population lower bound at z=0.6785).
Colour pass = {S['colour_pass']}, fail = {S['colour_fail']}.

### T7 Profile shape
Exponential-vs-flat fits to the nine baseline F158 excess bins (errors
from the eight ring controls): flat chi2 {fmt(pr['chi_flat'],3)}, best
exponential chi2 {fmt(pr['chi_exp'],3)} with scale length
h = {fmt(pr['h_best'],3)} arcsec; dChi2 {fmt(pr['dChi2'],3)},
dBIC {fmt(pr['dBIC'],3)} (positive favours the exponential). Mean excess
0-50 arcsec {fmt(pr['inner'],3)} vs 180-290 arcsec {fmt(pr['outer'],3)}
nJy/arcsec2, ratio {fmt(pr['ratio_io'],3)}. Frozen concentrated-profile
pass requires dBIC > 6, h < 150 arcsec and ratio > 2; flat-preferred fail
is dBIC < -6, h >= 250 arcsec or ratio < 1.5. Profile pass =
{pr['prof_pass']}, fail = {pr['prof_fail']}.

### T8 Detector-coordinate stacking
Per-tile median-subtracted surface brightness stacked in tile-pixel
coordinates (5x5 bins, primary F158): stacked bin range
{fmt(det['stack_min'],3)} to {fmt(det['stack_max'],3)} nJy/arcsec2
(contrast {fmt(det['stack_contrast'],3)}). For superpixels within
290 arcsec of 490, the five detector bins carrying the most
(SB - background) flux hold a fraction {fmt(det['inner_top5_flux_share'],3)}
of the summed inner flux over an area fraction
{fmt(det['inner_top5_area_frac'],3)} of inner superpixels (uniform would
be equal), and the correlation across the 25 bins between the stack and
the inner means is {fmt(det['corr_stack_inner'],3)}. A flat/scattered
signal anchored to tile/detector coordinates would show as a large stack
contrast with the inner flux concentrated in the high stack bins; the
numbers above are the frozen quantitative test (the full 5x5 tables are
attached). Wave-3 latent note: these are L3 coadds over multiple visits
per tile, not single exposures; no point source is claimed, so the
predecessor-exposure latent test does not apply (same scope as PR 784).

## Verdict

Frozen criteria (RULES.md): CONFIRMED requires baseline >3 sigma, every
mask/background variant >2.5 sigma and positive, every adequate F158
visit >2 sigma and positive (at least two adequate), <2.5% of far offsets
reaching the 490 value, colour pass, profile pass, and >=3/4 quadrants
positive. SYSTEMATIC requires any major variant <=0, or >=2 variants
below 2.5 sigma, or an adequate visit <=0, or colour fail, or
profile-flat fail, or >=10% of far offsets reaching the 490 value.
Measured against those criteria: major variants <=0: {S['n_major_le0']},
below 2.5 sigma: {S['n_major_lt25']}; adequate F158 visits:
{S['n_adequate_f158']}, visit_ok={S['visit_ok']}, adequate-visit-zero={S['visit_le0']};
far-offset fraction {fmt(S['t1_frac_ge_F490'],3)}; colour pass/fail =
{S['colour_pass']}/{S['colour_fail']}; profile pass/fail =
{pr['prof_pass']}/{pr['prof_fail']}; positive quadrants {S['nqpos']}/4.
**Verdict: {verdict}.** {vsum_word}

## What was not checked

- NED (endpoint 404 on the path tried; recorded not checked above).
- F106: program 1049 has no F106 L3 coadds (inventory from the bucket key
  index), so no F106 colour test exists for this target.
- Diffraction-spike geometry beyond the bright2x and 60-arcsec exclusion
  variants; faint-galaxy halo leakage beyond the large-mask variant is
  bounded only by the offset controls.
- Native-pixel injections were not redone here (the wave-3 superpixel
  injection recovery, median ~1.5, is referenced in PR 784); sensitivity
  here is the measured offset/ring-control scatter.
- The two small-epoch visit tokens in F158 (01001001002001/2) cover 490
  with only 1-3 tiles within 800 arcsec and are inadequate mosaics; they
  are reported with coverage, not dropped silently.

## Reproduce

`run_all.sh` in the attached code bundle lists the commands in order:
inventory (headers only), tile building (range-fetched L3 data blocks,
superpixel caches deleted after analysis), frozen tests T1-T9, figure,
and this entry. Retained footprint in the working folder is the tables
bundle and logs only (caches removed).

Credit: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products". Observed_by: Nancy Grace Roman Space Telescope WFI, commissioning program 1049 (COSMOS); data processed and served by the Roman Science Operations Center at STScI (MAST); cluster identity/redshift from SIMBAD via the Harvard mirror.
"""
out = "skydex/muse_490/kli2012-490-excess-assessment/kli2012-490-excess-assessment.md"
with open(out, "w") as f:
    f.write(md)
print("wrote", out, len(md), "summary chars", len(summary), "verdict", verdict)
