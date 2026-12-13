# muse_bdseq RULES — frozen 2026-12-13 03:23 UTC (BEFORE any bdseq box survivor count)

Search: L/T brown-dwarf CMD LOCUS census in programs 1062 (EDFS) and 1084 (PFAC),
the 1062/1084 audit pair used by muse_wdseq (PR856) and muse_wdcool. Roman-only
colours select a locus position; NO distance, absolute magnitude, spectral type
or Teff is claimed for any Roman-only passer (frozen wording in all outputs).

## Novelty check (done FIRST, before freeze)
- muse_ucdvar PR743: multi-epoch VARIABILITY of UCD candidates taken from the pm/ucd
  lists (motion/template-selected target lists; the UCDs themselves not re-claimed).
- muse_browndwarfvar PR943: within-visit VARIABILITY of pm UCD rows (Kepler 1087 +
  COSMOS 1049). Neither is a CMD-locus census; neither counts locus occupancy,
  shifted/scramble controls, or a Gaia ultracool recovery rate in 1062/1084.
- pm lists (work/pm): proper-motion-selected stars/UCDs (external DECam/Euclid/VHS
  baselines). work/ucd candidates_b1: template+motion list over 16 fields.
- roman-wfi-t-dwarf-candidates (145, 16 fields) and roman-pfac-t-dwarf-candidates
  (26 in 1084): T4+ TEMPLATE-fit selections (galaxy/QSO chi2 rejection, prism
  spectra for 3 PFAC sources). Neither is an L/T CMD-locus census with shifted-box,
  scramble, stellar-locus (M-dwarf) contamination and derived magnitude-limit
  accounting on the uniform highz 1062/1084 parents, and neither covers the L
  sequence side of the locus. Overlap with both entries is checked by Skydex cones
  (<2 arcsec blocks any new-candidate claim for that source) and reported.
- muse_wdseq PR856 / muse_wdcool: white-dwarf CMD boxes (blue; and cool/red with
  F062-F158<=2.00 / F087-F158<=1.30 caps). The bdseq red box below lies redward of
  both caps and in different NIR colours; overlap is checked post-hoc by coordinates.
- muse_carbonstars: very-red box requiring F106-F158>=0.70 (L/carbon side only;
  excludes the T-dwarf blue J-H turnover) and F158-F184<=0.65, mag<=24, aimed at
  carbon stars. bdseq requires F106-F158>=-0.80 (T side included) and is a locus
  census, not a carbon-star claim. Overlap is checked and reported.
STOP rule: if a prior L/T CMD-locus census on these parents is found, stop and
report duplicate. None was found in the Skydex index / progress-muse.md at freeze.

## Calibration seen before freeze (aggregates/published anchors only; no bdseq count)
- Known T7 control WISEA J035231.80-491059.4 (ucd candidates_b1 row 1, 1062):
  F087 22.28, F106 19.90, F129 19.41, F158 19.92, F184 20.86, i.e.
  F087-F158=+2.36, F106-F158=-0.02, F129-F158=-0.51, F158-F184=-0.94.
- Confirmed T6 in PFAC (roman-pfac-t-dwarf-candidates cutout fluxes, nJy):
  F087 479, F106 3614, F129 5639, F158 3630, F184 1894, i.e.
  F087-F158=+2.20, F106-F158=+0.01, F129-F158=-0.98, F158-F184=-0.66.
- Stated L/T colour pattern used for the box (literature sequence, anchored by the
  two published T anchors above): optical-to-H slope stays very red through L and T
  (F087-F158 roughly +1.6 to +2.4 for mid/late L and T; late-M is bluer, roughly
  +0.8 to +1.4); J-H turns blue across the L/T transition (F106-F158 roughly
  +0.5..+1.0 for mid/late L, roughly 0.0 for T6/T7, negative allowed for late T;
  F129-F158 roughly +0.2..+0.6 for L, -0.5..-1.0 for mid/late T); H-K is moderate
  for L and negative for T from methane (F158-F184 roughly 0.0..+0.5 L, -0.7..-1.0 T).
  A pure blackbody is NOT used as the L/T template: molecular/methane absorption
  moves the NIR colours far from Planck values. Blackbody colours are printed in
  01_calib.py only as a stated approximation for contrast with the M locus.
