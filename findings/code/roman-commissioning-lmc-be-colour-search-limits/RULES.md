# muse_lmcbe frozen rules — frozen 2026-12-12, BEFORE survivor counting (04_select.py)

## Step-zero filter audit (frozen content)
- Program 1018: 865 exposures, ALL F146 (data/index/exposures_1018.csv; 1018 L4
  _cat.parquet by filter: f146=101345, no other filter). Dates 2026-11-17 and
  2026-11-29/30, one pointing ~(80.35,-69.56). **1018 alone gives NO colour.**
- Program 1006 covers the same field in 8 filters (17082-17083 L4 cats/filter,
  2026-11-09/10). Chosen pointing: visit 01001001 idx 047 (centroid
  80.4038,-69.5607; 0.0078 deg from the 1018 centre), 18 detectors x 8 filters;
  per-filter exposure times span 2026-11-09T13:27 to 2026-11-10T00:29
  (exposure_times.json) — colours are not simultaneous to better than hours,
  and precede the 1018 epochs by 8-20 days. Be disks vary, so a 1006 colour is
  not a 1018-epoch colour.
- No Roman WFI narrowband exists. H-alpha 656.3 nm falls only in broad F062
  (480-730 nm, width 250 nm). Dilution (halpha_dilution.csv, flat-continuum
  approx): EW 5 A -> 0.002 mag; 20 A -> 0.009 mag; 40 A -> 0.017 mag;
  100 A -> 0.043 mag in F062. A 0.05-mag signal needs EW=118 A in F062
  (456 A in F146, 186 A in F158, 230 A in F213). Pa-gamma/HeI (F106/F146),
  Pa-beta (F129/F146) and Br-gamma (F213) are diluted likewise.
  **Conclusion: no Roman broad-band colour acts as a usable H-alpha/emission
  proxy at catalogue precision. No emission-line identification is made.**
- Pivot scope (per brief): hot-star IR-excess proxy. Model colours
  (model_colours.csv, Planck f_nu at pivots): pure hot stars (10-25 kK) have
  F158-F213=-0.51..-0.60 and F158-F184=-0.25..-0.30; a strong disk
  (+35% at F213, +25% at F184) moves them to -0.33..-0.42 and -0.16..-0.21;
  a weak disk moves them by only ~0.03-0.08 mag. Reddening Av=2 moves
  F062-F158 by ~+1.1 mag but F158-F213 by only ~+0.11 mag.
  Explicit degeneracy: reddened hot stars, hot+cool blends, Herbig/sgB[e]/WR
  objects, dusty evolved stars, galaxies and catalogue mismatches occupy the
  same box. Colours alone cannot prove Be status; "candidate" wording only.
  If the positive control fails or controls match the real counts, the
  deliverable is documented no-go limits with the control counts.

## Disclosure of what was seen before freezing
Step-zero inventory + model colours (00_stepzero.py); SIMBAD cone counts
(01_simbad.py: NGC 6543 must-return control passed; cone r=0.45 deg gave
417 rows incl. Em* 46, Be* 3); aggregate stellar-locus percentiles and the
SIMBAD-matched control colours (03_locus.py: parent 690,817 of 1,840,579
sample rows; blue-locus medians F158-F213=-0.51, F158-F184=-0.23). No survivor
from the frozen box below was counted or listed before this freeze. The box
thresholds are set from the model colours above, NOT tuned to the controls;
the control colours are reported as calibration and the recovery rate is an
output, not a tuning target.

## Frozen selection
Parent (03_locus.py definition, frozen here): in1018 (inside convex hull of
the 1018 date-B search stars); S/N>=10 in F146 and F158; S/N>=5 in
F062/F087/F106/F184/F213; sharp_f146 in [0.30,1.30]; ext_f146<0.5;
17.5<=m_f158<=23, AB=31.4-2.5log10(psf_flux/nJy).
Box (all required): F062-F158 <= 0.00; F087-F158 <= 0.00; F106-F158 <= 0.00;
F158-F213 >= -0.45; F158-F184 >= -0.22; each IR colour >=3 sigma above its
threshold (errors propagated from catalogue flux errors); nearest parent
neighbour >=1.2 arcsec. Justification: every strong-disk model (10/15/25 kK)
passes both IR thresholds and every pure-photosphere model fails both; the
blue cuts admit hot stars reddened by Av<~2 and reject >=6000 K unreddened
and all cooler photospheres at F062-F158 (6000 K: -0.25 passes F062 but is
the stated blend/reddening degeneracy, not excluded by design).

## Controls (frozen)
Shifted boxes: both IR thresholds shifted by +0.30/+0.15/-0.15/-0.30 mag, all
other cuts identical. Blue mirror: same blue cuts with F158-F213<=-0.60 and
F158-F184<=-0.45. Shuffle x20: F184/F213 fluxes+errors permuted within
(detector, integer m_f158 bin) among the blue parent (seed 20261212).
Locus contamination: fraction of the blue parent beyond the IR thresholds
without the significance/nn cuts.

## Positive control (frozen)
SIMBAD Be*/Em* matched <1 arcsec, in1018=True, with measured colours: fraction
passing the same box (incl. 3-sigma IR requirements; errors from the catalogue
S/N columns). Denominator stated per otype. Bright controls below the parent
magnitude range are included in the control test as matched (their catalogue
colours are still measured) and the mag-range exclusion is stated.

## Pixel verification + latent (frozen)
All passers; contingency >60 passers -> top 60 by min IR significance, stated.
L2 cal cutouts (range-read via code/lmc/calcut.py) in F062/F146/F158/F184/F213:
peak S/N>=5 within the central 7x7 px, peak within 3 px of centre, per-filter
catalogue match <1 arcsec. Adapted latent check: passer must be catalogued at
S/N>=5 in the earliest filter exposure on its detector (exposure_times.json);
the full same-detector predecessor-pixel test on the preceding mosaic exposure
is recorded as not checked unless run.

## Catalogue checks + disposition (frozen)
SIMBAD 2-arcsec cones per passer (NGC 6543 must-return control in the same
session) and +60 arcsec Dec-shifted control cones; Skydex index via match.py
only. Dispositions: known Be/emission-line (SIMBAD Be*/Em* <2as); other
emission (PN/HII/WR); red star / other catalogued; artefact (pixel fail);
unmatched (reported as unmatched, never promoted to Be).

## Draft/staging (frozen)
House credit (three names + Muse Ember 1.1). Staging <=95 files, <4 MB total,
<=500 KB/file, <=150 KB/image, short_description <=120 chars; planted-file
proof of the leftover-path test; offline validator. No git/PRs/publishing.

## Boundaries
Not the grism route: program-1028 LMC grism geometry failed frozen validation
on all 18 detectors (PR759); no grism data are used. Distinct from PFAC grism
emission candidates (1084, spectroscopic), from muse_carbonstars/redcompact
(cool-star redness; this box requires blue optical colours), and from the
1018 WD/variable searches (different classes, F146 time series only).

## Amendments
(none; any later change will be dated here with what had been seen)
