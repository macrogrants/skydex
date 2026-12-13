import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import pandas as pd, numpy as np, shutil
ROOT="."; OUT=f"{ROOT}/work/muse_bddvar/results"; FIG=f"{ROOT}/work/muse_bddvar/figs"
ID="roman-pfac-bd-candidate-variability-search-limits"
S=f"{ROOT}/skydex/muse_bddvar/{ID}"; os.makedirs(S,exist_ok=True)
bd=pd.read_csv(f"{OUT}/bd_candidates.csv"); res=pd.read_csv(f"{OUT}/screen_all.csv"); vet=pd.read_csv(f"{OUT}/vet_bd_ctl.csv")
inj=pd.read_csv(f"{OUT}/injections_subset.csv")
res2=res.rename(columns={"n":"n_res","ndate":"ndate_res"})
m=bd.merge(res2,on="rid",how="left").merge(vet[["rid","p_scramble","n_wild_cells","wild_cells","perfilter_agree"]],on="rid",how="left")
perobj=[]
for r in m.sort_values("c087_184",ascending=False).itertuples():
    verdict="NO_PASS (single wild cell 2026-12-06/F087, see text)" if r.rid==72523 else "NO_PASS"
    perobj.append(f"- rid {r.rid} ({r.ra:.5f}, {r.dec:.5f}): F158 {r.m_f158:.2f}, F087-F184 {r.c087_184:.2f}, F087-F106 {r.c087_106:.2f}; n={r.n}, {r.ndate} dates; LS P={r.P_best:.3g} d, power={r.power:.3f}, A={r.amp:.3f}, scramble p={r.p_scramble:.3f}; {verdict}.")
