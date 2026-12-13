# muse_wdbulge RULES — step-zero audit + frozen rules, dated 2026-12-13T02:41Z
# Written BEFORE any CMD-box passer was counted in program 1054. Amendments below
# carry their own dates; no box value may be changed after its subfield count runs.

## 0. Novelty check (done first; STOP criterion)
No bulge (1054) white-dwarf CMD search exists. Checked 2026-12-13:
- muse_wdseq (PR856): CMD WD-sequence search in 1049/1062/1084 ONLY (PFAC/EDFS/COSMOS),
  blue box, Gaia recovery 4/4 (1062), 8/12 (1084), 2 known in 1049; NO tier passed its
  frozen excess rule; zero new candidates. Boundary honoured here: this task is 1054 only,
  and the wdseq box values for shared filters are REUSED (not re-tuned), with wdseq cited
  as the deep-field precedent whose purity failure sets the prior expectation.
- muse_wdcool: cool/red WD box, 1062/1084 only. muse_wdvar/wdforced/wdpuls/wdms: variability
  or PFAC/Kepler samples, not a 1054 CMD search.
- 1054 searches on record: bulge time-series (code/bulge, F146 nights), bulgerrl (RR Lyrae
  periods), bulgeceph (Cepheid feasibility), bulgetransit (small transits), bulgecross
  (OGLE/VSX recovery census), eclipse PR903 (BLS EBs). Skydex repo findings for 1054/bulge:
  IR variables, eclipse limits, cepheid feasibility, RR Lyrae, recovery census — none is a
  WD CMD search. PROCEED (no duplicate).

## 1. STEP-ZERO AUDIT: 1054 filters per night (exposures_1054.csv, 942 exposures, 1 non-OK)
NOT F146-only. Per date x filter (exposure counts):
  2026-09-15: F146 60, F087 8
  2026-09-16: F213 12, F087 4
  2026-09-29: F146 154
  2026-09-30: F146 56, F087 30, F213 30   (co-pointed strip, identical ra/dec_ref ranges)
  2026-10-07: F062 84, F184 67
  2026-10-08: F184 17, F213 84
  2026-10-12: F106 84, F129 84, F158 84   (identical footprint ranges, same date)
  2026-10-19: F062 26, F213 28
  2026-10-20: F062 2, F184 28
Totals: F062 112, F087 42, F106 84, F129 84, F146 270, F158 84, F184 112, F213 154.
Two distinct sky programmes: (a) Sep F146 strip (ra 266.61-268.55, dec -30.13..-28.68,
6 fields along the diagonal, 66.4 s exposures); (b) Oct wide mosaic
(ra 264.88-269.02, dec -30.98..-27.34, 60.1 s), which contains the strip footprint.

## 2. STEP-ZERO AUDIT: catalogues already on disk (work/bulge/cat, read-only)
Compact per-detector-exposure .npz (psf/aper fluxes, ra_psf/dec_psf, nn_distance,
sharpness, is_extended, flags):
  f062: 954 files (53 exp x 18 det); f184: 954 (53x18); index polys: 954/954 paired
        detector pointings match <2 arcsec between F062 and F184 (Oct 7: 720 dets,
        Oct 19/20: 234). F062 x F184 co-pointed pairs are COMPLETE on disk.
  f087: 756 (42x18, full); f213: 2772 (154x18, full).
  f106/f129/f158: 7 files each ONLY — exposure _0001 dets wfi01/04/05, _0002 wfi04/05,
        _0003 wfi05/08 (visit segment 1018). The other 77 Oct-12 exposures per filter
        are NOT on disk; downloading them is out of scope for the 1-worker budget unless
        the pilot shows they are needed (recorded as a limit, not silently skipped).
  f146: 112 scattered files only (no complete co-pointed F146 subset on disk).
Consequence (frozen scope): primary subfields use ON-DISK co-pointed pairs only.
No new bulk downloads. Any L2 pixel read is ranged/small (sec.6).

## 3. STEP-ZERO: extinction degeneracy (stated honestly, before counting)
Fields lie within ~2 deg of the Galactic centre. Bulge line-of-sight A_V is of order
15-30 mag with strong small-scale variation. Approximate differential extinction per
unit A_V for Roman wide filters (used only for the degeneracy statement and the
injection grid): A(F106)-A(F158) ~ 0.21 A_V; A(F062)-A(F184) ~ 0.69 A_V;
A(F087)-A(F213) ~ 0.50 A_V.
- A bulge-distance (8 kpc) WD is reddened by ~3-6 mag in F106-F158 colour and
  ~10-20 mag in F062-F184, placing it far redward of every WD locus and at
  F062~35+ AB (invisible). NO bulge-distance WD selection is possible from these
  colours. Any claim of "bulge WDs" would be false.
- Only FOREGROUND WDs (little dust in front: d <~ 1-2 kpc in these low-latitude
  fields, A_V <~ 2) can sit near the unreddened WD locus: colour shift <~0.4 mag
  (P1) / <~1.4 mag (P2). Differential reddening across/between tiles smears even
  these along the reddening vector into the main-sequence locus.
