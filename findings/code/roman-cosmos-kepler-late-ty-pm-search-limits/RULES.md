# muse_ydwarfpm RULES — frozen 2026-12-13 16:00 UTC (before any bulk selection)

Search: late-T/Y dwarf CANDIDATES in the COSMOS (program 1049) and Kepler
(program 1087) proper-motion bulk catalogues, i.e. high-proper-motion,
very red / faint point sources whose Roman colours are consistent with the
late-T/Y loci. This is the COSMOS/Kepler remainder of the PFAC
T-dwarf/brown-dwarf work (muse_bddvar PFAC colours+variability; PFAC
prism T-dwarf list; wave-1 ucd six-band colour search). Photometry +
proper motion only: no spectral type is claimed from photometry alone
beyond the stated template-consistent estimate, and no BD nature beyond
the colours+motion is asserted. Candidate language throughout.

Machine rules (task prompt): 1 computing worker, launch only while
1-min load < 35 (re-checked per launch), keep 1 core free, nice -n 19
ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set before numpy import,
<= ~20 GB/process. Folders ONLY code/muse_ydwarfpm/, work/muse_ydwarfpm/,
skydex/muse_ydwarfpm/. No git/PRs/submissions; nothing to VSX/TNS/MPC.
Gaia checks only for finalists, with canary controls (below).

## 0. Novelty gate (done FIRST, 2026-12-13, before selection)

- Skydex index: work/skydex_index at commit 732db32, 2026-12-13T15:44Z
  (fresh today; not rebuilt by this search). Control cone through
  code/skydex/match.py: PFAC T6 position (263.190054, +73.079062), 5 arcsec,
  returns roman-pfac-t-dwarf-candidates at 0.00 arcsec and
  roman-wfi-t-dwarf-candidates at 0.02 arcsec — the query path works.
