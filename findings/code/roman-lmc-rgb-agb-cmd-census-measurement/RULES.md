# muse_lmcrgb frozen rules — frozen 2026-12-12, BEFORE any RGB/AGB CMD box was counted

## Novelty (checked first, 2026-12-12)
No duplicate Roman LMC RGB/AGB colour-magnitude census was found: grep of
skydex/muse entries and progress-muse.md for red-giant/RGB/AGB census finds
only incidental mentions (satclumps deep-field red-giant-like colour slice,
dwarfgal NGC 300 RGB modelling in other fields, bulge microlens source).
Closest distinct work, with boundaries:
- muse_lmcmira (PR 933 queue): cross-epoch long-trend search for bright-red
  stars in 1018 using 1006 colours. It explicitly found the unsaturated
  bright-red parent collapses to 55 stars because F146 below 18 is saturated;
  it made NO CMD census of RGB/AGB counts. Its saturation lesson is adopted
  here as a measured audit (below), not assumed.
- muse_lmcbe: hot-star (blue F062-F158 at most 0) IR-excess/Be-proxy colour
  box in the same 1006x1018 field. Disjoint by construction: this census
  requires RED colours (F106-F158 at least 0.15); lmcbe requires blue.
- muse_lmcclusters (PR 899) and muse_oldclusters (PR 881): single-band
  (1018 F146 only) point-source DENSITY cluster searches. They state no colour
  can be measured from 1018 alone and use magnitude proxies only; no CMD
  selection and no RGB/AGB counts per colour/mag bin. Not duplicates.
- muse_carbonstars (PR 915): foreground very-red point sources in deep fields
  1049/1062/1084, not the LMC field and not a giant-branch census.
- muse_crowding (PR 898): completeness vs crowding in 1018 (catalogue+pixel
  injections). Used here READ-ONLY as a completeness caveat (below), not redone.
- External OGLE/EROS OSARG RGB/AGB catalogues (in work/lmcvar/ext, read-only)
  are the positive-control sample, not a Roman CMD census.
If a duplicate Roman CMD RGB/AGB census is found later, stop and hand off.

## Step-zero audit (00_stepzero.py; aggregates only, seen before freezing)
- Program 1018: 865 exposures, ALL F146 (1018 L4 cat by filter: f146=101345,
  nothing else). Dates 2026-11-17 (217) and 2026-11-29/30 (648), median target
  (80.347,-69.555). 1018 alone gives NO colour.
- Program 1006: 8 filters in every pointing (17082-17083 L4 cats per filter).
  Colours must come from 1006. Chosen pointing as lmcbe: visit 01001001 idx 047,
  centroid (80.404,-69.561); exposure starts 2026-11-09T13:27 to
  2026-11-10T00:29. Colours precede 1018 by about 8-20 d and are not
  simultaneous within 1006 (hours span); stated limitation.
- Matched sample (lmcmira epochs_all positional join, read-only; sid is the
  date-B row index per lmcmira Amendment A1, never joined across dates by sid):
  1861129 date-B reference rows; 815526 finite-mean1018 common rows (lmcmira
  mutual-nearest count 815562; 36-row proxy difference retained and stated);
  745251 also with n1 at least 150 valid date-A and n2 at least 450 valid
  date-B epochs (common_valid). 1006 colours joined on (det, sid=date-B) from
  work/lmcvar/colors.parquet, giving sn per filter. Cross-check: lmcbe
  8-filter sample for the same pointing has 1840579 rows, 1544911 inside the
  1018 hull; independent build, not primary (it lacks per-star 1018 saturation).
- Colour completeness in common_valid is NOT limiting: finite F106/F129/F158
  with sn at least 10 is 0.87-1.00 per 0.5-mag m_f158 bin, at least 0.997 for
  m_f158 at least 17.5 (colour_completeness_by_mag.csv). The common_valid
  requirement is the faint-end selection; flow reported per mag bin, no
  correction applied.
- Saturation (MEASURED, saturation_by_mag.csv; sat is the lmcmira per-star
  fraction of 1018 exposures flagged saturated, epochs A and B): both-epoch
  sat at most 0.2 fraction is 0.000 for mean1018 below 17.5, 0.005 at
  17.5-18.0, 0.804 at 18.0-18.5, at least 0.97 at 18.5-22.0 in common_valid.
  By m_f158 bin: 0.000 at m_f158 at most 17.5, 0.035 at 17.5-18.0, 0.929 at
  18.0-18.5, at least 0.99 at 18.5-20.0. The unsaturated window begins at
  m_f158 about 18. Saturation in 1006 exposures is NOT directly measured
  (colors.parquet has no saturation flag); per-star 1018 sat1/sat2 plus the
  m_f158 at least 18 primary boundary is the stated proxy.
- OGLE control quantiles (aggregate calibration, disclosed; matched 1as
  offset-corrected to common rows): OSARG RGB median m_f158=14.66 (q05 14.07,
  q95 15.50), F106-F158 med=0.439 (q05 0.267, q95 0.594), F129-F158 med=0.256
  (q05 0.162, q95 0.341), F062-F158 med=1.588; OSARG AGB median m_f158=14.70
  (q05 13.82, q95 15.65), F106-F158 med=0.452 (q05 0.321, q95 0.560),
  F129-F158 med=0.257. Both-unsaturated fraction is 0.000 for both groups:
  the catalogued upper RGB/AGB population sits entirely in the saturated
  regime (the lmcmira PR933 lesson, re-measured for OSARG groups). RR Lyrae
  negative: median m_f158=19.58, F106-F158 med=-0.296, 96% unsaturated.
  Planck models: 3500K c106=+0.15 (Av0) to +0.28 (Av1); 4000K c106=-0.01..+0.13;
  4500K c106=-0.12..+0.01; 3000K c106=+0.36..+0.49. Lower-RGB stars (fainter,
  warmer) are expected below the bright-OGLE colour quantiles; no single box
  can be both pure and complete at faint magnitudes (stated, not hidden).
