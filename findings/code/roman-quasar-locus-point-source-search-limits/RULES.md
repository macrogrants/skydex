# muse_qsolocus RULES - frozen 2026-12-12 (before any general passer count)

Search: quasar-locus point-source candidates, z~1-2.5 colour-consistent only
(no redshift claimed from colours alone), in Roman programs 1062 and 1084
(primary), 1049 (secondary single-colour tier, reported separately).
Folders ONLY: code/muse_qsolocus/, work/muse_qsolocus/, skydex/muse_qsolocus/.
No edits to others, skydex_repo, progress files; no git/PRs/publishing/reports.
Cap 1 computing worker; nice -n 19 ionice -c3; threads=1 in shell and script tops
before numpy/scipy; under 20 GB per process; start a worker only while 1-min
load is below 27, nothing at 32 or above. Draft credit: Muse Ember 1.1 only.

## 1. Novelty check FIRST (done before this freeze)
Read AGENTS_COMMON.md, progress-muse.md (xray PR761), README Skydex table, RULES
of overlapping searches, skydex_repo findings grep for quasar colour/locus.
No existing entry does exactly this (detected-in-all-bands point-source
z~1-2.5 quasar colour locus). Boundaries in every output:
- highz (PR627): z>=6.5 DROPOUTS absent in blue (SN<2 blueward of break),
  B4 caps F158-F184<=0.45, mostly extended. Here detection SN>=8 required in
  every required filter. DISJOINT.
- redcompact (PR745): F158-F184>=0.80 extremely red. Here F158-F184<=+0.45. DISJOINT.
- bluecompact (wave 4): very blue AND extended primary tier; point-like very
  blue counted separately, never promoted. Here point-like ext_f158<0.2 and
  primary colour >=-0.40/-0.50. Residual hot-star corner dispositioned star.
- xray (PR761): counterparts of archival X-ray sources by position. Here
  Roman-only colour selection, no X-ray input. DISJOINT selection.
- lensedqso (PR740): blue point-source multiples around lens galaxies.
  Here single isolated point sources, neighbour and pixel cuts. DISJOINT.
- close-quasar-pair (PR618/647/839): companions around known quasars.
  qsopair parents.csv used here only as positive-control/known catalogue.
- wdseq (wave 6): white-dwarf CMD sequence. Overlap is hot-star/WD corner;
  dispositioned star here.
STOP condition met nowhere: proceed.

## 2. Scope (final)
- 1062 EDFS/HLTDS demo (program number used): PRIMARY, filters F062 F087 F106
  F129 F158 F184. Parent highz masters work/highz/master/1062_*.parquet (read-only).
- 1084 PFAC: PRIMARY, filters F087 F106 F129 F158 F184 (no F062).
  Parent work/highz/master/1084_*.parquet. F087 sparse (15/63 point controls
  finite), so Tier A = F087 available, Tier B = weaker box without F087.
- 1049 COSMOS: SECONDARY single-colour, never pooled. Only F062+F158.
  Parent redcompact sample_1049.parquet (read-only, aper02 EE fluxes).
  One colour cannot separate stellar locus; expected contamination-dominated.
Magnitudes AB = 31.4 - 2.5log10(flux_nJy). 1062/1084: master psf_flux.
1049: aper02 divided by EE (F062 0.80, F158 0.62).

## 3. Calibration seen BEFORE this freeze (nothing else)
Theory (00_theory.py): power law alpha=-0.5 gives F062-F158=+0.51,
F087-F158=+0.32, F106-F158=+0.22, F129-F158=+0.11, F158-F184=+0.08;
alpha -0.2..-0.8 spans F062-F158 +0.20..+0.81. Av=1 reddening adds +0.65 to
F062-F158. Blackbodies: 4000K +0.89/-0.01 (F062-F158/F106-F158), 5000K
+0.20/-0.21, 6000K -0.25/-0.34. QSO locus: moderate positive long colour,
small positive F106-F158, near-zero F158-F184; between hot stars (negative)
and bulk G/K locus (1062 bright stars F062-F158 median +1.76, q05 +0.03,
per wdseq calibration file read pre-freeze).
Positive controls (01_positive.py run pre-freeze): qsopair parents z1-2.5
matched under 2 arcsec. 1062/F09 44/44, 39 point-like: F062-F158
q05/25/50/75/95=-0.14/0.06/0.24/0.37/0.89, F106-F158=-0.22/-0.13/-0.04/0.19/0.38,
F158-F184=-0.20/-0.18/-0.16/0.21/0.43, m158 median 20.4 (mostly Gaia-QSO,
blue-selected; recovery overstates red-QSO recovery, stated).
1084/F34 72/72, 63 point-like: F106-F158 (n=41)=-0.26/-0.11/0.05/0.19/0.32,
F087-F158 (n=15)=-0.43/-0.06/0.06/0.20/0.38.
1049/F19 1472/1541 matched, far redder (ext<0.5 F062-F158 median +0.88):
mostly Chandra/VLA host-dominated AGN, not blue point-like population.
Recovery reported per catalogue subset (1049), never pooled.
No general-sample passer count or cutout examined before this freeze.

