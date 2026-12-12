# muse_linesynth joint grism+prism synthesis — rules written 2026-12-12 17:25 UTC, BEFORE any merging/combination code was run for this search

## Prior exposure (disclosed, this is a synthesis not a blind search)
All parent-wave verdicts had already been seen before this file was written: PR 726
(wave-1 grism, 18 new candidates of 23 frozen-cut passers) and PR 763 (wave-2 prism:
7 confirmed / 1 refuted / 8 contaminated / 2 indeterminate of the 18, plus 7 new
prism candidates, 1 known X-ray source flagged, 1 localisation survivor rejected).
Specifically read before freezing: AGENTS_COMMON.md; progress.md §§2,3,7;
progress-muse.md grism/prism sections; work/muse_grism/HANDOFF.md + RULES.md;
work/muse_prism/HANDOFF.md + RULES.md; work/muse_grism/final_passers_table.csv (23 rows);
work/muse_prism/confirmation18.csv (18 rows, win12 primary) and the PR 726/PR 763
entry texts. NOT yet machine-tabulated for this search at freeze time: the per-object
secondary-line table (work/muse_grism/candidate_lines.csv), the wave-1 grism stack /
coverage rows for the 7 new prism candidates, and the wave-2 search rows for the
5 excluded wave-1 passers. Those lookups follow the criteria below; any amendment
after seeing them is dated and states what was seen.

## Universe (every object from both waves; no stopping at the confirmed subset)
1. The 18 wave-1 new candidates (verdict=pass in final_passers_table.csv).
2. The 5 other wave-1 frozen-cut passers excluded from PR 726's 18:
   pfac_036296 and pfac_004970 (pixel-edge neighbour-trace rejects),
   pfac_003398 (SIMBAD-known Gaia AGN), pfac_011820 (control-sample gal_033351),
   pfac_011833 (control-sample vstar_033379).
3. The 7 new prism candidates from PR 763: pfac_030798, pfac_032485, pfac_033626,
   prism_022898, prism_043865, prism_065465, prism_079687.
4. prism_021570 (prism localisation survivor coinciding with the known SIMBAD
   X-ray source 1RXS J174235.2+731705; flagged in PR 763, not claimed).
5. prism_052727 (prism localisation survivor rejected on its 2-D cut as a bright
   neighbouring trace ending at the peak rows; excluded in PR 763).
Total: 32 distinct objects. Cross-matches are by cid and by position (both waves
use the same PFAC master-catalogue ids/positions); the merge script verifies
position agreement (<1 arcsec, and reports the actual separations) and uses a
known separated pair as a sanity control on the separation arithmetic.
The Skydex index now includes PR 726/763, so match.py cones will match the
parents; that expected match is recorded, not treated as a novelty failure.

## Frozen parent vocabularies (copied, not re-derived)
- Grism (wave 1, RULES S4/S6): PASS = max_sn>=6, cmag>21, 0.6<=fnu<=1.7, both
  halves >=2.5, n>=8, above all blanks; then pixel/SIMBAD/control vetting.
  Wavelength accuracy 2-4 nm (LOO MAD t_ref 2.0-3.9 px at k~1.02-1.10 nm/px,
  detectors WFI01-03 only); identification tolerance +-10 nm (S7).
- Prism confirmation (wave 2, RULES P3, win12 primary): CONFIRMED = SN_p>=5
  within tol_nm of the grism wavelength, no cmag/fnu contamination failure
  (ratio outside [0.25,4] = confirmed-with-discrepant-ratio);
  REFUTED = expected_sn>=6, SN_p<3, F_at+3sigma<0.5 F_g;
  CONTAMINATED = cmag<=21 or fnu outside [0.6,1.7] (or knot offset >6 px);
  INDETERMINATE = everything else incl. coverage/range gaps.
  tol_nm = D(lam) x sqrt(MAD_t^2 + (2 sig_med)^2), 17-56 nm in practice.
- Prism search (wave 2, P5 + localisation amendment): 7 new candidates pass
  frozen cuts + knot offset <=6 px + localisation loc>=0.5 (controls 0/15).
- Latent: wave 1 ran all 18 grism candidates (582 pairs, 0 hits); wave 2 ran
  prism epochs for the 18 (258 pairs, 0 hits) and the 8 localisation knots
  (88 pairs, 0 hits). Inherited per object from those tables; gaps flagged,
  not silently assumed (see Latent section).

## Joint verdict logic (frozen in advance)
For the 18 (grism PASS + prism verdict), first matching rule wins, in this order:
- CONTRADICTED: prism REFUTED. (The grism feature does not persist where it
  would have been a >=6-sigma prism detection.)