- Field median colours by m_f158 bin (audit): m_f158 below 18 med c106
  +0.10..+0.50; 18-20 med c106 about 0.0..+0.04; at least 20 med c106 about
  -0.3. No CMD box was counted before this freeze.

## Frozen scope (derived from the audit, before box counting)
The physical RGB tip and upper RGB / most AGB stars here are at m_f158 about
13.8-15.7 (OGLE q05-q95) where the measured both-unsaturated fraction is 0.
A clean unsaturated census of upper RGB/AGB does not exist in these catalogues.
Two tiers, both reported:
- TIER P (primary, unsaturated): common_valid + finite colours sn at least 10
  in F106/F129/F158 + sharpness 0.35-1.10 + sat1 at most 0.2 AND sat2 at most
  0.2 per star + 18.0 to 23.0 in m_f158. Lower giant branch / red-clump colour
  regime (absolute F158 about -0.5..+4.5 at DM 18.48, scale only). Lower-RGB
  and early-AGB stars are CMD-indistinguishable there; reported together as
  giant-branch box counts, never split into claimed pure RGB vs pure AGB.
- TIER S (saturated-inclusive diagnostic): same parent WITHOUT the per-star
  sat cut and WITHOUT the m_f158 at least 18 boundary, per mag bin with its
  saturated fraction. Captures bright upper-RGB/AGB catalogue counts with
  unreliable fluxes (lmcmira A2 noted). No Tier S star is claimed as a
  measured giant; counts are catalogue-source counts in the box.
No completeness correction applied. PR898 context (read-only): 1018 F146
catalogue-level SNR at least 10 plus sharpness recovery 0.906-0.960 at true
mag 20.25-23.75, no N30 trend; pixel forced-fit is not detection completeness.
Those numbers are NOT for the 1006 colour sample here; caveat scale only.

## Frozen CMD selection (primary plane F106-F158 vs m_f158)
Colour box G (frozen; OGLE q05-q95 widened for fainter/reddened giants plus
Planck 3000-4000K colours, NOT tuned on field survivor counts):
  0.15 to 0.70 in F106-F158 AND 0.08 to 0.45 in F129-F158
Tier P_giant = Tier P parent AND box G. Tier S_giant = Tier S parent AND box G.
Counts per 0.5-mag m_f158 bin (13.0-24.0) and per colour bin
(F106-F158: below -0.3, -0.3..0, 0..0.15, box 0.15..0.70, 0.70..1.0, above 1.0)
for the full parent (no colour cut). F062-F158 and F158-F184 descriptive only.

## Controls (frozen, same parent/tiers)
- Shifted boxes +-0.30 mag in both F106 bounds (F129 unchanged), per tier/mag.
- Blue mirror: -0.70..-0.15 in F106-F158 AND -0.45..-0.08 in F129-F158.
- Positive controls OSARG RGB/AGB, Mira, SRV, Gaia LPV (1as offset-corrected):
  fraction colour-finite in box G, fraction in Tier P, fraction in Tier S.
- Negative control OGLE4 RR Lyrae: fraction in box G (expected near 0).
- Annuli about (80.347,-69.555): r below 0.4, 0.4-0.8, 0.8-1.2, above 1.2 deg;
  Tier P_giant, Tier P parent, fraction in box, approximate surface density
  from 0.01-deg grid points inside the convex hull of Tier P parent positions
  (detector gaps inflate area; labelled approximate). Per-detector table too.
- No pixel verification (catalogue-level census, no individual claims).
  Latent test not applicable (multi-epoch medians over at least 150+450
  exposures; no single-date faint-source claim). PR898 read-only caveat above.

## Draft/staging (frozen)
Measurement entry, no new-object claims. House credit Muse Ember 1.1 format
(as lmcmira and crowding): discoverer three names; credit found_by and
measured_by with Muse Ember 1.1 (AI agent). Staging at most 95 files, under
4 MB total, at most 500 KB per file, at most 150 KB per image,
short_description at most 120 chars; staging script fails on either limit and
on leftover local paths, with planted-bad-file proof in scratch dry run;
offline validator recorded. No git/PRs/publishing by this agent.

## Amendments
None at freeze. Any later change appended dated, with what had been seen.

## Amendment A1, 2026-12-12 (after step-zero audit and first census run; no box changed)
Seen before this amendment: Tier P radius quantiles (max 0.422 deg, 98.7% within
0.4 deg) and the parentS-matched OGLE denominators (e.g. OSARG RGB 42 matched
of 3536 ext rows), which collapse because common_valid/sn/sharp cuts unrelated
to colour remove most bright saturated controls.
Changes (descriptive only, box G and tiers unchanged):
- Frozen annuli retained and reported as-is (outer bins essentially empty).
  Finer descriptive radius bins (below 0.15, 0.15-0.25, 0.25-0.35, above 0.35
  deg) added for Tier P fraction/density comparison, labelled descriptive.
- OGLE positive-control colour capture also computed on the common-matched
  sample (step-zero denominators), in addition to the parentS-matched counts.
  Both denominators are reported; neither is tuned.
