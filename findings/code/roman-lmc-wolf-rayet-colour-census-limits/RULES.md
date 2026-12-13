# muse_lmcwr frozen rules - frozen 2026-12-13, BEFORE any WR box was counted (01_select.py)

## Novelty (checked first, stop-if-duplicate passed)
Skydex index work/skydex_index/findings.csv: no Wolf-Rayet census or WR
colour search for programs 1018/1006. grep of progress*.md for "wolf":
only the wave-1 grism row (WR listed as one emission class among several,
PFAC 1084 grism spectroscopy, PR726) and the failed LMC grism geometry
(PR759, program 1028 grism - a different route, no grism data used here).
ls code/muse_*: no muse_lmcwr existed. Closest distinct work:
- muse_lmcbe (PR929): Be-proxy search in the same field. Faint hot-star
  parent 17.5<=F158<=23, blue cuts F062-F158<=0/F087-F158<=0/F106-F158<=0,
  IR-excess thresholds F158-F213>=-0.45/F158-F184>=-0.22. Real 1667 vs
  shuffle 21301+-126 (no excess). Boundary: lmcbe is a faint Be-disk
  proxy on an unsaturated parent; it excludes the bright regime where
  WR stars live (F158<17.5) and uses looser blue cuts. This task is the
  bright WR regime, quantified below; overlap in the unsaturated tail
  is stated, not hidden.
- muse_lmcpn (PR946): PN colour box; WR appears only as a contaminant
  class (its cone used otype WR, which SIMBAD TAP rejects - see audit
  note below; WR pass rate there is not a WR census).
- muse_lmcrgb (PR940): red RGB/AGB CMD census (F106-F158>=0.15), disjoint
  by colour; its saturation measurements and matched flow are reused
  read-only here.
- muse_grism / muse_grism_lmc: dispersed-light route (LMC geometry
  failed on all 18 detectors, PR759). No grism data are used here.
If a duplicate Roman WR census is found later, stop and hand off.

## Step-zero audit (00_stepzero.py, aggregates only, seen before freezing)
- Program 1018: 865 exposures, ALL F146 (217 on 2026-11-17, 648 on
  2026-11-29/30; 101345 L4 cats in f146, none in any other filter).
  Centre ~(80.35,-69.56). **1018 alone gives NO colour.**
- Program 1006: 8 filters in every pointing (17082-17083 L4 cats/filter).
  Colours via pointing visit 01001001 idx 047 (centroid 80.404,-69.561,
  0.0078 deg from 1018 centre; lmcbe choice), exposure starts
  2026-11-09T13:27 to 2026-11-10T00:29. Colours precede 1018 by 8-20 d
  and span hours within 1006; stated limitation (WR winds vary, but
  WR colours are far less time-critical than Be disks).
- Primary matched flow (read-only reuse, provenance as lmcrgb):
  work/muse_lmcrgb/matched_all.parquet = lmcmira epochs_all (1018
  positional join, per-star sat1/sat2 = fraction of saturated-flagged
  1018 exposures per epoch) x lmcvar colors.parquet (1006 eight-filter
  mags/SN joined on det,sid=date-B row). 1861129 rows; 815526 common;
  745251 common_valid (n1>=150, n2>=450). sid is the date-B row index,
  never joined across dates (lmcmira Amendment A1 lesson).
  Cross-check flow: muse_lmcbe sample_01001001_047.parquet (single-
  exposure 1006 cats matched 0.5as to F146 seed; 1840579 rows,
  1544911 in1018-hull) used ONLY for the WR positive-control footprint
  test and audit aggregates, not for census counts.
- Saturation MEASURED in this flow (saturation_by_m158.csv, common_valid,
  both-epoch unsat = sat1<=0.2 AND sat2<=0.2): fraction 0.000 for every
  0.5-mag bin F158 13.5-17.5 (n=12..6138/bin), 0.035 at 17.5-18.0,
  0.929 at 18.0-18.5, >=0.99 at 18.5-20.0, 0.90-0.97 at 22-23.5.
  Colour completeness (finite+SN>=5 in F062/F158/F184/F213) is 0.99 at
  F158<=19.5 and falls faintward (0.65 at 22-22.5, 0.20 at 22.5-23).
  1006 saturation is NOT directly flagged in colors.parquet; per-star
  1018 sat1/sat2 plus the F158>=18 boundary is the stated proxy, exactly
  as lmcrgb Tier P. Consequence for WR: known WR stars are bright
  (below) and sit where the unsaturated fraction is ~0, so a clean
  unsaturated WR census does not exist in these catalogues. Scope is
  therefore two tiers (below), with NO per-star claim from the
  saturated tier.
