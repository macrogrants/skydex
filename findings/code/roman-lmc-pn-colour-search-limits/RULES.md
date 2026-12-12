# muse_lmcpn frozen rules — frozen 2026-12-12, BEFORE survivor counting (03_select.py)

## Step-zero filter audit (frozen content; code/muse_lmcpn/00_stepzero.py -> work/muse_lmcpn/stepzero_audit.txt)
- Program 1018: 865 exposures, ALL F146 (data/index/exposures_1018.csv; 1018 L4
  _cat.parquet by filter: f146=101345, no other filter). Dates 2026-11-17 and
  2026-11-29/30, one pointing ~(80.35,-69.56). **1018 alone gives NO colour.**
- Program 1006 covers the same field in 8 filters (17082-17083 L4 cats/filter,
  2026-11-09/10). Colours come from pointing visit 01001001 idx 047 (centroid
  80.4038,-69.5607; 0.0078 deg from the 1018 centre), 18 detectors x 8 filters,
  restricted to the 1018 footprint (convex hull of the 1018 date-B search stars),
  exactly as in muse_lmcbe. The matched 8-filter sample (work/muse_lmcbe/
  sample_01001001_047.parquet, built by muse_lmcbe/02_build.py: F146 seed sources
  matched to the other seven filters at 0.5 arcsec per detector) is reused
  READ-ONLY; provenance recorded here and in 02_parent.py. Colours precede the
  1018 epochs by 8-20 days; PNe are effectively non-variable on that gap.
- No Roman WFI narrowband exists. PN lines fall in broad bands: F062 (480-730 nm)
  contains [OIII]4959,5007, H-beta, [NII], H-alpha, [SII]; F087 contains [SIII]9069;
  F106 contains HeI 1083 + Pa-gamma; F129 contains Pa-beta; F146 contains
  HeI/Pa-gamma/Pa-beta; F158 contains none of the main lines; F184 none;
  F213 contains Br-gamma. Dilution (pn_dilution.csv, flat-continuum approx):
  cumulative EW 20 nm in F062 -> -0.084 mag; 50 nm -> -0.198 mag; 100 nm -> -0.365 mag.
  A 0.05-mag signal needs cumulative EW 11.8 nm in F062 (12.5 nm in F106,
  15.3 nm in F129, 23.0 nm in F213). A PN can plausibly reach tens of nm cumulative
  EW in F062 and several nm in F106/F129, unlike a Be star (H-alpha EW 0.5-4 nm,
  i.e. <0.02 mag in F062; see muse_lmcbe step-zero).
- PN model colours (model_colours_pn.csv; Planck f_nu at pivots, reddening
  A_lam = Av*(lam/0.55)^-1.7*0.83 approx, plus line-boost scenarios weak/mod/strong,
  a flat-f_nu free-free component at 0/0.5/1.0x the stellar F158 flux, and dust
  blackbodies at 150/200 K contributing 0/0.5/2x the F213 flux):
  * Pure hot central stars (30-150 kK, Av=0): F062-F158=-1.75..-1.98,
    F087-F158=-1.16..-1.27, F106-F158=-0.78..-0.85, F158-F184=-0.31..-0.33,
    F158-F213=-0.61..-0.64. Av=2 reddening moves F062-F158 to -0.68..-0.90 but
    F158-F213 only to about -0.50..-0.53.
  * Full PN flavours at 50 kK (all line/free-free/dust combinations):
    F062-F158=-2.20..-1.30, F087-F158=-1.24..-0.77, F106-F158=-0.98..-0.48,
    F129-F158=-0.67..-0.23, F158-F184=-0.33..-0.13, F158-F213=-0.62..+0.94.
    The IR colours reach >=-0.22 (F184) / >=-0.45 (F213) only when free-free
    and/or dust is present; a dust-free, low-density PN with lines only stays at
    the pure-star IR colours and FAILS the frozen IR cuts (stated sensitivity loss).
  * Comparison stars: 15 kK B star Av=0 has F062-F158=-1.43 (also very blue);
    10 kK Av=0 -1.07; 6000 K Av=0 -0.25 with F106-F158=-0.34.
- **Plain degeneracy statement: PNe selection via these broad colours is**
  **degenerate.** The same signature (line-boosted F062/F106/F129, free-free/dust
  IR excess at F184/F213, blue hot continuum) is produced by HII regions (same
  lines and dust, typically larger/brighter), Be/Em* stars (Pa/HeI lines plus a
  decretion-disk IR excess), WR stars, YSOs, compact red galaxies and crowded-field
  catalogue mismatches/blends. No narrowband [OIII] or H-alpha measurement exists
  in this release to break the degeneracy. Colours alone cannot prove a source is
  a PN. The deliverable is therefore the measured known-PN recovery rate through
  the frozen box, the HII/Be*/Em* contaminant pass rates through the same box, and
  real-vs-control counts; if the box cannot isolate PNe, the deliverable is a
  scoped no-go limits entry proving it with those counts. "Candidate" wording only.

## Disclosure of what was seen before freezing
Step-zero inventory, dilution and own model colours (00_stepzero.py); SIMBAD cone
counts from the own TAP query (01_simbad.py, NGC 6543 must-return control passed:
cone r=0.45 deg gives PN 34, HII 27, Em* 46, Be* 3); and, from the earlier
muse_lmcbe work read for this task, its published locus/recovery results and its
SIMBAD-matched control table (which contains PN rows matched to the same sample).
No survivor from the frozen box below was counted or listed before this freeze.
The box thresholds are set from the model colours above, NOT tuned to the PN
control colours; the PN recovery rate is an output, not a tuning target.