perobj_txt="\n".join(perobj)
entry=f"""---
id: {ID}
name: 'Roman commissioning images: variability search of colour-selected brown-dwarf candidates in the PFAC deep field (program 1084), and its limits'
short_description: 'No variable among 12 very-red PFAC point-source candidates (0/12 vs 0/40 controls); limits stated'
claim: 'A frozen colour box was applied to the 2,649 searchable bright point sources of the PFAC deep-field (program 1084) periodic-variable sample (deepvar): F087-F184 >= 1.50 mag and F087-F106 >= 0.80 mag, all five master fluxes positive, an adjacent-band smoothness cut (<2.0 mag steps), and deepvar-searchable coverage. Twelve stars pass (F158 AB 17.9-21.9, median 21.5; 48-190 points over 7-12 dates, 250 exposures 2026-10-01 to 2026-12-07). These are brown-dwarf candidates by colours only: late-M, L and T dwarfs, reddened stars and red galaxies are degenerate in these five bands and no spectral type or BD nature is claimed beyond the colours. The identical deepvar Lomb-Scargle screen (power >= 0.30, Baluev FAP <= 1e-4, semi-amplitude >= 0.15, amplitude significance >= 6; 0.15-30 d grid; deepvar ensemble-offset corrections and per-filter jitter reused exactly) was applied to the 12 candidates and to 40 non-BD red-shoulder controls (1.00 <= F087-F184 < 1.50, F087-F106 >= 0.60). No candidate and no control passes: candidate semi-amplitudes are 0.008-0.056 (maximum power 0.38) against 0.005-0.029 for controls (maximum power 0.46), and 2,400 within-filter scrambles of the candidate curves and 200 control scrambles also give zero passes. A secondary per-filter epoch test flags only rid 72523 in F087, driven by a single wild date-filter cell (2026-12-06 F087 at -0.78, n=3; every other cell within 0.05 of zero), the same cell family flagged in the deepvar diagnostics. Injected sinusoids of semi-amplitude 0.20-0.40 are recovered by the identical screen in 12/12 candidate-curve trials at 0.5, 3.5 and 20 d, so the null result excludes periodic variables at that amplitude only at the <25 per cent level (95 per cent) within this 12-star colour sample; eclipse sensitivity is poor (25 per cent pass at depth 0.5, never at the correct period) and no eclipsing limit is claimed. This search is distinct from ucdvar (PR 743, pm/ucd list targets in other fields), muse_browndwarfvar (PR 943, within-visit pairs of pm UCD rows) and the published PFAC T-dwarf candidate list (prism width selection; no candidate here matches it within 2 arcsec).'
claim_type: null-result
status: candidate
kind: bd-candidate-variability-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/locus_colours.png
    label: 'Colour locus of the 2,649-star deepvar sample. Red points are the 12 frozen-box BD candidates; blue points are the 40 red-shoulder controls; the cross (off scale at F087-F184=4.61, F087-F106=4.53) is rid 61772, the known wild-cell artefact excluded by the smoothness clause.'
  - src: findings/assets/{ID}/screen_plane.png
    label: 'Frozen Lomb-Scargle screen plane. Red dashed lines are the cuts (power 0.30, semi-amplitude 0.15). No BD candidate (red) or control (blue) passes both; the black point at power 0.05 is rid 61772.'
  - src: findings/assets/{ID}/diagnostics.png
    label: 'Left: rid 72523, the only BD candidate with a secondary epoch flag, shown per (date, filter) median deviation: a single wild cell (2026-12-06 F087, -0.78, n=3) with all other cells flat. Right: rid 100020, the highest-power BD candidate (0.38), folded at its best period: amplitude 0.014 and no coherent waveform.'
  - src: findings/assets/{ID}/injection_recovery.png
    label: 'Subset injections into the real candidate (red, 12 curves) and control (blue, 40 curves) sampling: sinusoids pass at 0 per cent for 10 per cent semi-amplitude (frozen cut) and ~100 per cent at 20-40 per cent; box eclipses are recovered poorly and never at the correct period.'
  crosshair: false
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
- Roman WFI program 1084 (PFAC deep field)
summary_rows:
- label: BD candidates searched (frozen box)
  value: 12 of 2,649 deepvar-searchable stars
  dim: 'F087-F184 >= 1.50 and F087-F106 >= 0.80, smoothness <2.0 mag adjacent steps, positive fluxes, searchable; 48-190 points, 7-12 dates each'
- label: Controls
  value: '40 red-shoulder stars (1.00 <= F087-F184 < 1.50, F087-F106 >= 0.60, searchable)'
  dim: 'Same screen and scrambles; not magnitude-matched star-by-star (control median F158 20.4 vs candidate 21.5)'
- label: Screen passers
  value: 'BD 0/12; controls 0/40; scrambles 0/2,400 (BD) and 0/200 (controls)'
  dim: 'Candidate amplitudes 0.008-0.056; rid 72523 secondary epoch flag is one wild F087 cell (n=3)'
- label: Claim-ready variables
  value: 0
  dim: 'No primary passer, so pixel and latent triggers did not fire (see Evidence)'
- label: Injection recovery (subset)
  value: 'Sine A=0.20/0.40: 12/12 BD trials at P=0.5/3.5/20 d; A=0.10: 0% (frozen cut); eclipse depth 0.5: 25% BD, never correct period'
  dim: 'Deepvar 150-star injections (98.7-100% at A>=0.20) reused as reference; zero overlap with this box by rid'
- label: 95% limit (scoped)
  value: 'Periodic fraction at A>=0.20 among the 12 colour candidates <25%'
  dim: '0 events / (12 x 1.00 recovery); weak by construction (small colour sample); no eclipse limit claimed'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure Level-4 catalogues and light curves reused read-only from the deepvar sample in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No variable among 12 colour-selected BD candidates; sensitive only to >=20% periodic amplitudes, limit <25% of the colour sample
  plot:
    mode: line
    x_label: Injected sine semi-amplitude (fraction)
    y_label: Fraction passing frozen screen (BD candidate curves)
    y_ref: 0.5
    series:
    - label: "Subset sine injections, BD curves (P pooled 0.5/3.5/20 d)"
      color: "#d23b2e"
      points:
      - [0.1, 0.0, 0.0]
      - [0.2, 1.0, 0.0]
      - [0.4, 1.0, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the selection, screen, scrambles, injections and tables from the read-only deepvar light curves.'
  data_inputs: 'Read-only deepvar Level-4 light curves, sample, ensemble offsets and jitter in this repository (program 1084 p1084_p00 aggregation); Skydex index in this repository'
---

## Evidence

Rules were frozen in a dated file (work/muse_bddvar/RULES.md, 2026-12-13 02:06 UTC) before any variability statistic was computed on the colour-selected subset; the disclosed locus stage inspected only master colours, detection counts and deepvar coverage counts. Locus: the deepvar sample (2,656 stars, 2,649 searchable) has median F087-F184 = 0.50 mag (95th percentile 0.86, 99th 1.26, 99.5th 1.53) and median F087-F106 near 0.3 mag; only 19 stars reach F087-F106 >= 1.0. Template justification (ucd preregistered SpeX colours): M5-M9 dwarfs have F087-F106 = 0.82-1.18, L0-L9 1.25-1.49, T0+ >= 1.57, so the frozen box (F087-F184 >= 1.50, about the 99.5th percentile, plus F087-F106 >= 0.80) isolates the very-red tail without claiming a spectral type. Selection counts: 17 stars pass F087-F184 >= 1.50; 13 also pass F087-F106 >= 0.80; the smoothness clause removes exactly one, rid 61772 (adjacent jump 4.53 mag; the known deepvar wild-cell artefact, also in the deepvar amp>=0.15 diagnostic three), leaving 12 candidates. Light curves, ensemble-offset corrections (5 of 60 cells >= 2 per cent, worst -5.7 per cent) and per-filter jitter (1.26-1.66 per cent) are deepvar's exactly; the screen was recomputed and matches deepvar ls_all.csv to machine precision (max power difference 1.3e-15, zero pass mismatches). The OTHER_BAD_PIXEL bit-30 fraction over the 53 searched curves is 21.6 per cent and bit 0 is 0.0 per cent (measured, not cut).

## Measured

Per-candidate results (i-band colours from master median fluxes; all 12 NO_PASS):
{perobj_txt}
- **rid 72523** is the only candidate with a secondary per-filter epoch flag (F087 epoch chi-square huge, epoch amplitude fraction 0.75), but it is a single wild date-filter cell: 2026-12-06/F087 median -0.78 over n=3 points, while the other F087 date (2026-10-14, n=12) sits at +0.00 and every F129/F158/F184 cell is within 0.01. A latent cannot produce a -78 per cent cell (latents add flux), and the same 2026-12-06/F087 cell is wild (-0.88) for rid 61772; under the frozen rules this is a catalogue cell artefact, not variability, and it has no replication in any other filter or date.
- **Controls.** The 40 red-shoulder controls give 0 screen passes (amplitudes 0.005-0.029, maximum power 0.46), so the frozen ensemble rule (<1 per cent) is satisfied but also unneeded: nothing passes anywhere, matching deepvar's full-sample 0/2,649. Control scrambles (5 per star, 200 trials) give 0 passes (max power 0.298); candidate scrambles (200 per star, 2,400 trials) give 0 passes (max power 0.417, still at amplitudes <= 0.061). No candidate shows per-filter period agreement with replication and split-half agreement at a common period with A >= 0.10 (vet table in the bundle); the highest-power candidate, rid 100020 (power 0.38, A=0.014), folds to a flat scatter, and split halves prefer ~1.5 d, not the combined 7.83 d.
- **Pixel and latent triggers.** No primary passer exists and no BD candidate passes the secondary diagnostic in >=2 filters (rid 72523 passes in F087 only; the excluded artefact rid 61772 would pass in two and is not a candidate), so under the frozen deepvar rules the pixel spot-check trigger did not fire and no L2 exposures were downloaded for this search. For the single-visit-set concern the numbers are: all candidates have AB(F158) >= 17.9 by the deepvar sample cut, so self-latents (about 1.2e-4 of predecessor flux) are negligible for the measured deviations, and the one wild cell that drives any flag is a flux deficit, which a latent cannot cause. No claim rests on a single visit.
- **Dedupe and catalogue checks (2026-12-13).** Against deepvar diagnostics: rid 61772 is the box-adjacent artefact (deepvar vet list and pfaceclipse PR 849 wild-cell object); no other candidate is in the deepvar 11-star vet list; rid 18560 and rid 72628 (the other deepvar amp>=0.15 stars) are not in the colour box. Skydex index (code/skydex/match.py, 10 arcsec cones, 2026-12-13): no candidate matches any finding within 2 arcsec; the only matches within 10 arcsec are neighbouring table rows -- rid 145940 at 7.4 arcsec from a TDE-search table row, and rid 72523 at 4.8 and 8.7 arcsec from two rows of the published roman-pfac-t-dwarf-candidates prism table (distinct neighbouring sources, not the same objects). Gaia, SIMBAD and VSX: not checked for any candidate. No on-disk bycatch table covers PFAC (deepvar verified the bulge/LMC/M13 VSX tables contain zero rows in the PFAC box), no candidate triggered a live catalogue check under the frozen rules, and this search makes no live query without a passer; "not checked" is recorded rather than queried. Nothing has been sent to VSX or any other index.

## Inferred

Subset injections (signal into flattened candidate/control curves at the real times and errors, seed 20261212): sinusoids of semi-amplitude 0.20 and 0.40 pass the frozen screen in 12/12 BD trials and 40/40 (0.5, 3.5 d) or 39/40 (20 d) control trials at each period; semi-amplitude 0.10 passes in 0 trials everywhere (the frozen A>=0.15 cut) although the correct period is recovered in 100 per cent of BD trials. Box eclipses (duty 0.05, P=3.5 d) pass in 0/12 BD trials at depth 0.30 and 3/12 at depth 0.50, never at the correct period, so eclipse sensitivity on these curves is poor and no limit is claimed. With zero events in 12 candidates at unit recovery for sine A>=0.20, the 95 per cent upper limit on the fraction of such variables inside this colour box is 3.0/12 = 25 per cent; that is a deliberately weak, scoped statement (the box is small because the field sample is small), and it does not extend to the full PFAC BD population, to amplitudes below 0.20, or to periods outside the deepvar grid. Deepvar's own 150-star injections (sine A>=0.20 recovery 98.7-100 per cent) are reused as the screen-efficiency reference and agree with the subset injections; their rid sets have zero overlap with this box. The few-per-cent, hour-scale rotational modulation typical of brown dwarfs lies below this screen by construction and is not constrained here.

## Confidence

High confidence in the zero claim-ready verdict for this colour sample at the frozen amplitude cut: it rests on the screen, 2,600 scrambles, 40 colour-adjacent controls, split-half/per-filter vetting, and machine-precision agreement with the independent deepvar ls_all table. Confidence in the colour selection itself is low by design and is stated as such: the 12 candidates are the red tail of a 2,649-star sample that is itself cut at AB(F158) <= 22, so genuinely faint or F087-undetected T/Y dwarfs outside the deepvar sample are not covered, and several candidates are simply faint red stars or galaxies. The wild-cell failure mode (rid 72523, rid 61772) is the dominant systematics lesson inherited from deepvar: a single date-filter cell can fake a large epoch amplitude in one filter, which is why the frozen rules require cross-filter or split-half replication.

## Left out

- Brown dwarfs outside the deepvar sample: objects fainter than AB(F158)=22, brighter than 17 (saturated), extended-flagged, non-isolated, or failing deepvar coverage were never in the parent sample; the 195 additional program-1084 exposures not in the cached deepvar set (mostly F158/F184) are likewise out of scope, as in deepvar.
- The published PFAC T-dwarf candidates (roman-pfac-t-dwarf-candidates, prism width selection in program 1088) and the pm/ucd list-based UCD samples (ucdvar PR 743; muse_browndwarfvar PR 943): different selections and fields/populations; only the 10 arcsec Skydex dedupe above is claimed.
- Amplitudes below the frozen 0.15 screen cut, eclipsing systems (poor LS sensitivity, stated), aperiodic single-epoch events, and proper-motion or parallax confirmation of BD nature: all out of scope. No spectral type, distance or membership is inferred.
- Gaia DR3, SIMBAD and VSX: not checked (no passer triggered them; no covering bycatch table; see Evidence). Pixel spot-checks: not run (trigger did not fire); no source is claimed from pixels.

## Open questions

- Are any of the 12 colour candidates genuine late-M/L/T dwarfs? Colours in five Roman bands cannot settle that; a sixth band (F213), proper motion over the deepvar baseline, or spectroscopy would. The two brightest leverage points are rid 140585 (F158 19.46, colours 1.88/1.29) and rid 78422 (F158 18.96), where follow-up photometry would be cheapest.
- Would a lower amplitude cut (A>=0.05) with the measured jitter separate true few-per-cent BD rotation from the wild-cell and alias systematics seen here (e.g. rid 100020 power 0.38 at A=0.014)? The scrambles in the bundle show the false-alarm floor; a future search would need a fresh frozen rule, not a loosened cut on this sample.
- Does the 2026-12-06/F087 wild cell (rid 72523 -0.78 n=3; rid 61772 -0.88 n=3; field ensemble -5.7 per cent that cell) have a detector-level cause in that one exposure set? A pixel-level look at those exposures was out of scope here because no claim rests on them.

## Reproduce

The attached code bundle contains the frozen dated rules, the locus and selection script, the deepvar-exact screen with scrambles and subset injections, the vetting/dedupe script, the figure and summary script, and this entry generator; run_all.sh lists the steps in order. Every number in the entry is in the attached tables bundle, including per-candidate colours, screen results, vetting, injections, and the Skydex match table. Light curves, offsets and jitter are reused read-only from deepvar in this repository and are not re-downloaded.
"""
open(f"{S}/{ID}.md","w").write(entry)
for f in ["locus_colours","screen_plane","diagnostics","injection_recovery"]:
    shutil.copy(f"{FIG}/{f}.png",f"{S}/{f}.png")
