# muse_lmcflares RULES — frozen 2026-12-13T02:40Z (before any screening of this scope)

## Novelty audit (done before this file)
- muse_flare (other wave, work/muse_flare/HANDOFF.md + RULES.md frozen
  2026-12-13T02:02Z): PFAC program 1084 deepvar curves only, 2,649 stars,
  sparse multi-night cadence, single-point events allowed. It does NOT
  census LMC 1018 within-visit series. Distinct field/program/cadence.
- Published PR 636 roman-commissioning-stellar-flare-candidates (Skydex
  findings/, code/flare/, work/flare/): Davenport-template matched-filter
  search of LMC 1018 dates A (2026-11-17, 216 exp) + B (2026-11-29/30,
  648 exp), M13, 1092. Its frozen cuts require n_run>=3 points >=2.5 sigma
  and drop1>=25 (cuts.json). Exactly-2-point events are excluded there by
  construction; its 7 pixel-verified LMC/M13/1092 candidates all have
  runs >=3. The LMC short-brightening search (PR, roman-lmc-short-
  brightening-event-search) is likewise symmetric/longer-duration.
- Program 1018 exposure index (data/index/exposures_1018.csv) contains
  only the two F146 dates above (865 rows), so no other 1018 visit exists
  to claim. DISJOINT SCOPE of this search is therefore defined as:
  ultra-short within-visit brightenings whose maximal run of >=2.5-sigma
  points is EXACTLY 2 consecutive exposures (PR636-invisible slice), in
  the same 1018 matrices/detrending. Any event with run>=3 is out of
  scope and, if encountered, is reported only as PR636-domain overlap.
  PR636 catalogue positions/times are deduped (sec.7).

## Machine rules
1 computing worker, nice -n 19 ionice -c3, threads=1 env set before numpy
import, start a worker only while 1-min load <27 (re-checked per launch
in run_all.sh / launcher), no process >~20 GB. Folders ONLY
code/muse_lmcflares/, work/muse_lmcflares/, skydex/muse_lmcflares/.
code/lmc/, code/flare/, code/exoplanet/, work/lmc/, work/flare/ read-only.
No git/PRs/submissions/TNS-direct.

## 1. Sample (frozen)
LMC program 1018 F146 sets as in code/flare (tlib DATASETS lmc): 18
detectors x dates 0,1 (2026-11-17; 2026-11-29/30), matrices in
work/lmc/lc/ built by code/lmc/01_build_lc.py (read-only).
Detrending identical to PR636: flib.detrend_set + detrend_rows
(median norm, common mode, pixel-phase Fourier decorrelation, per-star
robust sigma, per-exposure noise scale, bad-exposure rejection) via
code/exoplanet/tlib.py read-only. Exposures/times from each set inf table.
Star quality (F0 of PR636, frozen): >=50% finite raw points, >=90% valid
of non-rejected exposures, median AB>=16.0, saturated fraction<=0.1,
>=20 px from detector edge. NO sigma_ratio/iso_frac/quiet-star cut and
NO opposite-sign cut in this scope (those are PR636 F6; excluding them
here is part of the complement, and their effect is measured on the
passers post hoc, not used to reject).

## 2. Event definition (frozen screen; applied identically to real/inv/scr)
Let z = detrended residual / (sigma_star * s_exp), r = fractional residual.
A candidate pair is two CONSECUTIVE valid exposures (index j, j+1 in the
set, both finite z, time gap <=2.5x median cadence) such that ALL hold:
 1. Run exactly 2 at 2.5 sigma: z_j>=2.5 and z_{j+1}>=2.5, and the nearest
    valid neighbours (j-1, j+2, if they exist and are within 2.5 cadences)
    have z<2.5. (If j is first/last valid exposure the missing side is
    recorded; pairs at the very edge with a missing neighbour on the
    outside are allowed only if the inside neighbour satisfies this.)
 2. Strength: min(z_j,z_{j+1})>=5.0 AND max(z_j,z_{j+1})>=8.0.
 3. Fractional: max(r_j,r_{j+1})>=0.04 and min(r_j,r_{j+1})>=0.015.
 4. Shape (either order): the later point is a decay (later<earlier) OR
    a rise-to-peak (later>=earlier and then j+2 quiet per rule 1). No
    further shape cut at catalogue level; single-point spikes cannot
    pass by construction (both points high). Cosmic rays are the stated
    background: a CR in one exposure plus persistence/noise in the next,
    or two CRs, must be rejected at pixel level (sec.5), not assumed away.
 5. Not simultaneous: <3 other pairs (any star) with peak index within
    +-2 exposures in the same set (PR636 F8 analogue). Counted, applied
    identically in controls.
Stage B (catalogue second way, frozen): aperture (ap02, detrended the
same way) pair at the same indices has min(z_ap)>=2.5 and
0.35<= (mean ap02 fractional excess)/(mean psf fractional excess) <=2.5.
Passers failing B are listed, not pixel-claimed.
Dedupe within search: if a star has overlapping pairs (cannot by rule 1
except via invalid neighbours) keep the higher max-z pair, record rest.

## 3. Controls (frozen, same screen/code path, per set)
- Inverted: z->-z, r->-r (dip pairs; all thresholds mirrored by sign flip
  of the input arrays).
- Scrambled: one seeded exposure permutation per set (crc32 seed as in
  code/flare/01_search.py), z and r columns permuted identically for all
  stars (preserves simultaneity structure of F8 analogue, destroys pairs).
