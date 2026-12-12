# D10 selection criteria (written 2026-12-10 before any result row was inspected; only row counts and timing of test queries were seen)

Channel: high-proper-motion CatWISE2020 sources with L/T-like J-W2 and W1-W2 colours, a point-like VHS DR5 J detection,
and NO Gaia DR3 counterpart. Differs from D1 (W1-W2>1.5, WISE-only, 868.5 deg2) and D4 (companions to Gaia stars).

Data: NOIRLab Astro Data Lab copies of catwise2020.main, catwise2020.x1p5__main__gaia_dr3__gaia_source,
vhs_dr5.vhs_cat_v3, twomass.psc, nsc_dr2.object (direct-SQL query service, anonymous).

Footprint: 10x10 deg RA/Dec boxes, Dec -90..0 (VHS), |b|>15 per source. Order: Dec<-30 first (no PS1), then -30..0.
Whatever is finished inside the time box is the footprint; area = boxes done x |b|>15 fraction (VHS coverage holes not removed).

Stage 1 (CatWISE2020): w2snr_pm>10; W1-W2 (w?mpro_pm) > 0.4 or W1 null; mu=hypot(pmra,pmdec) >= 0.15 arcsec/yr;
  mu/sigma_mu >= 5 with sigma_mu = sqrt((pmra*sigpmra)^2+(pmdec*sigpmdec)^2)/mu  (server pre-cut chi2>25 is a superset);
  ab_flags all '0', first two chars of cc_flags '0', nb<=2.
Stage 2 (Gaia): no entry in the Data Lab 1.5-arcsec CatWISE x Gaia DR3 cross-match table.
Stage 3 (VHS DR5): VHS source with 0<japermag3<=19.0, japermag3err<0.2, mergedclass in (-1,-2), within 7.2" (server),
  and locally within 1.0" of the CatWISE position (ra_pm,dec_pm at MJD 57170) propagated with the CatWISE motion to jmjd;
  nearest if several; J(aper3)-W2 >= 1.8 (Vega).
Stage 4 (motion confirmation independent of WISE), evaluated from the VHS J position:
  A. 2MASS: a PSC source within r=clip(3*sigma_mu*dt, 1.0, 2.0)" of the VHS position propagated back with the CatWISE motion
     to the 2MASS epoch, with |J_2MASS - J_VHS|<0.6, and 2MASS->VHS displacement >= 1.0". Measured motion = displacement/dt.
     Static veto: a 2MASS source with |dJ|<0.6 within 1.0" of the VHS position => rejected (not moving).
  B. NSC DR2 (for sources without a 2MASS detection): NSC object within 1.0" of the position propagated to the NSC mean epoch,
     with NSC proper motion >= 3 sigma and vector difference from the CatWISE motion < max(3 sigma, 50% of mu).
  "Confirmed" = A or B. Sources with neither test available are "untested", reported as a count, not as candidates.
Control (can fail): Stage 4 repeated with the CatWISE motion vector reversed (same sources). Passes = false-confirmation rate.
  Second control: Stage 3 repeated with VHS positions offset by 30" in Dec is NOT run (stage 3 is not a motion test).
Recovery: UltracoolSheet objects, spectral type L5 or later (or no Gaia G), UCS mu>=0.15, |b|>15, inside finished boxes,
  with a VHS J detection: fraction passing stages 1-3 and 1-4, blind (same code path, matched afterwards by position).
Literature screen for confirmed sources: UltracoolSheet main+in-progress, D1's literature lists, SIMBAD cone along the motion
  track, VizieR all-catalogue cone, arXiv. Anything already published is dropped.
Vetting of anything left: cutouts at >=3 epochs, >=2 independent survey pairs showing motion, photometric type/distance.

## Amendments (post-hoc; each applied identically to the reversed-vector control)
A1 (2026-12-10 ~11:15 EST, after seeing stage-4 results for the first 14 boxes: 8 confirmed, 1 control pass, 160/171 without a usable test).
  Test C: an NSC DR2 object whose mean-epoch position lies <=0.35" from the VHS position propagated with the CatWISE motion,
  >=0.6" from the VHS position itself, with |t_NSC - t_VHS| >= 2 yr. Reported separately from A/B ("confirmed_C").
A2 Implementation of stage 2: Gaia DR3 cone of 1.5" on gaia_dr3.gaia_source at the CatWISE position (the pre-computed
  cross-match table gives the same test; the cone was used because the candidate lists are sent as VALUES lists).
A3 CatWISE2020 rows are read from IRSA TAP (same catalogue; Data Lab copy was too slow for the box scans).
A4 Literature lists extended with Dal Ponte+ 2023 (DES Y6 ultracool candidates, J/MNRAS/522/1951) after three motion-confirmed
  sources in the DES area turned out to be listed there.
A5 (12:20 EST, found through the recovery test: 20 of 63 known objects recovered, bright T dwarfs missing). CatWISE2020 rows with
  no AllWISE association carry an empty cc_flags, and the server-side cut cc_flags LIKE '00%' dropped them. Stage 1 was always
  meant to keep them ("first two chars of cc_flags '0'" was an artefact screen). A second pass with cc_flags IS NULL and otherwise
  identical cuts was run on the same boxes; results of the two passes are merged and reported separately in the counts.
A6 (12:50 EST) Service change only: for the second pass the VHS DR5 lookups use the ESO catalogue TAP (safcat.VHS_CAT_V3, the same
  table; 250 OR-ed 7.2" cones per query) and the Gaia veto uses the ESA Gaia archive TAP (gaiadr3.gaia_source, 1.5" cones), because
  the Astro Data Lab database kept refusing connections. Box b_-40_000.0 gives identical counts through both routes
  (1215 / 1212 / 174 / 22 / 4 / 1 / 1 / 0).
A7 (2026-12-10 ~18:00 EST, second agent; service changes only, no rule change). Pass 2 completed on all 61 boxes. Stage 4 rerun on the
  merged 1,389 stage-3 sources (2MASS from ESA TAP, NSC DR2 from Data Lab, all lookups 'ok'). 16 SIMBAD cones that timed out on
  simbad.harvard.edu were retried on simbad.cfa.harvard.edu (3 still timed out; all 3 already literature-matched).
  Vetting of unlisted sources as written above: DECam-only proper-motion fit (12_astrom.py) must agree with CatWISE2020, images at
  >= 3 epochs, no optical detection bluer than an L/T dwarf allows, photometric type/distance (13_phot.py). Day-of novelty per
  object with a positive control in the same run (18_novelty2.py). Page assembled by hand from the result tables.
