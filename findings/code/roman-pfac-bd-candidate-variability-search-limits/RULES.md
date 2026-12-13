# muse_bddvar RULES — frozen 2026-12-13 02:06 UTC (before any variability statistic on the colour-selected subset)

Search: multi-epoch variability of colour-selected brown-dwarf (BD) candidates in
program 1084 (PFAC), i.e. very red point sources in the wave-3 muse_deepvar sample,
tested on the deepvar light curves (read-only reuse of
work/muse_deepvar/results/lightcurves.parquet, sample.csv, ensemble_offsets.csv,
jitter.csv, ls_all.csv, scrambles.csv, injections_*.csv).

Distinctness (stated up front):
- Not wave-5 muse_lmcclusters-area ucdvar work and not wave-2 muse_ucdvar:
  ucdvar (PR 743) tested known pm/ucd target lists in other fields (Kepler,
  COSMOS, EDFS 1062, s1020). Its targets were list-selected, not PFAC
  catalogue-colour-selected.
- Not wave-10 muse_browndwarfvar (PR 943 draft): that tested within-visit
  variability of pm UCD rows (Kepler1087 + COSMOS). Different sample, field set,
  and statistic (within-visit pairs vs multi-epoch deepvar curves here).
- This search's targets exist only as a colour box applied to the deepvar PFAC
  sample (below). No BD nature is claimed beyond colours + variability; a
  colour-box member is a "BD candidate (colours only)" throughout.

Machine rules (task prompt overrides the general caps): max 1 computing worker,
launch only while 1-min load < 35, keep 1 core free, nice -n 19 ionice -c3,
OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set before numpy import, <= ~20 GB/process.
Folders ONLY code/muse_bddvar/, work/muse_bddvar/, skydex/muse_bddvar/.
No git/PRs/submissions; nothing to VSX. Gaia/SIMBAD only with a must-return
control or on-disk bycatch; failures recorded as "not checked".

## Locus stage (disclosure, before this freeze)

Before freezing, ONLY the following were inspected for the deepvar sample
(2,656 stars; 2,649 searchable): master-catalogue magnitudes/colours
(sample.csv fluxes), detection counts per filter, and deepvar coverage counts
(lc_coverage.csv: points/dates/filters). No variability statistic (LS power,
amplitude, chi2, scramble) was computed for any colour-defined subset before
this freeze. Known prior facts disclosed: deepvar's published overall result
(0/2,649 LS screen passes; 3 stars amp>=0.15: rid 18560, 61772, 72628;
vet_diagnostics.csv listing 11 diagnostics incl. rid 61772 wild cells) and
ucdvar's per-visit offset lessons. The colour box below was chosen from the
locus + template colours, not from subset variability.

Locus numbers (m = AB from master median fluxes; colour = m_blue - m_red,
positive = red):
- m_F158 median 19.50 (sample cut AB 17-22 by construction in deepvar).
- F087-F184: median 0.50, 90% 0.75, 95% 0.86, 98% 1.02, 99% 1.26, 99.5% 1.53.
- F087-F106: only 3/2,656 stars >= 1.4; 19 >= 1.0; 63 >= 0.8.
- F158-F184: median -0.08; no star > 1.0 (F184 is not a useful red lever here).

Template justification (wave-1 ucd preregistered synthetic colours, SpeX
297 standards/medians, work/ucd/RULES_preregistered_2026-12-11.txt sec.1):
- M5-M9: F087-F106 = 0.82..1.18, F106-F129 = 0.29..0.40
- L0-L9: F087-F106 = 1.25..1.49, F106-F129 = 0.45..0.66, F129-F184 = +0.21..+0.74
- T0-T3: F087-F106 = 1.57..1.84; T5-T8: 2.07..2.44 (ucd stage-A veto V1 used
  F087-F106 >= 1.4 for T candidates).
Deepvar point sources at AB(F158) 17-22 with F087-F184 >= 1.5 sit at the
99.5th percentile of the sample locus and at/above the late-M/L boundary in
the bluest colour, i.e. "very red" in the sense of this task. Colours alone
cannot separate late-M/L/T dwarfs from reddened stars or red galaxies; that
degeneracy is stated in every output and no spectral type is assigned.

## 1. Frozen BD colour box (primary sample)