- Crowding: F146 wfi01 single-exposure catalogue has 41,653 sources/detector;
  F062 wfi01 has 14,442. Nearest-neighbour distances are of order 1 arcsec, so
  blend contamination at the faint end is extreme and pixel verification is
  mandatory for any passer (sec.6).
FROZEN SCOPE (per brief, single-filter fallback not needed because colours exist):
blue point-source excess vs the in-field locus, with shifted/scramble/extended
controls and Gaia subset adjudication; NO distance claim and NO WD claim beyond
"locus-consistent foreground candidate" unless Gaia parallax independently
supports a WD. If no tier passes the frozen excess rule, the outcome is a scoped
limits/feasibility draft (documented no-go for CMD-only bulge WD selection),
which is a success outcome for this task, not a failure.

## 4. Frozen subfields, clean sample, boxes (P1 frozen now; P2 box by dated amendment)
Common clean sample (per subfield, measured not assumed): matched sources with
finite psf_flux>0 in every subfield filter; S/N>=10 (psf_flux/psf_flux_err) in the
red/reference filter and in the primary blue filter; >=8 in the secondary filter
where one exists; is_extended==False in the reference filter (single-exposure
catalogues: boolean per source); NO image_flags cut (OTHER_BAD_PIXEL lesson);
flag fractions measured and reported. Matching radius 0.3 arcsec (positions
ra_psf/dec_psf; astrometric scatter checked by the match-separation histogram,
reported). nn_distance from the reference-filter catalogue retained per source.
P1 (Oct 12 trio, 7 detector pointings/filter on disk): filters F106/F129/F158.
  C1 = m_F106 - m_F158 in [-1.5, +0.10]  (IDENTICAL to the frozen wdseq 1084 box;
  shared filters, reused deliberately as an a priori value, not tuned here).
  C2 = m_F129 - m_F158 <= +0.30 where F129 S/N>=8, else C2 = not-available (reported).
  Reference magnitude m158 (single-exposure psf AB = 31.4 - 2.5log10(flux_nJy)).
P2 (Oct 7 + Oct 19/20 F062/F184 pairs): C1 = m_F062 - m_F184, box to be frozen by
  dated Amendment A2 from blackbody theory colours + bright-locus calibration
  ONLY, before any P2 box count. Reference magnitude m184.
Magnitude tiers (both subfields, single-exposure pivots): A 18-23, B 23-25,
  C 25-26.5 (C counts-only). If a tier has <100 clean sources it is reported as
  unreachable, not as a null (single-exposure depth < coadd depth, unlike wdseq).
  m<18 excluded (saturation risk), counted in cutflow.
P3 (Sep F087/F213) is NOT in the primary scope: strip F146 cats are sparse on disk
  and F087-F213 has the second-worst extinction-per-baseline; recorded as not
  searched with this reason, unless P1/P2 both prove empty of clean sources, in
  which case a dated amendment may add it before any P3 count.

## 5. Frozen controls and claim rule
Controls per subfield x tier (reported with every real count):
  1. Colour-shifted boxes: C1 shifted +0.7 and -0.7 mag (same width/tiers/cuts);
     +1.4 mag red gauge.
  2. Independent C1 scramble within tier (seed 20261213, 20 permutations; C2 stays).
  3. Extended gauge: same box among is_extended==True sources (reference filter).
  4. Tile/locus gauge (P2): per-detector-pointing bright-locus median C1
     (m_ref 18-22, S/N>=10) — the differential-reddening map used in A2.
Claim rule (frozen, mirrors wdseq sec.7 adapted to single-exposure cats):
  A source is a CLAIMED candidate only if ALL hold: (1) in frozen box, clean,
  Tier A or B; (2) its subfield x tier passes: real exceeds mean(+0.7,-0.7 controls)
  by >=3 sigma Poisson AND real/mean >= 1.5; (3) C2 satisfied or not-available with
  limitation stated; (4) pixel check passed incl. latent test (sec.6); (5) Gaia
  check does not refute and Skydex 2-arcsec cone shows no existing entry; (6)
  nn_distance >= 1.0 arcsec. Exception: Gaia-supported passers in a failing tier
  are reported as "known-consistent recovery", never as new discoveries.
Gaia subset (frozen definitions, as wdseq sec.5): strict WD support requires
parallax>3 mas, parallax S/N>3, G<21, BP-RP<1.0, M_G>9.5 (M_G from parallax),
PM-propagated 2016.0->2026.8, match <2 arcsec. Refutation: matched source on the
MS locus (M_G<6 at BP-RP<0.8, or BP-RP>1.2 with M_G<8) with parallax S/N>3.
No match = inconclusive. Gaia via ONE sequential ESA DR3 TAP box query over the
1054 footprint preceded by a must-return canary cone; failure = "not checked".
Crowded-field Gaia incompleteness near the centre is stated wherever used.