## Frozen parent sample (02_parent.py definition, frozen here)
Read-only reuse of the muse_lmcbe matched sample for pointing 01001001/047.
Parent: in1018 (inside convex hull of the 1018 date-B search stars);
S/N>=10 in F146 and F158; S/N>=5 in F062/F087/F106/F129/F184/F213;
sharp_f146 in [0.20,1.60] (wider than muse_lmcbe, to admit marginally resolved
PNe; no is_extended cut, morphology recorded instead);
17.5<=m_f158<=23, AB=31.4-2.5log10(psf_flux/nJy).
Locus percentiles of this parent are calibration only (02_parent.py).

## Frozen selection (all required)
- F062-F158 <= -0.90  (PN flavours -1.30..-2.20 unreddened pass; Av=2 hot stars
  and <=10 kK stars at Av>=0.5 fail; 15 kK B stars pass — stated degeneracy)
- F087-F158 <= -0.55  (PN flavours -0.77..-1.24 pass)
- F106-F158 <= -0.40  (PN flavours -0.48..-0.98 pass; 6000 K Av=0 at -0.34 fails)
- F129-F158 <= -0.15  (PN flavours -0.23..-0.67 pass)
- F158-F213 >= -0.45 and F158-F184 >= -0.22, each >=3 sigma above its threshold
  (errors propagated from catalogue flux errors). Justification: pure hot-star
  photospheres (-0.61..-0.64 / -0.31..-0.33) fail both; PN flavours with
  free-free and/or dust pass (e.g. 50 kK lines_mod ff=0.5: -0.37 / -0.21).
- nearest parent neighbour >=1.2 arcsec.
Morphology (sharp_f146, ext_f146, r50_f146) is recorded for every passer and for
the PN controls but is NOT part of the box.

## Controls (frozen)
Shifted boxes: both IR thresholds shifted by +0.30/+0.15/-0.15/-0.30 mag, all
other cuts identical. Blue mirror: same blue cuts with F158-F213<=-0.65 and
F158-F184<=-0.35. Shuffle x20: F184/F213 fluxes+errors permuted within
(detector, integer m_f158 bin) among the blue parent (seed 20261212).
Locus contamination: fraction of the blue parent beyond the IR thresholds
without the significance/nn cuts.
Contaminant pass rates: SIMBAD HII, Be*, Em*, WR controls through the identical
box (same colour/significance cuts; parent-stage denominators stated).

## Positive control (frozen; headline deliverable)
SIMBAD PN matched <1 arcsec to the full matched sample, with measured colours:
report the staged denominators — in cone, matched <1 arcsec, in1018, in parent,
with colours, passing the frozen box. Recovery rate = pass / (in1018 matched
with colours), and also pass / in-parent, stated per stage. Bright controls
below the parent magnitude range are counted in the matched denominator and
their parent-stage exclusion stated. Same staged rates for HII/Be*/Em*/WR.

## Pixel verification + latent (frozen)
Cap: **172 passers maximum** pixel-verified; if passers exceed 172, the top 172
by minimum IR-colour significance ((colour-threshold)/error, min over F184/F213),
stated; if fewer, all passers. L2 cal cutouts (range-read via code/lmc/calcut.py)
for the 1006 pointing in F062/F146/F158/F213: peak S/N>=5 within the central
7x7 px, peak within 3 px of centre, per-filter catalogue match <1 arcsec.
Adapted latent check (as muse_lmcbe): passer must be catalogued at S/N>=5 in the
earliest filter exposure on its detector (1006 exposure-times file from
muse_lmcbe); the full same-detector predecessor-pixel test on the preceding
mosaic exposure is recorded as not checked unless run.

## Catalogue disposition (frozen; per passer, all passers)
Nearest SIMBAD cone object (own cone sample) within 2 arcsec: known PN;
known HII; known Be*/Em*/WR emission star; other catalogued object; or unmatched.
Pixel-verified subset additionally: artefact (pixel fail) overrides; unmatched
pixel-passers are reported as unmatched pixel-pass, never promoted to PN.
Skydex index via match.py (per-passer csv for the pixel-checked subset).
Passers beyond the pixel cap are dispositioned by catalogue only and marked
"pixel not checked (cap 172)".

## Draft/staging (frozen)
House credit (three names + Muse Ember 1.1). Staging <=95 files, <4 MB total,
<=500 KB/file, <=150 KB/image, short_description <=120 chars; planted-file
proof of the leftover-path test; offline validator. No git/PRs/publishing.

## Boundaries
NOT the grism route: program-1028 LMC grism geometry failed frozen validation on
all 18 detectors (PR759); no grism data are used. Distinct from muse_lmcbe
(PR929 queue: Be-star IR-excess proxy on the same 1006 colours, blue cuts
<=0.00, no PN recovery reported, 1667 passers vs shuffle 21301+-126) — this task
uses a PN-specific very-blue box, PN recovery as headline, and HII/Be contaminant
rates through the identical box. Distinct from the PFAC grism emission candidates
(PR726, spectroscopic, different field) and from carbon-star/red-compact searches
(cool-star redness; this box requires very blue optical colours).

## Amendments
(none; any later change will be dated here with what had been seen)