A deepvar-sample star is a BD candidate (colours only) iff ALL hold, using
master median fluxes (AB = 31.4 - 2.5log10 f, f in nJy):
- (a) F087-F184 >= 1.50 mag;
- (b) F087-F106 >= 0.80 mag (blue-end suppression, not a lone F184 anomaly);
- (c) SED smoothness: max adjacent-band |m_i - m_{i+1}| over
      F087,F106,F129,F158,F184 < 2.0 mag (no single-band cliff; BD template
      adjacent colours are all < ~2.5 and the cliff case in this sample is a
      known artefact, see sec.6);
- (d) all five master fluxes finite and > 0;
- (e) deepvar-searchable (lc_coverage searchable=True: >=40 pts, >=6 dates,
      >=3 filters with >=5 pts in the deepvar curves).

Stars passing (a),(b),(d),(e) but failing (c) form a separately listed
"box-adjacent artefact" group, reported but never counted as BD candidates.
Selection counts at each clause are reported before any variability result.

Epoch/point coverage (from deepvar curves, counts only, recorded per target):
250 exposures, 12 dates 2026-10-01..2026-12-07, filters F087/F106/F129/F158/F184,
MJD span 66.7 d (deepvar epoch_inventory). Per-target n, n_dates, n_filters
come from lc_coverage.csv / the curves themselves.

## 2. Variability statistic (frozen; deepvar reuse exactly)

Reuse deepvar exactly: normalised y = flux_corr/median_flux(filter) - 1 with
the per-(date,filter) ensemble-offset corrections of deepvar sec.3
(5 cells |offset|>=0.02 corrected by 1/(1+offset); none excluded), and
dy_total = sqrt(dy^2 + jitter_filt^2) with deepvar jitter per filter
(F087 0.0166, F106 0.0163, F129 0.0147, F158 0.0147, F184 0.0126; recomputed
identically from the same curves and checked against jitter.csv).
Primary screen = deepvar Lomb-Scargle screen unchanged (P 0.15-30 d,
df = 1/(10T), fit_mean; pass iff power>=0.30 AND Baluev FAP<=1e-4 AND
semi-amplitude A>=0.15 AND A/sigma_A>=6), with A from the LS model at the
star's sampled times (deepvar amendment). Cross-checked against the existing
deepvar ls_all.csv rows for the same rids (must agree; any disagreement is
reported, not silently replaced).

Secondary diagnostic (not a claim path by itself): ucdvar-style per-filter
epoch chi2 on the same corrected curves (epoch = UTC date; chi2_epoch,
amp_frac = (max-min epoch mean)/median flux). It is used only to flag
candidates for pixel checks and to characterise non-periodic epoch jumps;
a secondary-only passer can never be claimed (sec.3).

## 3. Claim-ready cuts (frozen; deepvar sec.5 applied to this subset)

A BD candidate is claim-ready as a variable iff ALL hold:
1. Primary LS screen pass (sec.2).
2. Replication: >=2 filters (>=12 pts each) recovering P within 3% (factor-2
   harmonic within 3% recorded) with phase agreement <0.20 cycles, OR
   odd/even-date split halves both recover P within 3% with A>=0.10 and
   phase agreement <0.20.