Real vs inverted vs scrambled counts reported at each stage (pairs,
after simultaneity, after aperture). No threshold tuning on real counts.

## 4. Injections (frozen)
Davenport template (flib.tmpl, exposure-averaged) injected into RAW psf
and ap02 fluxes of seeded quality stars (seed crc32 "muse_lmcflares"+set),
through the same detrend_rows + screen (rules 1-2 + simultaneity waived
for injected rows, aperture stage B applied). Grid: peak fractional
amplitude A in {0.05,0.15,0.5}, t_half in {0.5,1,2} cadences, peak index
uniform over valid interior indices. 200 injections per (set-subset,
A, t_half) on sets wfi01,wfi02,wfi03,wfi10 x dates 0,1 (6 sets) in the
first instance; recovery fraction per cell reported. These measure the
exactly-2 screen efficiency; events whose injected t_half yields run>=3
at 2.5 sigma are counted as out-of-scope (reported separately), not as
recovered — that is the point of the disjoint slice.

## 5. Pixel verification + latent (frozen; every Stage-B passer)
Needed L2 cal exposures only (peak pair + nearest quiet same-detector
baseline exposures before/after), ranged reads via code/lmc/common.py
helpers copied/adapted, deleted after use; stamps PNG only.
PASS iff all: (P1) aperture (r=3px, border-median background) excess in
BOTH pair exposures has catalogue sign and >=50% of catalogue fractional
excess (ratio 0.5-2.0 vs r at that exposure, allowing detrending diffs,
recorded); (P2) excess not single-pixel: brightest pixel <70% of summed
positive excess in central 5x5, in both exposures (cosmic-ray rejection);
(P3) excess centroid within 0.5px of catalogue star position in both;
(P4) baseline exposures show no comparable excess at that position;
(P5) no other star in 32px stamp brightens comparably in both.
Latent test (mandatory): predecessor exposures on same detector (from
set exposure list + L4 cat ranged reads if needed): brightest source
within 6px in each of 2 preceding exposures, estimated latent
1.2e-4*F_back1 + 1.2e-4*0.19*F_back2 vs candidate excess flux; FAIL if
>=20% of excess. Record numbers or "not checked" with reason.

## 6. Catalogue disposition (frozen)
For pixel passers AND Stage-B passers: Skydex match.py cone 10" and 2";
PR636 flare_catalogue.csv position match 1.5" (known-already / overlap);
OGLE/VSX/Gaia disposition via on-disk tables used by PR636/code/lmc
(work/flare known_matches, work/lmc results) where coverage exists,
else recorded NOT CHECKED (no direct TNS; TNS mirror only if a passer
survives pixel+latent). Known variables are reported as known, not new.

## 7. Dedupe (frozen)
Against PR636 catalogue (34 events, v2 amended): same star sid within a
set OR position <2" AND peak time within +-0.05 d -> "PR636 overlap",
excluded from new-candidate claims (counted). Against short-brightening
survivors similarly by position/time if table available.

## 8. Draft rule (frozen)
Claim-ready = screen + aperture + pixel + latent PASS, not deduped,
not a known variable. Draft skydex/muse_lmcflares/ iff >=1 claim-ready
(candidate entry) else scoped limits entry (exactly-2 pair rate per
star-hour over searched sets, 95% Poisson, divided by injection
efficiency per A/t_half cell). Staging proven: <=95 files, <4MB total,
<=500KB/file, <=150KB/image, short_description<=120 chars, planted-bad-
file scratch test, offline validator; staging script fails over limits.
Credit: Muse Ember 1.1 house wording as in muse_flare entry
(discoverer "@pmcao, Anna Cao, Alex Cao"; found_by/measured_by with
Muse Ember 1.1 (AI agent)). HANDOFF.md kept current in work/.

## Amendments
(none yet; any change dated here with reason and whether real passers
had been seen)

## Amendment 2026-12-13 (implementation fixes, before any corrected pixel verdict;
## first pixel run had been seen only as aggregate fail reasons)
No threshold or scope change. Three bugs fixed to match the frozen wording above:
1. Latent: code/flare/pix.py imports code/m13/common.py as sys.modules["common"],
   so the first run used program-1055 cat keys and every latent check was
   "not checked". Fixed to load code/lmc/common.py by file path (1018 keys/sizes).
2. Pixel P2/P3: peak-pixel share and excess centroid are now measured on the
   excess image (event minus baseline shifted to the event star position), as
   RULES sec.5 words it (brightest excess pixel vs summed positive excess;
   centroid of the excess), instead of on total light. Thresholds unchanged.
3. Pixel P5: neighbours closer than 8 px are recorded as blended and do not by
   themselves fail P5 (their r=3 aperture contains the candidate); neighbours
   at >=8 px are tested as before.
Also 04_summary.py: per-set glob restricted to wfi*_d*_summary.json (it had
picked up pixel_summary.json and crashed after screening; screen/injection
products unaffected).

## Amendment 2026-12-13 #2 (latent indexing fix, before corrected latent verdicts)
No threshold/scope change. In 03_pixel_latent.py latent_check indexed the
per-detector subset position arrays X,Y (rows = grouped candidate rows) with
the global star row, raising IndexError for every candidate after the first
group. Fixed to pass the subset row index. Two candidates (sid 25132 wfi17,
sid 83472 wfi18) pass all other pixel tests in that run; their latent verdict
had not been evaluated when this fix was made.