- Model colours (model_colours.csv; Planck f_nu at Roman pivots
  0.620/0.868/1.063/1.293/1.464/1.577/1.842/2.132 um; wind = free-free
  nu^0.6 component scaled w x photosphere at F158; dust = 800K BB
  normalised at F213): pure hot photospheres (20-150 kK, wind 0)
  F062-F158=-1.59..-1.98, F087-F158=-1.07..-1.27, F106-F158=-0.73..-0.84,
  F158-F184=-0.30..-0.33, F158-F213=-0.59..-0.65. Wind w=1:
  F158-F184=-0.20..-0.21, F158-F213=-0.37..-0.40, blue colours redden
  by ~0.25-0.45 mag. Wind w=3: F158-F184~-0.15, F158-F213~-0.29.
  Dust (WC-like): F158-F213=-0.22..+0.06. Line dilution (flat-continuum
  approx): a 50nm-EW line brightens its band by ~0.13-0.21 mag
  (F062 ~0.20), i.e. WR emission lines push F062-F158 and F158-F213 in
  the box direction; no narrowband identification is made from this.
- Empirical calibration disclosed (NOT used to tune thresholds):
  SIMbad cone045 (r=0.45deg at 80.3867,-69.5657, lmcbe centre) matched
  <1as to matched_all: Em* 19 (med F158 16.45, F062-F158 -0.90,
  F158-F213 -0.35, F158-F184 -0.16, both-unsat frac 0.053), Be* 1,
  PN 16, HII 4. Most bright emission-star controls are saturated -
  the same regime WR stars occupy.
- SIMBAD otype correction (dated, before freezing): the SIMBAD otype
  for Wolf-Rayet stars is WR* (with star). otype=WR is rejected by
  SIMBAD TAP ("Unknown object type"). The first step-zero run used
  WR and returned a TAP error masquerading as an empty cone; this was
  caught by a must-return control (BAT99 109, WN5h, otype WR*) and
  both earlier agents (lmcbe/lmcpn cones) used the invalid WR value.
  00_stepzero.py was patched and rerun before any counting. NGC 6543
  must-return control passes in the same session.
- Positive-control sample (frozen definition): SIMBAD otype WR*,
  cone r=2.0deg at (80.3867,-69.5657): 107 rows. HD 35517 (WC4+O) is
  the ONLY WR* within 0.45deg (sep 0.218deg from cone centre); next
  nearest are 0.45-0.52deg, outside the 1018 footprint square.
  Matched <1as: to matched_all 0 of 107 (nearest row 7.5as away -
  the star is absent/fragmented in the 1018 search-star list); to
  lmcbe in1018 sample 1 of 107 (HD 35517 at 0.51as, whose nearest-row
  fluxes are fragmented: no F158/F213 flux, wild F184). Footprint
  WR sample is therefore n=1 with no clean catalogue colours. This
  is reported as the recovery denominator, not tuned away.

## Frozen scope (derived from audit, before box counting)
- TIER U (unsaturated tail, primary claimable tier): matched_all
  common_valid + finite mags F062/F087/F106/F129/F158/F184/F213 +
  SN(F158)>=10, SN(others)>=5 + sharpness 0.30-1.30 + ext==False +
  nn>=1.2as + sat1<=0.2 AND sat2<=0.2 + 18.0<=F158<=23.0.
  Any per-star candidate claim can only come from this tier, after
  pixel verification and catalogue disposition.
- TIER S (saturated-inclusive diagnostic): same parent WITHOUT the
  sat cut and WITHOUT the F158>=18 boundary (13.0<=F158<=23.0).
  Counts per 0.5-mag bin with the measured both-unsat fraction per
  bin. No Tier S star is claimed, named as WR, or pixel-promoted;
  fluxes in the saturated bins are unreliable (lmcrgb lesson).
No completeness correction is applied.

## Frozen WR colour box (all cuts required, both tiers)
  F062-F158 <= -0.50
  F087-F158 <= -0.30
  F106-F158 <= -0.20
  F158-F213 >= -0.40
  F158-F184 >= -0.20
  each IR colour >=3 sigma above its threshold (sigma from SN columns:
  sigma_mag=1.08574/SN, propagated in quadrature)
  nearest parent neighbour nn>=1.2as (in parent definition)
Justification: every wind w>=1 model (20/40/80/150 kK) and every dust
model passes both IR thresholds; every pure-photosphere model fails
both. Blue cuts admit all wind models (wind3 F062-F158=-0.95..-1.14)
with margin for line emission and mild reddening, and are stricter
than lmcbe (<=0) because WR photospheres are far hotter than Be stars:
the degeneracy with reddened hot stars, hot+cool blends, sgB[e]/Herbig,
PN/HII cores and mismatches is explicit - colours alone never prove
WR status, and "candidate" wording is the strongest used anywhere.