- match.py --program 1049 / --program 1087 lists were read in full. No
  entry is a late-T/Y colour search of the 1049 or 1087 bulk proper-motion
  catalogues. The T-dwarf entries touch other fields only:
  roman-pfac-t-dwarf-candidates (program 1084, PFAC prism/colour list, 26)
  and roman-wfi-t-dwarf-candidates (PR 841; fields edfs1062, s1020 stares,
  nep 1012/1015, n1089_p00, p1084_p00 — work/ucd/final/fields.csv has no
  1049 and no 1087 row, and the ucd preregistered rules sec.0 state
  explicitly that COSMOS 1049 was NOT searched: "F062 and F158 only: no
  Roman colour selection possible").
- PM published lists are subsets of the bulks, used here as dedupe/known
  flags, never re-claimed: COSMOS roman-hst-cosmos-faint-proper-motion-
  candidates (47 verified; work/pm/cosmos/products/cosmos_candidates_final.csv,
  incl. 8 UCD-class and the known T5 CFBDS J100113+022622 control) and
  Kepler roman-ps1-kepler-field-faint-proper-motion-candidates
  (804 listed; work/pm/kepler1087/products/kepler_candidates.csv, incl.
  177 ultracool-dwarf-class). EDFS PR 564 field is disjoint.
- Verdict: NOT covered. Proceed. Any passer inside a published list is
  flagged known and excluded from new-candidate claims (sec.5).

## 1. Bulk samples (exact, read-only reuse of work/pm outputs)

Provenance stated: both bulks are products of the paused pm search;
this search reuses them read-only and does not re-derive motions.
Motions themselves, where published, are flagged known (sec.5).

- COSMOS bulk (primary): work/pm/cosmos/products/cosmos_pm_stars.csv
  (ACS-first-epoch to Roman-2026 proper-motion stars table; columns incl.
  pm, pm_err, S, F814W, F062, F158 from the Roman master catalogue,
  cls_WD/cls_FAST/cls_UCD flags, gaia_dr3/gaia_pmra/gaia_pmdec, rid).
  Joined by rid to work/pm/cosmos/roman_master.parquet for sn_f062,
  sn_f158, n_f062, n_f158, ext, sharp. The wide channel
  (cosmos_wide_pairs.csv) is excluded from the bulk: its 37 on-track
  pairings were already vetted into the published 47-object final list;
  the known T5 wide-channel object is used only as a positive control
  (sec.4). Blindness stated: the ACS first epoch requires an F814W
  detection, so the reddest/faintest late-T/Y objects are absent by
  construction; Roman master mag_f062 is a median of S/N>=5 detections
  only (no forced flux), so F062 non-detections have no colour (sec.2).
- Kepler bulk (primary): work/pm/kepler1087/products/kepler_confirmed_all.csv
  (8,812 rows: PS1-2012 to Roman-2026 movers >=20 mas/yr confirmed by a
  third epoch, all classes; pm HANDOFF final.txt). Joined by idx to
  work/pm/kepler1087/obj.parquet for PS1 PSF mags/errors and detection
  counts (g,r,i,z,yMeanPSFMag, *Err, ng..ny) and Gaia DR3 columns
  (g_id, G, g_pmra, g_pmdec), and by idx to kepler_candidates.csv for the
  published-list flag. Roman photometry for 1087 is F146 only.
  Blindness stated (inherited from the pm Kepler entry): objects absent
  from PS1 (the faintest/reddest T dwarfs) cannot be in this bulk.

Row counts above are file counts recorded at freeze; the selection log
re-counts every bulk and every cut.

## 2. Colour boxes (stated from late-T/Y loci, disclosed; frozen)

Template loci computed BEFORE this freeze from the pre-existing wave-1
synthetic photometry work/ucd/synth/template_mags.csv (SpeX medians by
type; ATMO 2020 models Teff<=1300 K for F062):

Kepler levers (PS1 bands stand in for HSC; PS1 z~0.87um, y~0.96um):
- z-y: M5-9 0.63, L0-L9 0.82-0.94, T0-T3 0.94-1.28, T4-T9 1.40-1.85.
  The T4+ jump is the cleanest available late-T/Y lever in this bulk.
- i-F146 (Roman partner): M5-9 2.43, L0-L9 2.97-3.78, T4-T9 3.18-4.30
  (weak discriminant; used only as a red-consistency veto).
- y-F146: overlaps across L/T; not used as a cut.

COSMOS levers (Roman F062+F158 are the only Roman bands in 1049):
- F062-F158: ATMO (<=1300 K) median 8.7, IQR 7.3-9.4 (warmest models
  lower; disclosed). Chain estimate from ucd preregistered sec.1:
  F062-F087 > 4 (all T/Y models) + F087-F106 2.07-2.44 (T5-T8) +
  F106-F129 0.49-0.56 + F129-F158 -0.36..-0.48 gives >>6 for T5-T8.
  L dwarfs sum to roughly 3.5-5. Box threshold 5.5 sits between.
- F814W-F158 (HST, supplementary only): SpeX medians M5-9 2.19,
  L 2.7-3.5, T 2.9-3.7 — weak; consistency cut only, as in the pm
  ultracool class (>=2.8).

### Kepler primary box (ALL required)
(a) bulk row in kepler_confirmed_all.csv; (b) mu >= 25 mas/yr;
(c) PS1 zMeanPSFMag>0, yMeanPSFMag>0, iMeanPSFMag>0, nz>=1, ny>=1, ni>=1,
    z_err<0.30, y_err<0.30, i_err<0.30; (d) z-y >= 1.30;
(e) i-F146 >= 2.50 (F146 = bulk mag); (f) F146 >= 19.0 (faint);
(g) point-like in obj.parquet: ext == 0 where available (recorded,
    not a hard cut if the column is absent for bulk rows).

### COSMOS primary box (ALL required; Tier A = measured colour)
(a) bulk row in cosmos_pm_stars.csv; (b) pm >= 20 mas/yr and S >= 10;
(c) master sn_f158 >= 10, n_f158 >= 3, F158 finite and >= 21.0;
(d) F062 finite in master with n_f062 >= 1: F062-F158 >= 5.50;
(e) F814W-F158 >= 2.80; (f) master ext <= 0.5 (point-like; recorded).
Tier B (reported separately, never claimed without pixel forced
photometry): same but F062 not finite / n_f062 == 0 in master.

"High-PM" disclosure: Kepler mu>=25 and COSMOS pm>=20&S>=10 are high
relative to the pm noise floors (Kepler per-axis 0.4-8 mas/yr by bin;
COSMOS S is the pm significance), not an absolute >100 mas/yr cut.
Counts at mu>=40 are also reported per bulk for reference.

## 3. Controls (frozen; real vs control per bulk)

- Shifted colour boxes (same PM/faint/quality cuts): Kepler
  0.70 <= z-y < 1.00 (the pm ultracool-class shoulder, L-like);
  COSMOS 3.50 <= F062-F158 < 5.50.
- PM scrambles: within each bulk, permute the mu/pm values over rows
  (seed 20261213, 1,000 permutations), re-apply the primary box with
  the permuted PM; report median and 95% range of scramble counts
  against the real count. (Tests colour-PM independence only.)
- Positive control: known T5 CFBDS J100113+022622 (COSMOS wide channel,
  published). It is outside the primary COSMOS bulk by sec.1; the
  control is that its F062-F158 / F814W-F158 colours satisfy the Tier-A
  box clauses (d),(e) — if its master F062 is undetected it lands in
  Tier B, which is itself recorded as the control outcome. Kepler
  positive control: the published-list ultracool rows satisfy clause
  (d) at the rate reported (they are known-flagged, sec.5).

## 4. Pixel criteria and latent statement (frozen)

Claimed subset = new (non-published-list) Tier-A passers only; pixel
checks are needed only for that subset.
- Pixel pass iff, in Roman L2 frames (F146 Kepler / F158+F062 COSMOS,
  up to 6 exposures): a single point source at the bulk position
  (propagated to the exposure epoch with the bulk PM; offset <0.5 arcsec),
  aperture flux consistent with the catalogue magnitude within 50%,
  no neighbour within 1 arcsec accounting for the flux, and (COSMOS)
  F062 forced aperture flux consistent with the box colour or counted
  as a lower limit. Frames are ranged reads, deleted after use.
- Latent (persistence) statement: both bulks are multi-epoch products
  (Kepler: PS1 2012 + Gaia/UHS third epoch + Roman 2026 on two dates;
  COSMOS: ACS/HST first epoch + Roman 2026, 3 epochs, 48 exposures).
  No candidate rests on a single Roman visit set: every bulk row
  already passed the pm searches' own third-epoch/band/latent vetting
  (Kepler final: latent test 0 removed; COSMOS: verified channel).
  Nevertheless, for any pixel-checked candidate the predecessor test
  (AGENTS_COMMON 2026-12-12: same detector/pixel in the 1-2 preceding
  exposures, brightest source within 6px, latent ~1.2e-4 x flux) is run
  on its first Roman exposure and reported; a candidate detected in
  only one Roman exposure overall is excluded from claims and listed
  as unresolved-single-visit. Kepler bulk rows with a single Roman
  detection are flagged from obj.parquet nDetections/episode counts.

## 5. Dedupe (frozen; flag, never re-claim)

- Kepler: idx in kepler_candidates.csv (804 published) -> known_pm_listed.
- COSMOS: rid/name in cosmos_candidates_final.csv (47 published,
  incl. known_any) -> known_pm_listed; SIMBAD column non-empty rows
  flagged with their note.
- Skydex index (match.py, 5 arcsec and 2 arcsec) for every Tier-A passer
  and every Tier-B row: any hit <2 arcsec -> known_skydex (finding id
  recorded); 2-5 arcsec hits listed as neighbours only.
- T-dwarf tables: ucd catalog.csv (146) and PFAC 26 positions are in the
  Skydex index and are caught by the match above; fields are disjoint
  (sec.0) so no hit is expected — recorded either way.

## 6. Gaia tiers for finalists (frozen)

Finalists = claimed subset after pixel pass. Tiers from DR3 columns
already in the bulks (no query): G-PM = Gaia DR3 counterpart whose PM
agrees with the bulk PM within 3 sigma (combined errors from bulk
pm_err / obj sE,sN where present); G-noPM = counterpart without usable
PM; G-none = no counterpart within 2 arcsec at the Gaia epoch
(propagated with the bulk PM). DR4 check (finalists only): ESA TAP
gaiadr4 cone at the PM-propagated position with a must-return canary
cone first (a bright Gaia DR3 mover in the same field); canary failure
=> DR4 recorded NOT CHECKED. No Gaia query for non-finalists.

## 7. Outputs and draft rule (frozen)

Tables in work/muse_ydwarfpm/results/ (selection counts per cut per
bulk, real vs shifted/scramble controls, per-candidate table with PM,
colours, mags, Gaia tier, dedupe flags, pixel outcomes); figures in
work/muse_ydwarfpm/figs/ (colour-colour/PM planes per bulk). HANDOFF.md
kept current. Draft in skydex/muse_ydwarfpm/ (present regardless of
outcome counts, candidates-first language; if zero new candidates
survive, a scoped search/limits entry stating the counts and the
published-list overlap) with Muse Ember 1.1 credit wording as in
recent wave drafts: discoverer "@pmcao, Anna Cao, Alex Cao",
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)",
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
out by Muse Ember 1.1 (AI agent) on the public products".
Staging proven: grep-before-sed leftover-path test planted in a scratch
dry run (must fail), clean restage passes, offline validator exit 0,
<=95 files, <4 MB, <=500 KB/file, <=150 KB/image, short_description
<=120 chars; staging script fails if limits exceeded. No git/PRs.

## Amendments
- 2026-12-13 16:00 UTC: frozen as above. Disclosed pre-freeze checks:
  novelty gate (sec.0), template loci (sec.2, from pre-existing
  work/ucd/synth only), bulk file schemas/row counts and pm class
  definitions in pm code/products summaries. No bulk colour value of
  any individual row was inspected before this freeze.