- INDETERMINATE: prism INDETERMINATE, subtyped INDET-MARGINAL (a 3-5 sigma
  peak exists but below the frozen <3-sigma refutation line) or
  INDET-NO-COVERAGE (expected wavelength outside the prism range / no stack).
- CONTAMINATED-LINED: prism CONTAMINATED but SN_p>=5 at the expected
  wavelength and the 2-D knot is on-trace (|offset|<=6 px in pixel18.csv).
  Meaning: both modes show a line; the prism label records a frozen
  cmag/continuum-ratio cut failure, not absence of a line.
- CONTAMINATED-NOLINE: prism CONTAMINATED and SN_p<5. The other mode's
  numbers (flux_at, sigma_exp, expected_sn) are quoted from confirmation18.csv;
  no upper limit is invented beyond F_at+3sigma_exp as defined there.
- CONFIRMED-DISCREPANT: prism CONFIRMED but F_p/F_g outside [0.25,4]
  (the wave-2 "discrepant flux ratio" flag).
- CONFIRMED-CLEAN: prism CONFIRMED with ratio in [0.25,4]. This is the only
  joint category that upgrades a PR 726 candidate to a two-mode, two-epoch
  confirmed emission feature with a consistent flux.
Sub-counts (ratio value, wavelength offset lam_prism-lam_grism vs tol_nm)
are reported for every joint-confirmed object.

For the 5 excluded wave-1 passers: JOINT-EXCLUDED-<reason> (PIXEL-REJECT /
KNOWN-SIMBAD / CONTROL-SAMPLE), whatever the prism search tables contain.
Their prism status is looked up and reported, but it cannot promote them:
they were excluded by wave-1 vetting that this synthesis does not revisit.

For the 7 new prism candidates, assess against grism from existing wave-1
tables ONLY (candidates_all_merged.csv stacked rows, coverage tables,
stack shard tables), in this order:
- GRISM-CONFIRMED-JOINT: a wave-1 grism stack exists, its peak wavelength
  agrees with the prism wavelength within the prism tol_nm at that
  wavelength (formula above, host-detector MADs from wave-2 tables) and
  within the grism +-10 nm identification tolerance of the prism peak,
  and the grism row passes wave-1 S4 cuts. (Expected to be rare/none, since
  PR 763 already noted three of the seven were in the wave-1 sample below cuts.)
- GRISM-BELOW-CUTS: a wave-1 grism stack exists (so they were tested in
  grism) but the row fails S4 or its peak disagrees; the exact grism
  numbers (lam, flux, max_sn, failing cut if identifiable) are quoted.
- SINGLE-MODE-PRISM / GRISM-UNTESTED: no wave-1 grism stack row exists.
  State why from the coverage tables if determinable (>=8-frame sample cut,
  >=3-frame usable-detector rule, or detector not WFI01-03); otherwise
  "reason undetermined from tables". No new extraction unless the gap is
  small (<=3 objects), the objects lie on usable grism detectors with
  cached frames, and load<26 with <=2 workers — otherwise record UNTESTED.
  (Deciding this after the table lookup is an amendment, dated, if taken.)
- Joint label for all non-GRISM-CONFIRMED cases: SINGLE-MODE (prism-only),
  with the grism sub-status above. A prism-only candidate is never relabelled
  "confirmed" jointly.

For prism_021570: KNOWN-FLAGGED (SIMBAD X-ray source; joint verdict records
the prism knot and the catalogue identification, claims nothing new).
For prism_052727: JOINT-REJECTED-ARTEFACT (wave-2 cut inspection; grism
lookup reported for completeness only).

## Line-identification scheme (frozen)
Candidate rest lines (wave-1 S7 set): H-alpha 6563, [NII] 6548/6583,
[OIII] 4959/5007, H-beta 4861, [OII] 3727, [SIII] 9069/9531, HeI 10830,
Pa-gamma 10938, Pa-beta 12822, [FeII] 12567/16440 (Angstrom).
- Tolerance: a line "matches" an observed peak if |lam_obs - lam_rest(1+z)|
  <= 10 nm (grism; wave-1 S7) for grism data, and <= tol_nm (wave-2 P3
  formula, per object) for prism data. Prism resolution (FWHM 20-35 nm)
  means prism peaks cannot resolve doublets ([OIII] 4959/5007 = 48 A rest,
  [NII]/H-alpha blends); prism agreement therefore confirms a feature,
  never a doublet split.