## Controls (frozen, same parents/box)
- Shifted IR boxes: both IR thresholds shifted +0.30/+0.15/-0.15/-0.30.
- Photospheric mirror: blue cuts unchanged, F158-F213<=-0.60 AND
  F158-F184<=-0.45 (lmcbe mirror values).
- Shuffle x20 (seed 20261212): within the blue-pass subset of each
  tier, F184 and F213 mags+SN permuted independently within
  (detector, integer F158 bin); IR colours/errors recomputed.
- Locus fraction: blue-pass subset beyond both IR thresholds before
  the 3-sigma cut, per tier.
- Contaminant pass-through: cone045 Be*/Em*/PN/HII/sg* matched <1as
  through colour-only and full-tier cuts (rates in tables).

## Positive control (frozen)
SIMBAD WR* cone r=2.0deg (107 rows): matched <1as to matched_all
(denominator A) and to lmcbe in1018 sample (denominator B, HD 35517
only). For each: fraction with finite colours in box filters,
fraction passing colour-only box, fraction in Tier U, fraction in
Tier S. Recovery is an output, not a tuning target. Wide-cone WR
outside the footprint are NOT in any denominator (stated).

## Pixel verification + latent (frozen)
Tier U passers only. Cap: ALL Tier U passers if <=60, else top 60 by
min IR significance (stated truncation). L2 cal cutouts via
code/lmc/calcut.py in the 1006 pointing (F062/F146/F158/F184/F213):
peak SN>=5 in central 7x7px, peak within 3px of centre, nearest
catalogue source <1as in that filter. Adapted latent check: passer
catalogued SN>=5 in the earliest filter exposure on its detector;
the full same-detector predecessor-pixel test is recorded as NOT
CHECKED unless run. Tier S passers receive NO pixel verification and
NO per-star claims (saturated diagnostic counts only).

## Catalogue disposition (frozen)
Per pixel-checked Tier U passer: SIMBAD cone045+WR* local match <2as
and +60as Dec-shifted control cones; Skydex index match.py.
Dispositions: known WR (WR* <2as); other emission (Be*/Em*/PN/HII);
other catalogued (sg*/other cone match); artefact (pixel FAIL);
unmatched pixel-pass (reported unmatched, never promoted to WR).
Tier S passers: SIMBAD local-match counts tabulated in aggregate
only, labelled diagnostic.

## Draft/staging (frozen)
House credit: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by and
measured_by those names + "Muse Ember 1.1 (AI agent)" (singular).
Staging <=95 files, <4MB total, <=500KB/file, <=150KB/image;
short_description line <=142 bytes; planted-file proof of the
leftover-path test (account-string plant; path plants are stripped
by the stage sed by design, as in lmcrgb); offline validator exit 0.
No git/PRs/publishing by this agent.

## Amendments
- 2026-12-13 (before freezing, above): SIMBAD otype WR -> WR*
  correction after the BAT99 109 must-return control exposed a TAP
  error in the first step-zero run. No box was counted before this.
(none after freeze; any later change will be dated here with what had been seen)

## Post-freeze debug amendment (2026-12-13, before pixel stage; thresholds unchanged)
- Shuffle control bug found after first 01 run: np.unique return order was
  used backwards, so permutation groups were empty and every shuffle
  reproduced the real count (sd=0 diagnostic). Fixed to
  uniq,codes=np.unique(...). The box, parents and passers are untouched
  by this fix; rerun must reproduce n_box U=10, S=13 exactly, only the
  shuffle control (and the crashed lmcbe-flow WR-control row, a
  mismatched-length detail frame) change. If rerun counts differ, stop.

## Post-freeze debug amendment 2 (2026-12-13, pixel stage; criteria unchanged)
- First pixel run assumed the 1018 detector number (matched_all det)
  equals the 1006 pointing detector. Wrong: pointing 01001001/047 is
  rotated/translated relative to 1018, so e.g. a 1018 wfi06 passer sits
  on 1006 det 09 (nearest catalogue separations 67-319as exposed this).
  The run was killed before any verdict was used. Fix: the covering
  1006 detector is determined by sky position via the read-only lmcbe
  sample (nearest row <2as); passers with no sample row <2as are
  recorded as no-1006/047-coverage (pixel NOT CHECKED, reason stated).
  Peak/SNR/offset/separation criteria are unchanged.