## 6. Frozen pixel verification + latent test
Trigger: claim-eligible passers only; if none (expected), a labelled vetting sample:
brightest <=6 Tier-A passers per subfield (contamination demonstration, never claims).
Method (copied pattern from muse_wdseq calio/pixel): L2 cal ranged read of the
source exposure/detector; aperture r=4px (0.44 arcsec), border-median background.
Pass: single peak within 1.0 arcsec; centroid offset <0.3 arcsec; no second peak
within 1.0 arcsec >30% of aperture flux; growth aper(r6)/aper(r2) within the range
of >=5 bright isolated stars in the same exposure (measured per exposure).
Latent test (AGENTS_COMMON 2026-12-12): same detector/pixel in the 1-2 preceding
exposures (any filter): brightest L4 source within 6px; estimated latent
1.2e-4*flux_back1 (+0.19x again for back2) <20% of the source aperture flux = PASS.
Our colours are multi-filter averages, so a latent cannot create the colour, but a
latent-dominated pixel exposure fails the check. Saturation/bleed = fail.

## 7. Injections, draft, staging (frozen)
Catalogue-level injection: synthetic sources with theory WD colours (grid over
Teff and A_V reddening shifts per sec.3 coefficients) planted into copies of the
matched catalogues; box recovery fraction vs (Teff, A_V) reported. This measures
colour-selection recovery only; pixel-level completeness is NOT claimed.
Draft: limits/candidates entry in skydex/muse_wdbulge/roman-program-1054-* only if
a tier passes sec.5(2) or Gaia-supported recovery is found; otherwise a scoped
limits/feasibility entry stating the no-go with the measured controls. House credit:
Muse Ember 1.1 ONLY (all roles) in any draft (per current wave instruction; the
older three-name default in AGENTS_COMMON is superseded for this coordinator).
Staging: <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image; staging script
MUST fail if limits exceeded; planted-bad-file proof in a scratch dry run
(leftover-path grep written so set -e cannot skip it); offline validator exit
recorded. No git/PRs/submissions/reports anywhere. Own folders ONLY:
code/muse_wdbulge/, work/muse_wdbulge/, skydex/muse_wdbulge/.
Resource rule: cap 1 computing worker; nice -n 19 ionice -c3; thread vars =1 in
shell AND at script tops before numpy/scipy import; load gate: check 1-min load
before EACH launch, start only while <27, nothing at >=32 (task brief overrides
the wave-2 <26 figure with <27; the stricter <27 is used); <20 GB/process.

## Amendment A2 — 2026-12-13 (after calibration aggregates 03_calib.py + theory 01_theory.py; BEFORE any box count)
Calibration facts (bright-locus/depth aggregates only; no box passer inspected):
- P1 bright locus (clean, m158 18-22, n=124,658): F106-F158 median +3.187 (q05 +0.615);
  F129-F158 median +1.354. Unreddened WD locus per theory (01_theory.py, Planck AB):
  F106-F158 = -0.34 (6000K) .. -0.69 (15000K), RJ -0.86. The field locus is reddened
  ~3 mag in this colour (A_V ~ 14 at 0.21 mag per A_V).
- P2 bright locus (m184 18-22, n=2,662,460 pointing-rows): F062-F184 median +4.596
  (q05 +2.741). Per-pointing bright medians span 3.135..5.422 (q10 3.569, median-of-
  medians 3.953, q90 5.094): differential reddening across the mosaic is ~2.3 mag in
  F062-F184. Even the bluest pointing locus is ~3.5 mag redward of the hottest WD.
- Depth (single exposures, clean S/N>=10): P1 counts per 1mag fall 61,210 (18-19) ->
  456 (22-23) -> 20 (23-24); P2 2,212,114 rows (18-19, pointing-rows incl. overlaps)
  -> 236 (22-23) -> 4 (23-24). Tier B has 20 (P1) / 4 (P2) clean rows, Tier C zero:
  per RULES sec.4 these tiers are UNREACHABLE (clean<100 override), reported as such
  whatever the box arithmetic gives. Only Tier A is searchable.
Frozen by this amendment (values in results/box_frozen.json, consumed by 04_count.py):
- P1 box unchanged from RULES sec.4: F106-F158 in [-1.5,+0.10], C2 F129-F158 <= +0.30.
- P2 box from theory colours: F062-F184 in [-2.6,+0.20]. Rationale: Planck AB
  F062-F184 = -0.44 (6000K), -1.00 (8000K), -1.32 (10000K), -1.71 (15000K), +0.04 (5000K),
  RJ -2.35. Lower edge -2.6 sits below the RJ limit; upper edge +0.20 admits 5000K WDs
  and a 6000K WD reddened by A_V<~0.9. No second colour exists in P2 (stated).
- P2 primary sample: restricted to low-reddening pointings with bright-locus median
  F062-F184 < 3.60 (calibration q10=3.569; threshold frozen here from calibration
  aggregates only). All-pointings counts are reported as a gauge alongside.
- P2 rows are per-pointing matched rows (954 pointings incl. overlaps/repeats);
  unique-source counts are reported in the summary and are lower. Controls share
  the same duplication, so real-vs-control verdicts are unaffected.
- Extended-source gauge now reads the matched catalogues (03 clean excluded extended
  sources; an earlier draft of 04_count.py would have read the clean file — fixed
  before any count ran, recorded here).
No other rule changes. P3 remains not searched (no clean-source emergency arose).