3. Scramble: 200 within-filter permutations of y over the star's times
   (seed 20261212); empirical p = (1+#scramble power>=real)/201 < 0.01.
4. Flag sensitivity: excluding image_flags bit30/bit0 points, P within 3%
   and A>=0.12. (No flag cut in primary; fractions measured.)
5. Offset sensitivity: uncorrected-flux LS recovers P within 5%.
6. Aperture consistency: median aper02/psf ratio bright- vs faint-phase
   within 25% (deepvar sec.5.6).
7. Pixel spot-check passed (sec.5) on the triggered subset.
8. Latent-predecessor test passed or shown numerically negligible (sec.5).
9. Ensemble rule: the identical primary screen on the control ensemble
   (sec.4) has pass rate < 1%; if >=1%, no claim for this subset (limits
   entry instead), regardless of individual p-values (ucdvar lesson).
10. Catalogue checks (sec.6): known-variable match => reported as known,
    not new; unchecked => "not checked".

## 4. Controls and injections (frozen)

Primary control ensemble (non-BD, colour-adjacent): deepvar-sample stars with
1.00 <= F087-F184 < 1.50 and F087-F106 >= 0.60 ("red shoulder"), searchable,
identical screen. This matches the BD box in redness/magnitude mix while
sitting below the frozen box; it is NOT magnitude-matched star-by-star and
that limitation is stated. Secondary control: the full deepvar ensemble
result (0/2,649 passes, 2,000 scrambles -> 0 passes) reused as stated.
Scrambles: 200 within-filter permutations per BD candidate (sec.3.3) plus
5 scrambles per control star through the identical LS screen (distribution
of maxima vs real maxima).
Injections: deepvar sine/eclipse injections (150-star subset of a 400-star
constant subset) have 0 overlap with the BD box (checked by rid at locus
stage: overlap 0 for injections, 1 for scrambles). Deepvar injection
efficiency is therefore reused as the screen-efficiency reference AND fresh
subset injections are run: sine A=0.10/0.20/0.40 at P=0.5/3.5/20 d and box
depth 0.30/0.50 duty 0.05 at P=3.5 d, injected into the flattened BD+control
curves (real times/errors, seed 20261212), recovery = fraction passing the
frozen primary screen. Both are reported; neither is hidden behind the other.

## 5. Pixel checks and latent test (frozen triggers)

Pixel spot-check trigger: every primary screen passer, plus any secondary-
diagnostic passer (sec.2) that also has amp_frac>=0.15 in >=2 filters.
Subset per target: up to 6 L2 exposures (2 max-phase, 2 min-phase, same
filter preferred; 1-2 second-filter max-phase), ranged reads only, deleted
after measurement. Pass iff aperture (r=4px, border-median background)
fractional change has the catalogue sign and is within 50% of the catalogue
change, single point source at the catalogue position (no neighbour <1 arcsec
accounting for the change), centroid bright-vs-faint offset <0.3 arcsec
(deepvar sec.6).
Latent test: for claims resting on one visit set / first-exposure starts, and
for any pixel-checked target, run the predecessor test (deepvar sec.6 /
AGENTS_COMMON 2026-12-12 04:30): 1-2 preceding 1084 exposures on the same
detector, brightest source within 6px; estimated latent = 1.2e-4 x predecessor
flux (+0.19x again back-2); FAIL only if >=20% of the point's deviation from
median. Multi-date LS claims still get the predecessor numbers reported.
If no target triggers pixel checks, that is reported (not silently skipped)
and the latent test is shown numerically negligible for AB>=17 by the
deepvar sec.6 argument, with numbers for the top diagnostics.

## 6. Dedupe and catalogue checks (frozen)

- Deepvar dedupe: cross-match BD box + controls against deepvar
  vet_diagnostics.csv (11 diagnostics) and the amp>=0.15 three
  (rid 18560, 61772, 72628). rid 61772 is a known wild-cell artefact
  (deepvar vet; pfaceclipse PR 849) and fails box clause (c) by its
  4.53-mag F087-F106 cliff; it is listed as box-adjacent artefact, never a
  candidate. Any other overlap is flagged per-object.
- Skydex index via code/skydex/match.py for every claim-ready passer and
  every primary screen passer (cone + offsets recorded).
- Gaia/SIMBAD/VSX: only on-disk bycatch tables covering PFAC, or a live
  query with a must-return control cone run first; failures = "not checked"
  with the reason and date. Nothing to VSX. Given deepvar found no bycatch
  table covering PFAC and its TAP controls failed, the expected outcome is
  "not checked" unless a control succeeds.

## 7. Outputs and draft rule (frozen)

Tables in work/muse_bddvar/results/ (locus, selection counts, per-target
coverage/colours, LS results BD+controls, scrambles, injections, vetting,
dedupe, catalogue checks, summary); figures in work/muse_bddvar/figs/
(colour-colour locus with box, screen plane, folded curves for any passer,
injection recovery). HANDOFF.md kept current.
Draft in skydex/muse_bddvar/ if >=1 claim-ready variable: variable BD-
candidate entry (colours+variability only, no BD nature claimed beyond
that); else a scoped limits entry. Credit for this coordinator's muse wave:
Muse Ember 1.1 wording per progress-muse.md credit instruction
(discoverer/measured_by Muse Ember 1.1 lines as in recent wave drafts —
final wording taken from code/muse_browndwarfvar/07_make_entry.py pattern
at draft time and stated in the entry). Staging proven: grep-before-sed
leftover-path test planted in a scratch dry-run, offline validator,
<=95 files, <4 MB, <=500 KB/file, <=150 KB/image, short_description
<=120 chars, staging script fails if limits exceeded. No git/PRs.

## Amendments
- 2026-12-13 02:06 UTC: frozen as above. (Locus stage disclosed: colours/
  coverage only; no subset variability statistic computed before this file.)
- 2026-12-13 (implementation, before screen results): sec.2 jitter is read
  exactly from deepvar results/jitter.csv (full-sample values), not recomputed
  on the 52-star subset (a subset MAD would not be "deepvar exactly"). No
  threshold changed.