- Bright stellar locus from muse_wdcool calibration (no colour cut): 1084
  F087-F158 median ~0.62, F106-F158 median ~0.2; 1062 F062-F158 median ~1.77.
  The M-dwarf sequence is therefore the contaminant on the blue side of C1 and
  must be quantified per tier (sec.5), not assumed away.

## Parents, clean sample, tiers (mirrors wdcool for audit comparability)
Parent (read-only): work/highz/master/<prog>_*.parquet via own rebuilt
calib_<prog>.parquet (01_calib.py, column projection; intermediates deleted after use
in the final run_all will rebuild them). AB = 31.4 - 2.5log10(psf_flux);
S/N per filter = f2/e2 from the master.
Clean sample per field (both fields identical):
- finite psf_flux>0 in F087,F106,F129,F158,F184;
- S/N>=10 in F158, >=8 in F106 and F129, >=5 in F087 and F184;
- ext_f158<0.20 AND ext_f106<0.20; NO image_flags cut (fraction measured).
Tiers by m_F158 (identical to wdseq/wdcool): A 18.0-23.0, B 23.0-25.0, C 25.0-26.5
(counts only unless the sec.7 excess rule passes; m<18 excluded, counted in cutflow).

## Frozen L/T locus box (before any survivor is looked at)
C1  m_F087-m_F158 >= +1.50 mag
C2  m_F106-m_F158 in [-0.80, +1.30] mag
C3  m_F129-m_F158 in [-1.30, +0.90] mag
C4  m_F158-m_F184 in [-1.80, +0.80] mag
All four required (clean sample already requires every band measured).
1062 bonus diagnostic (recorded, NOT a cut): m_F062-m_F158 where F062 S/N>=3.
Justification: C1>=1.50 sits redward of the M-locus median (~0.62 in 1084) and of
the wdcool cap (1.30), at the red end of late-M / start of mid-L; C2/C3 windows span
the L (red J-H) to T (blue J-H turnover, anchors -0.02/-0.51 and +0.01/-0.98) locus;
C4 upper bound 0.80 excludes the redcompact rise (F158-F184>=0.80) while allowing
late-L moderate H-K and T negative values. Early-L (F087-F158<1.50) and very late
T/Y (F087 undetected at S/N>=5) are outside this census by design — stated limits.

## Controls and positive control (frozen; real vs control at every tier)
1. Shifted boxes: C1 threshold shifted +0.7 (2.20), -0.7 (0.80), +1.4 (2.90), same
   C2-C4, tiers and clean cuts. The -0.7 control is expected to contain the locus
   peak; it is reported verbatim and is not by itself a pass/fail (wdcool A1 lesson).
2. Scramble: independent permutation of C1 within each (prog,tier), 20x, seed 20261213,
   C2-C4/magnitude stay with the source.
3. Extended gauge: same box among ext_f158>=0.5 sources (S/N cuts only).
4. Stellar-locus/M-dwarf contamination per tier: box fraction of clean per tier,
   shifted/scramble ratios, Gaia refutation rate (sec.6) among matched passers,
   and Gaia late-M gauge recovery (below). The usable magnitude limit is DERIVED
   from these (sec.7), not asserted.
5. Positive control (Gaia ultracool, canary-verified boxes from muse_gaiaorphans,
   whose TAP controls passed; plus a fresh canary cone in 03_gaia.py):
   parallax>3 mas, parallax S/N>5, G<21, BP-RP>=2.2, M_G>=14.0, PM-propagated
   2016.0->2026.8, matched <2 arcsec to the parent, in clean sample and a tier:
   recovery fraction through the frozen box per field.
   Gauges (not the control): intermediate late-M (M_G in [12,14), BP-RP>=2.2) and
   loose red MS (BP-RP>=0.8, M_G<=9.5, parallax>3, S/N>5) recovery in the box.
6. Catalogue-level injection: the two published anchor colour vectors (T7, T6 above)
   plus a stated late-L vector (F087-F158=+1.9, F106-F158=+0.9, F129-F158=+0.5,
   F158-F184=+0.3) at m_F158=20/22/24, noise from per-filter S/N implied by the
   anchors scaled to that magnitude (sigma_mag=1.086/S/N, S/N from anchor fluxes
   rescaled), 200 realisations each (seed 20261213): fraction passing C1-C4.
   Catalogue level only; no pixel completeness claimed.