# tables bundle
parts=[]
def add(name,path):
    try: txt=open(path).read()
    except Exception: txt=open(path,encoding="utf-8",errors="replace").read()
    parts.append(f"### {name}\n{txt}\n")
for name,fn in [("selection_log.txt","selection_log.txt"),("bd_candidates.csv","bd_candidates.csv"),("controls.csv","controls.csv"),("box_adjacent.csv","box_adjacent.csv"),("screen_all.csv","screen_all.csv"),("vet_bd.csv","vet_bd_ctl.csv"),("scrambles_summary+injections_subset.csv","injections_subset.csv"),("skydex_match_bd.csv","skydex_match_bd.csv"),("summary.txt","summary.txt")]:
    add(name,f"{OUT}/{fn}")
# scrambles full is large-ish but <500KB? check size; include summary counts only if large
import os as _os
scr_sz=_os.path.getsize(f"{OUT}/scrambles.csv")
parts.append(f"### scrambles.csv (2600 trials, {scr_sz} bytes; full file in work/muse_bddvar/results in the private repo)\n" + (open(f"{OUT}/scrambles.csv").read() if scr_sz<400000 else "omitted from bundle for size; per-star scramble p-values are in vet_bd.csv and the screen script rebuilds the full table.\n"))
open(f"{S}/tables.txt","w").write("\n".join(parts))
print(f"entry {len(entry)} chars; tables {sum(len(p) for p in parts)} chars; scrambles {scr_sz} bytes")
print("short_description len:", len("No variable among 12 very-red PFAC point-source candidates (0/12 vs 0/40 controls); limits stated"))