- An identification is stated as TENTATIVE-Halpha / TENTATIVE-[OIII] /
  TENTATIVE-other only if, in the GRISM stack (the high-resolution mode),
  either (a) >=2 lines of one redshift solution are present at S/N>=3
  within +-10 nm, or (b) one line is unambiguous in the wave-1 S7 sense.
  The evidence lines (wavelength, S/N) are listed per object from
  candidate_lines.csv / the PR 726 text; a lone peak with many possible
  ids (candidate_lines lists them) is "emission-line candidate, class
  undetermined", exactly as wave-1 S7 required.
- Joint strengthening rule: two-mode wavelength agreement upgrades the
  FEATURE (real, persistent) but does NOT by itself upgrade the
  identification unless the grism second-line evidence already meets (a).
  In particular CONFIRMED-CLEAN objects keep their wave-1 tentative ids;
  CONTRADICTED objects lose any identification (id withdrawn with the
  feature); CONTAMINATED-LINED objects keep tentative ids flagged
  "feature present in both modes, prism flux scale contaminated".
- Discrepant-ratio objects (CONFIRMED-DISCREPANT, and any prism ratio
  outside [0.25,4] among CONTAMINATED-LINED): flux ratios are flagged
  per object; no identification is strengthened for them, and the
  possibility of line+continuum blending in prism is stated.
- For the 7 prism-only candidates: report the single-line candidate ids
  that the observed wavelength permits at grism tolerance +-10 nm from
  the prism peak (i.e. the usual H-alpha/[OIII]/other ladder), explicitly
  as untested single-feature possibilities, with NO redshift claimed,
  because prism tol_nm (17-56 nm) admits multiple solutions and there is
  no second line in either mode unless the grism lookup finds one.

## Latent (persistence) inheritance
Per object: grism-epoch latent (wave-1 latent_all.csv: 18 candidates, all
PASS) and prism-epoch latent (wave-2 latent_check18.csv / latent_check_new8.csv).
Joint verdicts CONFIRMED-* require PASS in both epochs where a table row
exists. The 5 excluded wave-1 passers and any object lacking a row in a
latent table are flagged LATENT-NOT-RUN-<mode> in the joint catalog —
verified from the tables, not assumed. (Wave-1 latent was run on the
6 strongest first, then completed for all 18; wave-2 on all 18 + 8 knots.)

## What counts as a NEW claim vs a restatement of PR 726/763
New (joint) claims allowed in the synthesis entry:
1. The joint verdicts themselves, where they change an object's status
   vs its single-mode verdict (18 -> joint downgrades/upgrades;
   prism-only 7 assessed against grism; the 5 excluded passers closed out).
2. Identifications strengthened by two modes under the rule above
   (feature confirmed in both modes; id retained with grism 2-line evidence).
3. The combined catalog as a single vetted list (32 objects) with
   provenance to PR 726/763.
NOT new, and not presented as discoveries: any object already published
in PR 726 (the 18) or PR 763 (the 7 prism candidates, prism_021570 flagged)
with the same verdict; restated fluxes/wavelengths are cited as parents.
The entry cites PR 726 and PR 763 as parents, claims only the joint
verdicts/identifications, and leaves the publication form (follow-up vs
standalone) to the coordinator. batch_count counts only objects whose
joint verdict is a new claim in sense 1-2 above (stated in the entry).

## Catalogue checks
Skydex index via code/skydex/match.py on the current index (which now
includes PR 726/763 — parent matches expected and recorded). SIMBAD/DESI
only for objects lacking them in prior waves: all 18 + 8 knots already
have SIMBAD Harvard TAP (control NGC 6543) + DESI checks in wave 2;
prism_052727's status is read from wave-2 tables first. Any new TAP
query runs a control first, is read-only, generic client, <=4 concurrent.

## Draft limits (frozen)
One entry in skydex/muse_linesynth/; staging script with the
`if grep ...; then exit 1; fi` leftover-path test proven by a planted bad
file in a scratch dry run; offline validator exit 0; <=95 staged files,
<4 MB total, <=500 KB/attached file, <=150 KB/image, short_description
<=120 chars; default three-name credit (@pmcao, Anna Cao, Alex Cao /
found_by and measured_by wordings per AGENTS_COMMON 2026-12-11).
Bulky row dumps stay in work/, scripts rebuild them.

## Machine rules
Max 2 computing workers; start a worker only while 1-min load <26
(re-checked per launch); nice -n 19 ionice -c3; thread vars =1 set before
numpy import in every script. Folders only: code/muse_linesynth/,
work/muse_linesynth/, skydex/muse_linesynth/. No git/PRs/submissions.
Parent-wave folders read-only. Amendments to this file are dated with
what had already been seen.