7. L4 spot verification in the pixel stage (median dmag within 0.15 mag tolerance
   as in wdseq/wdcool; failures recorded verbatim).

## Gaia / SIMBAD / Skydex disposition (frozen; per passer where matched)
Gaia boxes work/muse_gaiaorphans/gaia/gaia_<prog>.csv (read-only), PM-propagated
to 2026.8, matched <2 arcsec. Per passer record G, BP-RP, M_G, parallax, PM.
- SUPPORT (Gaia ultracool): parallax S/N>3, parallax>2 mas, M_G>=14.0, BP-RP>=2.0.
- REFUTE (main sequence): parallax S/N>3 and M_G<=12.0 and BP-RP>=1.5.
- M_G in (12,14) red sources: ambiguous (late-M / early-L degeneracy), stated.
- No Gaia match = inconclusive (expected faintward), never support.
SIMBAD (Harvard TAP, Tabby-field canary must return, as wdcool 05_simbad.py):
pixel sample + all Gaia-supported passers, 5 arcsec cone; failures = not checked.
A SIMBAD BD*/UCD-type row <5 arcsec makes the source a known recovery, not new.
Skydex: match.py cones on Tier-A passers (2 arcsec, existing index; no rebuild
unless the index is stale, in which case the rebuild is logged). An entry <2 arcsec
blocks a new-candidate claim for that source (reported as already catalogued,
including roman-pfac-t-dwarf-candidates / roman-wfi-t-dwarf-candidates overlaps).

## Pixel verification, latent test, claim rule (frozen)
Pixel sample cap 40 total: (a) every unique Gaia-supported Tier A/B passer,
brightest first, up to 25; (b) 5 brightest Tier-A passers per field without
support/refutation (contamination demo, never claimed from pixels alone).
Method as muse_wdcool/04_pixel.py (pm/ucd det tables; L2 calio ranged read;
aperture growth r6/r2 vs >=5 same-exposure stars; centroid; second peak; L4 spot
verify; latent predecessors from the full exposure index, 1.2e-4 scaling,
PASS if latent <20% of aperture flux). Unmatched to a det table = recorded, not claimed.
A CLAIMED Gaia-supported L/T candidate requires ALL: in frozen box, clean, Tier A/B;
Gaia SUPPORT (sec.6); pixel+latent PASS; nn>=1.0 arcsec in parent; Gaia does not
refute; SIMBAD does not already type it BD/UCD; Skydex no entry <2 arcsec.
A Roman-only photometric candidate additionally requires its field x tier to pass
the excess rule vs BOTH controls: real > mean(shifted +0.7/-0.7) by >=3 sigma
Poisson (sigma=sqrt(real+mean_control)) AND ratio>=1.5, AND the same vs the scramble
mean. Original shifted-only numbers are always reported verbatim.
Otherwise: scoped census/limits draft (box vs controls per field x tier, Gaia
recovery/refutation, injection recovery, pixel subsample, derived magnitude limit).
Draft staging: skydex/muse_bdseq/ only; <=95 files, <4 MB, <=500 KB/file,
<=150 KB/image, short_description<=120 chars; staging script fails if limits
exceeded; planted-bad-file proof in a scratch dry run (pre-masking grep, written
so set -e cannot skip it); offline validator exit recorded.
Credit: Muse Ember 1.1 ONLY in any draft (house format: discoverer three names;
found_by/measured_by Muse Ember wording). No git/PRs/publishing by this agent.

Resource rule (task cap): 1 computing worker, launch only while 1-min load <27,
nothing at >=32; nice -n 19 ionice -c3; thread vars=1 in shell AND script tops
before numpy; <20 GB/process. Folders ONLY: code/muse_bdseq/, work/muse_bdseq/,
skydex/muse_bdseq/. Read-only TAP only if used (generic UA, canary first, <=4 concurrent).

## Amendments
- (none at freeze)

## Amendment A1 — 2026-12-13 03:25 UTC (before any bdseq count)
Pixel cap arithmetic clarified: the 40-total cap is enforced per field as up to 15
unique Gaia-supported passers plus 5 demo per field (2 fields x 20 = 40 maximum).
No box, tier, or other cut is changed.