## 4. Frozen clean sample (1062/1084)
finite psf_flux>0 in every required filter; aper02 SN (f2/e2) >=10 in F158,
>=8 in F106 and primary blue (F062 1062; F087 1084 Tier A), >=5 in F129/F184
where required; point-like ext_f158<0.20 AND ext_f106<0.50; NO image_flags
cut (record fractions); ndet_f158 recorded, primary requires ndet>=2 (others
in funnel); mag tiers by m158 A 19-23, B 23-25, C 25-26.5; m158<19 counted/excluded.
1049 clean: ext_f158<0.5, SN>=8 F158, >=3 F062, finite, same tiers (EE m158).

## 5. Frozen locus boxes
1062 PRIMARY: F062-F158 in [-0.40,+1.05] AND F106-F158 in [-0.35,+0.50]
AND F158-F184 in [-0.35,+0.45].
1084 Tier A (F087 SN>=8): F087-F158 in [-0.50,+0.60] AND F106-F158 in
[-0.35,+0.50] AND F158-F184 in [-0.35,+0.45].
1084 Tier B (no usable F087): F106-F158 in [-0.10,+0.40] AND F129-F158 in
[-0.15,+0.35] AND F158-F184 in [-0.35,+0.45]. WEAKER tier, promoted only if
pixel-clean, catalogue-unmatched, mag tier A/B.
1049 SECONDARY: F062-F158 in [-0.40,+1.05].
Exact positive-control recovery computed in selection run, reported, not tuned.

## 6. Controls (per field x mag tier)
C1 shifted primary colour by +0.7, -0.7, +1.4 (same width, other cuts same).
C2 scrambled colours within (field x mag tier), seed 20261212, 10 realisations.
C3 extended gauge: same box/colours among ext_f158>=0.5.
C4 stellar-locus contamination per mag tier: box fraction of clean sample and
C1 +0.7 count. Real <= shifted/scrambled in a tier = contamination-dominated
tier (scoped limit), regardless of individual clean-looking sources.
Positive control recovery through same clean cuts + box, per field/subset.

## 7. Pixel verification
All mag tier A/B passers if <=120 total, else brightest-first 120, remainder
catalogue-only never claimed. Method copied/adapted from redcompact/wdseq
precedents (record per candidate). Pass: single compact peak within
0.15 arcsec, PSF-like, present in >=2 filters, no neighbour within 1.2 arcsec
brighter than candidate-2mag, no spike alignment, not on edge/gap.
Latent test required for any promoted single-date/single-visit candidate;
multi-date candidates state epochs and not-applicable reason.

## 8. Catalogue checks (pixel passers)
Skydex match.py only (no rebuild). SIMBAD Harvard TAP and NED TAP cones
10 arcsec (2 arcsec noted), canary first (SIMBAD 3C273 field; NED ULAS
J1120+0641 field must return rows); failures = not checked + reason + date.
Local qsopair parents + F09/F34/F19 milliquas/desi/dr16q/gaiaqso csvs matched
under 2 and 10 arcsec. Dispositions: known QSO / star / galaxy / artefact /
uncatalogued candidate. No redshift beyond colour-consistent with z~1-2.5.

## 9. Deliverable / draft
Dispositioned candidate table with colours/mags/checks, or scoped limits with
control counts if contamination-dominated. Draft if warranted in
skydex/muse_qsolocus/ with staging script (<=95 files, <4 MB, <=500 KB/file,
<=150 KB/cutout, if-grep-then-exit leftover test proven with planted bad file
in scratch dry run, offline validator, Muse Ember 1.1-only credit).
Amendments: dated lines below stating what had been seen.

## Amendment 1, 2026-12-12 (after v1 run counts for 1062/1084; thresholds unchanged)
What was seen: v1 real and shifted counts per tier (funnel in select.log) and a
crash on writing 1084 passers (duplicate ndet_f158 column in keep list).
V1 scramble permuted whole colour vectors as a block, which leaves box counts
invariant by construction (scramble == real exactly) - a vacuous control.
Fixes, both with frozen thresholds unchanged: (a) scramble now permutes each
colour independently within (field x mag tier), breaking colour-colour
correlations, 10 realisations seed 20261212; (b) keep-list deduplicated.
For 1049 (single colour) any within-tier permutation leaves the count
invariant; C2 is reported for 1062/1084 only and 1049 relies on C1/C4.
Rerun is deterministic for real/shifted counts.

## Amendment 2, 2026-12-12 (pixel sample; after seeing only the sample mag range)
Brightest-first 120 tier A/B passers pile at the tier-A boundary:
m158 19.000-19.077 for all 120 (saturation-risk bright stars, uninformative
for the QSO locus whose controls sit at m158~20.4). No cutout had been
inspected. Amendment BEFORE pixel checks: pixel sample = brightest-first
120 tier A/B passers with m158>=20.0 (still brightest-first, still capped
at 120, remainder catalogue-only). Frozen boxes/counts unchanged.
