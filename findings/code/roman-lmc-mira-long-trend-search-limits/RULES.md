# lmcmira frozen rules
Frozen 2026-12-12, BEFORE any variability survivor was listed or inspected.
Seen before freezing: cadence audit (01_audit.py, aggregate only), aggregate colour/magnitude
quantiles of ALL stars and of OGLE/EROS/Gaia LPV control groups matched at 1 arcsec
(01b_controls_agg.py; no variability column computed yet), code/lmcvar/CUTS.md (novelty).

## Baseline / cadence (measured audit, prominently stated)
- 1018 Date A: 216 F146 exposures, MJD 61361.67639-61361.96321 (2026-11-17), span 6.88 h, median cadence 113.7 s, median MJD 61361.81953.
- 1018 Date B: 648 F146 exposures, MJD 61373.97453-61374.85810 (2026-11-29/30), span 21.21 h, median cadence 116.8 s, median MJD 61374.41738.
- A->B median separation 12.598 d; Bstart-Aend 12.011 d; full 1018 span 13.182 d.
- 1006 F146 epoch (colors product, visit 01001001): 49 exposures MJD 61353.8958-61353.9569 (2026-11-09), median 61353.9264; only the 3 dithers idx 001/025/049 per star were harvested by lmcvar step 03.
- E0(1006)->E2(1018B) median separation 20.49 d. Control periods: EROS2 Mira in footprint period median 340 d, range 109-1201 d; OGLE LPV types have no period in ext_all.
=> BASELINE IS FAR TOO SHORT FOR MIRA PERIODS. Scope is frozen as LONG-TREND variables only:
no period, no Mira classification by period/shape will be claimed. A candidate is a bright-red
star whose visit-mean magnitude changed coherently over 12.6-20.5 d ("long-trend candidate,
Mira-like colours"), consistent with a small phase of a long period. Most true Miras will NOT pass.

## Epochs (visit means, NOT within-visit; distinct from lmcvar and wdvar)
E0: program 1006 F146 median mag from work/lmcvar/colors.parquet m_f146 (n_f146>=1), epoch MJD 61353.9264.
E1: program 1018 Date A median PSF flux over valid exposures (flags as in lmcvar vlib.load), MJD 61361.81953.
E2: program 1018 Date B median PSF flux over valid exposures, MJD 61374.41738.
D21 = magE2-magE1; D10 = magE1-magE0; D20 = magE2-magE0. Aperture (ap02) epoch medians computed identically for the blend guard.

## Parent sample P (applied before variability)
P1 det,sid present in both d0 and d1 refs (sid common per detector).
P2 E1 nvalid>=150, E2 nvalid>=450; E1/E2 saturated fraction (image_flags bit1) <=0.20 each.
P3 bright: mean1018 = (magE1+magE2)/2 <= 18.5 and >= 13.5; each epoch mag <=19.5.
P4 red (1006 colours): finite (m_f106-m_f158)>=0.30 AND finite (m_f129-m_f158)>=0.12.
   (Control basis: OGLE3 LPV matched quantiles c106_158 q05=0.263 med=0.451; c129_158 q05=0.157 med=0.263.
   c062_158 recorded descriptively, NOT required: reddest Miras may be undetected in F062.)
P5 descriptive tiers only: nn_distance (ref) >=0.8arcsec = isolated tier; else blend-suspect tier.

## Variability V (frozen)
Ensemble calibration per (detector x mean1018 bin [13.5-16,16-17,17-18,18-18.5]) over PARENT stars:
 med21 = median(D21), sig21 = 1.4826*MAD(D21) in that cell (same for D20, ap02 D21). Cells with <30 parent stars merge into detector-wide values (reported).
 d21 = D21-med21(cell); S21 = |d21|/sig21(cell).
PASS V1 iff: |d21|>=0.25 mag AND S21>=6 AND ap02 corrected delta same sign and >=0.5*|d21|.
PASS V2 (support, E0) iff: E0 finite AND corrected D20 same sign as d21 AND |D20corr|>=0.20 mag.
Tier A (claimable new candidates, subject to pixel+known checks): V1+V2+isolated(P5)+pixel PASS+no known LPV/variable match.
Tier B: V1+V2 but blend-suspect or pixel inconclusive - listed, not claimed new.
Tier C: V1 only (no E0 support/missing) - listed as 1018-only, not claimed new.

## Controls (frozen, reported at same cuts)
C1 epoch-label scramble: permute (E0,E1,E2) labels per parent star (200 seeded permutations), recompute D21prime/D20prime with cell medians/sigmas recomputed per permutation is NOT done; use frozen cell med21/sig21 (stated), count V1+V2 passes per permutation; report median/max.
C2 displaced pairing: pair E1 of each parent star with E2 of the next parent star in same det/magbin (rolled by 1000), count V1-equivalent passes.
C3 blue ensemble control: same P2/P3/V1 but colour FAILED (c106_158<0.10 finite): passer fraction vs red parent fraction.
C4 OGLE/EROS/Gaia LPV matched controls (1 arcsec after per-catalogue median offset from bright matches; also report raw 1arcsec): fraction in P, fraction V1, fraction V1+V2, by type (Mira/SRV/OSARG-AGB/OSARG-RGB/GaiaLPV). Negative control: OGLE4 RR Lyrae matched - expected colour/bright parent exclusion.

## Injections (frozen)
Epoch-mean level only: for seeded random parent stars, add sinusoid in magnitudes A_semi in {0.30,0.50,0.80,1.20}, P in {100,200,400,800} d, uniform phase, evaluated at E0/E1/E2 median MJDs; apply V1+V2 with frozen ensemble sigmas (recomputed? NO - frozen sigmas from real parent, stated). Report recovery per (P,A) cell, phase-averaged over >=2000 trials/cell (seed fixed). This tests trend sensitivity only, not pixel/raw-flux recovery.

## Pixel verification (frozen)
All Tier A/B/C passers if <=60, else the 60 highest S21 (predeclared cap). For each: stamp inspection from L2 cal pixels (range-request stamps on >=1 E1 and >=1 E2 exposure, technique copied from code/lmc/calcut.py / lmcvar pixphot) plus catalogue neighbour check:
 PIXPASS iff star present centred in both epochs, no neighbour brighter than star-1mag within 1.5arcsec in ref catalogue (or neighbour contributes <25% aperture flux), peak pixel not saturated in used exposures, and stamp aperture direction (E2-E1) same sign as catalogue d21.
FAIL/inconclusive recorded per candidate. Latent test: applicable only to single-date claims; these rest on multi-date visit means, but saturated-pixel neighbour check in stamps is recorded.

## Known-object / novelty checks (frozen)
ext_all LPV/Mira/SRV/OSARG/GaiaLPV/VSX-M/SR matches 1arcsec (offset-corrected as C4); Skydex index match.py on passers (existing work/skydex_index, no rebuild by this agent); TNS mirror cone for Tier A passers with control cone 263.03981 73.05540 10arcsec.
New = no LPV/Mira/SRV match within 1arcsec and not in Skydex index within 5arcsec (radius recorded).

## Amendments
None. Any later change will be appended dated with reason and results reported under both rules where feasible.

## Amendment A1, 2026-12-12 (after a bug found via control aggregates; before any valid survivor list)
Reason: sid in work/lmc/lc refs is a per-date row index, NOT cross-date identity (median d0-d1
same-sid separation 228-402 arcsec, measured aggregate). The first 02_epochs join by sid was therefore
wrong; the first 03_select run also had empty ensemble cells (NaN calibration) and crashed in C1.
Its provisional output (1 parent passer) was discarded uninspected and is not used.
Changes (no threshold changed):
* Epoch stats recomputed per date separately (02c), joined per detector by position: mutual nearest
  neighbours within 0.5 arcsec (matched separations median ~0.02 arcsec; no systematic offset).
  sid retained is the date-B sid (colours keyed to it); date-A sid recorded as sid0.
* Ensemble fallback: cell n<30 -> detector-wide; detector n<30 -> global parent stats (pooled).
  mad_sig minimum n=5 unchanged in effect (pooled parent n>=5 expected; reported if not).
* C1 permutation aperture-permutation bug fixed (name error only).
P1-P5, V1/V2, thresholds, controls and injections otherwise unchanged. Saturation cut P2 unchanged:
saturated-tier OGLE recovery will be reported diagnostically, no candidates claimed from it.

## Amendment A2 (interpretation, 2026-12-12; aggregate diagnostic 02b_sat_diag2, correct positional join)
No cut changed. Findings from control/ensemble aggregates only:
* Unsaturated stars: cross-epoch D21 MAD-sigma ~0.015 mag, median offset +0.017 mag.
* Saturated stars (satfrac~1, mean F146<18): catalogue PSF epoch fluxes have heavy tails
  (frac |D21|>=0.25: 8.9% at 13-15, 6.6% at 15-16, 3.8% at 16-17, vs ~0.5% unsaturated at 18.5-20);
  OGLE LPV matched saturated controls show psf-vs-ap02 D21 sign agreement only 43-54%.
  => The V1 sigma (from the unsaturated parent) is NOT valid for saturated rows. In C4 recovery,
  saturated matched controls are reported as a separate diagnostic tier, never as recovered candidates.
* True LPV population (OGLE median mean1018 ~14.8-15.4) is saturated; frozen parent (P2+P3+P4)
  is expected to be tiny. That collapse is reported as a headline limit, not tuned away post hoc.
